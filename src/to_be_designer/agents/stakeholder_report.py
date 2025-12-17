"""ステークホルダーレポート生成エージェント."""

from google.adk.agents import LlmAgent
from ..prompts.stakeholder_report import STAKEHOLDER_REPORT_PROMPT


def create_stakeholder_report_agent() -> LlmAgent:
    """
    ステークホルダー向けレポート生成エージェントを作成する.

    このエージェントは最終設計と評価結果を元に、
    経営層や事業部門向けの読みやすいビジネス文書を生成する。

    Returns:
        LlmAgent: ステークホルダーレポート生成エージェント
    """
    return LlmAgent(
        name="StakeholderReportAgent",
        model="gemini-2.5-flash",
        description="技術的な設計内容を経営層・事業部門向けのビジネス文書に変換する",
        instruction=STAKEHOLDER_REPORT_PROMPT,
        output_key="stakeholder_report",
    )
