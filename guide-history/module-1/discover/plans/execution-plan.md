# Execution Plan - Module 1

## Scope
Implement the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` to call Gemini API with retry logic and return structured results with accurate token counts.

## Files to Modify

### 1. `gemini_client.py`
**Changes:**
- Keep all existing imports, constants, and the `@traceable` decorator (no changes to those)
- Replace the `raise NotImplementedError(...)` line in `call_gemini()` with the implementation
- Add a helper function `_make_gemini_call()` decorated with `@retry` from tenacity
- Implement duration tracking in `call_gemini()`: record `start_time = time.time()` before calling the helper function, then calculate `duration = time.time() - start_time` after the helper returns (or raises). This captures the total elapsed time including all retry attempts and wait periods.
- Implement token extraction with validation from `response.usage_metadata`: check that `prompt_token_count`, `candidates_token_count`, and `total_token_count` attributes exist on the usage_metadata object; if any are missing, raise an appropriate error
- Implement exception handling to raise `GeminiAPIError` after retries exhausted

**Why this file:** This is the only file in scope per module requirements. All the infrastructure (handler, server, CLI, tests) already exists and works.

## Tests to Write

No new test files needed. The module provides complete test coverage in `tests/test_module1.py` (locked file):
- `test_it_returns_the_answer` - verifies reply text
- `test_it_returns_the_real_token_counts` - verifies token extraction
- `test_it_sends_the_question_and_the_instruction` - verifies API call parameters
- `test_it_reports_how_long_the_call_took` - verifies duration tracking
- `test_a_failure_is_retried` - verifies retry on failure
- `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit
- `test_live_gemini_answers` - manual verification with real API (skipped by default)

## Tests to Run

After implementation:
1. **Unit tests:** `uv run pytest tests/test_module1.py` (all 6 non-live tests must pass)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` (verify real reply and tokens > 0)
3. **Integration test:** `uv run check.py` (all 7 checks must show PASS)

## What We Will Not Do

- **Not changing:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, or any other existing files
- **Not changing:** The locked test file `tests/test_module1.py`
- **Not changing:** Library versions in `pyproject.toml`
- **Not changing:** The `@traceable` decorator line or its parameters
- **Not adding:** Conversation history handling (that's Module 3)
- **Not adding:** Image/multimodal support (not in scope)
- **Not adding:** Streaming support (tests expect single response)
- **Not adding:** Custom retry strategies beyond what's specified
- **Not adding:** Caching or rate limiting
- **Not adding:** Additional logging beyond retry attempts

## Implementation Order

1. Create helper function `_make_gemini_call(message_text, system_instruction)` with the `@retry` decorator from tenacity
2. Implement the actual Gemini API call inside the helper: create client, call generate_content, return response object
3. Implement `call_gemini()` body:
   - Record `start_time = time.time()` at the very beginning
   - Wrap the call to `_make_gemini_call()` in try/except to catch tenacity.RetryError
   - If RetryError is caught, raise `GeminiAPIError("Gemini unavailable after 3 attempts")`
   - Calculate `duration = time.time() - start_time` after success or before raising GeminiAPIError (so duration includes all retry time)
4. Extract and validate token counts from response:
   - Check that `response.usage_metadata` has `prompt_token_count`, `candidates_token_count`, `total_token_count`
   - If any field is missing, raise an error with a descriptive message
   - Build the usage_metadata dict with the three token counts
5. Add logging for retry attempts inside `_make_gemini_call()` using the existing logger at INFO level
6. Test with unit tests: `uv run pytest tests/test_module1.py`
7. Test with CLI and check.py: `uv run ask.py` and `uv run check.py`
8. Verify no keys in staged files with the grep command from checklist

## Risk Assessment

**Low risk:** 
- Single function implementation in one file
- Comprehensive test coverage already exists
- No database, network config, or infrastructure changes
- All dependencies already installed and specified

**Mitigation:**
- Tests use fake Gemini client, so no API key needed for unit tests
- Real API test is marked as "live" and skipped by default
- If real API fails, we have clear error messages and logging to diagnose
