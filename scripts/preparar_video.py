"""Cria um cenário novo por gravação; não apaga nenhum registro."""
import json
import sys
from datetime import datetime
from uuid import uuid4

import httpx

MEMBERS={'ricardo':'Ricardo Gabriel','lucas':'Lucas Freitas','david':'David Oliveira','maria':'Maria Eduarda'}


def gql(query,variables):
    response=httpx.post('http://api:8090/graphql',json={'query':query,'variables':variables},timeout=15)
    response.raise_for_status()
    data=response.json()
    if data.get('errors'):
        raise RuntimeError(data['errors'][0]['message'])
    return data['data']


if __name__=='__main__':
    member=sys.argv[1].lower() if len(sys.argv)>1 else ''
    if member not in MEMBERS:
        raise SystemExit('Informe ricardo, lucas, david ou maria.')
    suffix=datetime.now().strftime('%H%M%S')+'-'+uuid4().hex[:3]
    customer=gql('mutation($nome:String!,$email:String!){cadastrarCliente(nome:$nome,email:$email){id nome}}',
                 {'nome':f'Demonstração {MEMBERS[member]} {suffix}','email':f'{member}-{suffix}@example.test'})['cadastrarCliente']
    code=f'G6-{member.upper()}-{suffix.upper()}'
    parcel=gql('mutation($cliente:Int!,$codigo:String!){registrarEncomenda(clienteId:$cliente,codigo:$codigo,descricao:"Encomenda da apresentação",destino:"Goiânia - GO"){id codigo status}}',
               {'cliente':customer['id'],'codigo':code})['registrarEncomenda']
    print(json.dumps({'integrante':MEMBERS[member],'cliente':customer,'encomenda':parcel},ensure_ascii=False,indent=2))
    print('Abra http://127.0.0.1:8090, filtre este cliente e use esta encomenda na gravação.')
