# Module 5: Requirements

## Goal
Implement four functions in `links.py` that enable the manager to approve or reject expense claims through cryptographically signed links. These links cannot be forged or tampered with, and each claim can only be decided once—the first click wins, even if multiple clicks arrive simultaneously.

## Functional Requirements

### FR1: Cryptographic signing (sign and make_token functions)
The `sign()` function computes an HMAC-SHA256 signature over a payload string using a secret key, returning the result as 64 lowercase hexadecimal characters. The `make_token()` function creates a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How tested:** The locked test `test_the_signature_is_hmac_sha256_in_hex` verifies that `sign()` produces the correct hex output for known inputs and that different inputs or keys produce different signatures. The test `test_a_good_link_works` verifies that `make_token()` creates properly formatted tokens.

### FR2: Token validation (check_token function)
The `check_token()` function validates a token's structure, signature, and expiry, returning a tuple `(outcome, claim_id, decision)`. The outcome is "invalid" if the token has the wrong form (claim ID must match EXP-\d+, decision must be "approve" or "reject", expiry must be 1-12 digits, signature must be 64 hex characters) or if the signature doesn't match. The outcome is "expired" if the current time is at or after the expiry timestamp. The outcome is "ok" if all checks pass. For "invalid", claim_id and decision are returned as empty strings.

**How tested:** Multiple locked tests verify token validation: `test_a_badly_formed_token_is_refused` checks structure validation, `test_a_changed_letter_is_refused` and `test_a_link_signed_with_another_key_is_refused` verify signature checking, and `test_an_expired_link_is_refused` checks expiry boundary conditions (both `now - 1` and `now` are expired).

### FR3: First-click-wins decision recording (record_decision function)
The `record_decision()` function records the manager's decision using a single guarded UPDATE statement that only changes the claim if its status is still 'manager_review'. The UPDATE sets `status` to the new status (approved or rejected) and `decided_by` to 'manager', but only WHERE `claim_id` matches AND `status = 'manager_review'`. The function returns True if the UPDATE changed a row (this click was first) or False if it changed nothing (someone already decided). The function does not commit; the caller manages the transaction.

**How tested:** The locked test `test_the_first_click_records_the_decision` verifies the first click changes the status correctly, `test_a_second_click_changes_nothing` verifies subsequent clicks return False and leave the status unchanged, and `test_a_claim_that_is_not_waiting_is_never_changed` verifies claims in other statuses are protected.

## Guardrails

### G1: Signature forgery prevention
The signature comparison uses `hmac.compare_digest()`, never `==`, to prevent timing attacks. A timing attack measures how long the comparison takes to learn the signature byte-by-byte. The constant-time comparison prevents this information leak.

**How enforced:** The `check_token()` function uses `hmac.compare_digest(computed_signature, provided_signature)` when comparing the signature extracted from the token against the signature computed from the token's payload.

### G2: Race condition prevention in decision recording
Two simultaneous clicks on different decisions (or the same decision twice) must not both succeed. The database UPDATE statement's WHERE clause includes `status = 'manager_review'`, so only one UPDATE can find a matching row. The rowcount determines whether this click was first without requiring a separate SELECT.

**How enforced:** The `record_decision()` function uses `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))` and returns `cursor.rowcount == 1`. No SELECT precedes this UPDATE, so there is no time-of-check-to-time-of-use gap.

### G3: Key secrecy
The secret key in `data/approval.key` is never logged, printed, or committed to version control. The key is owned by `approvals.py` and passed to our functions as a parameter; we never read or write it directly.

**How enforced:** The functions in `links.py` receive the key as a bytes parameter and use it only within the function scope for HMAC computation. The key is never stored, logged, or returned. The `.gitignore` file (managed outside this module) excludes `data/approval.key`.

