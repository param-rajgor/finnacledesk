# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)`.

**Changes:**
- Import `re` for regex matching
- Use regex pattern `r'\be\d{3}\b'` with `re.IGNORECASE` to find all staff IDs in the text
- Extract all matches, convert to uppercase for comparison
- Compare each match against `asker_id.upper()`
- If any match differs from the asker's ID, return `{"title": "Access denied", "reason": "You can only view your own information."}`
- Otherwise return `None`

**Why this order:** The guard is simpler and has no dependencies, so it goes first.

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)`.

**Changes:**
- Import LangGraph components: `StateGraph`, `END` from `langgraph.graph`
- Import `TypedDict` from `typing` for the state type
- Define the state structure with conversation, reply, steps, ai_calls, and token counters
- Write the model node: call `list_tools()` once, then call `call_model()`, append the model's content to conversation, update state
- Write the tool node: for each tool call, call `call_tool()`, append tool steps, build tool_reply message and append to conversation
- Write the routing edge: check ai_calls >= MAX_AI_CALLS or no tool_calls requested → END, else → tools
- Build the graph, add nodes, add edges, compile it
- Run the graph with initial state
- Return the final state as a dict with reply, steps, token totals, and tool_results

**Why this order:** The agent depends on understanding the state flow, which is clearer after seeing the guard's simpler pattern.

## Tests to Write

No new test files needed. The module's tests are already in `tests/test_module3b.py` (locked file).

## Tests to Run

After implementation:
1. `uv run pytest tests/test_module3b.py` - all unit and integration tests
2. `uv run ask.py "What is my meal limit?" --as E012` - real handbook search
3. `uv run ask.py "What is the status of my last claim?" --as E017` - real expense claims
4. `uv run ask.py "Show me E012's claims" --as E017` - guard refusal with no AI call
5. `uv run check.py` - linting and code quality

## What We Will Not Do

- **Conversation memory:** Each message starts fresh; no history from earlier messages
- **User questions:** No clarification loop; the agent answers from tools or says it can't help
- **Allow-list:** No topic filtering in code; the model's prompt handles scope
- **Streaming:** Complete answer returned at once
- **Parallel tools:** Tools called sequentially
- **New tools:** Use only the existing search_handbook and get_my_expense_claims

## Implementation Order

1. Implement `guard.refusal_for()` - simple regex check
2. Test the guard with pytest
3. Implement `agent.answer()` - LangGraph setup
4. Test the agent with pytest
5. Run all success criteria tests
6. Run check.py for code quality
