# Module 4 Code Generation Plan

## Steps

- [x] **Step 1:** Add a helper function `_normalize_vendor(vendor: str) -> str` that takes a vendor name, strips leading/trailing spaces, collapses internal whitespace to single spaces using `" ".join(vendor.split())`, and returns it lowercased. This helper keeps the duplicate check logic clean.

- [x] **Step 2:** In `decide_claim()`, parse the claim's `expense_date` string to a `date` object using `date.fromisoformat(claim["expense_date"])`. Store it in a variable for use in both the age check and the duplicate check.

- [x] **Step 3:** Build the duplicate detection set before any checks run. Create a set of tuples: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`. This gives us O(1) lookup for each claim.

- [x] **Step 4:** Initialize an empty list `checks = []` to collect the three check results.

- [x] **Step 5:** Implement FIN-001 (meal limit check). Look up `rules["meal_limit"].get(claim["grade"])` to get the limit for the employee's grade. If the grade is not found (returns None) or the grade is an empty string, the check fails. Otherwise, compare `claim["amount"] <= meal_limit`. Append a check dict with `rule_id="FIN-001"`, `name="Meal limit for grade"`, `checked=` a string describing the amount, grade, and limit (or "unknown grade"), and `passed=` the boolean result.

- [x] **Step 6:** Implement FIN-003 (deadline check). Calculate the age: `age_days = (today - expense_date_obj).days`. Compare with `rules["max_age_days"]`: passes if `age_days <= max_age_days`. Append a check dict with `rule_id="FIN-003"`, `name="Submission deadline"`, `checked=` a string with the expense date, today's date, and the age in days, and `passed=` the boolean result.

- [x] **Step 7:** Implement FIN-008 (duplicate check). Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])` and check if `(normalized_vendor, claim["expense_date"])` is in the duplicate set. The check passes if it's NOT in the set (not a duplicate). Append a check dict with `rule_id="FIN-008"`, `name="Not a duplicate"`, `checked=` a string describing the vendor and date being checked, and `passed=` the boolean result.

- [x] **Step 8:** Implement the decision logic. First, check if FIN-008 failed (duplicate): if so, return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`. Second, check if FIN-003 failed (deadline): if so, return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`. Third, check if all three checks passed: if so, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`. Otherwise (FIN-001 failed or unknown grade), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`.

- [x] **Step 9:** Remove the `raise NotImplementedError()` line after adding the implementation.

- [x] **Step 10:** Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass. If any fail, debug and fix before proceeding.

- [x] **Step 11:** Run `uv run pytest` to verify no regression in earlier modules' tests.

- [x] **Step 12:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and verify the output includes "Approved automatically (AUTO-001)".

- [x] **Step 13:** Run `uv run check.py` and verify all checks pass (linter, formatter, type checker).

- [x] **Step 14:** Write a short test report quoting the real output from steps 10, 11, 12, and 13.

## Test Report

**Step 10 - Module 4 unit tests:**
```
============================= 11 passed in 0.14s ==============================
```
All 11 tests in test_module4.py pass, covering meal limits by grade, 30-day deadline, duplicate detection with vendor normalization, and decision precedence.

**Step 11 - Regression tests:**
```
43 passed in 36.85s
```
All tests pass, including earlier modules. No regressions introduced.

**Step 12 - Integration test:**
Filing RC-14.png as E012 and confirming with "Yes, file it" produces:
```
"reply": "**Approved automatically (AUTO-001).** Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800.
```
The claim passes all three rules (FIN-001, FIN-003, FIN-008) and is approved automatically.

**Step 13 - Code quality:**
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```
All linter, formatter, and system checks pass.
