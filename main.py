"""
Project Relay entry point: the coordinator.

Runs the pipeline in order:
    instruction -> interpreter (understand + validate) -> executor (act + verify)

Stops at the first stage that fails, reports WHICH stage failed and why,
and logs every run as a structured record.
"""

import json
import sys
import time  # NEW

from relay.executor import register_employee
from relay.interpreter import interpret
from relay.logger import log_run  # NEW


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
        "execution_seconds": execution.duration_seconds,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Usage: python main.py "Register Jane Smith as a Software Engineer in Engineering, email jane@acme.com"')
        sys.exit(1)

    instruction = sys.argv[1]
    print(f"Instruction: {instruction}\n")

    start = time.perf_counter()  # NEW
    result = run(instruction, headless=False)
    result["total_seconds"] = round(time.perf_counter() - start, 2)  # NEW

    log_run(instruction, result)  # NEW
    print(json.dumps(result, indent=2))