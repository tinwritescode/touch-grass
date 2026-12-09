<p align="center">
  <img src="assets/touch-grass-banner.svg" alt="touch-grass: Launch the agent. Leave the desk. Come back to green PRs." width="100%" />
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square" alt="License: MIT" /></a>
  <a href="#complete-skill-catalog"><img src="https://img.shields.io/badge/skills-121-2ea44f.svg?style=flat-square" alt="Skills: 121" /></a>
  <a href="#bundled-upstream-stacks"><img src="https://img.shields.io/badge/upstream%20stacks-4-6f42c1.svg?style=flat-square" alt="Upstreams: 4" /></a>
  <a href="#model-priority-ladder"><img src="https://img.shields.io/badge/Opus%20tax-%240-eab308.svg?style=flat-square" alt="Opus tax: $0" /></a>
  <a href="#meanwhile-back-at-your-desk"><img src="https://img.shields.io/badge/slop%20tolerance-0%25-ef4444.svg?style=flat-square" alt="Slop tolerance: 0%" /></a>
</p>

<p align="center">
  <strong>121 curated agent skills built so you can launch a coding agent, walk outside, and come back to verified pull requests instead of 400 lines of hallucinated comments.</strong>
</p>

<p align="center">
  <a href="#plant-the-lawn-in-30-seconds">Quick start</a> ·
  <a href="#how-much-grass-can-you-actually-touch">Grass index</a> ·
  <a href="#meanwhile-back-at-your-desk">The pipeline</a> ·
  <a href="#what-to-type">What to type</a> ·
  <a href="#complete-skill-catalog">All 121 skills</a>
</p>

---

You have two ways to spend your afternoon:

1. Hover over a terminal for two hours watching an agent narrate its own `if` statements, argue with a linter, and open a PR titled *"Seamlessly enhance holistic auth architecture"*.
2. Type `/full-loop`, put on shoes, go touch actual chlorophyll, and come back to a branch that survived TDD, `comment-sicko`, `/unslop`, `code-review`, an adversarial `/interrogate` beatdown, a 3-model `/council`, and CI.

`touch-grass` bundles **121 skills** from four upstream stacks (`tstack`, `pstack`, `mattpocock/skills`, and `ub-mode`), Tín's daily orchestration flows, and a deterministic 3-way merge updater so upstream improvements roll in without mowing down local customizations.

## How much grass can you actually touch?

Pick your command based on how far you plan to walk from your keyboard.

| Grass tier | Time away | Command | What happens while you are gone |
|---|---|---|---|
| **Patio** | 2 min | `/ask-tin` or `/understand` | Routes you to the right skill or maps history, boundaries, and blast radius before a single line gets edited. |
| **Coffee run** | 15 min | `/sol-loop` or `/interrogate` | Beats up your diff iteratively or unleashes adversarial reviewers that only keep bugs they can actually prove. |
| **Park loop** | 45 min | `/full-loop`, `/implement-stop`, or `/touch-grass` | Builds test-first, strips slop, runs code review, interrogation, and 3-provider council to 9/10, opens the PR, babysits CI, and politely stops at the merge button. |
| **Forgot your laptop password** | 2+ hours | `/full-loop full-send` | Explicit opt-in. Does the entire park loop and merges the PR once CI and bots go green. Sunscreen strongly advised. |
| **Zero-guilt inbox** | All day | `/babysit-pr`, `/babysit-comments`, `/pr-review-bot` | Watches CI, catches unanswered teammate comments on PRs and Linear tickets, and runs automated reviews on incoming review requests. |

## Plant the lawn in 30 seconds

Clone the repo and run the idempotent installer. Dry-run first if you have trust issues (healthy habit).

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
cd ~/Coding/side/touch-grass
./scripts/install.sh --dry-run
./scripts/install.sh
```

What `install.sh` does:

- Symlinks all **121 skills** into `~/.claude/skills` and the bundled subagents into `~/.claude/agents`.
- Migrates legacy `tinwritescode/skills` symlinks automatically.
- Warns if a standalone `pstack` plugin cache would create duplicate skills.
- Never overwrites existing non-symlink directories (polite lawn care).

Want Claude Code, Codex, and Gemini wired up in one shot?

```sh
./scripts/install.sh --target all
```

Supported `--target` values: `claude` (default), `codex`, `gemini`, and `all`. Add `--force` to replace existing symlinks that point somewhere else.

## Meanwhile, back at your desk

Here is the pipeline your agent gets dragged through while you pretend Slack does not exist.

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

### Split-screen view

| Stage | What you are doing outside | What your agent is surviving inside |
|---|---|---|
| **Prep** | Tying your shoes | [`/understand`](skills/understand/SKILL.md) loads only the 1 to 3 sub-skills needed for your actual unknowns (`why`, `how`, `blast-radius`, `architect`, `grilling`). |
| **Build** | Stepping into daylight | [`ub-mode`](skills/ub-mode/SKILL.md) and [`/tdd`](skills/tdd/SKILL.md) build the smallest verifiable slice, test-first. |
| **Stage 1: Clean** | Petting a stranger's dog | [`/no-comments`](skills/no-comments/SKILL.md) sends `comment-sicko` after `// increment i`, while [`/unslop`](skills/unslop/SKILL.md) and [`/technical-writing`](skills/technical-writing/SKILL.md) delete every "crucial" and "delve" on sight. |
| **Stage 2: Review** | Ordering an iced coffee | [`/code-review`](skills/code-review/SKILL.md) loops on Standards and Spec until there are zero nits left. |
| **Stage 3: Interrogate** | Sitting on a park bench | [`/interrogate`](skills/interrogate/SKILL.md) tries to break your branch. Opinions without an executable repro get tossed out. |
| **Stage 4: Council** | Staring at a cloud shaped like a DAG | [`/council`](skills/council/SKILL.md) puts the diff in front of a 3-provider panel until it scores 9/10. |
| **Stage 5: Ship** | Walking home refreshed | [`/full-loop`](skills/full-loop/SKILL.md) files or updates the PR with before/after proofs and hands it to [`/babysit-pr`](skills/babysit-pr/SKILL.md) until CI and bots finish. |

## What to type

Bookmark this cheat sheet. Paste the right spell and walk away.

| Your exact predicament | Paste this |
|---|---|
| "There are 120 skills in here and I am not reading all that" | `/ask-tin I need to refactor auth middleware without breaking mobile clients` |
| "Nobody remembers why this billing code retries twice and I am scared to touch it" | `/understand why does billing retry twice and what breaks if I change the window?` |
| "I want full `poteto-mode` rigor (perf, hillclimb, forensics, visual parity) without paying Opus/Fable prices" | `/touch-grass trace why list scroll janks at 60fps, fix the root cause, and prove the gain` |
| "Build this end-to-end and leave a spotless PR waiting for my click" | `/full-loop add rate-limit headers to /v1/tokens and prove with curl` |
| "Build this, pass every gate, and merge it yourself because I am at the beach" | `/full-loop full-send fix the off-by-one pagination bug in listOrders` |
| "Same autonomous vibe, faster review loop with `sol-loop`, stop before merge" | `/full-stop update webhook signature verification` |
| "Just roast my uncommitted diff until it is clean, no PR" | `/sol-loop review my uncommitted diff` |
| "Turn a Linear ticket into a TDD-verified PR and hold at the merge gate" | `/implement-stop LIN-412` |
| "This diff feels cursed, unleash adversarial models and only show me proven bugs" | `/interrogate review this branch before I open the PR` |
| "This PR reads like a LinkedIn post written by a toaster" | `/no-comments` then `/unslop` and `/technical-writing` |
| "Teammates commented on my PRs and Linear tickets and I lost track of half of them" | `/babysit-comments` |
| "Review teammates' PRs requesting my review automatically while I focus" | `/pr-review-bot` |
| "I have told the agent the same thing four times this week" | `/correct` |
| "Pull fresh updates from `tstack`, `pstack`, `aihero`, and `ub-mode`" | `/update-stacks` |

## Grown in-house, never mowed over

Ten skills are owned directly by `touch-grass`. Upstream syncs will never overwrite them.

| Skill | What it actually does |
|---|---|
| [`/touch-grass`](skills/touch-grass/SKILL.md) | Tín's `poteto-mode`: all 22 playbooks and 24 engineering principles, rewired away from expensive Anthropic Opus 5.5 and Fable models onto the Sol 6.2+ `xhigh` -> Gemini 4 Neon `xhigh` -> frontier -> skip ladder. |
| [`/ask-tin`](skills/ask-tin/SKILL.md) | The librarian over all 120 skills. Picks the right skill, reads its `SKILL.md`, and hands you a ready-to-run prompt. |
| [`/understand`](skills/understand/SKILL.md) | Progressive-disclosure pre-code router over `why`, `how`, `pstack-teach`, `blast-radius`, `reframe`, `sharpen`, `architect`, and `grill-with-docs` or `grilling`. Strictly executes in **Ground -> Frame -> Decide** order. |
| [`/full-loop`](skills/full-loop/SKILL.md) | The big red button: chains `full-stop` or `full-send`, `no-comments`, `unslop`, `technical-writing`, `code-review` (Gemini 4 Neon), `interrogate` (capped at 2 rounds, skipped on non-behavior diffs), `council` (capped at 9/10), and `babysit-pr`. |
| [`/implement-stop`](skills/implement-stop/SKILL.md) | Ticket-driven TDD flow (`tdd` + `code-review`) that files and babysits the PR and stops open at the merge gate. |
| [`/pr-review-bot`](skills/pr-review-bot/SKILL.md) | Launchd + T3 Code poller that reviews teammates' PRs requesting your review using `/review-panel` and watches CI checks. Ships with unit tests in [`scripts/test_pr_review_bot.py`](skills/pr-review-bot/scripts/test_pr_review_bot.py). |
| [`/review-panel`](skills/review-panel/SKILL.md) | Combined 3-agent review (GPT 6.2 Sol, Gemini 4 Neon, Claude Opus 5.5) running Matt Pocock's two-axis `code-review` followed by adversarial `interrogate` inside 3 subagents total. |
| [`/babysit-comments`](skills/babysit-comments/SKILL.md) | Sweeps open PRs and linked Linear issues for unanswered teammate comments, then fixes, replies, or asks for your call. |
| [`/sync-agent-rules`](skills/sync-agent-rules/SKILL.md) | Mirrors `~/.claude/CLAUDE.md` and its linked docs into `~/.codex/AGENTS.md` and `~/.gemini/GEMINI.md` so you stop maintaining three copies of your own rules. |
| [`/update-stacks`](skills/update-stacks/SKILL.md) | Runs [`scripts/sync-stacks.py`](scripts/sync-stacks.py) to check and 3-way merge updates from all four upstream repos while keeping local overrides intact. |

## Model priority ladder

> **a.k.a. The "My API Bill Shouldn't Rival My Rent" Ladder**

`touch-grass` does not require expensive Anthropic models like `claude-opus-5-5` or `claude-fable-5-2`. Across [`/sol-loop`](skills/sol-loop/SKILL.md), [`/full-send`](skills/full-send/SKILL.md), and the bundled `pstack` skills (`poteto-mode`, `arena`, `interrogate`, `swarm`, `setup-pstack`, `agents/poteto-agent.md`, and the `poteto-mode` playbooks), subagent and reviewer selection climbs down one shared ladder:

1. **GPT 6.2 Sol at `xhigh`** (or any newer Sol release at `xhigh`).
2. **Gemini 4 Neon at `xhigh`** (or its highest available reasoning effort).
3. **Any other available frontier model** at its highest reasoning effort, preferring a different vendor from the parent session during reviews and cross-judging so models cannot grade their own homework.
4. **Skip gracefully.** If every seat is unavailable or hits quota, billing, or auth limits, skip the optional seat and report why instead of freezing the whole run while you are out enjoying sunlight.

## Bundled upstream stacks

Four stacks walk into a repo. Every skill lives at `skills/<name>/SKILL.md` with exact commit and SHA-256 provenance tracked in [`upstream/manifest.json`](upstream/manifest.json).

| Stack | Upstream repository | Skills | How `touch-grass` handles it |
|---|---|---:|---|
| `touch-grass` | This repo | 10 | Owned directly. Never touched by upstream syncs. |
| `tstack` | [`t3dotgg/tstack`](https://github.com/t3dotgg/tstack) | 10 | Local overrides preserved on `sol-loop`, `full-send`, `council`, and `leaving-pr-comments`. |
| `aihero` | [`mattpocock/skills`](https://github.com/mattpocock/skills) | 40 | All active skills from `engineering`, `productivity`, `misc`, and `in-progress`. Deprecated skills excluded. |
| `pstack` | [`cursor/plugins`](https://github.com/cursor/plugins) (`harness/pstack/claude-code`) | 60 | Bundles `agents/` and `docs/`. Model defaults adapted to the `touch-grass` ladder. Name collisions auto-renamed (`tdd` -> `pstack-tdd`, `teach` -> `pstack-teach`). |
| `ub-mode` | [`unclebob/ub-mode`](https://github.com/unclebob/ub-mode) | 1 | Local auto-apply trigger override preserved. |

Grand total: **121 skills**, **2 subagents** (`agents/comment-sicko.md`, `agents/poteto-agent.md`), and the **Claude Code adapter** (`docs/harness/claude-code.md`).

### Name collisions: there can be two

Both `mattpocock/skills` and `pstack` ship skills named `tdd` and `teach`. Instead of making them fight in a cage match, `touch-grass` keeps both:

- `skills/tdd` and `skills/teach` belong to `mattpocock/skills` because `implement`, `implement-spec`, `implement-stop`, and `ask-matt` call them directly.
- `pstack`'s regression-test bug-fix TDD and explain-code teach live at [`skills/pstack-tdd`](skills/pstack-tdd/SKILL.md) and [`skills/pstack-teach`](skills/pstack-teach/SKILL.md). [`scripts/sync-stacks.py`](scripts/sync-stacks.py) reapplies the frontmatter rename deterministically on every sync.

## Keeping upstream stacks fresh

Friends do not let friends copy-paste upstream skill files by hand. Use [`scripts/sync-stacks.py`](scripts/sync-stacks.py) or run [`/update-stacks`](skills/update-stacks/SKILL.md).

Peek at what changed upstream without touching disk:

```sh
python3 scripts/sync-stacks.py --check
python3 scripts/sync-stacks.py --check --stack pstack
```

Apply clean updates and automatic 3-way merges:

```sh
python3 scripts/sync-stacks.py --apply
```

<details>
<summary>How 3-way merge protects all 18 local overrides (nerd details)</summary>

1. Every vendored file has its `source_path` and `base_sha256` pinned in [`upstream/manifest.json`](upstream/manifest.json).
2. The 18 files with intentional `touch-grass` overrides keep their exact upstream base snapshot in `upstream/bases/`.
3. **Only upstream changed:** `sync-stacks.py` fast-forwards cleanly.
4. **Only `touch-grass` changed:** `sync-stacks.py` leaves your edit alone.
5. **Both sides changed:** `sync-stacks.py` runs `git merge-file` against the recorded base. Clean merges apply and refresh the base snapshot; overlapping edits leave standard conflict markers and hold `base_commit` until you resolve them.

</details>

## Trust, then check the receipts

Before bragging about your pristine skill suite, run the integrity checker and test suites from the repo root:

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
python3 -m unittest -v skills/pr-review-bot/scripts/test_pr_review_bot.py
```

What those checks catch before you embarrass yourself:

- [`scripts/check-skills.py`](scripts/check-skills.py) checks all 121 skills for valid YAML frontmatter matching folder names, unique names, zero broken relative markdown links, valid `.claude-plugin/plugin.json`, zero stray git conflict markers, 100% manifest coverage, and base snapshots for every `local_override`.
- [`scripts/test_touch_grass.py`](scripts/test_touch_grass.py) proves `check-skills.py` actually catches defects, tests 3-way merge round-trips (fast-forward, clean merge, conflict safety, collision rename preservation, owned-skill protection), and runs clean-room and migration installs in a temporary `$HOME`.
- [`skills/pr-review-bot/scripts/test_pr_review_bot.py`](skills/pr-review-bot/scripts/test_pr_review_bot.py) tests quiet periods, daily caps, Sol comment requests, and retry logic for `pr-review-bot`.

## Repository layout

```text
touch-grass/
├── .claude-plugin/plugin.json   # Claude Code plugin manifest
├── agents/                      # Bundled subagents (comment-sicko.md, poteto-agent.md)
├── assets/                      # README hero banner (touch-grass-banner.svg)
├── docs/                        # Claude Code adapter and pstack reference guides
├── scripts/
│   ├── install.sh               # Idempotent symlink installer and migrator
│   ├── sync-stacks.py           # 3-way merge upstream updater
│   ├── check-skills.py          # Static integrity validator
│   └── test_touch_grass.py      # Automated test suite
├── skills/                      # All 121 skills in uniform skills/<name>/SKILL.md layout
├── upstream/
│   ├── manifest.json            # Pinned SHAs, renames, and per-file SHA-256 provenance
│   └── bases/                   # Upstream base snapshots for locally overridden files only
├── LICENSE                      # MIT license
└── NOTICE.md                    # Upstream attributions and licenses
```

## Complete skill catalog

All 121 skills, neatly folded so your scroll wheel survives.

<details>
<summary><strong>touch-grass custom</strong> (10 skills)</summary>

[`ask-tin`](skills/ask-tin/SKILL.md), [`babysit-comments`](skills/babysit-comments/SKILL.md), [`full-loop`](skills/full-loop/SKILL.md), [`implement-stop`](skills/implement-stop/SKILL.md), [`pr-review-bot`](skills/pr-review-bot/SKILL.md), [`review-panel`](skills/review-panel/SKILL.md), [`sync-agent-rules`](skills/sync-agent-rules/SKILL.md), [`touch-grass`](skills/touch-grass/SKILL.md), [`understand`](skills/understand/SKILL.md), [`update-stacks`](skills/update-stacks/SKILL.md).

</details>

<details>
<summary><strong>tstack</strong> (10 skills)</summary>

[`babysit-pr`](skills/babysit-pr/SKILL.md), [`catch-up`](skills/catch-up/SKILL.md), [`council`](skills/council/SKILL.md), [`file-pr`](skills/file-pr/SKILL.md), [`full-send`](skills/full-send/SKILL.md), [`full-stop`](skills/full-stop/SKILL.md), [`leaving-pr-comments`](skills/leaving-pr-comments/SKILL.md), [`modernize`](skills/modernize/SKILL.md), [`sol-loop`](skills/sol-loop/SKILL.md), [`takeover`](skills/takeover/SKILL.md).

</details>

<details>
<summary><strong>AI Hero / mattpocock/skills</strong> (40 skills)</summary>

[`ask-matt`](skills/ask-matt/SKILL.md), [`chief-of-staff`](skills/chief-of-staff/SKILL.md), [`claude-handoff`](skills/claude-handoff/SKILL.md), [`code-review`](skills/code-review/SKILL.md), [`codebase-design`](skills/codebase-design/SKILL.md), [`diagnosing-bugs`](skills/diagnosing-bugs/SKILL.md), [`domain-modeling`](skills/domain-modeling/SKILL.md), [`git-guardrails-claude-code`](skills/git-guardrails-claude-code/SKILL.md), [`grill-me`](skills/grill-me/SKILL.md), [`grill-with-docs`](skills/grill-with-docs/SKILL.md), [`grilling`](skills/grilling/SKILL.md), [`handoff`](skills/handoff/SKILL.md), [`implement`](skills/implement/SKILL.md), [`implement-spec`](skills/implement-spec/SKILL.md), [`improve-codebase-architecture`](skills/improve-codebase-architecture/SKILL.md), [`loop-me`](skills/loop-me/SKILL.md), [`migrate-to-shoehorn`](skills/migrate-to-shoehorn/SKILL.md), [`perfect-docs`](skills/perfect-docs/SKILL.md), [`pr`](skills/pr/SKILL.md), [`prototype`](skills/prototype/SKILL.md), [`research`](skills/research/SKILL.md), [`retro`](skills/retro/SKILL.md), [`scaffold-exercises`](skills/scaffold-exercises/SKILL.md), [`setup-matt-pocock-skills`](skills/setup-matt-pocock-skills/SKILL.md), [`setup-pre-commit`](skills/setup-pre-commit/SKILL.md), [`setup-ts-deep-modules`](skills/setup-ts-deep-modules/SKILL.md), [`software-factory`](skills/software-factory/SKILL.md), [`tdd`](skills/tdd/SKILL.md), [`teach`](skills/teach/SKILL.md), [`to-questionnaire`](skills/to-questionnaire/SKILL.md), [`to-spec`](skills/to-spec/SKILL.md), [`to-tickets`](skills/to-tickets/SKILL.md), [`triage`](skills/triage/SKILL.md), [`wait-what`](skills/wait-what/SKILL.md), [`wayfinder`](skills/wayfinder/SKILL.md), [`wizard`](skills/wizard/SKILL.md), [`writing-beats`](skills/writing-beats/SKILL.md), [`writing-for-agents`](skills/writing-for-agents/SKILL.md), [`writing-fragments`](skills/writing-fragments/SKILL.md), [`writing-shape`](skills/writing-shape/SKILL.md).

</details>

<details>
<summary><strong>pstack</strong> (60 skills: 36 workflow skills + 24 principles)</summary>

**Workflow skills:** [`architect`](skills/architect/SKILL.md), [`arena`](skills/arena/SKILL.md), [`automate-me`](skills/automate-me/SKILL.md), [`benchmark-checklist`](skills/benchmark-checklist/SKILL.md), [`blast-radius`](skills/blast-radius/SKILL.md), [`bro`](skills/bro/SKILL.md), [`correct`](skills/correct/SKILL.md), [`create-formal-verification-skill`](skills/create-formal-verification-skill/SKILL.md), [`create-verification-skill`](skills/create-verification-skill/SKILL.md), [`figure-it-out`](skills/figure-it-out/SKILL.md), [`how`](skills/how/SKILL.md), [`in-your-own-words`](skills/in-your-own-words/SKILL.md), [`interrogate`](skills/interrogate/SKILL.md), [`ketchup`](skills/ketchup/SKILL.md), [`ketchup-video`](skills/ketchup-video/SKILL.md), [`maintain-formal-verification-skill`](skills/maintain-formal-verification-skill/SKILL.md), [`maintain-verification-skill`](skills/maintain-verification-skill/SKILL.md), [`make-bot-ui`](skills/make-bot-ui/SKILL.md), [`no-comments`](skills/no-comments/SKILL.md), [`no-prose`](skills/no-prose/SKILL.md), [`poteto-help`](skills/poteto-help/SKILL.md), [`poteto-mode`](skills/poteto-mode/SKILL.md), [`pstack-tdd`](skills/pstack-tdd/SKILL.md), [`pstack-teach`](skills/pstack-teach/SKILL.md), [`recall`](skills/recall/SKILL.md), [`reflect`](skills/reflect/SKILL.md), [`reframe`](skills/reframe/SKILL.md), [`setup-pstack`](skills/setup-pstack/SKILL.md), [`sharpen`](skills/sharpen/SKILL.md), [`show-me-your-work`](skills/show-me-your-work/SKILL.md), [`statechart`](skills/statechart/SKILL.md), [`swarm`](skills/swarm/SKILL.md), [`technical-writing`](skills/technical-writing/SKILL.md), [`typescript-best-practices`](skills/typescript-best-practices/SKILL.md), [`unslop`](skills/unslop/SKILL.md), [`why`](skills/why/SKILL.md).

**Principles:** [`principle-attack-the-premise`](skills/principle-attack-the-premise/SKILL.md), [`principle-boundary-discipline`](skills/principle-boundary-discipline/SKILL.md), [`principle-build-the-lever`](skills/principle-build-the-lever/SKILL.md), [`principle-encode-lessons-in-structure`](skills/principle-encode-lessons-in-structure/SKILL.md), [`principle-exhaust-the-design-space`](skills/principle-exhaust-the-design-space/SKILL.md), [`principle-experience-first`](skills/principle-experience-first/SKILL.md), [`principle-explain-the-number`](skills/principle-explain-the-number/SKILL.md), [`principle-fix-root-causes`](skills/principle-fix-root-causes/SKILL.md), [`principle-foundational-thinking`](skills/principle-foundational-thinking/SKILL.md), [`principle-guard-the-context-window`](skills/principle-guard-the-context-window/SKILL.md), [`principle-laziness-protocol`](skills/principle-laziness-protocol/SKILL.md), [`principle-make-operations-idempotent`](skills/principle-make-operations-idempotent/SKILL.md), [`principle-migrate-callers-then-delete-legacy-apis`](skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md), [`principle-minimize-reader-load`](skills/principle-minimize-reader-load/SKILL.md), [`principle-model-the-domain`](skills/principle-model-the-domain/SKILL.md), [`principle-never-block-on-the-human`](skills/principle-never-block-on-the-human/SKILL.md), [`principle-outcome-oriented-execution`](skills/principle-outcome-oriented-execution/SKILL.md), [`principle-prove-it-works`](skills/principle-prove-it-works/SKILL.md), [`principle-redesign-from-first-principles`](skills/principle-redesign-from-first-principles/SKILL.md), [`principle-separate-before-serializing-shared-state`](skills/principle-separate-before-serializing-shared-state/SKILL.md), [`principle-sequence-verifiable-units`](skills/principle-sequence-verifiable-units/SKILL.md), [`principle-subtract-before-you-add`](skills/principle-subtract-before-you-add/SKILL.md), [`principle-test-behavior-not-implementation`](skills/principle-test-behavior-not-implementation/SKILL.md), [`principle-type-system-discipline`](skills/principle-type-system-discipline/SKILL.md).

</details>

<details>
<summary><strong>ub-mode</strong> (1 skill)</summary>

[`ub-mode`](skills/ub-mode/SKILL.md).

</details>

## License and credits

Released under the [MIT License](LICENSE). Full upstream attributions and licenses live in [NOTICE.md](NOTICE.md).

---

<p align="center">
  <em>You finished reading the README. That counts as screen time. Close this tab and go outside.</em>
</p>
