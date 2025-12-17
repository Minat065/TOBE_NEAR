"""Refinement Loop implementation using LoopAgent."""

from google.adk.agents import LoopAgent, SequentialAgent, ParallelAgent

from .evaluator import create_evaluator
from .design_teams import create_team_a, create_team_b, create_team_c


def create_refinement_loop(max_iterations: int = 3) -> LoopAgent:
    """Refinementループを作成する.

    評価→フィードバック→再設計のサイクルを繰り返す。

    Args:
        max_iterations: 最大イテレーション回数

    Returns:
        LoopAgent instance
    """
    # 1. Evaluator: 3チームの設計案を評価
    evaluator = create_evaluator()

    # 2. Parallel Refinement: フィードバックを受けて3チームが再設計
    # Note: イテレーション番号はstateから取得する想定
    parallel_refinement = ParallelAgent(
        name="ParallelRefinement",
        sub_agents=[
            create_team_a(),
            create_team_b(),
            create_team_c(),
        ],
    )

    # 3. Sequential: Evaluator → Refinement
    refinement_cycle = SequentialAgent(
        name="RefinementCycle",
        sub_agents=[evaluator, parallel_refinement],
    )

    # 4. Loop: Refinement Cycleを繰り返す
    return LoopAgent(
        name="RefinementLoop",
        sub_agents=[refinement_cycle],
        max_iterations=max_iterations,
    )
