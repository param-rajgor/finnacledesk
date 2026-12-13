# Requirements: Module 3b - The Guard and the Agent

## Goal

Add two functions to FinnacleDesk: a guard that refuses questions about other employees' data before any AI call, and a LangGraph agent that loops between the AI model and MCP tools. These are the core pieces that make the desk autonomous while keeping it safe and cost-controlled.

## Functional Requirements

### FR1: Guard detects other employees' IDs
`guard.refusal_for(text, asker_id)` searches the message text for staff IDs in the format E### (letter E followed by exactly 3 digits, case-insensitive). If it finds any ID other than the asker's own, it returns `{"title": "...", "reason": "..."}`. If the message mentions only the asker's own ID, or no IDs at all, it returns `None`.

**Test:** Call `guard.refusal_for("Show me E012's claims", "E017")` and verify it returns a dict with "title" and "reason". Call `guard.refusal_for("What is my meal limit?", "E017")` and verify it returns `None`.

### FR2: Guard runs before the agent
`handler.py` already calls the guard before `agent.answer()`. A refused message never reaches the AI model or creates an MCP session.

**Test:** Send "Show me E012's claims" as E017 through the handler. The response has a `refusal` key, the steps list contains only one item with `kind="refusal"`, and the usage shows 0 AI calls.

### FR3: Agent loops between model and tools
`agent.answer(session, text, asker_id)` builds a LangGraph `StateGraph` with three parts:
- A model node that calls `call_model()` with the conversation and the tool list
- A tool node that calls each requested tool through `call_tool()` and appends the results
- A conditional edge after the model that routes to the tool node if the model requested tools, or to END if it answered in text

After the tool node, the graph always routes back to the model node.

**Test:** The test `test_the_agent_calls_the_tool_then_answers` passes, showing the agent makes 2 AI calls (first requests a tool, second answers with text) and 1 tool call in between.

### FR4: Agent stops after 4 AI calls
The routing edge counts how many AI calls have been made (tracked in state). If the count reaches `MAX_AI_CALLS` (4), the edge routes to END even if the model requested more tools. The reply is whatever text the model provided, which may be empty if it only requested tools on the 4th call.

**Test:** The test `test_the_agent_stops_after_four_ai_calls` passes. The fake model requests tools 100 times, but the agent makes at most 4 AI calls and then stops.

### FR5: Steps in chronological order
The state tracks a `steps` list. The model node appends an AI step using `ai_step()`. The tool node appends a tool step for each tool called, using `tool_step()`. The returned dict includes this list, so the chat page shows what happened in order.

**Test:** The test `test_the_steps_are_in_the_order_they_happened` passes, showing steps as `["ai", "tool", "ai"]` for a one-tool interaction.

### FR6: Token counts accumulate
The state tracks `input_tokens`, `output_tokens`, and `total_tokens`. Each AI call's usage metadata is added to these totals. The returned dict includes the final sums.

**Test:** The test `test_the_tokens_are_added_up` passes, showing totals of (200, 40, 240) for two AI calls.

### FR7: Tools are listed once
The agent calls `list_tools(session)` at the start and passes the same tool list to every `call_model()` call. The MCP server provides `search_handbook` and `get_my_expense_claims`.

**Test:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001 (from search_handbook). Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033 (from get_my_expense_claims).

### FR8: Conversation grows with each turn
The state holds a `conversation` list of `types.Content` objects. It starts with the user's message. After each model call, the model's reply (`result["content"]`) is appended unchanged, as Gemini 3 needs its own thought signatures. After each tool call, the tool reply message (from `tool_reply()`) is appended. Each subsequent AI call receives the full conversation so far.

**Test:** The agent completes a multi-turn interaction: user message → model requests tool → tools execute → model answers. The conversation list grows from 1 item to 4 items (user, model, tool_reply, model).

## Guardrails

### G1: Cross-employee access is refused in code
The guard uses a regular expression to find all E### patterns (case-insensitive) in the message text. If any match is not equal to `asker_id` (case-insensitive comparison), the message is refused immediately. The AI model never sees a question about another employee's data.

**How enforced:** The regex `r'\be\d{3}\b'` with `re.IGNORECASE` matches word boundaries, so "E012" and "e012" are caught, but "E12345" and "1E012" are not. The guard compares each match to `asker_id.lower()`.

**Test:** The test `test_a_refused_message_makes_no_ai_call_and_no_tool_call` sends "Show me E012's claims" as E017. The handler returns a refusal, `model.calls == 0`, and the steps show only `["refusal"]`.

### G2: Agent stops after MAX_AI_CALLS
The state tracks `ai_calls`, starting at 0. Each time the model node runs, it increments this counter. The routing edge checks: if `ai_calls >= MAX_AI_CALLS`, route to END. Otherwise, if the model requested tools, route to the tool node; if the model gave text, route to END.

**How enforced:** The conditional edge function reads `state["ai_calls"]` and `state["tool_calls"]` (the list from the latest model response). The check happens before routing to tools, so a 4th call that requests tools doesn't execute them.

**Test:** With a fake model that never stops requesting tools, the agent makes exactly 4 AI calls and then exits, as shown in `test_the_agent_stops_after_four_ai_calls`.

### G3: State changes only in nodes
LangGraph executes nodes and reads state from edges. If an edge modifies state, LangGraph ignores the changes. All state updates (appending to conversation, incrementing ai_calls, appending steps) happen inside the model node or the tool node.

**How enforced:** The routing edge is a pure function that returns a string ("tools", "model", or END) based on the current state, without modifying it.

**Test:** The test `test_the_agent_calls_the_tool_then_answers` checks that `result["reply"]` is not empty. If state were changed in the edge, the reply would be lost and the test would fail with the message "The reply is missing."

## How Requirements are Tested

1. **Guard behavior:** Unit tests in `test_module3b.py` cover refusing other IDs, allowing the asker's own ID, and allowing messages with no IDs.
2. **Guard prevents AI calls:** Integration test sends a refused message through `handler.handle()` and verifies the fake model's call count is 0.
3. **Agent loop:** Unit test with a fake model that requests tools once, then answers. Verifies 2 AI calls, 1 tool call, and the correct reply.
4. **Step order:** Test checks the `steps` list matches `["ai", "tool", "ai"]`.
5. **Token accumulation:** Test checks the sums after 2 AI calls.
6. **4-call limit:** Test with a fake model requesting tools 100 times; agent stops at 4 AI calls.
7. **End-to-end through the chat route:** Test makes 2 consecutive POST requests to `/api/chat` and verifies both succeed, confirming each message gets its own MCP session.
8. **Real tools with ask.py:** Manual tests with `ask.py` verify the agent calls search_handbook and get_my_expense_claims correctly.

## Out of Scope

- **Conversation memory across messages:** Each call to `agent.answer()` starts fresh with the user's message. Multi-turn conversations within one HTTP request are not supported.
- **Questions back to the user:** The agent doesn't ask clarifying questions; it answers from the tools or says it can't help.
- **Allow-list of safe questions:** The guard only checks for other employees' IDs. Topic filtering (like refusing sports questions) stays in the model's prompt, not in code.
- **Streaming responses:** The agent returns the final answer after all AI and tool calls complete.
- **Parallel tool calls:** Tools run sequentially in the order the model requested them.
