"""
Executor: Relay's "hands".

Takes structured employee data and registers the employee through the
portal's web page using a real browser (Playwright), then verifies that
the registration actually shows up in the portal.

Deterministic: no AI here. Same input -> same actions every time.
"""

import time
from dataclasses import asdict, dataclass

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

PORTAL_URL = "http://127.0.0.1:8000"
STEP_TIMEOUT_MS = 5000  # fail fast instead of hanging if something is wrong


@dataclass
class ExecutionResult:
    """A structured record of what happened during one execution."""
    success: bool
    message: str
    duration_seconds: float


def register_employee(employee: dict, headless: bool = True) -> ExecutionResult:
    """Fill and submit the portal's registration form, then verify the result."""
    start = time.perf_counter()

    def finish(success: bool, message: str) -> ExecutionResult:
        duration = round(time.perf_counter() - start, 2)
        return ExecutionResult(success, message, duration)

    with sync_playwright() as p:
        # slow_mo pauses between actions so a human can watch when headless=False
        browser = p.chromium.launch(headless=headless, slow_mo=0 if headless else 600)
        page = browser.new_page()
        page.set_default_timeout(STEP_TIMEOUT_MS)

        try:
            # 1. Open the portal
            page.goto(PORTAL_URL)

            # 2. Fill the form, finding each field by its visible label (like a human would)
            page.get_by_label("Full Name", exact=True).fill(employee["name"])
            page.get_by_label("Email", exact=True).fill(employee["email"])
            page.get_by_label("Department", exact=True).select_option(employee["department"])
            page.get_by_label("Job Title", exact=True).fill(employee["job_title"])

            # 3. Submit, then wait for the portal to show an outcome banner
            page.get_by_role("button", name="Register Employee").click()
            page.locator("#status-message, #error-message").first.wait_for()

            # 4. Did the portal reject it?
            error_banner = page.locator("#error-message")
            if error_banner.count() > 0:
                return finish(False, f"Portal rejected the registration: {error_banner.inner_text()}")

            # 5. Verify: the employee's row appears in the table with the right details
            row = page.locator("#employee-table tr", has_text=employee["email"].strip().lower())
            if row.count() == 0:
                return finish(False, "Portal showed success, but the employee is not in the table.")

            row_text = row.first.inner_text()
            for field in ("name", "department", "job_title"):
                if employee[field].strip() not in row_text:
                    return finish(False, f"Employee row found, but '{field}' does not match.")

            return finish(True, f"Registered {employee['name']} and verified in the portal.")

        except PlaywrightTimeoutError as e:
            return finish(False, f"Timed out waiting for the portal: {e.message.splitlines()[0]}")
        except PlaywrightError as e:
            return finish(False, f"Browser error (is the portal running?): {e.message.splitlines()[0]}")
        finally:
            browser.close()


if __name__ == "__main__":
    # Hardcoded test input for now; the LLM will produce this in Block 5
    sample_employee = {
        "name": "John Doe",
        "email": "john.doe@acme.com",
        "department": "Finance",
        "job_title": "Financial Analyst",
    }
    result = register_employee(sample_employee, headless=False)
    print(asdict(result))