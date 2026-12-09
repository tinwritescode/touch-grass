![touch-grass](../../assets/touch-grass-banner.svg)

# touch-grass

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](../../LICENSE)
[![Skills: 120](https://img.shields.io/badge/skills-120-2ea44f.svg)](#全スキルカタログ)
[![Upstreams: 4](https://img.shields.io/badge/upstream%20stacks-4-6f42c1.svg)](#同梱アップストリームスタック)

[English](../../README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · **日本語** · [한국어](README.ko.md) · [Español](README.es.md) · [翻訳に貢献する](CONTRIBUTING.md)

コーディングエージェントを起動して席を外し、戻ってきたときには粗雑なコードではなく検証済みのプルリクエストが仕上がっている状態を実現するために厳選されたエージェントスキル集です。

`touch-grass` は、4 つのアップストリームリポジトリ（`tstack`、`pstack`、`mattpocock/skills`、`ub-mode`）から集めた 120 個のスキル、Tín の日々のオーケストレーションフロー、そしてローカルのカスタマイズを上書きせずにすべてのアップストリームスタックを最新に保つ決定論的な 3-way マージアップデータを統合しています。

## クイックスタート

リポジトリをクローンし、べき等なインストーラを実行します。

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
cd ~/Coding/side/touch-grass
./scripts/install.sh --dry-run
./scripts/install.sh
```

インストーラは全 120 個のスキルを `~/.claude/skills` に、同梱のサブエージェント定義を `~/.claude/agents` にシンボリックリンクとして配置します。旧 `tinwritescode/skills` のシンボリックリンクは自動で移行され、スタンドアロンの `pstack` プラグインキャッシュとスキルが重複する場合は警告を表示します。

Claude Code、Codex、Gemini のすべてに一括インストールする場合：

```sh
./scripts/install.sh --target all
```

`--target` には `claude`（デフォルト）、`codex`、`gemini`、`all` を指定できます。別先を指す既存のシンボリックリンクを置き換えるには `--force` を渡してください。シンボリックリンクではない既存のディレクトリが上書きされることはありません。

## Touch Grass パイプラインの仕組み

```mermaid
flowchart LR
    A["/understand<br/>事実確認・枠組み整理・意思決定"] --> B["ub-mode + /tdd<br/>検証済みの最小変更"]
    B --> C["Stage 1: クリーンアップ<br/>no-comments + unslop"]
    C --> D["Stage 2: code-review<br/>規約 + 仕様ループ"]
    D --> E["Stage 3: interrogate<br/>実証ベースの破壊検証"]
    E --> F["Stage 4: council<br/>3プロバイダ合議で 9/10 まで改善"]
    F --> G["Stage 5: 出荷<br/>PR + babysit-pr"]
    G --> H{"モード"}
    H -->|デフォルト| I["full-stop<br/>マージ前で停止"]
    H -->|明示的な指定| J["full-send<br/>CI 通過後に自動マージ"]
```

通常の作業は次の 4 ステップで進みます。

1. 意図、経緯、境界、影響範囲（ブラストラディウス）が不明確な場合は [`/understand`](../../skills/understand/SKILL.md) を実行します。実際の不明点に必要な 1〜3 個のサブスキルだけを読み込みます。
2. [`ub-mode`](../../skills/ub-mode/SKILL.md) と [`/tdd`](../../skills/tdd/SKILL.md) を使い、検証可能な小さな単位で実装を進めます。
3. デリバリー工程は [`/full-loop`](../../skills/full-loop/SKILL.md) に任せます。コメントや文章のクリーンアップ、規約と仕様が通るまでの `code-review` ループ、レビュー前に実行可能なバグを潰す `interrogate`、9/10 に達するまでの `council`、ビフォー・アフターの証跡付きでの PR 作成・更新、さらに CI とボットが完了するまでの `babysit-pr` を一貫して実行します。
4. [`/babysit-pr`](../../skills/babysit-pr/SKILL.md)、[`/babysit-comments`](../../skills/babysit-comments/SKILL.md)、[`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md) により、PR とチームレビューを手放しで前進させ続けます。

## 状況別コマンド早見表

日々の作業で使うコマンドのチートシートです。

| 状況 | 実行するコマンド |
|---|---|
| タスクに合うスキルが分からない | `/ask-tin モバイルクライアントを壊さずに認証ミドルウェアをリファクタリングしたい` |
| 実装前に経緯・影響範囲・境界・スコープを明確にしたい | `/understand なぜ課金リトライが2回走るのか、ウィンドウを変更すると何が壊れるのか教えて` |
| Opus / Fable を使わずに `poteto-mode` の全プレイブック（性能改善、ヒルクライム、フォレンジック、見た目の一致検証、自律実行）を回したい | `/touch-grass リストのスクロールが 60fps でカクつく原因を特定し、根本原因を修正して改善を証明して` |
| 自律実装を開始し、マージ可能な状態の PR まで仕上げたい | `/full-loop /v1/tokens にレート制限ヘッダを追加して curl で検証して` |
| 自律実装を開始し、CI が通ったらエージェントにマージまで任せたい | `/full-loop full-send listOrders のページネーションの off-by-one バグを修正して` |
| `sol-loop` レビューによる高速な自律実行を行い、マージ前で止めたい | `/full-stop Webhook の署名検証を更新して` |
| PR ライフサイクルなしで反復コードレビューだけを集中的に行いたい | `/sol-loop 未コミットの差分をレビューして` |
| チケットを `tdd` と `code-review` でテストファースト実装し、PR 作成で止めたい | `/implement-stop LIN-412` |
| リスクの高い差分を敵対的モデルで検証し、実証されたバグだけを抽出したい | `/interrogate PR を開く前にこのブランチをレビューして` |
| PR や RFC の前に説明過多なコメントや AI 特有の冗長な文章を取り除きたい | `/no-comments` のあとに `/unslop` と `/technical-writing` |
| 自分の PR や Linear チケット上の未返信のチームメイトコメントを探したい | `/babysit-comments` |
| レビュー依頼が来ているチームメイトの PR に対する自動レビューを設定したい | `/pr-review-bot` |
| エージェントへの繰り返しの修正指示を lint・型・CI チェックに落とし込みたい | `/correct` |
| `tstack`、`pstack`、`aihero`、`ub-mode` からアップストリームの更新を取り込みたい | `/update-stacks` |

## Touch Grass コアスキル

次の 9 つのスキルは `touch-grass` が直接管理しており、アップストリーム同期時に上書きされることはありません。

| スキル | 目的 |
|---|---|
| [`/touch-grass`](../../skills/touch-grass/SKILL.md) | Tín 版 `poteto-mode`。高価な Anthropic Opus 5.5 や Fable モデルを使わず、Sol 6.2+ `xhigh` → Gemini 4 Neon `xhigh` → フロンティアモデル → スキップの優先順位ラダーで全 22 プレイブックと 24 のエンジニアリング原則を実行できるように適応したもの。 |
| [`/ask-tin`](../../skills/ask-tin/SKILL.md) | `touch-grass` 内の全 120 スキルを対象とするルーター。選択した `SKILL.md` を読み込み、そのまま実行できるプロンプトを返す。 |
| [`/understand`](../../skills/understand/SKILL.md) | `why`、`how`、`pstack-teach`、`blast-radius`、`reframe`、`sharpen`、`architect`、および `grill-with-docs` または `grilling` を対象とする段階的開示型の実装前ルーター。常に Ground（事実確認）→ Frame（枠組み整理）→ Decide（意思決定）の厳密な順序で実行する。 |
| [`/full-loop`](../../skills/full-loop/SKILL.md) | `full-stop` または `full-send`、`no-comments`、`unslop`、`technical-writing`、`code-review`（Gemini 4 Neon）、`interrogate`（最大 2 ラウンド、振る舞いに影響しない差分ではスキップ）、`council`（9/10 で打ち切り）、`babysit-pr` を組み合わせたエンドツーエンドのデリバリーパイプライン。 |
| [`/implement-stop`](../../skills/implement-stop/SKILL.md) | チケット駆動の TDD ワークフロー（`tdd` + `code-review`）。PR の作成と `babysit-pr` までを行い、マージゲートで開いたまま停止する。 |
| [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md) | レビュー依頼が来ているチームメイトの PR をレビューし、CI チェックを監視する launchd + T3 Code ポーラー。ユニットテストは [`scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py) に含まれる。 |
| [`/babysit-comments`](../../skills/babysit-comments/SKILL.md) | オープン中の PR と紐づく Linear イシューをスキャンして未返信のチームメイトコメントを検出し、修正・返信・判断依頼を行う。 |
| [`/sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md) | `~/.claude/CLAUDE.md` およびリンク先のドキュメントを `~/.codex/AGENTS.md` と `~/.gemini/GEMINI.md` に変換・同期する。 |
| [`/update-stacks`](../../skills/update-stacks/SKILL.md) | [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) を実行し、ローカルのオーバーライドを保持したまま全 4 つのアップストリームリポジトリからの更新確認と 3-way マージを行う。 |

## モデル優先順位ラダー

`touch-grass` は `claude-opus-5-5` や `claude-fable-5-2` のような高価な Anthropic モデルを必要としません。[`/sol-loop`](../../skills/sol-loop/SKILL.md)、[`/full-send`](../../skills/full-send/SKILL.md)、および同梱の `pstack` スキル（`poteto-mode`、`arena`、`interrogate`、`swarm`、`setup-pstack`、`agents/poteto-agent.md`、`poteto-mode` プレイブック群）全体で、サブエージェントとレビュアーの選択は次の共通優先順位ラダーに従います。

1. **GPT 6.2 Sol（`xhigh`）**（またはそれ以降の新しい Sol リリースの `xhigh`）。
2. **Gemini 4 Neon（`xhigh`）**（または利用可能な最高の推論エフォート）。
3. **利用可能なその他のフロンティアモデル**（最高の推論エフォート。レビューやクロスジャッジでは親セッションと異なるベンダーを優先）。
4. **グレースフルにスキップ。** 候補モデルが利用できない場合、またはすべての候補がクォータ・課金・認証エラーで失敗した場合は、実行全体をブロックせず任意のステップや枠をスキップし、その理由を報告する。

## 同梱アップストリームスタック

リポジトリ内のすべてのスキルは `skills/<name>/SKILL.md` に配置され、[`upstream/manifest.json`](../../upstream/manifest.json) で管理されています。

| スタック | アップストリームリポジトリ | スキル数 | ローカルでの扱い |
|---|---|---:|---|
| `touch-grass` | 本リポジトリ | 9 | 直接管理。アップストリーム同期で上書きされない。 |
| `tstack` | [`t3dotgg/tstack`](https://github.com/t3dotgg/tstack) | 10 | `sol-loop`、`full-send`、`council`、`leaving-pr-comments` のローカルオーバーライドを保持。 |
| `aihero` | [`mattpocock/skills`](https://github.com/mattpocock/skills) | 40 | `engineering`、`productivity`、`misc`、`in-progress` のアクティブなスキルをすべて収録。非推奨スキルは除外。 |
| `pstack` | [`cursor/plugins`](https://github.com/cursor/plugins) (`harness/pstack/claude-code`) | 60 | `agents/` と `docs/` を同梱。モデルデフォルトを `touch-grass` のラダーに適応。名前衝突を自動リネーム：`tdd` → `pstack-tdd`、`teach` → `pstack-teach`。 |
| `ub-mode` | [`unclebob/ub-mode`](https://github.com/unclebob/ub-mode) | 1 | ローカルの自動適用トリガーオーバーライドを保持。 |

合計：**120 スキル**、2 つのサブエージェント（`agents/comment-sicko.md`、`agents/poteto-agent.md`）、および Claude Code アダプタ（`docs/harness/claude-code.md`）。

### 名前衝突の解決

`mattpocock/skills` と `pstack` はどちらも `tdd` と `teach` という名前のスキルを提供しています。`touch-grass` はどちらのバージョンも失わずに両方保持しています。

- `skills/tdd` と `skills/teach` は `mattpocock/skills` 由来です。`implement`、`implement-spec`、`implement-stop`、`ask-matt` がこれらに直接依存しているためです。
- `pstack` の回帰テストによるバグ修正用 TDD とコード解説用 teach は、[`skills/pstack-tdd`](../../skills/pstack-tdd/SKILL.md) および [`skills/pstack-teach`](../../skills/pstack-teach/SKILL.md) に配置しています。[`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) がアップストリーム更新のたびにフロントマターのリネームを決定論的に再適用します。

## アップストリームスタックを最新に保つ

アップストリームのファイルをこのリポジトリへ手動で上書きコピーしないでください。[`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) を使うか、[`/update-stacks`](../../skills/update-stacks/SKILL.md) を呼び出してください。

ローカルファイルに一切触れずにアップストリームの変更内容を確認する場合：

```sh
python3 scripts/sync-stacks.py --check
python3 scripts/sync-stacks.py --check --stack pstack
```

クリーンな更新と 3-way マージを適用する場合：

```sh
python3 scripts/sync-stacks.py --apply
```

3-way マージが `touch-grass` のカスタマイズを保護する仕組み：

1. ベンダー取り込みしたすべてのファイルについて、`source_path` と `base_sha256` が [`upstream/manifest.json`](../../upstream/manifest.json) に記録されます。
2. 意図的な `touch-grass` オーバーライドを持つ 18 ファイルについては、正確なアップストリーム基準スナップショットも `upstream/bases/` に保持されます。
3. アップストリーム側だけが変更されたファイルは、`sync-stacks.py` がそのままファストフォワード更新します。
4. `touch-grass` 側だけが変更されたファイルは、`sync-stacks.py` が手をつけずに残します。
5. 双方が変更されたファイルでは、`sync-stacks.py` が記録済みのベースに対して `git merge-file` を実行します。クリーンにマージできた場合は自動適用してベーススナップショットを更新します。編集が競合した場合は標準のコンフリクトマーカーを残し、解消されるまで `base_commit` の更新を保留します。

## 検証

リポジトリルートから静的整合性チェッカーと自動テストスイートを実行します。

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
python3 -m unittest -v skills/pr-review-bot/scripts/test_pr_review_bot.py
```

これらのチェックが保証する内容：

- [`scripts/check-skills.py`](../../scripts/check-skills.py) は、全 120 スキルがディレクトリ名と一致する有効な YAML フロントマターを持つこと、スキル名が一意であること、壊れた相対 Markdown リンクがないこと、`.claude-plugin/plugin.json` が有効であること、未解決のコンフリクトマーカーがないこと、マニフェスト網羅率 100%、およびすべての `local_override` に対してベーススナップショットが存在することを検証します。
- [`scripts/test_touch_grass.py`](../../scripts/test_touch_grass.py) は、`check-skills.py` の不具合検出能力を検証し、3-way マージのラウンドトリップ（ファストフォワード、クリーンマージ、競合時の安全性、衝突リネームの保持、直接管理スキルの保護）をテストし、一時 `$HOME` でクリーンインストールと移行インストールのテストを実行します。
- [`skills/pr-review-bot/scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py) は、`pr-review-bot` のクワイエット期間、日次上限、Sol コメント依頼、およびリトライロジックを検証します。

## リポジトリ構成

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

## 全スキルカタログ

<details>
<summary>touch-grass カスタム（9 スキル）</summary>

[`ask-tin`](../../skills/ask-tin/SKILL.md), [`babysit-comments`](../../skills/babysit-comments/SKILL.md), [`full-loop`](../../skills/full-loop/SKILL.md), [`implement-stop`](../../skills/implement-stop/SKILL.md), [`pr-review-bot`](../../skills/pr-review-bot/SKILL.md), [`sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md), [`touch-grass`](../../skills/touch-grass/SKILL.md), [`understand`](../../skills/understand/SKILL.md), [`update-stacks`](../../skills/update-stacks/SKILL.md).

</details>

<details>
<summary>tstack（10 スキル）</summary>

[`babysit-pr`](../../skills/babysit-pr/SKILL.md), [`catch-up`](../../skills/catch-up/SKILL.md), [`council`](../../skills/council/SKILL.md), [`file-pr`](../../skills/file-pr/SKILL.md), [`full-send`](../../skills/full-send/SKILL.md), [`full-stop`](../../skills/full-stop/SKILL.md), [`leaving-pr-comments`](../../skills/leaving-pr-comments/SKILL.md), [`modernize`](../../skills/modernize/SKILL.md), [`sol-loop`](../../skills/sol-loop/SKILL.md), [`takeover`](../../skills/takeover/SKILL.md).

</details>

<details>
<summary>AI Hero / mattpocock/skills（40 スキル）</summary>

[`ask-matt`](../../skills/ask-matt/SKILL.md), [`chief-of-staff`](../../skills/chief-of-staff/SKILL.md), [`claude-handoff`](../../skills/claude-handoff/SKILL.md), [`code-review`](../../skills/code-review/SKILL.md), [`codebase-design`](../../skills/codebase-design/SKILL.md), [`diagnosing-bugs`](../../skills/diagnosing-bugs/SKILL.md), [`domain-modeling`](../../skills/domain-modeling/SKILL.md), [`git-guardrails-claude-code`](../../skills/git-guardrails-claude-code/SKILL.md), [`grill-me`](../../skills/grill-me/SKILL.md), [`grill-with-docs`](../../skills/grill-with-docs/SKILL.md), [`grilling`](../../skills/grilling/SKILL.md), [`handoff`](../../skills/handoff/SKILL.md), [`implement`](../../skills/implement/SKILL.md), [`implement-spec`](../../skills/implement-spec/SKILL.md), [`improve-codebase-architecture`](../../skills/improve-codebase-architecture/SKILL.md), [`loop-me`](../../skills/loop-me/SKILL.md), [`migrate-to-shoehorn`](../../skills/migrate-to-shoehorn/SKILL.md), [`perfect-docs`](../../skills/perfect-docs/SKILL.md), [`pr`](../../skills/pr/SKILL.md), [`prototype`](../../skills/prototype/SKILL.md), [`research`](../../skills/research/SKILL.md), [`retro`](../../skills/retro/SKILL.md), [`scaffold-exercises`](../../skills/scaffold-exercises/SKILL.md), [`setup-matt-pocock-skills`](../../skills/setup-matt-pocock-skills/SKILL.md), [`setup-pre-commit`](../../skills/setup-pre-commit/SKILL.md), [`setup-ts-deep-modules`](../../skills/setup-ts-deep-modules/SKILL.md), [`software-factory`](../../skills/software-factory/SKILL.md), [`tdd`](../../skills/tdd/SKILL.md), [`teach`](../../skills/teach/SKILL.md), [`to-questionnaire`](../../skills/to-questionnaire/SKILL.md), [`to-spec`](../../skills/to-spec/SKILL.md), [`to-tickets`](../../skills/to-tickets/SKILL.md), [`triage`](../../skills/triage/SKILL.md), [`wait-what`](../../skills/wait-what/SKILL.md), [`wayfinder`](../../skills/wayfinder/SKILL.md), [`wizard`](../../skills/wizard/SKILL.md), [`writing-beats`](../../skills/writing-beats/SKILL.md), [`writing-for-agents`](../../skills/writing-for-agents/SKILL.md), [`writing-fragments`](../../skills/writing-fragments/SKILL.md), [`writing-shape`](../../skills/writing-shape/SKILL.md).

</details>

<details>
<summary>pstack（60 スキル：ワークフロースキル 36 + 原則 24）</summary>

ワークフロースキル：[`architect`](../../skills/architect/SKILL.md), [`arena`](../../skills/arena/SKILL.md), [`automate-me`](../../skills/automate-me/SKILL.md), [`benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md), [`blast-radius`](../../skills/blast-radius/SKILL.md), [`bro`](../../skills/bro/SKILL.md), [`correct`](../../skills/correct/SKILL.md), [`create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md), [`create-verification-skill`](../../skills/create-verification-skill/SKILL.md), [`figure-it-out`](../../skills/figure-it-out/SKILL.md), [`how`](../../skills/how/SKILL.md), [`in-your-own-words`](../../skills/in-your-own-words/SKILL.md), [`interrogate`](../../skills/interrogate/SKILL.md), [`ketchup`](../../skills/ketchup/SKILL.md), [`ketchup-video`](../../skills/ketchup-video/SKILL.md), [`maintain-formal-verification-skill`](../../skills/maintain-formal-verification-skill/SKILL.md), [`maintain-verification-skill`](../../skills/maintain-verification-skill/SKILL.md), [`make-bot-ui`](../../skills/make-bot-ui/SKILL.md), [`no-comments`](../../skills/no-comments/SKILL.md), [`no-prose`](../../skills/no-prose/SKILL.md), [`poteto-help`](../../skills/poteto-help/SKILL.md), [`poteto-mode`](../../skills/poteto-mode/SKILL.md), [`pstack-tdd`](../../skills/pstack-tdd/SKILL.md), [`pstack-teach`](../../skills/pstack-teach/SKILL.md), [`recall`](../../skills/recall/SKILL.md), [`reflect`](../../skills/reflect/SKILL.md), [`reframe`](../../skills/reframe/SKILL.md), [`setup-pstack`](../../skills/setup-pstack/SKILL.md), [`sharpen`](../../skills/sharpen/SKILL.md), [`show-me-your-work`](../../skills/show-me-your-work/SKILL.md), [`statechart`](../../skills/statechart/SKILL.md), [`swarm`](../../skills/swarm/SKILL.md), [`technical-writing`](../../skills/technical-writing/SKILL.md), [`typescript-best-practices`](../../skills/typescript-best-practices/SKILL.md), [`unslop`](../../skills/unslop/SKILL.md), [`why`](../../skills/why/SKILL.md).

原則：[`principle-attack-the-premise`](../../skills/principle-attack-the-premise/SKILL.md), [`principle-boundary-discipline`](../../skills/principle-boundary-discipline/SKILL.md), [`principle-build-the-lever`](../../skills/principle-build-the-lever/SKILL.md), [`principle-encode-lessons-in-structure`](../../skills/principle-encode-lessons-in-structure/SKILL.md), [`principle-exhaust-the-design-space`](../../skills/principle-exhaust-the-design-space/SKILL.md), [`principle-experience-first`](../../skills/principle-experience-first/SKILL.md), [`principle-explain-the-number`](../../skills/principle-explain-the-number/SKILL.md), [`principle-fix-root-causes`](../../skills/principle-fix-root-causes/SKILL.md), [`principle-foundational-thinking`](../../skills/principle-foundational-thinking/SKILL.md), [`principle-guard-the-context-window`](../../skills/principle-guard-the-context-window/SKILL.md), [`principle-laziness-protocol`](../../skills/principle-laziness-protocol/SKILL.md), [`principle-make-operations-idempotent`](../../skills/principle-make-operations-idempotent/SKILL.md), [`principle-migrate-callers-then-delete-legacy-apis`](../../skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md), [`principle-minimize-reader-load`](../../skills/principle-minimize-reader-load/SKILL.md), [`principle-model-the-domain`](../../skills/principle-model-the-domain/SKILL.md), [`principle-never-block-on-the-human`](../../skills/principle-never-block-on-the-human/SKILL.md), [`principle-outcome-oriented-execution`](../../skills/principle-outcome-oriented-execution/SKILL.md), [`principle-prove-it-works`](../../skills/principle-prove-it-works/SKILL.md), [`principle-redesign-from-first-principles`](../../skills/principle-redesign-from-first-principles/SKILL.md), [`principle-separate-before-serializing-shared-state`](../../skills/principle-separate-before-serializing-shared-state/SKILL.md), [`principle-sequence-verifiable-units`](../../skills/principle-sequence-verifiable-units/SKILL.md), [`principle-subtract-before-you-add`](../../skills/principle-subtract-before-you-add/SKILL.md), [`principle-test-behavior-not-implementation`](../../skills/principle-test-behavior-not-implementation/SKILL.md), [`principle-type-system-discipline`](../../skills/principle-type-system-discipline/SKILL.md).

</details>

<details>
<summary>ub-mode（1 スキル）</summary>

[`ub-mode`](../../skills/ub-mode/SKILL.md).

</details>

## ライセンスとクレジット

[MIT License](../../LICENSE) の下で公開されています。アップストリームの帰属表記およびライセンスの詳細は [NOTICE.md](../../NOTICE.md) に記載しています。
