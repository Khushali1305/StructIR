"""Minimal LLM client layer (stdlib only). `AnthropicClient` is UNTESTED against the live API (the development sandbox has no key);
its request/response handling and retry logic are tested against a simulated transport. Use `--dry-run` on the scripts first."""
from __future__ import annotations

import json
import os
import random
import time
import urllib.error
import urllib.request
from typing import Callable, Protocol


class LLMError(RuntimeError):
    pass


class LLMClient(Protocol):
    name: str

    def complete(self, prompt: str, *, max_tokens: int = 1024, temperature: float = 0.0) -> str: ...


class AnthropicClient:
    RETRY_STATUS = {408, 429, 500, 502, 503, 504, 529}

    def __init__(self, model: str, api_key: str | None = None, max_retries: int = 6, timeout: float = 120.0,
                 url: str = "https://api.anthropic.com/v1/messages", sleep: Callable[[float], None] = time.sleep):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise LLMError("no API key: set the ANTHROPIC_API_KEY environment variable (never paste keys into chat or commit them)")
        self.model, self.name = model, f"anthropic:{model}"
        self.max_retries, self.timeout, self.url, self._sleep = max_retries, timeout, url, sleep

    def complete(self, prompt: str, *, max_tokens: int = 1024, temperature: float = 0.0) -> str:
        body = json.dumps({"model": self.model, "max_tokens": max_tokens, "temperature": temperature,
                           "messages": [{"role": "user", "content": prompt}]}).encode("utf-8")
        headers = {"x-api-key": self.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
        last = "unknown error"
        for attempt in range(self.max_retries + 1):
            try:
                req = urllib.request.Request(self.url, data=body, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
                if not text:
                    raise LLMError(f"empty completion (stop_reason={data.get('stop_reason')!r})")
                return text
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code not in self.RETRY_STATUS:
                    raise LLMError(f"{last}: non-retryable (check model name / key / request)") from None
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = f"network: {type(e).__name__}"
            if attempt < self.max_retries:
                self._sleep(min(60.0, 2.0 ** attempt) + random.random())
        raise LLMError(f"gave up after {self.max_retries + 1} attempts ({last})")


class FakeClient:
    """Deterministic stand-in for tests and dry runs. `responder(prompt) -> str`."""
    def __init__(self, responder: Callable[[str], str], name: str = "fake"):
        self.responder, self.name, self.calls = responder, name, 0

    def complete(self, prompt: str, *, max_tokens: int = 1024, temperature: float = 0.0) -> str:
        self.calls += 1
        return self.responder(prompt)


class OpenAICompatClient:
    """Any OpenAI-compatible chat endpoint, intended for a LOCAL open-weights model served by vLLM on your own GPU, e.g.
        vllm serve Qwen/Qwen2.5-14B-Instruct --max-model-len 8192        (then base_url=http://localhost:8000/v1)
    No API key is needed for a local server. stdlib only; retries like AnthropicClient. Tested here against a local stub server."""
    RETRY_STATUS = {408, 429, 500, 502, 503, 504}

    def __init__(self, model: str, base_url: str = "http://localhost:8000/v1", api_key: str | None = None,
                 max_retries: int = 6, timeout: float = 300.0, sleep: Callable[[float], None] = time.sleep):
        self.model, self.name = model, f"openai-compat:{model}"
        self.url = base_url.rstrip("/") + "/chat/completions"
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY") or "EMPTY"
        self.max_retries, self.timeout, self._sleep = max_retries, timeout, sleep

    def complete(self, prompt: str, *, max_tokens: int = 1024, temperature: float = 0.0) -> str:
        body = json.dumps({"model": self.model, "max_tokens": max_tokens, "temperature": temperature, "seed": 0,
                           "messages": [{"role": "user", "content": prompt}]}).encode("utf-8")
        headers = {"Authorization": f"Bearer {self.api_key}", "content-type": "application/json"}
        last = "unknown error"
        for attempt in range(self.max_retries + 1):
            try:
                req = urllib.request.Request(self.url, data=body, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                text = (data.get("choices") or [{}])[0].get("message", {}).get("content") or ""
                if not text:
                    raise LLMError("empty completion")
                return text
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code not in self.RETRY_STATUS:
                    raise LLMError(f"{last}: non-retryable (check --model matches the served model name)") from None
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last = f"network: {type(e).__name__}"
            if attempt < self.max_retries:
                self._sleep(min(30.0, 2.0 ** attempt) + random.random())
        raise LLMError(f"gave up after {self.max_retries + 1} attempts ({last})")
