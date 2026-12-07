# Requirement verification questions — Module 5

These questions are for the Requirements stage. Answer by filling in the `[Answer]:` line under each one.
I have marked my recommended option with ★ and explained why in one sentence.

---

## Q1 — What counts as a valid decision value in the token?

The docstring says the decision field is `approve` or `reject`. The test file confirms
only those two values appear. I need to know whether `check_token` should reject any
other value as "invalid", or treat it as "ok" if the signature is good.

**A.** Only `approve` and `reject` are valid; any other value in that field makes the
token invalid, regardless of the signature. ★  
**B.** Any string is valid there; the caller decides whether it makes sense.  
**C.** Only `approve` is validated here; `reject` is handled elsewhere.  
**D.** Other (please describe).

[Answer]:

---

## Q2 — Token expiry: is a token with `expiry == now` expired or still valid?

The test `test_an_expired_link_is_refused` checks both `expiry = NOW - 1` and
`expiry = NOW` and expects both to return `"expired"`. I read that as: a token
is expired when `now >= expiry` (i.e. the expiry second has already started).

**A.** Expired when `now >= expiry` — the moment the clock reaches the expiry second,
the link is gone. ★ (matches the test)  
**B.** Expired when `now > expiry` — the link is still valid during the expiry second.  
**C.** Other (please describe).

[Answer]:

---

## Q3 — `record_decision`: what is the exact column name for the person who decided?

`approvals.py` reads `decided_by` from the claims table (line `FACT_FIELDS`).
The test checks `conn.execute("SELECT status, decided_by FROM claims").fetchone() == ("approved", "manager")`.
The docstring says set `decided_by` to `'manager'`. I will use exactly that.

**A.** Column is `decided_by`, value is the string `'manager'`. ★ (confirmed by test)  
**B.** Other column name or value (please describe).

[Answer]:

---

## Assumptions I am making (please confirm or correct)

1. `sign()` uses `hmac.new(key, payload.encode("utf-8"), hashlib.sha256).hexdigest()` — no prefix, no extra data.
2. `make_token()` joins the four parts with `.`: `f"{claim_id}.{decision}.{expires_at}.{sig}"`.
3. `check_token()` splits on `.` and checks: exactly 4 parts; claim_id matches `EXP-\d+`; decision is `approve` or `reject`; expiry is all digits; signature is 64 hex chars — before verifying the HMAC.
4. `check_token()` returns `("expired", claim_id, decision)` when the HMAC is valid but the link is expired, and `("invalid", "", "")` for every form/signature error.
5. `record_decision()` does one `UPDATE claims SET status=?, decided_by='manager' WHERE claim_id=? AND status='manager_review'` and returns `conn.rowcount == 1`.

[Confirm / correct]:
