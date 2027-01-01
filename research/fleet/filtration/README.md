# FILTRATION · fixed-bed hydraulic math consistency study

**GO: bounded synthetic algebraic verification. HOLD: assembled Filter component, real filter/backwash performance, contaminant removal and drinking-water use.** This is a computational teaching and source-audit module, not a site design, validated CFD model, filtration recommendation, or operational authorization.

## Upstream source map (unchanged MIT revision)

Pinned source [AguaClara-Reach/aguaclara @ 9bfaaa4](https://github.com/AguaClara-Reach/aguaclara/tree/9bfaaa4e33550382e060ff0e467d9794faea76c8), MIT; preserve upstream attribution. No upstream files copied or modified; the test calls the actual imported package. Receipt verifies SHA-256 of three imported files:

- [core/physchem.py:1886–1903](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/core/physchem.py#L1886-L1903) — `headloss_kozeny` explicitly deprecated, raises `DeprecatedFunctionError`. Not a second implemented solver.
- [core/physchem.py:1906–1959](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/core/physchem.py#L1906-L1959) — `re_ergun`, `fric_ergun` calculate a modified particle Reynolds number and Ergun friction factor.
- [core/physchem.py:1963–2014](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/core/physchem.py#L1963-L2014) — `headloss_ergun`, `g_cs_ergun` calculate fixed-bed friction head and a Camp–Stein gradient. The water-property helpers supply kinematic viscosity; their empirical accuracy was not independently tested here.
- [design/filter.py:7–29](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/filter.py#L7-L29) — scaffold with tank-count and per-tank-flow properties, placeholder filtration and backwash methods.
- [design/filter.py:30–182](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/filter.py#L30-L182) — historical/expert constants for backwash, geometry, head, elevation safety margins, media and expansion assumptions. These are not a solved filter, a recommended local specification, or a validated backwash process.
- [design/plant.py:6–18](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/plant.py#L6-L18) — constructor includes entrance/flocculation and sedimentation but does not instantiate the Filter as a subcomponent. No end-to-end filtration calculation is implied by Plant.

## Independent analytical comparison

For superficial velocity v, an abstract particle scale d, fluid kinematic viscosity ν, void fraction ε between 0 and 1, bed length L, and gravitational acceleration g, the upstream friction convention is Re* = vd/[ν(1−ε)], f = 300/Re* + 3.5. This is an empirical porous-medium closure, not the original fully resolved Navier–Stokes equations. We independently assemble the equivalent Darcy–Forchheimer momentum-balance form from its viscous and inertial terms:

- k = ε³d²/[150(1−ε)²]
- β = 1.75(1−ε)/(ε³d)
- g h/L = νv/k + β v², with friction head h.
- An energy-balance check uses G² = (g h / L)(v/ε)/ν, dissipation per fluid volume in this idealization.

The comparison checks numerical consistency of two algebraic forms of the **same closure**, not independent experimental evidence or a new fluid-mechanics discovery. At Re* → 0 and at the formal large-Re* end of the polynomial we compare limiting viscous-only and inertial-only terms. A high-Re* asymptote is exclusively an algebraic test, not a warranted real-flow or filter operating regime. At fixed porous geometry, series additivity is checked. Synthetic fixture scales and temperature inputs only exercise the units API, with no sizing/loading or media prescription.

### Results

- **51/51 checks** passed, across nine synthetic case evaluations (including formal limiting cases), four algebraic checks per case, two limiting-behavior checks, series additivity, seven upstream expected-rejection checks, and five additional local scope guards.
- Maximum relative head discrepancy across the nine cases: **2.34 × 10⁻¹⁶**, consistent with double-precision roundoff; this is not accuracy against real measurements.
- Low-Re* limiting approximation difference ~1.17×10⁻⁶; large-Re* formal inertial-only approximation difference ~8.57×10⁻⁴.
- Source hash checks occur at script launch before the counted tests. Every observed gap below is separately recorded and **not counted as a passed check**.

## Observed upstream limitations (five probes)

1. `re_ergun` returns a value for zero porosity, an unphysical endpoint for flow through a packed medium.
2. `headloss_ergun` with zero porosity raises `ZeroDivisionError` instead of proactively rejecting the endpoint.
3. With negative length, `headloss_ergun` returns a negative head; the upstream wrapper does not reject that nonphysical input.
4. `Filter().n_tanks` raises Pint `DimensionalityError`: `math.ceil(self.q / 40)` receives a dimensioned quantity (liter/second), not dimensionless.
5. `Filter().flow_rate_per_tank` raises the same exception via `n_tanks`. Source also attempts to call the `@property` as a method; that second problem is visible by inspection, not an independently reached exception.

The local benchmark rejects invalid/nonfinite inputs before evaluating synthetic cases. We do not patch or paper over these upstream limitations. The assembled Filter is HOLD.

## Empirical boundaries and next research gate

A fixed-bed pressure drop does not model particle attachment, electrochemistry, turbidity breakthrough, bed saturation, pore-size distribution, media quality, short-circuiting, removal by straining or pathogens. It does not model moving/expanded beds, fluidization, siphon startup, air entrainment, nonuniform backwash or wash-water management. A filter's resistance is not a surrogate for validated removal or safety. The clean-bed closure may be inapplicable to clogged, heterogeneous, compressible, transient, multiphase or fluidized media. Any physical study needs appropriate controlled measurement, calibrated instruments, technical and sanitary review; no drinking-water experiment is performed or proposed operationally. No dosing, media selection, bed sizing, or treatment sequence is authorized.

## Reproduce

Use the original pinned AguaClara environment from the gravity benchmark, installed from its hashed ZIP, plus NumPy/Pint/SciPy; see its pinned dependency list. The script independently checks expected hashes and aborts on a mismatch. Uses no web or physical inputs once installed. In a fresh project directory set Python bytecode/cache output to a writable location and run:

```
python verify.py receipt.json
```

See `receipt.json` for the case-level errors, actual checks and gap observations. No empirical validation, no 3-D CFD, no backwash/removal validation, authority granted none.
