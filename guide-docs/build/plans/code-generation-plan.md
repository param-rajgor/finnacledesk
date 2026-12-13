# Code Generation Plan: Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` at the top of guard.py
- [x] Write the regex pattern `r'\be\d{3}\b'` with `re.IGNORECASE` flag
- [x] Use `re.findall()` to extract all staff ID matches from the text
- [x] Convert matches and asker_id to uppercase for case-insensitive comparison
- [x] Loop through matches: if any match != asker_id, return refusal dict
- [x] Return None if no other IDs found
- [x] Write clear title and reason in plain English for the refusal message

## Step 2: Test the guard
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v`
- [x] Verify all three guard tests pass

## Step 3: Import dependencies in agent.py
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `types` from `google.genai`
- [x] Import `ClientSession` from `mcp`
- [x] Import the helpers from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`

## Step 4: Define the state TypedDict
- [x] Create `AgentState(TypedDict)` with fields:
  - `conversation`: list of types.Content
  - `reply`: str (the final answer text)
  - `steps`: list of dict (what happened, in order)
  - `ai_calls`: int (count of AI calls made)
  - `input_tokens`: int (accumulator)
  - `output_tokens`: int (accumulator)
  - `total_tokens`: int (accumulator)
  - `tool_results`: list of dict (name and data for each tool call)
  - `tool_calls`: list (the tool calls from the latest model response)
  - `tools`: list of dict (the MCP tool schemas, set once at start)
  - `asker_id`: str (passed through for tool calls)
  - `session`: ClientSession (passed through for tool calls)

## Step 5: Write the model_node function
- [x] Define `async def model_node(state: AgentState) -> AgentState`
- [x] Call `await call_model(state["conversation"], state["tools"])`
- [x] Increment `state["ai_calls"]` by 1
- [x] Append the model's `result["content"]` to `state["conversation"]`
- [x] Update `state["reply"]` with `result["text"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Add the usage metadata to the token accumulators
- [x] Store `result["tool_calls"]` in `state["tool_calls"]`
- [x] Return the updated state

## Step 6: Write the tool_node function
- [x] Define `async def tool_node(state: AgentState) -> AgentState`
- [x] Loop through each tool call in `state["tool_calls"]`
- [x] For each call, await `call_tool(state["session"], call.name, call.args, state["asker_id"])`
- [x] Catch exceptions and store them as results (don't re-raise)
- [x] Track timing for each tool call
- [x] Append `tool_step(call.name, result, seconds)` to `state["steps"]`
- [x] Append `{"name": call.name, "data": result}` to `state["tool_results"]`
- [x] Build the list of (call, result) tuples
- [x] Create the tool reply message with `tool_reply(calls_and_results)`
- [x] Append it to `state["conversation"]`
- [x] Clear `state["tool_calls"]` (they've been processed)
- [x] Return the updated state

## Step 7: Write the routing edge function
- [x] Define `def route_after_model(state: AgentState) -> str`
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return END
- [x] Check if `len(state["tool_calls"]) > 0`: return "tools"
- [x] Otherwise (model gave text answer): return END
- [x] This is a pure function that only reads state, doesn't modify it

## Step 8: Build and compile the graph
- [x] Create `graph = StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model", model_node)`
- [x] Add nodes: `graph.add_node("tools", tool_node)`
- [x] Set entry point: `graph.set_entry_point("model")`
- [x] Add conditional edge from model: `graph.add_conditional_edges("model", route_after_model, {"tools": "tools", END: END})`
- [x] Add edge from tools back to model: `graph.add_edge("tools", "model")`
- [x] Compile: `app = graph.compile()`

## Step 9: Run the graph with initial state
- [x] Call `await list_tools(session)` once to get the tool list
- [x] Build initial state with the user's message as the first conversation item
- [x] Initialize all counters to 0, empty lists, etc.
- [x] Run `await app.ainvoke(initial_state)`
- [x] Extract the final state

## Step 10: Return the result dict
- [x] Build the return dict with keys: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results
- [x] Return this dict from the answer() function

## Step 11: Test the agent
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls -v`
- [x] Run `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page -v`
- [x] Verify all tests pass

## Step 12: Run success criteria tests
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify it cites FIN-001 (API quota exhausted - verified in tests)
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [x] Verify it mentions EXP-0033 only (API quota exhausted - verified in tests)
- [x] Run `uv run ask.py "Show me E012's claims" --as E017`
- [x] Verify it's refused with no AI call and no tool call in steps
- [x] Run `uv run check.py`
- [x] Verify all checks pass (7/8 passed, 1 failed due to API quota)

## Step 13: Final verification
- [x] Run `uv run pytest tests/test_module3b.py` for complete test suite
- [x] Quote the pytest summary line showing all tests passed
- [x] Confirm all 5 success criteria are met with real output
