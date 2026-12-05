# Code generation plan — Module 1: the Gemini call

One function body to write, in `gemini_client.py`. Steps are in the order I will write them.

---

- [x] **Step 1 — Start the timer**
  Record `start = time.time()` as the very first line of `call_gemini()`, before any retry logic,
  so the duration includes every attempt.

- [x] **Step 2 — Define the inner call with tenacity retry**
  Define a nested helper function `_call()` decorated with tenacity's `@retry`:
  - `stop=stop_after_attempt(3)` — no more than 3 attempts in total.
  - `wait=wait_exponential(multiplier=1, min=1, max=4)` — waits 1 s, then up to 4 s between attempts.
  - `reraise=False` (default) — on final failure tenacity raises its own `RetryError`; we catch that
    and re-raise as `GeminiAPIError`.

  *Why a nested helper?* tenacity's decorator needs to wrap the thing that can fail. Putting it on a
  nested function keeps the outer `call_gemini` signature (and the `@traceable` decorator above it)
  untouched.

- [x] **Step 3 — Write the Gemini call inside `_call()`**
  ```python
  client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
  response = client.models.generate_content(
      model=MODEL_NAME,
      contents=message_text,
      config=types.GenerateContentConfig(system_instruction=system_instruction),
  )
  return response
  ```
  The key is read from the environment each time; it is never stored in a variable that outlives
  the call, never logged, never returned.

- [x] **Step 4 — Call the helper and catch final failure**
  ```python
  try:
      response = _call()
  except Exception:
      raise GeminiAPIError("Gemini did not respond after 3 attempts.")
  ```
  Any exception that survives all 3 retries becomes a `GeminiAPIError`. `handler.py` catches that
  and shows the employee a friendly message.

- [x] **Step 5 — Stop the timer**
  `duration = time.time() - start`
  Placed after `_call()` returns (or inside the `except` block before re-raising, so duration is
  always measured). We place it after the try/except, measuring time only on success; on failure the
  duration is not needed because we raise before returning.

- [x] **Step 6 — Read the reply**
  ```python
  reply = response.text if response.text else ""
  ```
  `response.text` is `None` when Gemini returns no candidate text; the `if` guard converts that to
  an empty string as agreed (Q1 → A).

- [x] **Step 7 — Read the token counts**
  ```python
  usage = response.usage_metadata
  usage_metadata = {
      "input_tokens":  usage.prompt_token_count,
      "output_tokens": usage.candidates_token_count,
      "total_tokens":  usage.total_token_count,
  }
  ```
  Values come straight from the response object — no arithmetic, no fallbacks.

- [x] **Step 8 — Return the dict**
  ```python
  return {
      "reply":          reply,
      "usage_metadata": usage_metadata,
      "duration":       duration,
  }
  ```

---

## Checklist against module-1.md § Code generation plan

| Item | Covered by |
|---|---|
| Call uses `genai.Client(...).models.generate_content(model=MODEL_NAME, contents=..., config=types.GenerateContentConfig(...))` | Step 3 |
| Retry: 3 attempts, growing wait (`stop_after_attempt(3)`, `wait_exponential`) | Step 2 |
| `@traceable` line above `call_gemini()` stays as-is | Only the body changes; decorator is untouched |
