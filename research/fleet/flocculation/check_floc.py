#!/usr/bin/env python3
"""Synthetic reduced-equation checks only. No equipment or dosing calculations."""
import argparse, hashlib, inspect, json, math, pathlib, platform
from importlib.metadata import version
from types import SimpleNamespace
import numpy as np
from scipy.integrate import simpson
from scipy.optimize import brentq
from aguaclara.core.units import u
from aguaclara.core import physchem as pc
from aguaclara.research import floc_model as fm
from aguaclara.design.floc import Flocculator
import aguaclara.design.floc as floc_module

REVISION = "9bfaaa4e33550382e060ff0e467d9794faea76c8"
EXPECTED = {"floc.py":"b7cafc57530347bd9e684bda250134f9f7a5094e98d164fc87534447011f47d1",
            "floc_model.py":"1fc295d8ed95ac7f671924520e7ac79b20d1fba59858b6536b24b8c43f27486b",
            "physchem.py":"68f63f3f87f5cf3b48348af32f62decfaee12247742c3ed52c1e41151802cedf"}
SOURCE_FILES = {k: pathlib.Path(inspect.getfile(m)) for k,m in
                [("floc.py",floc_module),("floc_model.py",fm),("physchem.py",pc)]}
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def check_inputs(**values):
    if any(not math.isfinite(v) or v<=0 for v in values.values()):
        raise ValueError("positive finite synthetic scale required")
def check_geometry(df,n,d0):
    check_inputs(df=df,d0=d0)
    if df>3 or n<0 or not math.isfinite(n):
        raise ValueError("educational fractal domain requires 0<df<=3 and n>=0")

class Fixture:
    # Read upstream descriptor properties without initializing a plant or any design.
    vel_grad_avg=Flocculator.vel_grad_avg
    retention_time=Flocculator.retention_time
    vol=Flocculator.vol
    def __init__(self,scale):
        # Abstract dimensional units, intentionally unrelated to any installation.
        self.temp=293*u.K
        self.gt=3.0*scale
        self.hl=scale*u.m
        self.q=scale*u.m**3/u.s

def mag(q, unit): return float(q.to(unit).magnitude)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output")
    args=ap.parse_args()
    hashes={k:sha(v) for k,v in SOURCE_FILES.items()}
    if hashes!=EXPECTED:
        raise SystemExit("HOLD: imported upstream source hash mismatch")
    checks=[]
    observations=[]
    def eq(name, actual, ref, tol=1e-10):
        # Record only dimensionless relative discrepancy; no actual equipment sizes.
        rel=abs(float(actual)-float(ref))/max(abs(float(ref)),1e-100)
        checks.append(dict(name=name, relative_difference=rel, tolerance=tol,
                           passed=bool(math.isfinite(rel) and rel<=tol)))
    def reject(name,fn):
        try: fn()
        except (ValueError,TypeError): passed=True
        else: passed=False
        checks.append(dict(name=name,passed=passed,kind="local_guard"))
    # Use 3 abstract scales to exercise identical equations under dimension changes.
    for i,k in enumerate((0.5,1.,2.)):
        x=Fixture(k)
        nu=mag(pc.viscosity_kinematic_water(x.temp),u.m**2/u.s)
        g=mag(1*u.standard_gravity,u.m/u.s**2)
        # Independent energy budget: mean specific dissipation nu*G^2, integrated over t.
        # Solve (nu*G^2*t=g*H) and (G*t=gt) by scalar root; no upstream formula in root.
        def f(t): return nu*(x.gt/t)**2*t-g*mag(x.hl,u.m)
        t=brentq(f,1e-18,1e3,xtol=1e-18,rtol=1e-14)
        G=x.gt/t
        v=mag(x.q,u.m**3/u.s)*t
        eq(f"energy_balance_{i}",mag(x.vel_grad_avg,1/u.s),G,1e-9)
        eq(f"residence_time_{i}",mag(x.retention_time,u.s),t,1e-9)
        eq(f"volume_identity_{i}",mag(x.vol,u.m**3),v,1e-9)
        # Given normalized pipe radius & mean fluid speed: integrate Poiseuille
        # shear magnitude over the circular area, rather than copying g_straight.
        R=0.5*k
        U=0.25/k
        Q=math.pi*R**2*U
        D=2*R
        L=3*k
        rr=np.linspace(0,R,101)
        deriv=np.abs(-4*U*rr/R**2)
        mean=simpson(deriv*(2*math.pi*rr),x=rr)/(math.pi*R**2)
        eq(f"poiseuille_area_mean_shear_{i}",mag(fm.g_straight(Q*u.m**3/u.s,D*u.m),1/u.s),mean)
        eq(f"reynolds_from_mean_velocity_{i}",mag(fm.reynolds_rapid_mix(Q*u.m**3/u.s,D*u.m,x.temp),u.dimensionless),U*D/nu)
        # Dean definition and residence time; coil empirical law deliberately not validated.
        coil=R*4
        eq(f"dean_from_curvature_{i}",mag(fm.dean_number(Q*u.m**3/u.s,D*u.m,coil*u.m,x.temp),u.dimensionless),U*D/nu*math.sqrt(R/coil))
        eq(f"residence_from_advection_{i}",mag(fm.time_res_tube(D*u.m,L*u.m,Q*u.m**3/u.s),u.s),L/U)
        # Kolmogorov length from Re(length)=1 and K41 phenomenological velocity.
        epsilon=k
        eta=brentq(lambda l:(epsilon*l)**(1/3)*l/nu-1,1e-15,1.0,xtol=1e-16)
        eq(f"kolmogorov_scale_condition_{i}",mag(fm.eta_kolmogorov(epsilon*u.W/u.kg,x.temp),u.m),eta,1e-8)
        eq(f"viscous_scale_empirical_multiplier_{i}",mag(fm.lambda_vel(epsilon*u.W/u.kg,x.temp),u.m)/eta,50.,1e-8)
    # Abstract fractal particle count by repeated mass doubling, not chemistry.
    for df in (1.5,2.0,2.8):
        for n in (0,1,5):
            d0=1.0
            check_geometry(df,n,d0)
            actual=mag(fm.diam_fractal(df,d0*u.m,n),u.m)
            # Cluster count from the hypothesized mass-size power law.
            count=2.**n
            expected=brentq(lambda d:(d/d0)**df-count,0.01,1e6)
            eq(f"fractal_mass_doubling_{df}_{n}",actual,expected,1e-9)
            material=SimpleNamespace(Diameter=d0*u.m)
            back=mag(fm.num_coll_reqd(df,material,actual*u.m),u.dimensionless)
            # Check reverse count in mass space to include n=0 safely.
            eq(f"fractal_inverse_count_{df}_{n}",2.**back,count)
    # Ratio compares isolated cylinder total area with an equal-volume sphere.
    for h_d in (0.2,0.5,2.0):
        V=math.pi/4*h_d
        area=2*math.pi*0.5**2+2*math.pi*0.5*h_d
        r_sphere=(3*V/(4*math.pi))**(1/3)
        eq(f"equal_volume_surface_geometry_{h_d}",mag(fm.ratio_clay_sphere(h_d),u.dimensionless),area/(4*math.pi*r_sphere**2))
    reject("reject_nonfinite",lambda: check_inputs(q=float('nan')))
    reject("reject_negative_scale",lambda: check_inputs(q=-1.))
    reject("reject_zero_scale",lambda: check_inputs(q=0.))
    reject("reject_fractal_dimension_zero",lambda: check_geometry(0,1,1))
    reject("reject_fractal_dimension_over_three",lambda: check_geometry(4,1,1))
    reject("reject_negative_collisions",lambda: check_geometry(2,-1,1))
    # Deliberate boundary probes: some upstream functions accept nonphysical input.
    observations.append(dict(probe="upstream g_straight negative synthetic flow",
      observed="returned negative shear (unguarded)" if mag(fm.g_straight(-1*u.m**3/u.s,1*u.m),1/u.s)<0 else "unexpected",
      implication="caller must enforce non-negative flow and positive diameter"))
    observations.append(dict(probe="upstream num_coll_reqd target below initial",
      observed="returned negative collision count (unguarded)" if mag(fm.num_coll_reqd(2,SimpleNamespace(Diameter=1*u.m),0.5*u.m),u.dimensionless)<0 else "unexpected",
      implication="growth model requires target at least initial diameter"))
    passed=sum(c["passed"] for c in checks)
    report=dict(schema="osw.clean-water.flocculation/0.1", upstream_revision=REVISION,
      upstream_sha256=hashes, test_sha256=sha(__file__), python=platform.python_version(),
      versions={n:version(n) for n in ("aguaclara","numpy","scipy","pint")},
      scope="synthetic equation consistency only; no concentrations, dosing, geometry selection, physical validation or installation",
      passed=passed,total=len(checks),checks=checks,observed_upstream_gaps=observations,
      assumptions=["single-phase steady fully developed circular Poiseuille flow for mean shear",
                   "G energy-equivalent RMS idealization with total head dissipated; no spatial resolution",
                   "K41 inertial scale condition is a model, not measured turbulence",
                   "equal mass-doubling fractal geometry is hypothetical",
                   "water viscosity shared from upstream (not independently validated)",
                   "no claim of physical efficacy or potable water"],
      authority_granted="none",empirical_validation=False,potability="unverified")
    content=json.dumps(report,indent=2)+"\n"
    if args.output: pathlib.Path(args.output).write_text(content)
    print(f"Flocculation: {passed}/{len(checks)} checks; empirical validation remains HOLD")
    if passed!=len(checks): raise SystemExit(1)
if __name__=="__main__": main()
