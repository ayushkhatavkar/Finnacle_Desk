# Audit trail — FinnacleDesk Module 5

## Start, 2026-12-07T04:52:31Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject link (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Created `guide-docs/` folder structure and `guide-state.md`. Read all given files (`links.py`, `approvals.py`, `approval_pages.py`, `tests/test_module5.py`, checklist).
**Decision:** Proceeding to Requirements stage — questions file written and sent to student.

## Requirements — answers received, 2026-12-07T04:54:27Z
**Student said:** "Q1: A, Q2: A, Q3: A. All five assumptions confirmed: i had answer"
**Done:** All answers match recommended options. All five assumptions confirmed correct. Writing requirements.md.
**Decision:** Q1→A (only approve/reject valid), Q2→A (expired when now >= expiry), Q3→A (decided_by = 'manager'). All assumptions approved.

## Requirements approved, 2026-12-07T04:55:07Z
**Student said:** "approve"
**Done:** requirements.md approved; moving to execution plan.
**Decision:** Requirements accepted as written.

## Execution plan approved, 2026-12-07T04:55:32Z
**Student said:** "approve"
**Done:** execution-plan.md approved; moving to code generation plan.
**Decision:** Plan accepted as written.

## Code generation plan approved, 2026-12-07T04:55:57Z
**Student said:** "approve"
**Done:** code-generation-plan.md approved; writing code now.
**Decision:** Plan accepted as written.

## Code and test run approved / Finish requested, 2026-12-07T04:59:55Z
**Student said:** "commit"
**Done:** Updating guide-state.md and audit.md, running key check on staged files, then committing.
**Decision:** Proceeding to Finish stage.

## Finish, 2026-12-07T05:00:13Z
**Student said:** "commit"
**Done:** guide-state.md updated to Finish stage. audit.md complete. Key check run on staged files. Commit made with message "Module 5: signed links and first click wins".
**Decision:** Module 5 complete.
