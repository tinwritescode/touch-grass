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
migrates symlinks from older clones, prunes retired links, and links pr-review-bot
into ~/.local/bin.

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
  [[ "$target" == *"/touch-grass/skills/"* ]]
}

# Remove dangling symlinks into this repo (skills or agents it no longer ships); warn about other dangling links.
PRUNE_WARNINGS=0
prune_dangling() {
  local dir="$1" src="$2"
  PRUNE_WARNINGS=0
  [[ -d "$dir" ]] || return 0
  for entry in "$dir"/*; do
    [[ -L "$entry" && ! -e "$entry" ]] || continue
    local target
    target="$(readlink "$entry")"
    if [[ "$target" == "$src/"* ]]; then
      echo "  [prune] $(basename "$entry") (no longer in touch-grass)"
      [[ "$DRY_RUN" -eq 1 ]] || rm "$entry"
    else
      echo "  [warn] broken symlink found: $entry -> $target"
      PRUNE_WARNINGS=$((PRUNE_WARNINGS + 1))
    fi
  done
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

  prune_dangling "$dest_root" "$SKILLS_SRC"
  warnings=$((warnings + PRUNE_WARNINGS))

  echo "  summary: linked=$linked updated=$updated unchanged=$unchanged warnings=$warnings"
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
  prune_dangling "$agents_dest" "$AGENTS_SRC"
fi

bin_dir="$HOME/.local/bin"
bot_src="$SKILLS_SRC/pr-review-bot/scripts/pr-review-bot"
bot_dest="$bin_dir/pr-review-bot"
if [[ -e "$bot_dest" && ! -L "$bot_dest" ]]; then
  echo "  [warn] non-symlink path already exists at $bot_dest (skipping)" >&2
elif [[ ! -L "$bot_dest" || "$(readlink "$bot_dest")" != "$bot_src" ]]; then
  echo "  [link] $bot_dest -> $bot_src"
  if [[ "$DRY_RUN" -eq 0 ]]; then
    mkdir -p "$bin_dir"
    ln -sfn "$bot_src" "$bot_dest"
  fi
fi
case ":$PATH:" in
  *":$bin_dir:"*|*":$bin_dir/:"*) ;;
  *) echo "  [warn] $bin_dir is not on PATH. Run: export PATH=\"\$HOME/.local/bin:\$PATH\"" >&2 ;;
esac
