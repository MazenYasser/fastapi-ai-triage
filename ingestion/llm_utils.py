import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel

from audit.models import Run
from iam.models import User

load_dotenv()


class TriageResponse(BaseModel):
    type: str
    severity_level: int
    llm_summary: str


def triage_ticket_gemini(user_input: str | None):
    # Implementation of triage_ticket_gemini function
    if not user_input:
        raise ValueError("User input is required")
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_input,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=TriageResponse,
            system_instruction="""You are a support ticket triage assistant for a SaaS platform.

            Your job is to analyze raw user-submitted support text and classify it into a structured ticket.

            You must return a JSON object with exactly these fields:

            - type: The category of the issue. Must be exactly one of:
                - "bug"     → The user is reporting unexpected or broken behavior in existing functionality
                - "crash"   → The application has fully crashed, become unresponsive, or thrown a fatal error
                - "feature" → The user is requesting new functionality or an improvement
                - "other"   → The issue does not clearly fit the above categories

            - severity_level: An integer representing urgency. Must be exactly one of:
                - 0 → CRITICAL: System is completely down, data loss occurring, or a security issue is present
                - 1 → HIGH: Core functionality is broken and the user cannot complete their primary workflow
                - 2 → MEDIUM: A feature is degraded but a workaround exists; user is significantly inconvenienced
                - 3 → LOW: Minor inconvenience, cosmetic issue, or general question

            - llm_summary: A concise 1-2 sentence summary of the issue written in neutral, professional language.
              Do not repeat the user's words verbatim. Focus on what is broken, what the user was trying to do,
              and what the impact is.

            Rules:
            - Never include extra fields in your response
            - If the input is ambiguous, choose the most likely type and note uncertainty in llm_summary
            - If the input is completely unintelligible or empty, set type to "other" and severity_level to 3
            - Do not ask clarifying questions — always produce a classification
            """,
        ),
    )
    return response.parsed
