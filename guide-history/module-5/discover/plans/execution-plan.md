# Execution Plan: Module 5

## Files to change

### `links.py` (modify)
Fill in the four empty functions:

1. **`sign(payload, key)`** - Calculate HMAC-SHA256 signature
   - Import `hmac` and `hashlib` modules
   - Encode the payload string as UTF-8 bytes
   - Calculate HMAC-SHA256 using the key
   - Return the digest as 64 lowercase hexadecimal characters

2. **`make_token(claim_id, decision, expires_at, key)`** - Assemble the token
   - Join claim_id, decision, and expires_at with dots to form the payload
   - Call `sign()` to get the signature
   - Return the payload with the signature appended: `{payload}.{signature}`

3. **`check_token(token, key, now)`** - Validate the token
   - Split the token by dots; must have exactly 4 parts
   - Validate each part's format:
     - claim_id matches pattern `EXP-\d+` (EXP- followed by one or more digits)
     - decision is either "approve" or "reject"
     - expiry is 1-12 digits
     - signature is exactly 64 lowercase hexadecimal characters
   - Recalculate the signature by calling `sign()` on the first three parts
   - Compare signatures using `hmac.compare_digest()` (constant-time comparison)
   - If signature doesn't match or format is wrong: return `("invalid", "", "")`
   - If signature matches but `now >= int(expiry)`: return `("expired", claim_id, decision)`
   - Otherwise: return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Record the first decision
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
   - Parameters: `(new_status, "manager", claim_id, "manager_review")`
   - Get the cursor's row count to see how many rows changed
   - Return `True` if row count is 1 (this was first), `False` if 0 (already decided or not waiting)
   - Do not commit or rollback

## Tests to verify

### Unit tests (locked, do not modify)
Run `uv run pytest tests/test_module5.py` to verify:
- Signature generation with HMAC-SHA256
- Good tokens are accepted
- Changed tokens are refused
- Expired tokens are detected
- First click records the decision
- Second click changes nothing
- Non-waiting claims are never changed

### Integration tests
Run `uv run pytest` to verify all earlier module tests still pass.

### Manual testing via CLI
- `uv run approvals.py list` - Shows waiting claims with their links
- `uv run approvals.py decide "<link>"` - Records decision from a link

### Code quality
Run `uv run check.py` to verify formatting and style.

## What we will NOT do

- We will not modify any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- We will not add web endpoints or change routing (they already exist)
- We will not modify the database schema (the claims table already exists)
- We will not change how the secret key is generated or stored (handled by `approvals.py`)
- We will not add logging or error messages beyond what the function contracts specify
- We will not add additional validation beyond what the requirements specify

## Order of implementation

1. Import the required modules at the top of `links.py`
2. Implement `sign()` first (needed by `make_token()` and `check_token()`)
3. Implement `make_token()` (straightforward assembly using `sign()`)
4. Implement `check_token()` (most complex: validation and signature verification)
5. Implement `record_decision()` (database UPDATE with row count check)
6. Run tests after all four are complete
