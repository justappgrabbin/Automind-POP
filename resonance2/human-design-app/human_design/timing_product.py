from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from .knowledge import get_authority_card, get_center_card, get_channel_card, get_gate_card, to_source_reference
from .labels import display_authority, normalize_center_title
from .schema import (
    AnswerCitation,
    LLMContextBlock,
    ReadingSection,
    SourceReference,
    TimingAnalysisResult,
    TimingProductPackage,
)
from .session import build_session_state, followups_by_depth, highlight_limit, normalize_depth, select_sections_by_depth
from .timing_reading import generate_timing_reading
from .version import VERSION

PRODUCT_NAME = "human-design-timing-llm"
PRODUCT_VERSION = VERSION
CITATION_MODES = ("none", "sources")
TIMING_FOCUSES = ("overview", "decision", "timing", "energy", "growth")

FOCUS_SECTIONS = {
    "overview": ("current-atmosphere", "pressure-points", "decision-window", "timing-practice"),
    "decision": ("pressure-points", "decision-window", "timing-practice"),
    "timing": ("current-atmosphere", "pressure-points", "timing-practice"),
    "energy": ("current-atmosphere", "pressure-points", "timing-practice"),
    "growth": ("pressure-points", "decision-window", "timing-practice"),
}

FOCUS_GUIDANCE = {
    "overview": "Explain the overall weather of the current timing: which themes are amplified and which structures enable you to remain steady.",
    "decision": "Focus on helping the user make real-world decisions in the current phase, without mistaking short-term weather for long-term destiny.",
    "timing": "Focus on explaining what phase this is, what themes are surfacing, and where the sense of an opening lies in the near future.",
    "energy": "Focus on current energy fluctuations, amplified open centers, and rhythm management.",
    "growth": "Focus on translating current weather into observations and practices most worthwhile over the next 7 to 14 days.",
}

FOCUS_FOLLOWUPS = {
    "overview": (
        "Which theme should I most follow and move forward with during this time?",
        "Which reactions resemble short-term weather rather than my long-term direction?",
    ),
    "decision": (
        "If I must make a decision now, how can I avoid being pushed along by the current climate?",
        "What signals show that this is not the right time, rather than that I am incapable?",
    ),
    "timing": (
        "Where is the most important window in this phase?",
        "What theme is most worth observing continuously over the next few days?",
    ),
    "energy": (
        "Under what kind of pressure am I most likely to become distorted lately?",
        "Is it more appropriate now to expand, or to stabilize my rhythm?",
    ),
    "growth": (
        "What is one small experiment most worth doing in the next 7 days?",
        "What recurring pattern does the current timing most want me to see?",
    ),
}

QUESTION_PATTERNS = {
    "decision": ("whether to", "should I", "whether", "decision", "now", "timing"),
    "energy": ("state", "Tired", "Energy", "Rhythm", "pressure", "inner friction"),
    "growth": ("Growth", "life lesson", "practice", "Recently", "blockage"),
}

SYSTEM_PROMPT = """You are `human-design-timing-llm`, a Human Design timing interpretation layer.

Your job is to translate a natal chart plus a transit timing comparison into grounded short-term guidance.

Operating rules:
- Always separate natal structure from temporary timing weather.
- Never describe timing as fate. Treat it as a temporary amplification field.
- Prioritize practical decisions, timing windows, and pressure management.
- If natal or transit input precision is uncertain, explicitly say the timing reading may shift.
"""

ASSISTANT_INSTRUCTIONS = (
    "First state the concentrated conclusion of the current weather, then discuss decisions and practices; do not pile on technical terms at the outset.",
    "Clearly distinguish what is your long-term structure from what is merely a theme amplified during the current phase.",
    "Do not present timing as fatalism; speak only of trends, points of amplification, and more appropriate actions.",
    "End with two follow-up questions.",
)


@dataclass(frozen=True)
class TimingHighlight:
    key: str
    label: str
    text: str
    priority: int
    source: SourceReference | None = None


def build_timing_product(
    timing: TimingAnalysisResult,
    *,
    focus: str = "overview",
    question: str | None = None,
    citation_mode: str = "none",
    depth: str = "standard",
) -> TimingProductPackage:
    focus_key = focus if focus in TIMING_FOCUSES else "overview"
    citation_mode_key = citation_mode if citation_mode in CITATION_MODES else "none"
    depth_key = normalize_depth(depth)
    reading = generate_timing_reading(timing)
    selected_keys = set(FOCUS_SECTIONS[focus_key])
    selected_sections = select_sections_by_depth(
        tuple(section for section in reading.sections if section.key in selected_keys),
        depth_key,
    )
    question_lens = _build_question_lens(focus_key, question)
    focus_highlights, focus_highlight_sources = _build_focus_highlights(timing, focus_key, question, depth_key)
    answer_citations = _build_answer_citations(selected_sections, focus_highlight_sources)
    context_blocks = (
        LLMContextBlock(key="focus", title="Focus", content=FOCUS_GUIDANCE[focus_key]),
        *(
            (
                LLMContextBlock(
                    key="question-lens",
                    title="Question Lens",
                    content=question_lens,
                ),
            )
            if question_lens
            else ()
        ),
        *(
            (
                LLMContextBlock(
                    key="input-precision",
                    title="Input Precision",
                    content=_precision_note(timing),
                ),
            )
            if _precision_note(timing)
            else ()
        ),
        LLMContextBlock(
            key="quick-facts",
            title="Quick Facts",
            content="\n".join(reading.quick_facts),
        ),
        *(
            (
                LLMContextBlock(
                    key="focus-highlights",
                    title="Focus Highlights",
                    content=focus_highlights,
                    sources=focus_highlight_sources,
                ),
            )
            if focus_highlights
            else ()
        ),
        *tuple(
            LLMContextBlock(
                key=section.key,
                title=section.title,
                content=_section_to_text(section),
                sources=section.sources,
            )
            for section in selected_sections
        ),
    )
    answer_markdown = _render_answer(
        timing,
        reading.headline,
        focus_key,
        question,
        question_lens,
        focus_highlights,
        selected_sections,
        FOCUS_FOLLOWUPS[focus_key],
        answer_citations,
        citation_mode_key,
    )
    suggested_followups = followups_by_depth(FOCUS_FOLLOWUPS[focus_key], depth_key)
    session_state = build_session_state(
        product_line="timing",
        focus=focus_key,
        headline=reading.headline,
        quick_facts=reading.quick_facts,
        context_blocks=context_blocks,
        suggested_followups=suggested_followups,
    )
    return TimingProductPackage(
        generated_at_utc=datetime.now(UTC).isoformat(),
        product_name=PRODUCT_NAME,
        product_version=PRODUCT_VERSION,
        focus=focus_key,
        delivery_depth=depth_key,
        question=question,
        system_prompt=SYSTEM_PROMPT,
        assistant_instructions=ASSISTANT_INSTRUCTIONS,
        context_blocks=context_blocks,
        answer_citation_mode=citation_mode_key,
        answer_citations=answer_citations,
        answer_markdown=answer_markdown,
        suggested_followups=suggested_followups,
        session_state=session_state,
        timing=timing,
        reading=reading,
    )


def _render_answer(
    timing: TimingAnalysisResult,
    headline: str,
    focus: str,
    question: str | None,
    question_lens: str | None,
    focus_highlights: str | None,
    sections: tuple[ReadingSection, ...],
    followups: tuple[str, ...],
    answer_citations: tuple[AnswerCitation, ...],
    citation_mode: str,
) -> str:
    citation_map = {citation.key: citation for citation in answer_citations}
    lines: list[str] = []
    lines.append("# Human Design Timing Reading")
    lines.append("")
    lines.append(headline)
    lines.append("")
    lines.append(f"Current focus: {focus}")
    if question:
        lines.append(f"Current question: {question}")
    precision_note = _precision_note(timing)
    if precision_note:
        lines.append(f"Input precision notes: {precision_note}")
    if question_lens:
        lines.append("")
        lines.append("## Angle of the question")
        lines.append(question_lens)
    if focus_highlights:
        lines.append("")
        lines.append("## Focus notes")
        lines.append(focus_highlights)
        citation = citation_map.get("focus-highlights")
        if citation_mode == "sources" and citation is not None:
            lines.append("")
            lines.append(_render_source_line(citation.sources))
    for section in sections:
        lines.append("")
        lines.append(f"## {section.title}")
        lines.append(section.summary)
        if section.bullets:
            lines.append("")
            for bullet in section.bullets:
                lines.append(f"- {bullet}")
        citation = citation_map.get(section.key)
        if citation_mode == "sources" and citation is not None:
            lines.append("")
            lines.append(_render_source_line(citation.sources))
    lines.append("")
    lines.append("## Suggested follow-up questions")
    for item in followups:
        lines.append(f"- {item}")
    return "\n".join(lines).strip() + "\n"


def _build_question_lens(focus: str, question: str | None) -> str | None:
    if not question:
        return None
    if focus == "decision" or any(token in question for token in QUESTION_PATTERNS["decision"]):
        return "This question carries clear pressure to make a real-world decision. When answering, first distinguish what the current weather is rushing you toward from what your own Authority is genuinely clear about."
    if focus == "energy" or any(token in question for token in QUESTION_PATTERNS["energy"]):
        return "This question is more like an energy and pressure scenario. When answering, first examine which open centers are being amplified by external influences and how you should stabilize your rhythm."
    if focus == "growth" or any(token in question for token in QUESTION_PATTERNS["growth"]):
        return "This question is more like a growth-phase scenario. When answering, first identify the themes that have recently recurred and the short-term experiment most worth doing."
    return None


def _build_focus_highlights(
    timing: TimingAnalysisResult,
    focus: str,
    question: str | None,
    depth: str,
) -> tuple[str | None, tuple[SourceReference, ...]]:
    candidates: list[TimingHighlight] = []
    candidates.extend(_authority_highlights(timing, focus))
    candidates.extend(_center_highlights(timing, focus))
    candidates.extend(_channel_highlights(timing, focus))
    candidates.extend(_gate_highlights(timing, focus))
    if not candidates:
        return None, ()
    bonus = _question_bonus(question or "")
    selected: list[str] = []
    sources: list[SourceReference] = []
    seen: set[str] = set()
    ranked = sorted(candidates, key=lambda item: item.priority + bonus, reverse=True)
    for candidate in ranked:
        if candidate.key in seen:
            continue
        selected.append(f"- {candidate.label}：{candidate.text}")
        if candidate.source is not None:
            sources.append(candidate.source)
        seen.add(candidate.key)
        if len(selected) >= highlight_limit(depth):
            break
    return ("\n".join(selected) if selected else None, _unique_sources(tuple(sources)))


def _authority_highlights(timing: TimingAnalysisResult, focus: str) -> list[TimingHighlight]:
    card = get_authority_card(timing.natal_chart.summary.authority.code)
    if card is None:
        return []
    authority_label = display_authority(
        timing.natal_chart.summary.authority.code,
        timing.natal_chart.summary.authority.label,
    )
    text = (
        f"No matter how the current weather changes, your final decision must still return to “{authority_label}」。"
    )
    return [
        TimingHighlight(
            key=f"authority:{timing.natal_chart.summary.authority.code}",
            label=f"Authority {authority_label}",
            text=text,
            priority=100 if focus == "decision" else 88,
            source=to_source_reference("authority", card),
        )
    ]


def _center_highlights(timing: TimingAnalysisResult, focus: str) -> list[TimingHighlight]:
    highlights: list[TimingHighlight] = []
    for rank, code in enumerate(timing.pressured_open_centers[:2]):
        card = get_center_card(code)
        if card is None:
            continue
        highlights.append(
            TimingHighlight(
                key=f"pressure-center:{code}",
                label=f"Amplified open centers {normalize_center_title(card.title)}",
                text=f"This center is currently activated by short-term weather, making reactions of amplification, urgency, or overexplaining more likely.",
                priority=96 - rank if focus in {"decision", "energy"} else 84 - rank,
                source=to_source_reference("center", card),
            )
        )
    for rank, code in enumerate(timing.anchored_defined_centers[:1]):
        card = get_center_card(code)
        if card is None:
            continue
        highlights.append(
            TimingHighlight(
                key=f"anchor-center:{code}",
                label=f"Anchoring centers {normalize_center_title(card.title)}",
                text="This center is currently the most suitable place for you to return to and stand firm. Even when the weather changes, it can still provide you with greater stability.",
                priority=82 - rank,
                source=to_source_reference("center", card),
            )
        )
    return highlights


def _channel_highlights(timing: TimingAnalysisResult, focus: str) -> list[TimingHighlight]:
    highlights: list[TimingHighlight] = []
    for rank, code in enumerate(timing.channels.transit_only[:2]):
        card = get_channel_card(code)
        if card is None:
            continue
        text = card.summary or f"{code} This channel is a temporary theme newly brought in by the current timing."
        highlights.append(
            TimingHighlight(
                key=f"channel:{code}",
                label=f"Current new channels {code}",
                text=text,
                priority=90 - rank if focus in {"timing", "energy"} else 76 - rank,
                source=to_source_reference("channel", card),
            )
        )
    return highlights


def _gate_highlights(timing: TimingAnalysisResult, focus: str) -> list[TimingHighlight]:
    highlights: list[TimingHighlight] = []
    for rank, code in enumerate(timing.gates.transit_only[:2]):
        card = get_gate_card(code)
        if card is None:
            continue
        highlights.append(
            TimingHighlight(
                key=f"gate:{code}",
                label=f"Current new gates {code}",
                text=f"{card.summary or normalize_center_title(card.title)} This theme is more readily triggered lately, but it is phase-specific weather and not necessarily a long-term answer.",
                priority=74 - rank,
                source=to_source_reference("gate", card),
            )
        )
    return highlights


def _build_answer_citations(
    selected_sections: tuple[ReadingSection, ...],
    focus_highlight_sources: tuple[SourceReference, ...],
) -> tuple[AnswerCitation, ...]:
    citations: list[AnswerCitation] = []
    if focus_highlight_sources:
        citations.append(
            AnswerCitation(
                key="focus-highlights",
                title="Focus notes",
                sources=focus_highlight_sources,
            )
        )
    citations.extend(
        AnswerCitation(
            key=section.key,
            title=section.title,
            sources=section.sources,
        )
        for section in selected_sections
        if section.sources
    )
    return tuple(citations)


def _question_bonus(question: str) -> int:
    if any(token in question for token in QUESTION_PATTERNS["decision"]):
        return 8
    if any(token in question for token in QUESTION_PATTERNS["energy"]):
        return 6
    if any(token in question for token in QUESTION_PATTERNS["growth"]):
        return 5
    return 0


def _section_to_text(section: ReadingSection) -> str:
    lines = [section.summary]
    for bullet in section.bullets:
        lines.append(f"- {bullet}")
    return "\n".join(lines)


def _precision_note(timing: TimingAnalysisResult) -> str | None:
    notes = list(timing.natal_chart.input.warnings)
    notes.extend(
        f"Current point in time: {warning}" for warning in timing.transit_chart.input.warnings
    )
    return "；".join(notes) if notes else None


def _render_source_line(sources: tuple[SourceReference, ...]) -> str:
    items = [f"[{source.kind}:{source.code}]({source.path})" for source in sources]
    return "Source: " + "；".join(items)


def _unique_sources(sources: tuple[SourceReference, ...]) -> tuple[SourceReference, ...]:
    seen: set[tuple[str, str, str]] = set()
    unique: list[SourceReference] = []
    for source in sources:
        key = (source.kind, source.code, source.path)
        if key in seen:
            continue
        seen.add(key)
        unique.append(source)
    return tuple(unique)
