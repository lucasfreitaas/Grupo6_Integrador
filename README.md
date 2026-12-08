# Grupo 6 - Logística e rastreamento de entregas

Versão para o **Trabalho Prático Integrador**, com GraphQL, RabbitMQ e n8n.
Esta pasta é independente do Financeiro das etapas anteriores. Não usa os tokens, túneis ou bancos dos grupos 1 e 4.

Integrantes: Ricardo Gabriel, Lucas Freitas, David Oliveira e Maria Eduarda.

## O que o sistema faz

Cadastra clientes e encomendas, consulta encomendas por cliente e atualiza o rastreamento de uma entrega por um fluxo assíncrono real. O cliente web executa Queries e Mutations GraphQL por HTTP. O servidor Python grava uma movimentação na outbox. O produtor a publica no RabbitMQ. Outro processo traduz a mensagem e a publica na fila do consumidor. O consumidor chama o n8n, que valida e transforma os dados e os registra **em um segundo sistema**, com sua própria API REST e base `rastreamento`. Esse segundo sistema confirma o evento no GraphQL; o consumidor só conclui o fluxo após a resposta da automação.

```text
Cliente web -> servidor GraphQL -> PostgreSQL/logistica (outbox)
 -> produtor -> RabbitMQ/originais -> Message Translator
 -> RabbitMQ/traduzidos -> consumidor -> webhook n8n
 -> validar/transformar -> API do sistema de rastreamento
 -> PostgreSQL/rastreamento + callback GraphQL
 -> histórico e situação da encomenda -> consulta do cliente web
```

Não há uma transação distribuída entre os dois bancos. Reentrega e idempotência permitem recuperar falhas intermediárias. O evento só fica CONCLUIDO após a automação retornar. O registro no rastreamento e o histórico usam o UUID do evento como chave para não duplicar.

## Instalar e iniciar no Windows

1. Instale o Docker Desktop pelo site oficial, habilite o WSL 2 se solicitado e reinicie o PC. Não é necessário instalar Python ou PostgreSQL fora do Docker.
2. Abra o Docker Desktop e aguarde o mecanismo Linux ficar pronto. Tenha internet para baixar as imagens e bibliotecas na primeira instalação; reserve espaço em disco para as imagens.
3. Extraia o ZIP em uma pasta local. Abra a pasta `projeto` (ou `integrador_logistica`, no repositório) que contém `iniciar.bat`.
4. Dê dois cliques em `iniciar.bat`. Alternativa no PowerShell aberto nessa pasta:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar.ps1
```

5. Aguarde a construção das imagens e a mensagem com os endereços. O script cria `.env` com senhas aleatórias locais, inicia os oito serviços, importa e publica o workflow e configura a conta local do n8n. Em novas execuções preserva banco, conta e workflow.
6. Abra o sistema e envie uma movimentação. Espere aparecer `CONCLUIDO` em Integração. O n8n também deve mostrar uma execução bem-sucedida.

| Componente | Endereço no navegador |
|---|---|
| Cliente web GraphQL | http://127.0.0.1:8090 |
| GraphiQL, editor de Queries/Mutations | http://127.0.0.1:8090/graphql |
| Segundo sistema, Swagger REST | http://127.0.0.1:8091/docs |
| RabbitMQ Management | http://127.0.0.1:15673 |
| n8n | http://127.0.0.1:5679 |

RabbitMQ: usuário `logistica`, senha `RABBIT_PASSWORD` do `.env`.
n8n: e-mail `grupo6@example.test`, senha `N8N_OWNER_PASSWORD` do `.env`. Se a criação automática da conta não estiver disponível, faça o cadastro local solicitado na tela e guarde a senha escolhida. Essa conta não é a senha do PostgreSQL.
Não mostre `.env` no vídeo nem o inclua na entrega. As portas são publicadas apenas em `127.0.0.1`, para demonstração local. Não há necessidade de Cloudflare ou da mesma rede entre integrantes.

Depois de reiniciar o computador: abra o Docker Desktop e execute `iniciar.bat` novamente. Para parar sem apagar dados: `powershell -File .\parar.ps1`. Não execute `docker compose down -v`: isso remove os volumes deste projeto.

## Tecnologias e portas

Python 3.12, FastAPI, Strawberry GraphQL, psycopg, Pika, HTTPX; HTML/CSS/JavaScript no cliente; PostgreSQL 17; RabbitMQ Management; n8n 3.4.5; Docker Compose. JavaScript também é usado no nó Code do n8n. As bibliotecas resolvidas estão em `requirements-lock.txt`; imagens e versões verificadas estão em `documentacao/versoes.json`.

O PostgreSQL fica em `127.0.0.1:55433`, usuário `logistica`, senha `DB_PASSWORD` do `.env`, bancos **logistica** e **rastreamento**. A comunicação interna usa nomes dos serviços Docker, não localhost. RabbitMQ: AMQP 5673 no host / 5672 na rede Docker. Cada banco tem seu próprio conjunto de tabelas; nenhum dado do Financeiro foi migrado ou apagado.

## GraphQL: servidor e cliente

Contrato exportado: `documentacao/schema.graphql`. Exemplos prontos: `documentacao/operacoes.graphql`.
Queries: `clientes`, `encomendas(clienteId)`, `eventos(limite)`, `historico(codigo)`.
Mutations públicas locais: `cadastrarCliente`, `registrarEncomenda`, `movimentarEncomenda`.
Mutation interna: `confirmarRastreamento`, protegida pelo header `X-Integration-Token` e pela correspondência exata com o evento traduzido.

O cliente em `app/static/app.js` usa `fetch('/graphql', {method:'POST', ...})`. Exibe a última requisição e sua resposta para comprovar a interação cliente-servidor. Atualiza os resultados a cada três segundos sem substituir a última operação explícita do usuário. Uma resposta GraphQL pode ter HTTP 200 e conter `errors`; o cliente verifica esse campo.

Validações: nome, e-mail, código único, cliente existente, situação permitida, cidade/UF, data com fuso e impedimento de voltar a uma etapa anterior. Só uma movimentação por encomenda pode ficar em processamento. Use um cenário novo se a encomenda já estiver entregue.

## RabbitMQ e EIP Message Translator

Filas duráveis, criadas automaticamente pelos workers:
- `logistica.movimentos.originais`: contrato da transportadora.
- `logistica.movimentos.traduzidos`: contrato canônico do consumidor.
- `logistica.rejeitados`: mensagens com formato inválido, para inspeção.

O EIP atribuído ao grupo é **Message Translator**. A fila de rejeitados é apenas tratamento adicional.

| Original | Tradução |
|---|---|
| `evento_id` | `eventId` |
| `codigo_rastreio` | `trackingCode`, em maiúsculas |
| `situacao: EM_TRANSITO` | `status: IN_TRANSIT` |
| `situacao: SAIU_PARA_ENTREGA` | `status: OUT_FOR_DELIVERY` |
| `situacao: ENTREGUE` | `status: DELIVERED` |
| `cidade`, `uf` separados | `location: {city, state}`, UF em maiúsculas |
| `ocorrido_em` | `occurredAt`, normalizado em UTC |

O produtor usa outbox transacional e publisher confirms. Mensagens são persistentes. Os consumidores usam ack manual e prefetch 1. Falha transitória gera nack/requeue e nova conexão após cinco segundos. Formato inválido vai para a fila de rejeitados. Não se promete entrega exatamente uma vez: é entrega com possibilidade de repetição, com efeitos idempotentes pelo UUID.

## n8n e o segundo sistema

Arquivo importável: `n8n/rastreamento.json`, workflow `G6 - Registrar rastreamento integrado`.
Quatro nós reais: **Receber rastreamento** (Webhook) -> **Validar e transformar** (Code) -> **Registrar em outro sistema** (HTTP Request) -> **Responder ao consumidor** (Respond to Webhook).
O Code valida o token interno, formato e status; une cidade e UF em `local` e marca `origem: n8n`. O HTTP Request envia POST à API `rastreamento:8091/api/rastreamentos`. Esse serviço tem banco próprio e callback para sincronizar a situação no sistema de logística.

Entre no n8n, abra o workflow e a aba **Executions/Execuções**, envie uma movimentação pela interface e abra a execução mais recente. Inspecione entrada e saída do Code e a resposta do HTTP Request. Use a URL de produção `/webhook/rastreamento-g6`, com workflow publicado. Não precisa clicar “Listen for test event” para o fluxo normal funcionar.

Se editar o JSON e quiser reimportar intencionalmente:
```powershell
docker compose exec -T n8n n8n import:workflow --input=/import/rastreamento.json
docker compose exec -T n8n n8n publish:workflow --id=g6Rastreamento01
docker compose restart n8n
```
Importar substitui a definição do workflow com esse ID; exporte suas edições antes. Credenciais são lidas do ambiente local e não estão no JSON. O acesso ao ambiente foi habilitado exclusivamente para o workflow local usar o token interno; não exponha este ambiente na internet.

## Testes e evidências reais

```powershell
powershell -ExecutionPolicy Bypass -File .\testar.ps1
powershell -ExecutionPolicy Bypass -File .\testar-recuperacao.ps1
```
O primeiro cria dados novos `TESTE` e verifica o fluxo real, entradas inválidas, repetição e isolamento do callback. O segundo para **somente o n8n deste projeto**, publica uma movimentação, verifica que ela não é concluída indevidamente e reinicia o n8n em `finally`, aguardando a recuperação. Não execute o segundo durante a gravação de outro integrante na mesma máquina.
Resultados em `evidencias/`. A pasta também contém o registro das versões e capturas reais quando incluídas na distribuição. Os testes não consultam nem alteram o Financeiro.

Logs em tempo real:
```powershell
docker compose logs --tail 40 produtor tradutor consumidor
docker compose logs -f consumidor n8n rastreamento
docker compose exec rabbitmq rabbitmqctl list_queues name messages_ready messages_unacknowledged consumers
```
Os logs incluem UUID e transformação, sem tokens. Fila vazia com consumidores ativos pode significar que a mensagem já foi processada; mostre o histórico do evento e o resultado no n8n. Para visualizar mensagem acumulada, David pode parar só o tradutor, publicar uma movimentação e consultar a fila; sempre reiniciá-lo ao terminar.

## Mapa do código

| Arquivo | Responsabilidade |
|---|---|
| `app/main.py` | Tipos, Queries, Mutations, validações, callback e UI |
| `app/static/app.js` | Cliente GraphQL por HTTP, formulários e acompanhamento |
| `app/static/index.html`, `app.css` | Estrutura e aparência da interface |
| `app/db.py` | Conexão transacional ao banco da logística |
| `app/translator.py` | Conversão entre os dois contratos de mensagem |
| `app/workers.py` | Produtor/outbox, tradutor e consumidor RabbitMQ |
| `app/rastreamento.py` | Segundo sistema, API REST e banco de rastreamento |
| `sql/01_logistica.sql`, `02_rastreamento.sql` | Criação das duas bases, tabelas e dados iniciais |
| `n8n/rastreamento.json` | Workflow exportado, quatro nós |
| `scripts/testar.py`, `testar-recuperacao.ps1` | Testes reais reproduzíveis |
| `compose.yaml`, `Dockerfile`, `iniciar.ps1` | Instalação, serviços e inicialização |

## Gravação independente dos integrantes

Cada pessoa recebe o mesmo ZIP, inicia o stack no próprio PC e prepara seus dados **antes de gravar**:
```powershell
powershell -ExecutionPolicy Bypass -File .\preparar-video.ps1 -Integrante ricardo
powershell -ExecutionPolicy Bypass -File .\preparar-video.ps1 -Integrante lucas
powershell -ExecutionPolicy Bypass -File .\preparar-video.ps1 -Integrante david
powershell -ExecutionPolicy Bypass -File .\preparar-video.ps1 -Integrante maria
```
Cada pessoa executa somente a linha correspondente ao seu nome. O script cria cliente e encomenda novos e mostra o código para usar. Não depende de dados gerados por outro integrante e não apaga registros. As gravações são demonstrações locais independentes do mesmo fluxo; não apresentem os quatro códigos como uma única transação compartilhada.

Roteiro e falas em `documentacao/ROTEIRO_VIDEO.md`, PDF geral e quatro PDFs individuais na pasta de documentação da entrega. Ricardo fica com introdução e interface; Lucas com GraphQL; David com RabbitMQ e tradução; Maria com n8n e resultado. Todos devem ajustar a fala de contribuição para descrever o que efetivamente desenvolveram, revisaram ou testaram. A divisão do roteiro não prova autoria.

## Entrega

O enunciado pede código, configurações, README e vídeo com participação dos quatro, operações e resultados reais. Não basta mostrar slides ou código estático. Não define duração nem exige simultaneidade; sugerimos 12 a 16 minutos no total. Criar uma pasta **Grupo 6** no Drive informado pelo professor e enviar os arquivos e o vídeo final até **09/12/2026 às 23h59**. O vídeo precisa ser gravado pelo grupo; ele não está incluído no pacote de código.

Limites desta versão: demonstração local; cadastro e consultas GraphQL públicas no localhost; callback autenticado; sem autorização por usuário, transportadoras reais ou implantação pública. Não é um sistema de produção. A automação comprova integração entre aplicações do próprio grupo, sem depender dos antigos contratos REST externos.
