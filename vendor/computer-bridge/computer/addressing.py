from __future__ import annotations

import hashlib
import re
from fractions import Fraction
from typing import Any

from fastapi import HTTPException


FIELD_ORDER = (
    "planet",
    "dimension",
    "zodiac",
    "gate",
    "line",
    "color",
    "tone",
    "base",
    "degree",
    "minute",
    "second",
    "arcsecond",
    "house",
)
DIMENSIONS = ("movement", "evolution", "being", "design", "space")
CONTRIBUTING_DIMENSIONS = ("movement", "evolution", "being", "design")
PLANETS = (
    "sun",
    "earth",
    "moon",
    "north-node",
    "south-node",
    "mercury",
    "venus",
    "mars",
    "jupiter",
    "saturn",
    "uranus",
    "neptune",
    "pluto",
)
ZODIAC = (
    "aries",
    "taurus",
    "gemini",
    "cancer",
    "leo",
    "virgo",
    "libra",
    "scorpio",
    "sagittarius",
    "capricorn",
    "aquarius",
    "pisces",
)
RANGES = {
    "gate": (1, 64),
    "line": (1, 6),
    "color": (1, 6),
    "tone": (1, 6),
    "base": (1, 5),
    "degree": (0, 29),
    "minute": (0, 59),
    "second": (0, 59),
    "arcsecond": (0, 59),
    "house": (1, 12),
}
SECTION_DEFINITIONS = (
    ("place", ("planet", "dimension", "zodiac")),
    ("opcode", ("gate", "line", "color", "tone", "base")),
    ("arc", ("degree", "minute", "second", "arcsecond")),
    ("relation", ("house",)),
)
# Reading changes the order of presentation, never the stored thirteen fields.
READING_SECTION_ORDER = {
    "movement": (0, 1, 2, 3),
    "evolution": (1, 2, 0, 3),
    "being": (2, 0, 1, 3),
    "design": (1, 0, 3, 2),
    "space": (3, 0, 1, 2),
}
INTERROGATIVES = {
    "movement": "where",
    "evolution": "what",
    "being": "when",
    "design": "why",
    "space": "who",
}
GATE_INTERVAL_ARCSECONDS = Fraction(20_250)  # 5 degrees, 37 minutes, 30 seconds.


def _token(value: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(value).strip().lower()).strip("-")


def _choice(value: Any, choices: tuple[str, ...], field: str) -> str:
    normalized = _token(value)
    aliases = {"northnode": "north-node", "southnode": "south-node"}
    normalized = aliases.get(normalized.replace("-", ""), normalized)
    if normalized not in choices:
        raise HTTPException(status_code=422, detail=f"Invalid {field}: {value}")
    return normalized


def _integer(value: Any, field: str) -> int:
    if isinstance(value, bool):
        raise HTTPException(status_code=422, detail=f"{field} must be an integer")
    try:
        integer = int(value)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=f"{field} must be an integer") from exc
    if str(value).strip() not in {str(integer), f"+{integer}"} and not isinstance(value, int):
        raise HTTPException(status_code=422, detail=f"{field} must be an integer")
    minimum, maximum = RANGES[field]
    if not minimum <= integer <= maximum:
        raise HTTPException(
            status_code=422,
            detail=f"{field} must be between {minimum} and {maximum}",
        )
    return integer


def normalize_fields(fields: dict[str, Any]) -> dict[str, Any]:
    unknown = sorted(set(fields) - set(FIELD_ORDER))
    if unknown:
        raise HTTPException(status_code=422, detail=f"Unknown address fields: {', '.join(unknown)}")
    missing = [field for field in FIELD_ORDER if field not in fields]
    if missing:
        raise HTTPException(status_code=422, detail=f"Missing address fields: {', '.join(missing)}")
    normalized: dict[str, Any] = {
        "planet": _choice(fields["planet"], PLANETS, "planet"),
        "dimension": _choice(fields["dimension"], DIMENSIONS, "dimension"),
        "zodiac": _choice(fields["zodiac"], ZODIAC, "zodiac"),
    }
    for field in FIELD_ORDER:
        if field in RANGES:
            normalized[field] = _integer(fields[field], field)
    return normalized


def encode_address(fields: dict[str, Any]) -> str:
    normalized = normalize_fields(fields)
    return "apc1:" + ":".join(str(normalized[field]) for field in FIELD_ORDER)


def parse_address(address: str) -> dict[str, Any]:
    parts = address.strip().split(":")
    if len(parts) != len(FIELD_ORDER) + 1 or parts[0] != "apc1":
        raise HTTPException(
            status_code=422,
            detail="Expected apc1 followed by the complete thirteen-field address",
        )
    return normalize_fields(dict(zip(FIELD_ORDER, parts[1:])))


def _dimension(value: str) -> str:
    return _choice(value, DIMENSIONS, "reading_dimension")


def read_address(
    fields: dict[str, Any],
    reading_dimension: str = "movement",
    section_count: int = 4,
) -> dict[str, Any]:
    normalized = normalize_fields(fields)
    dimension = _dimension(reading_dimension)
    if not 1 <= section_count <= 4:
        raise HTTPException(status_code=422, detail="section_count must be between 1 and 4")
    order = READING_SECTION_ORDER[dimension]
    sections = []
    for index in order[:section_count]:
        name, names = SECTION_DEFINITIONS[index]
        sections.append(
            {
                "name": name,
                "fields": [{"name": field, "value": normalized[field]} for field in names],
            }
        )
    return {
        "address": encode_address(normalized),
        "fields": normalized,
        "field_order": list(FIELD_ORDER),
        "reading_dimension": dimension,
        "reading_order": [SECTION_DEFINITIONS[index][0] for index in order],
        "section_count": section_count,
        "sections": sections,
        "retained_field_count": len(FIELD_ORDER),
        "five_ws": {
            INTERROGATIVES[name]: {
                "dimension": name,
                "role": "derived" if name == "space" else "contributing",
                "reading_order": [SECTION_DEFINITIONS[index][0] for index in READING_SECTION_ORDER[name]],
            }
            for name in DIMENSIONS
        },
        "space": {
            "derived": True,
            "contributing_dimensions": list(CONTRIBUTING_DIMENSIONS),
            "rule": "Space is re-derived from the four contributing fields; it is not an independent event source.",
        },
    }


def synthetic_address(seed: str, reading_dimension: str = "movement", section_count: int = 4) -> dict[str, Any]:
    if not seed.strip():
        raise HTTPException(status_code=422, detail="A nonempty deterministic seed is required")
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    fields: dict[str, Any] = {
        "planet": PLANETS[digest[0] % len(PLANETS)],
        "dimension": DIMENSIONS[digest[1] % len(DIMENSIONS)],
        "zodiac": ZODIAC[digest[2] % len(ZODIAC)],
    }
    for index, field in enumerate(field for field in FIELD_ORDER if field in RANGES):
        minimum, maximum = RANGES[field]
        fields[field] = minimum + digest[3 + index] % (maximum - minimum + 1)
    result = read_address(fields, reading_dimension, section_count)
    result.update(
        origin="deterministic-synthetic-seed",
        astronomical=False,
        seed_sha256=hashlib.sha256(seed.encode("utf-8")).hexdigest(),
        binary_state=digest[31] & 0b111111,
        binary_bits=format(digest[31] & 0b111111, "06b"),
        note="This is a stable entity address derived from the supplied seed, not an astronomical birth or transit calculation.",
    )
    return result


def transition_address(
    address: str,
    binary_state: int,
    changes: dict[str, Any],
    changing_lines: list[int],
    reading_dimension: str = "movement",
    section_count: int = 4,
) -> dict[str, Any]:
    before_fields = parse_address(address)
    merged = {**before_fields, **changes}
    after_fields = normalize_fields(merged)
    if isinstance(binary_state, bool) or not 0 <= int(binary_state) <= 63:
        raise HTTPException(status_code=422, detail="binary_state must be between 0 and 63")
    if len(set(changing_lines)) != len(changing_lines):
        raise HTTPException(status_code=422, detail="changing_lines cannot contain duplicates")
    mask = 0
    for line in changing_lines:
        line_number = _integer(line, "line")
        mask ^= 1 << (line_number - 1)  # Bottom line is bit zero.
    after_binary = int(binary_state) ^ mask
    before_address = encode_address(before_fields)
    after_address = encode_address(after_fields)
    differences = [
        {"field": field, "from": before_fields[field], "to": after_fields[field]}
        for field in FIELD_ORDER
        if before_fields[field] != after_fields[field]
    ]
    field_text = ", ".join(f"{item['field']} {item['from']}→{item['to']}" for item in differences)
    line_text = ", ".join(str(line) for line in changing_lines) or "none"
    result = read_address(after_fields, reading_dimension, section_count)
    result.update(
        before_address=before_address,
        next_place=after_address,
        differences=differences,
        binary_before=int(binary_state),
        binary_after=after_binary,
        binary_bits_before=format(int(binary_state), "06b"),
        binary_bits_after=format(after_binary, "06b"),
        changing_lines=changing_lines,
        changing_line_mask=mask,
        how=(
            f"Apply {field_text or 'no address-field change'}; XOR line(s) {line_text} with bottom line as bit zero; "
            "the resulting address is the next place. How is derived from this transition and is not a stored address field."
        ),
        path=[before_address, after_address],
    )
    return result


def subdivide_gate(offset_arcseconds: str | int | float) -> dict[str, Any]:
    try:
        offset = Fraction(str(offset_arcseconds))
    except (ValueError, ZeroDivisionError) as exc:
        raise HTTPException(status_code=422, detail="A rational gate offset is required") from exc
    if not 0 <= offset < GATE_INTERVAL_ARCSECONDS:
        raise HTTPException(
            status_code=422,
            detail="Gate offset must be at least 0 and less than 20,250 arcseconds",
        )
    line_width = GATE_INTERVAL_ARCSECONDS / 6
    color_width = line_width / 6
    tone_width = color_width / 6
    base_width = tone_width / 5
    line_index = int(offset // line_width)
    line_offset = offset - line_index * line_width
    color_index = int(line_offset // color_width)
    color_offset = line_offset - color_index * color_width
    tone_index = int(color_offset // tone_width)
    tone_offset = color_offset - tone_index * tone_width
    base_index = int(tone_offset // base_width)
    base_offset = tone_offset - base_index * base_width
    return {
        "gate_interval_arcseconds": "20250",
        "gate_interval": "5°37′30″",
        "offset_arcseconds": str(offset),
        "line": line_index + 1,
        "color": color_index + 1,
        "tone": tone_index + 1,
        "base": base_index + 1,
        "line_offset_arcseconds": str(line_offset),
        "color_offset_arcseconds": str(color_offset),
        "tone_offset_arcseconds": str(tone_offset),
        "base_offset_arcseconds": str(base_offset),
        "note": "Deterministic intra-gate subdivision only; this does not infer a zodiac-to-gate ephemeris mapping.",
    }


def schema() -> dict[str, Any]:
    return {
        "version": "apc1",
        "field_order": list(FIELD_ORDER),
        "dimensions": list(DIMENSIONS),
        "contributing_dimensions": list(CONTRIBUTING_DIMENSIONS),
        "planets": list(PLANETS),
        "zodiac": list(ZODIAC),
        "ranges": {field: {"minimum": bounds[0], "maximum": bounds[1]} for field, bounds in RANGES.items()},
        "sections": [{"name": name, "fields": list(fields)} for name, fields in SECTION_DEFINITIONS],
        "reading_section_order": {key: list(value) for key, value in READING_SECTION_ORDER.items()},
        "gate_interval": "5°37′30″",
        "gate_interval_arcseconds": 20250,
        "how": "derived from each transition; never stored as an address field",
        "scope": "Deterministic address codec, reading orders, seeded entity addresses, and binary line transitions. Synthetic seeds are not astronomical calculations.",
    }
