"""Evaluator Agent implementation."""

from google.adk.agents import LlmAgent

from ..prompts.evaluator import EVALUATOR_PROMPT


def create_evaluator() -> LlmAgent:
    """Evaluatorエージェントを作成する.

    Returns:
        Evaluator agent instance
    """
    return LlmAgent(
        name="Evaluator",
        model="gemini-2.5-flash",
        description="3チームの設計案を評価し、改善フィードバックを提供する",
        instruction=EVALUATOR_PROMPT,
        output_key="evaluation",
    )
