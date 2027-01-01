"""Synthetic fixed-bed Ergun verification; never an actual filter design."""
import hashlib, inspect, json, math, platform, sys
from pathlib import Path
from importlib import metadata
from aguaclara.core import physchem as pc
from aguaclara.core.units import u
from aguaclara.design import filter as filtering
from aguaclara.design import plant

PIN='9bfaaa4e33550382e060ff0e467d9794faea76c8'
EXPECTED={'physchem':'68f63f3f87f5cf3b48348af32f62decfaee12247742c3ed52c1e41151802cedf','filter':'37fc5914b90a24763214c97f63b66d3b2bbc1f3d9e79a2773c8abc3d58158801','plant':'4d229291cc4152883054314a64611eb767db0cee60b0ad06cf0f7727eacd1ce5'}
mods={'physchem':pc,'filter':filtering,'plant':plant}
actual={k:hashlib.sha256(Path(inspect.getfile(m)).read_bytes()).hexdigest() for k,m in mods.items()}
if actual!=EXPECTED: raise SystemExit(f'Pinned source hashes differ: {actual}')
tests=[]; observations=[]; rows=[]
def check(name, condition, **details):
    tests.append(dict(name=name,passed=bool(condition),**details))
def relative(a,b): return abs(a-b)/abs(b) if b else abs(a-b)
def close(name,a,b,tol=1e-11):
    err=relative(a,b); check(name,math.isfinite(a) and err<=tol,relative_error=err,tolerance=tol)
def reject(name,fn,typ):
    try: fn()
    except typ as e: check(name,True,exception=type(e).__name__)
    except Exception as e: check(name,False,unexpected_exception=type(e).__name__)
    else: check(name,False,unexpected_acceptance=True)

def validate(v,d,e,l,t):
    if not all(map(math.isfinite,(v,d,e,l,t))) or not (v>0 and d>0 and 0<e<1 and l>0 and 273<t<323):
        raise ValueError('Outside synthetic positive fixed-bed fixture scope')

def calc(re_target,e,t):
    # Arbitrary SI scale to exercise dimensioned upstream API, not a proposed geometry.
    d=0.0123; span=0.271
    temp=t*u.K
    nu=pc.viscosity_kinematic_water(temp).to(u.m**2/u.s).magnitude
    grav=(1*u.gravity).to(u.m/u.s**2).magnitude
    v=re_target*nu*(1-e)/d
    validate(v,d,e,span,t)
    args=(v*u.m/u.s,d*u.m,temp,e)
    reyn=pc.re_ergun(*args).to(u.dimensionless).magnitude
    fric=pc.fric_ergun(*args).to(u.dimensionless).magnitude
    h=pc.headloss_ergun(*args,span*u.m).to(u.m).magnitude
    gcs=pc.g_cs_ergun(*args).to(u.Hz).magnitude
    # Independent Darcy–Forchheimer form: gravity head gradient times g equals
    # a viscous term plus quadratic inertial term in superficial velocity.
    permeability=e**3*d*d/(150*(1-e)**2)
    beta=1.75*(1-e)/(e**3*d)
    visc=nu*v/permeability; inertia=beta*v*v
    ref=(visc+inertia)*span/grav
    # Specific dissipation in fluid volume = g*h*(v/e)/span, and G²=dissipation/nu.
    gcs_ref=math.sqrt(grav*h*v/(span*e*nu))
    tag=f'Re={re_target:g},porosity={e:g},T={t:g}'
    close('Re identity '+tag,reyn,re_target)
    close('dimensionless friction '+tag,fric,2*(visc+inertia)/(v*v)*(d*e**3/(1-e)))
    close('Darcy–Forchheimer balance '+tag,h,ref)
    close('energy dissipation gradient '+tag,gcs,gcs_ref)
    rows.append(dict(Re=re_target,porosity=e,temperature_K=t,relative_head_error=relative(h,ref),inertial_fraction=inertia/(visc+inertia)))
    return h,visc,inertia,ref,nu,v,d,span,grav

for re in (.01,1.,100.):
    for e,t in ((.37,288.),(.62,306.)):
        calc(re,e,t)
# Mathematical limits only: the high-Re polynomial endpoint is NOT a validated regime.
for case,re in (('viscous',1e-4),('inertial',1e5)):
    h,visc,inertia,ref,nu,v,d,span,g=calc(re,.47,298.)
    asymptote=(visc if case=='viscous' else inertia)*span/g
    check(case+' formal asymptote',relative(h,asymptote)<(.00001 if case=='viscous' else .001),relative_error=relative(h,asymptote))
# Dimensional scaling without prescribing a plant operating point.
h,_,_,_,nu,v,d,span,_=calc(2.,.47,298.)
base=(v*u.m/u.s,d*u.m,298*u.K,.47)
close('uniform-bed series additivity',pc.headloss_ergun(*base,2*span*u.m).to(u.m).magnitude,2*h)
# Expected upstream rejection behavior.
for name,args in [('zero velocity',(0*u.m/u.s,d*u.m,298*u.K,.47)),('negative velocity',(-v*u.m/u.s,d*u.m,298*u.K,.47)),('zero particle scale',(v*u.m/u.s,0*u.m,298*u.K,.47)),('porosity unity',(v*u.m/u.s,d*u.m,298*u.K,1.)),('porosity > unity',(v*u.m/u.s,d*u.m,298*u.K,1.1)),('porosity negative',(v*u.m/u.s,d*u.m,298*u.K,-.1))]:
    reject('upstream '+name,lambda args=args:pc.re_ergun(*args),ValueError)
reject('deprecated Kozeny path',lambda:pc.headloss_kozeny(span*u.m),pc.DeprecatedFunctionError)
for name,args in [('zero porosity',(v,d,0,span,298)),('negative span',(v,d,.47,-span,298)),('NaN velocity',(math.nan,d,.47,span,298)),('infinite scale',(v,math.inf,.47,span,298)),('temperature outside scope',(v,d,.47,span,200))]:
    reject('local guard '+name,lambda args=args:validate(*args),ValueError)
# Observations are NOT counted as passes. No upstream code modified.
def observe(name, fn, expected_negative):
    try:
        val=fn(); observations.append(dict(name=name,result='returned',type=type(val).__name__,value_sign=('negative' if hasattr(val,'magnitude') and val.magnitude<0 else 'nonnegative_or_na'),implication=expected_negative))
    except Exception as e:
        observations.append(dict(name=name,result='raised',exception=type(e).__name__,implication=expected_negative))
observe('zero porosity re_ergun',lambda:pc.re_ergun(v*u.m/u.s,d*u.m,298*u.K,0),'Unphysical endpoint accepted by Reynolds helper.')
observe('zero porosity headloss_ergun',lambda:pc.headloss_ergun(v*u.m/u.s,d*u.m,298*u.K,0,span*u.m),'Downstream division by zero rather than explicit input guard.')
observe('negative length headloss_ergun',lambda:pc.headloss_ergun(*base,-span*u.m),'Unphysical negative head returned.')
observe('Filter.n_tanks default',lambda:filtering.Filter().n_tanks,'Dimensioned q incompatible with math.ceil(q/40); property inaccessible.')
observe('Filter.flow_rate_per_tank default',lambda:filtering.Filter().flow_rate_per_tank,'Fails via n_tanks; additionally calls @property as method in source.')
receipt=dict(schema='osw.clean-water.filtration-study/0.1',scope='Synthetic algebraic fixed-bed hydraulic consistency only; no media recommendation, full CFD, filter design or contaminant evidence',upstream_revision=PIN,upstream_url='https://github.com/AguaClara-Reach/aguaclara/tree/'+PIN,upstream_source_sha256=actual,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),versions={'python':platform.python_version(),**{p:metadata.version(p) for p in ('aguaclara','numpy','scipy','pint')}},passed=sum(t['passed'] for t in tests),total=len(tests),checks=tests,cases=rows,observed_gaps=observations,empirical_validation=False,removal_validated=False,backwash_validated=False,full_3d_cfd=False,potability='unverified',authority_granted='none')
Path(sys.argv[1] if len(sys.argv)>1 else 'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(f"{receipt['passed']}/{receipt['total']} checks; {len(observations)} observed limitations (not passed checks)")
if receipt['passed']!=receipt['total']: raise SystemExit(1)
