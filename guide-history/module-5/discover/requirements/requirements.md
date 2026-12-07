# Requirements — Module 5: Signed links and "first click wins"

## Goal

The manager decides flagged claims by opening an Approve or Reject link and pressing
Confirm. Two properties must hold: a link cannot be forged or altered, and only the
first click counts, even if two arrive at the same moment. Both are enforced in the
four functions in `links.py`.

---

## Functional requirements

### FR-1 — HMAC-SHA256 signature

`sign(payload, key)` returns the HMAC-SHA256 of `payload` (encoded as UTF-8) with
`key`, as 64 lower-case hexadecimal characters. No prefix or extra data is added.
A different payload or a different key produces a different signature.

**Test:** `test_the_signature_is_hmac_sha256_in_hex` — checks the exact hex output for
a known payload and key, checks that payload and key changes produce different values,
and checks that every character is a hex digit.

---

### FR-2 — Token structure

`make_token(claim_id, decision, expires_at, key)` returns a string in the form
`claim_id.decision.expires_at.signature`, where the signature is `sign()` of the
first three parts joined by dots.

**Test:** `test_a_good_link_works` — verifies the prefix and dot count of the token,
then passes it to `check_token` and expects `("ok", "EXP-0035", "approve")`.

---

### FR-3 — Token validation

`check_token(token, key, now)` returns a three-tuple `(outcome, claim_id, decision)`.

Rules applied in order:

1. **Form check.** The token must have exactly four dot-separated parts: claim ID
   matching `EXP-\d+`, decision exactly `approve` or `reject`, expiry as digits only,
   signature as exactly 64 hex characters. Any failure → `("invalid", "", "")`.

2. **Signature check.** Recompute the HMAC over the first three parts and compare with
   `hmac.compare_digest` (never `==`). Mismatch → `("invalid", "", "")`.

3. **Expiry check.** If `now >= expires_at` → `("expired", claim_id, decision)`.

4. Otherwise → `("ok", claim_id, decision)`.

**Tests:** `test_a_changed_letter_is_refused`, `test_a_link_signed_with_another_key_is_refused`,
`test_a_badly_formed_token_is_refused`, `test_an_expired_link_is_refused`.

---

### FR-4 — First click wins

`record_decision(conn, claim_id, new_status)` runs one guarded UPDATE:

```sql
UPDATE claims
SET status = ?, decided_by = 'manager'
WHERE claim_id = ? AND status = 'manager_review'
```

It returns `True` if exactly one row changed (this click was first), `False` if zero
rows changed (someone already decided, or the claim was never in `manager_review`).
It does **not** commit; `approvals.py` owns the transaction.

**Tests:** `test_the_first_click_records_the_decision`, `test_a_second_click_changes_nothing`,
`test_a_claim_that_is_not_waiting_is_never_changed`.

---

## Guardrails — what must never happen, and how code enforces it

| What must never happen | How code enforces it |
|---|---|
| A forged or altered link is accepted | `hmac.compare_digest` on a freshly computed HMAC; any character change breaks it |
| `==` leaks how many characters matched | Signatures are always compared with `hmac.compare_digest` |
| A second click changes an already-decided claim | The WHERE clause includes `AND status = 'manager_review'`; zero rows changed means nothing wrote |
| A read-then-write race lets two clicks both win | There is no separate read; one atomic UPDATE decides and records in a single step |
| The signing key appears in code, logs or git | Key lives in `data/approval.key` (in `.gitignore`); `links.py` never touches it |

---

## Scope

Only `links.py` changes. `approvals.py`, `approval_pages.py`, and
`tests/test_module5.py` are not touched.
