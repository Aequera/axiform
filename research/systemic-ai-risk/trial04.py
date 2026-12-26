#!/usr/bin/env python3
"""Leave-one-benchmark-out model + input choice, equal two recorded calls."""
import csv,collections,itertools,statistics,json,pathlib
D=list(csv.DictReader(pathlib.Path('outcomes.csv').open()))
M=sorted({r['model'] for r in D});B=sorted({r['benchmark'] for r in D})
C=['baseline','drop_stopwords','fmt_newlines','fmt_quotes','fmt_spaces','sequence_spaces','typos_k3']
S=C[1:]; R=['repeat_1','repeat_2','repeat_3']
V={(r['benchmark'],r['item_id'],r['condition'],r['model']):(int(r['correct']),int(r['applied'])) for r in D}
I={b:sorted({r['item_id'] for r in D if r['benchmark']==b}) for b in B}
# Uniformly restrict to items where all six transformations were applied for all six models.
items={b:[i for i in I[b] if all(V[b,i,c,m][1] for c in S for m in M)] for b in B}
assert all(items.values())
# one response per model, two calls total; enumerate distinct model pairs and conditions
P=list(itertools.combinations(M,2))
policy=[(a,z,c,d) for a,z in P for c in C for d in C]
loss={}
for b in B:
 for a,z,c,d in policy:
  loss[b,a,z,c,d]=statistics.mean(not(V[b,i,c,a][0] or V[b,i,d,z][0]) for i in items[b])
def avg(x):return statistics.mean(x)
def score(p,bs):return avg(loss[(b,*p)] for b in bs)
def best(ps,bs):return min(ps,key=lambda p:(score(p,bs),p))
folds=[]
for b in B:
 train=[x for x in B if x!=b]
 choices={
  'best_pair_clean':best([p for p in policy if p[2:]==('baseline','baseline')],train),
  'best_shared_condition':best([p for p in policy if p[2]==p[3]],train),
  'best_joint_model_input':best(policy,train),
  'best_different_conditions':best([p for p in policy if p[2]!=p[3]],train),
 }
 for name,p in choices.items():folds.append({'benchmark':b,'method':name,'model_condition_policy':p,'joint_failure':loss[(b,*p)]})
out={}
for method in sorted({r['method'] for r in folds}):
 rr=[r for r in folds if r['method']==method]
 out[method]={'macro_joint_failure':avg(r['joint_failure'] for r in rr),'selection_counts':{str(k):v for k,v in collections.Counter(tuple(r['model_condition_policy']) for r in rr).items()}}
res={'matched_items':{b:len(items[b]) for b in B},'methods':out,'folds':folds}
pathlib.Path('results04.json').write_text(json.dumps(res,indent=2))
print(json.dumps({k:v for k,v in res.items() if k!='folds'},indent=2))
