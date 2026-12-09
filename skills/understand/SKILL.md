---
name: understand
description: Understand before you change. Learn why code exists and how it works, check what a change could break, name and sharpen a fuzzy request, sketch module boundaries, prototype a design question, research primary sources, or grill the user on decisions only they can make. Use for "why does X", "how does X work", "what breaks if", "where should this live", "reframe", "sharpen", "architect", "grill me", "prototype", "research", "explain this", or domain terms, glossaries, and ADRs.
---

# Understand

Load only the 1 to 3 references that match what actually blocks you. A localized bug usually needs `why` or `blast-radius` alone. A foggy feature usually needs `reframe` or `grilling`, then `architect`.

## 1. Pick the unknowns

| Unknown | Read | Skip when |
| --- | --- | --- |
| Why the code or a constraint is this way | [why](references/why.md) | The intent is documented and clear |
| How the area works end to end | [how](references/how.md), or [explain](references/explain.md) to teach it to the user | You already know the control flow |
| What a change could break beyond the diff | [blast-radius](references/blast-radius.md) | A leaf with no callers or shared state |
| What to call the problem | [reframe](references/reframe.md) | The problem is already named |
| A shallow prompt that needs depth and proof criteria | [sharpen](references/sharpen.md) | The spec already says how to verify it |
| Types, signatures, and module boundaries | [architect](references/architect.md), [codebase-design](references/codebase-design/codebase-design.md) | One function, no interface change |
| Where the codebase could be deeper | [improve-codebase-architecture](references/improve-codebase-architecture/improve-codebase-architecture.md) | |
| A design question an experiment can settle | [prototype](references/prototype/prototype.md) | |
| Facts from outside the repo | [research](references/research.md) | |
| Product, UX, or priority calls only the user can make | [grilling](references/grilling.md); in a repo, add [domain-modeling](references/domain-modeling/domain-modeling.md) to record the glossary and ADRs | Every tradeoff is settled |
| A vague task with unclear scope | [investigation](references/playbooks/investigation.md) | |

Say in one line which you picked and which you skipped.

## 2. Run them in order: Ground, Frame, Decide

1. **Ground** with read-only evidence: `why`, `how`, `blast-radius`, `research`. Never ask the user what you can read in code, history, or a run.
2. **Frame** the problem and its interface: `reframe`, `sharpen`, `architect`, `prototype`.
3. **Decide** last: `grilling` only for calls that code and experiments cannot settle.

## 3. Exit with a brief

Do not edit production code here unless the user asked you to continue into the build. End with:

- **Goal:** the problem in 2 or 3 sentences.
- **Facts:** what you proved, with file and commit pointers.
- **Shape:** the interfaces, types, or callers affected.
- **Decisions:** settled calls and the ones still open.
- **Next:** the exact command, such as `ship full loop ...`, `ship implement ...`, or `debug ...`.
