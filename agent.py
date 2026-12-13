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


class AgentState(TypedDict):
    """State that flows through the agent's graph."""
    conversation: list[types.Content]
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    tool_calls: list
    tools: list[dict]
    asker_id: str
    session: ClientSession


async def model_node(state: AgentState) -> AgentState:
    """Call the AI model with the current conversation and tools."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Update state
    state["ai_calls"] += 1
    state["conversation"].append(result["content"])
    state["reply"] = result["text"]
    state["steps"].append(ai_step(state["ai_calls"], result))
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    state["tool_calls"] = result["tool_calls"]
    
    return state


async def tool_node(state: AgentState) -> AgentState:
    """Execute the tools the model requested."""
    calls_and_results = []
    
    for tool_call in state["tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], tool_call.name, tool_call.args, state["asker_id"])
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        state["steps"].append(tool_step(tool_call.name, result, seconds))
        state["tool_results"].append({"name": tool_call.name, "data": result if not isinstance(result, Exception) else None})
        calls_and_results.append((tool_call, result))
    
    # Add tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    state["tool_calls"] = []
    
    return state


def route_after_model(state: AgentState) -> str:
    """Decide where to go after a model call: tools, or end."""
    # Stop if we've reached the limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # If the model requested tools, execute them
    if len(state["tool_calls"]) > 0:
        return "tools"
    
    # Otherwise the model gave a text answer, so we're done
    return END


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
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})
    graph.add_edge("tools", "model")
    app = graph.compile()
    
    # Get the available tools
    tools = await list_tools(session)
    
    # Initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "tool_calls": [],
        "tools": tools,
        "asker_id": asker_id,
        "session": session,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
