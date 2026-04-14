import logging

import openai
from openai import AsyncOpenAI

from config import settings

logger = logging.getLogger(__name__)


class LLMError(Exception):
    """Raised when an upstream LLM call fails for any reason.

    Why a domain exception: callers (and FastAPI exception handlers) catch
    one specific type instead of the full openai exception hierarchy, and
    the HTTP boundary maps it to a status code in main.py.
    """


class LLMClient:
    """Provider-agnostic LLM client.

    Why AsyncOpenAI: it's an async httpx-based client that speaks the OpenAI
    chat-completions protocol. Ollama exposes the same protocol under /v1,
    so the *same* client works against either backend — switching providers
    means changing LLM_BASE_URL/LLM_API_KEY/LLM_MODEL in .env.
    """

    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        model: str | None = None,
    ) -> None:
        self._model = model or settings.LLM_MODEL
        self._client = AsyncOpenAI(
            base_url=base_url or settings.LLM_BASE_URL,
            api_key=api_key or settings.LLM_API_KEY,
        )

    async def complete(self, prompt: str) -> str:
        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": prompt}],
                stream=False,
            )
        except openai.APIConnectionError as exc:
            raise LLMError(f"could not reach LLM backend: {exc}") from exc
        except openai.RateLimitError as exc:
            raise LLMError(f"LLM rate limit exceeded: {exc}") from exc
        except openai.APIStatusError as exc:
            raise LLMError(
                f"LLM returned status {exc.status_code}: {exc.message}"
            ) from exc

        return response.choices[0].message.content or ""
