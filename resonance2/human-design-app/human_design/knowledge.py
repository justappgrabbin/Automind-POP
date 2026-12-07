from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from .schema import SourceReference

TYPE_GUIDES = {
    "manifestor": {
        "summary": "Your energy is better suited to initiating actively and opening things up, rather than waiting for the outside to give permission first.",
        "gifts": (
            "Good at lighting the first spark, pushing things from stillness into a start.",
            "When the direction is clear, execution has strong penetrating force and independence.",
        ),
        "shadows": (
            "Not informing key people first easily causes resistance or misunderstanding.",
            "When you push forward too much alone, others feel left out.",
        ),
    },
    "pure-generator": {
        "summary": "Your stable life force comes from response, not from pushing hard with the mind. The truly right opportunity makes the body light up first.",
        "gifts": (
            "Once the response is right, staying power and commitment are both very strong.",
            "Well suited to going deeper and more skilled at things through repeated refinement.",
        ),
        "shadows": (
            "Committing too much in order to prove yourself quickly empties out satisfaction.",
            "When the mind replaces the body’s response, it is easy to be busy with a lot yet not satisfied.",
        ),
    },
    "manifesting-generator": {
        "summary": "You have both responsive life force and the ability to move things forward quickly, but the precondition is still having the right response first.",
        "gifts": (
            "Well suited to advancing things in parallel, iterating quickly, and calibrating while doing.",
            "Can compress complex tasks into a more efficient path of execution.",
        ),
        "shadows": (
            "Skipping steps too fast easily causes rework or leaves others unable to keep up.",
            "If the body’s response is not confirmed first, speed turns into depletion.",
        ),
    },
    "energy-projector": {
        "summary": "You are good at understanding how systems, people and resources operate; the core is not brute physical effort but guiding energy precisely.",
        "gifts": (
            "Very quick at seeing the core of a problem and the best path.",
            "Easily becomes the key point of calibration in relationships, teams and process optimization.",
        ),
        "shadows": (
            "Pushing hard proactively when not seen easily falls into bitterness.",
            "Comparing yourself with sustained-output types easily leads to misjudging your own rhythm.",
        ),
    },
    "classic-projector": {
        "summary": "Your strengths are recognizing patterns, understanding others and giving directed guidance. Your value often comes from insight, not from total hours worked.",
        "gifts": (
            "Well suited to strategy, diagnosis, consulting, accompanying others and structural design.",
            "Can see in complex relationships the point that truly needs adjusting.",
        ),
        "shadows": (
            "Guiding directly without an invitation is easily not received.",
            "Being overloaded long-term in order to prove worth wears you down quickly.",
        ),
    },
    "mental-projector": {
        "summary": "Your clarity comes from the environment, conversation and the echo after being seen; you are not suited to forcing yourself to decide alone under pressure.",
        "gifts": (
            "Good at discovering real clarity through language and a sense of space.",
            "In high-quality discussions, can often get to the bottom of a vague question.",
        ),
        "shadows": (
            "Mistaking outside opinions for your own answers makes you more and more distorted.",
            "When the environment is wrong, the whole person gets carried off by noise.",
        ),
    },
    "reflector": {
        "summary": "You are like a highly sensitive mirror of the environment, suited to using time and space to feel what really suits you.",
        "gifts": (
            "Can very keenly reflect the real state of a team, family or system.",
            "In the right environment, your perception is very pure and valuable.",
        ),
        "shadows": (
            "When you conclude too quickly, you often get answers that do not belong to you.",
            "Being in the wrong environment for a long time makes you feel disappointed or off.",
        ),
    },
}

AUTHORITY_GUIDES = {
    "solar-plexus": "The key to emotional authority is not deciding immediately, but waiting for the emotional wave to pass and then seeing clearly. Your steadiest answers come from emotional clarity, not from the high or low of the moment.",
    "sacral": "Sacral authority uses the body’s immediate response to judge: uh-huh/un-unh, expanding/contracting, wanting to approach/wanting to leave. The closer to the body, the closer to right.",
    "splenic": "Splenic authority is a quiet, instantaneous, one-time intuitive signal. It comes very fast and may not repeat, so you need to learn to recognize that one true sense in the moment.",
    "ego-manifested": "Ego authority asks first: do I really want it? Am I willing to put will and commitment into this? Not whether I should, but whether I actually want to.",
    "ego-projected": "Ego Projected Authority needs to be spoken out in a relationship where you are seen: hearing whether you truly want to put will and commitment into this. It differs from Self-Projected Authority and does not decide by a sense of identity and direction.",
    "self-projected": "The clarity of Self-Projected Authority comes from saying things out loud. You need to hear in which direction you feel “this is me.”",
    "outer-authority": "Outer authority does not mean others decide for you, but that you hear your own thoughts clearly through high-quality conversation and the echo of the environment.",
    "lunar": "Lunar authority needs time. Do not rush to finalize; give yourself a full cycle to see whether emotions, environment and feedback from people still support the decision.",
}

PROFILE_GUIDES = {
    "1-3": "1/3 suits laying foundations first, then building real experience through trial and error. You do not grow by figuring things out, but by verifying them in person.",
    "1-4": "1/4 needs both solid understanding and a stable network of relationships. You are suited to researching yourself thoroughly first, then amplifying your influence within the trust of acquaintances.",
    "2-4": "2/4 needs to find a balance between solitude and being seen. Your gifts are often naturally present, but their real unfolding usually depends on the right people knocking on the door.",
    "2-5": "2/5 often carries natural gifts and outside projection. You need to distinguish what others expect you to become from what you can truly provide steadily.",
    "3-5": "3/5 is someone who grows skill through trial and error and then turns experience into practical solutions. You will go through a lot of on-site learning, but the real value comes precisely from these experiences.",
    "3-6": "3/6 learns mostly through collision early on and gradually moves toward a higher perspective in the middle and later years. Your maturity comes from what settles after living things through, not from being perfect from the start.",
    "4-1": "For 4/1, stability in life is very important. You value both your network of people and your own inner structure of certainty, and are not suited to being frequently disrupted.",
    "4-6": "4/6 first unfolds life through a network of relationships, then gradually grows a higher perspective. Your influence is often built on trustworthy relationships and long-term observation.",
    "5-1": "5/1 is very easily projected upon as “the one who can solve problems.” The truly steady way is to master the foundations thoroughly first, then take on outside expectations carefully.",
    "5-2": "5/2 is easily projected upon and also needs a great deal of solitude to calibrate. The better you know your boundaries, the more steadily you can use your influence.",
    "6-2": "6/2 needs time and space to grow its own height. You are not always on stage, but naturally become a reference for others once your rhythm matures.",
    "6-3": "6/3 puts being a role model and real trial and error on the same road. Your persuasiveness comes from having lived it, not from only being able to reason.",
}

DEFINITION_GUIDES = {
    "no": "No definition is common in Reflectors; overall more influenced by the environment, and when deciding, space and time matter even more.",
    "single": "In Single Definition the internal circuits are all connected, so many things can be digested within yourself first before forming clarity.",
    "simple-split": "In Split Definition the stable energy is divided into two parts; some people and interactions bring a feeling of suddenly being connected.",
    "wide-split": "When the two parts of stable energy in a Split Definition are far apart, there is no need to force yourself to integrate immediately; giving the process a little more time suits you better.",
    "triple-split": "Triple Split needs movement, different people and different fields to help internal information slowly circulate.",
    "quadruple-split": "Quadruple Split’s internal integration really needs a flowing environment and time, and is not suited to rushing conclusions under closed-in pressure.",
}

CENTER_GUIDES = {
    "head": {
        "label": "Head Center",
        "defined": "A defined Head Center makes the pressure of inspiration and the drive to ask questions steadier, easily focusing long-term on certain domains of questions.",
        "undefined": "An open Head Center amplifies outside questions and the pressure of inspiration. Your work is not to answer every question, but to discern which questions are worth your attention.",
    },
    "ajna": {
        "label": "Ajna Center",
        "defined": "A defined Ajna Center makes the way of thinking and cognitive structure steadier, well suited to forming your own analytical framework.",
        "undefined": "An open Ajna Center shows your thinking is more flexible, but you also easily want to make everything certain. Real maturity is allowing yourself not to rush to conclusions.",
    },
    "throat": {
        "label": "Throat Center",
        "defined": "A defined Throat Center makes the path of expression and externalization steadier; others more easily feel your voice is consistently present.",
        "undefined": "With an open Throat Center you are more sensitive to “being seen, being heard.” The more you rush to prove your presence, the more easily you become distorted.",
    },
    "g": {
        "label": "G Center",
        "defined": "A defined G Center represents a relatively stable sense of identity, direction and the flow of love, well suited to unfolding long-term around a direction consistent with yourself.",
        "undefined": "An open G Center relies more on environment and relationships to reflect direction. The key is not forcing yourself to be fixed, but staying in the truly right field.",
    },
    "heart": {
        "label": "Will Center",
        "defined": "A defined Will Center shows your willpower and sense of commitment are relatively stable, but you also need to be more careful about what you promise yourself and others.",
        "undefined": "An open Will Center often wants to prove itself. The truly effortless way is not to prove desperately, but to stop trading your sense of worth for recognition.",
    },
    "spleen": {
        "label": "Spleen Center",
        "defined": "A defined Spleen Center makes intuition, the sense of survival and risk judgment steadier; many judgments appear as very subtle body signals.",
        "undefined": "An open Spleen Center amplifies attachment to safety and familiarity. The growth point is discerning: is this safety, or just familiarity?",
    },
    "solar-plexus": {
        "label": "Emotional Center",
        "defined": "A defined Emotional Center means you periodically go through an emotional wave. Clarity comes from going through the wave, not from solving it immediately.",
        "undefined": "An open Emotional Center feels other people’s emotions strongly. Your boundary practice is knowing which emotions are not yours.",
    },
    "sacral": {
        "label": "Sacral Center",
        "defined": "A defined Sacral Center brings stable life force. The real key is not how busy you are, but being busy with the right responses.",
        "undefined": "An open Sacral Center shows you are not a sustained-output type. Rhythm, rest and boundaries are not luxuries but core configuration.",
    },
    "root": {
        "label": "Root Center",
        "defined": "A defined Root Center makes the way pressure turns into drive relatively stable; you are often good at starting action under pressure.",
        "undefined": "An open Root Center amplifies the urge to “hurry up and finish.” Your work is not to escape pressure, but not to pay for pressure that does not belong to you.",
    },
}

CHANNEL_TYPE_GUIDES = {
    "generated": "This channel is more like a stable circuit of continuous energy supply, well suited to going deep into its theme through repeated investment.",
    "manifesting-generated": "This channel links response with fast execution; its strength is high efficiency, its risk is skipping steps.",
    "manifested": "This channel has a clear force of initiating and pushing outward, often turning inner impulse directly into outer action.",
    "projected": "This channel is better suited to being lit up in relationships and recognition; its value often comes through better once it is seen.",
}

CIRCUIT_GROUP_GUIDES = {
    "collective": "The Collective circuit emphasizes experience, patterns, stories and contribution to the whole.",
    "individual": "The Individual circuit emphasizes uniqueness, mutation, original expression and personal frequency.",
    "tribal": "The Tribal circuit emphasizes relationships, resources, support, commitment and exchange.",
}

PLANET_GUIDES = {
    "sun": "The Sun represents your steadiest, most visible main-axis force.",
    "earth": "The Earth represents the fulcrum that grounds, steadies and calibrates you.",
    "moon": "The Moon represents the inner drive that moves you to act and commit.",
    "north-node": "The North Node is more like the scenes and directions you keep meeting as life unfolds forward.",
    "south-node": "The South Node represents your familiar background, early momentum and the perspective you brought with you.",
    "mercury": "Mercury often shows the themes you will think about, express or pass on again and again.",
    "venus": "Venus often points to your value preferences, boundaries and aesthetic judgment.",
    "mars": "Mars often shows the subjects you are still practicing, still a little raw but with strong potential.",
    "jupiter": "Jupiter relates to expansion, belief, principles and the laws of growth.",
    "saturn": "Saturn often brings in responsibility, boundaries, real-world lessons and the demands of maturity.",
    "uranus": "Uranus often shows the unconventional, unique expression in you.",
    "neptune": "Neptune often brings haziness, ideals and inspiration, and also easily forms projections.",
    "pluto": "Pluto often corresponds to deep transformation, fixation and core changes that cannot be avoided.",
}

LINE_GUIDES = {
    1: "Line 1 takes this theme toward laying foundations, research, seeking stability and figuring things out first.",
    2: "Line 2 gives this theme a sense of naturalness, a sense of being called, and the need to ripen in solitude.",
    3: "Line 3 makes the theme real through trial and error, collision and on-site experience.",
    4: "Line 4 places the theme into networks of relationships, systems of acquaintances and the spread of influence.",
    5: "Line 5 makes this theme more easily projected upon by the outside as “a force that can solve problems.”",
    6: "Line 6 takes the theme toward a higher perspective, long-term observation and later maturity.",
}

VARIABLE_ORIENTATION_GUIDES = {
    "left": "Leaning left shows you are better suited to structure, rhythm, focus and repeatable methods.",
    "right": "Leaning right shows you are better suited to receiving, broad perception, reading the environment and scanning the whole.",
}

REFERENCE_ROOT = Path(__file__).resolve().parents[1] / "references"
REFERENCE_INDEX_PATH = REFERENCE_ROOT / "index.json"


@dataclass(frozen=True)
class ReferenceCard:
    code: str
    title: str
    summary: str
    gifts: tuple[str, ...]
    shadows: tuple[str, ...]
    focus: dict[str, str]
    path: str


@dataclass(frozen=True)
class CenterGuideCard:
    code: str
    title: str
    summary: str
    defined: str
    undefined: str
    focus: dict[str, str]
    path: str


def to_source_reference(kind: str, card: ReferenceCard | CenterGuideCard) -> SourceReference:
    return SourceReference(
        kind=kind,
        code=card.code,
        title=card.title,
        path=card.path,
    )


def get_type_card(code: str) -> ReferenceCard | None:
    return _load_markdown_card("types", code)


def get_authority_card(code: str) -> ReferenceCard | None:
    return _load_markdown_card("authorities", code)


def get_profile_card(code: str) -> ReferenceCard | None:
    return _load_markdown_card("profiles", code)


def get_definition_card(code: str) -> ReferenceCard | None:
    return _load_markdown_card("definitions", code)


def get_center_card(code: str) -> CenterGuideCard | None:
    return _load_center_card(code)


def get_gate_card(gate: int | str) -> ReferenceCard | None:
    return _load_markdown_card("gates", str(gate))


def get_channel_card(code: str) -> ReferenceCard | None:
    return _load_markdown_card("channels", code)


@lru_cache(maxsize=1)
def load_reference_index() -> dict:
    if not REFERENCE_INDEX_PATH.exists():
        return {"version": "0.3.0", "collections": {}}
    return json.loads(REFERENCE_INDEX_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=256)
def _load_markdown_card(collection: str, code: str) -> ReferenceCard | None:
    path = _resolve_reference_path(collection, code)
    if path is None or not path.exists():
        return None
    return _parse_markdown_card(code, path)


@lru_cache(maxsize=64)
def _load_center_card(code: str) -> CenterGuideCard | None:
    path = _resolve_reference_path("centers", code)
    if path is None or not path.exists():
        return None
    return _parse_center_card(code, path)


def _resolve_reference_path(collection: str, code: str) -> Path | None:
    index = load_reference_index()
    collection_index = index.get("collections", {}).get(collection, {})
    items = collection_index.get("items", {})
    relative_path = items.get(code)
    if relative_path:
        return REFERENCE_ROOT.parent / relative_path
    fallback = REFERENCE_ROOT / collection / f"{code}.md"
    if fallback.exists():
        return fallback
    return None


def _parse_markdown_card(code: str, path: Path) -> ReferenceCard:
    title, sections = _parse_markdown_sections(path, code)
    return ReferenceCard(
        code=code,
        title=title,
        summary=_join_section(sections.get("core theme", [])),
        gifts=_collect_bullets(sections.get("gifts", [])),
        shadows=_collect_bullets(sections.get("signs of imbalance", [])),
        focus={
            "career": _join_section(sections.get("career", [])),
            "relationship": _join_section(sections.get("relationship", [])),
            "decision": _join_section(sections.get("decision", [])),
            "growth": _join_section(sections.get("growth", [])),
        },
        path=str(path),
    )


def _parse_center_card(code: str, path: Path) -> CenterGuideCard:
    title, sections = _parse_markdown_sections(path, code)
    return CenterGuideCard(
        code=code,
        title=title,
        summary=_join_section(sections.get("core theme", [])),
        defined=_join_section(sections.get("defined", [])),
        undefined=_join_section(sections.get("open", [])),
        focus={
            "career": _join_section(sections.get("career", [])),
            "relationship": _join_section(sections.get("relationship", [])),
            "decision": _join_section(sections.get("decision", [])),
            "growth": _join_section(sections.get("growth", [])),
        },
        path=str(path),
    )


def _parse_markdown_sections(path: Path, default_title: str) -> tuple[str, dict[str, list[str]]]:
    raw = path.read_text(encoding="utf-8").strip()
    title = default_title
    current_heading: str | None = None
    sections: dict[str, list[str]] = {}

    for line in raw.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("# "):
            title = stripped[2:].strip()
            continue
        if stripped.startswith("## "):
            current_heading = stripped[3:].strip().casefold(); current_heading = {"核心主题": "core theme", "礼物": "gifts", "gift": "gifts", "失衡表现": "signs of imbalance", "when out of balance": "signs of imbalance", "已定义": "defined", "开放": "open", "职业": "career", "关系": "relationship", "决策": "decision", "成长": "growth"}.get(current_heading, current_heading)
            sections.setdefault(current_heading, [])
            continue
        if current_heading is None:
            continue
        sections.setdefault(current_heading, []).append(stripped)
    return title, sections


def _join_section(lines: list[str]) -> str:
    return " ".join(line.removeprefix("- ").strip() for line in lines).strip()


def _collect_bullets(lines: list[str]) -> tuple[str, ...]:
    bullets = [line[2:].strip() for line in lines if line.startswith("- ")]
    if bullets:
        return tuple(bullets)
    content = _join_section(lines)
    return (content,) if content else ()
