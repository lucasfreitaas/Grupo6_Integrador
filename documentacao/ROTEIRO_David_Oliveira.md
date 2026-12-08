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