# Integration · what's actually wired together?

**Pinned source:** [AguaClara-Reach/aguaclara at 9bfaaa4](https://github.com/AguaClara-Reach/aguaclara/tree/9bfaaa4e33550382e060ff0e467d9794faea76c8), MIT. We ran its published Python code unchanged in a local Python 3.12.16 environment. This is a source/software study, not a study of a built plant in Zacapa.

## A positive test can reproduce a negative finding

The upstream [Plant class](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/plant.py) composes the entrance/flocculation assembly and sedimentor. The observed entrance assembly has EntranceTank, Flocculator and LFOM; sedimentation has SedimentationTank and SedimentationChannel. CDC and Filter are separate classes, not default Plant subcomponents. The [Filter class](https://github.com/AguaClara-Reach/aguaclara/blob/9bfaaa4e33550382e060ff0e467d9794faea76c8/aguaclara/design/filter.py) properties `n_tanks` and `flow_rate_per_tank` both raise a Pint dimensionality exception in the default instance. Source review also shows a property being invoked as a callable. No operational values are included or recommended. **HOLD integrated plant**; no changes to AguaClara upstream.

`inspect_plant.py` checks only structure and observed exception types. Seven of seven findings reproduced; those passes are not functional approval. `plant-receipt.json` records exact imported file hashes and findings.

## Existing upstream tests

**449 existing upstream tests + 263 subtests passed (0 failures, 3 warnings).** This was a selected local run, not all tests. Two files excluded to avoid CAD or network-dependent data access: `tests/core/test_onshape_parser.py` and `tests/research/test_ProCoDA_Parser.py`. `upstream-suite-receipt.json` records summaries from the actual pytest report. Existing test assertions are not independent physical evidence. A passing suite does not cover missing Filter/CDC composition, potability or field suitability. It was performed using pytest 9.2.0 and the prepared pinned source with runtime versions specified in Benchmark 01.

From a separately prepared exact upstream checkout and temporary Python environment:

```sh
python -m pytest -p no:cacheprovider -q tests --ignore=tests/core/test_onshape_parser.py --ignore=tests/research/test_ProCoDA_Parser.py --junitxml=upstream-suite.xml
```

No water sample, local measurements, system connection, chemical operation, purchase or commissioning has occurred. Cite the upstream authors and retain their license on any future derived code.
