$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
function Gql($query, $variables) {
    $body=@{query=$query;variables=$variables}|ConvertTo-Json -Depth 10
    $r=Invoke-RestMethod 'http://127.0.0.1:8090/graphql' -Method Post -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($body))
    if ($r.errors) { throw $r.errors[0].message }
    return $r.data
}
$suffix=[guid]::NewGuid().ToString('N').Substring(0,8)
$client=Gql 'mutation($email:String!){cadastrarCliente(nome:"Teste recuperação",email:$email){id}}' @{email="recuperacao-$suffix@example.test"}
$code="G6-RECUP-$($suffix.ToUpper())"
$null=Gql 'mutation($id:Int!,$codigo:String!){registrarEncomenda(clienteId:$id,codigo:$codigo,descricao:"Teste indisponibilidade n8n",destino:"Goiânia - GO"){id}}' @{id=$client.cadastrarCliente.id;codigo=$code}
try {
    docker compose stop n8n
    if ($LASTEXITCODE -ne 0) { throw 'Não foi possível parar o n8n.' }
    $move=Gql 'mutation($codigo:String!){movimentarEncomenda(codigo:$codigo,situacao:"EM_TRANSITO",cidade:"Goiânia",uf:"GO"){id}}' @{codigo=$code}
    Start-Sleep -Seconds 8
    $query='query{eventos(limite:100){id etapa publicado}}'
    $before=(Gql $query @{}).eventos | Where-Object id -eq $move.movimentarEncomenda.id
    if (-not $before.publicado -or $before.etapa -eq 'CONCLUIDO') { throw 'Estado durante indisponibilidade inesperado.' }
    Write-Host 'OK: n8n indisponível; mensagem publicada aguarda reentrega, sem sucesso falso.'
} finally { docker compose start n8n }
$finished=$false
for ($i=0; $i -lt 60; $i++) {
    Start-Sleep -Seconds 2
    $after=(Gql $query @{}).eventos | Where-Object id -eq $move.movimentarEncomenda.id
    if ($after.etapa -eq 'CONCLUIDO') { $finished=$true;break }
}
if (-not $finished) { throw 'Não recuperou após reiniciar o n8n.' }
$records=Invoke-RestMethod "http://127.0.0.1:8091/api/rastreamentos/$code"
if (@($records).Count -ne 1) { throw 'Quantidade inesperada de registros no segundo sistema.' }
New-Item -ItemType Directory -Force evidencias | Out-Null
@{codigo=$code;evento=$move.movimentarEncomenda.id;antes=$before;depois=$after;registros_no_segundo_sistema=@($records).Count;ok=$true} |
    ConvertTo-Json -Depth 10 | Set-Content evidencias/recuperacao-n8n.json -Encoding UTF8
Write-Host 'OK: fluxo recuperado após reinício do n8n; um registro no segundo sistema.'
