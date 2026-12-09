![touch-grass](../../assets/touch-grass-banner.svg)

# touch-grass

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](../../LICENSE)
[![Skills: 120](https://img.shields.io/badge/skills-120-2ea44f.svg)](#完整技能目录)
[![Upstreams: 4](https://img.shields.io/badge/upstream%20stacks-4-6f42c1.svg)](#集成的上游技能栈)

[English](../../README.md) · [Tiếng Việt](README.vi.md) · **简体中文** · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [贡献翻译](CONTRIBUTING.md)

精选的 Agent 技能集，让你启动编程 Agent 后可以放心离开，回来时直接验收经过验证的 Pull Request，而非粗糙的低质代码。

`touch-grass` 整合了来自四个上游仓库（`tstack`、`pstack`、`mattpocock/skills` 和 `ub-mode`）的 120 项技能、Tín 的日常编排工作流，以及一套确定性的三方合并（3-way merge）更新机制——在持续同步各上游技能栈的同时，完整保留本地定制。

## 快速开始

克隆仓库并运行幂等安装脚本。

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
cd ~/Coding/side/touch-grass
./scripts/install.sh --dry-run
./scripts/install.sh
```

安装脚本会将全部 120 项技能通过符号链接挂载到 `~/.claude/skills`，并将内置的子 Agent 定义链接到 `~/.claude/agents`。它会自动迁移旧版 `tinwritescode/skills` 的符号链接，并在检测到独立的 `pstack` 插件缓存可能导致技能重复时发出警告。

如需一次性安装到 Claude Code、Codex 和 Gemini：

```sh
./scripts/install.sh --target all
```

`--target` 支持的值包括 `claude`（默认）、`codex`、`gemini` 和 `all`。传入 `--force` 可替换指向其他路径的现有符号链接。已有的非符号链接目录不会被覆盖。

## Touch Grass 工作流原理

```mermaid
flowchart LR
    A["/understand<br/>调研、定界、决策"] --> B["ub-mode + /tdd<br/>最小化可验证改动"]
    B --> C["阶段 1：清理<br/>no-comments + unslop"]
    C --> D["阶段 2：code-review<br/>规范与规格循环审查"]
    D --> E["阶段 3：interrogate<br/>基于实证的对抗排查"]
    E --> F["阶段 4：council<br/>三方模型评审至 9/10"]
    F --> G["阶段 5：交付<br/>PR + babysit-pr"]
    G --> H{"模式"}
    H -->|默认| I["full-stop<br/>停在合并门禁前"]
    H -->|显式开启| J["full-send<br/>检查通过后自动合并"]
```

绝大多数开发任务遵循以下四个步骤：

1. 当需求意图、历史背景、系统边界或影响范围尚不明确时，先运行 [`/understand`](../../skills/understand/SKILL.md)。它只会按需加载解决当前未知问题所需的 1 到 3 个子技能。
2. 使用 [`ub-mode`](../../skills/ub-mode/SKILL.md) 和 [`/tdd`](../../skills/tdd/SKILL.md)，以小步、可验证的增量方式完成开发。
3. 将交付流程交给 [`/full-loop`](../../skills/full-loop/SKILL.md)。它会自动清理冗余注释与文档套话，循环执行 `code-review` 直至规范（Standards）与规格（Spec）全部达标，在正式评审前运行 `interrogate` 捕获可复现的缺陷，通过 `council` 迭代至 9/10，附带修改前后的验证证据提交或更新 PR，并持续运行 `babysit-pr` 直至 CI 与机器人检查全部完成。
4. 借助 [`/babysit-pr`](../../skills/babysit-pr/SKILL.md)、[`/babysit-comments`](../../skills/babysit-comments/SKILL.md) 和 [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md)，无人值守地持续推进 PR 与团队评审。

## 常用命令速查

可将下表作为日常命令速查表。

| 适用场景 | 执行命令 |
|---|---|
| 不确定哪项技能适合当前任务 | `/ask-tin I need to refactor auth middleware without breaking mobile clients` |
| 编码前需要厘清历史背景、影响范围、系统边界或收窄需求 | `/understand why does billing retry twice and what breaks if I change the window?` |
| 在不依赖 Opus/Fable 的前提下运行完整 `poteto-mode` 剧本（性能调优、指标爬坡、故障溯源、视觉一致性、自主执行） | `/touch-grass trace why list scroll janks at 60fps, fix the root cause, and prove the gain` |
| 启动自主开发流程，完成后保留 PR 处于待合并状态 | `/full-loop add rate-limit headers to /v1/tokens and prove with curl` |
| 启动自主开发流程，并允许 Agent 在检查全部通过后自动合并 | `/full-loop full-send fix the off-by-one pagination bug in listOrders` |
| 使用 `sol-loop` 评审的更轻量自主流程，在合并前停止 | `/full-stop update webhook signature verification` |
| 仅做聚焦的迭代式代码审查，不触发 PR 生命周期 | `/sol-loop review my uncommitted diff` |
| 结合 `tdd` 和 `code-review` 按工单进行测试先行开发，提交 PR 后停止 | `/implement-stop LIN-412` |
| 使用对抗模型审查高风险改动，仅保留经实证复现的缺陷 | `/interrogate review this branch before I open the PR` |
| 在提交 PR 或 RFC 前清除流水账式注释与 AI 腔废话 | `/no-comments`，然后执行 `/unslop` 和 `/technical-writing` |
| 查找你名下 PR 和 Linear 工单中尚未回复的队友评论 | `/babysit-comments` |
| 为请求你审查的队友 PR 配置自动代码审查 | `/pr-review-bot` |
| 将反复出现的 Agent 纠偏沉淀为 lint、类型或 CI 检查 | `/correct` |
| 从 `tstack`、`pstack`、`aihero` 和 `ub-mode` 拉取上游更新 | `/update-stacks` |

## Touch Grass 核心技能

以下 9 项技能由 `touch-grass` 直接维护，在上游同步时永远不会被覆盖。

| 技能 | 用途 |
|---|---|
| [`/touch-grass`](../../skills/touch-grass/SKILL.md) | Tín 定制版 `poteto-mode`：包含全部 22 套工程剧本与 24 条工程原则，适配后无需依赖昂贵的 Anthropic Opus 5.5 与 Fable 模型，改用 Sol 6.2+ `xhigh`、Gemini 4 Neon `xhigh`、其他前沿模型、自动跳过的优先级阶梯。 |
| [`/ask-tin`](../../skills/ask-tin/SKILL.md) | 覆盖 `touch-grass` 全部 120 项技能的路由器。自动读取选定技能的 `SKILL.md` 并返回可直接运行的提示词。 |
| [`/understand`](../../skills/understand/SKILL.md) | 渐进式披露的编码前路由器，统筹 `why`、`how`、`pstack-teach`、`blast-radius`、`reframe`、`sharpen`、`architect`，以及 `grill-with-docs` 或 `grilling`。始终严格按“调研（Ground）→ 定界（Frame）→ 决策（Decide）”顺序执行。 |
| [`/full-loop`](../../skills/full-loop/SKILL.md) | 端到端交付流水线，串联 `full-stop` 或 `full-send`、`no-comments`、`unslop`、`technical-writing`、`code-review`（Gemini 4 Neon）、`interrogate`（上限 2 轮，非行为改动自动跳过）、`council`（达到 9/10 即止）以及 `babysit-pr`。 |
| [`/implement-stop`](../../skills/implement-stop/SKILL.md) | 工单驱动的 TDD 工作流（`tdd` 加 `code-review`），负责提交并跟进 PR，最终停在合并门禁前。 |
| [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md) | 基于 Launchd 与 T3 Code 的轮询服务，自动审查请求你 Review 的队友 PR 并持续观察 CI 检查。单元测试位于 [`scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py)。 |
| [`/babysit-comments`](../../skills/babysit-comments/SKILL.md) | 扫描开放中的 PR 与关联的 Linear 工单，找出未回复的队友评论，随后修复、回复或请求你的决策。 |
| [`/sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md) | 将 `~/.claude/CLAUDE.md` 及其引用的文档转换为 `~/.codex/AGENTS.md` 和 `~/.gemini/GEMINI.md`。 |
| [`/update-stacks`](../../skills/update-stacks/SKILL.md) | 运行 [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) 检查并三方合并四个上游仓库的更新，同时保留本地覆盖修改。 |

## 模型优先级阶梯

`touch-grass` 不要求使用 `claude-opus-5-5` 或 `claude-fable-5-2` 等高成本 Anthropic 模型。在 [`/sol-loop`](../../skills/sol-loop/SKILL.md)、[`/full-send`](../../skills/full-send/SKILL.md) 以及内置的 `pstack` 技能（`poteto-mode`、`arena`、`interrogate`、`swarm`、`setup-pstack`、`agents/poteto-agent.md` 及 `poteto-mode` 剧本）中，子 Agent 与评审模型统一遵循以下优先级阶梯：

1. **`xhigh` 推理强度的 GPT 6.2 Sol**（或任何更新版本的 Sol `xhigh`）。
2. **`xhigh` 推理强度的 Gemini 4 Neon**（或其可用的最高推理强度）。
3. **其他任意可用的前沿模型**，启用其最高推理强度；在评审与交叉裁决阶段优先选用与主会话不同厂商的模型。
4. **优雅跳过。** 如果没有可用的候选模型，或所有候选模型均因配额、计费或鉴权问题失败，则跳过该可选步骤或评审席位并说明原因，而不阻塞整个流程。

## 集成的上游技能栈

仓库中的每项技能均存放于 `skills/<name>/SKILL.md`，并由 [`upstream/manifest.json`](../../upstream/manifest.json) 统一追踪。

| 技能栈 | 上游仓库 | 技能数 | 本地处理方式 |
|---|---|---:|---|
| `touch-grass` | 本仓库 | 9 | 直接维护，上游同步时永不覆盖。 |
| `tstack` | [`t3dotgg/tstack`](https://github.com/t3dotgg/tstack) | 10 | 保留对 `sol-loop`、`full-send`、`council` 和 `leaving-pr-comments` 的本地覆盖。 |
| `aihero` | [`mattpocock/skills`](https://github.com/mattpocock/skills) | 40 | 收录 `engineering`、`productivity`、`misc` 和 `in-progress` 下的全部活跃技能，排除已弃用技能。 |
| `pstack` | [`cursor/plugins`](https://github.com/cursor/plugins) (`harness/pstack/claude-code`) | 60 | 同步集成 `agents/` 与 `docs/`。默认模型已适配至 `touch-grass` 优先级阶梯。同名冲突自动重命名：`tdd` 改为 `pstack-tdd`，`teach` 改为 `pstack-teach`。 |
| `ub-mode` | [`unclebob/ub-mode`](https://github.com/unclebob/ub-mode) | 1 | 保留本地自动触发规则覆盖。 |

总计：**120 项技能**、2 个子 Agent（`agents/comment-sicko.md`、`agents/poteto-agent.md`）以及 Claude Code 适配器（`docs/harness/claude-code.md`）。

### 命名冲突处理

`mattpocock/skills` 与 `pstack` 均包含名为 `tdd` 和 `teach` 的技能。`touch-grass` 完整保留了两个版本，互不覆盖：

- `skills/tdd` 与 `skills/teach` 来自 `mattpocock/skills`，因为 `implement`、`implement-spec`、`implement-stop` 和 `ask-matt` 直接依赖它们。
- `pstack` 中用于缺陷回归测试的 TDD 技能和代码讲解技能分别位于 [`skills/pstack-tdd`](../../skills/pstack-tdd/SKILL.md) 与 [`skills/pstack-teach`](../../skills/pstack-teach/SKILL.md)。[`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) 会在每次上游更新时确定性地重新应用 frontmatter 重命名。

## 同步上游技能栈更新

切勿手动将上游文件直接复制到本仓库覆盖。请使用 [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) 或调用 [`/update-stacks`](../../skills/update-stacks/SKILL.md)。

在不修改任何本地文件的情况下检查上游变更：

```sh
python3 scripts/sync-stacks.py --check
python3 scripts/sync-stacks.py --check --stack pstack
```

应用无冲突更新并执行三方合并：

```sh
python3 scripts/sync-stacks.py --apply
```

三方合并如何保护 `touch-grass` 的本地定制：

1. 每个引入的上游文件都在 [`upstream/manifest.json`](../../upstream/manifest.json) 中记录了对应的 `source_path` 与 `base_sha256`。
2. 18 个存在刻意定制（`touch-grass` 本地覆盖）的文件，同时在 `upstream/bases/` 中保存了对应的精确上游基准快照。
3. 若仅上游修改了文件，`sync-stacks.py` 会直接快进更新。
4. 若仅 `touch-grass` 修改了文件，`sync-stacks.py` 会保持文件原样。
5. 若双方均修改了同一文件，`sync-stacks.py` 会基于记录的基准快照调用 `git merge-file`。无冲突的合并会自动应用并刷新基准快照；存在重叠编辑时则保留标准冲突标记，并暂缓更新 `base_commit` 直至手动解决冲突。

## 完整性校验与测试

在仓库根目录运行静态完整性检查与自动化测试套件。

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
python3 -m unittest -v skills/pr-review-bot/scripts/test_pr_review_bot.py
```

这些检查用于保障以下约束：

- [`scripts/check-skills.py`](../../scripts/check-skills.py) 验证全部 120 项技能的 YAML frontmatter 是否合法且与文件夹名一致、名称是否唯一、相对 Markdown 链接是否零失效、`.claude-plugin/plugin.json` 是否有效、是否零未解决冲突标记、manifest 覆盖率是否达到 100%，以及每个 `local_override` 是否都具备对应的基准快照。
- [`scripts/test_touch_grass.py`](../../scripts/test_touch_grass.py) 验证 `check-skills.py` 的缺陷检出能力，测试三方合并闭环（快进更新、无冲突合并、重叠冲突保护、冲突重命名保留、自有技能保护），并在临时 `$HOME` 中执行全新安装与迁移安装测试。
- [`skills/pr-review-bot/scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py) 验证 `pr-review-bot` 的静默期、每日上限、Sol 评论触发请求以及重试逻辑。

## 仓库目录结构

```text
touch-grass/
├── .claude-plugin/plugin.json   # Claude Code plugin manifest
├── agents/                      # Bundled subagents (comment-sicko.md, poteto-agent.md)
├── docs/                        # Claude Code adapter, pstack guides, and README translations (docs/i18n/)
├── scripts/
│   ├── install.sh               # Idempotent symlink installer and migrator
│   ├── sync-stacks.py           # 3-way merge upstream updater
│   ├── check-skills.py          # Static integrity validator
│   └── test_touch_grass.py      # Automated test suite
├── skills/                      # All 120 skills in uniform skills/<name>/SKILL.md layout
├── upstream/
│   ├── manifest.json            # Pinned SHAs, renames, and per-file SHA-256 provenance
│   └── bases/                   # Upstream base snapshots for locally overridden files only
├── LICENSE                      # MIT license
└── NOTICE.md                    # Upstream attributions and licenses
```

## 完整技能目录

<details>
<summary>touch-grass 自有技能（9 项）</summary>

[`ask-tin`](../../skills/ask-tin/SKILL.md), [`babysit-comments`](../../skills/babysit-comments/SKILL.md), [`full-loop`](../../skills/full-loop/SKILL.md), [`implement-stop`](../../skills/implement-stop/SKILL.md), [`pr-review-bot`](../../skills/pr-review-bot/SKILL.md), [`sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md), [`touch-grass`](../../skills/touch-grass/SKILL.md), [`understand`](../../skills/understand/SKILL.md), [`update-stacks`](../../skills/update-stacks/SKILL.md).

</details>

<details>
<summary>tstack（10 项）</summary>

[`babysit-pr`](../../skills/babysit-pr/SKILL.md), [`catch-up`](../../skills/catch-up/SKILL.md), [`council`](../../skills/council/SKILL.md), [`file-pr`](../../skills/file-pr/SKILL.md), [`full-send`](../../skills/full-send/SKILL.md), [`full-stop`](../../skills/full-stop/SKILL.md), [`leaving-pr-comments`](../../skills/leaving-pr-comments/SKILL.md), [`modernize`](../../skills/modernize/SKILL.md), [`sol-loop`](../../skills/sol-loop/SKILL.md), [`takeover`](../../skills/takeover/SKILL.md).

</details>

<details>
<summary>AI Hero / mattpocock/skills（40 项）</summary>

[`ask-matt`](../../skills/ask-matt/SKILL.md), [`chief-of-staff`](../../skills/chief-of-staff/SKILL.md), [`claude-handoff`](../../skills/claude-handoff/SKILL.md), [`code-review`](../../skills/code-review/SKILL.md), [`codebase-design`](../../skills/codebase-design/SKILL.md), [`diagnosing-bugs`](../../skills/diagnosing-bugs/SKILL.md), [`domain-modeling`](../../skills/domain-modeling/SKILL.md), [`git-guardrails-claude-code`](../../skills/git-guardrails-claude-code/SKILL.md), [`grill-me`](../../skills/grill-me/SKILL.md), [`grill-with-docs`](../../skills/grill-with-docs/SKILL.md), [`grilling`](../../skills/grilling/SKILL.md), [`handoff`](../../skills/handoff/SKILL.md), [`implement`](../../skills/implement/SKILL.md), [`implement-spec`](../../skills/implement-spec/SKILL.md), [`improve-codebase-architecture`](../../skills/improve-codebase-architecture/SKILL.md), [`loop-me`](../../skills/loop-me/SKILL.md), [`migrate-to-shoehorn`](../../skills/migrate-to-shoehorn/SKILL.md), [`perfect-docs`](../../skills/perfect-docs/SKILL.md), [`pr`](../../skills/pr/SKILL.md), [`prototype`](../../skills/prototype/SKILL.md), [`research`](../../skills/research/SKILL.md), [`retro`](../../skills/retro/SKILL.md), [`scaffold-exercises`](../../skills/scaffold-exercises/SKILL.md), [`setup-matt-pocock-skills`](../../skills/setup-matt-pocock-skills/SKILL.md), [`setup-pre-commit`](../../skills/setup-pre-commit/SKILL.md), [`setup-ts-deep-modules`](../../skills/setup-ts-deep-modules/SKILL.md), [`software-factory`](../../skills/software-factory/SKILL.md), [`tdd`](../../skills/tdd/SKILL.md), [`teach`](../../skills/teach/SKILL.md), [`to-questionnaire`](../../skills/to-questionnaire/SKILL.md), [`to-spec`](../../skills/to-spec/SKILL.md), [`to-tickets`](../../skills/to-tickets/SKILL.md), [`triage`](../../skills/triage/SKILL.md), [`wait-what`](../../skills/wait-what/SKILL.md), [`wayfinder`](../../skills/wayfinder/SKILL.md), [`wizard`](../../skills/wizard/SKILL.md), [`writing-beats`](../../skills/writing-beats/SKILL.md), [`writing-for-agents`](../../skills/writing-for-agents/SKILL.md), [`writing-fragments`](../../skills/writing-fragments/SKILL.md), [`writing-shape`](../../skills/writing-shape/SKILL.md).

</details>

<details>
<summary>pstack（60 项：36 项工作流技能 + 24 条工程原则）</summary>

工作流技能：[`architect`](../../skills/architect/SKILL.md), [`arena`](../../skills/arena/SKILL.md), [`automate-me`](../../skills/automate-me/SKILL.md), [`benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md), [`blast-radius`](../../skills/blast-radius/SKILL.md), [`bro`](../../skills/bro/SKILL.md), [`correct`](../../skills/correct/SKILL.md), [`create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md), [`create-verification-skill`](../../skills/create-verification-skill/SKILL.md), [`figure-it-out`](../../skills/figure-it-out/SKILL.md), [`how`](../../skills/how/SKILL.md), [`in-your-own-words`](../../skills/in-your-own-words/SKILL.md), [`interrogate`](../../skills/interrogate/SKILL.md), [`ketchup`](../../skills/ketchup/SKILL.md), [`ketchup-video`](../../skills/ketchup-video/SKILL.md), [`maintain-formal-verification-skill`](../../skills/maintain-formal-verification-skill/SKILL.md), [`maintain-verification-skill`](../../skills/maintain-verification-skill/SKILL.md), [`make-bot-ui`](../../skills/make-bot-ui/SKILL.md), [`no-comments`](../../skills/no-comments/SKILL.md), [`no-prose`](../../skills/no-prose/SKILL.md), [`poteto-help`](../../skills/poteto-help/SKILL.md), [`poteto-mode`](../../skills/poteto-mode/SKILL.md), [`pstack-tdd`](../../skills/pstack-tdd/SKILL.md), [`pstack-teach`](../../skills/pstack-teach/SKILL.md), [`recall`](../../skills/recall/SKILL.md), [`reflect`](../../skills/reflect/SKILL.md), [`reframe`](../../skills/reframe/SKILL.md), [`setup-pstack`](../../skills/setup-pstack/SKILL.md), [`sharpen`](../../skills/sharpen/SKILL.md), [`show-me-your-work`](../../skills/show-me-your-work/SKILL.md), [`statechart`](../../skills/statechart/SKILL.md), [`swarm`](../../skills/swarm/SKILL.md), [`technical-writing`](../../skills/technical-writing/SKILL.md), [`typescript-best-practices`](../../skills/typescript-best-practices/SKILL.md), [`unslop`](../../skills/unslop/SKILL.md), [`why`](../../skills/why/SKILL.md).

工程原则：[`principle-attack-the-premise`](../../skills/principle-attack-the-premise/SKILL.md), [`principle-boundary-discipline`](../../skills/principle-boundary-discipline/SKILL.md), [`principle-build-the-lever`](../../skills/principle-build-the-lever/SKILL.md), [`principle-encode-lessons-in-structure`](../../skills/principle-encode-lessons-in-structure/SKILL.md), [`principle-exhaust-the-design-space`](../../skills/principle-exhaust-the-design-space/SKILL.md), [`principle-experience-first`](../../skills/principle-experience-first/SKILL.md), [`principle-explain-the-number`](../../skills/principle-explain-the-number/SKILL.md), [`principle-fix-root-causes`](../../skills/principle-fix-root-causes/SKILL.md), [`principle-foundational-thinking`](../../skills/principle-foundational-thinking/SKILL.md), [`principle-guard-the-context-window`](../../skills/principle-guard-the-context-window/SKILL.md), [`principle-laziness-protocol`](../../skills/principle-laziness-protocol/SKILL.md), [`principle-make-operations-idempotent`](../../skills/principle-make-operations-idempotent/SKILL.md), [`principle-migrate-callers-then-delete-legacy-apis`](../../skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md), [`principle-minimize-reader-load`](../../skills/principle-minimize-reader-load/SKILL.md), [`principle-model-the-domain`](../../skills/principle-model-the-domain/SKILL.md), [`principle-never-block-on-the-human`](../../skills/principle-never-block-on-the-human/SKILL.md), [`principle-outcome-oriented-execution`](../../skills/principle-outcome-oriented-execution/SKILL.md), [`principle-prove-it-works`](../../skills/principle-prove-it-works/SKILL.md), [`principle-redesign-from-first-principles`](../../skills/principle-redesign-from-first-principles/SKILL.md), [`principle-separate-before-serializing-shared-state`](../../skills/principle-separate-before-serializing-shared-state/SKILL.md), [`principle-sequence-verifiable-units`](../../skills/principle-sequence-verifiable-units/SKILL.md), [`principle-subtract-before-you-add`](../../skills/principle-subtract-before-you-add/SKILL.md), [`principle-test-behavior-not-implementation`](../../skills/principle-test-behavior-not-implementation/SKILL.md), [`principle-type-system-discipline`](../../skills/principle-type-system-discipline/SKILL.md).

</details>

<details>
<summary>ub-mode（1 项）</summary>

[`ub-mode`](../../skills/ub-mode/SKILL.md).

</details>

## 许可证与致谢

本项目基于 [MIT 许可证](../../LICENSE) 发布。完整的上游署名与许可证信息详见 [NOTICE.md](../../NOTICE.md)。
