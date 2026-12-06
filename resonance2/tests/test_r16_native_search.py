import copy
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from automind.agent import Action
from automind.resonance import api as api_module
from automind.resonance.chart import ADDRESS_FIELDS, calculate_chart
from automind.resonance.search import ResonanceSearch
from automind.resonance.store import Store
from automind.trajectory import Node, Trajectory


class NativeAdaptiveSearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chart = calculate_chart("1990-01-01", "12:00", "New York, US")

    def resident(self, resident_id="native-search-test"):
        return {
            "id": resident_id,
            "name": "Native Search QA",
            "chart": self.chart,
            "mylife_assistance": {
                "plan": {
                    "quarter_intention": "Develop a useful, independently observed experiment",
                    "next_accomplishment": "Record one complete attempt",
                }
            },
        }

    def test_connected_trajectory_deepcopy_retains_identity_and_evaluation(self):
        parent = Node(plan="draft", code="print('draft')", applied_tricks=[], applying_trick_idx=-1)
        child = Node(
            plan="improve", code="print('improve')", parent=parent,
            improve_parent=parent, applied_tricks=[], applying_trick_idx=-1,
        )
        child.evaluation = {"valid": True, "quality": 0.75}
        trajectory = Trajectory([parent, child])
        cloned = copy.deepcopy(trajectory)
        self.assertEqual([node.id for node in cloned.nodes], [parent.id, child.id])
        self.assertEqual(cloned.nodes[1].parent.id, parent.id)
        self.assertIn(cloned.nodes[1], cloned.nodes[0].children)
        self.assertEqual(cloned.nodes[1].evaluation["quality"], 0.75)

    def test_native_search_executes_retrieval_analysis_and_every_branch(self):
        with tempfile.TemporaryDirectory(prefix="r16-native-branches-") as root:
            search = ResonanceSearch(
                "Explore model validation, feature engineering, and data analysis",
                self.resident(), root,
            )
            self.assertEqual(search.cfg.agent.retriever.strategy, "papers + tricks")
            self.assertEqual(search.cfg.agent.analyzer.strategy, "preview")
            self.assertGreater(search.cfg.agent.search.trick_prob, 0)
            self.assertGreater(search.cfg.agent.search.hpo_prob, 0)
            self.assertGreater(search.cfg.agent.search.max_hpo_prob, 0)

            def cover_branches():
                count = len(search.trajectory.nodes)
                if count < 2:
                    return None, Action.DRAFT
                best = search.trajectory.get_best_node()
                if count == 2:
                    return best, Action.HPO
                if count == 3:
                    return best, Action.IMPROVE
                return best, Action.DEBUG

            search.agent.search_policy = cover_branches
            with patch("automind.resonance.search.random.random", return_value=0.0):
                result = search.run(5)

            self.assertEqual(result["mode"], "native")
            self.assertEqual(result["steps"], 5)
            self.assertEqual(result["nodes"], 5)
            self.assertEqual(result["actions"], ["draft", "draft", "hpo", "improve", "debug"])
            self.assertGreater(result["retrieval"]["papers"], 0)
            self.assertGreater(result["retrieval"]["techniques"], 0)
            self.assertTrue(result["retrieval"]["data_analysis_completed"])
            self.assertGreater(result["valid_solutions"], 0)
            self.assertTrue(result["best_evaluation"]["valid"])
            self.assertIsNotNone(result["best_node"])
            self.assertIsNotNone(result["artifact"])

            plans = [json.loads(node.plan) for node in search.trajectory.nodes]
            self.assertEqual(plans[0]["design"]["experience"]["config"]["rounds"], 3)
            self.assertEqual(plans[1]["design"]["experience"]["config"]["rounds"], 5)
            self.assertEqual(plans[2]["design"]["prediction"]["basis"]["search_action"], "hpo")
            self.assertEqual(plans[3]["design"]["prediction"]["basis"]["search_action"], "trick")
            self.assertIn(
                "applied_technique",
                plans[3]["design"]["prediction"]["basis"]["research_references"],
            )
            self.assertEqual(plans[4]["design"]["prediction"]["basis"]["search_action"], "debug")

            artifact = result["artifact"]
            address = artifact["prediction"]["basis"]["stellar_address"]
            self.assertTrue(all(field in address for field in ADDRESS_FIELDS))
            self.assertTrue((Path(root) / "logs" / "resonance-search" / "traj.json").is_file())
            self.assertTrue((Path(root) / "logs" / "resonance-search" / "filtered_traj.json").is_file())
            self.assertTrue((Path(root) / "workspaces" / "resonance-search" / "best_solution" / "solution.py").is_file())

    def test_api_stays_native_even_if_local_qwen_is_ready_and_seals_saved_prediction(self):
        handle, db_path = tempfile.mkstemp(prefix="r16-native-api-", suffix=".db")
        os.close(handle)
        os.unlink(db_path)
        try:
            store = Store(db_path)
            resident = store.create_resident(
                "Native Search QA", "1990-01-01", "12:00", "New York, US", self.chart,
            )
            with tempfile.TemporaryDirectory(prefix="r16-native-api-runs-") as root, \
                 patch.object(api_module, "store", store), \
                 patch.object(api_module, "live_model_configured", return_value=True), \
                 patch.object(api_module.models, "active_model") as active_model, \
                 patch.object(api_module.models, "ensure") as ensure, \
                 patch.dict(os.environ, {"RESONANCE_SEARCH_ROOT": root}):
                result = api_module.automind_search(api_module.SearchInput(
                    resident_id=resident["id"],
                    idea="Explore model validation and data analysis",
                    steps=1,
                ))
            self.assertEqual(result["mode"], "native")
            self.assertEqual(result["provider"], "AutoMind native deterministic computation")
            self.assertEqual(result["remote_inference"], "none")
            self.assertIn("without model weights", result["qwen_contribution"])
            self.assertGreater(result["retrieval"]["papers"], 0)
            self.assertTrue(result["retrieval"]["data_analysis_completed"])
            self.assertIsNotNone(result["experience"])
            self.assertEqual(result["prediction"]["prediction_disclosure"], "sealed")
            self.assertIsNone(result["prediction"]["target_option"])
            saved = store.list_predictions(resident["id"])
            self.assertEqual(len(saved), 1)
            self.assertIsNotNone(saved[0]["target_option"])
            self.assertEqual(saved[0]["basis"]["source"], "automind-native-adaptive-search")
            self.assertEqual(store.list_ideas(resident["id"])[0]["engine"], "automind-native-adaptive-search")
            active_model.assert_not_called()
            ensure.assert_not_called()
        finally:
            if os.path.exists(db_path):
                os.unlink(db_path)


if __name__ == "__main__":
    unittest.main()
