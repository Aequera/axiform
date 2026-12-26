#!/usr/bin/env python3
"""Decompose same-transform excess co-regression into severity and item-specific residual."""
import csv,itertools,statistics,collections,json,pathlib
D=list(csv.DictReader(pathlib.Path('outcomes.csv').open()))
MS=sorted({r['model'] for r in D}); BS=sorted({r['benchmark'] for r in D})
ST=['drop_stopwords','fmt_newlines','fmt_quotes','fmt_spaces','sequence_spaces','typos_k3']
RP=['repeat_1','repeat_2','repeat_3']
V={(r['benchmark'],r['item_id'],r['condition'],r['model']):(int(r['correct']),int(r['applied'])) for r in D}
I={b:sorted({r['item_id'] for r in D if r['benchmark']==b}) for b in BS}
avg=statistics.mean
def gap(x,y):
 k=len(x);return avg(a*b for a,b in zip(x,y))-avg(x[j]*y[l] for j in range(k) for l in range(k) if j!=l)
def run(cs,applied):
 out=[]
 for b in BS:
  for a,z in itertools.combinations(MS,2):
   xx=[];yy=[]
   for i in I[b]:
    if not all(V[b,i,'baseline',m][0] for m in (a,z)):continue
    if applied and not all(V[b,i,c,m][1] for c in cs for m in (a,z)):continue
    xx.append([1-V[b,i,c,a][0] for c in cs]); yy.append([1-V[b,i,c,z][0] for c in cs])
   if not xx:continue
   margx=list(map(avg,zip(*xx))); margy=list(map(avg,zip(*yy)))
   total=avg(gap(x,y) for x,y in zip(xx,yy))
   severity=gap(margx,margy)
   # exact two-way decomposition of bilinear contrast; global condition severity
   # vs within-item condition-specific covariance. No causal attribution.
   residual=avg(gap([v-m for v,m in zip(x,margx)],[v-m for v,m in zip(y,margy)]) for x,y in zip(xx,yy))
   assert abs(total-severity-residual)<1e-10
   out.append(dict(benchmark=b,pair=[a,z],n=len(xx),total=total,severity=severity,residual=residual))
 def macro(s):return {k:avg(r[k] for r in s) for k in ('total','severity','residual')}
 return {'macro':macro(out),'by_benchmark':{b:macro([r for r in out if r['benchmark']==b]) for b in BS},'groups':out}
r={'stress':run(ST,True),'repeat':run(RP,False)}
pathlib.Path('results03.json').write_text(json.dumps(r,indent=2))
print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk!='groups'} for k,v in r.items()},indent=2))
