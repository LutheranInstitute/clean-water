# 🌪️ OSW://clean-water · AguaClara fleet study · Gate A0

**Math-based water treatment | From curiosity to evidence**  
Nurturing Little Lives · El Bordo, Zacapa · 2027-01-01

Six specialist agents plus coordinating principal-facing review examined the complete treatment-chain concept, the pinned software implementation, and the boundary between mathematical evidence and public health. This is the first end-to-end *research coverage pass*, not proof of every equation, a complete plant, or a physical treatment pilot. No operating parameters for El Bordo were inferred or approved.

## Scientific evidence map

| Lane | Local result | What was compared | Still HOLD |
|---|---:|---|---|
| [Hydraulics](hydraulics/README.md) | 101/101 | Pipe losses, inverse flow, aperture and weir quadrature, free-surface critical depth and guards | Transition and LFOM reporting issues; field hydraulics |
| [Coagulation/flocculation](flocculation/README.md) | 54/54 | Synthetic energy, shear, scale and fractal geometry consistency and guards | Chemistry, actual kinetics, geometry and treatment performance |
| [Sedimentation](sedimentation/README.md) | 125/125 | Twelve synthetic settling cases, 48 transient integrations, analytic/force-balance and inverse APIs | Real flocs, plate capture, resolved CFD |
| [Filtration](filtration/README.md) | 51/51 | Porous-media hydraulic closure, algebraic limiting cases, energy and guards | Filter class errors, media removal and backwash |
| [Field/disinfection/distribution](field/README.md) | 29/29 | Synthetic provenance/evidence routing and safety gates | Zero verified El Bordo samples; no efficacy or potability claim |
| [Independent audit](audit/README.md) | 131/131 audit assertions; 360/360 lane rerun | Reruns in same prepared environment and new probes; not additional independent physical samples | Fresh install on independent machine; real measurement |

**360/360 new lane assertions** (331 computational/formula/scope-guard checks; 29 synthetic field-routing tests). Not 360 experiments, patients, field measurements, or independent models. The [previous reduced Navier–Stokes benchmark](../benchmark/README.md) passed another 23/23 (separate, not included in 360). Full three-dimensional CFD has not been executed. An independent agent reran all 360 lane assertions in the same prepared environment with exact saved receipts, then recorded 131 scoped audit assertions. A first hydraulic diagnostic gave 8/9 because of an overly strict comparison on a small normalized error; both the initial receipt and the final 9/9 replay using the lane’s pre-existing quadrature tolerance are preserved.

The [integration probe](integration/README.md) reproduced seven structural observations. Separately, **449 existing upstream tests + 263 subtests** passed in a selected local suite with three warnings; two network-dependent test files were excluded. Pass counts have distinct meanings and must not be added into a single accuracy statistic.

## Findings that matter

1. [Plant source](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/plant.py) wires the entrance/flocculator and sedimentor, not a complete default filter and CDC chain. `Filter.n_tanks` and `flow_rate_per_tank` raise dimensional-unit errors in the tested revision; a property is also called as a method. **HOLD complete plant integration.** Inspect and discuss upstream intent before any fix.
2. The hydraulic friction correlation jumps by about 65% across its implemented Re 2099→2100 boundary in the synthetic probe. The LFOM row-error diagnostic appears to omit the current row; first-row reports -100%, an inclusive modeled value is about +1.8454%. Neither is a measured equipment error. These are reproducible software diagnostics, not reasons to adjust equipment.
3. Input-domain and empirical closure limitations are recorded in each lane. Very close values under common idealization/empirical closures are numerical consistency, not confirmation of physical validity. All negative-input guards introduced locally belong to our tests, not upstream assurances.
4. [Honduras field study (Brooks et al., 2018)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6159558/) found E. coli on two wet-weather sampling events at a distant household tap served by AC-5 even when the distribution tank read below detection. Distribution continuity, source/site risks, competent laboratory results and independent monitoring matter. The study is not evidence of current local drinking-water quality.

## How to reproduce

1. Prepare an isolated Python 3.12 environment with [Benchmark 01 pinned dependencies](../benchmark/requirements.txt). The upstream code is MIT; exact source revision `9bfaaa4e33550382e060ff0e467d9794faea76c8`, recorded source archive SHA-256 `5e1118f4ab8ada4645368f201f803a45ba3f9f2a985555be450f00bd25db9ee3`. No upstream code is copied into this project. Check exact per-file hashes in receipts, rather than assuming a version string authenticates code.
2. Read each lane's README for its command. The local tests use no real equipment or remote service once dependencies are prepared. The field code is standard-library-only. Independent audit instructions in `audit/README.md` document reruns and the separate audit findings.
3. Preserve original receipts and compare new ones; allow stated tolerances across numerical runtimes rather than requiring exact floating point bytes after a fresh install. The final receipt hashes verify files as delivered, not clinical or engineering fitness.

## El Bordo gate · not ready for operation

Reported: cistern and hydropneumatic pump existing; water tank being installed; filtration absent. Source, layout, head, flow, capacities, demand, water quality and actual locally applicable requirements are unknown. No sample collection, treatment, construction, chemical dosing or certification performed. Refer to the [site pilot](../../pilot/el-bordo.json) and [field checklist](../../docs/field-checklist.md) in the repository. Before purchasing or operating treatment equipment, qualified local personnel must review site data and independent relevant laboratory evidence; repeat applicable endpoint verification. No experimental vortex or model is authorized for drinking water.

**GO:** reproducible educational math and sourceware software checks within their explicit bounds. **HOLD:** assembled operational plant, treatment selection, regulatory/potability claims, real water experiments and release beyond principal review. The human principal decides. Evidence ≠ Authority.
