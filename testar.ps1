$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
docker compose exec -T api python -m scripts.testar
if ($LASTEXITCODE -ne 0) { throw 'Falha no teste real. Consulte os logs dos serviços.' }
New-Item -ItemType Directory -Force 'evidencias' | Out-Null
docker compose cp api:/tmp/evidencias-integrador.json ./evidencias/testes-ponta-a-ponta.json
if ($LASTEXITCODE -ne 0) { throw 'Falha ao copiar evidências.' }
Write-Host 'Evidências salvas em evidencias/testes-ponta-a-ponta.json'
