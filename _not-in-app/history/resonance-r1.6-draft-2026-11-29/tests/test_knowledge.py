import os
import tempfile
import unittest

from automind.resonance.chart import calculate_chart
from automind.resonance.cultivation import CultivationService
from automind.resonance.store import Store


class KnowledgeIntegrationTests(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(prefix="knowledge-test-", suffix=".db")
        os.close(handle)
        os.unlink(self.path)
        self.store = Store(self.path)
        chart = calculate_chart("1990-01-01", "12:00", "New York, US")
        self.resident = self.store.create_resident("Knowledge QA", "1990-01-01", "12:00", "New York, US", chart)
        self.second = self.store.create_resident("Second Resident", "1990-01-01", "12:00", "New York, US", chart)

    def tearDown(self):
        if os.path.exists(self.path):
            os.unlink(self.path)

    def test_daily_checkin_upsert_and_cultivation_evidence(self):
        value = {
            "log_date": "2026-11-30", "resonance_score": 2, "mood_score": 3,
            "note": "I protected one focus block and felt steady.",
            "selected_tags": ["clarity", "growth", "clarity"],
        }
        first = self.store.save_daily_log(self.resident["id"], value)
        self.assertEqual(first["selected_tags"], ["clarity", "growth"])
        value["resonance_score"] = 4
        updated = self.store.save_daily_log(self.resident["id"], value)
        self.assertEqual(updated["id"], first["id"])
        self.assertEqual(updated["created_at"], first["created_at"])
        self.assertEqual(updated["resonance_score"], 4)
        self.assertEqual(len(self.store.list_daily_logs(self.resident["id"])), 1)

        service = CultivationService(self.store)
        state = service.save_profile(self.resident["id"], {
            "enabled": True, "initial_layer": 3, "north_star": "",
            "quarter_goal": "", "current_pattern": value["note"],
            "risk_signal": "", "sounding_board": "",
        })
        evidence_ids = state["current_prediction"]["basis"]["evidence_source_ids"]
        self.assertIn(f"daily-log-{first['id']}", evidence_ids)
        self.assertIsNone(state["current_prediction"]["outcome"])

    def test_real_local_pods_members_and_messages_without_demo_data(self):
        self.assertEqual(self.store.list_pods(), [])
        pod = self.store.create_pod(self.resident["id"], {
            "name": "Verified Builders", "description": "Share observed practice results.",
            "resonance_theme": "Evidence and collaboration", "guidance": "Report only what happened.",
        })
        self.assertEqual(pod["member_count"], 1)
        self.assertEqual(pod["message_count"], 0)
        self.assertEqual(pod["members"][0]["name"], "Knowledge QA")
        self.assertEqual(self.store.join_pod(pod["id"], self.resident["id"])["member_count"], 1)

        with self.assertRaises(PermissionError):
            self.store.create_pod_message(pod["id"], self.second["id"], "Not a member")
        joined = self.store.join_pod(pod["id"], self.second["id"])
        self.assertEqual(joined["member_count"], 2)
        message = self.store.create_pod_message(pod["id"], self.second["id"], "A real stored message")
        self.assertEqual(message["resident_name"], "Second Resident")
        messages = self.store.list_pod_messages(pod["id"])
        self.assertEqual(len(messages), 1)
        self.assertEqual(messages[0]["message"], "A real stored message")
        self.assertEqual(self.store.list_pods()[0]["message_count"], 1)


if __name__ == "__main__":
    unittest.main()
