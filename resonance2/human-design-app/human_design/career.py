from __future__ import annotations

from dataclasses import dataclass

from .knowledge import (
    get_authority_card,
    get_center_card,
    get_channel_card,
    get_gate_card,
    get_profile_card,
    get_type_card,
    to_source_reference,
)
from .labels import display_authority, display_profile, display_type, normalize_center_title
from .schema import HumanDesignChart, JsonMixin, ReadingSection, SourceReference


@dataclass(frozen=True)
class CareerReport(JsonMixin):
    headline: str
    thesis: str
    sections: tuple[ReadingSection, ...]
    suggested_experiments: tuple[str, ...]
    chart: HumanDesignChart


def generate_career_report(chart: HumanDesignChart) -> CareerReport:
    type_label = display_type(chart.summary.type.code, chart.summary.type.label)
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    profile_label = display_profile(chart.summary.profile.code, chart.summary.profile.label)
    thesis = _career_thesis(chart, type_label, authority_label, profile_label)
    sections = (
        _thesis_section(chart, thesis),
        _money_engine_section(chart),
        _market_entry_section(chart),
        _role_section(chart),
        _distortion_loop_section(chart),
        _direction_filter_section(chart),
    )
    return CareerReport(
        headline=f"{profile_label} | {authority_label} {type_label} Career Deep Reading",
        thesis=thesis,
        sections=sections,
        suggested_experiments=(
            f"For the next 14 days, record only one thing: which work can be confirmed through “{authority_label}” and which your mind merely thinks you should do.",
            "Sort all your current projects into three kinds: worth long-term investment, short-term cash flow, and pure depletion; cut the pure depletion first.",
            "Let every new collaboration sit for 48 hours first; no need to prove your worth on the spot, and do not give long-term commitments on the spot.",
        ),
        chart=chart,
    )


def render_career_report_markdown(report: CareerReport) -> str:
    lines = ["# Human Design Career Deep Reading", "", report.headline, "", report.thesis]
    for section in report.sections:
        lines.extend(("", f"## {section.title}", section.summary))
        for bullet in section.bullets:
            lines.append(f"- {bullet}")
    lines.extend(("", "## 14-Day Experiment"))
    for item in report.suggested_experiments:
        lines.append(f"- {item}")
    return "\n".join(lines).strip() + "\n"


def career_report_sections(chart: HumanDesignChart) -> tuple[ReadingSection, ...]:
    return generate_career_report(chart).sections


def _career_thesis(
    chart: HumanDesignChart,
    type_label: str,
    authority_label: str,
    profile_label: str,
) -> str:
    defined_centers = tuple(center.code for center in chart.centers if center.defined)
    channel_codes = tuple(channel.code for channel in chart.channels)
    if defined_centers == ("g", "sacral") and channel_codes == ("02-14",):
        return (
            f"The core of your career is not finding a louder identity, but letting the sustained life force of “{type_label}”, the body response of “"
            f"「{authority_label}”, and the relational unfolding of “{profile_label}” all serve the same main course."
            "The 02-14 channel ties a sense of direction to the investment of resources; your real career advantage is continuously powering the right direction,"
            " and your real career risk is handing that continuous power to the wrong direction."
        )
    return (
        f"Your career judgment has to go back first to the basic mechanics of “{type_label} + {authority_label} + {profile_label}”,"
        f" and then look at the defined centers and actual channels ({_channel_summary(chart)}). Only once direction, energy and the way relationships unfold are aligned will career choices become stable."
    )


def _thesis_section(chart: HumanDesignChart, thesis: str) -> ReadingSection:
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    bullets = [
        "The career question in this chart is not about applying an industry label first, but about letting type, authority, profile and the defined structure jointly decide how you work.",
    ]
    if _has_channel(chart, "02-14"):
        bullets.append("The G Center and the Sacral Center are directly connected by 02-14, which means a sense of direction and sustainable energy supply must be looked at together.")
        bullets.append("You do not win by proving yourself on the spot, but by investing resources, time and attention over the long term into the same right path.")
    elif chart.channels:
        bullets.append(
            f"The currently defined channels are  {_channel_summary(chart)}; career positioning must start from these real, stable circuits and cannot use templates for channels that are not there."
        )
        bullets.append(f"Every long-term direction is first confirmed through “{authority_label}”, and only then are market prospects, relationship opportunities and business packaging considered.")
    else:
        bullets.append("There are currently no fixed channels; career stability depends more on the right environment, the right relationships and recognizing the pressure on open centers.")
        bullets.append(f"The more outside voices there are, the more “{authority_label}” needs to become the valve for entering opportunities and making long-term commitments.")
    sources = _sources(
        ("type", get_type_card(chart.summary.type.code)),
        ("authority", get_authority_card(chart.summary.authority.code)),
        ("profile", get_profile_card(chart.summary.profile.code)),
        *_channel_source_items(chart),
    )
    return ReadingSection(
        key="career-thesis",
        title="Career Proposition",
        summary=thesis,
        bullets=tuple(bullets),
        sources=sources,
    )


def _money_engine_section(chart: HumanDesignChart) -> ReadingSection:
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    profile_label = display_profile(chart.summary.profile.code, chart.summary.profile.label)
    bullets = [
        f"Money-making entry points pass through “{authority_label}” first: not every opportunity that looks profitable is worth long-term investment.",
        f"{profile_label} Your profile affects how the market sees you; your income structure should be designed to follow the way your learning, relationships and role unfold.",
    ]
    if chart.channels:
        bullets.append(f"Turn your defined channels ({_channel_summary(chart)}) into reusable assets: products, methods, case studies, content, service processes or client trust.")
    else:
        bullets.append("When there are no fixed channels, do not create a sense of stability by forcing high intensity; it suits you better to receive opportunities with clear boundaries, the right field and repeatable processes.")
    if _has_gate(chart, 14):
        bullets.append("Gate 14 emphasizes resource allocation: money does not simply come from being busy, but from concentrating resources on the directions that are truly worth it.")
    if _has_gate(chart, 29):
        bullets.append("Gate 29 emphasizes depth of commitment: once you say yes you easily go in completely, so a wrong commitment directly swallows your earning power.")
    if _has_gate(chart, 5):
        bullets.append("Gate 5 emphasizes rhythm: your income structure suits steady compounding better than relying long-term on on-the-spot bursts and high-frequency gigs.")
    if _has_open_center(chart, "heart"):
        bullets.append("An open Will Center makes you want to prove worth through results; this tempts you to take on lots of low-priced work, over-commit, and fill your sense of worth with busyness.")
    elif _has_defined_center(chart, "heart"):
        bullets.append("A defined Will Center is well suited to stating commitments, pricing and resource exchange clearly; the key is to commit only to what you are truly willing to carry.")
    return ReadingSection(
        key="career-money-engine",
        title="Money-Making Structure",
        summary=(
            "Your money-making structure is not about switching opportunities at high frequency, but about turning one ability, product or methodology that can keep growing over the long term into an asset."
            "For you, the most expensive thing is not a lack of ability, but investing ability in directions not worth powering long-term."
        ),
        bullets=tuple(bullets),
        sources=_sources(
            ("profile", get_profile_card(chart.summary.profile.code)),
            ("center", get_center_card("heart")),
            *_active_gate_source_items(chart, (14, 29, 5)),
            *_channel_source_items(chart),
        ),
    )


def _market_entry_section(chart: HumanDesignChart) -> ReadingSection:
    profile_label = display_profile(chart.summary.profile.code, chart.summary.profile.label)
    bullets = [
        f"{profile_label} ’s market entry point should be designed to follow your profile: you do not need to imitate everyone’s way of finding clients.",
    ]
    if _profile_has_line(chart, 2):
        bullets.append("Line 2 needs to mature in solitude: what is truly valuable often grows first in your own space, and is not suited to being torn apart by outside demand from the start.")
    if _profile_has_line(chart, 4):
        bullets.append("Line 4 unfolds through relationships: opportunities are better amplified from your network of acquaintances, word of mouth, fields of trust and long-term collaborations.")
    if _has_open_center(chart, "throat"):
        bullets.append("An open Throat Center is not suited to surviving long-term by grabbing the right to speak; it suits you better to let your work, products, methods and results speak for you.")
    elif _has_defined_center(chart, "throat"):
        bullets.append("A defined Throat Center is well suited to turning expression into a stable outlet; the key is to let expression serve your positioning instead of being pulled along by outside rhythms.")
    if _has_gate(chart, 13):
        bullets.append("Gate 13 is well suited to user research, interviews, consulting, community, education and building up content, because you can hear the threads behind experience.")
    if _has_gate(chart, 17):
        bullets.append("Gate 17 is well suited to strategy, analysis, teaching and producing frameworks, but it must accept verification and cannot treat opinions as final truth.")
    return ReadingSection(
        key="career-market-entry",
        title="Opportunity Entry Points",
        summary=(
            "You are not the type who pushes hard into unfamiliar markets; you are more the type who first lets an ability mature, then gets seen through the right network of relationships."
            "Your market entry point is not about being louder, but about being more trustworthy."
        ),
        bullets=tuple(bullets),
        sources=_sources(
            ("profile", get_profile_card(chart.summary.profile.code)),
            ("center", get_center_card("throat")),
            *_active_gate_source_items(chart, (13, 17)),
        ),
    )


def _role_section(chart: HumanDesignChart) -> ReadingSection:
    type_label = display_type(chart.summary.type.code, chart.summary.type.label)
    role_fragments = [
        f"How you work: first choose environments and rhythm according to the energy mechanics of “{type_label}”; do not judge whether something suits you only by the job title.",
        "Method distiller: distills reusable structures from user stories, field experience and complex information.",
        "Long-term builder: keeps refining products, content, services or systems around the same theme.",
    ]
    for channel in chart.channels[:3]:
        card = get_channel_card(channel.code)
        if card and card.focus.get("career"):
            role_fragments.append(f"Channel {channel.code}：{card.focus['career']}")
        else:
            role_fragments.append(f"Channel {channel.code}: this is a career circuit you can call on steadily, well suited to being developed into a role advantage.")
    if not chart.channels:
        role_fragments.append("When there are no fixed channels, career position should not be locked in with hard labels; it needs to be stabilized more through matching the field, screening projects and managing boundaries.")
    if _has_gate(chart, 7):
        role_fragments.append("Collective sense of direction: Gate 7 makes you naturally observe where a team or group should go.")
    if _has_gate(chart, 13):
        role_fragments.append("Listener of experience: Gate 13 makes you well suited to absorbing stories, understanding context, and distilling experience into insight.")
    if _has_gate(chart, 17):
        role_fragments.append("Structurer of viewpoints: Gate 17 makes you well suited to producing frameworks, analysis and strategy, but it needs real-world verification.")
    return ReadingSection(
        key="career-role-architecture",
        title="Career Position",
        summary=(
            "Your career position must start from your real defined structure."
            "If you put yourself long-term in a position that goes against your type, authority and channels, the core abilities in your chart get flattened."
        ),
        bullets=tuple(role_fragments),
        sources=_sources(
            ("type", get_type_card(chart.summary.type.code)),
            *_channel_source_items(chart),
            *_active_gate_source_items(chart, (7, 13, 17)),
        ),
    )


def _distortion_loop_section(chart: HumanDesignChart) -> ReadingSection:
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    loop_parts: list[str] = []
    if _has_open_center(chart, "head") or _has_open_center(chart, "ajna"):
        loop_parts.append("An open Head/Ajna easily dresses anxiety up as something that must be figured out right now")
    if _has_open_center(chart, "root"):
        loop_parts.append("An open Root easily amplifies outside pressure into needing to solve it immediately")
    if _has_open_center(chart, "heart"):
        loop_parts.append("An open Will easily uses results, price or commitments to prove you are worth something")
    if _has_open_center(chart, "throat"):
        loop_parts.append("An open Throat Center easily grabs at expression and opportunities in order to be seen")
    if _has_gate(chart, 29):
        loop_parts.append("Gate 29 can make you say yes all the way at the wrong time")
    has_gate_63 = _has_gate(chart, 63)
    has_gate_64 = _has_gate(chart, 64)
    if has_gate_63 and has_gate_64:
        loop_parts.append("The pressure of 63/64 can push doubt and confusion into over-analysis")
    elif has_gate_63:
        loop_parts.append("The doubt pressure of Gate 63 can push the need for verification into over-analysis")
    elif has_gate_64:
        loop_parts.append("The confusion pressure of Gate 64 can push not being able to think it through into over-analysis")
    loop = "，".join(loop_parts) if loop_parts else "Career misjudgments in this chart are more likely to come from skipping your own authority, being carried off by outside rhythms, or mistaking a short-term opportunity for a long-term direction"
    bullets = [
        f"Step one: first distinguish whether the current decision comes from “{authority_label}”, or from anxiety, the need to prove yourself, fear of missing out and outside pressure.",
        "Step two: any decision that affects long-term direction, pricing or partnerships should not be made on the spot when pressure is at its highest.",
        "Step three: write commitments as a clearly bounded scope, period, deliverables and exit conditions, rather than a vague “I can do it.”",
    ]
    if _has_gate(chart, 29):
        bullets.append("If Gate 29 is activated, be especially careful not to say yes in the moment and then be bound to the wrong project long-term.")
    else:
        bullets.append("Even if no strong commitment theme is activated, avoid letting short-term excitement replace judgment about long-term direction.")
    bullets.append("What you really need to practice is not working harder, but recognizing, before you commit, whether the misjudgment chain has started.")
    return ReadingSection(
        key="career-distortion-loop",
        title="Career Misjudgment Loop",
        summary=(
            f"{loop}. This creates a very hidden career trap: it is not that you cannot succeed, but that you may do things that do not belong to you very conscientiously."
        ),
        bullets=tuple(bullets),
        sources=_sources(
            *_open_center_source_items(chart, ("head", "ajna", "root", "heart", "throat")),
            *_active_gate_source_items(chart, (29, 63, 64)),
            ("authority", get_authority_card(chart.summary.authority.code)),
        ),
    )


def _direction_filter_section(chart: HumanDesignChart) -> ReadingSection:
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    bullets = [
        f"Authority threshold: can this be confirmed through “{authority_label}”, rather than the mind thinking you should?",
        "Commitment threshold: if it asks you to keep doing it for two or three years, would you still be willing to put your life force into it?",
        "Asset threshold: can it be built up into products, content, methods, client trust, data or systems?",
        "Expression threshold: does it let you speak through your work and structure, instead of forcing you to perform on the spot long-term?",
        "Relationship threshold: can it enter your network of trust, so opportunities get amplified through the right people and fields?",
        "Cost threshold: does it keep triggering proving yourself, rushing, fear of missing out and over-commitment?",
    ]
    if _has_channel(chart, "02-14"):
        summary = (
            "When you choose a direction you cannot look only at prospects and income; first check whether it is worthy of the long-term resource investment of 02-14."
            "For you, the bigger the opportunity in the wrong direction, the bigger the loss."
        )
        bullets.insert(1, "Resource threshold: is it worth 02-14 continually investing time, money, people, attention and execution?")
    else:
        summary = (
            "When you choose a direction you cannot look only at prospects and income; first check whether it fits your authority, profile, defined centers and real channels."
            "For you, the bigger the opportunity in the wrong direction, the higher the cost of correcting it later."
        )
    return ReadingSection(
        key="career-direction-filter",
        title="Direction Screening Thresholds",
        summary=summary,
        bullets=tuple(bullets),
        sources=_sources(
            ("authority", get_authority_card(chart.summary.authority.code)),
            ("profile", get_profile_card(chart.summary.profile.code)),
            *_channel_source_items(chart),
            *_active_gate_source_items(chart, (14, 29)),
        ),
    )


def _has_channel(chart: HumanDesignChart, code: str) -> bool:
    return any(channel.code == code for channel in chart.channels)


def _has_gate(chart: HumanDesignChart, gate: int) -> bool:
    return any(item.gate == gate for item in chart.activated_gates)


def _has_open_center(chart: HumanDesignChart, code: str) -> bool:
    return any(center.code == code and not center.defined for center in chart.centers)


def _has_defined_center(chart: HumanDesignChart, code: str) -> bool:
    return any(center.code == code and center.defined for center in chart.centers)


def _profile_has_line(chart: HumanDesignChart, line: int) -> bool:
    return str(line) in chart.summary.profile.code.split("-")


def _channel_summary(chart: HumanDesignChart) -> str:
    return ", ".join(channel.code for channel in chart.channels) or "No fixed channels"


def _channel_source_items(chart: HumanDesignChart) -> tuple[tuple[str, object], ...]:
    return tuple(("channel", get_channel_card(channel.code)) for channel in chart.channels)


def _active_gate_source_items(
    chart: HumanDesignChart,
    gates: tuple[int, ...],
) -> tuple[tuple[str, object], ...]:
    return tuple(("gate", get_gate_card(gate)) for gate in gates if _has_gate(chart, gate))


def _open_center_source_items(
    chart: HumanDesignChart,
    center_codes: tuple[str, ...],
) -> tuple[tuple[str, object], ...]:
    return tuple(("center", get_center_card(code)) for code in center_codes if _has_open_center(chart, code))


def _sources(*items) -> tuple[SourceReference, ...]:
    seen: set[tuple[str, str, str]] = set()
    sources: list[SourceReference] = []
    for kind, card in items:
        if card is None:
            continue
        source = to_source_reference(kind, card)
        key = (source.kind, source.code, source.path)
        if key in seen:
            continue
        seen.add(key)
        title = normalize_center_title(source.title) if kind == "center" else source.title
        sources.append(
            SourceReference(
                kind=source.kind,
                code=source.code,
                title=title,
                path=source.path,
            )
        )
    return tuple(sources)
