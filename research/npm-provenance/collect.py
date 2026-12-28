#!/usr/bin/env python3
"""GET-only public registry metadata. Does not download package archives or execute code."""
import urllib.request, urllib.parse, urllib.error, json, hashlib, base64, concurrent.futures, re
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import ec, rsa, ed25519
from cryptography.hazmat.primitives import hashes, serialization
PACKAGES=['sigstore','@sigstore/bundle','@npmcli/arborist','vite','rollup','eslint','prettier','typescript']
def req(url):
    if urllib.parse.urlparse(url).hostname != 'registry.npmjs.org': raise ValueError('unrecognized endpoint')
    r=urllib.request.Request(url,headers={'User-Agent':'Axiform-read-only-provenance-research','Accept':'application/json'})
    with urllib.request.urlopen(r,timeout=15) as x: return x.read()
def decode_derstr(raw):
    # X.509 UnknownExtension commonly encodes UTF8String/IA5String. Retain only documented URI.
    if len(raw)<2 or raw[0] not in (12,19,22): return None
    ln=raw[1]; start=2
    if ln&128:
        n=ln&127
        if not n or n>4 or len(raw)<2+n: return None
        ln=int.from_bytes(raw[2:2+n],'big');start=2+n
    return raw[start:start+ln].decode('utf8') if start+ln==len(raw) else None
def pae(t,p):
    return b'DSSEv1 '+str(len(t)).encode()+b' '+t+b' '+str(len(p)).encode()+b' '+p
def collect(pkg):
    row={'package':pkg}
    try:
        url='https://registry.npmjs.org/'+urllib.parse.quote(pkg,safe='')+'/latest'
        b=req(url); meta=json.loads(b); row.update(version=meta.get('version'),metadata_sha256=hashlib.sha256(b).hexdigest())
        dist=meta.get('dist',{}); att=dist.get('attestations'); row['attestations_present']=bool(att)
        if not att:return row
        body=req(att['url']); row['attestations_url']=att['url'];row['attestations_sha256']=hashlib.sha256(body).hexdigest(); blob=json.loads(body)
        row['statements']=[]
        for a in blob.get('attestations',[]):
            bundle=a.get('bundle',{}); env=bundle.get('dsseEnvelope',{}); vm=bundle.get('verificationMaterial',{})
            if not env.get('payload'):continue
            msg=base64.b64decode(env['payload']); statement=json.loads(msg); pred=statement.get('predicate',{}); run=pred.get('runDetails',{}); m=run.get('metadata',{})
            typ=statement.get('predicateType'); subjects=statement.get('subject',[])
            integrity=dist.get('integrity',''); digest=None
            if integrity.startswith('sha512-'): digest=base64.b64decode(integrity.split('-',1)[1]).hex()
            rr={'predicate':typ,'payload_sha256':hashlib.sha256(msg).hexdigest(),'subject_sha512_matches_registry_metadata':any(s.get('digest',{}).get('sha512')==digest for s in subjects) if digest else None,'invocation_id':m.get('invocationId'), 'signatures':len(env.get('signatures',[]))}
            # older v0.2 provenance may record repository/run identifier as invocation env.
            legacy=pred.get('invocation',{}).get('environment',{})
            if not rr['invocation_id'] and all(legacy.get(k) for k in ('GITHUB_REPOSITORY','GITHUB_RUN_ID','GITHUB_RUN_ATTEMPT')):
                rr['invocation_id']='https://github.com/'+legacy['GITHUB_REPOSITORY']+'/actions/runs/'+str(legacy['GITHUB_RUN_ID'])+'/attempts/'+str(legacy['GITHUB_RUN_ATTEMPT'])
            certdata=vm.get('certificate',{}).get('rawBytes')
            if not certdata:
                chain=vm.get('x509CertificateChain',{}).get('certificates',[])
                certdata=chain[0].get('rawBytes') if chain else None
            rr['cert_uri_exts']=[]
            rr['dsse_signature_matches_embedded_leaf']=None
            if certdata:
                cert=x509.load_der_x509_certificate(base64.b64decode(certdata))
                rr['leaf_sha256']=cert.fingerprint(hashes.SHA256()).hex()
                for ex in cert.extensions:
                    if isinstance(ex.value,x509.UnrecognizedExtension):
                        try: text=decode_derstr(ex.value.value)
                        except Exception: text=None
                        if text and re.fullmatch(r'https://github\.com/[^/]+/[^/]+/actions/runs/\d+/attempts/\d+',text):
                            rr['cert_uri_exts'].append({'oid':ex.oid.dotted_string,'uri':text})
                try:
                    pk=cert.public_key(); sig=base64.b64decode(env['signatures'][0]['sig']); v=pae(env['payloadType'].encode(),msg)
                    if isinstance(pk,ec.EllipticCurvePublicKey): pk.verify(sig,v,ec.ECDSA(hashes.SHA256()))
                    elif isinstance(pk,ed25519.Ed25519PublicKey): pk.verify(sig,v)
                    else: raise ValueError('unsupported DSSE key type')
                    rr['dsse_signature_matches_embedded_leaf']=True
                except Exception as ex:rr['dsse_signature_matches_embedded_leaf']=False;rr['signature_status']=type(ex).__name__
            row['statements'].append(rr)
    except Exception as e: row['error']=type(e).__name__+': '+str(e)[:160]
    return row
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex: rows=list(ex.map(collect,PACKAGES))
    print(json.dumps(rows,indent=2,sort_keys=True))
