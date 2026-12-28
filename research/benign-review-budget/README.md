# Research log 033 — AutoMonitor-Bench aggregate benign review-budget audit

Source: https://github.com/shuyhere/automonitor-bench/blob/main/evaluation_metrics_summary.csv retrieved via authorized GitHub read-only connector 2026-12-28, returned blob SHA c380398e8561384d1163e19ca9b954781d93834b. Source CSV 267 rows plus header; repo shows Apache-2.0 LICENSE https://github.com/shuyhere/automonitor-bench/blob/main/LICENSE (blob SHA 261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64). Source article https://aclanthology.org/2026.findings-acl.116/; docs https://github.com/shuyhere/automonitor-bench/blob/main/docs/EVALUATION.md (null predictions should be counted separately, not silently treated as correct negatives). Data doc asks not to include unlicensed raw source corpora; none were accessed or redistributed. Anonymized derived aggregate counts only retained; no model names, task names, harm-side metrics, or examples.

Predeclared before retrieval: check parent/leaf count partitions and benign FP+TN denominator consistency, then compare pooled observed benign false-alarm rate (FAR) ≤5% against worst observed leaf group FAR ≤5%, counting full-coverage models. Five percent is an illustrative planning number, not a safety threshold or claim of acceptable risk. The source has separate prompt conditions over potentially repeated cases, so analyze each separately; do not treat the cross-prompt pool as independent evidence. The matched unit here is model/group aggregate, not matched individual predictions. No monitor score calibration or policy safety is measured.

23 anonymized model rows spanning 12 group types, 267 model×group records, no duplicate keys. All report FP+TN=TotalNeg. 43/43 observed comparable prompt parents equal their three leaves, 65/65 task parents equal their two leaves, 21/21 overall parents equal all six leaves. All six leaves have different denominators across models. Strict cohort is 21 models present in every leaf. Within each prompt:
- P1: 0/21 pooled pass; 0/21 worst-group pass; 0 pooled-only pass. Sum of negative denominators per complete model ranges 797–1518.
- P2: 1/21 pooled pass; 0/21 worst-group pass; 1 pooled-only pass. Denominator range 1012–1518.

Across all models with each prompt's three leaves (relaxed cohort), there are 22 P1 and 21 P2; pooled/worst pass counts unchanged. The paper states 1,505 benign pairs, while some aggregate per-prompt denominator totals are 1,518. We do not reconcile paper and CSV versions, and the CSV does not contain attempted/missing/refusal counts. Thus variation in denominators may indicate a different evaluated subset, failed evaluation, or data/version differences; cannot attribute causality or reconstruct missing labels. It is not appropriate to use paper’s denominator as an attempted count for these CSV rows. "Complete coverage" means presence of cells, not completion of every benchmark case. No per-model/result details beyond anonymous benign counts.

The deterministic maximum group rate is a standard sharp upper bound under arbitrary mixtures of *fixed observed group error rates*. It is not a statistical upper confidence bound or robust to conditional within-group drift, missingness, new groups, or adversarial changes. No novel method, held-out evaluation, or superiority demonstrated. No harmful operational data or case-level output accessed. No actionable per-model failure details are published. Strict aggregate analysis passed independent exact-integer Python replay; a separate reproduction confirmed all 267 anonymized rows match the pinned source CSV exactly under the stated first-appearance mapping. Snapshot SHA-256 `fdb1de029d175b90459f302ba3f3118ed69379addf22e341b4603ec846732150`; replay SHA-256 `6d3ba0acd8d3a0b924db9e0ffa9f8ad55276305c860ad0c057dd8b41621538bd`.

Reproduce: sibling normalized snapshot json, saved as snapshot.json; save code below as replay.py and run python replay.py snapshot.json; no network.

```python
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

```