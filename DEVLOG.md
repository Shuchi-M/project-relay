# Project Relay - Development Log

## Sprint 1 (Dec 9, 10 and 12, 2026)

### Goal
Build a minimal end-to-end vertical slice: a natural-language instruction is
interpreted by an LLM, validated, and executed through a simulated legacy web
portal with no API.

### Built
- Project setup: Python 3.12 virtual environment, pinned dependencies, Git and GitHub repository.
- Simulated customer environment (Acme Corp HR portal): FastAPI app, SQLite
  database, HTML form. No API, so registration is only possible through the UI.
- Executor (relay/executor.py): deterministic Playwright automation that fills
  the form by visible labels, submits, and verifies the employee row in the portal.
- Interpreter (relay/interpreter.py): Groq LLM (openai/gpt-oss-20b) with a strict
  JSON schema and temperature 0, followed by code validation (missing fields,
  email format, allowed departments, email provenance check against fabrication).
- Coordinator (main.py): runs interpretation then execution, stops at the first
  failing stage, and reports which stage failed and why.
- Logger (relay/logger.py): one structured JSON Lines record per run, with
  outcome, failure stage, errors and timings (total and execution).

### Key decisions
- The AI proposes, code decides: LLM output is validated before it can act.
- Execution is deterministic (no AI), so it is reliable, cheap and testable on its own.
- Relay only interacts with the portal through its web page, never its code or database.
- The portal returns distinct error codes (400 invalid, 409 duplicate) so failures can be told apart.
- Groq was chosen for its free tier, strict structured output and OpenAI-compatible API (easy to switch provider later).
- API key kept in .env (git-ignored); .env.example committed as a template.

### Tests (manual)
| Scenario            | Result                                                |
|---------------------|-------------------------------------------------------|
| Valid instruction   | Registered and verified                               |
| Missing email       | Stopped at interpretation; browser never opened       |
| Duplicate employee  | Portal rejected; reason reported                      |
| Portal unavailable  | Failed fast (about 1.2 s) with a clear error          |

Timing: full runs take about 4.8 s, of which the LLM call is about 0.5 s
(browser time includes a deliberate slow-down for observation).

### Issues and fixes
- System Python was 3.9 (end of life); installed Python 3.12 through Homebrew.
- First push failed because the GitHub repository had not been created yet.
- Dependency version pins were not saved before the first commit; fixed in a follow-up commit.
- .env was empty because the file was not saved; diagnosed by checking variable names without printing the key.
- main.py was saved incomplete, so one successful run was not logged.

### Observations (input for next steps and research)
- Execution failures need classification: temporary (portal down), permanent
  (duplicate) and unknown outcome (submitted, but confirmation lost). They need
  different responses: retry, escalate, verify before retrying.
- A run that stops partway through may not be logged. Logging a start event and a
  terminal event would make interrupted runs detectable (it cannot be fully guaranteed).
- The fabrication check did not trigger in testing because the model returned an
  empty email as instructed; it remains a backstop.
- Emerging research direction: compare stop-on-failure (Sprint 1), rule-based
  recovery (Sprint 2) and AI-assisted recovery (future) on identical failures.

### Next task (Sprint 2: Reliability and Recovery)
Structured failure classification (validation, temporary, permanent, unknown,
internal), bounded safe retries (max 3 attempts), escalation as a structured
result, execution-stage tracking, start and terminal run logging, and automated
recovery tests. Stretch: verify unknown outcomes through the portal instead of
resubmitting.

The Sprint 1 final commit is tagged `sprint-1` as the reproducible Baseline A.