# pr-review-bot setup

Needs macOS, `python3`, an authenticated GitHub CLI (`gh auth login`), and
running T3 Code with its `t3` CLI installed.

## Set up

1. From touch-grass, run `./scripts/install.sh --target codex`. Choose
   `claude`, `gemini`, or `all` if that matches your T3 Code setup. If the
   installer warns about `PATH`, run `export PATH="$HOME/.local/bin:$PATH"`.
2. In each GitHub clone you want reviewed, run `pr-review-bot add`. The
   command reads the clone's origin and registers it in T3 Code as needed.
   From another directory, use `pr-review-bot add owner/name /path/to/clone`.
3. Run `pr-review-bot on`, then `pr-review-bot status`. If setup fails, run
   `pr-review-bot doctor` for the commands to fix it.

## Day to day

- `pr-review-bot off` pauses polling. Use `on` to resume or restart after
  fixing a broken setup. Use `run` to poll once.
- `pr-review-bot status` shows the runs started today, the daily cap, recent
  PRs, and the last log lines. The default is 1000 runs per local day. Use
  `pr-review-bot cap 100` to change it or `pr-review-bot cap off` for unlimited.
- A repo member can comment `@<you> /sol-loop` on a configured PR to request a
  [Sol review](../review/references/sol-loop.md). The bot reacts 👀 when it
  starts. Sol requests skip the wait and count toward the same cap.
- `pr-review-bot remove owner/name` stops polling that repo.
- `pr-review-bot uninstall` turns off the poller and removes the config,
  local state, BarHub widget, and fetched bot refs in the configured clones.

## BarHub

If BarHub is installed, the widget appears automatically after `add`, `on`,
or the next poll. It shows recent PRs, the run count, and the daily cap. A PR
is marked `reviewed` once T3 Code accepts its review thread. The widget has
**Poll Now**, **Pause** or **Resume**, and **Open Log** actions. [BarHub](https://github.com/tinwritescode/barhub)
