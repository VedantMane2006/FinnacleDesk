# Module 5: Execution plan

## Files to change

### 1. `links.py` (modify)
Implement the four empty functions:

- **`sign(payload: str, key: bytes) -> str`**: Use Python's `hmac` module with SHA256 to compute the signature, returning the hexdigest (64 lowercase hex characters).

- **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**: Build the payload as `f"{claim_id}.{decision}.{expires_at}"`, call `sign()` to get the signature, and return `f"{payload}.{signature}"`.

- **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**: Split the token on dots, validate the structure (4 parts: claim_id matches EXP-\d+, decision is "approve" or "reject", expiry is 1-12 digits, signature is 64 hex characters). Compute the expected signature for the first three parts using `sign()`, compare it to the provided signature using `hmac.compare_digest()`. Check if `now >= expires_at`. Return the appropriate outcome tuple.

- **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**: Execute `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` with parameters `(new_status, claim_id)`. Check the cursor's `rowcount`: return True if it's 1 (first click), False if it's 0 (already decided or not waiting).

## Tests to run

1. **`uv run pytest tests/test_module5.py`**: The locked tests for this module
2. **`uv run pytest`**: All tests including earlier modules
3. **`uv run approvals.py list`**: Verify a waiting claim shows with Approve and Reject links
4. **`uv run approvals.py decide "<link>"`**: Test the first click records, second click reports "already recorded"
5. **`uv run check.py`**: The project's lint and format checks

## What we will not do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add new database tables or modify the schema
- Change the token format or signature algorithm
- Add logging or error messages to the four functions (they return values; callers handle messaging)
- Write extra tests (the locked tests define the complete contract)

