"""Runtime adapter to the preserved Synthia Computer Stellar Lab source.

The original modules remain unchanged. Only their runtime database destination is
redirected so native experiments/observations/findings never mutate the source
snapshot or import its bundled database as resident evidence.
"""
from __future__ import annotations

import os
from pathlib import Path
import sys
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "sources" / "Synthia-Computer-Stellar-Lab"
ARCHIVE_SHA256 = "c183f4a50b1088470876eb50b0e574142ee8e2c4715398fbafa8944512d48f0f"
EVIDENCE_STATES = ["Predicted", "Observed", "Replicated", "Generalized", "Established"]


class StellarLabService:
    def __init__(self) -> None:
        if not (SOURCE / "stellar_lab" / "storage.py").is_file():
            raise RuntimeError("The preserved Stellar Lab source snapshot is missing")
        if str(SOURCE) not in sys.path:
            sys.path.insert(0, str(SOURCE))
        from stellar_lab import registry, storage
        self.registry = registry
        self.storage = storage
        runtime = Path(os.environ.get("RESONANCE_STELLAR_ROOT", "/tmp/automind-stellar-lab"))
        runtime.mkdir(parents=True, exist_ok=True)
        self.storage.DATA_DIR = runtime
        self.storage.DB_PATH = runtime / "stellar_lab.db"

    def status(self) -> dict[str, Any]:
        return {
            "experiments": self.storage.list_experiments(),
            "findings": self.storage.list_findings(),
            "observations": self.storage.list_observations(),
            "systems": self.registry.load_registry(),
            "evidence_states": EVIDENCE_STATES,
            "source": {
                "name": "Synthia Computer — Stellar Proximology Laboratory",
                "archive_sha256": ARCHIVE_SHA256,
                "presence": "71 archive entries preserved",
                "integration": "Native registry and storage functions execute through a runtime-path adapter",
                "execution_boundary": "The original Streamlit application, Docker configuration, and public-site builder were not executed in this integration.",
            },
            "research_boundary": "Evidence states are resident-managed provenance labels, not automatic scientific validation. No bundled historical database is imported as a new observation.",
        }

    def create_experiment(self, value: dict) -> dict:
        experiment_id = self.storage.create_experiment(
            value["title"].strip(), value.get("question", "").strip(),
            value.get("hypothesis", "").strip(), value.get("program", "Stellar Proximology").strip() or "Stellar Proximology",
        )
        return next(item for item in self.storage.list_experiments() if item["id"] == experiment_id)

    def add_observation(self, experiment_id: int, text: str, source: str) -> dict:
        if not any(item["id"] == experiment_id for item in self.storage.list_experiments()):
            raise KeyError("Stellar experiment not found")
        before = {item["id"] for item in self.storage.list_observations(experiment_id)}
        self.storage.add_observation(experiment_id, text.strip(), source)
        return next(item for item in self.storage.list_observations(experiment_id) if item["id"] not in before)

    def add_finding(self, value: dict) -> dict:
        state = value["evidence_state"]
        if state not in EVIDENCE_STATES:
            raise ValueError("Unknown evidence state")
        experiment_id = value.get("experiment_id")
        if experiment_id is not None and not any(item["id"] == experiment_id for item in self.storage.list_experiments()):
            raise KeyError("Stellar experiment not found")
        finding_id = self.storage.add_finding(
            value["title"].strip(), value["summary"].strip(), state,
            experiment_id, bool(value.get("reviewed_public", False)),
        )
        return next(item for item in self.storage.list_findings() if item["id"] == finding_id)
