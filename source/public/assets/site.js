'use strict';

const onWeb = ['http:', 'https:'].includes(location.protocol);

// Tawk.to live chat: load once on public web pages, not the admin or offline copy.
if (onWeb && document.body.dataset.page !== 'admin' &&
    !document.querySelector('script[src^="https://embed.tawk.to/"]')) {
  window.Tawk_API = window.Tawk_API || {};
  window.Tawk_LoadStart = new Date();
  const chatScript = document.createElement('script');
  chatScript.async = true;
  chatScript.src = 'https://embed.tawk.to/6b2332d6743f5c43c70820a9/1ka0nt5v6';
  chatScript.charset = 'UTF-8';
  chatScript.setAttribute('crossorigin', '*');
  document.head.appendChild(chatScript);
}

const moduleLabels = {
  enquiries:'Contact enquiries', registration:'Training registrations', partnerships:'Partnership applications',
  newsletter:'Newsletter subscribers', solutions:'Solutions', programmes:'Course catalogue',
  insights:'Research and publications', events:'News and events', resources:'Resource library',
  pages:'Website pages and SEO', settings:'WhatsApp settings', analytics:'Analytics', access:'Admin roles',
};
const pageLabels = {
  index:'Home', about:'About', framework:'Framework', solutions:'Solutions', academy:'Academy',
  insights:'Insights', resources:'Resources', partnerships:'Partnerships', 'news-events':'News and events', contact:'Contact',
};
const categories = new Set(['solutions','programmes','insights','events','resources']);
const collectionFields = {
  solutions:['title','summary','body'], programmes:['title','category','summary','body'],
  insights:['title','category','summary','body'], events:['title','category','summary','body'],
  resources:['title','category','summary','file'],
};

function element(tag, text, attrs = {}) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  for (const [key,value] of Object.entries(attrs)) node.setAttribute(key,value);
  return node;
}

async function api(path, method = 'GET', body) {
  if (!onWeb) throw new Error('This feature is available on the hosted website.');
  const options = {method};
  if (method !== 'GET') {
    options.headers = {'Content-Type':'application/json'};
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  if (!response.headers.get('Content-Type')?.includes('json')) throw new Error('This feature is available on the hosted website.');
  const result = await response.json();
  if (!response.ok) throw new Error(result.message || 'The request could not be completed.');
  return result;
}

const menu = document.querySelector('.menu-button');
if (menu) {
  const nav = document.getElementById('navigation');
  function setMenu(open) {
    nav.classList.toggle('open',open);
    menu.setAttribute('aria-expanded',String(open));
  }
  menu.addEventListener('click',() => setMenu(menu.getAttribute('aria-expanded')==='false'));
  document.addEventListener('keydown',event => {
    if (event.key==='Escape' && menu.getAttribute('aria-expanded')==='true') {
      setMenu(false);
      menu.focus();
    }
  });
}

const nodes = [...document.querySelectorAll('[data-dimension]')];
if (nodes.length) {
  const panels = [...document.querySelectorAll('[data-detail]')];
  function showDimension(id) {
    nodes.forEach(node => node.setAttribute('aria-current',String(node.dataset.dimension===id)));
    panels.forEach(panel => panel.hidden = panel.dataset.detail!==id);
  }
  function fromHash() {
    const id=location.hash.slice('#dimension-'.length);
    showDimension(nodes.some(node=>node.dataset.dimension===id)?id:nodes[0].dataset.dimension);
  }
  nodes.forEach(node=>node.addEventListener('click',event=>{
    event.preventDefault();
    history.replaceState(null,'',node.hash);
    showDimension(node.dataset.dimension);
  }));
  window.addEventListener('hashchange',fromHash);
  fromHash();
}

function makeCollectionCard(record,kind) {
  const slug = record.title.toLowerCase().replaceAll('&','and').trim().split(/\s+/).join('-');
  const card=element('article',null,{class:'feature-card',id:slug,'data-entry':'','data-category':record.category||''});
  if (record.category) card.append(element('span',record.category,{class:'card-kicker'}));
  card.append(element('h3',record.title));
  if (record.summary) card.append(element('p',record.summary));
  if (record.body) {
    const details=element('details');
    details.append(element('summary',kind==='insights'?'Read more':'View details'),element('p',record.body));
    card.append(details);
  }
  if (kind==='solutions') card.append(element('a','Discuss this solution',{class:'text-link',href:'contact.html?intent=Consultation'}));
  if (kind==='programmes') card.append(element('a','Register interest',{class:'text-link',href:'contact.html?intent=Training%20registration&programme='+encodeURIComponent(record.title)}));
  if (kind==='resources') card.append(element('a','Download PDF',{class:'text-link',href:'resources/'+record.file+'.pdf',download:''}));
  return card;
}

const collection=document.querySelector('[data-collection]');
if (collection) {
  const search=document.querySelector('[data-search]');
  const category=document.querySelector('[data-filter]');
  const empty=document.querySelector('[data-no-results]');
  function filter() {
    const query=search?.value.trim().toLowerCase()||'';
    const selected=category?.value||'';
    const entries=[...collection.querySelectorAll('[data-entry]')];
    entries.forEach(entry=>{
      entry.hidden=Boolean((query&&!entry.textContent.toLowerCase().includes(query))||(selected&&entry.dataset.category!==selected));
    });
    if (empty) empty.hidden=entries.length===0||entries.some(entry=>!entry.hidden);
  }
  search?.addEventListener('input',filter);
  category?.addEventListener('change',filter);
  if (onWeb) api('/api/content/'+collection.dataset.collection).then(({updated,value})=>{
    if (!updated) return;
    collection.replaceChildren(...value.map(record=>makeCollectionCard(record,collection.dataset.collection)));
    if (!value.length) collection.append(element('p',collection.dataset.collection==='events'?'No scheduled events are listed at the moment.':'No items have been published in this section.',{class:'empty'}));
    if (category) {
      category.replaceChildren(element('option','All categories',{value:''}),...[...new Set(value.map(record=>record.category).filter(Boolean))].map(name=>element('option',name)));
    }
    filter();
    const target=document.getElementById(location.hash.slice(1));
    if (target) target.scrollIntoView();
  }).catch(()=>{});
}

if (onWeb) {
  api('/api/config').then(value=>{
    if (!value.whatsapp) return;
    document.querySelectorAll('[data-whatsapp]').forEach(link=>{
      link.href='https://wa.me/'+value.whatsapp;
      link.hidden=false;
    });
  }).catch(()=>{});
}

const contact=document.querySelector('[data-contact]');
if (contact) {
  const params=new URLSearchParams(location.search);
  const fields=contact.elements;
  const status=contact.querySelector('.form-status');
  const submit=contact.querySelector('[type=submit]');
  if ([...fields.intent.options].some(option=>option.value===params.get('intent'))) fields.intent.value=params.get('intent');
  if (params.get('programme')) fields.programme.value=params.get('programme').slice(0,160);
  function syncIntent() {
    const newsletter=fields.intent.value==='Newsletter';
    const programme=fields.intent.value==='Training registration';
    contact.querySelector('h2').textContent=newsletter?'Subscribe to The Holistic Educator':programme?'Register interest':'Send an enquiry';
    contact.querySelector('[data-organ]').hidden=newsletter;
    contact.querySelector('[data-programme]').hidden=!programme;
    contact.querySelector('[data-message]').hidden=newsletter;
    fields.organisation.disabled=newsletter;
    fields.programme.disabled=!programme;
    fields.message.disabled=newsletter;
    fields.message.required=!newsletter;
    submit.textContent=newsletter?'Subscribe':programme?'Register interest':'Send enquiry';
  }
  syncIntent();
  fields.intent.addEventListener('change',syncIntent);
  if (!onWeb) {
    function updateHostedLink() {
      const hosted=new URL(document.querySelector('[rel=canonical]').href);
      hosted.searchParams.set('intent',fields.intent.value);
      if (fields.intent.value==='Training registration' && fields.programme.value) {
        hosted.searchParams.set('programme',fields.programme.value);
      }
      status.replaceChildren(element('a','Open the hosted form to submit your request',{href:hosted.href}));
      submit.hidden=true;
    }
    fields.intent.addEventListener('change',updateHostedLink);
    fields.programme.addEventListener('input',updateHostedLink);
    updateHostedLink();
  }
  contact.addEventListener('submit',async event=>{
    event.preventDefault();
    const payload=Object.fromEntries(new FormData(contact));
    payload.consent=fields.consent.checked;
    submit.disabled=true;
    status.textContent='Sending…';
    delete status.dataset.error;
    try {
      const result=await api('/api/contact','POST',payload);
      status.textContent=result.message;
      const intent=fields.intent.value;
      contact.reset();
      fields.intent.value=intent;
      syncIntent();
    } catch(error) {
      status.textContent=error.message;
      status.dataset.error='true';
    } finally {
      submit.disabled=false;
    }
  });
}

function control(label, name, value='', kind='input') {
  const wrapper=element('label',label);
  const field=element(kind,null,{name});
  field.value=value;
  wrapper.append(field);
  return {wrapper,field};
}

function csvValue(value) {
  const text=String(value??'');
  const safe=/^[=+@\-\t\r]/.test(text)? "'"+text : text;
  return '"'+safe.replaceAll('"','""')+'"';
}

function drawTable(rows,panel,module) {
  if (!rows.length) {
    panel.append(element('p','No records yet.',{class:'empty'}));
    return;
  }
  const keys=Object.keys(rows[0]);
  const table=element('table',null,{class:'admin-table'});
  const head=table.createTHead().insertRow();
  keys.forEach(key=>head.append(element('th',key.replaceAll('_',' '),{scope:'col'})));
  const body=table.createTBody();
  rows.forEach(record=>{
    const row=body.insertRow();
    keys.forEach(key=>row.insertCell().textContent=record[key]??'');
  });
  const wrap=element('div',null,{class:'table-wrap'});
  wrap.append(table);
  const download=element('button','Download CSV',{class:'button outline',type:'button'});
  download.addEventListener('click',()=>{
    const csv=[keys.map(csvValue).join(','),...rows.map(record=>keys.map(key=>csvValue(record[key])).join(','))].join('\r\n');
    const url=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));
    element('a',null,{href:url,download:'ihes-'+module+'.csv'}).click();
    setTimeout(()=>URL.revokeObjectURL(url),1000);
  });
  panel.append(download,wrap);
}

const admin=document.querySelector('[data-admin]');
if (admin) {
  const status=admin.querySelector('[data-admin-status]');
  const content=admin.querySelector('[data-admin-content]');
  const select=admin.querySelector('[data-admin-module]');
  const panel=admin.querySelector('[data-admin-panel]');
  let viewVersion=0;
  function setStatus(message,error=false) {
    status.textContent=message;
    status.dataset.error=String(error);
  }
  async function save(module,value,method='PUT') {
    const result=await api('/api/admin/'+module,method,value);
    setStatus(result.message);
  }
  function makeForm(label,callback) {
    const form=element('form',null,{class:'panel admin-form admin-content-form'});
    const saveButton=element('button',label,{type:'submit',class:'button primary'});
    const buttonBar=element('div',null,{class:'admin-actions'});
    buttonBar.append(saveButton);
    form.append(buttonBar);
    form.addEventListener('submit',async event=>{
      event.preventDefault();
      saveButton.disabled=true;
      try { await callback(form); }
      catch(error) { setStatus(error.message,true); }
      finally { saveButton.disabled=false; }
    });
    return {form,buttonBar};
  }
  function collectionForm(module,records) {
    const entries=element('div',null,{'data-records':''});
    const {form,buttonBar}=makeForm('Save '+module,async()=>{
      const value=[...entries.children].map(row=>({
        ...(row.dataset.icon?{icon:row.dataset.icon}:{}),
        ...Object.fromEntries([...row.querySelectorAll('input, textarea')].map(field=>[field.name,field.value])),
      }));
      await save(module,value);
    });
    function add(record={},open=false) {
      const entry=element('details',null,{class:'admin-entry'});
      entry.open=open;
      if (record.icon) entry.dataset.icon=record.icon;
      const summary=element('summary',record.title||'New record');
      entry.append(summary);
      collectionFields[module].forEach(key=>{
        const {wrapper,field}=control(key==='file'?'PDF file key':key[0].toUpperCase()+key.slice(1),key,record[key]||'',key==='body'?'textarea':'input');
        field.maxLength=key==='body'?3000:380;
        if (key==='title') {
          field.required=true;
          field.addEventListener('input',()=>summary.textContent=field.value||'New record');
        }
        if (key==='file') field.required=true;
        entry.append(wrapper);
      });
      const remove=element('button','Remove record',{class:'button outline',type:'button'});
      remove.addEventListener('click',()=>entry.remove());
      entry.append(remove);
      entries.append(entry);
    }
    records.forEach(record=>add(record));
    const addButton=element('button','Add record',{class:'button outline',type:'button'});
    addButton.addEventListener('click',()=>add({},true));
    buttonBar.append(addButton);
    form.prepend(entries);
    panel.append(form);
    if (module==='resources') {
      const {form:uploadForm}=makeForm('Upload PDF',async(current)=>{
        const file=current.elements.pdf.files[0];
        if (!file||file.size>500000) throw new Error('Choose a PDF no larger than 500 KB.');
        const base64=await new Promise((resolve,reject)=>{
          const reader=new FileReader();
          reader.onerror=()=>reject(new Error('Unable to read this file.'));
          reader.onload=()=>resolve(reader.result.split(',')[1]);
          reader.readAsDataURL(file);
        });
        const result=await api('/api/admin/upload','POST',{name:current.elements.key.value,base64});
        add({title:file.name.replace(/\.pdf$/i,''),file:result.file},true);
        setStatus('PDF uploaded. Save the resource record to list it.');
        current.reset();
      });
      const name=control('PDF file key (lowercase letters, numbers and hyphens)','key');
      name.field.required=true;
      const file=control('Choose PDF','pdf');
      file.field.type='file';
      file.field.accept='.pdf,application/pdf';
      file.field.required=true;
      uploadForm.prepend(name.wrapper,file.wrapper);
      panel.append(uploadForm);
    }
  }
  function pagesForm(data) {
    const {form}=makeForm('Save page changes',async()=> {
      const value=Object.fromEntries([...form.querySelectorAll('details')].map(row=>[
        row.dataset.pageKey,Object.fromEntries([...row.querySelectorAll('input, textarea')].map(field=>[field.name,field.value])),
      ]));
      await save('pages',value);
    });
    Object.entries(pageLabels).forEach(([key,label])=>{
      const row=element('details',null,{class:'admin-entry','data-page-key':key});
      row.append(element('summary',label));
      Object.entries({heading:'Page heading',description:'Introductory paragraph',title:'Browser title',seo:'Search description'}).forEach(([field,title])=>{
        const input=control(title,field,data[key]?.[field]||'',field==='description'?'textarea':'input');
        input.field.maxLength=500;
        row.append(input.wrapper);
      });
      form.insertBefore(row,form.lastElementChild);
    });
    panel.append(form);
  }
  function settingsForm(data) {
    const {form}=makeForm('Save settings',async current=>save('settings',{whatsapp:current.elements.whatsapp.value}));
    const input=control('WhatsApp business number (international format)','whatsapp',data.whatsapp||'');
    input.field.type='tel';
    form.prepend(input.wrapper);
    panel.append(form);
  }
  function accessForm() {
    const {form}=makeForm('Save role',async current=>{
      await save('access',{email:current.elements.email.value,role:current.elements.role.value});
      await loadModule();
    });
    const email=control('Account email','email');
    email.field.type='email';
    email.field.required=true;
    const role=control('Role','role','','select');
    ['Remove assigned role','Website Administrator','Content Editor','Academy Manager','Training Coordinator','Research Editor'].forEach((name,index)=>role.field.append(element('option',name,{value:index?name:''})));
    form.prepend(email.wrapper,role.wrapper);
    panel.append(form);
  }
  async function loadModule() {
    const version=++viewVersion;
    const module=select.value;
    panel.replaceChildren();
    setStatus('Loading '+moduleLabels[module]+'…');
    try {
      const {value}=await api('/api/admin/'+module);
      if (version!==viewVersion) return;
      setStatus(moduleLabels[module]);
      if (categories.has(module)) collectionForm(module,value);
      else if (module==='pages') pagesForm(value);
      else if (module==='settings') settingsForm(value);
      else {
        drawTable(value,panel,module);
        if (module==='access') accessForm();
        if (module==='newsletter') {
          const {form}=makeForm('Remove subscription',async current=>{
            await save(module,{email:current.elements.email.value},'POST');
            await loadModule();
          });
          const input=control('Email to unsubscribe','email');
          input.field.required=true;
          input.field.type='email';
          form.prepend(input.wrapper);
          panel.append(form);
        }
      }
    } catch(error) {
      if (version===viewVersion) setStatus(error.message,true);
    }
  }
  select.addEventListener('change',loadModule);
  admin.querySelector('[data-admin-refresh]').addEventListener('click',loadModule);
  api('/api/admin/session').then(({modules})=>{
    modules.forEach(module=>select.append(element('option',moduleLabels[module],{value:module})));
    content.hidden=false;
    loadModule();
  }).catch(error=>setStatus(error.message,true));
}
