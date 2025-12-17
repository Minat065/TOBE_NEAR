"""Input data schemas."""

from pydantic import BaseModel, Field


class TargetProcess(BaseModel):
    """対象業務プロセスの情報."""

    name: str = Field(..., description="業務プロセス名")
    description: str = Field(default="", description="業務プロセスの概要説明")


class SystemInput(BaseModel):
    """システム全体への入力."""

    target_process: TargetProcess = Field(..., description="対象業務プロセス")
    kdv2035_context: str = Field(..., description="KDV2035の内容")
