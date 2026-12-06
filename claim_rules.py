"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalise_vendor(vendor: str) -> str:
    """Strip outer spaces, collapse internal runs of spaces to one, lower-case."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # ------------------------------------------------------------------
    # Step 1 — Parse the claim's expense_date to a datetime.date object.
    # String comparison of dates is unreliable; we always use real date
    # arithmetic so that "30 days" means exactly 30 calendar days.
    # ------------------------------------------------------------------
    claim_date = None
    date_parse_error = False
    try:
        claim_date = date.fromisoformat(claim["expense_date"])
    except (ValueError, TypeError):
        date_parse_error = True

    # ------------------------------------------------------------------
    # Step 2 — Look up the meal limit for this employee's grade.
    # We use .get() so that an unknown grade (or empty string) returns
    # None instead of raising a KeyError. None → FIN-001 fails.
    # ------------------------------------------------------------------
    grade = (claim.get("grade") or "").strip()
    limit = rules["meal_limit"].get(grade)  # float or None

    # ------------------------------------------------------------------
    # Step 3 — Build the duplicate set once from earlier_claims.
    # Iterating once and storing (normalised_vendor, date) pairs in a set
    # means every FIN-008 lookup later is O(1), however many past claims
    # the employee has.
    # ------------------------------------------------------------------
    seen: set[tuple[str, date]] = set()
    for ec in earlier_claims:
        try:
            ec_date = date.fromisoformat(ec["expense_date"])
        except (ValueError, TypeError):
            continue  # malformed earlier date — can't match against it
        seen.add((_normalise_vendor(ec["vendor"]), ec_date))

    # ------------------------------------------------------------------
    # Step 4 — FIN-001: Meal limit by grade.
    # Positive-evidence rule: we only approve when we know the limit AND
    # the amount is at or below it. Any doubt goes to manager_review.
    # ------------------------------------------------------------------
    amount = float(claim["amount"])
    if limit is None:
        fin001_passed = False
        fin001_checked = f"grade '{grade}' has no limit on the rule card"
    else:
        fin001_passed = amount <= limit
        fin001_checked = (
            f"₹{amount:g} against the grade-{grade} limit of ₹{limit:g}"
        )

    # ------------------------------------------------------------------
    # Step 5 — FIN-003: Deadline (30 calendar days).
    # We subtract date objects to get an exact integer number of days.
    # An unparseable date cannot be confirmed as within the deadline, so
    # it fails (not clearly fine → manager_review path, or refused if
    # it also hits FIN-008, but priority is handled in Step 8).
    # ------------------------------------------------------------------
    max_age = rules["max_age_days"]
    if date_parse_error:
        fin003_passed = False
        fin003_checked = f"expense_date '{claim['expense_date']}' could not be parsed as a date"
    else:
        age = (today - claim_date).days
        fin003_passed = age <= max_age
        fin003_checked = (
            f"{claim['expense_date']} is {age} days before {today} (limit {max_age})"
        )

    # ------------------------------------------------------------------
    # Step 6 — FIN-008: Duplicate detection.
    # One set lookup using the normalised vendor and the parsed date.
    # ------------------------------------------------------------------
    normalised_incoming = _normalise_vendor(claim["vendor"])
    if date_parse_error:
        # Can't form a valid key; treat as not a duplicate (we can't
        # confirm it is one, and FIN-003 already catches the bad date).
        fin008_passed = True
        fin008_checked = (
            f"vendor '{claim['vendor']}', date '{claim['expense_date']}' "
            f"(date could not be parsed; duplicate check skipped)"
        )
    else:
        fin008_passed = (normalised_incoming, claim_date) not in seen
        fin008_checked = f"vendor '{claim['vendor']}', date {claim['expense_date']}"

    # ------------------------------------------------------------------
    # Step 7 — Assemble the checks list.
    # Always exactly three entries in this order. The tests assert this.
    # ------------------------------------------------------------------
    checks = [
        {
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": fin001_checked,
            "passed": fin001_passed,
        },
        {
            "rule_id": "FIN-003",
            "name": "Deadline",
            "checked": fin003_checked,
            "passed": fin003_passed,
        },
        {
            "rule_id": "FIN-008",
            "name": "Duplicate",
            "checked": fin008_checked,
            "passed": fin008_passed,
        },
    ]

    # ------------------------------------------------------------------
    # Step 8 — Apply priority and return.
    # Priority: FIN-008 refused > FIN-003 refused > FIN-001 manager_review
    # > approved. Only a claim that passes every single check is approved;
    # anything else goes to a person or is outright refused.
    # ------------------------------------------------------------------
    if not fin008_passed:
        decision, decided_by = "refused", "FIN-008"
    elif not fin003_passed:
        decision, decided_by = "refused", "FIN-003"
    elif not fin001_passed:
        decision, decided_by = "manager_review", ""
    else:
        decision, decided_by = "approved", "AUTO-001"

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
