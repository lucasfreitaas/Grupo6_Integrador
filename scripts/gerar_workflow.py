"""Gera o workflow importável; não contém credenciais no JSON."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
code='''const entrada = $input.first().json;
if (entrada.headers['x-integration-token'] !== $env.INTERNAL_TOKEN) {
  throw new Error('Credencial de integração inválida');
}
const d = entrada.body;
if (!d.eventId || !d.trackingCode || !['IN_TRANSIT','OUT_FOR_DELIVERY','DELIVERED'].includes(d.status)
    || !d.location?.city || !/^[A-Z]{2}$/.test(d.location?.state || '') || !Number.isFinite(Date.parse(d.occurredAt))) {
  throw new Error('Mensagem de rastreamento inválida');
}
// Transformação: cidade e UF viram o campo local do sistema de rastreamento.
// A origem identifica que o registro passou pela automação.
return [{ json: {eventoId:d.eventId,codigo:d.trackingCode,status:d.status,
    local:`${d.location.city} - ${d.location.state}`,ocorridoEm:d.occurredAt,origem:'n8n'}
}];'''
workflow={
 'id':'g6Rastreamento01','name':'G6 - Registrar rastreamento integrado','active':False,
 'nodes':[
  {'id':'webhook','name':'Receber rastreamento','type':'n8n-nodes-base.webhook','typeVersion':2,
   'position':[0,0],'webhookId':'g6-rastreamento-webhook',
   'parameters':{'httpMethod':'POST','path':'rastreamento-g6','responseMode':'responseNode','options':{}}},
  {'id':'transform','name':'Validar e transformar','type':'n8n-nodes-base.code','typeVersion':2,
   'position':[260,0],'parameters':{'jsCode':code}},
  {'id':'http','name':'Registrar em outro sistema','type':'n8n-nodes-base.httpRequest','typeVersion':4.2,
   'position':[520,0],'parameters':{'method':'POST','url':'http://rastreamento:8091/api/rastreamentos',
    'sendHeaders':True,'headerParameters':{'parameters':[{'name':'X-Integration-Token','value':'={{ $env.INTERNAL_TOKEN }}'}]},
    'sendBody':True,'specifyBody':'json','jsonBody':'={{ $json }}','options':{'timeout':20000}}},
  {'id':'response','name':'Responder ao consumidor','type':'n8n-nodes-base.respondToWebhook','typeVersion':1.4,
   'position':[780,0],'parameters':{'respondWith':'firstIncomingItem','options':{}}}],
 'connections':{a:{'main':[[{'node':b,'type':'main','index':0}]]} for a,b in [
  ('Receber rastreamento','Validar e transformar'),('Validar e transformar','Registrar em outro sistema'),
  ('Registrar em outro sistema','Responder ao consumidor')]},
 'settings':{'executionOrder':'v1','saveDataSuccessExecution':'all','saveDataErrorExecution':'all'},
 'pinData':{},'tags':[]}

if __name__=='__main__':
 (ROOT/'n8n').mkdir(exist_ok=True)
 (ROOT/'n8n/rastreamento.json').write_text(json.dumps(workflow,ensure_ascii=False,indent=2),encoding='utf-8')
