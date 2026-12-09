![touch-grass](../../assets/touch-grass-banner.svg)

# touch-grass

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](../../LICENSE)
[![Skills: 120](https://img.shields.io/badge/skills-120-2ea44f.svg)](#danh-mục-đầy-đủ-các-skill)
[![Upstreams: 4](https://img.shields.io/badge/upstream%20stacks-4-6f42c1.svg)](#các-upstream-stack-đi-kèm)

[English](../../README.md) · **Tiếng Việt** · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Đóng góp bản dịch](CONTRIBUTING.md)

Bộ agent skill được tuyển chọn để bạn có thể khởi chạy coding agent, rời máy, và quay lại với những pull request đã được kiểm chứng thay vì code kém chất lượng.

`touch-grass` tập hợp 120 skill từ bốn upstream repository (`tstack`, `pstack`, `mattpocock/skills` và `ub-mode`), các luồng điều phối hằng ngày của Tín, cùng bộ cập nhật 3-way merge mang tính xác định giúp giữ mọi upstream stack luôn mới mà không ghi đè các tùy chỉnh cục bộ.

## Bắt đầu nhanh

Clone repository và chạy script cài đặt (idempotent, chạy lặp lại an toàn).

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
cd ~/Coding/side/touch-grass
./scripts/install.sh --dry-run
./scripts/install.sh
```

Script cài đặt tạo symlink cho toàn bộ 120 skill vào `~/.claude/skills` và các định nghĩa subagent đi kèm vào `~/.claude/agents`. Công cụ tự động chuyển đổi các symlink cũ từ `tinwritescode/skills` và cảnh báo nếu bộ nhớ đệm plugin `pstack` cài riêng gây trùng lặp skill.

Để cài đặt đồng thời cho Claude Code, Codex và Gemini:

```sh
./scripts/install.sh --target all
```

Các giá trị khả dụng của `--target` gồm `claude` (mặc định), `codex`, `gemini` và `all`. Truyền `--force` để thay thế các symlink hiện có đang trỏ sang nơi khác. Các thư mục thường (không phải symlink) đang tồn tại sẽ không bao giờ bị ghi đè.

## Cách pipeline của Touch Grass hoạt động

```mermaid
flowchart LR
    A["/understand<br/>Nắm bối cảnh, định khung, chốt hướng"] --> B["ub-mode + /tdd<br/>Thay đổi tối giản, có kiểm chứng"]
    B --> C["Giai đoạn 1: Làm sạch<br/>no-comments + unslop"]
    C --> D["Giai đoạn 2: code-review<br/>Vòng lặp Standards + Spec"]
    D --> E["Giai đoạn 3: interrogate<br/>Truy lỗi có bằng chứng thực thi"]
    E --> F["Giai đoạn 4: council<br/>Hội đồng 3 nhà cung cấp tới 9/10"]
    F --> G["Giai đoạn 5: Bàn giao<br/>PR + babysit-pr"]
    G --> H{"Chế độ"}
    H -->|mặc định| I["full-stop<br/>Mở PR chờ bước merge"]
    H -->|chủ động bật| J["full-send<br/>Tự merge khi CI xanh"]
```

Hầu hết công việc đi theo bốn bước:

1. Chạy [`/understand`](../../skills/understand/SKILL.md) khi mục tiêu, lịch sử hệ thống, ranh giới phạm vi hoặc mức độ ảnh hưởng chưa rõ. Skill này chỉ nạp đúng 1 đến 3 sub-skill cần thiết cho những điểm bạn thực sự chưa nắm rõ.
2. Triển khai cùng [`ub-mode`](../../skills/ub-mode/SKILL.md) và [`/tdd`](../../skills/tdd/SKILL.md) theo từng lát cắt nhỏ có thể kiểm chứng.
3. Giao khâu hoàn thiện và bàn giao cho [`/full-loop`](../../skills/full-loop/SKILL.md). Pipeline này dọn comment và văn bản thừa, chạy vòng lặp `code-review` cho tới khi đạt chuẩn Standards và Spec, chạy `interrogate` để bắt lỗi thực thi trước khi review, chạy `council` đến mức 9/10, tạo hoặc cập nhật PR kèm bằng chứng trước và sau, rồi chạy `babysit-pr` cho tới khi CI và các bot hoàn tất.
4. Giữ cho PR và quá trình review nhóm chạy trơn tru mà không cần canh tay với [`/babysit-pr`](../../skills/babysit-pr/SKILL.md), [`/babysit-comments`](../../skills/babysit-comments/SKILL.md) và [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md).

## Gõ lệnh gì cho từng tình huống

Dùng bảng này làm bảng tra cứu lệnh nhanh hằng ngày.

| Tình huống | Lệnh cần chạy |
|---|---|
| Chưa chắc skill nào phù hợp với tác vụ của bạn | `/ask-tin Tôi cần refactor auth middleware mà không làm hỏng mobile client` |
| Cần hiểu lịch sử, mức độ ảnh hưởng, ranh giới hoặc làm rõ phạm vi trước khi code | `/understand tại sao billing retry hai lần và thay đổi khung thời gian sẽ ảnh hưởng gì?` |
| Chạy đầy đủ các playbook của `poteto-mode` (perf, hillclimb, forensics, visual parity, autonomous run) không cần Opus/Fable | `/touch-grass truy vết nguyên nhân scroll danh sách bị giật ở 60fps, sửa tận gốc và chứng minh mức cải thiện` |
| Chạy luồng build tự động và để PR sẵn sàng cho bước merge | `/full-loop thêm rate-limit headers cho /v1/tokens và kiểm chứng bằng curl` |
| Chạy luồng build tự động và cho phép agent tự merge khi CI xanh | `/full-loop full-send sửa lỗi off-by-one khi phân trang trong listOrders` |
| Luồng tự động nhanh hơn với bước review bằng `sol-loop`, dừng trước khi merge | `/full-stop cập nhật xác thực chữ ký webhook` |
| Chỉ tập trung review code lặp lại, không chạy vòng đời PR | `/sol-loop review phần diff chưa commit của tôi` |
| Triển khai ticket theo hướng test-first với `tdd` và `code-review`, dừng ở PR | `/implement-stop LIN-412` |
| Dùng các mô hình phản biện tấn công một diff rủi ro và chỉ giữ lại lỗi đã chứng minh được | `/interrogate review branch này trước khi mở PR` |
| Lược bỏ comment tường thuật thừa và văn phong AI kém tự nhiên trước khi mở PR hoặc viết RFC | `/no-comments` rồi `/unslop` và `/technical-writing` |
| Tìm các bình luận chưa được trả lời từ đồng đội trên PR và ticket Linear của bạn | `/babysit-comments` |
| Thiết lập review tự động cho các PR của đồng đội yêu cầu bạn review | `/pr-review-bot` |
| Biến những lần phải sửa lỗi lặp đi lặp lại của agent thành kiểm tra lint, type hoặc CI | `/correct` |
| Kéo bản cập nhật từ `tstack`, `pstack`, `aihero` và `ub-mode` | `/update-stacks` |

## Các skill cốt lõi của Touch Grass

Chín skill thuộc quyền sở hữu trực tiếp của `touch-grass` và không bao giờ bị ghi đè khi đồng bộ từ upstream.

| Skill | Mục đích |
|---|---|
| [`/touch-grass`](../../skills/touch-grass/SKILL.md) | `poteto-mode` của Tín: đầy đủ 22 playbook và 24 nguyên tắc kỹ thuật được điều chỉnh để tránh các mô hình Anthropic Opus 5.5 và Fable đắt đỏ, sử dụng thang ưu tiên Sol 6.2+ `xhigh`, Gemini 4 Neon `xhigh`, frontier, bỏ qua an toàn. |
| [`/ask-tin`](../../skills/ask-tin/SKILL.md) | Bộ định tuyến trên toàn bộ 120 skill trong `touch-grass`. Đọc file `SKILL.md` được chọn và trả về prompt sẵn sàng chạy. |
| [`/understand`](../../skills/understand/SKILL.md) | Bộ định tuyến trước khi code theo cơ chế nạp tăng dần trên `why`, `how`, `pstack-teach`, `blast-radius`, `reframe`, `sharpen`, `architect` và `grill-with-docs` hoặc `grilling`. Luôn thực thi đúng thứ tự Ground, Frame, Decide. |
| [`/full-loop`](../../skills/full-loop/SKILL.md) | Pipeline bàn giao đầu cuối kết hợp `full-stop` hoặc `full-send`, `no-comments`, `unslop`, `technical-writing`, `code-review` (Gemini 4 Neon), `interrogate` (tối đa 2 vòng, bỏ qua với diff không đổi hành vi), `council` (giới hạn tới 9/10) và `babysit-pr`. |
| [`/implement-stop`](../../skills/implement-stop/SKILL.md) | Quy trình TDD bám theo ticket (`tdd` kết hợp `code-review`), tự tạo và theo dõi PR rồi dừng ở trạng thái mở chờ bước merge. |
| [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md) | Bộ quét dùng Launchd kết hợp T3 Code để tự review các PR của đồng đội yêu cầu bạn review và theo dõi kiểm tra CI. Kèm unit test tại [`scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py). |
| [`/babysit-comments`](../../skills/babysit-comments/SKILL.md) | Quét các PR đang mở và issue Linear liên kết để tìm bình luận chưa được trả lời từ đồng đội, sau đó sửa, phản hồi hoặc hỏi quyết định của bạn. |
| [`/sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md) | Chuyển đổi `~/.claude/CLAUDE.md` và các tài liệu liên kết sang `~/.codex/AGENTS.md` và `~/.gemini/GEMINI.md`. |
| [`/update-stacks`](../../skills/update-stacks/SKILL.md) | Chạy [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) để kiểm tra và 3-way merge các bản cập nhật từ cả bốn upstream repository trong khi vẫn giữ nguyên các ghi đè cục bộ. |

## Thang ưu tiên mô hình

`touch-grass` không yêu cầu các mô hình Anthropic đắt đỏ như `claude-opus-5-5` hay `claude-fable-5-2`. Xuyên suốt [`/sol-loop`](../../skills/sol-loop/SKILL.md), [`/full-send`](../../skills/full-send/SKILL.md) và các skill `pstack` đi kèm (`poteto-mode`, `arena`, `interrogate`, `swarm`, `setup-pstack`, `agents/poteto-agent.md` và các playbook của `poteto-mode`), việc chọn subagent và reviewer tuân theo cùng một thang ưu tiên:

1. **GPT 6.2 Sol ở mức `xhigh`** (hoặc bất kỳ bản phát hành Sol mới hơn nào ở mức `xhigh`).
2. **Gemini 4 Neon ở mức `xhigh`** (hoặc mức reasoning effort cao nhất hiện có).
3. **Bất kỳ frontier model khả dụng nào khác** ở mức reasoning effort cao nhất, ưu tiên nhà cung cấp khác với phiên cha trong lúc review và chấm chéo.
4. **Bỏ qua an toàn.** Nếu không có mô hình ứng viên nào khả dụng hoặc tất cả đều lỗi quota, thanh toán hay xác thực, hãy bỏ qua bước hoặc vị trí tùy chọn đó và báo rõ lý do thay vì chặn tiến trình.

## Các upstream stack đi kèm

Mọi skill trong repository đều nằm tại `skills/<name>/SKILL.md` và được theo dõi trong [`upstream/manifest.json`](../../upstream/manifest.json).

| Stack | Upstream repository | Số skill | Cách xử lý cục bộ |
|---|---|---:|---|
| `touch-grass` | Repository này | 9 | Sở hữu trực tiếp. Không bao giờ bị ghi đè khi đồng bộ upstream. |
| `tstack` | [`t3dotgg/tstack`](https://github.com/t3dotgg/tstack) | 10 | Giữ nguyên ghi đè cục bộ trên `sol-loop`, `full-send`, `council` và `leaving-pr-comments`. |
| `aihero` | [`mattpocock/skills`](https://github.com/mattpocock/skills) | 40 | Toàn bộ skill đang hoạt động từ `engineering`, `productivity`, `misc` và `in-progress`. Loại bỏ các skill đã ngừng hỗ trợ. |
| `pstack` | [`cursor/plugins`](https://github.com/cursor/plugins) (`harness/pstack/claude-code`) | 60 | Đóng gói kèm `agents/` và `docs/`. Mô hình mặc định được điều chỉnh theo thang ưu tiên của `touch-grass`. Tự động đổi tên các skill trùng lặp: `tdd` thành `pstack-tdd`, `teach` thành `pstack-teach`. |
| `ub-mode` | [`unclebob/ub-mode`](https://github.com/unclebob/ub-mode) | 1 | Giữ nguyên ghi đè kích hoạt tự động cục bộ. |

Tổng cộng: **120 skill**, 2 subagent (`agents/comment-sicko.md`, `agents/poteto-agent.md`) và bộ điều hợp Claude Code (`docs/harness/claude-code.md`).

### Xử lý trùng tên

Cả `mattpocock/skills` và `pstack` đều có skill mang tên `tdd` và `teach`. `touch-grass` giữ lại cả hai phiên bản mà không làm mất phiên bản nào:

- `skills/tdd` và `skills/teach` lấy từ `mattpocock/skills` vì `implement`, `implement-spec`, `implement-stop` và `ask-matt` phụ thuộc trực tiếp vào chúng.
- Skill TDD viết regression test sửa lỗi và skill giải thích code của `pstack` nằm tại [`skills/pstack-tdd`](../../skills/pstack-tdd/SKILL.md) và [`skills/pstack-teach`](../../skills/pstack-teach/SKILL.md). [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) tự động áp dụng lại việc đổi tên frontmatter một cách xác định trong mọi lần cập nhật upstream.

## Giữ các upstream stack luôn cập nhật

Không bao giờ chép đè thủ công file từ upstream vào repository này. Hãy dùng [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) hoặc gọi [`/update-stacks`](../../skills/update-stacks/SKILL.md).

Kiểm tra các thay đổi từ upstream mà không chạm vào bất kỳ file cục bộ nào:

```sh
python3 scripts/sync-stacks.py --check
python3 scripts/sync-stacks.py --check --stack pstack
```

Áp dụng các bản cập nhật sạch và thực hiện 3-way merge:

```sh
python3 scripts/sync-stacks.py --apply
```

Cách 3-way merge bảo vệ các tùy chỉnh của `touch-grass`:

1. Mỗi file được vendor vào đều có `source_path` và `base_sha256` được ghi nhận trong [`upstream/manifest.json`](../../upstream/manifest.json).
2. 18 file có ghi đè chủ đích của `touch-grass` cũng lưu chính xác bản chụp gốc từ upstream trong `upstream/bases/`.
3. Nếu chỉ upstream thay đổi file, `sync-stacks.py` sẽ fast-forward trực tiếp.
4. Nếu chỉ `touch-grass` thay đổi file, `sync-stacks.py` giữ nguyên không đụng tới.
5. Nếu cả hai phía đều thay đổi file, `sync-stacks.py` chạy `git merge-file` đối chiếu với bản gốc đã lưu. Các bản merge sạch được áp dụng tự động và làm mới bản chụp gốc. Các chỉnh sửa chồng chéo sẽ để lại conflict marker chuẩn và giữ nguyên `base_commit` cho tới khi bạn xử lý xong.

## Kiểm chứng

Chạy bộ kiểm tra tính toàn vẹn tĩnh và các bộ kiểm thử tự động từ thư mục gốc của repository.

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
python3 -m unittest -v skills/pr-review-bot/scripts/test_pr_review_bot.py
```

Những gì các bước kiểm tra này đảm bảo:

- [`scripts/check-skills.py`](../../scripts/check-skills.py) xác minh toàn bộ 120 skill đều có YAML frontmatter hợp lệ khớp với tên thư mục, tên không trùng lặp, không có liên kết markdown tương đối bị hỏng, `.claude-plugin/plugin.json` hợp lệ, không còn conflict marker chưa xử lý, phủ 100% manifest và tồn tại đầy đủ bản chụp gốc cho mọi `local_override`.
- [`scripts/test_touch_grass.py`](../../scripts/test_touch_grass.py) chứng minh khả năng phát hiện lỗi của `check-skills.py`, kiểm thử chu trình 3-way merge (fast-forward, merge sạch, an toàn khi có conflict chồng chéo, giữ nguyên tên đổi khi trùng lặp và bảo vệ skill tự sở hữu), đồng thời chạy kiểm thử cài đặt sạch và di chuyển symlink trong một `$HOME` tạm thời.
- [`skills/pr-review-bot/scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py) xác minh khung giờ yên tĩnh, giới hạn hằng ngày, yêu cầu review qua bình luận Sol và cơ chế thử lại của `pr-review-bot`.

## Cấu trúc repository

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

## Danh mục đầy đủ các skill

<details>
<summary>touch-grass tùy chỉnh (9 skill)</summary>

[`ask-tin`](../../skills/ask-tin/SKILL.md), [`babysit-comments`](../../skills/babysit-comments/SKILL.md), [`full-loop`](../../skills/full-loop/SKILL.md), [`implement-stop`](../../skills/implement-stop/SKILL.md), [`pr-review-bot`](../../skills/pr-review-bot/SKILL.md), [`sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md), [`touch-grass`](../../skills/touch-grass/SKILL.md), [`understand`](../../skills/understand/SKILL.md), [`update-stacks`](../../skills/update-stacks/SKILL.md).

</details>

<details>
<summary>tstack (10 skill)</summary>

[`babysit-pr`](../../skills/babysit-pr/SKILL.md), [`catch-up`](../../skills/catch-up/SKILL.md), [`council`](../../skills/council/SKILL.md), [`file-pr`](../../skills/file-pr/SKILL.md), [`full-send`](../../skills/full-send/SKILL.md), [`full-stop`](../../skills/full-stop/SKILL.md), [`leaving-pr-comments`](../../skills/leaving-pr-comments/SKILL.md), [`modernize`](../../skills/modernize/SKILL.md), [`sol-loop`](../../skills/sol-loop/SKILL.md), [`takeover`](../../skills/takeover/SKILL.md).

</details>

<details>
<summary>AI Hero / mattpocock/skills (40 skill)</summary>

[`ask-matt`](../../skills/ask-matt/SKILL.md), [`chief-of-staff`](../../skills/chief-of-staff/SKILL.md), [`claude-handoff`](../../skills/claude-handoff/SKILL.md), [`code-review`](../../skills/code-review/SKILL.md), [`codebase-design`](../../skills/codebase-design/SKILL.md), [`diagnosing-bugs`](../../skills/diagnosing-bugs/SKILL.md), [`domain-modeling`](../../skills/domain-modeling/SKILL.md), [`git-guardrails-claude-code`](../../skills/git-guardrails-claude-code/SKILL.md), [`grill-me`](../../skills/grill-me/SKILL.md), [`grill-with-docs`](../../skills/grill-with-docs/SKILL.md), [`grilling`](../../skills/grilling/SKILL.md), [`handoff`](../../skills/handoff/SKILL.md), [`implement`](../../skills/implement/SKILL.md), [`implement-spec`](../../skills/implement-spec/SKILL.md), [`improve-codebase-architecture`](../../skills/improve-codebase-architecture/SKILL.md), [`loop-me`](../../skills/loop-me/SKILL.md), [`migrate-to-shoehorn`](../../skills/migrate-to-shoehorn/SKILL.md), [`perfect-docs`](../../skills/perfect-docs/SKILL.md), [`pr`](../../skills/pr/SKILL.md), [`prototype`](../../skills/prototype/SKILL.md), [`research`](../../skills/research/SKILL.md), [`retro`](../../skills/retro/SKILL.md), [`scaffold-exercises`](../../skills/scaffold-exercises/SKILL.md), [`setup-matt-pocock-skills`](../../skills/setup-matt-pocock-skills/SKILL.md), [`setup-pre-commit`](../../skills/setup-pre-commit/SKILL.md), [`setup-ts-deep-modules`](../../skills/setup-ts-deep-modules/SKILL.md), [`software-factory`](../../skills/software-factory/SKILL.md), [`tdd`](../../skills/tdd/SKILL.md), [`teach`](../../skills/teach/SKILL.md), [`to-questionnaire`](../../skills/to-questionnaire/SKILL.md), [`to-spec`](../../skills/to-spec/SKILL.md), [`to-tickets`](../../skills/to-tickets/SKILL.md), [`triage`](../../skills/triage/SKILL.md), [`wait-what`](../../skills/wait-what/SKILL.md), [`wayfinder`](../../skills/wayfinder/SKILL.md), [`wizard`](../../skills/wizard/SKILL.md), [`writing-beats`](../../skills/writing-beats/SKILL.md), [`writing-for-agents`](../../skills/writing-for-agents/SKILL.md), [`writing-fragments`](../../skills/writing-fragments/SKILL.md), [`writing-shape`](../../skills/writing-shape/SKILL.md).

</details>

<details>
<summary>pstack (60 skill: 36 workflow skill + 24 nguyên tắc)</summary>

Workflow skill: [`architect`](../../skills/architect/SKILL.md), [`arena`](../../skills/arena/SKILL.md), [`automate-me`](../../skills/automate-me/SKILL.md), [`benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md), [`blast-radius`](../../skills/blast-radius/SKILL.md), [`bro`](../../skills/bro/SKILL.md), [`correct`](../../skills/correct/SKILL.md), [`create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md), [`create-verification-skill`](../../skills/create-verification-skill/SKILL.md), [`figure-it-out`](../../skills/figure-it-out/SKILL.md), [`how`](../../skills/how/SKILL.md), [`in-your-own-words`](../../skills/in-your-own-words/SKILL.md), [`interrogate`](../../skills/interrogate/SKILL.md), [`ketchup`](../../skills/ketchup/SKILL.md), [`ketchup-video`](../../skills/ketchup-video/SKILL.md), [`maintain-formal-verification-skill`](../../skills/maintain-formal-verification-skill/SKILL.md), [`maintain-verification-skill`](../../skills/maintain-verification-skill/SKILL.md), [`make-bot-ui`](../../skills/make-bot-ui/SKILL.md), [`no-comments`](../../skills/no-comments/SKILL.md), [`no-prose`](../../skills/no-prose/SKILL.md), [`poteto-help`](../../skills/poteto-help/SKILL.md), [`poteto-mode`](../../skills/poteto-mode/SKILL.md), [`pstack-tdd`](../../skills/pstack-tdd/SKILL.md), [`pstack-teach`](../../skills/pstack-teach/SKILL.md), [`recall`](../../skills/recall/SKILL.md), [`reflect`](../../skills/reflect/SKILL.md), [`reframe`](../../skills/reframe/SKILL.md), [`setup-pstack`](../../skills/setup-pstack/SKILL.md), [`sharpen`](../../skills/sharpen/SKILL.md), [`show-me-your-work`](../../skills/show-me-your-work/SKILL.md), [`statechart`](../../skills/statechart/SKILL.md), [`swarm`](../../skills/swarm/SKILL.md), [`technical-writing`](../../skills/technical-writing/SKILL.md), [`typescript-best-practices`](../../skills/typescript-best-practices/SKILL.md), [`unslop`](../../skills/unslop/SKILL.md), [`why`](../../skills/why/SKILL.md).

Nguyên tắc: [`principle-attack-the-premise`](../../skills/principle-attack-the-premise/SKILL.md), [`principle-boundary-discipline`](../../skills/principle-boundary-discipline/SKILL.md), [`principle-build-the-lever`](../../skills/principle-build-the-lever/SKILL.md), [`principle-encode-lessons-in-structure`](../../skills/principle-encode-lessons-in-structure/SKILL.md), [`principle-exhaust-the-design-space`](../../skills/principle-exhaust-the-design-space/SKILL.md), [`principle-experience-first`](../../skills/principle-experience-first/SKILL.md), [`principle-explain-the-number`](../../skills/principle-explain-the-number/SKILL.md), [`principle-fix-root-causes`](../../skills/principle-fix-root-causes/SKILL.md), [`principle-foundational-thinking`](../../skills/principle-foundational-thinking/SKILL.md), [`principle-guard-the-context-window`](../../skills/principle-guard-the-context-window/SKILL.md), [`principle-laziness-protocol`](../../skills/principle-laziness-protocol/SKILL.md), [`principle-make-operations-idempotent`](../../skills/principle-make-operations-idempotent/SKILL.md), [`principle-migrate-callers-then-delete-legacy-apis`](../../skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md), [`principle-minimize-reader-load`](../../skills/principle-minimize-reader-load/SKILL.md), [`principle-model-the-domain`](../../skills/principle-model-the-domain/SKILL.md), [`principle-never-block-on-the-human`](../../skills/principle-never-block-on-the-human/SKILL.md), [`principle-outcome-oriented-execution`](../../skills/principle-outcome-oriented-execution/SKILL.md), [`principle-prove-it-works`](../../skills/principle-prove-it-works/SKILL.md), [`principle-redesign-from-first-principles`](../../skills/principle-redesign-from-first-principles/SKILL.md), [`principle-separate-before-serializing-shared-state`](../../skills/principle-separate-before-serializing-shared-state/SKILL.md), [`principle-sequence-verifiable-units`](../../skills/principle-sequence-verifiable-units/SKILL.md), [`principle-subtract-before-you-add`](../../skills/principle-subtract-before-you-add/SKILL.md), [`principle-test-behavior-not-implementation`](../../skills/principle-test-behavior-not-implementation/SKILL.md), [`principle-type-system-discipline`](../../skills/principle-type-system-discipline/SKILL.md).

</details>

<details>
<summary>ub-mode (1 skill)</summary>

[`ub-mode`](../../skills/ub-mode/SKILL.md).

</details>

## Giấy phép và ghi nhận

Phát hành theo [Giấy phép MIT](../../LICENSE). Thông tin ghi nhận nguồn gốc và giấy phép đầy đủ của các upstream được trình bày tại [NOTICE.md](../../NOTICE.md).
