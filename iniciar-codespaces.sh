#!/usr/bin/env bash
# Equivalente em bash do iniciar.ps1, para rodar em Linux (GitHub Codespaces).
# Uso: bash iniciar-codespaces.sh
set -euo pipefail
cd "$(dirname "$0")"

# 1. Credenciais locais aleatorias (o .env nunca vai para o Git).
if [ ! -f .env ]; then
  gen() { openssl rand -hex 24; }
  {
    echo "DB_PASSWORD=$(gen)"
    echo "RABBIT_PASSWORD=$(gen)"
    echo "INTERNAL_TOKEN=$(gen)"
    echo "N8N_ENCRYPTION_KEY=$(gen)"
    echo "N8N_OWNER_PASSWORD=G6a!$(gen)"
  } > .env
fi

# 2. Docker e servicos.
docker info --format '{{.ServerVersion}}' >/dev/null
docker compose up -d --build

# 3. Esperar API, rastreamento e n8n.
echo "Aguardando a aplicacao e o n8n..."
ready=0
for _ in $(seq 1 90); do
  if curl -fsS http://127.0.0.1:8090/health >/dev/null 2>&1 \
     && curl -fsS http://127.0.0.1:8091/health >/dev/null 2>&1 \
     && curl -fsS http://127.0.0.1:5679/healthz >/dev/null 2>&1; then
    ready=1; break
  fi
  sleep 2
done
if [ "$ready" != 1 ]; then
  echo "Servicos nao ficaram prontos. Logs:" >&2
  docker compose logs --tail 80 >&2
  exit 1
fi

# 4. Importar e publicar o workflow so na primeira vez.
workflows="$(docker compose exec -T n8n n8n list:workflow --onlyId || true)"
if ! printf '%s\n' "$workflows" | grep -qx 'g6Rastreamento01'; then
  docker compose exec -T n8n n8n import:workflow --input=/import/rastreamento.json
  docker compose exec -T n8n n8n publish:workflow --id=g6Rastreamento01
  docker compose restart n8n
fi

# 5. Conta local do n8n (se ainda nao existir dono cadastrado).
owner_password="$(grep '^N8N_OWNER_PASSWORD=' .env | cut -d= -f2-)"
for i in $(seq 1 45); do
  if settings="$(curl -fsS http://127.0.0.1:5679/rest/settings 2>/dev/null)"; then
    need="$(printf '%s' "$settings" | python3 -c 'import sys,json; print(json.load(sys.stdin)["data"]["userManagement"]["showSetupOnFirstLoad"])' 2>/dev/null || true)"
    if [ "$need" = "True" ]; then
      body="$(N8N_PW="$owner_password" python3 -c 'import json,os; print(json.dumps({"email":"grupo6@example.test","firstName":"Grupo","lastName":"Seis","password":os.environ["N8N_PW"]}))')"
      curl -fsS -X POST -H 'Content-Type: application/json' -d "$body" http://127.0.0.1:5679/rest/owner/setup >/dev/null
    fi
    break
  fi
  if [ "$i" = 45 ]; then echo "Abra o n8n e crie a conta local se for solicitada." >&2; fi
  sleep 2
done

cat <<'MSG'

Pronto. No Codespaces, abra a aba PORTAS e clique no globo ao lado de cada porta:
  8090  Sistema (cliente web GraphQL)  -> acrescente /graphql para o GraphiQL
  8091  Segundo sistema (acrescente /docs)
  15673 RabbitMQ Management (usuario logistica, senha RABBIT_PASSWORD do .env)
  5679  n8n (grupo6@example.test, senha N8N_OWNER_PASSWORD do .env)

Preparar o seu cenario do video:
  docker compose exec -T api python -m scripts.preparar_video lucas
Testes:
  docker compose exec -T api python -m scripts.testar
Parar sem perder dados:  docker compose stop   (nunca use down -v)
Senhas ficam no arquivo .env: nao mostre no video.
MSG
