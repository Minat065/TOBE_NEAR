"""Integrator Agent implementation."""

from google.adk.agents import LlmAgent

from ..prompts.integrator import INTEGRATOR_PROMPT


def create_integrator() -> LlmAgent:
    """Integratorエージェントを作成する.

    Returns:
        Integrator agent instance
    """
    return LlmAgent(
        name="Integrator",
        model="gemini-2.5-flash",
        description="3チームの最終案から統合されたTo-Be設計を作成する",
        instruction=INTEGRATOR_PROMPT,
        output_key="final_design",
    )
