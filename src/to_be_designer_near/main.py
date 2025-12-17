"""Main entry point for To-Be Designer."""

import argparse
import asyncio
import json
import logging
import os
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from google.adk.agents import SequentialAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from .agents.research import create_research_agent
from .agents.design_teams import create_design_teams
from .agents.refinement import create_refinement_loop
from .agents.integrator import create_integrator
from .agents.stakeholder_report import create_stakeholder_report_agent
from .schemas.input import SystemInput, TargetProcess
from .utils.markdown_generator import generate_markdown

# ログ設定
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def load_kdv2035(file_path: str) -> str:
    """KDV2035ファイルを読み込む.

    Args:
        file_path: KDV2035ファイルのパス

    Returns:
        KDV2035の内容
    """
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()


def create_root_agent(max_iterations: int = 3) -> SequentialAgent:
    """ルートエージェントを作成する.

    Args:
        max_iterations: Refinementの最大イテレーション回数

    Returns:
        Root agent (SequentialAgent)
    """
    return SequentialAgent(
        name="ToBePlanner",
        sub_agents=[
            create_research_agent(),
            create_design_teams(),
            create_refinement_loop(max_iterations=max_iterations),
            create_integrator(),
            create_stakeholder_report_agent(),
        ],
    )


async def run_to_be_designer(
    target_process_name: str,
    target_process_description: str,
    kdv2035_context: str,
    to_be_design: str,
    output_dir: Optional[Path] = None,
    max_iterations: int = 3,
) -> dict:
    """To-Be Designerを実行する.

    Args:
        target_process_name: 対象業務名
        target_process_description: 対象業務の説明
        kdv2035_context: KDV2035の内容
        to_be_design: 3年後のTo-Be設計（BPR_TOBEの出力）
        output_dir: 出力ディレクトリ (Noneの場合は保存しない)
        max_iterations: Refinementの最大イテレーション回数

    Returns:
        最終的なState
    """
    # 入力データの作成
    system_input = SystemInput(
        target_process=TargetProcess(
            name=target_process_name, description=target_process_description
        ),
        kdv2035_context=kdv2035_context,
    )

    logger.info(f"Starting To-Be Designer for: {target_process_name}")
    logger.info(f"Max iterations: {max_iterations}")

    # ルートエージェントの作成
    root_agent = create_root_agent(max_iterations=max_iterations)

    # セッションサービスの作成
    session_service = InMemorySessionService()

    # 初期Stateの設定
    initial_state = {
        "target_process": target_process_name,
        "target_description": target_process_description,
        "kdv2035_context": kdv2035_context,
        "to_be_design": to_be_design,
        "current_iteration": 0,
        # 初回実行時はフィードバックなし
        "feedback_a": "初回設計のため、前回フィードバックはありません。",
        "feedback_b": "初回設計のため、前回フィードバックはありません。",
        "feedback_c": "初回設計のため、前回フィードバックはありません。",
    }

    # 定数
    APP_NAME = "to_be_designer"
    USER_ID = "default_user"
    SESSION_ID = "default_session"

    # セッション作成
    await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=SESSION_ID,
        state=initial_state,
    )

    # Runnerの作成
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    # エージェントの実行
    logger.info("Running agent...")
    user_message = types.Content(
        role="user",
        parts=[
            types.Part(
                text=f"対象業務「{target_process_name}」のTo-Be設計を作成してください。"
            )
        ],
    )

    async for event in runner.run_async(
        user_id=USER_ID, session_id=SESSION_ID, new_message=user_message
    ):
        # イベントをログ出力（デバッグ用）
        logger.debug(f"Event: {event.model_dump_json(indent=2, exclude_none=True)}")

    logger.info("Agent execution completed")

    # セッションから結果を取得
    session = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )

    # 結果の保存
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)

        # Stateの保存
        state_file = output_dir / "final_state.json"
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(dict(session.state), f, ensure_ascii=False, indent=2)
        logger.info(f"State saved to: {state_file}")

        # 最終設計の保存（YAML）
        if "final_design" in session.state:
            design_file = output_dir / "final_design.yaml"
            with open(design_file, "w", encoding="utf-8") as f:
                f.write(str(session.state["final_design"]))
            logger.info(f"Final design (YAML) saved to: {design_file}")

            # Markdownドキュメントの生成
            markdown_content = generate_markdown(dict(session.state), target_process_name)
            markdown_file = output_dir / "final_design.md"
            with open(markdown_file, "w", encoding="utf-8") as f:
                f.write(markdown_content)
            logger.info(f"Final design (Markdown) saved to: {markdown_file}")

        # ステークホルダーレポートの保存
        if "stakeholder_report" in session.state:
            report_file = output_dir / "stakeholder_report.md"
            with open(report_file, "w", encoding="utf-8") as f:
                f.write(str(session.state["stakeholder_report"]))
            logger.info(f"Stakeholder report saved to: {report_file}")

    return dict(session.state)


def main():
    """CLI エントリーポイント."""
    # 環境変数の読み込み
    load_dotenv()

    # Vertex AI設定の確認
    if os.getenv("GOOGLE_GENAI_USE_VERTEXAI") != "TRUE":
        logger.warning(
            "GOOGLE_GENAI_USE_VERTEXAI is not set to TRUE. "
            "Make sure you have configured Vertex AI properly."
        )

    if not os.getenv("GOOGLE_CLOUD_PROJECT"):
        logger.error("GOOGLE_CLOUD_PROJECT is not set. Please set it in .env file.")
        return

    # 引数パーサー
    parser = argparse.ArgumentParser(
        description="To-Be Process Designer - AIエージェント化を前提としたTo-Be設計生成"
    )
    parser.add_argument(
        "--target", "-t", required=True, help="対象業務名 (例: 経費精算業務)"
    )
    parser.add_argument(
        "--description", "-d", default="", help="対象業務の説明 (任意)"
    )
    parser.add_argument(
        "--kdv2035",
        "-k",
        required=True,
        help="KDV2035ファイルのパス",
    )
    parser.add_argument(
        "--to-be-design",
        "-b",
        required=True,
        help="3年後のTo-Be設計ファイルのパス (BPR_TOBEの出力)",
    )
    parser.add_argument(
        "--output",
        "-o",
        default="./outputs",
        help="出力ディレクトリ (デフォルト: ./outputs)",
    )
    parser.add_argument(
        "--iterations",
        "-i",
        type=int,
        default=3,
        help="Refinementの最大イテレーション回数 (デフォルト: 3)",
    )

    args = parser.parse_args()

    # KDV2035の読み込み
    kdv2035_path = Path(args.kdv2035)
    if not kdv2035_path.exists():
        logger.error(f"KDV2035 file not found: {kdv2035_path}")
        return

    kdv2035_context = load_kdv2035(str(kdv2035_path))

    # To-Be設計の読み込み
    to_be_design_path = Path(args.to_be_design)
    if not to_be_design_path.exists():
        logger.error(f"To-Be design file not found: {to_be_design_path}")
        return

    to_be_design = load_kdv2035(str(to_be_design_path))  # 同じ読み込み関数を使用

    # 出力ディレクトリ
    output_dir = Path(args.output)

    # 実行
    try:
        asyncio.run(
            run_to_be_designer(
                target_process_name=args.target,
                target_process_description=args.description,
                kdv2035_context=kdv2035_context,
                to_be_design=to_be_design,
                output_dir=output_dir,
                max_iterations=args.iterations,
            )
        )
        logger.info("✅ To-Be Designer completed successfully!")
    except Exception as e:
        logger.error(f"❌ Error during execution: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    main()
