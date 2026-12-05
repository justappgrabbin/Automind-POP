"""Resident-goal assistance grounded in MyLife, exact evidence and native context."""
from __future__ import annotations

from typing import Any

from .cultivation import CultivationService
from .evidence import retrieve_evidence
from .knowledge import KnowledgeService


class AssistanceService:
    def __init__(self, store):
        self.store = store
        self.knowledge = KnowledgeService(store)

    def build(self, resident_id: str) -> dict[str, Any]:
        resident = self.store.get_resident(resident_id)
        state = CultivationService(self.store).state(resident_id)
        profile = state["profile"]
        personal = self.store.personal_profile(resident_id)
        endeavors = self.store.list_endeavors(resident_id)
        active = next((item for item in endeavors if item.get("status") in {"active", "exploring"}), None)
        goal = (active or {}).get("purpose") or profile.get("quarter_goal") or profile.get("north_star") or "Choose one resident-defined next accomplishment"
        next_action = (active or {}).get("next_action") or "Define one observable result that can be completed in a single focus block"
        skills = personal.get("skills", "")
        availability = personal.get("availability", "Choose a realistic focus block with the resident")
        constraints = [value for value in (profile.get("current_pattern"), profile.get("risk_signal")) if value]
        support = profile.get("sounding_board") or "A resident-chosen reviewer or collaborator"
        query = " ".join([goal, skills, next_action]).strip()
        knowledge = self.knowledge.search(resident_id, query, limit=5) if query else {"results": []}
        logs = self.store.list_daily_logs(resident_id)[:5]
        sources = []
        for log in logs:
            sources.append({"id": f"daily-log-{log['id']}", "kind": "resident-daily-log", "text": log["note"],
                            "metadata": {"log_date": log["log_date"], "mood_score": log["mood_score"], "resonance_score": log["resonance_score"]}})
        for key in ("north_star", "quarter_goal", "current_pattern", "risk_signal", "sounding_board"):
            if profile.get(key):
                sources.append({"id": f"profile-{key}", "kind": "resident-mylife-profile", "text": profile[key], "metadata": {"field": key}})
        for index, result in enumerate(knowledge["results"]):
            sources.append({"id": f"knowledge-{result['chunk_id']}", "kind": "verbatim-document-quote",
                            "text": result["quote"], "metadata": {"document_id": result["document_id"], "title": result["document_title"], "sequence": result["sequence"]}})
        for consultation in self.store.list_hd_consultations(resident_id, limit=12):
            sources.append({
                "id": f"hd-consultation-{consultation['id']}",
                "kind": "native-human-design-consultation",
                "text": f"Question: {consultation['question']}\nAnswer: {consultation['answer']}",
                "metadata": {
                    "created_at": consultation["created_at"],
                    "focus": consultation["focus"],
                    "provider": consultation["provider"],
                    "model": consultation["model"],
                    "native_product_version": consultation["native_product_version"],
                },
            })
        evidence = retrieve_evidence(sources, query or goal, limit=8) if sources else {"evidence": [], "verified": True}
        plan = {
            "objective": goal,
            "next_accomplishment": next_action,
            "focus_block": availability,
            "resident_resources": {"skills": skills, "support": support, "endeavor": active},
            "constraints_to_design_around": constraints,
            "completion_observation": f"The resident records what changed after attempting: {next_action}",
            "review_questions": ["What was actually completed?", "What helped or obstructed it?", "What is the smallest useful next revision?"],
            "resident_authority": "The resident may change, postpone or reject this plan. It is not a prediction or a compulsory instruction.",
        }
        brief = {
            "role": "AutoMind practical solution-development brief",
            "objective": goal,
            "resident_context": plan,
            "exact_evidence": evidence["evidence"],
            "deliverable": "A small executable artifact or procedure that directly supports the next accomplishment, with setup and verification steps.",
            "evaluation_requirements": ["structural validity", "actual executability", "resident relevance", "traceability", "functional usefulness", "honest limitations"],
            "boundaries": ["Do not fabricate observations.", "Do not delegate deterministic calculations to a language model.", "Do not publish, spend money, contact people or access external sources without explicit consent."],
        }
        return {
            "resident_id": resident_id, "resident_name": resident["name"], "plan": plan,
            "knowledge_evidence": knowledge["results"], "evidence_memory": evidence,
            "automind_brief": brief,
            "implementation": "Native deterministic context assembly and exact evidence retrieval; no language-generation claim.",
            "provenance_boundary": "Resident records and verbatim document quotes are evidence inputs. The proposed plan is a generated planning aid, not source evidence or an observed accomplishment.",
        }
