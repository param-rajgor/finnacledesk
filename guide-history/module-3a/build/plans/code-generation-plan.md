# Code Generation Plan: Module 3a

This plan adds the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`.

## Steps

### Step 1: Create the empty input model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` after the `SearchHandbookInput` class
- [x] The class body has only a docstring: "The checked input of get_my_expense_claims."
- [x] No fields defined (the class accepts no parameters)
- [x] This enforces that the AI model cannot pass an employee_id or any other argument

**Why:** Pydantic validates tool inputs. An empty model means zero inputs, so the model has no way to name an employee.

---

### Step 2: Write the tool function signature and decorator
- [x] Add the `@mcp.tool()` decorator
- [x] Function name: `get_my_expense_claims`
- [x] Parameters: `ctx: Context` only (no other parameters, matching the empty input model)
- [x] Return type: `str` (will return JSON as a string)

**Why:** The `@mcp.tool()` decorator registers the function as an MCP tool. The Context parameter gives access to `request_context.meta` where the asker_id lives.

---

### Step 3: Write the docstring
- [x] Start with a one-line summary: "Get the expense claims of the employee who is asking."
- [x] State "Input: none. This tool takes no parameters."
- [x] State "Returns: JSON list of the asker's expense claims, newest first (by expense_date)."
- [x] List all 8 fields with their formats:
  - claim_id (string, e.g. EXP-0033)
  - employee_id (string, e.g. E017)
  - expense_date (string, YYYY-MM-DD format)
  - vendor (string)
  - category (string)
  - amount (integer, in rupees)
  - status (string, e.g. "approved", "pending")
  - decided_by (string, empty for pending claims)
  - submitted_on (string, YYYY-MM-DD format)

**Why:** The AI model reads this docstring to understand what the tool does and what data it returns. Clear field descriptions help the model interpret the results correctly.

---

### Step 4: Get and validate the asker_id
- [x] Read asker_id using `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add a check: if `asker_id is None`, raise `ValueError("No asker_id found in request metadata")`
- [x] Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** This enforces guardrail G2 (fail safely on missing identity) and matches the logging pattern from `search_handbook`. The `getattr()` with default `None` safely handles missing meta attributes.

---

### Step 5: Read and parse the CSV
- [x] Import `csv` module at the top of the file
- [x] Open `data/expense_claims.csv` with UTF-8 encoding
- [x] Use `csv.DictReader` to parse the CSV into dictionaries (one dict per row)
- [x] Read all rows into a list

**Why:** DictReader automatically maps CSV columns to dictionary keys, so each claim becomes `{"claim_id": "EXP-0033", "employee_id": "E017", ...}`. This matches the JSON structure the tests expect.

---

### Step 6: Filter claims for the asker
- [x] Filter the list to keep only claims where `claim["employee_id"] == asker_id`
- [x] Store the filtered list in a variable `my_claims`

**Why:** This enforces guardrail G1 (no cross-employee access). Only claims belonging to the asker are kept.

---

### Step 7: Sort claims by expense_date descending
- [x] Sort `my_claims` by the `expense_date` field in descending order (newest first)
- [x] Use `sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)`

**Why:** Requirement FR1 specifies newest first. Sorting by expense_date (not submitted_on or claim_id) matches the answer to Q3.

---

### Step 8: Convert amount field to integer
- [x] For each claim in the sorted list, convert `claim["amount"]` from string to integer
- [x] Use `claim["amount"] = int(claim["amount"])`

**Why:** The CSV parser reads everything as strings. The requirements (FR4) and Q6 answer specify amounts as integers in rupees.

---

### Step 9: Return JSON
- [x] Use `json.dumps(my_claims, ensure_ascii=False)` to convert the list to JSON
- [x] Return the JSON string

**Why:** MCP tools return strings. The `ensure_ascii=False` matches the pattern in `search_handbook` and correctly handles any Unicode characters. The caller (mcp_runtime.py) will parse this JSON back to Python data.

---

### Step 10: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Run `uv run tools_check.py --as E017`
- [x] Run `uv run tools_check.py --as E012`
- [x] Run `uv run check.py`
- [x] Quote the real output from each command

**Why:** These four commands verify all requirements and guardrails. Each test must pass with real output, not estimates.

---

### Step 11: Fix any failures and re-run
- [x] No failures - all tests passed on first run

**Why:** The workflow rule is "don't call anything done until it has run." All tests must pass before stopping.
