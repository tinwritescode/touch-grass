---
name: night-ship
description: Plan, grill, publish a spec + tracer-bullet tickets, and launch a fresh overnight T3 Code thread to implement, review, and full-send (merge) them.
disable-model-invocation: true
---

# Night Ship (`plan → spec + tickets → fresh overnight full-send thread`)

Turn an idea or triage sweep into a published Spec + tracer-bullet task graph, then hand implementation off across a **real context boundary** by launching a fresh T3 Code worktree thread to build, review, babysit, and **`full send` (merge)** overnight. Keeps planning sharp inside this window and gives the overnight runner a clean smart zone.

## Steps

### 1. Gather facts and settle the plan (skip grilling if already settled)

- Run `git fetch origin` and resolve the repo's default base via `git symbolic-ref refs/remotes/origin/HEAD` (e.g. `origin/staging` or `origin/main`).
- Read `CLAUDE.md` / `AGENTS.md`, `GLOSSARY.md`, relevant `docs/adr/`, and `docs/agents/issue-tracker.md` (if present; configure via [setup-tracker](../plan/references/setup-tracker/setup-tracker.md) if missing). Inspect code directly against `origin/<base>` with `git show` / `git grep` (dispatch `research` subagents for broad lookups; read directly from git rather than creating throwaway audit worktrees).
- If open design or scope decisions remain, run [grilling](../understand/references/grilling.md) rounds (frontier questions with recommended answers) until the frontier is empty. If the conversation already settled the plan, skip interviewing and synthesize directly.

**Done when:** every factual question is verified against `origin/<base>` and zero design decisions remain open.

### 2. Confirm testing seams and tracer-bullet breakdown in one gate

Present both together in a single turn for user approval:
1. **Testing seams** ([to-spec](../plan/references/to-spec.md)): prefer existing high-level seams that verify observable behavior, honoring repo test policies (e.g. unit/component/HTTP/migration checks instead of E2E when E2E is excluded).
2. **Tracer-bullet tickets** ([to-tickets](../plan/references/to-tickets.md)): a numbered list with **Title**, **Blocked by**, and end-to-end **What it delivers** — each vertical slice sized for one fresh context window, using `GLOSSARY.md` vocabulary and free of brittle file paths or code snippets.

Wait for explicit user confirmation before publishing or launching. State clearly that confirming launches the overnight thread in **`full send`** mode (it will merge the PR into `<base>` once proof, review, and CI/bots pass, unless the user asks to stop at the merge gate instead).

**Done when:** the user approves the seams, ticket granularity, blocking edges, and overnight `full send` handoff.

### 3. Publish Spec and Tickets to the issue tracker

- Follow the repo's configured tracker (`docs/agents/issue-tracker.md`, defaulting to GitHub Issues via `gh` when on a GitHub repo). Verify target repo ownership (`gh repo view --json nameWithOwner`) before creating issues.
- Publish the parent **Spec** using the [to-spec](../plan/references/to-spec.md) template with the `ready-for-agent` label.
- Publish tickets in dependency order (blockers first) using the [to-tickets](../plan/references/to-tickets.md) template, `ready-for-agent` label, native parent linkage (`--parent <spec>`), and native blocking edges (`--blocked-by <ids>`).
- Call `link_issue` on the Spec and every created ticket when available.

**Done when:** the Spec and all tickets are published with accurate parent/blocking edges and linked to the thread.

### 4. Launch a fresh overnight thread

Start implementation in a **new top-level worktree thread** so the overnight run begins with a clean context window:
- Resolve `baseRef` from `origin/HEAD` (unless the user chose another base).
- Load `t3_thread_launch` via `tool_search` if deferred, then call it with:
  - `title`: `"Overnight: Implement Spec #<SPEC> — <short topic>"`
  - `workspaceStrategy`: `{ "type": "worktree", "baseRef": "origin/<base>", "startFromOrigin": true }`
  - `message`: a concise kickoff prompt instructing the new thread to run [implement-spec](../ship/references/implement-spec.md) (`/implement-spec #<SPEC>`) end-to-end and finish with [full-send](../ship/references/full-send.md) (`full send`) until every ticket in the graph is completed, reviewed, verified, and merged into `<base>`, carrying forward the repo's concrete guardrails extracted from `CLAUDE.md` / `AGENTS.md`:
    - Base the integration branch and every implementer worktree on `origin/<base>` and target the PR at `<base>`.
    - Run [code-review](../review/references/code-review.md) (`/code-review`) on the integration branch, fix all confirmed findings, prove the final head, and remove every temporary implementer worktree.
    - Babysit the PR ([babysit-pr](../babysit/references/babysit-pr/babysit-pr.md)) until required CI checks and review bots are green on the final head, then **merge into `<base>` under `full send`** using the repo's allowed merge method (never `--admin` or bypassing branch protection) — unless the user explicitly asked at Step 2 to stop at the merge gate.
    - Leave live servers / production deploys untouched unless explicitly authorized, and respect repo test constraints (e.g. focused unit/component/migration checks), model-selection rules, and confidentiality boundaries.
- If `t3_thread_launch` is unavailable in the active harness, output the ready-to-paste kickoff prompt for a fresh thread instead.

**Done when:** the overnight thread is launched and the user receives the Spec link, ticket summary, and the new thread's verbatim `link` (or ready-to-paste prompt fallback).
