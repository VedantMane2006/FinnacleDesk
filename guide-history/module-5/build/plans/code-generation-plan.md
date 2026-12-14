# Module 5: Code generation plan

## Step 1: Import required modules
- [x] Add imports at the top of `links.py`: `import hmac`, `import hashlib`, and `import re`

## Step 2: Implement sign() function
- [x] Create the HMAC object using `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexadecimal digest (64 lowercase hex characters)

## Step 3: Implement make_token() function
- [x] Build the payload string: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the complete token: `f"{payload}.{signature}"`

## Step 4: Implement check_token() function - structure validation
- [x] Split the token on dots: `parts = token.split(".")`
- [x] Check if there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expiry_str, provided_sig = parts`

## Step 5: Implement check_token() function - pattern validation
- [x] Validate claim_id matches `EXP-\d+` pattern using regex
- [x] Validate decision is exactly "approve" or "reject"
- [x] Validate expiry_str is 1-12 digits using regex
- [x] Validate provided_sig is exactly 64 hexadecimal characters using regex
- [x] If any validation fails, return `("invalid", "", "")`

## Step 6: Implement check_token() function - signature verification
- [x] Parse expiry_str to integer: `expires_at = int(expiry_str)`
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare using timing-safe comparison: `hmac.compare_digest(expected_sig, provided_sig)`
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 7: Implement check_token() function - expiry check
- [x] Check if `now >= expires_at`
- [x] If expired, return `("expired", claim_id, decision)`
- [x] If all checks pass, return `("ok", claim_id, decision)`

## Step 8: Implement record_decision() function
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Check the rowcount: `return cursor.rowcount == 1`
- [x] Do not call `conn.commit()`

## Step 9: Run the locked tests
- [x] Run `uv run pytest tests/test_module5.py` and verify all tests pass

## Step 10: Run all tests
- [x] Run `uv run pytest` and verify all tests including earlier modules pass

## Step 11: Run check.py
- [x] Run `uv run check.py` and verify all checks pass

## Step 12: Test with approvals.py commands
- [x] Run `uv run approvals.py list` to see a waiting claim with links
- [x] Run `uv run approvals.py decide "<approve link>"` and verify it prints "Decision recorded: approved"
- [x] Run the same decide command again and verify it prints "Decision already recorded"

