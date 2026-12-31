const widgets={income:'Income',expense:'Spending',trend:'Balance history',accounts:'Accounts',movements:'Transfers and exchanges',transactions:'Recent transactions'};
function preferences(){
 return JSON.parse(localStorage.getItem('widgets')||'{}');
}
function applyWidgets(){
 const prefs=preferences();
 const visible=key=>prefs[key]!==false;
 for(const key of ['income','expense']){
   $('#metrics .'+key).closest('article').hidden=!visible(key);
 }
 for(const key of ['trend','accounts','movements','transactions']) $('#'+key).hidden=!visible(key);
 $('#metrics').hidden=!visible('income')&&!visible('expense');
 $('#metrics').classList.toggle('single',!visible('income')||!visible('expense'));
 $('#overview').hidden=!visible('accounts')&&!visible('trend');
 $('#overview').classList.toggle('single',!visible('accounts')||!visible('trend'));
}
function settingsPage(){
 const prefs=preferences();
 return `<article><h2>Dashboard widgets</h2><p>Choose what appears on this browser. Keep at least one widget visible.</p>
 ${Object.entries(widgets).map(([key,title])=>`<label class="choice"><input class="pick" type="checkbox" data-widget="${key}" ${prefs[key]===false?'':'checked'}>${title}</label>`).join('')}
 <button id="resetWidgets">Show all widgets</button></article>
 <article><h2>Preferences</h2><div class="account">${tr('Theme')}<button id="toggleTheme">${localStorage.theme==='dark'?'Use light mode':'Use dark mode'}</button></div>
 <label>Default currency<select id="defaultCurrency">${Object.keys(state.currencies).map(c=>`<option ${c===(state.currencies[localStorage.defaultCurrency]!==undefined?localStorage.defaultCurrency:'EUR')?'selected':''}>${c}</option>`).join('')}</select></label>
 <p>Changes are saved on this browser. Financial records and receipts stay in the encrypted ledger. Use Backups for dated recovery copies.</p></article>`;
}
function settingChange(e){
 const input=e.target;
 if(input.id==='defaultCurrency') localStorage.defaultCurrency=input.value;
 if(!input.dataset.widget) return;
 if(!document.querySelector('[data-widget]:checked')){
   input.checked=true;
   return;
 }
 localStorage.widgets=JSON.stringify({...preferences(),[input.dataset.widget]:input.checked});
}
const reportColumns={month:'Month',opening:'Opening',income:'Income',spending:'Spending',savings:'Savings',rate:'Saved %',exchange:'Exchange',adjustment:'Adjustments',closing:'Closing'};
function reportPage(){
 const rows=state.months;
 const categories=new Map();
 for(const entry of state.entries.filter(t=>t.kind==='expense')){
   for(const p of entry.parts) categories.set(p.category,(categories.get(p.category)||0n)+BigInt(p.minor));
 }
 return `<article><div class="heading"><h2>Cash and savings · ${currency.value}</h2><button id="export">Export monthly CSV</button></div>
 <p>${state.start||'First record'} to ${state.end}. Tracked net worth includes recorded account balances only. No conversion between currencies.</p>
 <div class="stats"><div>Opening balance<b>${money(rows[0].opening)}</b></div><div>Income less spending<b>${money(state.savings)}</b></div>
 <div>Balance change<b>${money(BigInt(state.total)-BigInt(rows[0].opening))}</b></div><div>Closing balance<b>${money(state.total)}</b></div></div></article>
 <article><h2>Monthly history</h2><p>Boundary months include selected dates only. Transfers cancel across accounts. Exchange and adjustment amounts affect balances separately.</p>
 <table class="report"><thead><tr>${Object.values(reportColumns).map(title=>'<th>'+title+'</th>').join('')}</tr></thead><tbody>
 ${rows.slice().reverse().map(r=>'<tr>'+Object.keys(reportColumns).map(k=>'<td>'+(k==='month'?r[k]:k==='rate'?(r.rate===null?'—':r.rate+'%'):money(r[k]))+'</td>').join('')+'</tr>').join('')}</tbody></table></article>
 <section class="analysis"><article><h2>Spending by category</h2>${[...categories].map(([id,n])=>`<div class="account">${escapeText(state.categories.find(c=>c.id===id).name)}<b>${money(n)}</b></div>`).join('')||'<p>No spending recorded.</p>'}</article>
 <article><h2>Closing balances by account</h2>${state.accounts.map(a=>`<div class="account">${escapeText(a.name)}<b>${money(a.balance)}</b></div>`).join('')||'<p>No accounts.</p>'}</article></section>`;
}
function exportReport(){
 const code=currency.value;
 const lines=state.months.map(r=>[code,state.start,state.end,...Object.keys(reportColumns).map(k=>['rate','month'].includes(k)?r[k]:decimal(r[k],code))]);
 lines.unshift(['Currency','From','Through',...Object.values(reportColumns)]);
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([lines.map(row=>row.join(',')).join('\r\n')],{type:'text/csv'}));
 a.download='asset-tracker-'+code+'-'+state.end+'.csv';
 a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
