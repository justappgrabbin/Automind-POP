"""Minimal OpenAI-compatible chat endpoint for a local GGUF (Qwen 2.5 family).

Why this exists: AutoMind's implementation loop (coder.py) speaks the OpenAI
tool-calling protocol. llama-cpp-python's generic "chatml-function-calling"
handler mis-parses Qwen 2.5 output (it returned "functions.x:" as plain text),
so no tool call ever reached AutoMind. Qwen 2.5 already defines its own tool
format inside the GGUF chat template (<tool_call>{json}</tool_call>). This
server renders that template as shipped and parses those blocks. No grammar,
no remote fallback.

Run:
  python -m computer.local_llm_server --model /path/qwen2.5-coder-*.gguf --port 8090
Then set MODEL_BASE_URL=http://127.0.0.1:8090/v1 for the bridge.
"""
from __future__ import annotations

import argparse
import json
import re
import threading
import time
import uuid

import jinja2
import uvicorn
from fastapi import FastAPI
from llama_cpp import Llama

TOOL_CALL = re.compile(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", re.S)


def build_app(model_path: str, alias: str, n_ctx: int, threads: int) -> FastAPI:
    llm = Llama(model_path=model_path, n_ctx=n_ctx, n_threads=threads, n_batch=256, verbose=False, seed=42)
    source = llm.metadata.get("tokenizer.chat_template")
    if not source:
        raise SystemExit("This GGUF has no embedded chat template; it cannot be used for tool calls here.")
    env = jinja2.Environment(loader=jinja2.BaseLoader(), trim_blocks=True, lstrip_blocks=True)
    env.globals["raise_exception"] = lambda message: (_ for _ in ()).throw(ValueError(message))
    template = env.from_string(source)
    lock = threading.Lock()
    app = FastAPI(title="AutoMind local GGUF endpoint")

    def normalise(messages: list[dict]) -> list[dict]:
        out = []
        for m in messages:
            m = dict(m)
            if m.get("tool_calls"):
                # Qwen's template expects arguments as objects, not JSON strings.
                calls = []
                for c in m["tool_calls"]:
                    fn = dict(c.get("function", {}))
                    if isinstance(fn.get("arguments"), str):
                        try:
                            fn["arguments"] = json.loads(fn["arguments"] or "{}")
                        except json.JSONDecodeError:
                            pass
                    calls.append({**c, "function": fn})
                m["tool_calls"] = calls
            if m.get("content") is None:
                m["content"] = ""
            out.append(m)
        return out

    @app.get("/v1/models")
    def models() -> dict:
        return {"object": "list", "data": [{"id": alias, "object": "model", "owned_by": "local"}]}

    @app.post("/v1/chat/completions")
    def chat(body: dict) -> dict:
        prompt = template.render(
            messages=normalise(body.get("messages", [])),
            tools=body.get("tools") or None,
            add_generation_prompt=True,
        )
        with lock:
            result = llm.create_completion(
                prompt=prompt,
                max_tokens=int(body.get("max_tokens") or 1024),
                temperature=float(body.get("temperature", 0.1)),
                stop=["<|im_end|>", "<|endoftext|>"],
            )
        text = result["choices"][0]["text"]
        calls = []
        for i, match in enumerate(TOOL_CALL.finditer(text)):
            try:
                data = json.loads(match.group(1))
            except json.JSONDecodeError:
                continue
            calls.append({
                "id": f"call_{uuid.uuid4().hex[:12]}",
                "type": "function",
                "function": {"name": data.get("name", ""), "arguments": json.dumps(data.get("arguments", {}))},
            })
        if not calls and body.get("tools"):
            # Small Qwen checkpoints sometimes emit the call as a bare or fenced
            # JSON object. Accept it only when it names a tool that was offered.
            offered = {t.get("function", {}).get("name") for t in body["tools"]}
            candidate = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
            try:
                data = json.loads(candidate)
            except json.JSONDecodeError:
                data = None
            if isinstance(data, dict) and data.get("name") in offered:
                calls.append({
                    "id": f"call_{uuid.uuid4().hex[:12]}",
                    "type": "function",
                    "function": {"name": data["name"], "arguments": json.dumps(data.get("arguments", {}))},
                })
                text = ""
        content = TOOL_CALL.sub("", text).strip() or None
        message = {"role": "assistant", "content": content}
        if calls:
            message["tool_calls"] = calls
        return {
            "id": f"chatcmpl-{uuid.uuid4().hex[:12]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": alias,
            "choices": [{"index": 0, "message": message, "finish_reason": "tool_calls" if calls else "stop"}],
            "usage": result.get("usage", {}),
        }

    return app


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--alias", default="qwen2.5-coder")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8090)
    parser.add_argument("--ctx", type=int, default=8192)
    parser.add_argument("--threads", type=int, default=2)
    args = parser.parse_args()
    uvicorn.run(build_app(args.model, args.alias, args.ctx, args.threads), host=args.host, port=args.port)


if __name__ == "__main__":
    main()
