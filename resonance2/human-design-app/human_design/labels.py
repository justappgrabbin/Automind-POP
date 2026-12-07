from __future__ import annotations

from .glossary import display_incarnation_cross_theme

TYPE_LABELS = {
    "reflector": "Reflector",
    "manifestor": "Manifestor",
    "generator": "Generator",
    "pure-generator": "Pure Generator",
    "manifesting-generator": "Manifesting Generator",
    "pure-manifesting-generator": "Manifesting Generator",
    "projector": "Projector",
    "energy-projector": "Projector",
    "classic-projector": "Projector",
    "mental-projector": "Mental Projector",
}

STRATEGY_LABELS = {
    "respond": "Wait to respond",
    "to-respond": "Wait to respond",
    "invitation": "Wait for the invitation",
    "wait-invite": "Wait for the invitation",
    "wait-for-the-invitation": "Wait for the invitation",
    "inform": "Inform before acting",
    "respond-inform": "Wait to respond, then inform",
    "lunar-cycle": "Wait a full lunar cycle",
    "wait-lunar-cycle": "Wait a lunar cycle",
}

AUTHORITY_LABELS = {
    "sacral": "Sacral Authority",
    "solar-plexus": "Emotional Authority",
    "emotional": "Emotional Authority",
    "splenic": "Splenic Authority",
    "ego": "Ego Authority",
    "ego-manifested": "Ego Authority",
    "ego-projected": "Ego Authority",
    "self-projected": "Self-Projected Authority",
    "mental": "Environmental Authority",
    "outer-authority": "Environmental Authority",
    "lunar": "Lunar Authority",
}

AUTHORITY_PROFESSIONAL_LABELS = {
    "sacral": "Sacral Authority",
    "solar-plexus": "Emotional Authority",
    "emotional": "Emotional Authority",
    "splenic": "Splenic Authority",
    "ego": "Ego Authority",
    "ego-manifested": "Ego Manifested Authority",
    "ego-projected": "Ego Projected Authority",
    "self-projected": "Self-Projected Authority",
    "mental": "Environmental Authority",
    "outer-authority": "Environmental Authority",
    "lunar": "Lunar Authority",
}

DEFINITION_LABELS = {
    "single": "Single Definition",
    "simple-split": "Split Definition",
    "split": "Split Definition",
    "wide-split": "Split Definition",
    "triple-split": "Triple Split",
    "quadruple-split": "Quadruple Split",
    "no": "No Definition",
}

SIGNATURE_LABELS = {
    "satisfaction": "Satisfaction",
    "success": "Success",
    "peace": "Peace",
    "surprise": "Surprise",
}

NOT_SELF_LABELS = {
    "frustration": "Frustration",
    "bitterness": "Bitterness",
    "anger": "Anger",
    "disappointment": "Disappointment",
}

CENTER_LABELS = {
    "head": "Head Center",
    "ajna": "Ajna Center",
    "throat": "Throat Center",
    "g": "G Center",
    "heart": "Will Center",
    "spleen": "Spleen Center",
    "solar-plexus": "Emotional Center",
    "sacral": "Sacral Center",
    "root": "Root Center",
}

CHANNEL_LABELS = {
    "01-08": "Channel of Creative Contribution",
    "02-14": "Channel of Direction and Resources",
    "03-60": "Channel of Mutation",
    "04-63": "Channel of Logic",
    "05-15": "Channel of Rhythm",
    "06-59": "Channel of Intimacy",
    "07-31": "Channel of Guidance",
    "09-52": "Channel of Concentration",
    "10-20": "Channel of Awakening",
    "10-34": "Channel of Exploration",
    "10-57": "Channel of Bodily Intuition",
    "11-56": "Channel of Curiosity and Story",
    "12-22": "Channel of Open Expression",
    "13-33": "Channel of Memory and Retreat",
    "16-48": "Channel of Talent",
    "17-62": "Channel of Organized Expression",
    "18-58": "Channel of Correction",
    "19-49": "Channel of Sensitivity and Principle",
    "20-34": "Channel of Charisma",
    "20-57": "Channel of Intuitive Expression",
    "21-45": "Channel of Resource Management",
    "23-43": "Channel of Expressed Insight",
    "24-61": "Channel of Inner Truth",
    "25-51": "Channel of Awakening (Initiation)",
    "26-44": "Channel of Persuasion and Transmission",
    "27-50": "Channel of Care and Values",
    "28-38": "Channel of Struggle for Meaning",
    "29-46": "Channel of Discovery",
    "30-41": "Channel of Emotional Experience",
    "32-54": "Channel of Transformation",
    "34-57": "Channel of Power and Intuition",
    "35-36": "Channel of Experience and Change",
    "37-40": "Channel of Community Agreement",
    "39-55": "Channel of Emotional Abundance",
    "42-53": "Channel of Maturation Cycles",
    "47-64": "Channel of Abstract Integration",
}

GATE_THEME_LABELS = {
    1: "Self-expression",
    2: "Direction and receptivity",
    3: "New order",
    4: "Answers and formulas",
    5: "Fixed rhythm",
    6: "Boundaries of intimacy",
    7: "The role of guidance",
    8: "Style of contribution",
    9: "Focus on detail",
    10: "Self-love and behavior",
    11: "Ideas",
    12: "Cautious expression",
    13: "Listening and memory",
    14: "Capacity of resources",
    15: "Extreme rhythm",
    16: "Passion for skill",
    17: "Structure of opinions",
    18: "Corrective judgment",
    19: "Sensitivity to needs",
    20: "Expression in the now",
    21: "Control of resources",
    22: "Openness and grace",
    23: "Simplified expression",
    24: "Returning thought",
    25: "Authentic love",
    26: "Persuasion and memory",
    27: "Caring and nourishing",
    28: "Struggle for life’s meaning",
    29: "Committed investment",
    30: "Desire and feeling",
    31: "Influence",
    32: "Continuity and preservation",
    33: "Retreat and story",
    34: "Great power",
    35: "Advancing through experience",
    36: "Crisis and experience",
    37: "Intimate community",
    38: "Fighting for meaning",
    39: "Provoking emotion",
    40: "Aloneness and will",
    41: "Starting point of imagination",
    42: "Completion of maturation",
    43: "Breakthrough insight",
    44: "Alertness to patterns",
    45: "Distribution of resources",
    46: "Love of the body",
    47: "Realization and integration",
    48: "Depth",
    49: "Principle and revolution",
    50: "Responsibility for values",
    51: "Shock and awakening",
    52: "Stillness and focus",
    53: "Beginnings",
    54: "Rising ambition",
    55: "Spiritual abundance",
    56: "Stimulation through story",
    57: "Intuitive clarity",
    58: "Joyful correction",
    59: "Breaking the ice of intimacy",
    60: "Limitation and mutation",
    61: "Inner truth",
    62: "Naming details",
    63: "Testing through doubt",
    64: "Integrating confusion",
}

INCARNATION_CROSS_LABELS = {
    "13-07-01-02-r": "Right Angle Cross of the Sphinx 1 (13/7 | 1/2): mission theme is direction, listening and leading the way",
    "63-64-05-35-r": "Right Angle Cross of Consciousness (63/64 | 5/35): mission theme is organizing doubt, confusion and experience into clarity",
}


def display_type(code: str, fallback: str) -> str:
    return TYPE_LABELS.get(code, fallback)


def display_strategy(code: str, fallback: str) -> str:
    return STRATEGY_LABELS.get(code, fallback)


def display_authority(code: str, fallback: str) -> str:
    return AUTHORITY_LABELS.get(code, fallback)


def display_authority_professional(code: str, fallback: str) -> str:
    return AUTHORITY_PROFESSIONAL_LABELS.get(code, fallback)


def display_definition(code: str, fallback: str) -> str:
    return DEFINITION_LABELS.get(code, fallback)


def display_gate_theme(gate: int | str, fallback: str = "") -> str:
    try:
        gate_number = int(gate)
    except (TypeError, ValueError):
        return fallback
    return GATE_THEME_LABELS.get(gate_number, fallback)


def display_channel_label(code: str, fallback: str = "") -> str:
    return CHANNEL_LABELS.get(code, fallback)


def display_incarnation_cross(code: str, fallback: str) -> str:
    if code in INCARNATION_CROSS_LABELS:
        return INCARNATION_CROSS_LABELS[code]
    if "Right Angle Cross of The Sphinx" in fallback:
        return "Right Angle Cross of the Sphinx: mission theme is direction, listening and leading the way"
    if "Right Angle Cross of Consciousness" in fallback:
        return "Right Angle Cross of Consciousness: mission theme is organizing doubt, confusion and experience into clarity"
    # 降级模板：角度 + 主轴闸门中文主题词；绝不回落英文全名。
    return display_incarnation_cross_theme(code, fallback, GATE_THEME_LABELS)


def display_signature(code: str, fallback: str) -> str:
    return SIGNATURE_LABELS.get(code, fallback)


def display_not_self(code: str, fallback: str) -> str:
    return NOT_SELF_LABELS.get(code, fallback)


def display_profile(code: str, fallback: str) -> str:
    if code:
        return code.replace("-", "/")
    if ":" in fallback:
        return fallback.split(":", 1)[0].strip()
    return fallback


def normalize_center_title(text: str) -> str:
    normalized = text.replace("G Center", "G Center")
    normalized = normalized.replace("Ajna Center", "Ajna Center")
    normalized = normalized.replace("Ajna Center", "Ajna Center")
    normalized = normalized.replace("Sacral Center", "Sacral Center")
    return normalized
