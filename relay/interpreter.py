"""
Interpreter: Relay's "brain".

Turns a plain-English HR instruction into structured employee data using
an LLM, then validates that data BEFORE anything is allowed to act on the
portal. The LLM only proposes; this file decides whether to trust it.
"""

import json
import os
import re
from dataclasses import dataclass, field

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()  # reads GROQ_API_KEY from the .env file

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
MODEL = "openai/gpt-oss-20b"

# Customer-specific configuration: the departments Acme Corp's portal accepts.
ALLOWED_DEPARTMENTS = [
    "Engineering",
    "Human Resources",
    "Finance",
    "Sales",
    "Marketing",
    "Operations",
]

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

SYSTEM_PROMPT = f"""You extract employee registration details from an HR instruction.

Return the employee's full name, email, department and job title.

Rules:
- Only use information explicitly stated in the instruction. Never guess or invent values.
- If a field is not stated, return an empty string for it.
- Never construct an email address from the person's name.
- department must be exactly one of: {", ".join(ALLOWED_DEPARTMENTS)}; use an empty string if none clearly matches.
"""

# The exact shape the LLM's answer must follow (enforced by the provider in strict mode)
RESPONSE_SCHEMA = {
    "type": "object",
    "properties": {
        "name": {"type": "string"},
        "email": {"type": "string"},
        "department": {"type": "string", "enum": ALLOWED_DEPARTMENTS + [""]},
        "job_title": {"type": "string"},
    },
    "required": ["name", "email", "department", "job_title"],
    "additionalProperties": False,
}


@dataclass
class InterpretationResult:
    """A structured record of what the interpreter understood."""
    success: bool
    employee: dict | None
    errors: list[str] = field(default_factory=list)


def _get_client() -> OpenAI:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set. Add it to your .env file.")
    return OpenAI(api_key=api_key, base_url=GROQ_BASE_URL)


def extract_fields(instruction: str) -> dict:
    """Ask the LLM to turn the instruction into the four employee fields."""
    client = _get_client()
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": instruction},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "employee_registration",
                "strict": True,
                "schema": RESPONSE_SCHEMA,
            },
        },
        temperature=0,
    )
    return json.loads(response.choices[0].message.content)


def validate(employee: dict, instruction: str) -> list[str]:
    """Check the LLM's output with plain code. Returns a list of problems (empty = valid)."""
    errors = []

    for field_name in ("name", "email", "department", "job_title"):
        if not str(employee.get(field_name, "")).strip():
            errors.append(f"Missing {field_name}: not found in the instruction.")

    email = str(employee.get("email", "")).strip()
    if email:
        if not EMAIL_PATTERN.match(email):
            errors.append(f"Invalid email format: {email}")
        # Guard against the LLM inventing an email that was never in the instruction
        if email.lower() not in instruction.lower():
            errors.append(f"Email '{email}' does not appear in the instruction (possible fabrication).")

    department = employee.get("department", "")
    if department and department not in ALLOWED_DEPARTMENTS:
        errors.append(f"Unknown department: {department}")

    return errors


def interpret(instruction: str) -> InterpretationResult:
    """Full interpretation step: LLM extraction, then code validation."""
    try:
        employee = extract_fields(instruction)
    except Exception as e:  # network errors, bad key, rate limits, unparseable output
        return InterpretationResult(False, None, [f"LLM call failed: {e}"])

    errors = validate(employee, instruction)
    return InterpretationResult(success=not errors, employee=employee, errors=errors)


if __name__ == "__main__":
    test_instruction = (
        "Register Priya Patel as a Data Analyst in the Finance department. "
        "Her email is priya.patel@acme.com."
    )
    print(interpret(test_instruction))