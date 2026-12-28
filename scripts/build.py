#!/usr/bin/env python3
"""Build a dependency-free static site from versioned editorial data."""
import json,hashlib,re
from pathlib import Path
from html import escape
ROOT=Path(__file__).resolve().parents[1]
BASE='/biomedicine-rd-landscape/'
nodes=json.loads((ROOT/'src/data/nodes.json').read_text())
evidence=json.loads((ROOT/'src/data/evidence.json').read_text())
byid={n['id']:n for n in nodes}
sync=json.loads((ROOT/'src/data/evidence-provenance.json').read_text())
cross_snapshot=sync['siteReportedResearchCutoff']
assert len(nodes)==len(byid), 'Duplicate node'
assert len(evidence)==sync['mirroredRecords']==len({(e['collection'],e['id']) for e in evidence})
assert hashlib.sha256((ROOT/'src/data/evidence.json').read_bytes()).hexdigest()==sync['outputSHA256']
for e in evidence:
 assert e['collection'] in {'cgt','ai'} and e['title'] and e['summary'] and e['stageNote'] and e['sources'],e['id']
 assert e['nodeIds'] and set(e['nodeIds'])<=byid.keys(),e['id']
 assert len(e['nodeIds'])==len(set(e['nodeIds'])), e['id']
 assert all(re.fullmatch(r'NCT[0-9]{8}',t) for t in e.get('trialIds',[])),e['id']
 if e['collection']=='ai' and e['stage']!='resource':
  assert e.get('authors') and all(e['authors']) and e['fullTitle'],e['id']
 if e.get('pmid'):assert str(e['pmid']).isdecimal(),e['id']
 for outcome in e.get('outcomes',[]):
  assert all(outcome[k] for k in ('label','value','scope','source')) and outcome['source'].startswith('https://'),e['id']
for collection,field in [('cgt','cgIds'),('ai','studyIds')]:
 linked={(nid,e['id']) for e in evidence if e['collection']==collection for nid in e['nodeIds']}
 assert linked=={(n['id'],eid) for n in nodes for eid in n[field]},'Inconsistent topic links for '+collection
assert all(n['id'] in byid[j]['relations'] for n in nodes for j in n['relations'])

depth=json.loads((ROOT/'src/data/depth.json').read_text())
depth_by={d['id']:d for d in depth}
late=json.loads((ROOT/'src/data/late-2026.json').read_text())
late_by={}
assert len(late['items'])==len({x['id'] for x in late['items']})
evidence_urls={e['url']for e in evidence}
for item in late['items']:
 assert set(item['nodeIds'])<=byid.keys() and item['sources'] and item['date']<=late['asOf'], item['id']
 if item.get('atlasUrl'):assert item['atlasUrl'] in evidence_urls,item['id']

 for nid in item['nodeIds']:
  late_by.setdefault(nid,[]).append(item['id'])
mechanisms={d['id']:d for d in json.loads((ROOT/'src/data/mechanism-diagrams.json').read_text())}
assert len(mechanisms)==len([n for n in nodes if n['kind']=='biology'])
collection_counts={kind:sum(e['collection']==kind for e in evidence) for kind in ['cgt','ai']}
for n in nodes:
 if n['id'].startswith('cell-'):n['group']='cell-regenerative'
 if n['id']=='tech-ai-genomics':n['group']='discovery'
 if n['id']=='tech-ai-imaging':n['group']='discovery'
 assert len(n['pros'])==2 and len(n['cons'])==2
 assert all(x in byid for x in n['relations'])
def write(path,value):
 p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n')
readings=json.loads((ROOT/'src/data/evidence-readings.json').read_text())
for uid,reading in readings.items():
 assert uid in byid and reading['title'] and len(reading['examples'])>=2,uid
 sources=[ref['url'] for ref in byid[uid]['references']]
 for example in reading['examples']:
  assert all(example[field] for field in ('label','figure','context','meaning','sourceUrl')),uid
  example['refIndex']=sources.index(example.pop('sourceUrl'))
index=[{k:v for k,v in n.items() if k not in ['references','cgIds','studyIds']}|{'referenceCount':len(n['references']),'cgCount':sum(e['collection']=='cgt' and n['id'] in e['nodeIds'] for e in evidence),'studyCount':sum(e['collection']=='ai' and n['id'] in e['nodeIds'] for e in evidence),'depthCount':len(depth_by.get(n['id'],{}).get('products',[])),'lateCount':len(late_by.get(n['id'],[]))} for n in nodes]
compact=[{k:v for k,v in e.items() if k in ['id','collection','title','summary','stage','stageNote','nodeIds','url','pmid','doi','trialIds','outcomes','addedAt','publicationDate','fullTitle','authors','citationTitle','citationDate','citationVersion']} for e in evidence]
write('data/index.json',index)
if (ROOT/'src/data/evidence-provenance.json').exists():write('data/evidence-provenance.json',json.loads((ROOT/'src/data/evidence-provenance.json').read_text()))
cgt_by={e['id']:e for e in evidence if e['collection']=='cgt'}
modality_node={'hsc-gene':'cell-hsc-gene','hsc-transplant':'cell-hsc-transplant','msc':'cell-msc','car-t':'cell-car-t','treg':'cell-treg-tolerogenic','cell-replacement':'cell-stem-ipsc','tissue-engineering':'cell-tissue-engineering','in-vivo-gene':'na-viral-gene-therapy','gene-editing':'na-gene-editing','dendritic':'cell-antigen-presenting','nk':'cell-unmodified-effector','oncolytic':'mic-oncolytic-virus','tcr-t':'cell-tcr-star-til','til':'cell-tcr-star-til'}
for d in depth:
 for product in d['products']:
  for link in product['cgtLinks']:
   if link['id'] in cgt_by:
    current=cgt_by[link['id']];link.update(title=current['title'],stage=current['stage'],stageNote=current['stageNote'],url=current['url'])
  product['primarySources']=list({r['url']:r for r in product.get('reviewedSources',[])+[r for link in product['cgtLinks'] if link['id'] in cgt_by for r in cgt_by[link['id']]['sources'][:2]]}.values())
  targets=list(dict.fromkeys(x for c in product['cgtLinks'] if c['id'] in cgt_by for x in cgt_by[c['id']]['nodeIds'] if byid[x]['kind']=='modality'))
  targets=[x for x in targets if x and x!=d['id']]
  product['classificationLinks']=[{'id':x,'title':byid[x]['title']} for x in targets]
  product['classificationNote']='此例在 CGT 图谱归于其他治疗路线；在本页用于比较，不代表类型相同。' if targets else ''
  if product['name'].startswith(('Tebentafusp','Brenetafusp')):
   product['classificationNote']='此例是可溶性 TCR 相关蛋白药物，作为非细胞路线的比较，不属于 TCR-T 或 TIL 细胞治疗。'
   product['classificationLinks']=[{'id':'prot-bispecific-tce','title':byid['prot-bispecific-tce']['title']}]
 write('data/depth/'+d['id']+'.json',d)
write('data/evidence-index.json',compact)
for n in nodes:
 direct=[e for e in compact if n['id'] in e['nodeIds']]
 neighbors=[r for r in n['relations'] if r.startswith('dis-')] if n['kind']=='biology' else n['relations']
 if not neighbors:neighbors=n['relations']
 indirect=[] if direct else [e for e in compact if set(neighbors) & set(e['nodeIds'])]
 if n['kind']=='disease':indirect=[]
 if n['kind']=='modality':indirect=[e for e in indirect if e['collection']=='ai']
 if n['kind']=='biology':
  modality_neighbors={r for r in n['relations'] if byid[r]['kind']=='modality'}
  indirect=[e for e in indirect if modality_neighbors.intersection(e['nodeIds'])]
 associated=sorted(direct or indirect,key=lambda e:e.get('addedAt',''),reverse=True)
 # Prefer two evidence collections when both are present, without ranking efficacy.
 examples=[]
 for typ in ['cgt','ai']:
  examples.extend([e for e in associated if e['collection']==typ][:3])
 for e in associated:
  if e not in examples and len(examples)<6:examples.append(e)
 write('data/nodes/'+n['id']+'.json',{'references':n['references'],**({'reading':readings[n['id']]} if n['id'] in readings else {}),'relatedEvidence':examples,'relatedEvidenceCount':len(associated),'evidenceRelation':'direct' if direct else 'neighbor','evidenceNodeIds':[n['id']] if direct else neighbors,'evidenceModalityIds':sorted(modality_neighbors) if n['kind']=='biology' else [],'evidenceCollection':'ai' if n['kind']=='modality' and not direct else '','lateUpdates':[item for item in late['items'] if n['id'] in item['nodeIds']],**({'mechanism':mechanisms[n['id']]} if n['id'] in mechanisms else {})})
template=(ROOT/'src/page.html').read_text().replace('__CSS_VERSION__',hashlib.sha256((ROOT/'assets/workbench.css').read_bytes()).hexdigest()[:12]).replace('__JS_VERSION__',hashlib.sha256((ROOT/'assets/workbench.js').read_bytes()).hexdigest()[:12])
template=template.replace('__CROSS_SNAPSHOT__',cross_snapshot).replace('__MECHANISM_VERSION__',hashlib.sha256((ROOT/'assets/mechanism-ui.js').read_bytes()).hexdigest()[:12]).replace('__CGT_COUNT__',str(collection_counts['cgt'])).replace('__AI_COUNT__',str(collection_counts['ai'])).replace('__DEPTH_COUNT__',str(sum(len(d['products']) for d in depth))).replace('__LATE_COUNT__',str(len(late['items']))).replace('__SNAPSHOT__',late['asOf'])
def page(path,node='',view='atlas'):
 p=ROOT/path;p.parent.mkdir(parents=True,exist_ok=True)
 title=(byid[node]['title']+' · ') if node else ''
 html=template.replace('__BASE__',BASE).replace('__NODE__',node).replace('__VIEW__',view).replace('<title>生物医药研发图谱</title>','<title>'+escape(title)+'生物医药研发图谱</title>')
 p.write_text(html)
page('index.html')
prefix={'modality':'modalities','technology':'technologies','biology':'biology','disease':'diseases'}
for n in nodes:page(prefix[n['kind']]+'/'+n['id']+'/index.html',n['id'])
for path,view in [('compare','compare'),('matrix','compare'),('workspace','workspace'),('evidence','evidence'),('about','about'),('updates','updates')]:page(path+'/index.html',view=view)
for path in prefix.values():page(path+'/index.html')
write('data/late-2026.json',late)
write('graph-data.json',{'schema':'biomed-evidence-graph-v2','asOf':late['asOf'],'crossAtlasSnapshot':cross_snapshot,'nodes':index,'relations':[{'source':n['id'],'target':r,'type':'topic-association'} for n in nodes for r in n['relations'] if n['id']<r],'scope':'Topic links are not causal or clinical-equivalence claims.'})
write('search-index.json',[{'id':n['id'],'type':n['kind'],'title':n['title'],'summary':n['summary'],'url':BASE+prefix[n['kind']]+'/'+n['id']+'/'} for n in nodes])
print(f'Built {len(nodes)} nodes, {len(evidence)} cross-site evidence entries. Initial data: {(ROOT/"data/index.json").stat().st_size:,} bytes.')
# Keep implementation/count provenance distinct from clinical evidence.
import runpy
runpy.run_path(str(ROOT/'scripts/refresh-reading-lineage.py'),run_name='__main__')
runpy.run_path(str(ROOT/'scripts/build-audit.py'),run_name='__main__')
runpy.run_path(str(ROOT/'scripts/build-coverage-audit.py'),run_name='__main__')

# Independent source-bounded mechanism rationale pilot.
rationales=json.loads((ROOT/'src/data/mechanism-rationales.json').read_text())
write('data/mechanism-rationales.json',rationales)
mechanism_page=(ROOT/'src/mechanisms.html').read_text()
for token,path in [('__CSS_VERSION__','assets/workbench.css'),('__RATIONALE_CSS__','assets/rationale.css'),('__RATIONALE_JS__','assets/rationale.js')]:
 mechanism_page=mechanism_page.replace(token,hashlib.sha256((ROOT/path).read_bytes()).hexdigest()[:12])
(ROOT/'mechanisms').mkdir(exist_ok=True)
(ROOT/'mechanisms/index.html').write_text(mechanism_page)
