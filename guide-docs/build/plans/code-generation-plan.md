# Code Generation Plan — Module 3a: `get_my_expense_claims`

One file changes: `finnacle_mcp_server/server.py`.

---

## Steps

- [ ] **Step 1 — Add standard-library imports**
  Add `import csv` and `from pathlib import Path` near the top of `server.py`, alongside the existing imports. Both are Python standard library; no new dependency is introduced.

- [ ] **Step 2 — Add `GetMyExpenseClaimsInput` Pydantic model**
  Below the existing `SearchHandbookInput` model, add:
  ```python
  class GetMyExpenseClaimsInput(BaseModel):
      """Accepts no fields: the tool takes no input from the model."""
      model_config = {"extra": "forbid"}
  ```
  Why: FastMCP reads the tool's parameters to build the JSON schema it advertises to the AI model. Because `ctx: Context` is a special FastMCP parameter (not a user input), and there are no other parameters, the schema will have no `properties`. The Pydantic model is an explicit, readable record of that intent.

- [ ] **Step 3 — Add the `DATA_DIR` path constant**
  Add one line after the imports:
  ```python
  DATA_DIR = Path(__file__).parent.parent / "data"
  ```
  Why: `__file__` is `finnacle_mcp_server/server.py`; one `parent` up is `finnacle_mcp_server/`; another is the project root where `data/` lives. Using `Path` keeps this correct on both Windows and macOS without hard-coding separators.

- [ ] **Step 4 — Add the `get_my_expense_claims` tool function**
  Below the comment `# Module 3a: add the get_my_expense_claims tool below this line.`, add the decorated function. It must:
  - Have `ctx: Context` as its only parameter.
  - Call `asker_id_from(ctx)` and raise `ValueError` if the result is `None`, with a message containing the word "asker".
  - Open `DATA_DIR / "expense_claims.csv"` with `csv.DictReader`.
  - Filter rows to those where `row["employee_id"] == asker`.
  - Sort the filtered list by `row["submitted_on"]` descending (string sort is correct for `YYYY-MM-DD`).
  - Cast `row["amount"]` to `int` so JSON serialises it as a number, not a string.
  - Return `json.dumps(claims, ensure_ascii=False)`.
  - Log at `INFO` level to `logger` (stderr), not `print`.

- [ ] **Step 5 — Write the tool's docstring (description for the AI model)**
  The docstring is what the AI model reads when deciding whether to call this tool. It must state:
  - What the tool returns and that it takes no input.
  - Every field name and its format: dates as `YYYY-MM-DD`, `amount` as a number in rupees.
  - That results are sorted newest first by `submitted_on`.

- [ ] **Step 6 — Run the tests and manual checks**
  ```
  uv run pytest tests/test_module3a.py
  uv run tools_check.py --as E017
  uv run tools_check.py --as E012
  uv run check.py
  ```
  Quote real output for each. Fix anything that fails before stopping.
