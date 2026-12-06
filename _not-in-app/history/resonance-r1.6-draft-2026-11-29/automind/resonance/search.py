"""AutoMind tree-search bridge for generated Resonance experiences.

Drafting, improvement, debugging, retrieval policy, coder selection, and execution
remain inherited from the original AutoMind Agent. Only result validation changes
from an MLE submission to a Resonance experience artifact.
"""
from __future__ import annotations

import json
from functools import partial
from pathlib import Path

from ..agent import Agent
from .. import coder as coder_module
from .. import improver as improver_module
from .. import planner as planner_module
from ..trajectory import Trajectory
from .model_gateway import query
from ..utils.config import _load_cfg, load_task_desc, prep_agent_workspace, prep_cfg, save_run
from ..utils.metric import MetricValue, WorstMetricValue


class ExperienceAgent(Agent):
    def _verify(self, node, exec_result=None):
        if exec_result is not None:
            node.absorb_exec_result(exec_result)
        from .evaluation import evaluate_experience_file
        artifact = self.cfg.workspace_dir / "submission" / "experience.json"
        evaluation = evaluate_experience_file(artifact)
        node.evaluation = evaluation
        if evaluation["valid"]:
            node.is_buggy = False
            node.metric = MetricValue(evaluation["quality"], maximize=True)
            node.analysis = json.dumps(evaluation, ensure_ascii=False)
        else:
            node.is_buggy = True
            node.metric = WorstMetricValue()
            node.analysis = json.dumps(evaluation, ensure_ascii=False)
        return node


class ResonanceSearch:
    """Run the original adaptive search with a Resonance-specific validator."""

    def __init__(self, idea: str, resident: dict, root: str | Path, model: str):
        root = Path(root).resolve()
        data_dir = root / "input"
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "resident.json").write_text(json.dumps(resident, ensure_ascii=False))
        cfg = _load_cfg(use_cli_args=False)
        cfg.data_dir = str(data_dir)
        cfg.log_dir = str(root / "logs")
        cfg.workspace_dir = str(root / "workspaces")
        cfg.preprocess_data = False
        cfg.copy_data = True
        cfg.exp_name = "resonance-search"
        cfg.goal = (
            "Create ./submission/experience.json for a playable prediction-first social experiment. "
            "The JSON must contain prediction.statement, prediction.target_option, and experience.config "
            "with rounds, instructions, exactly two options, and concrete prompts. Use the supplied resident.json "
            "as hypothesis-generating input. Use all thirteen canonical address fields and the supplied MyLife assistance brief where relevant. "
            f"Preserve and develop this unfinished idea: {idea}"
        )
        cfg.eval = ("Evaluate structural validity, real executability, neutrality, thirteen-field traceability, "
                    "resident relevance and functional usefulness independently. Schema validity alone never scores 1.0.")
        cfg.agent.planner.model = model
        cfg.agent.coder.model = model
        cfg.agent.improver.model = model
        cfg.agent.coder.strategy = "mixture"
        cfg.agent.retriever.strategy = "none"
        cfg.agent.analyzer.strategy = "none"
        cfg.agent.k_fold_validation = 1
        cfg.agent.search.num_drafts = 2
        cfg.agent.search.trick_prob = 0.0
        cfg.agent.search.hpo_prob = 0.0
        cfg.agent.search.max_hpo_prob = 0.0
        self.cfg = prep_cfg(cfg)
        prep_agent_workspace(self.cfg)
        # Preserve AutoMind's original classes and algorithms; replace only their
        # module-level model query with the local-first provider for this run.
        local_query = partial(query, task="coder")
        coder_module.query = local_query
        planner_module.query = local_query
        improver_module.query = local_query
        self.trajectory = Trajectory()
        self.agent = ExperienceAgent(load_task_desc(self.cfg), self.cfg, self.trajectory)

    def run(self, steps: int = 3) -> dict:
        for _ in range(steps):
            self.agent.step()
            save_run(self.cfg, self.trajectory)
        self.agent.interpreter.cleanup_session()
        best = self.trajectory.get_best_node()
        return {"steps": self.agent.current_step, "best_node": best.id if best else None,
                "valid_solutions": len(self.trajectory.good_nodes), "nodes": len(self.trajectory)}
