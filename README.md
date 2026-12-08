# touch-grass

Tín's curated agent skills suite — built so you can start an agent and go touch grass.

`touch-grass` unifies everything that actually works in Tín's daily engineering workflow from **[tstack](https://github.com/t3dotgg/tstack)**, **[pstack](https://github.com/cursor/plugins/tree/main/pstack)**, **[AI Hero (`mattpocock/skills`)](https://github.com/mattpocock/skills)**, and **[ub-mode](https://github.com/unclebob/ub-mode)**, plus custom orchestration skills and a 3-way merge updater that keeps upstream stacks fresh without clobbering local overrides.

## Core Touch Grass Flow

```text
/understand ──► ub-mode + /tdd ──► /full-loop ──► /babysit-pr & /babysit-comments
   (scope)          (build)        (clean → code-review → interrogate → council 9/10 → PR)
```

| Skill | Role |
|---|---|
| [`/ask-tin`](skills/ask-tin/SKILL.md) | Router over every skill in `touch-grass`. Describe your situation and get the exact skill + ready-to-run prompt. |
| [`/understand`](skills/understand/SKILL.md) | Progressive-disclosure pre-code router over `why`, `how`/`pstack-teach`, `blast-radius`, `reframe`, `sharpen`, `architect`, and `grilling`/`grill-with-docs`. Loads only the 1–3 sub-skills needed for your actual unknowns. |
| [`/full-loop`](skills/full-loop/SKILL.md) | Default end-to-end delivery pipeline: `full-stop` (default) or `full-send` → `no-comments` + `unslop`/`technical-writing` → `code-review` loop (Gemini 4 Neon) → `interrogate` (proof-backed adversarial review) → `council` to 9/10 → PR + `babysit-pr`. |
| [`/full-stop`](skills/full-stop/SKILL.md) | Autonomous build → prove → review → PR → babysit, always stopping open and unmerged at the merge gate. |
| [`/full-send`](skills/full-send/SKILL.md) | Full autonomy through merge (explicit opt-in only). |
| [`/sol-loop`](skills/sol-loop/SKILL.md) | Iterative review loop (GPT 6.2 Sol `xhigh` or newer → Gemini 4 Neon `xhigh` → other frontier model → skip). |
| [`/pr-review-bot`](skills/pr-review-bot/SKILL.md) | Automated review runner for teammates' PRs requesting your review (T3 Code + launchd). |
| [`/implement-stop`](skills/implement-stop/SKILL.md) | Spec/ticket-driven TDD (`tdd` + `code-review`) stopping at a merge-ready PR. |
| [`/sync-agent-rules`](skills/sync-agent-rules/SKILL.md) | Mirrors `~/.claude/CLAUDE.md` and linked docs into Codex (`~/.codex/AGENTS.md`) and Gemini (`~/.gemini/GEMINI.md`). |
| [`/update-stacks`](skills/update-stacks/SKILL.md) | Fetches upstream updates from `tstack`, `pstack`, `aihero`, and `ub-mode` and merges them via 3-way `git merge-file` while preserving `touch-grass` overrides. |

## Bundled Upstream Stacks

All **119 skills** live uniformly under `skills/<name>/SKILL.md` with provenance tracked in [`upstream/manifest.json`](upstream/manifest.json):

- **touch-grass custom (8):** `ask-tin`, `understand`, `full-loop`, `update-stacks`, `sync-agent-rules`, `implement-stop`, `pr-review-bot`, `babysit-comments`.
- **tstack (10):** `babysit-pr`, `catch-up`, `council`, `file-pr`, `full-send`, `full-stop`, `leaving-pr-comments`, `modernize`, `sol-loop`, `takeover` (with Tín's customizations preserved via 3-way merge).
- **AI Hero / `mattpocock/skills` (40):** `ask-matt`, `code-review`, `codebase-design`, `diagnosing-bugs`, `domain-modeling`, `grill-me`, `grill-with-docs`, `grilling`, `handoff`, `implement`, `implement-spec`, `improve-codebase-architecture`, `pr`, `prototype`, `research`, `retro`, `tdd`, `teach`, `to-spec`, `to-tickets`, `triage`, `wayfinder`, `wizard`, `writing-for-agents`, and all other active skills.
- **pstack (60 + agents & docs):** `poteto-mode`, `why`, `how`, `blast-radius`, `architect`, `sharpen`, `reframe`, `arena`, `swarm`, `interrogate`, `no-comments`, `unslop`, `technical-writing`, `correct`, `create-verification-skill`, `create-formal-verification-skill`, `benchmark-checklist`, `ketchup`, `show-me-your-work`, `statechart`, all 24 `principle-*` skills, plus `agents/` (`comment-sicko.md`, `poteto-agent.md`) and `docs/`.
  - **Collision resolution:** `mattpocock/skills` keeps `tdd` and `teach`; `pstack`'s bug-fix TDD and explain-code teach are mapped cleanly to `pstack-tdd` and `pstack-teach`.
- **ub-mode (1):** `ub-mode` (with auto-apply coding trigger preserved).

## Install

Clone and run the idempotent installer (supports Claude Code, Codex, and Gemini, and migrates old `tinwritescode/skills` symlinks automatically):

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
./scripts/install.sh
```

Options:

```sh
./scripts/install.sh --dry-run                 # preview symlinks and shadow warnings
./scripts/install.sh --target claude           # install into ~/.claude/skills only
./scripts/install.sh --target all              # install into ~/.claude, ~/.codex, ~/.gemini
```

## Updating Upstream Stacks

Check for upstream changes without modifying files:

```sh
python3 scripts/sync-stacks.py --check
```

Apply clean fast-forwards and 3-way merges (preserving all `touch-grass` customizations):

```sh
python3 scripts/sync-stacks.py --apply
```

Or invoke `/update-stacks` inside your agent session to run the check, apply, resolve any real conflicts, and verify integrity.

## Verification

Run the static integrity check and test suite:

```sh
python3 scripts/check-skills.py
python3 -m unittest scripts/test_touch_grass.py
```

## License & Attribution

MIT License ([LICENSE](LICENSE)). Upstream attributions and licenses are listed in [NOTICE.md](NOTICE.md).
