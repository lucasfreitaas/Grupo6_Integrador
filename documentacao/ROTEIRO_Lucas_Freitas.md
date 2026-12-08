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