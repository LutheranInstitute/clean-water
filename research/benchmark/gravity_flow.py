"""Synthetic numerical verification of a reduced Navier–Stokes benchmark.
Not a site design, full 3-D CFD, empirical experiment, or potability claim.
"""
import argparse
import hashlib
import importlib.metadata as metadata
import inspect
import json
import math
import pathlib
import platform
import numpy as np
from aguaclara.core import physchem
from aguaclara.core.units import u

REVISION = '9bfaaa4e33550382e060ff0e467d9794faea76c8'
EXPECTED_PHYSCHEM_SHA256 = '68f63f3f87f5cf3b48348af32f62decfaee12247742c3ed52c1e41151802cedf'
MESHES = (8, 16, 32, 64, 128)
# Fictional academic straight-pipe cases; not equipment dimensions at El Bordo.
CASES = [
    dict(id='A', diameter_m=0.005, head_m=0.015, length_m=2, nu_m2_s=1e-6),
    dict(id='B', diameter_m=0.010, head_m=0.006, length_m=5, nu_m2_s=1e-6),
    dict(id='C', diameter_m=0.020, head_m=0.002, length_m=10, nu_m2_s=1e-6),
]
LIMITS = dict(max_re=1000, max_final_flow_relative_error=0.0002,
              max_relative_equation_residual=1e-8, min_convergence_order=1.85)

def finite_volume(n, radius, acceleration, nu):
    """Solve -nu/r*(r*w')' = a on annuli; symmetry at 0 and no slip at R.
    Annular face fluxes, exact cell volume, wall value w(R)=0.
    No analytic flow/velocity used in matrix or RHS assembly.
    """
    dr = radius/n
    faces = np.linspace(0, radius, n+1)
    centers = (faces[:-1]+faces[1:])/2
    weights = (faces[1:]**2 - faces[:-1]**2)/2 # integral r dr
    matrix = np.zeros((n,n))
    rhs = acceleration*weights
    for i in range(n):
        west = nu*faces[i]/dr
        east = nu*faces[i+1]/(dr if i<n-1 else dr/2)
        matrix[i,i] = west+east
        if i>0: matrix[i,i-1] = -west
        if i<n-1: matrix[i,i+1] = -east
    velocity = np.linalg.solve(matrix,rhs)
    flow = float(2*math.pi*np.dot(weights,velocity))
    residual = float(np.max(np.abs(matrix@velocity-rhs))/np.max(np.abs(rhs)))
    return centers, velocity, flow, residual

def execute(case):
    d,h,l,nu = (case[k] for k in ('diameter_m','head_m','length_m','nu_m2_s'))
    if not all(math.isfinite(x) and x>0 for x in (d,h,l,nu)):
        raise ValueError('positive finite academic fixture values required')
    g = (1*u.gravity).to(u.m/u.s**2).magnitude
    q_agua = physchem.flow_hagen(d*u.m,h*u.m,l*u.m,nu*u.m**2/u.s).to(u.m**3/u.s).magnitude
    re = float(4*q_agua/(math.pi*d*nu))
    if re>LIMITS['max_re']:
        raise ValueError('outside deliberately conservative laminar scope')
    radius = d/2
    acceleration = g*h/l
    results=[]
    for n in MESHES:
        r,w,q,res = finite_volume(n,radius,acceleration,nu)
        profile = acceleration*(radius**2-r**2)/(4*nu) # after solving, for verification only
        profile_rel = float(np.max(np.abs(w-profile))/np.max(np.abs(profile)))
        err=abs(q-q_agua)/q_agua
        row=dict(cells=n,flow_m3_s=q,flow_relative_error=err,profile_max_relative_error=profile_rel,relative_equation_residual=res,positive_velocity=bool(np.all(w>0)))
        if results:
            row['observed_flow_order']=math.log(results[-1]['flow_relative_error']/err,2)
        results.append(row)
    errors=[x['flow_relative_error'] for x in results]
    checks={
        'laminar_scope':re<=LIMITS['max_re'],
        'monotone_mesh_convergence':all(a>b for a,b in zip(errors,errors[1:])),
        'second_order_flow_convergence':all(x['observed_flow_order']>=LIMITS['min_convergence_order'] for x in results[1:]),
        'final_flow_agreement':errors[-1]<=LIMITS['max_final_flow_relative_error'],
        'final_profile_agreement':results[-1]['profile_max_relative_error']<=LIMITS['max_final_flow_relative_error'],
        'equation_residual':all(x['relative_equation_residual']<=LIMITS['max_relative_equation_residual'] for x in results),
        'velocity_positive':all(x['positive_velocity'] for x in results),
    }
    return dict(case=case,gravity_m_s2=g,aguaclara_m3_s=float(q_agua),reynolds=re,meshes=results,checks=checks)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default=None, help='Optional local JSON report path')
    args=parser.parse_args()
    actual_hash=hashlib.sha256(pathlib.Path(inspect.getfile(physchem)).read_bytes()).hexdigest()
    if actual_hash != EXPECTED_PHYSCHEM_SHA256:
        raise SystemExit('Upstream physchem.py hash mismatch; reinstall exact pinned source.')
    records=[execute(c) for c in CASES]
    invalid=[]
    for c in [dict(CASES[0],head_m=-1),dict(CASES[0],diameter_m=0.1)]:
        try: execute(c); invalid.append(False)
        except ValueError: invalid.append(True)
    checks=[v for row in records for v in row['checks'].values()]+invalid
    report=dict(schema='osw.clean-water.gravity-benchmark/0.1',scope='synthetic steady fully developed laminar circular pipe; numerical verification only',
                upstream_url='https://github.com/AguaClara-Reach/aguaclara/tree/'+REVISION, upstream_expected_revision=REVISION,
                upstream_api='aguaclara.core.physchem.flow_hagen',upstream_physchem_sha256=actual_hash,upstream_physchem_hash_matches=True,
                benchmark_sha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
                versions={'python':platform.python_version(),**{p:metadata.version(p) for p in ('aguaclara','numpy','pint','scipy')}},
                limits=LIMITS,records=records,invalid_cases_rejected=invalid,passed=sum(checks),total=len(checks),
                empirical_validation=False,full_3d_cfd=False,particle_settling_tested=False,potability='unverified',authority_granted='none')
    content=json.dumps(report,indent=2)+'\n'
    if args.output: pathlib.Path(args.output).write_text(content,encoding='utf-8')
    else: print(content,end='')
    if not all(checks): raise SystemExit(1)

if __name__=='__main__': main()
