from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime

from .labels import (
    CENTER_LABELS,
    display_authority,
    display_authority_professional,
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
from .research_corpus import (
    atoms_by_id,
    build_prompt_pack,
    load_interpretation_rules,
    normalize_map_type,
    sources_by_id,
)
from .report_maps import build_report_sections
from .schema import (
    HumanDesignChart,
    InterpretationMapItem,
    InterpretationMapPackage,
    InterpretationMapSection,
    InterpretationRule,
    KnowledgeAtom,
    SourceCard,
    SourceReference,
)
from .session import followups_by_depth, normalize_depth
from .version import VERSION

MAP_TITLES = {
    "body": ("Body Report", "Understand how you make decisions, how you use energy, and how you return to your own rhythm when pressure comes."),
    "channels": ("Channel Report", "Understand the abilities each channel brings, and how those abilities work together in real life."),
    "wealth": ("Wealth Report", "Understand how you create value, which abilities can become income, and which commitments most easily leave you busy for nothing."),
    "talent": ("Gifts Report", "Understand what you naturally know how to do, why you easily overlook it, and how to practice existing abilities into signature work."),
    "relationship": ("Relationship Report", "Understand how you get close to someone, where you most easily lose yourself, and what way of being together suits you better."),
    "mission": ("Life Direction Report", "Understand the life themes you meet again and again, and how they are slowly lived out through real abilities and everyday choices."),
    "professional": ("Professional Information", "List type, Strategy, Authority, profile, definition, centers and channels clearly, as the basis for every interpretation."),
}

SECTION_TITLES = {
    "body": ("How your body works", "See when you are strong, when you are carried off by the outside, and how the body returns to stability."),
    "channels": ("How channels form abilities", "Not just explaining the names, but also the mature state, common misuse and real-life practice."),
    "wealth": ("Where wealth comes from", "See how resources, commitments and your main course connect into a way of earning money, rather than just giving an industry label."),
    "talent": ("How gifts form", "See how lines, channels and key gates layer into abilities that can be trained."),
    "relationship": ("How relationships align", "See how you connect, how you are influenced, and what relationships make you more like yourself."),
    "mission": ("How to walk your life’s main line", "See how you enter the right things, and then let a long-term mission grow out of action."),
    "professional": ("Personal Human Design Summary", "Your core configuration is listed here, so you can check where each part of the reading comes from."),
}

MAP_FOLLOWUPS = {
    "body": (
        "How do I train my Sacral response?",
        "Which open center am I most easily carried off by?",
        "What should I check first when my energy is low?",
    ),
    "channels": (
        "Which channel is most worth training first into my signature ability?",
        "How do these channels work together within the same job?",
        "Which channel am I most likely misusing right now?",
    ),
    "wealth": (
        "What way of earning money suits me best?",
        "Which collaborations or clients drain me most easily?",
        "How should I set my pricing and commitment boundaries?",
    ),
    "talent": (
        "Which gift does my profile most easily make me overlook?",
        "Which defined channel is most worth training first into signature work?",
        "How do I train an ability that is naturally at eighty points up to one hundred?",
    ),
    "relationship": (
        "What kind of person suits me best?",
        "Which emotions most easily carry me away in relationships?",
        "How should I express boundaries in an intimate relationship?",
    ),
    "mission": (
        "How does my life mission land as a concrete direction?",
        "Where is frustration reminding me that I have gone off course?",
        "How do I tell whether an opportunity is on my main line?",
    ),
    "professional": (
        "What does each of these professional configurations represent?",
        "Which structures are most worth interpreting first?",
        "How can these configurations be observed in daily life?",
    ),
}

DEEP_DIAGNOSIS_RULE_IDS = {
    "body.sacral-response-training",
    "body.open-pressure-chain",
    "wealth.02-14-main-track",
    "wealth.promise-boundary",
    "talent.profile-24",
    "talent.consciousness-cross",
    "relationship.emotional-boundary",
    "relationship.network-fit",
    "mission.generator-cross",
}


def build_interpretation_map(
    chart: HumanDesignChart,
    *,
    map_type: str = "talent",
    depth: str = "deep",
    chart_id: str | None = None,
) -> InterpretationMapPackage:
    map_key = normalize_map_type(map_type)
    depth_key = normalize_depth(depth)
    chart_keys = _chart_keys(chart)
    selected_rules = tuple(
        rule
        for rule in load_interpretation_rules()
        if rule.map_type == map_key
        and rule.rule_id != "professional.fact-traceability"
        and _rule_matches(rule, chart_keys)
    )
    # 无匹配规则时诚实地返回空内容，绝不回落 professional（开发者方法论）——
    # 那会把元信息污染当成用户内容渲染（P0 硬 bug，勿恢复）。

    atom_lookup = atoms_by_id()
    source_lookup = sources_by_id()
    atom_ids = _unique(
        atom_id
        for rule in selected_rules
        for atom_id in rule.source_atom_ids
        if atom_id in atom_lookup
    )
    retrieved_atoms = tuple(atom_lookup[atom_id] for atom_id in atom_ids)
    source_cards = _source_cards_for_atoms(retrieved_atoms, source_lookup)
    prompt_pack = build_prompt_pack(
        map_key,
        atom_ids=tuple(atom.atom_id for atom in retrieved_atoms),
        rule_ids=tuple(rule.rule_id for rule in selected_rules),
    )
    title, description = _map_identity(map_key, chart)

    return InterpretationMapPackage(
        generated_at_utc=datetime.now(UTC).isoformat(),
        product_version=VERSION,
        map_type=map_key,
        title=title,
        description=description,
        chart_id=chart_id,
        professional_facts=_professional_facts(chart),
        sections=_build_sections(map_key, chart, selected_rules, atom_lookup, source_lookup, depth_key),
        prompt_pack=prompt_pack,
        retrieved_knowledge=retrieved_atoms,
        sources=source_cards,
        suggested_questions=followups_by_depth(_suggested_questions(map_key, chart), depth_key),
        chart=chart,
    )


def map_type_from_focus(focus: str | None) -> str:
    return {
        "growth": "body",
        "career": "wealth",
        "talent": "talent",
        "relationship": "relationship",
        "decision": "mission",
        "overview": "professional",
    }.get(focus or "", "talent")


def _map_identity(map_key: str, chart: HumanDesignChart) -> tuple[str, str]:
    title, description = MAP_TITLES[map_key]
    if map_key != "channels":
        return title, description
    if not chart.channels:
        return title, "Understand why your abilities depend more on being connected through people and environments, and how to recognize the fields that suit you."
    if len(chart.channels) == 1:
        return title, "Understand this stable line of ability, then see how it matures through your profile and enters reality at the right time."
    return title, description


def _suggested_questions(map_key: str, chart: HumanDesignChart) -> tuple[str, ...]:
    summary = _summary(chart)
    first_channel = next(iter(chart.channels), None)
    channel_name = (
        f"{first_channel.code}「{display_channel_label(first_channel.code, first_channel.label)}」"
        if first_channel
        else "The abilities of mine that light up in different environments"
    )
    first_open = next((center for center in chart.centers if not center.defined), None)
    open_name = normalize_center_title(CENTER_LABELS.get(first_open.code, first_open.label)) if first_open else "Stable centers"
    if not chart.channels:
        channel_questions = (
            "Which people and environments most easily light up my abilities?",
            "Without fixed channels, how do I recognize abilities I can develop repeatedly?",
            "Take one real example of mine and help me judge what environmental conditions let me perform at the time.",
        )
    elif len(chart.channels) == 1:
        channel_questions = (
            f"{channel_name} is most likely to show up in my life how?",
            f"{channel_name} how does it become an ability others want to choose?",
            "Take one real example of mine and help me recognize whether this channel was used correctly.",
        )
    else:
        channel_questions = (
            f"{channel_name} is most likely to show up in my life how?",
            "How do my several channels combine into an ability others want to choose?",
            "Take one real example of mine and help me recognize which channel was at work.",
        )
    questions = {
        "body": (
            f"How should I train my  {display_authority_professional(chart.summary.authority.code, summary['authority'])} ?",
            f"{open_name} is most likely to carry me off in what situations?",
            "Take my most recent low-energy moment and help me judge where the pressure chain started.",
        ),
        "channels": channel_questions,
        "wealth": (
            f"{channel_name} how is it best turned into income?",
            "Of my current pricing and commitment boundaries, which one most needs changing first?",
            "Based on my real work, help me choose a 30-day wealth main line.",
        ),
        "talent": (
            f"How should I train my {summary['profile']} which gift does it most easily make me overlook?",
            f"{channel_name} how is it trained from natural ability into signature work?",
            "What might be an ability where I already have an eighty-point foundation but have never seriously developed it?",
        ),
        "relationship": (
            f"{open_name} what does it make me mistake for love in relationships?",
            f"{summary['profile']} what rhythm of intimacy and solitude does it need?",
            "Take a real relationship and help me analyze what I am carrying for the other person.",
        ),
        "mission": (
            f"「{summary['incarnation_cross']}” might show up again and again in my experience how?",
            f"{channel_name} how does it become an ability for landing my mission?",
            "Based on my experience over the past three years, help me find repeated evidence of my mission’s main line.",
        ),
        "professional": MAP_FOLLOWUPS["professional"],
    }
    return questions[map_key]


def map_context_text(
    package: InterpretationMapPackage,
    *,
    selected_item_key: str | None = None,
    max_chars: int = 9000,
) -> str:
    lines = [
        f"Map: {package.title}",
        package.description,
        "",
        "Professional facts: ",
        *[f"- {fact}" for fact in package.professional_facts],
        "",
        "Citable map entries: ",
    ]
    selected_item = _find_item(package, selected_item_key)
    if selected_item is not None:
        lines.append("## Item the user is currently expanding")
        lines.append(f"### {selected_item.title}")
        lines.append("Basis: " + "；".join(selected_item.chart_basis))
        lines.append(selected_item.user_language)
        _append_diagnosis_context(lines, selected_item)
        lines.append("")
    for section in package.sections:
        lines.append(f"## {section.title}")
        for item in section.items:
            lines.append(f"### {item.title}")
            lines.append("Basis: " + "；".join(item.chart_basis))
            lines.append(item.user_language)
            _append_diagnosis_context(lines, item)
            if item.common_blocks:
                lines.append("Common blockages: " + "；".join(item.common_blocks))
            if item.practices:
                lines.append("Practice: " + "；".join(item.practices))
    text = "\n".join(lines).strip()
    if len(text) <= max_chars:
        return text
    return text[:max_chars].rstrip() + "\n\n[map context truncated]"


def _find_item(package: InterpretationMapPackage, item_key: str | None) -> InterpretationMapItem | None:
    if not item_key:
        return None
    for section in package.sections:
        for item in section.items:
            if item.key == item_key:
                return item
    return None


def _append_diagnosis_context(lines: list[str], item: InterpretationMapItem) -> None:
    lines.append(f"Depth of diagnosis: {item.diagnosis_depth}")
    if item.embodied_expression:
        lines.append("Lived out: " + "；".join(item.embodied_expression))
    if item.blind_spots:
        lines.append("Blind spot: " + "；".join(item.blind_spots))
    if item.stuck_patterns:
        lines.append("Stuck state: " + "；".join(item.stuck_patterns))
    if item.stuck_causes:
        lines.append("Why it gets stuck: " + "；".join(item.stuck_causes))


def _build_sections(
    map_key: str,
    chart: HumanDesignChart,
    selected_rules: tuple[InterpretationRule, ...],
    atom_lookup: dict[str, KnowledgeAtom],
    source_lookup: dict[str, SourceCard],
    depth: str,
) -> tuple[InterpretationMapSection, ...]:
    if map_key == "professional":
        section_title, intro = SECTION_TITLES[map_key]
        sections = (
            InterpretationMapSection(
                key=f"{map_key}-core",
                title=section_title,
                intro=intro,
                items=(_professional_detail_item(chart),),
            ),
        )
    else:
        sections = build_report_sections(map_key, chart)
    return _sections_for_depth(sections, depth)


def _sections_for_depth(
    sections: tuple[InterpretationMapSection, ...],
    depth: str,
) -> tuple[InterpretationMapSection, ...]:
    if depth == "deep":
        return sections

    selected_sections = sections[:2] if depth == "brief" else sections
    projected = []
    for section in selected_sections:
        selected_items = section.items[:2] if depth == "brief" else section.items
        projected.append(
            replace(
                section,
                items=tuple(_item_for_depth(item, depth) for item in selected_items),
            )
        )
    return tuple(projected)


def _item_for_depth(item: InterpretationMapItem, depth: str) -> InterpretationMapItem:
    if item.diagnosis_depth == "trace":
        return item
    if depth == "brief":
        return replace(
            item,
            diagnosis_depth="trace",
            life_scenes=(),
            embodied_expression=(),
            blind_spots=(),
            stuck_patterns=(),
            stuck_causes=(),
            common_blocks=(),
            practices=item.practices[:1],
            followup_questions=item.followup_questions[:1],
        )
    return replace(
        item,
        diagnosis_depth="standard",
        life_scenes=item.life_scenes[:1],
        embodied_expression=item.embodied_expression[:1],
        blind_spots=item.blind_spots[:1],
        stuck_patterns=item.stuck_patterns[:1],
        stuck_causes=(),
        common_blocks=(),
        practices=item.practices[:1],
        followup_questions=item.followup_questions[:2],
    )


def _rule_to_item(
    rule: InterpretationRule,
    chart: HumanDesignChart,
    atom_lookup: dict[str, KnowledgeAtom],
    source_lookup: dict[str, SourceCard],
    depth: str,
) -> InterpretationMapItem:
    atoms = tuple(atom_lookup[atom_id] for atom_id in rule.source_atom_ids if atom_id in atom_lookup)
    chart_basis = _basis_for_rule(rule, chart, atoms)
    sources = _source_references_for_atoms(atoms, source_lookup)
    return InterpretationMapItem(
        key=rule.rule_id,
        title=rule.title,
        subtitle=_subtitle_for_rule(rule, chart),
        diagnosis_depth=_diagnosis_depth(rule),
        chart_basis=chart_basis,
        professional_basis=_clean_professional_basis(rule.professional_basis),
        user_language=_expanded_user_language(rule, chart, atoms, depth),
        life_scenes=_life_scenes(rule, chart),
        embodied_expression=_embodied_expression(rule, chart),
        blind_spots=_blind_spots(rule, chart),
        stuck_patterns=_stuck_patterns(rule, chart),
        stuck_causes=_stuck_causes(rule, chart),
        common_blocks=_common_blocks(rule, chart),
        practices=(rule.practice_template, *_extra_practices(rule, chart)),
        followup_questions=_item_followups(rule),
        source_atom_ids=rule.source_atom_ids,
        sources=sources,
    )


def _professional_detail_item(chart: HumanDesignChart) -> InterpretationMapItem:
    summary = _summary(chart)
    personality_sun = next((item for item in chart.personality.activations if item.planet_code == "sun"), None)
    design_sun = next((item for item in chart.design.activations if item.planet_code == "sun"), None)
    chart_basis = _professional_facts(chart)
    if personality_sun and design_sun:
        chart_basis = (
            *chart_basis,
            f"Personality Sun: {personality_sun.gate}.{personality_sun.line}",
            f"Design Sun: {design_sun.gate}.{design_sun.line}",
        )
    user_language = (
        "The summary of this chart is the starting point for understanding how you act, make decisions and use your gifts."
        f"Your type is {summary['type']}, your Strategy is {summary['strategy']}，"
        f"Your Authority is {display_authority_professional(chart.summary.authority.code, summary['authority'])}，"
        f"Your profile is {summary['profile']}. Understand these together first, then look at the centers and channels;"
        " that will come closer to how you really operate than remembering a single label."
    )
    return InterpretationMapItem(
        key="professional.chart-facts",
        title="Fact list for this chart",
        subtitle="Your core configuration, centers and channels",
        diagnosis_depth="trace",
        chart_basis=chart_basis,
        professional_basis="",
        user_language=user_language,
        life_scenes=("When you want to understand a recurring pattern in your life, come back and see which configurations it relates to.",),
        embodied_expression=(),
        blind_spots=("Remembering only one favorite label can overlook how the other configurations modify it.",),
        stuck_patterns=("Knowing many terms, but not putting them back into real choices, body states and relationship situations.",),
        stuck_causes=(),
        common_blocks=("Treating terms as labels of fate, rather than angles of observation.",),
        practices=("First observe how one configuration shows up in real situations this week, without rushing to define yourself.",),
        followup_questions=("How do the three most central configurations of my chart work together?", "Which centers and channels most affect my daily choices?"),
        source_atom_ids=("chart.fact-first",),
        sources=(
            SourceReference(
                kind="research",
                code="jovian-chart-kb",
                title="What is a Human Design Chart?",
                path="https://support.jovianarchive.com/hc/en-us/articles/15883298680465-What-is-a-Human-Design-Chart",
            ),
        ),
    )


def _whole_chart_item(map_key: str, chart: HumanDesignChart) -> InterpretationMapItem:
    """Build one always-present, chart-specific synthesis item for each user map."""
    summary = _summary(chart)
    defined = "、".join(_center_labels(chart, defined=True)) or "Centers with no fixed definition"
    open_centers = "、".join(_center_labels(chart, defined=False)) or "Few open centers"
    channel_list = "、".join(
        f"{channel.code}「{display_channel_label(channel.code, channel.label)}」"
        for channel in chart.channels
    )
    channels = channel_list or "No fixed channels"
    wealth_channel_text = (
        f"Your path to wealth has to start from your real lines of ability: {channels}。"
        "They represent the abilities you more easily call on repeatedly and that build work and reputation"
        if channel_list
        else "There are no fixed channels in your chart; your ability to create wealth is lit up more visibly by your collaborators and environment, and choosing the right field matters more than forcing yourself to produce steadily"
    )
    talent_channel_text = (
        f"{channels}shows which lines of ability in the body are more stable"
        if channel_list
        else "Having no fixed channels means abilities are more easily switched on with the right people and in the right fields"
    )
    mission_channel_text = (
        f"{channels}are the abilities you can use sustainably when landing your mission"
        if channel_list
        else "landing your mission depends more on the right environment, collaborations and the abilities lit up in the moment"
    )
    basis = (
        f"Type: {summary['type']}",
        f"Strategy：{summary['strategy']}",
        f"Authority：{display_authority_professional(chart.summary.authority.code, summary['authority'])}",
        f"Profile: {summary['profile']}",
        f"Defined centers: {defined}",
        f"Open centers: {open_centers}",
        f"Defined channels: {channels}",
    )
    content = {
        "body": {
            "title": "Your body’s user manual",
            "subtitle": f"{summary['type']} · {summary['strategy']} · {display_authority_professional(chart.summary.authority.code, summary['authority'])}",
            "user": f"Your body is not something pushed forward by willpower all the time; it first enters things according to “{summary['strategy']}”, then uses its own way of deciding to confirm whether to continue.{defined} are your more stable body resources;{open_centers} more easily take on the pressure of the environment and other people.",
            "life": ("When taking on work, accepting invitations, entering relationships or when the body suddenly has no energy, first distinguish whether this is your own signal or the pressure of the situation.",),
            "embodied": (f"When lived out, you will use {defined} on things that genuinely get a response; even if tired afterward, your body is still close to {summary['signature']}。",),
            "blind": (f"What is most easily overlooked is the amplifying effect of open centers: {open_centers} can make other people’s anxiety, rhythm or expectations look like your own tasks.",),
            "stuck": (f"When stuck, the common bodily feeling is {summary['not_self_theme']}, rushing, pushing through, or finishing what the mind thinks should be done even though you have no energy.",),
            "cause": (f"Chart mechanics: open centers amplify signals from the field; real situation: when someone pushes or things pile up, you may skip “{summary['strategy']}” and commit directly.",),
            "practice": ("For seven days in a row, record three small things: the body’s first reaction, the actual choice, and the change in energy afterward.",),
        },
        "wealth": {
            "title": "Your resources and way of earning money",
            "subtitle": "Look at stable abilities first, then at commitment boundaries",
            "user": f"{wealth_channel_text}；「{summary['strategy']}” decides how opportunities come in, and Authority decides whether money, time and attention are worth investing.",
            "life": ("When facing projects, clients, quotes and collaborations, ask not only how much you can earn, but also whether this will build methods, case studies and long-term trust.",),
            "embodied": ("When lived out, you concentrate resources on a few directions that can compound, your quotes and delivery boundaries are clear, and you do not trade over-commitment for recognition.",),
            "blind": (f"{open_centers}When triggered, you may take on responsibilities you should not, in order to prove your worth, keep up the pace or avoid conflict.",),
            "stuck": ("When stuck, there are many projects at once, the main line is blurry, payment and energy are out of proportion, and the busier you get the less sure you are of what you are building.",),
            "cause": ("Chart mechanics: stable channels need to be used repeatedly in the right direction; real situation: taking work only because the price is high or others expect it sends resources in directions the body has not confirmed.",),
            "practice": ("Write three things for each current project: does the body respond, can it build assets, is the commitment sustainable; if two of the three are missing, renegotiate the boundaries.",),
        },
        "talent": {
            "title": "Your combination of gifts",
            "subtitle": f"{summary['profile']}  growth path ·  {channels}",
            "user": f"Your gifts cannot be summed up with a single label.{summary['profile']} describes how gifts are matured and seen,{talent_channel_text}, while your defined centers decide which resources you can call on long-term. What is truly worth developing is the ability others repeatedly recognize, yet which feels natural to you.",
            "life": ("When people around you have said many times that you are especially smooth at a certain kind of thing, do not skip past it right away; first turn it into a piece of work, a case study or a repeatable method.",),
            "embodied": ("When lived out, you no longer go around learning what others are already good at; you take the abilities where you already have an eighty-point foundation and push them to one hundred through practice and real delivery.",),
            "blind": ("What you naturally know how to do is usually the easiest to underestimate; you may spend a lot of time filling in abilities others are good at, without continually refining your own strengths.",),
            "stuck": ("When stuck, you feel you know a lot but have no signature work; your knowledge keeps growing, yet others still cannot say what your most irreplaceable ability is.",),
            "cause": (f"Chart mechanics: {summary['profile']} needs gifts to mature along your own role’s path; real situation: exposing a half-ripe ability too early, or never accepting the right calling, leaves gifts stuck at the stage of potential.",),
            "practice": ("List three things people often come to you to do that you do not find hard; choose one and produce work on it for four weeks in a row while collecting feedback.",),
        },
        "relationship": {
            "title": "Your relationship user manual",
            "subtitle": f"{summary['profile']} · {summary['definition']}",
            "user": f"The relationships that suit you are not just the intense ones, but ones where the other person respects the rhythm of your “{summary['strategy']}” and does not use emotions or expectations to make decisions for you.{summary['definition']} describes how you feel connected in relationships, while open centers show where you are most easily carried off.",
            "life": ("In conflict, in commitment and in deciding whether to continue a relationship, first leave the field of strong emotion, then see whether the body is still willing to come close.",),
            "embodied": ("When lived out, you can connect and still keep your own rhythm; relationships make you more like yourself, not better at playing the person the other needs.",),
            "blind": (f"{open_centers} makes it easier for you to amplify the other person’s state, and to mistake soothing, proving or going along for love.",),
            "stuck": ("When stuck, it is common to agree on the spot and regret it later, or to suppress real needs long-term to keep the relationship, and then suddenly withdraw.",),
            "cause": ("Chart mechanics: open centers increase the influence of the relational field; real situation: when the other person is disappointed, angry or pushing, you may deal with their feelings first and forget to confirm your own answer.",),
            "practice": ("Before the next important relationship decision, say “I need a little time to confirm,” and answer after you have left the scene.",),
        },
        "mission": {
            "title": "How your mission is lived out",
            "subtitle": summary["incarnation_cross"],
            "user": f"The name of your life mission comes from the incarnation cross “{summary['incarnation_cross']}”. It is not a grand task that must be completed immediately, but a theme you meet again and again in one right choice after another, gradually forming a contribution.{mission_channel_text}。",
            "life": ("Look back at the most alive projects and relationships of the past three years and find what people they all served and what problems they solved.",),
            "embodied": (f"When lived out, you will not chase a “sense of mission” to prove yourself, but follow “{summary['strategy']}” into the right things and let long-term action naturally grow into a direction.",),
            "blind": ("Understanding mission as a title, an industry or a single answer makes you overlook the next step the body is truly willing to invest in right now.",),
            "stuck": (f"When stuck, you keep changing direction and chasing grand meaning, yet in daily action you repeatedly feel {summary['not_self_theme']}。",),
            "cause": ("Chart mechanics: the incarnation cross has to be lived out through type, profile and channels; real situation: without real opportunities and the body’s confirmation, the mind first invents a life plan that looks correct.",),
            "practice": ("Choose one main line the body responds to and do it for ninety days; do not ask whether it is your lifelong mission, just observe whether it keeps bringing life force, a build-up of ability and real contribution.",),
        },
    }[map_key]
    return InterpretationMapItem(
        key=f"{map_key}.whole-chart",
        title=content["title"],
        subtitle=content["subtitle"],
        diagnosis_depth="deep",
        chart_basis=basis,
        professional_basis="",
        user_language=content["user"],
        life_scenes=content["life"],
        embodied_expression=content["embodied"],
        blind_spots=content["blind"],
        stuck_patterns=content["stuck"],
        stuck_causes=content["cause"],
        common_blocks=(),
        practices=content["practice"],
        followup_questions=MAP_FOLLOWUPS[map_key][:2],
        source_atom_ids=(),
        sources=(),
    )
# 开发者方法论口吻的标记词：professional_basis 命中任何一个即不渲染该块（返回空串）。
_METHODOLOGY_MARKERS = (
    "chart facts",
    "Professional information must",
    "The professional basis must",
    "to make it easier later",
    "return to the chart facts",
    "Knowledge atoms",
    "rule_id",
    "product value",
    "gate and line interpretation",
    "Did the system make anything up",
    "must be calculated first",
    "chart facts must exist first",
)


def _clean_professional_basis(text: str) -> str:
    lowered = (text or "").lower()
    if any(marker in lowered for marker in _METHODOLOGY_MARKERS):
        return ""
    return text or ""


def _diagnosis_depth(rule: InterpretationRule) -> str:
    if rule.rule_id in DEEP_DIAGNOSIS_RULE_IDS:
        return "deep"
    if rule.map_type == "professional":
        return "trace"
    return "standard"


def _chart_keys(chart: HumanDesignChart) -> set[str]:
    keys = {
        "chart",
        "all",
        f"type:{chart.summary.type.code}",
        f"strategy:{chart.summary.strategy.code}",
        f"authority:{chart.summary.authority.code}",
        f"profile:{chart.summary.profile.code}",
        f"definition:{chart.summary.definition.code}",
    }
    if "Consciousness" in chart.summary.incarnation_cross.label or "Consciousness" in chart.summary.incarnation_cross.label:
        keys.add("cross:Right Angle Cross of Consciousness")
    for center in chart.centers:
        state = "defined" if center.defined else "open"
        keys.add(f"center:{center.code}:{state}")
    for channel in chart.channels:
        keys.add(f"channel:{channel.code}")
    for gate in chart.activated_gates:
        keys.add(f"gate:{gate.gate}")
    return keys


def _rule_matches(rule: InterpretationRule, chart_keys: set[str]) -> bool:
    if "all" in rule.applies_to:
        return True
    return all(key in chart_keys for key in rule.applies_to)


def _professional_facts(chart: HumanDesignChart) -> tuple[str, ...]:
    summary = _summary(chart)
    defined_centers = _center_labels(chart, defined=True)
    open_centers = _center_labels(chart, defined=False)
    channels = [f"{channel.code}「{display_channel_label(channel.code, channel.label)}」" for channel in chart.channels]
    return (
        f"Type: {summary['type']}",
        f"Strategy：{summary['strategy']}",
        f"Authority：{display_authority_professional(chart.summary.authority.code, summary['authority'])}",
        f"Profile: {summary['profile']}",
        f"Definition: {summary['definition']}",
        f"Signature / Not-Self theme: {summary['signature']} / {summary['not_self_theme']}",
        f"Incarnation cross and life mission: {summary['incarnation_cross']}",
        "Defined centers: " + ("、".join(defined_centers) if defined_centers else "None"),
        "Open centers: " + ("、".join(open_centers) if open_centers else "None"),
        "Defined channels: " + ("、".join(channels) if channels else "None"),
    )


def _summary(chart: HumanDesignChart) -> dict[str, str]:
    return {
        "type": display_type(chart.summary.type.code, chart.summary.type.label),
        "strategy": display_strategy(chart.summary.strategy.code, chart.summary.strategy.label),
        "authority": display_authority(chart.summary.authority.code, chart.summary.authority.label),
        "profile": display_profile(chart.summary.profile.code, chart.summary.profile.label),
        "definition": display_definition(chart.summary.definition.code, chart.summary.definition.label),
        "signature": display_signature(chart.summary.signature.code, chart.summary.signature.label),
        "not_self_theme": display_not_self(chart.summary.not_self_theme.code, chart.summary.not_self_theme.label),
        "incarnation_cross": display_incarnation_cross(chart.summary.incarnation_cross.code, chart.summary.incarnation_cross.label),
    }


def _center_labels(chart: HumanDesignChart, *, defined: bool) -> list[str]:
    return [
        normalize_center_title(CENTER_LABELS.get(center.code, center.label))
        for center in chart.centers
        if center.defined is defined
    ]


def _open_center_pressure_detail(chart: HumanDesignChart) -> tuple[str, ...]:
    labels = {
        "head": "Open Head Center: easily anxious that “maybe I have not figured it out yet,” constantly finding answers to outside questions.",
        "ajna": "Open Ajna Center: easily anxious that “I must be certain, I must have an opinion,” and so concludes too early.",
        "throat": "Open Throat Center: easily anxious that “if I do not say something no one will see me,” so expression becomes hurried.",
        "g": "Open G Center: easily anxious about “who am I really, where is my direction,” changing identity as environments and relationships pull.",
        "heart": "Open Will Center: easily anxious that “I am not worth enough,” using commitments, low prices and doing more to prove worth.",
        "solar-plexus": "Open Emotional Center: easily anxious that “if someone is angry, is it my fault,” rushing to soothe in strong emotions.",
        "spleen": "Open Spleen Center: easily holds on to relationships or work that are familiar but draining, because leaving feels unsafe.",
        "sacral": "Open Sacral Center: easily does not know when to stop, mistaking other people’s staying power for its own battery.",
        "root": "Open Root Center: easily anxious that “it must be finished right now,” taking on other people’s urgency as its own task.",
    }
    details = [
        labels[center.code]
        for center in chart.centers
        if not center.defined and center.code in labels
    ]
    return tuple(details[:4] or ("Open centers amplify outside signals, so first come back to the body, then judge whether this is your own business.",))


def _basis_for_rule(
    rule: InterpretationRule,
    chart: HumanDesignChart,
    atoms: tuple[KnowledgeAtom, ...],
) -> tuple[str, ...]:
    basis: list[str] = []
    summary = _summary(chart)
    for key in rule.applies_to:
        if key.startswith("type:"):
            basis.append(f"Type: {summary['type']}")
        elif key.startswith("authority:"):
            basis.append(f"Authority: {summary['authority']}")
        elif key.startswith("profile:"):
            basis.append(f"Profile: {summary['profile']}")
        elif key.startswith("definition:"):
            basis.append(f"Definition: {summary['definition']}")
        elif key.startswith("center:"):
            _, code, state = key.split(":")
            label = normalize_center_title(CENTER_LABELS.get(code, code))
            basis.append(f"{label}：{'Defined' if state == 'defined' else 'Open'}")
        elif key.startswith("channel:"):
            code = key.split(":", 1)[1]
            channel = next((item for item in chart.channels if item.code == code), None)
            basis.append(f"Channels: {code}" + (f"「{display_channel_label(channel.code, channel.label)}」" if channel else ""))
        elif key.startswith("gate:"):
            gate = int(key.split(":", 1)[1])
            gate_state = next((item for item in chart.activated_gates if item.gate == gate), None)
            basis.append(f"Gates: {gate}" + (f"「{display_gate_theme(gate, gate_state.theme)}」" if gate_state else ""))
        elif key.startswith("cross:"):
            basis.append(f"Name of mission: {summary['incarnation_cross']}")
    for atom in atoms:
        if atom.topic not in "；".join(basis):
            basis.append(f"Reading theme: {atom.topic}")
    return tuple(_unique(basis))


def _subtitle_for_rule(rule: InterpretationRule, chart: HumanDesignChart) -> str:
    summary = _summary(chart)
    if rule.map_type == "body":
        return f"{summary['authority']}Not a conclusion of thought, but a body reaction."
    if rule.map_type == "wealth":
        return "Look at where resources go and the boundaries of commitment first, then at the form of earning."
    if rule.map_type == "talent":
        return f"{summary['profile']}must be looked at together with channels and gates."
    if rule.map_type == "relationship":
        return "Whether a relationship is aligned depends on whether body, boundaries and direction are all stable at the same time."
    if rule.map_type == "mission":
        return "Mission is not a one-line label, but the main line that comes out of long-term responding."
    return "This is the raw configuration of your chart; come check it when you want to be exact."


def _expanded_user_language(
    rule: InterpretationRule,
    chart: HumanDesignChart,
    atoms: tuple[KnowledgeAtom, ...],
    depth: str,
) -> str:
    atom_text = _shorten_text(" ".join(atom.user_translation for atom in atoms[:3]), 150)
    specific = _specific_expansion(rule, chart)
    lens = _full_chart_lens(rule, chart)
    text = f"{rule.user_language_template} {specific} {lens}"
    if depth != "brief" and atom_text:
        text += f" {atom_text}"
    return text.strip()


def _full_chart_lens(rule: InterpretationRule, chart: HumanDesignChart) -> str:
    summary = _summary(chart)
    channels = "、".join(
        f"{channel.code}「{display_channel_label(channel.code, channel.label)}」"
        for channel in chart.channels[:3]
    )
    open_centers = "、".join(_center_labels(chart, defined=False)[:3])
    if rule.rule_id == "body.sacral-response-training":
        return "The standard is simple: if the body lights up first, then talk about plans; if the body sinks first, do not rush to say yes even to the most reasonable opportunity."
    if rule.rule_id == "body.open-pressure-chain":
        return f"First check the entry point where you are most easily carried off: {open_centers or 'open centers'}. Anxiety is not a conclusion; it only reminds you to first put other people’s pressure back with them."
    if rule.rule_id == "wealth.02-14-main-track":
        return f"Judging wealth is not about the excitement, but three things: whether the body responds, whether resources become concentrated, and whether it finally builds into work, methods, client trust or assets."
    if rule.rule_id == "wealth.promise-boundary":
        return "When money will not stay, do not first ask whether you worked hard enough; first check whether you over-agreed while being praised, pushed or needed."
    if rule.rule_id == "talent.profile-24":
        return f"Because you have both {summary['authority']} and {channels or 'current channels'}, your gifts cannot stop at others praising you; they need to be trained into stable delivery."
    if rule.rule_id == "talent.consciousness-cross":
        return "Your sense of questioning needs an outlet: asking one good question, dismantling one false answer, running one small experiment is more useful than circling a hundred times in your head."
    if rule.rule_id == "relationship.emotional-boundary":
        return "The key in relationships is not to make everything clear immediately, but first to let the body step out of the other person’s emotions; if you still want to come close after stepping out, it is worth continuing to talk."
    if rule.rule_id == "relationship.network-fit":
        return "The right person will not keep draining your solitude, nor make you lose your direction for the relationship; they will help you become yourself more steadily."
    if rule.rule_id == "mission.generator-cross":
        return "Mission is not a grand slogan, but the line you still want to go deep into after responding again and again; when it gets more powerful the more you do it, that shows the direction is right."
    return "This interpretation only means something when it can be traced back to your type, authority, centers, channels and real choices."


def _specific_expansion(rule: InterpretationRule, chart: HumanDesignChart) -> str:
    summary = _summary(chart)
    channels = ", ".join(channel.code for channel in chart.channels) or "No defined channels"
    defined_centers = "、".join(_center_labels(chart, defined=True))
    open_centers = "、".join(_center_labels(chart, defined=False))
    if rule.rule_id == "wealth.02-14-main-track":
        return (
            "When your chart has only a few stable main axes, 02-14 becomes especially key. It connects direction and resources,"
            " so wealth does not come from constantly switching tracks, but from doubling down continually once you have chosen a direction that truly responds."
        )
    if rule.rule_id == "talent.profile-24":
        return (
            "Line 2 needs to find a gift of its own that can already do 80 points, but you often overlook it because the thing feels too easy and too natural,"
            " and the more people around you say you have a gift here, the more lightly you brush it off. Line 4 also means opportunities come through relationships of trust, so you do not push yourself hard onto strangers,"
            " but first train the 80-point ability to 100 in solitude, then let acquaintances, work, case studies and reputation carry you to the right field."
        )
    if rule.rule_id == "talent.consciousness-cross":
        return (
            f"Your incarnation cross is {summary['incarnation_cross']}; it is not suited to being explained as a fated script,"
            " but is better seen as the kind of problems you meet again and again: doubt, confusion, rhythm, experience and clarity."
        )
    if rule.rule_id == "body.open-pressure-chain":
        pressure_detail = "；".join(_open_center_pressure_detail(chart))
        return (
            f"Your defined centers are {defined_centers}; your open centers are {open_centers}. Open centers are not defects; they amplify the field."
            f"In concrete daily life, what most easily shows up is: {pressure_detail}"
        )
    if rule.rule_id == "mission.generator-cross":
        return f"Your main channel is {channels}; it asks you to put life force into things with a sense of direction, rather than entering your mission by proving yourself."
    return "This entry should be read together with your real chart, not taken out on its own as a label."


def _shorten_text(text: str, limit: int) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[:limit].rstrip("，。；、 ") + "。"


def _life_scenes(rule: InterpretationRule, chart: HumanDesignChart) -> tuple[str, ...]:
    return {
        "body.sacral-response-training": (
            "When someone asks you about a concrete opportunity, the body reacts first and the mind explains afterward.",
            "You say yes out loud, but the body sinks, you procrastinate, you have no energy; this is usually not laziness.",
            "When you respond correctly, the more you do something the more you get into it, rather than the more you want to escape.",
        ),
        "body.open-pressure-chain": (
            *_open_center_pressure_detail(chart),
            "When others rush, you rush too, and end up working overtime, explaining or covering for other people’s pressure.",
        ),
        "wealth.02-14-main-track": (
            "After you refine one method again and again, it starts bringing clients, work and assets.",
            "When you scatter into many unrelated projects, money seems to come in, but the body feels emptier and emptier.",
            "When the direction is right, you are willing to devote time, resources and learning to it long-term.",
        ),
        "wealth.promise-boundary": (
            "As soon as a client pushes, you lower the price or throw in extra services.",
            "A partner praises you as reliable, and you immediately agree to things beyond the scope.",
            "A project pays well enough, but it keeps occupying your body and your main course.",
        ),
        "talent.profile-24": (
            "When you make things alone, some abilities can already reach 80 points, but you feel it is just ordinary work and do not treat it as a gift.",
            "The more people around you say you have a gift here and should refine it, the more easily you overlook it, turning instead to learn what others are good at.",
            "The truly fitting opportunities often come from acquaintances, friends and long-term relationships, not from fighting for them on unfamiliar platforms; relationships see you in order to call out abilities that are already ripe.",
        ),
        "talent.consciousness-cross": (
            "When you are not satisfied with an answer, you keep asking whether it really holds.",
            "You can organize a problem others find chaotic into a few key decision points.",
            "The changes you have lived through slowly become methods you teach others.",
        ),
        "relationship.emotional-boundary": (
            "As soon as the other person’s emotion gets strong, you immediately want to explain, soothe or compromise.",
            "Only after leaving the scene after a conflict do you discover that many of the feelings just now were not yours.",
            "A truly right relationship lets your body slowly grow quiet, rather than staying tense all the time.",
        ),
        "relationship.network-fit": (
            "The other person respects your solitude, and also knows when to invite you out.",
            "The relationship lets you walk your own direction more steadily, rather than doubting yourself more and more.",
            "Friends and partners carry you to the right field through trust.",
        ),
        "mission.generator-cross": (
            "When an opportunity comes, the body responds first, and then a long-term direction slowly grows.",
            "When frustration shows up, it often reminds you that you are doing something that is not on your main line.",
            "You turn a question you have doubted again and again into a method, and others take fewer detours because of it.",
        ),
    }.get(rule.rule_id, ("Observe this theme in real choices, collaborations, expression and long-term investment.",))


def _embodied_expression(rule: InterpretationRule, chart: HumanDesignChart) -> tuple[str, ...]:
    if rule.map_type == "professional":
        return ()
    return {
        "body.sacral-response-training": (
            "When truly lived out, you do not judge every opportunity forcefully with the mind, but let concrete questions land in the body’s reaction: where there is a response there is staying power; where there is none, you stop forcing yourself.",
            "Others will feel that you are very steady when doing the right thing, not sprinting on excitement but getting more into it the more you do.",
            "Your body becomes a filter: what you should invest in makes you more alive, and what you should not take on quickly shows up as heavy, dragging, empty.",
        ),
        "body.open-pressure-chain": (
            "When truly lived out, you can tell outside pressure from your own response, and stop finding answers for everyone’s anxiety.",
            "You allow yourself to step back and observe first, then decide whether to express or act.",
            "Your clarity comes from the body returning to itself, not from figuring out every question immediately.",
        ),
        "wealth.02-14-main-track": (
            "When truly lived out, you are like someone who can turn a sense of direction into the allocation of resources: knowing where money, time, connections and attention should go.",
            "You do not earn money by taking work everywhere, but by continually refining assets, products, methods or services around a main course that responds.",
            "Others will see in you a steady driving force: not charging around wildly, but able to push resources into the right position.",
        ),
        "wealth.promise-boundary": (
            "When truly lived out, you first confirm whether the body responds, then decide price, scope, period and commitment.",
            "You can state boundaries clearly, and no longer prove your worth by doing more, charging less or pushing through.",
            "Your wealth will be more like sustainable exchange, rather than trading life force for short-term cash flow.",
        ),
        "talent.profile-24": (
            "When truly lived out, you allow gifts to ripen first in solitude, then to be seen through relationships of trust.",
            "You take the abilities that can already reach 80 points, but that you once thought too easy, and push them to 100 through practice, work, case studies and review.",
            "You do not rush to push half-ripe abilities in front of everyone, but let verification in a small circle slowly build reputation; others feel you are a natural, and you know it was raised by quiet space and the right calling together.",
        ),
        "talent.consciousness-cross": (
            "When truly lived out, you can organize doubt, confusion and experience into judgment, helping others take fewer detours.",
            "You do not doubt in order to negate, but can ask whether a conclusion really holds and break the problem down until it is clearer.",
            "Your experiences settle into methods: the more changes you have walked through, the better you can help others understand complex situations.",
        ),
        "relationship.emotional-boundary": (
            "When truly lived out, you do not immediately take the other person’s strong emotion as your own answer, but can first return to the body and then respond.",
            "You will be steadier in relationships: you can feel others without letting their emotions make decisions for you.",
            "The right person respects your waiting and discernment, rather than forcing you to take a position right away in an emotional field.",
        ),
        "relationship.network-fit": (
            "When truly lived out, your relationships become a right calling rather than a constant disturbance.",
            "You can form a rhythm between solitude and relationship: first ripen yourself, then let your network of trust carry you to the right field.",
            "The people who suit you see your sense of direction and respect that you are not always online and not on call.",
        ),
        "mission.generator-cross": (
            "When truly lived out, your life’s main line is not shouted out through declarations, but accumulated through one right response after another.",
            "You put life force into directions you can keep going deeper into, slowly forming abilities, work or systems others can recognize.",
            "A sense of mission grows out of satisfaction: more powerful the more you do it, rather than emptier the more you prove.",
        ),
    }.get(rule.rule_id, ("When this trait is lived out, it does not stay in the terminology but can be seen in real choices, the rhythm of collaboration and the body’s state.",))


def _blind_spots(rule: InterpretationRule, chart: HumanDesignChart) -> tuple[str, ...]:
    if rule.map_type == "professional":
        return ("Looking only at the conclusion without checking the chart’s basis makes it easy to mistake a pleasant-sounding paragraph for your real structure.",)
    return {
        "body.sacral-response-training": (
            "Your biggest blind spot is mistaking what the mind finds reasonable, what you should do, or what looks like an opportunity, for what the body truly wants to do.",
            "The more others expect of you, the more easily you take their expectations as your own response.",
        ),
        "body.open-pressure-chain": (
            "You easily absorb outside pressure, questions and urgency, thinking they are all things you must solve immediately.",
            "To appear certain, articulate and up to speed, you give answers too early that are not yours.",
        ),
        "wealth.02-14-main-track": (
            "Your blind spot is thinking more opportunities mean more safety, with the result that resources get scattered over too many unsystematic things.",
            "You easily mistake short-term cash flow for long-term wealth, overlooking whether it builds into assets.",
        ),
        "wealth.promise-boundary": (
            "Your blind spot is trading commitment for a sense of security, using low prices, doing more and pushing through to prove you deserve to be chosen.",
            "When others recognize you, need you or push you, you may say yes before the body has responded.",
        ),
        "talent.profile-24": (
            "Your blind spot is underestimating natural abilities, thinking that what takes no effort, comes easily and goes well as soon as you are praised is worth nothing.",
            "The more others say you have a gift here, the more you may brush it off, and instead learn many abilities others are good at that may not belong to you.",
            "You also easily swing between two extremes: either hiding too long and not coming out, or bringing a half-ripe ability out too early to be used up as soon as a relationship calls.",
        ),
        "talent.consciousness-cross": (
            "Your blind spot is letting doubt circle in your head without turning it into verifiable questions and methods.",
            "When confusion appears, you may rush to a conclusion and actually skip the process of really organizing experience.",
        ),
        "relationship.emotional-boundary": (
            "Your blind spot is thinking that strong emotion in a relationship represents the true answer, and you especially easily take the other person’s urgency as your responsibility.",
            "You may agree to avoid conflict, and only afterward does the body start to resist.",
        ),
        "relationship.network-fit": (
            "Your blind spot is mistaking frequent disturbance and constant demands for intimacy or being valued.",
            "You may sacrifice your rhythm of solitude and sense of direction to keep a relationship.",
        ),
        "mission.generator-cross": (
            "Your blind spot is wanting to prove you have a mission before you allow yourself to act; this turns mission into pressure.",
            "You easily package plans with no response as a life direction, and the more you execute them the more frustrated you get.",
        ),
    }.get(rule.rule_id, ("The blind spot is understanding only the terminology, without observing how it concretely shows up in your own real choices.",))


def _stuck_patterns(rule: InterpretationRule, chart: HumanDesignChart) -> tuple[str, ...]:
    if rule.map_type == "professional":
        return ("Having read many terms but not knowing how to use them, or treating centers, channels and gates you do not have as your own traits.",)
    return {
        "body.sacral-response-training": (
            "When stuck, it shows up as agreeing but procrastinating, the body feeling heavy, having less energy the more you do, and finally blaming yourself for not trying hard enough.",
            "You keep asking others whether you should do it, without breaking the question into concrete options the body can respond to.",
        ),
        "body.open-pressure-chain": (
            "When stuck, it is like being chased by many questions at once; the mind cannot stop and expression becomes hurried.",
            "You may be busy handling other people’s pressure while your own body gets emptier and emptier.",
        ),
        "wealth.02-14-main-track": (
            "When stuck, you keep taking projects, changing direction and chasing opportunities; money may come in, but the main course gets blurrier and blurrier.",
            "You feel very busy, yet you have not built reusable assets.",
        ),
        "wealth.promise-boundary": (
            "When stuck, you take lots of low-priced work, the scope gets out of control, you agree to too much, and finally resent your clients, collaborations and money.",
            "You let boundaries that should have been settled clearly drag on until they explode once the body is exhausted.",
        ),
        "talent.profile-24": (
            "When stuck, you keep learning what others are good at, but keep putting off turning the abilities you already have an 80-point foundation in into work, methods, case studies or real services.",
            "You doubt yourself in solitude, then get drained by relationships when you come out, forming a cycle of hiding and over-responding.",
            "You may be praised many times without building a path of training, so the gift stays at “others think you can do it” and never becomes an ability you can deliver steadily yourself.",
        ),
        "talent.consciousness-cross": (
            "When stuck, you keep doubting and keep collecting information, but never form a judgment.",
            "You may also experience a great deal without reviewing it into structure, so experience cannot become ability.",
        ),
        "relationship.emotional-boundary": (
            "When stuck, you over-explain, soothe and compromise in relationships, and only after leaving the scene realize you did not want to agree.",
            "You get led around by the other person’s emotions; the body gets tenser and the relationship more tiring.",
        ),
        "relationship.network-fit": (
            "When stuck, you enter a state of being pulled by relationships: guilty if you do not see people, drained if you do.",
            "You let unsuitable people take over your rhythm, and your sense of direction declines.",
        ),
        "mission.generator-cross": (
            "When stuck, you write a very complete life plan, but the body does not respond, and carrying it out brings only frustration.",
            "You push the frustration down and keep forcing it, until you lose interest in the whole road.",
        ),
    }.get(rule.rule_id, ("When stuck, you end up knowing many terms but unable to judge how to observe and act next.",))


def _stuck_causes(rule: InterpretationRule, chart: HumanDesignChart) -> tuple[str, ...]:
    if rule.map_type == "professional":
        return ()
    summary = _summary(chart)
    channels = "、".join(channel.code for channel in chart.channels) or "No defined channels"
    open_centers = "、".join(_center_labels(chart, defined=False)) or "Few open centers"
    return {
        "body.sacral-response-training": (
            f"Chart mechanics: the core of your decision-making is {summary['authority']}, which needs concrete options and a body response; real situation: when an opportunity stays only in mental imagination or other people’s expectations, you use reason to decide for the body.",
            f"Chart mechanics: {summary['type']}’s life force suits continuing investment after responding; real situation: if you commit first and look for the feeling afterward, the body uses procrastination and lack of energy to tell you it is wrong.",
        ),
        "body.open-pressure-chain": (
            f"Chart mechanics: your open centers include {open_centers}, which easily amplify outside pressure; real situation: when information, crowds and other people’s anxiety pile up, you mistakenly think every problem must be solved now.",
            "Chart mechanics: open centers are not defects but amplifiers; real situation: if you do not first return to the body, you take other people’s rhythm as your own.",
        ),
        "wealth.02-14-main-track": (
            "Chart mechanics: 02-14 connects the G Center’s sense of direction with the Sacral’s resources; real situation: if a project is not on your main course, however much it earns it will scatter your ability to allocate resources.",
            f"Chart mechanics: {summary['authority']} needs to confirm the body’s response first; real situation: taking work as soon as you see cash flow turns money into chaos rather than assets.",
        ),
        "wealth.promise-boundary": (
            f"Chart mechanics: an open Will Center easily uses commitment to prove worth,{summary['authority']} and also needs to wait for the body’s response; real situation: as soon as a client pushes or a relationship heats up, you may agree first and overdraw later.",
            "Chart mechanics: commitment boundaries are not a moral issue but an issue of energy allocation; real situation: if scope, price and exit terms are not settled clearly, wealth turns into depletion.",
        ),
        "talent.profile-24": (
            f"Chart mechanics: {summary['profile']} needs solitude for ripening and the calling of relationships to exist at the same time; real situation: with only solitude you cannot see the market, and with only responding to relationships you bring half-ripe abilities out too early to be used up.",
            "Chart mechanics: Line 2’s sense of naturalness easily makes you underestimate yourself, and Line 4 unfolds through relationships; real situation: you need to push your 80-point natural abilities to 100 through training, work and case studies, or the gift will stay stuck in someone’s one line of praise.",
            "Chart mechanics: your abilities need to be called by the right field to be stable; real situation: if you keep imitating the paths others are good at, you will miss the line of your own that has already shown itself.",
        ),
        "talent.consciousness-cross": (
            f"Chart mechanics: your incarnation cross theme pushes doubt, confusion, rhythm and experience to the front; real situation: without review and verification, doubt only becomes inner friction.",
            f"Chart mechanics: the channels in your chart include {channels}, which need to land energy in a sustainable structure; real situation: if you only think and do not organize, judgment cannot become a method others can use.",
        ),
        "relationship.emotional-boundary": (
            "Chart mechanics: when you are not of emotional authority, a field of strong emotion is not suited to final decisions; real situation: if you explain or agree as soon as the other person gets agitated, you mistake relationship pressure for your own choice.",
            f"Chart mechanics: {summary['authority']} needs the body’s response; real situation: when the scene of a conflict is too loud, the body’s signal gets drowned out by the other person’s emotions.",
        ),
        "relationship.network-fit": (
            f"Chart mechanics: {summary['profile']} is seen through relationships but also needs solitude to recover; real situation: people who do not respect your rhythm of solitude turn the entrance of relationship into an entrance of depletion.",
            "Chart mechanics: the G Center’s sense of direction needs the support of a stable environment; real situation: if a relationship keeps interrupting your direction, you will become less and less like yourself.",
        ),
        "mission.generator-cross": (
            f"Chart mechanics: {summary['type']}’s main line comes from going deeper continually after responding, not from the mind defining a mission first; real situation: the more you rush to prove your life direction, the more easily you choose a road with no body response.",
            f"Chart mechanics: your defined channels are {channels}; mission has to land in a sustainable flow of energy; real situation: pushing forward only with plans and slogans will quickly run into frustration.",
        ),
    }.get(rule.rule_id, ())  # If the content is missing, do not render this block; never fill the gap in a developer’s voice.


def _common_blocks(rule: InterpretationRule, chart: HumanDesignChart) -> tuple[str, ...]:
    return {
        "body.sacral-response-training": ("Using the mind to decide for the body.", "Taking other people’s expectations as your own response.", "Forcing yourself to give an answer when there are no concrete options."),
        "body.open-pressure-chain": ("Answering questions on behalf of others.", "Concluding too early in order to appear certain.", "Rushing to express yourself in order to be seen."),
        "wealth.02-14-main-track": ("Taking work everywhere so resources get scattered.", "Mistaking short-term cash flow for long-term wealth.", "Expanding investment without a main course."),
        "wealth.promise-boundary": ("Using low prices to prove worth.", "Not waiting for the body’s response before saying yes.", "Treating commitment as a sense of security in a relationship."),
        "talent.profile-24": ("Staying in solitude too long and not letting your work be seen.", "Being used up too early as soon as a relationship calls.", "Mistaking natural abilities for something worthless."),
        "talent.consciousness-cross": ("Doubt with no outlet.", "Forcing a conclusion in the middle of confusion.", "Experiencing a lot but never reviewing it."),
        "relationship.emotional-boundary": ("Taking the other person’s emotion as your own answer.", "Agreeing in order to avoid conflict.", "Making decisions in an emotional field."),
        "relationship.network-fit": ("Sacrificing your sense of direction for a relationship.", "Mistaking constant disturbance for intimacy.", "Being drained by people who do not respect your solitude."),
        "mission.generator-cross": ("Actively trying to prove you have a mission.", "Pushing down frustration and continuing to force it.", "Forcing a life plan when there is no response."),
    }.get(rule.rule_id, ("Understanding through terminology without returning to the body and real situations.",))


def _extra_practices(rule: InterpretationRule, chart: HumanDesignChart) -> tuple[str, ...]:
    if rule.map_type == "wealth":
        return ("Mark each project: has a response, can build assets, whether it is an over-commitment.", "Before quoting, first confirm the scope, the exit terms and the body’s reaction.")
    if rule.map_type == "talent":
        return (
            "List three things others often praise but you find too easy; choose one to train as an 80-point gift.",
            "Write a natural ability up as a piece of work, a method or a case study, rather than only acknowledging it in your head.",
            "Review once a week: where was this ability called correctly, and where was it misused.",
        )
    if rule.map_type == "relationship":
        return ("In a relationship conflict, first leave the field of strong emotion, then listen to whether the body still wants to come close.", "State your need for solitude clearly in advance, rather than waiting until you are exhausted and explode.")
    if rule.map_type == "mission":
        return ("Observe your main line over 30/60/90 days; do not use a single day to decide your lifelong mission.",)
    if rule.map_type == "body":
        return ("Use sleep, procrastination, bodily tension and satisfaction to record whether your response was right.",)
    return ()


def _item_followups(rule: InterpretationRule) -> tuple[str, ...]:
    return {
        "body.sacral-response-training": ("How do I tell a real Sacral response from mental excitement?", "What daily practices can I use to train the body to answer?"),
        "body.open-pressure-chain": ("Which of my open centers most easily brings inner friction?", "How do I tell whether pressure belongs to someone else?"),
        "wealth.02-14-main-track": ("How exactly should my main course for wealth be designed?", "Which projects should be cut?"),
        "wealth.promise-boundary": ("How should I set my pricing boundaries?", "What kind of client most easily makes me over-commit?"),
        "talent.profile-24": ("How does my 2/4 gift get seen correctly?", "How should I tend my network of trust among acquaintances?"),
        "talent.consciousness-cross": ("How does the doubt of 63/64 turn into judgment?", "What does 5/35 ask of my experience and rhythm?"),
        "relationship.emotional-boundary": ("How do I keep from being carried off by emotions in relationships?", "How am I suited to handling conflict?"),
        "relationship.network-fit": ("What kind of person suits me best?", "Which relationships drain my sense of direction?"),
        "mission.generator-cross": ("How do I tell that I am on my main line?", "What exactly is frustration reminding me of?"),
    }.get(rule.rule_id, ("What is the chart basis for this interpretation?", "How can I observe it in my life?"))


def _source_cards_for_atoms(
    atoms: tuple[KnowledgeAtom, ...],
    source_lookup: dict[str, SourceCard],
) -> tuple[SourceCard, ...]:
    return tuple(source_lookup[source_id] for source_id in _unique(
        source_id for atom in atoms for source_id in atom.source_ids if source_id in source_lookup
    ))


def _source_references_for_atoms(
    atoms: tuple[KnowledgeAtom, ...],
    source_lookup: dict[str, SourceCard],
) -> tuple[SourceReference, ...]:
    refs = []
    for source in _source_cards_for_atoms(atoms, source_lookup):
        refs.append(
            SourceReference(
                kind="research",
                code=source.source_id,
                title=source.title,
                path=source.url or f"references/research-corpus/v0.3/sources.json#{source.source_id}",
            )
        )
    return tuple(refs)


def _unique(values) -> tuple:
    seen = set()
    result = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        result.append(value)
    return tuple(result)
