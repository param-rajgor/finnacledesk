# Module 4 Execution Plan

## Files to change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError()` in `decide_claim()` with the implementation of the three rules. This is the only application code file that changes in this module.

**What we'll add:**
- Helper function to normalize vendor names (lowercase, collapse spaces)
- Build a set of normalized (vendor, date) pairs from earlier_claims for fast duplicate lookup
- FIN-001 check: look up the meal limit for the employee's grade, compare with claim amount
- FIN-003 check: parse expense_date, compute age in days, compare with max_age_days
- FIN-008 check: normalize the claim's vendor, check if (vendor, date) is in the duplicate set
- Decision logic: refuse if deadline fails (unless duplicate also fails), refuse if duplicate fails, approve if all pass, otherwise manager_review
- Build the checks list with rule_id, name, checked description, and passed boolean for each rule
- Return the structured dict with decision, decided_by, and checks

## Tests to run

### Unit tests
`uv run pytest tests/test_module4.py` — the 11 locked tests that cover all three rules, edge cases, and the return structure.

### Integration test
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` — read the receipt and show what was extracted
2. `uv run ask.py "Yes, file it" --as E012` — file the claim and check the result is "Approved automatically (AUTO-001)"

### Regression tests
`uv run pytest` — all tests from earlier modules must still pass.

### Code quality
`uv run check.py` — linter, formatter, type checker must all pass.

## What we will not do

- **Don't change the given files:** claim_decision.py, receipt_reader.py, receipt_flow.py, claims_store.py, handler.py, and tests/test_module4.py are locked.
- **Don't add AI calls or file I/O:** decide_claim() stays pure, taking only its four arguments.
- **Don't add extra features:** No logging, no caching, no additional rules beyond FIN-001, FIN-003, and FIN-008. The module's scope is filling in this one function.
- **Don't optimize prematurely:** The duplicate check uses a set for O(1) lookup as required; beyond that, keep it simple and readable.
