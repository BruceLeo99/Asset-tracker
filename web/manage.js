function operation(title,action,html,extra={}){
 $('dialog h2').textContent=tr(title);
 $('form p').textContent='';
 $('#fields').innerHTML=html;
 $('#save').textContent='Confirm';
 form.onsubmit=async e=>{
   e.preventDefault();
   const data={action,version:state.version,currency:currency.value,...extra,...Object.fromEntries(new FormData(form))};
   $('#save').disabled=true;
   try{
     await api('/api',data);
     dialog.close();
     if(action==='undo'&&state.undo.startsWith('currency ')) currency.value='EUR';
     await load();
   }catch(err){$('form p').textContent=err.message}
   finally{$('#save').disabled=false}
 };
 translateLabels(dialog);
 dialog.showModal();
}
function categoryPage(){
 return ['income','expense'].map(kind=>`<article><div class="heading"><h2>${kind==='income'?'Income':'Expenses'}</h2><button data-kind="${kind}" data-category-op="create">Add category</button></div>
 ${state.categories.filter(c=>c.kind===kind).sort((a,b)=>a.name.localeCompare(b.name)).map(c=>
 `<div class="account">${escapeText(c.name)}${c.archived?' (archived)':''}<div class="actions">${(c.archived?['restore','delete']:['rename','merge','archive','delete']).map(op=>`<button class="plain" data-kind="${kind}" data-category-op="${op}" data-key="${c.id}">${op}</button>`).join('')}</div></div>`).join('')}</article>`).join('');
}
function editCategory(b){
 const {kind,categoryOp:op,key}=b.dataset;
 const c=state.categories.find(c=>c.id===Number(key));
 const active=state.categories.filter(r=>!r.archived&&r.kind===kind);
 let html='<p>Applies across all currencies.</p>';
 if(op==='create') html+='<label>Parent<select name="parent"><option value="">Top level</option>'+options(active.filter(r=>!r.parent))+'</select></label>';
 if(['create','rename'].includes(op)) html+='<label>Name<input name="name" maxlength="48" required></label>';
 if(op==='merge') html+='<label>Move all history and children to<select required name="target">'+options(active.filter(r=>r.id!==c.id&&r.parent===c.parent))+'</select></label>';
 operation(op+' · '+(c?.name||kind),'category',html,{kind,op,key});
 if(op==='rename') form.elements.namedItem('name').value=c.title;
}
function detailFields(box,record,code){
 const f=box.elements;
 box.insertAdjacentHTML('beforeend',`<div class="parts"></div>
 <label>Merchant or payer<input name="merchant" maxlength="80"></label><label>Location<input name="location" maxlength="80"></label>
 <label>Receipt · PDF, PNG or JPEG up to 2 MiB<input type="file" accept=".pdf,.png,.jpg,.jpeg"></label>
 ${record?.receipt?'<label><input type="checkbox" class="pick removeFile">Remove existing receipt</label>':''}`);
 f.merchant.value=record?.merchant||'';
 f.location.value=record?.location||'';
 // Keep existing split allocations editable without silently merging old records.
 const area=box.querySelector('.parts');
 area.dataset.kind=record?.kind||'';
 if(record?.parts.length>1){
   for(const p of record.parts){
     const el=document.createElement('div');
     el.className='split';
     el.innerHTML='<select required aria-label="Allocation category">'+options(state.categories.filter(c=>!c.archived&&c.kind===record.kind))+'</select><input required aria-label="Allocated amount" inputmode="decimal">';
     el.querySelector('select').value=p.category;
     el.querySelector('input').value=decimal(p.minor,code);
     area.append(el);
   }
 }
}
function refreshDetails(box,type){
 const area=box.querySelector('.parts');
 const useParts=area.children.length>0&&area.dataset.kind===type;
 area.hidden=!useParts;
 area.querySelectorAll('input,select').forEach(el=>el.disabled=!useParts);
 const cat=box.elements.category;
 cat.disabled=cat.parentElement.hidden=!['income','expense'].includes(type)||useParts;
}
async function collectDetails(box,payload){
 const parts=box.querySelectorAll('.parts:not([hidden]) .split');
 if(parts.length){
   payload.parts=Array.from(parts,el=>({category:el.querySelector('select').value,value:el.querySelector('input').value}));
   payload.category=payload.parts[0].category;
 }
 const file=box.querySelector('[type=file]').files[0];
 if(file){
   if(file.size>2097152) throw Error('Maximum receipt size is 2 MiB.');
   const content=await new Promise((resolve,reject)=>{
     const reader=new FileReader();
     reader.onload=()=>resolve(reader.result.split(',')[1]);
     reader.onerror=()=>reject(Error('Could not read receipt.'));
     reader.readAsDataURL(file);
   });
   payload.receipt={name:file.name,content};
 }else if(box.querySelector('.removeFile')?.checked) payload.receipt=false;
}
async function downloadReceipt(id){
 try{
   const r=await api('/api?receipt='+id);
   const link=document.createElement('a');
   link.href=URL.createObjectURL(new Blob([Uint8Array.from(atob(r.content),c=>c.charCodeAt(0))]));
   link.download=r.name;
   link.click();
   setTimeout(()=>URL.revokeObjectURL(link.href),30000);
 }catch(e){alert(e.message)}
}
function meta(t){
 const info=[t.merchant,t.location,t.possibleDuplicate?tr('Possible duplicate'):''].filter(Boolean).map(escapeText);
 if(t.receipt) info.push(`<button class="plain" data-receipt="${t.id}">Receipt</button>`);
 return info.length?'<br><small>'+info.join(' · ')+'</small>':'';
}
function selectedValues(menu){
 return new Set(Array.from(menu.querySelectorAll('input:checked'),item=>item.value));
}

function positionMenu(menu){
 if(!menu.open) return;
 const list=menu.querySelector('.menuItems');
 const rect=menu.getBoundingClientRect();
 const right=Math.min(document.documentElement.clientWidth,document.body.clientWidth)-12;
 list.style.left=Math.min(0,right-rect.left-list.offsetWidth)+'px';
 list.classList.toggle('above',rect.bottom+list.offsetHeight+12>innerHeight&&rect.top>innerHeight-rect.bottom);
}
document.addEventListener('toggle',event=>{
 if(event.target.matches('.multiMenu')) positionMenu(event.target);
},true);
window.addEventListener('resize',()=>document.querySelectorAll('.multiMenu[open]').forEach(positionMenu));

function updateFilter(menu){
 const choices=Array.from(menu.querySelectorAll('input:checked'));
 const summary=menu.querySelector('summary');
 summary.querySelector('span').textContent=choices.length===0?menu.dataset.all:
   choices.length===1?choices[0].parentElement.textContent:menu.dataset.label+' · '+choices.length;
 summary.setAttribute('aria-label',menu.dataset.label+' · '+summary.textContent);
 summary.title=choices.map(item=>item.parentElement.textContent).join(', ')||menu.dataset.all;
 menu.classList.toggle('hasChoices',choices.length>0);
 menu.querySelector('button').setAttribute('aria-pressed',String(!choices.length));
 positionMenu(menu);
}

function filterMenu(id,label,all,items,selection){
 const menu=document.createElement('details');
 menu.className='multiMenu';
 menu.id=id;
 menu.dataset.all=tr(all);
 menu.dataset.label=tr(label);
 menu.innerHTML='<summary><span></span></summary><div class="menuItems"><button type="button"></button></div>';
 const list=menu.querySelector('.menuItems');
 const clear=list.querySelector('button');
 clear.textContent=tr(all);
 clear.onclick=()=>{
   for(const input of list.querySelectorAll('input')) input.checked=false;
   updateFilter(menu);
   renderRows();
 };
 for(const {id,name} of items){
   const option=document.createElement('label');
   const input=document.createElement('input');
   input.type='checkbox';
   input.value=id;
   input.checked=selection?.has(String(id))||false;
   const text=document.createElement('span');
   text.textContent=name;
   option.append(input,text);
   list.append(option);
 }
 menu.onchange=()=>{
   updateFilter(menu);
   renderRows();
 };
 updateFilter(menu);
 return menu;
}

document.addEventListener('click',event=>{
 for(const menu of document.querySelectorAll('.multiMenu[open]')){
   if(!menu.contains(event.target)) menu.open=false;
 }
});
document.addEventListener('keydown',event=>{
 if(event.key!=='Escape') return;
 const menu=event.target.closest('.multiMenu[open]');
 if(menu){
   menu.open=false;
   menu.querySelector('summary').focus();
 }
});

function filterTools(){
 const filters=$('#filters');
 const codes=views().map(view=>view.code);
 const retain=filters.dataset.currency?.split(',').some(code=>codes.includes(code));
 const previous=id=>retain?selectedValues($('#'+id)):null;
 const names={income:'Income',expense:'Expenses',opening:'Account opening',adjustment:'Balance adjustment',transfer:'Transfer',exchange:'Currency exchange'};
 const types=Object.entries(names).map(([id,label])=>({id,name:tr(label)}));
 const accounts=state.directory.filter(a=>codes.includes(a.currency))
   .map(a=>({id:a.id,name:(codes.length>1?a.currency+' · ':'')+a.name+(a.deleted?' (deleted)':'')}));
 const categories=state.categories.map(c=>({id:c.id,name:tr(names[c.kind])+' · '+c.name}));
 const menus=[
   filterMenu('typeFilter','Type','All types',types,previous('typeFilter')),
   filterMenu('accountFilter','Account','All accounts',accounts,previous('accountFilter')),
   filterMenu('categoryFilter','Category','All categories',categories,previous('categoryFilter'))
 ];
 const query=retain?$('#query').value:'';
 const order=retain?$('#order').value:'Newest';
 filters.dataset.currency=codes.join(',');
 filters.innerHTML=`<input id="query" type="search" aria-label="Search" placeholder="Description, merchant, location">
 <select id="order" aria-label="Order"><option>Newest</option><option>Oldest</option><option>Largest</option><option>Smallest</option></select>
 <button id="bulk">Edit selected</button>`;
 $('#order').before(...menus);
 $('#query').value=query;
 $('#order').value=order;
 $('#query').oninput=$('#order').onchange=()=>renderRows();
 $('#bulk').onclick=()=>{
   const ids={}, seen=new Set();
   for(const box of document.querySelectorAll('#rows .pick:checked')){
     if(seen.has(box.value)) continue;
     seen.add(box.value);
     const {code}=viewFor(box);
     (ids[code]??=[]).push(Number(box.value));
   }
   if(!seen.size) return alert('Select transactions first.');
   const title=seen.size===1?'Edit transaction':'Edit '+seen.size+' transactions';
   operation(title,'bulk','<label>Change<select name="field"><option>description</option><option>day</option><option>merchant</option><option>location</option><option value="void">Remove transactions</option></select></label><label>New value<input name="value" required></label>',{ids});
   const f=form.elements;
   f.field.onchange=()=>{
     f.value.type=f.field.value==='day'?'date':'text';
     f.value.disabled=f.value.parentElement.hidden=f.field.value==='void';
   };
 };
}
function filtered(entries){
 const query=$('#query').value.trim().toLowerCase(), sort=$('#order').value;
 const types=selectedValues($('#typeFilter'));
 const accounts=selectedValues($('#accountFilter'));
 const categories=selectedValues($('#categoryFilter'));
 const rows=entries.filter(t=>
   (!types.size||types.has(t.kind))&&
   (!accounts.size||accounts.has(String(t.account))||accounts.has(String(t.other)))&&
   (!categories.size||t.parts.some(p=>categories.has(String(p.category))))&&
   [t.description,t.merchant,t.location].join(' ').toLowerCase().includes(query));
 if(sort==='Oldest') rows.reverse();
 const magnitude=t=>BigInt(t.minor.replace('-',''));
 if(['Largest','Smallest'].includes(sort)) rows.sort((a,b)=>magnitude(a)===magnitude(b)?0:(magnitude(a)>magnitude(b)?1:-1)*(sort==='Largest'?-1:1));
 return rows;
}
