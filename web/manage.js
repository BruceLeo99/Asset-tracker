function operation(title,action,html,extra={}){
 $('dialog h2').textContent=title;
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
function detailFields(record,code){
 $('#fields').insertAdjacentHTML('beforeend',`<div id="parts"></div><button id="split" type="button">Split category</button>
 <label>Merchant or payer<input name="merchant" maxlength="80"></label><label>Location<input name="location" maxlength="80"></label>
 <label>Receipt · PDF, PNG or JPEG up to 2 MiB<input type="file" id="file" accept=".pdf,.png,.jpg,.jpeg"></label>
 ${record?.receipt?'<label><input type="checkbox" class="pick" id="removeFile">Remove existing receipt</label>':''}`);
 form.elements.merchant.value=record?.merchant||'';
 form.elements.location.value=record?.location||'';
 function line(p){
   const el=document.createElement('div');
   el.className='split';
   el.innerHTML='<select required aria-label="Allocation category">'+options(state.categories.filter(c=>!c.archived&&c.kind===form.elements.kind.value))+'</select><input required aria-label="Allocated amount" placeholder="Amount" inputmode="decimal"><button type="button">Remove</button>';
   if(p){
     el.querySelector('select').value=p.category;
     el.querySelector('input').value=decimal(p.minor,code);
   }
   el.querySelector('button').onclick=()=>{el.remove();refreshDetails(form.elements.kind.value)};
   $('#parts').append(el);
 }
 $('#split').onclick=()=>{
   if(!$('.split')) line();
   line();
   refreshDetails(form.elements.kind.value);
 };
 $('#parts').dataset.kind=record?.kind||'';
 if(record?.parts.length>1) record.parts.forEach(line);
}
function refreshDetails(type){
 const area=$('#parts');
 if(area.dataset.kind!==type) area.replaceChildren();
 area.dataset.kind=type;
 $('#split').hidden=!['income','expense'].includes(type);
 const cat=form.elements.category;
 cat.disabled=cat.parentElement.hidden=$('#split').hidden||!!$('.split');
}
async function collectDetails(payload,record){
 if($('.split')){
   payload.parts=Array.from(document.querySelectorAll('.split'),el=>({category:el.querySelector('select').value,value:el.querySelector('input').value}));
   payload.category=payload.parts[0].category;
 }
 const file=$('#file').files[0];
 if(file){
   if(file.size>2097152) throw Error('Maximum receipt size is 2 MiB.');
   const content=await new Promise((resolve,reject)=>{
     const reader=new FileReader();
     reader.onload=()=>resolve(reader.result.split(',')[1]);
     reader.onerror=()=>reject(Error('Could not read receipt.'));
     reader.readAsDataURL(file);
   });
   payload.receipt={name:file.name,content};
 }else if($('#removeFile')?.checked) payload.receipt=false;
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
 const info=[t.merchant,t.location,t.possibleDuplicate?'Possible duplicate':''].filter(Boolean).map(escapeText);
 if(t.receipt) info.push(`<button class="plain" data-receipt="${t.id}">Receipt</button>`);
 return info.length?'<br><small>'+info.join(' · ')+'</small>':'';
}
function filterTools(){
 $('#filters').innerHTML=`<input type="search" aria-label="Search" placeholder="Description, merchant, location">
 <select aria-label="Type"><option value="">All types</option><option>income</option><option>expense</option><option>adjustment</option><option>transfer</option><option>exchange</option></select>
 <select id="accountFilter" aria-label="Account"><option value="">All accounts</option>${options(state.directory.filter(a=>a.currency===currency.value).map(a=>({...a,name:a.name+(a.deleted?' (deleted)':'')})))}</select>
 <select aria-label="Category"><option value="">All categories</option>${options(state.categories)}</select>
 <select aria-label="Order"><option>Newest</option><option>Oldest</option><option>Largest</option><option>Smallest</option></select>
 <button id="bulk">Edit selected</button>`;
 $('#filters').oninput=()=>renderRows();
 $('#bulk').onclick=()=>{
   const ids=Array.from(document.querySelectorAll('#rows :checked'),el=>Number(el.value));
   if(!ids.length) return alert('Select transactions first.');
   operation('Edit '+ids.length+' transactions','bulk','<label>Change<select name="field"><option>description</option><option>day</option><option>merchant</option><option>location</option><option value="void">Remove transactions</option></select></label><label>New value<input name="value" required></label>',{ids});
   const f=form.elements;
   f.field.onchange=()=>{
     f.value.type=f.field.value==='day'?'date':'text';
     f.value.disabled=f.value.parentElement.hidden=f.field.value==='void';
   };
 };
}
function filtered(){
 const [query,kind,account,category,sort]=Array.from(document.querySelectorAll('#filters input,#filters select'),el=>el.value);
 const rows=state.entries.filter(t=>(!kind||t.kind===kind)&&(!account||[t.account,t.other].includes(+account))&&
   (!category||t.parts.some(p=>p.category===+category))&&[t.description,t.merchant,t.location].join(' ').toLowerCase().includes(query.toLowerCase()));
 if(sort==='Oldest') rows.reverse();
 const magnitude=t=>BigInt(t.minor.replace('-',''));
 if(['Largest','Smallest'].includes(sort)) rows.sort((a,b)=>magnitude(a)===magnitude(b)?0:(magnitude(a)>magnitude(b)?1:-1)*(sort==='Largest'?-1:1));
 return rows;
}
