"""Design Teams (A, B, C) implementation."""

from google.adk.agents import LlmAgent, ParallelAgent

from ..prompts.team_a import TEAM_A_PROMPT
from ..prompts.team_b import TEAM_B_PROMPT
from ..prompts.team_c import TEAM_C_PROMPT


def create_team_a(iteration: int = 0) -> LlmAgent:
    """Team A (完全自動化志向) を作成する.

    Args:
        iteration: 現在のイテレーション番号

    Returns:
        Team A agent instance
    """
    return LlmAgent(
        name="TeamA_FullAutomation",
        model="gemini-2.5-flash",
        description="完全自動化志向のTo-Be設計を行う",
        instruction=TEAM_A_PROMPT,
        output_key="draft_a",
    )


def create_team_b(iteration: int = 0) -> LlmAgent:
    """Team B (Human-in-the-Loop志向) を作成する.

    Args:
        iteration: 現在のイテレーション番号

    Returns:
        Team B agent instance
    """
    return LlmAgent(
        name="TeamB_HumanInLoop",
        model="gemini-2.5-flash",
        description="Human-in-the-Loop志向のTo-Be設計を行う",
        instruction=TEAM_B_PROMPT,
        output_key="draft_b",
    )


def create_team_c(iteration: int = 0) -> LlmAgent:
    """Team C (段階的導入志向) を作成する.

    Args:
        iteration: 現在のイテレーション番号

    Returns:
        Team C agent instance
    """
    return LlmAgent(
        name="TeamC_Gradual",
        model="gemini-2.5-flash",
        description="段階的導入志向のTo-Be設計を行う",
        instruction=TEAM_C_PROMPT,
        output_key="draft_c",
    )


def create_design_teams(iteration: int = 0) -> ParallelAgent:
    """3つの設計チームを並列実行するエージェントを作成する.

    Args:
        iteration: 現在のイテレーション番号

    Returns:
        ParallelAgent containing TeamA, TeamB, TeamC
    """
    return ParallelAgent(
        name="DesignTeams",
        sub_agents=[
            create_team_a(iteration),
            create_team_b(iteration),
            create_team_c(iteration),
        ],
    )
