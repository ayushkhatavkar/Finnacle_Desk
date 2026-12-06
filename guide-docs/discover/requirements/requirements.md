# Requirements — Module 3a: `get_my_expense_claims`

## Goal

Add one MCP tool to `finnacle_mcp_server/server.py` that returns an employee's own expense claims as JSON, sorted newest first by submission date. An employee must never be able to see another employee's claims, however the question is worded.

---

## Functional requirements

**FR-1 Identity comes from the system, not the model.**
The tool reads who is asking from `ctx.request_context.meta.asker_id` (set by the desk in `_meta`). The tool has no inputs, so the AI model has no way to supply or influence an employee ID.
*Test:* `test_the_tool_takes_no_inputs` — the tool's input schema has no properties.

**FR-2 Only the asker's claims are returned.**
The tool filters `data/expense_claims.csv` to rows where `employee_id` matches the asker. It never returns rows belonging to any other employee.
*Test:* `test_an_employee_sees_only_their_own_claims` — E017 gets exactly `["EXP-0033"]`.

**FR-3 Claims are sorted newest first by `submitted_on`.**
Rows are ordered by the `submitted_on` column, descending. Where two rows share the same date, their relative order does not matter (the current data has no ties).
*Test:* `test_claims_come_newest_first` — E012 gets `["EXP-0031", "EXP-0027"]`.

**FR-4 Each claim has all CSV columns.**
The returned JSON includes every column: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are strings in `YYYY-MM-DD` format. `amount` is a number (rupees). Empty CSV cells become empty strings.
*Test:* `test_each_claim_has_the_described_fields` — checks eight fields plus `expense_date` format.

**FR-5 No claims returns an empty list.**
If the asker has no rows in the CSV (unknown ID or simply no claims filed), the tool returns `[]`.
*Test:* `test_an_unknown_employee_gets_no_claims` — E999 returns `[]`.

---

## Guardrails (what must never happen and how code enforces it)

**G-1 A call with no asker is refused.**
If `asker_id` is `None` (the caller sent no `_meta`), the tool raises an error whose message contains the word "asker". FastMCP converts the raised exception to an MCP error response (`isError = True`).
*Test:* `test_a_call_with_no_asker_is_refused` — `result.isError` is `True` and the message contains "asker".

**G-2 The model cannot name an employee.**
The tool's Pydantic input model accepts no fields. FastMCP exposes the input schema to the model; an empty schema removes any path for the model to inject an employee ID.
*Test:* `test_the_tool_takes_no_inputs` — `schema.get("properties")` is falsy.

**G-3 Nothing is printed to standard output.**
The MCP server communicates with the desk over stdout. Any `print()` call corrupts the JSON-RPC stream and breaks the connection. All logging uses `logger` (which writes to stderr).

---

## What is not in scope

- Caching or indexing the CSV (six rows; a fresh read per call is fine).
- Filtering by date range, category, or status (not asked for).
- Any change to files other than `finnacle_mcp_server/server.py`.
