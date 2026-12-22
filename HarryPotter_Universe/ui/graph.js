function graph(parent,rows){
 const all=rows.flatMap(r=>[r.evidence].flat(Infinity)).filter(e=>e?._rel&&e.from&&e.to)
 const unique=new Map(all.map(e=>[JSON.stringify([e.from,e._rel,e.to,e.source,e.rule]),e]))
 if(!unique.size){add(parent,'p',t('noGraph'),'hint');return}
 const edges=[...unique.values()].slice(0,80)
 const top=add(parent,'div','','tools')
 add(top,'b',t('graph')+' ('+unique.size+')')
 if(edges.length<unique.size)add(parent,'span',t('limit'))
 const minus=add(top,'button','−'),plus=add(top,'button','+'),fit=add(top,'button',t('fit'))
 minus.setAttribute('aria-label',t('zoomOut'))
 plus.setAttribute('aria-label',t('zoomIn'))
 const wrap=add(parent,'div','','viewport')
 const g=new dagre.graphlib.Graph({multigraph:true})
 g.setGraph({rankdir:edges.length>4?'TB':'LR',nodesep:22,ranksep:56,marginx:20,marginy:23})
 const colors={Wikidata:'#eac079',Inferred:'#c3a7ff',Explicit:'#74d9c0'}
 edges.forEach((e,i)=>{
  for(const name of [e.from,e.to])g.setNode('n:'+name,{label:entity(name),width:Math.max(115,entity(name).length*8+24),height:42})
  const type=e.source==='wikidata'?'Wikidata':e.inferred?'Inferred':'Explicit'
  const label=t(e._rel)+(e.rule?' · '+e.rule:'')
  g.setEdge('n:'+e.from,'n:'+e.to,{width:label.length*7.3+18,height:23,labelpos:'c',label,type,e},String(i))
 })
 dagre.layout(g)
 const W=g.graph().width,H=g.graph().height
 function svg(tag,attrs,root,text){
  const node=document.createElementNS('http://www.w3.org/2000/svg',tag)
  for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v)
  if(text)node.textContent=text
  root.append(node);return node
 }
 const canvas=svg('svg',{viewBox:'0 0 '+W+' '+H,role:'img','aria-label':'Neo4j · '+t('graph')},wrap)
 let scale=1
 function resize(v){scale=Math.max(.1,Math.min(v,3));canvas.setAttribute('width',W*scale);canvas.setAttribute('height',H*scale)}
 const reset=()=>resize(Math.min(1.15,(wrap.clientWidth||650)/W,400/H))
 minus.onclick=()=>resize(scale/1.25);plus.onclick=()=>resize(scale*1.25);fit.onclick=reset
 requestAnimationFrame(()=>{reset();if(scale<.64)resize(.75)})
 const defs=svg('defs',{},canvas)
 const uid='g'+crypto.randomUUID()
 for(const [type,color] of Object.entries(colors)){
  const m=svg('marker',{id:uid+type,viewBox:'0 0 10 10',refX:10,refY:5,markerWidth:6,markerHeight:6,orient:'auto'},defs)
  svg('path',{d:'M0 0 L10 5 L0 10Z',fill:color},m)
 }
 const hint=add(parent,'div',t('graphHint'),'hint')
 for(const id of g.edges()){
  const d=g.edge(id),color=colors[d.type]
  svg('polyline',{points:d.points.map(p=>[p.x,p.y].join(',')).join(' '),stroke:color,'stroke-width':1.7,fill:'none','marker-end':'url(#'+uid+d.type+')'},canvas)
 }
 for(const id of g.edges()){
  const d=g.edge(id),color=colors[d.type],e=d.e
  const group=svg('g',{tabindex:0,role:'button','aria-label':d.label},canvas)
  svg('rect',{x:d.x-d.width/2,y:d.y-12,width:d.width,height:24,rx:6,fill:'#102032',stroke:color},group)
  svg('text',{x:d.x,y:d.y+4,fill:color,'text-anchor':'middle','font-size':11,'font-family':'monospace'},group,d.label)
  group.onclick=group.onfocus=()=>{hint.textContent=[entity(e.from)+' → '+entity(e.to),t(d.type),e._rel,e.rule|| (e.source!=='wikidata'?e.source:'')].filter(Boolean).join(' · ')}
 }
 for(const id of g.nodes()){
  const d=g.node(id)
  svg('rect',{x:d.x-d.width/2,y:d.y-21,width:d.width,height:42,rx:21,fill:'#1c3148',stroke:'#65819c'},canvas)
  svg('text',{x:d.x,y:d.y+5,fill:'#fff4d9','text-anchor':'middle','font-size':14},canvas,d.label)
 }
}
