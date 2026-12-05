"""Complete English reader context; local Qwen narrates structured engine results only."""
from __future__ import annotations

from typing import Any

from .human_design_llm import center_name, label, native_chart
from .jyotish import calculate_jyotish
from .local_models import models
from .model_gateway import provider, query


def structured_reading(chart: dict, focus: str) -> str:
    """Always return useful English context, with or without model weights."""
    if focus == "human-design":
        calculated = native_chart(chart)
        data = calculated.summary
        centers = ", ".join(center_name(c.code) for c in calculated.centers if c.defined) or "no defined centers"
        channels = ", ".join(c.code for c in calculated.channels) or "none"
        return (
            f"Your native Human Design LLM structural reading shows the {label(data.type)} configuration with "
            f"{label(data.authority)} authority, profile {label(data.profile)}, and {label(data.definition).lower()} definition. "
            f"Defined centers: {centers}. Defined channels: {channels}. Personality and design activations are two calculation layers, not two people. "
            "These Human Design facts come from the pinned pyhd engine. The separate Stellar Proximology table retains its own zodiac-longitude-to-gate mapping and thirteen fields. "
            "Use this as a map for self-observation and experiments; it is not a behavioral verdict or a prediction."
        )
    if focus == "jyotish":
        data = calculate_jyotish(chart)
        moon = data["positions"]["Moon"]
        current = data["current_mahadasha"]
        period = f"The current generated Vimshottari period is {current['lord']}." if current else "The current date is outside the generated period list."
        return (
            f"Your sidereal ascendant is {data['ascendant']['sign']} at {data['ascendant']['degree']:.3f} degrees. "
            f"The Moon is in {moon['sign']}, {moon['nakshatra']} pada {moon['pada']}, and house {moon['house']}. "
            f"{period} Whole-sign houses connect each sign with the life domains listed below; navamsha is a separate harmonic chart. "
            "These Lahiri sidereal coordinates are distinct from the tropical Human Design chart and from Bazi. "
            "Use the periods as a traditional calendrical framework for reflection, not as fixed event predictions."
        )
    raise ValueError("Reading focus must be human-design or jyotish")


def english_reading(chart: dict, focus: str) -> dict[str, Any]:
    baseline = structured_reading(chart, focus)
    if not models.ready("ideas"):
        return {
            "text": baseline,
            "mode": "complete-structured-english",
            "provider": "deterministic engine reader",
            "notice": "Complete English context is available now. Enable the tiny local Qwen in Ideas for a narrative rewrite; no reader area is left blank.",
        }
    engine = structured_reading(chart, focus)
    try:
        text = query(
            task="ideas",
            system_message=(
                "Write English only. You are a careful reader, not a calculator. Use only the supplied structured engine result. "
                "Write 90–130 words in two plain paragraphs. Explain how a resident can reflect on the structure without treating it "
                "as fate, diagnosis, compatibility scoring, or behavioral prediction. Do not invent coordinates or events."
            ),
            user_message={"focus": focus, "verified_structured_result": engine},
            model=models.active_model("ideas")["repo"], temperature=0.2, max_tokens=220,
        ).strip()
        if len(text) < 80 or sum(character.isascii() and character.isalpha() for character in text) < 60:
            raise ValueError("The local model returned an incomplete English reading")
        return {"text": text, "mode": "local-qwen-english", "provider": provider("ideas"), "notice": "Local Qwen rewrote the structured engine result in English; it performed no engine calculations."}
    except Exception as error:
        return {
            "text": baseline,
            "mode": "complete-structured-english",
            "provider": "deterministic engine reader",
            "notice": f"The complete structured reading remains available because local Qwen did not finish: {type(error).__name__}.",
        }


def decision_context(question: str, decision_map: Any) -> str:
    options = ", ".join(option.name for option in decision_map.options) or "the mapped alternatives"
    return (
        f"This deliberation concerns: {question} The decision map compares {options}. "
        "Read each advisor as a perspective to consider, not an authority to obey. Compare direct costs, second-order effects, "
        "reversibility, and the signals that would justify changing course. The evolution paths are scenarios, not forecasts. "
        "Your later outcome review is a separate record and does not rewrite the original deliberation."
    )
