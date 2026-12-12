# Requirements - Module 1: Gemini API call

## Goal
Implement `call_gemini(message_text, system_instruction)` to send employee questions to Google's Gemini API and return the answer with accurate token counts. The function must be reliable (retry on failures) and accountable (report real usage metrics for cost tracking).

## Functional requirements

### FR1: Send message to Gemini and return the reply
The function accepts a message text and system instruction, sends them to Gemini using the genai library, and returns the AI's reply text. If Gemini returns an empty or missing text field, return an empty string "" (the call still succeeded).

**How tested:** Unit test `test_it_returns_the_answer` checks the reply field contains Gemini's response text.

### FR2: Return accurate token counts
The function reads token counts from the Gemini response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and returns them as `input_tokens`, `output_tokens`, `total_tokens`. These numbers must never be estimated or invented - they come directly from Gemini's response.

**How tested:** Unit test `test_it_returns_the_real_token_counts` verifies the returned dict contains exact token counts (12, 5, 17) from the fake Gemini response. Live test confirms real Gemini returns non-zero token counts.

### FR3: Use correct API call structure
The function must call Gemini using:
- `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` to create the client
- `client.models.generate_content()` with `model=MODEL_NAME`, `contents=message_text`, and `config=types.GenerateContentConfig(system_instruction=system_instruction)`

**How tested:** Unit test `test_it_sends_the_question_and_the_instruction` inspects the call parameters to verify model name, message contents, and system instruction are passed correctly.

### FR4: Retry failed calls with exponential backoff
When a call fails (any exception), retry up to 3 attempts total. Wait between retries with exponential backoff: 1 second minimum, 4 seconds maximum, multiplier of 1 (using tenacity's `wait_exponential(multiplier=1, min=1, max=4)` and `stop_after_attempt(3)`). After 3 failures, raise `GeminiAPIError` with the last exception's message.

**How tested:** Unit test `test_a_failure_is_retried` verifies a single failure triggers one retry (2 calls total). Test `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising GeminiAPIError.

### FR5: Measure total call duration
Return the total duration in seconds, including all retry attempts and wait times. Use `time.time()` to measure from function entry to exit.

**How tested:** Unit test `test_it_reports_how_long_the_call_took` checks the duration field is a number >= 0.

## Non-functional requirements

### NFR1: No logging during retries
The function does not log retry attempts. If retries eventually succeed, the user sees no noise. If all retries fail, `handler.py` logs the GeminiAPIError.

**How tested:** Manual inspection of test output - no log messages appear during retry tests.

### NFR2: Synchronous execution
The function uses regular (not async) calls, matching the existing synchronous handler and test structure.

**How tested:** Function signature and test execution confirm synchronous operation.

## Guardrails

### G1: API key confidentiality
The API key is read from the environment variable `GEMINI_API_KEY` using `os.getenv()`. The key must never be printed to stdout/stderr, logged, or written to any file. The key stays in `.env` only.

**How enforced:** Code uses only `os.getenv("GEMINI_API_KEY")`. Before commit, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to verify no keys are staged.

### G2: Preserve tracing integration
The existing `@traceable` decorator above the function must remain unchanged. It reads the `usage_metadata` dict from the return value to send token counts and costs to LangSmith.

**How enforced:** The decorator line is not modified. Code review verifies it stays as given.

### G3: Use exact token counts
Token counts returned to the caller must be the exact values from Gemini's `usage_metadata`. Never estimate, calculate, or invent token counts - cost tracking depends on accuracy.

**How enforced:** Code reads directly from `response.usage_metadata.prompt_token_count` (and similar fields). No arithmetic or estimation logic exists in the function.

## Success criteria
1. `uv run pytest tests/test_module1.py` passes all tests (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with real token counts > 0
3. `uv run check.py` passes every check
