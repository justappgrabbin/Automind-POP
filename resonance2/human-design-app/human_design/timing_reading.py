from __future__ import annotations

from datetime import UTC, datetime

from .labels import display_authority, display_type, normalize_center_title
from .knowledge import (
    get_authority_card,
    get_center_card,
    get_channel_card,
    get_gate_card,
    to_source_reference,
)
from .schema import ReadingSection, SourceReference, TimingAnalysisResult, TimingReading


def generate_timing_reading(timing: TimingAnalysisResult) -> TimingReading:
    natal = timing.natal_chart
    authority_label = display_authority(natal.summary.authority.code, natal.summary.authority.label)
    type_label = display_type(natal.summary.type.code, natal.summary.type.label)
    headline = (
        f"{timing.timing_label} | {authority_label} "
        f"{type_label} Current Timing Reading"
    )
    quick_facts = (
        f"Current point in time: {timing.transit_datetime_local}",
        f"Your Authority: {authority_label}",
        f"Anchoring centers: {_format_center_codes(timing.anchored_defined_centers) or 'None'}",
        f"Open centers amplified by current timing: {_format_center_codes(timing.pressured_open_centers) or 'None'}",
        f"Current new channels: {_format_codes(timing.channels.transit_only) or 'None'}",
        f"Current new gates: {_format_ints(timing.gates.transit_only[:6]) or 'None'}",
        *tuple(f"Input precision notes: {warning}" for warning in natal.input.warnings),
    )
    sections = (
        _atmosphere_section(timing),
        _pressure_section(timing),
        _decision_section(timing),
        _practice_section(timing),
    )
    suggested_questions = (
        "What should I most move forward with during this phase, and what should I most avoid forcing out of anxiety?",
        "If I have a real-world decision to make now, how can I distinguish the pressure of current timing from my own genuine Authority?",
        "What is one recurring signal most worth observing over the next 7 days?",
    )
    return TimingReading(
        generated_at_utc=datetime.now(UTC).isoformat(),
        headline=headline,
        quick_facts=quick_facts,
        sections=sections,
        suggested_questions=suggested_questions,
        timing=timing,
    )


def render_timing_reading_markdown(reading: TimingReading) -> str:
    lines: list[str] = []
    lines.append("# Human Design Timing Reading")
    lines.append("")
    lines.append(reading.headline)
    lines.append("")
    lines.append("## Quick Summary")
    for fact in reading.quick_facts:
        lines.append(f"- {fact}")

    for section in reading.sections:
        lines.append("")
        lines.append(f"## {section.title}")
        lines.append(section.summary)
        if section.bullets:
            lines.append("")
            for bullet in section.bullets:
                lines.append(f"- {bullet}")

    lines.append("")
    lines.append("## Suggested follow-up questions")
    for question in reading.suggested_questions:
        lines.append(f"- {question}")
    return "\n".join(lines).strip() + "\n"


def _atmosphere_section(timing: TimingAnalysisResult) -> ReadingSection:
    summary = (
        f"This  `{timing.timing_label}`  point in time is more like a layer of short-term weather. It will not change your underlying configuration,"
        "but it will amplify certain centers, channels, and gates, giving certain issues a greater presence during this period."
    )
    bullets = (
        (
            f"Anchoring centers: {_format_center_codes(timing.anchored_defined_centers)}. These themes are both your long-term areas of stability and places where you can still stand firm now."
            if timing.anchored_defined_centers
            else "Anchoring centers: there are currently no additionally reinforced defined centers, so this timing is more like changing weather than weather that amplifies stability."
        ),
        (
            "Current new channels: "
            + "；".join(_channel_bullet(code) for code in timing.channels.transit_only[:3])
            if timing.channels.transit_only
            else "Current new channels: there are no particularly prominent temporary channel themes; this timing is more characterized by fluctuations at the gate and center levels."
        ),
        (
            f"Current new gates: {_format_ints(timing.gates.transit_only[:6])}. These short-term themes are more likely to become triggers over the next few days."
            if timing.gates.transit_only
            else "Current new gates: this period overlaps more strongly with your natal themes, so short-term noise is relatively less pronounced."
        ),
    )
    return ReadingSection(
        key="current-atmosphere",
        title="Current climate",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                *tuple(_center_source(code) for code in timing.anchored_defined_centers[:2]),
                *tuple(_channel_source(code) for code in timing.channels.transit_only[:2]),
                *tuple(_gate_source(code) for code in timing.gates.transit_only[:2]),
            )
        ),
    )


def _pressure_section(timing: TimingAnalysisResult) -> ReadingSection:
    summary = (
        "What truly deserves attention is not “whether today is suitable for doing things,” but which areas that are not normally stable points of exertion for you"
        " are currently being amplified temporarily by external timing."
    )
    bullets = (
        (
            "Amplified open centers: "
            + "；".join(_pressured_center_bullet(code) for code in timing.pressured_open_centers[:3])
            if timing.pressured_open_centers
            else "Amplified open centers: there is currently no particularly prominent external center pressure; this phase is more suited to moving forward through your own stable structure."
        ),
        (
            f"Shared gates: {_format_ints(timing.gates.shared[:6])}. These themes make you feel that “this issue has been particularly familiar lately,” because it is already in your chart."
            if timing.gates.shared
            else "Shared gates: there is currently not much overlap with your natal chart, so it is especially important to distinguish short-term weather from your long-term direction."
        ),
        "When you suddenly want to speed up, prove yourself, commit, or have a stronger emotional reaction, first ask: is this really my long-term rhythm, or is the current weather amplifying me?",
    )
    return ReadingSection(
        key="pressure-points",
        title="Pressure and points of amplification",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                *tuple(_center_source(code) for code in timing.pressured_open_centers[:3]),
                *tuple(_gate_source(code) for code in timing.gates.shared[:2]),
            )
        ),
    )


def _decision_section(timing: TimingAnalysisResult) -> ReadingSection:
    authority_label = display_authority(
        timing.natal_chart.summary.authority.code,
        timing.natal_chart.summary.authority.label,
    )
    authority_card = get_authority_card(timing.natal_chart.summary.authority.code)
    authority_summary = (
        authority_card.summary
        if authority_card is not None
        else "Current decisions must still return to your bodily Authority, not to external rhythms."
    )
    summary = (
        "The value of timing is not to reach conclusions for you, but to remind you what may disturb your judgment in this phase and what may help you return to your own Authority."
    )
    bullets = (
        f"Your primary decision-making method is still “{authority_label}」。{authority_summary}",
        (
            f"If the strongest recent pressure is “{_format_center_codes(timing.pressured_open_centers[:1])}”, take particular care when making major decisions not to be pushed along by momentary emotions or the rhythm of the environment."
            if timing.pressured_open_centers
            else "External center pressure is currently not particularly heavy, so it is more appropriate to return your attention to your own original decision-making rhythm."
        ),
        (
            f"If the short term brings in a new channel  {timing.channels.transit_only[0]}, over the next few days you are more likely to feel that “this matter must be dealt with” on this theme. First distinguish whether this is a timing reminder or whether you genuinely need to decide now."
            if timing.channels.transit_only
            else "If there is no obvious temporary channel drive, do not force a result merely to create a sense of certainty."
        ),
    )
    return ReadingSection(
        key="decision-window",
        title="Decision window",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                _authority_source(timing.natal_chart.summary.authority.code),
                *tuple(_center_source(code) for code in timing.pressured_open_centers[:1]),
                *tuple(_channel_source(code) for code in timing.channels.transit_only[:1]),
            )
        ),
    )


def _practice_section(timing: TimingAnalysisResult) -> ReadingSection:
    summary = (
        "What is most valuable in this phase is not “seizing every opportunity,” but conducting several experiments small enough to verify your sense of timing."
    )
    bullets = (
        "Break the most important decisions over the next 7 days into two steps: first record your initial reaction, then wait for your Authority to genuinely confirm.",
        (
            f"If “{_format_center_codes(timing.pressured_open_centers[:1])}” is amplified, do not immediately explain, commit, or reverse course when you encounter strong fluctuations; first let the wave pass."
            if timing.pressured_open_centers
            else "If there is currently no obvious external amplification of centers, it is more appropriate to test steady advancement than to change direction frequently."
        ),
        (
            f"Treat the new gate  {timing.gates.transit_only[0]}  as a point of observation: over the next few days, how will its related theme recur in work, relationships, or emotions?"
            if timing.gates.transit_only
            else "Record the most frequently recurring real-life situations lately, distinguishing whether they are a long-term issue or short-term weather."
        ),
    )
    return ReadingSection(
        key="timing-practice",
        title="Phase-specific practices",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                _authority_source(timing.natal_chart.summary.authority.code),
                *tuple(_center_source(code) for code in timing.pressured_open_centers[:1]),
                *tuple(_gate_source(code) for code in timing.gates.transit_only[:1]),
            )
        ),
    )


def _channel_bullet(code: str) -> str:
    card = get_channel_card(code)
    if card is not None and card.summary:
        return f"{code} {card.summary}"
    return code


def _pressured_center_bullet(code: str) -> str:
    card = get_center_card(code)
    if card is None:
        return code
    return f"{normalize_center_title(card.title)}：{card.undefined}"


def _authority_source(code: str) -> SourceReference | None:
    card = get_authority_card(code)
    return to_source_reference("authority", card) if card is not None else None


def _center_source(code: str) -> SourceReference | None:
    card = get_center_card(code)
    return to_source_reference("center", card) if card is not None else None


def _channel_source(code: str) -> SourceReference | None:
    card = get_channel_card(code)
    return to_source_reference("channel", card) if card is not None else None


def _gate_source(code: int) -> SourceReference | None:
    card = get_gate_card(code)
    return to_source_reference("gate", card) if card is not None else None


def _center_label(code: str | None) -> str:
    if code is None:
        return "This center"
    card = get_center_card(code)
    return normalize_center_title(card.title) if card is not None else code


def _format_codes(values) -> str:
    return "、".join(values)


def _format_ints(values) -> str:
    return "、".join(str(value) for value in values)


def _format_center_codes(values) -> str:
    return "、".join(_center_label(value) for value in values)


def _unique_sources(sources: tuple[SourceReference | None, ...]) -> tuple[SourceReference, ...]:
    seen: set[tuple[str, str, str]] = set()
    unique: list[SourceReference] = []
    for source in sources:
        if source is None:
            continue
        key = (source.kind, source.code, source.path)
        if key in seen:
            continue
        seen.add(key)
        unique.append(source)
    return tuple(unique)
