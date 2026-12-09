---
name: full-loop
description: Trigger when the user says 'full loop' (or /full-loop, $full-loop), or asks to chain full-stop/full-send with pre-PR cleanup, code-review, interrogate, and council to 9/10.
---

# Full Loop

Autonomous end-to-end delivery pipeline built so you can start the agent and go touch grass:

**`full-stop`** (default) or **`full-send`** → **cleanup (`no-comments`, `unslop`, `technical-writing`)** → **`code-review` loop (Gemini 4 Neon)** → **`interrogate` (adversarial proof)** → **`council` to 9/10** → **PR gate (`babysit-pr`)**.

Read and follow each referenced sibling skill ([full-stop](full-stop.md), [full-send](full-send.md), [no-comments](no-comments.md), [unslop](unslop.md), [technical-writing](technical-writing.md), [code-review](../../review/references/code-review.md), [interrogate](../../review/references/interrogate.md), [council](../../review/references/council.md), [file-pr](file-pr.md), [babysit-pr](../../babysit/references/babysit-pr/babysit-pr.md)) as the single source of truth for its own mechanics. This skill defines mode selection, stage handoffs, skip gates, and loop termination, replacing `full-send`'s `sol-loop` Feedback step with Stages 2–4.

## Mode

- **`full-stop` (default):** run with `full-stop` permissions and guardrails — commit, push, rebase, run proof tests, file and babysit the PR, disable any existing auto-merge/merge-queue before work and before each push, and leave the PR open and unmerged at the merge gate.
- **`full-send` (explicit opt-in):** enable merge permission only when the user explicitly says `full-send` / `full send` in the request (and no stricter repo or global rule forbids merging that target branch). When unclear, stay in `full-stop`.

## Pipeline

Stay active from Stage 1 through Stage 5, pausing only for blockers listed under `full-send`'s "Asking the user" rules.

### 1. Build, prove, and clean

Follow `full-stop` (or `full-send`) steps 1–2, then clean before review:

1. Branch off the latest base branch if currently on the default branch.
2. Capture **before** evidence (screenshot/image for UI, API request/response for endpoints, or failing repro/command output) before changing behavior when practical.
3. Implement the smallest change that satisfies the request.
4. Prove every behavior change directly with matching **after** evidence and run the repo's CI checks (typecheck, lint, tests).
5. **Comment hygiene (`no-comments`):** run [no-comments](no-comments.md) over the branch diff to strip narrating or AI-slop comments before review, keeping only load-bearing *why* comments. Skip when the diff adds zero code comments; report the skip.
6. **Prose polish (`unslop` + `technical-writing`):** when the diff creates or edits RFCs, docs, READMEs, or long markdown prose, run [unslop](unslop.md) and [technical-writing](technical-writing.md) on those prose files. Skip when the diff has no prose/doc files (both still apply to the PR body in Stage 5).
7. Commit the verified, cleaned changes so `HEAD` carries the full diff for Stage 2.

**Done when:** the requested behavior is committed on the task branch, comments and prose are clean, direct before/after proof passes on `HEAD`, and all repo checks are green.

### 2. `code-review` loop (Gemini 4 Neon, until clean)

Loop [code-review](../../review/references/code-review.md) against `HEAD` until both axes (**Standards** and **Spec**) are clean, running both parallel reviewers on **Gemini 4 Neon**:

- **Reviewer model:** run both read-only reviewers (**Standards** and **Spec**) on **Gemini 4 Neon** at high reasoning effort (`antigravity` / `gemini-4-neon`, `thought_level: "high"`, or another enabled Gemini 4 Neon target in `orchestrator_capabilities` if `antigravity` is unavailable).
  - In T3 Code, use native parallel subagents when already running on `antigravity` / `gemini-4-neon` at `thought_level: "high"`; otherwise confirm the target with `orchestrator_capabilities` and launch both in parallel via `delegate_task` (`role: "review"`, `mode: "async"`, read-only, fresh `clientRequestId` per round).
  - Outside T3 Code, use native Gemini 4 Neon subagents if available.
  - If Gemini 4 Neon is unavailable, report the blocker instead of substituting another model.
- **Resolve inputs automatically:**
  - Fixed point: `git merge-base HEAD origin/<base>` after `git fetch origin` (the open PR's base branch if one exists, otherwise the default branch).
  - Spec source: issue refs, linked tickets, or `docs/`/`specs/`; when none exists, pass the user's request verbatim as the spec.
- **Per round:**
  1. Run `code-review` with fresh parallel **Gemini 4 Neon** sub-agents (Standards + Spec), and wait for both to finish before editing files in the checkout.
  2. Fix every hard Standards violation, every Spec defect (missing requirement, wrong behavior, unintended scope creep), and every Fowler baseline smell that improves the changed code without expanding scope.
  3. Decline false positives (overridden by repo standards, tooling-enforced, or out-of-scope smells) with `file:line` evidence, and pass a short settled-decisions note into later rounds so they skip settled points.
  4. Re-run proof and repo checks, commit the fixes, and start the next round.
- **Loop guard:** cap at **5 rounds**, or stop if the same disputed item repeats twice with no new evidence. Escalate any unresolved hard violation or Spec defect via `full-send`'s "Asking the user" rules.

**Done when:** a fresh `code-review` round on `HEAD` reports zero unfixed actionable findings on both Standards and Spec, and proof + checks are green.

### 3. `interrogate` adversarial proof pass (before `council`)

Run [interrogate](../../review/references/interrogate.md) on `HEAD` after Stage 2 is clean and **before** starting `council`. Adversaries on different models try to break the change; **only findings proven by an executable run survive** (failing test, repro script, or command output).

- **Skip gate:** skip `interrogate` when the diff carries no executable behavior change (docs, comments, copy, formatting, or inert config values). Always run it for logic, auth, billing, data handling, concurrency, parsers, state machines, migrations, or public API changes. When unsure, run it. Report any skip and its reason.
- **Per round:**
  1. Run `interrogate` against `git merge-base HEAD origin/<base>..HEAD` with the stated intent.
  2. If zero verified findings survive, proceed directly to Stage 4.
  3. For each verified finding: fix the root cause, turn the repro into a focused regression test (when practical), re-run proof and repo checks, commit, and run one fresh `code-review` check on the fix so Standards and Spec stay clean.
- **Loop guard:** cap at **2 interrogate rounds** to prevent infinite ping-pong. Escalate any remaining verified failure via `full-send`'s "Asking the user" rules.

**Done when:** `interrogate` is skipped per the skip gate, or returns zero surviving verified findings on `HEAD` with all checks green.

### 4. `council` loop (until 9/10)

Start [council](../../review/references/council.md) (3 providers at high reasoning effort, scored out of 10 capped at 9) only after Stage 3 is done:

- Include settled decisions from the user, Stage 2 (`code-review`), and Stage 3 (`interrogate`) in the brief so delegates focus on open risks.
- Wait for all active delegates to finish before editing files in the checkout.
- Each round, fix agreed blocking findings, rebut false positives or scope creep with evidence, re-run `no-comments` if new comments were added, re-run proof and repo checks, commit the fixes, and run a fresh round.
- **Loop guard:** cap at **5 rounds**, or stop if a blocking disagreement persists across 2 rounds after rebuttal. Escalate unresolved blockers via `full-send`'s "Asking the user" rules; if three providers are unavailable, report the blocker per `council` rather than substituting.

**Done when:** every council delegate scores **9/10** on `HEAD`, with proof and checks green. Stop at 9/10 and record any remaining non-blocking nits for the final report.

### 5. Ship, babysit, and close the gate

Rejoin `full-stop` (default) or `full-send` from PR filing onward:

1. Rebase onto the latest base branch if needed (re-prove and re-run checks after any rebase) and push the branch.
2. Check whether an open PR already exists for the current branch (`gh pr view`, or REST `pulls?head=<owner>:<branch>&state=open` if GraphQL is rate-limited):
   - **PR exists:** update the PR body in place (preserving existing context, links, and bot blocks; follow active PR-reporting rules when it is not the user's own PR).
   - **No PR exists:** file one ([file-pr](file-pr.md)).
   Shape the PR description with [unslop](unslop.md) and [technical-writing](technical-writing.md), and include:
   - **Proofs** for the final head, with **Before / After** evidence matching the change:
     - **Images** (screenshots) whenever visual/UI proofs exist — embed via uploaded/accessible image URLs (if no image uploader is available, summarize what was captured and note the upload gap).
     - **API calls** (method, endpoint, and redacted request/status/response snippets) for API or backend changes.
     - **Command / test output** (exact checks or failing → passing repro) for logic, CLI, or library changes.
     Redact secrets, tokens, and private details before writing to GitHub.
   - **Review results** (score table following `council` and active PR-reporting rules).
3. Babysit the PR ([babysit-pr](../../babysit/references/babysit-pr/babysit-pr.md)) until CI checks and review bots finish on the live head.
   - When babysitting introduces a **behavior** fix: prove and commit it, re-run Stages 2–4 (`code-review`, `interrogate` if warranted by the fix, and `council`) on the updated diff until clean and 9/10 again, push, refresh the PR body proofs and review table for the new head, and re-verify checks.
   - Comment, doc, formatting, or trivial conflict fixes only need proof and green CI.
4. Close according to mode:
   - **`full-stop` (default):** verify the merge gate passes, confirm the PR is open, not draft, and auto-merge/merge-queue are off; call `unwatch_pull_request` in T3 Code; hand off open and unmerged.
   - **`full-send` (explicit opt-in):** merge once the merge gate passes on the post-council head and confirm GitHub reports it merged.

**Done when:** the live PR head matches the proved, comment-cleaned, `code-review`-clean, `interrogate`-cleared, 9/10 `council`-approved commit, the PR body carries up-to-date unslopped proofs and review results, the merge gate passes, and the PR is either handed off unmerged (`full-stop`) or merged (`full-send`).

## Final report

Return one concise handoff covering:
- Mode (`full-stop` or `full-send`), PR link, final head SHA, and status (open/unmerged or merge commit).
- Proof run on the final head.
- Pre-review cleanup (`no-comments`, `unslop` / `technical-writing` applied or skipped).
- `code-review` summary: reviewer model, rounds, fixes made, and declined items with evidence.
- `interrogate` summary: rounds, verified findings fixed (or skip reason).
- `council` summary: rounds, per-delegate score table, and remaining non-blocking nits.
- Autonomous decisions made and any remaining risks.
