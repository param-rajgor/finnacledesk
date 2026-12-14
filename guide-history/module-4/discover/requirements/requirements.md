# Module 4 Requirements: decide_claim()

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether a confirmed claim is approved, refused, or sent to a manager, using three finance rules applied in code, not by an AI. This keeps the decision safe from prompt injection: a receipt can't talk the system into approving a claim that breaks the rules.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. The limits are in the rules dict: Grade 1 is ₹1,500, Grade 2 is ₹2,000, Grade 3 is ₹2,500. If the grade is unknown (empty string or not in the meal_limit dict), the check fails and the claim goes to manager review.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR2: Check 30-day deadline (FIN-003)
The expense must be at most 30 calendar days old. Parse the expense_date string to a date object and compare it with today as dates, not text: `(today - expense_date).days <= 30` passes, 31 days fails. A claim past the deadline is refused with decided_by "FIN-003".

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR3: Check for duplicates (FIN-008)
A claim is a duplicate if an earlier claim for this employee has the same vendor and expense date. Normalize vendor names by stripping spaces, collapsing internal spaces to one, and comparing case-insensitively. Build a set of normalized (vendor, date) pairs once from earlier_claims, so each check is one lookup. A duplicate is refused with decided_by "FIN-008". If both the deadline and duplicate checks fail, FIN-008 takes precedence.

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

### FR4: Return structured result
Return a dict with `decision` ("approved", "refused", or "manager_review"), `decided_by` (the rule ID or ""), and `checks` (a list of three dicts, one per rule). Each check has `rule_id`, `name`, `checked` (what was compared, with values and context), and `passed` (boolean). All three checks are returned even if an early one fails.

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

### FR5: Approve only when all rules pass
A claim is approved with decided_by "AUTO-001" only if all three checks pass. Anything not clearly fine (over the limit, unknown grade, past deadline, duplicate) goes to manager_review or is refused. Never approve a claim that fails any check.

**Test:** All tests collectively enforce this.

## Guardrails

**G1: No side effects in decide_claim()** — The function is pure: no AI call, no file read, no database query, no clock. Everything it needs arrives as arguments. This makes the function easy to test, and impossible for external input (like receipt text) to influence the decision.

**How enforced:** The function signature takes only four arguments (claim, rules, earlier_claims, today) and returns a dict. No imports of AI libraries, file I/O, or time modules are allowed. The tests run with no external dependencies.

**G2: Duplicates are fast** — Building a set of (vendor, date) pairs once from earlier_claims means each duplicate check is O(1), not O(n). This keeps the desk responsive even with hundreds of earlier claims.

**How enforced:** Code review will verify a set is built once before the duplicate check, not a loop over earlier_claims for each claim.

**G3: Dates compared as dates, not text** — Comparing "2026-11-08" < "2026-12-09" as strings works, but only by accident. Using `date.fromisoformat()` and timedelta.days is explicit and safe.

**How enforced:** The code will parse expense_date with `date.fromisoformat()` and compute `(today - expense_date).days`, never comparing strings.

**G4: Manager review is the safe fallback** — Any ambiguous case (unknown grade, missing limit) goes to manager_review, never to approved. Only "refused" for a clear violation (deadline, duplicate).

**How enforced:** The logic will return "manager_review" for any unknown grade or missing meal limit, and will only return "approved" if all three checks explicitly pass.

## How requirements will be tested

- **Unit tests in test_module4.py:** 11 locked tests cover all three rules, edge cases (at the limit, one rupee over, 30 vs 31 days), duplicate precedence, and unknown grades. All must pass.

- **Integration test with real receipt:** Filing RC-14.png as E012 and confirming it must result in "Approved automatically (AUTO-001)", showing the function integrates correctly with claim_decision.py's guardrails.

- **Code quality:** `uv run check.py` must pass, ensuring the code follows the project's style and has no linter errors.

- **No regression:** `uv run pytest` must pass all tests, including those from earlier modules, proving we haven't broken existing functionality.
