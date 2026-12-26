#!/usr/bin/env python3
"""LayerRAG-Bench historical scored archive: static vs known-fault model choice."""
import gzip,json,itertools,collections,statistics,pathlib,hashlib
dataset_path=pathlib.Path('layer_results.jsonl.gz');R=[json.loads(l) for l in gzip.open(dataset_path,'rt')]
M=sorted({r['model'] for r in R}); B=sorted({r['domain'] for r in R}); C=sorted({r['scenario_id'] for r in R}); modes=sorted({r['contract_mode'] for r in R})
assert len({(r['model'],r['task_id'],r['scenario_id'],r['contract_mode']) for r in R})==len(R)
V={(r['model'],r['task_id'],r['scenario_id'],r['contract_mode']):int(r['success']) for r in R}
I={b:sorted({r['task_id'] for r in R if r['domain']==b}) for b in B};assert all(len(v)==30 for v in I.values())
# Declared structural failures are included as a diagnostic; choice evaluation only uses scenarios
# where at least one model achieves a success in repair (the remaining four are uniformly zero).
viable=[c for c in C if any(r['scenario_id']==c and r['contract_mode']=='repair' and r['success'] for r in R)]
excluded=[c for c in C if c not in viable]
P=list(itertools.combinations(M,2)); avg=statistics.mean
loss={(p,b,c):avg(not(V[p[0],i,c,'repair'] or V[p[1],i,c,'repair']) for i in I[b]) for p in P for b in B for c in C}
acc={(m,b,c):avg(V[m,i,c,'repair'] for i in I[b]) for m in M for b in B for c in C}
def score(p,bs,cs):return avg(loss[p,b,c] for b in bs for c in cs)
def top2(bs,cs):return tuple(sorted(sorted(M,key=lambda m:(-avg(acc[m,b,c] for b in bs for c in cs),m))[:2]))
folds=[]
for b in B:
 train=[x for x in B if x!=b]
 static=min(P,key=lambda p:(score(p,train,viable),p))
 clean=min(P,key=lambda p:(score(p,train,['clean']),p))
 allbest=top2(train,viable)
 for c in viable:
  # informational upper bound: scenario is supplied as trusted class label
  oracle=min(P,key=lambda p:(score(p,train,[c]),p))
  for n,p in [('static_joint',static),('clean_joint',clean),('top_two_accuracy',allbest),('scenario_known_joint',oracle)]:
   folds.append(dict(domain=b,scenario=c,method=n,pair=p,joint_failure=loss[p,b,c]))
out={n:avg(r['joint_failure'] for r in folds if r['method']==n) for n in sorted({r['method'] for r in folds})}
structural={c:{mode:sum(r['success'] for r in R if r['scenario_id']==c and r['contract_mode']==mode) for mode in modes} for c in C}
result={'source':'https://github.com/MusaShams/layerrag-bench/blob/main/docs/public_artifact_recomputation.md','sha256':hashlib.sha256(dataset_path.read_bytes()).hexdigest(),'rows':len(R),'models':M,'viable':viable,'excluded_universally_zero':excluded,'macro_joint_failure':out,'success_counts_by_scenario_contract':structural,'folds':folds}
pathlib.Path('results05.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k!='folds'},indent=2))
