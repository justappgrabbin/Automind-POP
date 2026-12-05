"""Local Qwen models for Resonance tasks; no API key or remote inference required.

One model is active per task. Downloading or switching a model never changes the
original AutoMind source or its optional OpenAI-compatible backend.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import threading
import time
from typing import Any

CATALOG = [
    {"id": "ideas-qwen-0.5b", "task": "ideas", "name": "Qwen2.5 0.5B Instruct", "repo": "Qwen/Qwen2.5-0.5B-Instruct", "size": "about 1 GB", "runtime": "text"},
    {"id": "coder-qwen-0.5b", "task": "coder", "name": "Qwen2.5 Coder 0.5B Instruct", "repo": "Qwen/Qwen2.5-Coder-0.5B-Instruct", "size": "about 1 GB", "runtime": "text"},
    {"id": "ideas-qwen-1.5b", "task": "ideas", "name": "Qwen2.5 1.5B Instruct", "repo": "Qwen/Qwen2.5-1.5B-Instruct", "size": "about 3.1 GB", "runtime": "text"},
    {"id": "coder-qwen-1.5b", "task": "coder", "name": "Qwen2.5 Coder 1.5B Instruct", "repo": "Qwen/Qwen2.5-Coder-1.5B-Instruct", "size": "about 3.1 GB", "runtime": "text"},
]
PATTERNS = ["*.json", "*.safetensors", "*.txt", "*.model", "merges.txt", "vocab.json"]


class LocalQwenModels:
    def __init__(self, root: str | Path | None = None, device: str | None = None):
        self.root = Path(root or os.environ.get("RESONANCE_MODEL_ROOT", "/tmp/automind-resonance-models"))
        self.root.mkdir(parents=True, exist_ok=True)
        self.device = device or os.environ.get("RESONANCE_QWEN_DEVICE", "cpu")
        self.catalog = {item["id"]: item for item in CATALOG}
        self.settings_path = self.root / "models_settings.json"
        saved = self._read_settings()
        self.active = {"ideas": "ideas-qwen-0.5b", "coder": "coder-qwen-0.5b"}
        if "active" in saved:
            # An explicitly saved empty mapping means every model is switched off.
            # Merging it into the defaults silently re-enabled downloads on restart.
            self.active = {}
        self.active.update({task: mid for task, mid in saved.get("active", {}).items() if mid in self.catalog})
        for task in list(self.active):
            if self.catalog[self.active[task]]["task"] != task:
                del self.active[task]
        self.jobs = {mid: {"state": "idle", "error": None} for mid in self.catalog}
        self.loaded: dict[str, tuple[Any, Any]] = {}
        self.lock = threading.RLock()

    def _read_settings(self) -> dict:
        try:
            return json.loads(self.settings_path.read_text(encoding="utf-8"))
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

    def save(self) -> None:
        self.settings_path.write_text(json.dumps({"active": self.active}, indent=2), encoding="utf-8")

    def _id(self, key: str) -> str:
        if key in self.catalog:
            return key
        if key in self.active:
            return self.active[key]
        matches = [mid for mid, item in self.catalog.items() if item["task"] == key]
        if matches:
            return matches[0]
        raise ValueError(f"Unknown model or task: {key}")

    def folder(self, mid: str) -> Path:
        return self.root / "models" / mid

    def installed(self, mid: str) -> bool:
        folder = self.folder(mid)
        weights = list(folder.glob("*.safetensors")) + list(folder.glob("pytorch_model*.bin"))
        return (folder / ".complete").exists() and (folder / "config.json").exists() and bool(weights)

    def wanted(self, task: str) -> bool:
        return task in self.active

    def ready(self, task: str) -> bool:
        mid = self.active.get(task)
        return bool(mid) and self.installed(mid)

    def active_model(self, task: str) -> dict | None:
        mid = self.active.get(task)
        return dict(self.catalog[mid]) if mid else None

    def job(self, task: str) -> dict:
        mid = self.active.get(task) or self._id(task)
        return dict(self.jobs[mid])

    def status(self) -> dict:
        return {
            mid: {
                **item,
                "weights_url": f"https://huggingface.co/{item['repo']}",
                "on": self.active.get(item["task"]) == mid,
                "installed": self.installed(mid),
                "runtime_ready": item["runtime"] == "text",
                "loaded": mid in self.loaded,
                "download": dict(self.jobs[mid]),
            }
            for mid, item in self.catalog.items()
        }

    def switch(self, key: str, on: bool) -> dict:
        mid = self._id(key)
        task = self.catalog[mid]["task"]
        if on:
            previous = self.active.get(task)
            if previous and previous != mid:
                with self.lock:
                    self.loaded.pop(previous, None)
            self.active[task] = mid
            self.save()
            self.ensure(mid)
        elif self.active.get(task) == mid:
            del self.active[task]
            with self.lock:
                self.loaded.pop(mid, None)
            self.save()
        return self.status()[mid]

    def download_active_on_startup(self) -> list[str]:
        """Start downloads for enabled, incomplete checkpoints without hiding errors."""
        if os.environ.get("RESONANCE_MODEL_AUTO_DOWNLOAD", "1") != "1":
            return []
        started = []
        for task in ("ideas", "coder"):
            mid = self.active.get(task)
            if mid and self.wanted(task) and not self.ready(task):
                self.ensure(mid)
                started.append(mid)
        return started

    def ensure(self, key: str, wait: bool = False) -> None:
        mid = self._id(key)
        if self.installed(mid):
            self.jobs[mid] = {"state": "done", "error": None}
            return
        if self.jobs[mid]["state"] == "downloading":
            if wait:
                while self.jobs[mid]["state"] == "downloading":
                    time.sleep(0.2)
            return
        self.jobs[mid] = {"state": "downloading", "error": None}
        if wait:
            self._download(mid)
        else:
            threading.Thread(target=self._download, args=(mid,), daemon=True).start()

    def _download(self, mid: str) -> None:
        from huggingface_hub import snapshot_download
        target = self.folder(mid)
        target.mkdir(parents=True, exist_ok=True)
        endpoints = [os.environ["HF_ENDPOINT"]] if os.environ.get("HF_ENDPOINT") else [None, "https://hf-mirror.com"]
        errors = []
        for endpoint in endpoints:
            try:
                options = {"endpoint": endpoint} if endpoint else {}
                snapshot_download(repo_id=self.catalog[mid]["repo"], local_dir=str(target), allow_patterns=PATTERNS, **options)
                if not list(target.glob("*.safetensors")) and not list(target.glob("pytorch_model*.bin")):
                    raise RuntimeError("The model download contained no weights")
                (target / ".complete").write_text(self.catalog[mid]["repo"], encoding="utf-8")
                self.jobs[mid] = {"state": "done", "error": None}
                return
            except Exception as error:
                errors.append(f"{endpoint or 'huggingface.co'}: {type(error).__name__}: {error}")
        self.jobs[mid] = {"state": "error", "error": " | ".join(errors)}

    def uninstall(self, key: str) -> dict:
        mid = self._id(key)
        if self.jobs[mid]["state"] == "downloading":
            raise ValueError("Wait for the download to finish before uninstalling")
        self.switch(mid, False)
        with self.lock:
            self.loaded.pop(mid, None)
            shutil.rmtree(self.folder(mid), ignore_errors=True)
        self.jobs[mid] = {"state": "idle", "error": None}
        return self.status()[mid]

    def _load_id(self, mid: str):
        if not self.installed(mid):
            raise RuntimeError(f"{self.catalog[mid]['name']} is not installed")
        if mid not in self.loaded:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer
            folder = str(self.folder(mid))
            tokenizer = AutoTokenizer.from_pretrained(folder, local_files_only=True)
            dtype = torch.float16 if self.device == "cpu" else torch.bfloat16
            model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True, dtype=dtype).to(self.device).eval()
            self.loaded[mid] = (tokenizer, model)
        return self.loaded[mid]

    def _load(self, task: str):
        return self._load_id(self.active[task])

    def exercise(self, key: str, prompt: str | None = None) -> dict:
        """Run the exact selected local checkpoint, whether or not it is active."""
        mid = self._id(key)
        task = self.catalog[mid]["task"]
        import torch
        with self.lock:
            tokenizer, model = self._load_id(mid)
            prompt = prompt or ("Return a JSON object with one key named status and the value ready." if task == "ideas"
                                else "Write a Python function add(a, b) that returns their sum, with a one-line docstring.")
            messages = [{"role": "user", "content": prompt}]
            rendered = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            inputs = tokenizer(rendered, return_tensors="pt").to(self.device)
            started = time.time()
            with torch.no_grad():
                output = model.generate(**inputs, max_new_tokens=100, do_sample=False,
                                        pad_token_id=tokenizer.eos_token_id)
            new_ids = output[0, inputs["input_ids"].shape[1]:]
            text = tokenizer.decode(new_ids, skip_special_tokens=True).strip()
            if not text:
                raise RuntimeError("The local model returned an empty response")
            return {"model_id": mid, "repo": self.catalog[mid]["repo"], "task": task,
                    "provider": "local-qwen", "device": self.device, "prompt": prompt,
                    "output": text, "elapsed_seconds": round(time.time() - started, 3),
                    "input_tokens": int(inputs["input_ids"].shape[1]), "output_tokens": int(new_ids.shape[0]),
                    "boundary": "Real local inference exercise only; generated code was not executed and no solution-quality claim is made."}

    @staticmethod
    def _text(message: Any) -> str:
        if message is None:
            return ""
        return message if isinstance(message, str) else json.dumps(message, ensure_ascii=False, default=str, indent=2)

    def query(self, task: str, system_message: Any, user_message: Any, temperature: float | None = 0.4,
              max_tokens: int | None = 1400, **_: Any) -> tuple[str, float, int, int, dict]:
        import torch
        with self.lock:
            tokenizer, model = self._load(task)
            messages = []
            if system_message:
                messages.append({"role": "system", "content": self._text(system_message)})
            messages.append({"role": "user", "content": self._text(user_message)})
            prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            inputs = tokenizer(prompt, return_tensors="pt").to(self.device)
            temperature = 0.4 if temperature is None else float(temperature)
            generation = {"do_sample": temperature > 0, "temperature": temperature, "top_p": 0.9} if temperature > 0 else {"do_sample": False}
            started = time.time()
            with torch.no_grad():
                output = model.generate(**inputs, max_new_tokens=max_tokens or 400,
                                        pad_token_id=tokenizer.eos_token_id, **generation)
            new_ids = output[0, inputs["input_ids"].shape[1]:]
            text = tokenizer.decode(new_ids, skip_special_tokens=True).strip()
            elapsed = time.time() - started
            mid = self.active[task]
            info = {"model": self.catalog[mid]["repo"], "provider": "local-qwen", "device": self.device}
            return text, elapsed, int(inputs["input_ids"].shape[1]), int(new_ids.shape[0]), info


models = LocalQwenModels()
