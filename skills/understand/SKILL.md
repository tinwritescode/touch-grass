---
name: understand
description: "Pre-code comprehension and scoping router. Use when you want to understand why code exists, check blast radius, sharpen or reframe a fuzzy request, design boundaries, or resolve open product/architecture decisions before writing code."
disable-model-invocation: true
---

# Understand

Go deep before touching code — without wasting context running steps you don't need.

This skill is a **progressive-disclosure triage router** over six focused leaf skills (plus two code-walkthrough helpers). Diagnose which unknowns actually block you right now, load **only** the matching 1–3 leaf skills, run read-only grounding before interactive design/interview, and exit with a decision brief ready for `/full-loop`, `/full-stop`, or `/implement-stop`.

**Do not run all six skills on every task.** A well-scoped, localized bug usually needs `why` or `blast-radius` only. A foggy new feature usually needs `reframe` or `grilling` + `architect`.

## 1. Triage the unknowns (pick only what applies)

Read the user's request and inspect the target area briefly, then map each real gap to its leaf skill:

| Unknown blocking you | Leaf skill to load | Skip when |
|---|---|---|
| **History / intent:** why was this code or constraint built this way? | [why](../why/SKILL.md) | Greenfield code or intent is already documented and unambiguous. |
| **Subsystem mechanics:** how does this area actually work end-to-end? | [how](../how/SKILL.md) or [pstack-teach](../pstack-teach/SKILL.md) | You already know the control flow. |
| **Change safety:** small-looking edit that could break callers, invariants, or edge cases | [blast-radius](../blast-radius/SKILL.md) | Isolated leaf file with zero external callers or state impact. |
| **Unclear problem name:** you can't name what you're building yet; need domain terms and problem framing | [reframe](../reframe/SKILL.md) | The problem statement is already crisp and concrete. |
| **Shallow prompt / spec:** goal is clear, but you want a deeper pro-level formulation with proof criteria | [sharpen](../sharpen/SKILL.md) | You already have a sharp spec/ticket with verification criteria. |
| **Module / boundary shape:** change crosses function, type, or module boundaries | [architect](../architect/SKILL.md) | Localized single-function fix with no interface change. |
| **Unsettled product / design decisions:** ambiguity that code inspection alone cannot settle | [grill-with-docs](../grill-with-docs/SKILL.md) (in a repo) or [grill-me](../grill-me/SKILL.md) / [grilling](../grilling/SKILL.md) (no repo) | Every requirement and tradeoff is already decided. |

State the 1–3 selected skills in one line before loading them (for example: `Selected: why + blast-radius (skipping reframe, sharpen, architect, grilling — scope is concrete and localized)`).

## 2. Run in strict order: Ground → Frame → Decide

Read each selected leaf skill's `SKILL.md` in full before executing it, and follow this order so questions to the human are backed by facts, never guesses:

1. **Ground (read-only evidence first):** run `why`, `how` / `pstack-teach`, and/or `blast-radius`. Facts that exist in git history, code, or runnable checks are the agent's job — never ask the user what you can inspect.
2. **Frame (shape the problem and interface):** run `reframe`, `sharpen`, and/or `architect`. If an empirical choice can be settled by a quick experiment, propose or run [prototype](../prototype/SKILL.md) rather than guessing.
3. **Decide (human-only calls last):** run `grill-with-docs` (or `grill-me` / `grilling`) only for genuine product, UX, or priority decisions that code and experiments cannot settle.

## 3. Exit with a build-ready brief

Do **not** edit production code during `/understand` (unless the user explicitly asked to proceed straight into implementation afterward). Close with a concise handoff ready to pass into `/full-loop`, `/full-stop`, `/implement-stop`, or `/implement`:

- **Goal & problem statement:** crisp 2–3 sentence framing.
- **Verified facts & constraints:** what `why` / `how` / `blast-radius` proved (with file/commit pointers).
- **Proposed shape / boundaries:** interface, types, or callers affected (if `architect` ran).
- **Settled decisions vs. open calls:** decisions confirmed with the user, and any remaining blockers.
- **Recommended next step:** exact command/flow (for example: `/full-loop ...`, `/full-stop ...`, `/implement-stop ...`, or `/prototype ...`).
