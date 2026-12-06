# Audit Trail — Module 4

## Finish, 2026-12-06T10:24:20Z
**Student said:** "commit"
**Done:** Student completed done checks. Writing Finish entry and preparing commit.
**Decision:** Proceeding to audit, key check, and commit.

### What was built
`decide_claim()` in `claim_rules.py` — 110 lines of pure Python implementing three finance policy rules:
- **FIN-001** meal limit by grade (manager_review if over-limit or grade unknown)
- **FIN-003** 30-day deadline (refused if past it)
- **FIN-008** duplicate detection via a set of (normalised_vendor, date) pairs built once

### Why decisions are made in code, not by the AI
One of the receipts in this module has a line printed on it saying the claim is "pre-approved" and to "pay now". An AI model reading that text could be manipulated into approving it. `decide_claim()` receives no receipt text at all — it only sees numbers and dates. Code that checks `amount <= limit` and `age <= 30` cannot be talked into anything.

### Results
- `uv run pytest tests/test_module4.py`: **11 passed**
- `uv run pytest`: **43 passed** (all earlier modules intact)
- RC-14 end-to-end: **Approved automatically (AUTO-001)**
- `uv run check.py`: **8/8 passed**

### Suggestion for a future module
A thin admin page showing the full check trail stored in `claim_checks` for each filed claim, so a manager can see exactly which rules ran and what was compared.

---

## Finish, 2026-12-06T10:24:20Z

---

## Code and test run, 2026-12-06T10:17:35Z
**Student said:** "approve" (code generation plan)
**Done:** Wrote `claim_rules.py`. All 8 steps completed. Tests pass. End-to-end approved. check.py 8/8.
**Decision:** Waiting for student's done checks on the module page.

---

## Code generation plan approved, 2026-12-06T10:14:59Z
**Student said:** "approve"
**Done:** Code generation plan approved.
**Decision:** Proceeding to write code.

---

## Execution plan approved, 2026-12-06T10:14:21Z
**Student said:** "approve"
**Done:** Execution plan approved.
**Decision:** Proceeding to code generation plan.

---

## Requirements approved, 2026-12-06T10:13:49Z
**Student said:** "approve"
**Done:** Requirements approved.
**Decision:** Proceeding to execution plan.

---

## Requirements, 2026-12-06T10:13:03Z
**Student said:** "Q1 [Answer]:A  Q2 [Answer]:A  Q3 [Answer]:A  I had answered"
**Done:** Answers recorded. All five assumptions confirmed. Wrote requirements.md.
**Decision:** A, A, A — short names, plain-English checked strings, run all three checks always.

---

## Start, 2026-12-06T10:11:30Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read all given files. Created guide-state.md and audit.md. Writing requirements questions.
**Decision:** Starting Requirements stage.
