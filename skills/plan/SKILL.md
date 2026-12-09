---
name: plan
description: Turn a conversation or a large goal into a spec, tickets, or a multi-session plan on the issue tracker, and triage incoming issues. Use for "write a spec", "break this into tickets", "plan this migration", "wayfinder", "figure it out", "triage", "questionnaire", or work too big for one session.
---

# Plan

| The user wants | Read |
| --- | --- |
| A spec from what was already discussed | [to-spec](references/to-spec.md) |
| Tickets with blocking edges | [to-tickets](references/to-tickets.md) |
| A plan for work bigger than one session, resolved ticket by ticket | [wayfinder](references/wayfinder.md) |
| An auditable playbook for a large or unusual change | [figure-it-out](references/figure-it-out.md), [multi-phase-plan](references/playbooks/multi-phase-plan.md) |
| Issues and external PRs sorted and turned into agent-ready briefs | [triage](references/triage/triage.md) |
| A decision only someone else can answer | [to-questionnaire](references/to-questionnaire.md) |

Run [setup-tracker](references/setup-tracker/setup-tracker.md) once per repo before the tracker references: it sets the issue tracker, triage labels, and domain-doc layout they read.

To build what the plan produces, use the `ship` skill (`implement <ticket>`). To settle open questions before planning, use the `understand` skill.
