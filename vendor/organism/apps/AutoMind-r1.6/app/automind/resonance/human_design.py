"""Executable Human Design structure derived from the Swiss Ephemeris chart.

Coordinates stay distinct: no gate/line/color/tone/base arithmetic is used here.
Structural descriptions are calculation results, not behavioral or scientific claims.
"""
from __future__ import annotations

from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo

from .chart import calculate_chart

CENTER_GATES = {
    "Head": (64, 61, 63), "Ajna": (47, 24, 4, 17, 43, 11),
    "Throat": (62, 23, 56, 35, 12, 45, 33, 20, 8, 31, 16),
    "G": (7, 1, 13, 10, 25, 15, 46, 2), "Heart": (21, 40, 26, 51),
    "Sacral": (5, 14, 29, 59, 9, 3, 42, 27, 34),
    "Spleen": (48, 57, 44, 50, 32, 28, 18),
    "Solar Plexus": (36, 22, 37, 6, 49, 55, 30),
    "Root": (58, 38, 54, 53, 60, 52, 19, 39, 41),
}
CHANNELS = (
    (1, 8), (2, 14), (3, 60), (4, 63), (5, 15), (6, 59), (7, 31),
    (9, 52), (10, 20), (10, 34), (10, 57), (11, 56), (12, 22),
    (13, 33), (16, 48), (17, 62), (18, 58), (19, 49), (20, 34),
    (20, 57), (34, 57), (21, 45), (23, 43), (24, 61), (25, 51), (26, 44),
    (27, 50), (28, 38), (29, 46), (30, 41), (32, 54), (35, 36),
    (37, 40), (39, 55), (42, 53), (47, 64),
)
CENTER_POSITIONS = {
    "Head": (250, 34), "Ajna": (250, 112), "Throat": (250, 202),
    "G": (250, 294), "Heart": (344, 356), "Sacral": (250, 426),
    "Spleen": (112, 356), "Solar Plexus": (388, 446), "Root": (250, 524),
}
GATE_NAMES = {
    1:"Creative expression",2:"Direction",3:"Ordering change",4:"Formulation",5:"Patterns",6:"Boundaries",7:"Guidance",8:"Contribution",
    9:"Focus",10:"Behavior",11:"Ideas",12:"Expression",13:"Listening",14:"Resources",15:"Extremes",16:"Skills",17:"Opinions",
    18:"Correction",19:"Approach",20:"Presence",21:"Control",22:"Openness",23:"Insight",24:"Reflection",25:"Acceptance",
    26:"Influence",27:"Care",28:"Purpose",29:"Commitment",30:"Desire",31:"Leadership",32:"Continuity",33:"Retreat",34:"Power",
    35:"Experience",36:"Crisis",37:"Cooperation",38:"Opposition",39:"Provocation",40:"Solitude",41:"Imagination",42:"Completion",
    43:"Breakthrough",44:"Pattern recognition",45:"Distribution",46:"Embodiment",47:"Realization",48:"Depth",49:"Rejection",
    50:"Values",51:"Initiative",52:"Stillness",53:"Beginnings",54:"Aspiration",55:"Mood",56:"Stimulation",57:"Intuition",
    58:"Improvement",59:"Connection",60:"Limitation",61:"Inner truth",62:"Details",63:"Doubt",64:"Possibility",
}


def gate_center(gate: int) -> str:
    return next(center for center, gates in CENTER_GATES.items() if gate in gates)


def activations(chart: dict) -> list[dict[str, Any]]:
    rows = []
    for layer in ("personality", "design"):
        for planet, coordinate in chart[layer].items():
            rows.append({
                "layer": layer, "planet": planet, **coordinate,
                "center": gate_center(coordinate["gate"]), "name": GATE_NAMES[coordinate["gate"]],
            })
    return rows


def structure(chart: dict) -> dict[str, Any]:
    rows = activations(chart)
    active = {row["gate"] for row in rows}
    defined_channels = []
    for left, right in CHANNELS:
        if left in active and right in active:
            centers = tuple(sorted((gate_center(left), gate_center(right))))
            defined_channels.append({"gates": [left, right], "centers": centers, "name": f"{GATE_NAMES[left]} / {GATE_NAMES[right]}"})
    defined = {center for channel in defined_channels for center in channel["centers"]}
    adjacency = {center: set() for center in CENTER_GATES}
    for channel in defined_channels:
        a, b = channel["centers"]
        adjacency[a].add(b); adjacency[b].add(a)
    unseen = set(defined); components = []
    while unseen:
        pending = [unseen.pop()]; component = set(pending)
        while pending:
            for neighbor in adjacency[pending.pop()]:
                if neighbor in unseen:
                    unseen.remove(neighbor); component.add(neighbor); pending.append(neighbor)
        components.append(sorted(component))
    sacral = "Sacral" in defined
    throat = "Throat" in defined
    motors = {"Heart", "Solar Plexus", "Root"} & defined
    motor_throat = any("Throat" in component and motors.intersection(component) for component in components)
    if not defined:
        hd_type = "Reflector"
    elif sacral:
        hd_type = "Manifesting Generator" if motor_throat else "Generator"
    elif motor_throat:
        hd_type = "Manifestor"
    else:
        hd_type = "Projector"
    if "Solar Plexus" in defined:
        authority = "Emotional"
    elif sacral:
        authority = "Sacral"
    elif "Spleen" in defined:
        authority = "Splenic"
    elif "Heart" in defined:
        authority = "Ego"
    elif "G" in defined:
        authority = "Self-projected"
    elif not defined:
        authority = "Lunar / reflector timing"
    else:
        authority = "Environment / outer authority"
    personality_sun = chart["personality"]["Sun"]
    design_sun = chart["design"]["Sun"]
    return {
        "schema": "resonance.human-design.v1", "calculation_source": "existing Swiss Ephemeris chart; derived 36-channel graph",
        "type": hd_type, "authority": authority, "profile": f"{personality_sun['line']} / {design_sun['line']}",
        "definition": {1:"Single",2:"Split",3:"Triple split",4:"Quadruple split"}.get(len(components), "None"),
        "defined_centers": sorted(defined), "undefined_centers": sorted(set(CENTER_GATES) - defined),
        "definition_components": components, "channels": defined_channels, "activations": rows,
        "incarnation_cross_coordinates": {
            "personality_sun_gate": personality_sun["gate"], "personality_earth_gate": chart["personality"]["Earth"]["gate"],
            "design_sun_gate": design_sun["gate"], "design_earth_gate": chart["design"]["Earth"]["gate"],
        },
        "interpretation_boundary": "Structural Human Design calculation only; not a validated behavioral, health, or relationship prediction.",
    }


def bodygraph(chart: dict) -> dict[str, Any]:
    derived = structure(chart)
    centers = []
    for name, (x, y) in CENTER_POSITIONS.items():
        centers.append({"name": name, "x": x, "y": y, "defined": name in derived["defined_centers"],
                        "active_gates": sorted({row["gate"] for row in derived["activations"] if row["center"] == name})})
    defined_pairs = {tuple(channel["gates"]) for channel in derived["channels"]}
    channels = [{"gates": [a, b], "centers": [gate_center(a), gate_center(b)], "defined": (a, b) in defined_pairs} for a, b in CHANNELS]
    return {"centers": centers, "channels": channels, "view_box": "0 0 500 570"}


def relationship(left_chart: dict, right_chart: dict) -> dict[str, Any]:
    left = structure(left_chart); right = structure(right_chart)
    lg = {row["gate"] for row in left["activations"]}; rg = {row["gate"] for row in right["activations"]}
    composite = lg | rg
    electromagnetic = []
    for a, b in CHANNELS:
        if (a in lg and b in rg and b not in lg) or (b in lg and a in rg and a not in lg) or (a in rg and b in lg and b not in rg) or (b in rg and a in lg and a not in rg):
            if not ({a, b} <= lg or {a, b} <= rg):
                electromagnetic.append([a, b])
    new_channels = [[a, b] for a, b in CHANNELS if {a, b} <= composite and not ({a, b} <= lg or {a, b} <= rg)]
    combined_defined_centers = sorted({gate_center(gate) for a, b in CHANNELS if {a, b} <= composite for gate in (a, b)})
    same = []
    for la in left["activations"]:
        for ra in right["activations"]:
            if la["gate"] == ra["gate"]:
                same.append({"gate": la["gate"], "same_line": la["line"] == ra["line"],
                             "left": f"{la['layer']} {la['planet']}", "right": f"{ra['layer']} {ra['planet']}"})
    return {
        "schema": "resonance.human-design.relationship.v1", "composite_gates": sorted(composite),
        "shared_gates": sorted(lg & rg), "electromagnetic_channels": electromagnetic,
        "new_composite_channels": new_channels, "combined_defined_centers": combined_defined_centers,
        "same_gate_activations": same,
        "left": {key: left[key] for key in ("type", "authority", "profile", "defined_centers")},
        "right": {key: right[key] for key in ("type", "authority", "profile", "defined_centers")},
        "interpretation_boundary": "These are chart-structure relationships, not compatibility scores or predictions about people.",
    }


def transit(chart: dict, local_datetime: str | None = None) -> dict[str, Any]:
    zone = ZoneInfo(chart["location"]["timezone"])
    moment = datetime.fromisoformat(local_datetime) if local_datetime else datetime.now(zone)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=zone)
    transit_chart = calculate_chart(moment.date().isoformat(), moment.strftime("%H:%M:%S"), chart["birth_input"]["place"])
    natal = structure(chart)
    natal_gates = {row["gate"] for row in natal["activations"]}
    moving = activations(transit_chart)
    moving_gates = {row["gate"] for row in moving}
    completed = [[a, b] for a, b in CHANNELS if {a, b} <= natal_gates | moving_gates and not {a, b} <= natal_gates]
    return {"local_datetime": moment.isoformat(), "transit_chart": transit_chart, "activations": moving,
            "temporarily_completed_channels": completed,
            "interpretation_boundary": "Timed coordinate overlay only; no event prediction is generated."}
