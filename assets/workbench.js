const BASE=document.body.dataset.base;
const COLLECTION_COUNTS={cgt:Number(document.body.dataset.cgtCount),ai:Number(document.body.dataset.aiCount)};
const LATE_COUNT=Number(document.body.dataset.lateCount||0);
const SNAPSHOT=document.body.dataset.snapshot||'2026-12-28';
const THEMES={cgt:'细胞与基因治疗',mapping:'空间组学与病理',evaluation:'模型验证','clinical-ai':'临床 AI',mrna:'mRNA 与核酸治疗',delivery:'递送与制剂',editing:'基因与 RNA 编辑',ai:'AI4Bio',productivity:'研发生产率'};
const EVIDENCE_KINDS={regulatory:'监管决定',clinical:'人体临床',preclinical:'临床前 / 动物或细胞',computational:'计算与资源',opinion:'观点与评论'};
let lateUpdates=null;
const $=(s,root=document)=>root.querySelector(s);
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const KINDS={biology:'生物机制',technology:'技术平台',modality:'治疗路线',disease:'疾病视角'};
const COLORS={biology:'#5b66a5',technology:'#217d7c',modality:'#236e9b',disease:'#8a683c'};
const GROUPS={'small-molecule':['小分子与降解','#2B5B84'],'protein-conjugate':['蛋白与偶联药','#7A4B94'],'nucleic-acid-gene':['核酸与基因','#2A7B6F'],'cell-regenerative':['细胞与再生','#B85D3B'],'microbial':['微生物疗法','#4D7C3E'],'physical-device':['物理与器械','#8C6D3F']};
const nodeColor=n=>n.kind==='modality'&&GROUPS[n.group]?GROUPS[n.group][1]:COLORS[n.kind];
const STAGES={approved:'地区性批准',clinical:'临床研究',preclinical:'临床前研究',withdrawn:'撤回／停用',historical:'历史记录',discontinued:'中止记录',unknown:'阶段未明',journal:'期刊论文',preprint:'预印本',resource:'研究资源',conference:'会议论文'};
const readLocal=(key,fallback)=>{try{return JSON.parse(localStorage.getItem(key))??fallback}catch{return fallback}};
const saveLocal=(key,value)=>{try{localStorage.setItem(key,JSON.stringify(value));return true}catch{notify('浏览器无法保存；可导出文件留存。');return false}};
let nodes=[],byId={},evidence=null,detailCache={},renderToken=0,compare=readLocal('biomed-compare-v2',[]),draft=readLocal('biomed-canvas-v2',{}),noticeTimer,mechanismCleanup=null;
function notify(message){$('#notice').textContent=message;$('#notice').classList.add('show');clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('#notice').classList.remove('show'),2600)}
function state(){const p=new URLSearchParams(location.hash.slice(1));return {view:p.get('view')||document.body.dataset.initialView||'atlas',node:p.get('node')||document.body.dataset.initialNode||'bio-cancer-immunity-cycle',kind:p.get('kind')||'',q:p.get('q')||'',disease:p.get('disease')||'',collection:p.get('collection')||'',stage:p.get('stage')||'',scope:p.get('scope')||'',topic:p.get('topic')||'',item:p.get('item')||'',theme:p.get('theme')||'',ekind:p.get('ekind')||'',year:p.get('year')||'',for:p.get('for')||'',via:p.get('via')||'',nodes:p.get('nodes'),page:Math.max(1,parseInt(p.get('page'),10)||1)}}
function href(data){const p=new URLSearchParams();Object.entries(data).forEach(([k,v])=>{if(v)p.set(k,v)});return BASE+'#'+p}
function go(data,replace=false){const url=href(data);if(replace){history.replaceState(null,'',url);render()}else if(location.href===new URL(url,location.href).href)render();else location.href=url}
function nodeLink(n,extra=''){return `<a class="path-node ${extra}" style="--col:${nodeColor(n)}" href="${href({view:'atlas',node:n.id})}">${esc(n.title)}<small>${KINDS[n.kind]}</small></a>`}
function option(n,selected){return `<option value="${esc(n.id)}" ${n.id===selected?'selected':''}>${esc(n.title)}</option>`}
async function detail(id){return detailCache[id]??=(await fetch(BASE+'data/nodes/'+encodeURIComponent(id)+'.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('条目暂时无法载入');return r.json()}))}
async function allEvidence(){return evidence??=(await fetch(BASE+'data/evidence-index.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('证据索引暂时无法载入');return r.json()}))}
async function allLate(){return lateUpdates??=(await fetch(BASE+'data/late-2026.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('近期进展暂时无法载入');return r.json()}))}
const CROSS_DATE = document.body.dataset.crossSnapshot;
const readingLinks = [
 ['tech-spatial-omics','空间组学'],['tech-digital-pathology','数字病理'],['tech-model-validation','模型验证'],
 ['tech-clinical-endpoints','临床终点'],['tech-evidence-extraction','证据提取'],['cell-car-nk','CAR-NK']
];
const topicLinks = () => `<nav class="case-shortcuts" aria-label="证据解读示例">${readingLinks.map(([id,label])=>
 `<a href="${href({view:'atlas',node:id})}">${esc(label)}</a>`).join('')}</nav>`;
function readingPanel(d){
 if(!d.reading)return '';
 const {title,examples}=d.reading;
 return `<section class="reading-panel" aria-labelledby="reading-title">
   <h3 id="reading-title">${esc(title)}</h3>
   <div class="reading-controls" role="group" aria-label="阅读案例">
    ${examples.map((item,i)=>`<button data-reading="${i}" aria-pressed="${i===0}" aria-controls="reading-${i}">${esc(item.label)}</button>`).join('')}
   </div>
   <div aria-live="polite">${examples.map((item,i)=>{
    const ref=d.references[item.refIndex];
    return `<div class="reading-example" id="reading-${i}" ${i?'hidden':''}>
     <div><strong>${esc(item.figure)}</strong><span>${esc(item.context)}</span></div>
     <div><p>${esc(item.meaning)}</p><a href="${esc(ref.url)}" target="_blank" rel="noopener noreferrer">${esc(ref.type)} · ${ref.year} ↗</a></div>
    </div>`;
   }).join('')}</div>
 </section>`;
}
document.addEventListener('click',event=>{
 const clicked=event.target.closest('[data-reading]');
 if(!clicked)return;
 const container=clicked.closest('.reading-panel');
 for(const button of container.querySelectorAll('[data-reading]')){
  button.setAttribute('aria-pressed',String(clicked===button));
  container.querySelector('#'+button.getAttribute('aria-controls')).hidden=button!==clicked;
 }
});
const evidenceScopes={
 new:{name:'新增收录',matches:e=>e.addedAt===CROSS_DATE},
 outcomes:{name:'有定量终点',matches:e=>e.outcomes?.length},
 trial:{name:'关联注册号',matches:e=>e.trialIds?.length},
 pmid:{name:'含 PMID',matches:e=>e.pmid}
};
const termText=s=>String(s||'').normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().trim();
function matchText(fields,query){
 const terms=termText(query).replace(/https?:\/\/pubmed\.ncbi\.nlm\.nih\.gov\/(\d+)\/?/g,'$1').replace(/https?:\/\/(?:dx\.)?doi\.org\/|\b(?:doi|pmid|nct)(?:\s*:\s*|\s+)/g,'').split(/\s+/);
 const text=termText(fields.filter(Boolean).join(' '));
 return terms.every(t=>text.includes(t));
}
function authorFilter(e,q){
 const match=q.match(/^(?:作者|author)\s*[:：]\s*(.*)$/i);
 if(match){
  const raw=match[1].trim(),exact=/^".*"$/.test(raw);
  const term=termText(exact?raw.slice(1,-1):raw);
  return (e.authors||[]).some(name=>exact?termText(name)===term:termText(name).includes(term));
 }
 return matchText([e.id,e.title,e.fullTitle,e.citationTitle,e.summary,e.stageNote,e.doi,e.pmid,e.publicationDate,e.citationDate,
     ...(e.authors||[]),...(e.trialIds||[]),...e.nodeIds.map(id=>byId[id]?.title)],q);
}
function authorInfo(e){
 if(!e.authors?.length)return '';
 const title=e.citationTitle||e.fullTitle||e.title;
 const names=e.authors.map(name=>`<a href="${href({view:'evidence',q:'作者:"'+name+'"'})}">${esc(name)}</a>`);
 return `<details class="evidence-authors"><summary>${esc(e.authors[0])}${names.length>1?' 等 · '+names.length+' 个署名':''}</summary>
   ${title!==e.title?`<p lang="en">${esc(title)}</p>`:''}
   <div>${names.join('')}</div></details>`;
}

function evidenceCard(e){
 const terms=(e.nodeIds||[]).map(id=>byId[id]).filter(Boolean);
 const stamp=e.citationVersion?'v'+e.citationVersion+' · '+e.citationDate:e.publicationDate||'';
 const values=e.outcomes?.length?`<details class="endpoint-values"><summary>定量终点 · ${e.outcomes.length}</summary>
   ${e.outcomes.map(o=>`<div><strong>${esc(o.label)} · ${esc(o.value)}</strong><p>${esc(o.scope)}</p>
   <a href="${esc(o.source)}" target="_blank" rel="noopener noreferrer">原始来源 ↗</a></div>`).join('')}</details>`:'';
 return `<article class="evidence-card">
  <div class="badge-row"><span class="tag ${e.collection==='ai'?'purple':'green'}">${e.collection==='ai'?'AI × Bio':'CGT'}</span>
  <span class="tag ${e.stage==='preclinical'||e.stage==='preprint'?'amber':''}">${esc(STAGES[e.stage]||e.stage)}</span>
  ${stamp?`<span class="small">${esc(stamp)}</span>`:''}</div>
  <h3>${esc(e.title)}</h3><p>${esc(e.summary)}</p><p class="small">${esc(e.stageNote)}</p>${authorInfo(e)}
  ${values}
  ${terms.length?`<div class="topic-trail">${terms.map(n=>`<a href="${href({view:'atlas',node:n.id})}">${esc(n.title)}</a>`).join('')}</div>`:''}
  <div class="source-links">
   <a href="${esc(e.url)}" target="_blank" rel="noopener noreferrer">${e.collection==='ai'?'研究详情':'疗法详情'} ↗</a>
   ${e.pmid?`<a href="https://pubmed.ncbi.nlm.nih.gov/${encodeURIComponent(e.pmid)}/" target="_blank" rel="noopener noreferrer">PMID ${esc(e.pmid)}</a>`:''}
   ${e.doi?`<a href="https://doi.org/${encodeURI(e.doi)}" title="${esc(e.doi)}" target="_blank" rel="noopener noreferrer">DOI ↗</a>`:''}
   ${(e.trialIds||[]).map(id=>`<a href="https://clinicaltrials.gov/study/${encodeURIComponent(id)}" target="_blank" rel="noopener noreferrer">${esc(id)}</a>`).join('')}
  </div></article>`;
}
function evidenceExport(rows,type){
 const entries=rows.map(e=>({...e,topics:e.nodeIds.map(id=>byId[id]?.title||id)}));
 if(type==='json')return download('biomed-evidence.json',JSON.stringify(entries,null,2),'application/json;charset=utf-8');
 const keys=['collection','id','title','fullTitle','authors','stage','stageNote','summary','topics','publicationDate','citationTitle','citationDate','citationVersion','pmid','doi','trialIds','outcomes','addedAt','url'];
 const cell=value=>{
  let s=Array.isArray(value)?value.map(x=>typeof x==='object'?JSON.stringify(x):x).join(' | '):String(value??'');
  if(/^\s*[=+@-]/.test(s))s="'"+s;
  return '"'+s.replaceAll('"','""')+'"';
 };
 const lines=[keys.join(','),...entries.map(e=>keys.map(key=>cell(e[key])).join(','))];
 download('biomed-evidence.csv','\uFEFF'+lines.join('\r\n'),'text/csv;charset=utf-8');
}

function sidebar(s){const selected=byId[s.node];const kind=s.kind||selected?.kind||'biology';return `<aside class="sidebar" aria-label="图谱节点"><label for="node-search">搜索机制、平台或路线</label><input id="node-search" type="search" placeholder="例如：免疫、RNA、影像" value="${esc(s.q)}"><div class="type-tabs">${Object.entries(KINDS).map(([k,v])=>`<button data-kind="${k}" aria-pressed="${k===kind}">${v}</button>`).join('')}</div><div id="node-list" class="node-list" role="list"></div><div class="sidebar-meta">${nodes.filter(n=>n.kind==='modality').length} 条治疗路线 · ${nodes.filter(n=>n.kind==='technology').length} 个技术平台<br>${nodes.filter(n=>n.kind==='biology').length} 个机制 · ${nodes.filter(n=>n.kind==='disease').length} 个疾病视角<br>近期核对 ${LATE_COUNT} 条 · 快照 ${esc(SNAPSHOT)}</div></aside>`}
function populateList(s){const kind=s.kind||byId[s.node]?.kind||'biology';const query=s.q.toLowerCase();const found=nodes.filter(n=>(query||n.kind===kind)&&(!query||[n.title,n.subtitle,n.summary].join(' ').toLowerCase().includes(query))&&(!s.disease||n.id===s.disease||n.relations.includes(s.disease)));$('#node-list').innerHTML=found.length?found.map(n=>`<a role="listitem" href="${href({view:'atlas',node:n.id,kind:n.kind,disease:s.disease,q:s.q})}" aria-current="${s.node===n.id}">${esc(n.title)}</a>`).join(''):'<p class="small">暂无匹配节点。</p>'}
function pathway(n,d,s){let related=n.relations.map(id=>byId[id]).filter(Boolean);if(s.disease)related=related.filter(x=>x.id===s.disease||x.relations.includes(s.disease));return `<section class="pathway" aria-label="从机制到具体证据的主题路径"><div class="pathway-head"><h2>主题关联</h2></div><div class="path-columns">${['biology','technology','modality'].map(k=>{const choices=[...(n.kind===k?[n]:[]),...related.filter(x=>x.kind===k)];return `<div class="path-col" style="--col:${COLORS[k]}"><div class="path-heading"><span class="path-dot"></span>${KINDS[k]}</div><div class="path-items">${choices.slice(0,3).map(x=>nodeLink(x,x.id===n.id?'active':'')).join('')||'<div class="path-empty">暂无关联。</div>'}</div>${choices.length>3?`<div class="path-more">另有 ${choices.length-3} 个关联</div>`:''}</div>`}).join('')}<div class="path-col" style="--col:#257968"><div class="path-heading"><span class="path-dot"></span>具体研究与项目</div><div class="path-items">${n.kind==='biology'&&d.references[0]?`<a class="path-node" href="${esc(d.references[0].url)}" target="_blank" rel="noopener" title="${esc(d.references[0].title)}">原始研究<small>${d.references[0].year} · 原文</small></a>`:''}${d.relatedEvidence.slice(0,n.kind==='biology'?2:3).map(e=>`<a class="path-node" href="${esc(e.url)}" target="_blank" rel="noopener">${esc(e.title)}<small>${esc(STAGES[e.stage]||e.stage)} · ${e.collection==='ai'?'AI × Bio':'CGT'} ↗</small></a>`).join('')||'<div class="path-empty">暂无跨图谱关联。</div>'}</div>${d.evidenceRelation==='neighbor'?'<div class="path-more">此处来自相邻主题，不能作为本节点的直接验证。</div>':''}</div></div></section>`}
function dossier(n,d){return `<article class="dossier" id="node-detail"><div class="dossier-top"><div><div class="kind-label"><span style="color:${nodeColor(n)}">●</span> ${KINDS[n.kind]}${n.kind==="modality"&&GROUPS[n.group]?" · "+GROUPS[n.group][0]:""}</div><h2>${esc(n.title)}</h2><div class="subtitle">${esc(n.subtitle)}</div></div><div class="actions"><button data-compare="${n.id}">${compare.includes(n.id)?'已加入对比':'加入对比'}</button><button data-share>复制此页链接</button></div></div><p class="summary">${esc(n.summary)}</p>${readingPanel(d)}<div class="io-flow"><div><h3>输入 / 前提</h3><p>${esc(n.input)}</p></div><span class="flow-arrow" aria-hidden="true">→</span><div><h3>输出 / 观察对象</h3><p>${esc(n.output)}</p></div></div><div class="two-columns"><section><h3>可取之处</h3><ul>${n.pros.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></section><section><h3>限制与代价</h3><ul>${n.cons.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></section></div><p class="boundary"><strong>证据范围</strong><br>${esc(n.evidenceNote)}</p><section class="question"><div><h3>可以继续追问 · 待检验问题</h3><p>${esc(n.question)}</p></div><button data-canvas="${n.id}">带入研究画布 →</button></section><div class="section-title"><h3>继续探索关联节点</h3><span>${n.relations.length} 个主题关联</span></div><div class="route-chips">${n.relations.map(id=>byId[id]).filter(Boolean).map(x=>`<a href="${href({view:'atlas',node:x.id})}">${esc(x.title)}</a>`).join('')}</div><div class="section-title"><h3>关联证据</h3><span>${d.evidenceRelation==='neighbor'?'来自相邻主题 · ':''}${d.relatedEvidenceCount} 条</span></div><div class="evidence-list">${d.relatedEvidence.map(evidenceCard).join('')||'<p class="small">暂无跨图谱关联。</p>'}</div>${d.relatedEvidenceCount>6?`<p style="margin-top:16px"><a href="${href({view:'evidence',for:d.evidenceNodeIds.join(','),via:(d.evidenceModalityIds||[]).join(','),collection:d.evidenceCollection||''})}">查看这条路径的全部证据 →</a></p>`:''}${(d.lateUpdates||[]).length?`<section class="late-block"><h3>近期进展 · ${d.lateUpdates.length} 条</h3>${d.lateUpdates.map(item=>`<article><strong>${esc(item.title)}</strong><p>${esc(item.summary)}</p><p class="small">限制：${esc(item.caveat)}</p><p><a href="${href({view:'updates',item:item.id})}">在近期进展中查看 →</a></p></article>`).join('')}</section>`:''}${n.depthCount?`<details class="ref-details" id="deep-reading"><summary>具体产品与研究线索 · ${n.depthCount} 条</summary><div id="deep-content"></div></details>`:""}<details class="ref-details" id="references"><summary>本节点的文献与来源 · ${d.references.length} 条</summary><div class="ref-controls"><input type="search" id="ref-search" aria-label="搜索本节点来源" placeholder="标题、年份、编号或 DOI"><label class="sr-only" for="ref-year">按年份筛选来源</label><select id="ref-year"><option value="">全部年份</option><option value="2026">仅 2026</option></select></div><ol class="refs" id="refs"></ol><button id="more-refs" hidden>显示更多来源</button></details></article>`}
async function atlas(s,token){const n=Object.hasOwn(byId,s.node)?byId[s.node]:nodes.find(n=>n.kind==='biology');s.node=n.id;$('#app').innerHTML=`<div class="shell">${sidebar(s)}<main class="content" id="main"><div class="intro-row"><div><h1>从机制走到证据</h1><button class="only-mobile detail-jump" data-jump-detail>查看当前节点详情 ↓</button></div><div class="disease-filter"><label for="disease-select">按疾病视角浏览</label><select id="disease-select"><option value="">所有疾病视角</option>${nodes.filter(n=>n.kind==='disease').map(n=>option(n,s.disease)).join('')}</select></div></div><div id="detail-content"><p class="loading">正在载入来源…</p></div></main></div>`;populateList(s);$('#node-search').addEventListener('input',e=>{s.q=e.target.value;populateList(s);history.replaceState(null,'',href({...s,page:''}))});document.querySelectorAll('[data-kind]').forEach(b=>b.onclick=()=>{const first=nodes.find(n=>n.kind===b.dataset.kind&&(!s.disease||n.id===s.disease||n.relations.includes(s.disease)));go({...s,kind:b.dataset.kind,node:first?.id||s.node})});$('#disease-select').onchange=e=>go({...s,disease:e.target.value,node:e.target.value||s.node,kind:e.target.value?'disease':s.kind});const d=await detail(n.id);if(token!==renderToken)return;$('#detail-content').innerHTML=(d.mechanism?'<section id="mechanism-host" aria-label="生物关系示意"></section>':'')+pathway(n,d,s)+dossier(n,d);if(d.mechanism){const {mountMechanism}=await import(BASE+'assets/mechanism-ui.js?v='+document.body.dataset.mechanismVersion);if(token!==renderToken)return;mechanismCleanup=mountMechanism($('#mechanism-host'),d.mechanism);}let refLimit=15;const refs=()=>{const q=$('#ref-search').value.toLowerCase();const year=$('#ref-year')?.value||'';const list=d.references.filter(r=>(!year||String(r.year)===year)&&[r.title,r.year,r.type,r.identifier,r.doi,r.scope].join(' ').toLowerCase().includes(q));$('#refs').innerHTML=list.slice(0,refLimit).map(r=>`<li><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.title)} ↗</a><div class="ref-meta">${r.year||'年份未标'} · ${esc(r.type)} · ${esc(r.scope)}</div></li>`).join('')||'<li class="small">没有匹配来源。</li>';$('#more-refs').hidden=list.length<=refLimit};refs();$('#ref-search').oninput=()=>{refLimit=15;refs()};if($('#ref-year'))$('#ref-year').onchange=()=>{refLimit=15;refs()};$('#more-refs').onclick=()=>{refLimit+=30;refs()};const deep=$('#deep-reading');if(deep)deep.addEventListener('toggle',()=>{if(deep.open&&!deep.dataset.loaded){deep.dataset.loaded='yes';loadDepth(n.id)}});document.title=n.title+' · 生物医药研发图谱'}
function compareView(s){
 // Shared selections must not overwrite the visitor's own comparison list.
 const fromLink=s.nodes!==null;
 const ids=fromLink?[...new Set(s.nodes.split(',').filter(id=>Object.hasOwn(byId,id)))].slice(0,3):compare;
 const selected=ids.map(id=>byId[id]);
 const url=()=>href({view:'compare',nodes:ids.join(',')});
 const change=next=>{
  if(fromLink){
   const route=href({view:'compare'})+'&nodes='+encodeURIComponent(next.join(','));
   history.replaceState(null,'',route);
  }else{
   compare=next;saveLocal('biomed-compare-v2',next);
  }
  render();
 };
 const row=(label,cell)=>`<tr><th scope="row">${label}</th>${selected.map(n=>`<td data-name="${esc(n.title)}">${cell(n)}</td>`).join('')}</tr>`;
 const fields=[['summary','作用或用途'],['input','输入 / 前提'],['output','输出 / 观察对象'],['pros','可取之处'],['cons','限制与代价'],['evidenceNote','证据范围'],['question','待检验问题']];
 const table=`<div class="compare-wrap"><table class="compare-table">
 <caption class="sr-only">研究节点的输入、输出、优势与局限比较</caption>
 <thead><tr><th scope="col">比较维度</th>
 ${selected.map(n=>`<th scope="col"><span class="small">${KINDS[n.kind]}</span><br><a href="${href({view:'atlas',node:n.id})}">${esc(n.title)}</a><br><button data-remove="${n.id}" aria-label="移除${esc(n.title)}">移除</button></th>`).join('')}
 </tr></thead><tbody>
 ${fields.map(([key,title])=>row(title,n=>Array.isArray(n[key])?'<ul>'+n[key].map(x=>`<li>${esc(x)}</li>`).join('')+'</ul>':esc(n[key]))).join('')}
 ${row('近期进展',n=>n.lateCount?`<a href="${href({view:'updates',topic:n.id})}">${n.lateCount} 条进展</a>`:'—')}
 ${row('关联证据',n=>n.cgCount+n.studyCount?`<a href="${href({view:'evidence',topic:n.id})}">CGT ${n.cgCount} · AI × Bio ${n.studyCount}</a>`:'—')}
 ${row('具体线索',n=>`${n.depthCount||0} 条产品或研究线索 · ${n.referenceCount||0} 条来源`)}
 </tbody></table></div>`;
 $('#app').innerHTML=`<main class="page-wide" id="main">
  <div class="index-heading"><h1>横向对比</h1><div class="index-actions">
   ${fromLink?`<a href="${href({view:'compare'})}">返回我的对比</a>`:''}
   ${ids.length?`<a id="share-compare" href="${url()}">对比链接</a><button id="export-compare" type="button" aria-label="导出对比 JSON">JSON ↓</button>`:''}
  </div></div>
  <div class="comparison-selector"><label for="compare-select">加入一个节点</label>
  <select id="compare-select" ${ids.length>=3?'disabled':''}><option value="">选择机制、平台、治疗路线或疾病</option>
  ${Object.entries(KINDS).map(([kind,name])=>`<optgroup label="${name}">${nodes.filter(n=>n.kind===kind&&!ids.includes(n.id)).map(n=>option(n)).join('')}</optgroup>`).join('')}</select>
  <button id="add-compare" ${ids.length>=3?'disabled':''}>加入对比</button><button id="clear-compare" ${ids.length?'':'disabled'}>清空</button></div>
  ${ids.length?table:'<div class="empty">暂无对比项。</div>'}</main>`;
 $('#compare-count').textContent=ids.length;
 $('#add-compare').onclick=()=>{const id=$('#compare-select').value;if(id&&ids.length<3)change([...ids,id])};
 $('#clear-compare').onclick=()=>change([]);
 for(const button of document.querySelectorAll('[data-remove]'))button.onclick=()=>change(ids.filter(id=>id!==button.dataset.remove));
 if(ids.length)$('#export-compare').onclick=()=>download('biomed-comparison.json',JSON.stringify({
   asOf:SNAPSHOT,source:new URL(url(),location.href).href,items:selected.map(n=>({...n,url:new URL(href({view:'atlas',node:n.id}),location.href).href}))
 },null,2),'application/json;charset=utf-8');
}
const CANVAS_FIELDS=[['question','待检验的问题','把问题写成可观察、可被否定的关系。'],['population','适用对象与背景','人群、疾病阶段、组织或研究模型；避免把不同范围混在一起。'],['support','已有支持证据','记录来源链接、研究类型，以及它实际观察到什么。'],['counter','反证或替代解释','什么结果会让你放弃这个解释？还有哪些原因能解释同一现象？'],['comparison','比较对象与结局','对照是什么？结局是否与患者获益或研究目标有关？'],['uncertainty','下一步需要查清的证据','缺少外部验证、长期随访、可重复性，还是人群分层？']];
function workspace(){const source=byId[draft.node];$('#app').innerHTML=`<main class="page-wide" id="main"><div class="page-heading"><h1>研究画布</h1></div><div class="decision-path" aria-label="研究判断过程">${[["question","提出问题"],["support","查找支持"],["counter","寻找反证"],["uncertainty","明确缺口"]].map(([key,title],i)=>`<button type="button" data-canvas-focus="${key}"><span class="step-number">${i+1}</span><span>${title}<small class="step-state">${draft[key]?.trim()?"已填写":"待补充"}</small></span><span class="step-arrow" aria-hidden="true">→</span></button>`).join("")}</div><div class="workspace-grid"><form class="workspace-form" id="canvas-form"><div class="field"><label for="canvas-node">关联节点</label><select id="canvas-node"><option value="">自由研究问题</option>${nodes.map(n=>option(n,draft.node)).join('')}</select></div>${CANVAS_FIELDS.map(([key,label,hint])=>`<div class="field"><label for="canvas-${key}">${label}</label><small id="hint-${key}">${hint}</small><textarea id="canvas-${key}" name="${key}" rows="3" aria-describedby="hint-${key}" placeholder="${esc(hint)}">${esc(draft[key]||'')}</textarea></div>`).join('')}<div class="actions"><button type="submit" class="primary">保存到此浏览器</button><button type="button" id="export-canvas">导出 Markdown</button><button type="button" id="clear-canvas">清空画布</button></div><p class="small" id="canvas-status" style="margin:14px 0 0">${draft.savedAt?'上次保存：'+esc(draft.savedAt):'尚未保存。'}</p></form><aside class="workspace-guide">${source?`<h3>当前关联</h3>${nodeLink(source)}<p class="small" style="margin-top:12px">${esc(source.evidenceNote)}</p>`:''}<a href="${href({view:'evidence'})}">去查找具体证据 →</a></aside></div></main>`;const collect=()=>{draft={...draft,node:$('#canvas-node').value};for(const [k] of CANVAS_FIELDS)draft[k]=$('#canvas-'+k).value;return draft};$('#canvas-form').onsubmit=e=>{e.preventDefault();collect();draft.savedAt=new Date().toLocaleString('zh-CN');if(saveLocal('biomed-canvas-v2',draft)){notify('画布已保存到此浏览器');$('#canvas-status').textContent='上次保存：'+draft.savedAt}};$('#canvas-form').oninput=()=>{collect();$('#canvas-status').textContent='有未保存的编辑。';document.querySelectorAll('[data-canvas-focus]').forEach(b=>b.querySelector('.step-state').textContent=draft[b.dataset.canvasFocus]?.trim()?'已填写':'待补充')};$('#export-canvas').onclick=()=>{collect();const title=byId[draft.node]?.title||'自由研究问题';const md='# 研究问题画布\n\n关联：'+title+'\n\n'+CANVAS_FIELDS.map(([k,label])=>'## '+label+'\n\n'+(draft[k]||'（待补充）')).join('\n\n')+'\n\n---\n本画布是待检验假设，不代表医疗建议或已验证结论。\n';download('研究问题画布.md',md,'text/markdown;charset=utf-8')};$('#clear-canvas').onclick=()=>{draft={};saveLocal('biomed-canvas-v2',draft);workspace();notify('画布已清空')}}
function download(name,text,type){const url=URL.createObjectURL(new Blob([text],{type}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),500)}
async function evidenceView(s,token){
 $('#app').innerHTML='<main class="page-wide" id="main"><p class="loading">正在载入具体项目与研究索引…</p></main>';
 const data=await allEvidence();
 if(token!==renderToken)return;
 const linked=s.for.split(',').filter(Boolean),via=s.via.split(',').filter(Boolean);
 const scope=Object.hasOwn(evidenceScopes,s.scope)?evidenceScopes[s.scope]:null;
 const found=data.filter(e=>
  (!s.collection||e.collection===s.collection)&&(!s.stage||e.stage===s.stage)&&
  (!scope||scope.matches(e))&&(!s.topic||e.nodeIds.includes(s.topic))&&
  (!linked.length||e.nodeIds.some(id=>linked.includes(id)))&&
  (!via.length||e.nodeIds.some(id=>via.includes(id)))&&
  (!s.q||authorFilter(e,s.q))
 ).sort((a,b)=>String(b.addedAt||'').localeCompare(a.addedAt||'')||
              String(b.citationDate||b.publicationDate||'').localeCompare(a.citationDate||a.publicationDate||''));
 const countPages=Math.max(1,Math.ceil(found.length/24)),page=Math.min(s.page,countPages);
 const options=(values,selected)=>Object.entries(values).map(([k,v])=>`<option value="${esc(k)}" ${selected===k?'selected':''}>${esc(v)}</option>`).join('');
 const scopeLabels=Object.fromEntries(Object.entries(evidenceScopes).map(([k,v])=>[k,v.name]));
 $('#app').innerHTML=`<main class="page-wide" id="main">
  <div class="index-heading"><h1>证据索引</h1>${topicLinks()}</div>
  <form class="filterbar evidence-filter" id="evidence-filter">
   <div><label for="evidence-query">项目、研究或编号</label><input type="search" id="evidence-query" value="${esc(s.q)}" placeholder="名称、作者、PMID、DOI、NCT"></div>
   <div><label for="collection">资料集合</label><select id="collection"><option value="">全部资料</option>${options({cgt:'细胞与基因治疗',ai:'AI × Bio 研究'},s.collection)}</select></div>
   <div><label for="stage">证据阶段 / 类型</label><select id="stage"><option value="">全部类型</option>${options(STAGES,s.stage)}</select></div>
   <div><label for="evidence-scope">收录范围</label><select id="evidence-scope"><option value="">不限范围</option>${options(scopeLabels,s.scope)}</select></div>
   <div><label for="evidence-topic">关联主题</label><select id="evidence-topic"><option value="">全部主题</option>
    ${Object.entries(KINDS).map(([kind,name])=>`<optgroup label="${name}">${nodes.filter(n=>n.kind===kind&&n.cgCount+n.studyCount>0).map(n=>option(n,s.topic)).join('')}</optgroup>`).join('')}
   </select></div>
  </form>
  ${linked.length?`<p class="small">路径筛选 · ${linked.map(id=>esc(byId[id]?.title||id)).join('、')}${via.length?' · 同时限定关联治疗路线':''} <a href="${href({...s,for:'',via:'',page:''})}">取消路径筛选</a></p>`:''}
  <div class="evidence-summary"><p class="result-count" aria-live="polite">找到 ${found.length} / ${data.length} 条 · 第 ${page} / ${countPages} 页</p>
   <div class="index-actions"><a href="${href({view:'evidence'})}">重置筛选</a>
   <button type="button" id="export-ev-json" ${found.length?'':'disabled'} aria-label="导出筛选结果 JSON">JSON ↓</button>
   <button type="button" id="export-ev-csv" ${found.length?'':'disabled'} aria-label="导出筛选结果 CSV">CSV ↓</button></div>
  </div>
  <div class="evidence-list">${found.slice((page-1)*24,page*24).map(evidenceCard).join('')||'<div class="empty">暂无匹配结果。</div>'}</div>
  ${countPages>1?`<div class="pagination"><button id="previous-page" ${page<=1?'disabled':''}>上一页</button><span>${page} / ${countPages}</span><button id="next-page" ${page>=countPages?'disabled':''}>下一页</button></div>`:''}
 </main>`;
 const form=$('#evidence-filter');
 let timer;
 function filter(replace=false){
  clearTimeout(timer);
  if(!form.isConnected)return;
  go({view:'evidence',for:s.for,via:s.via,q:$('#evidence-query').value,collection:$('#collection').value,stage:$('#stage').value,
      scope:$('#evidence-scope').value,topic:$('#evidence-topic').value},replace);
 }
 form.onsubmit=event=>{event.preventDefault();filter()};
 for(const input of form.querySelectorAll('select'))input.onchange=()=>filter();
 $('#evidence-query').oninput=event=>{
  clearTimeout(timer);if(event.isComposing)return;
  timer=setTimeout(()=>filter(true),320);
 };
 for(const kind of ['json','csv'])$('#export-ev-'+kind).onclick=()=>evidenceExport(found,kind);
 for(const [name,change] of [['previous',-1],['next',1]]){
  const button=$('#'+name+'-page');
  if(button)button.onclick=()=>{go({...s,node:'',page:page+change});window.scrollTo(0,0);};
 }
}

function about(){ $('#app').innerHTML=`<main class="page-wide methods" id="main"><div class="page-heading"><h1>资料与来源</h1><p>近期进展与跨站资料更新于 ${esc(CROSS_DATE)}。</p></div><section><h2>收录范围</h2><p>${nodes.filter(n=>n.kind==='modality').length} 条治疗路线 · ${nodes.filter(n=>n.kind==='technology').length} 个技术平台 · ${nodes.filter(n=>n.kind==='biology').length} 个生物机制 · ${nodes.filter(n=>n.kind==='disease').length} 个疾病视角</p><p>${COLLECTION_COUNTS.cgt} 条 CGT 记录 · ${COLLECTION_COUNTS.ai} 条 AI × Bio 研究 · ${document.body.dataset.depthCount||0} 条具体阅读线索 · ${LATE_COUNT} 条近期进展</p></section><section><h2>来源类型</h2><ul><li>监管资料</li><li>临床试验登记</li><li>原始研究</li><li>综述、预印本与观点</li><li>公司新闻稿与专业媒体，单独标记且不替代论文或登记</li></ul></section><section><h2>数据</h2><p><a href="${BASE}data/index.json">节点索引 JSON</a> · <a href="${BASE}data/evidence-index.json">跨图谱索引 JSON</a> · <a href="${BASE}data/late-2026.json">近期进展 JSON</a> · <a href="https://github.com/alexbiotech/biomedicine-rd-landscape" target="_blank" rel="noopener">源码</a></p></section><section><h2>相关图谱</h2><p><a href="https://alexbiotech.github.io/cgt-atlas/" target="_blank" rel="noopener">CGT</a> · <a href="https://alexbiotech.github.io/ai-bio-atlas/" target="_blank" rel="noopener">AI × Bio</a> · <a href="${href({view:'updates'})}">近期进展</a></p></section></main>`}
function addCompare(id,rerender=false){if(compare.includes(id)){notify('该节点已在对比列表中');return}if(compare.length>=3){notify('最多对比 3 项，可先移除一项');return}compare.push(id);saveLocal('biomed-compare-v2',compare);$('#compare-count').textContent=compare.length;if(rerender)render();else{document.querySelectorAll(`[data-compare="${id}"]`).forEach(b=>b.textContent='已加入对比');notify('已加入横向对比')}}
async function render(){mechanismCleanup?.();mechanismCleanup=null;const token=++renderToken,s=state();const active=document.activeElement?.id;let cursor;try{cursor=document.activeElement?.selectionStart}catch{}document.querySelectorAll('[data-view]').forEach(a=>{if(a.dataset.view===s.view)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});$('#compare-count').textContent=compare.length;const pageTitle=({compare:'横向对比',workspace:'研究画布',evidence:'证据索引',updates:'近期进展',about:'资料与来源'})[s.view]||byId[s.node]?.title;
document.title=(typeof pageTitle==='string'?pageTitle+' · ':'')+'生物医药研发图谱';try{if(s.view==='compare')compareView(s);else if(s.view==='workspace')workspace();else if(s.view==='evidence')await evidenceView(s,token);else if(s.view==='updates')await updatesView(s,token);else if(s.view==='about')about();else await atlas(s,token);if(active&&token===renderToken){const field=document.getElementById(active);if(field&&['INPUT','TEXTAREA','SELECT'].includes(field.tagName)){field.focus({preventScroll:true});if(typeof cursor==='number')try{field.setSelectionRange(cursor,cursor)}catch{}}}}catch(error){if(token===renderToken)$('#app').innerHTML=`<main class="page-wide" id="main"><h1>内容暂时无法载入</h1><p>${esc(error.message)}</p><button id="retry-load">重新载入</button></main>`;$('#retry-load')?.addEventListener('click',render)}}
document.addEventListener('click',async e=>{const button=e.target.closest('button');if(!button)return;if(button.dataset.canvasFocus){const field=$('#canvas-'+button.dataset.canvasFocus);field?.focus({preventScroll:true});field?.scrollIntoView({block:'center',behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'})}if(button.hasAttribute('data-jump-detail'))$('#node-detail')?.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'instant':'smooth'});if(button.dataset.compare)addCompare(button.dataset.compare);if(button.hasAttribute('data-share')){try{await navigator.clipboard.writeText(location.href);notify('此页链接已复制')}catch{notify('当前浏览器不允许自动复制，可复制地址栏链接。')}}if(button.dataset.canvas){const n=byId[button.dataset.canvas];draft={...draft,node:n.id,question:n.question};go({view:'workspace'})}});
window.addEventListener('hashchange',event=>{
 const old=new URLSearchParams(new URL(event.oldURL).hash.slice(1));
 const next=state();
 if((old.get('view')||document.body.dataset.initialView)!==next.view||next.item!== (old.get('item')||''))window.scrollTo(0,0);
 render();
});
try{nodes=await fetch(BASE+'data/index.json',{cache:'no-cache'}).then(r=>{if(!r.ok)throw Error('索引载入失败');return r.json()});byId=Object.fromEntries(nodes.map(n=>[n.id,n]));compare=Array.isArray(compare)?[...new Set(compare.filter(id=>typeof id==='string'&&Object.hasOwn(byId,id)))].slice(0,3):[];await render()}catch(error){$('#app').innerHTML=`<main class="page-wide" id="main"><h1>图谱暂时无法载入</h1><p>${esc(error.message)}</p><button onclick="location.reload()">重新载入</button></main>`}
async function updatesView(s,token){$('#app').innerHTML='<main class="page-wide" id="main"><p class="loading">正在载入近期进展…</p></main>';const data=await allLate();if(token!==renderToken)return;const query=s.q.toLowerCase();const found=data.items.filter(item=>(!s.item||s.item===item.id)&&(!s.topic||item.nodeIds.includes(s.topic))&&(!s.theme||item.theme===s.theme)&&(!s.ekind||item.evidenceKind===s.ekind)&&(!s.stage||item.stage===s.stage)&&(!query||matchText([item.title,item.summary,item.caveat,item.date,...item.sources.map(x=>[x.title,x.url,x.note].join(' ')),(item.nodeIds||[]).map(id=>byId[id]?.title||id).join(' ')],query)));$('#app').innerHTML=`<main class="page-wide" id="main"><div class="page-heading"><h1>近期进展</h1><p class="small">${esc(data.scope)}</p></div><form class="filterbar updates-filter" id="updates-filter"><div><label for="updates-query">进展、主题或来源</label><input type="search" id="updates-query" value="${esc(s.q)}" placeholder="例如 CASGEVY、PCAVISION、PMID"></div><div><label for="updates-theme">主题</label><select id="updates-theme"><option value="">全部主题</option>${Object.entries(THEMES).map(([k,v])=>`<option value="${k}" ${s.theme===k?'selected':''}>${v}</option>`).join('')}</select></div><div><label for="updates-ekind">证据层级</label><select id="updates-ekind"><option value="">全部层级</option>${Object.entries(EVIDENCE_KINDS).map(([k,v])=>`<option value="${k}" ${s.ekind===k?'selected':''}>${v}</option>`).join('')}</select></div><div><label for="updates-stage">记录阶段</label><select id="updates-stage"><option value="">全部阶段</option>${Object.entries(STAGES).map(([k,v])=>`<option value="${k}" ${s.stage===k?'selected':''}>${v}</option>`).join('')}</select></div></form>${s.topic?`<p class="small">关联主题 · ${esc(byId[s.topic]?.title||s.topic)} <a href="${href({...s,topic:'',node:'',page:''})}">取消限定</a></p>`:''}<div class="evidence-summary"><p class="result-count" aria-live="polite">显示 ${found.length} / ${data.items.length} 条 · ${esc(data.asOf)}</p><div class="index-actions"><a href="${href({view:'updates'})}">全部进展</a><button id="export-updates" ${found.length?'':'disabled'}>JSON ↓</button></div></div><div class="update-list">${found.map(item=>`<article class="update-card" data-item="${esc(item.id)}"><div class="badge-row"><span class="tag">${esc(item.date)}</span><span class="tag">${esc(THEMES[item.theme]||item.theme)}</span><span class="tag ${item.evidenceKind==='clinical'?'green':item.evidenceKind==='opinion'?'amber':'purple'}">${esc(EVIDENCE_KINDS[item.evidenceKind]||item.evidenceKind)}</span><span class="tag">${esc(STAGES[item.stage]||item.stage)}</span></div><h2>${esc(item.title)}</h2><p>${esc(item.summary)}</p><p class="boundary"><strong>证据限制</strong><br>${esc(item.caveat)}</p>${item.metrics?.length?`<div class="update-metrics">${item.metrics.map(m=>`<span><strong>${esc(m.label)}</strong>${esc(m.value)}</span>`).join('')}</div>`:''}<div class="route-chips">${(item.nodeIds||[]).map(id=>byId[id]).filter(Boolean).map(n=>`<a href="${href({view:'atlas',node:n.id})}">${esc(n.title)}</a>`).join('')}</div><div class="update-links">${item.atlasUrl?`<a href="${esc(item.atlasUrl)}" target="_blank" rel="noopener noreferrer">${item.atlasUrl.includes('/cgt-atlas/')?'疗法详情':'研究详情'} ↗</a>`:''}<a href="${href({view:'updates',item:item.id})}">单条链接</a></div><div class="update-sources">${item.sources.map(src=>`<div><a href="${esc(src.url)}" target="_blank" rel="noopener">${esc(src.title)} ↗</a><div class="small">${esc(src.kind)} · ${esc(src.note)}</div></div>`).join('')}</div></article>`).join('')||'<div class="empty">暂无匹配进展。</div>'}</div></main>`;$('#export-updates').onclick=()=>download('biomed-updates.json',JSON.stringify(found,null,2),'application/json;charset=utf-8');
const updatesForm=$('#updates-filter');
const filter=()=>{clearTimeout(timer);if(!updatesForm.isConnected)return;go({view:'updates',topic:s.topic,q:$('#updates-query').value,theme:$('#updates-theme').value,ekind:$('#updates-ekind').value,stage:$('#updates-stage').value})};$('#updates-filter').onsubmit=e=>{e.preventDefault();filter()};$('#updates-theme').onchange=filter;$('#updates-ekind').onchange=filter;$('#updates-stage').onchange=filter;let timer;$('#updates-query').oninput=event=>{clearTimeout(timer);if(!event.isComposing)timer=setTimeout(filter,350)}}
async function loadDepth(id){const container=$('#deep-content');if(!container)return;container.innerHTML='<p class="small">正在载入具体研究线索…</p>';try{const r=await fetch(BASE+'data/depth/'+id+'.json',{cache:'no-cache'});if(!r.ok)throw Error('深层资料暂时无法载入');const d=await r.json();if(!container.isConnected)return;container.innerHTML=`<div class="ref-controls"><input type="search" id="product-search" aria-label="搜索本节点具体产品" placeholder="按产品、靶点或研究疾病搜索"><label class="sr-only" for="product-year">按来源年份筛选</label><select id="product-year"><option value="">全部年份</option><option value="2026">仅 2026</option></select></div><p id="product-count" class="small" aria-live="polite"></p><div class="product-list" id="products"></div><details class="ref-details"><summary>技术、疾病与其他路线 · ${d.relationships.length} 个主题关联</summary><div class="relationship-list">${d.relationships.map(x=>`<article><span class="tag">${esc(x.relation)}</span><a href="${href({view:'atlas',node:x.id})}">${esc(byId[x.id]?.title||x.id)}</a><p>${esc(x.role)} · ${esc(x.summary)}</p></article>`).join('')}</div></details>`;function products(){const q=$('#product-search').value.toLowerCase();const year=$('#product-year')?.value||'';const list=d.products.filter(p=>(!year||String(p.sourceYear)===year)&&[p.name,p.target,p.researchContext,p.scope].join(' ').toLowerCase().includes(q));$('#product-count').textContent=`显示 ${list.length} / ${d.products.length} 条线索。研究疾病不等同完整获批标签。`;$('#products').innerHTML=list.map(p=>`<article class="product-row"><div><h3>${esc(p.name)}</h3>${["sm-targeted-inhibitor-example-1","na-sirna-example-1","prot-mab-example-4","prot-peptide-example-1"].includes(p.id)?`<a href="${BASE}mechanisms/#record=${p.id}">为什么这个靶点能干预疾病 →</a>`:""}<span class="tag">${esc(p.sourceDate?(p.sourceDateKind+' '+p.sourceDate):(p.sourceYear?'来源 '+p.sourceYear:'年份未核实'))}</span><p class="small">${esc(p.scope)}</p>${p.classificationNote?`<p class="classification-note">${esc(p.classificationNote)} ${(p.classificationLinks||[]).map(c=>`<a href="${href({view:'atlas',node:c.id})}">${esc(c.title)} →</a>`).join(' ')}</p>`:''}</div><dl><dt>靶点 / 作用对象</dt><dd>${esc(p.target)}</dd><dt>研究疾病或背景</dt><dd>${esc(p.researchContext)}</dd><dt>对应原始来源</dt><dd><a href="${esc(p.source.url)}" target="_blank" rel="noopener">${esc(p.source.title)} ↗</a><small>${esc(p.source.type)} · ${esc(p.source.scope)}</small>${(p.reviewedSources||[]).filter(r=>r.url!==p.source.url).map(r=>`<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.title)} ↗</a><small>${esc(r.type||r.kind||'一手来源')} · ${esc(r.scope||r.note||'')}</small>`).join('')}</dd>${p.cgtLinks.length?`<dt>CGT 具体记录</dt><dd>${p.cgtLinks.map(c=>`<a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.title)} · ${esc(STAGES[c.stage]||c.stage)} ↗</a><small>${esc(c.stageNote)}</small>`).join('')}</dd>`:''}</dl></article>`).join('')||'<p class="small">没有匹配的具体线索。</p>'}products();$('#product-search').oninput=products;if($('#product-year'))$('#product-year').onchange=products}catch(e){container.innerHTML=`<p class="small">${esc(e.message)}</p><button id="retry-depth">重试</button>`;$('#retry-depth').onclick=()=>loadDepth(id)}}
