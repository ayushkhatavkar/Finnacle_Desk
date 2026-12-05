# Execution plan — Module 1: the Gemini call

## Files that change
| File | What changes |
|---|---|
| `gemini_client.py` | The body of `call_gemini()` only. Everything above the function (imports, `MODEL_NAME`, `GeminiAPIError`, `@traceable`) is untouched. |

## Files that do not change
`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `pyproject.toml`, `tests/test_module1.py` — all given files stay exactly as they are.

## Work, in order

1. **Write the retry wrapper.** Use tenacity's `@retry` decorator (or the functional form) with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. On final failure it must raise `GeminiAPIError`.

2. **Write the Gemini call inside the wrapper.** Create `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`, call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.

3. **Read the reply.** Take `response.text`, fall back to `""` if absent.

4. **Read the token counts.** Read `prompt_token_count`, `candidates_token_count`, `total_token_count` from `response.usage_metadata`. Map them to `input_tokens`, `output_tokens`, `total_tokens`.

5. **Measure duration.** Record `time.time()` before the first attempt and subtract after the last one.

6. **Return the dict.** `{"reply": ..., "usage_metadata": {...}, "duration": ...}`.

## Tests
- Run `uv run pytest tests/test_module1.py` — all 6 non-live tests must pass, the live test skipped.
- Run `uv run ask.py "What is FinnacleDesk?" --as E012` — must print a reply with token counts > 0.
- Run `uv run check.py` — every line must be PASS.

## What I will not build
No extra test file unless the retry wait makes the test suite unacceptably slow (see assumption 4 in the questions file). I will suggest it in one line at Finish if needed.
