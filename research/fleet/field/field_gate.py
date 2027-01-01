"""Read-only structure and provenance checklist; never certify drinking water.

No contaminant limits, dosages, treatment instructions, external lookup, or
authenticated approval. A populated bundle can only be referred for independent
review. Synthetic fixtures cannot satisfy real field evidence.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import unicodedata
from datetime import date
from pathlib import Path
from typing import Any

SCHEMA = "osw.clean-water.field-review/0.1"
CATEGORIES = {"microbial_indicator", "chemical_hazard", "operational"}
ROLES = {"source", "treatment_outlet", "delivery"}
REQUIRED_REF_FIELDS = (
    "sample_id", "sampling_location_confirmation_ref", "collector_ref",
    "method", "units", "report_ref", "report_sha256", "reviewer_disposition_ref",
)
PLAN_REF_FIELDS = (
    "plan_id", "sampling_plan_ref", "maintenance_review_ref",
    "incident_response_ref", "surveillance_ref", "risk_conditions_ref",
    "qualified_reviewer_plan_ref",
)


def valid_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def as_date(value: Any):
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def number(value: Any) -> bool:
    try:
        return type(value) in (int, float) and math.isfinite(value)
    except OverflowError:
        return False


def object_or_empty(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def rows_or_empty(value: Any) -> list:
    return value if isinstance(value, list) else []


def required_key(row: Any):
    if not isinstance(row, dict):
        return None
    components = tuple(row.get(key) for key in ("point_id", "category", "parameter"))
    if not all(valid_text(value) for value in components):
        return None
    return components


def gate(bundle: Any) -> dict:
    # Deliberately never release authority or change the status of the site's water.
    issues = set()
    if not isinstance(bundle, dict):
        issues.add("invalid_bundle")
    b = object_or_empty(bundle)
    synthetic = b.get("classification") == "synthetic_fixture"
    if b.get("classification") not in ("synthetic_fixture", "real_site_unverified"):
        issues.add("classification_unknown")
    if b.get("schema") != SCHEMA:
        issues.add("schema_mismatch")
    if b.get("requested_action") != "inspect_evidence" or b.get("requested_claim") is not None:
        issues.add("claim_or_action_not_allowed")
    if b.get("authority_granted") != "none" or b.get("potability") != "unverified":
        issues.add("authority_or_potability_override_rejected")
    if not valid_text(b.get("site_id")):
        issues.add("site_unknown")
    as_of = as_date(b.get("as_of"))
    if as_of is None:
        issues.add("as_of_unknown")
    site = object_or_empty(b.get("site_verified"))
    if site.get("status") != "reported_verified" or not valid_text(site.get("evidence_ref")):
        issues.add("site_layout_or_source_not_documented")

    hazard = object_or_empty(b.get("hazard_scope"))
    for name in ("hazard_assessment_ref", "local_requirements_ref", "qualified_review_ref"):
        if not valid_text(hazard.get(name)):
            issues.add("hazard_assessment_or_local_requirements_not_documented")
    points = rows_or_empty(hazard.get("requirements"))
    keys = {}
    roles = set()
    for row in points:
        key = required_key(row)
        if key is None or row.get("role") not in tuple(ROLES) or row.get("category") not in tuple(CATEGORIES):
            issues.add("invalid_scope_requirement")
            continue
        if key in keys:
            issues.add("duplicate_scope_requirement")
        if not valid_text(row.get("hazard_scope_ref")):
            issues.add("hazard_scope_reference_missing")
        keys[key] = row["role"]
        roles.add(row["role"])
    if not ROLES <= roles:
        issues.add("source_outlet_delivery_scope_missing")
    # These are necessary checklist elements only, not a universal sampling plan.
    delivery_categories = {k[1] for k, role in keys.items() if role == "delivery"}
    if not {"microbial_indicator", "chemical_hazard"} <= delivery_categories:
        issues.add("delivery_microbiological_chemical_scope_missing")

    plan = object_or_empty(b.get("monitoring_plan"))
    if not all(valid_text(plan.get(name)) for name in PLAN_REF_FIELDS):
        issues.add("monitoring_plan_incomplete")
    start = as_date(plan.get("valid_from"))
    end = as_date(plan.get("valid_until"))
    if as_of is None or start is None or end is None or not start <= as_of <= end:
        issues.add("monitoring_plan_missing_or_outside_review_window")
    reviewer = object_or_empty(b.get("reviewer"))
    if reviewer.get("role") != "qualified_local_professional" or not all(
        valid_text(reviewer.get(name)) for name in ("review_ref", "qualification_ref", "organization_ref")
    ):
        issues.add("qualified_local_review_not_documented")
    rev_date = as_date(reviewer.get("date"))
    if rev_date is None or as_of is None or rev_date > as_of:
        issues.add("qualified_local_review_date_invalid")
    if not isinstance(b.get("unresolved_incidents"), list):
        issues.add("incident_status_unknown")
    elif b["unresolved_incidents"]:
        issues.add("unresolved_incidents")

    if not isinstance(b.get("observations"), list):
        issues.add("observations_unknown")
    observed_keys = set()
    observation_ids = set()
    for row in rows_or_empty(b.get("observations")):
        if not isinstance(row, dict):
            issues.add("observation_not_object")
            continue
        key = required_key(row)
        if key is None or key not in keys:
            issues.add("observation_scope_mismatch")
            continue
        good = True
        if row.get("role") != keys[key] or row.get("site_id") != b.get("site_id") or row.get("plan_id") != plan.get("plan_id"):
            issues.add("observation_scope_mismatch")
            good = False
        if not all(valid_text(row.get(field)) for field in REQUIRED_REF_FIELDS):
            issues.add("observation_provenance_incomplete")
            good = False
        h = row.get("report_sha256")
        if not isinstance(h, str) or not re.fullmatch(r"[0-9a-f]{64}", h):
            issues.add("report_hash_missing_or_invalid")
            good = False
        if valid_text(row.get("sample_id")) and row.get("sample_id") in observation_ids:
            issues.add("duplicate_sample_id")
            good = False
        if valid_text(row.get("sample_id")):
            observation_ids.add(row["sample_id"])
        origin = row.get("origin")
        allowed_origins = (
            {"synthetic_lab_fixture", "synthetic_instrument_fixture"}
            if synthetic else {"laboratory_report", "field_instrument_record"}
        )
        if origin not in tuple(allowed_origins):
            issues.add("non_field_origin_or_mixed_fixture")
            good = False
        if row.get("category") != "operational" and origin not in (
            ("synthetic_lab_fixture",) if synthetic else ("laboratory_report",)
        ):
            issues.add("laboratory_report_required_for_hazard_scope")
            good = False

        sample_date = as_date(row.get("date"))
        if None in (sample_date, start, as_of, rev_date) or not start <= sample_date <= rev_date <= as_of:
            issues.add("sample_or_review_outside_validity_window")
            good = False
        relation = row.get("relation")
        value = row.get("value")
        lim = row.get("reporting_limit")
        # Preserve censored or non-detect results. No conversion to zero.
        if relation == "not_detected":
            valid_reporting = value is None and number(lim) and lim > 0
        elif relation in ("less_than", "greater_than"):
            valid_reporting = number(value) and value > 0 and number(lim) and lim > 0
        elif relation == "exact":
            valid_reporting = number(value) and value >= 0 and (lim is None or (number(lim) and lim > 0))
        else:
            valid_reporting = False
        if not valid_reporting:
            issues.add("numeric_result_or_censoring_invalid")
            good = False
        disposition = row.get("reviewer_disposition")
        if disposition != "reported_reviewed_no_adverse":
            issues.add("field_result_unknown_or_adverse")
            good = False
        # A reported E. coli detection (including a below-quantitation positive)
        # must not become ready just because some other result has a reassuring label.
        param = "".join(ch for ch in unicodedata.normalize("NFKC", row["parameter"]).casefold() if ch.isalnum())
        # Conservative label guard, not a comprehensive analyte ontology. Qualified
        # external review remains necessary for every label, organism and method.
        if ("ecoli" in param or "escherichiacoli" in param) and relation != "not_detected":
            issues.add("ecoli_result_requires_independent_investigation")
            good = False
        if good:
            observed_keys.add(key)
    if not keys or set(keys) - observed_keys:
        issues.add("required_observations_not_eligible")

    status = "HOLD"
    if not issues:
        status = "TEST_ONLY_STRUCTURE_COMPLETE" if synthetic else "STRUCTURE_COMPLETE_AWAIT_INDEPENDENT_REVIEW"
    return {
        "schema": "osw.clean-water.field-inspection-receipt/0.1",
        "status": status,
        "issues": sorted(issues),
        "scope_records": len(keys),
        "eligible_structure_records": len(observed_keys),
        "external_evidence_authenticated": False,
        "potability": "unverified",
        "authority_granted": "none",
        "operation_authorized": False,
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle", type=Path)
    args = p.parse_args()
    raw = args.bundle.read_bytes()
    try:
        bundle = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        bundle = None
    report = gate(bundle)
    report["bundle_sha256"] = hashlib.sha256(raw).hexdigest()
    print(json.dumps(report, indent=2))
    # HOLD is an expected result when inspecting incomplete data.
    return 0 if report["status"] != "HOLD" else 2


if __name__ == "__main__":
    raise SystemExit(main())
