import json
import os
from pathlib import Path
from typing import Any
from typing import List

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    load_dotenv = None

if load_dotenv:
    load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Cold Email Personalizer")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class PersonalizeRequest(BaseModel):
    seeker_profile: str = Field(..., min_length=40, max_length=8000)
    job_role: str = Field(..., min_length=8, max_length=4000)
    recruiter_name: str = Field(default="", max_length=120)
    company_name: str = Field(default="", max_length=120)
    tone: str = Field(default="warm", max_length=40)
    call_to_action: str = Field(default="a quick chat about the role", max_length=160)


class PersonalizeResponse(BaseModel):
    subject: str
    email: str
    personalization_notes: List[str]
    demo_mode: bool = False


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    with open(STATIC_DIR / "index.html", "r", encoding="utf-8") as file:
        return file.read()


@app.post("/api/personalize", response_model=PersonalizeResponse)
def personalize(payload: PersonalizeRequest) -> PersonalizeResponse:
    if not os.getenv("OPENAI_API_KEY"):
        return _demo_response(payload)

    from openai import OpenAI

    client = OpenAI()
    model = os.getenv("OPENAI_MODEL", "gpt-5.2")

    try:
        response = client.responses.create(
            model=model,
            instructions=SYSTEM_PROMPT,
            input=_build_user_prompt(payload),
            max_output_tokens=900,
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"OpenAI request failed: {exc}") from exc

    text = getattr(response, "output_text", "") or ""
    return _parse_model_response(text)


SYSTEM_PROMPT = """
You are an expert career coach helping a job seeker write concise, ethical cold
outreach to a recruiter. Use only evidence in the pasted job seeker profile and
job role. Do not invent employers, skills, schools, numbers, referrals, or
personal facts. Write directly to the recruiter. Keep it specific, confident,
human, and low-pressure.

Return only JSON with these keys:
{
  "subject": "short email subject",
  "email": "the full cold email",
  "personalization_notes": ["why this is personalized", "risk or assumption"]
}
"""


def _build_user_prompt(payload: PersonalizeRequest) -> str:
    return f"""
Job seeker profile:
{payload.seeker_profile}

Target job or role:
{payload.job_role}

Recruiter name: {payload.recruiter_name or "not provided"}
Company name: {payload.company_name or "not provided"}
Tone: {payload.tone}
Preferred CTA: {payload.call_to_action}

Write one cold email from the job seeker to the recruiter. The email should:
- Open with interest in the company, role, or recruiting focus.
- Connect the job seeker's background to the target role.
- Mention 1-2 relevant skills or proof points from the profile.
- Avoid hype, false familiarity, and generic flattery.
- Include a clear but soft CTA.
- Stay under 160 words.
"""


def _parse_model_response(text: str) -> PersonalizeResponse:
    clean = text.strip()
    if clean.startswith("```"):
        clean = clean.strip("`")
        clean = clean.removeprefix("json").strip()

    try:
        data: dict[str, Any] = json.loads(clean)
    except json.JSONDecodeError:
        return PersonalizeResponse(
            subject="Tailored role conversation",
            email=clean,
            personalization_notes=["The model returned plain text instead of JSON."],
        )

    return PersonalizeResponse(
        subject=str(data.get("subject", "Tailored role conversation")).strip(),
        email=str(data.get("email", "")).strip(),
        personalization_notes=[
            str(item).strip()
            for item in data.get("personalization_notes", [])
            if str(item).strip()
        ],
    )


def _demo_response(payload: PersonalizeRequest) -> PersonalizeResponse:
    first_line = payload.seeker_profile.strip().splitlines()[0][:120]
    company = payload.company_name.strip() or "your team"
    recruiter = payload.recruiter_name.strip() or "there"

    email = f"""Hi {recruiter},

I came across the opening at {company} and wanted to reach out directly. My background includes: {first_line}.

The role stood out to me because it focuses on {payload.job_role.strip()[:180]}. That lines up with the kind of work I am looking for and the problems I have been building around.

Would you be open to {payload.call_to_action.strip()}? I would be glad to share my resume or a few relevant projects.

Best,
Your Name"""

    return PersonalizeResponse(
        subject=f"Interested in opportunities at {company}",
        email=email,
        personalization_notes=[
            "Demo mode is active because OPENAI_API_KEY is not set.",
            "The real OpenAI-backed version will extract stronger profile-to-role matches.",
        ],
        demo_mode=True,
    )
