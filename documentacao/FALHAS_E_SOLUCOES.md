# Falhas tratadas e limites

## O que foi verificado

Resultados completos em `evidencias/testes-ponta-a-ponta.json` e `evidencias/recuperacao-n8n.json`.

- **Entrada de cliente inválida ou duplicada:** rejeitada pelo resolver/constraint; nenhuma segunda linha é criada.
- **Cliente inexistente e código de encomenda repetido:** validação e unicidade no banco.
- **Mensagem fora do contrato:** tradutor rejeita e envia motivo/conteúdo para `logistica.rejeitados`.
- **n8n indisponível:** consumidor não dá ACK de sucesso; usa nack/requeue e tenta novamente. Teste para somente o serviço n8n, observa o evento aguardando e comprova retomada após start.
- **Mensagem reentregue:** UUID do evento é a chave do histórico e do registro externo; não cria histórico duplicado.
- **Callback sem token ou com campos divergentes:** recusado; um token válido não autoriza alterar arbitrariamente os dados de outro evento.
- **Falha depois de a outbox ser gravada:** o produtor busca eventos ainda não publicados. Se houver confirmação do broker mas a gravação da marca publicado falhar, pode reenviar; a idempotência cobre a repetição.
- **Falha entre as duas bases:** não há commit distribuído. O consumidor só conclui após a resposta do segundo sistema via n8n. Callback/histórico e registro externo são repetíveis pelo UUID; o evento intermediário REGISTRADO pode voltar a ser processado até completar a resposta.

## Cuidados operacionais

Não apagar o `.env` com volumes existentes: as senhas do banco e a chave de criptografia do n8n precisam continuar correspondendo aos volumes. `parar.ps1` preserva tudo. O `.env` não é distribuído no ZIP; cada instalação nova gera seus próprios valores.

Se aparecer PENDENTE por muito tempo, consulte produtor e RabbitMQ. Se aparecer PUBLICADO, confira o tradutor e a fila original. Se aparecer TRADUZIDO ou REGISTRADO, confira consumidor, n8n e API de rastreamento. Uma operação concluída aparece em `historico` e no banco `rastreamento`, com o mesmo UUID.

O n8n deve estar Published. No funcionamento normal não é necessário executar manualmente o workflow de teste. Se a interface do n8n mostrar um aviso sobre Python runner, este workflow usa JavaScript; o processamento executado pode ser conferido em Executions. Não há nó Python no fluxo.

O projeto local não implementa autenticação por operador nem monitoramento de produção. Após falhas transitórias, faz tentativas com pausa de cinco segundos; não há limite automático de tentativas nem painel de reprocessamento dos rejeitados. Mensagem inválida vai à fila de inspeção, enquanto erro transitório fica aguardando recuperação. O objetivo é a demonstração acadêmica local.

## Dificuldade encontrada durante a implementação

A instalação inicialmente resolveu graphql-core 3.3.2, incompatível com Strawberry 0.287.3. O erro de importação foi corrigido fixando graphql-core 3.2.6 e exportando todas as dependências no lockfile testado. O build agora usa esse lockfile. A versão do n8n também está fixada em 3.4.5, a versão efetivamente executada neste ambiente.
