# 🌪️ OSW://clean-water · From curiosity to evidence

Viktor Schauberger's observation of natural water movement is historical inspiration, not an endorsement of unverified claims. Modern math, simulation, and experiments let us formulate falsifiable hypotheses. #superintelligence365

## Two separate lanes

**A — NLL El Bordo, drinking water.** Preserve [the actual reported infrastructure](../pilot/el-bordo.json) and [the field safety gates](../docs/field-checklist.md). Assess source, demand, treatment and independent water quality; no selection or potable claim before competent local review. Existing cistern and pump, tank being installed, filtration absent; exact layout not measured.

**B — Research and education.** Sandbox only, no connection to potable piping, no sampling of people, no ingestion, no handling or culturing of pathogens. A computational lesson is not an engineering design, validation or operational authorization. Any real bench apparatus requires separate local safety review and human approval.

## Science we can build on

| Reference | Next sourceware artifact |
| --- | --- |
| [AguaClara Cornell](https://aguaclara.cornell.edu/) / [code](https://github.com/AguaClara-Reach/aguaclara/tree/9bfaaa4e33550382e060ff0e467d9794faea76c8) / [Honduras field research](https://pmc.ncbi.nlm.nih.gov/articles/PMC6159558/) | Study locally maintainable gravity-driven treatment; capture tested limits and distribution risks. |
| [EPANET](https://github.com/OpenWaterAnalytics/EPANET/tree/b5ccb496bdb6141786b885d52d89ea8e5b23f4f5) | Proposed hydraulic twin using actual measured geometry, pump curve, tank volume and demand, not invented data. |
| [WaterTAP](https://github.com/watertap-org/watertap/tree/dabc1edbc93115f7aa901a7fea27bcefb65c4894) / [EPA TDB](https://tdb.epa.gov/tdb/home) | Compare candidate processes against contaminant tests, energy and costs; no recommendation until inputs exist. |
| [WHO guidance](https://www.who.int/publications/i/item/9789240088740) / [evaluated products](https://www.who.int/publications/i/item/9789240112124) | Safety gates and evidence requirements; local regulatory review. |
| [CAWST Spanish manual](https://washresources.cawst.org/es/resources/b6be2637/biosand-filter-construction-manual) | Training resource, subject to rights and site suitability. |
| [Turbidity instrument paper](https://doi.org/10.3390/s140407142) | Sensor-learning experiment; calibration, uncertainty and independent comparison. Turbidity does not measure all pathogens or contaminants. |

## Mathematical frontier

On 2026-09-08 [OpenAI announced a result for Navier–Stokes](https://openai.com/index/navier-stokes-solution/): a mathematical construction of a finite-time singularity in a particular forced, incompressible three-dimensional flow. The construction involves inward spiraling/stretching. The [Lean formalizations](https://github.com/openai/NavierStokesAndEuler/tree/f9e8bc5b38b6e212696e8a30e3e91517af887bbd) are available (Apache-2.0); this repository has not rebuilt or audited them. [Clay's 2026-12-23 update](https://www.claymath.org/news/millennium-prize-problems-update-2/) emphasizes the ongoing evaluation/understanding process. No claim about a prize or that the result explains every real vortex, that physical water attains infinite velocity, that swirling purifies water, or that it provides a ready-made treatment design.

## Research roadmap (proposed)

1. **Observe:** describe eddies, flow and suspended particles without making health claims. Identify control and independent variables.
2. **Simulate:** start with the local, analytical solid-body rotation lesson below. Any more complex CFD comparison must document governing equations, boundary conditions, units, solver version, time step, mesh convergence, uncertainty and control geometry.
3. **Measure:** for any separately approved non-potable educational experiment, compare repeat measurements and uncertainty against a control; register expected result, rejection criterion and limitations before testing. Record pressure/flow or optical turbidity only insofar as approved and measured. No data yet.
4. **Verify:** preserve negative and contradictory results; distinguish model verification from empirical validation. No transfer of efficacy from a simulation to water safety. Qualified local laboratory evidence and site-specific requirements govern drinking water independently.
5. **Teach:** provide openly inspectable scripts and simple experiments, with upstream sources/rights. Learner changes one parameter in a copy, checks the prediction and teaches another person.

## Lesson 01 · A mathematical vortex (not the OpenAI proof)

From the repository root, with Python 3:
```
python research/vortex_demo.py
```

A smooth idealized steady rotation in a plane, in normalized dimensionless coordinates: velocity is (-ωy, ωx); pressure is ρ ω²(x²+y²)/2 up to a constant. For this ideal field, divergence is zero, the acceleration is centripetal, the pressure gradient balances it, and the velocity Laplacian vanishes. The script checks these relationships numerically at fictional coordinates with selected parameters. It is not a finite-time singularity, not a full PDE solver, no real dimensions or equipment data, no actual water quality evidence. Run disconnected; no external dependencies, devices, files or network. Change omega, predict the pressure and rerun. The report explicitly grants no authority.

See the [machine-readable source registry](sources.json); upstream revisions are observed references, not installed dependencies. No material has been imported; preserve separate licenses, attribution and third-party rights. WHO adaptations generally require noncommercial/share-alike terms ([policy](https://www.who.int/about/policies/publishing/copyright)). No publication or license assignment authorized.

**Observe · Simulate · Measure · Verify · Teach.** 

## Benchmark 01 · Gravity-driven flow

[Run the actual pinned AguaClara flow function against our finite-volume reduced Navier–Stokes solver](benchmark/README.md). Three synthetic laminar cases, five meshes, 23/23 local checks; no measured El Bordo inputs, particle settling, full 3-D CFD or potability evidence.

## Six-agent study · Gate A0

[Full fleet study with reproducible tests and independent audit](fleet/README.md): 360/360 lane checks, independent reruns, 131/131 audit assertions, selected upstream suite 449 tests and 263 subtests. Assembled plant, physical performance and water quality remain HOLD.
