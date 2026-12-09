---
name: tight-diffs
description: Use when making code changes, reviewing diffs, preparing PRs, or when the user asks to minimize changes, keep a diff tight, reduce review noise, avoid refactors, preserve existing patterns, or make the least risky targeted patch.
---

# Tight Diffs

Minimize change surface. Make the smallest intentional diff that solves the requested task.

## Core Rules

- Change only what is needed for the requested outcome.
- Preserve existing structure, naming, style, imports, and formatting unless the touched code requires a local adjustment.
- Avoid unrelated refactors, renames, file moves, architecture changes, cleanup, lint churn, and mass formatting.
- Keep new code inside the relevant feature, module, or component boundary.
- Prefer incremental edits to rewrites.
- Reuse existing utilities, components, hooks, services, and patterns before adding new abstractions.
- Avoid new dependencies unless the task cannot be solved reasonably without them.
- Do not change behavior outside the requested scope.
- Maintain backward compatibility when possible.
- Preserve blame history readability by avoiding broad reordering or formatting-only edits.

## Implementation Workflow

1. Identify the narrowest file, function, component, or layer that can solve the task.
2. Patch that smallest layer first.
3. Extend existing logic in place when it is clear and safe.
4. Add abstractions only when they remove real local complexity or match an existing project pattern.
5. Keep tests focused on the changed behavior and nearby risk.
6. After editing, inspect the diff and remove accidental noise.

## Avoid

- Touching unrelated files or shared utilities for convenience.
- Moving code just to make it look cleaner.
- Rewrapping lines or changing import order unless the formatter or modified code requires it.
- Renaming variables, props, functions, or files unless the requested change depends on it.
- Rewriting working logic when a local patch is enough.
- Fixing nearby unrelated issues while implementing the requested task.

## Review Checklist

Before finalizing, ask:

- Is every changed line necessary?
- Are any changes formatting-only?
- Did the diff touch unrelated logic?
- Can the same result be achieved with fewer edits?
- Is the intent obvious to a reviewer?
- Does this minimize regression risk?

If the answer exposes noise, tighten the diff before final response.
