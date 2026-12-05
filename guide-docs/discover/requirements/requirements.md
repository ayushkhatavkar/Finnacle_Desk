# Requirements — Module 2: RAG over the handbook

## Goal
When an employee asks a Finance question, FinnacleDesk finds the handbook rules whose meaning is closest to the question, gives those rules to Gemini as context, and shows only the rules that the search actually returned as sources. A rule ID Gemini invents (e.g. FIN-099) is never shown as a source.

---

## Functional requirements

### FR-1 — Split the handbook into rules
`split_into_rules(text)` in `build_index.py` receives the already-cleaned handbook text and returns a list of exactly 12 dicts, one per rule, in handbook order. Each dict has:
- `rule_id` — the ID matched by a cleaned-heading pattern (e.g. `FIN-001`)
- `title` — the rule's title (e.g. `Meals`)
- `text` — the paragraph(s) from the end of that heading line to the start of the next heading, whitespace-trimmed
- `full_content` — `f"{rule_id} {title}\n\n{text}"` (the string that gets embedded)

A rule's text must not contain the next rule's heading or any of its content.
**Test:** `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text`.

### FR-2 — Search by meaning
`search(question)` in `handbook_search.py` returns a list of up to `TOP_K` (5) passage dicts, sorted best-first by cosine similarity. Each dict has: `rule_id`, `title`, `text`, `source` (always `"FinWorks Finance Policy"`), and `score` (a float from 0 to 1, computed as `1 − cosine_distance`). All TOP_K results are returned regardless of score — no floor is applied.
**Test:** `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields`.

### FR-3 — Filter sources to only found rules
`found_rule_ids(reply, passages)` in `handbook_search.py` scans the reply string for rule ID patterns (e.g. `FIN-001`, `AUTO-001`), keeps only those that appear in `passages`, and returns them in the order they are first mentioned in the reply. It makes no AI call. A made-up ID is silently dropped.
**Test:** `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source`.

---

## Guardrails (what must never happen, and how code enforces it)

| What must never happen | How it is enforced |
|---|---|
| A made-up rule ID appears as a citation | `found_rule_ids()` builds a set from `passages` and only returns IDs in that set |
| One rule's text contains the next rule's content | `split_into_rules()` slices text between consecutive heading match positions |
| `found_rule_ids()` calls Gemini | The function uses only `re` and standard Python — no `genai` import or call |
| Score goes outside [0, 1] | Score is clamped: `max(0.0, min(1.0, 1 - distance))` |

---

## Decisions from the questions file

- **Q1:** Return all TOP_K results; no score floor in `search()`.
- **Q2:** Tie-breaking order is unspecified; either is acceptable.
- **Q3:** Use a cleaned-heading pattern (`### FIN-001 Meals`), not `RULE_ID_PATTERN`.
