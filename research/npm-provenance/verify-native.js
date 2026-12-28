// Uses existing sigstore npm library. Input files are DSSE bundles, not package payloads.
// No package is installed or executed by this script. Cache TUF metadata in a local temp dir.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const loadModule = createRequire(import.meta.url);
const sigstore = loadModule(process.env.SIGSTORE_MODULE || 'sigstore');
const dir = process.argv[2];
if (!dir) throw Error('Provide directory containing only provenance bundles');
(async () => {
  const v = await sigstore.createVerifier({tufCachePath: path.join(dir, 'tuf'), timeout: 15000});
  const rows=[];
  for (const filename of fs.readdirSync(dir).filter(n=>/^\d+\.json$/.test(n)).sort()){
    const original=JSON.parse(fs.readFileSync(path.join(dir,filename),'utf8'));
    const statement=JSON.parse(Buffer.from(original.dsseEnvelope.payload,'base64'));
    const m=statement.predicate?.runDetails?.metadata;
    const invocation=m?.invocationId;
    const row={filename,invocation,original_valid:false,tamper_rejected:false};
    try { await v.verify(original); row.original_valid=true; }
    catch(e) {row.original_error=e.constructor.name; rows.push(row); continue;}
    if (typeof invocation==='string' && /\/attempts\/\d+$/.test(invocation)) {
      const changed=structuredClone(original);
      const modified=JSON.parse(Buffer.from(changed.dsseEnvelope.payload,'base64'));
      modified.predicate.runDetails.metadata.invocationId=invocation.replace(/\/attempts\/(\d+)$/,(_,n)=>'/attempts/'+(Number(n)+1));
      changed.dsseEnvelope.payload=Buffer.from(JSON.stringify(modified),'utf8').toString('base64');
      try{await v.verify(changed);}
      catch(e){row.tamper_rejected=true;row.tamper_error=e.constructor.name;}
    }
    rows.push(row);
  }
  console.log(JSON.stringify(rows,null,2));
})().catch(e=>{console.error(e.constructor.name,e.message);process.exitCode=1;});
