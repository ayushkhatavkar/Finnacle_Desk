# Requirements — Module 4: `decide_claim()`

## Goal

Fill in `decide_claim()` in `claim_rules.py` so that every claim filed through the desk
is decided by deterministic code — not by an AI model — using three rules from the
finance policy. This protects against receipts printed with text that tries to manipulate
an AI ("pre-approved", "pay now"). Code that checks numbers and dates cannot be talked
into anything.

---

## Functional requirements

### FR-1 — FIN-001 Meal limit by grade

The function looks up the employee's grade in `rules["meal_limit"]`.
If the grade is not found (including an empty string), or the amount exceeds the limit,
the FIN-001 check fails.

- A claim at or below the limit passes. A claim one rupee over fails.
- An unknown grade fails (can't confirm it's fine → manager review).

**How it will be tested:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

---

### FR-2 — FIN-003 Deadline (30 calendar days)

The function compares `today - expense_date` as `datetime.date` objects, never as strings.
An expense dated exactly 30 days ago passes. 31 days ago is refused with `decided_by = "FIN-003"`.

**How it will be tested:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

---

### FR-3 — FIN-008 Duplicate detection

Before the loop, the function builds a `set` of `(normalised_vendor, date_object)` pairs
from `earlier_claims` — once, not once per check. Normalisation is: strip outer spaces,
collapse internal runs of spaces to one, lower-case. Each check is a single `in` lookup.

If the incoming claim matches a pair in the set, it is refused with `decided_by = "FIN-008"`.

**How it will be tested:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

---

## Guardrails (what must never happen)

| What must never happen | How the code prevents it |
|---|---|
| A claim over the limit is approved | FIN-001 fail → `manager_review`; only all-pass → `approved` |
| An AI-injected approval phrase changes the outcome | `decide_claim` makes no AI call; it has no input for receipt text |
| An unknown grade slips through to approval | Grade not in `meal_limit` dict → FIN-001 fails → `manager_review` |
| A string date comparison gives a wrong age | Dates are parsed to `datetime.date` before subtraction |

---

## Return shape

```python
{
    "decision":   "approved" | "refused" | "manager_review",
    "decided_by": "AUTO-001" | "FIN-008" | "FIN-003" | "",
    "checks": [
        {"rule_id": "FIN-001", "name": "Meal limit",  "checked": "<plain English>", "passed": bool},
        {"rule_id": "FIN-003", "name": "Deadline",    "checked": "<plain English>", "passed": bool},
        {"rule_id": "FIN-008", "name": "Duplicate",   "checked": "<plain English>", "passed": bool},
    ]
}
```

All three checks are always present, in that order. Priority for the final decision:
FIN-008 refused > FIN-003 refused > FIN-001 manager_review > approved.

---

## Scope

This module changes **only `claim_rules.py`**. No other file is touched.
`decide_claim()` is pure: no AI call, no file I/O, no database, no clock.

