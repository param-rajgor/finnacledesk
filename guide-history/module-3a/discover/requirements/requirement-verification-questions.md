# Requirements Verification Questions - Module 3a

## Questions

### Q1: Error handling for missing asker
When a call comes with no asker_id in the metadata, should the tool raise a specific exception type or just return a RuntimeError with a descriptive message?

**Options:**
A. Raise a ValueError with message "No asker_id found in request metadata"
B. Raise a RuntimeError with message "Asker identification is required"
C. Raise a custom exception with a detailed message
D. Other (please describe)

**Recommended:** A - ValueError is appropriate for missing required data, and the message is clear.

[Answer]:A

---

### Q2: Empty result handling
When an employee has no expense claims (like a new employee or unknown employee_id), should the tool:

**Options:**
A. Return an empty list `[]`
B. Return an error message
C. Raise an exception
D. Other (please describe)

**Recommended:** A - An empty list is clean JSON and matches how search results work (zero results is valid).

[Answer]: A

---

### Q3: Date sorting for "newest first"
The CSV has two date fields: `expense_date` (when the expense occurred) and `submitted_on` (when the claim was filed). Which should determine "newest first"?

**Options:**
A. Sort by `expense_date` descending
B. Sort by `submitted_on` descending
C. Sort by `claim_id` descending (assuming sequential IDs)
D. Other (please describe)

**Recommended:** A - "Newest" typically means when the expense happened, which matters more for finance tracking.

[Answer]:A

---

### Q4: CSV field handling
The CSV has a `decided_by` field that is empty for pending claims. Should the tool:

**Options:**
A. Include the field with empty string when it's empty
B. Include the field with `null` when it's empty
C. Omit the field entirely when it's empty
D. Other (please describe)

**Recommended:** A - Return all fields as-is from the CSV, so the data structure is consistent.

[Answer]:A

---

### Q5: Logging level
When the tool is called, should it log the asker_id at which level?

**Options:**
A. logger.info() - same as search_handbook does
B. logger.debug() - since this is more sensitive data
C. Don't log the asker at all for privacy
D. Other (please describe)

**Recommended:** A - Consistency with the existing search_handbook pattern, and audit trails matter in finance.

[Answer]:A

---

### Q6: Amount field format
The CSV has amounts like 650, 900, 4200. Should the tool:

**Options:**
A. Return them as integers
B. Return them as floats with two decimal places (650.00)
C. Return them as strings to avoid precision issues
D. Other (please describe)

**Recommended:** A - The CSV has integers, so keep them that way; changing format is unnecessary work.

[Answer]:A

---

## Assumptions

I'm assuming these points unless you tell me otherwise:

1. **CSV structure is stable:** The fields in `expense_claims.csv` match what the tests expect and won't change during this module.

2. **Employee IDs are case-sensitive:** "E017" and "e017" are different. The tool will match exactly.

3. **CSV location:** The file is at `data/expense_claims.csv` relative to the project root, same level as `server.py` runs from.

4. **No CSV errors:** The CSV is well-formed. The tool doesn't need to handle malformed CSV, missing files, or corrupt data (those are infrastructure issues, not tool logic).

5. **One tool, one file change:** Only `finnacle_mcp_server/server.py` changes. No new Python modules or utility files.

6. **UTF-8 encoding:** The CSV is UTF-8, same as the handbook data.

7. **MCP meta behavior:** The `ctx.request_context.meta` object works as documented in the given code, using getattr() to read attributes.

Please confirm your answers and let me know if any assumptions are wrong.
