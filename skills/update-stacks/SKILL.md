---
name: update-stacks
description: "Check and sync upstream skill stacks (tstack, pstack, ub-mode, aihero) into touch-grass using 3-way merge while strictly preserving touch-grass local overrides and custom skills."
disable-model-invocation: true
---

# Update Stacks

Fetch upstream changes from `tstack`, `pstack`, `ub-mode`, and `aihero` (`mattpocock/skills`) and merge them into `touch-grass` safely without clobbering `touch-grass` customizations.

This skill drives [scripts/sync-stacks.py](../../scripts/sync-stacks.py) and [upstream/manifest.json](../../upstream/manifest.json). Never copy upstream files over `touch-grass` by hand — always go through the 3-way merge tool.

## Rules

- **Respect `touch-grass` ownership:** skills listed in `touch_grass_owned_skills` (`ask-tin`, `understand`, `full-loop`, `update-stacks`, `sync-agent-rules`, `implement-stop`, `pr-review-bot`, `babysit-comments`) are never overwritten by upstream syncs.
- **Respect local overrides:** customized upstream files (such as `full-send`, `sol-loop`, `council`, `leaving-pr-comments`, `ub-mode`, `poteto-help`) are merged via 3-way `git merge-file` against their recorded upstream base (`upstream/bases/`). Never silently drop a local override.
- **Keep collision renames intact:** `pstack`'s `tdd` → `pstack-tdd` and `teach` → `pstack-teach` are handled automatically by `manifest.json`.
- **Work on a branch:** before applying updates, ensure you are on a branch/worktree off the latest `origin/main` (never commit directly on `main`).

## Workflow

### 1. Check what changed upstream (dry-run)

Run from the `touch-grass` repository root:

```bash
python3 scripts/sync-stacks.py --check
```

To inspect one stack only:

```bash
python3 scripts/sync-stacks.py --check --stack pstack
```

Review the report:
- `fast_forward`: unmodified upstream files that will update cleanly.
- `merged`: locally customized files whose upstream changes merge cleanly with 3-way merge.
- `preserved_local`: locally customized files where upstream did not change.
- `added` / `removed_upstream`: new or removed upstream skills/files.
- `CONFLICTS`: files where both `touch-grass` and upstream changed overlapping lines.

If every stack is already up to date, report that and stop.

### 2. Apply clean updates and 3-way merges

```bash
python3 scripts/sync-stacks.py --apply
```

- Clean fast-forwards, clean 3-way merges, and new non-colliding skills are applied automatically.
- `upstream/manifest.json` advances `base_commit` only for stacks with zero unresolved conflicts.
- Any file with a real 3-way conflict gets standard `<<<<<<< touch-grass (local)` / `=======` / `>>>>>>> upstream (latest)` markers so you can inspect both intents side-by-side.

### 3. Resolve conflicts (if any)

For each conflicted file:
1. Read both sides of the conflict and preserve `touch-grass`'s intentional behavior while adopting the upstream fix or improvement.
2. Remove all conflict markers.
3. Re-run `python3 scripts/sync-stacks.py --apply --stack <stack>` or `--refresh-bases` if needed so `upstream/manifest.json` and `upstream/bases/` record the new base commit cleanly.

### 4. Verify integrity before committing

Run both verification checks:

```bash
python3 scripts/check-skills.py
python3 -m unittest scripts/test_touch_grass.py
```

If any new skill was added or renamed upstream, update [skills/ask-tin/SKILL.md](../ask-tin/SKILL.md) and [README.md](../../README.md) if warranted.

## Report

Summarize per stack:
- Old commit → new commit.
- Skills/files added, fast-forwarded, 3-way merged, preserved local, or removed.
- Any conflicts resolved and what local customization was preserved.
- Integrity check and test results.
