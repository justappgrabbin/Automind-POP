from __future__ import annotations

from datetime import UTC, datetime

from .labels import (
    display_authority,
    display_definition,
    display_profile,
    display_strategy,
    display_type,
    normalize_center_title,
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
from .schema import (
    ReadingSection,
    RelationshipComparisonResult,
    RelationshipReading,
    SourceReference,
)


def generate_relationship_reading(
    comparison: RelationshipComparisonResult,
) -> RelationshipReading:
    left = comparison.left_chart
    right = comparison.right_chart
    headline = (
        f"{comparison.left_label} x {comparison.right_label} | "
        f"{display_type(left.summary.type.code, left.summary.type.label)} + {display_type(right.summary.type.code, right.summary.type.label)}"
    )
    quick_facts = (
        _person_summary(comparison.left_label, left),
        _person_summary(comparison.right_label, right),
        f"Shared defined centers: {_format_codes(comparison.centers.shared) or 'None'}",
        f"Shared channels: {_format_codes(comparison.channels.shared) or 'None'}",
        f"Number of shared gates: {len(comparison.gates.shared)}",
        *tuple(_precision_facts(comparison)),
    )
    sections = (
        _relationship_skeleton_section(comparison),
        _resonance_section(comparison),
        _friction_section(comparison),
        _decision_section(comparison),
        _practice_section(comparison),
    )
    suggested_questions = (
        "In this relationship, what situations most easily make each of us fall back into a misaligned way of deciding?",
        "What is the one communication or collaboration rule most worth practicing consciously?",
        "If we take this relationship forward over the next 30 days, what repeating pattern is most worth observing?",
    )
    return RelationshipReading(
        generated_at_utc=datetime.now(UTC).isoformat(),
        headline=headline,
        quick_facts=quick_facts,
        sections=sections,
        suggested_questions=suggested_questions,
        comparison=comparison,
    )


def render_relationship_reading_markdown(reading: RelationshipReading) -> str:
    lines: list[str] = []
    lines.append("# Human Design Relationship Reading")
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


def _relationship_skeleton_section(
    comparison: RelationshipComparisonResult,
) -> ReadingSection:
    left = comparison.left_chart.summary
    right = comparison.right_chart.summary
    same_authority = _facet_same(comparison, "authority")
    summary = (
        "The skeleton of a relationship first looks at whether the two people unfold on the same frequency or complement each other through difference."
        f"{comparison.left_label}  is more like  {display_type(left.type.code, left.type.label)}，{comparison.right_label}  is more like  {display_type(right.type.code, right.type.label)}；"
        "This directly decides the rhythm at which each enters the relationship, is seen and moves things forward."
    )
    bullets = (
        f"Type layer: {comparison.left_label}  is “{display_type(left.type.code, left.type.label)}」，{comparison.right_label}  is “{display_type(right.type.code, right.type.label)}」。"
        + (" The two people have similar basic rhythms, making it easier for them to understand each other in similar ways."
           if _facet_same(comparison, 'type')
           else " The two people have different energy rhythms. The key is not who is more right, but not forcing each other to start things in the same way."),
        f"Authority level: {comparison.left_label} uses “{display_authority(left.authority.code, left.authority.label)}” to make decisions, {comparison.right_label} uses “{display_authority(right.authority.code, right.authority.label)}” to make decisions."
        + (" Their decision-making speeds and ways of reaching confirmation are similar, making it easier to establish a shared rhythm."
           if same_authority
           else " When making decisions, one person may easily feel that things should move faster while the other feels the time has not yet come. This is not in itself incompatibility, but a difference in mechanisms."),
        f"Profile level: {comparison.left_label}  is “{display_profile(left.profile.code, left.profile.label)}」，{comparison.right_label}  is “{display_profile(right.profile.code, right.profile.label)}」。"
        " This affects how much solitude, trial and error, and feedback from relationships each person needs.",
        f"Definition level: both sides are “{display_definition(left.definition.code, left.definition.label)}」。"
        if _facet_same(comparison, "definition")
        else (
            f"Definition level: {comparison.left_label}  is “{display_definition(left.definition.code, left.definition.label)}」，"
            f"{comparison.right_label}  is “{display_definition(right.definition.code, right.definition.label)}」。"
            " One person may find it easier to integrate internally, while the other may need relationships and their environment to help make connections."
        ),
    )
    return ReadingSection(
        key="relationship-skeleton",
        title="Relationship framework",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                _summary_source("type", left.type.code),
                _summary_source("type", right.type.code),
                _summary_source("authority", left.authority.code),
                _summary_source("authority", right.authority.code),
                _summary_source("profile", left.profile.code),
                _summary_source("profile", right.profile.code),
                _summary_source("definition", left.definition.code),
                _summary_source("definition", right.definition.code),
            )
        ),
    )


def _resonance_section(comparison: RelationshipComparisonResult) -> ReadingSection:
    shared_centers = comparison.centers.shared
    shared_channels = comparison.channels.shared
    shared_gates = comparison.gates.shared
    summary = (
        f"The most natural points of connection in this relationship currently come from {len(shared_centers)} shared defined centers, "
        f"{len(shared_channels)} shared channels and {len(shared_gates)} shared gates."
        "The more structures you share, the easier it is to feel that “there are certain things about each other we just naturally understand.”"
    )
    bullets = (
        (
            f"Shared centers: {_format_center_codes(shared_centers)}. This means that in these areas, you are more likely to experience each other as stable and easy to understand."
            if shared_centers
            else "Shared centers: there are currently no overlapping defined centers. Stability in the relationship depends more on clear communication and practical rules than on naturally sharing the same rhythm."
        ),
        (
            "Shared channels: "
            + "；".join(_channel_bullet(code) for code in shared_channels[:3])
            if shared_channels
            else "Shared channels: there are currently no fully overlapping channels, so the sense of connection comes more from partial resonance than from alignment of an entire energy circuit."
        ),
        (
            f"Shared gates: {_format_ints(shared_gates[:6])}. These recurring themes are where you can most easily recognize each other and amplify each other."
            if shared_gates
            else "Shared gates: there are currently no overlapping activated gates. The relationship tends toward complementing each other’s differences rather than mirroring each other’s rhythm."
        ),
    )
    return ReadingSection(
        key="resonance",
        title="Shared points of connection",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                *tuple(_center_source(code) for code in shared_centers[:3]),
                *tuple(_channel_source(code) for code in shared_channels[:3]),
                *tuple(_gate_source(code) for code in shared_gates[:3]),
            )
        ),
    )


def _friction_section(comparison: RelationshipComparisonResult) -> ReadingSection:
    left_label = comparison.left_label
    right_label = comparison.right_label
    summary = (
        "Differences are not a bad thing, but they usually determine where friction will arise."
        "Many points of conflict in a relationship are not conflicts of values, but differences in rhythm, boundaries and ways of handling pressure."
    )
    bullets = (
        _difference_bullet(left_label, "Center", comparison.centers.left_only, _format_center_codes),
        _difference_bullet(right_label, "Center", comparison.centers.right_only, _format_center_codes),
        _difference_bullet(left_label, "Channel", comparison.channels.left_only, _format_codes),
        _difference_bullet(right_label, "Channel", comparison.channels.right_only, _format_codes),
        (
            f"If one person has more unique structures, the other often feels “drawn into their rhythm” or that they “need to adapt” in these areas."
            " What is genuinely useful is not arguing over who wins, but first identifying who takes the lead in which areas."
        ),
    )
    return ReadingSection(
        key="friction",
        title="Friction and complementarity",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                *tuple(_center_source(code) for code in comparison.centers.left_only[:2]),
                *tuple(_center_source(code) for code in comparison.centers.right_only[:2]),
                *tuple(_channel_source(code) for code in comparison.channels.left_only[:2]),
                *tuple(_channel_source(code) for code in comparison.channels.right_only[:2]),
            )
        ),
    )


def _decision_section(comparison: RelationshipComparisonResult) -> ReadingSection:
    left = comparison.left_chart.summary
    right = comparison.right_chart.summary
    summary = (
        "What most readily causes problems in a two-person relationship is not disagreement, but treating both people’s “ways of reaching confirmation” as if they were one."
        "Joint decisions must first respect each person’s own Authority before addressing their shared circumstances."
    )
    bullets = (
        f"{comparison.left_label}: prioritize using “{display_strategy(left.strategy.code, left.strategy.label)} + {display_authority(left.authority.code, left.authority.label)}” to confirm your own genuine response before expressing it to the other person.",
        f"{comparison.right_label}: prioritize using “{display_strategy(right.strategy.code, right.strategy.label)} + {display_authority(right.authority.code, right.authority.label)}” to confirm your own genuine response before expressing it to the other person.",
        (
            "Joint decision-making rule: each person completes their own confirmation before entering the discussion; do not substitute persuasion for clarity."
            if not _facet_same(comparison, "authority")
            else "Joint decision-making rule: the two people’s Authority mechanisms are similar, so they can proceed at a similar pace, but should still avoid making confirmations on each other’s behalf."
        ),
        "If the issue involves commitment, moving, collaboration, marriage or separation, at least allow both people to go through their entire Authority process before deciding."
    )
    return ReadingSection(
        key="decision-sync",
        title="Joint decision-making",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                _summary_source("authority", left.authority.code),
                _summary_source("authority", right.authority.code),
                _summary_source("type", left.type.code),
                _summary_source("type", right.type.code),
            )
        ),
    )


def _practice_section(comparison: RelationshipComparisonResult) -> ReadingSection:
    summary = (
        "What makes a relationship work in practice is not “getting the analysis right,” but whether you have translated your differences into rules."
        "The most effective exercises are usually very concrete."
    )
    shared_center = comparison.centers.shared[0] if comparison.centers.shared else None
    left_only_center = comparison.centers.left_only[0] if comparison.centers.left_only else None
    right_only_center = comparison.centers.right_only[0] if comparison.centers.right_only else None
    bullets = (
        "First establish a consistent decision-making protocol: digest major decisions separately, then agree on a definite time to return to the same table and discuss them.",
        (
            f"Treat “{_center_label(shared_center)}” as common ground: whenever tension arises in the relationship, return to this theme first to confirm what each person truly wants to protect."
            if shared_center
            else "If there are no obvious shared centers, it is even more important to replace “you should understand me” with clear rules, time windows and practical boundaries."
        ),
        (
            f"Pay attention to {comparison.left_label}  on the issue of “{_center_label(left_only_center)}” and their consistent ability to set the pace in that area, "
            f"as well as {comparison.right_label}  on the issue of “{_center_label(right_only_center)}” and their tendency to take the lead in that area."
            if left_only_center and right_only_center
            else "Record the situations in which tension recurs most often, and observe whether it comes down to differences in rhythm, boundaries or emotional processing."
        ),
    )
    return ReadingSection(
        key="relationship-practice",
        title="Practical suggestions",
        summary=summary,
        bullets=bullets,
        sources=_unique_sources(
            (
                *tuple(_center_source(code) for code in comparison.centers.shared[:1]),
                *tuple(_center_source(code) for code in comparison.centers.left_only[:1]),
                *tuple(_center_source(code) for code in comparison.centers.right_only[:1]),
                _summary_source("authority", comparison.left_chart.summary.authority.code),
                _summary_source("authority", comparison.right_chart.summary.authority.code),
            )
        ),
    )


def _person_summary(label: str, chart) -> str:
    return (
        f"{label}：{display_type(chart.summary.type.code, chart.summary.type.label)} / "
        f"{display_authority(chart.summary.authority.code, chart.summary.authority.label)} / "
        f"{display_profile(chart.summary.profile.code, chart.summary.profile.label)} / "
        f"{display_definition(chart.summary.definition.code, chart.summary.definition.label)}"
    )


def _precision_facts(comparison: RelationshipComparisonResult) -> tuple[str, ...]:
    facts: list[str] = []
    if comparison.left_chart.input.warnings:
        facts.append(
            f"{comparison.left_label} Input precision notes: {'；'.join(comparison.left_chart.input.warnings)}"
        )
    if comparison.right_chart.input.warnings:
        facts.append(
            f"{comparison.right_label} Input precision notes: {'；'.join(comparison.right_chart.input.warnings)}"
        )
    return tuple(facts)


def _facet_same(comparison: RelationshipComparisonResult, key: str) -> bool:
    facet = next(item for item in comparison.summary_facets if item.key == key)
    return facet.same


def _difference_bullet(label: str, kind: str, values, formatter) -> str:
    if not values:
        return f"{label} ’s unique {kind}: not currently pronounced, indicating that one person will not always dominate at this structural level."
    return f"{label} ’s unique {kind}：{formatter(values)}. These are areas in which {label} is more likely to set the pace or be the first to care."


def _channel_bullet(code: str) -> str:
    card = get_channel_card(code)
    if card is not None and card.summary:
        return f"{code} {card.summary}"
    return code


def _summary_source(kind: str, code: str) -> SourceReference | None:
    if kind == "type":
        card = get_type_card(code)
    elif kind == "authority":
        card = get_authority_card(code)
    elif kind == "profile":
        card = get_profile_card(code)
    elif kind == "definition":
        card = get_definition_card(code)
    else:
        return None
    return to_source_reference(kind, card) if card is not None else None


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
