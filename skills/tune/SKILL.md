---
name: tune
description: Tune the agent setup. Pick models, sync rules across harnesses, write or prune skills and agent docs, turn repeated mistakes into checks, add git guardrails and pre-commit hooks, build verification skills, clean up worktrees, or walk a human through manual steps. Use for "which model", "sync agent rules", "automate me", "correct", "no prose", "git guardrails", "pre-commit", "verification skill", "worktree cleanup", "wizard", or editing a SKILL.md, AGENTS.md, or CLAUDE.md.
---

# Tune

| The user wants | Read |
| --- | --- |
| Which model runs which role | [models](references/models.md) |
| `~/.claude/CLAUDE.md` mirrored into Codex and Gemini | [sync-agent-rules](references/sync-agent-rules.md) |
| Their working style captured as a skill | [automate-me](references/automate-me.md) |
| A repeated agent mistake made impossible (architecture, types, lint, test) | [correct](references/correct.md) |
| Agent-facing prose replaced by checks, and the rest pruned | [no-prose](references/no-prose.md) |
| A skill, AGENTS.md, or CLAUDE.md written or edited | [writing-for-agents](references/writing-for-agents/writing-for-agents.md), [authoring-a-skill](references/playbooks/authoring-a-skill.md) |
| Dangerous git commands blocked by a hook | [git-guardrails](references/git-guardrails-claude-code/git-guardrails-claude-code.md) |
| Husky and lint-staged pre-commit hooks | [setup-pre-commit](references/setup-pre-commit.md) |
| A project skill that drives the app like a user | [create-verification-skill](references/create-verification-skill/create-verification-skill.md), then [maintain-verification-skill](references/maintain-verification-skill.md) |
| Stale worktrees found and removed | [worktree-cleanup](references/playbooks/worktree-cleanup.md) |
| A bash wizard for steps only a human can do | [wizard](references/wizard/wizard.md) |

References that came from pstack use Cursor tool names. Map them with [cursor-names](references/cursor-names.md).
