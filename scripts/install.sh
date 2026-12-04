#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_DIR="$REPO_ROOT/skills"

INSTALL_AGY=false
INSTALL_CLAUDE=false
INSTALL_CODEX=false
INSTALL_AGENTS=false

if [ $# -eq 0 ]; then
  INSTALL_AGY=true
  INSTALL_CLAUDE=true
  INSTALL_CODEX=true
else
  for arg in "$@"; do
    case "$arg" in
      --all)
        INSTALL_AGY=true
        INSTALL_CLAUDE=true
        INSTALL_CODEX=true
        INSTALL_AGENTS=true
        ;;
      --antigravity) INSTALL_AGY=true ;;
      --claude)      INSTALL_CLAUDE=true ;;
      --codex)       INSTALL_CODEX=true ;;
      --agents)      INSTALL_AGENTS=true ;;
      -h|--help)
        echo "Usage: $0 [--antigravity] [--claude] [--codex] [--agents] [--all]"
        echo "Default (no flags): installs to Antigravity plugin, Claude Code, and Codex."
        exit 0
        ;;
      *)
        echo "Unknown option: $arg" >&2
        exit 1
        ;;
    esac
  done
fi

link_skills_into() {
  local target_dir="$1"
  local label="$2"
  mkdir -p "$target_dir"
  local linked=0
  local skipped=0
  for skill_path in "$SKILLS_DIR"/*; do
    [ -d "$skill_path" ] || continue
    [ -f "$skill_path/SKILL.md" ] || continue
    local name
    name="$(basename "$skill_path")"
    local dest="$target_dir/$name"
    if [ -L "$dest" ]; then
      ln -sfn "$skill_path" "$dest"
      linked=$((linked + 1))
    elif [ -e "$dest" ]; then
      echo "  [skip] $dest already exists and is not a symlink"
      skipped=$((skipped + 1))
    else
      ln -s "$skill_path" "$dest"
      linked=$((linked + 1))
    fi
  done
  echo "[$label] linked $linked skills into $target_dir (skipped: $skipped)"
}

if $INSTALL_AGY; then
  AGY_PLUGINS_DIR="$HOME/.gemini/config/plugins"
  AGY_DEST="$AGY_PLUGINS_DIR/lany-ai-manju"
  mkdir -p "$AGY_PLUGINS_DIR"
  if [ -L "$AGY_DEST" ] || [ ! -e "$AGY_DEST" ]; then
    ln -sfn "$REPO_ROOT" "$AGY_DEST"
    echo "[Antigravity] linked plugin $AGY_DEST -> $REPO_ROOT"
  else
    echo "[Antigravity] $AGY_DEST exists and is not a symlink; skipping to avoid overwriting."
  fi
fi

if $INSTALL_CLAUDE; then
  link_skills_into "$HOME/.claude/skills" "Claude Code"
fi

if $INSTALL_CODEX; then
  CODEX_HOME_DIR="${CODEX_HOME:-$HOME/.codex}"
  link_skills_into "$CODEX_HOME_DIR/skills" "Codex"
fi

if $INSTALL_AGENTS; then
  link_skills_into "$HOME/.agents/skills" "Shared ~/.agents"
fi

echo "Done! All 12 AI Manju skills are ready."
