# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a tool `get_my_expense_claims` to the MCP server that returns an employee's expense claims as JSON. This is the first tool that accesses private employee data, so the security requirement is absolute: an employee must see only their own claims, never another person's data.

## Functional Requirements

### FR1: Return only the asker's claims
The tool returns all expense claims where `employee_id` matches the asker, sorted by `expense_date` descending (newest expense first). If the asker has no claims, return an empty list `[]`.

**Test:** Call the tool as E017; it returns only EXP-0033. Call as E012; it returns EXP-0031 and EXP-0027 in that order.

### FR2: No input parameters
The tool accepts zero inputs. The Pydantic input model has no fields, so the AI model has no way to specify an employee ID in the tool's arguments.

**Test:** The tool's `inputSchema` has no properties. Calling the tool with any arguments fails validation.

### FR3: Identity from metadata only
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. The metadata is set by `mcp_runtime.py`, not by the AI model.

**Test:** A call with no `asker_id` in the metadata raises a ValueError with the message "No asker_id found in request metadata".

### FR4: Complete claim data
Each claim in the returned JSON list includes all eight CSV fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are strings in YYYY-MM-DD format. Amounts are integers in rupees. Empty CSV fields (like `decided_by` for pending claims) become empty strings.

**Test:** The claim EXP-0033 has `expense_date` as "2026-12-07", `amount` as 4200 (integer), and `decided_by` as "".

### FR5: AI-readable description
The tool's docstring explains what the tool returns, the format of each field, and that it takes no input. This description is what the AI model sees when deciding whether to use the tool.

**Test:** Read the docstring and confirm it describes the return value, field formats, and zero inputs.

## Guardrails

### G1: No cross-employee access
An employee can never retrieve another employee's claims, regardless of how the AI phrases the request. This is enforced by reading `asker_id` from the system metadata, which the AI model cannot write.

**How enforced:** The tool has no `employee_id` parameter. The only source of identity is `ctx.request_context.meta.asker_id`, set by the desk's runtime code.

**Test:** The tool's input schema has zero properties. Attempting to pass `{"employee_id": "E012"}` as arguments will fail because the input model rejects it.

### G2: Fail safely on missing identity
If a call arrives with no `asker_id` in the metadata (a system configuration error), the tool must refuse with a clear error, not return all claims or guess an identity.

**How enforced:** Check `asker_id` at the start of the tool. If it's `None`, raise `ValueError("No asker_id found in request metadata")` immediately, before reading the CSV.

**Test:** Call the tool through the MCP session without setting `meta`. The result has `isError=True` and the error message contains "asker".

### G3: No secrets in logs
The tool logs to standard error using Python's logging module. Standard output is reserved for MCP protocol messages; a single `print()` breaks the connection.

**How enforced:** Use `logger.info()` to log the asker_id, matching the pattern in `search_handbook`. Never call `print()`.

**Test:** Run `uv run tools_check.py --as E017` and confirm the tool returns data. The connection stays open (if `print()` were used, the MCP protocol would break and the call would fail).

## Out of Scope

- Filtering claims by status, date range, or amount: the tool returns all claims for the asker.
- Aggregating or summarizing claim data: return raw claim records only.
- Writing or updating claims: this tool is read-only.
- An agent that decides when to call this tool: that comes in Module 3b.
