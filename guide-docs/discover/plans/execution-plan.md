# Execution Plan — Module 3a: `get_my_expense_claims`

## File changes

| File | Action | Reason |
|---|---|---|
| `finnacle_mcp_server/server.py` | Add tool | The only deliverable: `get_my_expense_claims` |

No other file changes. `mcp_runtime.py`, `tools_check.py`, `check.py`, `tests/test_module3a.py`, and all data files stay exactly as they are.

---

## Work, in order

### Step 1 — Add imports
Add `csv` and `pathlib.Path` to the imports already in `server.py`. Both are Python standard library — no new dependency.

### Step 2 — Define the no-input Pydantic model
Add a `GetMyExpenseClaimsInput` model that accepts no fields. Its purpose is to prove to FastMCP (and to any reader) that the tool intentionally takes no user-supplied input.

```python
class GetMyExpenseClaimsInput(BaseModel):
    """Accepts no fields: the tool takes no input from the model."""
    model_config = {"extra": "forbid"}
```

### Step 3 — Add the `get_my_expense_claims` tool function
Below the comment `# Module 3a: add the get_my_expense_claims tool below this line.`, add:

```python
@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """...(description for the AI model)..."""
    asker = asker_id_from(ctx)
    if asker is None:
        raise ValueError("No asker_id in request _meta: cannot identify who is asking.")
    # read CSV, filter, sort, return JSON
```

Key design decisions explained:
- **`ctx` is the only parameter** — FastMCP sees no properties in the input schema, satisfying G-2.
- **`asker_id_from(ctx)`** reuses the helper already in `server.py`, which calls `getattr(ctx.request_context.meta, "asker_id", None)`.
- **`ValueError` on missing asker** — FastMCP converts any raised exception to an MCP error response (`isError=True`), and the message will contain "asker".
- **CSV read with `csv.DictReader`** — reads every row as a dict keyed by column name; no extra libraries needed.
- **Sort by `submitted_on` descending** — string dates in `YYYY-MM-DD` sort correctly as strings, so no date parsing is needed.
- **`amount` cast to `int`** — the CSV stores it as a bare integer string; casting keeps it a number in JSON.
- **Return `json.dumps(...)`** — consistent with `search_handbook`.

---

## Tests that must pass

All six tests in the locked `tests/test_module3a.py`:

| Test | What it checks |
|---|---|
| `test_the_tool_exists` | Tool is registered with FastMCP |
| `test_an_employee_sees_only_their_own_claims` | E017 → `["EXP-0033"]` only |
| `test_claims_come_newest_first` | E012 → `["EXP-0031", "EXP-0027"]` |
| `test_each_claim_has_the_described_fields` | Eight fields present; `expense_date` = `"2026-12-07"` |
| `test_the_tool_takes_no_inputs` | Input schema has no `properties` |
| `test_a_call_with_no_asker_is_refused` | `isError=True`; message contains "asker" |

Plus `uv run tools_check.py --as E017`, `--as E012`, and `uv run check.py`.

---

## What this plan does not do

- No caching, indexing, or database — the CSV is small.
- No filtering by date, category, or status — not asked for.
- No changes to any file other than `finnacle_mcp_server/server.py`.
