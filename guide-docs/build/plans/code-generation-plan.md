# Code generation plan - Module 1

## Implementation steps for `call_gemini()` in gemini_client.py

- [x] **Step 1:** Add timing measurement - capture start time using `time.time()` at the beginning of the function

- [x] **Step 2:** Create the retry wrapper using tenacity's `@retry` decorator with:
  - `stop_after_attempt(3)` to limit to 3 total attempts
  - `wait_exponential(multiplier=1, min=1, max=4)` for exponential backoff (1 to 4 seconds)
  - `reraise=True` to let the final exception propagate

- [x] **Step 3:** Define an inner function that makes the actual Gemini API call:
  - Create client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
  - Call `client.models.generate_content()` with:
    - `model=MODEL_NAME`
    - `contents=message_text`
    - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
  - Return the response object

- [x] **Step 4:** Wrap the inner function call in try-except to catch all exceptions:
  - Try: call the retry-wrapped inner function
  - Except: catch any exception, raise `GeminiAPIError` with the exception's message
  - This catches both API failures (after 3 retries) and any unexpected errors

- [x] **Step 5:** Extract the reply text from the response:
  - Use `getattr(response, "text", "")` to safely get text, defaulting to empty string if missing
  - This handles cases where Gemini returns no text

- [x] **Step 6:** Extract token counts from response.usage_metadata:
  - Read `prompt_token_count` as input_tokens
  - Read `candidates_token_count` as output_tokens
  - Read `total_token_count` as total_tokens
  - Build the usage_metadata dict with these three fields

- [x] **Step 7:** Calculate total duration:
  - Capture end time with `time.time()`
  - Subtract start time to get duration in seconds

- [x] **Step 8:** Return the result dict with three fields:
  - `reply`: the extracted text
  - `usage_metadata`: the token counts dict
  - `duration`: the time in seconds

## Verification after implementation

After writing the code, I will:
1. Run `uv run pytest tests/test_module1.py` to verify all unit tests pass
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real Gemini
3. Run `uv run check.py` to verify full system integration
4. Review the code to confirm no API key is exposed and the @traceable decorator is unchanged
