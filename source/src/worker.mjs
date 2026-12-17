const allowedIntents = new Set(['General enquiry','Consultation','Training request','Training registration','Partnership','Collaboration','Invite IHES to speak','Institutional assessment','Newsletter']);
const ownerRole = 'Super Administrator';
const moduleRoles = {
  'Website Administrator': ['solutions','pages','programmes','insights','events','resources','settings','analytics','enquiries','registration','partnerships','newsletter'],
  'Content Editor': ['solutions','pages','events','resources'],
  'Academy Manager': ['programmes','registration','events'],
  'Training Coordinator': ['registration','events'],
  'Research Editor': ['insights','resources']
};
const collections = new Set(['solutions','programmes','insights','events','resources']);
const pageKeys = new Set(['index','about','framework','solutions','academy','insights','resources','partnerships','news-events','contact']);
const enquiryGroups = {
  enquiries: ['General enquiry','Consultation','Training request','Invite IHES to speak','Institutional assessment'],
  registration: ['Training registration'],
  partnerships: ['Partnership','Collaboration'],
};
const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const list = value => typeof value === 'string' ? value.trim() : '';
const escapeHtml = str => str.replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[char]);
function json(payload, status = 200) {
  return Response.json(payload, {status, headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}});
}
function problem(message,status) {
  return json({message},status);
}
async function readSetting(env,key,fallback) {
  if (!env.DB) return fallback;
  const row = await env.DB.prepare('SELECT value FROM content WHERE key = ?').bind(key).first();
  return row ? JSON.parse(row.value) : fallback;
}
async function putSetting(env,key,value) {
  await env.DB.prepare('INSERT INTO content(key,value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value = excluded.value, changed_at = CURRENT_TIMESTAMP').bind(key,JSON.stringify(value)).run();
}
async function getRole(request,env) {
  if (!request.headers.get('oai-authenticated-user-id')) return '';
  const email=list(request.headers.get('oai-authenticated-user-email')).toLowerCase();
  if (!email) return '';
  if (env.IHES_OWNER_EMAIL && email === env.IHES_OWNER_EMAIL.toLowerCase()) return ownerRole;
  const row = await env.DB.prepare('SELECT role FROM roles WHERE email = ?').bind(email).first();
  return row?.role ?? '';
}
async function parseBody(request,maxBytes=160000) {
  const body=await request.arrayBuffer();
  if (body.byteLength > maxBytes) throw new Error('The request is too large.');
  return JSON.parse(new TextDecoder().decode(body));
}
async function capture(request,env) {
  const payload=await parseBody(request,20000);
  if (payload.website) return json({message:'Thank you. Your request has been received.'});
  const {intent,name,email,organisation,programme,message}=Object.fromEntries(['intent','name','email','organisation','programme','message'].map(key=>[key,list(payload[key])]));
  if (!allowedIntents.has(intent) || !name || name.length>120 || email.length>254 || !emailPattern.test(email) || organisation.length>160 || programme.length>160 || message.length>3000 || (intent !== 'Newsletter' && !message) || payload.consent !== true) {
    return problem('Enter the required information and confirm the privacy consent.',400);
  }
  if (intent === 'Newsletter') {
    await env.DB.prepare('INSERT OR IGNORE INTO subscribers(email,name) VALUES (?,?)').bind(email.toLowerCase(),name).run();
    return json({message:'You’re subscribed to The Holistic Educator.'},201);
  }
  await env.DB.prepare('INSERT INTO enquiries(intent,name,email,organisation,programme,message) VALUES (?,?,?,?,?,?)').bind(intent,name,email.toLowerCase(),organisation,programme,message).run();
  return json({message: intent === 'Training registration' ? 'Your programme interest has been registered.' : 'Thank you. Your request has been received.'},201);
}
async function adminRead(env,module) {
  if (collections.has(module)) return json({value:await readSetting(env,module,catalogue[module])});
  if (module === 'pages' || module === 'settings') return json({value:await readSetting(env,module,{})});
  if (module === 'access') return json({value:(await env.DB.prepare('SELECT email, role FROM roles ORDER BY email LIMIT 1000').all()).results});
  if (module === 'analytics') return json({value:(await env.DB.prepare('SELECT day,path,views FROM analytics ORDER BY day DESC,views DESC LIMIT 1000').all()).results});
  if (module === 'newsletter') return json({value:(await env.DB.prepare('SELECT email,name,created_at FROM subscribers ORDER BY created_at DESC LIMIT 1000').all()).results});
  const group=enquiryGroups[module];
  return json({value:(await env.DB.prepare('SELECT id,intent,name,email,organisation,programme,message,created_at FROM enquiries WHERE intent IN ('+group.map(()=>'?').join(',')+') ORDER BY id DESC LIMIT 1000').bind(...group).all()).results});
}
async function adminSave(env,module,value) {
  if (collections.has(module)) {
    const validFields = ['title','category','summary','body','icon','file'];
    if (!Array.isArray(value) || value.length>120 || value.some(x=>!x || typeof x!=='object' || !list(x.title) || validFields.some(k=>x[k]!==undefined&&(typeof x[k]!=='string'||x[k].length>(k==='body'?3000:380))))) return problem('Enter a title and valid text for each record.',400);
    if (module==='resources' && value.some(x=>typeof x.file!=='string'||!(/^(?:uploaded\/)?[a-z0-9-]+$/.test(x.file)))) return problem('Each resource needs a valid PDF filename.',400);
    const clean=value.map(x=>Object.fromEntries(validFields.filter(k=>typeof x[k]==='string').map(k=>[k,x[k].trim()])));
    await putSetting(env,module,clean);
    return json({message:'Changes saved.'});
  }
  if (!value || typeof value !== 'object' || Array.isArray(value)) return problem('Supply a valid record.',400);
  if (module==='settings') {
    const whatsapp=list(value.whatsapp).replace(/[+\s()-]/g,'');
    if (whatsapp && !/^[1-9][0-9]{7,14}$/.test(whatsapp)) return problem('Enter a WhatsApp number in international format.',400);
    await putSetting(env,module,{whatsapp});
  }
  if (module==='pages') {
    const clean={};
    for (const [key,entry] of Object.entries(value)) {
      if (!pageKeys.has(key) || !entry || typeof entry!=='object') return problem('A page key is invalid.',400);
      clean[key]={};
      for (const field of ['heading','description','title','seo']) {
        const text=list(entry[field]);
        if (text.length>500) return problem('Page text must be 500 characters or fewer per field.',400);
        if (text) clean[key][field]=text;
      }
    }
    await putSetting(env,module,clean);
  }
  if (module==='access') {
    const email=list(value.email).toLowerCase();
    const role=list(value.role);
    if (!emailPattern.test(email) || email.length>254 || (role&&!Object.hasOwn(moduleRoles,role))) return problem('Enter a valid email and role.',400);
    if (email===env.IHES_OWNER_EMAIL?.toLowerCase()) return problem('The site owner already has administrator access.',400);
    if (role) await env.DB.prepare('INSERT INTO roles(email,role) VALUES (?,?) ON CONFLICT(email) DO UPDATE SET role = excluded.role').bind(email,role).run();
    else await env.DB.prepare('DELETE FROM roles WHERE email = ?').bind(email).run();
  }
  return json({message:'Changes saved.'});
}
async function upload(env,payload) {
  const name=list(payload.name);
  const base64=list(payload.base64);
  if (!/^[a-z0-9][a-z0-9-]{0,74}$/.test(name) || !/^JVBERi0[A-Za-z0-9+/=]+$/.test(base64) || base64.length > 700000) return problem('Upload a PDF no larger than 500 KB with a unique filename.',400);
  const result=await env.DB.prepare('INSERT OR IGNORE INTO uploads(name,base64) VALUES (?,?)').bind(name,base64).run();
  if (!result.meta.changes) return problem('A resource with that filename already exists.',409);
  return json({file:'uploaded/'+name});
}
async function api(request,env,path) {
  const {method}=request;
  if (['PUT','POST'].includes(method) && (request.headers.get('Origin') !== new URL(request.url).origin || !request.headers.get('Content-Type')?.startsWith('application/json'))) return problem('Invalid request origin or format.',403);
  if (!env.DB) return problem('Website storage is unavailable.',503);
  if (path==='/api/config' && method==='GET') return json(await readSetting(env,'settings',{}));
  if (path==='/api/contact' && method==='POST') return capture(request,env);
  if (path.startsWith('/api/content/') && method==='GET') {
    const key=path.split('/').at(-1);
    if (!collections.has(key)) return problem('Not found.',404);
    const version=await readSetting(env,key,null);
    return json({updated:Boolean(version),value:version});
  }
  if (!path.startsWith('/api/admin/')) return problem('Not found.',404);
  const role=await getRole(request,env);
  if (!role) return problem('Administrator access is required.',403);
  const modules=role===ownerRole?[...Object.keys(enquiryGroups),'newsletter',...collections,'pages','settings','analytics','access']:moduleRoles[role]??[];
  const module=path.split('/').at(-1);
  if (module==='session' && method==='GET') return json({role,modules});
  if (module==='upload' && method==='POST' && modules.includes('resources')) return upload(env,await parseBody(request,710000));
  if (!modules.includes(module)) return problem('You do not have access to this module.',403);
  if (method==='GET') return adminRead(env,module);
  if (method==='PUT' && (collections.has(module)||['pages','settings','access'].includes(module))) return adminSave(env,module,await parseBody(request));
  if (method==='POST' && module==='newsletter') {
    const email=list((await parseBody(request,2000)).email).toLowerCase();
    if (!emailPattern.test(email)) return problem('Enter a valid email.',400);
    await env.DB.prepare('DELETE FROM subscribers WHERE email = ?').bind(email).run();
    return json({message:'Subscription removed.'});
  }
  return problem('Method unavailable.',405);
}
function pageOverrides(markup,copy) {
  const edits=[
    ['heading',/<h1>[^]*?<\/h1>/,'<h1>','</h1>'],
    ['description',/<p>(?:(?!<\/p>)[^])*?<\/p>/,'<p>','</p>'],
    ['title',/<title>[^]*?<\/title>/,'<title>','</title>'],
    ['seo',/<meta name="description" content="[^"]*">/,'<meta name="description" content="','">']
  ];
  for (const [key,pattern,before,after] of edits) {
    if (!copy[key]) continue;
    if (key==='description') markup=markup.replace(/(<\/h1>[^]*?)(<p>[^]*?<\/p>)/,(_,prefix)=>prefix+before+escapeHtml(copy[key])+after);
    else markup=markup.replace(pattern,()=>before+escapeHtml(copy[key])+after);
  }
  return markup;
}
export default {
  async fetch(request,env,ctx) {
    const {pathname}=new URL(request.url);
    try {
      if (pathname.startsWith('/api/')) return await api(request,env,pathname);
      if (!['GET','HEAD'].includes(request.method)) return problem('Method unavailable.',405);
      const uploadPath=/^\/resources\/uploaded\/([a-z0-9-]+)\.pdf$/.exec(pathname);
      if (uploadPath && env.DB) {
        const row=await env.DB.prepare('SELECT base64 FROM uploads WHERE name = ?').bind(uploadPath[1]).first();
        if (!row) return problem('Resource not found.',404);
        return new Response(request.method==='HEAD'?null:Uint8Array.from(atob(row.base64),c=>c.charCodeAt(0)),{headers:{'Content-Type':'application/pdf','X-Content-Type-Options':'nosniff','Content-Disposition':'attachment; filename="'+uploadPath[1]+'.pdf"'}});
      }
      const path=pathname==='/'?'/index.html':pathname;
      if (!Object.hasOwn(assets,path)) return new Response('Page not found.',{status:404});
      const item=assets[path];
      let payload=item.binary?Uint8Array.from(atob(item.body),c=>c.charCodeAt(0)):item.body;
      const isPage=path.endsWith('.html');
      if (isPage && env.DB && path!=='/admin.html') {
        const key=path.slice(1,-5);
        const pageCopy=await readSetting(env,'pages',{}).catch(()=>({}));
        if (pageCopy[key]) payload=pageOverrides(payload,pageCopy[key]);
        if (request.method==='GET' && request.headers.get('Sec-Fetch-Dest')!=='empty') {
          const day=new Date().toISOString().slice(0,10);
          ctx.waitUntil(env.DB.prepare('INSERT INTO analytics(day,path,views) VALUES (?,?,1) ON CONFLICT(day,path) DO UPDATE SET views = views + 1').bind(day,path).run().catch(()=>{}));
        }
      }
      return new Response(request.method==='HEAD'?null:payload,{headers:{
        'Content-Type':item.type,'X-Content-Type-Options':'nosniff','Referrer-Policy':'strict-origin-when-cross-origin',
        'Cache-Control':isPage?'no-cache':'public, max-age=3600'
      }});
    } catch (error) {
      if (error instanceof SyntaxError || error.message==='The request is too large.') return problem('Invalid or oversized request.',400);
      console.error('IHES request failed',error.name);
      return problem('The service is temporarily unavailable. Please try again.',503);
    }
  }
};
