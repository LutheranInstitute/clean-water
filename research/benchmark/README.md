# Benchmark 01 · Gravity-driven pipe flow vs. Navier–Stokes

**Scope: synthetic laminar verification only.** No physical apparatus, measurements, particle-settling results, full 3-D CFD, treatment selection or drinking-water claim. Not a model of El Bordo.

## Question
Does the actual AguaClara library's simplified Hagen–Poiseuille flow function agree with a separately assembled numerical solution of the steady, incompressible Navier–Stokes equations in the specific case of fully developed axisymmetric laminar pipe flow?

The two approaches describe the same physical idealization. Agreement verifies the numerical implementation and the consistency of the reduced model, not general validity in turbulent, particle-laden, multiphase or real treatment-system flow.

## Baseline and independent solver
- Actual upstream `aguaclara.core.physchem.flow_hagen` at [9bfaaa4](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/core/physchem.py#L1211-L1250), MIT. Source untouched, archive hash checked and imported module hashed in report. No upstream code or license relicensing in our repo.
- From incompressible steady Navier–Stokes with fully developed axial velocity w(r), no radial or azimuthal velocity: `-ν/r d(r dw/dr)/dr = g H/L`, with symmetry at r=0 and no-slip at r=R. Here H is an equivalent friction head from gravity, not total system head including other losses.
- Original finite-volume solver integrates fluxes across concentric annuli, solves a linear system with the two boundaries, integrates velocity to flow, then compares to AguaClara's function and analytic profile. No reference flow or profile enters numerical matrix assembly.
- 3 fictional cases, cell counts 8, 16, 32, 64, 128. Reynolds below 1000 (conservative educational cutoff, not a universal transition criterion); positive velocities; pre-set final relative flow/profile errors ≤0.02%, equation residual ≤1e-8, observed flow-error convergence order ≥1.85. Two invalid/out-of-scope inputs must be rejected.

## Result (2027-01-01, local Python 3.12.16)

| Case | Reynolds | AguaClara (L/min) | FV 128 cells (L/min) | Flow difference |
|---|---:|---:|---:|---:|
| A | 287.3 | 0.067694 | 0.067699 | 0.006104% |
| B | 367.7 | 0.173298 | 0.173308 | 0.006104% |
| C | 490.3 | 0.462127 | 0.462156 | 0.006104% |

**23/23 checks passed.** Error decreases with approximately second-order convergence on mesh refinement. The same relative error across cases is expected for this linear, dimensionally similar geometry, not evidence three independent physical systems were tested. See [machine-readable receipt](receipt.json) for all grids, residuals, thresholds, source SHA and environment.

## Reproduce (offline after preparation)
From this directory, create a temporary Python 3.12 virtual environment, install [requirements](requirements.txt) from the pinned upstream zip and packages, then run:

```sh
python -m venv .venv
# Activate .venv for your OS first
python -m pip install -r requirements.txt
python gravity_flow.py --output rerun.json
```

This computes locally, no device operations, web calls, or external data needed by the benchmark itself. Exact arithmetic rounding can vary; judge using specified tolerances rather than file equality. Requirements pins direct package versions and archive hash; not a full transitive dependency lock. Observed receipt generated in an isolated local venv with system scientific packages; a fresh install elsewhere remains to be tested. The script intentionally rejects an imported physchem.py whose bytes differ from the observed upstream source.

## Next gate
A separate study can examine sedimentation/particle transport or more complex CFD using an appropriate documented particle model and mesh/time convergence. Physical validation requires actual local measurements (dimensions, head, flow, fluid temperature/viscosity), instrument uncertainty and competent review; no such measurements were supplied. Record and compare measured flow in a non-potable approved research setup; empirical agreement and qualified water-quality tests remain separate. See [El Bordo field gates](../../docs/field-checklist.md). No alteration of the drinking-water system is proposed here.

Mathematics guides design. Measurement tests the model. Independent water-quality evidence and qualified review govern drinking-water decisions.
