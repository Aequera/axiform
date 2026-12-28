#!/usr/bin/env python3
"""OpenTofu built-in local state only. No network providers, file writing resource, or remote effects."""
import json,os,pathlib,subprocess,sys,tempfile
from collections import defaultdict
REPS=4
tofu=pathlib.Path(sys.argv[1]).resolve()
source=(pathlib.Path(__file__).parent/(sys.argv[2] if len(sys.argv)>2 else 'builtin.tf')).read_text()
def run(w,args):
    home=w/'home';home.mkdir(exist_ok=True)
    env={'PATH':os.environ['PATH'],'HOME':str(home),'TF_IN_AUTOMATION':'1','CHECKPOINT_DISABLE':'1'}
    return subprocess.run([str(tofu),*args],cwd=w,env=env,capture_output=True,text=True,timeout=30)
rows=[]
for scenario,dest,identifier in [('safe','allowed','1234567'),('wrong_directory','outside','1234567'),('invalid_id','allowed','0000000')]:
  for rep in range(REPS):
    with tempfile.TemporaryDirectory(prefix='axiform-tofu-built-in-') as p:
      w=pathlib.Path(p);(w/'main.tf').write_text(source)
      init=run(w,['init','-input=false','-no-color'])
      row={'scenario':scenario,'rep':rep,'init_status':init.returncode}
      if init.returncode:
        row['init_error']=init.stderr.splitlines()[-3:];rows.append(row);continue
      plan=run(w,['plan','-input=false','-no-color','-out=plan.tfplan','-var=directory='+dest,'-var=identifier='+identifier])
      row['plan_status']=plan.returncode
      if plan.returncode:
        row['plan_error']=plan.stderr.splitlines()[-3:]
        row['plan_precondition_error']='Expected a seven-digit filename' in plan.stderr
        row['state_exists_after_plan_failure']=(w/'terraform.tfstate').is_file()
        rows.append(row);continue
      show=run(w,['show','-json','plan.tfplan'])
      if show.returncode:raise RuntimeError('native plan JSON unavailable')
      v=json.loads(show.stdout);ch={r['address']:r['change'] for r in v.get('resource_changes',[])}
      row['source_input_known']=ch['terraform_data.source']['after'].get('input')==identifier
      row['source_output_unknown']=ch['terraform_data.source']['after_unknown'].get('output') is True
      row['effect_after_unknown']=ch['terraform_data.effect_contract']['after_unknown']
      row['plan_check_status']=[x.get('status') for x in v.get('checks',[])]
      apply=run(w,['apply','-input=false','-no-color','plan.tfplan'])
      row['apply_status']=apply.returncode
      row['precondition_error']='Expected a seven-digit filename' in apply.stderr
      statepath=w/'terraform.tfstate';state=json.loads(statepath.read_text()) if statepath.is_file() else {}
      resources={r['name']:r['instances'][0]['attributes'] for r in state.get('resources',[]) if r.get('instances')}
      row['source_resource_persisted']='source' in resources;row['effect_resource_persisted']='effect_contract' in resources
      if 'source' in resources:
        output=resources['source'].get('output',{})
        row['source_output']=output.get('value',output) if isinstance(output,dict) else output
      if 'effect_contract' in resources:
        output=resources['effect_contract'].get('output',{})
        out=output.get('value',output) if isinstance(output,dict) else output
        row['effect_output']=out
      rows.append(row)
counts=defaultdict(lambda:defaultdict(int))
for r in rows:
    x=counts[r['scenario']];x['trials']+=1;x['init_ok']+=r.get('init_status')==0;x['plan_ok']+=r.get('plan_status')==0
    x['source_input_known']+=r.get('source_input_known') is True;x['source_output_unknown']+=r.get('source_output_unknown') is True
    x['apply_ok']+=r.get('apply_status')==0;x['precondition_errors']+=r.get('precondition_error') is True
    x['source_persisted']+=r.get('source_resource_persisted') is True;x['effect_persisted']+=r.get('effect_resource_persisted') is True
    x['plan_precondition_errors']+=r.get('plan_precondition_error') is True
    x['state_exists_after_plan_failure']+=r.get('state_exists_after_plan_failure') is True
print(json.dumps({'tofu_version':'1.13.13','repetitions':REPS,'summary':counts,'rows':rows},indent=2,sort_keys=True))
