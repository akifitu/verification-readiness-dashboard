"""Validation and metrics logic for verification readiness reporting."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from typing import Any, Dict, Iterable, List, Mapping


VALID_STATUSES = {"planned", "in_work", "blocked", "closed"}
VALID_EVIDENCE_STATUSES = {"draft", "in_review", "approved"}
VALID_METHODS = {"analysis", "inspection", "demonstration", "test"}


@dataclass
class ReadinessResult:
    errors: List[str]
    warnings: List[str]
    summary: Dict[str, Any]
    subsystem_rows: List[Dict[str, str]]
    open_item_rows: List[Dict[str, str]]
    requirement_rows: List[Dict[str, str]]
    method_rows: List[Dict[str, str]]


def build_readiness_report(dataset: Mapping[str, List[dict]], today: date) -> ReadinessResult:
    """Validate the dataset and compute dashboard metrics."""
    errors: List[str] = []
    warnings: List[str] = []

    requirements = dataset["requirements"]
    verification_cases = dataset["verification_cases"]
    evidence_rows = dataset["evidence"]

    _check_duplicate_ids(requirements, "requirements", errors)
    _check_duplicate_ids(verification_cases, "verification_cases", errors)
    _check_duplicate_ids(evidence_rows, "evidence", errors)

    requirements_by_id = {row["id"]: row for row in requirements}
    evidence_by_id = {row["id"]: row for row in evidence_rows}
    cases_by_requirement: Dict[str, List[dict]] = defaultdict(list)

    for requirement in requirements:
        _validate_requirement(requirement, errors)

    for evidence in evidence_rows:
        _validate_evidence(evidence, errors)

    for case in verification_cases:
        _validate_case(case, requirements_by_id, evidence_by_id, errors)
        cases_by_requirement[case["requirement_id"]].append(case)

    for requirement_id, requirement in requirements_by_id.items():
        if not cases_by_requirement.get(requirement_id):
            errors.append(f"{requirement_id}: no verification cases are linked.")
        if requirement["status"] == "closed" and not any(case["status"] == "closed" for case in cases_by_requirement.get(requirement_id, [])):
            warnings.append(f"{requirement_id}: requirement is marked closed but no linked case is closed.")

    requirement_rows = _build_requirement_rows(requirements, cases_by_requirement, today)
    subsystem_rows = _build_subsystem_rows(requirement_rows)
    method_rows = _build_method_rows(verification_cases, today)
    open_item_rows = _build_open_item_rows(verification_cases, requirements_by_id, today)
    summary = _build_summary(requirement_rows, verification_cases, evidence_rows, open_item_rows)

    return ReadinessResult(
        errors=errors,
        warnings=warnings,
        summary=summary,
        subsystem_rows=subsystem_rows,
        open_item_rows=open_item_rows,
        requirement_rows=requirement_rows,
        method_rows=method_rows,
    )


def _check_duplicate_ids(rows: Iterable[dict], label: str, errors: List[str]) -> None:
    seen = set()
    for row in rows:
        row_id = row.get("id")
        if row_id in seen:
            errors.append(f"{label}: duplicate id '{row_id}' detected.")
        seen.add(row_id)


def _validate_requirement(requirement: dict, errors: List[str]) -> None:
    if requirement["status"] not in VALID_STATUSES:
        errors.append(f"{requirement['id']}: invalid requirement status '{requirement['status']}'.")

    methods = _split_methods(requirement["verification_methods"])
    if not methods:
        errors.append(f"{requirement['id']}: at least one verification method is required.")
    invalid_methods = [method for method in methods if method not in VALID_METHODS]
    if invalid_methods:
        errors.append(f"{requirement['id']}: invalid verification methods {', '.join(invalid_methods)}.")


def _validate_case(case: dict, requirements_by_id: Mapping[str, dict], evidence_by_id: Mapping[str, dict], errors: List[str]) -> None:
    if case["status"] not in VALID_STATUSES:
        errors.append(f"{case['id']}: invalid verification case status '{case['status']}'.")
    if case["method"] not in VALID_METHODS:
        errors.append(f"{case['id']}: invalid verification method '{case['method']}'.")

    requirement = requirements_by_id.get(case["requirement_id"])
    if requirement is None:
        errors.append(f"{case['id']}: linked requirement '{case['requirement_id']}' does not exist.")
        return

    if case["method"] not in _split_methods(requirement["verification_methods"]):
        errors.append(
            f"{case['id']}: method '{case['method']}' is not declared on requirement '{requirement['id']}'."
        )

    evidence_id = case["evidence_id"].strip()
    if case["status"] == "closed" and not evidence_id:
        errors.append(f"{case['id']}: closed verification case must reference evidence.")
    if evidence_id and evidence_id not in evidence_by_id:
        errors.append(f"{case['id']}: linked evidence '{evidence_id}' does not exist.")


def _validate_evidence(evidence: dict, errors: List[str]) -> None:
    if evidence["status"] not in VALID_EVIDENCE_STATUSES:
        errors.append(f"{evidence['id']}: invalid evidence status '{evidence['status']}'.")


def _build_requirement_rows(requirements: List[dict], cases_by_requirement: Mapping[str, List[dict]], today: date) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for requirement in requirements:
        linked_cases = cases_by_requirement.get(requirement["id"], [])
        overdue = "yes" if any(_is_overdue(case["due_date"], case["status"], today) for case in linked_cases) else "no"
        rows.append(
            {
                "id": requirement["id"],
                "title": requirement["title"],
                "subsystem": requirement["subsystem"],
                "priority": requirement["priority"],
                "status": requirement["status"],
                "owner": requirement["owner"],
                "due_date": requirement["due_date"],
                "verification_methods": requirement["verification_methods"],
                "case_count": str(len(linked_cases)),
                "overdue": overdue,
            }
        )
    return rows


def _build_subsystem_rows(requirement_rows: List[Dict[str, str]]) -> List[Dict[str, str]]:
    grouped: Dict[str, List[Dict[str, str]]] = defaultdict(list)
    for row in requirement_rows:
        grouped[row["subsystem"]].append(row)

    results: List[Dict[str, str]] = []
    for subsystem in sorted(grouped):
        rows = grouped[subsystem]
        total = len(rows)
        closed = sum(1 for row in rows if row["status"] == "closed")
        blocked = sum(1 for row in rows if row["status"] == "blocked")
        overdue = sum(1 for row in rows if row["overdue"] == "yes")
        readiness = round((closed / total) * 100, 1) if total else 0.0
        results.append(
            {
                "subsystem": subsystem,
                "total_requirements": str(total),
                "closed_requirements": str(closed),
                "blocked_requirements": str(blocked),
                "overdue_requirements": str(overdue),
                "readiness_percent": f"{readiness:.1f}",
            }
        )
    return results


def _build_method_rows(verification_cases: List[dict], today: date) -> List[Dict[str, str]]:
    grouped: Dict[str, List[dict]] = defaultdict(list)
    for case in verification_cases:
        grouped[case["method"]].append(case)

    rows: List[Dict[str, str]] = []
    for method in sorted(grouped):
        cases = grouped[method]
        total = len(cases)
        closed = sum(1 for case in cases if case["status"] == "closed")
        blocked = sum(1 for case in cases if case["status"] == "blocked")
        overdue = sum(1 for case in cases if _is_overdue(case["due_date"], case["status"], today))
        rows.append(
            {
                "method": method,
                "total_cases": str(total),
                "closed_cases": str(closed),
                "blocked_cases": str(blocked),
                "overdue_cases": str(overdue),
            }
        )
    return rows


def _build_open_item_rows(verification_cases: List[dict], requirements_by_id: Mapping[str, dict], today: date) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for case in verification_cases:
        if case["status"] == "closed":
            continue
        requirement = requirements_by_id[case["requirement_id"]]
        overdue = "yes" if _is_overdue(case["due_date"], case["status"], today) else "no"
        rows.append(
            {
                "case_id": case["id"],
                "requirement_id": case["requirement_id"],
                "requirement_title": requirement["title"],
                "subsystem": requirement["subsystem"],
                "method": case["method"],
                "status": case["status"],
                "owner": case["owner"],
                "due_date": case["due_date"],
                "overdue": overdue,
                "blocking_issue": case["blocking_issue"] or "None",
            }
        )
    rows.sort(key=lambda row: (row["status"] != "blocked", row["overdue"] != "yes", row["due_date"]))
    return rows


def _build_summary(
    requirement_rows: List[Dict[str, str]],
    verification_cases: List[dict],
    evidence_rows: List[dict],
    open_item_rows: List[Dict[str, str]],
) -> Dict[str, Any]:
    requirement_statuses = Counter(row["status"] for row in requirement_rows)
    evidence_statuses = Counter(row["status"] for row in evidence_rows)
    total_requirements = len(requirement_rows)
    closed_requirements = requirement_statuses["closed"]
    readiness = round((closed_requirements / total_requirements) * 100, 1) if total_requirements else 0.0
    blocked_cases = sum(1 for row in open_item_rows if row["status"] == "blocked")
    overdue_cases = sum(1 for row in open_item_rows if row["overdue"] == "yes")

    return {
        "total_requirements": total_requirements,
        "closed_requirements": closed_requirements,
        "in_work_requirements": requirement_statuses["in_work"],
        "blocked_requirements": requirement_statuses["blocked"],
        "planned_requirements": requirement_statuses["planned"],
        "readiness_percent": readiness,
        "total_cases": len(verification_cases),
        "blocked_cases": blocked_cases,
        "overdue_cases": overdue_cases,
        "total_evidence": len(evidence_rows),
        "approved_evidence": evidence_statuses["approved"],
        "in_review_evidence": evidence_statuses["in_review"],
        "draft_evidence": evidence_statuses["draft"],
        "open_item_count": len(open_item_rows),
    }


def _split_methods(value: str) -> List[str]:
    return [method.strip() for method in value.split(";") if method.strip()]


def _is_overdue(due_date_text: str, status: str, today: date) -> bool:
    return status != "closed" and date.fromisoformat(due_date_text) < today

