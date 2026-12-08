$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
# Preserva banco, mensagens e workflows.
docker compose stop
