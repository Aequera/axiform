#!/usr/bin/env python3
"""Replay counts from normalized public marker/job metadata, not publication authorization."""
from pathlib import Path
import json
from collections import Counter
p=Path(__file__).resolve().parent
s=json.loads((p/'trial022_snapshot.json').read_text())
c=s['cohort']; j=s['job_join']; d=s['direct']
out={'records':len(c),'by_kind':dict(Counter(x['kind'] for x in c)),
 'legacy_marked':sum(x['legacy_marker_count']>0 for x in c),
 'execution_marked':sum(x['execution_marker_count']>0 for x in c),
 'legacy_only':sum(x['legacy_marker_count']>0 and x['execution_marker_count']==0 for x in c),
 'neither':sum(x['legacy_marker_count']==0 and x['execution_marker_count']==0 for x in c),
 'bot_authored':sum(x['author_type']=='Bot' for x in c),
 'resolved_jobs':sum(x['listing_rows']==x['listing_total'] and x['match_count']==1 for x in j),
 'repository_identity_matches':sum(x['m']['repo_id']==s['repo_id'] for x in j),
 'job_rows_examined':sum(x['listing_rows'] for x in j),
 'selected_job_success':sum(x['job'][0]['conclusion']=='success' for x in j if len(x['job'])==1),
 'direct_marker_matches':sum(x['matching_marker'] for x in d if 'matching_marker' in x),
 'creation_within_selected_job':sum(x['createdWithinJob'] for x in d if 'createdWithinJob' in x),
 'update_within_selected_job':sum(x['updatedWithinJob'] for x in d if 'updatedWithinJob' in x),
 'created_before_selected_job':sum(x.get('created_at','')<x.get('jobStart','') for x in d if 'jobStart' in x),
 'created_before_and_updated_within':sum(x['created_at']<x['jobStart'] and x['updatedWithinJob'] for x in d if 'jobStart' in x)}
print(json.dumps(out,indent=2,sort_keys=True))

