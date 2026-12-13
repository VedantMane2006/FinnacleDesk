# Module 4: Execution Plan

## Files to Change

### `claim_rules.py`
**Current state:** The `decide_claim()` function exists as a stub with `raise NotImplementedError`.

**Changes:** Replace the `NotImplementedError` with the full implementation:
1. Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` for efficient duplicate lookup
2. Parse the claim's `expense_date` string to a `date` object
3. Run three checks in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate)
4. Determine the decision and decided_by based on which checks passed or failed
5. Return the result dictionary with decision, decided_by, and the three checks

**Why only this file:** The contract is already defined in the docstring, and all the given files (`claim_decision.py`, tests, etc.) expect this exact function signature and return shape. No other file needs to change.

## Tests to Write
None. The locked test file `tests/test_module4.py` has 11 tests covering all paths. If I want additional tests (for example, edge cases like a claim with an empty vendor string), I'll add them in a new file `tests/test_module4_extra.py`, but the module's scope doesn't require this.

## Tests to Run
1. `uv run pytest tests/test_module4.py` — the 11 locked tests for `decide_claim()`
2. `uv run pytest` — all tests including earlier modules (to confirm no regressions)
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — end-to-end test through the chat API
4. `uv run check.py` — the desk's own checks (typing, linting, formatting)

## What I Will Not Do
- Change the locked test file `tests/test_module4.py`
- Change any given file: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`
- Add configuration, logging, or error handling beyond what the docstring specifies
- Build a command-line tool or UI for testing `decide_claim()` directly (the existing `ask.py` and tests are sufficient)
- Add extra features like claim history analysis or reporting (suggest at Finish if useful)

## Implementation Order
1. Write the duplicate set builder (normalize vendor, pair with date)
2. Write the three check functions (FIN-001, FIN-003, FIN-008), each returning a check dictionary
3. Write the decision logic (which check failed determines decision and decided_by)
4. Assemble the return dictionary
5. Run tests and fix any issues

This is one unit of work: a single function in a single file, deliverable in one turn.
