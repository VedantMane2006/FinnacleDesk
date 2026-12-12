# Requirement Verification Questions - Module 1

## Question 1: Retry behavior on empty or malformed responses
If Gemini returns a response object but with empty text or missing usage_metadata fields, should this be:
- A) **Treated as a valid response and returned as-is (recommended)** - The response structure is valid; handler.py can deal with empty replies
- B) Treated as an error and trigger a retry attempt
- C) Logged as a warning but returned without retry
- D) Other (please describe)

**Rationale:** The docstring says return `""` if there is no text, suggesting empty responses are valid. This keeps retry logic focused on actual API failures (network errors, 503s, etc.).

[Answer]: A

---

## Question 2: What exceptions should trigger a retry?
When calling `client.models.generate_content()`, which exceptions should trigger a retry?
- A) **Any exception at all (recommended)** - Simplest and most robust; covers network errors, rate limits, service errors
- B) Only specific Google API exceptions (e.g., ResourceExhausted, ServiceUnavailable)
- C) Only RuntimeError and its subclasses
- D) Other (please describe)

**Rationale:** The test file uses `RuntimeError("503 The model is overloaded")` as the fake failure. Using `@retry` without specifying exceptions will catch all exceptions, which is safer for a learning module.

[Answer]: A

---

## Question 3: Duration tracking scope
The `duration` field should measure:
- A) **Total elapsed time including all retry attempts and wait periods (recommended)** - Shows the true cost to the user waiting for an answer
- B) Only the time spent in successful API calls (excluding failed attempts)
- C) Only the final successful call's time
- D) Other (please describe)

**Rationale:** A user waiting for FinnacleDesk's reply experiences the full time including retries. This is the most meaningful metric for a service desk.

[Answer]: A

---

## Question 4: GeminiAPIError message content
When all 3 retry attempts fail, the GeminiAPIError message should be:
- A) **A generic message like "Gemini unavailable after 3 attempts" (recommended)** - Simple, doesn't expose internal details
- B) The exception message from the last failed attempt
- C) A concatenation of all failure messages
- D) Other (please describe)

**Rationale:** handler.py already provides a friendly message to the user. The error message is for logging context. A simple, consistent message is clearest.

[Answer]: A

---

## Question 5: Logging during retries
Should the function log each retry attempt?
- A) **Yes, log at INFO level for each attempt (recommended)** - Helps debugging and shows the desk is working during delays
- B) Yes, but only log at DEBUG level
- C) No, stay silent; only the final result matters
- D) Other (please describe)

**Rationale:** The file already has a logger configured. Logging retries helps students see the retry mechanism in action and aids troubleshooting.

[Answer]: A

---

## Question 6: Response structure validation
Before returning the result dict, should the function validate that usage_metadata fields exist?
- A) **No, assume the response always has valid usage_metadata (recommended)** - The tests guarantee this structure; validation adds complexity without benefit in Module 1
- B) Yes, check and raise an error if fields are missing
- C) Yes, check and use default values (e.g., 0) if fields are missing
- D) Other (please describe)

**Rationale:** The Google genai library guarantees usage_metadata structure. The tests verify correct field access. Defensive checks aren't needed here and would complicate learning.

[Answer]: B

---

## Assumptions

Based on the module prompt, test file, and existing code, I'm assuming:

1. **Tenacity decorator placement**: The `@retry` decorator from tenacity will be placed directly on a helper function that wraps the actual API call, not on `call_gemini()` itself, so duration tracking can include retry time.

2. **No streaming**: The call will use standard `generate_content()`, not streaming, as tests expect a single response object.

3. **No conversation history**: Module 1 passes only `message_text` as contents, not conversation history (that's Module 3 based on handler.py comments).

4. **API key validation**: The function won't validate that the API key exists; the actual Gemini call will fail fast if the key is missing, and the error will be caught and retried/raised appropriately.

5. **Thread safety**: Not required for Module 1; the desk handles one message at a time.

Please review these questions and provide your answers by filling in the `[Answer]:` lines.
