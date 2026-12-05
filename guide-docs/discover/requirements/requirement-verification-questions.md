# Requirements questions — Module 2

These questions are only asked where the answer would change what I build.
Please fill in the `[Answer]:` line under each one. I've marked my recommended option with ★.

---

**Q1 — Minimum score threshold for `search()`**

The module's rules say the score is 1 minus cosine distance, but don't set a floor.
Should `search()` return all TOP_K results regardless of score, or only passages above a minimum threshold?

- A: Return all TOP_K results, regardless of how low the score is. ★
  *Why: The tests assert on count and order, not on a threshold, and `handler.py` already has a "verified/partial/unsure" tier using 0.7 — that is the right place for a threshold.*
- B: Drop passages below 0.5 — a very weak match isn't useful context.
- C: Drop passages below 0.3 — only clearly irrelevant passages are dropped.
- D: Other (please describe).

[Answer]:

---

**Q2 — Tie-breaking when two passages have the same score**

If two passages score identically (rare in practice, but possible in tests), which comes first?

- A: Either order is fine — the tests don't check tie-breaks. ★
  *Why: The test only checks that scores are sorted descending; it does not prescribe a secondary sort.*
- B: Alphabetical by rule_id (FIN-001 before FIN-003).
- C: Handbook order (the rule that appears earlier in the document comes first).
- D: Other (please describe).

[Answer]:

---

**Q3 — Heading format after `clean_markdown()`**

`RULE_ID_PATTERN` is `r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*'`, which matches the **original** bold headings (`### **FIN-001 Meals**`).
`clean_markdown()` strips those bold markers, leaving `### FIN-001 Meals`.
Should `split_into_rules()` match the **cleaned** headings (adjust the pattern) or the **original** ones?

- A: The function receives already-cleaned text, so the pattern won't match. I should detect the actual heading format in the text I receive and use a pattern that matches it. ★
  *Why: `main()` calls `clean_markdown()` before `split_into_rules()`, and the test does the same (`build_index.clean_markdown(HANDBOOK.read_text(…))`), so the input will always be the cleaned version.*
- B: Use `RULE_ID_PATTERN` as-is — the given pattern must work, so the cleaning doesn't remove the bold markers.
- C: Other (please describe).

[Answer]:

---

## My assumptions (things I will act on unless you say otherwise)

1. **12 rules total:** The handbook has exactly 12 rule headings after cleaning (FIN-001, FIN-003 through FIN-011, FIN-014, AUTO-001), confirmed by counting the headings in the saved file. The test expects exactly 12.
2. **`full_content` format:** `f"{rule_id} {title}\n\n{text}"` as the docstring says — no other format.
3. **`source` field in passages:** Always the string `"FinWorks Finance Policy"`, matching what `build_index.py` stores in the metadata.
4. **`found_rule_ids()` order:** The order of the reply's first mention, not the order in `passages`, as the docstring says.
5. **`found_rule_ids()` deduplication:** If a reply mentions the same ID twice, it appears once in the result (at the position of its first mention).
