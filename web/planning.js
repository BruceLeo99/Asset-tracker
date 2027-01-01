function planningPage(kind,view){
 const amountText=n=>money(n,view.code);
 const income=kind==='income';
 const plans=view.plans.filter(p=>p.kind===kind);
 const due=view.dues.filter(d=>plans.some(p=>p.id===d.plan));
 const actual=view.entries.filter(t=>t.kind===kind);
 const total=BigInt(income?view.income:view.spending);
 const previous=view.comparison&&BigInt(view.comparison[kind]);
 const growth=previous?Number(((total-previous)*1000n)/previous)/10+'%':'—';
 const expected=due.reduce((sum,d)=>sum+BigInt(plans.find(p=>p.id===d.plan).net),0n);
 const confirmed=due.reduce((sum,d)=>sum+BigInt(d.actual||0),0n);
 const names=new Map(state.categories.map(c=>[c.id,escapeText(c.name)]));
 const byCategory=new Map();
 for(const t of actual) for(const part of t.parts){
   byCategory.set(part.category,(byCategory.get(part.category)||0n)+BigInt(part.minor));
 }
 return `<article><div class="heading"><h2>${income?'Net income':'Spending'}</h2><button data-plan-action="new" data-kind="${kind}" ${view.accounts.some(a=>!a.deleted)?'':'disabled'}>Add plan</button></div>
 <strong>${amountText(total)}</strong><p>Change from previous period · ${growth}</p>
 <div class="stats">${Object.entries(view.averages[kind]).map(([period,n])=>`<div>Average per ${period}<b>${n===null?'—':amountText(n)}</b></div>`).join('')}</div>
 <p>Only complete calendar periods count, including those with no transactions.</p></article>
 <section class="analysis"><article><h2>${income?'Sources':'Spending categories'}</h2>
 ${[...byCategory].map(([id,n])=>`<div class="bar"><span>${names.get(id)}</span><b>${amountText(n)}</b><progress aria-label="Share" max="1000" value="${n*1000n/total}"></progress></div>`).join('')||'<p>No posted activity.</p>'}</article>
 <article><h2>Planned payments</h2><p>Due in this period · ${amountText(expected)}</p><p>${income?'Received':'Paid'} against these plans · ${amountText(confirmed)}</p>
 ${due.map(d=>{
   const p=plans.find(p=>p.id===d.plan);
   return `<div class="account"><div>${escapeText(p.description)}<br><small>${d.due} · ${amountText(p.net)}</small></div>
   ${d.actual?`<b>${amountText(d.actual)}</b>`:`<button data-plan-action="settle" data-key="${p.id}" data-due="${d.due}">${income?'Receive':'Pay'}</button>`}</div>`;
 }).join('')||'<p>No payments due. Add a plan to track upcoming payments.</p>'}</article></section>
 <article><h2>All schedules · ${view.code}</h2>
 ${plans.map(p=>`<div class="account"><div>${escapeText(p.description)} · ${escapeText(findAccount(p.account).name)}<br><small>${p.frequency} from ${p.first_day} ${p.through?'through '+p.through:''}</small></div><b>${amountText(p.net)}</b><button data-plan-action="stop" data-key="${p.id}">Set end</button></div>`).join('')||'<p>No schedules yet.</p>'}</article>
 <article><h2>Posted activity</h2>${actual.map(t=>`<div class="account"><div>${escapeText(t.description)} · ${escapeText(findAccount(t.account).name)}<br><small>${t.day} · ${t.plan?'Scheduled':'One-time'} · ${escapeText([t.merchant,t.location].filter(Boolean).join(' · '))}</small></div><b>${amountText(t.minor)}</b></div>`).join('')||'<p>No transactions in this period.</p>'}</article>`;
}
function planAction(button,view){
 const {planAction:action,key,due,kind}=button.dataset;
 const p=view.plans.find(p=>p.id===+key);
 const today=iso(new Date());
 if(action==='new'){
   operation('Plan '+kind,'plan',`<label>Description<input name="description" required maxlength="80"></label>
   <label>Account<select name="account" required>${options(view.accounts.filter(a=>!a.deleted))}</select></label>
   <label>Category<select name="category" required>${options(state.categories.filter(c=>c.kind===kind&&!c.archived))}</select></label>
   <label>Expected net amount<input name="net" inputmode="decimal" required></label>
   <label>First due date<input type="date" name="first_day" value="${today}" required></label>
   <label>Repeat<select name="frequency"><option>once</option><option>weekly</option><option>monthly</option><option>yearly</option></select></label>`,{kind,currency:view.code});
 }else if(action==='stop'){
   operation('End '+p.description,'stop',`<label>Last included date<input name="through" type="date" value="${today}" required></label>`,{key,currency:view.code});
 }else{
   operation(p.description+' · '+due,'settle',`<label>Actual net amount<input name="value" inputmode="decimal" value="${decimal(p.net,view.code)}" required></label>
   <label>Posting date<input type="date" name="when" value="${today}" max="${today}" required></label>`,{key,due,currency:view.code});
 }
}
