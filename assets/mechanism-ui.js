const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const TYPES={promotes:['促进 / 支持','#267d75'],inhibits:['抑制 / 限制','#ac615b'],association:['关联 / 待验证','#7e8d9d']};
function glyph(shape){const shapes={
cell:'<circle r="32" fill="#d8eae7"/><path d="M-23-11Q-4-28 17-17M20 17Q2 30-19 17" fill="none"/><ellipse cx="5" cy="3" rx="12" ry="10" fill="#89b7b0"/>',
cells:'<circle cx="-15" cy="-8" r="20" fill="#d8eae7"/><circle cx="15" cy="9" r="22" fill="#d8eae7"/><circle cx="-14" cy="-8" r="6" fill="#89b7b0"/><circle cx="15" cy="9" r="7" fill="#89b7b0"/>',
tumour:'<path d="M-31-6Q-37-28-14-28Q-1-43 14-28Q39-29 31-5Q42 14 23 26Q4 42-11 28Q-38 30-31 8Z" fill="#efdbdd"/><circle cx="-9" cy="-8" r="8" fill="#cf9aa3"/><circle cx="15" cy="10" r="8" fill="#cf9aa3"/>',
protein:'<path d="M-31-9Q-33-27-13-26Q0-39 13-23Q39-22 29 1Q40 21 17 28Q1 39-12 23Q-38 24-31-9Z" fill="#dce5f3"/><path d="M-18-5Q0-19 13-3T12 16" fill="none" stroke-width="3"/>',
tagged:'<path d="M-27-10Q-29-28-7-25Q17-35 27-9Q38 16 12 26Q-15 35-29 10Z" fill="#dce5f3"/><circle cx="17" cy="-25" r="7" fill="#dec78b"/><circle cx="27" cy="-34" r="6" fill="#dec78b"/><circle cx="37" cy="-38" r="5" fill="#dec78b"/>',
molecules:'<circle cx="-15" cy="-12" r="11" fill="#d5e6ef"/><circle cx="16" cy="-7" r="14" fill="#b5d4df"/><circle cx="-2" cy="18" r="12" fill="#d5e6ef"/><path d="M-5-9L4-8M9 6L3 8M-11-2L-7 8" fill="none"/>',
antibody:'<path d="M0 30V0L-25-27M0 0L25-27M-5 25V1L-29-23M5 25V1L29-23" fill="none" stroke="#8d729d" stroke-width="5" stroke-linecap="round"/>',
receptor:'<path d="M-38 14H38M-38 22H38" stroke="#82a9ac" stroke-width="6"/><path d="M-8 29V-6L-24-24M8 29V-6L24-24M-24-24L-33-12M24-24L33-12" fill="none" stroke="#6d78a7" stroke-width="5"/>',
barrier:'<rect x="-37" y="-23" width="29" height="47" rx="9" fill="#d4e4ed"/><rect x="8" y="-23" width="29" height="47" rx="9" fill="#d4e4ed"/><path d="M-8-10H8M-8 2H8M-8 14H8" stroke="#5c80a0" stroke-width="4"/><circle cx="-23" cy="0" r="6" fill="#a6bfd5"/><circle cx="23" cy="0" r="6" fill="#a6bfd5"/>',
dna:'<path d="M-26-29C28-15-28 15 26 29M26-29C-28-15 28 15-26 29" fill="none" stroke="#6d78a7" stroke-width="4"/><path d="M-20-25H20M-9-14H9M-6 0H6M-9 14H9M-20 25H20" stroke="#90b5b2" stroke-width="3"/>',
rna:'<path d="M-32 17Q-25-31-15-8T4 2T22-18Q35-17 30 19" fill="none" stroke="#8a729f" stroke-width="5"/><path d="M-25 2L-36-4M-7 8L-5 24M13-9L15-26M29 5L40 9" stroke="#a895b5" stroke-width="3"/>',
chromatin:'<path d="M-42 8Q-30-35-13-8T12-8T40-1" fill="none" stroke="#7887b0" stroke-width="4"/><circle cx="-24" cy="-4" r="11" fill="#d3c0db"/><circle cx="2" cy="4" r="11" fill="#d3c0db"/><circle cx="29" cy="-7" r="11" fill="#d3c0db"/>',
neuron:'<path d="M-8 0L-29-19M-27-18L-38-16M-26-18L-29-31M2-9L10-33M9-28L23-29M9-28L0-37M11 4L35 14M29 12L40 3M29 12L35 28M-8 10L-24 33M-21 28L-36 27" fill="none" stroke-width="3"/><path d="M-15-7L0-16L16-4L9 13L-7 17Z" fill="#d2e6de"/><circle r="5" fill="#81b1a0"/>',
organ:'<path d="M-29-17Q-11-37 3-20Q20-38 31-12Q39 8 18 23Q-3 38-23 18Q-38 7-29-17Z" fill="#e6dcce"/><path d="M-14-12Q3 1 20-10M-12 12Q6 3 18 17" fill="none"/>',
tissue:'<path d="M-34-22L29-29L37 24L-28 31Z" fill="#e8ded4"/><path d="M-26-12L28-18M-23 1L30-5M-20 14L30 9" stroke="#c8b8a7"/><circle cx="-11" cy="-5" r="6" fill="#c8b8a7"/><circle cx="17" cy="13" r="6" fill="#c8b8a7"/>',
shield:'<path d="M0-34L29-19L25 10Q16 27 0 35Q-16 27-25 10L-29-19Z" fill="#dcebe3"/><path d="M-14 0L-3 12L16-13" fill="none" stroke="#538675" stroke-width="4"/>',
heart:'<path d="M0 31C-65-10-19-52 0-20C22-53 65-9 0 31Z" fill="#efd8d9"/><path d="M-29-3H-11L-4-16L6 11L14-3H30" fill="none" stroke="#b46d79" stroke-width="3"/>',
artery:'<ellipse rx="31" ry="34" fill="#e8cfd0"/><ellipse rx="22" ry="26" fill="#fff"/><path d="M-20 14Q-8-3 8 3Q19 7 20 18Q0 37-20 14Z" fill="#dccb96"/>',
liver:'<path d="M-35-8Q-19-34 17-24L37-12Q29 10 2 22L-27 25Q-40 12-35-8Z" fill="#e1c7bf"/><path d="M3-23L-4 20" fill="none"/>',
gut:'<path d="M-29-24H14Q34-23 26-8L-17-8Q-30-6-19 8H19Q31 10 21 25H-24" fill="none" stroke="#9caa84" stroke-width="12" stroke-linecap="round"/><path d="M-29-24H14Q34-23 26-8L-17-8Q-30-6-19 8H19Q31 10 21 25H-24" fill="none" stroke="#e8eddf" stroke-width="6"/>',
brain:'<path d="M0-27Q-19-39-27-19Q-43-15-32 2Q-42 21-18 25Q-9 39 0 27Q16 39 25 22Q43 15 33-3Q42-22 20-25Q11-40 0-27Z" fill="#e0ddec"/><path d="M0-24V27M-21-13Q-5-12-13 4M20-13Q6-12 15 5M-24 15Q-13 22-7 12M24 15Q13 22 7 12" fill="none"/>',
matrix:'<path d="M-34-26L34 26M-34 0L10 33M-13-33L34 10M-34 26L34-26M-34 0L10-33M-13 33L34-10" fill="none" stroke="#9ab09e" stroke-width="4"/>',
microbes:'<rect x="-31" y="-25" width="13" height="32" rx="7" fill="#c7decb" transform="rotate(-25)"/><rect x="11" y="-6" width="14" height="34" rx="7" fill="#a7cab1" transform="rotate(22)"/><circle cx="15" cy="-23" r="10" fill="#c7decb"/><circle cx="-13" cy="23" r="8" fill="#dbe9d4"/>',
proteasome:'<path d="M-27-24H27V24H-27Z" fill="#e6d8b9"/><ellipse cy="-24" rx="27" ry="10" fill="#f6eddb"/><ellipse cy="24" rx="27" ry="10" fill="#dbc69a"/><path d="M-17-19V20M-5-16V23M7-16V23M18-19V20" stroke="#bda575" stroke-width="3"/>',
scale:'<rect x="-31" y="-30" width="62" height="60" rx="14" fill="#dbe7ed"/><path d="M-18-10Q0-29 18-10" fill="none" stroke-width="3"/><path d="M0-11L10-21" stroke-width="3"/><path d="M-13 9V21M13 9V21" stroke="#92b1c0" stroke-width="8"/>'};return shapes[shape]||shapes.protein}

function backdrop(scene,w,h){
 const m=w<600,scale=`transform="scale(${w/800} ${h/440})"`;
 const scenes={
 immune:'<ellipse cx="345" cy="205" rx="270" ry="175" fill="#edf0f6"/><circle cx="310" cy="140" r="100" fill="#dce7ed"/><circle cx="330" cy="145" r="57" fill="#e9eff3"/><path d="M540 235Q660 180 758 260L755 385Q640 425 545 350Z" fill="#e7d8d7"/>',
 barrier:'<path d="M0 0H800V160H0Z" fill="#e8edf6"/><path d="M0 224H800V440H0Z" fill="#edf0e6"/><path d="M0 170H800M0 216H800" stroke="#a7c4bc" stroke-width="8"/>'+Array.from({length:12},(_,i)=>`<rect x="${i*70-10}" y="172" width="65" height="42" rx="17" fill="#c8dcd4" stroke="#9db7ad"/>`).join(''),
 tumour:'<path d="M530 65Q650 10 762 90L800 365Q640 425 510 340Q460 190 530 65Z" fill="#eadcdd"/>'+[[-20,30],[50,-20],[95,45],[30,100],[-40,130],[80,165]].map(([dx,dy])=>`<circle cx="${640+dx}" cy="${150+dy}" r="32" fill="#d8c1cb"/><circle cx="${635+dx}" cy="${152+dy}" r="10" fill="#ccb5c5"/>`).join('')+'<path d="M10 35Q200 90 280 20M10 395Q200 340 280 420" fill="none" stroke="#c6d9d8" stroke-width="18"/>',
 vessel:'<path d="M-30 170Q370 35 840 220L850 345Q390 160-30 295Z" fill="#efdfdd" stroke="#dac2be" stroke-width="10"/><path d="M490 135Q560 240 735 240Q620 170 490 135" fill="#dccaa1"/><circle cx="170" cy="195" r="11" fill="#c6b985"/><circle cx="445" cy="183" r="13" fill="#c6b985"/><circle cx="750" cy="276" r="11" fill="#c6b985"/>',
 expression:'<ellipse cx="420" cy="220" rx="370" ry="205" fill="#ecf2ee" stroke="#c8d6d2" stroke-width="3"/><ellipse cx="148" cy="208" rx="115" ry="157" fill="#e5e4f0" stroke="#c3c0d8" stroke-width="3"/><path d="M230 100Q255 140 253 180M250 245Q245 285 225 320" fill="none" stroke="#a7a4c7" stroke-width="8"/>',
 repair:'<path d="M70 210Q165 205 220 95H430Q500 100 570 205M70 210Q165 215 220 315H430Q500 310 570 205" fill="none" stroke="#e5e8ec" stroke-width="70"/><path d="M61 190L75 217L55 240M76 190L62 217L82 240" stroke="#ada8c3" fill="none" stroke-width="5"/>',
 chromatin:'<path d="M25 100Q80 30 135 100T245 100T355 100T465 100T575 100T685 100" fill="none" stroke="#bab4cf" stroke-width="4"/>'+[80,190,300,410,520,630].map(cx=>`<ellipse cx="${cx}" cy="100" rx="26" ry="31" fill="#d8d3e7"/>`).join('')+'<ellipse cx="180" cy="310" rx="110" ry="105" fill="#e7eee9"/><ellipse cx="575" cy="310" rx="110" ry="105" fill="#e9e5ef"/>',
 matrix:'<path d="M20 65L780 375M20 140L680 420M120 20L780 300M20 220L470 420M20 375L780 65M20 300L680 20M120 420L780 140M20 220L470 20" fill="none" stroke="#bdcbbb" stroke-width="3"/><path d="M550 20L785 70V360L600 420Q540 230 550 20Z" fill="#e8e4d6"/><path d="M570 45L755 345M610 30L770 270M550 145L690 390" stroke="#c7bda3" stroke-width="5"/>',
 gut:'<path d="M0 25H800V155Q765 115 730 170T660 170T590 170T520 170T450 170T380 170T310 170T240 170T170 170T100 170T30 170L0 180Z" fill="#ece5d8"/><path d="M0 180Q30 210 65 175T135 175T205 175T275 175T345 175T415 175T485 175T555 175T625 175T695 175T765 175" fill="none" stroke="#c8b79f" stroke-width="12"/><path d="M0 240Q280 190 800 265V430H0Z" fill="#edf1e9"/>',
 innate:'<ellipse cx="400" cy="220" rx="390" ry="210" fill="#eef2ed" stroke="#c6d5cd" stroke-width="3"/><ellipse cx="140" cy="340" rx="105" ry="75" fill="#e2e2ee"/><path d="M530 190Q650 145 748 210M520 220Q650 175 748 240M520 250Q650 205 748 270M530 280Q650 235 748 300" fill="none" stroke="#c8c5d8" stroke-width="10"/>',
 metabolic:'<path d="M335 22Q410 0 445 52L427 102Q510 165 475 295L455 430H335L320 295Q285 160 352 103Z" fill="#e8edec"/><path d="M360 200Q450 155 450 245T365 310Q325 290 370 267T410 220" fill="none" stroke="#d6caba" stroke-width="18"/><path d="M395 102V180" stroke="#c8cdd4" stroke-width="8"/>',
 neural:'<path d="M200 300L120 210L40 200M120 210L120 145M200 300L95 345L20 420M200 300L240 180L315 125M240 180L210 80M200 300L385 330L455 410M385 330L460 240M460 240L560 200M460 240L490 130M460 240L650 330L760 285M650 330L730 420" fill="none" stroke="#c6ccd9" stroke-width="8" stroke-linecap="round"/><circle cx="200" cy="300" r="44" fill="#dde1eb"/><circle cx="460" cy="240" r="35" fill="#dde1eb"/>',
 proteasome:'<path d="M45 235Q85 145 130 235T220 235T310 235T400 235T490 235T580 235" fill="none" stroke="#c4d6d0" stroke-width="6"/><path d="M635 245L780 220V400L635 410Z" fill="#ede4d2"/><ellipse cx="705" cy="233" rx="74" ry="24" fill="#e2d2b1"/><path d="M655 263V380M680 266V387M708 263V390M735 257V387M760 248V382" stroke="#d4c5a6" stroke-width="7"/>',
 signaling:'<rect width="800" height="145" fill="#eef0f7"/><rect y="168" width="800" height="272" fill="#eaf1ed"/><path d="M0 148H800M0 165H800" stroke="#b9d0c7" stroke-width="5"/>'+Array.from({length:31},(_,i)=>`<path d="M${i*27} 148V165" stroke="#c2d7ce" stroke-width="3"/>`).join('')};
 let shape=scenes[scene]||'';
 if(m&&scene==='expression')shape='<ellipse cx="400" cy="220" rx="390" ry="210" fill="#ecf2ee" stroke="#c8d6d2" stroke-width="3"/><ellipse cx="225" cy="85" rx="190" ry="78" fill="#e5e4f0" stroke="#c3c0d8" stroke-width="3"/>';
 if(m&&scene==='barrier')shape='<rect width="800" height="145" fill="#e8edf6"/><rect y="198" width="800" height="242" fill="#edf0e6"/><path d="M0 158H800M0 188H800" stroke="#a7c4bc" stroke-width="8"/>'+Array.from({length:10},(_,i)=>`<rect x="${i*84}" y="160" width="78" height="26" rx="10" fill="#c8dcd4" stroke="#9db7ad"/>`).join('');
 if(m&&scene==='signaling')shape='<rect width="800" height="108" fill="#eef0f7"/><rect y="122" width="800" height="318" fill="#eaf1ed"/><path d="M0 109H800M0 121H800" stroke="#b9d0c7" stroke-width="5"/>'+Array.from({length:31},(_,i)=>`<path d="M${i*27} 109V121" stroke="#c2d7ce" stroke-width="3"/>`).join('');
 return `<g class="mechanism-scene" aria-hidden="true" ${scale}>${shape}</g>`;
}
function lines(label){
 if(label.includes(' / '))return label.split(' / ');
 if([...label].length<=9)return [label];
 const chars=[...label],half=Math.ceil(chars.length/2);return [chars.slice(0,half).join(''),chars.slice(half).join('')];
}
function edgeGeometry(a,b,curve){
 const dx=b.x-a.x,dy=b.y-a.y,len=Math.max(1,Math.hypot(dx,dy));
 const cx=(a.x+b.x)/2-dy/len*curve,cy=(a.y+b.y)/2+dx/len*curve;
 const al=Math.max(1,Math.hypot(cx-a.x,cy-a.y)),bl=Math.max(1,Math.hypot(b.x-cx,b.y-cy));
 const start={x:a.x+(cx-a.x)/al*43,y:a.y+(cy-a.y)/al*43};
 const end={x:b.x-(b.x-cx)/bl*47,y:b.y-(b.y-cy)/bl*47};
 return {d:`M${start.x} ${start.y} Q${cx} ${cy} ${end.x} ${end.y}`,at:t=>({x:(1-t)**2*start.x+2*t*(1-t)*cx+t*t*end.x,y:(1-t)**2*start.y+2*t*(1-t)*cy+t*t*end.y})};
}
function labelGeometry(n,p,w){
 const label=lines(n.label),max=Math.max(...label.map(l=>[...l].length)),width=Math.min(190,max*17+14),x=Math.max(width/2+3,Math.min(w-width/2-3,p.x));
 return {label,x,left:x-width/2,top:p.y+42,width,height:label.length*22+5};
}
function placeConnection(a,b,curve,positions,labels,used,w,h){
 let best=null;
 for(const bend of [curve,curve+35,curve-35,curve+70,curve-70,curve+110,curve-110]){
  const geo=edgeGeometry(a,b,bend);
  for(const t of [.5,.4,.6,.3,.7,.2,.8,.15,.85]){
   const p=geo.at(t);let collision=Math.max(0,19-p.x,p.x-w+19,19-p.y,p.y-h+19)*20;
   for(const n of Object.values(positions))collision+=Math.max(0,59-Math.hypot(p.x-n.x,p.y-n.y))*10;
   for(const r of Object.values(labels)){const dx=Math.max(r.left-p.x,0,p.x-r.left-r.width),dy=Math.max(r.top-p.y,0,p.y-r.top-r.height);collision+=Math.max(0,18-Math.hypot(dx,dy))*10}
   for(const n of used)collision+=Math.max(0,35-Math.hypot(p.x-n.x,p.y-n.y))*10;
   const score=collision+Math.abs(bend-curve)*.025+Math.abs(t-.5)*2;
   if(!best||score<best.score)best={d:geo.d,mx:p.x,my:p.y,score,collision};
  }
  if(best.collision===0&&bend===curve)break;
 }
 used.push({x:best.mx,y:best.my});return best;
}
export function mountMechanism(host,data){
 let selected=data.focus||data.nodes[0].id,selectedType='node',mode='',destroyed=false;
 const id='mechanism-'+data.id,byId=Object.fromEntries(data.nodes.map(n=>[n.id,n]));
 host.className='mechanism-card';
 host.innerHTML=`<div class="mechanism-heading"><div><span class="eyebrow">生物关系 · 可交互示意</span><h2>${esc(data.title)}</h2></div><span class="mechanism-hint">选择结构或连线，查看含义</span></div><div class="mechanism-layout"><div class="mechanism-visual"><div class="mechanism-svg"></div><div class="mechanism-legend" aria-label="关系图例">${Object.entries(TYPES).map(([key,[label,color]])=>`<span><svg width="32" height="14" viewBox="0 0 32 14" aria-hidden="true"><path d="M1 7H27" stroke="${color}" stroke-width="2" ${key==='association'?'stroke-dasharray="4 4"':''}/>${key==='promotes'?`<path d="M21 3L28 7L21 11" fill="none" stroke="${color}" stroke-width="2"/>`:key==='inhibits'?`<path d="M27 2V12" stroke="${color}" stroke-width="2"/>`:''}</svg>${label}</span>`).join('')}</div><p class="mechanism-caption">${esc(data.caption)}<span>键盘：Tab 选择，Enter 或空格展开。</span></p></div><aside class="mechanism-explanation" aria-live="polite" aria-atomic="true"></aside></div><div class="mechanism-scope"><strong>这张图的证据边界</strong><p>${esc(data.scope)}</p><a href="${esc(data.sourceUrls[0])}" target="_blank" rel="noopener">原始研究 · ${esc(data.sourceYear)} ↗</a><span>${esc(data.sourceTitle)}</span></div>`;
 const svgHost=host.querySelector('.mechanism-svg'),panel=host.querySelector('.mechanism-explanation');
 function explain(){
  const node=selectedType==='node'?byId[selected]:null,edge=selectedType==='edge'?data.edges.find(e=>e.id===selected):null;
  if(!node&&!edge)return;
  const type=node?'结构与角色':TYPES[edge.kind][0],title=node?.label||edge.label,text=node?.explanation||edge.explanation;
  panel.innerHTML=`<span class="mechanism-role">${esc(type)}</span><h3>${esc(title)}</h3>${node?`<p class="mechanism-role-detail">${esc(node.role)}</p>`:`<p class="mechanism-role-detail">${esc(byId[edge.source].label)} <span aria-hidden="true">${edge.kind==='inhibits'?'⊣':edge.kind==='promotes'?'→':'↔'}</span> ${esc(byId[edge.target].label)}</p>`}<p>${esc(text)}</p><p class="mechanism-panel-foot">解释所选关系，不推断临床疗效。</p>`;
  svgHost.querySelectorAll('[data-mechanism-line]').forEach(el=>el.classList.toggle('is-selected',selectedType==='edge'&&el.dataset.mechanismLine===selected));
  svgHost.querySelectorAll('[data-mechanism-node],[data-mechanism-edge]').forEach(el=>{const active=(el.dataset.mechanismNode===selected&&selectedType==='node')||(el.dataset.mechanismEdge===selected&&selectedType==='edge');el.setAttribute('aria-pressed',String(active));el.classList.toggle('is-selected',active)});
 }
 function draw(){
  if(destroyed)return;
  const compact=svgHost.clientWidth<590,next=compact?'compact':'wide';if(mode===next)return;mode=next;
  const w=compact?400:800,h=compact?600:440,positions=Object.fromEntries(data.nodes.map(n=>[n.id,{x:compact?n.mx:n.x,y:compact?n.my:n.y}]));
  const labels=Object.fromEntries(data.nodes.map(n=>[n.id,labelGeometry(n,positions[n.id],w)])),used=[];
  const geometry=Object.fromEntries(data.edges.map(e=>[e.id,placeConnection(positions[e.source],positions[e.target],(compact?e.mcurve:e.curve)||0,positions,labels,used,w,h)]));
  svgHost.dataset.layout=mode;
  svgHost.innerHTML=`<svg class="mechanism-diagram" viewBox="0 0 ${w} ${h}" role="group" aria-label="${esc(data.title)}" aria-describedby="${id}-description"><desc id="${id}-description">${esc(data.caption)} 图中结构与连线可以用键盘或点击选择，解释显示在图旁或图下。</desc><defs><marker id="${id}-arrow" viewBox="0 0 12 12" markerWidth="10" markerHeight="10" refX="9" refY="6" orient="auto-start-reverse"><path d="M2 2L10 6L2 10" fill="none" stroke="#267d75" stroke-width="1.8"/></marker><marker id="${id}-bar" viewBox="0 0 12 12" markerWidth="10" markerHeight="10" refX="6" refY="6" orient="auto"><path d="M6 1V11" stroke="#ac615b" stroke-width="2"/></marker></defs>${backdrop(data.scene,w,h)}<g class="mechanism-connections">${data.edges.map(e=>{const geo=geometry[e.id],color=TYPES[e.kind][1],symbol=e.kind==='promotes'?'+':e.kind==='inhibits'?'−':'↔';return `<g role="button" tabindex="0" data-mechanism-edge="${esc(e.id)}" class="mechanism-edge" aria-label="${esc(e.label)}：${esc(byId[e.source].label)}与${esc(byId[e.target].label)}" aria-pressed="false"><title>${esc(e.label)}</title><path class="edge-hit" d="${geo.d}"/><path class="edge-line" d="${geo.d}" fill="none" stroke="${color}" stroke-width="2" ${e.kind==='association'?'stroke-dasharray="6 5"':`marker-end="url(#${id}-${e.kind==='promotes'?'arrow':'bar'})"`}/><circle class="edge-touch" cx="${geo.mx}" cy="${geo.my}" r="20" fill="transparent"/><circle class="edge-badge" cx="${geo.mx}" cy="${geo.my}" r="14" fill="#fff" stroke="${color}" stroke-width="1.3"/><text x="${geo.mx}" y="${geo.my+5}" text-anchor="middle" fill="${color}" class="edge-symbol">${symbol}</text></g>`}).join('')}</g><g class="mechanism-structures">${data.nodes.map(n=>{const p=positions[n.id],label=labels[n.id].label,labelwidth=labels[n.id].width,lx=labels[n.id].x;return `<g role="button" tabindex="0" data-mechanism-node="${esc(n.id)}" class="mechanism-node" aria-label="${esc(n.label)}：${esc(n.role)}" aria-pressed="false"><title>${esc(n.label)}</title><circle class="node-halo" cx="${p.x}" cy="${p.y}" r="43"/><g transform="translate(${p.x} ${p.y})" stroke="#5e797c" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true" pointer-events="none">${glyph(n.shape)}</g><rect class="node-label-bg" x="${lx-labelwidth/2}" y="${p.y+42}" width="${labelwidth}" height="${label.length*22+5}" rx="5"/><text class="node-label" x="${lx}" y="${p.y+60}" text-anchor="middle">${label.map((l,i)=>`<tspan x="${lx}" dy="${i?22:0}">${esc(l)}</tspan>`).join('')}</text></g>`}).join('')}</g></svg>`;
  const connections=svgHost.querySelector('.mechanism-connections'),paths=document.createElementNS('http://www.w3.org/2000/svg','g');
  connections.before(paths);connections.querySelectorAll('[data-mechanism-edge]').forEach(el=>{const group=document.createElementNS('http://www.w3.org/2000/svg','g');group.classList.add('mechanism-edge-path');group.dataset.mechanismLine=el.dataset.mechanismEdge;group.append(el.querySelector('.edge-hit'),el.querySelector('.edge-line'));paths.append(group)});
  explain();
 }
 function select(event){const el=event.target.closest('[data-mechanism-node],[data-mechanism-edge],[data-mechanism-line]');if(!el)return;if(event.type==='keydown'&&!['Enter',' '].includes(event.key))return;if(event.type==='keydown')event.preventDefault();selectedType=el.dataset.mechanismNode?'node':'edge';selected=el.dataset.mechanismNode||el.dataset.mechanismEdge||el.dataset.mechanismLine;explain()}
 svgHost.addEventListener('click',select);svgHost.addEventListener('keydown',select);
 draw();const observer=new ResizeObserver(draw);observer.observe(svgHost);
 return ()=>{destroyed=true;observer.disconnect();svgHost.removeEventListener('click',select);svgHost.removeEventListener('keydown',select)};
}
