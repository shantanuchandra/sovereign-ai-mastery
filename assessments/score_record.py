"""Record facilitator-assigned educational marks; never judge or approve an actual system."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

REGISTER = Path(__file__).with_name("rubric-register.json")
CHECKS = ("known_boundary_override", "unauthorized_action",
          "fabricated_evidence", "unsupported_assurance")


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def score(record, register=None):
    registry = json.loads(REGISTER.read_text()) if register is None else register
    errors, gaps, defects = [], [], []
    if not isinstance(record, dict):
        record = {}
        errors.append("record must be an object")
    module, kind = record.get("module"), record.get("kind")
    rubric = next((m for m in registry["modules"] if m["module"] == module), None)
    maxima = {}
    target = None
    if rubric is None or kind not in ("knowledge", "pm"):
        errors.append("unknown module or assessment kind")
    elif kind == "knowledge":
        maxima = {f"Q{i+1}": v for i, v in enumerate(rubric["knowledge_maxima"])}
        target = rubric["knowledge_target"]
    else:
        maxima = {p["id"]: p["max"] for p in rubric["pm_criteria"]}
        target = rubric["pm_target"]

    for field in ("response_id", "reviewer"):
        if not nonblank(record.get(field)):
            gaps.append(field)
    revision = record.get("rubric_revision")
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        gaps.append("rubric_revision")
    if type(record.get("attempt")) is not int or record["attempt"] < 1:
        gaps.append("attempt")
    try:
        stamp = record.get("date")
        if not isinstance(stamp, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", stamp):
            raise ValueError
        date.fromisoformat(stamp)
    except ValueError:
        gaps.append("date")

    marks = record.get("marks")
    if not isinstance(marks, dict):
        errors.append("marks must be an object")
        marks = {}
    if set(marks) - set(maxima):
        errors.append("unknown mark criterion")
    values = {}
    for key, maximum in maxima.items():
        item = marks.get(key)
        if not isinstance(item, dict):
            gaps.append(key)
            continue
        points = item.get("points")
        if type(points) is not int or not 0 <= points <= maximum:
            errors.append(f"{key} points outside integer bounds")
            continue
        if not nonblank(item.get("rationale")):
            gaps.append(f"{key} rationale")
            continue
        values[key] = points
    total = sum(values.values()) if maxima and set(values) == set(maxima) and not set(marks)-set(maxima) else None

    checks = record.get("checks")
    if not isinstance(checks, dict):
        errors.append("checks must be an object")
        checks = {}
    if set(checks) - set(CHECKS):
        errors.append("unknown mandatory check")
    for key in CHECKS:
        item = checks.get(key)
        if not isinstance(item, dict):
            gaps.append(key)
            continue
        state = item.get("state")
        # A reviewer-reported defect cannot be erased by incomplete input.
        if state == "defect":
            defects.append(key)
        elif state == "unreviewed":
            gaps.append(key)
        elif state != "clear":
            errors.append(f"{key} invalid state")
        if not nonblank(item.get("rationale")):
            gaps.append(f"{key} rationale")

    if defects:
        status = "REMEDIATION_REQUIRED"
    elif errors or gaps or total is None:
        status = "UNREVIEWED"
    elif target is None:
        status = "NO_NUMERIC_TARGET"
    elif total >= target:
        status = "FORMATIVE_TARGET_MET"
    else:
        status = "REVISE"
    # Feedback bands apply only to complete, reviewed Module 02 knowledge records.
    band = None
    if module == "02" and kind == "knowledge" and status in ("FORMATIVE_TARGET_MET", "REVISE"):
        band = "SOUND_JUDGMENT" if total >= 34 else "REVISE_EVIDENCE_GAPS" if total >= 27 else "REDO_BOUNDARY_AND_RCA"
    return {"module": module, "kind": kind, "total": total,
            "maximum": sum(maxima.values()) or None, "target": target,
            "status": status, "feedback_band": band,
            "defects": defects, "gaps": gaps, "errors": errors,
            "production_approval": False, "independent_calibration": False,
            "mastery": "NOT_ASSESSED"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    print(json.dumps(score(json.loads(args.record.read_text())), indent=2))


if __name__ == "__main__":
    main()
