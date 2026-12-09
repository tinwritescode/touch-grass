---
name: debug
description: Find and fix the root cause of a bug, a perf regression, or a bad number, with a reproduction loop and proof. Use for "debug", "diagnose", "why is this broken/throwing/failing/slow", "fix this bug", "make it faster", "hillclimb", "profile", "trace", "eval", or a request for a regression test.
---

# Debug

Start with [diagnosing-bugs](references/diagnosing-bugs/diagnosing-bugs.md): build a loop that reproduces the problem before you change code. Then follow the playbook for the kind of problem.

| Problem | Read |
| --- | --- |
| Wrong behavior, crash, failing test | [bug-fix](references/playbooks/bug-fix.md) |
| Slow, janky, too much memory | [perf-issue](references/playbooks/perf-issue.md), and vet every number with [benchmark-checklist](references/benchmark-checklist.md) |
| Push a metric up step by step | [hillclimb](references/playbooks/hillclimb.md) |
| Evidence lives in a running process or logs | [runtime-forensics](references/playbooks/runtime-forensics.md) |
| Evidence lives in a trace or profile | [trace-forensics](references/playbooks/trace-forensics.md) |
| Measure whether a change helps, with blinded trials | [eval](references/playbooks/eval.md) |

## Tests

- Write the failing test first when the bug has a cheap local test target: [regression-test](references/regression-test.md).
- For new behavior built test-first, use red-green-refactor: [tdd](references/tdd/tdd.md).
- Skip the test when an honest one is impractical, and say why.

## Always

- Fix the root cause, per `fix-root-causes` in [principles](../ship/references/principles.md). A guard that hides a crash is not a fix.
- Pick models from [models](../tune/references/models.md).
- When the fix is ready to ship, continue with the `ship` skill.
