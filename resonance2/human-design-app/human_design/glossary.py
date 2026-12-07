"""Unified translation layer (single data source, deterministic, zero LLM).

所有用户可见出口必须经过这里的 display_* 函数：
- 行星（代码/符号 → 中文名）
- 变量六项（Motivation/Perspective/Determination/Environment/Cognition/Sense → 白话中文）
- 回路（Individual/Tribal/Collective → 个体人/社群人/集体人回路）
- 通道类型（Projected/Generated/Manifested → 投射/生成/显示）
- design/personality → 设计面（身体层）/人格面（意识层）
- 轮回交叉降级模板（角度 + 主轴闸门中文主题词）

映射 miss 绝不回落英文：回落「第N号」式中文占位并记日志告警。
前端共用同一份数据：export_glossary_json() 导出 web/src/glossary.json。
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path

logger = logging.getLogger("human_design.glossary")

# ---------------------------------------------------------------- 行星

PLANET_LABELS = {
    "sun": "Sun",
    "earth": "Earth",
    "moon": "Moon",
    "north-node": "North Node",
    "south-node": "South Node",
    "mercury": "Mercury",
    "venus": "Venus",
    "mars": "Mars",
    "jupiter": "Jupiter",
    "saturn": "Saturn",
    "uranus": "Uranus",
    "neptune": "Neptune",
    "pluto": "Pluto",
}

PLANET_SYMBOLS = {
    "☉": "Sun",
    "⊕": "Earth",
    "☽": "Moon",
    "☊": "North Node",
    "☋": "South Node",
    "☿": "Mercury",
    "♀": "Venus",
    "♂": "Mars",
    "♃": "Jupiter",
    "♄": "Saturn",
    "⛢": "Uranus",
    "♅": "Uranus",
    "♆": "Neptune",
    "♇": "Pluto",
}

# 英文行星名 → 中文（pyhd 的 planet_label 可能是 "☉ Sun" 这类混合串)
PLANET_EN_LABELS = {
    "sun": "Sun",
    "earth": "Earth",
    "moon": "Moon",
    "north node": "North Node",
    "south node": "South Node",
    "mercury": "Mercury",
    "venus": "Venus",
    "mars": "Mars",
    "jupiter": "Jupiter",
    "saturn": "Saturn",
    "uranus": "Uranus",
    "neptune": "Neptune",
    "pluto": "Pluto",
}

# ---------------------------------------------------------------- 面向（imprint）

IMPRINT_LABELS = {
    "design": "Design (body layer)",
    "personality": "Personality (conscious layer)",
}

IMPRINT_SHORT_LABELS = {
    "design": "Design",
    "personality": "Personality",
}

# ---------------------------------------------------------------- 回路与通道类型

CIRCUIT_GROUP_LABELS = {
    "individual": "Individual circuit",
    "tribal": "Tribal circuit",
    "collective": "Collective circuit",
    "integration": "Integration circuit",
}

CIRCUIT_GROUP_HINTS = {
    "individual": "Energy that drives “being different” and mutation",
    "tribal": "About support, agreements, and caring for one another",
    "collective": "About sharing experience and finding the way for everyone",
    "integration": "About self-preservation and instinctive integration",
}

CHANNEL_TYPE_LABELS = {
    "projected": "Projected",
    "generated": "Generated",
    "manifested": "Manifested",
    "manifesting-generated": "Manifesting-Generated",
}

# ---------------------------------------------------------------- 变量六项（全部白话）

MOTIVATION_LABELS = {
    "Fear": "Fear",
    "Hope": "Hope",
    "Desire": "Desire",
    "Need": "Need",
    "Guilt": "Guilt",
    "Innocence": "Innocence",
}

MOTIVATION_HINTS = {
    "Fear": "You are driven more by “wanting to protect something”; seeing the risks clearly first actually puts you at ease",
    "Hope": "You are driven more by “hoping things will be better”; as long as there is hope, you have drive",
    "Desire": "You are driven more by “wanting” than by “fear”",
    "Need": "You are driven more by “what is truly needed”; things that are optional rarely hold your attention",
    "Guilt": "You are easily driven by “do I owe someone something”; it is worth noticing where this drive comes from",
    "Innocence": "You are at your best when you act without calculation; the simpler, the more powerful",
}

PERSPECTIVE_LABELS = {
    "Smell": "Intuitive smell",
    "Taste": "Discernment of taste",
    "Outer Vision": "Outer panorama",
    "Inner Vision": "Inner picture",
    "Feeling": "Feeling",
    "Touch": "Close touch",
}

PERSPECTIVE_HINTS = {
    "Smell": "You tend to judge whether something is off first by an indescribable “sense of smell”",
    "Taste": "You tend to first discern “whether it suits your taste”; being picky is actually your antenna",
    "Outer Vision": "You tend to scan the whole panorama first, taking in the entire situation before anything else",
    "Inner Vision": "You tend to form an image in your mind first; only when the picture is clear do you feel you understand",
    "Feeling": "You tend to read a person or a matter first by feeling, rather than by reasoning first",
    "Touch": "You tend to only truly believe what you see once you are close enough and have touched it yourself",
}

COGNITION_LABELS = PERSPECTIVE_LABELS

# Determination：pyhd 输出 "Touch, Calm" 这类完整串
DETERMINATION_LABELS = {
    "Appetite, Consecutive": "Focus on one thing at a time, in order; that is what your body digests best",
    "Appetite, Alternating": "Changing things up actually helps your body absorb well",
    "Taste, Open": "An open palate, trying many things; a broader range of nutrition nourishes you more",
    "Taste, Closed": "Once you find what suits you, settle on it; repetition actually nourishes you",
    "Thirst, Hot": "Warmer food and environments nourish you more",
    "Thirst, Cold": "Cooler food and environments nourish you more",
    "Touch, Calm": "Judges by the body’s sense of touch and needs quiet, undisturbed",
    "Touch, Nervous": "The body is highly sensitive; a little activity actually helps you digest",
    "Sound, High": "You absorb better when there are clear, bright sounds in the environment",
    "Sound, Low": "You digest better in a low, steady sound environment",
    "Light, Direct": "Plenty of light and eating in the daytime is your best state",
    "Light, Indirect": "Under soft light you are more relaxed and absorb better",
}

# Environment：pyhd 输出 "Valleys, Wide" 这类完整串
ENVIRONMENT_LABELS = {
    "Caves, Selective": "A small space that feels safe relaxes you most, with you guarding the entrance",
    "Caves, Blending": "A space that feels enveloping but not sealed off nourishes you most",
    "Markets, Internal": "Places with people coming and going and exchanging energize you, but you need to be able to retreat to your own corner",
    "Markets, External": "Lively fields of exchange put you in a good state; the more open, the more at ease",
    "Kitchens, Wet": "Humid environments with the bustle of everyday life are most comfortable for you",
    "Kitchens, Dry": "Dry environments with the bustle of everyday life are most comfortable for you",
    "Mountains, Active": "High ground with moving air makes you clear-headed and strong",
    "Mountains, Passive": "High, quiet, open places settle your spirit best",
    "Valleys, Narrow": "Lower ground with a sense of enclosure makes you feel grounded",
    "Valleys, Wide": "Lower ground with a wide view relaxes you most",
    "Shores, Natural": "Waterside and border zones nourish you most; the more natural the better",
    "Shores, Artificial": "Waterside and border zones nourish you most; a city waterfront works too",
}

SENSE_LABELS = {
    "Uncertainty": "Uncertainty",
    "Certainty": "Certainty",
    "Action": "Action",
    "Meditation": "Meditation",
    "Observation": "Observation",
    "Acceptance": "Acceptance",
}

VARIABLE_TITLES = {
    "motivation": "The inner drive that moves you",
    "perspective": "The angle you tend to view the world from first",
    "determination": "Your best rhythm of absorption",
    "environment": "The environment where you are at your best",
    "cognition": "Your innate channel of perception",
    "sense": "The underlying tone of your consciousness",
}

# ---------------------------------------------------------------- 轮回交叉降级模板

CROSS_ANGLE_LABELS = {
    "r": "Right Angle Cross",
    "l": "Left Angle Cross",
    "j": "Juxtaposition Cross",
}

_CROSS_CODE_RE = re.compile(r"^(\d{1,2})-(\d{1,2})-(\d{1,2})-(\d{1,2})-([rlj])$")

# ---------------------------------------------------------------- display_* 函数


def display_planet(code_or_symbol: str, fallback: str = "") -> str:
    key = (code_or_symbol or "").strip()
    if key in PLANET_LABELS:
        return PLANET_LABELS[key]
    if key in PLANET_SYMBOLS:
        return PLANET_SYMBOLS[key]
    lowered = key.lower()
    if lowered in PLANET_EN_LABELS:
        return PLANET_EN_LABELS[lowered]
    # 混合串："☉ Sun" / "North Node" etc.: search token by token
    for token in re.split(r"[\s_-]+", lowered):
        if token in PLANET_EN_LABELS:
            return PLANET_EN_LABELS[token]
    for symbol, zh in PLANET_SYMBOLS.items():
        if symbol in key:
            return zh
    logger.warning("glossary miss: planet %r", code_or_symbol)
    return "Planet"


def display_imprint(code: str, *, short: bool = False) -> str:
    table = IMPRINT_SHORT_LABELS if short else IMPRINT_LABELS
    label = table.get((code or "").strip().lower())
    if label:
        return label
    logger.warning("glossary miss: imprint %r", code)
    return "Natal side"


def display_circuit_group(code: str) -> str:
    label = CIRCUIT_GROUP_LABELS.get((code or "").strip().lower())
    if label:
        return label
    logger.warning("glossary miss: circuit group %r", code)
    return "Energy circuit"


def display_channel_type(code: str) -> str:
    label = CHANNEL_TYPE_LABELS.get((code or "").strip().lower())
    if label:
        return label
    logger.warning("glossary miss: channel type %r", code)
    return "Channel"


def _display_variable_value(table: dict[str, str], raw: str, kind: str) -> str:
    key = (raw or "").strip()
    if key in table:
        return table[key]
    logger.warning("glossary miss: %s %r", kind, raw)
    return "see the professional information"


def display_motivation(raw: str) -> str:
    return _display_variable_value(MOTIVATION_LABELS, raw, "motivation")


def display_perspective(raw: str) -> str:
    return _display_variable_value(PERSPECTIVE_LABELS, raw, "perspective")


def display_determination(raw: str) -> str:
    return _display_variable_value(DETERMINATION_LABELS, raw, "determination")


def display_environment(raw: str) -> str:
    return _display_variable_value(ENVIRONMENT_LABELS, raw, "environment")


def display_cognition(raw: str) -> str:
    return _display_variable_value(COGNITION_LABELS, raw, "cognition")


def display_sense(raw: str) -> str:
    return _display_variable_value(SENSE_LABELS, raw, "sense")


def display_variables(variables) -> tuple[str, ...]:
    """Turn a VariableSet into a set of plain-language lines (no English, no code strings)."""
    lines = [
        f"{VARIABLE_TITLES['motivation']}：{display_motivation(variables.motivation.label)}——{MOTIVATION_HINTS.get(variables.motivation.label, 'Just take a look; no need to treat it as a rule')}。",
        f"{VARIABLE_TITLES['perspective']}：{display_perspective(variables.perspective.label)}——{PERSPECTIVE_HINTS.get(variables.perspective.label, 'Just take a look; no need to treat it as a rule')}。",
        f"{VARIABLE_TITLES['determination']}：{display_determination(variables.determination.label)}。",
        f"{VARIABLE_TITLES['environment']}：{display_environment(variables.environment.label)}。",
    ]
    return tuple(lines)


def display_incarnation_cross_theme(code: str, label: str, gate_theme_labels: dict[int, str]) -> str:
    """Incarnation cross fallback template: angle + the plain-language theme words of the main-axis gates.

    不逐条翻译 192 个全名；labels.py 已有的精译条目优先于本函数。
    """
    match = _CROSS_CODE_RE.match((code or "").strip())
    if match:
        angle = CROSS_ANGLE_LABELS[match.group(5)]
        main_gate = int(match.group(1))
        theme = gate_theme_labels.get(main_gate)
        if theme:
            return f"{angle}·{theme}"
        logger.warning("glossary miss: gate theme %s in cross %r", main_gate, code)
        return f"{angle} · Gate {main_gate} gate theme"
    lowered = (label or "").lower()
    if "right angle" in lowered:
        return "Right Angle Cross"
    if "left angle" in lowered:
        return "Left Angle Cross"
    if "juxtaposition" in lowered:
        return "Juxtaposition Cross"
    logger.warning("glossary miss: incarnation cross %r / %r", code, label)
    return "Incarnation Cross (see the professional information for details)"


# ---------------------------------------------------------------- 精度提示中文化

_PRECISION_TOKEN_REPLACEMENTS = (
    ("UTC offset", "time zone offset"),
    ("IANA time zone", "standard time zone"),
    ("IANA", "standard time zone"),
    ("UTC time", "Universal Time"),
    ("treated as UTC", "treated as Universal Time"),
    ("by UTC", "by Universal Time"),
    ("UTC", "Universal Time"),
)


def scrub_technical_terms(text: str) -> str:
    """Replace technical abbreviations in the precision notes with plain language (deterministic replacement, meaning unchanged)."""
    result = text or ""
    for src, dst in _PRECISION_TOKEN_REPLACEMENTS:
        result = result.replace(src, dst)
    return result


# ---------------------------------------------------------------- 前端共用 JSON 导出


def build_glossary_entries() -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []

    def add(group: str, key: str, en: str, zh: str, tier: str = "translate", hint: str = "") -> None:
        entry = {"key": key, "en": en, "zh": zh, "tier": tier, "group": group}
        if hint:
            entry["first_hint"] = hint
        entries.append(entry)

    for code, zh in PLANET_LABELS.items():
        add("planet", code, code, zh)
    for symbol, zh in PLANET_SYMBOLS.items():
        add("planet-symbol", symbol, symbol, zh, tier="hide")
    for code, zh in IMPRINT_LABELS.items():
        add("imprint", code, code, zh, hint="Design comes from the body layer, Personality comes from the conscious layer")
    for code, zh in CIRCUIT_GROUP_LABELS.items():
        add("circuit", code, code, zh, hint=CIRCUIT_GROUP_HINTS.get(code, ""))
    for code, zh in CHANNEL_TYPE_LABELS.items():
        add("channel-type", code, code, zh)
    for en, zh in MOTIVATION_LABELS.items():
        add("motivation", en, en, zh, hint=MOTIVATION_HINTS.get(en, ""))
    for en, zh in PERSPECTIVE_LABELS.items():
        add("perspective", en, en, zh, hint=PERSPECTIVE_HINTS.get(en, ""))
    for en, zh in DETERMINATION_LABELS.items():
        add("determination", en, en, zh)
    for en, zh in ENVIRONMENT_LABELS.items():
        add("environment", en, en, zh)
    for en, zh in SENSE_LABELS.items():
        add("sense", en, en, zh)
    for code, zh in CROSS_ANGLE_LABELS.items():
        add("cross-angle", code, code, zh)
    return entries


def export_glossary_json(path: str | Path | None = None) -> Path:
    target = Path(path) if path else Path(__file__).resolve().parents[1] / "web" / "src" / "glossary.json"
    target.write_text(
        json.dumps(build_glossary_entries(), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return target


if __name__ == "__main__":
    print(export_glossary_json())
