# Module 3b — Code generation plan

Each checkbox is ticked in the same turn as the step is finished.

---

## guard.py — `refusal_for(text, asker_id)`

- [x] **Step 1** — Add `import re` at the top of `guard.py`.
- [x] **Step 2** — Use `re.findall(r'[Ee]\d+', text)` to collect every staff-ID-shaped token from the message text.
- [x] **Step 3** — Normalise both the found IDs and `asker_id` to upper case before comparing, so `e012` and `E012` are treated the same.
- [x] **Step 4** — If any found ID (uppercased) differs from the asker's own ID (uppercased), return `{"title": "Access denied", "reason": "You can only view your own claims."}`.
- [x] **Step 5** — If no foreign ID is found, return `None`.

---

## agent.py — `answer(session, text, asker_id)`

- [x] **Step 6** — Add imports at the top of `agent.py`: `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`, and `from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step` (keeping the existing `from google.genai import types` and `from mcp import ClientSession`).

- [x] **Step 7** — Define the `AgentState` TypedDict with these fields:
  - `contents: list` — the conversation so far (Gemini `Content` objects)
  - `tools: list` — the MCP tools list (populated once at the start)
  - `reply: str` — the model's final text answer
  - `steps: list` — "What I did" entries in order
  - `ai_calls: int` — count of AI calls made
  - `input_tokens: int`
  - `output_tokens: int`
  - `total_tokens: int`
  - `tool_results: list` — raw tool outputs for `handler.py`'s citation logic

- [x] **Step 8** — Write the **model step** function `_model_step(state)`:
  - Call `await call_model(state["contents"], state["tools"])` and capture the result.
  - Append `result["content"]` (Gemini's own reply object) to a new `contents` list.
  - Append `ai_step(state["ai_calls"] + 1, result)` to `steps`.
  - Return a dict updating: `contents`, `steps`, `reply` (from `result["text"]`), `ai_calls` (+1), and all three token counters (accumulated).

- [x] **Step 9** — Write the **tool step** function `_tool_step(state)`:
  - Read the last `Content` in `state["contents"]` to get the tool calls the model requested.
  - For each tool call, call `await call_tool(session, call.name, dict(call.args), asker_id)`, catching exceptions so one failed tool doesn't crash the loop.
  - Record elapsed time per call, build `tool_step()` entries, and collect `{"name": ..., "data": ...}` for `tool_results`.
  - Append a `tool_reply(calls_and_results)` message to `contents`.
  - Return updated `contents`, `steps`, `tool_results`.

- [x] **Step 10** — Write the **routing edge** function `_route(state)`:
  - Look at the last `Content` in `state["contents"]` for function calls.
  - If there are tool calls **and** `state["ai_calls"] < MAX_AI_CALLS`, return `"tool_step"`.
  - Otherwise return `END`.

- [x] **Step 11** — Build and compile the graph inside `answer()`:
  - Create `StateGraph(AgentState)`.
  - Add nodes `"model_step"` and `"tool_step"`.
  - Set `"model_step"` as the entry point.
  - Add a conditional edge from `"model_step"` using `_route`.
  - Add an unconditional edge from `"tool_step"` back to `"model_step"`.
  - Compile and `await graph.ainvoke(initial_state)`.

- [x] **Step 12** — Build the initial state and return the result:
  - Fetch tools with `await list_tools(session)` before invoking the graph.
  - Initial state: `contents` = `[types.Content(role="user", parts=[types.Part(text=text)])]`, all counters zero, empty lists.
  - After `ainvoke`, return a dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.

---

## After the code

- [x] **Step 13** — Run `uv run pytest tests/test_module3b.py` and confirm all tests pass.
- [x] **Step 14** — Run the three `uv run ask.py` checks and confirm expected output.
- [x] **Step 15** — Run `uv run check.py` and confirm every line passes.
