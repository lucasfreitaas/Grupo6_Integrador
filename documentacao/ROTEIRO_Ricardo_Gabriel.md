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