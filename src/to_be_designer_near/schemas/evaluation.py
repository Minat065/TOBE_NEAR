"""Evaluation schemas."""

from typing import List
from pydantic import BaseModel, Field


class TeamScores(BaseModel):
    """チームの評価スコア."""

    feasibility: int = Field(..., ge=1, le=5, description="実現可能性 (1-5)")
    innovation: int = Field(..., ge=1, le=5, description="革新性 (1-5)")
    alignment: int = Field(..., ge=1, le=5, description="整合性 (1-5)")
    completeness: int = Field(..., ge=1, le=5, description="完成度 (1-5)")


class TeamEvaluation(BaseModel):
    """チーム評価."""

    scores: TeamScores = Field(..., description="評価スコア")
    total: int = Field(..., description="合計スコア")
    strengths: List[str] = Field(default_factory=list, description="強み")
    weaknesses: List[str] = Field(default_factory=list, description="弱み")
    feedback: str = Field(..., description="改善フィードバック")
    learn_from_others: str = Field(..., description="他チームから学ぶべき点")


class Comparison(BaseModel):
    """3チームの比較."""

    current_best: str = Field(..., description="現時点での最良案: A|B|C")
    reason: str = Field(..., description="理由")
    convergence_notes: str = Field(..., description="収束している方向性")
    divergence_value: str = Field(..., description="発散している価値")


class Evaluation(BaseModel):
    """評価結果."""

    iteration: int = Field(..., description="イテレーション番号")
    team_a: TeamEvaluation = Field(..., description="Team A評価")
    team_b: TeamEvaluation = Field(..., description="Team B評価")
    team_c: TeamEvaluation = Field(..., description="Team C評価")
    comparison: Comparison = Field(..., description="比較結果")
