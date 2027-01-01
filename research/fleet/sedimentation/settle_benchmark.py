#!/usr/bin/env python3
"""Synthetic floc settling verification; no plant design, dose, or empirical claim."""
import hashlib
import inspect
import json
import math
import pathlib
import platform
import sys
import importlib.metadata
from aguaclara.research import floc_model as fm
from aguaclara.core import physchem as pc
from aguaclara.core.units import u

REV = '9bfaaa4e33550382e060ff0e467d9794faea76c8'
EXPECTED_HASHES = {
    'floc_model': '1fc295d8ed95ac7f671924520e7ac79b20d1fba59858b6536b24b8c43f27486b',
    'physchem': '68f63f3f87f5cf3b48348af32f62decfaee12247742c3ed52c1e41151802cedf',
}
PHI = 45 / 24  # Same supplied constitutive parameter, not calibrated independently.
RE_MAX = 0.05  # Deliberately conservative educational creeping-flow cutoff, not a standard.
REL_LIMIT = 2e-10
ROOT_RESID_LIMIT = 2e-12
EULER_END_REL_LIMIT = 2e-7
T_K = 293.15
D0 = 2e-6  # Fictional primary particle in an artificial mathematical fixture.
RHO_PRIMARY = 1200.0
# Zero aluminium coefficient is a mathematical limiting case, not dosing advice.
C = 1e-6  # Arbitrary positive tracer normalizer; cancels from the no-coagulant density ratio.


def file_hash(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def rel_err(a, b):
    return abs(a-b)/max(abs(b), 1e-300)


def limited_fixture(d0, ratio, frac, rho_primary, rho_fluid, nu, g):
    if not all(math.isfinite(z) for z in (d0, ratio, frac, rho_primary, rho_fluid, nu, g)):
        raise ValueError('nonfinite input')
    if d0 <= 0 or ratio < 1 or not (1 < frac <= 3):
        raise ValueError('invalid diameter or fractal exponent for fixture')
    if not rho_primary > rho_fluid > 0 or nu <= 0 or g <= 0:
        raise ValueError('requires positive buoyant excess, viscosity, and force')
    d = d0 * ratio
    # This follows from fractal mass scaling: mass excess grows as d^frac,
    # volume grows as d^3, so their ratio gives the effective excess density.
    excess = (rho_primary-rho_fluid)*ratio**(frac-3)
    rho_particle = rho_fluid+excess
    vol = math.pi*d**3/6
    driving = excess*vol*g
    drag_slope = 3*math.pi*(rho_fluid*nu)*d*PHI
    mass = rho_particle*vol
    return d, rho_particle, driving, drag_slope, mass


def bracket_balance(force, b):
    # Numerical root of force balance for the shared linear drag law. Does not
    # call upstream velocity or evaluate its closed-form D/rho scaling formula.
    lo, hi = 0., 1e-12
    while force-b*hi > 0:
        hi *= 2
        if hi > 1:
            raise ValueError('root outside strictly synthetic bracket')
    for _ in range(90):
        mid = (lo+hi)/2
        if force-b*mid > 0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def check_scope(v, d, nu):
    re = v*d/nu
    if not math.isfinite(re) or re < 0 or re > RE_MAX:
        raise ValueError('outside synthetic creeping-flow validity domain')
    return re


def transient(v_equal, force, b, mass, n):
    # Independent forward Euler of m dv/dt = Gb - b*v from zero slip.
    # Time steps are a fraction of the model relaxation scale, not real setup timing.
    tau = mass/b
    dt = tau/n
    v = 0.
    t = 0.
    half_tau = None
    one_tau = None
    for i in range(16*n):
        v += dt*(force-b*v)/mass
        t += dt
        if i+1 == n//2:
            half_tau = v
        if i+1 == n:
            one_tau = v
    exact_one_tau = v_equal*(-math.expm1(-1.))
    return {'steps_per_tau': n,
            'nondimensional_time_final': 16,
            'one_tau_relative_error': rel_err(one_tau, exact_one_tau),
            'end_relative_error_to_root': rel_err(v, v_equal),
            'positive_monotonic_samples': 0 < half_tau < one_tau < v <= v_equal*(1+1e-12)}


def check_case(frac, ratio, rf, nu, g):
    d, rho, force, b, mass = limited_fixture(D0, ratio, frac, RHO_PRIMARY, rf, nu, g)
    root = bracket_balance(force, b)
    re = check_scope(root, d, nu)
    material = fm.Material('Synthetic inert mathematics fixture', D0*u.m,
                           RHO_PRIMARY*u.kg/u.m**3, None)
    concentration = C*u.kg/u.m**3
    no_al = 0*concentration
    t = T_K*u.K
    # PACl is only an inert required object argument: its factor is multiplied by zero.
    dens0 = fm.dens_floc_init(no_al, concentration, fm.PACl, material).to(u.kg/u.m**3).magnitude
    upstream_density = fm.dens_floc(no_al, concentration, frac, d*u.m, fm.PACl, material, t).to(u.kg/u.m**3).magnitude
    uv = fm.vel_term_floc(no_al, concentration, fm.PACl, material, frac, d*u.m, t).to(u.m/u.s).magnitude
    recovered = fm.diam_floc_vel_term(no_al, concentration, fm.PACl, material, frac, uv*u.m/u.s, t).to(u.m).magnitude
    grids = [transient(root, force, b, mass, n) for n in (8, 16, 32, 64)]
    errs = [r['one_tau_relative_error'] for r in grids]
    fine_order = math.log2(errs[-2]/errs[-1])
    force_resid = abs(force-b*root)/force
    checks = {
        'initial_density_matches_primary': rel_err(dens0, RHO_PRIMARY) <= REL_LIMIT,
        'effective_density': rel_err(upstream_density, rho) <= REL_LIMIT,
        'upstream_velocity_matches_force_balance_root': rel_err(uv, root) <= REL_LIMIT,
        'upstream_inverse_returns_original_size': rel_err(recovered, d) <= REL_LIMIT,
        'force_balance_relative_residual': force_resid <= ROOT_RESID_LIMIT,
        'creeping_scope': 0 < re <= RE_MAX,
        'transient_monotonic': all(row['positive_monotonic_samples'] for row in grids),
        'transient_mesh_refinement': all(a>b for a,b in zip(errs, errs[1:])) and .9 < fine_order < 1.1,
        'transient_relaxes_to_terminal_root': grids[-1]['end_relative_error_to_root'] <= EULER_END_REL_LIMIT,
    }
    return ({'fractal_exponent': frac, 'synthetic_size_ratio': ratio,
             'particle_reynolds': re, 'density_relative_error': rel_err(upstream_density, rho),
             'velocity_relative_error': rel_err(uv,root),
             'inverse_diameter_relative_error': rel_err(recovered,d),
             'force_balance_relative_residual': force_resid,
             'transient': grids, 'transient_observed_order_fine': fine_order,
             'checks': checks}, uv)


def main():
    hashes = {key:file_hash(inspect.getfile(mod)) for key,mod in [('floc_model',fm),('physchem',pc)]}
    if hashes != EXPECTED_HASHES:
        raise SystemExit('Upstream source hash does not match pinned source')
    rf = pc.density_water(T_K*u.K).to(u.kg/u.m**3).magnitude
    nu = pc.viscosity_kinematic_water(T_K*u.K).to(u.m**2/u.s).magnitude
    g = (1*u.gravity).to(u.m/u.s**2).magnitude
    fixtures=[]
    scaling=[]
    for frac in (1.8, 2.3, 2.8):
        prev_uv = None
        prev_ratio = None
        for ratio in (1., 2., 4., 8.):
            row, uv = check_case(frac, ratio, rf, nu, g)
            fixtures.append(row)
            if prev_uv is not None:
                # At a different size but fixed fractal exponent, buoyant force
                # scales as d^frac and drag slope as d; v scales as d^(frac-1).
                observed = uv/prev_uv
                predicted = (ratio/prev_ratio)**(frac-1)
                err = rel_err(observed,predicted)
                scaling.append({'fractal_exponent': frac, 'size_ratio_pair': [prev_ratio,ratio],
                                'relative_error': err, 'pass': err <= REL_LIMIT})
            prev_uv,prev_ratio = uv,ratio
    neg = []
    def expect_rejected(label, fn):
        try:
            fn()
            outcome=False
        except ValueError:
            outcome=True
        neg.append({'label': label, 'pass': outcome})
    expect_rejected('nonfinite input', lambda:limited_fixture(float('nan'),2,2.3,RHO_PRIMARY,rf,nu,g))
    expect_rejected('negative primary diameter', lambda:limited_fixture(-D0,2,2.3,RHO_PRIMARY,rf,nu,g))
    expect_rejected('sub-primary size', lambda:limited_fixture(D0,.5,2.3,RHO_PRIMARY,rf,nu,g))
    expect_rejected('inverse-singular exponent', lambda:limited_fixture(D0,2,1,RHO_PRIMARY,rf,nu,g))
    expect_rejected('fractal exponent above Euclidean', lambda:limited_fixture(D0,2,3.1,RHO_PRIMARY,rf,nu,g))
    expect_rejected('non-settling density', lambda:limited_fixture(D0,2,2.3,rf,rf,nu,g))
    expect_rejected('nonpositive viscosity', lambda:limited_fixture(D0,2,2.3,RHO_PRIMARY,rf,0,g))
    expect_rejected('out-of-scope particle Reynolds', lambda:check_scope(1.,D0,nu))
    all_pass = [v for row in fixtures for v in row['checks'].values()] + [s['pass'] for s in scaling] + [n['pass'] for n in neg]
    report = {'schema':'osw.clean-water.sedimentation-verification/0.1',
              'scope':'synthetic no-coagulant limiting-case floc creeping-drag; not empirical or treatment design',
              'upstream_revision':REV, 'upstream_hash_matches':True, 'upstream_sha256':hashes,
              'upstream_api':['dens_floc_init','dens_floc','vel_term_floc','diam_floc_vel_term'],
              'script_sha256':file_hash(__file__),
              'versions':{'python':platform.python_version(),**{p:importlib.metadata.version(p) for p in ('aguaclara','numpy','pint','scipy')}},
              'shared_inputs':{'temperature_K':T_K,'water_density_kg_m3':rf,'water_kinematic_viscosity_m2_s':nu,'gravity_m_s2':g,'dimensionless_drag_shape_factor':PHI,
                               'fictional_primary_diameter_m':D0,'fictional_primary_density_kg_m3':RHO_PRIMARY,'zero_algebraic_coagulant_fraction':True},
              'tolerances':{'relative_error':REL_LIMIT,'normalized_force_residual':ROOT_RESID_LIMIT,'transient_end_error':EULER_END_REL_LIMIT,'max_particle_reynolds':RE_MAX},
              'cases': fixtures, 'scaling_tests': scaling, 'guard_rejection_tests':neg,
              'passed':sum(all_pass),'total':len(all_pass),
              'max_terminal_relative_error':max(f['velocity_relative_error'] for f in fixtures),
              'max_particle_reynolds':max(f['particle_reynolds'] for f in fixtures),
              'empirical_validation':False,'full_3d_cfd':False,'plate_capture_validated':False,
              'design_or_operational_recommendation':False,'potability':'unverified','authority_granted':'none'}
    print(json.dumps(report,indent=2,allow_nan=False))
    return 0 if all(all_pass) else 1

if __name__ == '__main__':
    sys.exit(main())
