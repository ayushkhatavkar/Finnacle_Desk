# Module 3b — Requirements

## Goal
Add a privacy guard and an AI agent loop to FinnacleDesk. The guard blocks any message that names another employee's staff ID before the AI sees it. The agent runs a model-then-tool loop that stops at 4 AI calls and returns its reply with the full trace of steps.

---

## Functional requirements

### FR-1 — Privacy guard
`guard.refusal_for(text, asker_id)` scans `text` for staff IDs using the pattern `[Ee]\d+`. If it finds any ID that is not the asker's own (compared case-insensitively), it returns `{"title": "Access denied", "reason": "You can only view your own claims."}`. Otherwise it returns `None`.

**Test:** `test_the_guard_refuses_another_employees_id` and `test_the_guard_lets_through_no_id_or_the_askers_own`.

### FR-2 — Guard runs before the AI
When `handler.py` gets a non-None result from `guard.refusal_for()`, it calls `_refusal()` immediately and never calls `agent.answer()` or any AI/tool function.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` — `model.calls` must be 0 and `steps` must contain only a `"refusal"` entry.

### FR-3 — Agent loop
`agent.answer(session, text, asker_id)` runs a LangGraph `StateGraph` with two nodes: a **model step** that calls `call_model()` and a **tool step** that calls `call_tool()` for each tool the model requested. A routing edge after the model step sends control to the tool step when the model asked for tools and fewer than `MAX_AI_CALLS` (4) AI calls have been made; otherwise it ends the graph.

**Test:** `test_the_agent_calls_the_tool_then_answers`, `test_the_steps_are_in_the_order_they_happened`.

### FR-4 — Step ordering
`answer()` returns `steps` as a list in the order things happened: each AI call produces one `ai_step()` entry; each tool call produces one `tool_step()` entry.

**Test:** `test_the_steps_are_in_the_order_they_happened` — expects `["ai", "tool", "ai"]`.

### FR-5 — Token totals
`answer()` sums `input_tokens`, `output_tokens`, and `total_tokens` across all AI calls and returns them in the result dict.

**Test:** `test_the_tokens_are_added_up` — expects `(200, 40, 240)` for two calls at 100/20/120 each.

### FR-6 — 4-call hard stop
If the model keeps requesting tools, the agent stops after at most `MAX_AI_CALLS = 4` AI calls. At that point `reply` is `""` and `handler.py` shows the fallback message.

**Test:** `test_the_agent_stops_after_four_ai_calls` — `model.calls <= 4`.

---

## Guardrails (what must never happen, enforced in code)

| Guardrail | How code enforces it |
|---|---|
| A message about another employee's data never reaches the AI | `guard.refusal_for()` runs first in `handler.py`; if it returns non-None, `handler.py` returns immediately without calling `agent.answer()` |
| The agent cannot loop indefinitely | `MAX_AI_CALLS = 4` is checked in the routing edge; the graph ends when the count is reached |

---

## Out of scope for this module
Conversation memory, questions back to the user, and a YAML allow-list are not built here (they are in the full build).
