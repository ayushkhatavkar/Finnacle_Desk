# Execution plan — Module 5: Signed links and "first click wins"

## Files changed

| File | Action | Why |
|---|---|---|
| `links.py` | Fill in four functions | The only deliverable |

No other file is touched. `approvals.py`, `approval_pages.py`, and
`tests/test_module5.py` are given and locked.

---

## Work, in order

### Unit 1 — `sign(payload, key)`

Implement HMAC-SHA256 using `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`.
No prefix, no extra data. Returns 64 lower-case hex characters.

### Unit 2 — `make_token(claim_id, decision, expires_at, key)`

Build the payload `f"{claim_id}.{decision}.{expires_at}"`, call `sign()`, return
`f"{payload}.{signature}"`.

### Unit 3 — `check_token(token, key, now)`

Split on `"."`. Apply four checks in order:

1. Exactly 4 parts; claim ID matches `EXP-\d+`; decision is `approve` or `reject`;
   expiry is all digits; signature is exactly 64 hex characters.
   Any failure → `("invalid", "", "")`.
2. Recompute HMAC over the first three parts joined by `"."` and compare with
   `hmac.compare_digest`. Mismatch → `("invalid", "", "")`.
3. `int(expiry) <= now` → `("expired", claim_id, decision)`.
4. Otherwise → `("ok", claim_id, decision)`.

### Unit 4 — `record_decision(conn, claim_id, new_status)`

Run one parameterised UPDATE:

```sql
UPDATE claims
SET status = ?, decided_by = 'manager'
WHERE claim_id = ? AND status = 'manager_review'
```

Return `conn.rowcount == 1`. Do not call `conn.commit()`.

---

## Tests

Run `uv run pytest tests/test_module5.py` after Unit 4 is done.
Run `uv run pytest` to confirm no earlier test is broken.

---

## What this plan does not do

- No new routes, pages or database tables.
- No changes to `approvals.py`, `approval_pages.py`, or any test file.
- No extra helper functions beyond the four required.
