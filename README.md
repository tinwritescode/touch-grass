![touch-grass](assets/touch-grass-banner.svg)

# touch-grass

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Agent skills built so you can start a coding agent, walk away, and come back to a verified pull request.

There are twelve skills. Eight of them route to the reference that fits your words, so the agent loads one short file rather than a catalog of 120. `/ask-tin` and `/night-ship` are user-invoked (zero context load) for picking a skill or launching an overnight spec-to-PR run.

## Install

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
cd ~/Coding/side/touch-grass
./scripts/install.sh --dry-run
./scripts/install.sh            # or --target codex | gemini | all
```

The installer symlinks each skill into `~/.claude/skills` and each agent into `~/.claude/agents`. It is idempotent. It also removes links to skills this repo no longer ships, so upgrading from the 120-skill layout leaves no dead entries. It never touches a folder that is not a symlink.

## Skills

| Skill | Use it to | Say |
| --- | --- | --- |
| [`ask-tin`](skills/ask-tin/SKILL.md) | Ask which skill or mode fits your situation (user-invoked, zero context load) | `/ask-tin <what you're trying to do>` |
| [`night-ship`](skills/night-ship/SKILL.md) | Plan, grill, publish Spec + tracer-bullet tickets, and launch a fresh overnight T3 Code thread that finishes with `full send` (user-invoked, zero context load) | `/night-ship <idea or triage>` |
| [`ship`](skills/ship/SKILL.md) | Take a request, ticket, or PR to a proven, reviewed PR. Merges only on "full send" | "full loop add rate-limit headers", "full stop", "full send", "implement LIN-412", "take over #88" |
| [`review`](skills/review/SKILL.md) | Review a diff: fix loop, Standards + Spec, 3-model panel, Opus score, adversarial break, curl proof | "sol loop", "code review", "review panel", "council once", "interrogate", "curl matrix" |
| [`understand`](skills/understand/SKILL.md) | Learn why and how before you change, check blast radius, shape boundaries, grill open decisions | "why does billing retry twice", "what breaks if", "grill me", "architect this" |
| [`debug`](skills/debug/SKILL.md) | Reproduce, find the root cause, fix it, prove it. Bugs, perf, hillclimbs, evals | "debug this", "why is this slow", "hillclimb p95" |
| [`plan`](skills/plan/SKILL.md) | Specs, tickets, multi-session plans, triage | "write a spec", "break this into tickets", "wayfinder" |
| [`babysit`](skills/babysit/SKILL.md) | Watch PRs through CI and bots, answer teammates' comments | "babysit #120", "babysit comments" |
| [`session`](skills/session/SKILL.md) | Catch up, restate, recall, hand off, pause, reflect | "catch me up", "bro", "handoff", "reflect" |
| [`tune`](skills/tune/SKILL.md) | Models, rule sync, skill writing, guardrails, verification skills | "sync agent rules", "correct", "git guardrails" |
| [`pr-review-bot`](skills/pr-review-bot/SKILL.md) | Review teammates' PRs that request you, from a launchd poller | "set up pr-review-bot" |
| [`ub-mode`](skills/ub-mode/SKILL.md) | The always-on coding rules: make it work, make it right, follow practice | applies to every code change |

```mermaid
flowchart LR
    U["understand"] --> S["ship"]
    D["debug"] --> S
    P["plan"] --> NS["night-ship"]
    NS --> S
    P --> S
    S --> R["review"]
    R --> S
    S --> B["babysit"]
    B -->|"full send"| M["merged"]
    B -->|default| G["open at merge gate"]
```

## Examples

Start with the top prompts below, or open [**`EXAMPLES.md`**](EXAMPLES.md) for **all 74 available examples** ranked from everyday drivers down to one-time setup.

| Rank | Say | Skill / Mode |
| --- | --- | --- |
| 1 | `full loop add rate-limit headers to /v1/events` | [`ship` → `full-loop`](skills/ship/references/full-loop.md) |
| 2 | `/ask-tin I have a flaky billing webhook and an old PR` | [`ask-tin`](skills/ask-tin/SKILL.md) |
| 3 | `/night-ship split monolith auth into tracer-bullet tickets and run overnight` | [`night-ship`](skills/night-ship/SKILL.md) |
| 4 | `full stop fix pagination off-by-one on GET /orders` | [`ship` → `full-stop`](skills/ship/references/full-stop.md) |
| 5 | `implement LIN-412` | [`ship` → `implement-stop`](skills/ship/references/implement-stop.md) |
| 6 | `sol loop` | [`review` → `sol-loop`](skills/review/references/sol-loop.md) |
| 7 | `babysit #120` / `babysit comments` | [`babysit`](skills/babysit/SKILL.md) |
| 8 | `review panel on #214` | [`review` → `panel`](skills/review/references/panel.md) |
| 9 | `debug why checkout throws 500 when coupon is expired` | [`debug`](skills/debug/SKILL.md) |
| 10 | `how does session refresh work?` / `grill me on permissions` | [`understand`](skills/understand/SKILL.md) |

See [EXAMPLES.md](EXAMPLES.md) for every mode, playbook, and CLI command ranked by typical usage.

## Layout

```text
EXAMPLES.md                        all available examples, ranked by everyday usage
skills/<skill>/SKILL.md            router: pick the mode, read one reference
skills/<skill>/references/*.md     the procedures, named after the skills they used to be
skills/tune/references/models.md   which model runs which role, for every skill
skills/ship/references/principles.md   the 24 engineering principles, one file
agents/comment-sicko.md            subagent used by ship's comment cleanup
scripts/install.sh                 symlink installer and pruner
scripts/check-skills.py            frontmatter, nested-SKILL.md, and link checks across every file
```

References keep their old skill names, so a line like "run the `sol-loop` skill" means `skills/review/references/sol-loop.md`.

The `review` endpoint modes read service profiles from `skills/review/references/endpoint-matrix/profiles/<repo>/`. Git ignores that folder because profiles hold service keys. Keep yours there locally.

## Models

[`models.md`](skills/tune/references/models.md) is the one place that picks models. Code work runs on GPT 6.2 Sol, then Gemini 4 Neon, then Claude Opus 5.5. Judgment and prose run on Opus first. Panels seat all three. Claude seats use Opus, never Sonnet or Haiku.

## Verify

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
python3 -m unittest -v skills/pr-review-bot/scripts/test_pr_review_bot.py
```

## Credits

MIT. Adapted from tstack, AI Hero skills, pstack, and ub-mode. See [NOTICE.md](NOTICE.md).
