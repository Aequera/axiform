#!/usr/bin/env python3
"""Exploratory matched public-data analysis, not a production risk estimate."""
import csv, itertools, collections, hashlib, json, statistics, pathlib
dataset_path=pathlib.Path(__file__).with_name('outcomes.csv')
data=list(csv.DictReader(dataset_path.open()))
models=sorted({r['model'] for r in data})
benches=sorted({r['benchmark'] for r in data})
conditions=sorted({r['condition'] for r in data})
stress=[c for c in conditions if c.startswith('fmt_') or c in ('typos_k3','sequence_spaces','drop_stopwords')]
repeats=[c for c in conditions if c.startswith('repeat_')]
pairs=list(itertools.combinations(models,2))
rows={}
for r in data:
 key=(r['benchmark'],r['item_id'],r['condition'],r['model'])
 assert key not in rows
 rows[key]=(int(r['correct']),int(r['applied']),r['prompt_hash'])
items={b:sorted({r['item_id'] for r in data if r['benchmark']==b}) for b in benches}
assert len(rows)==sum(len(v) for v in items.values())*len(models)*len(conditions)
# Exclude stress item/condition cells where perturbation was not applied to all models.
# Match on item and actual prompt hash across all models. If a model received another
# prompt variant, report separately and exclude that item/condition.
matched={}; excluded=collections.Counter()
for b in benches:
 for c in conditions:
  out=[]
  for i in items[b]:
   cells=[rows[b,i,c,m] for m in models]
   if c in stress and not all(x[1] for x in cells):
    excluded['not_applied']+=1; continue
   if len({x[2] for x in cells})!=1:
    excluded['prompt_hash_mismatch']+=1;continue
   out.append((i,dict(zip(models,[x[0] for x in cells]))))
  assert out
  matched[b,c]=out
def mean(vals):return statistics.mean(vals)
# Pair loss: both recorded answers incorrect; not actual routed answer accuracy.
loss={(p,b,c):mean(not(v[p[0]] or v[p[1]]) for _,v in matched[b,c]) for p in pairs for b in benches for c in conditions}
acc={(m,b):mean(v[m] for _,v in matched[b,'baseline']) for m in models for b in benches}
def score(p,bs,cs):return mean(loss[p,b,c] for b in bs for c in cs)
def select(bs,cs):
 return {
  'top_two_accuracy':tuple(sorted(sorted(models,key=lambda m:(-mean(acc[m,b] for b in bs),m))[:2])),
  'baseline_joint_failure':min(pairs,key=lambda p:(score(p,bs,['baseline']),p)),
  'stress_mean':min(pairs,key=lambda p:(score(p,bs,cs),p)),
  'stress_minimax':min(pairs,key=lambda p:(max(mean(loss[p,b,c] for b in bs) for c in cs),p)),
 }
def evaluate(hold_condition):
 records=[]
 for b in benches:
  train=[x for x in benches if x!=b]
  testsets=[[c] for c in stress] if hold_condition else [stress]
  for held in testsets:
   traincs=[c for c in stress if c not in held] if hold_condition else stress
   if not traincs:raise AssertionError
   choices=select(train,traincs)
   for name,p in choices.items():
    results=[loss[p,b,c] for c in held]
    records.append(dict(benchmark=b,held_conditions=held,method=name,pair=p,mean_joint_failure=mean(results),worst_joint_failure=max(results)))
   # no fitting: mean across every cross-provider pair as an explicit baseline
   cp=[p for p in pairs if p[0].startswith('gemini')!=p[1].startswith('gemini')]
   records.append(dict(benchmark=b,held_conditions=held,method='cross_provider_pair_average',pair=None,mean_joint_failure=mean(score(p,[b],held) for p in cp),worst_joint_failure=mean(max(loss[p,b,c] for c in held) for p in cp)))
 out={}
 for name in sorted({r['method'] for r in records}):
  rr=[r for r in records if r['method']==name]
  out[name]={'mean_joint_failure':mean(r['mean_joint_failure'] for r in rr),'mean_fold_worst':mean(r['worst_joint_failure'] for r in rr),'folds':len(rr),'pairs':{str(k):v for k,v in collections.Counter(tuple(r['pair'] or []) for r in rr).items()}}
 return out,records
# Dataset-level descriptive comparison of co-failure versus independent marginal prediction.
# Baseline-correct subset for each pair and observed condition: both fell from correct to wrong.
reg=[]
for b in benches:
 for c in stress+repeats:
  for p in pairs:
   good=[v for i,v in matched[b,c] if all(rows[b,i,'baseline',m][0] for m in p)]
   if not good:continue
   both=mean(not (v[p[0]] or v[p[1]]) for v in good)
   prod=mean(not v[p[0]] for v in good)*mean(not v[p[1]] for v in good)
   reg.append(dict(benchmark=b,condition=c,pair=p,n=len(good),joint_regression=both,independent_product=prod))
def summary(cs):
 rr=[r for r in reg if r['condition'] in cs]
 return {'mean_joint_regression':mean(r['joint_regression'] for r in rr),'mean_independent_product':mean(r['independent_product'] for r in rr),'cells':len(rr)}
aa,rec=evaluate(False);bb,rec2=evaluate(True)
result={'source':'https://huggingface.co/datasets/stanjsx/did-the-perturbation-do-that','sha256':hashlib.sha256(dataset_path.read_bytes()).hexdigest(),'n_rows':len(data),'models':models,'benchmarks':{b:len(items[b]) for b in benches},'matched_cells':sum(len(v) for v in matched.values()),'excluded_cells':dict(excluded),'stress':stress,'held_benchmark':aa,'held_benchmark_and_condition':bb,'joint_regression':{'stress':summary(stress),'repeat':summary(repeats)},'folds':rec,'double_holdout_folds':rec2}
pathlib.Path('results.json').write_text(json.dumps(result,indent=2))
print(json.dumps({k:v for k,v in result.items() if k not in ('folds','double_holdout_folds')},indent=2))
