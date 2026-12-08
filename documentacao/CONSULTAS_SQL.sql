-- No pgAdmin: host 127.0.0.1, porta 55433, usuário logistica,
-- senha DB_PASSWORD do .env. Abra Query Tool no banco correto.
-- BANCO logistica:
SELECT id,nome,email FROM clientes ORDER BY id;
SELECT codigo,cliente_id,descricao,destino,status FROM encomendas ORDER BY id;
SELECT id,etapa,publicado,original,traduzido,n8n_payload FROM eventos ORDER BY criado_em DESC LIMIT 10;
SELECT evento_id,encomenda_id,status,local,origem FROM historico ORDER BY registrado_em DESC LIMIT 10;

-- BANCO rastreamento (abra OUTRO Query Tool conectado a esta base):
SELECT evento_id,codigo,status,local,origem,registrado_em FROM atualizacoes ORDER BY registrado_em DESC LIMIT 10;
