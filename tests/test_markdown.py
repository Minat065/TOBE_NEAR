"""Markdown生成機能のテスト."""

import json
from pathlib import Path
from src.to_be_designer.utils.markdown_generator import generate_markdown

# 既存のJSONを読み込み
state_file = Path("outputs/final_state.json")
with open(state_file, "r", encoding="utf-8") as f:
    state = json.load(f)

# Markdown生成
target_process = state.get("target_process", "経費精算業務")
markdown_content = generate_markdown(state, target_process)

# ファイルに保存
output_file = Path("outputs/final_design_test.md")
with open(output_file, "w", encoding="utf-8") as f:
    f.write(markdown_content)

print(f"✅ Markdown generated: {output_file}")
print(f"📄 File size: {len(markdown_content)} bytes")
