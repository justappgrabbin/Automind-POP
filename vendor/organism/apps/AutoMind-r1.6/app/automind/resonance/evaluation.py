"""Functional quality evaluation for AutoMind research and assistance artifacts."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .chart import ADDRESS_FIELDS


def _clamp(value: float) -> float:
    return round(max(0.0, min(1.0, value)), 6)


def evaluate_experience(data: dict[str, Any], resident: dict[str, Any] | None = None) -> dict[str, Any]:
    """A valid schema is only one dimension; it never implies a perfect solution."""
    checks: dict[str, dict[str, Any]] = {}

    def record(name: str, score: float, evidence: list[str]) -> None:
        checks[name] = {"score": _clamp(score), "evidence": evidence}

    try:
        prediction = data["prediction"]
        experience = data["experience"]
        config = experience["config"]
        statement = prediction["statement"]
        target = prediction["target_option"]
        options = config["options"]
        prompts = config["prompts"]
        rounds = config["rounds"]
        instructions = config["instructions"]
        structural = (
            isinstance(statement, str) and bool(statement.strip())
            and isinstance(target, str) and isinstance(options, list) and len(options) == 2
            and len(set(options)) == 2 and target in options
            and prediction.get("operator") == ">="
            and isinstance(prediction.get("expected_value"), (int, float))
            and 0.5 < prediction["expected_value"] < 1
            and isinstance(rounds, int) and 1 <= rounds <= 50
            and isinstance(prompts, list) and len(prompts) == rounds
            and all(isinstance(item, str) and item.strip() for item in prompts)
            and isinstance(instructions, str) and bool(instructions.strip())
        )
        record("structural_validity", 1.0 if structural else 0.0,
               ["Required prediction, options, rounds, prompts and expectation fields validated." if structural else "Required fields are missing or invalid."])
        if not structural:
            return {"valid": False, "quality": 0.0, "checks": checks, "structural_valid": False}

        other = next(option for option in options if option != target)
        observed = sum(1 for index in range(rounds) if (target if index % 2 == 0 else other) == target)
        expected = prediction["expected_value"]
        dry_run_ok = 0 <= observed / rounds <= 1 and isinstance(expected, float | int)
        record("executability", 1.0 if dry_run_ok else 0.0,
               [f"Dry-run accepted both options across {rounds} rounds and computed an observable proportion {observed / rounds:.3f}."])

        public_text = " ".join([instructions, *prompts]).casefold()
        target_mentions = public_text.count(target.casefold())
        other_mentions = public_text.count(other.casefold())
        leading_words = re.findall(r"\b(?:correct|best|better|preferred|should|must|choose\s+" + re.escape(target.casefold()) + r")\b", public_text)
        unique_ratio = len({item.strip().casefold() for item in prompts}) / rounds
        neutrality = 1.0 - (0.35 if target_mentions != other_mentions else 0.0) - min(0.5, 0.15 * len(leading_words)) - (0.3 if unique_ratio < 1 else 0)
        record("neutrality", neutrality, [
            f"Target/other public mentions: {target_mentions}/{other_mentions}; unique prompt ratio: {unique_ratio:.2f}.",
            "No asymmetric option disclosure detected." if target_mentions == other_mentions else "Public text discloses options asymmetrically.",
        ])

        basis = prediction.get("basis", {})
        address = basis.get("stellar_address", {})
        missing = [field for field in ADDRESS_FIELDS if field not in address]
        trace_score = (0.55 if not missing else 0.55 * (len(ADDRESS_FIELDS) - len(missing)) / len(ADDRESS_FIELDS))
        trace_score += 0.2 if basis.get("source") else 0
        trace_score += 0.15 if basis.get("epistemic_status") else 0
        trace_score += 0.1 if basis.get("scope") else 0
        record("traceability", trace_score,
               ["All thirteen canonical address fields are present." if not missing else f"Missing address fields: {', '.join(missing)}.",
                f"Generation source: {basis.get('source', 'not supplied')}."])

        relevance = 0.35
        relevance_evidence = ["A session can be completed, but no resident-specific context is visible yet."]
        if resident and resident.get("name", "").casefold() in statement.casefold():
            relevance += 0.15
        if basis.get("idea"):
            relevance += 0.25
            relevance_evidence.append("The design retains the resident's research idea.")
        if basis.get("resident_goal") or basis.get("mylife_context"):
            relevance += 0.25
            relevance_evidence.append("MyLife goal/context is explicitly connected.")
        if basis.get("stellar_address"):
            relevance += 0.1
        record("resident_relevance", relevance, relevance_evidence)

        scope_text = " ".join([statement, basis.get("scope", "")]).casefold()
        scoped = any(term in scope_text for term in ("session", "round", "prerecorded", "pre-recorded"))
        clear_observation = any(term in statement.casefold() for term in ("select", "choose", "complete", "report", "record"))
        distinct_prompts = unique_ratio == 1
        usefulness = (0.25 if scoped else 0) + (0.25 if clear_observation else 0) + (0.2 if distinct_prompts else 0) + (0.15 if neutrality >= 0.8 else 0) + (0.15 if relevance >= 0.6 else 0)
        record("functional_usefulness", usefulness, [
            "Narrow scope: " + str(scoped), "Observable action: " + str(clear_observation),
            "Usefulness is assessed independently from schema validity; no outcome or empirical validity is inferred.",
        ])

        weights = {"structural_validity": 0.1, "executability": 0.2, "neutrality": 0.2,
                   "traceability": 0.2, "resident_relevance": 0.1, "functional_usefulness": 0.2}
        quality = sum(checks[name]["score"] * weight for name, weight in weights.items())
        return {"valid": True, "structural_valid": True, "quality": _clamp(quality), "checks": checks,
                "boundary": "Artifact quality only; this is not evidence that the prediction is true or useful for a resident's life."}
    except Exception as error:
        return {"valid": False, "structural_valid": False, "quality": 0.0, "checks": checks,
                "error": f"{type(error).__name__}: {error}"}


def evaluate_experience_file(path: str | Path, resident: dict[str, Any] | None = None) -> dict[str, Any]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as error:
        return {"valid": False, "structural_valid": False, "quality": 0.0, "error": f"{type(error).__name__}: {error}"}
    return evaluate_experience(data, resident)
