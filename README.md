# To-Be Process Designer

AIエージェント化を前提とした業務プロセスのTo-Be設計を自動生成するマルチエージェントシステム。

## 概要

このシステムは、Google ADK (Agent Development Kit) を使用して、対象業務のAIエージェント化を前提としたTo-Be設計を自動的に作成します。

### 特徴

- **マルチエージェント設計**: 複数のAIエージェントが協調して設計を作成
- **3つの異なるアプローチ**: 完全自動化、Human-in-the-Loop、段階的導入の3つの視点から設計
- **反復改善**: 評価とフィードバックを繰り返して設計を洗練
- **統合設計**: 3つのアプローチの強みを統合した最終設計を生成

## アーキテクチャ

```
SequentialAgent (ToBePlanner)
├── ResearchAgent          # 業界標準とAI活用事例の調査
├── DesignTeams            # 3チームによる並列設計
│   ├── TeamA (完全自動化志向)
│   ├── TeamB (Human-in-the-Loop志向)
│   └── TeamC (段階的導入志向)
├── RefinementLoop         # 評価→改善のループ (最大3回)
│   ├── Evaluator          # 設計案の評価
│   └── ParallelRefinement # フィードバックに基づく再設計
└── Integrator             # 3案を統合した最終設計
```

## 必要要件

- Python 3.10以上
- Google Cloud プロジェクト
- Vertex AI API が有効化されていること
- gcloud CLI (認証用)

## セットアップ

### 1. リポジトリのクローン

```bash
git clone <repository-url>
cd BPR_TOBE
```

### 2. 仮想環境の作成

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
```

### 3. 依存関係のインストール

```bash
pip install -e .
```

### 4. Google Cloud認証

```bash
# gcloud CLIで認証
gcloud auth application-default login

# プロジェクト設定
gcloud config set project YOUR_PROJECT_ID

# Vertex AI APIを有効化 (初回のみ)
gcloud services enable aiplatform.googleapis.com
```

### 5. 環境変数の設定

`.env.example` をコピーして `.env` を作成し、必要な情報を設定:

```bash
cp .env.example .env
```

`.env` の内容:

```env
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=asia-northeast1
```

## 使い方

### 基本的な使い方

```bash
python -m to_be_designer.main \
  --target "経費精算業務" \
  --kdv2035 ./examples/sample_kdv2035.txt \
  --output ./outputs/
```

### オプション

```bash
python -m to_be_designer.main \
  --target "経費精算業務" \
  --description "従業員が立替経費を申請し、承認・精算するプロセス" \
  --kdv2035 ./inputs/kdv2035.txt \
  --output ./outputs/ \
  --iterations 3
```

#### 引数の説明

- `--target`, `-t`: 対象業務名 (必須)
- `--description`, `-d`: 対象業務の説明 (任意)
- `--kdv2035`, `-k`: KDV2035ファイルのパス (必須)
- `--output`, `-o`: 出力ディレクトリ (デフォルト: `./outputs`)
- `--iterations`, `-i`: Refinementの最大イテレーション回数 (デフォルト: 3)

### 出力

実行すると、指定した出力ディレクトリに以下のファイルが生成されます:

- `final_state.json`: 全体の実行結果 (State全体)
- `final_design.yaml`: 統合された最終To-Be設計

## 開発

### テストの実行

```bash
pip install -e ".[dev]"
pytest
```

### ADK Web UI (デバッグ用)

```bash
adk web ./src/to_be_designer
```

## プロジェクト構成

```
BPR_TOBE/
├── CLAUDE.md              # 技術仕様書
├── prompt_design.md       # プロンプト設計
├── llms-full.txt          # ADK公式ドキュメント
├── pyproject.toml
├── README.md
├── .env.example
├── .gitignore
├── src/
│   └── to_be_designer/
│       ├── __init__.py
│       ├── main.py        # エントリーポイント
│       ├── agents/        # エージェント実装
│       │   ├── research.py
│       │   ├── design_teams.py
│       │   ├── evaluator.py
│       │   ├── refinement.py
│       │   └── integrator.py
│       ├── prompts/       # プロンプトテンプレート
│       ├── schemas/       # データモデル (Pydantic)
│       └── utils/         # ユーティリティ
├── examples/              # サンプルファイル
│   └── sample_kdv2035.txt
├── inputs/                # 入力ファイル配置先
├── outputs/               # 出力ファイル生成先
└── tests/                 # テスト
```

## トラブルシューティング

### Vertex AI APIエラー

```
Error: Vertex AI API has not been used in project
```

→ Vertex AI APIを有効化してください:

```bash
gcloud services enable aiplatform.googleapis.com
```

### 認証エラー

```
Error: Could not automatically determine credentials
```

→ gcloud認証を実行してください:

```bash
gcloud auth application-default login
```

### モデルが見つからない

```
Error: Model not found: gemini-2.0-flash-exp
```

→ モデル名を確認してください。利用可能なモデルはリージョンによって異なります。

## ライセンス

MIT License

## 参考資料

- [Google ADK Documentation](https://github.com/google/adk-python)
- [Vertex AI Gemini](https://cloud.google.com/vertex-ai/generative-ai/docs/learn/models)
- プロジェクト内の `llms-full.txt` (ADK公式ドキュメント)
