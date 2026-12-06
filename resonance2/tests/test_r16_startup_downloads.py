import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from automind.resonance.local_models import CATALOG, LocalQwenModels


class StartupDownloadTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="resonance-startup-models-")
        self.models = LocalQwenModels(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_enabled_incomplete_models_start_on_startup(self):
        with patch.dict(os.environ, {"RESONANCE_MODEL_AUTO_DOWNLOAD": "1"}), \
             patch.object(self.models, "wanted", return_value=True), \
             patch.object(self.models, "ready", return_value=False), \
             patch.object(self.models, "ensure") as ensure:
            started = self.models.download_active_on_startup()
        self.assertEqual(started, ["ideas-qwen-0.5b", "coder-qwen-0.5b"])
        self.assertEqual(ensure.call_count, 2)

    def test_installed_models_are_not_downloaded_again(self):
        with patch.dict(os.environ, {"RESONANCE_MODEL_AUTO_DOWNLOAD": "1"}), \
             patch.object(self.models, "wanted", return_value=True), \
             patch.object(self.models, "ready", return_value=True), \
             patch.object(self.models, "ensure") as ensure:
            self.assertEqual(self.models.download_active_on_startup(), [])
        ensure.assert_not_called()

    def test_isolated_startup_opt_out(self):
        with patch.dict(os.environ, {"RESONANCE_MODEL_AUTO_DOWNLOAD": "0"}), \
             patch.object(self.models, "ensure") as ensure:
            self.assertEqual(self.models.download_active_on_startup(), [])
        ensure.assert_not_called()

    def test_saved_empty_active_mapping_keeps_every_model_off(self):
        (Path(self.temp.name) / "models_settings.json").write_text('{"active": {}}', encoding="utf-8")
        restored = LocalQwenModels(self.temp.name)
        self.assertEqual(restored.active, {})
        self.assertFalse(restored.wanted("ideas"))
        self.assertFalse(restored.wanted("coder"))
        self.assertFalse(any(item["on"] for item in restored.status().values()))

    def test_official_links_and_real_download_errors_remain_visible(self):
        status = self.models.status()
        for item in CATALOG:
            self.assertEqual(status[item["id"]]["weights_url"], f"https://huggingface.co/{item['repo']}")
        with patch.object(self.models, "_download", side_effect=RuntimeError("controlled connection failure")):
            with self.assertRaisesRegex(RuntimeError, "controlled connection failure"):
                self.models.ensure("ideas-qwen-0.5b", wait=True)
        # A real _download failure is captured rather than replaced with a success state.
        with patch("huggingface_hub.snapshot_download", side_effect=OSError("controlled network error")):
            self.models._download("ideas-qwen-0.5b")
        job = self.models.status()["ideas-qwen-0.5b"]["download"]
        self.assertEqual(job["state"], "error")
        self.assertIn("controlled network error", job["error"])


if __name__ == "__main__":
    unittest.main()
