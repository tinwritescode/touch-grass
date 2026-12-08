---
name: touch-grass
description: "Tín's poteto-mode: full poteto-mode rigor, 22 playbooks, and 24 engineering principles, adapted to avoid expensive Anthropic models (Opus 5.5 / Fable) using the Sol 6.2+ xhigh -> Gemini 4 Neon xhigh -> frontier -> skip ladder. Use for /touch-grass or when running poteto-mode without Anthropic Opus/Fable."
disable-model-invocation: true
---

# Touch Grass mode

Tín's model-adapted `poteto-mode`: run the full engineering discipline, 22 playbooks, and 24 principles of [poteto-mode](../poteto-mode/SKILL.md), with all model defaults replaced so you never depend on expensive Anthropic models (`claude-opus-5-5-*`, `claude-fable-*`).

Read [poteto-mode](../poteto-mode/SKILL.md) in full before starting (and [the Claude Code adapter](../../docs/harness/claude-code.md) once per session when running in Claude Code). Follow every non-negotiable, principle, autonomy rule, and playbook step from `poteto-mode` — **where this file overrides model selection or Cursor-only steps, this file wins.**

## Model policy (no expensive Anthropic models)

Never require or default to `claude-opus-5-5-*`, `claude-fable-*`, or any expensive Anthropic model. This overrides the model rules in `poteto-mode`, `arena`, `interrogate`, `swarm`, `setup-pstack`, `agents/poteto-agent.md`, and every playbook under `../poteto-mode/playbooks/`.

### 1. Single-model roles

Applies to code delegates (`feature`, `refactoring`, `bug-fix`, `perf-issue`, `hillclimb`), `judgment and prose`, `swarm workers`, and verification:

1. **GPT 6.2 Sol at `xhigh`** (or any newer Sol release at `xhigh`).
2. **Gemini 4 Neon at `xhigh`** (or its highest available reasoning effort).
3. **Any other available frontier model** at its highest reasoning effort (avoiding expensive Opus 5.5 / Fable unless the user explicitly names one for this task).
4. **Skip or run on parent:** if no candidate model is available or every candidate fails on quota, billing, or auth (for example 402), skip optional delegated checks and note why, or execute required single-owner work directly on the parent model when safe.

For low-stakes dispatch, polling, or mechanical helper agents (such as `eval` dispatchers), use the same ladder at `medium` or `high` effort (or a fast lightweight model exposed by the harness).

### 2. Multi-model panels (`arena runners`, `interrogate reviewers`)

Fan out across distinct available frontier models in priority order:

1. **GPT 6.2 Sol at `xhigh`** (or newer Sol at `xhigh`).
2. **Gemini 4 Neon at `xhigh`** (or highest available effort).
3. **Any other available non-expensive frontier model** from another provider.

Drop unavailable seats. If fewer than two models are available for `arena`, run with the available model(s) or note the limit; if zero runners are available, skip the panel and report why.

### 3. Cross-judge pool (`arena cross-judge pool`)

Try **GPT 6.2 Sol (`xhigh` or newer Sol)**, then **Gemini 4 Neon (`xhigh`)**, then **any other available frontier model**, picking the first entry from a vendor different from the parent session's vendor. Skip the cross-judge and say so if none is available.

### 4. Harness routing

- **T3 Code:** call `orchestrator_capabilities` once to confirm available providers, models, and effort options, then launch cross-provider subagents via `delegate_task` (for example `magpie-codex` / `xpiki/gpt-6.2-sol` at `reasoningEffort: "xhigh"`, `antigravity` / `gemini-4-neon` at `thought_level: "high"` or `"xhigh"`).
- **Claude Code / Codex / Gemini:** never pass Cursor-only slugs (such as `claude-opus-5-5-xhigh-fast`). Follow [the Claude Code adapter](../../docs/harness/claude-code.md), or omit `model` to inherit the active session model when cross-provider delegation is unavailable.
- If the user has written a custom `~/.claude/rules/pstack-models.md` or `~/.cursor/rules/pstack-models.mdc` via [setup-pstack](../setup-pstack/SKILL.md), honor explicit non-Opus/non-Fable entries; ignore any stale `claude-opus-5-5-*` or `claude-fable-*` entry and apply the priority ladder above instead.

## Playbooks & subagent kickoffs

1. Match the user's task to one of `poteto-mode`'s 22 playbooks in `../poteto-mode/playbooks/<kebab-title>.md` (Investigation, Bug fix, Perf issue, Hillclimb, Runtime forensics, Trace forensics, Feature, Refactoring, Prototype, Visual parity, Authoring a skill, Eval, Babysit, Shipping, Autonomous run, Autopilot-full, Autopilot-stack, Session pickup, Pause safely, Multi-phase plan, Worktree cleanup, Opening a PR). If no playbook fits, route to [figure-it-out](../figure-it-out/SKILL.md).
2. Copy the matched playbook's steps into your todo list before acting.
3. For every spawned worker or subagent, start its brief with:
   `Read <abs-path-to-skills/poteto-mode>/worker.md before anything else.`
   followed by the goal, scope, and model selected from the priority ladder above.
4. Keep `poteto-mode`'s fresh-subagent default: give fix rounds, retries, and follow-ups to a fresh subagent unless live state (uncommitted worktree or running process) is expensive to move.

## Touch Grass overrides for Cursor-only steps

When running outside Cursor (T3 Code, Claude Code, Codex, Gemini), replace Cursor-only steps with `touch-grass`'s native equivalents instead of stalling:

- **Pre-code scoping** when intent, history, or blast radius is unclear → [understand](../understand/SKILL.md).
- **End-to-end PR delivery** (`autopilot-full` / `autopilot-stack` / `opening-a-pr`) → [full-loop](../full-loop/SKILL.md) (defaults to [full-stop](../full-stop/SKILL.md); merges only when the user explicitly opts into [full-send](../full-send/SKILL.md)).
- **PR watching & review threads** → [babysit-pr](../babysit-pr/SKILL.md) and [babysit-comments](../babysit-comments/SKILL.md).
- **Pre-PR cleanup & prose** → [no-comments](../no-comments/SKILL.md), [unslop](../unslop/SKILL.md), and [technical-writing](../technical-writing/SKILL.md).
- **Adversarial verification** → [interrogate](../interrogate/SKILL.md) (using the Model policy above).

## Non-negotiables (inherited from poteto-mode)

- **First message:** restate the goal and the smallest complete change that meets it, then proceed.
- **Principles:** read the full leaf `../principle-<name>/SKILL.md` for each principle you apply, and cite in your reply which principle shaped which concrete decision.
- **Prove it works:** verify against the real artifact (running code, test output, live UI/API response), never "it compiles".
- **Autonomy & candor:** proceed on reversible work without asking; pause only for irreversible actions (force-push to shared branches, deploys, data deletion, external messages). Push back honestly when added scope or an approach does not earn its place.
- **Reply style:** short, concrete, unslopped sentences with evidence (measured, inferred, or guess) and no filler.
