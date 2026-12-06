from dataclasses import dataclass

# Preserve the original top-level exports without loading the ML stack at idle.
def __getattr__(name):
    from importlib import import_module
    owners = {
        "compile_prompt_to_md": ".backend", "Agent": ".agent",
        "Interpreter": ".interpreter", "Trajectory": ".trajectory", "Node": ".trajectory",
    }
    if name in owners:
        return getattr(import_module(owners[name], __name__), name)
    raise AttributeError(name)


@dataclass
class Solution:
    code: str
    valid_metric: float


class Experiment:
    def __init__(self, data_dir: str, goal: str, eval: str | None = None):
        """Initialize a new experiment run.

        Args:
            data_dir (str): Path to the directory containing the data files.
            goal (str): Description of the goal of the task.
            eval (str | None, optional): Optional description of the preferred way for the agent to evaluate its solutions.
        """

        from .agent import Agent
        from .interpreter import Interpreter
        from .trajectory import Trajectory
        from omegaconf import OmegaConf
        from rich.status import Status
        from .utils.config import load_task_desc, prep_agent_workspace, _load_cfg, prep_cfg

        _cfg = _load_cfg(use_cli_args=False)
        _cfg.data_dir = data_dir
        _cfg.goal = goal
        _cfg.eval = eval
        self.cfg = prep_cfg(_cfg)

        self.task_desc = load_task_desc(self.cfg)

        with Status("Preparing agent workspace (copying and extracting files) ..."):
            prep_agent_workspace(self.cfg)

        self.traj = Trajectory()
        self.agent = Agent(
            task_desc=self.task_desc,
            cfg=self.cfg,
            traj=self.traj,
        )
        self.interpreter = Interpreter(
            self.cfg.workspace_dir, **OmegaConf.to_container(self.cfg.exec)  # type: ignore
        )

    def run(self, steps: int) -> Solution:
        from .utils.config import save_run

        for _i in range(steps):
            self.agent.step(exec_callback=self.interpreter.run)
            save_run(self.cfg, self.traj)
        self.interpreter.cleanup_session()

        best_node = self.traj.get_best_node()
        return Solution(code=best_node.code, valid_metric=best_node.metric.value)
