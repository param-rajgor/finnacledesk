# Requirements verification questions - Module 1

Before I write the requirements document, I need to clarify a few details about how `call_gemini()` should behave:

---

## Question 1: Empty or missing reply text
If Gemini returns a response but the text field is empty or missing, what should `call_gemini()` return?

**A.** Return an empty string "" in the reply field (treat it as a successful call)  
**B.** Raise GeminiAPIError (treat it as a failure and retry)  
**C.** Return None in the reply field  
**D.** Other (please describe)

**Recommended:** A - Return an empty string, because the API call succeeded and we got valid token counts. The docstring already says `reply: the answer's text ("" if there is none)`.

[Answer]:A

---

## Question 2: Which exceptions should trigger a retry?
When a call to Gemini fails, which exceptions should we catch and retry?

**A.** Any exception at all (catch Exception)  
**B.** Only network and HTTP errors (like connection timeouts, 503, 429)  
**C.** Only RuntimeError (since the test uses it)  
**D.** Other (please describe)

**Recommended:** A - Catch all exceptions, because Gemini could fail in various ways (network issues, rate limits, model overload, etc.), and we want the desk to be resilient. The tests use RuntimeError as an example, but real failures could be different types.

[Answer]:A

---

## Question 3: What should the GeminiAPIError message say?
After 3 failed attempts, what message should we include in the GeminiAPIError?

**A.** "Gemini API failed after 3 attempts"  
**B.** Include the last exception's message, like "Gemini API failed: 503 The model is overloaded"  
**C.** Just "API error" (very short)  
**D.** Other (please describe)

**Recommended:** B - Include the last error message so the logs show what went wrong. This helps with debugging while still being concise.

[Answer]:B

---

## Question 4: Timing measurement
The function must return `duration` in seconds. Should this include:

**A.** Only the successful call's time  
**B.** The total time including all retry attempts and waits  
**C.** Only the API call time, not the tenacity wait time  
**D.** Other (please describe)

**Recommended:** B - Total time including retries, because that's the actual time the user waited. The docstring says "the seconds the call took, including any retries."

[Answer]:B

---

## Question 5: Logging during retries
Should the function log anything when a retry happens?

**A.** Yes, log each retry attempt at INFO level  
**B.** Yes, log at WARNING level since it's unusual  
**C.** No, stay quiet and let tenacity handle it  
**D.** Other (please describe)

**Recommended:** C - Stay quiet. The logger is already set up in the module, but logging every retry could be noisy. If the call eventually succeeds, the user doesn't need to know about the retries. If it fails, the GeminiAPIError will be logged by handler.py.

[Answer]:C

---

## Assumptions

Based on the given code and task description, I'm assuming:

1. **The `@traceable` decorator stays exactly as is** - I will not modify it, and it will automatically read the `usage_metadata` dict from my return value.

2. **Token count field names are fixed** - The return dict must use `input_tokens`, `output_tokens`, `total_tokens` (as handler.py expects), mapped from Gemini's `prompt_token_count`, `candidates_token_count`, `total_token_count`.

3. **No validation of the API key format** - If the key is missing or wrong, the Gemini client will raise an exception, which will be caught and retried, then eventually raise GeminiAPIError.

4. **No special handling for rate limits** - The exponential backoff wait will naturally give the API time to recover, whether it's a 503 (overloaded) or 429 (rate limit).

5. **The function is synchronous** - No async/await, just a regular function call, as shown in the existing code.

6. **The model name is fixed** - Use `MODEL_NAME` from the module constants; don't make it a parameter.

Please confirm these assumptions or let me know if any need correction.
