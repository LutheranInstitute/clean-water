"""Run each completed lane with the same prepared interpreter, in disposable audit dirs.
This is a same-environment independent rerun, not clean-install reproducibility or physical validation.
"""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('AGUACLARA_LANES_ROOT',str(HERE.parent))).resolve()
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def same_safe(d):
    return d['authority_granted']=='none' and d['potability']=='unverified' and d.get('empirical_validation',False) is False
# Do not overwrite siblings' receipts. All external references in test modules are local
# to their prepared runtime; no real water tests or dosing actions are requested.
configs=[
 ('hydraulics','verify_hydraulics.py','stdout',101),
 ('flocculation','check_floc.py','flag',54),
 ('sedimentation','settle_benchmark.py','stdout',125),
 ('filtration','verify.py','positional',51),
 ('field','test_field_gate.py','field',29),
]
results=[]
with tempfile.TemporaryDirectory(prefix='lane_reruns_',dir=HERE) as td:
    tmp=Path(td)
    env={**os.environ,'MPLCONFIGDIR':str(tmp/'mpl'),'XDG_CACHE_HOME':str(tmp/'cache'),'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
    for lane,script,mode,count in configs:
        src=ROOT/lane;copy=tmp/lane
        copy.mkdir()
        for f in src.iterdir():
            if f.is_file() and f.suffix in ('.py','.json','.md','.txt'):
                shutil.copyfile(f,copy/f.name)
        original=json.loads((src/'receipt.json').read_text())
        out=copy/'rerun.json'
        cmd=[sys.executable,str(copy/script)]
        if mode=='flag':cmd+=['--output',str(out)]
        elif mode=='positional':cmd += [str(out)]
        elif mode=='field':cmd+=['--receipt'];out=copy/'receipt.json'
        proc=subprocess.run(cmd,cwd=copy,env=env,capture_output=True,text=True,timeout=300)
        if mode=='stdout':
            fresh=json.loads(proc.stdout)
        else:
            fresh=json.loads(out.read_text())
        saved_sha=original.get('script_sha256',original.get('test_sha256',original.get('files_sha256',{}).get(script)))
        checks={
            'process_exit_zero':proc.returncode==0,
            'declared_pass_count_reproduced':fresh['passed']==fresh['total']==original['passed']==original['total']==count,
            'receipt_exact_semantic_match':fresh==original,
            'script_hash_matches_receipt':digest(src/script)==saved_sha,
            'scope_stays_no_empirical_no_authority_no_potability':same_safe(fresh),
        }
        if lane=='field':
            checks['immutable_field_scope']=(fresh['physical_samples_tested']==0 and fresh['upstream_dosing_functions_executed'] is False and fresh['baseline_inspection']['status']=='HOLD' and fresh['baseline_inspection']['operation_authorized'] is False and fresh['baseline_inspection']['external_evidence_authenticated'] is False)
            checks['field_output_hashes_match_current_files']=all(digest(src/f)==h for f,h in fresh['files_sha256'].items())
        results.append(dict(lane=lane,rerun_assertions=fresh['passed'],rerun_assertion_total=fresh['total'],input_script_sha256=digest(src/script),original_receipt_sha256=digest(src/'receipt.json'),checks=checks))
        print(lane, fresh['passed'],fresh['total'],all(checks.values()),flush=True)
report={'schema':'osw.clean-water.audit-lanes/0.1','scope':'Same prepared interpreter reruns of five study lanes; exact receipt comparison, including local synthetic inputs and some expected rejection checks. Not independent implementations or 360 new validations.','lanes':results,'passed':sum(sum(r['checks'].values()) for r in results),'total':sum(len(r['checks']) for r in results),'rerun_assertions':sum(r['rerun_assertions'] for r in results),'authority_granted':'none','empirical_validation':False,'potability':'unverified'}
(HERE/'lanes_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
if report['passed']!=report['total']:raise SystemExit(1)
