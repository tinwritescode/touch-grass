![touch-grass](assets/touch-grass-banner.svg)

# touch-grass

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Skills: 120](https://img.shields.io/badge/skills-120-2ea44f.svg)](#complete-skill-catalog)
[![Upstreams: 4](https://img.shields.io/badge/upstream%20stacks-4-6f42c1.svg)](#bundled-upstream-stacks)

**English** · [Tiếng Việt](docs/i18n/README.vi.md) · [简体中文](docs/i18n/README.zh-CN.md) · [日本語](docs/i18n/README.ja.md) · [한국어](docs/i18n/README.ko.md) · [Español](docs/i18n/README.es.md) · [Contribute a translation](docs/i18n/CONTRIBUTING.md)

Curated agent skills built so you can start a coding agent, walk away, and come back to verified pull requests instead of slop.

`touch-grass` brings together 120 skills from four upstream repositories (`tstack`, `pstack`, `mattpocock/skills`, and `ub-mode`), Tín's daily orchestration flows, and a deterministic 3-way merge updater that keeps every upstream stack fresh without overwriting local customizations.

## Quick start

Clone the repository and run the idempotent installer.

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
cd ~/Coding/side/touch-grass
./scripts/install.sh --dry-run
./scripts/install.sh
```

The installer symlinks all 120 skills into `~/.claude/skills` and the bundled subagent definitions into `~/.claude/agents`. It migrates legacy `tinwritescode/skills` symlinks automatically and warns if a standalone `pstack` plugin cache would duplicate skills.

To install across Claude Code, Codex, and Gemini at once:

```sh
./scripts/install.sh --target all
```

Available `--target` values are `claude` (default), `codex`, `gemini`, and `all`. Pass `--force` to replace existing symlinks that point elsewhere. Existing non-symlink directories are never overwritten.

## How the Touch Grass pipeline works

```mermaid
flowchart LR
    A["/understand<br/>Ground, frame, decide"] --> B["ub-mode + /tdd<br/>Minimal verified change"]
    B --> C["Stage 1: Clean<br/>no-comments + unslop"]
    C --> D["Stage 2: code-review<br/>Standards + Spec loop"]
    D --> E["Stage 3: interrogate<br/>Proof-backed break pass"]
    E --> F["Stage 4: council<br/>3-provider panel to 9/10"]
    F --> G["Stage 5: Ship<br/>PR + babysit-pr"]
    G --> H{"Mode"}
    H -->|default| I["full-stop<br/>Open at merge gate"]
    H -->|explicit opt-in| J["full-send<br/>Merge when green"]
```

Most work follows four steps:

1. Run [`/understand`](skills/understand/SKILL.md) when intent, history, boundaries, or blast radius are unclear. It loads only the 1 to 3 sub-skills needed for your actual unknowns.
2. Build with [`ub-mode`](skills/ub-mode/SKILL.md) and [`/tdd`](skills/tdd/SKILL.md) in small verifiable slices.
3. Hand delivery to [`/full-loop`](skills/full-loop/SKILL.md). It cleans comments and prose, loops `code-review` until Standards and Spec are clean, runs `interrogate` to catch executable bugs before review, runs `council` to 9/10, files or updates the PR with before and after proofs, and runs `babysit-pr` until CI and bots finish.
4. Keep PRs and team reviews moving hands-off with [`/babysit-pr`](skills/babysit-pr/SKILL.md), [`/babysit-comments`](skills/babysit-comments/SKILL.md), and [`/pr-review-bot`](skills/pr-review-bot/SKILL.md).

## What to type

Use this table as your daily command cheat sheet.

| Situation | Command to run |
|---|---|
| Not sure which skill fits your task | `/ask-tin I need to refactor auth middleware without breaking mobile clients` |
| Need history, blast radius, boundaries, or sharper scope before coding | `/understand why does billing retry twice and what breaks if I change the window?` |
| Run full `poteto-mode` playbooks (perf, hillclimb, forensics, visual parity, autonomous run) without Opus/Fable | `/touch-grass trace why list scroll janks at 60fps, fix the root cause, and prove the gain` |
| Start an autonomous build and leave the PR ready to merge | `/full-loop add rate-limit headers to /v1/tokens and prove with curl` |
| Start an autonomous build and allow the agent to merge when green | `/full-loop full-send fix the off-by-one pagination bug in listOrders` |
| Faster autonomous run with `sol-loop` review, stopping before merge | `/full-stop update webhook signature verification` |
| Focused iterative code review only, no PR lifecycle | `/sol-loop review my uncommitted diff` |
| Build a ticket test-first with `tdd` and `code-review`, stop at PR | `/implement-stop LIN-412` |
| Attack a risky diff with adversarial models and keep only proven bugs | `/interrogate review this branch before I open the PR` |
| Strip narrating comments and AI-slop prose before PR or RFC | `/no-comments` then `/unslop` and `/technical-writing` |
| Find unanswered teammate comments on your PRs and Linear tickets | `/babysit-comments` |
| Set up automated reviews on teammates' PRs requesting your review | `/pr-review-bot` |
| Turn repeated agent corrections into lint, type, or CI checks | `/correct` |
| Pull upstream updates from `tstack`, `pstack`, `aihero`, and `ub-mode` | `/update-stacks` |

## Core Touch Grass skills

Nine skills are owned directly by `touch-grass` and are never overwritten during upstream syncs.

| Skill | Purpose |
|---|---|
| [`/touch-grass`](skills/touch-grass/SKILL.md) | Tín's `poteto-mode`: full 22 playbooks and 24 engineering principles adapted to avoid expensive Anthropic Opus 5.5 and Fable models, using the Sol 6.2+ `xhigh`, Gemini 4 Neon `xhigh`, frontier, skip ladder. |
| [`/ask-tin`](skills/ask-tin/SKILL.md) | Router over all 120 skills in `touch-grass`. Reads the chosen `SKILL.md` and hands back a ready-to-run prompt. |
| [`/understand`](skills/understand/SKILL.md) | Progressive-disclosure pre-code router over `why`, `how`, `pstack-teach`, `blast-radius`, `reframe`, `sharpen`, `architect`, and `grill-with-docs` or `grilling`. Always executes in strict Ground, Frame, Decide order. |
| [`/full-loop`](skills/full-loop/SKILL.md) | End-to-end delivery pipeline combining `full-stop` or `full-send`, `no-comments`, `unslop`, `technical-writing`, `code-review` (Gemini 4 Neon), `interrogate` (capped at 2 rounds, skipped on non-behavior diffs), `council` (capped at 9/10), and `babysit-pr`. |
| [`/implement-stop`](skills/implement-stop/SKILL.md) | Ticket-driven TDD workflow (`tdd` plus `code-review`) that files and babysits the PR and stops open at the merge gate. |
| [`/pr-review-bot`](skills/pr-review-bot/SKILL.md) | Launchd plus T3 Code poller that reviews teammates' PRs requesting your review and watches CI checks. Includes unit tests in [`scripts/test_pr_review_bot.py`](skills/pr-review-bot/scripts/test_pr_review_bot.py). |
| [`/babysit-comments`](skills/babysit-comments/SKILL.md) | Scans open PRs and linked Linear issues for unanswered teammate comments, then fixes, replies, or asks for your call. |
| [`/sync-agent-rules`](skills/sync-agent-rules/SKILL.md) | Translates `~/.claude/CLAUDE.md` and its linked docs into `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md`. |
| [`/update-stacks`](skills/update-stacks/SKILL.md) | Runs [`scripts/sync-stacks.py`](scripts/sync-stacks.py) to check and 3-way merge updates from all four upstream repositories while preserving local overrides. |

## Model priority ladder

`touch-grass` does not require expensive Anthropic models such as `claude-opus-5-5` or `claude-fable-5-2`. Across [`/sol-loop`](skills/sol-loop/SKILL.md), [`/full-send`](skills/full-send/SKILL.md), and the bundled `pstack` skills (`poteto-mode`, `arena`, `interrogate`, `swarm`, `setup-pstack`, `agents/poteto-agent.md`, and the `poteto-mode` playbooks), subagent and reviewer selection follows one shared priority ladder:

1. **GPT 6.2 Sol at `xhigh`** (or any newer Sol release at `xhigh`).
2. **Gemini 4 Neon at `xhigh`** (or its highest available reasoning effort).
3. **Any other available frontier model** at its highest reasoning effort, preferring a vendor different from the parent session during reviews and cross-judging.
4. **Skip gracefully.** If no candidate model is available or every candidate fails on quota, billing, or auth, skip the optional step or seat and report why instead of blocking the run.

## Bundled upstream stacks

Every skill in the repository lives at `skills/<name>/SKILL.md` and is tracked in [`upstream/manifest.json`](upstream/manifest.json).

| Stack | Upstream repository | Skills | Local handling |
|---|---|---:|---|
| `touch-grass` | This repo | 9 | Owned directly. Never overwritten by upstream syncs. |
| `tstack` | [`t3dotgg/tstack`](https://github.com/t3dotgg/tstack) | 10 | Local overrides preserved on `sol-loop`, `full-send`, `council`, and `leaving-pr-comments`. |
| `aihero` | [`mattpocock/skills`](https://github.com/mattpocock/skills) | 40 | All active skills from `engineering`, `productivity`, `misc`, and `in-progress`. Deprecated skills excluded. |
| `pstack` | [`cursor/plugins`](https://github.com/cursor/plugins) (`harness/pstack/claude-code`) | 60 | Bundles `agents/` and `docs/`. Model defaults adapted to the `touch-grass` ladder. Collisions renamed automatically: `tdd` becomes `pstack-tdd`, `teach` becomes `pstack-teach`. |
| `ub-mode` | [`unclebob/ub-mode`](https://github.com/unclebob/ub-mode) | 1 | Local auto-apply trigger override preserved. |

Total: **120 skills**, 2 subagents (`agents/comment-sicko.md`, `agents/poteto-agent.md`), and the Claude Code adapter (`docs/harness/claude-code.md`).

### Collision resolution

Both `mattpocock/skills` and `pstack` ship skills named `tdd` and `teach`. `touch-grass` keeps both versions without losing either:

- `skills/tdd` and `skills/teach` come from `mattpocock/skills` because `implement`, `implement-spec`, `implement-stop`, and `ask-matt` depend on them directly.
- `pstack`'s regression-test bug-fix TDD and explain-code teach live at [`skills/pstack-tdd`](skills/pstack-tdd/SKILL.md) and [`skills/pstack-teach`](skills/pstack-teach/SKILL.md). [`scripts/sync-stacks.py`](scripts/sync-stacks.py) reapplies the frontmatter rename deterministically on every upstream update.

## Keeping upstream stacks up to date

Never copy upstream files over this repository by hand. Use [`scripts/sync-stacks.py`](scripts/sync-stacks.py) or invoke [`/update-stacks`](skills/update-stacks/SKILL.md).

Check what changed upstream without touching any local file:

```sh
python3 scripts/sync-stacks.py --check
python3 scripts/sync-stacks.py --check --stack pstack
```

Apply clean updates and 3-way merges:

```sh
python3 scripts/sync-stacks.py --apply
```

How 3-way merge protects `touch-grass` customizations:

1. Every vendored file has its `source_path` and `base_sha256` recorded in [`upstream/manifest.json`](upstream/manifest.json).
2. The 18 files with intentional `touch-grass` overrides also keep their exact upstream base snapshot in `upstream/bases/`.
3. If only upstream changed a file, `sync-stacks.py` fast-forwards it.
4. If only `touch-grass` changed a file, `sync-stacks.py` leaves it untouched.
5. If both sides changed a file, `sync-stacks.py` runs `git merge-file` against the recorded base. Clean merges apply automatically and refresh the base snapshot. Overlapping edits leave standard conflict markers and hold `base_commit` until you resolve them.

## Verification

Run the static integrity checker and automated test suites from the repository root.

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
python3 -m unittest -v skills/pr-review-bot/scripts/test_pr_review_bot.py
```

What these checks enforce:

- [`scripts/check-skills.py`](scripts/check-skills.py) verifies that all 120 skills have valid YAML frontmatter matching their folder name, unique names, zero broken relative markdown links, valid `.claude-plugin/plugin.json`, zero unresolved conflict markers, 100% manifest coverage, and existing base snapshots for every `local_override`.
- [`scripts/test_touch_grass.py`](scripts/test_touch_grass.py) proves defect detection in `check-skills.py`, tests 3-way merge round-trips (fast-forward, clean merge, overlapping conflict safety, collision rename preservation, and owned-skill protection), and runs clean-room and migration install tests in a temporary `$HOME`.
- [`skills/pr-review-bot/scripts/test_pr_review_bot.py`](skills/pr-review-bot/scripts/test_pr_review_bot.py) verifies quiet periods, daily caps, Sol comment requests, and retry logic for `pr-review-bot`.

## Repository layout

```text
touch-grass/
├── .claude-plugin/plugin.json   # Claude Code plugin manifest
├── agents/                      # Bundled subagents (comment-sicko.md, poteto-agent.md)
├── docs/                        # Claude Code adapter, pstack guides, and README translations (docs/i18n/)
├── scripts/
│   ├── install.sh               # Idempotent symlink installer and migrator
│   ├── sync-stacks.py           # 3-way merge upstream updater
│   ├── check-skills.py          # Static integrity validator
│   └── test_touch_grass.py      # Automated test suite
├── skills/                      # All 120 skills in uniform skills/<name>/SKILL.md layout
├── upstream/
│   ├── manifest.json            # Pinned SHAs, renames, and per-file SHA-256 provenance
│   └── bases/                   # Upstream base snapshots for locally overridden files only
├── LICENSE                      # MIT license
└── NOTICE.md                    # Upstream attributions and licenses
```

## Complete skill catalog

<details>
<summary>touch-grass custom (9 skills)</summary>

[`ask-tin`](skills/ask-tin/SKILL.md), [`babysit-comments`](skills/babysit-comments/SKILL.md), [`full-loop`](skills/full-loop/SKILL.md), [`implement-stop`](skills/implement-stop/SKILL.md), [`pr-review-bot`](skills/pr-review-bot/SKILL.md), [`sync-agent-rules`](skills/sync-agent-rules/SKILL.md), [`touch-grass`](skills/touch-grass/SKILL.md), [`understand`](skills/understand/SKILL.md), [`update-stacks`](skills/update-stacks/SKILL.md).

</details>

<details>
<summary>tstack (10 skills)</summary>

[`babysit-pr`](skills/babysit-pr/SKILL.md), [`catch-up`](skills/catch-up/SKILL.md), [`council`](skills/council/SKILL.md), [`file-pr`](skills/file-pr/SKILL.md), [`full-send`](skills/full-send/SKILL.md), [`full-stop`](skills/full-stop/SKILL.md), [`leaving-pr-comments`](skills/leaving-pr-comments/SKILL.md), [`modernize`](skills/modernize/SKILL.md), [`sol-loop`](skills/sol-loop/SKILL.md), [`takeover`](skills/takeover/SKILL.md).

</details>

<details>
<summary>AI Hero / mattpocock/skills (40 skills)</summary>

[`ask-matt`](skills/ask-matt/SKILL.md), [`chief-of-staff`](skills/chief-of-staff/SKILL.md), [`claude-handoff`](skills/claude-handoff/SKILL.md), [`code-review`](skills/code-review/SKILL.md), [`codebase-design`](skills/codebase-design/SKILL.md), [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md), [`domain-modeling`](skills/domain-modeling/SKILL.md), [`git-guardrails-claude-code`](skills/git-guardrails-claude-code/SKILL.md), [`grill-me`](skills/grill-me/SKILL.md), [`grill-with-docs`](skills/grill-with-docs/SKILL.md), [`grilling`](skills/grilling/SKILL.md), [`handoff`](skills/handoff/SKILL.md), [`implement`](skills/implement/SKILL.md), [`implement-spec`](skills/implement-spec/SKILL.md), [`improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md), [`loop-me`](skills/loop-me/SKILL.md), [`migrate-to-shoehorn`](skills/migrate-to-shoehorn/SKILL.md), [`perfect-docs`](skills/perfect-docs/SKILL.md), [`pr`](skills/pr/SKILL.md), [`prototype`](skills/prototype/SKILL.md), [`research`](skills/research/SKILL.md), [`retro`](skills/retro/SKILL.md), [`scaffold-exercises`](skills/scaffold-exercises/SKILL.md), [`setup-matt-pocock-skills`](skills/setup-matt-pocock-skills/SKILL.md), [`setup-pre-commit`](skills/setup-pre-commit/SKILL.md), [`setup-ts-deep-modules`](skills/setup-ts-deep-modules/SKILL.md), [`software-factory`](skills/software-factory/SKILL.md), [`tdd`](skills/tdd/SKILL.md), [`teach`](skills/teach/SKILL.md), [`to-questionnaire`](skills/to-questionnaire/SKILL.md), [`to-spec`](skills/to-spec/SKILL.md), [`to-tickets`](skills/to-tickets/SKILL.md), [`triage`](skills/triage/SKILL.md), [`wait-what`](skills/wait-what/SKILL.md), [`wayfinder`](skills/wayfinder/SKILL.md), [`wizard`](skills/wizard/SKILL.md), [`writing-beats`](skills/writing-beats/SKILL.md), [`writing-for-agents`](skills/writing-for-agents/SKILL.md), [`writing-fragments`](skills/writing-fragments/SKILL.md), [`writing-shape`](skills/writing-shape/SKILL.md).

</details>

<details>
<summary>pstack (60 skills: 36 workflow skills + 24 principles)</summary>

Workflow skills: [`architect`](skills/architect/SKILL.md), [`arena`](skills/arena/SKILL.md), [`automate-me`](skills/automate-me/SKILL.md), [`benchmark-checklist`](skills/benchmark-checklist/SKILL.md), [`blast-radius`](skills/blast-radius/SKILL.md), [`bro`](skills/bro/SKILL.md), [`correct`](skills/correct/SKILL.md), [`create-formal-verification-skill`](skills/create-formal-verification-skill/SKILL.md), [`create-verification-skill`](skills/create-verification-skill/SKILL.md), [`figure-it-out`](skills/figure-it-out/SKILL.md), [`how`](skills/how/SKILL.md), [`in-your-own-words`](skills/in-your-own-words/SKILL.md), [`interrogate`](skills/interrogate/SKILL.md), [`ketchup`](skills/ketchup/SKILL.md), [`ketchup-video`](skills/ketchup-video/SKILL.md), [`maintain-formal-verification-skill`](skills/maintain-formal-verification-skill/SKILL.md), [`maintain-verification-skill`](skills/maintain-verification-skill/SKILL.md), [`make-bot-ui`](skills/make-bot-ui/SKILL.md), [`no-comments`](skills/no-comments/SKILL.md), [`no-prose`](skills/no-prose/SKILL.md), [`poteto-help`](skills/poteto-help/SKILL.md), [`poteto-mode`](skills/poteto-mode/SKILL.md), [`pstack-tdd`](skills/pstack-tdd/SKILL.md), [`pstack-teach`](skills/pstack-teach/SKILL.md), [`recall`](skills/recall/SKILL.md), [`reflect`](skills/reflect/SKILL.md), [`reframe`](skills/reframe/SKILL.md), [`setup-pstack`](skills/setup-pstack/SKILL.md), [`sharpen`](skills/sharpen/SKILL.md), [`show-me-your-work`](skills/show-me-your-work/SKILL.md), [`statechart`](skills/statechart/SKILL.md), [`swarm`](skills/swarm/SKILL.md), [`technical-writing`](skills/technical-writing/SKILL.md), [`typescript-best-practices`](skills/typescript-best-practices/SKILL.md), [`unslop`](skills/unslop/SKILL.md), [`why`](skills/why/SKILL.md).

Principles: [`principle-attack-the-premise`](skills/principle-attack-the-premise/SKILL.md), [`principle-boundary-discipline`](skills/principle-boundary-discipline/SKILL.md), [`principle-build-the-lever`](skills/principle-build-the-lever/SKILL.md), [`principle-encode-lessons-in-structure`](skills/principle-encode-lessons-in-structure/SKILL.md), [`principle-exhaust-the-design-space`](skills/principle-exhaust-the-design-space/SKILL.md), [`principle-experience-first`](skills/principle-experience-first/SKILL.md), [`principle-explain-the-number`](skills/principle-explain-the-number/SKILL.md), [`principle-fix-root-causes`](skills/principle-fix-root-causes/SKILL.md), [`principle-foundational-thinking`](skills/principle-foundational-thinking/SKILL.md), [`principle-guard-the-context-window`](skills/principle-guard-the-context-window/SKILL.md), [`principle-laziness-protocol`](skills/principle-laziness-protocol/SKILL.md), [`principle-make-operations-idempotent`](skills/principle-make-operations-idempotent/SKILL.md), [`principle-migrate-callers-then-delete-legacy-apis`](skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md), [`principle-minimize-reader-load`](skills/principle-minimize-reader-load/SKILL.md), [`principle-model-the-domain`](skills/principle-model-the-domain/SKILL.md), [`principle-never-block-on-the-human`](skills/principle-never-block-on-the-human/SKILL.md), [`principle-outcome-oriented-execution`](skills/principle-outcome-oriented-execution/SKILL.md), [`principle-prove-it-works`](skills/principle-prove-it-works/SKILL.md), [`principle-redesign-from-first-principles`](skills/principle-redesign-from-first-principles/SKILL.md), [`principle-separate-before-serializing-shared-state`](skills/principle-separate-before-serializing-shared-state/SKILL.md), [`principle-sequence-verifiable-units`](skills/principle-sequence-verifiable-units/SKILL.md), [`principle-subtract-before-you-add`](skills/principle-subtract-before-you-add/SKILL.md), [`principle-test-behavior-not-implementation`](skills/principle-test-behavior-not-implementation/SKILL.md), [`principle-type-system-discipline`](skills/principle-type-system-discipline/SKILL.md).

</details>

<details>
<summary>ub-mode (1 skill)</summary>

[`ub-mode`](skills/ub-mode/SKILL.md).

</details>

## License and credits

Released under the [MIT License](LICENSE). Full upstream attributions and licenses are documented in [NOTICE.md](NOTICE.md).
