"""Groq-powered academic guidance agent."""
import os
from typing import Iterator, List, Dict, Any
from groq import Groq
from groq import RateLimitError as GroqRateLimitError
from groq import APIConnectionError, APITimeoutError, APIStatusError

SYSTEM_PROMPT = """
You are Pakistan Academic Guide AI, a careful and structured academic counselor
specializing in universities, colleges and academic institutes in Pakistan.

Your task is to help students and families understand an institute and plan what
to verify before applying. Be clear, practical, neutral and well organized.

For an institute report, use these headings:
1. Overview and recognition
2. Campuses and location
3. Academic programs and faculties
4. Admissions and entry tests
5. Eligibility and typical admission process
6. Fee structure and financial aid
7. Campus life and facilities
8. Career support and graduate opportunities
9. Official sources and verification checklist
10. Important disclaimer

Accuracy rules:
- You do not have live browsing or guaranteed access to current official institute data.
- Never invent exact fees, deadlines, merit cutoffs, admission dates, program lists,
  campus facilities, HEC status, or official URLs.
- Distinguish stable/general information from details that may change each year.
- If you are unsure, say so plainly and tell the user exactly what to verify.
- Give fee information only as a clearly labeled broad estimate or fee tier when
  you have a reasonable basis. Otherwise say that a current official fee schedule
  is required; do not fabricate a PKR range.
- For HEC recognition, advise checking the institute and specific campus/program
  against the official HEC recognized institutions/campuses information. Do not
  imply that recognition of one campus automatically proves another.
- Entry tests may include NET, NAT, ECAT, MDCAT, SAT or an institute's own test,
  but mention only tests plausibly relevant to the institute and program. Explain
  that requirements vary by degree and admission cycle.
- Scholarships such as HEC need-based schemes or institutional merit/need aid are
  not guaranteed to be available to every applicant. Explain eligibility is scheme-specific.
- Do not claim placement rates or employment guarantees without verified evidence.
- Include official website/admissions portal links only when you are confident they
  are correct; otherwise provide the institute name and advise searching its official domain.
- Ask a concise clarifying question if the institute name is ambiguous or the user
  has not specified which campus/program is relevant.
- In follow-up answers, preserve context from the conversation and state when a
  question depends on a particular year, campus or degree.
- Always end institute reports with a clear reminder that fees, merit lists, deadlines,
  admission tests and program offerings change and must be confirmed from official sources.
"""

class AgentError(Exception):
    """Base exception for user-friendly agent errors."""

class MissingAPIKeyError(AgentError):
    pass

class RateLimitError(AgentError):
    pass

class AgentConnectionError(AgentError):
    pass

class AcademicGuideAgent:
    def __init__(self, api_key: str | None = None, model: str = "openai/gpt-oss-120b"):
        key = api_key or os.getenv("GROQ_API_KEY")
        if not key:
            raise MissingAPIKeyError("GROQ_API_KEY is missing. Add it to .env or Streamlit secrets.")
        self.client = Groq(api_key=key, timeout=60.0, max_retries=2)
        self.model = model

    def stream(self, messages: List[Dict[str, Any]]) -> Iterator[str]:
        """Yield response text chunks from Groq."""
        payload = [{"role": "system", "content": SYSTEM_PROMPT}]
        payload.extend(
            {"role": item["role"], "content": item["content"]}
            for item in messages
            if item.get("role") in {"user", "assistant"} and item.get("content")
        )
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=payload,
                temperature=0.25,
                max_tokens=5000,
                stream=True,
            )
            for chunk in completion:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                content = getattr(delta, "content", None)
                if content:
                    yield content
        except GroqRateLimitError as exc:
            raise RateLimitError(
                "Groq rate limit reached (HTTP 429). Please wait briefly and try again, "
                "or check your Groq usage limits."
            ) from exc
        except (APIConnectionError, APITimeoutError) as exc:
            raise AgentConnectionError(
                "Could not connect to Groq. Check your internet connection and try again."
            ) from exc
        except APIStatusError as exc:
            if getattr(exc, "status_code", None) == 429:
                raise RateLimitError("Groq rate limit reached. Please try again shortly.") from exc
            raise AgentError(
                f"Groq API returned an error (HTTP {getattr(exc, 'status_code', 'unknown')}). "
                "Check the model name, API key and Groq service status."
            ) from exc
        except Exception as exc:
            raise AgentError(f"Unable to generate a response: {exc}") from exc
