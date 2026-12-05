# Requirements questions — Module 1

These questions cover the few places where the prompt leaves room for interpretation.
My recommended option is marked ★. Fill in `[Answer]:` for each one.

---

**Q1 — What should `call_gemini()` return when Gemini's response has no text?**

The response object has a `.text` attribute. If Gemini returns a response with no candidate text
(rare, but possible), the docstring says return `""`.

- A ★ Return `""` as `reply`, still return the real token counts and duration.
- B  Raise `GeminiAPIError` immediately.
- C  Return `None` as `reply`.
- D  Other (please describe).

[Answer]:

---

**Q2 — Should the retry kick in for *every* exception, or only for specific ones?**

The tests raise `RuntimeError("503 The model is overloaded")`. The rules say "when Gemini is busy."
This affects how broad the retry net is.

- A ★ Retry on *any* exception (simplest; matches how the tests are written; a network blip and a 503 both deserve a retry).
- B  Retry only on `google.api_core.exceptions.ServiceUnavailable` / `ResourceExhausted`.
- C  Retry only on exceptions whose message contains "503".
- D  Other (please describe).

[Answer]:

---

**Q3 — Should the duration timer start before the first attempt, or just around the final successful call?**

The docstring says "seconds the call took, *including any retries*."

- A ★ Start the timer before the first attempt, stop it after the last one (success or final failure). This matches the docstring.
- B  Time only the successful call.
- C  Other (please describe).

[Answer]:

---

**Assumptions I am making (let me know if any are wrong):**

1. `MODEL_NAME = "gemini-3.5-flash-lite"` stays as given; I will not change it even if the model name looks unusual, because the rules say follow the prompt.
2. The `@traceable` decorator and all imports above `call_gemini()` stay exactly as given.
3. No logging of the API key or any part of it, anywhere.
4. The `wait=0` trick for tests is **not** needed: tenacity's wait is real, but the tests use a `FakeClient` that returns instantly, so the actual wait in tests is negligible (1–4 seconds at most across two retries in the failure tests). If that is too slow for you, I can add a `wait` override for tests in a separate file without touching the locked test file.
5. `pyproject.toml` versions are kept as-is (no changes to the file).
