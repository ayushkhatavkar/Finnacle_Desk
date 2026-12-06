# Code Generation Plan — Module 4: `decide_claim()`

File to change: `claim_rules.py` only.

---

- [x] **Step 1 — Parse `expense_date` from the claim**
  Call `date.fromisoformat(claim["expense_date"])` and store as `claim_date`.
  If parsing raises `ValueError`, the date is malformed → treat FIN-003 as failed
  (not clearly fine).

- [x] **Step 2 — Look up the meal limit for the employee's grade**
  `limit = rules["meal_limit"].get(claim["grade"].strip())` → `float` or `None`.
  `None` means the grade is not on the rule card.

- [x] **Step 3 — Build the duplicate set from `earlier_claims`**
  Iterate `earlier_claims` once.
  For each entry, normalise the vendor: `re.sub(r"\s+", " ", v.strip()).lower()`.
  Parse `expense_date` to a `datetime.date` with `date.fromisoformat()`.
  Insert `(normalised_vendor, date_object)` into a `set` called `seen`.
  Skip any entry whose date cannot be parsed (can't form a valid key).

- [x] **Step 4 — Evaluate FIN-001 (Meal limit)**
  `passed = limit is not None and claim["amount"] <= limit`
  `checked`:
  - If limit is known: `f"₹{claim['amount']:g} against the grade-{grade} limit of ₹{limit:g}"`
  - If limit is unknown: `f"grade '{grade}' has no limit on the rule card"`

- [x] **Step 5 — Evaluate FIN-003 (Deadline)**
  `age = (today - claim_date).days`  (using the parsed `claim_date` from Step 1).
  `passed = age <= rules["max_age_days"]`
  `checked`: `f"{claim['expense_date']} is {age} days before {today} (limit {rules['max_age_days']})"`
  If the date was unparseable in Step 1, `passed = False` and `checked` says the date
  could not be parsed.

- [x] **Step 6 — Evaluate FIN-008 (Duplicate)**
  Normalise the incoming vendor the same way as Step 3.
  `passed = (normalised_vendor, claim_date) not in seen`
  `checked`: `f"vendor '{claim['vendor']}', date {claim['expense_date']}"`

- [x] **Step 7 — Assemble the `checks` list**
  Three dicts in order: FIN-001, FIN-003, FIN-008 — each with `rule_id`, `name`,
  `checked`, `passed`.

- [x] **Step 8 — Apply priority and build the return dict**
  ```
  if not fin008_passed  → decision="refused",        decided_by="FIN-008"
  elif not fin003_passed→ decision="refused",        decided_by="FIN-003"
  elif not fin001_passed→ decision="manager_review", decided_by=""
  else                  → decision="approved",       decided_by="AUTO-001"
  ```
  Return `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

---

**Why each design choice keeps the function safe:**

- Building `seen` once (Step 3) means FIN-008 runs in O(1) per claim, not O(n).
  This matters for employees with many past claims.
- Comparing dates as `datetime.date` objects (Steps 1, 3, 5) avoids string-sort bugs
  (e.g. `"2026-11-30" > "2026-02-01"` is true as a string, but it would still be wrong
  if the month and day happened to differ in a tricky way — always use real date arithmetic).
- A missing or unknown grade falls through to `manager_review`, never to `approved`.
  Code that approves must have positive evidence for every condition.
