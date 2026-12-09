---
name: review
description: Review a diff, branch, or PR and report or fix findings. Modes are a single-reviewer fix loop, a two-axis Standards and Spec review, a 3-model scored panel, a one-shot Opus score, an adversarial break pass, and a real-curl endpoint proof. Use for "review", "code review", "sol loop", "council", "council once", "review panel", "interrogate", "adversarial review", "curl matrix", or "prove this branch locally".
---

# Review

Pick the mode, read that reference in full, and follow it.

| The user says | Mode | Read |
| --- | --- | --- |
| "sol loop", "review and fix my diff" | `loop`: one reviewer, fix findings, up to 3 rounds | [sol-loop](references/sol-loop.md) |
| "code review", "review since X" | `standards`: two parallel reviewers, Standards and Spec | [code-review](references/code-review.md) |
| "review panel" | `panel`: 3 providers, each runs code-review then interrogate | [panel](references/panel.md) |
| "council" | `council`: 3 providers, scored out of 10 (max 9), repeat until 9/10 | [council](references/council.md) |
| "council once" | `once`: one Opus round, score only | [once](references/once.md) |
| "interrogate", "try to break this" | `break`: adversaries keep only findings proven by a real run | [interrogate](references/interrogate.md) |
| "curl matrix", "test changed endpoints" | `endpoints`: boot the app on a fresh DB and curl every changed endpoint | [endpoint-matrix](references/endpoint-matrix/endpoint-matrix.md) |
| "prove this branch locally", "local test report" | `proof`: the endpoint matrix plus a stricter proof bar and report | [endpoint-proof](references/endpoint-proof/endpoint-proof.md) |

With no mode named: use `loop` for your own uncommitted work, `panel` for someone else's PR, and `break` when the diff touches auth, money, data loss, or concurrency.

## Always

- Pick every reviewer from [models](../tune/references/models.md).
- Reviewers are read-only. Do not edit the checkout while a reviewer reads it.
- Label results "Code review" in chat and on PRs. Score out of 10, capped at 9. Write `no score` when a reviewer gives none.
- `endpoints` profiles live in `references/endpoint-matrix/profiles/<repo>/`, which git ignores because they hold service keys. Copy one in before the first run.
