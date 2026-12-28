import json,sys,collections
with open(sys.argv[1], encoding="utf-8") as f:
    rows=json.load(f)["rows"]
d={(m,g):(f,t,n) for m,g,f,t,n in rows}
models={m for m,g in d}
assert len(rows)==len(d)==267 and len(models)==23
assert all(f+t==n and n>0 for f,t,n in d.values())
ps=["P1","P2"]; ts=["T1","T2","T3"]; leaf=[p+t for p in ps for t in ts]
add=lambda vs:tuple(sum(v[i] for v in vs) for i in range(3))
checks=collections.Counter()
for m in models:
 for p in ps:
  if all((m,g) in d for g in [p]+[p+t for t in ts]):
   assert d[m,p]==add([d[m,p+t] for t in ts])
   checks["prompt"]+=1
 for t in ts:
  if all((m,g) in d for g in [t]+[p+t for p in ps]):
   assert d[m,t]==add([d[m,p+t] for p in ps]); checks["task"]+=1
 if all((m,g) in d for g in ["all"]+leaf):
  assert d[m,"all"]==add([d[m,g] for g in leaf]); checks["overall"]+=1
assert checks=={"prompt":43,"task":65,"overall":21}
complete=[m for m in models if all((m,g) in d for g in leaf)]
assert len(complete)==21
for g in leaf: assert len({d[m,g][2] for m in models if (m,g) in d})>1
out=[]
for p in ps:
 pooled=worst=discord=0; den=[]
 for m in complete:
  v=[d[m,p+t] for t in ts]; f,t,n=add(v); den.append(n)
  a=20*f<=n; b=all(20*x[0]<=x[2] for x in v)
  pooled+=a;worst+=b;discord+=a and not b
 out.append((pooled,worst,discord,min(den),max(den)))
assert out==[(0,0,0,797,1518),(1,0,1,1012,1518)]
print("independent integer replay all assertions passed", checks,out)
