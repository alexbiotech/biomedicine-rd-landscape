#!/usr/bin/env python3
"""Refresh mirrored facts; preserve reviewed node text and curated topic mappings."""
import argparse,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--cgt',required=True,type=Path);parser.add_argument('--aibio',required=True,type=Path);parser.add_argument('--source-commit',default='');args=parser.parse_args()
 previous_provenance_path=P/'src/data/evidence-provenance.json';previous_provenance=json.loads(previous_provenance_path.read_text()) if previous_provenance_path.exists() else {}
 master={'cgt':json.loads(args.cgt.read_text()),'ai':json.loads(args.aibio.read_text())};lookup={k:{r['id']:r for r in rows} for k,rows in master.items()}
 # Derive collection cutoffs from the same published tree as each input.
 cutoffs={}
 for key,path,meta,field,fallback in [('cgt',args.cgt,'release.json','snapshot','updatedAt'),('ai',args.aibio,'coverage.json','updatedAt','verifiedAt')]:
  stats=path.with_name(meta)
  cutoffs[key]=json.loads(stats.read_text())[field] if stats.exists() else max(r[fallback] for r in master[key] if r.get(fallback))
  datetime.strptime(cutoffs[key],'%Y-%m-%d')
  assert len(lookup[key])==len(master[key]), 'Duplicate primary IDs'
 path=P/'src/data/evidence.json';records=json.loads(path.read_text());before=digest(path);changed=[];mapping_before={r['collection']+':'+r['id']:r['nodeIds'] for r in records}
 additions=[];new_mappings=json.loads((P/'src/data/evidence-new-mappings.json').read_text()) if (P/'src/data/evidence-new-mappings.json').exists() else {};valid_nodes={n['id'] for n in json.loads((P/'src/data/nodes.json').read_text())}
 for key,items in lookup.items():
  for id in items:
   mapping_key=key+':'+id
   if mapping_key not in mapping_before and mapping_key in new_mappings:
    mapping=new_mappings[mapping_key];assert mapping and set(mapping)<=valid_nodes,mapping_key
    records.append({'id':id,'collection':key,'nodeIds':mapping,'url':('https://alexbiotech.github.io/ai-bio-atlas/#study=' if key=='ai' else 'https://alexbiotech.github.io/cgt-atlas/#therapy=')+id});additions.append(mapping_key)
 for r in records:
  key=r['collection'];id=r['id'];assert id in lookup[key],f'Missing primary record: {key}:{id}';src=lookup[key][id];prior=canonical(r)
  if key=='cgt':
   r.update(title=src['name'],summary=src['summary'],input=src['input'],output=src['output'],stage=src['stage'],stageNote=src['stageNote'],diseases=src['diseases'],modality=src['modality'],sources=src['sources'],pros=src['pros'],cons=src['cons'])
  else:
   r.update(title=src['shortTitle'],fullTitle=src['title'],summary=src['summary'],input=src['input'],output=src['output'],stage=src['evidence'],stageNote=src['venue']+' '+str(src['year']),diseases=src.get('tasks',[]),sources=[{'title':src['title'],'url':src['url'],'kind':{'preprint':'preprint','resource':'resource','conference':'conference'}.get(src['evidence'],'paper')}],pros=src['pros'],cons=src['cons'])
   if src.get('sourceUrl') and src['sourceUrl']!=src['url']:r['sources'].append({'title':'Metadata / primary source','url':src['sourceUrl'],'kind':'metadata'})
  # Preserve identifiers and the population or time window attached to each outcome.
  extras={'trialIds':src.get('trialIds'),'outcomes':src.get('outcomes')} if key=='cgt' else {name:src.get(name) for name in ('doi','pmid','publicationDate','authors','citationTitle','citationDate','citationVersion')}
  extras['addedAt']=src.get('coverageAddedAt') if key=='ai' else src.get('addedAt')
  for name,value in extras.items():
   if value:r[name]=value
   else:r.pop(name,None)
  if prior!=canonical(r):changed.append(key+':'+id)
 assert mapping_before=={r['collection']+':'+r['id']:r['nodeIds'] for r in records if r['collection']+':'+r['id'] in mapping_before},'Curated mappings must not change during sync'
 path.write_text(json.dumps(records,ensure_ascii=False,indent=2))
 existing={key:{r['id'] for r in records if r['collection']==key} for key in master};new={key:sorted(set(lookup[key])-existing[key]) for key in master}
 provenance={'sourceCommit':args.source_commit,'syncedAt':datetime.now(timezone.utc).isoformat(timespec='seconds'),'siteReportedResearchCutoff':min(cutoffs.values()),'collectionSnapshots':cutoffs,'sourceFiles':{'cgt':{'file':'cgt-atlas/therapies.json','sha256':digest(args.cgt),'recordCount':len(master['cgt'])},'aibio':{'file':'ai-bio-atlas/data.json','sha256':digest(args.aibio),'recordCount':len(master['ai'])}},'outputBeforeSHA256':before,'outputSHA256':digest(path),'mirroredRecords':len(records),'changedRecords':changed,'explicitlyMappedAdditions':additions,'newPrimaryRecordsAwaitingMapping':new,'preservedMappingSHA256':hashlib.sha256(canonical(mapping_before)).hexdigest(),'mappingSHA256':hashlib.sha256(canonical({r['collection']+':'+r['id']:r['nodeIds'] for r in records})).hexdigest(),'scope':'Mirrors factual fields from primary atlases. Preserves nodeIds, existing reviewed node prose and original depth-group editorial text. Does not represent independent medical review.'}
 history=list(previous_provenance.get('priorPublishedInputSyncs',[]))
 if previous_provenance.get('sourceCommit') and previous_provenance.get('sourceCommit')!=args.source_commit:
  history.append({k:previous_provenance[k] for k in ['sourceCommit','syncedAt','sourceFiles','outputSHA256','mirroredRecords','preservedMappingSHA256','mappingSHA256'] if k in previous_provenance})
 if history:provenance['priorPublishedInputSyncs']=history
 # Refresh only exact-ID linked study citation metadata; leave scientific node prose untouched.
 nodes_path=P/'src/data/nodes.json';nodes=json.loads(nodes_path.read_text());citation_changes=[]
 # Keep the reverse lookups in sync with curated nodeIds, preserving their existing order.
 for node in nodes:
  for group,field in [('cgt','cgIds'),('ai','studyIds')]:
   expected=[e['id'] for e in records if e['collection']==group and node['id'] in e['nodeIds']]
   prior=node[field]
   node[field]=[uid for uid in dict.fromkeys(prior+expected) if uid in expected]
  for ref in node['references']:
   sid=ref.get('id','').removeprefix('linked-')
   if not ref.get('id','').startswith('linked-') or sid not in lookup['ai']:continue
   src=lookup['ai'][sid];prior=dict(ref)
   ref.update(title=src['title'],url=src['url'],year=src['year'],doi=src.get('doi',''),identifier=sid,verifiedMetadata=True)
   if ref!=prior:citation_changes.append({'nodeId':node['id'],'referenceId':ref['id'],'changedFields':[k for k in ref if ref[k]!=prior.get(k)]})
 nodes_path.write_text(json.dumps(nodes,ensure_ascii=False,indent=2))
 curated=P/'src/data/curation-references.json';refs=json.loads(curated.read_text())
 for node in nodes:
  if node['id'] in refs:refs[node['id']]=node['references']
 curated.write_text(json.dumps(refs,ensure_ascii=False,indent=2));provenance['linkedCitationMetadataUpdates']=citation_changes
 (P/'src/data/evidence-provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2))
 print(json.dumps({'mirrored':len(records),'changed':len(changed),'added':len(additions),'newUnmapped':{k:len(v) for k,v in new.items()},'sourceSHA256':{k:v['sha256'] for k,v in provenance['sourceFiles'].items()},'mappingPreserved':True},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
