"""Message Translator: contrato da transportadora -> contrato canônico."""
from datetime import datetime, timezone
from uuid import UUID

STATUS = {'EM_TRANSITO': 'IN_TRANSIT', 'SAIU_PARA_ENTREGA': 'OUT_FOR_DELIVERY',
          'ENTREGUE': 'DELIVERED'}


def translate(raw: dict) -> dict:
    expected = {'evento_id', 'codigo_rastreio', 'situacao', 'cidade', 'uf', 'ocorrido_em'}
    if not isinstance(raw, dict) or set(raw) != expected:
        raise ValueError('Formato original inválido: confira os seis campos do contrato.')
    UUID(raw['evento_id'])
    if raw['situacao'] not in STATUS:
        raise ValueError('Situação desconhecida.')
    if not isinstance(raw['codigo_rastreio'], str) or not raw['codigo_rastreio'].strip():
        raise ValueError('Código de rastreio obrigatório.')
    city, state = raw['cidade'].strip(), raw['uf'].strip().upper()
    if not 2 <= len(city) <= 120 or len(state) != 2 or not state.isalpha():
        raise ValueError('Cidade ou UF inválida.')
    date = datetime.fromisoformat(raw['ocorrido_em'].replace('Z', '+00:00'))
    if date.tzinfo is None:
        raise ValueError('Data precisa informar fuso horário.')
    return {'eventId': raw['evento_id'], 'trackingCode': raw['codigo_rastreio'].strip().upper(),
            'status': STATUS[raw['situacao']],
            'location': {'city': city, 'state': state},
            'occurredAt': date.astimezone(timezone.utc).isoformat()}
