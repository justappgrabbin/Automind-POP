"""Deterministic birth-data calculation for Resonance Network residents.

This module is additive to AutoMind. It calculates an astronomical coordinate
record; it does not claim that a coordinate establishes a behavioral trait.
"""
from __future__ import annotations

from datetime import datetime
from difflib import get_close_matches
from typing import Any
from zoneinfo import ZoneInfo

import geonamescache
import swisseph as swe
from timezonefinder import TimezoneFinder

GATE_WIDTH = 5.625  # 5 degrees 37 minutes 30 seconds
ADDRESS_FIELDS = (
    "dimension", "planet", "zodiac", "gate", "line", "color", "tone", "base",
    "degree", "minute", "second", "arc_second", "house",
)
DIMENSIONS = {
    "Movement": {"question": "WHEN", "role": "Timed positions and transformations."},
    "Evolution": {"question": "WHY", "role": "Traceable transformations and research expectations."},
    "Being": {"question": "WHO", "role": "Personality-coordinate perspective."},
    "Design": {"question": "WHAT", "role": "Design-coordinate perspective."},
    "Space": {"question": "WHERE", "role": "Relational house perspective arising from the other dimensions."},
}
GATE_ORDER = [
    41, 19, 13, 49, 30, 55, 37, 63, 22, 36, 25, 17, 21, 51, 42, 3,
    27, 24, 2, 23, 8, 20, 16, 35, 45, 12, 15, 52, 39, 53, 62, 56,
    31, 33, 7, 4, 29, 59, 40, 64, 47, 6, 46, 18, 48, 57, 32, 50,
    28, 44, 1, 43, 14, 34, 9, 5, 26, 11, 10, 58, 38, 54, 61, 60,
]
SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]
PLANETS = {
    "Sun": swe.SUN,
    "Moon": swe.MOON,
    "Earth": None,
    "Mercury": swe.MERCURY,
    "Venus": swe.VENUS,
    "Mars": swe.MARS,
    "Jupiter": swe.JUPITER,
    "Saturn": swe.SATURN,
    "Uranus": swe.URANUS,
    "Neptune": swe.NEPTUNE,
    "Pluto": swe.PLUTO,
    "North Node": swe.MEAN_NODE,
}


def _dms(value: float) -> dict[str, int | float]:
    degrees = int(value)
    minutes_full = (value - degrees) * 60
    minutes = int(minutes_full)
    seconds = (minutes_full - minutes) * 60
    return {
        "degree": degrees, "minute": minutes, "second": round(seconds, 6),
        "arc_second": round(value * 3600, 6),
    }


def stellar_address(position: dict[str, Any], dimension: str) -> dict[str, Any]:
    """Thirteen dependent fields, retained individually and never summed."""
    if dimension not in DIMENSIONS:
        raise ValueError(f"Unknown macro dimension: {dimension}")
    address = {field: position[field] for field in ADDRESS_FIELDS if field != "dimension"}
    return {
        "dimension": dimension, **address,
        "field_order": list(ADDRESS_FIELDS),
        "epistemic_status": "calculated position within a source-defined framework",
        "dependencies": position["derivation"],
    }


def proportion_of_perspective(chart: dict[str, Any]) -> dict[str, Any]:
    """Five linked views over shared coordinates, not isolated information owners."""
    references = {
        "Movement": {"coordinate_scope": "timed transit and birth epochs", "epoch": chart["utc_datetime"]},
        "Evolution": {"coordinate_scope": "design-to-personality transformations and sealed research revisions", "design_epoch": chart["design_utc_datetime"], "being_epoch": chart["utc_datetime"]},
        "Being": {"coordinate_scope": "personality", "address_count": len(chart["personality"])},
        "Design": {"coordinate_scope": "design", "address_count": len(chart["design"])},
        "Space": {"coordinate_scope": "houses derived independently for personality and design", "house_system": "Placidus"},
    }
    return {
        name: {**DIMENSIONS[name], **references[name],
               "implementation": "A view over shared coordinates and transformations; not an exclusive information owner."}
        for name in DIMENSIONS
    }


def _house(longitude: float, cusps: tuple[float, ...]) -> int:
    for index, start in enumerate(cusps):
        end = cusps[(index + 1) % 12]
        span = (end - start) % 360
        if (longitude - start) % 360 < span:
            return index + 1
    raise ValueError("Unable to assign house")


def coordinate(planet: str, longitude: float, cusps: tuple[float, ...]) -> dict[str, Any]:
    longitude %= 360
    # One zodiac longitude is mapped to a gate. This is not a second,
    # independent 360-degree hexagram wheel.
    gate_arc = (longitude - 300.0) % 360.0
    gate_index = min(63, int(gate_arc / GATE_WIDTH))
    within_gate = gate_arc - gate_index * GATE_WIDTH
    line_width = GATE_WIDTH / 6
    color_width = line_width / 6
    tone_width = color_width / 6
    base_width = tone_width / 5
    line = int(within_gate / line_width) + 1
    line_arc = within_gate % line_width
    color = int(line_arc / color_width) + 1
    color_arc = line_arc % color_width
    tone = int(color_arc / tone_width) + 1
    tone_arc = color_arc % tone_width
    base = int(tone_arc / base_width) + 1
    sign_index = int(longitude / 30)
    dms = _dms(longitude % 30)
    return {
        "planet": planet,
        "longitude": round(longitude, 9),
        "zodiac": SIGNS[sign_index],
        "gate": GATE_ORDER[gate_index],
        "line": line,
        "color": color,
        "tone": tone,
        "base": base,
        **dms,
        "degree_minute_second": dms,
        "gate_arc_seconds": round(within_gate * 3600, 6),
        "house": _house(longitude, cusps),
        "derivation": {
            "gate_width_degrees": GATE_WIDTH,
            "nested_divisions": {"line": 6, "color": 6, "tone": 6, "base": 5},
            "base_width_arc_seconds": round(base_width * 3600, 6),
            "gate_subdivision_base_intervals": 69120,
            "dependencies": "Line, Color, Tone and Base are nested residues of longitude, not independent variables.",
        },
    }


def _positions(jd: float, cusps: tuple[float, ...], dimension: str) -> dict[str, dict[str, Any]]:
    values: dict[str, dict[str, Any]] = {}
    sun_longitude = 0.0
    for name, code in PLANETS.items():
        if name == "Earth":
            continue
        result = swe.calc_ut(jd, code, swe.FLG_SWIEPH | swe.FLG_SPEED)
        longitude = result[0][0]
        if name == "Sun":
            sun_longitude = longitude
        values[name] = coordinate(name, longitude, cusps)
        values[name]["speed"] = result[0][3]
        values[name]["stellar_address"] = stellar_address(values[name], dimension)
    values["Earth"] = coordinate("Earth", sun_longitude + 180, cusps)
    values["Earth"]["speed"] = values["Sun"]["speed"]
    values["Earth"]["stellar_address"] = stellar_address(values["Earth"], dimension)
    # Keep the primary ordering explicit, including Earth after the Sun.
    return {name: values[name] for name in PLANETS}


def _design_jd(personality_jd: float) -> float:
    """Find the earlier time when the Sun is exactly 88 degrees behind."""
    target = swe.calc_ut(personality_jd, swe.SUN)[0][0] - 88.0
    low, high = personality_jd - 100.0, personality_jd - 75.0
    for _ in range(64):
        middle = (low + high) / 2
        longitude = swe.calc_ut(middle, swe.SUN)[0][0]
        difference = (target - longitude) % 360
        if difference < 180:
            low = middle
        else:
            high = middle
    return (low + high) / 2


def resolve_place(query: str) -> dict[str, Any]:
    """Resolve a populated place offline; ambiguous matches use population rank."""
    gc = geonamescache.GeonamesCache()
    cities = list(gc.get_cities().values())
    parts = [part.strip().casefold() for part in query.split(",") if part.strip()]
    if not parts:
        raise ValueError("Place is required")
    place_name = parts[0]
    country = parts[-1].upper() if len(parts) > 1 and len(parts[-1]) == 2 else None
    scoped = [city for city in cities if country is None or city["countrycode"] == country]
    exact = []
    partial = []
    for city in scoped:
        names = {city["name"].casefold(), *(name.casefold() for name in city.get("alternatenames", []))}
        if place_name in names:
            exact.append(city)
        elif any(place_name in name or name in place_name for name in names if len(name) > 3):
            partial.append(city)
    candidates = exact or partial
    if not candidates:
        aliases = [(city, {city["name"].casefold(), *(name.casefold() for name in city.get("alternatenames", []))}) for city in scoped]
        vocabulary = [name for _, names in aliases for name in names]
        matches = get_close_matches(place_name, vocabulary, n=3, cutoff=0.82)
        candidates = [city for city, names in aliases if names.intersection(matches)]
    if not candidates:
        raise ValueError(f"Place not found: {query}. Try a nearby city and country code.")
    city = max(candidates, key=lambda item: item.get("population", 0))
    timezone = TimezoneFinder().timezone_at(lng=city["longitude"], lat=city["latitude"])
    if not timezone:
        raise ValueError("A timezone could not be determined for this place")
    return {
        "query": query,
        "resolved": f"{city['name']}, {city['countrycode']}",
        "latitude": city["latitude"],
        "longitude": city["longitude"],
        "timezone": timezone,
    }


def calculate_chart(birth_date: str, birth_time: str, place: str) -> dict[str, Any]:
    location = resolve_place(place)
    local = datetime.fromisoformat(f"{birth_date}T{birth_time}").replace(
        tzinfo=ZoneInfo(location["timezone"])
    )
    utc = local.astimezone(ZoneInfo("UTC"))
    hour = utc.hour + utc.minute / 60 + utc.second / 3600 + utc.microsecond / 3_600_000_000
    personality_jd = swe.julday(utc.year, utc.month, utc.day, hour, swe.GREG_CAL)
    design_jd = _design_jd(personality_jd)
    personality_cusps, personality_angles = swe.houses_ex(
        personality_jd, location["latitude"], location["longitude"], b"P"
    )
    design_cusps, design_angles = swe.houses_ex(
        design_jd, location["latitude"], location["longitude"], b"P"
    )
    design_utc = swe.revjul(design_jd, swe.GREG_CAL)
    design_hour = int(design_utc[3])
    design_minute = int((design_utc[3] - design_hour) * 60)
    design_second = round((((design_utc[3] - design_hour) * 60) - design_minute) * 60, 6)
    chart = {
        "schema": "resonance.chart.v1",
        "birth_input": {"date": birth_date, "time": birth_time, "place": place},
        "location": location,
        "utc_datetime": utc.isoformat(),
        "design_utc_datetime": f"{design_utc[0]:04d}-{design_utc[1]:02d}-{design_utc[2]:02d}T{design_hour:02d}:{design_minute:02d}:{design_second:09.6f}+00:00",
        "calculation": {
            "engine": "Swiss Ephemeris",
            "gate_width_degrees": GATE_WIDTH,
            "design_solar_offset_degrees": 88.0,
            "house_system": "Placidus",
        },
        "personality": _positions(personality_jd, personality_cusps, "Being"),
        "design": _positions(design_jd, design_cusps, "Design"),
        "angles": {
            "personality": list(personality_angles),
            "design": list(design_angles),
        },
        "houses": {"personality": list(personality_cusps), "design": list(design_cusps)},
        "address_contract": {
            "field_order": list(ADDRESS_FIELDS),
            "zodiac": {"degrees": 360, "coordinate": "tropical ecliptic longitude"},
            "gate_subdivisions": {"gates": 64, "lines": 384, "colors": 2304, "tones": 13824, "bases": 69120},
            "boundary": "69,120 is the Base-level gate subdivision table, not the full Stellar Proximology state space; 360 degrees belongs to the zodiac, not a separate hexagram wheel.",
        },
        "epistemic_status": "deterministic astronomical zodiac and gate-mapping calculations; interpretations and behavioral hypotheses remain separate",
    }
    chart["proportion_of_perspective"] = proportion_of_perspective(chart)
    return chart
