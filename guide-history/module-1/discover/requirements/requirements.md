# Requirements — Module 1: the Gemini call

## Goal
Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so that FinnacleDesk can send a question to Gemini, get a reply with real token counts, and recover gracefully when Gemini is temporarily unavailable.

---

## Functional requirements

**FR-1 — Make the call**  
`call_gemini` must create a `genai.Client` using the key from `os.getenv("GEMINI_API_KEY")` and call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`.  
*Test:* `test_it_sends_the_question_and_the_instruction` checks the model name, message text and config that reach the fake client.

**FR-2 — Return the reply**  
The function must return a dict with key `reply` set to `response.text`, or `""` if the response has no text.  
*Test:* `test_it_returns_the_answer` checks the reply value.

**FR-3 — Return real token counts**  
The dict must contain `usage_metadata` with keys `input_tokens`, `output_tokens`, `total_tokens` read from `response.usage_metadata.prompt_token_count`, `candidates_token_count`, `total_token_count` respectively. These must never be estimated or invented.  
*Test:* `test_it_returns_the_real_token_counts` checks all three values against the fake response.

**FR-4 — Return the duration**  
The dict must contain `duration`: the elapsed seconds as a float, measured from before the first attempt to after the last one (success or final failure).  
*Test:* `test_it_reports_how_long_the_call_took` checks that duration is a non-negative number.

**FR-5 — Retry on failure**  
If a call raises any exception, try again: at most 3 attempts in all, using `tenacity` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`. After 3 failures, raise `GeminiAPIError` with a short message.  
*Tests:* `test_a_failure_is_retried` (1 fail then success = 2 calls), `test_it_gives_up_after_three_attempts` (3 failures = exactly 3 calls, then `GeminiAPIError`).

---

## Guardrails (what must never happen)

| Rule | How the code enforces it |
|---|---|
| The API key must never be printed, logged, or written to any file | The key is only passed to `genai.Client(api_key=...)` and never touched again |
| Token counts must never be invented | They are read directly from `response.usage_metadata`; no arithmetic or fallback values |
| The given `@traceable` decorator must stay in place | Only the function body changes; the decorator line is not touched |
| No other given file is changed | Only `gemini_client.py` body is modified |

---

## What is not in scope
- Multi-turn conversation history (Module 3).
- Image input (not in Module 1).
- Any change to `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `pyproject.toml`, or `tests/test_module1.py`.
