# Requirements - Module 1: Gemini Call Implementation

## Goal
Implement `call_gemini(message_text, system_instruction)` to reliably call Google's Gemini API and return the response with accurate token usage data. The function must handle transient failures with automatic retries and report the true cost (tokens and time) to LangSmith for observability.

## Functional Requirements

### FR1: Call Gemini API correctly
**What:** Use `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create a client, then call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant already defined as "gemini-3.5-flash-lite")
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Why:** This is the standard way to call Gemini with the Google genai library. The API key comes from environment variables (never hardcoded), and the system instruction tells Gemini how to behave.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the correct model, contents, and config are passed.

### FR2: Extract real token counts from the response
**What:** Read three token counts from `response.usage_metadata`:
- `prompt_token_count` → returned as `input_tokens`
- `candidates_token_count` → returned as `output_tokens`
- `total_token_count` → returned as `total_tokens`

Validate that these fields exist in the response before accessing them. If any field is missing, raise an error.

**Why:** LangSmith uses these exact numbers to calculate the cost of each call. Made-up or estimated numbers would give false cost data. Validation ensures we catch unexpected API changes early.

**Test:** `test_it_returns_the_real_token_counts` checks that the returned dict has the correct usage_metadata structure with the values from the response.

### FR3: Return the answer text
**What:** Return `response.text` as the `reply` field. If the response has no text attribute or it's empty, return `""` (empty string).

**Why:** Some Gemini responses might have no text (blocked by safety filters, etc.). The handler can deal with empty replies gracefully.

**Test:** `test_it_returns_the_answer` verifies that the text from the response is returned in the `reply` field.

### FR4: Track call duration including retries
**What:** Measure the total elapsed time from when `call_gemini()` starts until it returns (or raises an error). This includes all retry attempts and wait periods. Return the duration in seconds as a float.

**Why:** Users experience the full time including retries when waiting for FinnacleDesk's answer. This is the true latency metric for the service desk.

**Test:** `test_it_reports_how_long_the_call_took` checks that `duration` is a number >= 0.

### FR5: Retry failed calls automatically
**What:** If `generate_content()` raises any exception, wait and try again. Use tenacity's `@retry` decorator with:
- `stop_after_attempt(3)` - maximum 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)` - wait 1s, then 2s, then 4s between attempts

Log each retry attempt at INFO level to show progress. After 3 failures, raise `GeminiAPIError` with the message "Gemini unavailable after 3 attempts".

**Why:** Gemini can be temporarily overloaded (503 errors) or have transient network issues. Automatic retries with exponential backoff make the desk reliable without manual intervention. Logging shows what's happening during delays.

**Test:** 
- `test_a_failure_is_retried` checks that one failure leads to a successful second attempt
- `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError

### FR6: Return structured result
**What:** Return a dict with three keys:
```python
{
    "reply": str,              # The answer text or ""
    "usage_metadata": {        # Token counts
        "input_tokens": int,
        "output_tokens": int,
        "total_tokens": int
    },
    "duration": float          # Seconds including retries
}
```

**Why:** This structure matches what `handler.py` expects and provides all the data needed for display and observability.

**Test:** All test functions expect this dict structure and access its fields.

## Guardrails

### G1: API key security
**Must never:** Print, log, or write the API key to any file.

**How enforced:** 
- The key is read only via `os.getenv("GEMINI_API_KEY")`
- No code prints or logs the key variable
- The Finish checklist includes a grep check on staged files to catch accidental key commits

**Test:** Manual check with `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit (empty output means pass).

### G2: Preserve traceability
**Must never:** Modify or remove the `@traceable` decorator above `call_gemini()`.

**How enforced:** The decorator line is marked as "given" in the module prompt. Code review will verify it remains unchanged.

**Why:** LangSmith tracing depends on this decorator to record each call with its model, tokens, and cost.

**Test:** Visual inspection of `gemini_client.py` - the `@traceable` line must be identical to the original.

### G3: Accurate token reporting
**Must never:** Estimate, calculate, or make up token counts. Always use the exact values from `usage_metadata`.

**How enforced:** The code reads directly from `response.usage_metadata` fields with validation to ensure they exist.

**Test:** `test_it_returns_the_real_token_counts` verifies the returned counts match what Gemini provided.

### G4: Scope boundary
**Must never:** Modify any files except `gemini_client.py` (and optional new test files).

**How enforced:** The module checklist explicitly lists which files must remain unchanged. Code review will verify.

**Test:** Manual check - only `gemini_client.py` appears in `git diff`.

## Success Criteria Summary

The module passes when:
1. All tests in `tests/test_module1.py` pass (live test skipped)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` prints a reply with token counts > 0
3. `uv run check.py` shows PASS for every check line
4. No API keys found in staged files
