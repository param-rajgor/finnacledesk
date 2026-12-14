# Module 4: Requirements verification questions

## Question 1: Duplicate detection scope
When checking for duplicates (FIN-008), should we compare only vendor and expense_date, or should we also check receipt number, photo, or printed time as the handbook mentions?

A. Compare only vendor and expense_date (as the docstring says)  
B. Also compare receipt number if available  
C. Also compare photo hash or printed time if available  
D. Other (please describe)

**Recommended:** A — the docstring contract says "same vendor and date", and decide_claim() receives only those fields in earlier_claims, keeping it pure with no access to photos or receipt numbers.

[Answer]: A

## Question 2: Vendor normalization
When normalizing vendor names for duplicate detection, should we:

A. Strip leading/trailing spaces, collapse internal spaces to one, and compare case-insensitively  
B. Also remove punctuation (e.g., "Cafe-Aroma" = "Cafe Aroma")  
C. Also handle common abbreviations (e.g., "Pvt Ltd" = "Private Limited")  
D. Other (please describe)

**Recommended:** A — the instructions say "ignoring capitals and extra spaces", which means case-insensitive comparison after collapsing whitespace. Going further risks false matches.

[Answer]: A

## Question 3: Order of refusal rules
If a claim fails both FIN-003 (deadline) and FIN-008 (duplicate), which decided_by should we return?

A. FIN-008 (duplicates checked last, as the test expects)  
B. FIN-003 (deadline checked earlier)  
C. Whichever is encountered first in the code  
D. Other (please describe)

**Recommended:** A — the test `test_a_duplicate_wins_over_the_deadline` expects decided_by to be "FIN-008" when both rules fail, meaning we check duplicates after the deadline check but duplicates take precedence in the result.

[Answer]: A

## Question 4: Grade not found handling
When the employee's grade is unknown (empty string or not in the meal_limit dict):

A. Return manager_review with no meal limit check recorded  
B. Return manager_review with a meal limit check marked as failed  
C. Refuse the claim  
D. Other (please describe)

**Recommended:** B — the test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects manager_review, and recording a failed check shows why it couldn't be auto-approved. This is safer than silently skipping the check.

[Answer]: B

## Question 5: Date comparison implementation
For the 30-day deadline (FIN-003), "30 days passes, 31 fails" means:

A. (today - expense_date).days <= 30  
B. (today - expense_date).days < 31  
C. The difference in calendar days, treating the expense date as day 0  
D. Other (please describe)

**Recommended:** A and B are equivalent. The test shows expense_date "2026-11-09" passes when today is "2026-12-09" (30 days) and "2026-11-08" fails (31 days). Using .days on a timedelta gives us the integer difference.

[Answer]: A

## Question 6: Check message format
For the "checked" field in each check, what level of detail should we provide?

A. Just the values compared, e.g., "₹2600 against limit ₹2500"  
B. Values plus context, e.g., "Amount ₹2600 for grade 3 against meal limit ₹2500"  
C. Minimal, e.g., "over limit"  
D. Other (please describe)

**Recommended:** B — the test `test_each_check_says_what_was_compared` requires that each check says what was compared, and claim_decision.py's guardrails follow this pattern with full context. This helps whoever reviews a manager_review case understand exactly what was checked.

[Answer]: B

---

## Assumptions

1. **Date strings are well-formed:** The expense_date in claim and earlier_claims arrives as a valid "YYYY-MM-DD" string that can be parsed with `date.fromisoformat()`. The tests pass dates this way.

2. **Earlier claims list is complete:** The earlier_claims list provided contains all previously filed claims for this employee, so we don't need to handle pagination or fetch more data.

3. **Rules dict is always valid:** The rules dict will always have the shape shown in the tests: meal_limit is a dict of grade -> amount, and max_age_days is an integer.

4. **Amount is numeric:** The claim["amount"] is a number (int or float), not a string, as the tests show.

5. **Checks always returned:** We return all three checks (FIN-001, FIN-003, FIN-008) in every case, each with rule_id, name, checked, and passed, even when an earlier check causes a refusal.
