import json
import os
import re
import secrets
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import strawberry
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from psycopg.errors import UniqueViolation
from psycopg.types.json import Jsonb
from strawberry.fastapi import GraphQLRouter
from strawberry.scalars import JSON
from strawberry.types import Info

from .db import connect
from .translator import STATUS, translate


def clean(value, label, minimum=2, maximum=120):
    value = value.strip()
    if not minimum <= len(value) <= maximum:
        raise ValueError(f'{label}: informe entre {minimum} e {maximum} caracteres.')
    return value


@strawberry.type
class Cliente:
    id: int
    nome: str
    email: str


@strawberry.type
class Encomenda:
    id: int
    cliente_id: int
    codigo: str
    descricao: str
    destino: str
    status: str
    atualizado_em: datetime


@strawberry.type
class Evento:
    id: str
    encomenda_id: int
    original: JSON
    traduzido: JSON | None
    n8n_payload: JSON | None
    etapa: str
    publicado: bool
    erro: str | None
    criado_em: datetime
    confirmado_em: datetime | None


@strawberry.type
class Query:
    @strawberry.field
    def clientes(self) -> list[Cliente]:
        with connect() as db:
            return [Cliente(**r) for r in db.execute('SELECT * FROM clientes ORDER BY id').fetchall()]

    @strawberry.field
    def encomendas(self, cliente_id: int | None = None) -> list[Encomenda]:
        with connect() as db:
            rows = db.execute('SELECT * FROM encomendas WHERE (%s::bigint IS NULL OR cliente_id=%s) ORDER BY id',
                              (cliente_id, cliente_id)).fetchall()
            return [Encomenda(**r) for r in rows]

    @strawberry.field
    def eventos(self, limite: int = 30) -> list[Evento]:
        if not 1 <= limite <= 100:
            raise ValueError('Limite deve estar entre 1 e 100.')
        with connect() as db:
            rows = db.execute('SELECT * FROM eventos ORDER BY criado_em DESC LIMIT %s', (limite,)).fetchall()
            return [Evento(**{**r, 'id': str(r['id'])}) for r in rows]

    @strawberry.field
    def historico(self, codigo: str) -> JSON:
        with connect() as db:
            rows = db.execute('SELECT h.* FROM historico h JOIN encomendas e ON e.id=h.encomenda_id WHERE e.codigo=%s ORDER BY h.registrado_em DESC',
                              (codigo.strip().upper(),)).fetchall()
            return json.loads(json.dumps(rows, default=str))


@strawberry.type
class Mutation:
    @strawberry.mutation
    def cadastrar_cliente(self, nome: str, email: str) -> Cliente:
        nome, email = clean(nome, 'Nome'), clean(email, 'E-mail', 5, 180).lower()
        if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email):
            raise ValueError('E-mail inválido.')
        try:
            with connect() as db:
                row = db.execute('INSERT INTO clientes(nome,email) VALUES (%s,%s) RETURNING *', (nome,email)).fetchone()
                return Cliente(**row)
        except UniqueViolation:
            raise ValueError('Já existe cliente com este e-mail.') from None

    @strawberry.mutation
    def registrar_encomenda(self, cliente_id: int, codigo: str, descricao: str, destino: str) -> Encomenda:
        codigo = clean(codigo, 'Código', 4, 40).upper()
        if not re.fullmatch(r'[A-Z0-9-]+', codigo):
            raise ValueError('Código deve conter apenas letras, números e hífen.')
        descricao, destino = clean(descricao,'Descrição',2,200), clean(destino,'Destino',3,240)
        try:
            with connect() as db:
                if not db.execute('SELECT id FROM clientes WHERE id=%s',(cliente_id,)).fetchone():
                    raise ValueError('Cliente não encontrado.')
                row=db.execute('INSERT INTO encomendas(cliente_id,codigo,descricao,destino) VALUES (%s,%s,%s,%s) RETURNING *',
                               (cliente_id,codigo,descricao,destino)).fetchone()
                return Encomenda(**row)
        except UniqueViolation:
            raise ValueError('Código de rastreio já cadastrado.') from None

    @strawberry.mutation
    def movimentar_encomenda(self, codigo: str, situacao: str, cidade: str, uf: str) -> Evento:
        raw={'evento_id':str(uuid4()),'codigo_rastreio':codigo.strip().upper(), 'situacao':situacao,
             'cidade':cidade,'uf':uf,'ocorrido_em':datetime.now(timezone.utc).isoformat()}
        translate(raw)  # validar antes de gravar na outbox
        with connect() as db:
            row=db.execute('SELECT * FROM encomendas WHERE codigo=%s FOR UPDATE',(raw['codigo_rastreio'],)).fetchone()
            if not row:
                raise ValueError('Encomenda não encontrada.')
            # Uma atualização por encomenda em processamento evita corridas de status.
            if db.execute("SELECT id FROM eventos WHERE encomenda_id=%s AND etapa NOT IN ('CONCLUIDO','REJEITADO')",(row['id'],)).fetchone():
                raise ValueError('Existe uma movimentação em processamento. Aguarde a confirmação.')
            rank={'REGISTERED':0,'IN_TRANSIT':1,'OUT_FOR_DELIVERY':2,'DELIVERED':3}
            if rank[STATUS[situacao]] < rank[row['status']]:
                raise ValueError('O rastreamento não pode voltar para uma etapa anterior.')
            event=db.execute('INSERT INTO eventos(id,encomenda_id,original) VALUES (%s,%s,%s) RETURNING *',
                             (raw['evento_id'],row['id'],Jsonb(raw))).fetchone()
            return Evento(**{**event,'id':str(event['id'])})

    @strawberry.mutation
    def confirmar_rastreamento(self, info: Info, evento_id: str, codigo: str, status: str,
                               local: str, ocorrido_em: str, origem: str) -> JSON:
        token=info.context['request'].headers.get('X-Integration-Token','')
        if not secrets.compare_digest(token, os.environ['INTERNAL_TOKEN']):
            raise ValueError('Credencial interna inválida.')
        with connect() as db:
            event=db.execute('SELECT * FROM eventos WHERE id=%s FOR UPDATE',(evento_id,)).fetchone()
            if not event or not event['traduzido']:
                raise ValueError('Evento traduzido não encontrado.')
            expected=event['traduzido']
            if (codigo,status,local,ocorrido_em,origem) != (expected['trackingCode'],expected['status'],
                f"{expected['location']['city']} - {expected['location']['state']}",expected['occurredAt'],'n8n'):
                raise ValueError('Dados do callback não correspondem ao evento traduzido.')
            duplicate=db.execute('SELECT evento_id FROM historico WHERE evento_id=%s',(evento_id,)).fetchone()
            if not duplicate:
                db.execute('INSERT INTO historico(evento_id,encomenda_id,status,local,ocorrido_em,origem) VALUES (%s,%s,%s,%s,%s,%s)',
                           (evento_id,event['encomenda_id'],status,local,ocorrido_em,origem))
                db.execute('UPDATE encomendas SET status=%s,atualizado_em=now() WHERE id=%s',(status,event['encomenda_id']))
            payload={'eventoId':evento_id,'codigo':codigo,'status':status,'local':local,'ocorridoEm':ocorrido_em,'origem':origem}
            db.execute("UPDATE eventos SET etapa=CASE WHEN etapa='CONCLUIDO' THEN etapa ELSE 'REGISTRADO' END,erro=NULL,n8n_payload=%s,confirmado_em=COALESCE(confirmado_em,now()) WHERE id=%s",(Jsonb(payload),evento_id))
            return {'ok':True,'duplicado':bool(duplicate),'eventoId':evento_id,'status':status}


schema=strawberry.Schema(query=Query,mutation=Mutation)
app=FastAPI(title='Logística e rastreamento - Grupo 6')
app.include_router(GraphQLRouter(schema),prefix='/graphql')
static=Path(__file__).parent/'static'
app.mount('/static',StaticFiles(directory=static),name='static')


@app.get('/')
def index():
    return FileResponse(static/'index.html')


@app.get('/health')
def health():
    with connect() as db:
        db.execute('SELECT 1')
    return {'status':'ok','sistema':'logistica'}
