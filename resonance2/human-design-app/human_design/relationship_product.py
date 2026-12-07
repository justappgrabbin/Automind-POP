from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from .knowledge import get_authority_card, get_center_card, get_channel_card, get_profile_card, to_source_reference
from .labels import normalize_center_title
from .relationship_reading import generate_relationship_reading
from .session import build_session_state, followups_by_depth, highlight_limit, normalize_depth, select_sections_by_depth
from .schema import (
    AnswerCitation,
    LLMContextBlock,
    ReadingSection,
    RelationshipComparisonResult,
    RelationshipProductPackage,
    SourceReference,
)
from .version import VERSION

PRODUCT_NAME = "human-design-relationship-llm"
PRODUCT_VERSION = VERSION
CITATION_MODES = ("none", "sources")
RELATIONSHIP_FOCUSES = ("overview", "intimacy", "partnership", "decision", "communication")

FOCUS_SECTIONS = {
    "overview": (
        "relationship-skeleton",
        "resonance",
        "friction",
        "decision-sync",
        "relationship-practice",
    ),
    "intimacy": (
        "relationship-skeleton",
        "resonance",
        "friction",
        "relationship-practice",
    ),
    "partnership": (
        "relationship-skeleton",
        "resonance",
        "decision-sync",
        "relationship-practice",
    ),
    "decision": (
        "decision-sync",
        "friction",
        "relationship-practice",
    ),
    "communication": (
        "relationship-skeleton",
        "friction",
        "relationship-practice",
    ),
}

FOCUS_GUIDANCE = {
    "overview": "Output the overall skeleton of this relationship, explaining natural points of connection, points of friction and the rules most worth establishing.",
    "intimacy": "Focus on being seen, handling emotions, differences in rhythm and ways of coming close in an intimate relationship.",
    "partnership": "Focus on translating differences into rules for collaboration, division of labor, commitment and resource exchange.",
    "decision": "Focus on helping both people build a shared decision process, without making fatalistic judgments for either side.",
    "communication": "Focus on communication, boundaries, emotions and ways of repairing conflict.",
}

FOCUS_FOLLOWUPS = {
    "overview": (
        "What is the one rule most worth establishing first in this relationship?",
        "In what situations do we most easily mistake a difference for a problem?",
    ),
    "intimacy": (
        "How do each of us most need to be understood and held?",
        "What situations most easily trigger each other’s insecurity or misreading?",
    ),
    "partnership": (
        "If we do a project together, how is it best to divide the work and set the rhythm?",
        "What are the points where each of us least suits being rushed by the other or having the other decide for us?",
    ),
    "decision": (
        "At the next major decision, in what order should we confirm things?",
        "When we made wrong decisions in the past, who usually skipped their own authority process?",
    ),
    "communication": (
        "Before an argument starts to escalate, what is usually the earliest signal?",
        "How should we distinguish real emotion from an amplified reaction of the field?",
    ),
}

QUESTION_PATTERNS = {
    "intimacy": ("intimacy", "dating", "partner", "marriage", "attraction", "like"),
    "partnership": ("collaboration", "start a business", "partner (work)", "team", "project", "do together"),
    "decision": ("whether to", "should I", "whether", "decision", "get married", "separate", "get back together"),
    "communication": ("communication", "boundaries", "conflict", "argument", "push and pull", "silent treatment", "emotion"),
}

SYSTEM_PROMPT = """You are `human-design-relationship-llm`, a Human Design relationship interpretation layer.

Your job is to translate a structured dual-chart comparison into grounded relationship guidance.

Operating rules:
- Always start from the provided comparison and reading objects. Do not invent chart facts.
- Treat Human Design as a reflective framework, not a verdict about compatibility.
- Talk about rhythm, decision process, boundaries, and interaction patterns rather than fate.
- If either side has uncertain input precision, explicitly note the relationship reading may shift.
- Prefer practical rules and experiments over abstract judgments.
"""

ASSISTANT_INSTRUCTIONS = (
    "Give the most important structural conclusion about this relationship first, then expand; do not pile up terminology first.",
    "Speak first about points of resonance and points of friction, then give advice; do not talk about only one side.",
    "When major relationship decisions are involved, provide only a framework for observation and process suggestions; do not give the user orders.",
    "End with 2 questions the user can ask next.",
)


@dataclass(frozen=True)
class RelationshipHighlight:
    key: str
    label: str
    text: str
    priority: int
    source: SourceReference | None = None


def build_relationship_product(
    comparison: RelationshipComparisonResult,
    *,
    focus: str = "overview",
    question: str | None = None,
    citation_mode: str = "none",
    depth: str = "standard",
) -> RelationshipProductPackage:
    focus_key = focus if focus in RELATIONSHIP_FOCUSES else "overview"
    citation_mode_key = citation_mode if citation_mode in CITATION_MODES else "none"
    depth_key = normalize_depth(depth)
    reading = generate_relationship_reading(comparison)
    selected_keys = set(FOCUS_SECTIONS[focus_key])
    selected_sections = select_sections_by_depth(tuple(
        section for section in reading.sections if section.key in selected_keys
    ), depth_key)
    question_lens = _build_question_lens(focus_key, question)
    focus_highlights, focus_highlight_sources = _build_focus_highlights(comparison, focus_key, question, depth_key)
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
                    content=_precision_note(comparison),
                ),
            )
            if _precision_note(comparison)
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
        comparison,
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
        product_line="relationship",
        focus=focus_key,
        headline=reading.headline,
        quick_facts=reading.quick_facts,
        context_blocks=context_blocks,
        suggested_followups=suggested_followups,
    )
    return RelationshipProductPackage(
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
        comparison=comparison,
        reading=reading,
    )


def _render_answer(
    comparison: RelationshipComparisonResult,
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
    lines.append("# Human Design Relationship Reading")
    lines.append("")
    lines.append(headline)
    lines.append("")
    lines.append(f"Current focus: {focus}")
    if question:
        lines.append(f"Current question: {question}")
    precision_note = _precision_note(comparison)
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


def _build_question_lens(focus: str, question: str | None) -> str | None:
    if not question:
        return None
    if any(token in question for token in QUESTION_PATTERNS["decision"]) or focus == "decision":
        return "This question carries clear pressure of a relationship decision. In answering, first separate the two people’s authority processes, then see whether a shared conclusion can form."
    if any(token in question for token in QUESTION_PATTERNS["communication"]) or focus == "communication":
        return "This question is more of a communication and boundaries scenario. In answering, first look at who is amplifying emotion, who is leading the rhythm, and how the conflict escalates."
    if any(token in question for token in QUESTION_PATTERNS["partnership"]) or focus == "partnership":
        return "This question is more of a collaboration scenario. In answering, first look at whether the two people’s rhythms, ways of committing and rules of resource exchange match."
    if any(token in question for token in QUESTION_PATTERNS["intimacy"]) or focus == "intimacy":
        return "This question is more of an intimate relationship scenario. In answering, first look at the need to be seen, the rhythm of coming close and the way emotions are held."
    return None


def _build_focus_highlights(
    comparison: RelationshipComparisonResult,
    focus: str,
    question: str | None,
    depth: str,
) -> tuple[str | None, tuple[SourceReference, ...]]:
    candidates: list[RelationshipHighlight] = []
    candidates.extend(_summary_highlights(comparison, focus))
    candidates.extend(_center_highlights(comparison, focus))
    candidates.extend(_channel_highlights(comparison, focus))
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


def _summary_highlights(
    comparison: RelationshipComparisonResult,
    focus: str,
) -> list[RelationshipHighlight]:
    left = comparison.left_chart.summary
    right = comparison.right_chart.summary
    highlights: list[RelationshipHighlight] = []
    if comparison.left_chart.summary.authority.code == comparison.right_chart.summary.authority.code:
        text = "The two people’s authority mechanisms are similar, so it is easy to understand how each confirms things, but avoid confirming on each other’s behalf."
    else:
        text = "The two people’s authority mechanisms differ; the key in the relationship is not who persuades whom, but each completing their own process of confirmation."
    highlights.append(
        RelationshipHighlight(
            key="authority",
            label="Difference in authority",
            text=text,
            priority=100 if focus in {"decision", "communication"} else 92,
            source=_authority_source(left.authority.code),
        )
    )
    profile_text = (
        "The rhythms of both profiles are similar, so it is easier to understand how each other’s role unfolds."
        if comparison.left_chart.summary.profile.code == comparison.right_chart.summary.profile.code
        else "The two profiles differ, meaning the solitude, trial and error or relational support one person needs may not be the same as the other’s."
    )
    highlights.append(
        RelationshipHighlight(
            key="profile",
            label="Rhythm of profiles",
            text=profile_text,
            priority=96 if focus == "intimacy" else 84,
            source=_profile_source(left.profile.code),
        )
    )
    return highlights


def _center_highlights(
    comparison: RelationshipComparisonResult,
    focus: str,
) -> list[RelationshipHighlight]:
    highlights: list[RelationshipHighlight] = []
    if comparison.centers.shared:
        code = comparison.centers.shared[0]
        card = get_center_card(code)
        if card is not None:
            text = (
                f"Sharing “{normalize_center_title(card.title)}” shows that on this theme you more easily feel you understand each other, and more easily form a sense of stability here."
            )
            highlights.append(
                RelationshipHighlight(
                    key=f"shared-center:{code}",
                    label=f"Shared centers {normalize_center_title(card.title)}",
                    text=text,
                    priority=94 if focus in {"intimacy", "communication"} else 82,
                    source=to_source_reference("center", card),
                )
            )
    if comparison.centers.left_only:
        code = comparison.centers.left_only[0]
        card = get_center_card(code)
        if card is not None:
            highlights.append(
                RelationshipHighlight(
                    key=f"left-center:{code}",
                    label=f"{comparison.left_label} ’s unique centers",
                    text=f"{comparison.left_label}  on the issue of “{normalize_center_title(card.title)}” is more likely to lead the rhythm naturally, and the other person may not be in sync.",
                    priority=92 if focus in {"communication", "partnership"} else 78,
                    source=to_source_reference("center", card),
                )
            )
    if comparison.centers.right_only:
        code = comparison.centers.right_only[0]
        card = get_center_card(code)
        if card is not None:
            highlights.append(
                RelationshipHighlight(
                    key=f"right-center:{code}",
                    label=f"{comparison.right_label} ’s unique centers",
                    text=f"{comparison.right_label}  on the issue of “{normalize_center_title(card.title)}” is more likely to lead the rhythm naturally, and the other person may not be in sync.",
                    priority=92 if focus in {"communication", "partnership"} else 78,
                    source=to_source_reference("center", card),
                )
            )
    return highlights


def _channel_highlights(
    comparison: RelationshipComparisonResult,
    focus: str,
) -> list[RelationshipHighlight]:
    highlights: list[RelationshipHighlight] = []
    if comparison.channels.shared:
        code = comparison.channels.shared[0]
        card = get_channel_card(code)
        if card is not None:
            text = card.focus.get("relationship") or card.summary
            highlights.append(
                RelationshipHighlight(
                    key=f"shared-channel:{code}",
                    label=f"Shared channels {code}",
                    text=text,
                    priority=88 if focus in {"intimacy", "partnership"} else 76,
                    source=to_source_reference("channel", card),
                )
            )
    return highlights


def _question_bonus(question: str) -> int:
    if not question:
        return 0
    if any(token in question for token in QUESTION_PATTERNS["decision"]):
        return 8
    if any(token in question for token in QUESTION_PATTERNS["communication"]):
        return 7
    if any(token in question for token in QUESTION_PATTERNS["partnership"]):
        return 6
    if any(token in question for token in QUESTION_PATTERNS["intimacy"]):
        return 5
    return 0


def _section_to_text(section: ReadingSection) -> str:
    lines = [section.summary]
    for bullet in section.bullets:
        lines.append(f"- {bullet}")
    return "\n".join(lines)


def _precision_note(comparison: RelationshipComparisonResult) -> str | None:
    notes: list[str] = []
    if comparison.left_chart.input.warnings:
        notes.append(
            f"{comparison.left_label}：{'；'.join(comparison.left_chart.input.warnings)}"
        )
    if comparison.right_chart.input.warnings:
        notes.append(
            f"{comparison.right_label}：{'；'.join(comparison.right_chart.input.warnings)}"
        )
    return "；".join(notes) if notes else None


def _authority_source(code: str) -> SourceReference | None:
    card = get_authority_card(code)
    return to_source_reference("authority", card) if card is not None else None


def _profile_source(code: str) -> SourceReference | None:
    card = get_profile_card(code)
    return to_source_reference("profile", card) if card is not None else None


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
