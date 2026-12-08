# Conferência do enunciado - Grupo 6

Fonte: TRABALHO PRÁTICO INTEGRADOR.pdf recebido em 07/12/2026, especialmente cenário Grupo 6, itens 3 e 6 e local/prazo no item 8.

| Exigência | Implementação | Evidência reproduzível |
|---|---|---|
| Cadastrar clientes | Mutation cadastrarCliente + formulário | Cliente retornado e consultado |
| Registrar encomendas | Mutation registrarEncomenda + formulário | Encomenda vinculada ao cliente |
| Consultar por cliente | Query encomendas(clienteId) + filtro | Só registros do cliente selecionado |
| Atualizar situação | Mutation movimentarEncomenda e confirmação assíncrona | Situação e histórico após fluxo |
| Servidor e cliente GraphQL | Strawberry/FastAPI e app.js/fetch | Requisição/resposta na interface e editor |
| Pelo menos duas Queries | clientes, encomendas, eventos, historico | Exemplos no arquivo operacoes.graphql |
| Pelo menos duas Mutations | cadastrarCliente, registrarEncomenda, movimentarEncomenda | Exemplo de cadastro e movimentação |
| Validar entradas | Resolvers, constraints e validação do contrato | Testes de entrada inválida e duplicação |
| Publicar e consumir RabbitMQ | Três processos Python, duas filas de movimentações | Logs e RabbitMQ Management |
| EIP Message Translator | translator.py, transformação estrutural e de valores | JSON original/traduzido, mesmo UUID |
| n8n >=3 nós | Quatro nós exportados em JSON | Workflow publicado e execuções Succeeded |
| n8n transforma e registra em outro sistema | Code + POST para app/rastreamento.py | API 8091 e base rastreamento |
| Três mecanismos num fluxo único | GraphQL -> Rabbit -> n8n -> rastreamento -> callback | Teste real ponta a ponta |
| Código e arquivos de execução | app/, Dockerfile, compose e scripts | Projeto no pacote |
| Schema, SQL e workflow exportado | documentacao/schema.graphql, sql/, n8n/rastreamento.json | Arquivos no pacote |
| README e integrantes | README.md | Instalação, tecnologias, fluxo e equipe |
| Vídeo com todos e contribuições | Roteiro geral e quatro partes independentes | PENDENTE: grupo deve gravar, editar e incluir vídeo |

Os testes e capturas do pacote são reais, feitos no ambiente local. Não demonstram autoria individual nem substituem a participação dos quatro no vídeo. O Financeiro permanece na pasta anterior, fora desta entrega.

## Pontos para explicar corretamente

- “Outro sistema” é a aplicação de rastreamento na porta 8091, com banco `rastreamento`, não somente outra tela do cliente.
- GraphQL e RabbitMQ não são substitutos: GraphQL recebe consultas/alterações e RabbitMQ desacopla a propagação da movimentação.
- O tradutor converte nomes, status, localização e fuso de data. Não é mera cópia de mensagem.
- O n8n participa obrigatoriamente do caminho; se estiver fora, o evento aguarda recuperação. A interface não conclui a entrega por conta própria.
- ACK e publisher confirms tratam etapas distintas. Há possibilidade de reentrega; o UUID é a chave de idempotência.
- A base da logística e a do rastreamento não compartilham tabelas de negócio; a integração entre as aplicações usa HTTP.
- O vídeo deve mostrar resultados reais, não só slides ou leitura do código. A contribuição de cada membro deve ser descrita de maneira verdadeira.
- O Drive informado pelo professor deve conter pasta Grupo 6. Prazo: 09/12/2026 às 23h59. Não é a antiga entrega por Classroom do trabalho REST.
