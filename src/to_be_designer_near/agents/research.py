"""Research Agent implementation."""

from google.adk.agents import LlmAgent
from google.adk.tools import google_search

from ..prompts.research import RESEARCH_PROMPT


def create_research_agent() -> LlmAgent:
    """ResearchAgentを作成する.

    Returns:
        ResearchAgent instance
    """
    return LlmAgent(
        name="ResearchAgent",
        model="gemini-2.5-flash",
        description="対象業務の業界標準とAI活用事例を調査する",
        instruction=RESEARCH_PROMPT,
        tools=[google_search],
        output_key="research_findings",
    )
