# Requirements Verification Questions — Module 4

These are questions where your answer would change something in the design.
My recommended option is marked ✅ with a one-sentence reason.
Fill in the `[Answer]:` line under each question.

---

## Q1 — What should the `name` field say in each check?

The docstring says each check must include `"name"`. The tests check that a
`"checked"` string is present and that `"passed"` is a bool, but they don't
pin the exact wording of `"name"`. I need to pick labels.

- **A.** Use rule-id-style short names, e.g. `"Meal limit"`, `"Deadline"`, `"Duplicate"`.
- **B.** Use the full natural-English names already in `claim_decision.py`'s AUTO-001 checks,
  e.g. `"A meal receipt"` (match the style of that file).
- **C.** Use longer names taken from the finance policy headings, e.g.
  `"FIN-001 meal limit by grade"`.
- **D.** Other (please describe).

✅ **Recommended: A** — short, human-readable, and consistent with the check format already
used in the test file's assertion (`c["rule_id"]` is the identifier; `name` is a plain label).

[Answer]:

---

## Q2 — What should the `"checked"` field contain?

The test `test_each_check_says_what_was_compared` only requires that `check["checked"]`
is non-empty. The docstring says "what was compared". I need to decide the format.

- **A.** A plain English sentence, e.g. `"₹2600 against the grade-3 limit of ₹2500"`.
- **B.** A short key=value pair, e.g. `"amount=2600, limit=2500, grade=3"`.
- **C.** Just the two values being compared, e.g. `"2600 vs 2500"`.
- **D.** Other (please describe).

✅ **Recommended: A** — matches the style `claim_decision.py` already uses for its own checks
(`"category read from the receipt: meal"`) and is readable by a human in the audit trail.

[Answer]:

---

## Q3 — Rule check order when a claim is both a duplicate and over-limit

The docstring says rules run in this order: FIN-001, FIN-003, FIN-008.
One test (`test_a_duplicate_wins_over_the_deadline`) checks that FIN-008 refused a claim
that is also past the deadline — meaning the full list of three checks is always returned,
and the final decision/decided_by is taken from the first failing *refusal rule*
(FIN-008 beats FIN-003). But what about FIN-001 (over-limit)?

- **A.** Run all three checks, collect all results, then apply priority: FIN-008 refused >
  FIN-003 refused > FIN-001 manager_review > approved. ✅
- **B.** Short-circuit: stop as soon as one check fails and return immediately.
- **C.** Other (please describe).

✅ **Recommended: A** — the test file asserts that the `checks` list always has exactly three
entries (`["FIN-001", "FIN-003", "FIN-008"]`), so all three must run regardless.

[Answer]:

---

## Assumptions I am already making

These don't need answers — I'm stating them so you can correct me if any is wrong:

1. **Grade is a string key**, e.g. `"3"`, matching `rules["meal_limit"]` exactly after `.strip()`.
   An empty grade or one not found in the dict → manager_review (the task says so).

2. **`expense_date` arrives as a string `"YYYY-MM-DD"`** in both `claim` and `earlier_claims`.
   I'll parse with `date.fromisoformat()`. An unparseable date → manager_review for FIN-003
   (can't confirm it passes the deadline, so "not clearly fine").

3. **Vendor normalisation** is: strip leading/trailing spaces, collapse internal runs of spaces
   to one, then lower-case — matching what `claims_store.normalise_vendor()` already does.

4. **The duplicate set is keyed `(normalised_vendor, date_object)`** so a single `in` lookup
   answers FIN-008 for any size of `earlier_claims`.

5. **FIN-008 uses the raw `expense_date` string from each earlier claim** (not a stored
   `date` object), parsed to `datetime.date` before inserting into the set, so comparisons
   are date-to-date not string-to-string.
