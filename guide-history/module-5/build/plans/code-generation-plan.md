# Code Generation Plan: Module 5

## Implementation steps

### Step 1: Add imports
- [x] Import `hmac` module (for HMAC calculation)
- [x] Import `hashlib` module (for SHA256 algorithm)
- [x] Import `re` module (for regex pattern matching claim IDs)

### Step 2: Implement `sign(payload, key)` function
- [x] Encode the payload string as UTF-8 bytes: `payload.encode("utf-8")`
- [x] Create HMAC object with key, payload bytes, and SHA256: `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Get the hexadecimal digest: `.hexdigest()`
- [x] Return the hex string (automatically lowercase)

### Step 3: Implement `make_token(claim_id, decision, expires_at, key)` function
- [x] Create payload by joining the three parts: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return token: `f"{payload}.{signature}"`

### Step 4: Implement `check_token(token, key, now)` function
- [x] Split token by dots: `parts = token.split(".")`
- [x] Check if exactly 4 parts exist; if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, signature = parts`
- [x] Validate claim_id format using regex `^EXP-\d+$`; if invalid, return `("invalid", "", "")`
- [x] Validate decision is "approve" or "reject"; if invalid, return `("invalid", "", "")`
- [x] Validate expiry_str is 1-12 digits using regex `^\d{1,12}$`; if invalid, return `("invalid", "", "")`
- [x] Validate signature is exactly 64 hex characters using regex `^[0-9a-f]{64}$`; if invalid, return `("invalid", "", "")`
- [x] Recalculate expected signature: `expected_sig = sign(f"{claim_id}.{decision}.{expiry_str}", key)`
- [x] Compare signatures using `hmac.compare_digest(signature, expected_sig)`; if not equal, return `("invalid", "", "")`
- [x] Convert expiry to integer: `expiry = int(expiry_str)`
- [x] Check if expired: if `now >= expiry`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 5: Implement `record_decision(conn, claim_id, new_status)` function
- [x] Execute UPDATE with parameterized query: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = ?`
- [x] Parameters: `(new_status, "manager", claim_id, "manager_review")`
- [x] Get cursor's row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` otherwise (use `return cursor.rowcount == 1`)

### Step 6: Verify all functions
- [x] Run `uv run pytest tests/test_module5.py` - all tests must pass
- [x] Run `uv run pytest` - all earlier tests must still pass
- [x] Run `uv run check.py` - all checks must pass

## Critical requirements to verify

Before marking this stage complete, verify:

1. **`hmac.compare_digest` is used** - Never use `==` for signature comparison (timing attack prevention)
2. **One guarded UPDATE** - The WHERE clause includes `status = 'manager_review'`, and we check rowcount, not read-then-write
3. **No commit in record_decision** - The function doesn't call `conn.commit()` or `conn.rollback()`
