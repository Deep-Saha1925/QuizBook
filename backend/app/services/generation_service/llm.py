import logging
from dataclasses import dataclass

from google import genai
from google.genai import types

from app.core.config import get_settings

logger = logging.getLogger(__name__)

@dataclass
class LLMResult:
    text: str
    input_tokens: int | None
    output_tokens: int | None

def generate(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.2,
    json_output: bool = False,
) -> LLMResult:
    """The ONLY place in QuizBook that talks to an LLM provider."""
    settings = get_settings()
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not set in backend/.env")

    client = genai.Client(api_key=settings.gemini_api_key)
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        temperature=temperature,
        response_mime_type="application/json" if json_output else "text/plain",
    )
    response = client.models.generate_content(
        model=settings.llm_model, contents=user_prompt, config=config
    )
    usage = response.usage_metadata
    logger.info("LLM call: %s in / %s out tokens", usage.prompt_token_count, usage.candidates_token_count)
    return LLMResult(
        text=response.text or "",
        input_tokens=usage.prompt_token_count,
        output_tokens=usage.candidates_token_count,
    )