import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import swisseph as swe

from automind.resonance.chart import calculate_chart
from automind.resonance.engine import initial_designs
from automind.resonance.store import Store


class ResonanceTests(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(prefix="resonance-test-", suffix=".db")
        os.close(handle)
        os.unlink(self.path)
        self.store = Store(self.path)
        self.chart = calculate_chart("1990-01-01", "12:00", "New York, US")
        self.resident = self.store.create_resident("Test", "1990-01-01", "12:00", "New York, US", self.chart)
        # Research fixtures are explicit hypotheses, never chart-coordinate parity.
        self.design = self.store.add_design(self.resident["id"], None, {
            "prediction": {
                "statement": "In this five-response session only, Test will select 'written options' at least three times.",
                "target_option": "written options",
                "operator": ">=",
                "expected_value": 0.6,
                "basis": {
                    "source": "explicit-test-research-design",
                    "scope": "one five-response session; no general behavior claim",
                },
            },
            "experience": {
                "title": "Neutral research fixture",
                "kind": "choice-field",
                "config": {
                    "rounds": 5,
                    "instructions": "Choose freely; there is no preferred answer.",
                    "options": ["written options", "spoken options"],
                    "prompts": [f"Independent situation {index}" for index in range(1, 6)],
                },
            },
        })

    def tearDown(self):
        if os.path.exists(self.path):
            os.unlink(self.path)

    def test_full_chart_and_design_offset(self):
        self.assertEqual(self.chart["location"]["resolved"], "New York City, US")
        self.assertEqual(self.chart["utc_datetime"], "1990-01-01T17:00:00+00:00")
        self.assertEqual(len(self.chart["personality"]), 12)
        self.assertEqual(len(self.chart["design"]), 12)
        for layer in ("personality", "design"):
            for coordinate in self.chart[layer].values():
                self.assertIn(coordinate["gate"], range(1, 65))
                self.assertIn(coordinate["line"], range(1, 7))
                self.assertIn(coordinate["color"], range(1, 7))
                self.assertIn(coordinate["tone"], range(1, 7))
                self.assertIn(coordinate["base"], range(1, 6))
        difference = (self.chart["personality"]["Sun"]["longitude"] - self.chart["design"]["Sun"]["longitude"]) % 360
        self.assertAlmostEqual(difference, 88.0, places=6)

    def test_chart_creation_generates_no_behavioral_prediction_or_implicit_download(self):
        with patch("automind.resonance.engine.models.wanted", return_value=True), \
             patch("automind.resonance.engine.models.ready", return_value=False), \
             patch("automind.resonance.engine.models.job", return_value={"state": "idle", "error": None}), \
             patch("automind.resonance.engine.models.ensure") as ensure:
            self.assertEqual(initial_designs(self.resident), [])
        ensure.assert_not_called()

    def test_prediction_is_immutable(self):
        prediction_id = self.design["prediction"]["id"]
        with self.assertRaises(sqlite3.IntegrityError):
            with self.store.connect() as db:
                db.execute("UPDATE predictions SET statement='changed' WHERE id=?", (prediction_id,))

    def test_supported_contradicted_and_inconclusive(self):
        for matches, expected in ((5, "supported"), (0, "contradicted")):
            prediction = self.design["prediction"]
            session = self.store.start_session(self.design["experience"]["id"], self.resident["id"])
            other = next(option for option in self.design["experience"]["config"]["options"] if option != prediction["target_option"])
            for index in range(5):
                option = prediction["target_option"] if index < matches else other
                self.store.add_event(session["id"], index, "choice", {"option": option}, None)
            outcome = self.store.complete_session(session["id"])
            self.assertEqual(outcome["status"], expected)
        session = self.store.start_session(self.design["experience"]["id"], self.resident["id"])
        self.store.add_event(session["id"], 0, "choice", {"option": self.design["prediction"]["target_option"]}, None)
        self.assertEqual(self.store.complete_session(session["id"])["status"], "inconclusive")

    def test_network_retains_shared_gate_detail(self):
        second_chart = calculate_chart("1992-06-15", "08:30", "London, GB")
        self.store.create_resident("Second", "1992-06-15", "08:30", "London, GB", second_chart)
        network = self.store.network()
        self.assertEqual(len(network["nodes"]), 2)
        self.assertEqual(len(network["edges"]), 1)
        self.assertIn("shared_gates", network["edges"][0])


if __name__ == "__main__":
    unittest.main()
