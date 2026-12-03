"""Curate a source-linked reading layer from the archived original graph.
Keep names and research context; do not transfer historical status or effect sizes.
"""
import json,re,sys,hashlib
from pathlib import Path
P=Path(__file__).resolve().parents[1];W=Path('/workspace/site-upgrade')
sys.path.insert(0,str(W/'scripts'));import healthcare_review as hr
old=json.loads((W/'evidence/biomed-original-graph-data.json').read_text());nodes=json.loads((P/'src/data/nodes.json').read_text());nd={n['id']:n for n in nodes};cg=json.loads(Path('/workspace/cgt-atlas/dist/therapies.json').read_text())
def no_parens(s):
 while re.search(r'\([^()]*\)|（[^（）]*）',s):s=re.sub(r'\([^()]*\)|（[^（）]*）','',s)
 return s.strip(' /、，;；-')
def context(s):
 s=no_parens(s);s=re.split('——|；|;|。|：',s)[0]
 s=re.split('，(?:20[12][0-9]|FDA|已|但|并|尚|全球|首|证实|获批|确认|推进)|FDA 通过',s)[0]
 s=re.sub(r'基石|标杆|全世界|全球首[个款]|首创|根治性方案|低肝毒|高选择性|超高强效|超强|生理级|高纯度|完全免|免全身|免免疫抑制剂','',s)
 s=re.sub(r'日本 MHLW/PMDA 附条件及期限批准用于|日本 PMDA 获批|中国已获批|获日本 PMDA与欧盟 EMA批准的|加速批准|已获批|功能性治愈|首次剂量队列|全部|全员','',s)
 s=re.split(r'\b(?:I{1,3}/?I{0,2}[ab]?|Phase) 期|因最终|因.*终止|连环失败|证实|验证|录得|达到|于 20[12][0-9]|\bNCT[0-9]{8}',s)[0]
 return s.strip(' ,，;；、—') or '具体研究人群请见来源'
def target(s,nid):
 s=no_parens(s);s=re.split('；|;',s)[0]
 if nid=='mic-oncolytic-virus':return '肿瘤局部作用与抗肿瘤免疫（高层机制）'
 if nid=='mic-engineered-bacteria':return '肿瘤或代谢相关生物过程（具体目标见来源）'
 if nid=='mic-phage':return '特定细菌感染（研究覆盖范围见来源）'
 if nid=='prot-subunit-vaccine':return '病原体抗原相关免疫'
 if nid=='prot-recombinant-cytokine':
  s=re.sub(r'IL-15N72D.*','IL-15 相关免疫信号',s)
  if re.search('IL-2|IL-15',s):return 'IL-2 / IL-15 相关免疫信号（具体受体作用见来源）'
 # Preserve therapeutic targets while removing embedded construction/procedure notes.
 s=re.sub(r'\b\d+(?:\.\d+)?\s*(?:mg|ng|μg|ug|nmol|µg|Gy|GBq|MBq)(?:/kg)?\b','',s,flags=re.I)
 if nid in ['cell-in-vivo-car','cell-car-t']:s=s.split('（')[0].split('+')[0].strip()
 if re.search('敲除|定点敲入|过表达|TRAC|慢病毒|Ad5|装甲|CD47|CIITA|CISC|ITR|N1-甲基|敲入|分选|纯化|封装|构建体|多重编辑|前鞘|注射|植入|^固定.*摩尔比',s):
  s='细胞或基因功能调节（具体治疗目标见来源）' if nid.startswith(('cell-','na-','mic-')) else '该产品的药理作用对象（详见来源）'
 s=re.sub(r'超快|绝对|首创|强效|高选择性|超高|超强|完全免|高纯度|生理级|低免疫原性|低肝毒|优化型|优化','',s)
 return s.strip(' /，;；')
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
def matches(drug):
 tokens=[x.strip() for x in re.split(r'\(|\)|（|）| / | & |;|；',drug['name']) if len(norm(x))>=5]
 result=[]
 for c in cg:
  names=[c['name']]+c.get('aliases',[])
  candidates=[x.strip() for name in names for x in re.split(r'\(|\)|（|）| / | /|/ ',name) if len(norm(x))>=5]
  if any(norm(a)==norm(b) for a in tokens for b in candidates):result.append(c)
 return result
OVERRIDES={
'BIIB078 & SRP-5051 (vesleteplirsen)':('C9orf72 相关 RNA / DMD 外显子 51','C9orf72 相关 ALS 与杜氏肌营养不良症'),
'HG202 / HG204':('VEGFA / MECP2 相关 RNA','视网膜疾病与 Rett 综合征研究'),
'Vyalev (Foscarbidopa / Foslevodopa)':('多巴胺能信号补充','伴持续运动波动的成人晚期帕金森病'),
'Onapgo (Apomorphine Hydrochloride)':('多巴胺受体','成人晚期帕金森病运动波动'),
'Obinutuzumab (Gazyva)':('CD20','B 细胞相关血液肿瘤与狼疮肾炎研究'),
'Depemokimab (Exdensur)':('IL-5','重症嗜酸性粒细胞哮喘'),
}
curation=json.loads((P/'src/data/depth-curation.json').read_text()) if (P/'src/data/depth-curation.json').exists() else {}
layers=[];units=[];counter=0
roles={'cmc':'制造与质量评价','delivery':'组织可达性与分布','synbio':'细胞功能与控制的研究','discovery':'发现与机制研究','model_dx':'模型与诊断评价','design':'候选研究与表征'}
for o in old['modalities']:
 nid=o['id'];n=nd[nid];refs={r['id']:r for r in n['references']};products=[]
 for i,d in enumerate(o.get('benchmark_drugs',[])):
  d=dict(d)
  if d['name'].startswith('AMCHEPRY'):d['name']='AMSHEPRI (ragneprocel)'
  ref=refs.get(d['evidence_id']);assert ref,(nid,d['evidence_id'])
  linked=matches(d)
  tgt,ctx=OVERRIDES.get(d['name'],(target(d['target'],nid),context(d['indication'])))
  if d['name'].startswith('Exablate Neuro'):d['name']='Exablate Neuro';tgt='运动相关神经回路';ctx='特发性震颤及帕金森病研究'
  if d['name'].startswith('Columbia Portable NgFUS'):d['name']='Columbia Portable NgFUS';tgt='血脑屏障通透性研究';ctx='阿尔茨海默病及弥漫性中线胶质瘤研究'
  if d['name'].startswith('ONWARD ARC-EX'):tgt='脊髓运动回路 / 前额叶相关神经回路'
  if d['name'].startswith('Ameluz'):d['name']='Ameluz / RhodoLED';tgt='光敏作用相关皮肤病变';ctx='光化性角化病及浅表基底细胞癌研究'
  if d['name'].startswith('Proton FLASH'):tgt='肿瘤与正常组织的放射反应';ctx='骨转移及复发头颈癌研究'
  if d['name'].startswith('Electron & VHEE FLASH'):tgt='肿瘤与正常组织的放射反应';ctx='皮肤肿瘤研究'
  if d['name'].startswith('Semaglutide'):d['name']='Semaglutide (Ozempic / Wegovy / Rybelsus)';ctx='2 型糖尿病、肥胖及相关心血管、肾脏和肝脏结局研究'
  if d['name'].startswith('Pelacarsen'):tgt='LPA / apolipoprotein(a)';ctx='脂蛋白(a) 升高相关动脉粥样硬化心血管疾病'
  if d['name'].startswith('Votoplam'):tgt='HTT 相关 RNA 剪接';ctx='亨廷顿病研究'
  # A mapping is a reading aid; product labels may have narrower indications.
  products.append({'id':nid+'-example-'+str(i+1),'name':d['name'],'target':tgt,'researchContext':ctx,'sourceYear':ref['year'] or d.get('year'),'source':ref,'primarySources':[r for c in linked for r in c['sources'][:2]],'cgtLinks':[{'id':c['id'],'title':c['name'],'url':'https://alexbiotech.github.io/cgt-atlas/#therapy='+c['id'],'stage':c['stage'],'stageNote':c['stageNote']} for c in linked],'scope':'原站具体例子，经措辞整理；研究疾病不等同完整获批标签。产品现状及疗效请核对具体来源。'})
  counter+=1
 relationships=[]
 for r in o.get('enabling_techs',[]):
  if r['tech_id'] in nd:relationships.append({'id':r['tech_id'],'relation':'技术关联','role':roles.get(r.get('role'),'研究支持'),'summary':nd[r['tech_id']]['summary']})
 for r in o.get('disease_links',[]):
  if r['disease_id'] in nd:relationships.append({'id':r['disease_id'],'relation':'疾病主题','role':'按具体项目判断适用范围','summary':nd[r['disease_id']]['summary']})
 for r in o.get('related_modalities',[]):
  if r['modality_id'] in nd:relationships.append({'id':r['modality_id'],'relation':'相邻治疗路线','role':'比较研究问题，不预设竞争或联合疗效','summary':nd[r['modality_id']]['summary']})
 layer={'id':nid,'products':products,'relationships':relationships,'sourceSnapshot':o.get('last_verified','2026-11-28'),'editorialNote':'保留原始项目名称与对应引用，删除未核验的效应数值、历史阶段断言、商业判断和工程细节。来源年份是文献年份，不是产品批准日期。'};layers.append(layer)
 if curation:
  layer['products']=[child for product in products for child in curation.get('replacements',{}).get(product['id'],[product])];products=layer['products'];layer['editorialNote']=curation.get('editorialNote',layer['editorialNote'])
 content={'products':[{k:v for k,v in p.items() if k not in ['id','source','cgtLinks','primarySources']} for p in products],'relationships':relationships,'editorialNote':layer['editorialNote']}
 urls=list(dict.fromkeys([p['source']['url'] for p in products]+[r['url'] for p in products for r in p['primarySources']]))
 units.append({'unit_id':'biomed-depth:'+nid,'site_id':'biomed','kind':'product-examples-and-topic-links','title':n['title']+'：具体例子与关联说明','content':content,'source_urls':urls,'public':True,'as_of':'2026-12-02','provenance':{'path':str(P/'src/data/depth.json'),'record_id':nid,'content_sha256':hr.digest(content),'source_mapping':[{'product_index':i,'name':p['name'],'url':p['source']['url'],'title':p['source']['title'],'source_year':p['sourceYear'],'scope':p['source']['scope'],'additional_primary_sources':p['primarySources']} for i,p in enumerate(products)]}})
(P/'src/data/depth.json').write_text(json.dumps(layers,ensure_ascii=False,indent=2))
q=W/'reviews/queues/biomed-depth.jsonl';q.write_bytes(b''.join(hr.canonical(u)+b'\n' for u in units));checked,sh=hr.load_units(q)
print(json.dumps({'nodes':len(layers),'products':counter,'relationships':sum(len(l['relationships']) for l in layers),'cgtLinked':sum(bool(p['cgtLinks']) for l in layers for p in l['products']),'queueSHA256':sh},ensure_ascii=False))
