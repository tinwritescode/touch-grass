#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_SRC="$REPO_ROOT/skills"
AGENTS_SRC="$REPO_ROOT/agents"

TARGET="claude"
DRY_RUN=0
FORCE=0

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [options]

Symlinks every skill in touch-grass/skills/ into your agent skill directories,
migrates old tinwritescode/skills symlinks cleanly, and warns about shadowed skills.

Options:
  --target <claude|codex|gemini|all>  Destination harness (default: claude)
  --dry-run                           Preview changes without modifying disk
  --force                             Replace existing symlinks pointing elsewhere
  -h, --help                          Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --force)
      FORCE=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

declare -a TARGET_DIRS=()
case "$TARGET" in
  claude)
    TARGET_DIRS=("$HOME/.claude/skills")
    ;;
  codex)
    TARGET_DIRS=("${CODEX_HOME:-$HOME/.codex}/skills")
    ;;
  gemini)
    TARGET_DIRS=("$HOME/.gemini/skills")
    ;;
  all)
    TARGET_DIRS=(
      "$HOME/.claude/skills"
      "${CODEX_HOME:-$HOME/.codex}/skills"
      "$HOME/.gemini/skills"
    )
    ;;
  *)
    echo "Invalid --target '$TARGET' (expected claude|codex|gemini|all)" >&2
    exit 1
    ;;
esac

is_old_skills_link() {
  local dest="$1"
  [[ -L "$dest" ]] || return 1
  local target
  target="$(readlink "$dest")"
  [[ "$target" == *"/skills/implement-stop" || "$target" == *"/skills/sync-agent-rules" || "$target" == *"/touch-grass/skills/"* ]]
}

install_to_dir() {
  local dest_root="$1"
  local linked=0
  local updated=0
  local unchanged=0
  local warnings=0

  echo "Installing touch-grass skills -> $dest_root"
  if [[ "$DRY_RUN" -eq 0 ]]; then
    mkdir -p "$dest_root"
  fi

  for skill_dir in "$SKILLS_SRC"/*; do
    [[ -d "$skill_dir" && -f "$skill_dir/SKILL.md" ]] || continue
    local name
    name="$(basename "$skill_dir")"
    local dest="$dest_root/$name"

    if [[ -L "$dest" ]]; then
      local current_target
      current_target="$(readlink "$dest")"
      if [[ "$current_target" == "$skill_dir" ]]; then
        unchanged=$((unchanged + 1))
        continue
      fi
      if [[ "$FORCE" -eq 1 ]] || is_old_skills_link "$dest"; then
        echo "  [migrate] $name: $current_target -> $skill_dir"
        if [[ "$DRY_RUN" -eq 0 ]]; then
          ln -sfn "$skill_dir" "$dest"
        fi
        updated=$((updated + 1))
      else
        echo "  [warn] $name: existing symlink points elsewhere ($current_target); rerun with --force to replace"
        warnings=$((warnings + 1))
      fi
    elif [[ -e "$dest" ]]; then
      echo "  [warn] $name: non-symlink path already exists at $dest (skipping to protect local files)"
      warnings=$((warnings + 1))
    else
      if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "  [link] $name -> $skill_dir"
      else
        ln -s "$skill_dir" "$dest"
      fi
      linked=$((linked + 1))
    fi
  done

  # Clean broken symlinks left behind from old tinwritescode/skills layout
  if [[ -d "$dest_root" ]]; then
    for entry in "$dest_root"/*; do
      [[ -L "$entry" && ! -e "$entry" ]] || continue
      echo "  [warn] broken symlink found: $entry -> $(readlink "$entry")"
      warnings=$((warnings + 1))
    done
  fi

  echo "  summary: linked=$linked updated=$updated unchanged=$unchanged warnings=$warnings"
}

check_plugin_shadows() {
  local cache_dir="$HOME/.claude/plugins/cache/cursor-plugins/pstack"
  if [[ -d "$cache_dir" ]]; then
    echo "Notice: standalone pstack plugin cache detected at $cache_dir."
    echo "        touch-grass already bundles pstack; disable pstack@cursor-plugins in Claude Code to avoid duplicate skill entries."
  fi
}

for dir in "${TARGET_DIRS[@]}"; do
  install_to_dir "$dir"
done

# Link Claude subagents (comment-sicko, poteto-agent) when targeting claude or all
if [[ "$TARGET" == "claude" || "$TARGET" == "all" ]] && [[ -d "$AGENTS_SRC" ]]; then
  agents_dest="$HOME/.claude/agents"
  echo "Installing touch-grass agents -> $agents_dest"
  if [[ "$DRY_RUN" -eq 0 ]]; then
    mkdir -p "$agents_dest"
  fi
  for agent_file in "$AGENTS_SRC"/*.md; do
    [[ -f "$agent_file" ]] || continue
    aname="$(basename "$agent_file")"
    adest="$agents_dest/$aname"
    if [[ -L "$adest" && "$(readlink "$adest")" == "$agent_file" ]]; then
      continue
    fi
    if [[ -e "$adest" && ! -L "$adest" ]]; then
      echo "  [warn] agent $aname exists and is not a symlink (skipping)"
      continue
    fi
    if [[ "$DRY_RUN" -eq 1 ]]; then
      echo "  [link] $aname -> $agent_file"
    else
      ln -sfn "$agent_file" "$adest"
    fi
  done
fi

check_plugin_shadows
