#!/usr/bin/env python3
"""Compare decoded claims, trusted native envelope verification and public GitHub metadata."""
import json,pathlib,sys,re,base64
from cryptography import x509
here=pathlib.Path(__file__).resolve().parent
rows=json.loads((here/'collected.json').read_text())
native={r['filename']:r for r in json.loads((here/'native-results.json').read_text())}
runs={(r['repo'],r['id'],r['claimed_attempt']):r for r in json.loads((here/'github-attempts.json').read_text())['runs']}
root=pathlib.Path(sys.argv[1])
out=[]
for i,row in enumerate(rows):
    if not row.get('attestations_url'):continue
    p=root/f'{i}.json'; b=json.loads(p.read_text());vm=b['verificationMaterial']; crt=vm.get('certificate',{}).get('rawBytes') or vm['x509CertificateChain']['certificates'][0]['rawBytes']
    c=x509.load_der_x509_certificate(base64.b64decode(crt));s=json.loads(base64.b64decode(b['dsseEnvelope']['payload']))
    def read_oid(suffix):
        raw=c.extensions.get_extension_for_oid(x509.ObjectIdentifier('1.3.6.1.4.1.57264.1.'+suffix)).value.value
        assert raw[0]==12 and raw[1]<128 and raw[1]==len(raw)-2
        return raw[2:].decode('utf8')
    invocation=s['predicate']['runDetails']['metadata']['invocationId']
    m=re.fullmatch('https://github.com/([^/]+/[^/]+)/actions/runs/(\\d+)/attempts/(\\d+)',invocation)
    assert m
    repo,id,attempt=m.group(1),m.group(2),int(m.group(3));r=runs[(repo,id,attempt)]
    deps=s['predicate']['buildDefinition']['resolvedDependencies']
    sha=r['specific']['head_sha']
    selected=next(a for a in row['statements'] if a['predicate']=='https://slsa.dev/provenance/v1')
    out.append({'package':row['package'],'version':row['version'],'invocation_id':invocation,
      'cert_invocation_matches':read_oid('21')==invocation,
      'cert_source_repo_matches':read_oid('12')=='https://github.com/'+repo,
      'cert_source_digest_matches_run_head_sha':read_oid('13')==sha,
      'source_dep_commit_matches_run_head_sha':any('github.com/'+repo+'@' in d.get('uri','') and d.get('digest',{}).get('gitCommit')==sha for d in deps),
      'run_attempt_matches':r['specific']['run_attempt']==attempt,
      'subject_digest_matches_registry_metadata':selected['subject_sha512_matches_registry_metadata'],
      'native_original_valid':native[p.name]['original_valid'],
      'native_tamper_rejected':native[p.name]['tamper_rejected']})
print(json.dumps(out,indent=2,sort_keys=True))
