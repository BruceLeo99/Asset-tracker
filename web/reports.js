const widgets={income:'Income',expense:'Spending',trend:'Balance history',accounts:'Accounts',movements:'Transfers and exchanges',transactions:'Recent transactions'};
function preferences(){
 return JSON.parse(localStorage.getItem('widgets')||'{}');
}
function applyWidgets(){
 const prefs=preferences();
 const visible=key=>prefs[key]!==false;
 for(const key of ['income','expense']){
   for(const node of document.querySelectorAll('#metrics .'+key)) node.closest('article').hidden=!visible(key);
 }
 for(const key of ['trend','accounts']){
   for(const panel of document.querySelectorAll('#overview .'+key)) panel.hidden=!visible(key);
 }
 for(const key of ['movements','transactions']) $('#'+key).hidden=!visible(key);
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
function reportPage(view){
 const amountText=n=>money(n,view.code);
 const rows=view.months;
 const categories=new Map();
 for(const entry of view.entries.filter(t=>t.kind==='expense')){
   for(const p of entry.parts) categories.set(p.category,(categories.get(p.category)||0n)+BigInt(p.minor));
 }
 return `<article><div class="heading"><h2>Cash and savings · ${view.code}</h2><button class="export">Export monthly CSV</button></div>
 <p>${view.start||'First record'} to ${view.end}. Tracked net worth includes recorded account balances only. No conversion between currencies.</p>
 <div class="stats"><div>Opening balance<b>${amountText(rows[0].opening)}</b></div><div>Income less spending<b>${amountText(view.savings)}</b></div>
 <div>Balance change<b>${amountText(BigInt(view.total)-BigInt(rows[0].opening))}</b></div><div>Closing balance<b>${amountText(view.total)}</b></div></div></article>
 <article><h2>Monthly history</h2><p>Boundary months include selected dates only. Transfers cancel across accounts. Exchange and adjustment amounts affect balances separately.</p>
 <table class="report"><thead><tr>${Object.values(reportColumns).map(title=>'<th>'+title+'</th>').join('')}</tr></thead><tbody>
 ${rows.slice().reverse().map(r=>'<tr>'+Object.keys(reportColumns).map(k=>'<td>'+(k==='month'?r[k]:k==='rate'?(r.rate===null?'—':r.rate+'%'):amountText(r[k]))+'</td>').join('')+'</tr>').join('')}</tbody></table></article>
 <section class="analysis"><article><h2>Spending by category</h2>${[...categories].map(([id,n])=>`<div class="account">${escapeText(state.categories.find(c=>c.id===id).name)}<b>${amountText(n)}</b></div>`).join('')||'<p>No spending recorded.</p>'}</article>
 <article><h2>Closing balances by account</h2>${view.accounts.map(a=>`<div class="account">${escapeText(a.name)}<b>${amountText(a.balance)}</b></div>`).join('')||'<p>No accounts.</p>'}</article></section>`;
}
function exportReport(view){
 const code=view.code;
 const lines=view.months.map(r=>[code,view.start,view.end,...Object.keys(reportColumns).map(k=>['rate','month'].includes(k)?r[k]:decimal(r[k],code))]);
 lines.unshift(['Currency','From','Through',...Object.values(reportColumns)]);
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([lines.map(row=>row.join(',')).join('\r\n')],{type:'text/csv'}));
 a.download='asset-tracker-'+code+'-'+view.end+'.csv';
 a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),30000);
}
