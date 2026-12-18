"""Optional external paid providers (local operator keys only).

Never called by the hosted Worker. Missing keys are not errors; they return
labeled unavailability so local J.E.E.V.E.S. stays honest and runnable.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any, Callable

from azai.config import (
    GPT_MODEL,
    GPT_URL,
    GROK_MODEL,
    GROK_URL,
    PROVIDER_TIMEOUT,
    VENICE_MODEL,
    VENICE_URL,
    VENICE_URL_ALT,
)
from azai.debug import dlog

# Test hooks: provider name -> fn(name, messages, model) -> str
TEST_HOOKS: dict[str, Callable[[str, list[dict[str, str]], str], str]] = {}


def _env_first(*names: str) -> str:
    for name in names:
        val = (os.environ.get(name) or "").strip()
        if val:
            return val
    return ""


def provider_status() -> dict[str, dict[str, Any]]:
    """Report which optional paid-provider keys exist (never the key values)."""
    return {
        "local": {
            "present": True,
            "env": None,
            "model": "local",
        },
        "mesh": {
            "present": True,
            "env": "AZAI_RUNTIME_URL",
            "model": "mesh",
        },
        "gpt": {
            "present": bool(_env_first("OPENAI_API_KEY")),
            "env": "OPENAI_API_KEY",
            "model": os.environ.get("AZAI_GPT_MODEL") or GPT_MODEL,
        },
        "grok": {
            "present": bool(_env_first("XAI_API_KEY", "GROK_API_KEY")),
            "env": "XAI_API_KEY / GROK_API_KEY",
            "model": os.environ.get("AZAI_GROK_MODEL") or GROK_MODEL,
        },
        "venice": {
            "present": bool(_env_first("VENICE_API_KEY")),
            "env": "VENICE_API_KEY",
            "model": os.environ.get("AZAI_VENICE_MODEL") or VENICE_MODEL,
        },
    }


def call_openai_compat(
    name: str,
    url: str,
    api_key: str,
    model: str,
    messages: list[dict[str, str]],
    timeout: float = PROVIDER_TIMEOUT,
) -> str:
    body = json.dumps({"model": model, "messages": messages}).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "AZAI/0.4.0",
        },
        method="POST",
    )
    dlog("provider_call", name=name, model=model)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"{name} HTTP {exc.code}") from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise RuntimeError(f"{name} unreachable: {exc}") from None
    try:
        data = json.loads(raw)
        return str(data["choices"][0]["message"]["content"]).strip()
    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"{name} unexpected response: {exc}") from None


def call_named(name: str, messages: list[dict[str, str]]) -> str:
    name = (name or "").lower().strip()
    hook = TEST_HOOKS.get(name)
    if hook is not None:
        model = {
            "gpt": os.environ.get("AZAI_GPT_MODEL") or GPT_MODEL,
            "grok": os.environ.get("AZAI_GROK_MODEL") or GROK_MODEL,
            "venice": os.environ.get("AZAI_VENICE_MODEL") or VENICE_MODEL,
        }.get(name, name)
        return hook(name, messages, model)
    if name == "gpt":
        key = _env_first("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("unavailable — OPENAI_API_KEY not set")
        model = os.environ.get("AZAI_GPT_MODEL") or GPT_MODEL
        return call_openai_compat("gpt", GPT_URL, key, model, messages)
    if name == "grok":
        key = _env_first("XAI_API_KEY", "GROK_API_KEY")
        if not key:
            raise RuntimeError("unavailable — XAI_API_KEY / GROK_API_KEY not set")
        model = os.environ.get("AZAI_GROK_MODEL") or GROK_MODEL
        return call_openai_compat("grok", GROK_URL, key, model, messages)
    if name == "venice":
        key = _env_first("VENICE_API_KEY")
        if not key:
            raise RuntimeError("unavailable — VENICE_API_KEY not set")
        model = os.environ.get("AZAI_VENICE_MODEL") or VENICE_MODEL
        url = os.environ.get("AZAI_VENICE_URL") or VENICE_URL
        try:
            return call_openai_compat("venice", url, key, model, messages)
        except RuntimeError:
            if url == VENICE_URL:
                return call_openai_compat("venice", VENICE_URL_ALT, key, model, messages)
            raise
    raise RuntimeError(f"unknown provider {name}")


def try_named(name: str, messages: list[dict[str, str]]) -> tuple[str, bool]:
    """Return (text, ok). Never raises. Missing keys become labeled unavailability."""
    try:
        return call_named(name, messages), True
    except RuntimeError as exc:
        return f"({exc})", False


def clear_test_hooks() -> None:
    TEST_HOOKS.clear()
