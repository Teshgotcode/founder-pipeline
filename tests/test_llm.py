import json

import httpx

from founder_pipeline.llm import LLM


def test_anthropic_request_shape(monkeypatch):
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["headers"] = dict(request.headers)
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json={"content": [{"type": "text", "text": "ok"}]})

    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    llm = LLM(
        {"provider": "anthropic", "model": "test-model", "base_url": "https://api.test"},
        transport=httpx.MockTransport(handler),
    )
    out = llm.chat("system prompt", [{"role": "user", "content": "hello"}])

    assert out == "ok"
    assert seen["url"] == "https://api.test/v1/messages"
    assert seen["headers"]["x-api-key"] == "test-key"
    assert seen["headers"]["anthropic-version"] == "2023-06-01"
    assert seen["body"]["system"] == "system prompt"
    assert seen["body"]["messages"] == [{"role": "user", "content": "hello"}]


def test_openai_compatible_request_shape(monkeypatch):
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["headers"] = dict(request.headers)
        seen["body"] = json.loads(request.content)
        return httpx.Response(
            200, json={"choices": [{"message": {"role": "assistant", "content": "hi"}}]}
        )

    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    llm = LLM(
        {"provider": "openai-compatible", "model": "test-model", "base_url": "https://api.test"},
        transport=httpx.MockTransport(handler),
    )
    out = llm.chat("system prompt", [{"role": "user", "content": "hello"}])

    assert out == "hi"
    assert seen["url"] == "https://api.test/chat/completions"
    assert seen["headers"]["authorization"] == "Bearer test-key"
    assert seen["body"]["messages"][0] == {"role": "system", "content": "system prompt"}
    assert seen["body"]["messages"][1] == {"role": "user", "content": "hello"}


def test_mock_scripted_responses():
    llm = LLM({"provider": "mock", "mock_responses": ["first", "second"]})
    assert llm.chat("s", [{"role": "user", "content": "q"}]) == "first"
    assert llm.chat("s", [{"role": "user", "content": "q"}]) == "second"
    # exhausted: the last scripted reply repeats
    assert llm.chat("s", [{"role": "user", "content": "q"}]) == "second"
