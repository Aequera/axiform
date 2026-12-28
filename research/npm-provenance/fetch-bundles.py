#!/usr/bin/env python3
"""Retrieve the four frozen public provenance bundles, with no package downloads."""
import pathlib,json,urllib.request,urllib.parse,hashlib,sys
here=pathlib.Path(__file__).resolve().parent
rows=json.loads((here/'collected.json').read_text())
if len(sys.argv)!=2: raise SystemExit('usage: fetch-bundles.py <new directory for verification materials>')
root=pathlib.Path(sys.argv[1]);root.mkdir(parents=True,exist_ok=True)
for i,r in enumerate(rows):
    if not r.get('attestations_url'): continue
    url=r['attestations_url']
    if urllib.parse.urlparse(url).hostname!='registry.npmjs.org':raise ValueError('unexpected registry hostname')
    req=urllib.request.Request(url,headers={'User-Agent':'Axiform-read-only-provenance-research','Accept':'application/json'})
    with urllib.request.urlopen(req,timeout=20) as response: body=response.read()
    if hashlib.sha256(body).hexdigest()!=r['attestations_sha256']:
        raise ValueError(f'Frozen envelope bytes changed: {r["package"]}')
    for entry in json.loads(body).get('attestations',[]):
        if entry.get('predicateType')=='https://slsa.dev/provenance/v1':
            (root/f'{i}.json').write_text(json.dumps(entry['bundle']))
print('Retrieved hash-matched provenance bundles; no distribution bytes retrieved.')
