from __future__ import annotations

import re
from datetime import UTC, datetime

from .knowledge import (
    AUTHORITY_GUIDES,
    CENTER_GUIDES,
    CHANNEL_TYPE_GUIDES,
    CIRCUIT_GROUP_GUIDES,
    DEFINITION_GUIDES,
    get_authority_card,
    get_channel_card,
    get_center_card,
    get_definition_card,
    get_gate_card,
    get_profile_card,
    get_type_card,
    LINE_GUIDES,
    PLANET_GUIDES,
    PROFILE_GUIDES,
    TYPE_GUIDES,
    VARIABLE_ORIENTATION_GUIDES,
    to_source_reference,
)
from .glossary import (
    display_circuit_group,
    display_channel_type,
    display_imprint,
    display_planet,
    display_variables,
    scrub_technical_terms,
)
from .labels import (
    display_authority,
    display_channel_label,
    display_definition,
    display_gate_theme,
    display_incarnation_cross,
    display_not_self,
    display_profile,
    display_signature,
    display_strategy,
    display_type,
    normalize_center_title,
)
from .schema import HumanDesignChart, HumanDesignReading, ReadingSection, SourceReference

PRECISION_LABELS = {
    "explicit-offset": "The birth time carries its own exact time zone offset",
    "timezone-name": "An explicitly specified time zone was used",
    "city-resolved": "The time zone was resolved from the birth city",
    "assumed-utc": "No time zone was provided, treated as Universal Time",
}

# 手写优质卡片的确定性识别：命中模板指纹或含英文的填空版卡片不进入用户文本。
_TEMPLATE_FINGERPRINT_RES = tuple(
    re.compile(pattern)
    for pattern in (
        r"把与「?.+?」?相关的体验持续带进你的生命结构",
        r"When this energy operates maturely",
        r"forms a stable contribution",
        r"如果.{0,6}gets pulled off course by anxiety or outside pressure",
        r"gets lived out as over-reaction or repeated inner friction",
    )
)
_ENGLISH_RE = re.compile(r"[A-Za-z]{3,}")


def _clean_card_text(text: str) -> str:
    """Only hand-written high-quality copy is let through: if a template fingerprint or a hit from the excluded list appears, the whole sentence is dropped (better nothing than poor)."""
    candidate = (text or "").strip()
    if not candidate:
        return ""
    if _ENGLISH_RE.search(candidate):
        return ""
    if any(regex.search(candidate) for regex in _TEMPLATE_FINGERPRINT_RES):
        return ""
    return candidate


def generate_reading(chart: HumanDesignChart) -> HumanDesignReading:
    type_label = display_type(chart.summary.type.code, chart.summary.type.label)
    strategy_label = display_strategy(chart.summary.strategy.code, chart.summary.strategy.label)
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    profile_label = display_profile(chart.summary.profile.code, chart.summary.profile.label)
    definition_label = display_definition(chart.summary.definition.code, chart.summary.definition.label)
    precision_facts = (
        f"Input precision: {scrub_technical_terms(PRECISION_LABELS.get(chart.input.source_precision, 'see the entered information'))}",
        *tuple(f"Precision notes: {scrub_technical_terms(warning)}" for warning in chart.input.warnings),
    )
    sections = (
        _core_section(chart),
        _decision_section(chart),
        _profile_definition_section(chart),
        _cross_and_variables_section(chart),
        _centers_section(chart),
        _channels_section(chart),
        _gates_section(chart),
        _gates_full_section(chart),
        _integration_section(chart),
    )
    headline = (
        f"{profile_label} | "
        f"{authority_label} {type_label}"
    )
    quick_facts = (
        f"Type: {type_label}",
        f"Strategy: {strategy_label}",
        f"Authority: {authority_label}",
        f"Profile: {profile_label}",
        f"Definition: {definition_label}",
        f"Incarnation cross: {display_incarnation_cross(chart.summary.incarnation_cross.code, chart.summary.incarnation_cross.label)}",
        *precision_facts,
    )
    suggested_questions = (
        "When I made major decisions recently, did I first return to my own authority, rather than rushing to find a standard answer?",
        "Which center or channel theme pulls on me most often, and how exactly does it show up in work and relationships?",
        "If I want to really live out this chart, what one behavioral adjustment is most worth experimenting with over the next 30 days?",
    )
    return HumanDesignReading(
        generated_at_utc=datetime.now(UTC).isoformat(),
        headline=headline,
        quick_facts=quick_facts,
        sections=sections,
        suggested_questions=suggested_questions,
        chart=chart,
    )


def render_reading_markdown(reading: HumanDesignReading) -> str:
    lines: list[str] = []
    lines.append("# Complete Human Design Reading")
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


def _core_section(chart: HumanDesignChart) -> ReadingSection:
    type_label = display_type(chart.summary.type.code, chart.summary.type.label)
    profile_label = display_profile(chart.summary.profile.code, chart.summary.profile.label)
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    signature_label = display_signature(chart.summary.signature.code, chart.summary.signature.label)
    not_self_label = display_not_self(chart.summary.not_self_theme.code, chart.summary.not_self_theme.label)
    type_card = get_type_card(chart.summary.type.code)
    type_guide = TYPE_GUIDES.get(chart.summary.type.code, {})
    summary_text = type_card.summary if type_card and type_card.summary else type_guide.get(
        "summary",
        "The emphasis of this chart is to respect the way your energy operates first, and only then talk about efficiency and results.",
    )
    gifts = type_card.gifts if type_card and type_card.gifts else type_guide.get("gifts", ())
    shadows = (
        type_card.shadows if type_card and type_card.shadows else type_guide.get("shadows", ())
    )
    summary = (
        f"Your basic configuration is “{type_label} + {profile_label} + "
        f"{authority_label}」。"
        f"{summary_text}"
    )
    bullets = (
        *gifts,
        *shadows,
        f"Your signature theme is “{signature_label}”, and when out of alignment you more easily fall into “{not_self_label}」。",
    )
    return ReadingSection(
        key="core",
        title="Core identity",
        summary=summary,
        bullets=tuple(bullets),
        sources=_unique_sources(
            (
                _source_from_card("type", type_card),
            )
        ),
    )


def _decision_section(chart: HumanDesignChart) -> ReadingSection:
    strategy_label = display_strategy(chart.summary.strategy.code, chart.summary.strategy.label)
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    not_self_label = display_not_self(chart.summary.not_self_theme.code, chart.summary.not_self_theme.label)
    authority_card = get_authority_card(chart.summary.authority.code)
    authority = (
        authority_card.summary
        if authority_card and authority_card.summary
        else AUTHORITY_GUIDES.get(
            chart.summary.authority.code,
            "Your way of deciding should return as much as possible to the body and the real present moment, rather than relying only on mental reasoning.",
        )
    )
    summary = (
        f"In action, your strategy is “{strategy_label}”; in decisions, your authority is “{authority_label}」。"
        "Strategy decides how you enter opportunities; authority decides how you choose within them."
    )
    bullets = (
        authority,
        f"If you skip the step of “{strategy_label}”, you often run into  {not_self_label}。",
        "Real stability is not about being faster but about being more aligned. Let a real signal appear in the body, emotions or expression first, then move forward.",
    )
    return ReadingSection(
        key="decision",
        title="Decision-making and ways of acting",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                _source_from_card("authority", authority_card),
            )
        ),
    )


def _profile_definition_section(chart: HumanDesignChart) -> ReadingSection:
    profile_label = display_profile(chart.summary.profile.code, chart.summary.profile.label)
    definition_label = display_definition(chart.summary.definition.code, chart.summary.definition.label)
    profile_card = get_profile_card(chart.summary.profile.code)
    profile = (
        profile_card.summary
        if profile_card and profile_card.summary
        else PROFILE_GUIDES.get(
            chart.summary.profile.code,
            "Your profile shows that in life you have both expressions of gifts and paths of growth you must walk yourself.",
        )
    )
    definition_card = get_definition_card(chart.summary.definition.code)
    definition = (
        definition_card.summary
        if definition_card and definition_card.summary
        else DEFINITION_GUIDES.get(
            chart.summary.definition.code,
            "Your definition decides whether you lean more toward internal integration, or need relationships and environments more to help you connect.",
        )
    )
    summary = (
        f"Profile “{profile_label}” speaks more about how your learning, relationships and role unfold;"
        f" Definition “{definition_label}” speaks about how your internal system is wired."
    )
    bullets = (
        profile,
        definition,
        "Looking at these two dimensions together, you will see more clearly whether you form clarity by digesting alone, or need people present, relational echo and the flow of fields more.",
    )
    return ReadingSection(
        key="profile-definition",
        title="Role path and inner wiring",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                _source_from_card("profile", profile_card),
                _source_from_card("definition", definition_card),
            )
        ),
    )


def _cross_and_variables_section(chart: HumanDesignChart) -> ReadingSection:
    p_sun = _find_activation(chart, "personality", "sun")
    p_earth = _find_activation(chart, "personality", "earth")
    d_sun = _find_activation(chart, "design", "sun")
    d_earth = _find_activation(chart, "design", "earth")
    cross_label = display_incarnation_cross(
        chart.summary.incarnation_cross.code, chart.summary.incarnation_cross.label
    )
    summary = (
        f"Your life’s main axis (incarnation cross) is “{cross_label}」。"
        "It is not a job title, but a theme you will meet again and again throughout life, and also contribute again and again."
    )
    bullets = (
        f"Personality (conscious layer) Sun/Earth fall in Gates  {p_sun.gate}  and  {p_earth.gate} , describing your more visible drive and balance point.",
        f"Design (body layer) Sun/Earth fall in Gates  {d_sun.gate}  and  {d_earth.gate} , describing a more underlying, bodily drive that the mind is not always aware of.",
        *display_variables(chart.variables),
        _describe_variable_orientations(chart.variables.orientation.label),
        "Just take a look at this subsection; no need to treat it as a rule: it describes tendencies that make things easier for you, not a checklist you must follow.",
    )
    return ReadingSection(
        key="cross-variables",
        title="Life’s main axis and fine-tuning how you operate",
        summary=summary,
        bullets=bullets,
    )


def _centers_section(chart: HumanDesignChart) -> ReadingSection:
    defined = [center for center in chart.centers if center.defined]
    undefined = [center for center in chart.centers if not center.defined]
    summary = (
        f"You have  {len(defined)}  defined centers and {len(undefined)}  open centers."
        "Defined centers are your relatively stable ways of exerting force; open centers are where you most easily amplify the outside, and also where you have the most room to learn."
    )
    bullets: list[str] = []
    sources: list[SourceReference | None] = []
    for center in chart.centers:
        center_card = get_center_card(center.code)
        guide = CENTER_GUIDES.get(center.code)
        if not guide and not center_card:
            continue
        state = "Defined" if center.defined else "Open"
        if center_card:
            label = normalize_center_title(center_card.title)
            explanation = center_card.defined if center.defined else center_card.undefined
        else:
            label = normalize_center_title(guide["label"])
            explanation = guide["defined"] if center.defined else guide["undefined"]
        bullets.append(f"{label}：{state}。{explanation}")
        sources.append(_source_from_card("center", center_card))
    return ReadingSection(
        key="centers",
        title="The Nine Centers",
        summary=summary,
        bullets=tuple(bullets),
        sources=_unique_sources(tuple(sources)),
    )


def _channels_section(chart: HumanDesignChart) -> ReadingSection:
    summary = (
        f"You currently have  {len(chart.channels)}  defined channels. Channels represent fixed circuits: they turn the flow of energy between two centers into a steadier way of expressing."
    )
    channel_cards = [get_channel_card(channel.code) for channel in chart.channels]
    bullets = tuple(
        _describe_channel(channel, channel_card)
        for channel, channel_card in zip(chart.channels, channel_cards, strict=True)
    ) or (
        "This chart currently has no defined channels, meaning many of your experiences depend more on specific environments and interactions to be activated.",
    )
    return ReadingSection(
        key="channels",
        title="Channel themes",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            tuple(_source_from_card("channel", channel_card) for channel_card in channel_cards)
        ),
    )


GATE_PRIORITY = (2, 14, 63, 64, 5, 35, 13, 17, 27, 28, 29, 34, 60, 61)


def _cross_axis_gate_numbers(chart: HumanDesignChart) -> list[int]:
    numbers: list[int] = []
    for imprint, planet in (("personality", "sun"), ("personality", "earth"), ("design", "sun"), ("design", "earth")):
        bucket = chart.personality if imprint == "personality" else chart.design
        for activation in bucket.activations:
            if activation.planet_code == planet:
                numbers.append(activation.gate)
                break
    return numbers


def _prioritized_gates(chart: HumanDesignChart) -> list:
    """Sort activated gates by main axis + gift priority (reusing deep_synthesis’s priority table)."""
    by_number = {gate.gate: gate for gate in chart.activated_gates}
    ordered = []
    for num in (*_cross_axis_gate_numbers(chart), *GATE_PRIORITY):
        gate = by_number.get(num)
        if gate is not None and gate not in ordered:
            ordered.append(gate)
    for gate in chart.activated_gates:
        if gate not in ordered:
            ordered.append(gate)
    return ordered


def _gates_section(chart: HumanDesignChart) -> ReadingSection:
    top_gates = _prioritized_gates(chart)[:6]
    summary = (
        f"You currently have  {len(chart.activated_gates)}  activated gates."
        "First look at the few most related to your main line below; the rest are collected in the complete list further down, to expand when you want to look closely."
    )
    gate_cards = [get_gate_card(gate.gate) for gate in top_gates]
    bullets = tuple(
        _describe_gate(gate, gate_card)
        for gate, gate_card in zip(top_gates, gate_cards, strict=True)
    )
    return ReadingSection(
        key="gates",
        title="Key gates",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(tuple(_source_from_card("gate", gate_card) for gate_card in gate_cards)),
    )


def _gates_full_section(chart: HumanDesignChart) -> ReadingSection:
    bullets = tuple(
        f"{gate.gate}  gate · {display_gate_theme(gate.gate) or 'theme: see the professional information'} (located in {_center_label(gate.center)}）"
        for gate in _prioritized_gates(chart)
    )
    return ReadingSection(
        key="gates-full",
        title="Complete gate list",
        summary="These are all your activated gates, each given only by name, for checking when you want to look closely.",
        bullets=bullets,
    )


def _integration_section(chart: HumanDesignChart) -> ReadingSection:
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    strategy_label = display_strategy(chart.summary.strategy.code, chart.summary.strategy.label)
    defined_centers = [_center_label(center.code) for center in chart.centers if center.defined]
    type_card = get_type_card(chart.summary.type.code)
    authority_card = get_authority_card(chart.summary.authority.code)
    summary = (
        "Having read this chart, the most useful thing is not to remember the terms, but to put the two or three most key mechanisms into daily observation."
        "The answer is not in the chart; it is in how you observe yourself next."
    )
    bullets = (
        f"Start practicing with “{authority_label}”: for the next two weeks, delay every important decision until your authority truly responds.",
        f"Then practice with “{strategy_label}”: observe when you enter things by following your strategy, and when you push hard against your own way.",
        f"Finally keep your eye on the most key structures: the currently defined centers  {', '.join(defined_centers) or 'None'}, and the channels  {', '.join(channel.code for channel in chart.channels) or 'None'}。",
    )
    return ReadingSection(
        key="integration",
        title="30-day integration suggestions",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                _source_from_card("type", type_card),
                _source_from_card("authority", authority_card),
            )
        ),
    )


def _describe_channel(channel, card=None) -> str:
    if card is None:
        card = get_channel_card(channel.code)
    channel_type = CHANNEL_TYPE_GUIDES.get(channel.channel_type.code, "")
    circuit_group = CIRCUIT_GROUP_GUIDES.get(channel.circuit_group.code, "")
    center_names = "  and  ".join(_center_label(code) for code in channel.centers)
    details = ""
    if card:
        detail_parts = [
            _clean_card_text(card.summary),
            *(_clean_card_text(item) for item in _limit_bullets(card.gifts, 2)),
            *(_clean_card_text(item) for item in _limit_bullets(card.shadows, 1)),
        ]
        details = " ".join(part for part in detail_parts if part).strip()
    channel_name = display_channel_label(channel.code) or f"{channel.code} Channel"
    return (
        f"{channel.code}「{channel_name}”: connects {center_names}，"
        f" belongs to {display_circuit_group(channel.circuit_group.code)} {display_channel_type(channel.channel_type.code)} channel."
        f"{channel_type} {circuit_group}"
        f"{(' ' + details) if details else ''}"
    ).strip()


def _describe_gate(gate, card=None) -> str:
    if card is None:
        card = get_gate_card(gate.gate)
    planet_bits = []
    for activation in gate.activations[:2]:
        planet_meaning = PLANET_GUIDES.get(
            activation.planet_code, "This planet brings that theme into your life experience."
        )
        line_guide = LINE_GUIDES.get(activation.line, "")
        planet_bits.append(
            f"{display_imprint(activation.imprint, short=True)}·{display_planet(activation.planet_code, activation.planet_label)}"
            f" Activates  {activation.line}  line: {planet_meaning} {line_guide}".strip()
        )

    # 只用手写优质卡片的一句具体白话；填空模板卡片不进入用户文本。
    card_summary = ""
    if card:
        card_summary = _clean_card_text(card.summary)
        if not card_summary:
            gift = _clean_card_text(card.gifts[0]) if card.gifts else ""
            card_summary = gift

    theme_cn = display_gate_theme(gate.gate) or "theme: see the professional information"
    return (
        f"{gate.gate}  gate · {theme_cn}, located in {_center_label(gate.center)}。"
        f"{(card_summary + ' ') if card_summary else ''}"
        f"{' '.join(planet_bits)}"
    ).strip()


def _describe_variable_orientations(label: str) -> str:
    tokens = tuple(token for token in label if token in {"L", "R"})
    left_count = sum(1 for token in tokens if token == "L")
    right_count = sum(1 for token in tokens if token == "R")
    if left_count > right_count:
        leading = VARIABLE_ORIENTATION_GUIDES["left"]
    elif right_count > left_count:
        leading = VARIABLE_ORIENTATION_GUIDES["right"]
    else:
        leading = "The left and right variables are close in number; you need both structure and rhythm and room for perception and reading the environment."

    if left_count and right_count:
        balance = "Also keep the abilities of the other side; do not fix yourself into a single way of working."
    elif left_count:
        balance = "The emphasis is on building a repeatable rhythm, while avoiding over-controlling changes in the moment."
    else:
        balance = "The emphasis is on protecting your ability to receive and observe, while leaving a minimum of structure for action."
    return f"Overall reminder about variable direction: {left_count}  left /  {right_count}  right.{leading}{balance}"


def _find_activation(chart: HumanDesignChart, imprint: str, planet_code: str):
    bucket = chart.personality if imprint == "personality" else chart.design
    return next(
        activation for activation in bucket.activations if activation.planet_code == planet_code
    )


def _center_label(code: str) -> str:
    center_card = get_center_card(code)
    if center_card:
        return normalize_center_title(center_card.title)
    guide = CENTER_GUIDES.get(code)
    return normalize_center_title(guide["label"]) if guide else code


def _limit_bullets(items: tuple[str, ...], limit: int) -> tuple[str, ...]:
    return tuple(item for item in items[:limit] if item)


def _source_from_card(kind: str, card) -> SourceReference | None:
    if card is None:
        return None
    return to_source_reference(kind, card)


def _unique_sources(sources: tuple[SourceReference | None, ...]) -> tuple[SourceReference, ...]:
    items = [source for source in sources if source is not None]
    seen: set[tuple[str, str, str]] = set()
    unique: list[SourceReference] = []
    for source in items:
        key = (source.kind, source.code, source.path)
        if key in seen:
            continue
        seen.add(key)
        unique.append(source)
    return tuple(unique)
