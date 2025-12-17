"""ステークホルダーレポート生成の単体テスト."""

import asyncio
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from src.to_be_designer.agents.stakeholder_report import (
    create_stakeholder_report_agent,
)

# 環境変数読み込み
load_dotenv()


async def test_stakeholder_report():
    """既存のfinal_state.jsonからステークホルダーレポートを生成する."""
    # 既存のStateを読み込み
    state_file = Path("outputs/final_state.json")
    if not state_file.exists():
        print(f"Error: {state_file} not found")
        print("Please run the main pipeline first to generate final_state.json")
        return

    with open(state_file, "r", encoding="utf-8") as f:
        state = json.load(f)

    print("Loaded state from:", state_file)
    print(f"State keys: {list(state.keys())}")

    # エージェント作成
    agent = create_stakeholder_report_agent()

    # セッションサービス
    session_service = InMemorySessionService()

    # 定数
    APP_NAME = "stakeholder_report_test"
    USER_ID = "test_user"
    SESSION_ID = "test_session"

    # セッション作成（既存のstateを使用）
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
        state=state,
    )

    # Runner作成
    runner = Runner(
        agent=agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    # 実行
    print("\nGenerating stakeholder report...")
    user_message = types.Content(
        role="user",
        parts=[
            types.Part(
                text=f"対象業務「{state.get('target_process', '経費精算業務')}」のステークホルダー向けレポートを作成してください。"
            )
        ],
    )

    async for event in runner.run_async(
        user_id=USER_ID, session_id=SESSION_ID, new_message=user_message
    ):
        print(".", end="", flush=True)

    print("\n\nAgent execution completed")

    # 結果取得
    session = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )

    # ステークホルダーレポート保存
    if "stakeholder_report" in session.state:
        output_file = Path("outputs/stakeholder_report_test.md")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(str(session.state["stakeholder_report"]))
        print(f"\nStakeholder report saved to: {output_file}")
        print(f"File size: {output_file.stat().st_size} bytes")
    else:
        print("Error: stakeholder_report not found in state")
        print(f"Available keys: {list(session.state.keys())}")


if __name__ == "__main__":
    asyncio.run(test_stakeholder_report())
