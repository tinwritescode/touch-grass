# Models

Every skill and reference in touch-grass picks models from this file. When another file names a model, it means "the role below"; this file wins if they disagree.

## Targets

| Model | T3 Code (`delegate_task`) | Claude Code native |
| --- | --- | --- |
| GPT 6.2 Sol | `magpie-codex` / `auto/gpt-6.2-sol` (any available `6.2-sol` / `magpie` slug), `reasoningEffort: "high"` | none; inherit the parent if the session runs Sol |
| Gemini 4 Neon | `antigravity` / `gemini-4-neon`, `thought_level: "high"` | none; inherit the parent if the session runs Gemini |
| Claude Opus 5.5 | `claudeAgent` / `claude-opus-5-5`, `effort: "high"` | `Agent` with `model: "opus"`, `effort: "high"` |

In T3 Code, call `orchestrator_capabilities` once per thread before the first `delegate_task`. Use a native subagent when the seat's model and effort match the parent session.

## Roles

| Role | Models, in order |
| --- | --- |
| Code: feature, refactor, bug fix, perf, hillclimb, swarm workers | Sol → Gemini → Opus |
| Judgment and prose: architecture calls, writing, `no-comments`, single judgment reviewers | Opus → Sol → Gemini |
| `review loop` reviewer | Sol → Gemini → Opus |
| `ship` code-review loop (Standards + Spec) | Gemini |
| Panels: `review panel`, `review break` (interrogate), council, arena runners | all three, one seat each |
| `review once` | Opus only |
| Arena cross-judge | first of Sol → Gemini → Opus from a vendor other than the parent's |

## Rules

- Effort is `high` unless the user names another level.
- Claude seats run Opus 5.5. Never Sonnet or Haiku.
- In an ordered role, take the first model that runs. If a model is rejected or fails on quota, billing, or auth, take the next and say so.
- A role with one named model (Gemini for the code-review loop, Opus for `review once`) does not fall back: report the missing model and stop that step.
- A panel drops an unavailable seat and reports it. If no seat can run, skip the step and say why instead of blocking.
- The user's own model choice for a task beats this file.
