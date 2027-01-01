# Sedimentation lane · synthetic creeping-flow verification

**Scope:** mathematical implementation checks only; not an El Bordo model, an equipment specification, a chemical/dose proposal, plant sizing, independent empirical validation, or potable-water claim. No real samples, experiments, or procurement. The synthetic inert-particle fixture has zero coagulant in the algebra solely to isolate the settling equation; this is not a suggested treatment.

## Upstream map

Pinned upstream: AguaClara [`9bfaaa4e33550382e060ff0e467d9794faea76c8`](https://github.com/AguaClara-Reach/aguaclara/tree/9bfaaa4e33550382e060ff0e467d9794faea76c8), MIT. Preserve its attribution and terms; no upstream code is redistributed by this lane.

1. [`Sedimentor`](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/sed.py#L1-L79) connects design representations of sedimentation tank and channel, feeding component assumptions between them. Tank count is derived from flow relative to assumed tank capacity.
2. [`SedimentationTank`](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/sed_tank.py#L146-L235) derives volume flow from superficial upflow and plan area; its diffuser relation applies ideal head-velocity conversion; its plate-length expression uses assumed capture velocity, upflow, plate spacing/thickness and angle. These are design relations, not measured capture efficiency. No plate/tank sizing was performed or validated.
3. [`SedimentationChannel`](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/sed_chan.py) handles flow-channel/manifold geometry and associated head losses. We did not compute a site configuration.
4. [`research/floc_model.py`](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/research/floc_model.py#L135-L160) defines a fractal-density assumption and drag shape factor; [`dens_floc_init`](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/research/floc_model.py#L377-L387) computes initial density from mass/volume. [`dens_floc`, `vel_term_floc`, `diam_floc_vel_term`](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/research/floc_model.py#L765-L817) supply the exact upstream API we exercised. These research-model functions are not silently calibrated as real particles; no evidence in the inspected tank code that those functions automatically provide its capture-velocity design input.

## Math under test

For an idealized compact-to-fractal aggregate, assume excess mass grows with size D to a specified power d_f while enclosing volume grows as D³. This means its excess density scales as (D/D₀)^(d_f−3). The synthetic fixture uses fixed water properties from the **same** upstream `density_water` and `viscosity_kinematic_water` APIs, a fictional inert primary with no independent particle data, and the **same** fixed shape factor φ=45/24 recorded in upstream. It deliberately does not test the empirical correctness of that factor, water-property correlations, or the assumed fractal dimensions.

In the creeping-flow reduction of Navier–Stokes, define buoyant force F = excess-density × enclosed-volume × g. With linear Stokes drag modified by the shared shape factor, the resistance is b v where b = 3π μ D φ. The benchmark computes a terminal speed by bisection on F − b v = 0 (no direct evaluation of upstream closed form), then integrates the separate toy relaxation equation m dv/dt = F − b v starting at zero slip using explicit Euler. Inertia here is just the assigned lumped particle mass; added mass, history effects, hydrodynamic interactions and particle deformation are absent. This is not solving the full 3-D flow around a porous floc. Independent computational paths sharing the same constitutive law demonstrate numerical and algebraic consistency only.

For each of 12 synthetic exponent/size-ratio pairs:

- compare upstream `dens_floc_init` and `dens_floc` to the mass/volume-derived densities;
- compare actual `vel_term_floc` with force-balance root; verify normalized residual;
- test actual inverse function round-trip and ensure positive settling below a deliberately conservative particle Reynolds cutoff Reₚ≤0.05 (not a regulatory or equipment-sizing rule);
- solve relaxation at 8, 16, 32, 64 steps per model time constant, test monotonic approach, first-order convergence in time, and near-equilibrium agreement;
- also check 9 dimensionless scaling ratios and 8 negative-input/out-of-domain cases using **our** guard. These guard tests do not claim upstream rejects the same cases.

## Reproduction

On the pinned benchmark Python environment prepared by the fleet, run from this directory:

```
python settle_benchmark.py > receipt-rerun.json
```

The script refuses to run if the actual loaded `floc_model.py` or `physchem.py` byte hash differs from the observed pinned sources. Outputs are synthetic comparison metrics and no operational setpoints. Receipt includes environment versions, source SHA-256 values, script SHA-256, fixtures, tolerances, all per-case checks, and scope markers. It is a result record, not a human authorization or a signature. Uses no external services or real equipment in execution. Match the root's pinned dependency requirements to reproduce imports; the current agent used the existing isolated benchmark virtual environment, not a fresh independent dependency installation.

## Observed result

- **125/125 local checks passed** (108 case checks, 9 scaling checks, 8 guard rejection checks).
- 12 distinct synthetic cases, 48 transient runs. Finest temporal convergence order ≥1.0095; largest residual relative difference between upstream terminal speed and bisection root ≈5.20×10⁻¹⁶ (floating-point consistency, not physical accuracy).
- Largest particle Reynolds in cases ≈1.5762×10⁻⁴; largest finest-grid relative residual to terminal root ≈9.92×10⁻⁸ after 16 model time constants. Relative terminal residual reflects finite-duration integration and roundoff, not evidence of potable performance.
- No measured geometry, sedimentation velocity, particle spectrum, capture efficiency, turbidity reduction, microbiological results, or independent field validation. Upflow/plate/tank/channel performance and real floc structure, chemistry and nonlinear/turbulent settling remain separate research questions. In the future, qualified independent testing would need to determine whether these idealizations fit measured conditions; no recommendation for an apparatus, concentrations, geometry, or deployment follows here.

**Status:** numerical verification under fixed assumptions passed. Empirical validation, engineering/operational approval, plate-capture validation and treatment safety remain open. Evidence ≠ Authority.
