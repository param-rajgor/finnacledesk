# Execution Plan: Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**What changes:** Add the `get_my_expense_claims` tool after the `search_handbook` tool (after the comment "Module 3a: add the get_my_expense_claims tool below this line").

**Why:** This is the MCP server that exposes tools to the AI model. Following the pattern of `search_handbook`, the new tool will:
- Use the `@mcp.tool()` decorator to register it
- Define an empty Pydantic input model that accepts no fields
- Read `asker_id` from `ctx.request_context.meta` using `getattr()`
- Read and parse `data/expense_claims.csv`
- Filter claims where `employee_id == asker_id`
- Sort by `expense_date` descending
- Return JSON with all claim fields

**Lines affected:** Approximately 30-40 new lines (input model class, tool function with docstring).

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has 7 tests:
1. Tool exists in the MCP server
2. An employee sees only their own claims (E017 → EXP-0033 only)
3. Claims come newest first (E012 → EXP-0031, EXP-0027)
4. Each claim has all 8 described fields
5. The tool takes no inputs (empty input schema)
6. A call with no asker is refused with an error
7. An unknown employee gets an empty list

## Tests to Run

After writing the code:
1. `uv run pytest tests/test_module3a.py` - all 7 tests must pass
2. `uv run tools_check.py --as E017` - should list only EXP-0033
3. `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027
4. `uv run check.py` - all checks must pass

## What This Plan Does NOT Include

- **No new Python modules:** The CSV reading logic goes directly in the tool function. For 6 claims, adding a separate data layer would be over-engineering.
- **No changes to mcp_runtime.py, handler.py, or any other files:** They already work correctly.
- **No agent logic:** Module 3b will build the agent that decides when to call this tool.
- **No chat page integration yet:** The tool will be tested with `tools_check.py`, not through the web UI.

## Work Order

1. Write the empty Pydantic input model class
2. Write the tool function with complete docstring
3. Inside the tool: validate asker_id exists, read CSV, filter and sort claims, return JSON
4. Run all four test commands
5. Fix any failures and re-run tests
