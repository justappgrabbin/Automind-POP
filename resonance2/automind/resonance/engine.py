"""Traceable, model-assisted research designs with sealed observation.

Deterministic astronomy, gate mapping, persistence and outcome evaluation are
native. Qwen is used only for language/code generation. No hash/parity draft,
silent schema repair, or automatic remote inference is permitted here.
"""
from __future__ import annotations

import json
import re
from typing import Any

from .local_models import models

PREDICTION_RULES = """You are designing one narrow, neutral, testable research experience.
Return ONLY one JSON object with this exact shape:
{"prediction":{"statement":"...","target_option":"...","alternative_option":"...","operator":">=","expected_value":0.6},"experience":{"title":"...","kind":"choice-field","config":{"rounds":5,"instructions":"...","options":["...","..."],"prompts":["...","...","...","...","..."]}}}
Requirements:
- This is a computational hypothesis, never a fact, diagnosis, instruction, judgment, or general claim about a person.
- The prediction must concern only the supplied session and be capable of contradiction by observed choices.
- Exactly two neutral options; target_option must exactly equal one option and alternative_option the other.
- Five concise, distinct, non-leading prompts. Do not reveal which option is predicted in the participant instructions or prompts.
- expected_value must be greater than 0.5 and less than 1.
- Do not invent observations, supporting evidence, or empirical validation.
"""


def _json_object(text: str) -> dict[str, Any]:
    """Parse model JSON strictly; never synthesize missing fields or options."""
    candidate = text.strip()
    if candidate.startswith("```"):
        candidate = re.sub(r"^```(?:json)?\s*|\s*```$", "", candidate, flags=re.I | re.S).strip()
    value = json.loads(candidate)
    if not isinstance(value, dict):
        raise ValueError("Model output is not a JSON object")
    return value


def _basis(resident: dict[str, Any], layer: str, planet: str, source: str) -> dict[str, Any]:
    position = resident["chart"][layer][planet]
    return {
        "source": source,
        "dimension": position["stellar_address"]["dimension"],
        "layer": layer,
        "planet": planet,
        "stellar_address": position["stellar_address"],
        "scope": "one prerecorded session only; no general behavioral claim",
        "epistemic_status": "model-generated computational hypothesis; not an observation or empirical finding",
        "evidence": "No outcome exists at sealing time. Subsequent observations may support or contradict this expectation.",
    }


def _validate_design(design: dict[str, Any]) -> dict[str, Any]:
    if set(design) != {"prediction", "experience"}:
        raise ValueError("Model JSON must contain only prediction and experience")
    prediction, experience = design["prediction"], design["experience"]
    if not isinstance(prediction, dict) or not isinstance(experience, dict):
        raise ValueError("Prediction and experience must be objects")
    statement = prediction.get("statement")
    target, alternative = prediction.get("target_option"), prediction.get("alternative_option")
    expected = prediction.get("expected_value")
    config = experience.get("config")
    if not isinstance(statement, str) or not statement.strip():
        raise ValueError("Model returned no prediction statement")
    if not isinstance(target, str) or not isinstance(alternative, str) or not target.strip() or target == alternative:
        raise ValueError("Model returned invalid alternatives")
    if prediction.get("operator") != ">=" or not isinstance(expected, (int, float)) or isinstance(expected, bool) or not 0.5 < expected < 1:
        raise ValueError("Model returned an invalid expectation")
    if experience.get("kind") != "choice-field" or not isinstance(experience.get("title"), str) or not experience["title"].strip():
        raise ValueError("Model returned an invalid experience")
    if not isinstance(config, dict) or config.get("rounds") != 5:
        raise ValueError("Model must specify exactly five rounds")
    options, prompts = config.get("options"), config.get("prompts")
    if options != [target, alternative] and options != [alternative, target]:
        raise ValueError("Model options do not exactly match the prediction alternatives")
    if not isinstance(config.get("instructions"), str) or not config["instructions"].strip():
        raise ValueError("Model returned no participant instructions")
    if not isinstance(prompts, list) or len(prompts) != 5 or any(not isinstance(item, str) or not item.strip() for item in prompts):
        raise ValueError("Model must return five nonempty prompts")
    return design


def _design(statement: str, target: str, alternative: str, title: str, basis: dict[str, Any],
            config: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "prediction": {"statement": statement, "target_option": target, "operator": ">=", "expected_value": 0.6, "basis": basis},
        "experience": {"title": title, "kind": "choice-field", "config": config or {
            "rounds": 5,
            "instructions": "Respond freely to each situation. There is no preferred answer and no score for you.",
            "options": [target, alternative],
            "prompts": [f"Independent situation {index}" for index in range(1, 6)],
        }},
    }


def generate(resident: dict[str, Any], raw_idea: str, automatic: bool = False) -> tuple[list[dict[str, Any]], str]:
    task = "ideas"
    if not models.wanted(task):
        return [], "No research design generated: the local Qwen ideas model is switched off."
    if not models.ready(task):
        # Generation reports readiness; it never initiates network access. Downloads
        # belong to explicit model controls or the opt-in startup restoration pass.
        job = models.job(task)
        condition = "download in progress" if job["state"] == "downloading" else job.get("error") or "model weights are not installed"
        return [], f"No research design generated: the designated local Qwen model is unavailable ({condition}). Install it in Models or enable startup restoration; no substitute output was created."
    active = models.active_model(task)
    layer, planet = ("personality", "Sun") if automatic else ("design", "Moon")
    basis = _basis(resident, layer, planet, "local-qwen-automatic" if automatic else "local-qwen-resident-idea")
    address = basis["stellar_address"]
    context = {
        "resident_name": resident["name"],
        "canonical_stellar_address": address,
        "proportion_of_perspective": resident["chart"].get("proportion_of_perspective"),
        "resident_research_idea": None if automatic else raw_idea,
        "task": "Propose an initial narrow hypothesis from this complete coordinate." if automatic else "Turn the resident's research idea into a narrow hypothesis connected explicitly to this complete coordinate.",
    }
    try:
        text, elapsed, input_tokens, output_tokens, info = models.query(
            task, PREDICTION_RULES, context, temperature=0.2, max_tokens=1100,
        )
        design = _validate_design(_json_object(text))
        design["prediction"]["basis"] = basis
        design["prediction"]["basis"]["generation"] = {
            **info, "elapsed_seconds": round(elapsed, 3), "input_tokens": input_tokens,
            "output_tokens": output_tokens, "strict_validation": True, "repair": False,
        }
        if not automatic:
            design["prediction"]["basis"]["idea"] = raw_idea
        return [design], f"Local Qwen research hypothesis generated with {active['name']}; strict JSON validated; no remote model used."
    except Exception as error:
        return [], f"No research design generated: local Qwen output could not be validated ({type(error).__name__}: {error}). No fallback or remote model was used."


def initial_designs(resident: dict[str, Any]) -> list[dict[str, Any]]:
    """Generate a real model-assisted research design when local Qwen is ready."""
    designs, _ = generate(resident, "", automatic=True)
    return designs


def from_idea(resident: dict[str, Any], raw_idea: str) -> tuple[list[dict[str, Any]], str]:
    raw_idea = raw_idea.strip()
    if not raw_idea:
        raise ValueError("Describe an idea before generating a research design")
    return generate(resident, raw_idea)


def live_model_configured(task: str) -> bool:
    """Report actual local readiness; a remote API key is not local readiness."""
    return models.ready(task)


def generate_from_idea(raw_idea: str, resident: dict[str, Any], source_context: dict[str, Any]) -> tuple[list[dict[str, Any]], str]:
    """Preserve the r1.5 evidence-aware API while removing manufactured drafts."""
    designs, notice = from_idea(resident, raw_idea)
    for design in designs:
        basis = design["prediction"]["basis"]
        basis["evidence"] = source_context.get("evidence", [])
        basis["evidence_verified"] = source_context.get("evidence_verified", False)
        basis["decision_cabinet"] = source_context.get("cabinet", {})
        if source_context.get("sage"):
            basis["sage_coach"] = source_context["sage"]
    return designs, notice
