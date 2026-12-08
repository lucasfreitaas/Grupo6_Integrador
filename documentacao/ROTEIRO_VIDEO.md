# Roteiros individuais de gravação

Ricardo Gabriel

Clipe 1 | Introdução e interface | Cerca de 2 a 3 minutos

Preparação

powershell -ExecutionPolicy Bypass -File .\preparar-video.ps1 -Integrante ricardo

Anote seu cliente e código. Abra a interface, filtre seu cliente e deixe a página no início. Não precisa abrir terminal ou explicar detalhes de código durante esta parte.

Abertura: câmera ou nome na tela

“Olá, professor. Eu sou Ricardo Gabriel e este é o trabalho do Grupo 6, formado também por Lucas Freitas, David Oliveira e Maria Eduarda. Desenvolvemos um sistema de logística e rastreamento de entregas, integrando GraphQL, RabbitMQ e n8n.”

Acrescente uma frase verdadeira: “Minha contribuição no trabalho foi [o que você efetivamente fez]. Nesta apresentação, vou mostrar a finalidade e a interface.”

Mostre a tela principal

“O sistema permite cadastrar clientes, registrar encomendas e acompanhar a situação de cada entrega. Nesta lista aparecem o código de rastreio, a descrição, o destino e a situação atual.”

Ação: clique no filtro Cliente, escolha seu cliente e mostre a encomenda criada para sua gravação. Aguarde a tabela atualizar.

“Ao selecionar um cliente, a interface consulta o servidor e mostra apenas as encomendas dele. Essa consulta usa GraphQL.”

Mostre os formulários

Ação: vá até Cadastros e aponte os campos de cliente e encomenda; não precisa preencher tudo. Depois, mostre Registrar movimentação.

“Aqui cadastramos o cliente e vinculamos a encomenda a ele. Neste formulário registramos uma movimentação, como Em trânsito, Saiu para entrega ou Entregue. O processamento acontece pela integração e a situação é atualizada depois da confirmação.”

Ricardo: como encerrar sua parte

Demonstração simples, sem depender de outro clipe

Na sua encomenda nova, selecione Em trânsito, cidade Goiânia e UF GO. Clique em Enviar movimentação. Vá até Integração e espere CONCLUIDO. Volte para a tabela e mostre Em trânsito. Se preferir, ensaie uma vez antes com outro cenário.

“Vou enviar uma movimentação desta encomenda. O sistema recebe a solicitação e processa a mensagem. Agora o evento aparece como concluído, e a entrega foi atualizada para Em trânsito.”

Não é necessário explicar os três mecanismos em detalhes: Lucas, David e Maria vão demonstrar cada parte em suas próprias cópias locais.

Fala de transição

“Nas próximas partes, vamos mostrar as consultas e alterações com GraphQL, a publicação e a tradução das mensagens no RabbitMQ e a automação no n8n. Cada integrante gravou uma demonstração local independente do mesmo projeto.”

Sua lista para conferir antes de enviar o clipe

Você disse seu nome e sua contribuição real; explicou o tema de logística; mostrou a tabela e o filtro; apontou os cadastros; enviou uma movimentação; mostrou CONCLUIDO e a nova situação. Não precisa mostrar instalação, senhas ou o banco nesta parte.

Referência real da interface. Os nomes, códigos e quantidade de registros no seu computador podem ser diferentes.

Nome do vídeo: 01_Ricardo_Gabriel.mp4

---

Lucas Freitas

Clipe 2 | Cliente e servidor GraphQL | Cerca de 3 a 4 minutos

Preparação

powershell -ExecutionPolicy Bypass -File .\preparar-video.ps1 -Integrante lucas

Abra a interface e o editor /graphql em abas diferentes. Deixe documentacao/operacoes.graphql aberto para copiar. Use seus próprios IDs e códigos, não os de outro integrante.

“Eu sou Lucas Freitas. Minha contribuição foi [descreva sua participação real]. Vou demonstrar o cliente e o servidor GraphQL, usados para consultar e alterar os dados da logística.”

Comprove o cliente GraphQL

Ação: na interface, selecione seu cliente no filtro. Mostre “Última operação GraphQL do cliente”: query, variables e resposta JSON.

“A interface é o cliente. Ela envia uma Query por HTTP ao endpoint GraphQL do servidor Python e apresenta os campos retornados. O filtro passa o ID do cliente como variável.”

Execute duas Queries no editor

Abra http://127.0.0.1:8090/graphql. Cole uma operação por vez e clique no botão de executar. Na segunda, substitua 1 pelo ID do seu cliente.

query { clientes { id nome email } }

query {
 encomendas(clienteId: 1) { codigo descricao status }
}

“Query é usada para consultar. Na primeira operação busco clientes; na segunda, apenas as encomendas de um cliente. Eu escolho os campos necessários na própria consulta.”

Mostre a resposta ao lado de cada operação. Se houver várias operações no editor, selecione a operação correta no botão de execução ou apague a anterior.

Lucas: alterações e validação

Execute duas Mutations e mostre os retornos

Use um e-mail e um código inéditos. Se já usou os exemplos no ensaio, troque o sufixo 01 para 02. Copie o ID retornado por cadastrarCliente para clienteId da próxima operação.

mutation {
 cadastrarCliente(nome: "Cliente Vídeo Lucas",
 email: "lucas-video-01@example.test") { id nome }
}

mutation {
 registrarEncomenda(clienteId: 1,
 codigo: "G6-LUCAS-VIDEO-01",
 descricao: "Livros", destino: "Goiânia - GO") {
 id codigo status
 }
}

“Mutation representa uma alteração. Primeiro cadastro o cliente, depois registro uma encomenda vinculada ao ID retornado. O servidor valida os dados e grava no PostgreSQL.”

Ação: execute novamente a Query de encomendas com esse cliente e mostre a encomenda nova. Volte à interface e atualize para mostrar o mesmo registro.

Provoque uma validação controlada

mutation {
 cadastrarCliente(nome: "A", email: "invalido") { id }
}

“Esta entrada é inválida e o servidor retorna errors. Um HTTP 200 no GraphQL não garante sucesso da operação; também precisamos verificar o campo de erros. O cadastro inválido não é gravado.”

Código e fechamento

Mostre brevemente app/main.py, classes Query e Mutation, e app/static/app.js, função gql com fetch. Volte ao resultado em execução; evite gastar o clipe lendo o arquivo inteiro.

“Essas operações conectam a interface ao servidor. Quando registramos uma movimentação, o servidor também cria o evento que será publicado no RabbitMQ, tema da próxima demonstração.”

Nome do vídeo: 02_Lucas_Freitas.mp4

---

David Oliveira

Clipe 3 | RabbitMQ e Message Translator | Cerca de 3 a 4 minutos

Preparação

powershell -ExecutionPolicy Bypass -File .\preparar-video.ps1 -Integrante david

Use sua encomenda nova. Entre no RabbitMQ em :15673 antes de gravar. Abra Queues and Streams/Filas. Tenha a interface na área Integração e um PowerShell na pasta do projeto.

“Eu sou David Oliveira. Minha contribuição foi [descreva sua participação real]. Vou mostrar a publicação e o consumo no RabbitMQ e o padrão Message Translator, que adapta a mensagem da transportadora para o formato esperado pelo consumidor.”

Faça a mensagem ficar visível na fila

Pare temporariamente apenas o tradutor. O produtor continua rodando. Não pare o RabbitMQ nem os outros projetos Docker.

docker compose stop tradutor

Ação: na interface, envie Em trânsito com a sua encomenda, cidade Goiânia e UF go. Espere alguns segundos. No RabbitMQ, atualize a página e mostre a fila logistica.movimentos.originais com mensagem Ready. Alternativa no terminal:

docker compose exec rabbitmq rabbitmqctl list_queues name messages_ready messages_unacknowledged consumers

“O produtor publicou a movimentação na fila original. Como pausei o tradutor, a mensagem aguarda processamento. Isso mostra que o envio e o consumo são etapas separadas.”

Se consultar a mensagem pelo painel, use a opção de reenfileirar após leitura, como Ack mode = Nack message requeue true. Não remova a mensagem. Também é possível mostrar o JSON original pela interface, abrindo seu evento.

Retome o processamento

docker compose start tradutor

Aguarde CONCLUIDO e mostre a fila esvaziar. Isso só é evidência de sucesso junto com o evento concluído, a execução do n8n e o registro final. Ao terminar, confirme que o tradutor está rodando.

David: mostre a tradução real

Compare o antes e o depois

Na interface, vá a Integração e abra o evento da sua encomenda. Mostre os dois JSONs lado a lado, com o mesmo evento_id/eventId. Não use o evento de outro vídeo como se fosse o seu.

“No formato original temos codigo_rastreio, situacao, cidade e uf. O tradutor converte para trackingCode, status e o objeto location. Além de mudar os nomes, ele transforma EM_TRANSITO em IN_TRANSIT, normaliza a UF e a data. O identificador do evento é mantido para rastrear o mesmo processamento.”

Referência real da comparação. Na sua gravação, mostre o evento criado no seu computador.

Aponte o código e os logs

docker compose logs --tail 20 produtor tradutor consumidor

Mostre as linhas PUBLICADO, MESSAGE_TRANSLATOR e CONSUMIDO com o UUID do seu evento. Abra app/translator.py e aponte o mapa STATUS e a construção de location.

“Usamos filas duráveis, mensagens persistentes e confirmação manual. Falhas temporárias permitem reentrega; o UUID evita duplicar o histórico. O padrão principal do Grupo 6 é Message Translator. Depois da tradução, o consumidor chama o n8n para continuar o mesmo processo.”

Nome do vídeo: 03_David_Oliveira.mp4

---

Maria Eduarda

Clipe 4 | n8n, segundo sistema e encerramento | Cerca de 3 a 4 minutos

Preparação

powershell -ExecutionPolicy Bypass -File .\preparar-video.ps1 -Integrante maria

Abra sua interface, entre no n8n em :5679 e abra o workflow G6 - Registrar rastreamento integrado. Deixe também http://127.0.0.1:8091/docs aberto. Use sua encomenda nova.

“Eu sou Maria Eduarda. Minha contribuição foi [descreva sua participação real]. Vou demonstrar a automação no n8n e o registro da movimentação no segundo sistema de rastreamento.”

Explique os quatro nós com o workflow aberto

“O primeiro nó recebe o rastreamento pelo webhook. O segundo valida e transforma os dados, juntando cidade e UF no campo local. O terceiro faz um POST na API do outro sistema. O quarto devolve o resultado ao consumidor da fila.”

Mostre o workflow como Published/Publicado. Não precisa clicar Execute ou Listen for test event: o consumidor usa o webhook de produção do workflow publicado.

Gere uma execução nova ao vivo

Na interface, escolha sua encomenda e envie Em trânsito, cidade Goiânia, UF GO. Volte ao n8n, abra Executions/Execuções e selecione a execução mais recente. Mostre Succeeded e os quatro nós processados.

“Acabei de enviar uma movimentação pelo cliente GraphQL. Ela passou pelas filas e chegou a esta execução do n8n. Agora posso inspecionar o que entrou, como foi transformado e a resposta do sistema receptor.”

Abra Validar e transformar. Mostre somente o body com os dados do rastreamento e a saída transformada, não os headers com token. Abra o HTTP Request e mostre a resposta de sucesso.

Maria: comprove o resultado

Mostre o segundo sistema

No Swagger da porta 8091, abra GET /api/rastreamentos/{codigo}, clique Try it out, informe exatamente seu código e clique Execute. A resposta deve conter a atualização registrada, o evento_id, o status, local e origem n8n.

“Esse registro está em outro sistema, na API de rastreamento, com uma base própria. O n8n não é apenas um desenho: ele efetivamente enviou os dados para essa aplicação. O sistema receptor confirma a atualização de volta na logística.”

Volte à interface e feche o fluxo

Mostre CONCLUIDO no seu evento, o campo Registro preparado pelo n8n e a situação Em trânsito na tabela. Clique Ver histórico e mostre o registro com origem n8n.

“A situação também foi atualizada na logística. Temos o mesmo identificador ligando a mensagem, a automação e o histórico. GraphQL recebeu a operação, RabbitMQ transportou e traduziu a mensagem, e o n8n automatizou o registro no outro sistema.”

Se houver tempo: banco e tratamento de falhas

Opcional: no pgAdmin conectado ao banco rastreamento, execute SELECT codigo,status,local,origem FROM atualizacoes ORDER BY registrado_em DESC LIMIT 5;. No banco logistica, consulte eventos e historico. Não é obrigatório abrir pgAdmin para comprovar o fluxo, pois a API já mostra o resultado real.

“Se o n8n ficar indisponível, o consumidor não confirma sucesso e a mensagem é reenfileirada para nova tentativa. O projeto inclui um teste que interrompe o n8n, aguarda e comprova a recuperação sem duplicar o registro.”

Encerramento

“Com isso, demonstramos o processo completo de rastreamento, usando GraphQL, RabbitMQ com Message Translator e n8n de forma integrada. O código, as configurações, o schema, os scripts do banco e a documentação acompanham a entrega.”

Nome do vídeo: 04_Maria_Eduarda.mp4