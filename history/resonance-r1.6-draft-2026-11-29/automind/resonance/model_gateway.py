"""Select local Qwen first, with AutoMind's original remote backend as an option."""
from __future__ import annotations

import os
from typing import Any

from .local_models import models


def openai_configured() -> bool:
    return bool(os.environ.get("OPENAI_API_KEY")) and os.environ.get("OPENAI_API_KEY") != "YOUR_APY_KEY"


def ready(task: str, allow_remote: bool = False) -> bool:
    """Remote inference is never selected implicitly."""
    return models.ready(task) or (allow_remote and openai_configured())


def provider(task: str, allow_remote: bool = False) -> str:
    if models.ready(task):
        item = models.active_model(task)
        return f"Local {item['name']}"
    if allow_remote and openai_configured():
        return f"AutoMind remote (explicit opt-in) · {os.environ.get('AUTOMIND_RESONANCE_MODEL', 'gpt-4.1-mini')}"
    return "not ready"


def query(*, task: str, system_message: Any, user_message: Any, model: str = "local-qwen",
          temperature: float | None = None, max_tokens: int | None = None,
          func_spec=None, max_iterations: int = 1, valid_check=None,
          allow_remote: bool = False, **model_kwargs):
    """Keep AutoMind's contract while requiring explicit remote opt-in."""
    if models.ready(task):
        if func_spec is not None:
            raise ValueError("Local Qwen function calling is not wired for this path")
        last_error = None
        for _ in range(max_iterations):
            output, _, _, _, _ = models.query(task, system_message, user_message,
                                              temperature=temperature, max_tokens=max_tokens, **model_kwargs)
            if valid_check is None or (valid_check(output) and valid_check(output) is not None):
                return output
            last_error = output
        raise RuntimeError(f"Local Qwen did not return a valid response after {max_iterations} attempts: {last_error}")
    if allow_remote and openai_configured():
        from ..backend import query as automind_query
        return automind_query(system_message=system_message, user_message=user_message, model=model,
                              temperature=temperature, max_tokens=max_tokens, func_spec=func_spec,
                              max_iterations=max_iterations, valid_check=valid_check, **model_kwargs)
    raise RuntimeError(f"No enabled local Qwen model is ready for {task}; no remote fallback was used.")
