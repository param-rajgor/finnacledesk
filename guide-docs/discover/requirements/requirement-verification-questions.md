# Requirement Verification Questions: Module 5

Based on your module prompt, the given files and the locked tests, I need to implement four functions in `links.py` to handle signed approval links and enforce "first click wins". The contracts are clear from the docstrings and tests.

Before writing the requirements, I want to confirm a few details:

## Question 1: Token format validation
The token format is `claim_id.decision.expiry.signature`. Claim IDs follow the pattern `EXP-` followed by digits (like `EXP-0035`). Should `check_token()` enforce this exact pattern, or accept any claim_id format as long as the signature matches?

**Options:**
- A. Enforce the EXP-NNNN pattern strictly (recommended: the tests show this pattern, and the docstring says "claim IDs look like EXP-0035")
- B. Accept any non-empty claim_id as long as the token has four dot-separated parts
- C. Other (please describe)

**Why I recommend A:** The docstring explicitly mentions "claim IDs look like EXP-0035" and the tests use this pattern consistently, suggesting it's part of the validation contract.

[Answer]:A

---

## Question 2: Error handling for database operations
The `record_decision()` function updates the claims table. If the claim_id doesn't exist in the database at all (not just wrong status), should the function:

**Options:**
- A. Return False, treating it the same as "already decided" (recommended: simpler, and the row count will be 0 either way)
- B. Raise an exception to distinguish "not found" from "already decided"
- C. Other (please describe)

**Why I recommend A:** The function's contract says it returns True if first, False otherwise. A missing claim naturally gives row count 0, same as wrong status, so False is consistent.

[Answer]:A

---

## Question 3: Signature calculation
The signature is HMAC-SHA256 over the payload "claim_id.decision.expiry" (the first three parts joined by dots). Should the payload be encoded as UTF-8 when calculating the HMAC?

**Options:**
- A. Yes, encode the payload string as UTF-8 bytes (recommended: standard practice for HMAC over text)
- B. Use ASCII encoding
- C. Other (please describe)

**Why I recommend A:** Python's HMAC expects bytes, and UTF-8 is the standard encoding for text. The docstring says "payload (as UTF-8)".

[Answer]:A

---

## Assumptions

These points are clear from the given files and tests, so I'll proceed on these assumptions unless you tell me otherwise:

1. **Signature length:** The signature is exactly 64 hexadecimal characters (32 bytes in hex), all lowercase.

2. **Decision values:** The only valid decision values are "approve" and "reject" (shown in tests and `approvals.py`).

3. **Expiry check:** A token is expired when `now >= expiry` (the boundary is included as expired, as shown in test_an_expired_link_is_refused).

4. **Status values:** The only status we check for in `record_decision()` is `'manager_review'`; other statuses mean "not waiting" and return False.

5. **No transaction management in record_decision():** The function runs inside a transaction managed by `approvals.py` and must not call commit() or rollback().

6. **Return types:** `sign()` returns a 64-character hex string, `make_token()` returns the full token string, `check_token()` returns a 3-tuple of strings, and `record_decision()` returns a boolean.

Please fill in your answers above, or tell me if any assumptions are wrong.
