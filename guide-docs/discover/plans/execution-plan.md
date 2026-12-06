# Execution Plan — Module 4: `decide_claim()`

## File changes

| File | Change |
|---|---|
| `claim_rules.py` | Fill in `decide_claim()` — the only file that changes |

No other file is touched. `tests/test_module4.py` is not modified.

---

## Steps, in order

### 1. Parse inputs

- Parse `claim["expense_date"]` to a `datetime.date` using `date.fromisoformat()`.
- Look up `claim["grade"]` in `rules["meal_limit"]` to get the limit (or `None` if the
  grade is absent or unknown).

### 2. Build the duplicate set (FIN-008 prep)

- Iterate `earlier_claims` once.
- For each entry: normalise the vendor (strip, collapse spaces, lower-case) and parse
  `expense_date` to a `datetime.date`.
- Insert `(normalised_vendor, date_object)` into a `set`.
- This set is built once; each FIN-008 lookup is a single `in` test.

### 3. Run the three checks

Run all three in order, recording each result. No short-circuiting — all three are always
evaluated so the `checks` list always has exactly three entries.

- **FIN-001 Meal limit:** `amount <= limit` where limit comes from step 1.
  Fails (False) if limit is None or amount exceeds it.
  `checked`: `"₹{amount} against the grade-{grade} limit of ₹{limit}"`,
  or `"grade '{grade}' has no limit on the rule card"` when grade is unknown.

- **FIN-003 Deadline:** `(today - expense_date).days <= rules["max_age_days"]`.
  `checked`: `"{expense_date} is {age} days before {today} (limit {max_age_days})"`.

- **FIN-008 Duplicate:** `(normalised_vendor, expense_date) in seen`.
  `checked`: `"vendor '{vendor}', date {expense_date}"`.

### 4. Apply priority and return

Apply priority in this order (first match wins):

1. FIN-008 failed → `{"decision": "refused", "decided_by": "FIN-008", ...}`
2. FIN-003 failed → `{"decision": "refused", "decided_by": "FIN-003", ...}`
3. FIN-001 failed → `{"decision": "manager_review", "decided_by": "", ...}`
4. All passed → `{"decision": "approved", "decided_by": "AUTO-001", ...}`

---

## Tests to pass

All 11 tests in `tests/test_module4.py` (locked). No new test file is needed; the locked
tests cover every branch.

---

## What this plan does not do

- Does not add logging, metrics, or caching.
- Does not modify `claim_decision.py`, `claims_store.py`, or any other given file.
- Does not add a new test file (the locked tests are sufficient; one could be added later
  for edge cases like a malformed date string, but that is out of scope here).
