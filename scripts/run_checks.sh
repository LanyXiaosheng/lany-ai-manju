#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "=== 1. 校验 Gemini 多模态脚本语法 ==="
python3 -m py_compile "$REPO_ROOT/scripts/gemini_media.py"
python3 "$REPO_ROOT/scripts/gemini_media.py" --help >/dev/null
echo "[+] PASSED: scripts/gemini_media.py"

echo ""
echo "=== 2. 运行漫剧导演套装内置自检 ==="
python3 "$REPO_ROOT/skills/run_all_checks.py"
