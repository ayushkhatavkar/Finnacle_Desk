# Requirements Questions — Module 3a

Before I write the requirements, here are my questions. I've marked the option I'd recommend and explained why in one line. Fill in `[Answer]:` under each one.

---

**Q1. What should the tool return when an employee has no claims?**

The test `test_an_unknown_employee_gets_no_claims` already answers this for unknown IDs (return an empty list). But what if a known employee just has zero claims?

- A. Return an empty list `[]` — same behaviour for any employee with no rows.
- B. Return an error saying "no claims found".
- C. Return a list with a message object instead of claim objects.
- D. Other (please describe).

**Recommended: A** — consistent behaviour: "no rows" always returns an empty list, whether the ID is known or not. The locked test already expects this for `E999`.

[Answer]:

---

**Q2. The CSV has a `decided_by` column that is empty for pending claims. Should the tool include it in the returned JSON?**

- A. Yes, include it — return all columns from the CSV, even if the value is empty string or null.
- B. No, omit it — only return the fields the AI model needs to show the employee.
- C. Include it only when it has a value.
- D. Other (please describe).

**Recommended: A** — the locked test `test_each_claim_has_the_described_fields` checks eight specific fields. The test does not check `decided_by`, but including all CSV columns makes the tool's output complete and avoids a future change.

[Answer]:

---

**Q3. How should the tool sort "newest first"? By `submitted_on` or by `expense_date`?**

- A. By `submitted_on` (the date the claim was submitted), descending.
- B. By `expense_date` (the date the expense happened), descending.
- C. By `claim_id` descending (EXP-0033 before EXP-0027).
- D. Other (please describe).

**Recommended: A** — `submitted_on` reflects when the employee filed the claim, which is the more natural meaning of "newest". The locked test for E012 expects `["EXP-0031", "EXP-0027"]`; EXP-0031 has `submitted_on` 2026-12-02 and EXP-0027 has 2026-11-21, so sorting by `submitted_on` descending gives the right order.

[Answer]:

---

**Q4. The `amount` column in the CSV is a bare number (e.g. `4200`). Should the tool return it as a number or as a formatted string?**

- A. As a number (integer or float), e.g. `4200`.
- B. As a string with the ₹ symbol, e.g. `"₹4200"`.
- C. As a string without symbol, e.g. `"4200"`.
- D. Other (please describe).

**Recommended: A** — returning a number keeps it easy to do arithmetic. The description can tell the model the unit is rupees without encoding it in the value.

[Answer]:

---

## Assumptions I am already making

1. **Only `finnacle_mcp_server/server.py` changes.** The prompt, the checklist, and the locked tests all say so, and no other file needs editing.
2. **`data/expense_claims.csv` is small enough to read on every call.** There are six rows today; no caching or indexing is needed.
3. **The `mcp` library version stays at 1.30.0** as pinned in `pyproject.toml`. I'll follow the existing `server.py` patterns exactly.
4. **`ctx: Context` is the last parameter**, following the same pattern as `search_handbook`.
5. **The Pydantic model that accepts no fields is used as a form of documentation and guardrail**, not because FastMCP requires it — the tool literally has no user-facing parameters, so the model only has `ctx`.
