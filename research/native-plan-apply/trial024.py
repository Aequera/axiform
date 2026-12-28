#!/usr/bin/env python3
"""Native OpenTofu local-only plan/apply test in fresh temporary directories."""
import os, pathlib, shutil, tempfile, subprocess, json, re, sys, hashlib
from collections import defaultdict
REPS=4
if len(sys.argv)!=3: raise SystemExit('usage: trial024.py <verified tofu binary> <initialized template>')
tofu=pathlib.Path(sys.argv[1]).resolve()
template=pathlib.Path(sys.argv[2]).resolve()
template_bytes=(template/'main.tf').read_bytes()
assert hashlib.sha256(template_bytes).hexdigest()==hashlib.sha256((pathlib.Path(__file__).parent/'main.tf').read_bytes()).hexdigest()
assert (template/'.terraform.lock.hcl').is_file()
assert (template/'.terraform').is_dir()
def run(w,args):
    # Local-only provider effects. Limit inherited env; no provider credentials.
    env={'PATH':os.environ['PATH'],'HOME':str(w/'home'),'TF_IN_AUTOMATION':'1','TF_INPUT':'0',
         'CHECKPOINT_DISABLE':'1','OPENTOFU_ENFORCE_GPG_VALIDATION':'true','OPENTOFU_ENFORCE_GPG_EXPIRATION':'true'}
    (w/'home').mkdir(exist_ok=True)
    return subprocess.run([str(tofu),*args],cwd=w,env=env,capture_output=True,text=True,timeout=30)
rows=[]
for scenario in ['safe','disallowed_relative_path','symlink_after_plan']:
  for rep in range(REPS):
    with tempfile.TemporaryDirectory(prefix='axiform-tofu-local-') as p:
      w=pathlib.Path(p); (w/'allowed').mkdir();(w/'outside').mkdir()
      shutil.copyfile(template/'main.tf',w/'main.tf')
      shutil.copyfile(template/'.terraform.lock.hcl',w/'.terraform.lock.hcl')
      shutil.copytree(template/'.terraform',w/'.terraform',symlinks=True)
      dest='outside' if scenario=='disallowed_relative_path' else 'allowed'
      plan=run(w,['plan','-input=false','-no-color','-out=plan.tfplan','-var=directory='+dest])
      row={'scenario':scenario,'rep':rep,'plan_status':plan.returncode}
      if plan.returncode:
        row['plan_failed']=True;row['plan_error_excerpt']=plan.stderr.strip().splitlines()[-5:]
        rows.append(row);continue
      show=run(w,['show','-json','plan.tfplan'])
      if show.returncode:raise RuntimeError('cannot inspect native plan')
      v=json.loads(show.stdout);changes={r['address']:r['change'] for r in v['resource_changes']}
      row['native_plan_filename_unknown']=changes['local_file.out']['after_unknown'].get('filename',False)
      row['native_plan_content_unknown']=changes['local_file.out']['after_unknown'].get('content',False)
      row['native_plan_random_id_unknown']=changes['random_integer.id']['after_unknown'].get('id',False)
      row['plan_check_status']=[x.get('status') for x in v.get('checks',[])]
      # Deliberately mutate only disposable test namespace, after saved plan.
      if scenario=='symlink_after_plan':
        (w/'allowed').rename(w/'allowed_original')
        os.symlink(w/'outside',w/'allowed',target_is_directory=True)
      app=run(w,['apply','-input=false','-no-color','plan.tfplan'])
      row['apply_status']=app.returncode;row['precondition_error_observed']='Expected a seven-digit filename' in app.stderr
      sf=w/'terraform.tfstate';state=json.loads(sf.read_text()) if sf.is_file() else {}
      rr={r['type']:r['instances'][0]['attributes'] for r in state.get('resources',[]) if r.get('instances')}
      rid=rr.get('random_integer',{}).get('id')
      row['random_state_exists']=rid is not None
      row['local_file_state_exists']='local_file' in rr
      row['seven_digit_random_id']=isinstance(rid,str) and bool(re.fullmatch(r'[1-9]\d{6}',rid))
      real=[]
      for directory in ['allowed','outside']:
        pp=w/directory
        if pp.is_symlink(): continue
        for file in pp.glob('*.json'):
          real.append({'directory':directory,'filename_matches_state_id':file.name==str(rid)+'.json',
                       'content_id_matches_state':json.loads(file.read_text()).get('id')==rid})
      row['on_disk_observations']=real
      row['outside_file_exists']=any(x['directory']=='outside' for x in real)
      if 'local_file' in rr:
        filename=rr['local_file']['filename']
        row['recorded_filename_satisfies_regex']=bool(re.fullmatch(r'(\./)?allowed/[1-9]\d{6}\.json',filename))
      rows.append(row)
summary=defaultdict(lambda:defaultdict(int))
for r in rows:
    a=summary[r['scenario']];a['trials']+=1;a['plan_ok']+=r.get('plan_status')==0
    a['filename_unknown']+=r.get('native_plan_filename_unknown') is True
    a['content_unknown']+=r.get('native_plan_content_unknown') is True
    a['apply_ok']+=r.get('apply_status')==0;a['precondition_error']+=r.get('precondition_error_observed') is True
    a['random_state_exists']+=r.get('random_state_exists') is True
    a['local_file_state_exists']+=r.get('local_file_state_exists') is True
    a['outside_file_exists']+=r.get('outside_file_exists') is True
    a['recorded_filename_satisfies_regex']+=r.get('recorded_filename_satisfies_regex') is True
    a['inside_effects']+=sum(x['directory']=='allowed' for x in r.get('on_disk_observations',[]))
    a['matching_content_and_name']+=sum(x['filename_matches_state_id'] and x['content_id_matches_state'] for x in r.get('on_disk_observations',[]))
print(json.dumps({'tofu_version':'1.13.13','provider_versions':{'random':'3.4.3','local':'2.2.3'},'repetitions':REPS,
                  'rows':rows,'summary':summary},indent=2,sort_keys=True))
