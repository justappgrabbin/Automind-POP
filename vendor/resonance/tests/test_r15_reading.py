import json
import re
import unittest
from unittest.mock import patch

from automind.resonance import reading
from automind.resonance.api import COACH_GUIDES, MYLIFE_GUIDES, coach_catalog, mylife_templates
from automind.resonance.chart import calculate_chart
from automind.resonance.local_models import models
from automind.resonance.reading import english_reading, structured_reading


class R15ReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chart = calculate_chart("1990-01-01", "12:00", "New York, US")

    def test_structured_readers_are_complete_english_without_weights(self):
        for focus, required in (
            ("human-design", ("structural reading", "not a behavioral verdict")),
            ("jyotish", ("sidereal ascendant", "not as fixed event predictions")),
        ):
            with patch.object(reading.models, "ready", return_value=False):
                result = english_reading(self.chart, focus)
            self.assertEqual(result["mode"], "complete-structured-english")
            self.assertGreater(len(result["text"]), 300)
            for phrase in required:
                self.assertIn(phrase, result["text"])
            self.assertIn("no reader area is left blank", result["notice"])

    def test_local_qwen_only_rewrites_structured_results(self):
        narrative = (
            "This structured map offers a practical way to notice how you make choices and use your energy. "
            "Keep the coordinate dimensions distinct and compare the reading with your own experience. "
            "It is an invitation to observe and experiment, not a fixed judgment about your life."
        )
        with patch.object(reading.models, "ready", return_value=True), \
             patch.object(reading.models, "active_model", return_value={"repo": "controlled-qwen"}), \
             patch.object(reading, "query", return_value=narrative) as model_query, \
             patch.object(reading, "provider", return_value="Controlled local Qwen"):
            result = english_reading(self.chart, "human-design")
        self.assertEqual(result["text"], narrative)
        self.assertEqual(result["mode"], "local-qwen-english")
        prompt = model_query.call_args.kwargs["user_message"]
        self.assertIn("verified_structured_result", prompt)
        self.assertIn(structured_reading(self.chart, "human-design"), prompt["verified_structured_result"])

    def test_model_failure_never_leaves_reader_empty(self):
        with patch.object(reading.models, "ready", return_value=True), \
             patch.object(reading.models, "active_model", return_value={"repo": "controlled-qwen"}), \
             patch.object(reading, "query", side_effect=RuntimeError("controlled failure")):
            result = english_reading(self.chart, "jyotish")
        self.assertGreater(len(result["text"]), 300)
        self.assertEqual(result["mode"], "complete-structured-english")
        self.assertIn("remains available", result["notice"])

    def test_every_model_has_an_official_on_demand_weights_link(self):
        status = models.status()
        self.assertEqual(len(status), 4)
        for model in status.values():
            self.assertEqual(model["weights_url"], f"https://huggingface.co/{model['repo']}")
            self.assertTrue(model["weights_url"].startswith("https://huggingface.co/Qwen/"))

    def test_every_original_template_and_coaching_workflow_has_english_context(self):
        self.assertEqual(len(MYLIFE_GUIDES), 12)
        self.assertEqual(set(COACH_GUIDES), {"career", "crisis", "spiritual", "startup"})
        for guide in [*MYLIFE_GUIDES.values(), *COACH_GUIDES.values()]:
            self.assertGreater(len(guide), 60)
            self.assertTrue(guide.isascii())

    def test_active_template_and_coach_surfaces_are_english_only(self):
        non_english = re.compile(r"[\u3400-\u9fff\u3040-\u30ff\uac00-\ud7af]")
        surfaces = [mylife_templates(), coach_catalog()]
        for surface in surfaces:
            self.assertIsNone(non_english.search(json.dumps(surface, ensure_ascii=False)))
        self.assertEqual(len(surfaces[0]["templates"]), 12)
        self.assertEqual(len(surfaces[1]["workflows"]), 4)
        for item in [*surfaces[0]["templates"], *surfaces[1]["workflows"]]:
            self.assertTrue(item["original_source_preserved"])
            self.assertTrue(item["english_guide"])
            if not item["original_source_in_english"]:
                self.assertEqual(item["text"], "")


if __name__ == "__main__":
    unittest.main()
