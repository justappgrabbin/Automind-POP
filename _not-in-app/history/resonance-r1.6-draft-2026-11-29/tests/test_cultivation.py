import os
import tempfile
import unittest

from automind.resonance.chart import calculate_chart
from automind.resonance.cultivation import CultivationService, SOURCE
from automind.resonance.store import Store


class CultivationIntegrationTests(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(prefix="cultivation-test-", suffix=".db")
        os.close(handle)
        os.unlink(self.path)
        self.store = Store(self.path)
        chart = calculate_chart("1990-01-01", "12:00", "New York, US")
        self.resident = self.store.create_resident(
            "Cultivation QA", "1990-01-01", "12:00", "New York, US", chart
        )
        self.service = CultivationService(self.store)
        self.profile = {
            "enabled": True,
            "initial_layer": 2,
            "north_star": "Build carefully and remain honest about evidence.",
            "quarter_goal": "Finish one verified autonomous loop.",
            "current_pattern": "I fragment focus when notifications arrive.",
            "risk_signal": "I feel an urgent need to respond immediately.",
            "sounding_board": "A trusted reviewer",
        }

    def tearDown(self):
        self.service.stop()
        if os.path.exists(self.path):
            os.unlink(self.path)

    def predictions(self):
        return [
            item for item in self.store.list_predictions(self.resident["id"])
            if item["basis"].get("source") == SOURCE
        ]

    def observe(self, prediction, matches):
        session = self.store.start_session(
            prediction["experience"]["id"], self.resident["id"]
        )
        target = prediction["target_option"]
        alternative = next(
            option for option in prediction["experience"]["config"]["options"]
            if option != target
        )
        rounds = prediction["experience"]["config"]["rounds"]
        for index in range(rounds):
            option = target if index < matches else alternative
            self.store.add_event(
                session["id"], index, "choice", {"option": option}, None
            )
        return self.store.complete_session(session["id"])

    def test_outcomes_drive_next_practice_without_self_observation(self):
        state = self.service.save_profile(self.resident["id"], self.profile)
        first = state["current_prediction"]
        self.assertIsNotNone(first)
        self.assertEqual(first["basis"]["layer"], 2)
        self.assertEqual(first["basis"]["dose"], 2)
        self.assertIsNone(first["outcome"])
        self.assertIn("profile-current_pattern", first["basis"]["evidence_source_ids"])
        self.assertIn("profile-risk_signal", first["basis"]["evidence_source_ids"])
        self.assertTrue(first["basis"]["evidence_verified"])
        self.assertEqual(first["basis"]["mylife_vault"]["commit"], "39dad64cc42695a3de75ec93253527cd4cb0f2d1")
        self.assertGreater(first["basis"]["mylife_vault"]["section_bytes"], 0)

        prediction_count = len(self.predictions())
        waiting = self.service.run_cycle(self.resident["id"], "manual-review")
        self.assertEqual(waiting["current_prediction"]["id"], first["id"])
        self.assertEqual(len(self.predictions()), prediction_count)
        self.assertEqual(waiting["cycles"][0]["status"], "waiting_for_observation")

        self.assertEqual(self.observe(first, 3)["status"], "supported")
        advanced = self.service.review_outcome(self.resident["id"])
        second = advanced["current_prediction"]
        self.assertNotEqual(second["id"], first["id"])
        self.assertEqual(
            (second["basis"]["layer"], second["basis"]["dose"]),
            (first["basis"]["layer"], first["basis"]["dose"]),
        )
        self.assertEqual(second["target_option"], first["target_option"])
        self.assertIn("no developmental advancement", advanced["cycles"][0]["decision"]["reason"])
        self.assertIn("one three-response session", second["basis"]["scope"])
        self.assertIsNone(second["outcome"])
        self.assertEqual(len(self.predictions()), prediction_count + 1)

        unchanged = self.service.run_cycle(self.resident["id"], "manual-review")
        self.assertEqual(unchanged["current_prediction"]["id"], second["id"])
        self.assertEqual(len(self.predictions()), prediction_count + 1)

        self.assertEqual(self.observe(second, 0)["status"], "contradicted")
        reduced = self.service.review_outcome(self.resident["id"])
        third = reduced["current_prediction"]
        self.assertNotEqual(third["id"], second["id"])
        self.assertEqual(
            (third["basis"]["layer"], third["basis"]["dose"]),
            (second["basis"]["layer"], second["basis"]["dose"]),
        )
        self.assertNotEqual(third["target_option"], second["target_option"])
        self.assertIn(third["target_option"], third["experience"]["config"]["options"])
        self.assertIsNone(third["outcome"])
        self.assertEqual(len(self.predictions()), prediction_count + 2)
        self.assertIn("next expectation is revised", reduced["cycles"][0]["decision"]["reason"])
        self.assertIn("not reduced", reduced["cycles"][0]["decision"]["reason"])

        original_hash = first["immutable_hash"]
        stored_first = next(item for item in self.predictions() if item["id"] == first["id"])
        self.assertEqual(stored_first["immutable_hash"], original_hash)
        self.assertEqual(stored_first["outcome"]["status"], "supported")

        self.profile["enabled"] = False
        disabled = self.service.save_profile(self.resident["id"], self.profile)
        self.assertFalse(disabled["profile"]["enabled"])
        count = len(self.predictions())
        self.assertIsNone(self.service.review_outcome(self.resident["id"]))
        self.assertEqual(len(self.predictions()), count)

    def test_inconclusive_repeats_layer_and_dose(self):
        state = self.service.save_profile(self.resident["id"], self.profile)
        first = state["current_prediction"]
        rounds = first["experience"]["config"]["rounds"]
        session = self.store.start_session(first["experience"]["id"], self.resident["id"])
        self.store.add_event(
            session["id"], 0, "choice", {"option": first["target_option"]}, None
        )
        self.assertEqual(self.store.complete_session(session["id"])["status"], "inconclusive")
        repeated = self.service.review_outcome(self.resident["id"])["current_prediction"]
        self.assertEqual(
            (repeated["basis"]["layer"], repeated["basis"]["dose"]),
            (first["basis"]["layer"], first["basis"]["dose"]),
        )
        self.assertEqual(repeated["experience"]["config"]["rounds"], rounds)
        self.assertIsNone(repeated["outcome"])


if __name__ == "__main__":
    unittest.main()
