import json
import os
from pathlib import Path
import re
import tempfile
import unittest
from unittest.mock import patch

from automind.resonance import api as api_module
from automind.resonance.assistance import AssistanceService
from automind.resonance.chart import ADDRESS_FIELDS, calculate_chart
from automind.resonance.human_design_llm import (
    MAP_TYPES,
    PROVENANCE,
    calculation_boundary,
    consult,
    english_report,
    native_relationship,
    native_structure,
    native_timing,
    native_uncertainty,
    native_workspace,
)
from automind.resonance.source_access import access
from automind.resonance.store import Store

CJK = re.compile(r"[\u3400-\u9fff]")


class FakeLocalModels:
    def __init__(self, ready=True, output=None):
        self._ready = ready
        self.output = output or (
            "Your chart suggests an experiment in pacing, not a fixed conclusion. "
            "Try recording one decision before and after you use your stated authority, "
            "then compare what changed. What situation would you like to examine first?"
        )
        self.calls = []

    def ready(self, task):
        return self._ready and task == "ideas"

    def active_model(self, task):
        return {"repo": "Qwen/Qwen2.5-0.5B-Instruct", "name": "Qwen2.5 0.5B Instruct"}

    def query(self, task, system, user, **kwargs):
        self.calls.append({"task": task, "system": system, "user": user, "kwargs": kwargs})
        return self.output, 0.1, 100, 50, {"provider": "local-qwen"}


class HumanDesignLLMIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chart = calculate_chart("1988-10-09", "20:30", "Shanghai, CN")
        cls.other = calculate_chart("1990-01-01", "12:00", "New York, US")

    def assertEnglish(self, value):
        self.assertIsNone(CJK.search(json.dumps(value, ensure_ascii=False)))

    def test_exact_pristine_source_and_native_workspace(self):
        root = Path(__file__).resolve().parents[1] / "sources" / "human-design-llm"
        self.assertTrue((root / "human_design" / "engine.py").is_file())
        self.assertTrue((root / "skills" / "human-design" / "SKILL.md").is_file())
        self.assertIn("MIT License", (root / "LICENSE").read_text(encoding="utf-8"))
        source = access.catalog()["human-design-llm"]
        self.assertTrue(source["embedded"])
        self.assertEqual(source["commit"], PROVENANCE["commit"])
        self.assertEqual(source["terms_documents"], ["LICENSE"])
        self.assertIn("MIT License", access.terms("human-design-llm")["documents"][0]["text"])
        workspace = native_workspace(self.chart)
        self.assertEqual(workspace["provenance"]["commit"], PROVENANCE["commit"])
        self.assertEqual(workspace["provenance"]["calculation_engine"]["name"], "pyhd")
        self.assertEqual(len(workspace["overview"]["sections"]), 8)
        self.assertIn("native_whole_chart_section_keys", workspace["overview"])
        self.assertIn("core", workspace["overview"]["native_whole_chart_section_keys"])
        self.assertIn("<svg", workspace["bodygraph_svg"])
        self.assertEnglish(workspace)
        second_workspace = native_workspace(self.other)
        self.assertIn("Generator", second_workspace["bodygraph_svg"])
        self.assertEnglish(second_workspace)
        for layer in ("personality", "design"):
            for position in self.chart[layer].values():
                self.assertEqual(tuple(position["stellar_address"]["field_order"]), ADDRESS_FIELDS)

    def test_primary_human_design_facts_do_not_blend_stellar_coordinates(self):
        primary = native_structure(self.other)
        self.assertEqual(primary["type"], "Pure Generator")
        self.assertEqual(primary["authority"], "Sacral")
        self.assertTrue(primary["profile"].startswith("2/4"))
        self.assertEqual(primary["defined_centers"], ["Sacral", "Root"])
        boundary = calculation_boundary()
        self.assertIn("300 degrees", boundary["known_difference"])
        self.assertIn("302 degrees", boundary["known_difference"])
        self.assertIn("360 degrees belongs to the zodiac", boundary["zodiac"])
        self.assertIn("not a second 360-degree hexagram wheel", boundary["zodiac"])
        with patch.object(api_module.store, "get_resident", return_value={"chart": self.other}):
            response = api_module.human_design_chart("synthetic-resident")
        self.assertEqual(response["structure"]["type"], "Pure Generator")
        self.assertIn("Pure Generator", response["english_context"])
        self.assertNotIn("Projector configuration", response["english_context"])
        self.assertEqual(response["stellar_structure"]["type"], "Projector")
        self.assertEqual(len(response["stellar_structure"]["activations"]), 24)

    def test_all_native_report_maps_execute_and_are_english(self):
        for map_type in MAP_TYPES:
            with self.subTest(map_type=map_type):
                report = english_report(self.chart, map_type)
                self.assertTrue(report["sections"])
                self.assertEqual(report["native_trace"]["native_product"], "human-design-llm")
                self.assertEqual(report["native_trace"]["native_version"], "0.7.1")
                self.assertTrue(report["native_trace"]["native_section_keys"])
                self.assertEnglish(report)

    def test_native_relationship_timing_and_uncertainty(self):
        relationship = native_relationship(self.chart, self.other, "A", "B")
        self.assertEqual(relationship["native_reading_section_keys"], [
            "relationship-skeleton", "resonance", "friction", "decision-sync", "relationship-practice"
        ])
        self.assertEnglish(relationship)
        timing = native_timing(self.chart, "2026-11-30T12:00")
        self.assertEqual(timing["native_reading_section_keys"], [
            "current-atmosphere", "pressure-points", "decision-window", "timing-practice"
        ])
        self.assertEnglish(timing)
        uncertainty = native_uncertainty(self.chart, 30, 30, 30)
        self.assertEqual(uncertainty["sample_count"], 3)
        self.assertEqual(len(uncertainty["samples"]), 3)
        self.assertEnglish(uncertainty)

    def test_consultation_requires_real_local_model_without_remote_fallback(self):
        unavailable = FakeLocalModels(ready=False)
        with self.assertRaisesRegex(RuntimeError, "no DeepSeek, hosted inference, or scripted"):
            consult(self.chart, "How should I examine this decision?", "decision", [], unavailable)
        self.assertEqual(unavailable.calls, [])

    def test_consultation_api_reports_readiness_without_http_or_persistence_failure(self):
        with patch.object(api_module.store, "get_resident", return_value={"chart": self.chart}), \
             patch.object(api_module.models, "ready", return_value=False), \
             patch.object(api_module, "native_consult") as native_call, \
             patch.object(api_module.store, "create_hd_consultation") as create_record:
            result = api_module.human_design_consult(
                "synthetic-resident",
                api_module.ConsultationInput(question="How should I examine this decision?"),
            )
        self.assertEqual(result["status"], "local-model-unavailable")
        self.assertIsNone(result["record"])
        self.assertIn("No consultation record was saved", result["message"])
        native_call.assert_not_called()
        create_record.assert_not_called()

    def test_consultation_uses_native_grounding_and_local_qwen(self):
        local = FakeLocalModels()
        result = consult(self.chart, "How should I examine this decision?", "decision", [], local)
        self.assertEqual(result["provider"], "local-qwen")
        self.assertEqual(result["model"], "Qwen/Qwen2.5-0.5B-Instruct")
        self.assertEqual(result["native_product"], "human-design-llm")
        self.assertEqual(len(local.calls), 1)
        call = local.calls[0]
        self.assertEqual(call["task"], "ideas")
        self.assertEqual(call["user"]["resident_question"], "How should I examine this decision?")
        self.assertTrue(call["user"]["native_chart_facts"])
        self.assertNotIn("DEEPSEEK_API_KEY", call["system"])
        self.assertEnglish(result)

    def test_consultation_history_persists(self):
        handle, path = tempfile.mkstemp(prefix="hd-consultation-", suffix=".db")
        os.close(handle)
        os.unlink(path)
        try:
            store = Store(path)
            resident = store.create_resident("Native QA", "1988-10-09", "20:30", "Shanghai, CN", self.chart)
            result = consult(self.chart, "What should I observe?", "overview", [], FakeLocalModels())
            record = store.create_hd_consultation(resident["id"], "What should I observe?", result)
            saved = store.list_hd_consultations(resident["id"])
            self.assertEqual(saved, [record])
            self.assertEqual(saved[0]["answer"], result["text"])
            store.create_endeavor(resident["id"], {
                "title": "Observation practice", "domain": "research",
                "purpose": "What should I observe?", "next_action": "Record one decision",
                "status": "active",
            })
            assistance = AssistanceService(store).build(resident["id"])
            consultation_evidence = [
                item for item in assistance["evidence_memory"]["evidence"]
                if item["kind"] == "native-human-design-consultation"
            ]
            self.assertTrue(consultation_evidence)
            self.assertTrue(assistance["evidence_memory"]["verified"])
            self.assertIn("What should I observe?", consultation_evidence[0]["quote"])
        finally:
            if os.path.exists(path):
                os.unlink(path)


if __name__ == "__main__":
    unittest.main()
