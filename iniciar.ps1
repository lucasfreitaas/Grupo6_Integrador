$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Comando Docker falhou. Confira a mensagem acima." } }
if (-not (Test-Path -LiteralPath '.env')) {
    $values = @('DB_PASSWORD','RABBIT_PASSWORD','INTERNAL_TOKEN','N8N_ENCRYPTION_KEY','N8N_OWNER_PASSWORD')
    $lines = foreach ($key in $values) {
        $bytes = New-Object byte[] 24
        [System.Security.Cryptography.RandomNumberGenerator]::Create().GetBytes($bytes)
        $value = -join ($bytes | ForEach-Object { $_.ToString('x2') })
        if ($key -eq 'N8N_OWNER_PASSWORD') { $value = 'G6a!' + $value }
        "$key=$value"
    }
    [IO.File]::WriteAllLines((Join-Path $PSScriptRoot '.env'), $lines)
}
docker info --format '{{.ServerVersion}}' | Out-Null
Check-Exit
docker compose up -d --build
Check-Exit
Write-Host 'Aguardando a aplicação e o n8n...'
$ready = $false
for ($i=0; $i -lt 90; $i++) {
    try {
        $null = Invoke-RestMethod 'http://127.0.0.1:8090/health' -TimeoutSec 3
        $null = Invoke-RestMethod 'http://127.0.0.1:8091/health' -TimeoutSec 3
        $null = Invoke-WebRequest 'http://127.0.0.1:5679/healthz' -TimeoutSec 3
        $ready = $true
        break
    } catch { Start-Sleep -Seconds 2 }
}
if (-not $ready) { throw 'Serviços não ficaram prontos. Execute docker compose logs --tail 80.' }
# Importar somente na primeira instalação. Reimportar a cada início apagaria a edição feita na interface.
$workflow = docker compose exec -T n8n n8n list:workflow --onlyId
Check-Exit
if ($workflow -notcontains 'g6Rastreamento01') {
    docker compose exec -T n8n n8n import:workflow --input=/import/rastreamento.json
    Check-Exit
    docker compose exec -T n8n n8n publish:workflow --id=g6Rastreamento01
    Check-Exit
    docker compose restart n8n
    Check-Exit
}
# Conta local de demonstração. Se já houver dono cadastrado, preservar a conta existente.
$config = @{}
Get-Content '.env' | ForEach-Object { if ($_ -match '^([^#=]+)=(.*)$') { $config[$matches[1]]=$matches[2] } }
for ($i=0; $i -lt 45; $i++) {
    try {
        $settings = Invoke-RestMethod 'http://127.0.0.1:5679/rest/settings' -TimeoutSec 3
        if ($settings.data.userManagement.showSetupOnFirstLoad) {
            $body = @{email='grupo6@example.test';firstName='Grupo';lastName='Seis';password=$config['N8N_OWNER_PASSWORD']} | ConvertTo-Json
            $null = Invoke-RestMethod 'http://127.0.0.1:5679/rest/owner/setup' -Method Post -ContentType 'application/json' -Body $body
        }
        break
    } catch { if ($i -eq 44) { Write-Warning 'Abra o n8n e crie a conta local se for solicitada.' }; Start-Sleep -Seconds 2 }
}
Write-Host ''
Write-Host 'Sistema: http://127.0.0.1:8090'
Write-Host 'GraphQL: http://127.0.0.1:8090/graphql'
Write-Host 'Segundo sistema (rastreamento): http://127.0.0.1:8091/docs'
Write-Host 'RabbitMQ: http://127.0.0.1:15673 (usuário logistica)'
Write-Host 'n8n: http://127.0.0.1:5679 (e-mail grupo6@example.test)'
Write-Host 'Senhas locais: arquivo .env; não inclua esse arquivo na entrega nem no vídeo.'
