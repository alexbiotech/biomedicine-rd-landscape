#!/usr/bin/env python3
"""Refresh exact-ID crosslinks and explicit source-matched additions."""
from pathlib import Path
import json,argparse,hashlib
P=Path(__file__).resolve().parents[1];ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--cgt',required=True,type=Path);ap.add_argument('--source-commit',required=True);args=ap.parse_args();C={c['id']:c for c in json.loads(args.cgt.read_text())};D=json.loads((P/'src/data/depth.json').read_text());E=json.loads((P/'src/data/evidence.json').read_text());M=json.loads((P/'src/data/depth-evidence-mappings.json').read_text());changes=[]
def link(id):
 c=C[id];return {'id':id,'title':c['name'],'url':'https://alexbiotech.github.io/cgt-atlas/#therapy='+id,'stage':c['stage'],'stageNote':c['stageNote']}
for d in D:
 for p in d['products']:
  before=p.get('cgtLinks',[]);ids=list(dict.fromkeys([x['id'] for x in before]+M.get(p['id'],[])));assert all(id in C for id in ids),p['id'];p['cgtLinks']=[link(id) for id in ids]
  if before!=p['cgtLinks']:changes.append({'exampleId':p['id'],'previousIds':[x['id'] for x in before],'currentIds':ids})
(P/'src/data/depth.json').write_text(json.dumps(D,ensure_ascii=False,indent=2));pd={p['id']:p for d in D for p in d['products']};cur=json.loads((P/'src/data/depth-curation.json').read_text())
for id,items in cur['replacements'].items():
 for item in items:item['cgtLinks']=pd[item['id']]['cgtLinks']
(P/'src/data/depth-curation.json').write_text(json.dumps(cur,ensure_ascii=False,indent=2));N=json.loads((P/'src/data/nodes.json').read_text())
for n in N:
 n['cgIds']=[e['id'] for e in E if e['collection']=='cgt' and n['id'] in e['nodeIds']];n['studyIds']=[e['id'] for e in E if e['collection']=='ai' and n['id'] in e['nodeIds']]
(P/'src/data/nodes.json').write_text(json.dumps(N,ensure_ascii=False,indent=2));prov=json.loads((P/'src/data/evidence-provenance.json').read_text());prov['linkedDetailSync']={'sourceCommit':args.source_commit,'sourceFile':'cgt-atlas/therapies.json','sourceSHA256':hashlib.sha256(args.cgt.read_bytes()).hexdigest(),'explicitMappingFile':'src/data/depth-evidence-mappings.json','changedExamples':changes,'scope':'Exact IDs and explicit source-identity matches; no name-only association.'};(P/'src/data/evidence-provenance.json').write_text(json.dumps(prov,ensure_ascii=False,indent=2));print('Updated crosslinks:',len(changes),'explicit new source matches:',len(M))
