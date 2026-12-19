---
name: ask-tin
description: Ask which touch-grass skill or mode fits your situation.
disable-model-invocation: true
---

# Ask Tin

Pick the shortest path in `touch-grass` for what the user wants to do.

Before describing what a skill does or advising to skip a step, read that skill's `SKILL.md` (`../<skill>/SKILL.md`): the map below is orientation only.

## Main flow

1. **Understand** → [`understand`](../understand/SKILL.md) — ground in code (`why`, `how`, `blast-radius`, `research`), frame (`reframe`, `sharpen`, `architect`, `prototype`), and `grill me` on open product/UX decisions.
2. **Plan or diagnose** (when needed) → [`plan`](../plan/SKILL.md) for specs, tickets, multi-session plans (`wayfinder`), or incoming `triage`; [`night-ship`](../night-ship/SKILL.md) (`/night-ship`) to grill, publish Spec + tracer-bullet tickets, and launch a fresh overnight T3 Code worktree thread that finishes with `full send` (auto-merges when the gate passes); [`debug`](../debug/SKILL.md) for bugs, regressions, performance, `hillclimb`, profiles, or evals.
3. **Ship** → [`ship`](../ship/SKILL.md) — `full loop` (default: build, clean, code review, interrogate, council to 9/10, PR, babysit, stop at the merge gate), `full stop`, `full send` (the only mode that merges), `implement <ticket>`, `file a PR`, `take over`, or `modernize`. Runs on [`ub-mode`](../ub-mode/SKILL.md) underneath.
4. **Review & babysit** → [`review`](../review/SKILL.md) (`sol loop`, `code review`, `review panel`, `council`, `council once`, `interrogate`, `curl matrix`, `prove this branch locally`) and [`babysit`](../babysit/SKILL.md) (`babysit #PR`, `babysit comments`).

## Quick lookup

| Situation | Skill | Say |
| --- | --- | --- |
| Fuzzy idea, unknown intent, or risky edit | [`understand`](../understand/SKILL.md) | "why does X", "how does X work", "what breaks if", "reframe", "sharpen", "architect", "prototype", "grill me" |
| Work too big for one session, or raw incoming issues | [`plan`](../plan/SKILL.md) | "write a spec", "break this into tickets", "wayfinder", "triage", "questionnaire" |
| Multi-ticket feature or migration to plan now and run overnight through `full send` (auto-merge) | [`night-ship`](../night-ship/SKILL.md) | `/night-ship <idea or triage>` |
| Bug, crash, flake, slow code, or metric target | [`debug`](../debug/SKILL.md) | "debug", "diagnose", "why is this slow", "hillclimb", "profile", "trace", "eval" |
| Build a feature/ticket/PR end to end | [`ship`](../ship/SKILL.md) | "full loop X", "full stop", "full send", "implement <ticket>", "file a PR", "take over #PR", "modernize" |
| Review a diff, branch, PR, or changed endpoints | [`review`](../review/SKILL.md) | "sol loop", "code review", "review panel", "council", "council once", "interrogate", "curl matrix", "prove this branch locally" |
| Watch CI/bots or clear unanswered PR/Linear comments | [`babysit`](../babysit/SKILL.md) | "babysit #PR", "babysit comments" |
| Catch up, restate, hand off, pause, or turn lessons into edits | [`session`](../session/SKILL.md) | "catch me up", "ketchup", "bro", "wait what", "recall", "handoff", "pause", "reflect", "retro" |
| Pick models, sync rules, edit skills, add guardrails/hooks/verifiers, clean worktrees | [`tune`](../tune/SKILL.md) | "which model", "sync agent rules", "correct", "no prose", "git guardrails", "verification skill", "worktree cleanup", "wizard" |
| Automated review poller for teammates' PRs requesting you | [`pr-review-bot`](../pr-review-bot/SKILL.md) | "set up pr-review-bot" |
| Always-on coding discipline (make it work, make it right, follow practice) | [`ub-mode`](../ub-mode/SKILL.md) | active on every code change |

## How to answer

1. Identify the user's real goal and phase.
2. Recommend **one** primary skill and mode (plus at most one alternative if the choice turns on something only the user knows).
3. Read that skill's `SKILL.md` to confirm prerequisites, then hand the user one ready-to-paste prompt.
