# Field evidence, disinfection and distribution

**Status: local source review + synthetic evidence-routing tests. El Bordo remains HOLD.** No plant was designed, no treatment setting selected, no physical tests performed, no water assessed as potable. The entire scope is educational and read-only.

## What the pinned AguaClara code supports

Inspection of [AguaClara Reach, 9bfaaa4 (MIT)](https://github.com/AguaClara-Reach/aguaclara/tree/9bfaaa4e33550382e060ff0e467d9794faea76c8) found:

| Source | Observed coverage | Boundary |
|---|---|---|
| [plant.py](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/plant.py) | `Plant` composes entrance/flocculation and sedimentation components. | This class is not an implemented, validated, end-to-end treatment and distribution plant. |
| [ent_floc.py](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/ent_floc.py) | `EntTankFloc` documents dose control but instantiates entrance tank, flocculator and LFOM; no CDC in its subcomponent list. | Documentation of an intended process is not proof of an implemented physical process. |
| [cdc.py](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/cdc.py), [lfom.py](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/lfom.py) | `CDC` exposes coagulant-related hydraulic/properties calculations; `LFOM` describes flow-meter hydraulics. | Not a tested, site-specific chlorine kinetics, effective disinfection, or residual persistence model. No dose function was executed in this lane. |
| [pipeline.py](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/pipeline.py) | `PipelineComponent.headloss_pipeline`, `flow_pipeline`: internal hydraulic quantities. | Not distribution-system intrusion detection, real pressure continuity or microbial/chemical verification. |
| [filter.py](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/filter.py) | `Filter.n_tanks`, `flow_rate_per_tank`: design quantities. | Not contaminant removal or water quality results. |

The evidence matrix includes six local SHA-256 source fingerprints. Source provenance is separate from scientific or public-health validation. The original project has its own license; no upstream implementation was copied here.

## What field science shows (and cannot show)

Brooks et al., [2018, DOI: 10.4269/ajtmh.17-0577](https://doi.org/10.4269/ajtmh.17-0577), report observations from five Honduran AguaClara systems and three neighboring alternatives in January 2016; AC-4/AC-5 were revisited in six May–July events (three dry, three wet). This is valuable field evidence, not a blanket approval. AC-3 lacked filtration; chlorination was not functioning there on the January sample day. 

**The distribution boundary is consequential.** AC-5 had non-detect E. coli results in its distribution tank, but detections at a distant household connection on two of the three wet-weather events: event geometric means 2.1 and 3.2 MPN/100 mL (geometric mean across all three wet events 1.0). The authors discussed intermittent service and insufficient disinfectant residual as possible contributors; the actual route of intrusion was not established. Non-detect cannot mean zero or absence of all pathogens. One outlet sample is not an endpoint or season-wide guarantee. No full chemical-hazard panel or present-day El Bordo measurements follow from this study. Source: [full paper, methods/results/discussion](https://pmc.ncbi.nlm.nih.gov/articles/PMC6159558/) and [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/30084345/). The numeric observations here are historical facts, not operating values, standards, design targets, or recommendations.

- **Simulations** test an equation or model under assumptions. 
- **Operational observations** such as turbidity and disinfection residual can signal problems but do not individually establish microbiological or chemical safety.
- **Field verification** considers locally selected hazards, representative sampling, competent laboratory records and units/reporting limits, source-to-delivery coverage, local requirements, and ongoing monitoring. A microbial indicator is not a complete pathogen assay or a chemical analysis.
- **Human review / independent surveillance** remains necessary. Evidence from one specific site or period cannot be silently transferred to another site or period.

WHO's [2024 small-supply guidelines](https://www.who.int/publications/i/item/9789240088740) distinguish risk management, ongoing performance surveillance and water quality verification. The [sanitary inspection package](https://www.who.int/publications/i/item/9789240089006/) supports local hazard review, not a universal engineering blueprint. Consult the [2026 comprehensive updated WHO guidelines](https://www.who.int/publications/i/item/9789240121225) and applicable Guatemalan requirements through qualified local professionals. WHO documents are linked rather than copied; upstream attribution/reuse conditions apply independently of any future project license.

## Sourceware delivered

- `evidence_matrix.json`: machine-readable sources, six upstream file fingerprints, narrowly scoped historical field observations, explicitly unknown El Bordo inputs; no claim of transferability.
- `site_bundle.json`: empty, real-site **unverified** dossier. Existing assets are principal reports in the matrix, not verified design facts.
- `field_gate.py`: original Python standard-library structure checker. It does not authenticate people, labs, measurements, signatures, report contents, timestamps, or standards. It does not evaluate contaminant limits. A correctly formatted hash is only a string, not verification that a report was actually retrieved. It identifies missing or adverse evidence; even fabricated but complete real-like metadata can only request independent review. External approval, professional judgment and independent verification are separate from this code. No automatic release.
- `test_field_gate.py`: 29 synthetic test cases, including negative tests for simulated-only/operational-only support, absent chemical/endpoint coverage, wrong site/plan, stale/replayed data structure, adverse results and non-detect misuse, unqualified reviewer and unauthorized potability/operation override. The synthetic reporting values in the tests are arbitrary and not clinical or engineering settings. A sample ID here denotes a unique evidence record; actual sample IDs/report linkage belong in the external dossier.
- `receipt.json`: test result, baseline HOLD reasons and exact file fingerprints.

From this directory (Python 3.12, no external dependencies):

```sh
python test_field_gate.py --receipt
python field_gate.py site_bundle.json
```

First command reports **29/29 tests** and writes receipt. Second command returns exit code 2 because actual site evidence is missing; this is expected. A syntactically complete synthetic fixture returns `TEST_ONLY_STRUCTURE_COMPLETE`; a syntactically complete real-site bundle returns `STRUCTURE_COMPLETE_AWAIT_INDEPENDENT_REVIEW`, never a safety determination. Both return `authority_granted: none`, `potability: unverified`, `operation_authorized: false`; any missing key gates produce HOLD. The E. coli label guard normalizes common punctuation, Unicode width variants and parenthetical-unit aliases, but is not an analyte ontology and cannot identify every pathogen or classify results for real regulatory use. This prototype is deliberately not a regulator-approved or authenticated water-safety platform.

**Remaining gaps:** actual source, layout, hazards, local criteria and qualified sampling plan unknown; no End-to-end model or physical measurement; no field calibration/surveillance/maintenance record; no lab or public-health decision. No doses or treatment settings or compliance claim. Stop if asked to turn this checklist into automatic drinking-water or equipment authority.
