# Project Relay

An AI system that turns plain-language instructions into automated actions inside existing business software, including software that has no API.

## Status

Early development (v0.1, in progress).

## The first goal

An HR employee types an instruction like:

> Register Jane Smith as a Software Engineer in the Engineering department.

Relay should understand it, fill in the company's onboarding portal automatically, check that it worked, and record what happened.

## Tech stack

- **Python 3.12**: the main language
- **FastAPI + HTML**: a simulated company portal to automate
- **SQLite**: the portal's database
- **Playwright**: browser automation (Relay's "hands")

## Setup

```bash
# 1. Create and activate a virtual environment
python3.12 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Install the browser Playwright controls
playwright install chromium
```