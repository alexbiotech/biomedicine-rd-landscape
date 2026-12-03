#!/usr/bin/env python3
"""Refresh mirrored facts; preserve reviewed node text and curated topic mappings."""
import argparse,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--cgt',required=True,type=Path);parser.add_argument('--aibio',required=True,type=Path);args=parser.parse_args()
 master={'cgt':json.loads(args.cgt.read_text()),'ai':json.loads(args.aibio.read_text())};lookup={k:{r['id']:r for r in rows} for k,rows in master.items()}
 path=P/'src/data/evidence.json';records=json.loads(path.read_text());before=digest(path);changed=[];mapping_before={r['collection']+':'+r['id']:r['nodeIds'] for r in records}
 for r in records:
  key=r['collection'];id=r['id'];assert id in lookup[key],f'Missing primary record: {key}:{id}';src=lookup[key][id];prior=canonical(r)
  if key=='cgt':
   r.update(title=src['name'],summary=src['summary'],input=src['input'],output=src['output'],stage=src['stage'],stageNote=src['stageNote'],diseases=src['diseases'],modality=src['modality'],sources=src['sources'],pros=src['pros'],cons=src['cons'])
  else:
   r.update(title=src['shortTitle'],fullTitle=src['title'],summary=src['summary'],input=src['input'],output=src['output'],stage=src['evidence'],stageNote=src['venue']+' '+str(src['year']),diseases=src.get('tasks',[]),sources=[{'title':src['title'],'url':src['url'],'kind':'preprint' if src['evidence']=='preprint' else 'paper'}],pros=src['pros'],cons=src['cons'])
   if src.get('sourceUrl') and src['sourceUrl']!=src['url']:r['sources'].append({'title':'Metadata / primary source','url':src['sourceUrl'],'kind':'metadata'})
  if prior!=canonical(r):changed.append(key+':'+id)
 assert mapping_before=={r['collection']+':'+r['id']:r['nodeIds'] for r in records},'Curated mappings must not change during sync'
 path.write_text(json.dumps(records,ensure_ascii=False,indent=2))
 existing={key:{r['id'] for r in records if r['collection']==key} for key in master};new={key:sorted(set(lookup[key])-existing[key]) for key in master}
 provenance={'syncedAt':datetime.now(timezone.utc).isoformat(timespec='seconds'),'siteReportedResearchCutoff':'2026-12-02','sourceFiles':{'cgt':{'file':'cgt-atlas/therapies.json','sha256':digest(args.cgt),'recordCount':len(master['cgt'])},'aibio':{'file':'ai-bio-atlas/data.json','sha256':digest(args.aibio),'recordCount':len(master['ai'])}},'outputBeforeSHA256':before,'outputSHA256':digest(path),'mirroredRecords':len(records),'changedRecords':changed,'newPrimaryRecordsAwaitingMapping':new,'mappingSHA256':hashlib.sha256(canonical(mapping_before)).hexdigest(),'scope':'Mirrors factual fields from primary atlases. Preserves nodeIds, reviewed 97-node prose and 38 original depth-group editorial text. Does not represent independent medical review.'}
 (P/'src/data/evidence-provenance.json').write_text(json.dumps(provenance,ensure_ascii=False,indent=2))
 print(json.dumps({'mirrored':len(records),'changed':len(changed),'newUnmapped':{k:len(v) for k,v in new.items()},'sourceSHA256':{k:v['sha256'] for k,v in provenance['sourceFiles'].items()},'mappingPreserved':True},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
