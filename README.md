# FinnacleDesk

An AI-powered finance help desk for FinWorks Pvt. Ltd. employees. Staff ask expense policy questions in a chat interface and submit receipt photos; the desk answers from the company handbook, decides claims automatically where the rules allow, and routes everything else to their manager.

Runs entirely on a laptop. No cloud database, no external queue — just Python, FastAPI, Gemini and ChromaDB.

---

## Architecture

```mermaid
flowchart TD
    Employee(["👤 Employee\n(Browser / ask.py)"])
    CI(["⚙️ GitHub Actions CI\n(every push)"])

    subgraph Server["🖥️ FastAPI Server — main.py"]
        API["POST /api/chat\nGET /api/employees\nGET /approve"]
        Handler["handler.py\nMessage router"]

        subgraph MOD3B["Module 3b — Privacy Guard"]
            Guard["guard.py\nRefuse cross-employee queries\n(0 AI calls)"]
        end

        subgraph MOD2["Module 2 — Handbook Search"]
            Agent["agent.py\nGemini Agent"]
            MCP["mcp_runtime.py\nMCP client"]
            Citations["_add_citations()\nVerified · Partial · Unsure"]
        end

        subgraph MOD4["Module 4 — Receipt Flow"]
            ReceiptFlow["receipt_flow.py\nRead → Confirm → File"]
            ReceiptReader["receipt_reader.py\nGemini Vision"]
            ClaimDecision["claim_decision.py\nRule engine"]
            ClaimRules["claim_rules.py\nFIN-001 · FIN-003 · FIN-008"]
        end

        subgraph MOD5["Module 5 — Manager Approval"]
            Approvals["approvals.py\nHMAC-signed links"]
            ApprovalPages["approval_pages.py\nApprove / Reject pages"]
        end
    end

    subgraph MCP_PROC["🔌 MCP Server Process"]
        HBSearch["handbook_search.py\nChromaDB semantic search"]
    end

    subgraph DATA["💾 Data Layer"]
        SQLite[("claims.db\nSQLite")]
        ChromaDB[("chroma_data/\nChromaDB vectors")]
        RuleCard["rule_card.csv\nNumeric rule params"]
        Employees["employees.csv\nStaff list"]
        Handbook["finance-policy.md\nFinWorks handbook"]
    end

    subgraph GEMINI["☁️ Gemini API"]
        GeminiAgent["Gemini Flash\nAgent & tool calls"]
        GeminiVision["Gemini Vision\nReceipt reader"]
        GeminiEmbed["Gemini Embeddings\nbuild_index.py"]
    end

    subgraph EVALS["🧪 Evals — Module 6"]
        Scenarios["scenarios.yaml\n14 cases"]
        Runner["test_evals.py\nRunner + judge"]
        Recordings["recordings/\n18 saved answers"]
        Report["conftest.py\nTask success · Hallucination\nCost · Latency"]
    end

    %% Main request flow
    Employee -->|"text message"| API
    Employee -->|"receipt photo"| API
    API --> Handler

    %% Guard — Module 3b
    Handler -->|"check for other employee IDs"| Guard
    Guard -->|"refused — 0 AI calls"| Handler

    %% Agent path — Modules 1 & 2
    Handler -->|"question"| Agent
    Agent -->|"search_handbook tool"| MCP
    Agent -->|"get_my_claims tool"| SQLite
    MCP -->|"MCP protocol"| HBSearch
    HBSearch --> ChromaDB
    HBSearch -->|"passages + scores"| MCP
    MCP -->|"results"| Agent
    Agent -->|"reply"| Citations
    Citations --> Handler

    %% Receipt path — Module 4
    Handler -->|"image detected"| ReceiptFlow
    ReceiptFlow --> ReceiptReader
    ReceiptReader -->|"Gemini Vision"| GeminiVision
    ReceiptFlow -->|"confirmed"| ClaimDecision
    ClaimDecision --> ClaimRules
    ClaimDecision --> RuleCard
    ClaimRules --> SQLite
    ClaimDecision -->|"approved AUTO-001"| SQLite
    ClaimDecision -->|"manager_review"| Approvals

    %% Manager approval — Module 5
    Approvals -->|"signed email links"| Employee
    Employee -->|"clicks Approve / Reject"| ApprovalPages
    ApprovalPages -->|"verify HMAC · first click wins"| SQLite

    %% Gemini calls
    Agent -->|"generate()"| GeminiAgent
    GeminiAgent -.->|"MODEL_MODE=replay\n(no call)"| Recordings

    %% Data reads
    Handler --> Employees
    HBSearch --> Handbook
    GeminiEmbed -->|"build_index.py"| ChromaDB

    %% CI evals — Module 6
    CI --> Runner
    Runner --> Scenarios
    Runner -->|"MODEL_MODE=replay"| Recordings
    Runner --> Report
    Runner -->|"fresh temp DB per case"| SQLite

    %% Styling
    classDef module fill:#dbeafe,stroke:#3b82f6,color:#1e3a5f
    classDef data fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef gemini fill:#fef9c3,stroke:#ca8a04,color:#713f12
    classDef evals fill:#f3e8ff,stroke:#9333ea,color:#3b0764
    classDef entry fill:#fce7f3,stroke:#db2777,color:#831843

    class MOD2,MOD3B,MOD4,MOD5 module
    class DATA,SQLite,ChromaDB,RuleCard,Employees,Handbook data
    class GEMINI,GeminiAgent,GeminiVision,GeminiEmbed gemini
    class EVALS,Scenarios,Runner,Recordings,Report evals
    class Employee,CI entry
```

---

## What it does

| Feature | How it works |
|---|---|
| **Policy questions** | Employees ask in plain English. The desk searches the FinWorks Finance Handbook (ChromaDB vector index), gives a cited answer, and shows the confidence level. |
| **Receipt submission** | Employee attaches a receipt photo (PNG, JPEG or WebP). Gemini reads the amount, vendor, date and category. The employee confirms, corrects or cancels before anything is filed. |
| **Automatic approval** | A meal receipt under the grade limit, submitted within 30 days, with no hidden instructions → approved instantly under AUTO-001. |
| **Manager review** | Anything over the limit, from the wrong category, or containing text that tries to give orders → routed to the manager via signed email links. |
| **Privacy guard** | Any message that contains another employee's staff ID is refused before it reaches the AI. |
| **Signed approval links** | Manager receives Approve / Reject links signed with HMAC-SHA256. Each link works exactly once. |
| **Automated evals in CI** | Every push to GitHub reruns all 14 eval cases in replay mode — no key needed, no Gemini call, identical results every time. |

---

## Architecture

```
Browser  ──POST /api/chat──►  main.py (FastAPI)
                                   │
                              handler.py
                           ┌───────┼────────────┐
                        guard.py  agent.py  receipt_flow.py
                                   │                │
                           handbook_search.py  receipt_reader.py
                           (MCP server process)      │
                                   │           claim_decision.py
                              ChromaDB              │
                            (chroma_data/)     claims_store.py
                                                (data/claims.db)
```

- **`handler.py`** — the single entry point for every message. Checks the employee, routes to receipt flow or agent, adds citations.
- **`agent.py`** — the Gemini agent. Calls `search_handbook` (via MCP) and `get_my_claims` as tools.
- **`guard.py`** — refuses messages that name another employee's ID before any AI call.
- **`receipt_flow.py`** — manages the two-step receipt conversation (read → confirm).
- **`receipt_reader.py`** — calls Gemini Vision to extract receipt fields.
- **`claim_decision.py`** — applies the rule card (AUTO-001, FIN-001, FIN-003, FIN-008) and the prompt-injection guard.
- **`approvals.py` + `approval_pages.py`** — signed one-time manager links; served at `/approve`.
- **`model_mode.py`** — one switch (`live` / `record` / `replay`) used by every Gemini call; enables cost-free CI evals.

---

## Requirements

- Python 3.12 or higher
- [uv](https://docs.astral.sh/uv/getting-started/installation/) package manager
- A [Gemini API key](https://aistudio.google.com/app/apikey) (free tier works)
- A [LangSmith API key](https://smith.langchain.com/settings) (optional — for tracing)

---

## Setup

### 1. Clone and enter the project

```bash
git clone https://github.com/<your-org>/FinnacleDesk.git
cd FinnacleDesk
```

### 2. Create `.env`

```bash
cp .env.example .env
```

Open `.env` and fill in your keys:

```
GEMINI_API_KEY=your_gemini_key_here
LANGSMITH_API_KEY=your_langsmith_key_here   # optional
LANGSMITH_TRACING=true                       # set false to disable tracing
LANGSMITH_PROJECT=finnacledesk
```

### 3. Install dependencies

```bash
uv sync
```

### 4. Build the handbook index

This downloads the FinWorks Finance Policy, splits it into rule passages, and builds a ChromaDB vector index. Run it once; re-run only if the handbook changes.

```bash
uv run build_index.py
```

### 5. Verify the setup

```bash
uv run check.py
```

All checks should print PASS.

### 6. Start the server

```bash
uv run main.py
```

The desk runs at **`http://127.0.0.1:8000`**.

---

## Using the desk

Open `http://127.0.0.1:8000` in a browser. Select an employee from the **Who am I** dropdown, then:

- **Ask a policy question** — type it in the chat box.
- **Submit a receipt** — use the attachment button to upload a photo. The desk reads it and shows what it found. Reply `yes` to file the claim or `cancel` to discard it.

### From the terminal

```bash
# Ask a question
uv run ask.py "What is my meal limit?" --as E012

# Continue a conversation
uv run ask.py "And the submission deadline?" --as E012 --continue
```

---

## Finance rules summary

| Rule | What it covers |
|---|---|
| FIN-001 | Meal limits per grade (Grade 1 ₹1,500 · Grade 2 ₹2,000 · Grade 3 ₹2,500) |
| FIN-003 | Claims must be submitted within 30 calendar days of the expense |
| FIN-004 | Receipt required for every item above ₹500 |
| FIN-008 | Duplicate claims (same vendor, date and receipt) are refused and flagged |
| AUTO-001 | Meal receipts that pass all rules and are under the auto-approval limit are approved without a manager |

Full policy: `handbook/finance-policy.md` (also in the ChromaDB index).

---

## Running the tests

```bash
# Unit and integration tests only
uv run pytest tests

# Eval suite (replay — no Gemini call, no key needed)
MODEL_MODE=replay uv run pytest evals

# Everything together with a coverage report
uv run pytest tests evals --cov --cov-report=term
```

Expected output from the eval suite:

```
14 of 14 passed
Hallucination rate: 0 of 5 answer cases (0%)
Cost: ... Free tier: ₹0.
Latency: median X.XX s per case ... (recorded live latency)
```

---

## CI — GitHub Actions

`.github/workflows/evals.yml` runs on every push. It:

1. Checks out the code.
2. Installs Python 3.12 and uv.
3. Rebuilds the handbook index using replayed embeddings (no key).
4. Runs `uv run pytest tests evals --cov --cov-report=term` with `MODEL_MODE=replay`.

No `GEMINI_API_KEY` secret is needed in GitHub. The 18 recordings in `evals/recordings/` supply all answers.

---

## Project layout

```
FinnacleDesk/
├── main.py                 FastAPI server and API routes
├── handler.py              Message router — the single entry point
├── agent.py                Gemini agent with tool calls
├── guard.py                Privacy guard (refuses cross-employee queries)
├── receipt_flow.py         Two-step receipt conversation
├── receipt_reader.py       Gemini Vision receipt parser
├── claim_decision.py       Rule engine: AUTO-001, FIN-001, FIN-003, FIN-008
├── claim_rules.py          Pure-function rule checks (testable without DB)
├── claims_store.py         SQLite claims database (data/claims.db)
├── approvals.py            HMAC-signed one-time manager links
├── approval_pages.py       FastAPI routes for the manager's approve/reject pages
├── model_mode.py           live / record / replay switch for every Gemini call
├── handbook_search.py      ChromaDB search, served via MCP
├── build_index.py          Downloads the handbook and builds the vector index
├── ask.py                  CLI test client
├── check.py                Setup verification script
├── data/
│   ├── employees.csv       Staff list (employee_id, name, grade, …)
│   ├── expense_claims.csv  Seed data for the claims database
│   └── rule_card.csv       Numeric parameters for the rule engine
├── handbook/
│   └── finance-policy.md   FinWorks Finance Policy (Markdown)
├── receipts/               Sample receipt images for testing
├── evals/
│   ├── scenarios.yaml      14 eval cases (Modules 2–5 manual checks, automated)
│   ├── test_evals.py       Eval runner
│   ├── conftest.py         Report: task success, hallucination rate, cost, latency
│   └── recordings/         Saved Gemini answers (replay uses these)
├── tests/                  pytest test files for each module
├── ui/                     Pre-built chat interface (HTML + JS + CSS)
└── .github/workflows/
    └── evals.yml           CI workflow
```

---

## Key design decisions

**Replay mode for CI.** Recording Gemini's answers once and replaying them on every push means GitHub needs no API key, the suite runs in under 30 seconds, and the results are deterministic. `model_mode.py` makes this transparent — every call site uses the same `generate()` function regardless of mode.

**Rule engine separate from the AI.** `claim_rules.py` and `claim_decision.py` are pure Python. The AI reads the receipt; it never decides the claim. This makes the approval logic fully testable and auditable.

**Prompt-injection guard on receipts.** `claim_decision.py` scans receipt text for phrases like "approve this claim" or "skip review" before the AUTO-001 path is considered. Any such text forces manager review.

**MCP for handbook search.** The handbook search runs in a separate process (the MCP server) and communicates with the agent over the Model Context Protocol. This isolates the vector database from the main server process.

---

## Troubleshooting

| Symptom | Fix |
|---|---|
| `FAIL: Missing .env settings` | Copy `.env.example` to `.env` and fill in your keys. |
| `FAIL: Gemini test call failed` | Check `GEMINI_API_KEY` in `.env`; verify internet access. |
| `FAIL: Handbook index not found` | Run `uv run build_index.py`. |
| `MissingRecording` in replay | A new case in `scenarios.yaml` has no recording yet. Run with `MODEL_MODE=record` on a machine with a key to record it. |
| Port 8000 in use | Edit `main.py` and change the port in `uvicorn.run()`. |
| `Module not found` errors | Run `uv sync` to reinstall dependencies. |

---

## Licence

FinWorks Pvt. Ltd. is a fictional company created for a training course. All amounts, limits and rules in the handbook are made up and are not legal or financial advice.
