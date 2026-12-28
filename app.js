const $=s=>document.querySelector(s),charts={},K=['positive','neutral','negative'],C=['#0f9d8a','#e0a100','#d13c57'];
const esc=s=>String(s).replace(/[&<>"']/g,c=>`&#${c.charCodeAt(0)};`);
const note=(t,k='danger')=>{const m=$('#msg');m.textContent=t;m.className='alert alert-'+k;scrollTo(0,0)};
async function api(u,o){const r=await fetch(u,o),j=await r.json().catch(()=>({error:'Server error. Try again.'}));if(!r.ok)throw Error(j.error);return j}
const table=(rows,del)=>rows.length?`<div class="panel table-responsive"><table class="table"><tr><th>Product</th><th>Review</th><th>Prediction</th><th>Confidence</th><th></th></tr>${rows.map(r=>`<tr><td>${esc(r.product)}</td><td>${esc(r.review)}</td><td class="${r.sentiment}">${r.sentiment}</td><td>${r.confidence}%</td><td>${del?`<button class="btn btn-sm btn-outline-danger" data-id="${r.id}">Delete</button>`:''}</td></tr>`).join('')}</table></div>`:'<div class="panel">No reviews yet. Add some on the Analyse page.</div>';
const summary=s=>`<p>${s.text}</p><p class="positive">Common in positive reviews: ${esc(s.praise.join(', ')||'none')}</p><p class="negative">Common in negative reviews: ${esc(s.complaints.join(', ')||'none')}</p>`;
function chart(id,cfg){if(!window.Chart)return;charts[id]?.destroy();charts[id]=new Chart($('#'+id),cfg)}
async function report(){const p=encodeURIComponent($('#pick').value),d=await api('/api/reviews?product='+p);$('#rep').innerHTML=summary(d.summary);$('#dl').href='/api/report.csv?product='+p}
async function refresh(){const d=await api('/api/reviews'),s=d.summary,p=d.products;
$('.stats').innerHTML=`<div>Total reviews<strong>${s.total}</strong></div>`+K.map(k=>`<div class="${k}">${k}<strong>${s.percent[k]}%</strong></div>`).join('');
chart('donut',{type:'doughnut',data:{labels:K,datasets:[{data:K.map(k=>s.counts[k]),backgroundColor:C}]}});
chart('bars',{type:'bar',data:{labels:p,datasets:K.map((k,i)=>({label:k,backgroundColor:C[i],data:p.map(n=>d.by_product[n][k])}))},options:{scales:{x:{stacked:true},y:{stacked:true}}}});
$('#sum').innerHTML=summary(s);$('#table').innerHTML=table(d.reviews,true);
const v=$('#pick').value;$('#pick').innerHTML='<option value="">All products</option>'+p.map(n=>`<option>${esc(n)}</option>`).join('');$('#pick').value=p.includes(v)?v:'';await report()}
function form(id,out,send){$(id).onsubmit=async e=>{e.preventDefault();const b=e.target.querySelector('button');b.disabled=true;try{const d=await send(e.target);$(out).innerHTML=`<div class="panel">${summary(d.summary)}</div>`+table(d.results);await refresh();note(`Analysed ${d.results.length} review(s).`,'success')}catch(x){note(x.message)}b.disabled=false}}
form('#f','#out1',f=>api('/api/analyse',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(Object.fromEntries(new FormData(f)))}));
form('#c','#out2',f=>api('/api/csv',{method:'POST',body:new FormData(f)}));
$('#pick').onchange=()=>report().catch(x=>note(x.message));
$('#table').onclick=async e=>{const id=e.target.dataset.id;if(id)try{await api('/api/reviews/'+id,{method:'DELETE'});await refresh()}catch(x){note(x.message)}};
function route(){const h=location.hash.slice(1)||'home';document.querySelectorAll('section').forEach(s=>s.classList.toggle('on',s.id===h));document.querySelectorAll('nav a').forEach(a=>a.classList.toggle('on',a.hash==='#'+h));$('#msg').className='d-none';if(h==='dashboard')refresh().catch(x=>note(x.message))}
onhashchange=route;route();refresh().catch(x=>note(x.message));
