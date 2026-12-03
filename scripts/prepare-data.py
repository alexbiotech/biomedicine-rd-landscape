import json,re,html,collections
from pathlib import Path
P=Path(__file__).resolve().parents[1];W=Path('/workspace/site-upgrade');orig=json.load(open(W/'evidence/biomed-original-graph-data.json'));meta=json.load(open(W/'research-sources/biomed-pmid-metadata.json'));pub={r['id']:r for b in meta['batches'] for r in b['results']};primary=json.load(open(W/'research-sources/biomed-mechanism-primary.json'));cg=json.load(open('/workspace/cgt-atlas/dist/therapies.json'));ai=json.load(open('/workspace/sites/ai-bio-atlas/dist/data.json'));byold={x['id']:x for k in ['modalities','technologies','biology','diseases'] for x in orig[k]};nodes=[]
def shortref(r):
 if r.get('type')=='pmid' and str(r['identifier'])=='39453632':r=dict(r,identifier='38968147',url='https://pubmed.ncbi.nlm.nih.gov/38968147/',title='Caplacizumab in pediatric immune thrombotic thrombocytopenic purpura: the UK TTP Registry experience',note='原引用指向勘误；已核对原始研究。')
 pm=pub.get(str(r.get('identifier',''))) if r.get('type')=='pmid' else None;typ=r.get('type','source');label={'pmid':'论文元数据','nct':'临床登记','fda':'监管来源','commentary':'观点与背景','doi':'论文/预印本','review':'综述','chembl':'数据资源'}.get(typ,'来源');scope='元数据已核验，未逐句核对全部论断' if pm else '原站引用，需结合原文核对具体论断'
 if pm and 'review' in pm.get('pubType',''):label='综述';scope='综述元数据已核验，不等同直接实验或临床证据'
 if pm and 'preprint' in pm.get('pubType',''):label='预印本';scope='预印本元数据已核验，未经过期刊同行评审'
 if typ=='pmid' and not pm:scope='当前Europe PMC索引未命中，保留原始链接待核查'
 return {'id':r.get('id',''),'title':html.unescape(re.sub('<[^>]+>','',pm.get('title',r['title']) if pm else r['title'])),'url':r['url'],'year':int(pm.get('pubYear',r.get('year',0))) if pm else r.get('year',0),'type':label,'scope':r.get('note',scope),'identifier':str(r.get('identifier','')),'doi':pm.get('doi','') if pm else '','verifiedMetadata':bool(pm)}
for file,kind in [('modality-notes.tsv','modality'),('technology-notes.tsv','technology'),('biology-notes.tsv','biology'),('disease-notes.tsv','disease')]:
 for line in P.joinpath('src/data',file).read_text().splitlines():
  z=line.split('|');assert len(z)==8,(len(z),line[:40]);id,title,summary,inp,out,pros,cons,question=z;o=byold.get(id,{});refs=[shortref(r) for r in o.get('evidence_refs',[])];relations=[]
  if kind=='modality':relations+=[x['tech_id'] for x in o.get('enabling_techs',[])];relations+=[x['disease_id'] for x in o.get('disease_links',[])];relations+=o.get('biology_anchors',[]);relations+=[x['modality_id'] for x in o.get('related_modalities',[])]
  elif kind=='technology':relations+=o.get('biology_anchors',[]);relations+=[x['modality_id'] for x in o.get('related_modalities',[])]
  elif kind=='biology':relations+=o.get('disease_ids',[])
  else:relations+=o.get('biology_anchors',[])
  if kind=='biology':
   rr=primary[id]['results'];r=next((v for v in rr if v['id']=='36109639'),rr[0]);refs=[{'id':'primary-'+r['id'],'title':r['title'],'url':'https://doi.org/'+r['doi'],'year':int(r['pubYear']),'type':'原始研究','scope':'本轮已核验元数据与摘要。仅支持例证所述模型或人群。','identifier':r['id'],'doi':r['doi'],'verifiedMetadata':True}]
  nodes.append({'id':id,'kind':kind,'title':title,'subtitle':o.get('name_en',''),'group':o.get('pillar',o.get('stage','biology' if kind=='biology' else 'disease')),'summary':summary,'input':inp,'output':out,'pros':pros.split(';'),'cons':cons.split(';'),'question':question,'relations':list(relations),'references':refs,'evidenceNote':'比较项是研究判断维度，不是疗效评分；具体人群、产品与地区状态以原始证据为准。','cgIds':[],'studyIds':[],'sourceSnapshot':'2026-11-28' if o else '2026-12-02','reviewedAt':'2026-12-02'})
nd={x['id']:x for x in nodes}
links={'cell-hsc-gene':['bio-central-dogma-rna','bio-dna-damage-repair','tech-cell-manufacturing','dis-rare-genetic','dis-oncology-heme'],'cell-hsc-transplant':['bio-autoimmune-tolerance','tech-cell-manufacturing','dis-oncology-heme','dis-rare-genetic'],'cell-msc':['bio-autoimmune-tolerance','bio-fibrosis-senescence','tech-cell-manufacturing','dis-musculoskeletal','dis-autoimmune'],'cell-antigen-presenting':['bio-cancer-immunity-cycle','tech-cell-manufacturing','dis-oncology-solid'],'cell-unmodified-effector':['bio-cancer-immunity-cycle','tech-cell-manufacturing','dis-oncology-heme'],'tech-ai-genomics':['bio-central-dogma-rna','bio-epigenetic-chromatin','na-gene-editing','na-rna-editing','tech-omics-singlecell'],'tech-ai-imaging':['tech-omics-singlecell','tech-organoids-pdx','tech-biomarker-companion-dx','dis-oncology-solid','dis-ophthalmology'],'dis-otology':['na-viral-gene-therapy','na-gene-editing','cell-stem-ipsc'],'dis-dermatology':['cell-tissue-engineering','na-viral-gene-therapy','cell-msc'],'dis-musculoskeletal':['cell-tissue-engineering','cell-msc','na-viral-gene-therapy'],'dis-renal':['cell-msc','cell-tissue-engineering','na-gene-editing'],'dis-respiratory':['cell-msc','na-viral-gene-therapy','tech-organoids-pdx'],'dis-hepatic':['na-gene-editing','na-viral-gene-therapy','cell-stem-ipsc']}
for id,ls in links.items():nd[id]['relations']+=ls
for n in nodes:
 n['relations']=[x if isinstance(x,str) else x.get('biology_id',x.get('id','')) for x in n['relations']];n['relations']=list(dict.fromkeys(x for x in n['relations'] if x in nd and x!=n['id']))
for n in nodes:
 for rid in n['relations']:
  if n['id'] not in nd[rid]['relations']:nd[rid]['relations'].append(n['id'])
cm={'car-t':'cell-car-t','tcr-t':'cell-tcr-star-til','til':'cell-tcr-star-til','treg':'cell-treg-tolerogenic','msc':'cell-msc','hsc-gene':'cell-hsc-gene','hsc-transplant':'cell-hsc-transplant','in-vivo-gene':'na-viral-gene-therapy','gene-editing':'na-gene-editing','cell-replacement':'cell-stem-ipsc','tissue-engineering':'cell-tissue-engineering','oncolytic':'mic-oncolytic-virus','dendritic':'cell-antigen-presenting','nk':'cell-unmodified-effector'}
dm={'immune':'dis-autoimmune','metabolic':'dis-metabolic','hematology':'dis-rare-genetic','neurology':'dis-cns','ophthalmology':'dis-ophthalmology','cardiovascular':'dis-cardiovascular','musculoskeletal':'dis-musculoskeletal','dermatology':'dis-dermatology','renal':'dis-renal','hepatic':'dis-hepatic','respiratory':'dis-respiratory','otology':'dis-otology'};evidence=[]
for c in cg:
 mids=[cm[c['modality']]] if c['modality'] in cm else []
 if c['modality']=='nk':mids=['cell-car-t'] if 'CAR' in c['name']+' '+c['summary'] else []
 if 'HSCT' in c['name']:mids=['cell-hsc-transplant']
 if c['id']=='oncology-ebvallo':mids=['cell-unmodified-effector']
 if c['id'] in ['neuro-approved-zevaskyn','neuro-clin-fcx-007-2','additional-laviv']:mids=['cell-tissue-engineering']
 if c['id']=='oncology-model-01':mids=['cell-car-t']
 ds=[dm[c['area']]] if c['area'] in dm else []
 if c['area']=='hematology' and re.search('白血病|淋巴瘤|骨髓瘤|恶性肿瘤',' '.join(c['diseases'])):ds=['dis-oncology-heme']
 if c['area']=='oncology':
  t=' '.join(c['diseaseEn']+c['diseases']).lower();ds=['dis-oncology-heme'] if re.search('leukemia|leukaemia|lymphoma|myeloma|白血病|淋巴瘤|骨髓瘤',t) else ['dis-oncology-solid']
 for nid in mids+ds:nd[nid]['cgIds'].append(c['id'])
 evidence.append({'id':c['id'],'collection':'cgt','title':c['name'],'summary':c['summary'],'input':c['input'],'output':c['output'],'stage':c['stage'],'stageNote':c['stageNote'],'diseases':c['diseases'],'modality':c['modality'],'nodeIds':mids+ds,'url':'https://alexbiotech.github.io/cgt-atlas/#therapy='+c['id'],'sources':c['sources'],'pros':c['pros'],'cons':c['cons']})
am={'protein':'tech-ai-structure-design','genomics':'tech-ai-genomics','singlecell':'tech-virtual-cell-foundation','drug':'tech-ai-smallmol-rna','imaging':'tech-ai-imaging','clinical':'tech-clinical-ai','research-tools':'tech-research-agents'}
for a in ai:
 id=am[a['category']];nd[id]['studyIds'].append(a['id']);evidence.append({'id':a['id'],'collection':'ai','title':a['shortTitle'],'fullTitle':a['title'],'summary':a['summary'],'input':a['input'],'output':a['output'],'stage':a['evidence'],'stageNote':a['venue']+' '+str(a['year']),'diseases':a.get('tasks',[]),'nodeIds':[id],'url':'https://alexbiotech.github.io/ai-bio-atlas/#study='+a['id'],'sources':[{'title':a['title'],'url':a['url'],'kind':'paper'}],'pros':a['pros'],'cons':a['cons']})
for n in nodes:
 if not n['references'] and n['kind'] in ['modality','disease','technology']:
  ee=[e for e in evidence if n['id'] in e['nodeIds']];seen=set()
  for e in ee:
   for r in e['sources'][:1]:
    if r['url'] in seen:continue
    seen.add(r['url']);n['references'].append({'id':'linked-'+e['id'],'title':r['title'],'url':r['url'],'year':2026,'type':'关联产品/研究来源','scope':'来源支持其具体产品或研究；主题归类不代表整条路线有效。','identifier':'','doi':'','verifiedMetadata':False})
   if len(n['references'])>=6:break
scopes={'bio-autoimmune-tolerance':'2022年SLE研究为5名患者的早期观察；缓解信号不能推定长期永久耐受。','bio-bbb-neurovascular':'2010年小鼠发育期研究显示周细胞参与屏障形成；并非成人递送技术的临床验证。','bio-cancer-immunity-cycle':'2014年黑色素瘤患者样本研究连接既存CD8细胞与PD-1治疗反应；适用范围是该研究背景。','bio-cardiovascular-lipid':'FOURIER随机试验在既有心血管疾病人群观察PCSK9抑制和临床事件；不是所有降脂机制的通用结论。','bio-central-dogma-rna':'1998年线虫实验建立RNA干扰机制证据，不能直接证明人体产品的组织可达性。','bio-dna-damage-repair':'2005年BRCA缺陷细胞研究提供PARP相关合成致死例证；临床作用还需特定产品证据。','bio-epigenetic-chromatin':'2006年小鼠细胞研究证明细胞状态可以改变，不构成安全人体细胞产品的证据。','bio-fibrosis-senescence':'2011年小鼠研究提供衰老细胞与组织功能的因果例证；不能表述为人体抗衰老治疗已成立。','bio-host-microbiome':'2021年黑色素瘤1期研究仅10名患者，提供早期可行性及反应信号；无依据推广到其他癌种。','bio-innate-sensing':'2013年基础研究支持cGAS参与胞质DNA感知和干扰素信号；不能由此确定所有疾病中的治疗方向。','bio-metabolic-incretin':'STEP 1随机试验评估特定成人肥胖/超重人群及具体产品；不能将结果推广到所有代谢干预。','bio-neurodegeneration-proteopathy':'Clarity AD随机试验观察早期阿尔茨海默病18个月结局，报告减缓恶化及不良事件；没有证明恢复正常认知。','bio-proteostasis-ups':'2001年基础研究展示靶向蛋白降解概念；不等同所有目标均有有效且安全的人体治疗。','bio-receptor-signaling':'1996年细胞研究观察BCR-ABL相关选择性作用；后续产品临床证据是另一证据层。'}
for id,scope in scopes.items():nd[id]['evidenceNote']=scope
# Retain independently checked editorial references when migration data are regenerated.
curation_file=P/'src/data/curation-references.json'
if curation_file.exists():
 for id,references in json.loads(curation_file.read_text()).items():
  existing_urls={r['url'] for r in nd[id]['references']}
  nd[id]['references']=[r for r in references if r['url'] not in existing_urls]+nd[id]['references']
fields_file=P/'src/data/curation-node-fields.json'
if fields_file.exists():
 for id,fields in json.loads(fields_file.read_text()).items():nd[id].update(fields)
for n in nodes:
 for rid in n['relations']:
  if n['id'] not in nd[rid]['relations']:nd[rid]['relations'].append(n['id'])
P.joinpath('src/data/nodes.json').write_text(json.dumps(nodes,ensure_ascii=False,indent=2));P.joinpath('src/data/evidence.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2));P.joinpath('src/data/categories.json').write_text(json.dumps([{'id':x['id'],'name':x['short_label'],'color':x['color_hex']} for x in orig['pillars']],ensure_ascii=False,indent=2));W.joinpath('reviews/biomed-new-nodes.json').write_text(json.dumps([{'id':n['id'],'kind':n['kind'],'title':n['title'],'summary':n['summary'],'input':n['input'],'output':n['output'],'pros':n['pros'],'cons':n['cons'],'evidenceNote':n['evidenceNote']} for n in nodes],ensure_ascii=False,indent=2));print('nodes',len(nodes),'references',sum(len(n['references']) for n in nodes),'evidence',len(evidence));print(collections.Counter(n['kind'] for n in nodes))
