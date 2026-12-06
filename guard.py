"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Matches any token that looks like a staff ID: the letter E (upper or lower) followed by one or more digits.
_STAFF_ID = re.compile(r'[Ee]\d+')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 2: collect every staff-ID-shaped token in the message.
    found = _STAFF_ID.findall(text)

    # Step 3: normalise to upper case for a case-insensitive comparison.
    asker_upper = asker_id.upper()

    # Steps 4–5: refuse if any found ID belongs to a different employee.
    for id_ in found:
        if id_.upper() != asker_upper:
            return {"title": "Access denied", "reason": "You can only view your own claims."}

    return None
