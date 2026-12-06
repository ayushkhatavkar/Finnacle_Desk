"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# ---------------------------------------------------------------------------
# Step 7 — the state bag passed between nodes
# ---------------------------------------------------------------------------

class AgentState(TypedDict):
    contents: list          # conversation so far (google.genai Content objects)
    tools: list             # MCP tools list (fetched once before the graph runs)
    reply: str              # the model's final text answer
    steps: list             # "What I did" entries in order
    ai_calls: int           # number of AI calls made so far
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list      # raw tool outputs for handler.py's citation logic


# ---------------------------------------------------------------------------
# Step 8 — model step: ask Gemini what to do next
# ---------------------------------------------------------------------------

def _make_model_step(session: ClientSession, asker_id: str):
    """Return an async node function closed over session and asker_id."""

    async def model_step(state: AgentState) -> dict:
        result = await call_model(state["contents"], state["tools"])

        new_contents = state["contents"] + [result["content"]]
        new_steps = state["steps"] + [ai_step(state["ai_calls"] + 1, result)]
        usage = result["usage_metadata"]

        return {
            "contents": new_contents,
            "steps": new_steps,
            "reply": result["text"],
            "ai_calls": state["ai_calls"] + 1,
            "input_tokens": state["input_tokens"] + usage["input_tokens"],
            "output_tokens": state["output_tokens"] + usage["output_tokens"],
            "total_tokens": state["total_tokens"] + usage["total_tokens"],
        }

    return model_step


# ---------------------------------------------------------------------------
# Step 9 — tool step: run every tool the model requested
# ---------------------------------------------------------------------------

def _make_tool_step(session: ClientSession, asker_id: str):
    """Return an async node function closed over session and asker_id."""

    async def tool_step_node(state: AgentState) -> dict:
        # The last Content in the conversation holds the model's tool requests.
        last_content = state["contents"][-1]
        tool_calls = [p.function_call for p in (last_content.parts or []) if p.function_call]

        calls_and_results = []
        new_steps = list(state["steps"])
        new_tool_results = list(state["tool_results"])

        for call in tool_calls:
            start = time.time()
            try:
                data = await call_tool(session, call.name, dict(call.args), asker_id)
                elapsed = round(time.time() - start, 2)
                calls_and_results.append((call, data))
                new_steps.append(tool_step(call.name, data, elapsed))
                new_tool_results.append({"name": call.name, "data": data})
            except Exception as exc:
                elapsed = round(time.time() - start, 2)
                calls_and_results.append((call, exc))
                new_steps.append(tool_step(call.name, exc, elapsed))

        new_contents = state["contents"] + [tool_reply(calls_and_results)]

        return {
            "contents": new_contents,
            "steps": new_steps,
            "tool_results": new_tool_results,
        }

    return tool_step_node


# ---------------------------------------------------------------------------
# Step 10 — routing edge: go to tool step, or end
# ---------------------------------------------------------------------------

def _route(state: AgentState) -> str:
    """After the model step: go to the tool step if the model asked for tools and
    we haven't hit the call limit yet; otherwise end the graph."""
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END

    last_content = state["contents"][-1]
    has_tool_calls = any(p.function_call for p in (last_content.parts or []))
    return "tool_step" if has_tool_calls else END


# ---------------------------------------------------------------------------
# Steps 11–12 — build the graph and run it
# ---------------------------------------------------------------------------

async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Fetch the tool list once before the graph starts.
    tools = await list_tools(session)

    # Build the graph — node functions are closed over session and asker_id.
    graph = StateGraph(AgentState)
    graph.add_node("model_step", _make_model_step(session, asker_id))
    graph.add_node("tool_step", _make_tool_step(session, asker_id))
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", _route)
    graph.add_edge("tool_step", "model_step")
    app = graph.compile()

    # Initial state.
    initial: AgentState = {
        "contents": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools,
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }

    final = await app.ainvoke(initial)

    return {
        "reply": final["reply"],
        "steps": final["steps"],
        "ai_calls": final["ai_calls"],
        "input_tokens": final["input_tokens"],
        "output_tokens": final["output_tokens"],
        "total_tokens": final["total_tokens"],
        "tool_results": final["tool_results"],
    }
