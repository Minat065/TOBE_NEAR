# CLAUDE.md - To-Be Process Designer

## プロジェクト概要

対象業務のAIエージェント化を前提としたTo-Be設計を自動生成するマルチエージェントシステム。
Google ADK (Agent Development Kit) を使用して実装する。

## 重要な参照ドキュメント

**プロジェクトルートに `llms-full.txt` を配置している。**
これはADKの公式ドキュメントであり、ADKのAPI、エージェント設計パターン、ベストプラクティスが記載されている。
ADKに関する実装を行う際は、必ずこのファイルを参照すること。

## 技術スタック

- **言語**: Python 3.10+
- **フレームワーク**: Google ADK
- **LLM**: Gemini on Vertex AI
- **API**: Google Cloud Vertex AI
- **ツール**: web_search

## Vertex AI 設定（必須）

このプロジェクトはVertex AI経由でGeminiを使用する。

### 前提条件

1. Google Cloudプロジェクトが存在すること
2. Vertex AI APIが有効化されていること
3. 適切な権限を持つサービスアカウントまたはユーザー認証

### 認証設定

```bash
# gcloud CLIで認証
gcloud auth application-default login

# プロジェクト設定
gcloud config set project YOUR_PROJECT_ID
```

### 環境変数（.env）

```env
# Vertex AIを使用することを明示（必須）
GOOGLE_GENAI_USE_VERTEXAI=TRUE

# Google Cloudプロジェクト設定
GOOGLE_CLOUD_PROJECT=YOUR_PROJECT_ID
GOOGLE_CLOUD_LOCATION=asia-northeast1  # または us-central1 等
```

### コード内での設定

```python
import os
from dotenv import load_dotenv

load_dotenv()

# 環境変数が正しく設定されているか確認
assert os.getenv("GOOGLE_GENAI_USE_VERTEXAI") == "TRUE"
assert os.getenv("GOOGLE_CLOUD_PROJECT") is not None
assert os.getenv("GOOGLE_CLOUD_LOCATION") is not None
```

### 使用モデル

```python
from google.adk.agents import LlmAgent

agent = LlmAgent(
    model="gemini-2.5-flash",  # または gemini-2.5-pro
    name="example_agent",
    instruction="..."
)
```

### Vertex AI APIの有効化

```bash
# Vertex AI APIを有効化
gcloud services enable aiplatform.googleapis.com
```

## アーキテクチャ

```
SequentialAgent (ToBePlanner)
├── ResearchAgent (LlmAgent)
│   └── tools: [web_search]
├── DesignTeams (ParallelAgent)
│   ├── TeamA_FullAutomation (LlmAgent)
│   ├── TeamB_HumanInLoop (LlmAgent)
│   └── TeamC_Gradual (LlmAgent)
├── RefinementLoop (LoopAgent, max_iterations=3)
│   ├── Evaluator (LlmAgent)
│   └── ParallelRefinement (ParallelAgent)
│       ├── TeamA_Refine (LlmAgent)
│       ├── TeamB_Refine (LlmAgent)
│       └── TeamC_Refine (LlmAgent)
└── Integrator (LlmAgent)
```

## ディレクトリ構成

```
to_be_designer/
├── CLAUDE.md                 # このファイル
├── llms-full.txt             # ADK公式ドキュメント（必須参照）
├── pyproject.toml
├── README.md
├── src/
│   └── to_be_designer/
│       ├── __init__.py
│       ├── main.py           # エントリーポイント
│       ├── agents/
│       │   ├── __init__.py
│       │   ├── research.py       # ResearchAgent
│       │   ├── design_teams.py   # TeamA, B, C
│       │   ├── evaluator.py      # Evaluator
│       │   ├── refinement.py     # Refinementエージェント
│       │   └── integrator.py     # Integrator
│       ├── prompts/
│       │   ├── __init__.py
│       │   ├── research.py
│       │   ├── team_a.py
│       │   ├── team_b.py
│       │   ├── team_c.py
│       │   ├── evaluator.py
│       │   └── integrator.py
│       ├── schemas/
│       │   ├── __init__.py
│       │   ├── input.py          # 入力データ型
│       │   ├── design.py         # To-Be設計ドキュメント型
│       │   └── evaluation.py     # 評価結果型
│       └── utils/
│           ├── __init__.py
│           └── state.py          # State管理ユーティリティ
├── tests/
│   └── ...
├── examples/
│   └── sample_input.yaml     # サンプル入力
└── outputs/                  # 生成結果出力先
```

## State管理

Session Stateで以下を管理する：

```python
state = {
    # 入力
    "target_process": str,          # 対象業務名
    "target_description": str,      # 業務概要
    "kdv2035_context": str,         # KDV2035内容
    
    # 調査結果
    "research_findings": dict,      # ResearchAgentの出力
    
    # 設計案（各イテレーション）
    "draft_a": dict,                # TeamAの設計案
    "draft_b": dict,                # TeamBの設計案
    "draft_c": dict,                # TeamCの設計案
    
    # 評価・フィードバック
    "evaluation": dict,             # 最新の評価結果
    "feedback_a": str,              # TeamAへのフィードバック
    "feedback_b": str,              # TeamBへのフィードバック
    "feedback_c": str,              # TeamCへのフィードバック
    
    # イテレーション管理
    "current_iteration": int,       # 現在のイテレーション番号
    "evaluation_history": list,     # 評価履歴
    
    # 最終出力
    "final_design": dict,           # 統合された最終設計
}
```

## エージェント設計

### 1. ResearchAgent

```python
from google.adk.agents import LlmAgent
from google.adk.tools import web_search  # 要確認: llms-full.txt参照

research_agent = LlmAgent(
    name="ResearchAgent",
    description="対象業務の業界標準とAI活用事例を調査する",
    instruction=RESEARCH_PROMPT,  # prompts/research.py
    tools=[web_search],
    output_key="research_findings"
)
```

### 2. DesignTeams (並列)

```python
from google.adk.agents import ParallelAgent, LlmAgent

team_a = LlmAgent(
    name="TeamA_FullAutomation",
    description="完全自動化志向の設計",
    instruction=TEAM_A_PROMPT,
    output_key="draft_a"
)

team_b = LlmAgent(
    name="TeamB_HumanInLoop",
    description="Human-in-the-Loop志向の設計",
    instruction=TEAM_B_PROMPT,
    output_key="draft_b"
)

team_c = LlmAgent(
    name="TeamC_Gradual",
    description="段階的導入志向の設計",
    instruction=TEAM_C_PROMPT,
    output_key="draft_c"
)

design_teams = ParallelAgent(
    name="DesignTeams",
    sub_agents=[team_a, team_b, team_c]
)
```

### 3. RefinementLoop

```python
from google.adk.agents import LoopAgent, SequentialAgent, ParallelAgent

evaluator = LlmAgent(
    name="Evaluator",
    description="3チームの設計案を評価",
    instruction=EVALUATOR_PROMPT,
    output_key="evaluation"
)

# 評価結果をフィードバックに変換する処理が必要
# → カスタムエージェントまたはツールで実装

parallel_refinement = ParallelAgent(
    name="ParallelRefinement",
    sub_agents=[team_a_refine, team_b_refine, team_c_refine]
)

refinement_loop = LoopAgent(
    name="RefinementLoop",
    max_iterations=3,
    sub_agents=[evaluator, feedback_processor, parallel_refinement]
)
```

### 4. Integrator

```python
integrator = LlmAgent(
    name="Integrator",
    description="3案を統合して最終設計を作成",
    instruction=INTEGRATOR_PROMPT,
    output_key="final_design"
)
```

### 5. メインエージェント

```python
from google.adk.agents import SequentialAgent

to_be_planner = SequentialAgent(
    name="ToBePlanner",
    sub_agents=[
        research_agent,
        design_teams,
        refinement_loop,
        integrator
    ]
)
```

## データスキーマ

### 入力

```yaml
input:
  target_process:
    name: string          # 必須
    description: string   # 任意
  kdv2035_context: string # 必須
```

### To-Be設計ドキュメント（各チーム出力）

```yaml
to_be_design:
  metadata:
    team_id: string
    approach: string
    iteration: number

  context:
    industry_practices: string
    ai_opportunities: string
    references: list

  design:
    vision: string
    agent_roles: list
    process_flow: string      # Mermaid
    human_touchpoints: list

  implementation:
    phases: list
    quick_wins: list

  risks:
    top_3_risks: list

  expected_impact:
    automation_rate: string
    time_reduction: string
    key_benefits: list
```

### 評価結果

```yaml
evaluation:
  iteration: number
  team_a:
    scores:
      feasibility: 1-5
      innovation: 1-5
      alignment: 1-5
      completeness: 1-5
    total: number
    strengths: list
    weaknesses: list
    feedback: string
    learn_from_others: string
  team_b: ...
  team_c: ...
  comparison:
    current_best: string
    reason: string
```

## 実装時の注意点

### ADK固有の実装パターン

1. **State経由のデータ受け渡し**
   - エージェント間のデータは `output_key` でStateに保存
   - 次のエージェントは `instruction` 内で `{state.key_name}` として参照
   - 詳細は `llms-full.txt` の "Shared Session State" セクション参照

2. **LoopAgentの終了条件**
   - `max_iterations` で最大回数を指定
   - カスタム終了条件が必要な場合は `llms-full.txt` 参照

3. **Web検索ツールの実装**
   - ADKの標準ツールを確認: `llms-full.txt` の "Tools" セクション
   - なければFunctionToolで自作

### プロンプト設計原則

1. **出力形式の明示**: YAML形式を指定し、パース可能な出力を得る
2. **Stateからの参照**: `{state.xxx}` でコンテキストを注入
3. **役割の明確化**: 各チームの設計哲学を冒頭で明示

### エラーハンドリング

1. Web検索失敗時: 空の結果で継続、ログ出力
2. YAML パース失敗時: 再試行またはフォールバック
3. イテレーション中の異常: 最後の有効な状態を保存

## 開発フロー

1. **Phase 1**: 基本構造
   - ディレクトリ構成作成
   - スキーマ定義 (Pydantic)
   - プロンプトファイル作成

2. **Phase 2**: エージェント実装
   - ResearchAgent (web_search統合)
   - DesignTeams (並列実行確認)
   - Evaluator

3. **Phase 3**: ループ実装
   - RefinementLoop
   - フィードバック→再設計の流れ

4. **Phase 4**: 統合
   - Integrator
   - エンドツーエンドテスト

5. **Phase 5**: 改善
   - プロンプトチューニング
   - エラーハンドリング強化

## テスト方針

```python
# ADKの評価機能を使用
# llms-full.txt の "Evaluation" セクション参照

expected_trajectory = [
    "ResearchAgent",
    "DesignTeams",
    "RefinementLoop",
    "Integrator"
]

# 各エージェントの出力形式を検証
# Stateの状態遷移を検証
```

## 実行方法

```bash
# 開発環境セットアップ
cd to_be_designer
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 依存関係インストール
pip install -e .

# 認証（初回のみ）
gcloud auth application-default login

# .envファイル作成
cat << EOF > .env
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=asia-northeast1
EOF

# 実行
python -m to_be_designer.main \
  --target "経費精算業務" \
  --kdv2035 ./inputs/kdv2035.txt \
  --output ./outputs/

# ADK Web UI（デバッグ用）
adk web ./src/to_be_designer
```

## 依存関係（pyproject.toml）

```toml
[project]
name = "to_be_designer"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "google-adk>=1.0.0",
    "python-dotenv>=1.0.0",
    "pyyaml>=6.0",
    "pydantic>=2.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
]
```

## 開発履歴

### セッション1: 初期実装とエラー修正

#### Phase 1: 初期セットアップ（依存関係の最適化）
- ディレクトリ構成作成
- 初期依存関係が過剰だったため、最小構成に削減:
  ```toml
  dependencies = [
      "google-adk>=0.1.0",
      "python-dotenv>=1.0.0",
      "pydantic>=2.0.0",
  ]
  ```
- 削除: pyyaml, black, mypy, ruff（不要な開発ツール）

#### Phase 2: ADK API修正
**エラー1: ModuleNotFoundError: No module named 'google.adk.core'**
- 原因: 不正確なimportパス
- 修正内容:
  ```python
  # 修正前
  from google.adk.core import Runner, Session

  # 修正後
  from google.adk.runners import Runner
  from google.adk.sessions import InMemorySessionService
  ```
- 変更ファイル: [main.py](src/to_be_designer/main.py)

#### Phase 3: モデル可用性修正
**エラー2: 404 NOT_FOUND - Model 'gemini-2.0-flash-exp' not found**
- 原因: asia-northeast1リージョンでは`gemini-2.0-flash-exp`が利用不可
- 修正: 全エージェントを`gemini-2.5-flash`に変更
- 変更ファイル:
  - [research.py](src/to_be_designer/agents/research.py)
  - [design_teams.py](src/to_be_designer/agents/design_teams.py) (3関数)
  - [evaluator.py](src/to_be_designer/agents/evaluator.py)
  - [integrator.py](src/to_be_designer/agents/integrator.py)

#### Phase 4: イベントログ修正
**エラー3: 'Event' object has no attribute 'type'**
- 原因: Eventオブジェクトの属性アクセス誤り
- 修正:
  ```python
  # 修正前
  logger.info(f"Event type: {event.type}")

  # 修正後
  logger.info(f"Event: {event.model_dump_json(indent=2, exclude_none=True)}")
  ```
- 変更ファイル: [main.py](src/to_be_designer/main.py:69)

#### Phase 5: State管理修正
**エラー4: KeyError: 'Context variable not found: research_findings'**
- 原因: エージェントに`output_key`パラメータが未設定
- 修正: 全エージェントに`output_key`を追加
  - ResearchAgent: `output_key="research_findings"`
  - TeamA/B/C: `output_key="draft_a/b/c"`
  - Evaluator: `output_key="evaluation"`
  - Integrator: `output_key="final_design"`
- 変更ファイル: 全エージェントファイル

#### Phase 6: フィードバック機能の簡素化
**エラー5: KeyError: 'Context variable not found: feedback_section'**
- 原因: プロンプトが存在しないstate変数を参照
- ユーザー判断: フィードバック機能は完全実装せず、評価データを参照する方式に簡素化
- 修正: `{feedback_section}`変数を削除し、注釈を追加
  ```python
  ## インプット
  - 対象業務: {target_process}
  - KDV2035: {kdv2035_context}
  - 調査結果: {research_findings}

  注：初回設計の場合は前回フィードバックはありません。
  RefinementLoopでは前回の評価結果（evaluation）を参考にしてください。
  ```
- 変更ファイル:
  - [team_a.py](src/to_be_designer/prompts/team_a.py)
  - [team_b.py](src/to_be_designer/prompts/team_b.py)
  - [team_c.py](src/to_be_designer/prompts/team_c.py)

#### Phase 7: 非同期処理修正
**エラー6: 'coroutine' object has no attribute 'state'**
- 原因: async関数に`await`が不足
- 修正:
  ```python
  # 修正前
  session = session_service.get_session(...)

  # 修正後
  session = await session_service.get_session(...)
  ```
- 変更ファイル: [main.py](src/to_be_designer/main.py:85)

#### Phase 8: Markdown出力機能追加
**ユーザー要望: 最終出力を.md文書形式で提供**
- 実装内容:
  1. 新規ユーティリティ作成: [markdown_generator.py](src/to_be_designer/utils/markdown_generator.py)
  2. 機能:
     - 最終設計(final_design)からMarkdown文書を生成
     - 目次、エグゼクティブサマリー、YAMLコードブロック含む
     - プロセスフロー図（Mermaid）、実装フェーズ、リスクなど構造化
  3. main.pyに統合: `final_design.md`として出力
  4. 単体テストスクリプト作成: [test_markdown.py](test_markdown.py)
     - `outputs/final_state.json`から直接Markdown生成可能
     - パイプライン全体を再実行せずにmd化機能のみテスト可能

#### 実行結果（初回エンドツーエンド成功）
```
2025-01-XX XX:XX:XX - INFO - 🎯 To-Be Process Designer 開始
2025-01-XX XX:XX:XX - INFO - 対象業務: 経費精算業務
...
2025-01-XX XX:XX:XX - INFO - ✅ To-Be設計が完了しました！
2025-01-XX XX:XX:XX - INFO - 📄 出力: outputs/final_design.yaml
2025-01-XX XX:XX:XX - INFO - 📄 出力: outputs/final_design.md
```
- 実行時間: 約3.5分
- 全エージェント正常動作
- ResearchAgent → 3並列DesignTeams → Evaluator → RefinementLoop(2回) → Integrator
- 出力ファイル: `final_state.json`, `final_design.yaml`, `final_design.md`

### 現在の状態

#### 動作確認済み機能
- ✅ ResearchAgent (Google Search統合)
- ✅ 3チーム並列設計 (ParallelAgent)
- ✅ 評価・フィードバックループ (LoopAgent)
- ✅ 最終統合 (Integrator)
- ✅ Session State管理
- ✅ YAML出力
- ✅ Markdown出力

#### 未実装・簡素化された機能
- フィードバック機能: 完全実装せず、評価データ参照のみ
  - 当初設計: 評価結果 → 専用フィードバック生成 → 各チームへ注入
  - 現在: 評価結果をそのまま参照可能（stateに保存）

#### 既知の課題
- なし（エンドツーエンドで正常動作）

#### 次回開発時の注意点
1. Python実行コマンドは`python3`を使用（WSL環境）
2. モデルは`gemini-2.5-flash`を使用（asia-northeast1）
3. Markdown生成のスタンドアロンテストは[test_markdown.py](test_markdown.py)で実行可能

### セッション2: 視点の再設計（KDV2035への集中）

#### 重要な設計変更
**目的**: To-Be設計をKDV2035の実現に集中させる

従来の設計では、3チームが「実装アプローチ」で競っていた：
- Team A: 完全自動化
- Team B: Human-in-the-Loop
- Team C: 段階的導入

→ これを「KDV2035の3つの視点」に変更

#### 新しい設計（参照: [prompt_design2.md](prompt_design2.md)）

| チーム | 視点 | 核心的な問い | KDV2035との対応 |
|--------|------|--------------|-----------------|
| Team A | 生産性追求 | 人がやらなくてよい仕事は？ | 二本柱の第一 |
| Team B | 価値創造追求 | 人と共に生む新しい価値は？ | 二本柱の第二 |
| Team C | CSV追求 | 社会にどんな価値を届ける？ | 最上位ゴール |
| Integrator | 三視点統合 | KDV2035をどう体現する？ | 全体の実現 |

**KDV2035の流れ**:
```
生産性向上（Team A）
    ↓ リソース解放
価値創造（Team B）
    ↓ 新しい価値
CSV実現（Team C）
    → 社会価値 × 経済価値
```

#### Phase 1: プロンプト設計の変更

1. **Team Aプロンプト** → 生産性追求者
   - 変更ファイル: [team_a.py](src/to_be_designer/prompts/team_a.py)
   - 変更内容:
     - `eliminable_tasks`: 自動化可能な作業の特定
     - `resource_liberation`: 解放されるリソースの定量化
     - `reinvestment_opportunity`: 再投下先の提案

2. **Team Bプロンプト** → 価値創造追求者
   - 変更ファイル: [team_b.py](src/to_be_designer/prompts/team_b.py)
   - 変更内容:
     - `creative_opportunities`: 創造性を発揮すべきポイント
     - `human_ai_collaboration`: 人間とAIの協働による新価値
     - `new_value_streams`: 新しい価値・サービス

3. **Team Cプロンプト** → CSV追求者
   - 変更ファイル: [team_c.py](src/to_be_designer/prompts/team_c.py)
   - 変更内容:
     - `social_issues`: 関連する社会課題
     - `shared_value_creation`: 社会価値×経済価値の両立
     - `stakeholder_needs`: 全ステークホルダーへの価値
     - `kirin_strengths`: キリンの強み（食・ヘルスサイエンス・医）

4. **Evaluatorプロンプト** → 新しい評価軸
   - 変更ファイル: [evaluator.py](src/to_be_designer/prompts/evaluator.py)
   - 変更内容:
     - 共通評価軸: `kdv2035_alignment`, `feasibility`, `specificity`, `unique_value`
     - Team A固有: `quantitative_impact`, `automation_validity`
     - Team B固有: `new_value_clarity`, `human_creativity_use`
     - Team C固有: `shared_value_balance`, `sustainability`
     - `synthesis_readiness`: 統合時の補完性評価

5. **Integratorプロンプト** → KDV2035統合版
   - 変更ファイル: [integrator.py](src/to_be_designer/prompts/integrator.py)
   - 変更内容:
     - `transformation_flow`: 生産性→価値創造→CSVの3ステップ
     - `kdv2035_contribution`: 3つの柱への貢献を明示
     - `implementation_roadmap`: Phase 1（生産性）→ Phase 2（価値創造）→ Phase 3（CSV）
     - `team_contributions`: 各チームからの採用要素と理由

6. **StakeholderReportプロンプト** → 新視点対応
   - 変更ファイル: [stakeholder_report.py](src/to_be_designer/prompts/stakeholder_report.py)
   - 変更内容:
     - 3案の名称変更: 生産性追求/価値創造追求/CSV追求
     - KDV2035実現への道筋セクション追加
     - 3つの視点の統合セクション追加

#### 設計思想の変化

**旧設計の問題点**:
- 実装アプローチの違いに焦点が当たりすぎていた
- KDV2035への貢献が不明確だった
- 3案が独立していて、統合の意義が薄かった

**新設計の特徴**:
- KDV2035の3つの柱を直接体現
- 「生産性→価値創造→CSV」の流れが明確
- 3つの視点が補完し合い、統合で相乗効果を生む
- 2035年の姿に集中（段階的実装の詳細は統合後に）

#### 影響範囲
- ✅ プロンプト: 6ファイル全面改訂
- ⚠️ エージェント実装: 変更不要（プロンプト文字列の差し替えのみ）
- ⚠️ State管理: 変更不要（キー名は維持）
- ⚠️ テスト: 未実施（次回実行時に検証）

#### 次回開発時の注意点
1. Python実行コマンドは`python3`を使用（WSL環境）
2. モデルは`gemini-2.5-flash`を使用（asia-northeast1）
3. Markdown生成のスタンドアロンテストは[test_markdown.py](test_markdown.py)で実行可能
4. **新プロンプトでの初回実行が必要**（動作検証未完了）

## 参考リンク

- ADK公式ドキュメント: プロジェクトルートの `llms-full.txt`
- ADK GitHub: https://github.com/google/adk-python
- Vertex AI Gemini: https://cloud.google.com/vertex-ai/generative-ai/docs/learn/models
- Vertex AI API有効化: https://console.cloud.google.com/flows/enableapi?apiid=aiplatform.googleapis.com
