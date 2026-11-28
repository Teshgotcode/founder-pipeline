"""LLM providers: anthropic, openai-compatible, and a deterministic mock."""

import os

import httpx
from dotenv import load_dotenv

from .session import ARTIFACT_CLOSE, ARTIFACT_OPEN

load_dotenv()

_DEFAULT_BASE = {
    "anthropic": "https://api.anthropic.com",
    "openai-compatible": "https://api.openai.com",
}

# Built-in mock artifact for challenge runs: two counterarguments in the exact
# format the prompt and gates expect.
_CHALLENGE_ARTIFACT = (
    "### Counterargument 1\n"
    "You have not shown anyone wants this. Kill criteria: fewer than three of "
    "your testers describe the problem as painful. Evidence that would change "
    "my mind: testers describe the problem unprompted and ask when they can use it.\n"
    "### Counterargument 2\n"
    "An existing tool probably already covers your one core feature. Kill "
    "criteria: testers say they solve this inside something they already pay "
    "for. Evidence that would change my mind: testers describe workarounds they hate."
)


class LLM:
    def __init__(self, config: dict, transport: httpx.BaseTransport | None = None):
        self.provider = config.get("provider", "mock")
        self.model = config.get("model", "mock-1")
        self.base_url = config.get("base_url") or _DEFAULT_BASE.get(self.provider)
        self._script = list(config.get("mock_responses") or [])
        self._pos = 0
        self._client = httpx.Client(transport=transport, timeout=120.0)

    def chat(self, system: str, messages: list[dict]) -> str:
        if self.provider == "mock":
            return self._mock_chat(system, messages)
        if self.provider == "anthropic":
            return self._anthropic_chat(system, messages)
        return self._openai_chat(system, messages)

    def _mock_chat(self, system: str, messages: list[dict]) -> str:
        if self._script:
            item = self._script[min(self._pos, len(self._script) - 1)]
            self._pos += 1
            return item
        # Built-in deterministic generator: an immediate artifact for challenge
        # runs (their system prompt mentions counterarguments), otherwise a
        # short question loop that terminates after two founder answers.
        n_user = sum(1 for m in messages if m["role"] == "user")
        last = messages[-1]["content"] if messages else ""
        if "counterargument" in (system + last).lower():
            return f"{ARTIFACT_OPEN}\n{_CHALLENGE_ARTIFACT}\n{ARTIFACT_CLOSE}"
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
