# Examples

Every skill, mode, playbook, and CLI command in `touch-grass`, ranked from what you reach for multiple times a day down to one-time setup.

Most skills route from plain English—just include the trigger phrase in your message. Only [`ask-tin`](skills/ask-tin/SKILL.md) (`/ask-tin`) and [`night-ship`](skills/night-ship/SKILL.md) (`/night-ship`) require explicit slash commands, and [`pr-review-bot`](skills/pr-review-bot/SKILL.md) also provides a terminal CLI.

## Jump to a tier

1. [Tier 1 — Everyday shipping & routing](#tier-1--everyday-shipping--routing) (multiple times a day)
2. [Tier 2 — Reviewing diffs & keeping PRs moving](#tier-2--reviewing-diffs--keeping-prs-moving) (daily)
3. [Tier 3 — Debugging, performance & tests](#tier-3--debugging-performance--tests) (several times a week)
4. [Tier 4 — Understanding code & planning before editing](#tier-4--understanding-code--planning-before-editing) (weekly / before risky edits)
5. [Tier 5 — Managing sessions & context](#tier-5--managing-sessions--context) (switching threads or wrapping up)
6. [Tier 6 — Advanced shipping: cleanup, fan-out & playbooks](#tier-6--advanced-shipping-cleanup-fan-out--playbooks) (large or specialized runs)
7. [Tier 7 — Automated PR reviews & tuning your setup](#tier-7--automated-pr-reviews--tuning-your-setup) (one-time or periodic)
8. [Common chains](#common-chains)

---

## Tier 1 — Everyday shipping & routing

The prompts you use most often to build features, pick the right mode, and open PRs. Nothing merges unless you explicitly say **`full send`** (or approve a **`/night-ship`** run).

| # | Skill / Mode | Say | What happens |
| --- | --- | --- | --- |
| 1 | [`ship` → `full-loop`](skills/ship/references/full-loop.md) | `full loop add rate-limit headers to /v1/events` | Default end-to-end pipeline: build, clean (`no-comments`, `unslop`, `technical-writing`), `code-review` loop, `interrogate`, `council` to 9/10, open PR, babysit CI/bots, **stop at merge gate**. |
| 2 | [`ask-tin`](skills/ask-tin/SKILL.md) | `/ask-tin I have a flaky billing webhook and a 3-week-old PR trying to fix it` | User-invoked router (zero context load until called). Picks one skill/mode and hands you a ready-to-paste prompt. |
| 3 | [`night-ship`](skills/night-ship/SKILL.md) | `/night-ship migrate webhooks to signed delivery and run overnight` | Plans and grills against `origin/<base>`, confirms testing seams + tracer-bullet tickets in one gate, publishes Spec + tickets with native blocking edges, and launches a fresh overnight T3 Code worktree thread running `implement-spec`, `code-review`, `babysit-pr`, and **`full send`** (merges into `<base>` once the gate passes). |
| 4 | [`ship` → `full-stop`](skills/ship/references/full-stop.md) | `full stop fix pagination off-by-one on GET /orders` | Faster end-to-end path: build, prove, `sol-loop`, open PR, babysit CI/bots, **stop at merge gate**. |
| 5 | [`ship` → `implement-stop`](skills/ship/references/implement-stop.md) | `implement LIN-412` or `implement specs/oauth-pkce.md` | Test-first build from a ticket or spec ([`implement`](skills/ship/references/implement.md) / [`implement-spec`](skills/ship/references/implement-spec.md)), review, open PR, **stop at merge gate**. |
| 6 | [`ship` → `full-send`](skills/ship/references/full-send.md) | `full send bump Node to 22 in CI and fix lockfile` | Same autonomous build/prove/PR/babysit pipeline, **and merges** once the gate passes. |
| 7 | [`ship` → `file-pr`](skills/ship/references/file-pr.md) / [`pr`](skills/ship/references/pr/pr.md) | `file a PR for this branch` or `write the PR body` | Opens or updates the PR with a concise briefing; no extra build loop. |
| 8 | [`ub-mode`](skills/ub-mode/SKILL.md) | *(automatic on every code edit)* or `/ub-mode` | Always-on coding discipline: First Make it Work → Then Make it Right → Follow Practice (backed by [`principles.md`](skills/ship/references/principles.md)). |

---

## Tier 2 — Reviewing diffs & keeping PRs moving

Your daily loop once code is written or a teammate requests your review.

| # | Skill / Mode | Say | What happens |
| --- | --- | --- | --- |
| 9 | [`review` → `sol-loop`](skills/review/references/sol-loop.md) | `sol loop` or `review and fix my diff` | Single-reviewer fix loop (up to 3 rounds) on your own uncommitted or branch diff. |
| 10 | [`babysit` → `babysit-pr`](skills/babysit/references/babysit-pr/babysit-pr.md) | `babysit #120` or `watch this PR` | Polls CI and review bots via `pr-wait` (no `sleep` loops), triages bot noise ([`bugbot-triage`](skills/babysit/references/bugbot-triage.md)), fixes real failures, and leaves attributed comments ([`leaving-pr-comments`](skills/babysit/references/leaving-pr-comments.md)). Also supports explicit [`babysit` playbook](skills/babysit/references/playbooks/babysit.md) modes: `drive`, `threads-only`, `check`. |
| 11 | [`babysit` → `babysit-comments`](skills/babysit/references/babysit-comments/babysit-comments.md) | `babysit comments` or `find unanswered comments on my PRs` | Sweeps your open PRs and linked Linear tickets for teammate comments that still need a fix, reply, or decision. |
| 12 | [`review` → `code-review`](skills/review/references/code-review.md) | `code review` or `review since origin/main` | Two parallel read-only reviewers: **Standards** (repo conventions) and **Spec** (does it match the ticket/prompt?). |
| 13 | [`review` → `panel`](skills/review/references/panel.md) | `review panel on #214` | 3 providers (Sol, Neon, Opus) each running `code-review` then `interrogate` in 3 subagents total. Default for someone else's PR. |
| 14 | [`review` → `council`](skills/review/references/council.md) | `council` | 3-provider scored audit out of 10 (max 9); fixes findings and repeats until the branch hits 9/10. |
| 15 | [`review` → `once`](skills/review/references/once.md) | `council once` | Single-round Opus score-only pass—fast sanity check before requesting human review. |
| 16 | [`review` → `interrogate`](skills/review/references/interrogate.md) | `interrogate this diff` or `try to break my auth middleware` | Adversarial review where findings survive only if proven by a real run. Default for auth, money, data loss, or concurrency. |
| 17 | [`review` → `endpoint-matrix`](skills/review/references/endpoint-matrix/endpoint-matrix.md) | `curl matrix for this branch` | Boots the full app from a repo profile against a fresh DB, curls every changed endpoint, and renders a PASS/BUGGING matrix. |
| 18 | [`review` → `endpoint-proof`](skills/review/references/endpoint-proof/endpoint-proof.md) | `prove this branch locally` | Runs `endpoint-matrix` with a stricter proof bar and a "what ran locally" report for PR evidence. |
| 19 | [`ship` → `takeover`](skills/ship/references/takeover.md) | `take over #88 and full loop` | Adopts an existing PR, branch, or thread, verifies the real head, preserves original credit, and finishes it. |
| 20 | [`ship` → `modernize`](skills/ship/references/modernize.md) | `modernize #42` or `rebase this old PR` | Rebases an aging PR and checks whether the change still belongs in the current codebase. |

---

## Tier 3 — Debugging, performance & tests

Evidence-first investigation: reproduce before editing, fix root causes, prove the fix.

| # | Skill / Mode | Say | What happens |
| --- | --- | --- | --- |
| 21 | [`debug` → `diagnosing-bugs`](skills/debug/references/diagnosing-bugs/diagnosing-bugs.md) + [`bug-fix`](skills/debug/references/playbooks/bug-fix.md) | `debug why checkout throws 500 when coupon is expired` | Builds a reproduction loop first, binary-searches hypotheses with runtime evidence, fixes the root cause. |
| 22 | [`debug` → `regression-test`](skills/debug/references/regression-test.md) | `write a failing regression test for the timezone bug, then fix it` | Red-then-green bug fix when a cheap local test target exists. |
| 23 | [`debug` → `tdd`](skills/debug/references/tdd/tdd.md) | `use TDD to build the retry queue` | Strict red-green-refactor loop focused on testing behavior over implementation. |
| 24 | [`debug` → `perf-issue`](skills/debug/references/playbooks/perf-issue.md) + [`benchmark-checklist`](skills/debug/references/benchmark-checklist.md) | `why is /api/feed slow? profile and fix it` | Captures a baseline, vets every measurement against the benchmark checklist, optimizes cheapest-first. |
| 25 | [`debug` → `runtime-forensics`](skills/debug/references/playbooks/runtime-forensics.md) | `runtime forensics on the worker memory leak` | Instruments a live process (CPU profile, heap snapshot, CDP trace) and maps the smoking gun back to source. |
| 26 | [`debug` → `trace-forensics`](skills/debug/references/playbooks/trace-forensics.md) | `trace forensics on /tmp/app.cpuprofile` | Analyzes an existing trace, spindump, or heap snapshot by converting it into a queryable dataset. |
| 27 | [`debug` → `hillclimb`](skills/debug/references/playbooks/hillclimb.md) | `hillclimb p95 query latency under 40ms with at least 10 iterations` | Freezes a repeatable harness and iterates one change + one measurement at a time, keeping only wins. |
| 28 | [`debug` → `eval`](skills/debug/references/playbooks/eval.md) | `run a blinded eval comparing prompt A vs prompt B` | Designs and runs blinded trials with no leaking labels to measure whether a change actually helps. |

---

## Tier 4 — Understanding code & planning before editing

Use before touching unfamiliar subsystems, risky shared code, or multi-session work.

### Understanding (`understand`)

| # | Skill / Mode | Say | What happens |
| --- | --- | --- | --- |
| 29 | [`understand` → `how`](skills/understand/references/how.md) / [`explain`](skills/understand/references/explain.md) | `how does session refresh work?` / `where should webhook retries live?` / `teach me the billing state machine` | Traces control flow, ownership, and layering; `explain` blends `how` + `why` into a plain teaching guide. |
| 30 | [`understand` → `why`](skills/understand/references/why.md) | `why does billing retry twice with a 7s delay?` | Returns cited design rationale, git history, postmortems, and tradeoffs. |
| 31 | [`understand` → `blast-radius`](skills/understand/references/blast-radius.md) | `what breaks if I change User.id from int to uuid?` | Finds callers and shared state beyond the diff, then proves safety (or risk) by running real code. |
| 32 | [`understand` → `grill me`](skills/understand/references/grilling.md) | `grill me on my multi-tenant permissions design` | Walks a decision tree in rounds, asking every unsettled frontier question with a recommended default. |
| 33 | [`understand` → `architect`](skills/understand/references/architect.md) + [`codebase-design`](skills/understand/references/codebase-design/codebase-design.md) | `architect this notification pipeline before writing code` | Sketches types, signatures, and deep module boundaries so implementation does not lock in the wrong shape. |
| 34 | [`understand` → `reframe`](skills/understand/references/reframe.md) | `reframe what I'm building in src/sync/` | Teaches the expert vocabulary for your problem and rewrites your description with it. |
| 35 | [`understand` → `sharpen`](skills/understand/references/sharpen.md) | `sharpen this prompt: "add search to dashboard"` | Turns a shallow request into a deeper task with explicit verification criteria. |
| 36 | [`understand` → `prototype`](skills/understand/references/prototype/prototype.md) | `prototype two state models for undo/redo so we can compare them` | Builds throwaway logic or UI code to settle a design question empirically. |
| 37 | [`understand` → `research`](skills/understand/references/research.md) | `research Stripe idempotency keys and save notes to docs/research/` | Spins up a fresh background agent to gather primary-source docs/API facts into a repo Markdown file. |
| 38 | [`understand` → `domain-modeling`](skills/understand/references/domain-modeling/domain-modeling.md) | `update GLOSSARY.md and record an ADR for workspace vs organization` | Sharpens ubiquitous language, edge cases, glossaries, and ADRs. |
| 39 | [`understand` → `improve-codebase-architecture`](skills/understand/references/improve-codebase-architecture/improve-codebase-architecture.md) | `scan this codebase for deepening opportunities` | Audits module depth, generates a visual HTML report, and grills through whichever opportunity you pick. |
| 40 | [`understand` → `investigation`](skills/understand/references/playbooks/investigation.md) | `investigate why our builds got 2x slower last month (read-only)` | Read-only cited investigation of a vague or broad question without making edits. |

### Planning (`plan`)

| # | Skill / Mode | Say | What happens |
| --- | --- | --- | --- |
| 41 | [`plan` → `to-spec`](skills/plan/references/to-spec.md) | `write a spec from what we just discussed` | Synthesizes the conversation and codebase context into a spec with no extra interview. |
| 42 | [`plan` → `to-tickets`](skills/plan/references/to-tickets.md) | `break this spec into tickets` | Splits a spec or plan into vertical tracer-bullet tickets with explicit blocking edges. |
| 43 | [`plan` → `wayfinder`](skills/plan/references/wayfinder.md) | `wayfinder: migrate from REST to event-sourced billing` | Charts work too big for one session as a shared map of decision tickets on your issue tracker. |
| 44 | [`plan` → `triage`](skills/plan/references/triage/triage.md) | `triage our incoming GitHub issues` | Categorizes, verifies, and turns raw issues or external PRs into agent-ready briefs. |
| 45 | [`plan` → `to-questionnaire`](skills/plan/references/to-questionnaire.md) | `turn these open compliance questions into a questionnaire for legal` | Produces an async Markdown questionnaire for someone else who holds missing context. |
| 46 | [`plan` → `setup-tracker`](skills/plan/references/setup-tracker/setup-tracker.md) | `set up the issue tracker for this repo` | One-time per-repo setup of issue tracker, triage labels, and domain-doc layout. |

---

## Tier 5 — Managing sessions & context

Use when coming back to a long thread, handing work off, pausing cleanly, or turning lessons into repo improvements.

| # | Skill / Mode | Say | What happens |
| --- | --- | --- | --- |
| 47 | [`session` → `catch-up`](skills/session/references/catch-up.md) / [`ketchup`](skills/session/references/ketchup.md) | `catch me up` or `ketchup` | Summarizes what changed since your last message; `ketchup` adds small visuals and every pending decision you need to make. |
| 48 | [`session` → `bro`](skills/session/references/bro.md) / [`wait-what`](skills/session/references/wait-what.md) | `bro` or `wait what` | Restates the last message in plain human English (`wait-what` uses Simplified Technical English + repo glossary terms). |
| 49 | [`session` → `in-your-own-words`](skills/session/references/in-your-own-words.md) | `in your own words, what are we building?` | Forces the agent to restate your goals and constraints so you can catch drift early. |
| 50 | [`session` → `recall`](skills/session/references/recall.md) / [`session-pickup`](skills/session/references/playbooks/session-pickup.md) | `recall my work on billing` or `pick up where we left off` | Rebuilds working state from chat history, branches, and prior transcripts without redoing completed steps. |
| 51 | [`session` → `handoff`](skills/session/references/handoff.md) / [`claude-handoff`](skills/session/references/claude-handoff.md) | `handoff for finishing the migration tests` / `claude handoff to continue the refactor` | Writes a temp-dir handoff doc for a fresh agent; `claude-handoff` also launches a background `claude --bg` agent immediately. |
| 52 | [`session` → `pause-safely`](skills/session/references/playbooks/pause-safely.md) | `pause safely` | Stops at an atomic boundary, saves a `wip:` commit, and writes an off-context resume note with nothing lost. |
| 53 | [`session` → `reflect`](skills/session/references/reflect.md) / [`retro`](skills/session/references/retro.md) | `reflect` or `retro` | `reflect` turns session learnings into concrete edits on existing skills; `retro` suggests environment and workflow improvements. |

---

## Tier 6 — Advanced shipping: cleanup, fan-out & playbooks

Specialized `ship` references for tight diffs, prose/comment cleanup, parallel exploration, and stacked PR playbooks.

| # | Skill / Mode | Say | What happens |
| --- | --- | --- | --- |
| 54 | [`ship` → `tight-diffs`](skills/ship/references/tight-diffs.md) | `keep a tight diff—fix the null check without touching surrounding code` | Minimizes change surface and review noise; avoids drive-by refactors. |
| 55 | [`ship` → `no-comments`](skills/ship/references/no-comments.md) | `run no-comments on my branch` | Spawns the [`comment-sicko`](agents/comment-sicko.md) agent to strip useless comments and encode real constraints in code/types. |
| 56 | [`ship` → `unslop`](skills/ship/references/unslop.md) | `unslop README.md` | Removes AI writing tells and filler while preserving meaning and tone. |
| 57 | [`ship` → `technical-writing`](skills/ship/references/technical-writing.md) | `rewrite docs/webhooks.md using technical-writing` | Applies Diátaxis structure, Google developer style, and STE clarity to docs, RFCs, or PR bodies. |
| 58 | [`ship` → `arena`](skills/ship/references/arena.md) | `arena this: design a fast CSV parser in 3 candidates and graft the best` | Spawns N parallel candidates on the same prompt, cross-judges them, picks a base, and grafts the best parts of the rest. |
| 59 | [`ship` → `swarm`](skills/ship/references/swarm.md) | `swarm this: audit all 12 API modules for missing auth checks` | Fans out N parallel workers (each briefed via [`worker.md`](skills/ship/references/worker.md)) and merges findings into one report. |
| 60 | [`ship` → `show-me-your-work`](skills/ship/references/show-me-your-work/show-me-your-work.md) | `use show-me-your-work while you run this overnight migration` | Records a reviewable TSV decision log (what, why, evidence, result) for unattended runs. |
| 61 | [`ship` playbooks](skills/ship/SKILL.md#references) | `run the visual-parity playbook for the new Button component` / `use the refactoring playbook on src/auth` / `ship this PR stack` | Dedicated playbooks for [`feature`](skills/ship/references/playbooks/feature.md), [`refactoring`](skills/ship/references/playbooks/refactoring.md), [`visual-parity`](skills/ship/references/playbooks/visual-parity.md), [`opening-a-pr`](skills/ship/references/playbooks/opening-a-pr.md), and [`shipping`](skills/ship/references/playbooks/shipping.md) (stacked PRs). For unattended overnight delivery, use [`night-ship`](skills/night-ship/SKILL.md). |

---

## Tier 7 — Automated PR reviews & tuning your setup

One-time setup, automated teammate PR review polling, and periodic agent hygiene.

### Automated PR reviews (`pr-review-bot`)

| # | Interface | Command / Say | What happens |
| --- | --- | --- | --- |
| 62 | [`pr-review-bot`](skills/pr-review-bot/SETUP.md) (chat) | `set up pr-review-bot` | Walks through installing and enabling the local launchd poller for teammates' PRs that request your review (runs the 3-model `review-panel` in T3 Code). |
| 63 | [`pr-review-bot`](skills/pr-review-bot/SETUP.md) (CLI) | `pr-review-bot add` → `pr-review-bot on` → `pr-review-bot status` | Registers the current repo, enables polling, and checks today's run count + logs. Other subcommands: `off`, `run` (poll once), `doctor`, `cap 100` / `cap off`, `remove owner/name`, `uninstall`. |
| 64 | [`pr-review-bot`](skills/pr-review-bot/SKILL.md#a-sol-run) (GitHub PR comment) | `@<your-github-handle> /sol-loop` | Posted on any configured PR by a repo member to trigger a read-only Sol review round immediately. |

### Tuning & guardrails (`tune`)

| # | Skill / Mode | Say | What happens |
| --- | --- | --- | --- |
| 65 | [`tune` → `sync-agent-rules`](skills/tune/references/sync-agent-rules.md) | `sync agent rules` | Mirrors `~/.claude/CLAUDE.md` into Codex (`~/.codex/AGENTS.md`) and Gemini (`~/.gemini/GEMINI.md`). |
| 66 | [`tune` → `models`](skills/tune/references/models.md) | `which model should run code review vs prose?` | Looks up the canonical model assignment for every role and harness. |
| 67 | [`tune` → `worktree-cleanup`](skills/tune/references/playbooks/worktree-cleanup.md) | `worktree cleanup` | Audits git worktrees (and iOS simulators/caches), protects active or uncommitted ones, and reclaims disk space. |
| 68 | [`tune` → `correct`](skills/tune/references/correct.md) | `correct: agents keep importing db directly in routes` | Makes a repeated agent mistake impossible—tries architecture, types, lint, then tests before writing docs. |
| 69 | [`tune` → `no-prose`](skills/tune/references/no-prose.md) | `run no-prose on CLAUDE.md` | Replaces enforceable agent-facing prose with structural checks and prunes the rest by blinded ablation. |
| 70 | [`tune` → `git-guardrails`](skills/tune/references/git-guardrails-claude-code/git-guardrails-claude-code.md) | `add git guardrails to Claude Code` | Installs a PreToolUse hook that blocks destructive git commands (`push`, `reset --hard`, `clean`, `branch -D`). |
| 71 | [`tune` → `setup-pre-commit`](skills/tune/references/setup-pre-commit.md) | `set up pre-commit hooks` | Configures Husky + lint-staged (Prettier), type checking, and tests on commit. |
| 72 | [`tune` → `create-verification-skill`](skills/tune/references/create-verification-skill/create-verification-skill.md) / [`maintain-verification-skill`](skills/tune/references/maintain-verification-skill.md) | `create a verification skill for this repo` / `audit the verify skill` | Generates (and later keeps honest) a project-local skill that drives your app like a real user. |
| 73 | [`tune` → `automate-me`](skills/tune/references/automate-me.md) / [`writing-for-agents`](skills/tune/references/writing-for-agents/writing-for-agents.md) / [`authoring-a-skill`](skills/tune/references/playbooks/authoring-a-skill.md) | `automate me into a personal -mode skill` / `help me write a SKILL.md for release cutting` | Captures your working style as a skill or authors/edits `SKILL.md`, `AGENTS.md`, and `CLAUDE.md` files cleanly. |
| 74 | [`tune` → `wizard`](skills/tune/references/wizard/wizard.md) | `build a wizard for provisioning staging OAuth secrets` | Generates an interactive bash wizard that opens URLs and guides a human through manual-only steps. |

---

## Common chains

- **Foggy feature from scratch:**
  `why does checkout work this way?` → `grill me on the new discount rules` → `architect this` → `full loop implement the discount rules`
- **Multi-PR / overnight project:**
  `wayfinder: split monolith auth` *(if still foggy)* → `/night-ship split monolith auth` *(grills, publishes Spec + tracer-bullet tickets, launches fresh overnight thread)* → `babysit comments`
- **Stubborn bug:**
  `debug why websocket reconnect loops after 60s` → `write a failing regression test` → `full stop`
- **High-risk diff (auth / billing / concurrency):**
  `blast radius of changing token verification` → `interrogate this diff` → `prove this branch locally` → `council`
- **Reviewing a teammate's PR:**
  `review panel on #214` (manual) or `pr-review-bot on` (automatic)
