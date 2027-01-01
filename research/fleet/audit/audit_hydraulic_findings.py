"""Reproduce two diagnostics of pinned code; not validations of field behavior."""
from pathlib import Path
import hashlib, inspect, json, math
from aguaclara.core import physchem as p, constants as c
from aguaclara.core.units import u
from aguaclara.design.lfom import LFOM
HERE=Path(__file__).resolve().parent
def mag(v,unit):return float(v.to(unit).magnitude)
def check_source(actual,expected):
    return hashlib.sha256(Path(inspect.getfile(actual)).read_bytes()).hexdigest()==expected
def f(re):
    d=1*u.m; nu=1*u.m**2/u.s
    # purely mathematical normalization, not actual apparatus scale.
    rate=re*math.pi/4*d*nu
    return mag(p.fric_pipe(rate,d,nu,1e-4*d),u.dimensionless)
def formula_low(re):return 64/re
def formula_high(re):return .25/(math.log10(1e-4/3.7+5.74/re**.9)**2)
a,b=f(2099),f(2100)
check={
'physchem_source_matches_pinned':check_source(p,'68f63f3f87f5cf3b48348af32f62decfaee12247742c3ed52c1e41151802cedf'),
'lfom_source_matches_pinned':check_source(LFOM,'d3fff51c113c6a030a385127219bfe30f37bc0a70c1bd9201dbb74a994c0d78a'),
'friction_low_matches_laminar':math.isclose(a,formula_low(2099),rel_tol=1e-12),
'friction_high_matches_swamee_jain':math.isclose(b,formula_high(2100),rel_tol=1e-12),
'friction_step_reproduced':math.isclose((b/a-1)*100,65.01240536041874,rel_tol=1e-12),
}
l=LFOM()
n=l.orifice_n_per_row
reported=float(l.error_per_row[0])
prior=mag(l.q_submerged(0,n),u.m**3/u.s)
target=mag(l.q_per_row[0],u.m**3/u.s)
current=mag(n[0]*p.flow_orifice_vert(l.orifice_d,l.row_b-l.orifice_h_per_row[0],c.VC_ORIFICE_RATIO),u.m**3/u.s)
inc=(prior+current)/target-1.
check.update({
'first_row_reported_minus_one':reported==-1,
'first_row_prior_zero':prior==0,
'first_row_current_nonzero':current>0,
'inclusive_first_row_error_reproduced':abs(inc-0.018454167282395906)<=5e-6
})
report={'schema':'osw.clean-water.hydraulic-findings-audit/0.1','checks':check,'passed':sum(check.values()),'total':len(check),'diagnostics_not_validations':{'jump_percent':(b/a-1)*100,'lfom_reported_first_row_relative':reported,'lfom_inclusive_first_row_relative':inc},'initial_probe_outcome':'8/9 with overly strict 1e-10 relative tolerance for independently quadrature-computed small normalized error; observed discrepancy 1.1033728131e-7 on target-flow scale. Revised check uses pre-existing lane aperture-flow relative bound 5e-6 on normalized flow. Initial receipt retained.','interpretation':'Diagnostic of implementation discontinuity and likely reporting omission; check intended diagnostic semantics with maintainer. No indication of measured flow or actual hardware.','potability':'unverified','authority_granted':'none','empirical_validation':False}
(HERE/'hydraulic_findings_receipt.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
if not all(check.values()):raise SystemExit(1)
