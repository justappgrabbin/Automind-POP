"""Deterministic, consent-enabled self-cultivation driven by observed outcomes.

The policy may propose the next practice, never its observation. Predictions remain
immutable and external source access remains governed by SourceAccess separately.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import threading
import time

from .integrations import cabinet_context, retrieve_verified_evidence, sage_context
from .source_access import COMMITS

ROOT = Path(__file__).resolve().parents[2]
SOURCE_ROOT = ROOT / "sources" / "mylife-vault"
SOURCE = "mylife-autonomous-cultivation"

PROTOCOLS = {
    1: {
        "name": "Body OS", "anchor": "Layer 1. 신체 OS", "title": "Baseline before demand",
        "target": "take a brief walk", "alternative": "take a water pause",
        "prompts": [
            "Before focused work, choose a brief walk or a water pause.",
            "When energy dips, choose a brief walk or a water pause.",
            "At the next transition, choose a brief walk or a water pause.",
        ],
    },
    2: {
        "name": "Crisis OS", "anchor": "Layer 2. 위기 OS", "title": "Space before impulse",
        "target": "write a note before responding", "alternative": "take three breaths before responding",
        "prompts": [
            "Before answering a message, choose writing a note or taking three breaths.",
            "Before a small commitment, choose writing a note or taking three breaths.",
            "Before your next response, choose writing a note or taking three breaths.",
        ],
    },
    3: {
        "name": "Time OS", "anchor": "Layer 3. 시간 OS", "title": "One protected block",
        "target": "work in one morning block", "alternative": "work in one afternoon block",
        "prompts": [
            "For one quarter-goal task, choose a morning block or an afternoon block.",
            "For your next focus session, choose a morning block or an afternoon block.",
            "For tomorrow's planning, choose a morning block or an afternoon block.",
        ],
    },
    4: {
        "name": "Relationship OS", "anchor": "Layer 4. 관계 OS", "title": "Signal before pressure",
        "target": "discuss the concern in writing", "alternative": "discuss the concern in conversation",
        "prompts": [
            "A commitment is becoming uncertain. Choose writing or conversation to discuss it.",
            "A small concern appears in a relationship. Choose writing or conversation to discuss it.",
            "Before promising something, choose writing or conversation to clarify capacity.",
        ],
    },
    5: {
        "name": "Decision OS", "anchor": "Layer 5. 결정 OS", "title": "Decisions with a holding period",
        "target": "list reversible options first", "alternative": "list decision constraints first",
        "prompts": [
            "For a reversible choice, list its options first or its constraints first.",
            "For a quarter-goal choice, list its options first or its constraints first.",
            "For a choice you may discuss, list its options first or its constraints first.",
        ],
    },
    6: {
        "name": "Identity OS", "anchor": "Layer 6. 정체성 OS", "title": "Self-defined direction",
        "target": "describe the next step privately", "alternative": "describe the next step with a trusted person",
        "prompts": [
            "Choose whether to write your next step privately or discuss it with someone you trust.",
            "Choose whether to review your direction alone or with a trusted sounding board.",
            "Choose whether to record your own reason privately or exchange reasons with a peer.",
        ],
    },
}


class CultivationService:
    def __init__(self, store):
        self.store = store
        self.interval = float(os.environ.get("RESONANCE_CULTIVATION_INTERVAL", "60"))
        self.lock = threading.RLock()
        self.stop_event = threading.Event()
        self.thread: threading.Thread | None = None
        self.last_tick: float | None = None
        self.last_errors: dict[str, str] = {}

    def start(self) -> None:
        if self.thread and self.thread.is_alive():
            return
        self.stop_event.clear()
        self.thread = threading.Thread(target=self._loop, name="resonance-cultivation", daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()
        if self.thread:
            self.thread.join(timeout=3)

    def _loop(self) -> None:
        while not self.stop_event.is_set():
            self.run_due()
            self.stop_event.wait(max(0.2, self.interval))

    def run_due(self) -> None:
        self.last_tick = time.time()
        for resident in self.store.list_residents():
            profile = self.store.cultivation_profile(resident["id"])
            if profile and profile["enabled"]:
                try:
                    self.run_cycle(resident["id"], "background-review")
                except Exception as error:  # keep other residents running; expose the failure
                    self.last_errors[resident["id"]] = f"{type(error).__name__}: {error}"

    def runtime(self) -> dict:
        return {
            "running": bool(self.thread and self.thread.is_alive()),
            "interval_seconds": self.interval,
            "last_tick": self.last_tick,
            "policy": "deterministic outcome-driven; no model call claimed",
            "errors": dict(self.last_errors),
        }

    @staticmethod
    def _default_profile(resident_id: str) -> dict:
        return {
            "resident_id": resident_id, "enabled": False, "initial_layer": 2,
            "north_star": "", "quarter_goal": "", "current_pattern": "",
            "risk_signal": "", "sounding_board": "", "updated_at": None,
        }

    def state(self, resident_id: str) -> dict:
        self.store.get_resident(resident_id)
        profile = self.store.cultivation_profile(resident_id) or self._default_profile(resident_id)
        predictions = [p for p in self.store.list_predictions(resident_id) if p["basis"].get("source") == SOURCE]
        current = next((p for p in predictions if not p.get("outcome")), None)
        return {
            "profile": profile, "current_prediction": current,
            "cycles": self.store.list_cultivation_cycles(resident_id),
            "layers": [{"layer": layer, "name": value["name"], "title": value["title"]} for layer, value in PROTOCOLS.items()],
            "runtime": self.runtime(),
        }

    def save_profile(self, resident_id: str, value: dict) -> dict:
        previous = self.store.cultivation_profile(resident_id)
        profile = self.store.save_cultivation_profile(resident_id, value)
        if profile["enabled"]:
            trigger = "cultivation-enabled" if not previous or not previous["enabled"] else "profile-updated"
            self.run_cycle(resident_id, trigger)
        return self.state(resident_id)

    def review_outcome(self, resident_id: str) -> dict | None:
        profile = self.store.cultivation_profile(resident_id)
        if profile and profile["enabled"]:
            return self.run_cycle(resident_id, "observed-outcome")
        return None

    def _source_context(self, resident: dict, profile: dict, protocol: dict) -> dict:
        life_os = (SOURCE_ROOT / "templates" / "life_os.md").read_text(encoding="utf-8")
        roadmap = (SOURCE_ROOT / "templates" / "roadmap.md").read_text(encoding="utf-8")
        marker = f"## {protocol['anchor']}"
        section = life_os.split(marker, 1)[1].split("\n## Layer", 1)[0] if marker in life_os else ""
        ideas = self.store.list_ideas(resident["id"])
        for log in self.store.list_daily_logs(resident["id"]):
            if log.get("note"):
                ideas.append({
                    "id": f"daily-log-{log['id']}", "raw_text": log["note"],
                    "created_at": log["updated_at"],
                })
        for key in ("north_star", "quarter_goal", "current_pattern", "risk_signal"):
            if profile.get(key):
                ideas.append({"id": f"profile-{key}", "raw_text": profile[key], "created_at": profile["updated_at"]})
        query = profile.get("current_pattern") or profile.get("quarter_goal") or protocol["title"]
        evidence = retrieve_verified_evidence(ideas, resident["id"], query)
        return {
            "mylife": {
                "commit": COMMITS["mylife-vault"], "anchor": protocol["anchor"],
                "life_os_sha256": hashlib.sha256(life_os.encode()).hexdigest(),
                "roadmap_sha256": hashlib.sha256(roadmap.encode()).hexdigest(),
                "section_bytes": len(section.encode("utf-8")),
            },
            "evidence": evidence,
            "cabinet": cabinet_context(query),
            "sage": sage_context(query),
        }

    def _development_plan(self, resident_id: str, profile: dict) -> dict:
        personal = self.store.personal_profile(resident_id)
        endeavor = next((item for item in self.store.list_endeavors(resident_id)
                         if item.get("status") in {"active", "exploring"}), None)
        return {
            "objective": (endeavor or {}).get("purpose") or profile.get("quarter_goal") or profile.get("north_star"),
            "next_action": (endeavor or {}).get("next_action") or "Choose one observable action toward the resident-defined objective",
            "focus_block": personal.get("availability") or "Resident-chosen realistic focus block",
            "skills_to_contribute": personal.get("skills", ""),
            "support": profile.get("sounding_board") or "Resident-chosen reviewer or collaborator",
            "observation": "The resident records the actual attempt and result; the service never marks it complete.",
            "boundary": "Practical planning aid, separate from the sealed research expectation; not a compulsory instruction.",
        }

    def run_cycle(self, resident_id: str, trigger: str) -> dict:
        with self.lock:
            resident = self.store.get_resident(resident_id)
            profile = self.store.cultivation_profile(resident_id)
            if not profile or not profile["enabled"]:
                return self.state(resident_id)
            development_plan = self._development_plan(resident_id, profile)
            predictions = [p for p in self.store.list_predictions(resident_id) if p["basis"].get("source") == SOURCE]
            open_prediction = next((p for p in predictions if not p.get("outcome")), None)
            if open_prediction:
                decision = {
                    "reason": "A cultivation prediction is still awaiting human observation; no duplicate or self-observation created.",
                    "layer": open_prediction["basis"]["layer"], "dose": open_prediction["basis"]["dose"],
                    "policy": SOURCE,
                    "development_plan": development_plan,
                }
                previous = self.store.list_cultivation_cycles(resident_id, limit=1)
                if previous and previous[0]["prediction_id"] == open_prediction["id"] and previous[0]["status"] == "waiting_for_observation":
                    return previous[0]
                self.store.create_cultivation_cycle(resident_id, trigger, "waiting_for_observation", decision, open_prediction["id"])
                self.last_errors.pop(resident_id, None)
                return self.state(resident_id)

            latest = predictions[0] if predictions else None
            if not latest:
                layer, dose = profile["initial_layer"], 2
                reason = "Initial opt-in cycle uses the selected MyLife layer."
            else:
                previous_basis = latest["basis"]
                layer, dose = previous_basis["layer"], previous_basis["dose"]
                outcome = latest["outcome"]["status"]
                if outcome == "supported":
                    reason = "The narrow session expectation was supported; no developmental advancement or general behavioral relationship is inferred."
                elif outcome == "contradicted":
                    reason = "The observation contradicts the system's expectation. The next expectation is revised; the resident's layer and development are not reduced."
                else:
                    reason = "The session is inconclusive. No developmental, personality, or general behavioral inference is made."

            protocol = PROTOCOLS[layer]
            sources = self._source_context(resident, profile, protocol)
            basis = {
                "source": SOURCE, "policy": "deterministic outcome-driven; no model call claimed",
                "layer": layer, "layer_name": protocol["name"], "dose": dose,
                "idea": profile.get("quarter_goal") or profile.get("current_pattern") or protocol["title"],
                "resident_id": resident_id, "mylife_vault": sources["mylife"],
                "evidence_verified": sources["evidence"]["verified"],
                "evidence_source_ids": [item["sourceId"] for item in sources["evidence"]["evidence"]],
                "decision_cabinet_knowledge_ids": sources["cabinet"]["knowledge_ids"],
                "sage_coach_skill": (sources["sage"] or {}).get("skill"),
                "bazi_coordinate_present": "bazi" in resident["chart"],
            }
            target = protocol["target"]
            if latest and latest["outcome"]["status"] == "contradicted":
                target = latest["experience"]["config"]["options"][1] if latest["target_option"] == latest["experience"]["config"]["options"][0] else latest["experience"]["config"]["options"][0]
            statement = f"In this three-response session only, {resident['name']} will select '{target}' at least twice."
            design = {
                "prediction": {
                    "statement": statement, "target_option": target,
                    "operator": ">=", "expected_value": 2 / 3, "basis": {**basis, "scope": "one three-response session; no developmental or general behavior claim"},
                },
                "experience": {
                    "title": f"MyLife L{layer} · {protocol['title']}", "kind": "cultivation-practice",
                    "config": {
                        "rounds": 3,
                        "instructions": "Respond with what you actually did or would do. There is no preferred answer; the system cannot observe your life outside this record.",
                        "options": [protocol["target"], protocol["alternative"]],
                        "prompts": protocol["prompts"],
                    },
                },
            }
            saved = self.store.add_design(resident_id, None, design)
            decision = {
                "reason": reason, "layer": layer, "dose": dose, "policy": SOURCE,
                "development_plan": development_plan,
                "source_provenance": {key: basis[key] for key in (
                    "mylife_vault", "evidence_verified", "evidence_source_ids",
                    "decision_cabinet_knowledge_ids", "sage_coach_skill", "bazi_coordinate_present")},
            }
            self.store.create_cultivation_cycle(resident_id, trigger, "experience_prerecorded", decision, saved["prediction"]["id"])
            self.last_errors.pop(resident_id, None)
            return self.state(resident_id)
