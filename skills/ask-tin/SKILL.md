---
name: ask-tin
description: Ask which skill or flow in touch-grass fits your situation. A router over Tín's curated stack (tstack, pstack, aihero, ub-mode, and touch-grass custom flows).
disable-model-invocation: true
---

# Ask Tin

You don't need to memorize 100+ skills — describe what you're trying to do and this router picks the shortest path in `touch-grass` so you can launch the agent and go touch grass.

Before describing what a skill does or recommending a step be skipped, read that skill's `SKILL.md` from `../<skill>/SKILL.md`: the map below is for orientation only.

## The Touch Grass main flow

Most work travels through four stages:

1. **Understand before editing** → **`/understand`** ([SKILL.md](../understand/SKILL.md))
   - Automatically selects only the leaf skills you need: `why`, `how`/`pstack-teach`, `blast-radius`, `reframe`, `sharpen`, `architect`, `grill-with-docs`/`grilling`.
2. **Code with discipline** → **`ub-mode`** ([SKILL.md](../ub-mode/SKILL.md)) + **`/tdd`** ([SKILL.md](../tdd/SKILL.md))
   - Smallest verifiable units, test behavior at seams, fix root causes.
   - Unsure between competing designs? Run **`/arena`** ([SKILL.md](../arena/SKILL.md)) or **`/prototype`** ([SKILL.md](../prototype/SKILL.md)).
3. **Autonomous delivery & verification** → pick your autonomy level:
   - **`/touch-grass`** ([SKILL.md](../touch-grass/SKILL.md)) — Tín's `poteto-mode`: full 22 playbooks and 24 engineering principles adapted to avoid expensive Anthropic models (Sol 6.2+ `xhigh` → Gemini 4 Neon `xhigh` → frontier → skip).
   - **`/full-loop`** ([SKILL.md](../full-loop/SKILL.md)) — **default Touch Grass flow**: builds and proves → `no-comments` + `unslop`/`technical-writing` → `code-review` loop (Gemini 4 Neon) → `interrogate` (adversarial proof) → `council` to 9/10 → files & babysits PR → stops at merge gate (`full-stop`) unless you explicitly say `full-send`.
   - **`/full-stop`** ([SKILL.md](../full-stop/SKILL.md)) — faster autonomous run (`sol-loop` / Gemini 4 Neon review) that stops with the PR ready and unmerged.
   - **`/full-send`** ([SKILL.md](../full-send/SKILL.md)) — full autonomy through merge when you explicitly opt in.
   - **`/implement-stop`** ([SKILL.md](../implement-stop/SKILL.md)) — ticket/spec-driven TDD (`tdd` + `code-review`) stopping at a merge-ready PR.
   - **`/sol-loop`** ([SKILL.md](../sol-loop/SKILL.md)) — focused iterative code-review loop (GPT 6.2 Sol `xhigh` or newer → Gemini 4 Neon `xhigh` → other frontier model → skip) without the full PR pipeline.
4. **Hands-off PR maintenance**
   - **`/babysit-pr`** ([SKILL.md](../babysit-pr/SKILL.md)) — watch CI and review bots on an open PR, fix real findings.
   - **`/babysit-comments`** ([SKILL.md](../babysit-comments/SKILL.md)) — find unanswered teammate comments across your PRs and Linear tickets.
   - **`/pr-review-bot`** ([SKILL.md](../pr-review-bot/SKILL.md)) — automated review loop for teammates' PRs requesting your review.

## Quick lookup by situation

| Situation | Reach for |
|---|---|
| Fuzzy idea, need clarity or scope before coding | `/understand` (or directly `/grill-with-docs`, `/grill-me`, `/reframe`, `/sharpen`) |
| Need to know *why* legacy code exists or what a small edit could break | `/understand` (or directly `/why`, `/how`, `/pstack-teach`, `/blast-radius`) |
| Big multi-session effort / greenfield fog | `/wayfinder` → `/to-spec` → `/to-tickets` → `/implement` or `/implement-spec` |
| Hard bug, flake, or regression | `/diagnosing-bugs` (or `/pstack-tdd` for focused regression-test bug fix) |
| Performance, CPU spin, memory leak, or benchmark verification | `/benchmark-checklist`, `/touch-grass` (`hillclimb`, `runtime-forensics`, `trace-forensics`, `perf-issue`) |
| Need a second/multi-model opinion before shipping | `/review-panel` (3-model `code-review` + `interrogate` in 3 subagents), `/code-review` (Standards + Spec), `/interrogate` (proof-backed adversarial break), `/council` (3-provider 9/10 panel) |
| Clean up comments or AI-slop prose before PR/RFC | `/no-comments`, `/unslop`, `/technical-writing`, `/pr` |
| Pick up an old PR, branch, or teammate's thread | `/catch-up`, `/modernize`, `/takeover`, `/handoff`, `/recall` |
| Incoming bug reports / raw issues | `/triage` |
| Deepen codebase structure & agent ergonomics | `/improve-codebase-architecture`, `/codebase-design`, `/domain-modeling` |
| Keep making the same agent corrections | `/correct` (encode lessons in types/lint/CI/tests), `/retro` |
| Add scripted or formal verification to a repo | `/create-verification-skill`, `/create-formal-verification-skill`, `/statechart` |
| Sync rules across Claude / Codex / Gemini | `/sync-agent-rules` |
| Check for upstream updates to `tstack`, `pstack`, `aihero`, `ub-mode` | `/update-stacks` |

## Upstream stacks bundled here

`touch-grass` unifies all skills from four upstream stacks plus Tín's own flows:
- **touch-grass custom:** `ask-tin`, `touch-grass`, `understand`, `full-loop`, `update-stacks`, `sync-agent-rules`, `implement-stop`, `pr-review-bot`, `review-panel`, `babysit-comments`.
- **tstack:** `full-stop`, `full-send`, `sol-loop`, `council`, `file-pr`, `babysit-pr`, `catch-up`, `modernize`, `takeover`, `leaving-pr-comments`.
- **aihero (`mattpocock/skills`):** `ask-matt`, `tdd`, `teach`, `code-review`, `grilling`, `grill-me`, `grill-with-docs`, `implement`, `implement-spec`, `diagnosing-bugs`, `wayfinder`, `to-spec`, `to-tickets`, `prototype`, `research`, `retro`, `triage`, `writing-for-agents`, and the rest of the suite.
- **pstack:** `poteto-mode`, `why`, `how`, `blast-radius`, `architect`, `sharpen`, `reframe`, `arena`, `swarm`, `interrogate`, `no-comments`, `unslop`, `technical-writing`, `correct`, `create-verification-skill`, `create-formal-verification-skill`, `benchmark-checklist`, `pstack-tdd`, `pstack-teach`, `ketchup`, `show-me-your-work`, and all 24 `principle-*` skills.
- **ub-mode:** `ub-mode`.

## How to answer the user

1. Identify the user's real goal and phase (understanding, building, reviewing, shipping, debugging, perf, or upkeep).
2. Recommend **one** primary entry point (plus at most one alternative if the choice depends on something only the user knows).
3. Read that skill's `SKILL.md` to confirm prerequisites, then hand the user a ready-to-run prompt they can paste immediately.
