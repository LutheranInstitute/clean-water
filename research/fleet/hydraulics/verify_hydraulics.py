"""Analytical/numerical academic hydraulics comparison; no site or treatment design."""
import hashlib, inspect, json, math, pathlib, platform, importlib.metadata as md, sys
import numpy as np
from aguaclara.core import physchem as p
from aguaclara.core import constants as c
from aguaclara.core.units import u

REV='9bfaaa4e33550382e060ff0e467d9794faea76c8'
HASH='68f63f3f87f5cf3b48348af32f62decfaee12247742c3ed52c1e41151802cedf'
actual=hashlib.sha256(pathlib.Path(inspect.getfile(p)).read_bytes()).hexdigest()
if actual != HASH: raise SystemExit('Pinned physchem.py mismatch')
G=float((1*u.gravity).to(u.m/u.s**2).magnitude)
rows=[]

def mag(q,unit): return float(q.to(unit).magnitude)
def add(name,observed,reference,tol=1e-8,relative=True):
    observed=float(observed); reference=float(reference)
    error=abs(observed-reference)/(abs(reference) if relative and reference!=0 else 1)
    rows.append(dict(name=name,observed=observed,reference=reference,error=error,tolerance=tol,relative=relative,passed=math.isfinite(error) and error<=tol))

def negative(name,fun):
    try: fun()
    except (ValueError, TypeError) as e:
        rows.append(dict(name=name,exception=type(e).__name__,passed=True))
    else: rows.append(dict(name=name,passed=False,exception=None))

def bisect(fun,lo,hi):
    fl=fun(lo); fh=fun(hi)
    if fl*fh>0: raise ValueError('not bracketed')
    for _ in range(70):
        mid=(lo+hi)/2
        fm=fun(mid)
        if fl*fm<=0:hi=mid
        else:lo=mid;fl=fm
    return (lo+hi)/2

def colebrook(re,rel_r):
    # Solve implicit empirical Colebrook equation in f; distinct from explicit Swamee-Jain.
    return bisect(lambda f: 1/math.sqrt(f)+2*math.log10(rel_r/3.7+2.51/(re*math.sqrt(f))),.002,.2)

# Arbitrary normalized academic scales, NOT El Bordo or a proposed operating system.
d=1.; nu=1e-6; length=3.; K=1.; area=math.pi*d*d/4
for re in [50,300,1000,10000,100000]:
  for rough in ([0.,1e-3] if re>=10000 else [1e-4]):
    V=re*nu/d; q=V*area
    args=(q*u.m**3/u.s,d*u.m,nu*u.m**2/u.s)
    label=f'Re={re},eps/D={rough/d}'
    add(label+' Reynolds',mag(p.re_pipe(*args),u.dimensionless),V*d/nu)
    f=mag(p.fric_pipe(*args,rough*u.m),u.dimensionless)
    ref_f=64/re if re<=1000 else colebrook(re,rough/d)
    add(label+' Darcy friction vs '+('laminar identity' if re<=1000 else 'implicit Colebrook correlation'),f,ref_f,1e-10 if re<=1000 else .04)
    # Independent velocity form of Darcy-Weisbach and lumped local energy loss.
    major=ref_f*(length/d)*V**2/(2*G);minor=K*V**2/(2*G); H=major+minor
    add(label+' major loss',mag(p.headloss_major_pipe(q*u.m**3/u.s,d*u.m,length*u.m,nu*u.m**2/u.s,rough*u.m),u.m),major,1e-10 if re<=1000 else .04)
    add(label+' minor loss',mag(p.headloss_minor_pipe(q*u.m**3/u.s,d*u.m,K),u.m),minor)
    H_up=mag(p.headloss_pipe(q*u.m**3/u.s,d*u.m,length*u.m,nu*u.m**2/u.s,rough*u.m,K),u.m)
    add(label+' composite loss',H_up,H,1e-10 if re<=1000 else .04)
    qr=mag(p.flow_pipe(d*u.m,H*u.m,length*u.m,nu*u.m**2/u.s,rough*u.m,K),u.m**3/u.s)
    add(label+' inverse total-head flow',qr,q,.015)
    if re>=10000:
      qs=mag(p.flow_swamee(d*u.m,major*u.m,length*u.m,nu*u.m**2/u.s,rough*u.m),u.m**3/u.s)
      add(label+' inverse major head (implicit Colebrook reference)',qs,q,1e-8)

# Vertical circular aperture: numerically integrate horizontal strips using independent Gauss-Legendre quadrature.
# The transform z = a + (b-a) sin²(theta) smooths square-root endpoints.
nodes,weights=np.polynomial.legendre.leggauss(96)
theta=(nodes+1)*math.pi/4

def integral_orifice(diam,H,cd):
    R=diam/2;a=-R;b=min(R,H)
    if b<=a:return 0.
    z=a+(b-a)*np.sin(theta)**2; dz=(b-a)*np.sin(2*theta)
    integrand=2*np.sqrt(np.maximum(0,R*R-z*z))*np.sqrt(np.maximum(0,2*G*(H-z)))*dz
    return float(cd*(math.pi/4)*np.dot(weights,integrand))
for scale in [1.,.25]:
  for hr in [-.7,-.5,-.25,0,.25,.5,1,10]:
    h=hr*scale
    for cd in [.3,.85]:
      target=integral_orifice(scale,h,cd)
      actual=mag(p.flow_orifice_vert(scale*u.m,h*u.m,cd),u.m**3/u.s)
      add(f'vertical aperture scale={scale},H/D={hr},ratio={cd}',actual,target,5e-6 if target else 1e-12,relative=target!=0)
# Rectangular weir: integrate vertical kinetic discharge using the same independent quadrature after substitution.
for H,W in [(.2,1.),(.5,1.5),(1.,.7)]:
    y=H*np.sin(theta)**2; dy=H*np.sin(2*theta)
    q=float((math.pi/4)*np.dot(weights,np.sqrt(2*G*y)*dy)*W*c.VC_ORIFICE_RATIO)
    add(f'weir flow case {H},{W}',mag(p.flow_weir_rect(H*u.m,W*u.m),u.m**3/u.s),q)
    add(f'weir inverse head case {H},{W}',mag(p.headloss_weir_rect(q*u.m**3/u.s,W*u.m),u.m),H)
# Critical depth: minimization of specific energy; positive root Froude=1.
for q,W in [(.02,.4),(.7,.5),(1.,1.)]:
    # derivative dE/dh = 1 - q²/(g W² h³)
    h_ref=bisect(lambda h:1-q*q/(G*W*W*h**3),1e-6,100.)
    h=mag(p.height_water_critical(q*u.m**3/u.s,W*u.m),u.m)
    add(f'critical depth case {q},{W}',h,h_ref)
    v=mag(p.vel_horizontal(h*u.m),u.m/u.s)
    add(f'critical Froude case {q},{W}',v/(math.sqrt(G*h)),1.)
for W,h in [(.7,.4),(2.,.3)]:
  for open_ in [True,False]:
    P=W+2*h if open_ else 2*(W+h)
    add(f'wet radius W={W},h={h},open={open_}',mag(p.radius_hydraulic_rect(W*u.m,h*u.m,open_),u.m),W*h/P)

negative('reject negative flow',lambda:p.re_pipe(-1*u.m**3/u.s,1*u.m,1*u.m**2/u.s))
negative('reject zero diameter',lambda:p.re_pipe(1*u.m**3/u.s,0*u.m,1*u.m**2/u.s))
negative('reject negative roughness',lambda:p.fric_pipe(1*u.m**3/u.s,1*u.m,1*u.m**2/u.s,-1*u.m))
negative('reject negative local loss coefficient',lambda:p.headloss_minor_pipe(1*u.m**3/u.s,1*u.m,-.1))
negative('reject zero weir width',lambda:p.flow_weir_rect(1*u.m,0*u.m))
negative('reject out-of-range contraction ratio',lambda:p.flow_orifice_vert(1*u.m,1*u.m,1.1))
negative('reject nonpositive critical flow',lambda:p.height_water_critical(0*u.m**3/u.s,1*u.m))

# Diagnostic NOT a pass/fail test: source switches correlation at 2100, below stated Re>3000 domain.
def f_at(re):
    return mag(p.fric_pipe(re*nu*area/d*u.m**3/u.s,d*u.m,nu*u.m**2/u.s,1e-4*u.m),u.dimensionless)
transition={'Re_2099': f_at(2099),'Re_2100': f_at(2100),'Re_2101':f_at(2101)}
transition['jump_percent']=(transition['Re_2100']/transition['Re_2099']-1)*100
# LFOM diagnostic: upstream default object (not a design recommendation). The goal
# flow at row i corresponds to water surface (i+1)*row_b; q_submerged(i,n)
# sums only prior rows. Recompute at same surface summing rows 0..i with
# independent aperture quadrature. No physical dimensions are reported.
from aguaclara.design.lfom import LFOM
lfom=LFOM()
n=lfom.orifice_n_per_row
D=mag(lfom.orifice_d,u.m); rb=mag(lfom.row_b,u.m)
heights=lfom.orifice_h_per_row.to(u.m).magnitude
q_targets=lfom.q_per_row.to(u.m**3/u.s).magnitude
reported=lfom.error_per_row
all_rows=[]
for i in range(lfom.row_n):
    prior_q=sum(float(n[j])*integral_orifice(D,(i+1)*rb-float(heights[j]),c.VC_ORIFICE_RATIO) for j in range(i))
    inclusive_q=prior_q + float(n[i])*integral_orifice(D,(i+1)*rb-float(heights[i]),c.VC_ORIFICE_RATIO)
    prior_error=prior_q/q_targets[i]-1.; inclusive_error=inclusive_q/q_targets[i]-1.
    all_rows.append({'row':i+1,'upstream_reported_relative_error':float(reported[i]),'numerical_prior_rows_relative_error':float(prior_error),'numerical_inclusive_rows_relative_error':float(inclusive_error)})
lfom_diagnostic={'source_lfom_sha256':hashlib.sha256(pathlib.Path(inspect.getfile(LFOM)).read_bytes()).hexdigest(),'fixture':'upstream default, mathematical only; no dimensions reported','row_errors':all_rows,'report_matches_prior_only':all(abs(r['upstream_reported_relative_error']-r['numerical_prior_rows_relative_error'])<1e-5 for r in all_rows),'first_row_current_row_nonzero':bool(n[0]>0)}
report={'schema' :'osw.clean-water.hydraulics-study/0.1','scope':'synthetic educational correlations and numerical quadrature only; no full Navier-Stokes, physical verification, system or water treatment design','upstream_revision':REV,'source_physchem_sha256':actual,'script_sha256':hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),'versions':{'python':platform.python_version(),**{x:md.version(x) for x in ['aguaclara','numpy','scipy','pint']}},'checks':rows,'passed':sum(x['passed'] for x in rows),'total':len(rows),'observations':{'transition_discontinuity':transition,'lfom_error_per_row_scope':lfom_diagnostic},'authority_granted':'none','empirical_validation':False,'potability':'unverified'}
print(json.dumps(report,indent=2))
if report['passed']!=report['total']:sys.exit(1)
