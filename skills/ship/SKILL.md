---
name: ship
description: Take work from a request, ticket, or existing PR/branch to a proven, reviewed pull request, stopping at the merge gate unless the user says "full send". Use for "ship", "full loop", "full stop", "full send", "implement <ticket>", "file a PR", "write the PR body", "take over", "modernize", or any build-to-PR work.
---

# Ship

Pick the mode from the user's words, read that reference in full, and follow it. Its links name the other references it needs.

| The user says | Mode | Read |
| --- | --- | --- |
| "full loop", "ship X" | Build, clean, code-review loop, interrogate, council to 9/10, PR, babysit. Stop at the gate | [full-loop](references/full-loop.md) |
| "full stop" | Build, prove, `review loop`, PR, babysit. Stop at the gate | [full-stop](references/full-stop.md), then [full-send](references/full-send.md) |
| "full send" | Same, and merge when the gate passes | [full-send](references/full-send.md) |
| "implement <ticket or spec>" | Test-first build, code-review, PR. Stop at the gate | [implement-stop](references/implement-stop.md) ([implement](references/implement.md), [implement-spec](references/implement-spec.md)) |
| `/night-ship`, "night ship", "ship overnight" | Plan, grill, publish Spec + tracer-bullet tickets, launch a fresh overnight thread that finishes with `full send` (merges when the gate passes) | [night-ship](../night-ship/SKILL.md) |
| "file a PR", "write the PR body" | Open or update the PR only | [file-pr](references/file-pr.md), [pr](references/pr/pr.md) |
| "take over <PR, branch, or thread>" | Adopt existing work, then continue in one of the modes above | [takeover](references/takeover.md) |
| "modernize", "rebase this old PR" | Bring an old PR up to date | [modernize](references/modernize.md) |

Merging needs the words "full send" (or an approved `/night-ship` run, which hands off with `full send`). Anything else stops at the merge gate with the PR open.

## Always

- Build with the `ub-mode` skill and [tight-diffs](references/tight-diffs.md). A step that names a principle means its entry in [principles](references/principles.md).
- Pick every model from [models](../tune/references/models.md).
- Reviews come from the `review` skill. Waiting on CI and bots comes from the `babysit` skill.

## References

- Cleanup before review: [no-comments](references/no-comments.md) (uses the `comment-sicko` agent), [unslop](references/unslop.md), [technical-writing](references/technical-writing.md).
- Fan-out: [arena](references/arena.md) (N candidates, graft the best), [swarm](references/swarm.md) (N workers, one report). Start each worker's brief with [worker](references/worker.md).
- Overnight / unattended runs: [night-ship](../night-ship/SKILL.md) (plan → Spec + tracer-bullet tickets → fresh overnight worktree thread), [show-me-your-work](references/show-me-your-work/show-me-your-work.md) (decision log).
- Playbooks: [feature](references/playbooks/feature.md), [refactoring](references/playbooks/refactoring.md), [visual-parity](references/playbooks/visual-parity.md), [opening-a-pr](references/playbooks/opening-a-pr.md), [shipping](references/playbooks/shipping.md) (stacked PRs).

References use their old skill names for each other. Each old name is a file under some `skills/*/references/`. Cursor tool names map through [cursor-names](../tune/references/cursor-names.md).
