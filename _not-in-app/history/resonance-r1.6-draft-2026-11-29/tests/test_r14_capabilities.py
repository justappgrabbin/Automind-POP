import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from automind.resonance import decision_bridge
from automind.resonance.api import public_prediction
from automind.resonance.chart import calculate_chart
from automind.resonance.decision_bridge import DecisionService
from automind.resonance.human_design import bodygraph, relationship, structure, transit
from automind.resonance.integrations import sage_catalog
from automind.resonance.jyotish import calculate_jyotish, compare_systems
from automind.resonance.knowledge import KnowledgeService
from automind.resonance.store import Store
from cabinet.providers import ProviderAnswer


class ControlledLanguageProvider:
    name = "controlled-test"
    model = "controlled-language-only"
    configured = True

    def complete(self, messages, *, temperature=None, max_tokens=2000, stream_handler=None):
        content = "Controlled language response; no engine calculation delegated."
        if stream_handler:
            stream_handler(content)
        return ProviderAnswer(content=content, provider=self.name, model=self.model)


class R14CapabilityTests(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(prefix="r14-test-", suffix=".db")
        os.close(handle)
        os.unlink(self.path)
        self.cabinet_path = self.path.removesuffix(".db") + ".cabinet.db"
        self.store = Store(self.path)
        self.chart = calculate_chart("1990-01-01", "12:00", "New York, US")
        self.other_chart = calculate_chart("1992-06-15", "08:30", "London, GB")
        self.resident = self.store.create_resident(
            "Capability QA", "1990-01-01", "12:00", "New York, US", self.chart
        )

    def tearDown(self):
        for path in (self.path, self.cabinet_path):
            if os.path.exists(path):
                os.unlink(path)

    def test_human_design_structure_bodygraph_relationship_and_transit(self):
        derived = structure(self.chart)
        self.assertEqual(len(derived["activations"]), 24)
        self.assertIn(derived["type"], {
            "Generator", "Manifesting Generator", "Manifestor", "Projector", "Reflector"
        })
        self.assertRegex(derived["profile"], r"^[1-6] / [1-6]$")
        graph = bodygraph(self.chart)
        self.assertEqual(len(graph["centers"]), 9)
        self.assertEqual(len(graph["channels"]), 36)
        self.assertEqual(
            sum(channel["defined"] for channel in graph["channels"]),
            len(derived["channels"]),
        )
        composite = relationship(self.chart, self.other_chart)
        self.assertIn("shared_gates", composite)
        self.assertIn("electromagnetic_channels", composite)
        self.assertIn("new_composite_channels", composite)
        self.assertNotIn("compatibility_score", composite)
        overlay = transit(self.chart, "2026-11-30T12:00:00")
        self.assertEqual(len(overlay["activations"]), 24)
        self.assertIn("temporarily_completed_channels", overlay)
        self.assertIn("no event prediction", overlay["interpretation_boundary"])

    def test_jyotish_is_independent_sidereal_calculation(self):
        result = calculate_jyotish(self.chart)
        self.assertEqual(result["calculation"]["zodiac"], "sidereal")
        self.assertEqual(result["calculation"]["ayanamsha"], "Lahiri")
        self.assertEqual(result["calculation"]["house_system"], "whole sign from sidereal ascendant")
        self.assertEqual(len(result["positions"]), 9)
        self.assertEqual(len(result["houses"]), 12)
        self.assertEqual(len(result["vimshottari"]), 18)
        self.assertIn("navamsha", result["positions"]["Moon"])
        self.assertNotEqual(
            result["positions"]["Sun"]["longitude"],
            self.chart["personality"]["Sun"]["longitude"],
        )
        comparison = compare_systems(self.chart)
        self.assertIn("neither validates the other", comparison["comparison"])

    def test_open_prediction_is_sealed_without_mutating_original(self):
        original = {
            "statement": "A narrow prerecorded session expectation",
            "target_option": "option A",
            "expected_value": 0.6,
            "outcome": None,
        }
        sealed = public_prediction(original)
        self.assertEqual(sealed["prediction_disclosure"], "sealed")
        self.assertIsNone(sealed["target_option"])
        self.assertIsNone(sealed["expected_value"])
        self.assertNotEqual(sealed["statement"], original["statement"])
        self.assertEqual(original["target_option"], "option A")
        completed = {**original, "outcome": {"status": "supported"}}
        self.assertIs(public_prediction(completed), completed)

    def test_personal_profile_and_endeavors_persist(self):
        saved = self.store.save_personal_profile(self.resident["id"], {
            "philosophy": "Resident-defined direction",
            "skills": "Systems architecture",
            "availability": "Tuesday mornings",
            "investment_principles": "Preserve optionality",
        })
        self.assertIn("updated_at", saved)
        self.assertEqual(
            self.store.personal_profile(self.resident["id"])["skills"],
            "Systems architecture",
        )
        endeavor = self.store.create_endeavor(self.resident["id"], {
            "title": "Build a verified collaboration prototype",
            "purpose": "Test complementary contribution",
            "next_action": "Invite one collaborator",
            "status": "exploring",
        })
        updated = self.store.update_endeavor(endeavor["id"], {
            "status": "active", "milestone": "First working session complete"
        })
        self.assertEqual(updated["status"], "active")
        self.assertEqual(
            self.store.list_endeavors(self.resident["id"])[0]["milestone"],
            "First working session complete",
        )

    def test_knowledge_ingestion_and_exact_quote_retrieval(self):
        service = KnowledgeService(self.store)
        text = (
            "Project Northstar studies complementary collaboration.\n\n"
            "The exact review protocol requires independent responses before disclosure. "
            "No general behavioral conclusion is drawn from one session."
        )
        document = service.ingest(
            self.resident["id"], "northstar.md", text.encode("utf-8"), "Northstar notes"
        )
        self.assertEqual(document["media_type"], "md")
        self.assertGreaterEqual(document["chunk_count"], 1)
        self.assertTrue(document["extraction"]["keywords"])
        result = service.search(
            self.resident["id"], "independent responses before disclosure"
        )
        self.assertTrue(result["results"])
        self.assertTrue(result["results"][0]["exact_phrase"])
        self.assertIn(
            "independent responses before disclosure",
            result["results"][0]["quote"],
        )
        self.assertEqual(service.search(self.resident["id"], "absentphrase")["results"], [])

    def test_native_decision_workflow_with_controlled_language_provider(self):
        service = DecisionService(self.store)
        catalog = service.catalog()
        self.assertGreaterEqual(len(catalog["advisors"]), 3)
        self.assertIn("analyst", {advisor["id"] for advisor in catalog["advisors"]})
        with patch.object(decision_bridge, "QwenLanguageProvider", ControlledLanguageProvider):
            result = service.deliberate(
                self.resident["id"],
                "Should we test a small collaboration prototype?",
                "Two weeks are available; preserve a reversible exit.",
                ["analyst", "munger", "jung"],
            )
        self.assertTrue(result["provider_configured"])
        self.assertEqual(len(result["session"]["turns"]), 3)
        self.assertTrue(all(
            turn["provider"] == "controlled-test"
            for turn in result["session"]["turns"]
        ))
        self.assertGreaterEqual(len(result["decision_map"]["options"]), 3)
        self.assertGreaterEqual(len(result["decision_map"]["evolution_paths"]), 3)
        decision_id = result["decision"]["id"]
        reviewed = service.review(decision_id, "The reversible test completed.")
        self.assertEqual(reviewed["review_outcome"], "The reversible test completed.")

    def test_offline_decision_workflow_is_explicitly_not_model_generated(self):
        service = DecisionService(self.store)
        with patch.object(decision_bridge, "ready", return_value=False), patch.object(
            decision_bridge, "openai_configured", return_value=False
        ):
            result = service.deliberate(
                self.resident["id"],
                "Should we preserve the current release?",
                "Keep all previous artifacts intact.",
                ["analyst"],
            )
        self.assertFalse(result["provider_configured"])
        self.assertIn("offline", result["notice"])
        self.assertEqual(result["session"]["turns"][0]["provider"], "local-fallback")
        self.assertIn("离线骨架", result["decision_map"]["confidence_note"])

    def test_complete_optional_coaching_workflows_and_resident_records(self):
        workflows = sage_catalog()
        self.assertEqual({item["skill"] for item in workflows}, {
            "career", "crisis", "spiritual", "startup"
        })
        for item in workflows:
            source = (
                Path(__file__).resolve().parents[1]
                / "sources" / "sage-coach" / "skills" / item["skill"] / "SKILL.md"
            )
            with open(source, encoding="utf-8") as handle:
                self.assertEqual(item["text"], handle.read())
        session = self.store.save_coach_session(
            self.resident["id"], "career", {"direction": "Resident-defined next step"}
        )
        self.assertEqual(session["answers"]["direction"], "Resident-defined next step")
        self.assertEqual(len(self.store.list_coach_sessions(self.resident["id"])), 1)


if __name__ == "__main__":
    unittest.main()
