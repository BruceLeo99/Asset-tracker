const $ = selector => document.querySelector(selector);
const paths = {
 layers:'M2 8l10-5 10 5-10 5z M2 12l10 5 10-5 M2 16l10 5 10-5',
 grid:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',
 arrows:'M3 7h17l-4-4 M21 17H4l4 4', wallet:'M20 8H4a2 2 0 0 1 0-4h14v4 M2 6v12q0 2 2 2h16V8 M21 12h-6v4h6z',
 moon:'M21 13A9 9 0 0 1 11 3a9 9 0 1 0 10 10z',
 panel:'M3 4h18v16H3z M9 4v16', plus:'M5 12h14M12 5v14', close:'M6 6l12 12M6 18L18 6',
 income:'M18 6L6 18V8 M6 18h10', expense:'M6 18L18 6H8 M18 6v10',
 savings:'M3 17l6-6 4 4 8-9H14 M21 6v7', adjustment:'M4 8h16M4 16h16M8 5v6M16 13v6',
 trash:'M3 6h18 M9 6V3h6v3 M6 6l1 15h10l1-15 M10 10v7 M14 10v7'
};
paths.transfer=paths.arrows;
paths.opening='M3 9h18L12 3 3 9z M5 12v7 M10 12v7 M3 21h10 M18 13v8 M14 17h8';
function exchangeIcon(incoming){
 const arrow=incoming?'M29 12H13l5-5 M13 12l5 5':'M13 12h16l-5-5 M29 12l-5 5';
 return `<svg class="fx" aria-hidden="true" viewBox="0 0 42 24"><text x="1" y="17">$</text><path d="${arrow}"/><text x="32" y="17">€</text></svg>`;
}
const icon = key => `<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[key]}"/></svg>`;
for(const el of document.querySelectorAll('[data-icon]')){
 if(el.closest('aside') && el.textContent){
   el.title = el.textContent;
   el.setAttribute('aria-label', el.title);
   el.innerHTML = '<span>'+el.title+'</span>';
 }
 el.insertAdjacentHTML('afterbegin',icon(el.dataset.icon));
}
const escapeText = text => String(text).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const currency = $('#currency'), period = $('#period'), dialog = $('dialog'), form = $('form');
let state, page = 'Dashboard', request = 0;
const iso = d => [d.getFullYear(),String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
function startDay(){
 const d = new Date();
 if(period.value==='custom') return $('#fromDate').value;
 if(!period.value) return '';
 if(period.value==='week') d.setDate(d.getDate()-(d.getDay()+6)%7);
 else if(period.value==='quarter') d.setMonth(Math.floor(d.getMonth()/3)*3,1);
 else if(period.value==='year') d.setMonth(0,1);
 else if(period.value==='12m') d.setMonth(d.getMonth()-11,1);
 else d.setDate(period.value==='month'?1:d.getDate()-Number(period.value)+1);
 return iso(d);
}
function decimal(value,code){
 const n=BigInt(value), a=n<0n?-n:n, digits=state.currencies[code], factor=10n**BigInt(digits);
 return (n<0n?'-':'')+String(a/factor)+(digits?'.'+String(a%factor).padStart(digits,'0'):'');
}
function money(value,code=currency.value){
 const [whole,fraction]=decimal(value,code).replace('-','').split('.');
 return (BigInt(value)<0n?'−':'')+(({EUR:'€',USD:'$',CNY:'¥'})[code]||code+' ')+BigInt(whole).toLocaleString('en-US')+(fraction?'.'+fraction:'');
}
async function api(url, data){
 const bodyText=data&&JSON.stringify(data);
 if(bodyText&&new Blob([bodyText]).size>3000000) throw Error('Save large receipts in separate requests. The combined upload exceeds 3 MB.');
 const res = await fetch(url,data && {method:'POST',headers:{'Content-Type':'application/json'},body:bodyText});
 const body = await res.json();
 if(!res.ok) throw Error(body.error);
 return body;
}
async function load(selected){
 const id = ++request;
 $('#error').hidden = $('#content').hidden = $('#quick').disabled = $('#newCurrency').disabled = true;
 $('#loading').hidden = false;
 try{
   $('#dates').hidden=period.value!=='custom';
   const end=period.value==='custom'?$('#toDate').value:'';
   if(period.value==='custom'&&(!startDay()||!end)) throw Error('Select both dates.');
   const next = await api('/api?'+new URLSearchParams({currency:typeof selected==="string"?selected:currency.value,start:startDay(),end}));
   if(id!==request) return;
   const code=typeof selected==='string'?selected:currency.value;
   state = next;
   currency.innerHTML=Object.keys(state.currencies).map(c=>'<option>'+c+'</option>').join('');
   currency.value=code;
   $('#newCurrency').disabled=false;
   $('#content').hidden = $('#quick').disabled = false;
   render();
 }catch(e){
   if(id===request){
     $('#error span').textContent = e.message;
     $('#error').hidden = false;
   }
 }finally{if(id===request) $('#loading').hidden = true}
}
function legs(t){
 const inbound=BigInt(t.minor)>0n && t.other;
 return inbound ? [t.other,t.account,t.counterpart,t.minor] : [t.account,t.other,t.minor,t.counterpart];
}
function movement(t){
 if(!t.other) return '';
 const [from,to,debit,credit]=legs(t);
 const a=findAccount(from), b=findAccount(to);
 const rate=t.rate?' · 1 '+a.currency+' = '+t.rate+' '+b.currency:'';
 return accountName(a)+' '+money(-BigInt(debit),a.currency)+' → '+accountName(b)+' '+money(credit,b.currency)+rate;
}
const findAccount=id=>state.directory.find(a=>a.id===Number(id));
const accountName=a=>escapeText(a.name)+(a.deleted?' (deleted)':'');

function renderMovements(summary=false){
 const code=currency.value;
 $('#movementPeriod').textContent=code+' · '+(state.start?state.start+' – '+state.end:tr('All time'));
 const groups=[
   ['transfers',tr('Between accounts'),'transfer','No internal transfers'],
   ['outgoing',tr('Converted from')+' '+code,'exchange','No outgoing exchanges'],
   ['incoming',tr('Converted to')+' '+code,'exchange','No incoming exchanges']
 ];
 $('#movementCards').innerHTML=groups.map(([key,title,kind,empty])=>{
   const group=state.movements[key];
   const internal=key==='transfers';
   const rows=internal&&summary?group.summary:group.rows;
   const lines=rows.map(row=>{
     if(key==='transfers'){
       const source=accountName(findAccount(row.source)), target=accountName(findAccount(row.target));
       if(summary) return `<li><span>${target}<br><small>${tr('From')} ${source}</small></span><b>+${money(row.amount)}</b></li>`;
       return `<li><span>${source} → ${target}<br><small>${row.day}</small></span><b>${money(row.amount)}</b></li>`;
     }
     const local=money(row.local,code);
     const foreign=money(row.foreign,row.code);
     const outgoing=key==='outgoing';
     return `<li><span>${tr(outgoing?'To':'From')} ${row.code}</span><b>${outgoing?local:foreign} → ${outgoing?foreign:local}</b></li>`;
   }).join('');
   return `<div class="movementCard" data-group="${key}">
     <div class="metric"><i class="${kind}">${internal?icon(kind):exchangeIcon(key==='incoming')}</i>${title}</div>
     ${internal?`<button id="summary" aria-pressed="${summary}">${tr(summary?'Show transactions':'Transaction summary')}</button>
       ${summary?`<small>${tr('Net received')} · ${state.start||state.entries.at(-1)?.day||state.end} – ${state.end}</small>`:''}`:`<strong>${money(group.total)}</strong>`}
     ${lines?`<ul tabindex="0" aria-label="${title}">${lines}</ul>`:`<div class="note">${tr(summary&&internal&&group.rows.length?'No net transfers':empty)}</div>`}
   </div>`;
 }).join('');
}

$('#movementCards').onclick=e=>{
 if(e.target.closest('#summary')) renderMovements($('#summary').getAttribute('aria-pressed')!=='true');
};
function renderAccounts(manage){
 const active=state.accounts.filter(a=>!manage||!a.deleted);
 $('#list').innerHTML=active.map(a=>{
   const changed=manage&&a.current!==a.balance;
   const note=manage&&a.deleteBlocker?`<br><small>${escapeText(tr(a.deleteBlocker))}</small>`:'';
   const amount=changed?`<div>Now · ${money(a.current)}</div><small>${state.end} · ${money(a.balance)}</small>`:money(a.balance);
   const remove=manage?`<button class="removeAccount" data-delete="${a.id}" ${a.deleteBlocker?'disabled':''}>${icon('trash')}Delete</button>`:'';
   return `<div class="account"><i class="adjustment">${icon('wallet')}</i><div>${accountName(a)}${note}</div><b>${amount}</b>${remove}</div>`;
 }).join('') || `<div class="empty">${currency.value} · ${tr('No accounts.')} ${tr('Add account')}</div>`;
 const deleted=state.directory.filter(a=>a.deleted&&a.currency===currency.value);
 $('#deleted').innerHTML=manage&&deleted.length?`<details><summary>${tr('Deleted accounts')} (${deleted.length})</summary>${deleted.map(a=>`<div class="account">${escapeText(a.name)}<div class="actions"><button data-reopen="${a.id}">Reopen</button><button class="plain" data-history="${a.id}">View history →</button></div></div>`).join('')}</details>`:'';
}

function render(){
 renderPage();
 translateLabels();
}
function renderPage(){
 const home=page==='Dashboard', accounts=page==='Accounts', extra=['Backups','Analytics','Categories','Income','Expenses','Settings','Reports'].includes(page);
 $('h1').textContent=page;
 document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('active',b.dataset.page===page));
 if(!state) return;
 $('#undo').disabled=!state.undo;
 $('#mode').textContent=state.demo?'Demo data':'Local data';
 $('#quick').lastChild.textContent=accounts||!state.accounts.some(a=>!a.deleted)?'Add account':'Add transaction';
 $('#metrics').hidden=$('#trend').hidden=$('#all').hidden=!home;
 $('#overview').hidden=!home&&!accounts;
 $('#transactions').hidden=accounts||extra;
 $('#movements').hidden=!home;
 $('#overview').classList.toggle('full',accounts);
 $('#accounts').hidden=false;
 $('#create').hidden=accounts;
 $('#extra').hidden=!extra;
 if(extra){
   if(['Settings','Reports'].includes(page)){
     $('#extra').innerHTML=page==='Settings'?settingsPage():reportPage();
     return;
   }
   if(['Income','Expenses'].includes(page)){
     $('#extra').innerHTML=planningPage(page==='Income'?'income':'expense');
     return;
   }
   $('#extra').innerHTML=page==='Categories'?categoryPage():page==='Analytics'?analytics():backups();
   return;
 }
 $('#metrics').innerHTML=[['income','Income'],['expense','Spending']].map(([key,title])=>
   `<article><div class="metric"><i class="${key}">${icon(key)}</i>${title}</div><strong>${money(key==='expense'?state.spending:state[key])}</strong></article>`).join('');
 $('#total').textContent=money(state.total);
 renderAccounts(accounts);
 if(home) renderMovements();
 $('#transactions h2').textContent=home?'Recent transactions':'All transactions';
 $('#filters').hidden=home;
 if(!home) filterTools();
 renderRows(home);
 if(home){applyWidgets();draw()}
}
function renderRows(home=false){
 const categories=new Map(state.categories.map(c=>[c.id,escapeText(c.name)]));
 const entries=home?state.entries.slice(0,5):filtered();
 $('#rows').innerHTML=entries.length?`<table><thead><tr><th>Description</th><th>Category</th><th>Account</th><th>Date</th><th class="amount">Amount</th><th></th></tr></thead><tbody>${
 entries.map(t=>`<tr>
 <td><div class="description"><i class="${t.kind}" title="${t.kind}">${t.kind==='exchange'?exchangeIcon(BigInt(t.minor)>0n):icon(t.kind)}</i><div>${home||t.opening?'':`<input type="checkbox" class="pick" value="${t.id}" aria-label="Select transaction">`}${t.opening?tr("Account opening"):escapeText(t.description)}${meta(t)}${t.other?'<br><small>'+movement(t)+'</small>':''}</div></div></td>
 <td>${t.parts.map(p=>categories.get(p.category)+(t.parts.length>1?' '+money(p.minor):'')).join('<br>')||tr(({opening:'Account opening',adjustment:'Adjustment',exchange:'Exchange',transfer:'Transfer'})[t.kind])}</td><td>${accountName(findAccount(t.account))}</td><td>${t.day}</td>
 <td class="amount ${t.kind}">${t.kind==='transfer'?'↔ '+money(-BigInt(t.minor)):(BigInt(t.minor)>0n?'+':'')+money(t.minor)}</td>
 <td><div class="actions">${t.opening?'':`<button class="plain" data-copy="${t.id}">Copy</button><button class="plain" data-edit="${t.id}">Edit</button>`}<button class="plain" data-id="${t.id}" aria-label="Remove transaction" title="Remove transaction">${icon('trash')}</button></div></td></tr>`).join('')
 }</tbody></table>`:`<div class="empty">${tr('No transactions in this period.')}</div>`;
 translateLabels($('#rows'));
}
function analytics(){
 const flows=state.entries.filter(t=>['income','expense'].includes(t.kind));
 const months=new Map(), buckets={income:new Map(),expense:new Map()};
 for(const t of flows){
   const month=t.day.slice(0,7), value=BigInt(t.minor)*(t.kind==='expense'?-1n:1n);
   if(!months.has(month)) months.set(month,{income:0n,expense:0n});
   months.get(month)[t.kind]+=value;
   const group=buckets[t.kind];
   for(const p of t.parts) group.set(p.category,(group.get(p.category)||0n)+BigInt(p.minor));
 }
 function breakdown(kind,title,total){
   const rows=[...buckets[kind]].sort((a,b)=>a[1]===b[1]?0:a[1]>b[1]?-1:1);
   const prev=state.comparison;
   const change=prev?BigInt(total)-BigInt(prev[kind]):0n;
   const delta=prev?`<p>${change>0n?'+':''}${money(change)} vs. ${prev.start} to ${prev.end}</p>`:'';
   return `<article><h2>${title}</h2><strong>${money(total)}</strong>${delta}${rows.map(([id,n])=>{
     const name=escapeText(state.categories.find(c=>c.id===id).name);
     const share=Number((n*1000n+BigInt(total)/2n)/BigInt(total))/10;
     return `<div class="bar"><span>${name}</span><b>${money(n)} · ${share}%</b><progress aria-label="${kind} share" value="${share}" max="100"></progress></div>`;
   }).join('')||'<p>No activity in this period.</p>'}</article>`;
 }
 return `<section class="analysis">${breakdown('expense','Spending by category',state.spending)}${breakdown('income','Income by source',state.income)}</section>
 <article><h2>Monthly cash flow</h2><p>${flows.length} income and spending records · Active months in the selected period only. Transfers, exchanges and adjustments are excluded.</p>
 <table><thead><tr><th>Month</th><th>Income</th><th>Spending</th><th>Income less spending</th></tr></thead><tbody>
 ${[...months].map(([m,r])=>`<tr><td>${m}</td><td class="income">${money(r.income)}</td><td class="expense">${money(r.expense)}</td><td>${money(r.income-r.expense)}</td></tr>`).join('')}</tbody></table></article>`;
}
function backups(){
 return `<article><div class="heading"><h2>Encrypted backups</h2><button id="backup">Back up now</button></div>
 <p>All currencies · ${state.storage==='linux'?`Keep a separate private backup of ~/.config/asset-tracker/${state.demo?'demo':'personal'}.key. You need it to restore your files.`:'Keep access to this Windows profile.'}</p>
 <p>The first change each day saves a copy of the previous ledger. Restoring also saves the current ledger.</p>
 ${state.backups.map((name,i)=>`<div class="account">${escapeText(name.slice(0,10))} · ${escapeText(name.slice(11,19).replaceAll('-',':'))}<b>${escapeText(name.split('_').at(-1).slice(0,-4))}</b><button data-restore="${i}">Restore</button></div>`).join('')||'<p>No backups yet.</p>'}</article>`;
}
function draw(pointer){
 const canvas = $('canvas'), w=canvas.clientWidth, h=canvas.clientHeight;
 if(!w || !state) return;
 const ctx=canvas.getContext('2d'), scale=devicePixelRatio;
 canvas.width=w*scale; canvas.height=h*scale; ctx.scale(scale,scale);
 const color = key=>getComputedStyle(document.body).getPropertyValue('--'+key);
 const points = Object.entries(state.history);
 const start = Date.parse(startDay()||points[0][0]), end = Date.parse(points.at(-1)[0]);
 if(Date.parse(points[0][0])>start) points.unshift([startDay(),'0']);
 const values=points.map(p=>Number(p[1]));
 let low=values.reduce((a,b)=>Math.min(a,b)), high=values.reduce((a,b)=>Math.max(a,b));
 if(low===high){low-=100;high+=100}
 const x = day=>6+(w-12)*(Date.parse(day)-start)/(end-start||1);
 const y = n=>12+(h-48)*(high-n)/(high-low);
 ctx.strokeStyle=color('line');
 for(let i=0;i<4;i++){ctx.beginPath();ctx.moveTo(0,12+(h-48)*i/3);ctx.lineTo(w,12+(h-48)*i/3);ctx.stroke()}
 const line=new Path2D();
 line.moveTo(6,y(values[0]));
 points.forEach(([day],i)=>{if(i) line.lineTo(x(day),y(values[i-1])); line.lineTo(x(day),y(values[i]))});
 line.lineTo(w-6,y(values.at(-1)));
 const ink=color('plot');
 ctx.strokeStyle=ink;ctx.lineWidth=2.5;ctx.stroke(line);
 line.lineTo(w-6,h-28);line.lineTo(6,h-28);line.closePath();
 const gradient=ctx.createLinearGradient(0,0,0,h-28);
 gradient.addColorStop(0,ink+'35');gradient.addColorStop(1,ink+'02');ctx.fillStyle=gradient;ctx.fill(line);
 ctx.fillStyle=color('muted');ctx.font='12px Segoe UI, sans-serif';
 const ticks=end===start?0:Math.min(Math.floor(w/80),(end-start)/86400000);
 for(let i=0;i<=ticks;i++){
   const f=i/(ticks||1);
   ctx.textAlign=i===0?'left':i===ticks?'right':'center';
   ctx.fillText(new Date(start+Math.round((end-start)*f/86400000)*86400000).toLocaleDateString(languagePicker.value,{month:'short',day:'numeric',timeZone:'UTC'}),f*w,h-5);
 }
 const index=pointer===undefined?points.length-1:points.reduce((best,p,i)=>Math.abs(x(p[0])-pointer)<Math.abs(x(points[best][0])-pointer)?i:best,0);
 ctx.beginPath();ctx.arc(end===start?w-6:x(points[index][0]),y(values[index]),4,0,2*Math.PI);ctx.fillStyle=ink;ctx.fill();
 $('output').textContent=pointer===undefined?'':points[index][0]+' · '+money(points[index][1]);
}

const options = rows=>rows.map(r=>`<option value="${r.id}">${escapeText(r.name)}</option>`).join('');
function entryFields(record,code,when){
 const box=document.createElement('fieldset');
 box.className='entryBox';
 const f=box.elements;
 const [from,to,debit,credit]=record?legs(record):[];
 const active=state.directory.filter(a=>!a.deleted);
 box.innerHTML=`<label>Type<select name="kind"><option value="expense">Spending</option><option value="income">Income</option><option value="adjustment">Balance adjustment</option><option value="transfer">Transfer</option><option value="exchange">Currency exchange</option></select></label>
 <label>From account · ${code}<select name="account" required>${options(active.filter(a=>a.currency===code))}</select></label>
 <label>Description<input name="description" maxlength="80"></label>
 <label>Category<select name="category" required></select></label>
 <label><span class="amountLabel">Amount</span><input name="value" inputmode="decimal" required></label>
 <label>To account<select name="target" required></select></label>
 <label>Amount received<input name="received" inputmode="decimal" required></label><div class="note"></div>`;
 if(record) f.kind.value=record.kind;
 detailFields(box,record,code);
 box.insertAdjacentHTML('beforeend',`<label>Date<input type="date" name="when" max="${iso(new Date())}" value="${when}" required></label>`);
 if(record){
   f.account.value=from;
   f.description.value=record.description;
   const signed=decimal(debit,code);
   f.value.value=record.kind==='adjustment'?signed:signed.replace(/^-/,'');
   if(record.kind==='exchange') f.received.value=decimal(credit,findAccount(to).currency);
 }
 function refresh(){
   const type=f.kind.value, adjust=type==='adjustment', exchange=type==='exchange', pair=exchange||type==='transfer';
   refreshDetails(box,type);
   f.description.required=!adjust&&!pair;
   f.description.placeholder=adjust?tr('Balance Adjustment'):pair?tr(type):'';
   f.target.disabled=f.target.parentElement.hidden=!pair;
   f.received.disabled=f.received.parentElement.hidden=!exchange;
   box.querySelector('.amountLabel').textContent=tr(type==='income'?'Net income':adjust?'Signed change':pair?'Amount sent':'Amount')+' · '+code;
   if(f.category.dataset.kind!==type){
     f.category.innerHTML='<option value="">'+tr('Select category')+'</option>'+options(state.categories.filter(c=>c.kind===type&&!c.archived));
     f.category.dataset.kind=type;
   }
   const targets=active.filter(a=>a.id!==Number(f.account.value)&&(a.currency!==code)===exchange);
   f.target.innerHTML=options(targets.map(a=>({...a,name:a.currency+' · '+a.name})));
   box.querySelector('.note').textContent=pair&&!targets.length?'Create another account '+(exchange?'in a different currency.':'in '+code+'.'):'';
 }
 f.kind.onchange=f.account.onchange=refresh;
 if(!record && page==='Income') f.kind.value='income';
 refresh();
 if(record?.category) f.category.value=record.category;
 if(to) f.target.value=to;
 return box;
}
function transactionEditor(record,edit){
 const code=record?findAccount(legs(record)[0]).currency:currency.value;
 const fields=$('#fields');
 fields.replaceChildren(entryFields(record,code,record?.day||iso(new Date())));
 if(edit) return;
 const more=document.createElement('button');
 more.id='addMore';
 more.type='button';
 more.textContent=tr('Add more transactions');
 fields.append(more);
 more.onclick=()=>{
   const last=more.previousElementSibling.elements;
   const box=entryFields(null,code,last.when.value);
   box.elements.account.value=last.account.value;
   box.elements.kind.value=last.kind.value;
   box.elements.kind.onchange();
   const remove=document.createElement('button');
   remove.type='button';
   remove.className='plain';
   remove.textContent=tr('Remove');
   remove.onclick=()=>box.remove();
   box.prepend(remove);
   more.before(box);
   translateLabels(box);
   box.elements.kind.focus();
 };
}
async function entryPayload(box){
 const row={};
 for(const input of box.elements){
   if(input.name&&!input.disabled) row[input.name]=input.value;
 }
 await collectDetails(box,row);
 return row;
}
function openForm(action,record){
 const titles={entry:'Add transaction',edit:'Edit transaction',account:'Add account',void:'Remove transaction',currency:'Add currency',delete_account:'Delete account',reopen:'Reopen account',restore:'Restore backup',backup:'Back up now'};
 $('dialog h2').textContent=tr(titles[action]);
 $('form p').textContent='';
 $('#save').textContent=['account','entry','edit','currency'].includes(action)?'Save':titles[action];
 const fields=$('#fields');
 if(action==='currency'){
   fields.innerHTML='<label>Currency code<input name="code" pattern="[a-zA-Z]{3}" maxlength="3" placeholder="JPY" required></label><label>Decimal places<select name="decimals"><option>0</option><option>1</option><option selected>2</option><option>3</option><option>4</option></select></label><p>Choose carefully. Precision cannot be changed later.</p>';
 }else if(action==='void'){
   fields.innerHTML=`<p>${escapeText(record.description)} · ${movement(record)||money(record.minor)}</p>All affected balances will be recalculated. The audit record will remain.`;
 }else if(['delete_account','reopen'].includes(action)){
   fields.innerHTML=escapeText(record.name)+(action==='reopen'?' will return to your account list.':' will leave the active list. History remains available. The balance must be zero.');
 }else if(action==='restore'){
   fields.innerHTML='Replace all currencies with '+escapeText(record.name)+'? A recovery copy will be saved first.';
 }else if(action==='backup'){
   fields.textContent='Save an encrypted copy of all currencies in this ledger?';
 }else{
   if(action==='account'){
     fields.innerHTML=`<label>Account name · ${currency.value}<input name="name" maxlength="40" required></label>
     <label>Opening balance<input name="opening" placeholder="0" inputmode="decimal"></label>
     <label>Date<input type="date" name="when" max="${iso(new Date())}" value="${iso(new Date())}" required></label>`;
   }else transactionEditor(record,action==='edit');
 }
 form.onsubmit=async e=>{
   e.preventDefault();
   let payload={action,currency:currency.value,version:state.version,...Object.fromEntries(new FormData(form))};
   if(action==='entry'&&record?.other) payload.currency=findAccount(legs(record)[0]).currency;
   if(record?.id && action!=='entry') payload.id=record.id;
   if(action==='restore') payload.name=record.name;
   $('#save').disabled=$('#cancel').disabled=true;
   try{
     if(['entry','edit'].includes(action)){
       const entries=await Promise.all(Array.from(fields.querySelectorAll('.entryBox'),entryPayload));
       payload=entries.length>1?{action:'batch',entries,version:state.version,currency:payload.currency}:{...payload,...entries[0]};
     }
     await api('/api',payload);
     dialog.close();
     if((payload.entries||[payload]).some(p=>p.when&&(p.when<startDay()||p.when>state.end))) period.value='';
     if(action==='restore') currency.value='EUR';
     await load(action==='currency'?payload.code.toUpperCase():undefined);
   }catch(err){$('form p').textContent=err.message}
   finally{$('#save').disabled=$('#cancel').disabled=false}
 };
 translateLabels(dialog);
 dialog.showModal();
}
dialog.oncancel=e=>{if($('#save').disabled)e.preventDefault()};
$('#cancel').onclick=()=>dialog.close();
$('#create').onclick=()=>openForm('account');
$('#newCurrency').onclick=()=>openForm('currency');
$('#quick').onclick=()=>openForm(page==='Accounts'||!state.accounts.some(a=>!a.deleted)?'account':'entry');
$('#rows').onclick=e=>{
 const b=e.target.closest('button');
 if(!b) return;
 if(b.dataset.receipt) return downloadReceipt(b.dataset.receipt);
 const t=state.entries.find(t=>t.id===Number(b.dataset.id||b.dataset.edit||b.dataset.copy));
 if(b.dataset.copy) return openForm('entry',{...t,receipt:null,day:iso(new Date())});
 if([t.account,t.other].some(id=>id&&findAccount(id).deleted)){
   alert('Reopen deleted accounts before changing their history.');
   return;
 }
 openForm(b.dataset.edit?'edit':'void',t);
};
$('#accounts').addEventListener('click',async e=>{
 const b=e.target.closest('button');
 if(b?.dataset.delete) openForm('delete_account',findAccount(b.dataset.delete));
 if(b?.dataset.reopen) openForm('reopen',findAccount(b.dataset.reopen));
 if(b?.dataset.history){
   period.value='';
   page='Transactions';
   await load();
   if(page==='Transactions'&&!$('#content').hidden){
     $('#accountFilter').value=b.dataset.history;
     renderRows();
   }
 }
});
$('#extra').onclick=e=>{
 const b=e.target.closest('button');
 if(b?.id==='export') return exportReport();
 if(b?.id==='resetWidgets'){localStorage.removeItem('widgets');render();return}
 if(b?.id==='toggleTheme'){$('#theme').click();render();return}
 if(b?.dataset.planAction) return planAction(b);
 if(b?.dataset.categoryOp) return editCategory(b);
 if(b?.id==='backup') openForm('backup');
 if(b?.dataset.restore) openForm('restore',{name:state.backups[b.dataset.restore]});
};
for(const b of document.querySelectorAll('nav button')) b.onclick=()=>{page=b.dataset.page;render()};
$('#all').onclick=()=>$('[data-page="Transactions"]').click();
$('#collapse').onclick=()=>document.body.classList.toggle('compact');
function theme(dark){
 document.documentElement.classList.toggle('dark',dark);
 const b=$('#theme');
 b.title=$('#theme span').textContent=dark?'Light mode':'Dark mode';
 b.setAttribute('aria-label',b.title);
 draw();
}
theme(localStorage.theme==='dark');
$('#theme').onclick=()=>{
 localStorage.theme=localStorage.theme==='dark'?'light':'dark';
 theme(localStorage.theme==='dark');
 translateLabels();
};
new ResizeObserver(()=>draw()).observe($('canvas'));
$('canvas').onpointermove=e=>draw(e.offsetX);
$('canvas').onpointerleave=()=>draw();
$("#undo").onclick=()=>operation("Undo "+state.undo+"?", "undo", "Restore the state before this change across all currencies.");
$('#extra').onchange=settingChange;
$('#fromDate').value=startDay();
$('#toDate').value=$('#toDate').max=$('#fromDate').max=iso(new Date());
$('#fromDate').onchange=$('#toDate').onchange=()=>load();
currency.onchange=period.onchange=$('#retry').onclick=load;
async function boot(){
 await load();
 if(state && localStorage.defaultCurrency && state.currencies[localStorage.defaultCurrency]!==undefined && localStorage.defaultCurrency!==currency.value) await load(localStorage.defaultCurrency);
}
boot();
