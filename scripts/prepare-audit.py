#!/usr/bin/env python3
"""Export bibliographic migration evidence, separately from medical review."""
import json,hashlib,argparse,re
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
a=argparse.ArgumentParser();a.add_argument('--original',required=True,type=Path);a.add_argument('--metadata',required=True,type=Path);args=a.parse_args()
old=json.loads(args.original.read_text());meta=json.loads(args.metadata.read_text());nodes=json.loads((P/'src/data/nodes.json').read_text());nd={n['id']:n for n in nodes};depth=json.loads((P/'src/data/depth.json').read_text())
oldnodes=[n for kind in ['modalities','technologies','biology','diseases'] for n in old[kind]];oldids={n['id'] for n in oldnodes};refs=[r for n in oldnodes for r in n.get('evidence_refs',[])];pmids=sorted({str(r['identifier']) for r in refs if r['type']=='pmid'});assert len(pmids)==meta['totalUniquePmids']
rows=[];batches=[]
for b in meta['batches']:
 found={r['id']:r for r in b['results']};batches.append({'index':b['index'],'requestedPMIDs':b['ids'],'queryURL':b['url'],'returnedRecordCount':len(found),'queryStatus':'results_saved'})
 for id in b['ids']:
  r=found.get(id)
  rows.append({'pmid':id,'batch':b['index'],'status':'metadata_returned' if r else 'not_returned_in_saved_result','title':r.get('title') if r else None,'year':r.get('pubYear') if r else None,'doi':r.get('doi') if r else None,'publicationType':r.get('pubType') if r else None})
assert sorted(r['pmid'] for r in rows)==pmids
bibliography={'scope':'Bibliographic identity and saved API results; not sentence-level scientific verification. A non-returned identifier is not proof that a paper is invalid.','retrievedAt':meta['retrievedAt'],'originalGraphSHA256':sha(args.original),'savedMetadataSHA256':sha(args.metadata),'distinctPMIDs':len(rows),'metadataReturned':sum(r['status']=='metadata_returned' for r in rows),'notReturnedPMIDs':[r['pmid'] for r in rows if r['status']!='metadata_returned'],'batches':batches,'records':rows}
(P/'src/data/bibliography-audit.json').write_text(json.dumps(bibliography,ensure_ascii=False,separators=(',',':')))
products=[]
for d in depth:
 original=next(n for n in old['modalities'] if n['id']==d['id'])
 for p in d['products']:
  original_id=p.get('originalExampleId',p['id']);idx=int(re.search(r'-example-(\d+)$',original_id).group(1))-1
  original_product=original['benchmark_drugs'][idx]
  original_ref=next(r for r in original['evidence_refs'] if r['id']==original_product['evidence_id'])
  products.append({'originalSourceReferenceId':original_ref['id'],'originalSourceURL':original_ref['url'],'displaySourceReferenceId':p['source']['id'],'displaySourceURL':p['source']['url'],'originalNodeId':d['id'],'originalIndex':idx,'originalName':original_product['name'],'displayId':p['id'],'displayName':p['name'],'sourceReferenceId':original_product['evidence_id'],'sourceURL':p['source']['url']})
corrections=[]
for n in oldnodes:
 for r in n.get('evidence_refs',[]):
  if r.get('type')=='pmid' and str(r.get('identifier'))=='39453632':
   changed=next(x for x in nd[n['id']]['references'] if x['id']==r['id'])
   corrections.append({'nodeId':n['id'],'referenceId':r['id'],'beforePMID':'39453632','afterPMID':changed['identifier'],'beforeURL':r['url'],'afterURL':changed['url'],'reason':'The earlier PMID identifies a published erratum; the revised PMID identifies the original pediatric TTP study.'})
migration={'baselineCommit':'ee2c0955','firstPublishedUpgradeCommit':'92fcb29e6d2bbcb6808c9e719f0bccebb4e8d6ce','baselineGraphURL':'https://raw.githubusercontent.com/alexbiotech/biomedicine-rd-landscape/ee2c0955/graph-data.json','baselineNodeIds':sorted(oldids),'retainedNodeIds':sorted(oldids & set(nd)),'addedNodes':[{'id':n['id'],'kind':n['kind'],'title':n['title']} for n in nodes if n['id'] not in oldids],'originalReferenceAppearances':len(refs),'originalDistinctReferenceURLs':len({r['url'] for r in refs}),'originalProductExampleCount':sum(len(n.get('benchmark_drugs',[])) for n in old['modalities']),'productExampleCount':len(products),'typedRelationshipCount':sum(len(d['relationships']) for d in depth),'citationCorrections':corrections,'productSourceMapping':products,'scope':'Counts refer to appearances in the reading layer; duplicate products and citations may occur across nodes. These are not counts of unique clinical trials.'}
(P/'src/data/migration-audit.json').write_text(json.dumps(migration,ensure_ascii=False,separators=(',',':')))
print(json.dumps({'bibliographicIDs':len(rows),'matched':bibliography['metadataReturned'],'productMappings':len(products),'originalNodesRetained':len(migration['retainedNodeIds']),'addedNodes':len(migration['addedNodes']),'citationCorrections':len(corrections)}))
