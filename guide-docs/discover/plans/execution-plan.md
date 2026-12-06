# Module 3b — Execution plan

## Files that change

| File | What changes |
|---|---|
| `guard.py` | Fill `refusal_for(text, asker_id)` — scan for staff IDs, refuse if any belongs to another employee |
| `agent.py` | Fill `answer(session, text, asker_id)` — build and run a LangGraph StateGraph with a model step, a tool step, and a routing edge |

No other file changes. `handler.py`, `model_tools.py`, `mcp_runtime.py`, and all test files are untouched.

---

## Work, in order

### Unit 1 — `guard.refusal_for()`
1. Use `re.findall(r'[Ee]\d+', text)` to collect all staff IDs mentioned in the message.
2. Normalise each found ID and the asker's ID to upper case for comparison.
3. If any found ID does not match the asker's own, return `{"title": "Access denied", "reason": "You can only view your own claims."}`.
4. Otherwise return `None`.

### Unit 2 — `agent.answer()` with LangGraph
1. Define the state type as a `TypedDict` with all the fields the two steps read and write: `contents`, `tools`, `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.
2. Write the **model step**: call `call_model(state["contents"], state["tools"])`, append the model's `Content` to `contents`, append an `ai_step()` to `steps`, add the token counts, return the updated fields.
3. Write the **tool step**: for each tool call in the last model reply, call `call_tool()`, collect results, append `tool_step()` entries to `steps`, append a `tool_reply()` message to `contents`, collect raw results for `tool_results`.
4. Write the **routing edge**: after the model step, check whether the last model reply requested tool calls **and** `ai_calls < MAX_AI_CALLS`. If yes, go to the tool step. Otherwise end (`END`).
5. Build the `StateGraph`, add the two nodes and the edge, compile it, and run it with `ainvoke`.
6. Return the result dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.

---

## Tests

The locked file `tests/test_module3b.py` covers everything. No extra test file is needed for this module, though one may be added if useful.

---

## What this plan does not do

- No conversation memory (not in scope).
- No questions back to the user (not in scope).
- No YAML allow-list (not in scope).
- No changes to `handler.py`, `model_tools.py`, `mcp_runtime.py`, or any test file.
