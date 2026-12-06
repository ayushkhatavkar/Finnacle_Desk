# Module 3b — Requirement verification questions

Answer by filling in the `[Answer]:` line under each question. I'll write the requirements file once I have your answers.

---

**Q1 — What counts as a staff ID in a message?**

The guard needs to find staff IDs in free text. The data shows IDs like `E012`, `E017`, etc. — the letter E followed by digits.

- A. Match the pattern `E` (or `e`) followed by one or more digits — e.g. `E012`, `e9`, `E1234`. *(recommended — matches all IDs in `employees.csv` and is simple)*
- B. Match only three-digit IDs — e.g. `E012`, `E017`, never `E9`.
- C. Match only IDs that actually appear in `employees.csv`.
- D. Other (please describe)

[Answer]:

---

**Q2 — What refusal message should the employee see?**

When the guard blocks a message, the chat page shows a title and a reason.

- A. Title: "Access denied" / Reason: "You can only view your own claims." *(recommended — brief and clear)*
- B. Title: "Not allowed" / Reason: "You asked about another employee's information."
- C. Title: "Privacy guardrail" / Reason: "Staff IDs other than your own are not permitted in a question."
- D. Other (please describe)

[Answer]:

---

**Q3 — What should the agent return when the 4-call limit is hit without a text answer?**

The module says `reply` is `""` in that case. The rule in `handler.py` replaces an empty reply with "I couldn't answer that here. Please contact the Finance team." Is that behaviour correct?

- A. Yes — `reply: ""` is the right sentinel; `handler.py` replaces it with the fallback message. *(recommended — matches the existing code)*
- B. No — the agent itself should write a message like "I reached my call limit. Please try again."
- C. Other (please describe)

[Answer]:

---

## Assumptions I am making (confirm or correct these)

1. The staff ID pattern is `[Ee]\d+` — the letter E (upper or lower) followed by one or more digits. This matches every ID in `employees.csv`.
2. The guard compares IDs case-insensitively, so `e012` is treated the same as `E012`.
3. The asker's own ID in the message is **not** refused — only IDs belonging to other employees are blocked (as shown by the test `test_the_guard_lets_through_no_id_or_the_askers_own`).
4. The LangGraph graph is built and compiled once per `answer()` call (inside the async function), because the graph holds the `session` object which is specific to each MCP connection.
5. `call_model` and `call_tool` are imported into `agent.py` from `model_tools`; the test patches them on both `model_tools` and `agent` to cover both import styles.

[Confirm / correct]:
