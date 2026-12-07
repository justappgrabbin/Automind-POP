from __future__ import annotations

from dataclasses import asdict, dataclass

from .channel_guides import CHANNEL_LINES
from .glossary import display_planet
from .labels import (
    CENTER_LABELS,
    display_authority,
    display_channel_label,
    display_gate_theme,
    display_strategy,
    display_type,
    normalize_center_title,
)
from .schema import HumanDesignChart


@dataclass(frozen=True)
class CenterEnergyNote:
    code: str
    label: str
    defined: bool
    state_label: str
    body_resource: str
    spiritual_resource: str
    consumption_pattern: str
    practice: str
    observation_prompt: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ChannelEnergyNote:
    code: str
    label: str
    centers: tuple[str, str]
    body_flow: str
    expression: str
    practice: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class GateEnergyNote:
    gate: int
    center: str
    theme: str
    activations: tuple[str, ...]
    prompt: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class BodyEnergyProfile:
    headline: str
    summary: str
    defined_centers: tuple[str, ...]
    open_centers: tuple[str, ...]
    center_notes: tuple[CenterEnergyNote, ...]
    channel_notes: tuple[ChannelEnergyNote, ...]
    gate_notes: tuple[GateEnergyNote, ...]
    energy_management: tuple[str, ...]
    suggested_questions: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


CENTER_ENERGY_GUIDES: dict[str, dict[str, str]] = {
    "head": {
        "body": "Steadily receives the pressure of inspiration; well suited to letting questions settle in the system first rather than forcing yourself to answer immediately.",
        "spiritual": "This works like an antenna, helping you sense higher-order questions, revelations and unfinished themes.",
        "open_body": "Easily amplifies outside questions and anxiety; the body can mistakenly believe every question needs you to solve it right now.",
        "open_spiritual": "When open, it works better as an inspiration filter: which questions truly belong to you, and which are only noise in the field.",
        "consumption": "Blockages often show up as an overheated mind, chasing answers, and drawing conclusions early just to end the feeling of uncertainty.",
        "practice": "Keep only 1 core question each day that is truly worth pursuing; write the other questions down first, no need to handle them right away.",
        "prompt": "Is the question I want to solve right now something my body truly responds to, or do I just want to escape mental pressure?",
    },
    "ajna": {
        "body": "Steadily organizes concepts, models and judgments; well suited to turning complex experience into language that can be expressed.",
        "spiritual": "This is where inspiration forms cognitive structure, helping you explain clearly what cannot be seen.",
        "open_body": "Easily ends up proving other people’s points, and easily fixes a position just to appear certain.",
        "open_spiritual": "When open, it is more like a field where ideas flow; well suited to absorbing many perspectives without rushing to identify with any one.",
        "consumption": "Blockages often show up as over-explaining, arguing in circles, and fearing others will think you are not certain enough.",
        "practice": "Allow yourself to say “I am still observing,” and leave certainty to the body’s authority rather than to a mental performance.",
        "prompt": "Does this viewpoint make me clearer, or does it only make me look smarter and more certain?",
    },
    "throat": {
        "body": "Steadily brings energy into expression, action and visible results; well suited to letting the right timing push your voice out.",
        "spiritual": "This is the outlet of manifestation, deciding how inner energy is heard, seen and received by the world.",
        "open_body": "Easily influenced by the field to suddenly want to speak, to prove, to be seen.",
        "open_spiritual": "When open, it can carry many frequencies of expression, but needs to wait for an aligned invitation, response or timing.",
        "consumption": "Blockages often show up as cutting in to get attention, over-explaining, or spending your expressive power in situations that are not aligned.",
        "practice": "Pause one second before speaking: is this sentence coming from a body signal, or is it to grab attention?",
        "prompt": "When I speak right now, is there real energy coming through, or am I afraid of not being seen?",
    },
    "g": {
        "body": "Steadily provides a sense of direction, a sense of identity and a path of self-love; well suited to choosing environments by following your inner coordinates.",
        "spiritual": "This works like an inner compass, helping you remember who you are and where you are going.",
        "open_body": "Easily changes direction with the environment and relationships; the body strongly senses “does this place suit me or not.”",
        "open_spiritual": "When open, it works better to calibrate direction through the environment rather than fixing a permanent identity with the mind.",
        "consumption": "Blockages often show up as clinging to an identity, a persona or a relationship in order to find yourself.",
        "practice": "Choose the right place and people first, then talk about direction; when the environment is wrong, the answers easily become distorted too.",
        "prompt": "Does this environment make me more like myself, or am I starting to play an unnatural version of me?",
    },
    "heart": {
        "body": "Steadily handles commitment, willpower, exchange and the sense of worth; well suited to keeping commitments within what the body can deliver.",
        "spiritual": "This tests how you use will: whether you start from real value or from proving yourself.",
        "open_body": "Easily over-commits in order to prove worth; the body gets pulled by “I must win / I must prove it.”",
        "open_spiritual": "When open, it is well suited to learning that worth does not need to be proven by forcing it; real exchange comes from clear boundaries.",
        "consumption": "Blockages often show up as pushing through, putting on a brave face, and unease about price or a sense of worth.",
        "practice": "Take every commitment down one notch first, and ask yourself: am I willing, and do I have the resources, to keep delivering on it?",
        "prompt": "Does this commitment come from real willingness, or from wanting to prove that I am worthy?",
    },
    "spleen": {
        "body": "Steadily provides in-the-moment intuition, alertness and body instinct; well suited to respecting momentary feelings of safety and discomfort.",
        "spiritual": "This is like the body’s ancient wisdom, helping you tell what nourishes life and what is wearing life down.",
        "open_body": "Easily absorbs outside fear, and easily holds on to things that are familiar but not nourishing.",
        "open_spiritual": "When open, it can keenly sense how healthy an environment is, but do not treat every fear as a command.",
        "consumption": "Blockages often show up as clinging to old patterns, being addicted to insecurity, and not leaving even when you know it is wrong.",
        "practice": "Record the body’s contraction or relaxation in the first second; do not rush to explain it, just acknowledge that it exists.",
        "prompt": "Is my body’s first reaction to move closer and relax, or to contract and want to escape?",
    },
    "solar-plexus": {
        "body": "Steadily lives through the emotional wave; well suited to waiting until the wave has passed before making important decisions.",
        "spiritual": "This lets emotions become the tide through which you feel life, rather than a problem that must be solved immediately.",
        "open_body": "Easily amplifies other people’s emotions, and suppresses real feelings to avoid conflict.",
        "open_spiritual": "When open, it is well suited to learning to discern: is this my emotion, or am I digesting emotion on behalf of the field?",
        "consumption": "Blockages often show up as committing at the emotional high and denying at the low, or sacrificing truth for the sake of harmony.",
        "practice": "Leave at least one night before a major decision; wait for the emotional wave to pass first, then see whether the body is still clear.",
        "prompt": "If I do not rush to make this emotion disappear, what is it really trying to tell me?",
    },
    "sacral": {
        "body": "Steadily provides life force, responsiveness and sustained working energy; well suited to investing energy in what the body responds to.",
        "spiritual": "This is the spark of life, helping you enter creation and satisfaction through genuine response.",
        "open_body": "Easily amplifies other people’s work rhythm, mistakenly believing you too must keep producing nonstop.",
        "open_spiritual": "When open, it is well suited to learning when to stop, and not treating other people’s life force as your own obligation.",
        "consumption": "Blockages often show up as pushing through things you have no response to, and mistaking busyness for life force.",
        "practice": "Use the body’s “uh-huh / un-unh” to practice small choices, starting with food, meetings and tasks.",
        "prompt": "Does this make my body light up, or does my mind just think I should do it?",
    },
    "root": {
        "body": "Steadily handles pressure, starting and rhythm; well suited to turning pressure into action with boundaries.",
        "spiritual": "This is like the earth’s energy and an engine, helping you find driving force under real-world pressure.",
        "open_body": "Easily speeds up on behalf of outside pressure, feeling everything must be finished right away.",
        "open_spiritual": "When open, it is well suited to learning that pressure is not a command; slowing down actually lets you see the real priorities.",
        "consumption": "Blockages often show up as hurrying, rushing, being driven by deadlines, finishing one thing and grabbing the next.",
        "practice": "Choose 3 truly important things each day, and put the other pressures in a waiting area first.",
        "prompt": "Am I responding to real priorities, or just releasing the discomfort of being chased by pressure?",
    },
}


def build_body_energy_profile(chart: HumanDesignChart) -> BodyEnergyProfile:
    defined = tuple(_center_label(center.code) for center in chart.centers if center.defined)
    open_centers = tuple(_center_label(center.code) for center in chart.centers if not center.defined)
    center_notes = tuple(_build_center_note(center.code, center.defined) for center in chart.centers)
    channel_notes = tuple(_build_channel_note(channel) for channel in chart.channels)
    gate_notes = tuple(_build_gate_note(gate) for gate in chart.activated_gates[:12])
    type_label = display_type(chart.summary.type.code, chart.summary.type.label)
    authority_label = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    summary = (
        f"This body-energy reading takes your type “{type_label}” and authority “{authority_label}” as its main axis."
        "Defined centers represent stable resources, and open centers represent learning fields that are easily amplified by the outside; channels describe how energy flows,"
        " and gates describe finer entry points into gifts."
    )
    return BodyEnergyProfile(
        headline="Map of Body Resources and Spiritual Energy",
        summary=summary,
        defined_centers=defined,
        open_centers=open_centers,
        center_notes=center_notes,
        channel_notes=channel_notes,
        gate_notes=gate_notes,
        energy_management=_build_energy_management(chart),
        suggested_questions=(
            "Which open center’s pattern of depletion do I most need to take care of first right now?",
            "Among my defined centers, which is the most stable body resource, the one that best brings me back to myself?",
            "If I do only one energy experiment over the next 7 days, where should I start?",
        ),
    )


def _build_center_note(code: str, defined: bool) -> CenterEnergyNote:
    guide = CENTER_ENERGY_GUIDES[code]
    label = _center_label(code)
    return CenterEnergyNote(
        code=code,
        label=label,
        defined=defined,
        state_label="Defined" if defined else "Open",
        body_resource=guide["body"] if defined else guide["open_body"],
        spiritual_resource=guide["spiritual"] if defined else guide["open_spiritual"],
        consumption_pattern=guide["consumption"],
        practice=guide["practice"],
        observation_prompt=guide["prompt"],
    )


def _build_channel_note(channel) -> ChannelEnergyNote:
    center_labels = tuple(_center_label(code) for code in channel.centers)
    channel_name = display_channel_label(channel.code) or f"{channel.code} Channel"
    core_expression = CHANNEL_LINES.get(
        channel.code,
        "This circuit combines the resources of two centers into an ability that can be used again and again",
    ).rstrip("。")
    body_flow = (
        f"{center_labels[0]} and {center_labels[1]} are connected long-term. In practice, it often shows up as: {core_expression}。"
    )
    expression = (
        f"{channel.code}「{channel_name}” is not a state that appears occasionally, but an ability you call on again and again in work, relationships and choices."
        "When mature, you do not need to prove you have this ability; others feel it directly from the way you handle problems and the results."
    )
    practice = (
        "Recall the last three times you solved a problem for real without effort: record how this ability started, whom it helped and what result it left."
        "Keep only the parts that recur; there is no need to treat every chance occurrence as a gift."
    )
    return ChannelEnergyNote(
        code=channel.code,
        label=channel_name,
        centers=center_labels,  # type: ignore[arg-type]
        body_flow=body_flow,
        expression=expression,
        practice=practice,
    )


def _build_gate_note(gate) -> GateEnergyNote:
    activations = tuple(
        f"{display_planet(activation.planet_code, activation.planet_label)}·{activation.line}Line"
        for activation in gate.activations
    )
    theme_cn = display_gate_theme(gate.gate) or "theme: see the professional information"
    prompt = (
        f"Gate {gate.gate}  located in {_center_label(gate.center)}, theme “{theme_cn}」。"
        "Treat it as a point of observation: when does it make you more alive, and when does it turn into obsession or depletion?"
    )
    return GateEnergyNote(
        gate=gate.gate,
        center=_center_label(gate.center),
        theme=theme_cn,
        activations=activations,
        prompt=prompt,
    )


def _build_energy_management(chart: HumanDesignChart) -> tuple[str, ...]:
    defined_count = sum(1 for center in chart.centers if center.defined)
    open_count = len(chart.centers) - defined_count
    authority = display_authority(chart.summary.authority.code, chart.summary.authority.label)
    strategy = display_strategy(chart.summary.strategy.code, chart.summary.strategy.label)
    return (
        f"First use the strategy “{strategy}” to decide how to enter an opportunity, then use the authority “{authority}” to decide whether to continue.",
        f"You have  {defined_count}  defined centers and {open_count}  open centers; the key to managing energy is not filling in every open center, but being pulled around less by the outside.",
        "When you feel “blocked,” do not first take it to mean the body is broken; instead trace it: in which center am I over-exerting, whom am I carrying things for, or did I skip my own authority?",
        "Do a review once a week: which things made my body brighter, steadier and able to breathe; which made me rush, push through, over-explain or lose direction?",
    )


def _center_label(code: str) -> str:
    return normalize_center_title(CENTER_LABELS.get(code, code))
