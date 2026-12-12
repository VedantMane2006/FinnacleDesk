# Code Generation Plan - Module 1

## Overview
Implement `call_gemini()` function body in `gemini_client.py` with retry logic, duration tracking, and token validation.

## Steps

### Step 1: Create the retry-decorated helper function
- [x] Add `_make_gemini_call(message_text: str, system_instruction: str)` function above `call_gemini()`
- [x] Decorate it with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] Inside the function:
  - [x] Log the attempt: `logger.info(f"Calling Gemini API (attempt in progress)...")`
  - [x] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - [x] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
  - [x] Return the response object
- [x] This function raises exceptions on failure, which tenacity will catch and retry

**Why:** Tenacity's `@retry` decorator needs to wrap the actual API call. When `generate_content()` raises an exception, tenacity catches it, waits according to the exponential backoff schedule (1s, 2s, 4s), and tries again. After 3 total attempts, it raises `tenacity.RetryError`.

### Step 2: Implement duration tracking setup
- [x] At the very start of `call_gemini()` function body, record start time: `start_time = time.time()`

**Why:** We need to capture time before any work happens. This timestamp stays outside the try/except so we can calculate duration even if the call fails.

### Step 3: Call the helper with exception handling
- [x] Import tenacity's RetryError at the top: `from tenacity import retry, stop_after_attempt, wait_exponential, RetryError`
- [x] Wrap the helper call in a try block: `try: response = _make_gemini_call(message_text, system_instruction)`
- [x] Add except block for RetryError: `except RetryError as e:`
  - [x] Calculate duration: `duration = time.time() - start_time`
  - [x] Log the failure: `logger.error(f"Gemini API failed after 3 attempts, took {duration:.2f}s")`
  - [x] Raise GeminiAPIError: `raise GeminiAPIError("Gemini unavailable after 3 attempts")`
- [x] Add a general except block for any other unexpected exceptions: `except Exception as e:`
  - [x] Calculate duration: `duration = time.time() - start_time`
  - [x] Log the error: `logger.error(f"Unexpected error calling Gemini: {e}")`
  - [x] Raise GeminiAPIError: `raise GeminiAPIError(f"Failed to call Gemini: {e}")`

**Why:** `RetryError` means all 3 attempts failed. We catch it and raise our custom `GeminiAPIError` with a clean message. The general exception handler catches anything unexpected (network issues, auth failures on first try, etc.). Both handlers calculate duration so we always report how long the call took, even on failure.

### Step 4: Extract and validate token counts
- [x] After successful response, validate usage_metadata exists and has required fields:
  ```python
  usage = response.usage_metadata
  if not hasattr(usage, 'prompt_token_count') or not hasattr(usage, 'candidates_token_count') or not hasattr(usage, 'total_token_count'):
      raise GeminiAPIError("Response missing required token count fields")
  ```
- [x] Extract the three token counts:
  ```python
  input_tokens = usage.prompt_token_count
  output_tokens = usage.candidates_token_count
  total_tokens = usage.total_token_count
  ```

**Why:** You chose to validate that token fields exist (Question 6, answer B). This catches any unexpected API changes early. We use `hasattr()` to check for each field, then access them directly.

### Step 5: Extract the reply text
- [x] Get the reply text: `reply = response.text if hasattr(response, 'text') else ""`

**Why:** Some responses might not have a text attribute (blocked by safety filters, empty generation). We handle this gracefully by returning an empty string.

### Step 6: Calculate final duration and build result
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Build and return the result dict:
  ```python
  return {
      "reply": reply,
      "usage_metadata": {
          "input_tokens": input_tokens,
          "output_tokens": output_tokens,
          "total_tokens": total_tokens
      },
      "duration": duration
  }
  ```

**Why:** This is the structure `handler.py` expects. Duration is calculated here after success, so it includes all the time spent in retries and the final successful call.

### Step 7: Verify the implementation
- [x] Check that `@traceable` line above `call_gemini()` is unchanged
- [x] Check that no imports were removed (only RetryError added)
- [x] Check that MODEL_NAME and GeminiAPIError class are unchanged
- [x] Check that the function signature matches the docstring

**Why:** The module rules require keeping given elements unchanged. This quick verification ensures we didn't accidentally modify them.

## Implementation Notes

**Function structure:**
```
_make_gemini_call()          # Helper with @retry decorator
  ├─ log attempt
  ├─ create client
  ├─ call API
  └─ return response

call_gemini()                # Main function with @traceable
  ├─ record start_time
  ├─ try:
  │   ├─ call _make_gemini_call()
  │   ├─ validate token fields
  │   ├─ extract tokens and text
  │   ├─ calculate duration
  │   └─ return result dict
  └─ except RetryError/Exception:
      ├─ calculate duration
      ├─ log error
      └─ raise GeminiAPIError
```

**Why this structure:** The helper function focuses only on making the API call and lets tenacity handle retries. The main function handles timing, validation, error conversion, and result formatting. This separation makes the code easy to understand and test.

## Testing Strategy

After implementation:
1. Run unit tests to verify each requirement (retry, tokens, duration, etc.)
2. Run CLI test with real API to verify end-to-end flow
3. Run check.py to verify all integrations work

## Checklist Verification

- [x] Uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(system_instruction=...))`
- [x] Retry allows 3 attempts total with `stop_after_attempt(3)` and `wait_exponential`
- [x] The `@traceable` line stays unchanged
