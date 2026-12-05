# Code generation plan — Module 2: RAG over the handbook

## Step 1 — `split_into_rules()` in `build_index.py`
- [x] Write a cleaned-heading regex: `r'^### ([A-Z]+-\d{3}) (.+?)$'` with `re.MULTILINE`
- [x] Find all matches with `re.finditer()` to get each heading's position, rule_id and title
- [x] For each match, slice `text[match.end():next_match.start()]` (or end of string for the last rule) to get the rule body
- [x] Strip leading/trailing whitespace from the body to form `text`
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Return the list of 12 dicts in handbook order

## Step 2 — `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection().query(query_embeddings=[vector], n_results=TOP_K, include=["metadatas", "distances"])` 
- [x] Unpack the first (and only) row from `results["metadatas"][0]` and `results["distances"][0]`
- [x] For each (metadata, distance) pair compute `score = max(0.0, min(1.0, 1 - distance))`
- [x] Build a dict: take `rule_id`, `title`, `text`, `source` from metadata, add `score`
- [x] Sort by score descending and return the list

## Step 3 — `found_rule_ids()` in `handbook_search.py`
- [x] Build `found = {p["rule_id"] for p in passages}` — the set of IDs the search returned
- [x] Use `RULE_ID.finditer(reply)` to iterate over every ID-shaped token in the reply, in order
- [x] Walk the matches; for each ID in `found` that hasn't been seen yet, append it to the result list
- [x] Return the result list (reply order, no duplicates, only found IDs)

## Step 4 — Run tests and verify
- [x] `uv run pytest tests/test_module2.py` — all non-live tests pass
- [x] `uv run build_index.py` — ends with "Rules indexed: 12"
- [x] `uv run ask.py "What is my meal limit?" --as E012` — cites FIN-001 only
- [x] `uv run ask.py "What does rule FIN-099 say?" --as E012` — no FIN-099 citation
- [x] `uv run check.py` — every line PASS
