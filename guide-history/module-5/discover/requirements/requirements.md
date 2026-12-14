# Requirements: Module 5 - Signed Links and "First Click Wins"

## Goal

Enable the manager to approve or reject expense claims through signed links that cannot be forged or replayed. Each claim can be decided exactly once, even if the manager clicks multiple times or if two clicks arrive at the same moment.

## Functional Requirements

### FR1: Generate signed approval tokens
The system shall provide a function `sign(payload, key)` that creates an HMAC-SHA256 signature of the payload using the secret key, returned as 64 lowercase hexadecimal characters.

**How tested:** Unit test checks that `sign("EXP-0035.approve.1800172800", KEY)` produces the expected hex string, that different inputs produce different signatures, and that all characters are valid hex digits.

### FR2: Create approval link tokens
The system shall provide a function `make_token(claim_id, decision, expires_at, key)` that assembles a token in the format `claim_id.decision.expiry.signature`, where the signature is calculated by calling `sign()` over the first three parts joined by dots.

**How tested:** Unit test checks that a token has the correct format (four dot-separated parts), starts with the claim_id and decision, and passes validation in `check_token()`.

### FR3: Validate approval link tokens
The system shall provide a function `check_token(token, key, now)` that validates a token and returns a 3-tuple `(outcome, claim_id, decision)`:
- Returns `("invalid", "", "")` if the token has the wrong format (not four dot-separated parts; claim_id doesn't match pattern EXP-digits; decision is not "approve" or "reject"; expiry is not 1-12 digits; signature is not 64 hex characters), or if the signature doesn't match when recalculated
- Returns `("expired", claim_id, decision)` if the token is valid but `now >= expiry`
- Returns `("ok", claim_id, decision)` if the token is valid and not expired

**How tested:** Unit tests check that a good token returns "ok"; changing any part of the token (signature, decision, claim_id, expiry) returns "invalid"; a token signed with a different key returns "invalid"; badly-formed tokens return "invalid"; and an expired token returns "expired".

### FR4: Record manager decisions with "first click wins"
The system shall provide a function `record_decision(conn, claim_id, new_status)` that records the manager's decision only if the claim is still waiting:
- Executes one UPDATE statement: `SET status = new_status, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- Returns `True` if the update changed one row (this click was first)
- Returns `False` if the update changed zero rows (already decided or not waiting)
- Does not call commit or rollback; the caller manages the transaction

**How tested:** Unit tests use an in-memory database to verify that the first call returns True and updates the status; a second call returns False and changes nothing; and a claim with any status other than 'manager_review' is never changed.

## Guardrails

### G1: Links cannot be forged
**What must never happen:** An attacker must not be able to create a valid approval link without the secret key, or alter any part of an existing link (claim ID, decision, expiry).

**How enforced:** The signature is HMAC-SHA256, a cryptographic message authentication code. Changing even one character in the payload produces a completely different signature. The `check_token()` function recalculates the signature and compares it with `hmac.compare_digest()`, which takes constant time regardless of how many characters match, preventing timing attacks that could reveal partial signature information.

**How tested:** Unit tests verify that changing any character in the token makes it invalid, and that a token signed with a different key is refused.

### G2: Only the first decision counts
**What must never happen:** A second click must not change a claim's decision, even if two clicks arrive at exactly the same moment.

**How enforced:** The `record_decision()` function uses one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`. SQLite executes this atomically: only one UPDATE can find the status as 'manager_review', change it, and commit. The function checks the row count to tell whether this was the first click (1 row changed) or a subsequent click (0 rows changed). There is no separate read-then-write, which would create a race condition.

**How tested:** Unit tests call `record_decision()` twice on the same claim and verify that the second call returns False and the status remains what the first call set. The test for concurrent requests would require integration testing with the web server; the unit test verifies the SQL logic.

### G3: Secrets stay secret
**What must never happen:** The signing key must never appear in logs, error messages, committed code, or public-facing responses.

**How enforced:** The key is stored only in `data/approval.key` (already in `.gitignore`), loaded by `approvals.py`, and passed to our functions as a parameter. Our functions use it only for HMAC calculation and never print, log, or return it. The module checklist includes a key-scanning step before commit.

**How tested:** Manual inspection of code and the pre-commit key check (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"`).

## Summary

This module implements four functions in `links.py` that together ensure approval links are cryptographically signed (preventing forgery) and that each claim's decision is recorded exactly once (preventing replay). The system uses HMAC-SHA256 for signatures and a guarded database UPDATE for atomic "first click wins" behavior.
