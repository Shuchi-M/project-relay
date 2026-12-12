"""
Simulated legacy HR onboarding portal ("Acme Corp").

This is the customer's software that Relay will later operate.
It deliberately offers NO API for automation: the only way to
register an employee is through the HTML form, like a human would.
"""

import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from customer_environment.database import add_employee, init_db, list_employees

# The only departments this company accepts (shown as a dropdown on the form)
DEPARTMENTS = [
    "Engineering",
    "Human Resources",
    "Finance",
    "Sales",
    "Marketing",
    "Operations",
]

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Runs once when the portal starts: make sure the database table exists."""
    init_db()
    yield


app = FastAPI(title="Acme Corp HR Portal", lifespan=lifespan)


def render_portal(request: Request, message=None, error=None, status_code=200):
    """Build the portal page with the form, the employee list and any message."""
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "departments": DEPARTMENTS,
            "employees": list_employees(),
            "message": message,
            "error": error,
        },
        status_code=status_code,
    )


@app.get("/", response_class=HTMLResponse)
def portal_home(request: Request, registered: str | None = None):
    """Show the portal. If someone was just registered, show a confirmation."""
    message = f"Employee {registered} registered successfully." if registered else None
    return render_portal(request, message=message)


@app.post("/register")
def register_employee(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    department: str = Form(...),
    job_title: str = Form(...),
):
    """Receive the submitted form, validate it, and save the employee."""
    name = name.strip()
    email = email.strip().lower()
    job_title = job_title.strip()

    if not name or not email or not job_title:
        return render_portal(request, error="All fields are required.", status_code=400)

    if department not in DEPARTMENTS:
        return render_portal(request, error=f"Unknown department: {department}", status_code=400)

    try:
        add_employee(name, email, department, job_title)
    except sqlite3.IntegrityError:
        return render_portal(
            request,
            error=f"An employee with email {email} already exists.",
            status_code=409,
        )

    # Redirect after a successful submit, so refreshing the page can't submit twice
    return RedirectResponse(url=f"/?registered={name}", status_code=303)