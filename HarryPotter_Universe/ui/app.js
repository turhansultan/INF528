const $=id=>document.getElementById(id), modal=$('modal'), body=$('body')
const icons={
book:'M12 7Q7 4 2 5v14q5-1 10 2 5-3 10-2V5q-5-1-10 2v14 M12 1v3M6 1l1 2M18 1l-1 2',
arrow:'M3 12h17m-7-7 7 7-7 7',
clock:'M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l4 2',
key:'M14 14a6 6 0 1 0-4-4L2 18v4h4v-3h3v-3zM16 8h.1',
star:'M10 2Q10 12 1 12Q10 12 10 22Q10 12 19 12Q10 12 10 2M19 2v6m-3-3h6',
person:'M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21a8 6 0 0 1 16 0',
graph:'M15 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0M8 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0M22 18a3 3 0 1 1-6 0 3 3 0 1 1 6 0M10 8l-4 7m8-7 4 7M8 18h8',
globe:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20'}
function icon(id){return '<i><svg aria-hidden="true" viewBox="0 0 24 24"><path d="'+icons[id]+'"/></svg></i>'}
document.querySelectorAll('[data-icon]').forEach(i=>i.outerHTML=icon(i.dataset.icon))
let config,secret='',busy=false,active=null,status='connecting',notice=''
const entity=name=>language()==='fr'?(config.french_names[name]||name):name
function notify(code=''){notice=code;$('notice').textContent=t(code)}
function errorCode(e){return Object.hasOwn(messages,e.message)?e.message:'failed'}
function sample(r){
 const i=config.ids.indexOf(r.example||r.id)
 return i<0?null:config.locales[language()][i]
}
const question=r=>r.example?sample(r)[0]:r.question
const source=label=>label.split(' + ').map(kind=>t(kind)).join(' + ')
function checkNote(r){
 const note=r.auto_note
 if(note.startsWith('Cypher failed'))return t('checkQuery')
 if(note.startsWith('The generated query'))return t('checkEmpty')
 if(note.startsWith('Evidence source'))return t('checkSource',source(r.gold_provenance),source(r.label))
 if(note.startsWith('Path length'))return t('checkPath')
 if(note.startsWith('Missing explicit'))return t('checkWiki')
 return t(note.startsWith('Answer omitted')?'checkValues':'checkWording',note.split(' for ').pop().replace(/\.$/,''))
}
const historyList=[]
function add(parent,tag,text,cls=''){
 const el=document.createElement(tag);el.textContent=text;el.className=cls;parent.append(el);return el
}
function popup(title){$('title').textContent=title;body.replaceChildren();modal.showModal()}
$('close').onclick=()=>modal.close()
modal.onclose=()=>{if(!modal.open)body.replaceChildren()}
function settings(){
 popup(t('settings'))
 add(body,'p',t('privacy'))
 const link=add(body,'a',t('create'));link.href='https://platform.openai.com/api-keys';link.target='_blank';link.rel='noopener'
 const input=add(body,'input','');input.setAttribute('aria-label',t('key'));input.type='password';input.placeholder='sk-…';input.autocomplete='off';input.focus()
 const msg=add(body,'p','')
 const save=add(body,'button',t('save'),'gold')
 save.onclick=()=>{
  const value=input.value.trim()
  if(!/^sk-[!-~]+$/.test(value)||value.includes('...')){msg.textContent=t('badKey');return}
  secret=value;input.value='';$('keytext').textContent=t('saved');modal.close();notify('ready');$('q').focus()
 }
 input.onkeydown=e=>{if(e.key==='Enter')save.click()}
 if(secret)add(body,'button',t('remove'),'row').onclick=()=>{secret='';$('keytext').textContent=t('key');modal.close();notify()}
}
$('key').onclick=settings
const money=n=>n==null?'—':n.toLocaleString(language(),{style:'currency',currency:'USD',minimumFractionDigits:7,maximumFractionDigits:7})
const tokens=r=>r.prompt_tokens_total+r.completion_tokens_total
const mode=r=>t(r.pruning?'pruned':'full')
function tags(el,label){
 const line=add(el,'div','','tags')
 for(const kind of label.split(' + '))add(line,'span',t(kind),'badge '+kind)
}
// Render a separate evidence caption. Do not rewrite the model output or the test score.
function evidenceCaption(rows){
 if(rows.length!==1)return ''
 const row=rows[0],edges=[row.evidence].flat(Infinity).filter(e=>e?.from&&e.to)
 const house=edges.find(e=>e._rel==='MEMBER_OF'&&e.to===row.house)
 if(house&&Number.isInteger(row.entry_year)&&edges.filter(e=>e._rel==='MEMBER_OF').length===1)
  return t('schoolEvidence',entity(house.from),entity(house.to),row.entry_year)
 if(edges.length!==3)return ''
 const siblings=edges.find(e=>e._rel==='SIBLING_OF'&&e.source!=='wikidata')
 const children=edges.filter(e=>e._rel==='CHILD_OF'&&e.inferred===false&&e.source!=='wikidata')
 if(!siblings||children.length!==2)return ''
 const [a,b]=children
 if(new Set([a.from,b.from,a.to,b.to]).size!==4)return ''
 if(![a.to,b.to].includes(siblings.from)||![a.to,b.to].includes(siblings.to)||siblings.from===siblings.to)return ''
 return t('familyEvidence',...[a.from,b.from,a.to,b.to].map(entity))
}
function display(parent,r){
 const b=add(parent,'div','','output')
 add(b,'div',r.example?t('free',r.example):t(r.pruning?'prunedSchema':'fullSchema')+' · '+r.model+' · '+[...new Set(r.calls.map(c=>c.service_tier))].join(', '),'meta')
 tags(b,r.label)
 const lang=r.example?language():(r.lang||'en')
 if(lang!==language())add(b,'div',t('original',new Intl.DisplayNames([language()],{type:'language'}).of(lang)),'hint')
 const answer=r.example?sample(r)[1]:r.answer.replace(/^\[[^\]]+\] /,'')
 add(b,'p',answer).lang=lang
 const caption=r.example?'':evidenceCaption(r.rows)
 if(caption)add(b,'div',caption,'metric evidence-caption')
 if(r.rules?.length)add(b,'div',t('rules')+' · '+r.rules.join(', '),'hint')
 if(!r.example){
  add(b,'div',t('metric',number(r.wall_seconds,2),number(tokens(r)),money(r.estimated_usd)),'metric')
  const detail=add(b,'details','');add(detail,'summary',t('usage'))
  add(detail,'p',t('apiUsage',number(r.prompt_tokens_total),number(r.cached_tokens_total),number(r.completion_tokens_total),r.calls.length))
  add(detail,'p',t('prices'),'hint')
  if(r.schema_info?.fallback)add(b,'p',t('fallback'),'hint')
 }
 graph(b,r.rows)
 for(const [title,content,open] of [[t('cypher'),r.cypher,true],[t('rows',r.rows.length),JSON.stringify(r.rows,null,2),false]]){
  const d=add(b,'details','');add(d,'summary',title);add(d,'pre',content);d.open=open
 }
}
function show(list,scroll=true){
 active=list
 const box=$('result')
 const opened=scroll?[]:[...box.querySelectorAll('details')].map(d=>d.open)
 box.replaceChildren();box.hidden=false
 const r=list[0];add(box,'h2',question(r))
 if(list.length===2){
  const diff=tokens(r)-tokens(list[1])
  const cost=list.every(x=>x.estimated_usd!=null)?list.reduce((s,x)=>s+x.estimated_usd,0):null
  add(box,'div',t(diff===0?'equal':diff>0?'fewer':'more',number(Math.abs(diff)))+' '+t('total')+' ≈ '+money(cost),'metric')
 }
 const grid=add(box,'div','',list.length===2?'compare':'')
 list.forEach(x=>display(grid,x))
 if(r.gold_answer){
  add(box,'p',t('reference')+' · '+r.gold_answer)
  if(r.auto_note)add(box,'p',checkNote(r),'meta')
 }
 add(box,'button',t('edit'),'row').onclick=()=>{$('q').value=question(r);$('q').focus()}
 if(scroll)box.scrollIntoView({behavior:'smooth',block:'start'})
 else box.querySelectorAll('details').forEach((d,i)=>d.open=opened[i])
}
async function post(path,data={}){
 const res=await fetch('/'+path,{method:'POST',headers:{'Content-Type':'application/json','X-Session':config.token},body:JSON.stringify(data)})
 const r=await res.json()
 if(!res.ok)throw new Error(r.error||'refresh')
 return r
}
async function ask(payload){
 if(busy||!config)return
 const lang=language()
 busy=true;$('send').disabled=true;notify('example' in payload?'loading':'waiting');$('result').hidden=true
 try{
  const response=await post('ask',{...payload,lang})
  const list=response.results||[response]
  list.forEach(r=>r.lang=lang)
  notify(response.warning);historyList.unshift(list);if(historyList.length>30)historyList.pop();show(list)
 }catch(e){notify(errorCode(e))}
 finally{busy=false;$('send').disabled=false}
}
function updateSchema(){
 const pair=$('schema').value==='2'
 $('fee').textContent=t(pair?'pairFee':'fee')
 $('action').textContent=t(pair?'compare':'ask')
}
$('schema').onchange=updateSchema
$('ask').onsubmit=e=>{
 e.preventDefault()
 if(busy||!config)return
 const q=$('q').value.trim()
 if(!q){notify('empty');$('q').focus();return}
 if(!secret)return settings()
 ask({question:q,key:secret,pruning:$('schema').value==='1',compare:$('schema').value==='2'})
}
$('q').onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$('ask').requestSubmit()}}
$('history').onclick=()=>{
 popup(t('queries'))
 if(!historyList.length)add(body,'p',t('noQueries'))
 historyList.forEach(list=>add(body,'button',(list[0].example?t('reference'):list.length===2?t('comparison'):'GPT')+' · '+question(list[0]),'row').onclick=()=>{modal.close();show(list)})
}
let filter='',expanded=false
function examples(){
 const root=$('examples'),bar=$('filters')
 root.replaceChildren();bar.replaceChildren()
 for(const type of ['','Explicit','Inferred','Wikidata']){
  const b=add(bar,'button',t(type||'all'),'chip '+type)
  b.setAttribute('aria-pressed',String(type===filter))
  b.onclick=()=>{filter=type;expanded=!!type;examples()}
 }
 const qs=config.locales[language()]
 const ids=[2,3,1,...qs.map((_,i)=>i).filter(i=>![1,2,3].includes(i))].filter(i=>config.labels[i].includes(filter))
 $('all').textContent=expanded?t('less'):t('showAll',ids.length)
 $('all').hidden=ids.length<=3
 for(const i of ids.slice(0,expanded?ids.length:3)){
  const card=add(root,'button','','card')
  tags(card,config.labels[i]);card.append(qs[i][0]);card.onclick=()=>ask({example:i})
 }
}
function translate(){
 document.documentElement.lang=$('lang').value
 document.title=t('brand')+' · INF 528'
 document.querySelectorAll('[data-i]').forEach(el=>el.textContent=t(el.dataset.i))
 document.querySelectorAll('[data-label]').forEach(el=>el.setAttribute('aria-label',t(el.dataset.label)))
 $('q').placeholder=t('placeholder')
 $('keytext').textContent=t(secret?'saved':'key')
 $('status').textContent=t(status)
 updateSchema()
 notify(notice)
 if(config)examples()
 if(active&&!$('result').hidden)show(active,false)
}
$('lang').onchange=()=>{
 translate()
 try{localStorage.setItem('inf528.lang',language())}catch{}
}
$('all').onclick=()=>{expanded=!expanded;examples()}
let poll
function evaluation(){
 popup(t('evaluation'))
 add(body,'p',t('evalInfo'))
 add(body,'p',t('evalHint'),'hint')
 const languageNames=new Intl.DisplayNames([language()],{type:'language'})
 const panel=add(body,'div','')
 let previous=''
 async function update(){
  clearTimeout(poll)
  if(!panel.isConnected)return
  try{
   const s=await post('progress')
   if(!panel.isConnected)return
   const rows=s.results,running=s.status==='running'
   if(running)poll=setTimeout(update,2500)
   const stamp=s.status+rows.length
   if(stamp===previous)return
   previous=stamp;panel.replaceChildren()
   add(panel,'h3',t(s.status)+' · '+rows.length+'/30')
   if(s.lang)add(panel,'p',t('resultsLang')+' · '+languageNames.of(s.lang),'hint')
   const progress=add(panel,'progress','');progress.max=30;progress.value=rows.length
   if(s.error)add(panel,'p',t(s.error),'meta')
   if(rows.length){
    const table=add(panel,'table','')
    const h=add(table,'tr','')
    for(const title of ['schema','passed','tokens','time','cost'])add(h,'th',t(title))
    for(const kind of ['full','pruned']){
     const part=rows.filter(r=>r.mode===kind)
     const tr=add(table,'tr','')
     const sum=f=>part.reduce((n,r)=>n+f(r),0)
     for(const value of [t(kind),part.filter(r=>r.auto_correct).length+'/'+part.length,number(sum(tokens)),t('seconds',number(sum(r=>r.wall_seconds),1)),money(part.every(r=>r.estimated_usd!=null)?sum(r=>r.estimated_usd):null)])add(tr,'td',value)
    }
    add(panel,'p',t('review'),'hint')
    if(s.folder)add(panel,'pre',s.status==='done'?'bash run.command review runs/'+s.folder:'runs/'+s.folder)
    add(panel,'button',t('download'),'row').onclick=()=>{
     const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(s,null,2)],{type:'application/json'}));a.download='INF528-'+s.folder+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
    }
   }
   if(running){
    const stop=add(panel,'button',t('stop'),'row')
    stop.onclick=async()=>{try{await post('stop');stop.disabled=true;stop.textContent=t('stopping')}catch(e){add(panel,'p',t(errorCode(e)))}}
   }else if(!secret)add(panel,'button',t('enter'),'gold').onclick=settings
   else{
    const label=add(panel,'p',t('evalLang')+' ','hint')
    const select=add(label,'select','')
    select.setAttribute('aria-label',t('evalLang'))
    for(const code of languages)add(select,'option',languageNames.of(code)).value=code
    select.value=language()
    const start=add(panel,'button',t('start'),'gold')
    start.onclick=async()=>{
     if(!confirm(t('confirm',languageNames.of(select.value))))return
     start.disabled=true
     try{await post('evaluate',{key:secret,confirm:30,lang:select.value});previous='';await update()}
     catch(e){start.disabled=false;add(panel,'p',t(errorCode(e)))}
    }
   }
   for(const r of rows){
    const row=add(panel,'button',(r.auto_correct?'✓ ':'× ')+r.id+' · '+mode(r)+' · '+question(r),'row')
    row.onclick=()=>{modal.close();show([r])}
   }
  }catch(e){add(panel,'p',t(errorCode(e)))}
 }
 update()
}
try{
 const last=localStorage.getItem('inf528.lang')
 if(languages.includes(last))$('lang').value=last
}catch{}
translate()
fetch('/config').then(r=>r.json()).then(c=>{
 config=c;status='connected'
 $('model').innerHTML=icon('star');$('model').append(c.model+' · Flex')
 $('eval').onclick=evaluation;$('eval').disabled=false;$('send').disabled=false
 translate()
}).catch(()=>{status='offline';$('status').textContent=t(status)})
