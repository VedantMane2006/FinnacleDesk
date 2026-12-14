# Module 5: Requirement verification questions

## Question 1: Token expiry boundary condition
When a token's expiry timestamp exactly equals the current time (now == expires_at), should it be considered expired or still valid?

**Options:**
- A. Expired (at or after expiry means expired) [RECOMMENDED]
- B. Still valid (only strictly after expiry means expired)
- C. Other (please describe)

**Recommendation:** Option A. The docstring says "now is at or after the expiry", and the locked test `test_an_expired_link_is_refused` checks both `NOW - 1` (clearly expired) and `NOW` (boundary), expecting both to be expired. This matches typical security practice where expiry boundaries are inclusive.

[Answer]: A

## Question 2: Invalid token - return values for claim_id and decision
When check_token() determines a token is invalid (wrong form, bad signature), what should it return for claim_id and decision?

**Options:**
- A. Empty strings for both ("", "") [RECOMMENDED]
- B. The parsed values even if the signature is bad
- C. None for both
- D. Other (please describe)

**Recommendation:** Option A. The docstring explicitly states "For 'invalid', return '' for claim_id and decision", and the locked test confirms this: `assert check_token(bad, KEY, NOW) == ("invalid", "", "")`.

[Answer]: A

## Question 3: Claim ID pattern validation
Should check_token() validate that the claim_id matches the pattern EXP-\d+ (like EXP-0035)?

**Options:**
- A. Yes, enforce the EXP-\d+ pattern [RECOMMENDED]
- B. No, accept any claim_id as long as the token structure is correct
- C. Other (please describe)

**Recommendation:** Option A. The docstring says "wrong form: claim IDs look like EXP-0035", and the TOKEN_PATTERN in approvals.py enforces this with the regex `(EXP-\d+)`. This prevents tokens with malformed claim IDs from being processed.

[Answer]: A

## Question 4: Decision validation
Should check_token() validate that the decision is exactly "approve" or "reject"?

**Options:**
- A. Yes, only "approve" and "reject" are valid [RECOMMENDED]
- B. No, accept any decision string
- C. Other (please describe)

**Recommendation:** Option A. The docstring specifies "the decision is approve or reject", and the TOKEN_PATTERN in approvals.py enforces `(approve|reject)`. The DECISIONS dictionary in approvals.py also only maps these two values.

[Answer]: A

## Question 5: Expiry timestamp validation
Should check_token() validate that the expiry is a reasonable number (1 to 12 digits as shown in TOKEN_PATTERN)?

**Options:**
- A. Yes, enforce 1-12 digits for the expiry [RECOMMENDED]
- B. No, accept any integer-parseable string
- C. Other (please describe)

**Recommendation:** Option A. The TOKEN_PATTERN in approvals.py uses `(\d{1,12})` for the expiry field, ensuring it's a reasonable Unix timestamp. This prevents overflow issues and clearly invalid values like negative numbers or excessively long strings.

[Answer]: A

## Question 6: Signature comparison timing safety
The rules require using hmac.compare_digest instead of == to prevent timing attacks. Should this apply only to the final signature comparison, or to all string comparisons in check_token()?

**Options:**
- A. Only the signature comparison uses hmac.compare_digest; other validations can use normal comparisons [RECOMMENDED]
- B. All string comparisons should use constant-time comparison
- C. Other (please describe)

**Recommendation:** Option A. Timing-safe comparison is critical for the signature because an attacker could learn the correct signature byte-by-byte through timing measurements. For the claim ID, decision, and expiry fields, normal validation is fine since these are not secret values and their validation doesn't leak information about the key.

[Answer]: A

---

## Assumptions
1. The HMAC signature is always lowercase hexadecimal (64 characters), matching Python's hmac.hexdigest() default output.
2. The payload for signing is the three parts joined with dots, encoded as UTF-8: "claim_id.decision.expires_at".
3. record_decision() should not raise exceptions for normal cases (claim already decided, claim doesn't exist); it simply returns False and lets the caller handle it.
4. The WHERE clause in record_decision() checks both claim_id match AND status = 'manager_review', so claims in other statuses (approved, rejected, refused) are never changed.
5. The module's scope is strictly the four functions in links.py; no changes to the web pages, database schema, or other files.

