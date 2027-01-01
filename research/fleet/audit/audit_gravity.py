"""Independent audit of the pre-existing educational gravity benchmark.
No model-to-field, potability, or treatment-design claims.
"""
from pathlib import Path
import hashlib
import json
import math
import os
import subprocess
import sys
import importlib.util
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
if 'AGUACLARA_BENCH_ROOT' not in os.environ:
    raise SystemExit('Set AGUACLARA_BENCH_ROOT to the verified upstream archive and extraction directory.')
ROOT=Path(os.environ['AGUACLARA_BENCH_ROOT']).resolve()
BENCH=Path(os.environ.get('AGUACLARA_GRAVITY_BENCH_DIR',str(ROOT/'candidate/research/benchmark'))).resolve()
PIN='9bfaaa4e33550382e060ff0e467d9794faea76c8'
EXPECTED_PHYS='68f63f3f87f5cf3b48348af32f62decfaee12247742c3ed52c1e41151802cedf'
EXPECTED_ZIP='5e1118f4ab8ada4645368f201f803a45ba3f9f2a985555be450f00bd25db9ee3'
EXPECTED_SCRIPT='36653177af57e6e430ae9f3565a27f60dbe9401892c9c1905e93794536c9cada'

def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return sha(p.read_bytes())
def close(x,y,rel=2e-9,abs_=1e-20):return math.isclose(x,y,rel_tol=rel,abs_tol=abs_)
def test(name,passed,detail=None):
    tests.append(dict(name=name,passed=bool(passed),detail=detail))
env={**os.environ,'MPLCONFIGDIR':str(HERE/'.mpl-cache'),'XDG_CACHE_HOME':str(HERE/'.cache'),'OPENBLAS_NUM_THREADS':'1','PYTHONDONTWRITEBYTECODE':'1'}
tests=[]
old=json.loads((BENCH/'receipt.json').read_text())
test('actual downloaded archive matches pinned requirements',digest(ROOT/'upstream.zip')==EXPECTED_ZIP)
with ZipFile(ROOT/'upstream.zip') as z:
    member=[n for n in z.namelist() if n.endswith('/aguaclara/core/physchem.py')];test('single upstream physchem.py in archive',len(member)==1)
    test('actual archive contains expected upstream physchem bytes',sha(z.read(member[0]))==EXPECTED_PHYS)
test('working upstream physchem content matches archive',digest(ROOT/f'aguaclara-{PIN}/aguaclara/core/physchem.py')==EXPECTED_PHYS)
test('benchmark source matches prior receipt',digest(BENCH/'gravity_flow.py')==old['benchmark_sha256']==EXPECTED_SCRIPT)
p=subprocess.run([sys.executable,str(BENCH/'gravity_flow.py')],env=env,capture_output=True,text=True)
test('original benchmark rerun exits successfully',p.returncode==0,p.stderr[-1000:])
assert p.returncode==0,p.stdout+p.stderr
fresh=json.loads(p.stdout)
test('original benchmark rechecks 23/23',fresh['passed']==fresh['total']==23)
test('fresh imported upstream hash matches pinned file',fresh['upstream_physchem_sha256']==EXPECTED_PHYS)
test('source hashes and scope match prior receipt',all(old[k]==fresh[k] for k in ('upstream_expected_revision','upstream_physchem_sha256','benchmark_sha256','scope','limits')))
test('no overclaim from receipt',all(fresh[k] is False for k in ('empirical_validation','full_3d_cfd','particle_settling_tested')) and fresh['potability']=='unverified' and fresh['authority_granted']=='none')
test('all original cases and check labels preserved',[v['case'] for v in old['records']]==[v['case'] for v in fresh['records']] and all(set(a['checks'])==set(b['checks']) for a,b in zip(old['records'],fresh['records'])))
# Derive for circular, fully developed flow: integrate analytic parabolic profile.
# Compute conserved discrete face flux from cumulative sources; recover velocity backwards
# from wall via half-cell gradient, without constructing the root's linear system.
for orig, rec in zip(old['records'],fresh['records']):
    c=rec['case'];key=c['id'];R=c['diameter_m']/2;nu=c['nu_m2_s'];a=rec['gravity_m_s2']*c['head_m']/c['length_m']
    ref=math.pi*a*R**4/(8*nu)
    Re=2*ref/(math.pi*R*nu)
    test(key+' Hagen from integrated analytic solution',close(rec['aguaclara_m3_s'],ref))
    test(key+' Reynolds independently recomputed',close(rec['reynolds'],Re) and Re<1000)
    for prior, row in zip(orig['meshes'],rec['meshes']):
        n=row['cells'];dr=R/n
        # flux across outer face = a * integrated annulus source from axis
        center_w=[0.0]*n
        for i in range(n-1,-1,-1):
            f=(i+1)*dr
            slope=(a*f)/(2*nu)
            center_w[i]=slope*(dr/2 if i==n-1 else dr)+(0 if i==n-1 else center_w[i+1])
        q=math.pi*sum((((i+1)*dr)**2-(i*dr)**2)*center_w[i] for i in range(n))
        # Error comes exactly from known truncation plus midpoint integration: 1/N².
        predicted=1/n**2
        analytical_max = a*(R**2-(dr/2)**2)/(4*nu)
        profile_error=(a*dr**2/(16*nu))/analytical_max
        test(f'{key}:{n} independent flux-balance flow',close(row['flow_m3_s'],q))
        test(f'{key}:{n} independently predicted relative truncation error',close(row['flow_relative_error'],predicted,rel=2e-7))
        test(f'{key}:{n} independently predicted profile error',close(row['profile_max_relative_error'],profile_error,rel=2e-7))
        test(f'{key}:{n} fresh saved flow/check agreement',close(row['flow_m3_s'],prior['flow_m3_s']) and row['relative_equation_residual']<1e-8 and row['positive_velocity'])
# Additional dimensional and boundary checks on the existing actual API + fixture function.
os.environ.update(env)
from aguaclara.core import physchem
from aguaclara.core.units import u
import inspect
test('current process imported actual pinned source',digest(Path(inspect.getfile(physchem)))==EXPECTED_PHYS)
q1=physchem.flow_hagen(1*u.cm,0.6*u.cm,500*u.cm,1*u.centistokes).to(u.m**3/u.s).magnitude
q2=physchem.flow_hagen(.01*u.m,.006*u.m,5*u.m,1e-6*u.m**2/u.s).to(u.m**3/u.s).magnitude
test('Pint alternate units cm and cSt invariant',close(q1,q2))
test('upstream zero head correctly yields zero flow',physchem.flow_hagen(.01*u.m,0*u.m,5*u.m,1e-6*u.m**2/u.s).to(u.m**3/u.s).magnitude==0)
spec=importlib.util.spec_from_file_location('gravity_original',BENCH/'gravity_flow.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
for k,v in [('diameter_m',0.),('head_m',-0.1),('head_m',0.),('length_m',float('nan')),('nu_m2_s',float('inf')),('diameter_m',0.1)]:
    c=dict(mod.CASES[0],**{k:v})
    try:
        mod.execute(c);rejected=False
    except ValueError:rejected=True
    test('fixture rejects '+k+'='+str(v),rejected)
# This is a documented limitation of fixed synthetic fixtures, not a failure of verified case scope.
# Deliberately nonsensical magnitudes can fail through FloatingPoint/zero division rather than clean validation.
# Keep separate from the proof result, do not recommend arbitrary external input.
edge=[]
for d in (1e-100,1e100):
    try:
        r=mod.execute(dict(mod.CASES[0],diameter_m=d));edge.append(dict(diameter_m=d,accepted=True,record_passed=all(r['checks'].values())))
    except Exception as e:edge.append(dict(diameter_m=d,accepted=False,exception=type(e).__name__))
report=dict(schema='osw.clean-water.audit-gravity/0.1',scope='fixed synthetic laminar reduced-equation computational verification only',passed=sum(x['passed'] for x in tests),total=len(tests),checks=tests,fresh_original_count=fresh['passed'],edge_probes=edge,authority_granted='none',empirical_validation=False,potability='unverified',findings=['The second-order flow error is exactly 1/N² for these annular discretizations; all three cases are dimensionally similar, not independent physical experiments.','Input rejection is scoped to predeclared academic fixtures; absurd finite magnitudes may fail by runtime exceptions, not a complete arbitrary-input validation interface.','The continuum equation imposes fully developed steady axisymmetric laminar flow, no entrance, bends, finite intake, settling, turbulent, or disinfection model.','Archive and actual imported physchem hash are verified. Other imported dependencies and compiler/platform are not covered by a complete transitive lock.','No instrument, field measurements, pathogen or potable-water certification.'])
(HERE/'gravity_receipt.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
print(report['passed'],report['total'],edge)
if not all(x['passed'] for x in tests):raise SystemExit(1)
