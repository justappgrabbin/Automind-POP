from __future__ import annotations

from dataclasses import asdict, dataclass

from .knowledge import (
    get_authority_card,
    get_channel_card,
    get_center_card,
    get_gate_card,
    get_profile_card,
    get_type_card,
    to_source_reference,
)
from .labels import (
    CENTER_LABELS,
    display_authority,
    display_channel_label,
    display_incarnation_cross,
    display_profile,
    display_strategy,
    display_type,
    normalize_center_title,
)
from .schema import HumanDesignChart, ReadingSection, SourceReference


RESEARCH_DIGEST_PATH = "docs/research/human-design-source-digest-2026-06.md"

RESEARCH_METHOD_NOTES = (
    "Read the chart facts first, then the explanation: type, strategy, authority, profile, definition, centers, channels, gates and incarnation cross must all enter the judgment together.",
    "Give priority to official sources, the structure of the classic books and local knowledge cards; public videos, podcasts and Chinese-language materials are used only for tone of expression and designing practices.",
    "Do not treat a single label as the conclusion: you cannot give personality talk that fits everyone just because someone is a 2/4, a Generator or has a certain gate.",
    "Treat open centers as learning fields and conditioned entry points, not as defects; explain “blockage” as an observable pattern of depletion.",
    "Every in-depth conclusion has to land in a concrete life experiment: body response, relational calling, investment of resources, boundaries, expression, review.",
)

RESEARCH_SOURCES = (
    SourceReference(
        kind="research",
        code="official-foundation",
        title="Official source material from Jovian Archive / Ra.TV / Ra Uru Hu",
        path=RESEARCH_DIGEST_PATH,
    ),
    SourceReference(
        kind="research",
        code="classic-books",
        title="Structure of classic books such as The Definitive Book of Human Design",
        path=RESEARCH_DIGEST_PATH,
    ),
    SourceReference(
        kind="research",
        code="practice-voices",
        title="Absorbing practical expression from YouTube / podcasts / the Chinese-speaking world",
        path=RESEARCH_DIGEST_PATH,
    ),
    SourceReference(
        kind="research",
        code="anthropology",
        title="Supplementary anthropological perspectives on thick description, gift exchange, liminality and community",
        path=RESEARCH_DIGEST_PATH,
    ),
)

GATE_TALENT_MODULES: dict[int, tuple[str, str, str]] = {
    2: (
        "Receiving direction",
        "Can sense in a complex field which path has more life force; well suited to calibrating direction, choosing routes and leading in a receptive way.",
        "Do not misread going with the flow as passivity, and do not force yourself to dominate everything for a sense of control.",
    ),
    5: (
        "Building rhythm",
        "Good at placing long-term tasks into a steady rhythm, so products, content, relationships and the body’s state compound.",
        "Do not break your rhythm out of fear of missing out, and do not turn waiting into avoiding progress.",
    ),
    13: (
        "Thick-description listening",
        "Can hear the relationships, history and unspoken emotions behind stories; well suited to interviews, consulting, user research and organizing life narratives.",
        "Do not carry everyone’s stories on your own back; after listening there must be clearing and boundaries.",
    ),
    14: (
        "Allocating resources",
        "Can sense where time, money, people, attention and execution should go; well suited to building abilities into assets and a main course.",
        "Do not use resources to prove your worth; the bigger the wrong direction, the bigger the loss of life force.",
    ),
    17: (
        "Framework expression",
        "Can distill viewpoints, structures and methodologies from facts and patterns; well suited to strategy, research, teaching, product documentation and AI workflows.",
        "Do not treat a viewpoint as truth too early; viewpoints must be tested against reality.",
    ),
    27: (
        "Nourishment with boundaries",
        "Can design products, relationships or services that support people sustainably, turning care from a passing emotion into steady provision.",
        "Do not let care become sacrifice, and do not let users, friends or clients swallow your body’s resources.",
    ),
    28: (
        "Tackling meaning",
        "Not afraid of difficulty; well suited to taking on truly worthwhile complex problems and turning challenge into a sense of existence and long-term contribution.",
        "Do not pick the wrong battlefield just to prove you are alive; stimulation is not the same as meaning.",
    ),
    29: (
        "Deep commitment",
        "Once you say yes you can go deep into the experience; well suited to long-term projects, accompanying others, refining products and commitments that need credibility.",
        "Your yes is expensive; a wrong commitment drags away your abilities, time and physical state all together.",
    ),
    34: (
        "Primal life force",
        "There is strong energy for action in the body; well suited to quickly turning a genuine response into concrete progress.",
        "Do not use this power on things you have no response to, or strong energy becomes strong depletion.",
    ),
    35: (
        "Translating experience",
        "Can distill stories and methods from experiences, changes and stages of progress, telling the road you have walked as experience others can use.",
        "Do not keep changing scenes for the sake of novelty; experience must settle, otherwise only depletion remains.",
    ),
    60: (
        "Transforming limitation",
        "Can find workable boundaries within real limitations, compressing a chaotic vision into a version that can actually be built.",
        "Do not treat limitation as failure; real creation often starts from boundaries.",
    ),
    61: (
        "Pressure of inner truth",
        "Keeps asking about deep answers, fundamental questions and invisible logic; well suited to researching essence and spiritual matters.",
        "Do not force every question into an immediate answer; pressure needs a container and a rhythm.",
    ),
    63: (
        "Locating problems",
        "Can keenly find logical gaps, insufficient evidence and what a system has not fully explained; well suited to review, research, diagnosis and product calibration.",
        "Do not let doubt become an anxiety loop; mature doubt is directed toward questions that can be verified.",
    ),
    64: (
        "Integrating confusion",
        "Can slowly assemble fragments, experiences and fog of information into structure; well suited to organizing material, systematizing and rebuilding complex narratives.",
        "Do not rush to grab answers inside the confusion; let the material settle first, then let leads form.",
    ),
}

GATE_TALENT_PRIORITY = (2, 14, 63, 64, 5, 35, 13, 17, 27, 28, 29, 34, 60, 61)


@dataclass(frozen=True)
class DeepSynthesisProfile:
    headline: str
    thesis: str
    structure_formula: str
    research_method_notes: tuple[str, ...]
    sections: tuple[ReadingSection, ...]
    non_genericity_checks: tuple[str, ...]
    suggested_experiments: tuple[str, ...]
    research_sources: tuple[SourceReference, ...]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def build_deep_synthesis_profile(
    chart: HumanDesignChart,
    *,
    focus: str = "talent",
    question: str | None = None,
) -> DeepSynthesisProfile:
    type_label = display_type(chart.summary.type.code, chart.summary.type.label)
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    profile_label = display_profile(chart.summary.profile.code, chart.summary.profile.label)
    formula = build_structure_formula(chart)
    thesis = _build_thesis(chart, type_label, authority_label, profile_label)
    sections = build_deep_synthesis_sections(chart, focus=focus, question=question)
    return DeepSynthesisProfile(
        headline=f"{profile_label} | {authority_label} {type_label} Deep Dive into Gifts",
        thesis=thesis,
        structure_formula=formula,
        research_method_notes=RESEARCH_METHOD_NOTES,
        sections=sections,
        non_genericity_checks=_build_non_genericity_checks(chart),
        suggested_experiments=_build_suggested_experiments(chart),
        research_sources=RESEARCH_SOURCES,
    )


def build_deep_synthesis_sections(
    chart: HumanDesignChart,
    *,
    focus: str = "talent",
    question: str | None = None,
) -> tuple[ReadingSection, ...]:
    return (
        _method_section(chart, focus, question),
        _structure_section(chart),
        _talent_axis_section(chart),
        _cross_pressure_section(chart),
        _talent_modules_section(chart),
        _consumption_loop_section(chart),
        _experiments_section(chart),
    )


def render_deep_synthesis_markdown(profile: DeepSynthesisProfile) -> str:
    lines = [
        "# Human Design Deep Dive into Gifts",
        "",
        profile.headline,
        "",
        profile.thesis,
        "",
        f"Structural formula: {profile.structure_formula}",
        "",
        "## Research Method",
    ]
    for note in profile.research_method_notes:
        lines.append(f"- {note}")
    for section in profile.sections:
        lines.extend(("", f"## {section.title}", section.summary))
        for bullet in section.bullets:
            lines.append(f"- {bullet}")
    lines.extend(("", "## Non-Generalization Check"))
    for item in profile.non_genericity_checks:
        lines.append(f"- {item}")
    lines.extend(("", "## 30-Day Experiment"))
    for item in profile.suggested_experiments:
        lines.append(f"- {item}")
    return "\n".join(lines).strip() + "\n"


def research_context_text() -> str:
    lines = ["This round of deep reading uses the following constraints on absorbing and producing material:"]
    lines.extend(f"- {note}" for note in RESEARCH_METHOD_NOTES)
    lines.append("- The source notes are in docs/research/human-design-source-digest-2026-06.md.")
    return "\n".join(lines)


def research_source_references() -> tuple[SourceReference, ...]:
    return RESEARCH_SOURCES


def build_structure_formula(chart: HumanDesignChart) -> str:
    defined_centers = "、".join(_center_labels(chart, defined=True)) or "No defined centers"
    channels = "、".join(f"{channel.code}「{display_channel_label(channel.code) or channel.code}」" for channel in chart.channels) or "No fixed channels"
    p_sun = _activation_gate(chart, "personality", "sun")
    p_earth = _activation_gate(chart, "personality", "earth")
    d_sun = _activation_gate(chart, "design", "sun")
    d_earth = _activation_gate(chart, "design", "earth")
    cross = f"{p_sun}/{p_earth} | {d_sun}/{d_earth}" if all((p_sun, p_earth, d_sun, d_earth)) else chart.summary.incarnation_cross.label
    return (
        f"{display_type(chart.summary.type.code, chart.summary.type.label)} + "
        f"{display_authority(chart.summary.authority.code, chart.summary.authority.label)} + "
        f"{display_profile(chart.summary.profile.code, chart.summary.profile.label)} + "
        f"{defined_centers} + {channels} + {cross}"
    )


def _method_section(chart: HumanDesignChart, focus: str, question: str | None) -> ReadingSection:
    question_line = f"This round’s question is “{question}”, so structures are screened first from this angle." if question else "This round first does a complete deep dive into gifts, rather than responding only to one surface label."
    bullets = (
        "Judgment is not made only from the profile, the type or a single gate; core mechanics, stable definition, open-center depletion and concrete life scenarios must be layered together.",
        "Official sources are used to set the order of reading the chart: strategy and authority are the entry points for experiments; centers/channels/gates are the language of the body’s structure.",
        "The anthropological perspective is used to prevent generalization: first look at concrete relationships, concrete fields and concrete stories, then translate gifts into verifiable practice.",
        question_line,
    )
    return ReadingSection(
        key="deep-method",
        title="Deep Reading Method",
        summary=(
            "This report uses the method of “chart facts first + source constraints + layered structure + life experiments.”"
            "The goal is not to write you as a label, but to find out how this chart actually operates in your body, relationships and products/work."
        ),
        bullets=bullets,
        sources=RESEARCH_SOURCES,
    )


def _structure_section(chart: HumanDesignChart) -> ReadingSection:
    formula = build_structure_formula(chart)
    profile_label = display_profile(chart.summary.profile.code, chart.summary.profile.label)
    bullets = [
        f"Structural formula: {formula}。",
        f"「{profile_label}” only describes how your role unfolds; it cannot on its own produce conclusions about career, personality or gifts.",
        f"The strategy “{display_strategy(chart.summary.strategy.code, chart.summary.strategy.label)}” and authority “{display_authority(chart.summary.authority.code, chart.summary.authority.label)}” decides how you enter opportunities and confirm choices.",
    ]
    if chart.channels:
        bullets.append(f"The defined channels are  {_channel_summary(chart)}; these are the gift circuits that recur steadily in your body.")
    else:
        bullets.append("There are currently no fixed channels; stability depends more on the right environment, relationships and recognizing how open centers are conditioned.")
    return ReadingSection(
        key="deep-structure",
        title="Layered Structure",
        summary=(
            "A real deep reading starts from the complete structure."
            "The same profile, placed in a different type, authority, centers, channels and incarnation cross, grows into a completely different form of life."
        ),
        bullets=tuple(bullets),
        sources=_sources(
            ("type", get_type_card(chart.summary.type.code)),
            ("authority", get_authority_card(chart.summary.authority.code)),
            ("profile", get_profile_card(chart.summary.profile.code)),
            *_channel_source_items(chart),
        ),
    )


def _talent_axis_section(chart: HumanDesignChart) -> ReadingSection:
    if _has_channel(chart, "02-14"):
        summary = (
            "The core gift axis of this chart is not “how beautifully you express,” but “direction-making”:"
            " putting life force, resources, attention and opportunities into the main course that is truly worth powering long-term."
        )
        bullets = (
            "Gate 2 provides the reception of direction: not controlling everything by pushing hard, but sensing in the right field which way the road should go.",
            "Gate 14 provides the deployment of resources and life force: money, time, skills, people and attention need to be concentrated in the right direction.",
            "02-14 connects the G Center and the Sacral Center, so the sense of direction and sustained energy supply must be bound together; when the direction is wrong, the harder you try the more frustrated you get.",
            "The mature way to use it is to let the body confirm first, then invest resources; do not first use the mind to prove that this direction “should be right.”",
        )
        sources = _sources(
            ("channel", get_channel_card("02-14")),
            ("gate", get_gate_card(2)),
            ("gate", get_gate_card(14)),
            ("center", get_center_card("g")),
            ("center", get_center_card("sacral")),
        )
    elif chart.channels:
        first = chart.channels[0]
        card = get_channel_card(first.code)
        summary = (
            f"Your first stable channel is  {first.code}「{display_channel_label(first.code) or first.code}」。"
            "In a deep reading, first look at how this channel joins two centers into a fixed circuit, then at how it serves real situations."
        )
        bullets = tuple(
            f"Channel {channel.code}「{display_channel_label(channel.code) or channel.code}」：{_channel_focus_text(channel.code)}"
            for channel in chart.channels[:4]
        )
        sources = _sources(*_channel_source_items(chart))
        if card is not None:
            sources = _unique_sources((to_source_reference("channel", card), *sources))
    else:
        summary = "This chart has no fixed channels; gifts are more like flowing abilities lit up in environments and relationships than a fixed output pipe."
        bullets = (
            "Do not demand of yourself “I must produce steadily all the time”; the point is to find the right field, the right people and the right questions.",
            "Open centers bring a strong ability to learn, but also need more filtering of outside pressure.",
            "Decisions still have to come back to type, strategy and authority, rather than being pushed along by the environment in the moment.",
        )
        sources = _sources(
            ("type", get_type_card(chart.summary.type.code)),
            ("authority", get_authority_card(chart.summary.authority.code)),
        )
    return ReadingSection(
        key="deep-talent-axis",
        title="Core Gift Axis",
        summary=summary,
        bullets=bullets,
        sources=sources,
    )


def _cross_pressure_section(chart: HumanDesignChart) -> ReadingSection:
    p_sun = _activation_gate(chart, "personality", "sun")
    p_earth = _activation_gate(chart, "personality", "earth")
    d_sun = _activation_gate(chart, "design", "sun")
    d_earth = _activation_gate(chart, "design", "earth")
    cross_label = display_incarnation_cross(chart.summary.incarnation_cross.code, chart.summary.incarnation_cross.label)
    bullets: list[str] = []
    if p_sun and p_earth:
        bullets.append(f"Personality Sun/Earth {p_sun}/{p_earth}: this is the drive and balance point that is more visible and that you are more easily aware of yourself.")
    if d_sun and d_earth:
        bullets.append(f"Design Sun/Earth {d_sun}/{d_earth}: this is a more bodily underlying drive that the mind cannot always explain clearly.")
    if {p_sun, p_earth, d_sun, d_earth} >= {63, 64, 5, 35}:
        summary = (
            "Your main axis is well suited to stringing together “doubt, confusion, rhythm, experience”:"
            " first discovering problems and fragments, then using a steady rhythm to turn experience into methods that can be told, used and made into products."
        )
        bullets.extend(
            (
                "Gate 63 makes you very sensitive to “is this true, what has not been fully explained”; when mature it is locating problems, when immature it is anxious doubt.",
                "Gate 64 has you facing lots of fragments and unfinished leads; when mature it is the ability to integrate, when immature it is wanting to get out of the confusion immediately.",
                "Gate 5 asks for rhythm; Gate 35 asks for telling experience as progress. Together they are the key to turning confused research into a usable product.",
            )
        )
    else:
        summary = (
            f"Your incarnation cross “{cross_label}” is more like a theme that you will meet again and again in life, and also contribute again and again."
            "It is not a job title, nor a fated script, but a main axis to be lived out through strategy and authority."
        )
        for gate in (p_sun, p_earth, d_sun, d_earth):
            if gate:
                bullets.append(_gate_theme_sentence(gate))
    return ReadingSection(
        key="deep-cross-pressure",
        title="Incarnation Cross and the Pressure of Consciousness",
        summary=summary,
        bullets=tuple(bullets),
        sources=_sources(*_active_gate_source_items(chart, (p_sun, p_earth, d_sun, d_earth))),
    )


def _talent_modules_section(chart: HumanDesignChart) -> ReadingSection:
    selected = _selected_talent_gates(chart)
    bullets: list[str] = []
    for gate in selected:
        title, gift, risk = GATE_TALENT_MODULES.get(gate, _fallback_gate_module(gate))
        bullets.append(f"{title}（{gate} gate): {gift} Watch for: {risk}")
    if not bullets:
        bullets.append("The currently available gift modules need further knowledge cards from the activated gates; this round focuses mainly on type, authority, centers and channels.")
    return ReadingSection(
        key="deep-talent-modules",
        title="Specific Gift Modules",
        summary=(
            "Only the gates actually activated in this chart are listed below; abilities that are not there are not added."
            "Each module includes both gift and risk, because once a gift is separated from strategy, authority and boundaries it turns into depletion."
        ),
        bullets=tuple(bullets),
        sources=_sources(*_active_gate_source_items(chart, tuple(selected))),
    )


def _consumption_loop_section(chart: HumanDesignChart) -> ReadingSection:
    open_centers = tuple(center.code for center in chart.centers if not center.defined)
    chain = _open_center_chain(open_centers)
    bullets = [
        f"Open centers: {'、'.join(_center_labels(chart, defined=False)) or 'None'}。",
        "Open centers are not defects; they are where you are most easily conditioned by the outside, and also where you can learn the field best.",
        "As soon as you notice yourself rushing, pushing through, over-explaining, proving your worth or digesting emotions for others, return to strategy and authority.",
    ]
    if _has_gate(chart, 29):
        bullets.append("Gate 29 amplifies the habit of “going all the way once you say yes”; especially when an open center is triggered, do not make long-term commitments right away.")
    if _has_channel(chart, "02-14"):
        bullets.append("The way to repair 02-14 is not to try harder, but to ask: is this really my main course, and is it worth continuing to invest resources?")
    return ReadingSection(
        key="deep-consumption-loop",
        title="Depletion Chains and Energy Blockages",
        summary=chain,
        bullets=tuple(bullets),
        sources=_sources(
            *_open_center_source_items(chart),
            *_active_gate_source_items(chart, (29, 14, 2)),
            ("authority", get_authority_card(chart.summary.authority.code)),
        ),
    )


def _experiments_section(chart: HumanDesignChart) -> ReadingSection:
    return ReadingSection(
        key="deep-experiments",
        title="30-Day Verification Experiment",
        summary=(
            "A deep reading has to be verifiable in life. The experiments below are not meant to prove that Human Design is absolutely right,"
            " but to let you observe which structures really explain the changes in your body, relationships, work and energy."
        ),
        bullets=_build_suggested_experiments(chart),
        sources=_sources(
            ("authority", get_authority_card(chart.summary.authority.code)),
            ("profile", get_profile_card(chart.summary.profile.code)),
            *_channel_source_items(chart),
            *tuple(("gate", get_gate_card(gate)) for gate in _selected_talent_gates(chart)[:6]),
        ),
    )


def _build_thesis(
    chart: HumanDesignChart,
    type_label: str,
    authority_label: str,
    profile_label: str,
) -> str:
    if chart.summary.type.code == "pure-generator" and chart.summary.authority.code == "sacral" and _has_channel(chart, "02-14"):
        return (
            f"The core of this chart is not simply “{profile_label}  is good with relationships” or “{type_label}  can get things done,”"
            f" but using “{authority_label}” to confirm the body’s response, then putting the sense of direction and resource investment of 02-14 into one long-term main course."
            "Your gift is more like organizing confused experience, true stories, body responses and the direction of resources into sustainable products or methods."
        )
    if chart.channels:
        return (
            f"This chart has to start from “{type_label} + {authority_label} + {profile_label}”,"
            f" and then land on the defined channels  {_channel_summary(chart)}. Your deeper gifts are not in the labels themselves,"
            " but in how these structures together decide how you should enter opportunities, supply energy, express yourself and build relationships."
        )
    return (
        f"This chart has to start from “{type_label} + {authority_label} + {profile_label}”,"
        " and then observe how the open centers read the environment. Your gifts depend more on being lit up by the right field and the right relationships, and cannot be understood with a fixed-output template."
    )


def _build_non_genericity_checks(chart: HumanDesignChart) -> tuple[str, ...]:
    checks = [
        f"Must cite the real type: {display_type(chart.summary.type.code, chart.summary.type.label)}。",
        f"Must cite the real authority: {display_authority(chart.summary.authority.code, chart.summary.authority.label)}。",
        f"Must cite the real profile: {display_profile(chart.summary.profile.code, chart.summary.profile.label)}。",
        f"Must cite the real defined centers: {'、'.join(_center_labels(chart, defined=True)) or 'None'}。",
        f"May only cite real channels: {_channel_summary(chart) if chart.channels else 'No fixed channels'}。",
        "Gate interpretations may only come from activated_gates; channels or gates that do not exist must not be added.",
    ]
    if _has_channel(chart, "02-14"):
        checks.append("If discussing money, direction or gifts, the direction/resource axis of 02-14 must be explained, not just personality.")
    if _has_gate(chart, 29):
        checks.append("If discussing commitments, collaborations or projects, the high-quality “yes” of Gate 29 and the risk of over-commitment must be pointed out.")
    return tuple(checks)


def _build_suggested_experiments(chart: HumanDesignChart) -> tuple[str, ...]:
    authority = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    experiments = [
        f"Body authority log: for 30 days in a row, record 10 small decisions, writing down the “{authority}” signal at the time, the actual choice and the body’s feedback 24 hours later.",
        "Non-generalization review: each week pick one concrete situation and write down the type, authority, center, channel or gate it corresponds to, without summarizing yourself with abstract personality words.",
    ]
    if chart.summary.profile.code == "2-4":
        experiments.append("2/4 calling log: record which opportunities came from real work and relationships of trust, and which were only expectations others temporarily projected onto you.")
    if _has_channel(chart, "02-14"):
        experiments.append("02-14 resource investment table: score each project 1-5 on “body response, long-term direction, building assets, resource cost”; pause expansion of low-scoring projects first.")
    if _has_gate(chart, 13):
        experiments.append("Gate 13 thick-description interviews: do 2 deep listening sessions a week, recording only the repeating patterns, relational background and real needs behind the other person’s story.")
    if _has_gate(chart, 17):
        experiments.append("Gate 17 viewpoint verification: write every new viewpoint first as a hypothesis, evidence, counterexamples and next verification step; do not publish it directly as a final judgment.")
    if _has_gate(chart, 29):
        experiments.append("Gate 29 commitment cool-down: delay your answer 24 hours on every new collaboration longer than 2 weeks, and write down the scope of delivery, exit conditions and resource cost.")
    if not any(_has_gate(chart, gate) for gate in (13, 17, 29)) and chart.activated_gates:
        gate = chart.activated_gates[0].gate
        experiments.append(f"{gate}  gate observation: record each day when it makes you more alive and when it turns into obsession or depletion.")
    return tuple(experiments[:7])


def _selected_talent_gates(chart: HumanDesignChart) -> tuple[int, ...]:
    active = {gate.gate for gate in chart.activated_gates}
    selected = [gate for gate in GATE_TALENT_PRIORITY if gate in active]
    for gate in sorted(active):
        if gate not in selected:
            selected.append(gate)
        if len(selected) >= 8:
            break
    return tuple(selected[:8])


def _fallback_gate_module(gate: int) -> tuple[str, str, str]:
    card = get_gate_card(gate)
    if card is None:
        return ("Gift entry point", "This is a gate actually activated in the current chart, suitable as an entry point for observing your life.", "Do not assert it on its own, separated from type, authority and concrete situations.")
    gift = card.gifts[0] if card.gifts else f"Can form a stable contribution on the theme of “{card.title}”."
    shadow = card.shadows[0] if card.shadows else "When out of balance, it gets pulled off course by anxiety, proving yourself or outside pressure."
    return (card.title, gift, shadow)


def _open_center_chain(open_centers: tuple[str, ...]) -> str:
    parts: list[str] = []
    if "head" in open_centers or "ajna" in open_centers:
        parts.append("An open Head/Ajna amplifies outside questions into “I must figure this out right now”")
    if "root" in open_centers:
        parts.append("An open Root amplifies outside pressure into “I must finish this right now”")
    if "heart" in open_centers:
        parts.append("An open Will amplifies the pressure of worth into “I must prove myself”")
    if "throat" in open_centers:
        parts.append("An open Throat amplifies the pressure to be seen into “I must express it right now”")
    if "solar-plexus" in open_centers:
        parts.append("An open Emotional center amplifies other people’s fluctuations into “I must keep the situation stable”")
    if "spleen" in open_centers:
        parts.append("An open Spleen misreads familiarity as safety")
    if "g" in open_centers:
        parts.append("An open G Center lets environment and relationships strongly influence the sense of direction")
    if "sacral" in open_centers:
        parts.append("An open Sacral easily mistakes other people’s work rhythm for its own staying power")
    if not parts:
        return "This chart has few open centers; depletion chains are more likely to come from skipping your own strategy and authority, or using stable definition in the wrong situation."
    return " → ".join(parts) + ". Once this chain starts, pause commitments first, then return to the body’s authority and the real situation."


def _channel_focus_text(code: str) -> str:
    card = get_channel_card(code)
    if card is None:
        return "This is an energy pathway that recurs steadily in your body; well suited to observing in which situations it starts naturally."
    return card.focus.get("growth") or card.summary


def _gate_theme_sentence(gate: int) -> str:
    card = get_gate_card(gate)
    if card is None:
        return f"{gate}  is part of the current incarnation cross and needs to be observed together with actual activations and life situations."
    return f"{gate}  “{card.title}」：{card.summary}"


def _activation_gate(chart: HumanDesignChart, imprint: str, planet_code: str) -> int | None:
    data = chart.personality if imprint == "personality" else chart.design
    for activation in data.activations:
        if activation.planet_code == planet_code:
            return activation.gate
    return None


def _center_labels(chart: HumanDesignChart, *, defined: bool) -> tuple[str, ...]:
    return tuple(
        normalize_center_title(CENTER_LABELS.get(center.code, center.label))
        for center in chart.centers
        if center.defined is defined
    )


def _channel_summary(chart: HumanDesignChart) -> str:
    return "、".join(f"{channel.code}「{display_channel_label(channel.code) or channel.code}」" for channel in chart.channels)


def _has_channel(chart: HumanDesignChart, code: str) -> bool:
    return any(channel.code == code for channel in chart.channels)


def _has_gate(chart: HumanDesignChart, gate: int) -> bool:
    return any(item.gate == gate for item in chart.activated_gates)


def _active_gate_source_items(chart: HumanDesignChart, gates: tuple[int | None, ...]) -> tuple[tuple[str, object | None], ...]:
    active = {gate.gate for gate in chart.activated_gates}
    items: list[tuple[str, object | None]] = []
    seen: set[int] = set()
    for gate in gates:
        if gate is None or gate not in active or gate in seen:
            continue
        seen.add(gate)
        items.append(("gate", get_gate_card(gate)))
    return tuple(items)


def _channel_source_items(chart: HumanDesignChart) -> tuple[tuple[str, object | None], ...]:
    return tuple(("channel", get_channel_card(channel.code)) for channel in chart.channels)


def _open_center_source_items(chart: HumanDesignChart) -> tuple[tuple[str, object | None], ...]:
    return tuple(
        ("center", get_center_card(center.code))
        for center in chart.centers
        if not center.defined
    )


def _sources(*items: tuple[str, object | None]) -> tuple[SourceReference, ...]:
    sources: list[SourceReference] = []
    for kind, card in items:
        if card is None:
            continue
        sources.append(to_source_reference(kind, card))  # type: ignore[arg-type]
    return _unique_sources(tuple(sources))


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
