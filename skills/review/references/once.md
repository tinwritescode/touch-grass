---
name: council-once
description: Single-round Opus code review that reports only the score. Trigger this if the user says 'council once' or runs /council-once.
---

# Code review, once

Run exactly one review round with one delegate: Claude Opus at high reasoning
effort. Do not use another model. Start it with the harness's subagent tool (in
Claude Code, the `Agent` tool with `model: "opus"`, `effort: "high"`,
`run_in_background: false`). If Opus is unavailable, say so and stop. Do not
substitute another model.

The role is **code reviewer**: brief the delegate as a code reviewer, and label
the result "Code review" in chat and in anything posted to a PR.

Give the delegate the request and relevant context: the problem, decisions
already settled with the user (marked as not open for debate), the scope, and
the diff. Keep its work read-only. Ask for a score out of 10, capped at 9 (9 =
ready to merge for this scope; do not award 10/10), the findings that block
9/10 with file:line and the minimal fix, and nits marked non-blocking.

## Rules

- One round only. Do not start a second delegate.
- Do not fix findings, edit files, commit, or touch a PR description. Only
  report.
- If the delegate gives no score, write `no score`. Do not invent one.

## Reporting

Start the reply with the score, then the blocking findings, then any
non-blocking nits:

```markdown
**Code review (Claude Opus): 9/10**

Blocking:
- `path/file.ts:12`: <issue>. Fix: <minimal fix>.

Nits (non-blocking):
- ...
```

If nothing blocks, write `Blocking: none`. End with `done`.
