"""
Project Relay entry point: the coordinator.

Runs the pipeline in order:
    instruction -> interpreter (understand + validate) -> executor (act + verify)

Stops at the first stage that fails, and reports WHICH stage failed and why.
"""

import json
import sys

from relay.executor import register_employee
from relay.interpreter import interpret


def run(instruction: str, headless: bool = True) -> dict:
    """Run one instruction through the full Relay pipeline."""
    # Stage 1: understand the instruction (AI) and validate the result (code)
    interpretation = interpret(instruction)
    if not interpretation.success:
        return {
            "success": False,
            "failed_stage": "interpretation",
            "extracted": interpretation.employee,
            "errors": interpretation.errors,
        }

    # Stage 2: act on the portal (deterministic) and verify the outcome
    execution = register_employee(interpretation.employee, headless=headless)
    return {
        "success": execution.success,
        "failed_stage": None if execution.success else "execution",
        "employee": interpretation.employee,
        "message": execution.message,
        "duration_seconds": execution.duration_seconds,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python main.py "Register Jane Smith as a Software Engineer in Engineering, email jane@acme.com"')
        sys.exit(1)

    instruction = sys.argv[1]
    print(f"Instruction: {instruction}\n")
    result = run(instruction, headless=False)
    print(json.dumps(result, indent=2))