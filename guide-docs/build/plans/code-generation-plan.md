# Code generation plan — Module 5: Signed links and "first click wins"

One file changes: `links.py`. Steps are written in the order I will implement them.

---

## Steps

- [ ] **Step 1 — Add imports**
  Add `import hashlib` and `import hmac` at the top of `links.py`.
  (`sqlite3` is already imported.)

- [ ] **Step 2 — Implement `sign(payload, key)`**
  Body: `return hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()`
  Returns 64 lower-case hex characters. No prefix, no extra data.

- [ ] **Step 3 — Implement `make_token(claim_id, decision, expires_at, key)`**
  Build `payload = f"{claim_id}.{decision}.{expires_at}"`.
  Return `f"{payload}.{sign(payload, key)}"`.

- [ ] **Step 4 — Implement `check_token(token, key, now)`**

  4a. Split `token` on `"."`. If the result does not have exactly 4 parts,
      return `("invalid", "", "")`.

  4b. Assign `claim_id, decision, expiry_str, given_sig = parts`.
      Validate each field with `re`:
      - `claim_id` matches `r'^EXP-\d+$'`
      - `decision` is `"approve"` or `"reject"`
      - `expiry_str` matches `r'^\d+$'`
      - `given_sig` matches `r'^[0-9a-f]{64}$'`
      Any failure → `("invalid", "", "")`.

  4c. Recompute `expected_sig = sign(f"{claim_id}.{decision}.{expiry_str}", key)`.
      Compare with `hmac.compare_digest(expected_sig, given_sig)`.
      Mismatch → `("invalid", "", "")`.

  4d. If `int(expiry_str) <= now` → `("expired", claim_id, decision)`.

  4e. Return `("ok", claim_id, decision)`.

- [ ] **Step 5 — Implement `record_decision(conn, claim_id, new_status)`**
  Run:
  ```python
  conn.execute(
      "UPDATE claims SET status = ?, decided_by = 'manager' "
      "WHERE claim_id = ? AND status = 'manager_review'",
      (new_status, claim_id),
  )
  return conn.rowcount == 1
  ```
  No `conn.commit()`.

- [ ] **Step 6 — Run module tests**
  `uv run pytest tests/test_module5.py` — expect all 9 tests to pass.

- [ ] **Step 7 — Run full test suite**
  `uv run pytest` — expect every earlier test to still pass.

- [ ] **Step 8 — Run approvals list**
  `uv run approvals.py list` — confirm a waiting claim with Approve and Reject links.

- [ ] **Step 9 — Run a decide command**
  `uv run approvals.py decide "<approve link>"` — expect "Decision recorded: approved".
  Run the same command again — expect "Decision already recorded".

- [ ] **Step 10 — Run check.py**
  `uv run check.py` — expect every line PASS.
