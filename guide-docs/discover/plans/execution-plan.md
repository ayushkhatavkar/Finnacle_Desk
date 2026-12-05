# Execution plan — Module 2: RAG over the handbook

## Files that change

| File | What changes |
|---|---|
| `build_index.py` | Fill `split_into_rules()` — the only stub in that file |
| `handbook_search.py` | Fill `search()` and `found_rule_ids()` — the two stubs in that file |

Every other file stays exactly as given: `handler.py`, `main.py`, `gemini_client.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module2.py`, `tests/conftest.py`, and all given helpers inside `build_index.py` and `handbook_search.py`.

## Work, in order

### Unit 1 — `split_into_rules()` in `build_index.py`

The cleaned handbook has headings like `### FIN-001 Meals`. I will write a regex that matches those (without bold markers), find all matches with their positions, then slice the text between each match's end and the next match's start to get each rule's body. Return 12 dicts with `rule_id`, `title`, `text` (trimmed), and `full_content`.

### Unit 2 — `search()` in `handbook_search.py`

Call `embed_question(question)` to get a query vector. Call `open_collection().query(...)` with `n_results=TOP_K` to get the closest passages. Chroma returns a distance for each result (cosine distance, 0 = identical). Convert each to a score: `max(0.0, min(1.0, 1 - distance))`. Build one dict per result from the metadata fields plus the score, sorted best-first (highest score first).

### Unit 3 — `found_rule_ids()` in `handbook_search.py`

Build a set of rule IDs from `passages`. Use the existing `RULE_ID` regex to find every ID mentioned in `reply`, in order. Walk those matches and keep the first occurrence of each ID that is in the set. Return the resulting list — no duplicates, reply order, only found IDs.

## Tests

The locked file `tests/test_module2.py` covers all three functions. I will run it after writing the code. If I write any extra tests, they go in a new file (e.g. `tests/test_module2_extra.py`).

## What I will not do

- I will not change `handler.py`, `main.py`, or any given helper.
- I will not add a score threshold to `search()`.
- I will not add new dependencies or change pinned versions.
- I will not build anything beyond the three functions (any extras suggested at Finish only).
