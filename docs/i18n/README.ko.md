![touch-grass](../../assets/touch-grass-banner.svg)

# touch-grass

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](../../LICENSE)
[![Skills: 120](https://img.shields.io/badge/skills-120-2ea44f.svg)](#전체-스킬-목록)
[![Upstreams: 4](https://img.shields.io/badge/upstream%20stacks-4-6f42c1.svg)](#포함된-업스트림-스택)

[English](../../README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · **한국어** · [Español](README.es.md) · [번역 기여하기](CONTRIBUTING.md)

코딩 에이전트를 실행해 두고 자리를 비웠다가 돌아왔을 때, 조잡한 코드 대신 검증된 풀 리퀘스트를 받아볼 수 있도록 엄선한 에이전트 스킬 모음입니다.

`touch-grass`는 네 개의 업스트림 저장소(`tstack`, `pstack`, `mattpocock/skills`, `ub-mode`)에서 가져온 120개의 스킬, Tín의 일상적인 오케스트레이션 워크플로, 그리고 로컬 커스터마이징을 덮어쓰지 않고 모든 업스트림 스택을 최신 상태로 유지하는 결정론적 3-way merge 업데이터를 하나로 통합합니다.

## 빠른 시작

저장소를 클론한 뒤 멱등성을 보장하는 설치 스크립트를 실행합니다.

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
cd ~/Coding/side/touch-grass
./scripts/install.sh --dry-run
./scripts/install.sh
```

설치 스크립트는 120개 스킬 전체를 `~/.claude/skills`에, 번들된 서브에이전트 정의를 `~/.claude/agents`에 심볼릭 링크로 연결합니다. 기존 `tinwritescode/skills` 심볼릭 링크는 자동으로 마이그레이션하며, 독립 설치된 `pstack` 플러그인 캐시 때문에 스킬이 중복될 경우 경고를 출력합니다.

Claude Code, Codex, Gemini에 한 번에 설치하려면 다음 명령을 실행합니다:

```sh
./scripts/install.sh --target all
```

사용 가능한 `--target` 값은 `claude`(기본값), `codex`, `gemini`, `all`입니다. 다른 경로를 가리키는 기존 심볼릭 링크를 교체하려면 `--force`를 전달합니다. 심볼릭 링크가 아닌 기존 디렉터리는 절대 덮어쓰지 않습니다.

## Touch Grass 파이프라인 동작 방식

```mermaid
flowchart LR
    A["/understand<br/>근거 파악, 프레이밍, 결정"] --> B["ub-mode + /tdd<br/>최소 단위의 검증된 변경"]
    B --> C["1단계: 정리<br/>no-comments + unslop"]
    C --> D["2단계: code-review<br/>Standards + Spec 루프"]
    D --> E["3단계: interrogate<br/>증명 기반 적대적 검증"]
    E --> F["4단계: council<br/>3개 프로바이더 패널 9/10 목표"]
    F --> G["5단계: 배포<br/>PR + babysit-pr"]
    G --> H{"모드"}
    H -->|기본값| I["full-stop<br/>머지 게이트에서 오픈 유지"]
    H -->|명시적 선택| J["full-send<br/>체크 통과 시 자동 머지"]
```

대부분의 작업은 네 단계로 진행됩니다:

1. 의도, 히스토리, 경계 또는 영향 범위(blast radius)가 불분명할 때 [`/understand`](../../skills/understand/SKILL.md)를 실행합니다. 실제로 불명확한 부분에 필요한 1~3개의 하위 스킬만 선택적으로 로드합니다.
2. [`ub-mode`](../../skills/ub-mode/SKILL.md)와 [`/tdd`](../../skills/tdd/SKILL.md)를 사용해 작고 검증 가능한 단위로 구현합니다.
3. 배포 과정은 [`/full-loop`](../../skills/full-loop/SKILL.md)에 맡깁니다. 불필요한 주석과 문장을 정리하고, Standards와 Spec이 통과할 때까지 `code-review`를 반복한 뒤, 리뷰 전에 실행 가능한 버그를 잡기 위해 `interrogate`를 수행하고, `council`로 9/10 점수에 도달할 때까지 개선합니다. 이후 변경 전후 증빙을 포함해 PR을 생성하거나 업데이트하고, CI와 봇 체크가 끝날 때까지 `babysit-pr`를 실행합니다.
4. [`/babysit-pr`](../../skills/babysit-pr/SKILL.md), [`/babysit-comments`](../../skills/babysit-comments/SKILL.md), [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md)으로 PR과 팀 코드 리뷰가 별도 개입 없이 계속 진행되도록 유지합니다.

## 상황별 명령어

일상적인 작업에서 참고하는 명령어 치트 시트입니다.

| 상황 | 실행할 명령어 |
|---|---|
| 현재 작업에 어떤 스킬이 적합한지 모를 때 | `/ask-tin I need to refactor auth middleware without breaking mobile clients` |
| 코딩 전에 히스토리, 영향 범위, 경계 또는 명확한 범위 정의가 필요할 때 | `/understand why does billing retry twice and what breaks if I change the window?` |
| Opus/Fable 없이 `poteto-mode`의 전체 플레이북(성능, 힐클라이밍, 포렌식, 시각적 일관성, 자율 실행)을 사용하고 싶을 때 | `/touch-grass trace why list scroll janks at 60fps, fix the root cause, and prove the gain` |
| 자율 구현을 시작하고 머지 준비가 끝난 PR 상태로 두고 싶을 때 | `/full-loop add rate-limit headers to /v1/tokens and prove with curl` |
| 자율 구현을 시작하고 모든 체크 통과 시 에이전트가 자동 머지하도록 허용할 때 | `/full-loop full-send fix the off-by-one pagination bug in listOrders` |
| `sol-loop` 리뷰를 활용해 더 빠르게 자율 실행하고 머지 직전에 멈추고 싶을 때 | `/full-stop update webhook signature verification` |
| PR 수명 주기 없이 집중적인 반복 코드 리뷰만 실행하고 싶을 때 | `/sol-loop review my uncommitted diff` |
| `tdd`와 `code-review`로 티켓을 테스트 우선 구현하고 PR 단계에서 멈추고 싶을 때 | `/implement-stop LIN-412` |
| 위험한 변경 사항을 적대적 모델로 공격하고 실제로 증명된 버그만 추려내고 싶을 때 | `/interrogate review this branch before I open the PR` |
| PR이나 RFC 작성 전에 불필요한 해설성 주석과 AI 특유의 군더더기 문장을 제거하고 싶을 때 | `/no-comments` 실행 후 `/unslop` 및 `/technical-writing` |
| 내 PR과 Linear 티켓에서 아직 답변하지 않은 팀원 코멘트를 찾고 싶을 때 | `/babysit-comments` |
| 내 리뷰를 요청한 팀원 PR에 대한 자동 코드 리뷰를 설정하고 싶을 때 | `/pr-review-bot` |
| 에이전트에게 반복해서 교정해 주는 내용을 린트, 타입 또는 CI 검사로 고정하고 싶을 때 | `/correct` |
| `tstack`, `pstack`, `aihero`, `ub-mode`에서 업스트림 업데이트를 가져오고 싶을 때 | `/update-stacks` |

## 핵심 Touch Grass 스킬

9개의 스킬은 `touch-grass`가 직접 관리하며 업스트림 동기화 시 절대 덮어쓰지 않습니다.

| 스킬 | 목적 |
|---|---|
| [`/touch-grass`](../../skills/touch-grass/SKILL.md) | Tín 버전의 `poteto-mode`입니다. 고가의 Anthropic Opus 5.5 및 Fable 모델을 쓰지 않도록 22개 플레이북과 24개 엔지니어링 원칙 전체를 조정했으며, Sol 6.2+ `xhigh`, Gemini 4 Neon `xhigh`, 기타 프런티어 모델, 건너뛰기(skip) 우선순위 사다리를 따릅니다. |
| [`/ask-tin`](../../skills/ask-tin/SKILL.md) | `touch-grass`의 120개 스킬 전체를 대상으로 하는 라우터입니다. 선택한 `SKILL.md`를 읽고 바로 실행할 수 있는 프롬프트를 반환합니다. |
| [`/understand`](../../skills/understand/SKILL.md) | `why`, `how`, `pstack-teach`, `blast-radius`, `reframe`, `sharpen`, `architect`, 그리고 `grill-with-docs` 또는 `grilling`을 대상으로 하는 점진적 공개(progressive-disclosure) 방식의 코딩 전 라우터입니다. 항상 엄격하게 근거 파악(Ground), 프레이밍(Frame), 결정(Decide) 순서로 실행합니다. |
| [`/full-loop`](../../skills/full-loop/SKILL.md) | `full-stop` 또는 `full-send`, `no-comments`, `unslop`, `technical-writing`, `code-review`(Gemini 4 Neon), `interrogate`(최대 2라운드, 동작 변경이 없는 diff에서는 생략), `council`(최대 9/10), `babysit-pr`를 결합한 엔드투엔드 배포 파이프라인입니다. |
| [`/implement-stop`](../../skills/implement-stop/SKILL.md) | 티켓 기반 TDD 워크플로(`tdd` 및 `code-review`)로, PR을 생성하고 모니터링한 뒤 머지 게이트에서 오픈 상태로 대기합니다. |
| [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md) | launchd와 T3 Code 기반 폴러로, 내 리뷰를 요청한 팀원 PR을 자동으로 리뷰하고 CI 체크를 추적합니다. [`scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py)에 단위 테스트가 포함되어 있습니다. |
| [`/babysit-comments`](../../skills/babysit-comments/SKILL.md) | 열려 있는 PR과 연결된 Linear 이슈에서 미응답 팀원 코멘트를 스캔한 뒤, 직접 수정하거나 답변하거나 의사결정이 필요한 사항을 요청합니다. |
| [`/sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md) | `~/.claude/CLAUDE.md`와 연결된 문서를 `~/.codex/AGENTS.md` 및 `~/.gemini/GEMINI.md`로 변환해 동기화합니다. |
| [`/update-stacks`](../../skills/update-stacks/SKILL.md) | [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py)를 실행해 로컬 오버라이드를 유지하면서 네 개의 업스트림 저장소 변경 사항을 확인하고 3-way merge를 수행합니다. |

## 모델 우선순위 사다리

`touch-grass`는 `claude-opus-5-5`나 `claude-fable-5-2` 같은 고가의 Anthropic 모델을 요구하지 않습니다. [`/sol-loop`](../../skills/sol-loop/SKILL.md), [`/full-send`](../../skills/full-send/SKILL.md), 그리고 번들된 `pstack` 스킬(`poteto-mode`, `arena`, `interrogate`, `swarm`, `setup-pstack`, `agents/poteto-agent.md` 및 `poteto-mode` 플레이북) 전반에서 서브에이전트와 리뷰어 선택은 하나의 공통 우선순위 사다리를 따릅니다:

1. **`xhigh` 수준의 GPT 6.2 Sol** (또는 `xhigh` 수준의 최신 Sol 릴리스).
2. **`xhigh` 수준의 Gemini 4 Neon** (또는 사용 가능한 최고 추론 강도).
3. **사용 가능한 기타 프런티어 모델**을 최고 추론 강도로 사용하며, 리뷰와 교차 평가(cross-judging) 시에는 상위 세션과 다른 벤더의 모델을 우선합니다.
4. **우아하게 건너뛰기.** 사용 가능한 후보 모델이 없거나 모든 후보가 할당량(quota), 결제, 인증 문제로 실패하면 실행을 중단하지 않고 해당 선택 단계나 패널을 건너뛰며 그 이유를 보고합니다.

## 포함된 업스트림 스택

저장소의 모든 스킬은 `skills/<name>/SKILL.md` 경로에 위치하며 [`upstream/manifest.json`](../../upstream/manifest.json)에서 추적됩니다.

| 스택 | 업스트림 저장소 | 스킬 수 | 로컬 처리 방식 |
|---|---|---:|---|
| `touch-grass` | 이 저장소 | 9 | 직접 관리합니다. 업스트림 동기화로 덮어쓰지 않습니다. |
| `tstack` | [`t3dotgg/tstack`](https://github.com/t3dotgg/tstack) | 10 | `sol-loop`, `full-send`, `council`, `leaving-pr-comments`의 로컬 오버라이드를 보존합니다. |
| `aihero` | [`mattpocock/skills`](https://github.com/mattpocock/skills) | 40 | `engineering`, `productivity`, `misc`, `in-progress`의 모든 활성 스킬을 포함하며, 지원 중단된(deprecated) 스킬은 제외합니다. |
| `pstack` | [`cursor/plugins`](https://github.com/cursor/plugins) (`harness/pstack/claude-code`) | 60 | `agents/`와 `docs/`를 함께 번들합니다. 기본 모델 설정을 `touch-grass` 우선순위 사다리에 맞게 조정했습니다. 이름 충돌은 자동으로 변경됩니다: `tdd`는 `pstack-tdd`로, `teach`는 `pstack-teach`로 바뀝니다. |
| `ub-mode` | [`unclebob/ub-mode`](https://github.com/unclebob/ub-mode) | 1 | 로컬 자동 적용 트리거 오버라이드를 보존합니다. |

총계: **120개 스킬**, 2개 서브에이전트(`agents/comment-sicko.md`, `agents/poteto-agent.md`), 그리고 Claude Code 어댑터(`docs/harness/claude-code.md`).

### 이름 충돌 해결

`mattpocock/skills`와 `pstack` 모두 `tdd`와 `teach`라는 이름의 스킬을 제공합니다. `touch-grass`는 어느 쪽도 잃지 않고 두 버전을 모두 유지합니다:

- `skills/tdd`와 `skills/teach`는 `implement`, `implement-spec`, `implement-stop`, `ask-matt`가 직접 의존하므로 `mattpocock/skills`의 버전을 사용합니다.
- `pstack`의 회귀 테스트 기반 버그 수정 TDD와 코드 설명용 teach는 [`skills/pstack-tdd`](../../skills/pstack-tdd/SKILL.md)와 [`skills/pstack-teach`](../../skills/pstack-teach/SKILL.md)에 위치합니다. [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py)는 업스트림 업데이트 때마다 프런트매터 이름 변경을 결정론적으로 다시 적용합니다.

## 업스트림 스택 최신 상태 유지

업스트림 파일을 이 저장소에 수동으로 덮어쓰지 마세요. [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py)를 사용하거나 [`/update-stacks`](../../skills/update-stacks/SKILL.md)를 호출하세요.

로컬 파일을 건드리지 않고 업스트림 변경 사항만 확인하려면 다음을 실행합니다:

```sh
python3 scripts/sync-stacks.py --check
python3 scripts/sync-stacks.py --check --stack pstack
```

충돌 없는 업데이트와 3-way merge를 적용합니다:

```sh
python3 scripts/sync-stacks.py --apply
```

3-way merge가 `touch-grass` 커스터마이징을 보호하는 방식:

1. 벤더링된 모든 파일은 `source_path`와 `base_sha256`가 [`upstream/manifest.json`](../../upstream/manifest.json)에 기록됩니다.
2. 의도적인 `touch-grass` 오버라이드가 있는 18개 파일은 정확한 업스트림 원본 스냅샷을 `upstream/bases/`에도 보관합니다.
3. 업스트림에서만 파일이 변경된 경우, `sync-stacks.py`가 해당 파일을 fast-forward로 갱신합니다.
4. `touch-grass`에서만 파일이 변경된 경우, `sync-stacks.py`는 파일을 그대로 유지합니다.
5. 양쪽 모두 파일을 변경한 경우, `sync-stacks.py`가 기록된 원본을 기준으로 `git merge-file`을 실행합니다. 충돌 없이 병합되면 자동으로 적용하고 원본 스냅샷을 갱신합니다. 편집 영역이 겹치면 표준 충돌 마커를 남기고, 충돌을 해결할 때까지 `base_commit`을 갱신하지 않습니다.

## 검증

저장소 루트에서 정적 무결성 검사기와 자동화 테스트 스위트를 실행합니다.

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
python3 -m unittest -v skills/pr-review-bot/scripts/test_pr_review_bot.py
```

각 검사가 검증하는 항목:

- [`scripts/check-skills.py`](../../scripts/check-skills.py): 120개 스킬 전체가 폴더 이름과 일치하는 유효한 YAML 프런트매터를 가지는지, 스킬 이름이 중복되지 않는지, 깨진 상대 마크다운 링크가 없는지, `.claude-plugin/plugin.json`이 유효한지, 미해결 충돌 마커가 없는지, 매니페스트 커버리지가 100%인지, 그리고 모든 `local_override`에 해당하는 원본 스냅샷이 존재하는지 검증합니다.
- [`scripts/test_touch_grass.py`](../../scripts/test_touch_grass.py): `check-skills.py`의 결함 탐지 기능을 검증하고, 3-way merge 왕복 시나리오(fast-forward, 클린 머지, 중복 충돌 안전성, 충돌 이름 변경 보존, 자체 소유 스킬 보호)를 테스트하며, 임시 `$HOME` 환경에서 클린 설치 및 마이그레이션 설치 테스트를 수행합니다.
- [`skills/pr-review-bot/scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py): `pr-review-bot`의 유휴 시간(quiet period), 일일 상한, Sol 코멘트 요청, 재시도 로직을 검증합니다.

## 저장소 구조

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

## 전체 스킬 목록

<details>
<summary>touch-grass 커스텀 (스킬 9개)</summary>

[`ask-tin`](../../skills/ask-tin/SKILL.md), [`babysit-comments`](../../skills/babysit-comments/SKILL.md), [`full-loop`](../../skills/full-loop/SKILL.md), [`implement-stop`](../../skills/implement-stop/SKILL.md), [`pr-review-bot`](../../skills/pr-review-bot/SKILL.md), [`sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md), [`touch-grass`](../../skills/touch-grass/SKILL.md), [`understand`](../../skills/understand/SKILL.md), [`update-stacks`](../../skills/update-stacks/SKILL.md).

</details>

<details>
<summary>tstack (스킬 10개)</summary>

[`babysit-pr`](../../skills/babysit-pr/SKILL.md), [`catch-up`](../../skills/catch-up/SKILL.md), [`council`](../../skills/council/SKILL.md), [`file-pr`](../../skills/file-pr/SKILL.md), [`full-send`](../../skills/full-send/SKILL.md), [`full-stop`](../../skills/full-stop/SKILL.md), [`leaving-pr-comments`](../../skills/leaving-pr-comments/SKILL.md), [`modernize`](../../skills/modernize/SKILL.md), [`sol-loop`](../../skills/sol-loop/SKILL.md), [`takeover`](../../skills/takeover/SKILL.md).

</details>

<details>
<summary>AI Hero / mattpocock/skills (스킬 40개)</summary>

[`ask-matt`](../../skills/ask-matt/SKILL.md), [`chief-of-staff`](../../skills/chief-of-staff/SKILL.md), [`claude-handoff`](../../skills/claude-handoff/SKILL.md), [`code-review`](../../skills/code-review/SKILL.md), [`codebase-design`](../../skills/codebase-design/SKILL.md), [`diagnosing-bugs`](../../skills/diagnosing-bugs/SKILL.md), [`domain-modeling`](../../skills/domain-modeling/SKILL.md), [`git-guardrails-claude-code`](../../skills/git-guardrails-claude-code/SKILL.md), [`grill-me`](../../skills/grill-me/SKILL.md), [`grill-with-docs`](../../skills/grill-with-docs/SKILL.md), [`grilling`](../../skills/grilling/SKILL.md), [`handoff`](../../skills/handoff/SKILL.md), [`implement`](../../skills/implement/SKILL.md), [`implement-spec`](../../skills/implement-spec/SKILL.md), [`improve-codebase-architecture`](../../skills/improve-codebase-architecture/SKILL.md), [`loop-me`](../../skills/loop-me/SKILL.md), [`migrate-to-shoehorn`](../../skills/migrate-to-shoehorn/SKILL.md), [`perfect-docs`](../../skills/perfect-docs/SKILL.md), [`pr`](../../skills/pr/SKILL.md), [`prototype`](../../skills/prototype/SKILL.md), [`research`](../../skills/research/SKILL.md), [`retro`](../../skills/retro/SKILL.md), [`scaffold-exercises`](../../skills/scaffold-exercises/SKILL.md), [`setup-matt-pocock-skills`](../../skills/setup-matt-pocock-skills/SKILL.md), [`setup-pre-commit`](../../skills/setup-pre-commit/SKILL.md), [`setup-ts-deep-modules`](../../skills/setup-ts-deep-modules/SKILL.md), [`software-factory`](../../skills/software-factory/SKILL.md), [`tdd`](../../skills/tdd/SKILL.md), [`teach`](../../skills/teach/SKILL.md), [`to-questionnaire`](../../skills/to-questionnaire/SKILL.md), [`to-spec`](../../skills/to-spec/SKILL.md), [`to-tickets`](../../skills/to-tickets/SKILL.md), [`triage`](../../skills/triage/SKILL.md), [`wait-what`](../../skills/wait-what/SKILL.md), [`wayfinder`](../../skills/wayfinder/SKILL.md), [`wizard`](../../skills/wizard/SKILL.md), [`writing-beats`](../../skills/writing-beats/SKILL.md), [`writing-for-agents`](../../skills/writing-for-agents/SKILL.md), [`writing-fragments`](../../skills/writing-fragments/SKILL.md), [`writing-shape`](../../skills/writing-shape/SKILL.md).

</details>

<details>
<summary>pstack (스킬 60개: 워크플로 스킬 36개 + 원칙 24개)</summary>

워크플로 스킬: [`architect`](../../skills/architect/SKILL.md), [`arena`](../../skills/arena/SKILL.md), [`automate-me`](../../skills/automate-me/SKILL.md), [`benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md), [`blast-radius`](../../skills/blast-radius/SKILL.md), [`bro`](../../skills/bro/SKILL.md), [`correct`](../../skills/correct/SKILL.md), [`create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md), [`create-verification-skill`](../../skills/create-verification-skill/SKILL.md), [`figure-it-out`](../../skills/figure-it-out/SKILL.md), [`how`](../../skills/how/SKILL.md), [`in-your-own-words`](../../skills/in-your-own-words/SKILL.md), [`interrogate`](../../skills/interrogate/SKILL.md), [`ketchup`](../../skills/ketchup/SKILL.md), [`ketchup-video`](../../skills/ketchup-video/SKILL.md), [`maintain-formal-verification-skill`](../../skills/maintain-formal-verification-skill/SKILL.md), [`maintain-verification-skill`](../../skills/maintain-verification-skill/SKILL.md), [`make-bot-ui`](../../skills/make-bot-ui/SKILL.md), [`no-comments`](../../skills/no-comments/SKILL.md), [`no-prose`](../../skills/no-prose/SKILL.md), [`poteto-help`](../../skills/poteto-help/SKILL.md), [`poteto-mode`](../../skills/poteto-mode/SKILL.md), [`pstack-tdd`](../../skills/pstack-tdd/SKILL.md), [`pstack-teach`](../../skills/pstack-teach/SKILL.md), [`recall`](../../skills/recall/SKILL.md), [`reflect`](../../skills/reflect/SKILL.md), [`reframe`](../../skills/reframe/SKILL.md), [`setup-pstack`](../../skills/setup-pstack/SKILL.md), [`sharpen`](../../skills/sharpen/SKILL.md), [`show-me-your-work`](../../skills/show-me-your-work/SKILL.md), [`statechart`](../../skills/statechart/SKILL.md), [`swarm`](../../skills/swarm/SKILL.md), [`technical-writing`](../../skills/technical-writing/SKILL.md), [`typescript-best-practices`](../../skills/typescript-best-practices/SKILL.md), [`unslop`](../../skills/unslop/SKILL.md), [`why`](../../skills/why/SKILL.md).

원칙: [`principle-attack-the-premise`](../../skills/principle-attack-the-premise/SKILL.md), [`principle-boundary-discipline`](../../skills/principle-boundary-discipline/SKILL.md), [`principle-build-the-lever`](../../skills/principle-build-the-lever/SKILL.md), [`principle-encode-lessons-in-structure`](../../skills/principle-encode-lessons-in-structure/SKILL.md), [`principle-exhaust-the-design-space`](../../skills/principle-exhaust-the-design-space/SKILL.md), [`principle-experience-first`](../../skills/principle-experience-first/SKILL.md), [`principle-explain-the-number`](../../skills/principle-explain-the-number/SKILL.md), [`principle-fix-root-causes`](../../skills/principle-fix-root-causes/SKILL.md), [`principle-foundational-thinking`](../../skills/principle-foundational-thinking/SKILL.md), [`principle-guard-the-context-window`](../../skills/principle-guard-the-context-window/SKILL.md), [`principle-laziness-protocol`](../../skills/principle-laziness-protocol/SKILL.md), [`principle-make-operations-idempotent`](../../skills/principle-make-operations-idempotent/SKILL.md), [`principle-migrate-callers-then-delete-legacy-apis`](../../skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md), [`principle-minimize-reader-load`](../../skills/principle-minimize-reader-load/SKILL.md), [`principle-model-the-domain`](../../skills/principle-model-the-domain/SKILL.md), [`principle-never-block-on-the-human`](../../skills/principle-never-block-on-the-human/SKILL.md), [`principle-outcome-oriented-execution`](../../skills/principle-outcome-oriented-execution/SKILL.md), [`principle-prove-it-works`](../../skills/principle-prove-it-works/SKILL.md), [`principle-redesign-from-first-principles`](../../skills/principle-redesign-from-first-principles/SKILL.md), [`principle-separate-before-serializing-shared-state`](../../skills/principle-separate-before-serializing-shared-state/SKILL.md), [`principle-sequence-verifiable-units`](../../skills/principle-sequence-verifiable-units/SKILL.md), [`principle-subtract-before-you-add`](../../skills/principle-subtract-before-you-add/SKILL.md), [`principle-test-behavior-not-implementation`](../../skills/principle-test-behavior-not-implementation/SKILL.md), [`principle-type-system-discipline`](../../skills/principle-type-system-discipline/SKILL.md).

</details>

<details>
<summary>ub-mode (스킬 1개)</summary>

[`ub-mode`](../../skills/ub-mode/SKILL.md).

</details>

## 라이선스 및 출처

[MIT 라이선스](../../LICENSE)로 배포됩니다. 전체 업스트림 저작권 표시 및 라이선스 정보는 [NOTICE.md](../../NOTICE.md)에 문서화되어 있습니다.
