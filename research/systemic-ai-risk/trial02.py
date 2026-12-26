#!/usr/bin/env python3
"""Exploratory same-vs-different perturbation effect on joint regressions."""
import csv,itertools,collections,statistics,json,pathlib,random
d=list(csv.DictReader(pathlib.Path('outcomes.csv').open()))
models=sorted({r['model'] for r in d}); bs=sorted({r['benchmark'] for r in d})
stress=['drop_stopwords','fmt_newlines','fmt_quotes','fmt_spaces','sequence_spaces','typos_k3']
repeat=['repeat_1','repeat_2','repeat_3']
vals={(r['benchmark'],r['item_id'],r['condition'],r['model']):(int(r['correct']),int(r['applied'])) for r in d}
items={b:sorted({r['item_id'] for r in d if r['benchmark']==b}) for b in bs}
def analyze(cs,require_applied):
 groups=[]
 for b in bs:
  for m,n in itertools.combinations(models,2):
   out=[]
   for i in items[b]:
    if not(vals[b,i,'baseline',m][0] and vals[b,i,'baseline',n][0]):continue
    if require_applied and not all(vals[b,i,c,a][1] for c in cs for a in (m,n)):continue
    x=[1-vals[b,i,c,m][0] for c in cs]; y=[1-vals[b,i,c,n][0] for c in cs]
    same=statistics.mean(a*b for a,b in zip(x,y))
    different=statistics.mean(x[j]*y[k] for j in range(len(cs)) for k in range(len(cs)) if j!=k)
    out.append((same,different))
   if out:
    same,diff=map(statistics.mean,zip(*out))
    groups.append(dict(benchmark=b,pair=[m,n],n=len(out),same=same,different=diff,delta=same-diff))
 def macro(gs):return {k:statistics.mean(r[k] for r in gs) for k in ('same','different','delta')}
 byb={b:macro([g for g in groups if g['benchmark']==b]) for b in bs}
 return {'macro':macro(groups),'by_benchmark':byb,'cells':len(groups),'groups':groups}
r={'stress':analyze(stress,True),'repeat':analyze(repeat,False)}
pathlib.Path('results02.json').write_text(json.dumps(r,indent=2))
print(json.dumps({k:{key:v for key,v in x.items() if key!='groups'} for k,x in r.items()},indent=2))
