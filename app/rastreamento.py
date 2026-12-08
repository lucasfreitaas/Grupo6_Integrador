"""Segundo sistema: registro de rastreamento, com banco próprio e API REST."""
import os
import secrets
from datetime import datetime
from uuid import UUID

import httpx
import psycopg
from fastapi import FastAPI, Header, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, ConfigDict, Field

app=FastAPI(title='Sistema de rastreamento - receptor da automação')


class Atualizacao(BaseModel):
    model_config=ConfigDict(extra='forbid')
    eventoId: UUID
    codigo: str=Field(min_length=4,max_length=40)
    status: str=Field(pattern='^(IN_TRANSIT|OUT_FOR_DELIVERY|DELIVERED)$')
    local: str=Field(min_length=3,max_length=150)
    ocorridoEm: datetime
    origem: str=Field(pattern='^n8n$')


def connect():
    return psycopg.connect(os.environ['TRACKING_DATABASE_URL'],row_factory=dict_row,connect_timeout=10)


@app.post('/api/rastreamentos')
def registrar(data:Atualizacao,x_integration_token:str=Header(default='')):
    if not secrets.compare_digest(x_integration_token,os.environ['INTERNAL_TOKEN']):
        raise HTTPException(401,'Credencial interna inválida.')
    if data.ocorridoEm.tzinfo is None:
        raise HTTPException(422,'Data precisa informar fuso horário.')
    values=data.model_dump(mode='json')
    values['ocorridoEm']=data.ocorridoEm.isoformat()
    query='mutation($eventoId:String!,$codigo:String!,$status:String!,$local:String!,$ocorridoEm:String!,$origem:String!){confirmarRastreamento(eventoId:$eventoId,codigo:$codigo,status:$status,local:$local,ocorridoEm:$ocorridoEm,origem:$origem)}'
    # Se o GraphQL recusar, a transação desta base também é revertida.
    with connect() as db:
        db.execute('INSERT INTO atualizacoes(evento_id,codigo,status,local,ocorrido_em,origem) VALUES (%s,%s,%s,%s,%s,%s) ON CONFLICT(evento_id) DO NOTHING',
                   (data.eventoId,data.codigo,data.status,data.local,data.ocorridoEm,data.origem))
        response=httpx.post('http://api:8090/graphql',json={'query':query,'variables':values},
                            headers={'X-Integration-Token':x_integration_token},timeout=15)
        response.raise_for_status()
        result=response.json()
        if result.get('errors'):
            raise HTTPException(409,'O sistema de logística recusou os dados do evento.')
    return result


@app.get('/api/rastreamentos/{codigo}')
def consultar(codigo:str):
    with connect() as db:
        return db.execute('SELECT * FROM atualizacoes WHERE codigo=%s ORDER BY registrado_em DESC',(codigo.strip().upper(),)).fetchall()


@app.get('/health')
def health():
    with connect() as db:
        db.execute('SELECT 1 FROM atualizacoes LIMIT 1')
    return {'status':'ok','sistema':'rastreamento'}
