import urllib.request, io, hashlib
import pyarrow.parquet as pq
import pandas as pd
base = 'https://huggingface.co/datasets/evaleval/card_backend/resolve/710a847f2b20c0d534594faf617160454a648d8c/paper/camera-ready-2026-10-26/'
def read(file, sha, cols, filters=None):
    data = urllib.request.urlopen(base+file, timeout=45).read()
    assert hashlib.sha256(data).hexdigest() == sha
    return pq.read_table(io.BytesIO(data), columns=cols, filters=filters).to_pandas()
b=read('benchmarks.parquet','4e67198c0e3a6779bf3c09b84ba1827bcffc793ad84214d369e8ffd6dc24fe7f',['family_id','benchmark_id'])
ids=b.loc[b.family_id.eq('math-500'),'benchmark_id'].dropna().unique().tolist()
assert len(ids)==1
f=read('fact_results.parquet','be6dcc3a017a9ba45e101410d3d99504a6482d530a2ef13950163ca3f8ef284d',['fact_id','evaluation_id','evaluation_result_id','model_key','model_aggregation_key','benchmark_key','metric_key_effective','metric_key','benchmark_id','org_id','org_raw','org_display','source_record_path','observation_role','aggregate_level','is_headline','distinct_reporting_orgs','is_multi_source','comparability_group_id'],[('benchmark_id','in',ids)])
assert len(f)==684 and f.fact_id.is_unique

# Implement published DuckDB expression for ASCII whitespace. Arrow lower
# independently mirrors Unicode lower, and trim(' ') follows SQL trim.
import pyarrow as pa, pyarrow.compute as pc
s=f.dropna(subset=['model_aggregation_key','benchmark_key','metric_key']).copy()
x=pc.utf8_lower(pa.array(s.org_raw))
x=pc.replace_substring_regex(x,pattern=r'\s+',replacement=' ')
x=pc.utf8_trim(x,characters=' ')
s['normalized']=x.to_pandas().to_numpy()
s['normalized']=s['normalized'].replace('',None)
g=s.groupby(['model_aggregation_key','benchmark_key'],dropna=False).agg(n=('fact_id','size'),computed=('normalized','nunique'),native_min=('distinct_reporting_orgs','min'),native_max=('distinct_reporting_orgs','max'),flag_min=('is_multi_source','min'),flag_max=('is_multi_source','max'))
c_mis=(g.computed!=g.native_min)|(g.computed!=g.native_max)
f_mis=((g.computed>1)!=g.flag_min)|((g.computed>1)!=g.flag_max)
native = dict(groups=len(g),rows=int(g.n.sum()),computed_multi=int((g.computed>1).sum()),native_multi=int(g.flag_max.sum()),inconsistent=int(((g.native_min!=g.native_max)|(g.flag_min!=g.flag_max)).sum()),count_mismatch=int(c_mis.sum()),flag_mismatch=int(f_mis.sum()),rows_count_mismatch=int(g.loc[c_mis,'n'].sum()),scope_exclusions=len(f)-len(s))

# Compare distinct report identifiers and populated canonical org identifiers
# in metric-level groups; these are different units from native coverage.
f['org_id']=f['org_id'].replace('',None)
fine = f.groupby(['model_key','benchmark_key','metric_key_effective'],dropna=False).agg(
    n=('fact_id','size'), path=('source_record_path','nunique'),
    run=('evaluation_id','nunique'), org=('org_id','nunique'),
    known=('org_id','count')
)
multi=fine.n>1
fine_result=dict(
    groups=len(fine), rows=len(f), multi_records=int(multi.sum()),
    multi_source_paths=int((fine.path>1).sum()), multi_evaluation_ids=int((fine.run>1).sum()),
    multi_known_canonical_org_ids=int((fine.org>1).sum()),
    missing_canonical_id_rows=int(f.org_id.isna().sum()),
    missing_id_with_raw_label=int((f.org_id.isna()&f.org_raw.notna()).sum())
)
expected_native=dict(groups=323,rows=684,computed_multi=62,native_multi=62,inconsistent=0,count_mismatch=0,flag_mismatch=0,rows_count_mismatch=0,scope_exclusions=0)
expected_fine=dict(groups=419,rows=684,multi_records=201,multi_source_paths=201,multi_evaluation_ids=201,multi_known_canonical_org_ids=16,missing_canonical_id_rows=175,missing_id_with_raw_label=175)
assert native==expected_native
assert fine_result==expected_fine
import json
print(json.dumps(dict(native=native,fine_grain=fine_result),sort_keys=True,indent=2))
