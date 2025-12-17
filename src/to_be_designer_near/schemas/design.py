"""To-Be design document schemas."""

from typing import List, Optional
from pydantic import BaseModel, Field


class AgentRole(BaseModel):
    """エージェントの役割定義."""

    name: str = Field(..., description="エージェント名")
    role: str = Field(..., description="役割説明")
    capabilities: List[str] = Field(default_factory=list, description="能力一覧")
    automation_level: str = Field(..., description="自動化レベル: full|partial")


class HumanTouchpoint(BaseModel):
    """人間の関与ポイント."""

    point: str = Field(..., description="関与ポイントの説明")
    reason: str = Field(..., description="人間が必要な理由")
    frequency: str = Field(..., description="頻度: 常時|例外時のみ|定期レビュー")


class ImplementationPhase(BaseModel):
    """実装フェーズ."""

    phase: str = Field(..., description="フェーズ名")
    scope: str = Field(..., description="自動化範囲")
    duration: str = Field(..., description="期間")
    success_criteria: Optional[str] = Field(None, description="成功基準")


class Risk(BaseModel):
    """リスクと対策."""

    risk: str = Field(..., description="リスク内容")
    mitigation: str = Field(..., description="対策")


class ToBeDesign(BaseModel):
    """To-Be設計ドキュメント."""

    # Metadata
    team_id: str = Field(..., description="チームID: A|B|C")
    approach: str = Field(..., description="アプローチ名")
    iteration: int = Field(..., description="イテレーション番号")

    # Context
    industry_practices: str = Field(..., description="業界標準の要約")
    ai_opportunities: str = Field(..., description="AI活用の機会")
    references: List[str] = Field(default_factory=list, description="参考URL")

    # Design
    vision: str = Field(..., description="ビジョン")
    agent_roles: List[AgentRole] = Field(default_factory=list, description="エージェント役割")
    process_flow: str = Field(..., description="プロセスフロー図 (Mermaid)")
    human_touchpoints: List[HumanTouchpoint] = Field(
        default_factory=list, description="人間関与ポイント"
    )

    # Implementation
    phases: List[ImplementationPhase] = Field(default_factory=list, description="実装フェーズ")
    quick_wins: List[str] = Field(default_factory=list, description="Quick Wins")

    # Risks
    top_3_risks: List[Risk] = Field(default_factory=list, description="Top 3リスク")

    # Expected Impact
    automation_rate: str = Field(..., description="自動化率")
    time_reduction: str = Field(..., description="時間削減見込み")
    key_benefits: List[str] = Field(default_factory=list, description="主要なメリット")
