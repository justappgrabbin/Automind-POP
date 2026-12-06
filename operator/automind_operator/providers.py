from __future__ import annotations

import os
from typing import Any

import httpx

from .config import PROVIDER_DEFAULTS


class ProviderError(RuntimeError):
    pass


class ProviderRouter:
    def list(self) -> list[dict[str, Any]]:
        result = []
        for name, config in PROVIDER_DEFAULTS.items():
            configured = name == "local" or bool(os.getenv(config["key_env"]))
            result.append({
                "name": name,
                "label": config["label"],
                "model": os.getenv(f"{name.upper()}_MODEL", config["model"]),
                "configured": configured,
                "credential": "environment" if configured else "missing",
                "strengths": config["strengths"],
            })
        return result

    def choose(self, requested: str, capability: str) -> str:
        available = self.list()
        if requested != "auto":
            provider = next((item for item in available if item["name"] == requested), None)
            if not provider:
                raise ProviderError(f"Unknown provider: {requested}")
            if not provider["configured"]:
                raise ProviderError(f"{provider['label']} is not configured")
            return requested
        capability_map = {
            "code": ["kimi", "openai", "anthropic", "local", "xai"],
            "review": ["anthropic", "openai", "kimi", "xai", "local"],
            "research": ["xai", "kimi", "openai", "anthropic", "local"],
            "vision": ["kimi", "openai", "local"],
            "plan": ["kimi", "anthropic", "openai", "xai", "local"],
        }
        for name in capability_map.get(capability, capability_map["code"]):
            provider = next(item for item in available if item["name"] == name)
            if provider["configured"]:
                return name
        raise ProviderError("No provider is configured; add a server-side API key or a local provider")

    def delegate(self, requested: str, capability: str, task: str, timeout: int = 600) -> dict[str, Any]:
        name = self.choose(requested, capability)
        config = PROVIDER_DEFAULTS[name]
        model = os.getenv(f"{name.upper()}_MODEL", config["model"])
        api_key = os.getenv(config["key_env"], "")
        system = (
            "You are a delegated specialist inside AutoMind. Complete the assigned technical task. "
            "Return concrete implementation content or findings. Do not claim commands, files, or tests "
            "that you did not actually perform."
        )
        try:
            with httpx.Client(timeout=min(timeout, 300)) as client:
                if config["kind"] == "anthropic":
                    response = client.post(
                        f"{config['base_url']}/messages",
                        headers={"x-api-key": api_key, "anthropic-version": "2023-06-01"},
                        json={
                            "model": model,
                            "max_tokens": 4096,
                            "system": system,
                            "messages": [{"role": "user", "content": task}],
                        },
                    )
                else:
                    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
                    response = client.post(
                        f"{config['base_url']}/chat/completions",
                        headers=headers,
                        json={
                            "model": model,
                            "messages": [
                                {"role": "system", "content": system},
                                {"role": "user", "content": task},
                            ],
                            "temperature": 0.2,
                        },
                    )
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPStatusError as error:
            raise ProviderError(f"Provider returned HTTP {error.response.status_code}") from error
        except (httpx.HTTPError, ValueError) as error:
            raise ProviderError(f"Provider request failed: {type(error).__name__}") from error

        if config["kind"] == "anthropic":
            text = "".join(block.get("text", "") for block in payload.get("content", []))
        else:
            choices = payload.get("choices") or []
            text = choices[0].get("message", {}).get("content", "") if choices else ""
        if not text.strip():
            raise ProviderError("Provider returned no text")
        return {"provider": name, "model": model, "text": text, "usage": payload.get("usage", {})}

    def test(self, name: str) -> dict[str, Any]:
        result = self.delegate(name, "plan", "Reply with exactly: AUTOMIND_PROVIDER_OK", timeout=45)
        return {**result, "ok": "AUTOMIND_PROVIDER_OK" in result["text"]}


providers = ProviderRouter()
