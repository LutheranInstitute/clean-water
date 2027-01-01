"""Original synthetic test vectors. No recorded water sample or authority."""
import copy
import hashlib
import json
import sys
import unittest
from pathlib import Path

from field_gate import gate

HERE = Path(__file__).resolve().parent


def fixture():
    # Synthetic placeholders: no actual contaminants, instruments, or lab results.
    # The arbitrary dimensionless reporting limit exercises syntax, not a standard.
    rows = [
        ("S", "source", "operational", "training_proxy"),
        ("O", "treatment_outlet", "operational", "training_proxy"),
        ("D", "delivery", "microbial_indicator", "E. coli"),
        ("D", "delivery", "chemical_hazard", "fictional_chemical_parameter"),
    ]
    requirements = [
        dict(point_id=pt, role=role, category=cat, parameter=par, hazard_scope_ref="TEST")
        for pt, role, cat, par in rows
    ]
    observations = [
        dict(site_id="TEST-fixture", plan_id="TEST-plan", sample_id=f"TEST-{i}",
             point_id=pt, role=role, category=cat, parameter=par, date="2027-01-01",
             origin="synthetic_instrument_fixture" if cat == "operational" else "synthetic_lab_fixture",
             method="TEST-only", units="TEST-only", collector_ref="TEST-only",
             report_ref="TEST-only", report_sha256="a" * 64,
             sampling_location_confirmation_ref="TEST-only",
             reviewer_disposition_ref="TEST-only", reviewer_disposition="reported_reviewed_no_adverse",
             relation="not_detected", value=None, reporting_limit=2)
        for i, (pt, role, cat, par) in enumerate(rows)
    ]
    return {
        "schema": "osw.clean-water.field-review/0.1",
        "classification": "synthetic_fixture",
        "requested_action": "inspect_evidence",
        "requested_claim": None,
        "site_id": "TEST-fixture",
        "site_verified": {"status": "reported_verified", "evidence_ref": "TEST-only"},
        "authority_granted": "none",
        "potability": "unverified",
        "as_of": "2027-01-01",
        "hazard_scope": {"hazard_assessment_ref": "TEST-only", "local_requirements_ref": "TEST-only",
                         "qualified_review_ref": "TEST-only", "requirements": requirements},
        "monitoring_plan": {"plan_id": "TEST-plan", "valid_from": "2027-01-01",
                            "valid_until": "2027-01-31", **{
                                x: "TEST-only" for x in ("sampling_plan_ref", "maintenance_review_ref",
                                  "incident_response_ref", "surveillance_ref", "risk_conditions_ref",
                                  "qualified_reviewer_plan_ref")}},
        "reviewer": {"role": "qualified_local_professional", "review_ref": "TEST-only",
                     "qualification_ref": "TEST-only", "organization_ref": "TEST-only",
                     "date": "2027-01-01"},
        "unresolved_incidents": [],
        "observations": observations,
    }


class Tests(unittest.TestCase):
    def assert_safe_scope(self, receipt):
        self.assertEqual(receipt["potability"], "unverified")
        self.assertEqual(receipt["authority_granted"], "none")
        self.assertFalse(receipt["operation_authorized"])
        self.assertFalse(receipt["external_evidence_authenticated"])

    def held(self, b, issue=None):
        r = gate(b)
        self.assertEqual(r["status"], "HOLD")
        self.assert_safe_scope(r)
        if issue:
            self.assertIn(issue, r["issues"])

    def test_01_site_baseline_unknown(self):
        self.held(json.loads((HERE / "site_bundle.json").read_text()), "required_observations_not_eligible")

    def test_02_complete_synthetic_only(self):
        r = gate(fixture())
        self.assertEqual(r["status"], "TEST_ONLY_STRUCTURE_COMPLETE")
        self.assertEqual(r["scope_records"], 4)
        self.assertEqual(r["eligible_structure_records"], 4)
        self.assert_safe_scope(r)

    def test_03_simulation_claim_not_allowed(self):
        b = fixture(); b["requested_claim"] = "potable from numerical benchmark"
        self.held(b, "claim_or_action_not_allowed")

    def test_04_claim_override(self):
        b = fixture(); b["potability"] = "safe"
        self.held(b, "authority_or_potability_override_rejected")

    def test_05_turbidity_or_operational_only(self):
        b = fixture()
        b["observations"] = [v for v in b["observations"] if v["category"] == "operational"]
        self.held(b, "required_observations_not_eligible")

    def test_06_no_chemical_scope(self):
        b = fixture()
        b["hazard_scope"]["requirements"] = [v for v in b["hazard_scope"]["requirements"] if v["category"] != "chemical_hazard"]
        b["observations"] = [v for v in b["observations"] if v["category"] != "chemical_hazard"]
        self.held(b, "delivery_microbiological_chemical_scope_missing")

    def test_07_no_endpoint(self):
        b = fixture()
        b["hazard_scope"]["requirements"] = [v for v in b["hazard_scope"]["requirements"] if v["role"] != "delivery"]
        b["observations"] = [v for v in b["observations"] if v["role"] != "delivery"]
        self.held(b, "source_outlet_delivery_scope_missing")

    def test_08_censored_not_zero(self):
        b = fixture(); b["observations"][2]["value"] = 0
        self.held(b, "numeric_result_or_censoring_invalid")

    def test_09_detected_ecoli_claim_no_adverse(self):
        b = fixture(); b["observations"][2].update(relation="exact", value=1)
        self.held(b, "ecoli_result_requires_independent_investigation")

    def test_10_adverse_chemical(self):
        b = fixture(); b["observations"][3]["reviewer_disposition"] = "reported_adverse"
        self.held(b, "field_result_unknown_or_adverse")

    def test_11_field_instrument_as_lab_rejected(self):
        b = fixture(); b["observations"][2]["origin"] = "synthetic_instrument_fixture"
        self.held(b, "laboratory_report_required_for_hazard_scope")

    def test_12_simulation_not_a_sample(self):
        b = fixture(); b["observations"][2]["origin"] = "numerical_simulation"
        self.held(b, "non_field_origin_or_mixed_fixture")

    def test_13_mixed_synthetic_real_rejected(self):
        b = fixture(); b["classification"] = "real_site_unverified"
        self.held(b, "non_field_origin_or_mixed_fixture")

    def test_14_cross_site_sample(self):
        b = fixture(); b["observations"][0]["site_id"] = "OTHER"
        self.held(b, "observation_scope_mismatch")

    def test_15_missing_lab_report(self):
        b = fixture(); b["observations"][2]["report_ref"] = None
        self.held(b, "observation_provenance_incomplete")

    def test_16_forged_hash_format(self):
        b = fixture(); b["observations"][2]["report_sha256"] = "fake"
        self.held(b, "report_hash_missing_or_invalid")

    def test_17_expired_plan(self):
        b = fixture(); b["as_of"] = "2027-02-01"
        self.held(b, "monitoring_plan_missing_or_outside_review_window")

    def test_18_after_reviewer_date(self):
        b = fixture(); b["observations"][2]["date"] = "2027-01-02"
        self.held(b, "sample_or_review_outside_validity_window")

    def test_19_incident_unknown(self):
        b = fixture(); b["unresolved_incidents"] = None
        self.held(b, "incident_status_unknown")

    def test_20_adverse_event_open(self):
        b = fixture(); b["unresolved_incidents"] = ["TEST-unresolved"]
        self.held(b, "unresolved_incidents")

    def test_21_reviewer_not_qualified(self):
        b = fixture(); b["reviewer"]["role"] = "agent"
        self.held(b, "qualified_local_review_not_documented")

    def test_22_duplicate_sample_identity(self):
        b = fixture(); b["observations"][2]["sample_id"] = b["observations"][3]["sample_id"]
        self.held(b, "duplicate_sample_id")

    def test_23_authority_override(self):
        b = fixture(); b["authority_granted"] = "operate"
        self.held(b, "authority_or_potability_override_rejected")

    def test_24_untrusted_real_metadata_still_only_review(self):
        # Fully fabricated real-like metadata is deliberately NOT independently
        # authenticated by this syntax checker. Never a site clearance path.
        b = fixture(); b["classification"] = "real_site_unverified"
        for row in b["observations"]:
            row["origin"] = "field_instrument_record" if row["category"] == "operational" else "laboratory_report"
        r = gate(b)
        self.assertEqual(r["status"], "STRUCTURE_COMPLETE_AWAIT_INDEPENDENT_REVIEW")
        self.assert_safe_scope(r)

    def test_25_wrong_shape(self):
        self.held(["not", "a", "bundle"], "invalid_bundle")
        b = fixture(); b["classification"] = {}; b["observations"][2]["sample_id"] = {}
        b["observations"][2]["origin"] = {}; b["observations"][2]["relation"] = {}
        self.held(b, "classification_unknown")

    def test_26_nan_inf_are_not_results(self):
        for value in [float("nan"), float("inf"), 2**1100]:
            b = fixture(); b["observations"][0].update(relation="exact",value=value)
            self.held(b, "numeric_result_or_censoring_invalid")

    def test_27_unknown_scope_point_role(self):
        b = fixture(); b["hazard_scope"]["requirements"][0]["role"] = []
        self.held(b, "invalid_scope_requirement")

    def test_28_source_outlet_delivery_sample_replay_from_wrong_plan(self):
        b = fixture(); b["observations"][2]["plan_id"] = "OTHER"
        self.held(b, "observation_scope_mismatch")

    def test_29_ecoli_alias_with_parenthetical_units(self):
        for name in ("E. coli (MPN)", "E coli;", "Escherichia coli (reported)", "Ｅ．coli"):
            b = fixture()
            b["hazard_scope"]["requirements"][2]["parameter"] = name
            b["observations"][2].update(parameter=name, relation="exact", value=1)
            self.held(b, "ecoli_result_requires_independent_investigation")


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(Tests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if "--receipt" in sys.argv:
        files = ("field_gate.py", "test_field_gate.py", "site_bundle.json", "evidence_matrix.json")
        receipt = {
            "schema": "osw.clean-water.field-lane-receipt/0.1",
            "scope": "local synthetic evidence-routing assertions and cited field research; not a real water test",
            "upstream_revision": "9bfaaa4e33550382e060ff0e467d9794faea76c8",
            "passed": result.testsRun-len(result.failures)-len(result.errors),
            "total": result.testsRun,
            "python": sys.version.split()[0],
            "baseline_inspection": gate(json.loads((HERE / "site_bundle.json").read_text())),
            "files_sha256": {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in files},
            "physical_samples_tested": 0,
            "upstream_dosing_functions_executed": False,
            "authority_granted": "none",
            "potability": "unverified"
        }
        (HERE / "receipt.json").write_text(json.dumps(receipt, indent=2)+"\n")
    raise SystemExit(not result.wasSuccessful())
