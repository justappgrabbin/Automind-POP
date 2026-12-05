import io
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from docx import Document
from pypdf import PdfWriter
from reportlab.pdfgen import canvas

from automind.resonance.assistance import AssistanceService
from automind.resonance.chart import ADDRESS_FIELDS, calculate_chart
from automind.resonance.cultivation import CultivationService
from automind.resonance.development_resources import inventory
from automind.resonance.engine import generate
from automind.resonance.evaluation import evaluate_experience
from automind.resonance.knowledge import KnowledgeService, extract_bytes
from automind.resonance.store import Store


def model_design(name="Model QA", idea="test a neutral choice session"):
    return {
        "prediction": {
            "statement": f"In this five-response session only, {name} will select 'written options' at least three times.",
            "target_option": "written options", "alternative_option": "spoken options",
            "operator": ">=", "expected_value": 0.6,
        },
        "experience": {
            "title": "Neutral communication choices", "kind": "choice-field",
            "config": {"rounds": 5, "instructions": "Choose freely; there is no preferred answer.",
                       "options": ["written options", "spoken options"],
                       "prompts": [f"Independent situation {index}" for index in range(1, 6)]},
        },
    }


class R16CapabilityTests(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(prefix="r16-test-", suffix=".db")
        os.close(handle); os.unlink(self.path)
        self.store = Store(self.path)
        self.chart = calculate_chart("1990-01-01", "12:00", "New York, US")
        self.resident = self.store.create_resident("Model QA", "1990-01-01", "12:00", "New York, US", self.chart)

    def tearDown(self):
        if os.path.exists(self.path): os.unlink(self.path)

    def test_thirteen_addresses_and_linked_perspectives(self):
        self.assertEqual(self.chart["address_contract"]["zodiac"]["degrees"], 360)
        self.assertEqual(self.chart["address_contract"]["gate_subdivisions"]["bases"], 69120)
        self.assertNotIn("wheel", self.chart["address_contract"])
        self.assertIn("not a separate hexagram wheel", self.chart["address_contract"]["boundary"])
        self.assertEqual(set(self.chart["proportion_of_perspective"]), {"Movement", "Evolution", "Being", "Design", "Space"})
        for layer, dimension in (("personality", "Being"), ("design", "Design")):
            for position in self.chart[layer].values():
                address = position["stellar_address"]
                self.assertEqual(tuple(address["field_order"]), ADDRESS_FIELDS)
                self.assertTrue(all(field in address for field in ADDRESS_FIELDS))
                self.assertEqual(address["dimension"], dimension)
                self.assertEqual(address["degree"], position["degree_minute_second"]["degree"])
        self.assertAlmostEqual((self.chart["personality"]["Sun"]["longitude"] - self.chart["design"]["Sun"]["longitude"]) % 360, 88.0, places=6)

    @patch("automind.resonance.engine.models")
    def test_strict_model_generation_success_and_invalid_failure(self, models):
        models.wanted.return_value = True; models.ready.return_value = True
        models.active_model.return_value = {"name": "Controlled Qwen", "repo": "local-test"}
        models.query.return_value = (json.dumps(model_design()), 0.1, 100, 200, {"provider": "local-qwen"})
        designs, notice = generate(self.resident, "Explore communication choices")
        self.assertEqual(len(designs), 1)
        self.assertIn("strict JSON validated", notice)
        basis = designs[0]["prediction"]["basis"]
        self.assertTrue(basis["generation"]["strict_validation"])
        self.assertFalse(basis["generation"]["repair"])
        self.assertEqual(len(basis["stellar_address"]["field_order"]), 13)
        models.query.return_value = ('{"prediction":{"statement":"incomplete"}}', 0.1, 100, 20, {"provider": "local-qwen"})
        designs, notice = generate(self.resident, "Explore communication choices")
        self.assertEqual(designs, [])
        self.assertIn("could not be validated", notice)
        self.assertIn("No fallback or remote model was used", notice)

    @patch("automind.resonance.engine.models")
    def test_unavailable_model_reports_condition_without_output(self, models):
        models.wanted.return_value = True; models.ready.return_value = False
        models.job.return_value = {"state": "error", "error": "real download failure"}
        designs, notice = generate(self.resident, "", automatic=True)
        self.assertEqual(designs, [])
        self.assertIn("real download failure", notice)
        models.query.assert_not_called()

    def test_evaluator_separates_structure_from_functional_quality(self):
        design = model_design()
        design["prediction"]["basis"] = {"stellar_address": self.chart["personality"]["Sun"]["stellar_address"], "source": "test", "epistemic_status": "hypothesis", "scope": "one prerecorded session", "idea": "communication"}
        design["prediction"]["basis"]["mylife_context"] = {"goal": "communication"}
        evaluated = evaluate_experience(design, self.resident)
        self.assertTrue(evaluated["structural_valid"])
        self.assertEqual(evaluated["checks"]["structural_validity"]["score"], 1.0)
        self.assertGreater(evaluated["checks"]["functional_usefulness"]["score"], 0.8)
        design["experience"]["config"]["instructions"] = "Choose written options; it is the best and correct answer."
        biased = evaluate_experience(design, self.resident)
        self.assertTrue(biased["structural_valid"])
        self.assertLess(biased["quality"], evaluated["quality"])
        self.assertLess(biased["checks"]["neutrality"]["score"], 1.0)

    def test_all_document_formats_ingest_and_assistance_preserves_evidence(self):
        service = KnowledgeService(self.store)
        phrase = "Systems architecture supports independent economic practice."
        payloads = {
            "note.txt": phrase.encode(), "note.md": f"# Practice\n\n{phrase}".encode(),
            "note.csv": f"topic,observation\nsystems,{phrase}".encode(),
            "note.json": json.dumps({"observation": phrase}).encode(),
            "note.html": f"<html><style>hidden</style><body><p>{phrase}</p></body></html>".encode(),
        }
        stream = io.BytesIO(); pdf = canvas.Canvas(stream); pdf.drawString(72, 720, phrase); pdf.save()
        payloads["note.pdf"] = stream.getvalue()
        document = Document(); document.add_paragraph(phrase); stream = io.BytesIO(); document.save(stream)
        payloads["note.docx"] = stream.getvalue()
        for filename, content in payloads.items():
            extracted, _ = extract_bytes(filename, content)
            self.assertIn("Systems architecture", extracted, filename)
            saved = service.ingest(self.resident["id"], filename, content)
            self.assertGreater(saved["chunk_count"], 0)
        found = service.search(self.resident["id"], "economic independence")
        self.assertTrue(found["results"])
        self.store.save_personal_profile(self.resident["id"], {"skills": "Systems architecture", "availability": "Tuesday 09:00 for 45 minutes"})
        self.store.create_endeavor(self.resident["id"], {"title": "Independent consulting", "domain": "career", "purpose": "Build economic independence through systems architecture", "next_action": "Draft one testable consulting offer", "status": "active"})
        assistance = AssistanceService(self.store).build(self.resident["id"])
        self.assertEqual(assistance["plan"]["next_accomplishment"], "Draft one testable consulting offer")
        self.assertTrue(assistance["automind_brief"]["exact_evidence"])
        self.assertTrue(assistance["evidence_memory"]["verified"])
        state = CultivationService(self.store).save_profile(self.resident["id"], {"enabled": True, "initial_layer": 3, "quarter_goal": "Economic independence", "current_pattern": "Planning without shipping", "risk_signal": "No focus block", "sounding_board": "Peer review"})
        plan = state["cycles"][0]["decision"]["development_plan"]
        self.assertEqual(plan["next_action"], "Draft one testable consulting offer")
        self.assertEqual(plan["skills_to_contribute"], "Systems architecture")

    def test_resource_inventory_does_not_claim_integration(self):
        resources = inventory()["resources"]
        self.assertEqual(len(resources), 7)
        self.assertTrue(all("not integrated or executed" in item["status"] for item in resources))


if __name__ == "__main__": unittest.main()
