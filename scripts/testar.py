"""Teste real do stack em execução. Cria somente dados novos identificados por TESTE."""
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import httpx

from app.db import connect
from app.workers import CANONICAL, DEAD, RAW, broker, publish

API='http://api:8090/graphql'
results=[]


def request(query,variables=None,token=None):
    headers={'X-Integration-Token':token} if token else {}
    res=httpx.post(API,json={'query':query,'variables':variables or {}},headers=headers,timeout=20)
    res.raise_for_status()
    return res.json()


def check(name,condition,details=None):
    results.append({'teste':name,'ok':bool(condition),'detalhe':details})
    if not condition:
        raise AssertionError(name)
    print('OK:',name,flush=True)


def wait_event(event_id,stage='CONCLUIDO',seconds=90):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        with connect() as db:
            row=db.execute('SELECT * FROM eventos WHERE id=%s',(event_id,)).fetchone()
        if row and row['etapa']==stage:
            return row
        time.sleep(1)
    raise AssertionError(f'Evento não chegou a {stage}')


def main():
    suffix=uuid4().hex[:8]
    customer=request('mutation($nome:String!,$email:String!){cadastrarCliente(nome:$nome,email:$email){id nome email}}',
                     {'nome':'Cliente TESTE '+suffix,'email':f'teste-{suffix}@example.test'})
    check('Mutation cadastrar cliente',not customer.get('errors'),customer)
    customer_id=customer['data']['cadastrarCliente']['id']
    duplicate=request('mutation($nome:String!,$email:String!){cadastrarCliente(nome:$nome,email:$email){id}}',
                      {'nome':'Duplicado','email':f'teste-{suffix}@example.test'})
    check('E-mail duplicado rejeitado',bool(duplicate.get('errors')))
    invalid=request('mutation{cadastrarCliente(nome:"A",email:"invalido"){id}}')
    check('Entrada inválida rejeitada',bool(invalid.get('errors')))
    code='G6-TESTE-'+suffix.upper()
    parcel=request('mutation($cliente:Int!,$codigo:String!){registrarEncomenda(clienteId:$cliente,codigo:$codigo,descricao:"Encomenda de teste",destino:"Goiânia - GO"){id codigo status}}',
                   {'cliente':customer_id,'codigo':code})
    check('Mutation registrar encomenda',not parcel.get('errors'),parcel)
    query=request('query($cliente:Int!){clientes{id nome} encomendas(clienteId:$cliente){id codigo status}}',{'cliente':customer_id})
    check('Queries clientes e encomendas por cliente',len(query['data']['encomendas'])==1 and query['data']['encomendas'][0]['codigo']==code)
    move=request('mutation($codigo:String!){movimentarEncomenda(codigo:$codigo,situacao:"EM_TRANSITO",cidade:"Goiânia",uf:"go"){id etapa original}}',{'codigo':code})
    check('Mutation gera evento na outbox',not move.get('errors'),move)
    event_id=move['data']['movimentarEncomenda']['id']
    event=wait_event(event_id)
    check('RabbitMQ publica e traduz mensagem',event['publicado'] and event['traduzido']['status']=='IN_TRANSIT' and event['traduzido']['location']['state']=='GO',
          {'original':event['original'],'traduzido':event['traduzido']})
    check('n8n valida, transforma e registra por GraphQL',event['n8n_payload']['local']=='Goiânia - GO' and event['n8n_payload']['origem']=='n8n',event['n8n_payload'])
    with connect() as db:
        history=db.execute('SELECT * FROM historico WHERE evento_id=%s',(event_id,)).fetchone()
    check('Histórico persistido no PostgreSQL',bool(history))
    external=httpx.get(f'http://rastreamento:8091/api/rastreamentos/{code}',timeout=10)
    check('Registro no segundo sistema e banco independente',external.status_code==200 and len(external.json())==1,external.json())
    canon=event['traduzido']
    variables={'eventoId':event_id,'codigo':code,'status':canon['status'],'local':'Goiânia - GO','ocorridoEm':canon['occurredAt'],'origem':'n8n'}
    mutation='mutation($eventoId:String!,$codigo:String!,$status:String!,$local:String!,$ocorridoEm:String!,$origem:String!){confirmarRastreamento(eventoId:$eventoId,codigo:$codigo,status:$status,local:$local,ocorridoEm:$ocorridoEm,origem:$origem)}'
    unauthorized=request(mutation,variables)
    check('Callback interno sem credencial rejeitado',bool(unauthorized.get('errors')))
    forged=request(mutation,{**variables,'status':'DELIVERED'},os.environ['INTERNAL_TOKEN'])
    check('Callback divergente do evento rejeitado',bool(forged.get('errors')))
    repeat=request(mutation,variables,os.environ['INTERNAL_TOKEN'])
    check('Callback idempotente',repeat['data']['confirmarRastreamento']['duplicado'] is True)
    con,ch=broker()
    publish(ch,RAW,event['original'])
    publish(ch,CANONICAL,canon)
    time.sleep(3)
    with connect() as db:
        count=db.execute('SELECT count(*) AS n FROM historico WHERE evento_id=%s',(event_id,)).fetchone()['n']
    check('Reentrega RabbitMQ não duplica histórico',count==1)
    invalid_id=str(uuid4())
    publish(ch,RAW,{'evento_id':invalid_id,'situacao':'DESCONHECIDA'})
    end=time.monotonic()+15
    while time.monotonic()<end:
        if ch.queue_declare(queue=DEAD,durable=True).method.message_count:
            break
        con.process_data_events(time_limit=1)
    method,props,body=ch.basic_get(queue=DEAD,auto_ack=False)
    check('Mensagem inválida encaminhada para fila de rejeitados',method is not None)
    if method:
        ch.basic_nack(method.delivery_tag,requeue=True)
    con.close()
    final=request('query($codigo:String!,$cliente:Int!){historico(codigo:$codigo) encomendas(clienteId:$cliente){codigo status}}',{'codigo':code,'cliente':customer_id})
    check('Consulta final retorna status e histórico',final['data']['encomendas'][0]['status']=='IN_TRANSIT' and len(final['data']['historico'])==1,final)
    output={'executado_em':datetime.now(timezone.utc).isoformat(),'tipo':'Ponta a ponta real: PostgreSQL, GraphQL, RabbitMQ e n8n',
            'codigo':code,'evento_id':event_id,'resultados':results}
    Path('/tmp/evidencias-integrador.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{len(results)} testes passaram. Evidências em /tmp/evidencias-integrador.json',flush=True)


if __name__=='__main__':
    main()
