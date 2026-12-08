param([ValidateSet('ricardo','lucas','david','maria')][string]$Integrante='ricardo')
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
docker compose exec -T api python -m scripts.preparar_video $Integrante
if ($LASTEXITCODE -ne 0) { throw 'Não foi possível preparar o cenário. Inicie o projeto antes.' }
