# Project Relay

An AI system that turns plain-language instructions into automated actions inside existing business software, including software that has no API.

## Status

**v0.1: working prototype.** One complete workflow (employee registration) runs end to end on a simulated legacy portal, tested manually across success and failure scenarios.

## What it does

An HR employee types an instruction like:

> Register Priya Patel as a Data Analyst in the Finance department. Her email is priya.patel@acme.com.

Relay:
1. **Understands** it: an LLM extracts the employee's details into a fixed structure.
2. **Validates** it: plain code checks for missing fields, bad email formats, unknown departments and invented values.
3. **Acts**: a browser automation fills in and submits the company's web portal, the way a human would.
4. **Verifies**: it checks that the employee actually appears in the portal.
5. **Records**: every run is logged with its outcome, failure stage and timing.

## Architecture

```
Instruction (plain English)
        │
        ▼
main.py ─ coordinator: runs stages in order, stops at the first failure
        │
        ├─► relay/interpreter.py  LLM extraction + code validation   (the only AI component)
        │
        ├─► relay/executor.py     Playwright browser automation + result verification
        │
        └─► relay/logger.py       structured JSON log of every run
                │
   ─ ─ ─ ─ ─ ─ ─│─ ─ ─ ─  boundary: Relay only uses the web page
                ▼
customer_environment/        simulated "Acme Corp" HR portal (FastAPI + SQLite), no API
```

**Key design decisions**
- **The AI proposes, code decides:** the LLM only interprets. Its output is validated before anything touches the customer's system.
- **Deterministic execution:** browser automation contains no AI, so it's predictable, fast and testable on its own.
- **UI-only access:** Relay never reads the portal's code or database, mirroring legacy systems without APIs.
- **Stage-level failure reporting:** every failure says whether interpretation or execution failed, and why.

## Project structure

```
project-relay/
├── customer_environment/     simulated customer software
│   ├── app.py                portal web app (form, validation, error codes)
│   ├── database.py           SQLite storage
│   └── templates/index.html  portal page
├── relay/                    Relay itself
│   ├── interpreter.py        instruction → validated employee data
│   ├── executor.py           validated data → browser actions → verification
│   └── logger.py             structured run logging
├── main.py                   pipeline coordinator / entry point
├── requirements.txt
└── .env.example
```

## Tech stack

Python 3.12 · FastAPI · Jinja2 · SQLite · Playwright · Groq (OpenAI-compatible API, `openai/gpt-oss-20b`) · JSON Lines logging

## Setup

```bash
# 1. Create and activate a virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies and the browser
pip install -r requirements.txt
playwright install chromium

# 3. Add your API key
cp .env.example .env    # then put your Groq API key in .env
```

## Running

```bash
# Terminal 1: start the simulated portal (http://127.0.0.1:8000)
uvicorn customer_environment.app:app --reload

# Terminal 2: give Relay an instruction
python main.py "Register Priya Patel as a Data Analyst in Finance. Her email is priya.patel@acme.com."
```

Runs are recorded in `logs/relay.log`.

## Tested scenarios (manual, v0.1)

| Scenario | Expected behaviour | Result |
|---|---|---|
| Valid instruction | Register and verify | done |
| Missing email | Stop at interpretation; portal never touched | done |
| Duplicate employee | Portal rejects; Relay reports the reason | done |
| Portal unavailable | Fail fast with a clear error | done |

## Known limitations and next steps

- Temporary failures (portal down) and permanent ones (duplicate) are handled the same way. Next: retry vs. escalate.
- A run that stops partway through may not be logged. Next: guarantee logging on every run.
- Tests are manual. Next: automated tests.
- One workflow and one simulated customer so far.