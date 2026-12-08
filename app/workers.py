"""Processos separados: outbox -> fila original -> tradução -> n8n."""
import json
import logging
import os
import sys
import time

import httpx
import pika
from psycopg.types.json import Jsonb

from .db import connect
from .translator import translate

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
log = logging.getLogger('logistica')
RAW, CANONICAL, DEAD = 'logistica.movimentos.originais', 'logistica.movimentos.traduzidos', 'logistica.rejeitados'


def broker():
    con = pika.BlockingConnection(pika.ConnectionParameters(
        host=os.environ.get('RABBIT_HOST', 'rabbitmq'), heartbeat=60, blocked_connection_timeout=20,
        credentials=pika.PlainCredentials(os.environ['RABBIT_USER'], os.environ['RABBIT_PASSWORD'])))
    ch = con.channel()
    for queue in (RAW, CANONICAL, DEAD):
        ch.queue_declare(queue=queue, durable=True)
    ch.confirm_delivery()
    ch.basic_qos(prefetch_count=1)
    return con, ch


def publish(ch, queue, data):
    ch.basic_publish(exchange='', routing_key=queue, mandatory=True,
        properties=pika.BasicProperties(content_type='application/json', delivery_mode=2,
                                        message_id=data.get('eventId', data.get('evento_id'))),
        body=json.dumps(data, ensure_ascii=False).encode())


def producer(ch):
    # Confirmação do Rabbit antes de marcar a outbox; repetição é possível e tratada pelo consumidor.
    with connect() as db:
        rows=db.execute('SELECT * FROM eventos WHERE publicado=false ORDER BY criado_em LIMIT 10 FOR UPDATE SKIP LOCKED').fetchall()
        for row in rows:
            publish(ch, RAW, row['original'])
            db.execute("UPDATE eventos SET publicado=true,etapa=CASE WHEN etapa='PENDENTE' THEN 'PUBLICADO' ELSE etapa END WHERE id=%s", (row['id'],))
            log.info('PUBLICADO evento=%s fila=%s', row['id'], RAW)


def translate_message(ch, data):
    canonical=translate(data)
    with connect() as db:
        row=db.execute('SELECT * FROM eventos WHERE id=%s FOR UPDATE',(canonical['eventId'],)).fetchone()
        if not row or row['original'] != data:
            raise ValueError('Mensagem não corresponde a uma movimentação registrada.')
        if row['etapa']=='CONCLUIDO':
            return
        db.execute("UPDATE eventos SET traduzido=%s,etapa='TRADUZIDO',erro=NULL WHERE id=%s",(Jsonb(canonical),canonical['eventId']))
    publish(ch, CANONICAL, canonical)
    log.info('MESSAGE_TRANSLATOR evento=%s original=%s traduzido=%s',canonical['eventId'],json.dumps(data,ensure_ascii=False),json.dumps(canonical,ensure_ascii=False))


def consume_message(ch, data):
    with connect() as db:
        row=db.execute('SELECT * FROM eventos WHERE id=%s',(data['eventId'],)).fetchone()
        if not row or row['traduzido'] != data:
            raise ValueError('Mensagem canônica inválida.')
        if row['etapa']=='CONCLUIDO':
            return
    response=httpx.post(os.environ['N8N_WEBHOOK'],json=data,
                        headers={'X-Integration-Token':os.environ['INTERNAL_TOKEN']}, timeout=25)
    response.raise_for_status()
    result=response.json()
    if not isinstance(result,dict) or result.get('errors') or not result.get('data',{}).get('confirmarRastreamento',{}).get('ok'):
        raise RuntimeError('n8n não confirmou o registro no sistema de rastreamento.')
    with connect() as db:
        db.execute("UPDATE eventos SET etapa='CONCLUIDO',erro=NULL WHERE id=%s",(data['eventId'],))
    log.info('CONSUMIDO evento=%s n8n=ok', data['eventId'])


def run(role):
    while True:
        con=None
        try:
            con,ch=broker()
            if role=='produtor':
                while con.is_open:
                    producer(ch)
                    con.process_data_events(time_limit=1)
                continue
            queue=RAW if role=='tradutor' else CANONICAL
            log.info('PRONTO papel=%s fila=%s',role,queue)
            def callback(channel, method, properties, body):
                data={}
                try:
                    if len(body)>65536:
                        raise ValueError('Mensagem acima de 64 KiB.')
                    data=json.loads(body)
                    if role=='tradutor':
                        translate_message(channel,data)
                    else:
                        consume_message(channel,data)
                    channel.basic_ack(method.delivery_tag)
                except (ValueError, KeyError, TypeError, AttributeError) as exc:
                    publish(channel,DEAD,{'motivo':str(exc),'mensagem':data})
                    event_id=data.get('eventId',data.get('evento_id')) if isinstance(data,dict) else None
                    if event_id:
                        try:
                            with connect() as db:
                                db.execute("UPDATE eventos SET etapa='REJEITADO',erro=%s WHERE id::text=%s AND etapa<>'CONCLUIDO'",(str(exc),str(event_id)))
                        except Exception:
                            log.exception('Não foi possível registrar a rejeição')
                    log.warning('REJEITADO motivo=%s',str(exc))
                    channel.basic_ack(method.delivery_tag)
                except Exception as exc:
                    log.warning('REENTREGA papel=%s tipo=%s',role,type(exc).__name__)
                    # Reenfileirar e reconectar, com pausa fora do callback/heartbeat.
                    channel.basic_nack(method.delivery_tag,requeue=True)
                    channel.stop_consuming()
            ch.basic_consume(queue=queue,on_message_callback=callback)
            ch.start_consuming()
        except Exception as exc:
            log.warning('RECONECTANDO papel=%s tipo=%s',role,type(exc).__name__)
        finally:
            if con and con.is_open:
                con.close()
        time.sleep(5)


if __name__=='__main__':
    if len(sys.argv)!=2 or sys.argv[1] not in ('produtor','tradutor','consumidor'):
        raise SystemExit('Uso: python -m app.workers produtor|tradutor|consumidor')
    run(sys.argv[1])
