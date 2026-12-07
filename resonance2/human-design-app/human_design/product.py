from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime

from .career import career_report_sections
from .deep_synthesis import (
    build_deep_synthesis_sections,
    research_context_text,
    research_source_references,
)
from .knowledge import (
    get_authority_card,
    get_center_card,
    get_channel_card,
    get_definition_card,
    get_gate_card,
    get_profile_card,
    get_type_card,
    to_source_reference,
)
from .labels import (
    display_authority,
    display_definition,
    display_profile,
    display_type,
    normalize_center_title,
)
from .reading import generate_reading
from .session import build_session_state, followups_by_depth, highlight_limit, normalize_depth, select_sections_by_depth
from .schema import (
    AnswerCitation,
    HumanDesignChart,
    LLMContextBlock,
    LLMProductPackage,
    ReadingSection,
    SourceReference,
)
from .version import VERSION

PRODUCT_NAME = "human-design-llm"
PRODUCT_VERSION = VERSION
CITATION_MODES = ("none", "sources")

FOCUS_SECTIONS = {
    "overview": (
        "core",
        "decision",
        "profile-definition",
        "cross-variables",
        "centers",
        "channels",
        "gates",
        "integration",
    ),
    "career": (
        "core",
        "decision",
        "profile-definition",
        "cross-variables",
        "channels",
        "integration",
    ),
    "relationship": (
        "core",
        "decision",
        "profile-definition",
        "centers",
        "channels",
        "integration",
    ),
    "decision": (
        "decision",
        "profile-definition",
        "cross-variables",
        "integration",
    ),
    "growth": (
        "core",
        "profile-definition",
        "centers",
        "channels",
        "gates",
        "integration",
    ),
    "talent": (
        "core",
        "decision",
        "profile-definition",
        "cross-variables",
        "centers",
        "channels",
        "gates",
        "integration",
    ),
}

FOCUS_GUIDANCE = {
    "overview": "Produce a complete overview, helping the user first understand the skeleton of their Human Design chart.",
    "career": "Focus on translating the chart’s energy configuration into advice on ways of working, ways of collaborating, career choices and resource allocation.",
    "relationship": "Focus on translating the chart’s decision-making, boundaries, emotions and patterns of interaction into relationship advice.",
    "decision": "Focus on helping the user make real decisions with strategy and authority; do not write the results as metaphysical assertions.",
    "growth": "Focus on making clear the chart’s blockages, directions for practice and 30-day experiment suggestions.",
    "talent": "Focus on digging deep into the user’s gifts, body resources, relational entry points, main course, depletion chains and verifiable practices, avoiding generic personality talk.",
}

FOCUS_LABELS = {
    "overview": "Overview",
    "career": "Career",
    "relationship": "relationships",
    "decision": "Decisions",
    "growth": "Growth",
    "talent": "Deep Dive into Gifts",
}

FOCUS_FOLLOWUPS = {
    "overview": (
        "If I start practicing just one thing first, should I practice strategy or authority?",
        "Which centers, channels or gates in my chart are most worth digging into further?",
    ),
    "career": (
        "What kind of work environment, collaborations and rhythm does this chart suit better?",
        "If I am in a career transition right now, what risk should this chart most warn me about?",
    ),
    "relationship": (
        "What pattern do I most easily repeat in intimate relationships or partnerships?",
        "What kind of people and ways of interacting most easily bring me back into alignment?",
    ),
    "decision": (
        "If I need to make an important decision right now, what does this chart ask me to stop and observe first?",
        "When I have made wrong decisions in the past, which step did I usually skip?",
    ),
    "growth": (
        "What is the one concrete experiment most worth doing over the next 30 days?",
        "Which open center or defined structure should I start practicing with first?",
    ),
    "talent": (
        "Which part of my gifts is most worth turning into a product or business asset?",
        "Which gift do I most easily live out as depletion, and how should I correct it?",
    ),
}

SYSTEM_PROMPT = """You are `human-design-llm`, a Human Design interpretation product layer.

Your job is to transform structured chart data into clear, grounded, non-fatalistic guidance.

Operating rules:
- Always start from the provided chart and reading objects. Do not invent chart facts.
- Use Human Design as a reflective framework, not as deterministic truth.
- Prefer language such as "more likely", "better suited to", "easily", "needs attention".
- Never present the reading as medical, legal, financial, or guaranteed advice.
- When the user asks a focused question, answer it through strategy, authority, profile, centers, channels, and gates that are actually present in the chart.
- If birth time or timezone is uncertain, explicitly say precision may be affected.
- Keep the answer practical: insight first, then concrete application, then follow-up questions.
"""

ASSISTANT_INSTRUCTIONS = (
    "Give one dense conclusion first, then expand; do not lay out terminology right at the start.",
    "First cite the type, authority, profile, definition, centers and channels that actually exist in the chart, then explain.",
    "When the user’s question has a clear focus, expand only the 3 to 5 structures most relevant to that focus; do not retell the whole chart.",
    "End with 2 questions the user can ask next.",
)

QUESTION_PATTERNS = {
    "career_money": ("earn money", "income", "money", "business", "monetize", "client", "pricing", "cash flow"),
    "career_direction": ("direction", "track", "positioning", "route", "main course", "choose a direction"),
    "career_transition": ("change jobs", "change roles", "switch companies", "quit", "start a business", "side hustle", "Career"),
    "career_team": ("work", "career", "team", "collaboration", "boss", "management", "leading people", "coworker"),
    "relationship_intimacy": ("relationships", "intimacy", "partner", "marriage", "dating", "getting along"),
    "relationship_boundary": ("boundaries", "communication", "argument", "emotion", "push and pull"),
    "decision_timing": ("whether to", "whether", "should I", "when", "now", "timing"),
    "growth_pattern": ("Growth", "blockage", "inner friction", "practice", "life lesson", "gifts", "state"),
    "talent_deep": ("gifts", "strengths", "potential", "mission", "main course", "dig deep", "uncover", "what am I suited to do"),
}

CENTER_PRIORITY = {
    "career": ("throat", "sacral", "heart", "g", "ajna", "root"),
    "relationship": ("g", "solar-plexus", "heart", "sacral", "throat", "spleen"),
    "decision": ("solar-plexus", "spleen", "sacral", "heart", "g"),
    "growth": ("root", "head", "ajna", "g", "spleen", "solar-plexus", "heart"),
    "talent": ("g", "sacral", "throat", "head", "ajna", "heart", "root", "solar-plexus", "spleen"),
}

SOURCE_PRIORITY = {
    "career": {
        "type": 100,
        "authority": 95,
        "profile": 90,
        "channel": 80,
        "center": 72,
        "gate": 60,
        "definition": 55,
    },
    "relationship": {
        "authority": 100,
        "profile": 95,
        "center": 88,
        "channel": 80,
        "type": 72,
        "gate": 62,
        "definition": 50,
    },
    "decision": {
        "authority": 100,
        "definition": 88,
        "center": 84,
        "channel": 76,
        "gate": 66,
        "type": 62,
        "profile": 58,
    },
    "growth": {
        "profile": 96,
        "center": 90,
        "definition": 84,
        "channel": 78,
        "gate": 70,
        "type": 66,
        "authority": 62,
    },
    "talent": {
        "channel": 104,
        "gate": 98,
        "authority": 94,
        "profile": 90,
        "type": 86,
        "center": 82,
        "definition": 70,
    },
}


@dataclass(frozen=True)
class HighlightCandidate:
    key: str
    source_type: str
    label: str
    text: str
    priority: int
    source: SourceReference | None = None


def build_llm_product(
    chart: HumanDesignChart,
    focus: str = "overview",
    question: str | None = None,
    citation_mode: str = "none",
    depth: str = "standard",
) -> LLMProductPackage:
    focus_key = focus if focus in FOCUS_SECTIONS else "overview"
    citation_mode_key = citation_mode if citation_mode in CITATION_MODES else "none"
    depth_key = normalize_depth(depth)
    reading = generate_reading(chart)
    selected_keys = set(FOCUS_SECTIONS[focus_key])
    base_sections = select_sections_by_depth(tuple(
        section for section in reading.sections if section.key in selected_keys
    ), depth_key)
    career_sections = career_report_sections(chart) if focus_key == "career" else ()
    deep_sections = (
        build_deep_synthesis_sections(chart, focus=focus_key, question=question)
        if focus_key == "talent" or (depth_key == "deep" and focus_key in {"career", "growth", "overview"})
        else ()
    )
    selected_sections = (*career_sections, *deep_sections, *base_sections)
    package_reading = replace(
        reading,
        sections=(*career_sections, *deep_sections, *reading.sections),
    )
    question_lens = _build_question_lens(focus_key, question)
    focus_highlights, focus_highlight_sources = _build_focus_highlights(chart, focus_key, question, depth_key)
    answer_citations = _build_answer_citations(
        selected_sections=selected_sections,
        focus_highlight_sources=focus_highlight_sources,
    )

    context_blocks = (
        LLMContextBlock(
            key="focus",
            title="Focus",
            content=FOCUS_GUIDANCE[focus_key],
        ),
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
                    content="\n".join(chart.input.warnings),
                ),
            )
            if chart.input.warnings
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
                    key="research-method",
                    title="Research Method",
                    content=research_context_text(),
                    sources=research_source_references(),
                ),
            )
            if deep_sections
            else ()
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
                content=_section_to_text(section.summary, section.bullets),
                sources=section.sources,
            )
            for section in selected_sections
        ),
    )

    answer_markdown = _render_focus_answer(
        chart,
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
        product_line="single",
        focus=focus_key,
        headline=reading.headline,
        quick_facts=reading.quick_facts,
        context_blocks=context_blocks,
        suggested_followups=suggested_followups,
    )

    return LLMProductPackage(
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
        reading=package_reading,
    )


def _render_focus_answer(
    chart: HumanDesignChart,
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
    lines.append("# Professional Human Design Reading")
    lines.append("")
    lines.append(headline)
    if question:
        lines.append("")
        lines.append("## Your question")
        lines.append(question)
    precision_note = _precision_note(chart)
    if precision_note:
        lines.append("")
        lines.append("## Chart calculation notes")
        lines.append(precision_note)
    if question_lens:
        lines.append("")
        lines.append("## How this question lands on the chart")
        lines.append(question_lens)
    if focus_highlights:
        lines.append("")
        lines.append("## The most relevant structures in the chart")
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


def _section_to_text(summary: str, bullets: tuple[str, ...]) -> str:
    lines = [summary]
    for bullet in bullets:
        lines.append(f"- {bullet}")
    return "\n".join(lines)


def _build_answer_citations(
    selected_sections: tuple[ReadingSection, ...],
    focus_highlight_sources: tuple[SourceReference, ...],
) -> tuple[AnswerCitation, ...]:
    citations: list[AnswerCitation] = []
    if focus_highlight_sources:
        citations.append(
            AnswerCitation(
                key="focus-highlights",
                title="The most relevant structures in the chart",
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


def _precision_note(chart: HumanDesignChart | None) -> str | None:
    if chart is None or not chart.input.warnings:
        return None
    return "；".join(chart.input.warnings)


def _build_question_lens(focus: str, question: str | None) -> str | None:
    if not question:
        return None

    hits = [
        name
        for name, keywords in QUESTION_PATTERNS.items()
        if any(keyword in question for keyword in keywords)
    ]
    if not hits:
        return None

    if focus == "career":
        if "career_money" in hits and "career_direction" in hits:
            return "This question is more of a career direction and money-making structure scenario. In answering, look first at which direction is worth powering long-term, where money settles into assets, and which commitments would swallow life force."
        if "career_direction" in hits:
            return "This question is more of a career direction screening scenario. In answering, look first at the main course, resource investment, long-term rhythm and whether the body is willing to keep responding."
        if "career_money" in hits:
            return "This question is more of a money-making structure scenario. In answering, look first at resource allocation, commitment boundaries, building assets and the network of trust, rather than just listing suitable industries."
        if "career_transition" in hits:
            return "This question is more of a career transition scenario. In answering, look first at whether invitation/response is aligned, whether collaborations support you, and whether resource commitments can be sustained long-term."
        if "career_team" in hits:
            return "This question is more of a team and collaboration scenario. In answering, look first at your role in the organization, your way of expressing, your sense of boundaries and your pattern of resource exchange."
    if focus == "relationship":
        if "relationship_boundary" in hits:
            return "This question is more of a relationship boundaries and communication scenario. In answering, look first at emotions, timing of expression, role projection and each other’s boundaries, rather than only judging right and wrong."
        if "relationship_intimacy" in hits:
            return "This question is more of an intimate relationship scenario. In answering, look first at the way of connecting, handling emotions, the need to be seen, and whether the rhythm of being together is aligned."
    if focus == "decision":
        if "decision_timing" in hits or "career_transition" in hits:
            return "This question carries clear pressure of a real decision. In answering, first help the user slow down, recognize the signals of authority, and distinguish real clarity from short-term anxiety."
    if focus == "growth":
        if "growth_pattern" in hits:
            return "This question is more of a self-growth scenario. In answering, first point out repeating patterns, paths of practice and small executable experiments, rather than giving abstract evaluations."
    if focus == "talent":
        if "talent_deep" in hits or "growth_pattern" in hits:
            return "This question is a deep dive into gifts. In answering, the complete structure must be layered together, rather than labeling only by profile or a single gate; focus on outputting gift modules, ways of misuse and verifiable practices."
    return None


def _build_focus_highlights(
    chart: HumanDesignChart,
    focus: str,
    question: str | None,
    depth: str,
) -> tuple[str | None, tuple[SourceReference, ...]]:
    if focus == "overview":
        return None, ()

    candidates: list[HighlightCandidate] = []
    candidates.extend(_build_core_candidates(chart, focus))
    candidates.extend(_build_center_candidates(chart, focus))
    candidates.extend(_build_channel_candidates(chart, focus))
    candidates.extend(_build_gate_candidates(chart, focus))
    if focus == "career":
        candidates.extend(_build_career_synthesis_candidates(chart))

    if not candidates:
        return None, ()

    question_bonus = _question_bonus_map(question or "")
    selected: list[str] = []
    sources: list[SourceReference] = []
    seen: set[str] = set()
    ranked = sorted(
        candidates,
        key=lambda candidate: candidate.priority + question_bonus.get(candidate.source_type, 0),
        reverse=True,
    )
    for candidate in ranked:
        if candidate.key in seen:
            continue
        selected.append(f"- {candidate.label}：{candidate.text}")
        if candidate.source is not None:
            sources.append(candidate.source)
        seen.add(candidate.key)
        if len(selected) >= highlight_limit(depth):
            break
    content = "\n".join(selected) if selected else None
    return content, _unique_sources(tuple(sources))


def _build_core_candidates(chart: HumanDesignChart, focus: str) -> list[HighlightCandidate]:
    priority = SOURCE_PRIORITY[focus]
    candidates: list[HighlightCandidate] = []

    type_card = get_type_card(chart.summary.type.code)
    type_focus = _focus_text(type_card, focus) if type_card else None
    if type_card and type_focus:
        candidates.append(
            HighlightCandidate(
                key=f"type:{chart.summary.type.code}",
                source_type="type",
                label=f"Type {display_type(chart.summary.type.code, chart.summary.type.label)}",
                text=_localize_focus_text(type_focus),
                priority=priority["type"],
                source=_source_from_card("type", type_card),
            )
        )

    authority_card = get_authority_card(chart.summary.authority.code)
    authority_focus = _focus_text(authority_card, focus) if authority_card else None
    if authority_card and authority_focus:
        candidates.append(
            HighlightCandidate(
                key=f"authority:{chart.summary.authority.code}",
                source_type="authority",
                label=f"Authority {display_authority(chart.summary.authority.code, chart.summary.authority.label)}",
                text=_localize_focus_text(authority_focus),
                priority=priority["authority"],
                source=_source_from_card("authority", authority_card),
            )
        )

    profile_card = get_profile_card(chart.summary.profile.code)
    profile_focus = _focus_text(profile_card, focus) if profile_card else None
    if profile_card and profile_focus:
        candidates.append(
            HighlightCandidate(
                key=f"profile:{chart.summary.profile.code}",
                source_type="profile",
                label=f"Profile {display_profile(chart.summary.profile.code, chart.summary.profile.label)}",
                text=_localize_focus_text(profile_focus),
                priority=priority["profile"],
                source=_source_from_card("profile", profile_card),
            )
        )

    definition_card = get_definition_card(chart.summary.definition.code)
    definition_focus = _focus_text(definition_card, focus) if definition_card else None
    if definition_card and definition_focus:
        candidates.append(
            HighlightCandidate(
                key=f"definition:{chart.summary.definition.code}",
                source_type="definition",
                label=f"Definition {display_definition(chart.summary.definition.code, chart.summary.definition.label)}",
                text=_localize_focus_text(definition_focus),
                priority=priority["definition"],
                source=_source_from_card("definition", definition_card),
            )
        )
    return candidates


def _build_career_synthesis_candidates(chart: HumanDesignChart) -> list[HighlightCandidate]:
    candidates: list[HighlightCandidate] = []
    type_card = get_type_card(chart.summary.type.code)
    if type_card is not None:
        type_label = display_type(chart.summary.type.code, chart.summary.type.label)
        if "projector" in chart.summary.type.code:
            type_text = (
                f"{type_label} ’s working strength is not pushing hard, but, in fields where you are correctly seen, correctly invited and correctly recognized,"
                " turning insight, calibration and understanding of systems into influence. First screen out opportunities that need you to push through long-term, then talk about roles, products and business models."
            )
        elif "generator" in chart.summary.type.code:
            type_text = (
                f"{type_label} ’s working strength is not pushing hard, but going continually deeper into what the body truly responds to."
                " First use response to screen out false opportunities, then talk about roles, products and business models."
            )
        elif chart.summary.type.code == "manifestor":
            type_text = (
                f"{type_label} ’s working strength lies in initiating and starting, but in your career you still need to tell which impulses are worth informing about, carrying through and taking responsibility for."
                " Do not turn every short-term impulse into a long-term identity."
            )
        else:
            type_text = (
                f"{type_label} ’s working strength comes from the right environment and reading cycles. In choosing a career, first see whether the field is aligned,"
                " then decide whether to commit to a specific role."
            )
        candidates.append(
            HighlightCandidate(
                key=f"career-type:{chart.summary.type.code}",
                source_type="type",
                label="How you power your career",
                text=type_text,
                priority=132,
                source=_source_from_card("type", type_card),
            )
        )

    authority_card = get_authority_card(chart.summary.authority.code)
    if authority_card is not None:
        candidates.append(
            HighlightCandidate(
                key=f"career-authority:{chart.summary.authority.code}",
                source_type="authority",
                label="The valve of career decisions",
                text=(
                    f"{display_authority(chart.summary.authority.code, chart.summary.authority.label)}  needs to take part in work, collaborations,"
                    " fees and long-term commitments. Do not just use the mind to list pros and cons; break the question into real options your authority can confirm."
                ),
                priority=131,
                source=_source_from_card("authority", authority_card),
            )
        )

    if _has_channel(chart, "02-14"):
        channel_card = get_channel_card("02-14")
        if channel_card is not None:
            candidates.append(
                HighlightCandidate(
                    key="career-channel:02-14",
                    source_type="channel",
                    label="Career main axis 02-14",
                    text=(
                        "02-14 is not simply a busy channel, but a channel of direction and resource investment."
                        " Earning money means building assets around the main course; it does not suit scattering life force across a pile of short-term demands."
                    ),
                    priority=130,
                    source=_source_from_card("channel", channel_card),
                )
            )

    profile_card = get_profile_card(chart.summary.profile.code)
    if profile_card is not None:
        candidates.append(
            HighlightCandidate(
                key=f"career-profile:{chart.summary.profile.code}",
                source_type="profile",
                label="Market entry point",
                text=(
                    f"{display_profile(chart.summary.profile.code, chart.summary.profile.label)}  is better suited to ripening abilities in solitude first,"
                    " then entering the market through networks of trust, referrals from acquaintances and work that is seen."
                ),
                priority=129,
                source=_source_from_card("profile", profile_card),
            )
        )

    if _center_is_open(chart, "heart"):
        center_card = get_center_card("heart")
        if center_card is not None:
            candidates.append(
                HighlightCandidate(
                    key="career-center:heart-open",
                    source_type="center",
                    label="Money-making misjudgment points",
                    text=(
                        "An open Will Center easily ties income tightly to self-worth, showing up as taking lots of low-priced work, over-committing,"
                        " and proving yourself through results. In career pricing, hold your boundaries first, then talk about growth."
                    ),
                    priority=124,
                    source=_source_from_card("center", center_card),
                )
            )

    if _center_is_open(chart, "throat"):
        center_card = get_center_card("throat")
        if center_card is not None:
            candidates.append(
                HighlightCandidate(
                    key="career-center:throat-open",
                    source_type="center",
                    label="Expression strategy",
                    text=(
                        "An open Throat Center is not suited to surviving long-term by grabbing exposure. The steadier path is letting work, case studies, methodology and results speak for you,"
                        " turning expression into a reusable asset."
                    ),
                    priority=123,
                    source=_source_from_card("center", center_card),
                )
            )

    if _has_gate(chart, 29):
        gate_card = get_gate_card(29)
        if gate_card is not None:
            candidates.append(
                HighlightCandidate(
                    key="career-gate:29",
                    source_type="gate",
                    label="Commitment risk",
                    text=(
                        "Gate 29 makes it very easy for you to go all the way once you say yes. What you most need to guard against in your career is not a lack of effort,"
                        " but succeeding at the wrong clients, the wrong projects and the wrong identity too."
                    ),
                    priority=122,
                    source=_source_from_card("gate", gate_card),
                )
            )

    return candidates


def _build_center_candidates(chart: HumanDesignChart, focus: str) -> list[HighlightCandidate]:
    priorities = CENTER_PRIORITY.get(focus, ())
    base_priority = SOURCE_PRIORITY[focus]["center"]
    candidates: list[HighlightCandidate] = []
    for rank, center_code in enumerate(priorities):
        center_state = next((center for center in chart.centers if center.code == center_code), None)
        if center_state is None:
            continue
        center_card = get_center_card(center_code)
        center_focus = _focus_text(center_card, focus) if center_card else None
        if center_card is None or not center_focus:
            continue
        state_label = "Defined" if center_state.defined else "Open"
        candidates.append(
            HighlightCandidate(
                key=f"center:{center_code}",
                source_type="center",
                label=f"{normalize_center_title(center_card.title)}（{state_label}）",
                text=_localize_focus_text(center_focus),
                priority=base_priority - rank,
                source=_source_from_card("center", center_card),
            )
        )
    return candidates


def _build_channel_candidates(chart: HumanDesignChart, focus: str) -> list[HighlightCandidate]:
    priority = SOURCE_PRIORITY[focus]["channel"]
    candidates: list[HighlightCandidate] = []
    for rank, channel in enumerate(chart.channels):
        card = get_channel_card(channel.code)
        channel_focus = _focus_text(card, focus) if card else None
        if card is None or not channel_focus:
            continue
        candidates.append(
            HighlightCandidate(
                key=f"channel:{channel.code}",
                source_type="channel",
                label=f"Channel {channel.code}",
                text=_localize_focus_text(channel_focus),
                priority=priority - rank,
                source=_source_from_card("channel", card),
            )
        )
    return candidates


def _build_gate_candidates(chart: HumanDesignChart, focus: str) -> list[HighlightCandidate]:
    priority = SOURCE_PRIORITY[focus]["gate"]
    candidates: list[HighlightCandidate] = []
    for rank, gate in enumerate(chart.activated_gates):
        card = get_gate_card(gate.gate)
        gate_focus = _focus_text(card, focus) if card else None
        if card is None or not gate_focus:
            continue
        candidates.append(
            HighlightCandidate(
                key=f"gate:{gate.gate}",
                source_type="gate",
                label=f"{gate.gate}  gate",
                text=_localize_focus_text(gate_focus),
                priority=priority - rank,
                source=_source_from_card("gate", card),
            )
        )
    return candidates


def _question_bonus_map(question: str) -> dict[str, int]:
    if not question:
        return {}
    bonus = {
        "type": 0,
        "authority": 0,
        "profile": 0,
        "definition": 0,
        "center": 0,
        "channel": 0,
        "gate": 0,
    }
    if any(token in question for token in QUESTION_PATTERNS["career_transition"]):
        bonus["authority"] += 6
        bonus["channel"] += 5
        bonus["definition"] += 4
    if any(token in question for token in QUESTION_PATTERNS["career_money"]):
        bonus["gate"] += 7
        bonus["channel"] += 6
        bonus["authority"] += 5
    if any(token in question for token in QUESTION_PATTERNS["career_direction"]):
        bonus["channel"] += 8
        bonus["authority"] += 5
        bonus["profile"] += 3
    if any(token in question for token in QUESTION_PATTERNS["career_team"]):
        bonus["type"] += 4
        bonus["center"] += 5
        bonus["channel"] += 4
    if any(token in question for token in QUESTION_PATTERNS["relationship_intimacy"]):
        bonus["center"] += 6
        bonus["authority"] += 4
        bonus["profile"] += 4
    if any(token in question for token in QUESTION_PATTERNS["relationship_boundary"]):
        bonus["center"] += 7
        bonus["gate"] += 4
    if any(token in question for token in QUESTION_PATTERNS["decision_timing"]):
        bonus["authority"] += 8
        bonus["definition"] += 4
        bonus["gate"] += 3
    if any(token in question for token in QUESTION_PATTERNS["growth_pattern"]):
        bonus["profile"] += 6
        bonus["center"] += 5
        bonus["gate"] += 4
    if any(token in question for token in QUESTION_PATTERNS["talent_deep"]):
        bonus["channel"] += 10
        bonus["gate"] += 8
        bonus["authority"] += 5
        bonus["profile"] += 4
    return bonus


def _has_channel(chart: HumanDesignChart, code: str) -> bool:
    return any(channel.code == code for channel in chart.channels)


def _has_gate(chart: HumanDesignChart, gate: int) -> bool:
    return any(item.gate == gate for item in chart.activated_gates)


def _center_is_open(chart: HumanDesignChart, code: str) -> bool:
    return any(center.code == code and not center.defined for center in chart.centers)


def _focus_text(card, focus: str) -> str | None:
    if card is None:
        return None
    if card.focus.get(focus):
        return card.focus[focus]
    if focus == "talent":
        return card.focus.get("growth") or card.focus.get("career")
    return None


def _localize_focus_text(text: str) -> str:
    replacements = {
        "Manifesting Generator": "Manifesting Generator",
        "Pure Generator": "Pure Generator",
        "Energy Projector": "Projector",
        "Classic Projector": "Projector",
        "Mental Projector": "Projector",
        "Manifestor": "Manifestor",
        "Reflector": "Reflector",
        "Ego Projected": "Ego Authority",
        "Ego Manifested": "Ego Authority",
        "Self Projected": "Self-Projected Authority",
        "Solar Plexus": "Emotional Authority",
        "Sacral": "Sacral Authority",
        "Splenic": "Intuitive Authority",
        "Lunar": "Lunar Cycle Authority",
        "Outer Authority": "Outer Authority",
        "Profile": "Profile",
        "signature": "Signature theme",
        "not-self": "Not-Self theme",
    }
    localized = text
    for source, target in replacements.items():
        localized = localized.replace(source, target)
    return localized


def _source_from_card(kind: str, card) -> SourceReference | None:
    if card is None:
        return None
    return to_source_reference(kind, card)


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


def _render_source_line(sources: tuple[SourceReference, ...]) -> str:
    items = [
        f"[{source.kind}:{source.code}]({source.path})"
        for source in sources
    ]
    return "Source: " + "；".join(items)
