from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from .schema import InterpretationRule, KnowledgeAtom, PromptPack, SourceCard

CORPUS_ROOT = Path(__file__).resolve().parent / "assets" / "research-corpus" / "v0.3"

MAP_RETRIEVAL_TOPICS = {
    "body": ("Sacral response", "Bodily resources", "Open-center pressure", "Energy blockages"),
    "channels": ("Defined channels", "Ability pathways", "Channel combination", "Talent maturation"),
    "wealth": ("Sources of wealth", "Allocating resources", "Commitment boundaries", "main course"),
    "talent": ("2/4", "02-14", "Consciousness cross", "Key gates"),
    "relationship": ("Relationship boundaries", "Emotional amplification", "Network of trust", "Sense of direction"),
    "mission": ("Life mission", "Response", "Long-term main direction", "Consciousness cross"),
    "professional": ("Chart facts", "Professional basis", "Center", "Channel", "Gate"),
}

MAP_SYSTEM_PROMPTS = {
    "body": "You are a Human Design bodily-resource interpreter. Based only on chart facts and knowledge atoms, translate centers, channels, and Authority into bodily rhythms, pressures, and practices that can be observed.",
    "channels": "You are a Human Design integrated channel interpreter. Explain only channels that genuinely exist in the current chart, and relate multiple channels to real-world abilities, patterns of misuse, and paths to maturity.",
    "wealth": "You are a Human Design wealth-map interpreter. Based only on chart facts and knowledge atoms, explain sources of wealth, ways of earning money, commitment risks, and allocation of resources.",
    "talent": "You are a Human Design talent-map interpreter. Based only on chart facts and knowledge atoms, explain Lines, channels, gates, and the misuse of talents.",
    "relationship": "You are a Human Design relationship-map interpreter. Based only on chart facts and knowledge atoms, explain ways of connecting, boundaries, emotions, and relationship suitability.",
    "mission": "You are a Human Design mission-map interpreter. Based only on chart facts and knowledge atoms, explain the main direction in life, Strategy and Authority, and the Incarnation Cross.",
    "professional": "You are a Human Design professional-information interpreter. Outputs must be traceable to Type, Strategy, Authority, centers, channels, gates, and planetary activations.",
}


@lru_cache(maxsize=1)
def load_source_cards() -> tuple[SourceCard, ...]:
    return tuple(
        SourceCard(
            source_id=item["source_id"],
            title=item["title"],
            author=item["author"],
            language=item["language"],
            source_type=item["source_type"],
            url=item.get("url"),
            priority=item["priority"],
            copyright_policy=item["copyright_policy"],
            product_use=tuple(item["product_use"]),
        )
        for item in _read_json("sources.json")
    )


@lru_cache(maxsize=1)
def load_knowledge_atoms() -> tuple[KnowledgeAtom, ...]:
    return tuple(
        KnowledgeAtom(
            atom_id=item["atom_id"],
            source_ids=tuple(item["source_ids"]),
            topic=item["topic"],
            map_types=tuple(item["map_types"]),
            chart_keys=tuple(item["chart_keys"]),
            summary=item["summary"],
            user_translation=item["user_translation"],
        )
        for item in _read_json("knowledge_atoms.json")
    )


@lru_cache(maxsize=1)
def load_interpretation_rules() -> tuple[InterpretationRule, ...]:
    return tuple(
        InterpretationRule(
            rule_id=item["rule_id"],
            map_type=item["map_type"],
            applies_to=tuple(item["applies_to"]),
            title=item["title"],
            professional_basis=item["professional_basis"],
            user_language_template=item["user_language_template"],
            practice_template=item["practice_template"],
            source_atom_ids=tuple(item["source_atom_ids"]),
        )
        for item in _read_json("interpretation_rules.json")
    )


def build_prompt_pack(map_type: str, atom_ids: tuple[str, ...], rule_ids: tuple[str, ...]) -> PromptPack:
    map_key = normalize_map_type(map_type)
    return PromptPack(
        pack_id=f"v0.3:{map_key}",
        map_type=map_key,
        system_prompt=MAP_SYSTEM_PROMPTS[map_key],
        retrieval_topics=MAP_RETRIEVAL_TOPICS[map_key],
        atom_ids=atom_ids,
        rule_ids=rule_ids,
    )


def atoms_by_id() -> dict[str, KnowledgeAtom]:
    return {atom.atom_id: atom for atom in load_knowledge_atoms()}


def sources_by_id() -> dict[str, SourceCard]:
    return {source.source_id: source for source in load_source_cards()}


def normalize_map_type(map_type: str | None) -> str:
    if map_type in MAP_RETRIEVAL_TOPICS:
        return str(map_type)
    return "talent"


def _read_json(filename: str) -> list[dict]:
    path = CORPUS_ROOT / filename
    return json.loads(path.read_text(encoding="utf-8"))
