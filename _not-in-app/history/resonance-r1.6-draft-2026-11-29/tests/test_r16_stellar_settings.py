import hashlib
import os
from pathlib import Path
import tempfile
import unittest

from automind.resonance.chart import calculate_chart
from automind.resonance.stellar_lab import StellarLabService
from automind.resonance.store import Store


class R16StellarSettingsTests(unittest.TestCase):
    def setUp(self):
        handle, self.path = tempfile.mkstemp(prefix="r16-settings-", suffix=".db")
        os.close(handle); os.unlink(self.path)
        self.store = Store(self.path)
        chart = calculate_chart("1990-01-01", "12:00", "New York, US")
        self.resident = self.store.create_resident("Settings QA", "1990-01-01", "12:00", "New York, US", chart)

    def tearDown(self):
        if os.path.exists(self.path): os.unlink(self.path)

    def test_extension_and_switchable_timed_assessment(self):
        self.assertFalse(self.store.settings(self.resident["id"])["assessment_enabled"])
        self.assertEqual(self.store.list_extensions(self.resident["id"])[0]["id"], "stellar-lab")
        extension = self.store.create_extension(self.resident["id"], {
            "name": "Focus game", "kind": "game", "description": "A real linked game",
            "launch_url": "https://example.com/focus", "assessment_prompt": "What happened in today's session?",
        })
        with self.assertRaises(ValueError):
            self.store.create_extension(self.resident["id"], {"name": "Unsafe", "kind": "app", "launch_url": "javascript:alert(1)"})
        saved = self.store.save_settings(self.resident["id"], {
            "assessment_enabled": True, "assessment_time": "09:30", "assessment_app_id": extension["id"],
        })
        self.assertTrue(saved["assessment_enabled"])
        self.assertFalse(self.store.due_assessment(self.resident["id"], "2026-11-30", "09:29")["due"])
        due = self.store.due_assessment(self.resident["id"], "2026-11-30", "09:30")
        self.assertTrue(due["due"]); self.assertEqual(due["prompt"], "What happened in today's session?")
        self.store.record_assessment(self.resident["id"], extension["id"], "2026-11-30", "Completed five rounds and recorded friction.")
        self.assertFalse(self.store.due_assessment(self.resident["id"], "2026-11-30", "09:31")["due"])
        self.store.set_extension_enabled(self.resident["id"], extension["id"], False)
        self.assertFalse(self.store.due_assessment(self.resident["id"], "2026-12-01", "09:31")["due"])
        self.store.save_settings(self.resident["id"], {"assessment_enabled": False, "assessment_time": "18:00", "assessment_app_id": "stellar-lab"})
        self.assertFalse(self.store.due_assessment(self.resident["id"], "2026-12-02", "23:59")["due"])

    def test_native_stellar_registry_and_evidence_pipeline(self):
        with tempfile.TemporaryDirectory(prefix="r16-stellar-") as runtime:
            os.environ["RESONANCE_STELLAR_ROOT"] = runtime
            service = StellarLabService()
            original_db = Path(service.storage.__file__).resolve().parents[1] / "data" / "stellar" / "stellar_lab.db"
            before = hashlib.sha256(original_db.read_bytes()).hexdigest() if original_db.exists() else None
            experiment = service.create_experiment({"title": "Coordinate observation QA", "question": "Can an observation remain distinct?", "hypothesis": "The record preserves provenance."})
            observation = service.add_observation(experiment["id"], "A synthetic verification observation was stored.", "resident:qa")
            finding = service.add_finding({"title": "Storage verification", "summary": "The native finding function stored this synthetic QA record.", "evidence_state": "Observed", "experiment_id": experiment["id"]})
            status = service.status()
            self.assertEqual(observation["experiment_id"], experiment["id"])
            self.assertEqual(finding["evidence_state"], "Observed")
            self.assertEqual(len(status["systems"]), 7)
            self.assertEqual(status["evidence_states"], ["Predicted", "Observed", "Replicated", "Generalized", "Established"])
            if before is not None:
                self.assertEqual(hashlib.sha256(original_db.read_bytes()).hexdigest(), before)
            self.assertEqual(Path(service.storage.DB_PATH), Path(runtime) / "stellar_lab.db")


if __name__ == "__main__": unittest.main()
