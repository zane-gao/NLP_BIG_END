"""OpenAI-compatible model client used by the benchmark runner."""

from __future__ import annotations

import json
import os
import http.client
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any
import time


@dataclass(frozen=True)
class ModelConfig:
    provider: str
    base_url: str
    api_key_env: str
    model: str
    temperature: float = 0.2
    max_tokens: int = 4096
    timeout_sec: int = 120
    extra_body: dict[str, Any] | None = None

    @classmethod
    def from_env(cls) -> "ModelConfig":
        provider = os.environ.get("BIG_END_PROVIDER", "deepseek")
        base_url = os.environ.get("BIG_END_BASE_URL", "https://api.deepseek.com").rstrip("/")
        api_key_env = os.environ.get("BIG_END_API_KEY_ENV", "DEEPSEEK_API_KEY")
        model = os.environ.get("BIG_END_MODEL", "deepseek-v4-flash")
        temperature = float(os.environ.get("BIG_END_TEMPERATURE", "0.2"))
        max_tokens = int(os.environ.get("BIG_END_MAX_TOKENS", "4096"))
        timeout_sec = int(os.environ.get("BIG_END_API_TIMEOUT_SEC", "120"))
        extra_body_raw = os.environ.get("BIG_END_EXTRA_BODY_JSON", "").strip()
        extra_body = json.loads(extra_body_raw) if extra_body_raw else None
        return cls(
            provider=provider,
            base_url=base_url,
            api_key_env=api_key_env,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout_sec=timeout_sec,
            extra_body=extra_body,
        )

    @property
    def chat_completions_url(self) -> str:
        api_path = os.environ.get("BIG_END_API_PATH")
        if api_path:
            return f"{self.base_url}/{api_path.lstrip('/')}"
        if self.base_url.endswith("/v1"):
            return f"{self.base_url}/chat/completions"
        if self.base_url.endswith("/chat/completions"):
            return self.base_url
        if self.provider == "deepseek":
            return f"{self.base_url}/chat/completions"
        return f"{self.base_url}/v1/chat/completions"


def chat_completion(config: ModelConfig, messages: list[dict[str, Any]]) -> dict[str, Any]:
    """Call an OpenAI-compatible chat-completions endpoint with env-held secrets."""

    api_key = os.environ.get(config.api_key_env)
    if not api_key:
        raise RuntimeError(f"missing API key env: {config.api_key_env}")
    payload = {
        "model": config.model,
        "messages": messages,
        "temperature": config.temperature,
        "max_tokens": config.max_tokens,
    }
    if config.extra_body:
        # 某些中转站/旗舰模型需要额外请求体参数；只允许运行时 env 注入，避免写死到实验代码。
        payload.update(config.extra_body)
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    url = config.chat_completions_url
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    max_attempts = int(os.environ.get("BIG_END_API_MAX_RETRIES", "3"))
    retry_statuses = {429, 500, 502, 503, 504}
    last_error: Exception | None = None
    for attempt in range(max_attempts):
        request = urllib.request.Request(url, data=body, headers=headers, method="POST")
        try:
            started = time.monotonic()
            with urllib.request.urlopen(request, timeout=config.timeout_sec) as response:
                data = json.loads(response.read().decode("utf-8"))
            data["_big_end_latency_sec"] = round(time.monotonic() - started, 3)
            return data
        except urllib.error.HTTPError as exc:
            error_body = exc.read().decode("utf-8", errors="replace")
            last_error = RuntimeError(f"model API error {exc.code}: {error_body[:1000]}")
            # 中转站偶发 5xx/429 可重试；模型不存在这类配置错误不重试。
            if exc.code in retry_statuses and "model_not_found" not in error_body and attempt + 1 < max_attempts:
                time.sleep(2 ** attempt)
                continue
            raise last_error from exc
        except (urllib.error.URLError, TimeoutError, http.client.RemoteDisconnected) as exc:
            last_error = exc
            if attempt + 1 < max_attempts:
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"model API connection error after {max_attempts} attempts: {exc}") from exc
    raise RuntimeError(f"model API error after {max_attempts} attempts: {last_error}")
