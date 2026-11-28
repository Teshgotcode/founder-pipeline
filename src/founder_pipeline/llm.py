"""LLM providers: anthropic, openai-compatible, and a deterministic mock."""

import os
from pathlib import Path

import httpx
from dotenv import load_dotenv

from .mock_fixtures import FIXTURES, QUESTIONS
from .session import ARTIFACT_CLOSE, ARTIFACT_OPEN

_DEFAULT_BASE = {
    "anthropic": "https://api.anthropic.com",
    # base_url is the full prefix up to /chat/completions
    "openai-compatible": "https://api.openai.com/v1",
}


class LLM:
    def __init__(self, config: dict, transport: httpx.BaseTransport | None = None):
        self.provider = config.get("provider", "mock")
        self.model = config.get("model", "mock-1")
        self.base_url = config.get("base_url") or _DEFAULT_BASE.get(self.provider)
        self._script = list(config.get("mock_responses") or [])
        self._pos = 0
        self._client = httpx.Client(transport=transport, timeout=120.0)

    def chat(self, system: str, messages: list[dict], step: str | None = None) -> str:
        if self.provider == "mock":
            return self._mock_chat(messages, step)
        if self.provider == "anthropic":
            return self._anthropic_chat(system, messages)
        return self._openai_chat(system, messages)

    def _mock_chat(self, messages: list[dict], step: str | None) -> str:
        if self._script:
            item = self._script[min(self._pos, len(self._script) - 1)]
            self._pos += 1
            return item
        fixture = FIXTURES.get(step or "")
        n_user = sum(1 for m in messages if m["role"] == "user")
        if fixture is not None:
            # Ask one question first so the session loop is exercised.
            if n_user == 0:
                return QUESTIONS.get(step or "", "Question 1: Tell me more.")
            return f"{ARTIFACT_OPEN}\n{fixture}\n{ARTIFACT_CLOSE}"
        # Unregistered step: short question loop ending in a generic artifact.
        if n_user >= 2:
            return (
                f"{ARTIFACT_OPEN}\n"
                "## Who has it\nA mock artifact. The founder described the problem.\n"
                f"{ARTIFACT_CLOSE}"
            )
        return (
            f"Question {n_user + 1}: Who has the problem you want to solve, "
            "and what do they do about it now?"
        )

    def _anthropic_chat(self, system: str, messages: list[dict]) -> str:
        r = self._client.post(
            f"{self.base_url}/v1/messages",
            headers={
                "x-api-key": os.environ.get("ANTHROPIC_API_KEY", ""),
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": self.model,
                "max_tokens": 4096,
                "system": system,
                "messages": messages,
            },
        )
        r.raise_for_status()
        blocks = r.json().get("content", [])
        return "".join(b.get("text", "") for b in blocks if b.get("type") == "text")

    def _openai_chat(self, system: str, messages: list[dict]) -> str:
        r = self._client.post(
            f"{self.base_url}/chat/completions",
            headers={
                "Authorization": "Bearer " + os.environ.get("OPENAI_API_KEY", "")
            },
            json={
                "model": self.model,
                "messages": [{"role": "system", "content": system}, *messages],
            },
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]


def build_llm(ws: Path) -> LLM:
    """Build the LLM from the workspace config, loading .env from ws (then cwd)."""
    from .state import load_config

    for env_file in (Path(ws) / ".env", Path.cwd() / ".env"):
        if env_file.is_file():
            load_dotenv(env_file)
            break
    return LLM(load_config(Path(ws)))
