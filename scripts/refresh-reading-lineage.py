"""Derive current display mappings without losing original source lineage."""
from pathlib import Path
import json,re
P=Path(__file__).resolve().parents[1];path=P/'src/data/migration-audit.json';audit=json.loads(path.read_text());original={(r['originalNodeId'],r['originalIndex']):r for r in audit['productSourceMapping']};rows=[]
for d in json.loads((P/'src/data/depth.json').read_text()):
 for p in d['products']:
  index=int(re.search(r'-example-(\d+)$',p.get('originalExampleId',p['id'])).group(1))-1;r=dict(original[(d['id'],index)]);r.update(displayId=p['id'],displayName=p['name'],sourceURL=p['source']['url'],displaySourceReferenceId=p['source']['id'],displaySourceURL=p['source']['url']);rows.append(r)
assert {(r['originalNodeId'],r['originalIndex']) for r in rows}==set(original)
nodes=json.loads((P/'src/data/nodes.json').read_text());baseline=set(audit['baselineNodeIds']);audit['addedNodes']=[{k:n[k] for k in ['id','kind','title']} for n in nodes if n['id'] not in baseline];audit['retainedNodeIds']=[n['id'] for n in nodes if n['id'] in baseline];assert set(audit['retainedNodeIds'])==baseline
audit.update(productExampleCount=len(rows),originalProductExampleCount=len(original),productSourceMapping=rows,revisionNote='Current display mappings; original source lineage retained. Not scientific claim verification.');path.write_text(json.dumps(audit,ensure_ascii=False,separators=(',',':')))
