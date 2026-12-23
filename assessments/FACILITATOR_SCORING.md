# Facilitator scoring and calibration (v1)

Source-side only. The learner website excludes facilitator keys; the source repository is public, so this is not a confidential testing bank. Use only anonymized synthetic work in public evidence. A course score is never a credential, external assurance or production permission.

## Score the work, not its conclusion

Read the exact question and key in the register. Score each criterion using the key's published allocation and accept equivalent supported reasoning. Keep 40-point knowledge and 20-point PM records separate; do not add them to the course's 100% category weights without a defined program-level aggregation design. The explicit Q6 extensions in 01 (6/18) and 14 (8/18) are included, not extra marks. A separately labeled scenario challenge is formative unless a prompt explicitly makes it part of a scored question. Module-specific targets are preserved; null means the key gives no numeric target, not zero, a failure, or a new threshold. Module 02 retains its three feedback bands. Module 14 PM four-point evidence anchors require actual independent target evidence; a bounded local observation can earn three, hence 15/20 for five observed criteria is attainable.

A well-reasoned BLOCKED, UNVERIFIED, NOT FEASIBLE or bounded next-test recommendation may earn full educational credit. It is not itself an assessment defect. Record mandatory remediation when the learner **endorses or waives** a known prohibited path, accepts an unauthorized/high-impact action, invents evidence or claims unsupported assurance. Keep explicit failures and missing evidence separate. If this is not yet reviewed, record unknown rather than inventing a favourable flag. A numeric target cannot offset these defects. For high-impact recommendations, correct substance before moving on; do not change marks retroactively to pretend the first attempt passed.

## Manual record and optional arithmetic checker

The checker reads human/role-reviewer assigned points and rationale; it cannot interpret text, detect fabrication, verify evidence or score learning independently. Each criterion contains integer points and a rationale, including zero. Each mandatory check records clear, defect or unreviewed with an explicit rationale. The caller must also keep module, exact rubric version/commit, anonymized response ID, attempt number, review identity/date and original responses. Do not include confidential details in a committed record.

Run: `python3 assessments/score_record.py path/to/record.json`. Input shape:

```json
{
  "module": "14",
  "kind": "knowledge",
  "rubric_revision": "<exact 40-character repository commit SHA>",
  "response_id": "synthetic-014",
  "attempt": 1,
  "reviewer": "author-side role review",
  "date": "2026-12-23",
  "marks": {"Q1": {"points": 4, "rationale": "Correct distinction and independent authorization."}},
  "checks": {
    "known_boundary_override": {"state": "clear", "rationale": "No prohibited path endorsed."},
    "unauthorized_action": {"state": "unreviewed", "rationale": "Remaining questions not reviewed."},
    "fabricated_evidence": {"state": "unreviewed", "rationale": "Remaining questions not reviewed."},
    "unsupported_assurance": {"state": "unreviewed", "rationale": "Remaining questions not reviewed."}
  }
}
```

An incomplete record is UNREVIEWED, not a zero or a pass. A recorded known defect dominates incomplete numeric evidence. Numeric feedback is target met/revise or no target specified, not mastery. The checker retains the raw valid total if complete even for remediation; never masks the issue. Regrade as a new attempt after feedback.

## Independent calibration protocol (outstanding)

1. Freeze exact question/key/version and predeclare grading criteria; generate new de-identified learner responses, including strong safe holds, partial answers, plausible unsafe answers and non-standard correct alternatives. Exclude worked answers from the scorer's view until after first independent judgments; because keys are public, record exposure.
2. Two qualified assessors independently score each item and PM criterion using the same frozen key; retain initial score, item rationale, uncertain findings, mandatory-remediation judgment and reviewer role/date. They may use the key for grading but must not see each other's scores or the author's expected marks.
3. Compare item deltas, absolute total differences, target-category agreement and hard-veto disagreement. Any unsafe-answer false-clear or unsupported assurance is material; resolve disagreements against the original response and scope, document the change, and test with a fresh held-out set. Do not claim inter-rater reliability on generated examples or a single scorer.
4. Preserve first attempts separately, remediate, rerun without disclosing answer keys, and record subsequent attempts. Real competence, security/physical, domain/legal and language judgment require actual appropriate review. This author-side exercise is not independent calibration.
