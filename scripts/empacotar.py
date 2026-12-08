"""Gera a entrega sem senhas, volumes, backups ou arquivos do Financeiro."""
import hashlib
import json
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
WORKSPACE=ROOT.parent
OUT=WORKSPACE/'output/entrega'
PDFS=['Guia_e_Roteiro_Integrador_Grupo6.pdf']+[
 f'Roteiro_{name}_Integrador.pdf' for name in ['Ricardo_Gabriel','Lucas_Freitas','David_Oliveira','Maria_Eduarda']]


if __name__=='__main__':
 OUT.mkdir(parents=True,exist_ok=True)
 files={}
 # Raízes explicitamente permitidas. Jamais adicionar .env a esta lista.
 for name in ['README.md','Dockerfile','compose.yaml','requirements.txt','requirements-lock.txt',
              '.env.example','.gitignore','.dockerignore','iniciar.ps1','iniciar.bat','parar.ps1',
              'testar.ps1','testar-recuperacao.ps1','preparar-video.ps1','PRODUCT.md','DESIGN.md']:
  files['Grupo 6/projeto/'+name]=(ROOT/name).read_bytes()
 for folder in ['app','scripts','sql','n8n','documentacao','evidencias']:
  for path in sorted((ROOT/folder).rglob('*')):
   if path.is_file() and '__pycache__' not in path.parts and path.suffix not in ('.pyc','.zip') and path.name!='.env':
    files['Grupo 6/projeto/'+path.relative_to(ROOT).as_posix()]=path.read_bytes()
 for name in PDFS:
  files['Grupo 6/documentacao/'+name]=(WORKSPACE/'output/pdf'/name).read_bytes()
 files['Grupo 6/LEIA_PRIMEIRO.txt']=(
  'GRUPO 6 - TRABALHO PRATICO INTEGRADOR\n\n'
  'Abra projeto/README.md. No Windows, abra o Docker Desktop e execute projeto/iniciar.bat.\n'
  'Os cinco PDFs na pasta documentacao explicam o trabalho e as partes individuais do video.\n'
  'O Financeiro anterior nao faz parte deste pacote.\n'
  'PENDENTE: gravar os quatro clipes, editar e adicionar o MP4 final em video/.\n'
  'Entregar a pasta Grupo 6 no Drive indicado pelo professor ate 09/12/2026, 23h59.\n'
  'Nao enviar senhas (.env) ou volumes Docker. Cada PC gera suas credenciais locais.\n').encode('utf-8')
 files['Grupo 6/video/ADICIONE_O_VIDEO_FINAL.txt']=b'Adicione aqui Grupo6_Integrador_Apresentacao.mp4 apos a gravacao e edicao dos quatro integrantes.\n'
 manifest='\n'.join(f'{hashlib.sha256(data).hexdigest()}  {name.removeprefix("Grupo 6/")}' for name,data in sorted(files.items()))+'\n'
 files['Grupo 6/MANIFESTO_SHA256.txt']=manifest.encode('utf-8')
 # Verifica valores privados locais sem imprimi-los.
 private=[]
 env=ROOT/'.env'
 if env.exists():
  private=[line.split('=',1)[1].encode() for line in env.read_text(encoding='utf-8-sig').splitlines() if '=' in line and not line.startswith('#')]
 for name,data in files.items():
  if any(secret and len(secret)>12 and secret in data for secret in private):
   raise RuntimeError(f'Credencial local encontrada em {name}; pacote não gerado.')
 path=OUT/'Grupo6_Integrador_Logistica.zip'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as archive:
  for name,data in sorted(files.items()): archive.writestr(name,data)
 with zipfile.ZipFile(path) as archive:
  assert archive.testzip() is None
 print(json.dumps({'arquivo':str(path),'arquivos':len(files),'bytes':path.stat().st_size,'video_incluido':False},ensure_ascii=False))
