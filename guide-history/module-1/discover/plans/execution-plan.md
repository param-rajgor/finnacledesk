# Execution plan - Module 1

## Files to change

### 1. `gemini_client.py`
**What changes:** Fill in the body of `call_gemini(message_text, system_instruction)` function.

**Why:** This is the only application code that needs implementation. The function currently raises `NotImplementedError`. I will replace the body with:
- Create a Gemini client with the API key from environment
- Wrap the API call in a retry decorator (tenacity)
- Call `client.models.generate_content()` with the correct parameters
- Extract reply text and token counts from the response
- Return a dict with reply, usage_metadata, and duration

**Lines affected:** Approximately lines 42-54 (the function body only; imports, decorator, and signature stay as given).

## Tests to write

No new test files needed. The existing `tests/test_module1.py` is locked and contains all required tests:
- `test_it_returns_the_answer` - verifies reply text
- `test_it_returns_the_real_token_counts` - verifies token count accuracy
- `test_it_sends_the_question_and_the_instruction` - verifies API call structure
- `test_it_reports_how_long_the_call_took` - verifies duration measurement
- `test_a_failure_is_retried` - verifies retry behavior
- `test_it_gives_up_after_three_attempts` - verifies 3-attempt limit
- `test_live_gemini_answers` - verifies real API call (skipped by default)

After implementation, I will run:
1. `uv run pytest tests/test_module1.py` to verify all unit tests pass
2. `uv run ask.py "What is FinnacleDesk?" --as E012` to test through the CLI
3. `uv run check.py` to run all setup verification checks

## What I will NOT do

1. **Not modify given files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py` all stay exactly as they are.

2. **Not change the imports or constants:** The imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator in `gemini_client.py` are given and will not be modified.

3. **Not add logging:** No log statements during retries or in the function body (per NFR1).

4. **Not validate the API key:** No checks for key format or presence - let the Gemini client raise an exception if the key is bad.

5. **Not add extra features:** No conversation history, no image support, no streaming - this module is just the basic call.

## Scope summary

**One unit of work:** Implement the `call_gemini()` function body in `gemini_client.py` to call Gemini with retry logic and return the answer with accurate token counts.

**Estimated complexity:** Small - approximately 15-20 lines of implementation code using existing libraries (genai, tenacity, time).
