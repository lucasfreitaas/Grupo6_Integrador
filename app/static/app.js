const $=s=>document.querySelector(s);
const statusNames={REGISTERED:'Cadastrada',IN_TRANSIT:'Em trânsito',OUT_FOR_DELIVERY:'Saiu para entrega',DELIVERED:'Entregue'};
const escapeHtml=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function notice(text,error=false){$('#notice').textContent=text;$('#notice').classList.toggle('error',error);}
async function gql(query,variables={},show=true){
 const request={query,variables};if(show)$('#request').textContent=JSON.stringify(request,null,2);
 const res=await fetch('/graphql',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(request)});
 const body=await res.json();if(show)$('#response').textContent=JSON.stringify(body,null,2);
 if(!res.ok||body.errors)throw new Error(body.errors?.map(e=>e.message).join('; ')||`HTTP ${res.status}`);return body.data;
}
const eventFields='id encomendaId etapa publicado original traduzido n8nPayload erro criadoEm confirmadoEm';
async function refresh(show=true){
 const id=$('#filter').value;
 const data=await gql(`query Painel($clienteId:Int){clientes{id nome email} encomendas(clienteId:$clienteId){id clienteId codigo descricao destino status atualizadoEm} eventos(limite:10){${eventFields}}}`,{clienteId:id?Number(id):null},show);
 const options=data.clientes.map(c=>`<option value="${c.id}">${escapeHtml(c.nome)} (#${c.id})</option>`).join('');
 const old=$('#customer-id').value;$('#customer-id').innerHTML=options;if(old)$('#customer-id').value=old;
 $('#filter').innerHTML='<option value="">Todos os clientes</option>'+options;$('#filter').value=id;
 const tracking=$('#tracking').value;$('#tracking').innerHTML=data.encomendas.map(p=>`<option>${escapeHtml(p.codigo)}</option>`).join('');if([...$('#tracking').options].some(o=>o.value===tracking))$('#tracking').value=tracking;
 $('#parcels').innerHTML=data.encomendas.map(p=>`<tr><td><strong>${escapeHtml(p.codigo)}</strong></td><td>${escapeHtml(p.descricao)}</td><td>${escapeHtml(p.destino)}</td><td><span class="status ${p.status==='DELIVERED'?'done':''}">${escapeHtml(statusNames[p.status]||p.status)}</span></td><td><button class="secondary" data-code="${escapeHtml(p.codigo)}">Ver histórico</button></td></tr>`).join('')||'<tr><td colspan="5">Nenhuma encomenda para este cliente.</td></tr>';
 const open=new Set([...document.querySelectorAll('#events details[open]')].map(d=>d.dataset.id));
 $('#events').innerHTML=data.eventos.map(e=>`<details data-id="${e.id}" ${open.has(e.id)?'open':''}><summary>${escapeHtml(e.original.codigo_rastreio)} · ${escapeHtml(e.etapa)} · ${new Date(e.criadoEm).toLocaleString('pt-BR')}</summary><p>Evento ${escapeHtml(e.id)}${e.erro?' · '+escapeHtml(e.erro):''}</p><div class="columns"><div><h3>Mensagem original da transportadora</h3><pre>${escapeHtml(JSON.stringify(e.original,null,2))}</pre></div><div><h3>Mensagem traduzida para o consumidor</h3><pre>${escapeHtml(JSON.stringify(e.traduzido,null,2))}</pre></div></div><h3 style="margin-top:20px">Registro preparado pelo n8n</h3><pre>${escapeHtml(JSON.stringify(e.n8nPayload,null,2))}</pre></details>`).join('')||'<p>Nenhuma movimentação enviada. Use o formulário acima para iniciar o fluxo.</p>';
}
async function action(form,query,convert=x=>x){
 const button=form.querySelector('button');button.disabled=true;
 try{await gql(query,convert(Object.fromEntries(new FormData(form))));notice('Operação registrada com sucesso.');await refresh(false);}catch(e){notice(e.message,true);}finally{button.disabled=false;}
}
$('#customer').addEventListener('submit',e=>{e.preventDefault();action(e.target,'mutation($nome:String!,$email:String!){cadastrarCliente(nome:$nome,email:$email){id nome email}}');});
$('#parcel').addEventListener('submit',e=>{e.preventDefault();action(e.target,'mutation($clienteId:Int!,$codigo:String!,$descricao:String!,$destino:String!){registrarEncomenda(clienteId:$clienteId,codigo:$codigo,descricao:$descricao,destino:$destino){id codigo status}}',v=>({...v,clienteId:Number(v.clienteId)}));});
$('#movement').addEventListener('submit',e=>{e.preventDefault();action(e.target,`mutation($codigo:String!,$situacao:String!,$cidade:String!,$uf:String!){movimentarEncomenda(codigo:$codigo,situacao:$situacao,cidade:$cidade,uf:$uf){${eventFields}}}`);});
$('#filter').addEventListener('change',()=>refresh().catch(e=>notice(e.message,true)));
$('#refresh').addEventListener('click',()=>refresh().then(()=>notice('Dados atualizados.')).catch(e=>notice(e.message,true)));
$('#parcels').addEventListener('click',async e=>{const code=e.target.dataset.code;if(!code)return;$('#tracking').value=code;try{const data=await gql('query($codigo:String!){historico(codigo:$codigo)}',{codigo:code});$('#history').textContent=JSON.stringify(data.historico,null,2);$('#history').scrollIntoView({behavior:'smooth',block:'center'});}catch(err){notice(err.message,true);}});
refresh().then(()=>notice('Conectado ao servidor GraphQL.')).catch(e=>notice(e.message,true));
let busy=false;setInterval(async()=>{if(busy||document.hidden)return;busy=true;try{await refresh(false);$('#poll-state').textContent='Atualização automática a cada 3 segundos';}catch(e){$('#poll-state').textContent='Sem conexão. Tentando novamente…';}finally{busy=false;}},3000);
