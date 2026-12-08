"""PDF geral e quatro roteiros independentes, com falas e operações reais."""
import json
from html import escape
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT.parent/'output/pdf'
DOC=ROOT/'documentacao'
OUT.mkdir(parents=True,exist_ok=True)
DOC.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Segoe','C:/Windows/Fonts/segoeui.ttf'))
pdfmetrics.registerFont(TTFont('SegoeBold','C:/Windows/Fonts/segoeuib.ttf'))
pdfmetrics.registerFontFamily('Segoe',normal='Segoe',bold='SegoeBold',italic='Segoe',boldItalic='SegoeBold')
styles={
 'title':ParagraphStyle('title',fontName='SegoeBold',fontSize=25,leading=30,textColor=colors.HexColor('#17283e'),spaceAfter=18),
 'h':ParagraphStyle('h',fontName='SegoeBold',fontSize=14,leading=19,spaceBefore=15,spaceAfter=8,textColor=colors.HexColor('#1e4078')),
 'body':ParagraphStyle('body',fontName='Segoe',fontSize=10.3,leading=15.5,spaceAfter=9),
 'small':ParagraphStyle('small',fontName='Segoe',fontSize=8.6,leading=12,spaceAfter=8,textColor=colors.HexColor('#58677b')),
 'code':ParagraphStyle('code',fontName='Segoe',fontSize=9,leading=13,spaceAfter=10,backColor=colors.HexColor('#f1f4f8'),borderPadding=9),
 'speech':ParagraphStyle('speech',fontName='Segoe',fontSize=10.3,leading=16,spaceAfter=10,leftIndent=12,rightIndent=8,textColor=colors.HexColor('#263c57'))}


def p(text,kind='body'):
 return Paragraph(text,styles[kind])


def code(text):
 return p(escape(text).replace('\n','<br/>'),'code')


def heading(text):
 return p(text,'h')


def speech(text):
 return p('“'+text+'”','speech')


def image(name,width=500):
 path=ROOT/'evidencias/prints'/name
 if not path.exists(): return Spacer(1,1)
 from PIL import Image as PILImage
 with PILImage.open(path) as im: w,h=im.size
 return Image(str(path),width=width,height=width*h/w)


def footer(canvas,doc):
 canvas.setStrokeColor(colors.HexColor('#dce3eb'));canvas.line(44,44,551,44)
 canvas.setFont('Segoe',8);canvas.setFillColor(colors.HexColor('#58677b'))
 canvas.drawString(44,29,'Logística e rastreamento | Roteiro de gravação')
 canvas.drawRightString(551,29,str(doc.page))


def build(path,pages):
 story=[]
 for index,page in enumerate(pages):
  if index:story.append(PageBreak())
  story.extend(page)
 SimpleDocTemplate(str(path),pagesize=A4,rightMargin=44,leftMargin=44,topMargin=44,bottomMargin=59,
                   title='Grupo 6 - Logística: projeto e roteiro de vídeo',author='Grupo 6').build(story,onFirstPage=footer,onLaterPages=footer)


INTRO=[
 [p('O trabalho e a entrega','title'),
 p('Grupo 6: sistema de logística e rastreamento de entregas. O tema deste enunciado substitui o Financeiro das etapas anteriores; a nova versão fica em uma pasta independente.'),
 heading('O que o professor espera'),
 p('Um único processo de negócio usando três mecanismos: cliente e servidor GraphQL, produtor e consumidor RabbitMQ com o EIP <b>Message Translator</b>, e um workflow funcional no n8n com pelo menos três nós. O vídeo deve mostrar operações reais e os resultados.'),
 heading('Não é somente enviar um vídeo'),
 p('Entregar código completo, configurações, schema GraphQL, workflow n8n exportado em JSON, scripts do banco, README e vídeo demonstrativo. Criar a pasta <b>Grupo 6</b> no Drive indicado pelo professor.'),
 p('<b>Prazo: 09/12/2026, quarta-feira, até 23h59.</b>'),
 heading('Como os quatro podem gravar separados'),
 p('O enunciado exige a participação e a identificação dos quatro, mas não exige gravação simultânea. Cada pessoa usa uma cópia local do projeto e grava sua própria demonstração. Depois, os quatro clipes são unidos na ordem deste roteiro.'),
 p('Apresentem como demonstrações independentes do mesmo sistema. Os códigos e UUIDs serão diferentes em cada computador; não afirmem que os clipes mostram uma única transação compartilhada.'),
 heading('Divisão sugerida'),
 p('<b>Ricardo Gabriel:</b> introdução, finalidade e interface; é a parte mais simples.<br/><b>Lucas Freitas:</b> GraphQL, duas Queries, Mutations e validação.<br/><b>David Oliveira:</b> publicação/consumo no RabbitMQ e tradução da mensagem.<br/><b>Maria Eduarda:</b> n8n, segundo sistema, resultado e encerramento.'),
 p('Duração sugerida: 12 a 16 minutos no total. O enunciado não estabelece um tempo obrigatório. Cada pessoa deve explicar sua contribuição verdadeira no desenvolvimento, revisão ou testes; ajustem a frase antes de gravar.','small')],
 [p('Antes de apertar gravar','title'),
 heading('Preparação individual, fora do vídeo'),
 p('Receba o mesmo ZIP, extraia a pasta, instale/abra o Docker Desktop e aguarde o mecanismo Linux iniciar. Dê dois cliques em <b>iniciar.bat</b>. Na primeira vez, o download e a construção das imagens podem levar alguns minutos.'),
 code('powershell -NoProfile -ExecutionPolicy Bypass -File .\\iniciar.ps1'),
 p('Abra http://127.0.0.1:8090. O projeto começa com dois clientes e duas encomendas. Para uma gravação nova, execute a linha do seu nome; o script cria seu cliente e uma encomenda nova, sem apagar dados:'),
 code('powershell -ExecutionPolicy Bypass -File .\\preparar-video.ps1 -Integrante ricardo\npowershell -ExecutionPolicy Bypass -File .\\preparar-video.ps1 -Integrante lucas\npowershell -ExecutionPolicy Bypass -File .\\preparar-video.ps1 -Integrante david\npowershell -ExecutionPolicy Bypass -File .\\preparar-video.ps1 -Integrante maria'),
 p('Execute somente sua linha. Anote o código e o ID retornados. No sistema, selecione seu cliente no filtro e use esse código. Assim ninguém depende da gravação de outra pessoa.'),
 heading('Endereços e acessos locais'),
 p('<b>Interface:</b> http://127.0.0.1:8090<br/><b>GraphiQL:</b> http://127.0.0.1:8090/graphql<br/><b>RabbitMQ:</b> http://127.0.0.1:15673<br/><b>n8n:</b> http://127.0.0.1:5679<br/><b>Segundo sistema:</b> http://127.0.0.1:8091/docs'),
 p('RabbitMQ: usuário logistica, senha RABBIT_PASSWORD do .env. n8n: grupo6@example.test, senha N8N_OWNER_PASSWORD do .env. Entre antes de gravar. Não filme senhas, tokens, .env ou os headers completos da entrada do webhook.'),
 heading('Checagem rápida'),
 p('Faça um ensaio: envie “Em trânsito” para uma encomenda nova e aguarde CONCLUIDO. Confira uma execução Succeeded no n8n. Se quiser repetir com a situação inicial Cadastrada, prepare outro cenário; não tente fazer uma entrega retroceder.'),
 p('Não é necessário gravar a instalação. Comecem com o sistema rodando, sem outras janelas pessoais ou notificações. Gravem na horizontal, preferencialmente 1080p, com áudio claro e zoom que permita ler o JSON.','small')],
 [p('Entenda o fluxo que vai mostrar','title'),
 p('O operador registra uma movimentação; os componentes abaixo realizam o restante do processo de maneira encadeada.'),
 heading('Do clique ao rastreamento'),
 p('<b>1.</b> app.js envia uma Mutation por HTTP para /graphql.<br/><b>2.</b> main.py valida e grava o evento na tabela eventos, que funciona como outbox.<br/><b>3.</b> O produtor publica a mensagem original no RabbitMQ e espera a confirmação do broker.<br/><b>4.</b> O tradutor consome a fila original, converte nomes, estrutura de localização, status e data e publica na fila traduzida.<br/><b>5.</b> O consumidor recebe a mensagem traduzida e chama o webhook do n8n.<br/><b>6.</b> O n8n valida, transforma e envia POST ao segundo sistema de rastreamento.<br/><b>7.</b> Esse sistema grava em sua base e confirma o evento no GraphQL. Após a resposta, o consumidor conclui o fluxo e confirma a mensagem.<br/><b>8.</b> A consulta da interface mostra a nova situação e o histórico.'),
 heading('Dois sistemas e duas bases'),
 p('O servidor de logística está na porta 8090 e usa a base logistica. O receptor de rastreamento está na porta 8091 e usa a base rastreamento. As duas bases usam a mesma instância PostgreSQL do projeto, mas são bancos distintos. O n8n faz uma chamada de rede ao segundo sistema.'),
 heading('Arquivos que vale conhecer'),
 p('<b>app/main.py:</b> schema e resolvers GraphQL.<br/><b>app/static/app.js:</b> cliente GraphQL.<br/><b>app/workers.py:</b> produtor, tradutor e consumidor.<br/><b>app/translator.py:</b> regra do Message Translator.<br/><b>app/rastreamento.py:</b> segundo sistema e callback.<br/><b>n8n/rastreamento.json:</b> quatro nós da automação.<br/><b>sql/:</b> tabelas e dados iniciais; compose.yaml inicia os serviços.'),
 p('A entrega inclui testes reais do fluxo completo e da recuperação após indisponibilidade do n8n. Mostrem a execução ao vivo; capturas e relatórios complementam a evidência, mas não substituem o vídeo.','small')]
]

MEMBERS={
'Ricardo_Gabriel':[
 [p('Ricardo Gabriel','title'),p('Clipe 1 | Introdução e interface | Cerca de 2 a 3 minutos','small'),
 heading('Preparação'),code('powershell -ExecutionPolicy Bypass -File .\\preparar-video.ps1 -Integrante ricardo'),
 p('Anote seu cliente e código. Abra a interface, filtre seu cliente e deixe a página no início. Não precisa abrir terminal ou explicar detalhes de código durante esta parte.'),
 heading('Abertura: câmera ou nome na tela'),
 speech('Olá, professor. Eu sou Ricardo Gabriel e este é o trabalho do Grupo 6, formado também por Lucas Freitas, David Oliveira e Maria Eduarda. Desenvolvemos um sistema de logística e rastreamento de entregas, integrando GraphQL, RabbitMQ e n8n.'),
 p('<b>Acrescente uma frase verdadeira:</b> “Minha contribuição no trabalho foi [o que você efetivamente fez]. Nesta apresentação, vou mostrar a finalidade e a interface.”'),
 heading('Mostre a tela principal'),
 speech('O sistema permite cadastrar clientes, registrar encomendas e acompanhar a situação de cada entrega. Nesta lista aparecem o código de rastreio, a descrição, o destino e a situação atual.'),
 p('<b>Ação:</b> clique no filtro Cliente, escolha seu cliente e mostre a encomenda criada para sua gravação. Aguarde a tabela atualizar.'),
 speech('Ao selecionar um cliente, a interface consulta o servidor e mostra apenas as encomendas dele. Essa consulta usa GraphQL.'),
 heading('Mostre os formulários'),
 p('<b>Ação:</b> vá até Cadastros e aponte os campos de cliente e encomenda; não precisa preencher tudo. Depois, mostre Registrar movimentação.'),
 speech('Aqui cadastramos o cliente e vinculamos a encomenda a ele. Neste formulário registramos uma movimentação, como Em trânsito, Saiu para entrega ou Entregue. O processamento acontece pela integração e a situação é atualizada depois da confirmação.')],
 [p('Ricardo: como encerrar sua parte','title'),
 heading('Demonstração simples, sem depender de outro clipe'),
 p('Na sua encomenda nova, selecione Em trânsito, cidade Goiânia e UF GO. Clique em Enviar movimentação. Vá até Integração e espere CONCLUIDO. Volte para a tabela e mostre Em trânsito. Se preferir, ensaie uma vez antes com outro cenário.'),
 speech('Vou enviar uma movimentação desta encomenda. O sistema recebe a solicitação e processa a mensagem. Agora o evento aparece como concluído, e a entrega foi atualizada para Em trânsito.'),
 p('Não é necessário explicar os três mecanismos em detalhes: Lucas, David e Maria vão demonstrar cada parte em suas próprias cópias locais.'),
 heading('Fala de transição'),
 speech('Nas próximas partes, vamos mostrar as consultas e alterações com GraphQL, a publicação e a tradução das mensagens no RabbitMQ e a automação no n8n. Cada integrante gravou uma demonstração local independente do mesmo projeto.'),
 heading('Sua lista para conferir antes de enviar o clipe'),
 p('Você disse seu nome e sua contribuição real; explicou o tema de logística; mostrou a tabela e o filtro; apontou os cadastros; enviou uma movimentação; mostrou CONCLUIDO e a nova situação. Não precisa mostrar instalação, senhas ou o banco nesta parte.'),
 image('interface.png',480),
 p('Referência real da interface. Os nomes, códigos e quantidade de registros no seu computador podem ser diferentes.','small'),
 code('Nome do vídeo: 01_Ricardo_Gabriel.mp4')]
],
'Lucas_Freitas':[
 [p('Lucas Freitas','title'),p('Clipe 2 | Cliente e servidor GraphQL | Cerca de 3 a 4 minutos','small'),
 heading('Preparação'),code('powershell -ExecutionPolicy Bypass -File .\\preparar-video.ps1 -Integrante lucas'),
 p('Abra a interface e o editor /graphql em abas diferentes. Deixe documentacao/operacoes.graphql aberto para copiar. Use seus próprios IDs e códigos, não os de outro integrante.'),
 speech('Eu sou Lucas Freitas. Minha contribuição foi [descreva sua participação real]. Vou demonstrar o cliente e o servidor GraphQL, usados para consultar e alterar os dados da logística.'),
 heading('Comprove o cliente GraphQL'),
 p('<b>Ação:</b> na interface, selecione seu cliente no filtro. Mostre “Última operação GraphQL do cliente”: query, variables e resposta JSON.'),
 speech('A interface é o cliente. Ela envia uma Query por HTTP ao endpoint GraphQL do servidor Python e apresenta os campos retornados. O filtro passa o ID do cliente como variável.'),
 heading('Execute duas Queries no editor'),
 p('Abra http://127.0.0.1:8090/graphql. Cole uma operação por vez e clique no botão de executar. Na segunda, substitua 1 pelo ID do seu cliente.'),
 code('query { clientes { id nome email } }\n\nquery {\n  encomendas(clienteId: 1) { codigo descricao status }\n}'),
 speech('Query é usada para consultar. Na primeira operação busco clientes; na segunda, apenas as encomendas de um cliente. Eu escolho os campos necessários na própria consulta.'),
 p('Mostre a resposta ao lado de cada operação. Se houver várias operações no editor, selecione a operação correta no botão de execução ou apague a anterior.','small')],
 [p('Lucas: alterações e validação','title'),
 heading('Execute duas Mutations e mostre os retornos'),
 p('Use um e-mail e um código inéditos. Se já usou os exemplos no ensaio, troque o sufixo 01 para 02. Copie o ID retornado por cadastrarCliente para clienteId da próxima operação.'),
 code('mutation {\n  cadastrarCliente(nome: "Cliente Vídeo Lucas",\n    email: "lucas-video-01@example.test") { id nome }\n}\n\nmutation {\n  registrarEncomenda(clienteId: 1,\n    codigo: "G6-LUCAS-VIDEO-01",\n    descricao: "Livros", destino: "Goiânia - GO") {\n    id codigo status\n  }\n}'),
 speech('Mutation representa uma alteração. Primeiro cadastro o cliente, depois registro uma encomenda vinculada ao ID retornado. O servidor valida os dados e grava no PostgreSQL.'),
 p('<b>Ação:</b> execute novamente a Query de encomendas com esse cliente e mostre a encomenda nova. Volte à interface e atualize para mostrar o mesmo registro.'),
 heading('Provoque uma validação controlada'),
 code('mutation {\n  cadastrarCliente(nome: "A", email: "invalido") { id }\n}'),
 speech('Esta entrada é inválida e o servidor retorna errors. Um HTTP 200 no GraphQL não garante sucesso da operação; também precisamos verificar o campo de erros. O cadastro inválido não é gravado.'),
 heading('Código e fechamento'),
 p('Mostre brevemente app/main.py, classes Query e Mutation, e app/static/app.js, função gql com fetch. Volte ao resultado em execução; evite gastar o clipe lendo o arquivo inteiro.'),
 speech('Essas operações conectam a interface ao servidor. Quando registramos uma movimentação, o servidor também cria o evento que será publicado no RabbitMQ, tema da próxima demonstração.'),
 code('Nome do vídeo: 02_Lucas_Freitas.mp4')]
],
'David_Oliveira':[
 [p('David Oliveira','title'),p('Clipe 3 | RabbitMQ e Message Translator | Cerca de 3 a 4 minutos','small'),
 heading('Preparação'),code('powershell -ExecutionPolicy Bypass -File .\\preparar-video.ps1 -Integrante david'),
 p('Use sua encomenda nova. Entre no RabbitMQ em :15673 antes de gravar. Abra Queues and Streams/Filas. Tenha a interface na área Integração e um PowerShell na pasta do projeto.'),
 speech('Eu sou David Oliveira. Minha contribuição foi [descreva sua participação real]. Vou mostrar a publicação e o consumo no RabbitMQ e o padrão Message Translator, que adapta a mensagem da transportadora para o formato esperado pelo consumidor.'),
 heading('Faça a mensagem ficar visível na fila'),
 p('Pare temporariamente apenas o tradutor. O produtor continua rodando. Não pare o RabbitMQ nem os outros projetos Docker.'),
 code('docker compose stop tradutor'),
 p('<b>Ação:</b> na interface, envie Em trânsito com a sua encomenda, cidade Goiânia e UF go. Espere alguns segundos. No RabbitMQ, atualize a página e mostre a fila logistica.movimentos.originais com mensagem Ready. Alternativa no terminal:'),
 code('docker compose exec rabbitmq rabbitmqctl list_queues name messages_ready messages_unacknowledged consumers'),
 speech('O produtor publicou a movimentação na fila original. Como pausei o tradutor, a mensagem aguarda processamento. Isso mostra que o envio e o consumo são etapas separadas.'),
 p('Se consultar a mensagem pelo painel, use a opção de reenfileirar após leitura, como Ack mode = Nack message requeue true. Não remova a mensagem. Também é possível mostrar o JSON original pela interface, abrindo seu evento.'),
 heading('Retome o processamento'),code('docker compose start tradutor'),
 p('Aguarde CONCLUIDO e mostre a fila esvaziar. Isso só é evidência de sucesso junto com o evento concluído, a execução do n8n e o registro final. Ao terminar, confirme que o tradutor está rodando.')],
 [p('David: mostre a tradução real','title'),
 heading('Compare o antes e o depois'),
 p('Na interface, vá a Integração e abra o evento da sua encomenda. Mostre os dois JSONs lado a lado, com o mesmo evento_id/eventId. Não use o evento de outro vídeo como se fosse o seu.'),
 speech('No formato original temos codigo_rastreio, situacao, cidade e uf. O tradutor converte para trackingCode, status e o objeto location. Além de mudar os nomes, ele transforma EM_TRANSITO em IN_TRANSIT, normaliza a UF e a data. O identificador do evento é mantido para rastrear o mesmo processamento.'),
 image('traducao.png',480),
 p('Referência real da comparação. Na sua gravação, mostre o evento criado no seu computador.','small'),
 heading('Aponte o código e os logs'),
 code('docker compose logs --tail 20 produtor tradutor consumidor'),
 p('Mostre as linhas PUBLICADO, MESSAGE_TRANSLATOR e CONSUMIDO com o UUID do seu evento. Abra app/translator.py e aponte o mapa STATUS e a construção de location.'),
 speech('Usamos filas duráveis, mensagens persistentes e confirmação manual. Falhas temporárias permitem reentrega; o UUID evita duplicar o histórico. O padrão principal do Grupo 6 é Message Translator. Depois da tradução, o consumidor chama o n8n para continuar o mesmo processo.'),
 code('Nome do vídeo: 03_David_Oliveira.mp4')]
],
'Maria_Eduarda':[
 [p('Maria Eduarda','title'),p('Clipe 4 | n8n, segundo sistema e encerramento | Cerca de 3 a 4 minutos','small'),
 heading('Preparação'),code('powershell -ExecutionPolicy Bypass -File .\\preparar-video.ps1 -Integrante maria'),
 p('Abra sua interface, entre no n8n em :5679 e abra o workflow G6 - Registrar rastreamento integrado. Deixe também http://127.0.0.1:8091/docs aberto. Use sua encomenda nova.'),
 speech('Eu sou Maria Eduarda. Minha contribuição foi [descreva sua participação real]. Vou demonstrar a automação no n8n e o registro da movimentação no segundo sistema de rastreamento.'),
 heading('Explique os quatro nós com o workflow aberto'),
 speech('O primeiro nó recebe o rastreamento pelo webhook. O segundo valida e transforma os dados, juntando cidade e UF no campo local. O terceiro faz um POST na API do outro sistema. O quarto devolve o resultado ao consumidor da fila.'),
 p('Mostre o workflow como Published/Publicado. Não precisa clicar Execute ou Listen for test event: o consumidor usa o webhook de produção do workflow publicado.'),
 heading('Gere uma execução nova ao vivo'),
 p('Na interface, escolha sua encomenda e envie Em trânsito, cidade Goiânia, UF GO. Volte ao n8n, abra Executions/Execuções e selecione a execução mais recente. Mostre Succeeded e os quatro nós processados.'),
 speech('Acabei de enviar uma movimentação pelo cliente GraphQL. Ela passou pelas filas e chegou a esta execução do n8n. Agora posso inspecionar o que entrou, como foi transformado e a resposta do sistema receptor.'),
 p('Abra Validar e transformar. Mostre somente o body com os dados do rastreamento e a saída transformada, não os headers com token. Abra o HTTP Request e mostre a resposta de sucesso.','small')],
 [p('Maria: comprove o resultado','title'),
 heading('Mostre o segundo sistema'),
 p('No Swagger da porta 8091, abra GET /api/rastreamentos/{codigo}, clique Try it out, informe exatamente seu código e clique Execute. A resposta deve conter a atualização registrada, o evento_id, o status, local e origem n8n.'),
 speech('Esse registro está em outro sistema, na API de rastreamento, com uma base própria. O n8n não é apenas um desenho: ele efetivamente enviou os dados para essa aplicação. O sistema receptor confirma a atualização de volta na logística.'),
 heading('Volte à interface e feche o fluxo'),
 p('Mostre CONCLUIDO no seu evento, o campo Registro preparado pelo n8n e a situação Em trânsito na tabela. Clique Ver histórico e mostre o registro com origem n8n.'),
 speech('A situação também foi atualizada na logística. Temos o mesmo identificador ligando a mensagem, a automação e o histórico. GraphQL recebeu a operação, RabbitMQ transportou e traduziu a mensagem, e o n8n automatizou o registro no outro sistema.'),
 heading('Se houver tempo: banco e tratamento de falhas'),
 p('Opcional: no pgAdmin conectado ao banco rastreamento, execute SELECT codigo,status,local,origem FROM atualizacoes ORDER BY registrado_em DESC LIMIT 5;. No banco logistica, consulte eventos e historico. Não é obrigatório abrir pgAdmin para comprovar o fluxo, pois a API já mostra o resultado real.'),
 speech('Se o n8n ficar indisponível, o consumidor não confirma sucesso e a mensagem é reenfileirada para nova tentativa. O projeto inclui um teste que interrompe o n8n, aguarda e comprova a recuperação sem duplicar o registro.'),
 heading('Encerramento'),
 speech('Com isso, demonstramos o processo completo de rastreamento, usando GraphQL, RabbitMQ com Message Translator e n8n de forma integrada. O código, as configurações, o schema, os scripts do banco e a documentação acompanham a entrega.'),
 code('Nome do vídeo: 04_Maria_Eduarda.mp4')]
]
}

ENDING=[p('Juntar os clipes e entregar','title'),
 heading('Padronização para os quatro'),
 p('Gravem em paisagem, preferencialmente 1920 x 1080 e 30 fps. Usem o mesmo zoom do navegador, façam um teste de áudio e deixem dois segundos de silêncio no início e no fim. Não gravem o PDF sendo lido: mostrem o sistema funcionando enquanto explicam.'),
 p('Cada pessoa deve dizer o nome e uma contribuição verdadeira. A frase entre colchetes precisa ser personalizada. Não afirmem que alguém implementou código que não implementou; revisão, testes e documentação podem ser contribuições reais, quando efetivamente realizados.'),
 heading('Montagem simples'),
 p('No Clipchamp, CapCut ou outro editor, importe os quatro MP4s. Coloque na ordem: 01 Ricardo, 02 Lucas, 03 David, 04 Maria. Corte pausas e erros; preserve os cliques, operações e resultados que comprovam a execução. Use cortes simples, normalize o volume e exporte um MP4 em 1080p.'),
 p('Não precisa unir bancos ou combinar os UUIDs dos quatro PCs. Uma cartela curta pode informar: “Demonstrações locais independentes do mesmo projeto”. Não substitua demonstrações reais por imagens estáticas. Se um clipe apresentar falha, regrave somente aquela parte com um novo cenário.'),
 heading('Checklist do vídeo final'),
 p('Os quatro aparecem ou se identificam claramente por voz e nome; cada um explica sua contribuição; há servidor e cliente GraphQL, Queries e Mutations com resultados; RabbitMQ publica e consome; a mensagem original e a traduzida são comparadas; n8n executa e registra no segundo sistema; o status e o histórico finais são mostrados.'),
 heading('Checklist da pasta Grupo 6 no Drive'),
 p('<b>projeto/:</b> código, Docker, schema, SQL, workflow JSON, README e evidências.<br/><b>documentacao/:</b> guia geral e roteiros individuais.<br/><b>video/:</b> vídeo final, por exemplo Grupo6_Integrador_Apresentacao.mp4.<br/>O pacote preparado não contém o vídeo: vocês ainda precisam gravar, revisar e acrescentar esse arquivo.'),
 p('<b>Entrega até 09/12/2026, às 23h59.</b> Verifiquem as permissões da pasta e se o vídeo abre para o professor. O link do Drive está no enunciado e no README.'),
 p('Base do roteiro: TRABALHO PRÁTICO INTEGRADOR, seções 3, 4 (Grupo 6), 6, 7 e 8. Duração e divisão em clipes são sugestões de organização, não exigências adicionais do professor.','small')]


if __name__=='__main__':
 pages=list(INTRO)
 md=['# Roteiro do vídeo - Grupo 6\n\nConsulte os PDFs para as falas e operações completas.\n']
 for name,member_pages in MEMBERS.items():
  pages.extend(member_pages)
  build(OUT/f'Roteiro_{name}_Integrador.pdf',member_pages)
  md.append(f'## {name.replace("_"," ")}\n\nPDF: Roteiro_{name}_Integrador.pdf\n\n')
 pages.append(ENDING)
 build(OUT/'Guia_e_Roteiro_Integrador_Grupo6.pdf',pages)
 # Texto editável das falas, instruções e comandos, para cada pessoa adaptar honestamente.
 import re
 def text_of(flow):
  text=getattr(flow,'text','')
  text=re.sub(r'<br\s*/?>','\n',text)
  text=re.sub('<[^>]+>','',text)
  from html import unescape
  return unescape(text)
 full=[]
 for name,member_pages in MEMBERS.items():
  member_text='\n\n'.join(text_of(f) for page in member_pages for f in page if getattr(f,'text',None))
  (DOC/f'ROTEIRO_{name}.md').write_text(member_text,encoding='utf-8')
  full.append(member_text)
 (DOC/'ROTEIRO_VIDEO.md').write_text('# Roteiros individuais de gravação\n\n'+'\n\n---\n\n'.join(full),encoding='utf-8')
 print('PDF geral (12 páginas) e quatro roteiros individuais gerados.')
