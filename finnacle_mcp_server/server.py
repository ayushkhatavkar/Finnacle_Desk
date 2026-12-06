"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).parent.parent / "data"

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """Accepts no fields: the tool takes no input from the model."""
    model_config = {"extra": "forbid"}


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Return the expense claims submitted by the employee who is asking. Takes no input.

    The caller's identity is taken from the request context (_meta.asker_id), not from
    any argument. The model must not pass any arguments to this tool.

    Returns a JSON array of claim objects, sorted by submitted_on descending (newest first).
    An employee with no claims receives an empty array [].

    Each object has these fields:
    - claim_id: string, e.g. "EXP-0033"
    - employee_id: string, e.g. "E017"
    - expense_date: string, date the expense was incurred, format YYYY-MM-DD
    - vendor: string, name of the vendor or payee
    - category: string, e.g. "meal", "local_conveyance", "client_entertainment"
    - amount: number, expense amount in rupees (Indian Rupees, INR)
    - status: string, e.g. "approved", "pending", "rejected"
    - decided_by: string, ID of the approver, or empty string if not yet decided
    - submitted_on: string, date the claim was filed, format YYYY-MM-DD
    """
    asker = asker_id_from(ctx)
    if asker is None:
        raise ValueError("No asker_id found in request _meta: cannot identify who is asking.")

    logger.info("get_my_expense_claims called by %s", asker)

    claims_file = DATA_DIR / "expense_claims.csv"
    with open(claims_file, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = [row for row in reader if row["employee_id"] == asker]

    rows.sort(key=lambda r: r["submitted_on"], reverse=True)

    for row in rows:
        row["amount"] = int(row["amount"])

    return json.dumps(rows, ensure_ascii=False)
