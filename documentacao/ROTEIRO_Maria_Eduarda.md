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