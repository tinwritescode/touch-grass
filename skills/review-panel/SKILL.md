---
name: review-panel
description: Combined 3-agent review (GPT 6.2 Sol, Gemini 4 Neon, Claude Opus 5.5) running Matt Pocock's two-axis code-review (Standards and Spec) followed by adversarial interrogate inside 3 subagents total. Use for review-panel, pr-review-bot review runs, or when asked to run code-review and interrogate together with the 3-model panel.
---

# Review panel

Run Matt Pocock's two-axis [code-review](../code-review/SKILL.md) (Standards and Spec) and pstack's adversarial [interrogate](../interrogate/SKILL.md) across three distinct model providers using **3 subagents total** to avoid reading the diff and codebase twice.

Read [code-review](../code-review/SKILL.md) and [interrogate](../interrogate/SKILL.md) before dispatching so you pull the current Fowler smell baseline and verification rules from their single sources of truth. Report findings only; do not apply fixes.

## Panel (3 subagents max)

Spawn **exactly 3 parallel subagents** at `high` reasoning effort, one per provider:

| Seat | T3 Code target | Native fallback |
| --- | --- | --- |
| GPT 6.2 Sol | `magpie-codex` / `auto/gpt-6.2-sol` (or any available `6.2-sol` / `magpie` slug), `reasoningEffort: "high"` | Native subagent if session already runs Sol 6.2 at `high` |
| Gemini 4 Neon | `antigravity` / `gemini-4-neon`, `thought_level: "high"` | Native subagent if session already runs Gemini 4 Neon at `high` |
| Claude Opus 5.5 | `claudeAgent` / `claude-opus-5-5`, `effort: "high"` | Native `Agent` (`model: "opus"`, `effort: "high"`) in Claude Code |

- In T3 Code, call `orchestrator_capabilities` once to confirm targets, then launch non-native seats in parallel with `delegate_task` (`role: "review"`, `mode: "async"`, fresh `clientRequestId` per round) alongside a native subagent for the parent's own provider when its model and effort match.
- Never split Standards, Spec, and Interrogate into 6 subagents. Each of the 3 seats runs Pass 1 (`code-review`) and Pass 2 (`interrogate`) sequentially inside its own session, and must not spawn child subagents.
- If a required provider is unavailable, report the missing seat instead of silently substituting another model.

## Modes

Choose the mode from the caller:

- **Executable mode (default, local branch or working tree):** give each subagent an isolated worktree (`isolation: "worktree"` on `delegate_task` / Claude `Agent`, or `Workspace: "share"` / `"branch"` on Antigravity) with any scoped uncommitted changes copied in. Pass 2 proves every interrogate finding with a real run.
- **Read-only ref mode (PR ref review, e.g. `pr-review-bot`):** stay on the repo's current branch with no checkout, worktree, install, or execution of PR code. Subagents read the change strictly via `git diff`, `git log`, and `git show <head>:<path>`. Pass 2 produces concrete, code-traced counterexamples instead of running untrusted code.

## Process

### 1. Prepare inputs once

Do this in the parent before spawning so none of the 3 subagents waste tokens rediscovering inputs:

1. **Pin the diff range.**
   - Default branch review: `git diff <fixed-point>...<head>` (three-dot, `<head>` defaults to `HEAD`) and `git log <fixed-point>..<head> --oneline`.
   - Incremental round (e.g. `pr-review-bot` Round 2+): `git diff <prev>..<head>` and `git log <prev>..<head> --oneline`, plus the previous round's open findings list.
   - Verify refs resolve and the diff is non-empty before spawning.
2. **State the intent.** Summarize the change's goal in 1 to 3 sentences from the user's request, PR title/body, commits, and linked ticket.
3. **Collect the Spec source.** Follow step 2 of [code-review](../code-review/SKILL.md) (linked issue/ticket, explicit spec path, `docs/`/`specs/` match, or PR description/user prompt). If none exists, note `"no spec available"`.
4. **Collect Standards sources.** Follow step 3 of [code-review](../code-review/SKILL.md): list every repo standards doc (including `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `AGENTS.md`, `CLAUDE.md` when present) and copy the full Fowler smell baseline from [code-review](../code-review/SKILL.md) step 3 into the subagent brief.

### 2. Fan out to the 3 seats in parallel

Send all 3 seats the same context (repo path, diff command, commit list, intent, spec source, standards file list + Fowler smell baseline, mode, and optional prior-round open findings) with this brief:

> Review only. Do not edit tracked files in the caller's checkout, commit, push, comment on PRs, or spawn subagents.
>
> Execute two passes in order in this single session, reading the diff and surrounding files once:
>
> **Pass 1. Code review (keep the two axes strictly separate)**
> - **Standards:** Report per `file:line`: (a) documented repo standard violations (cite file + rule; can be hard violations) and (b) Fowler baseline smells (name the smell and quote the hunk; always judgement calls). Repo standards override the baseline. Skip anything tooling already enforces.
> - **Spec:** Report: (a) missing or partial spec requirements, (b) unasked behavior (scope creep), and (c) wrong implementations. Quote the spec line for each item. If no spec was supplied, write `no spec available`.
>
> **Pass 2. Interrogate (adversarial break pass)**
> - Switch to an adversary trying to break this change against the stated intent.
> - **Executable mode:** Prove every finding with a run against real code (failing test, repro script, or command output). Keep repros inside your own worktree. Report title, exact command, observed output, and expected output. Omit anything you did not run, plus style, naming, structure, or speculative risks.
> - **Read-only ref mode:** Do not execute PR code or touch the working tree. Inspect surrounding callers and state via `git show <head>:<path>`. Report only concrete defects with exact `file:line`, failing input or state transition, observed code path, and required behavior. Omit style, naming, and speculative risks.
>
> Return three exact sections: `## Standards`, `## Spec`, and `## Interrogate`. Write `None` under any empty section. Keep each section tight and concrete.

Wait for all active seats to finish before modifying the checkout or publishing results.

### 3. Verify and synthesize

1. **Verify Pass 2 (`Interrogate`) findings.**
   - **Executable mode:** rerun every reported command against the real code. Keep a finding only when the output reproduces a failure that breaks the intent; drop the rest and record the reason.
   - **Read-only ref mode:** verify every reported `file:line`, caller, and control-flow path directly with `git show <head>:<path>`. Keep only defects confirmed by the code; drop misreads and speculation.
2. **Deduplicate across the 3 seats without collapsing axes.**
   - Merge identical findings or shared root causes **within** each section (`Standards`, `Spec`, `Interrogate`) and tag each surviving item with the seats that found it (e.g. `[Sol, Neon, Opus]`).
   - Never merge `Standards` and `Spec` together: a change can pass one axis and fail the other.
   - Keep `Interrogate` separate so proven failures stand out above heuristic smells.

### 4. Output

Present four concise blocks:

- **Intent:** the 1 to 3 sentence restatement and panel seats that ran.
- **Standards:** deduplicated hard violations then baseline smells, each with `file:line`, rule or smell name, and reporting seats.
- **Spec:** deduplicated missing, wrong, or out-of-scope items, each with quoted spec line, `file:line`, and reporting seats (or `no spec available`).
- **Interrogate:** verified findings with exact proof (command + output in executable mode, or verified `file:line` counterexample in read-only ref mode) and reporting seats (or `no verified findings`), plus a one-line dropped count per seat with reasons.

End with a one-line per-axis summary (count and worst issue in each of Standards, Spec, and Interrogate). When a caller such as [pr-review-bot](../pr-review-bot/SKILL.md) asks for blocking/nit labels and a score, map verified Interrogate defects, Spec bugs, and hard Standards breaches to **blocking** and judgement-call smells or minor issues to **nit**, applying the caller's scoring cap.
