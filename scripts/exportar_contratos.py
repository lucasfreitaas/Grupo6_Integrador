"""Exporta contratos e versões a partir dos serviços reais, sem ler senhas."""
import json
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]


def command(*args):
 return subprocess.check_output(args,cwd=ROOT,text=True,encoding='utf-8').strip()


if __name__=='__main__':
 doc=ROOT/'documentacao'
 doc.mkdir(exist_ok=True)
 (doc/'schema.graphql').write_text(command('docker','compose','exec','-T','api','python','-c','from app.main import schema; print(schema.as_str())')+'\n',encoding='utf-8')
 (ROOT/'requirements-lock.txt').write_text(command('docker','compose','exec','-T','api','pip','freeze')+'\n',encoding='utf-8')
 versions={
  'python':command('docker','compose','exec','-T','api','python','--version'),
  'postgres':command('docker','compose','exec','-T','postgres','postgres','--version'),
  'rabbitmq':command('docker','compose','exec','-T','rabbitmq','rabbitmqctl','version'),
  'n8n':command('docker','compose','exec','-T','n8n','n8n','--version'),
  'imagens':{name:json.loads(command('docker','image','inspect',name,'--format','{{json .RepoDigests}}')) for name in (
    'python:3.12-slim','postgres:17','rabbitmq:4-management','docker.n8n.io/n8nio/n8n:3.4.5')}}
 (doc/'versoes.json').write_text(json.dumps(versions,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Schema, dependências e versões exportados.')
