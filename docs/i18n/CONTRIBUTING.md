# Contributing README Translations

Thank you for helping make `touch-grass` accessible in more languages.

The root [`README.md`](../../README.md) (English) is the canonical source of truth. Translations live in `docs/i18n/README.<locale>.md` so the repository root stays clean and upstream stack syncs (`scripts/sync-stacks.py`) never touch translated files.

## Supported languages

| Language | Locale | File |
|---|---|---|
| English (canonical) | `en` | [`README.md`](../../README.md) |
| Tiếng Việt | `vi` | [`docs/i18n/README.vi.md`](README.vi.md) |
| 简体中文 | `zh-CN` | [`docs/i18n/README.zh-CN.md`](README.zh-CN.md) |
| 日本語 | `ja` | [`docs/i18n/README.ja.md`](README.ja.md) |
| 한국어 | `ko` | [`docs/i18n/README.ko.md`](README.ko.md) |
| Español | `es` | [`docs/i18n/README.es.md`](README.es.md) |

## Adding a new language

1. **Pick a BCP 47 locale tag** for the filename:
   - Use a two-letter language code when one variant is standard (for example `vi`, `ja`, `ko`, `es`, `fr`, `de`).
   - Add a region or script subtag when written forms differ (for example `zh-CN`, `zh-TW`, `pt-BR`).
2. **Copy the canonical README** to `docs/i18n/README.<locale>.md`:
   ```sh
   cp README.md docs/i18n/README.<locale>.md
   ```
3. **Adjust relative paths** because files in `docs/i18n/` sit two directories below the repository root:
   - `assets/touch-grass-banner.svg` -> `../../assets/touch-grass-banner.svg`
   - `LICENSE` -> `../../LICENSE`
   - `NOTICE.md` -> `../../NOTICE.md`
   - `skills/...` -> `../../skills/...`
   - `scripts/...` -> `../../scripts/...`
   - `upstream/...` -> `../../upstream/...`
4. **Update the language switcher bar** right below the badges:
   - In `README.md`, add `[<Native Name>](docs/i18n/README.<locale>.md)` before the contribution link.
   - In every `docs/i18n/README.*.md`, add `[<Native Name>](README.<locale>.md)` (bold the current language without a link, and link English to `../../README.md`).
   - Add the new language to the **Supported languages** table in this file.
5. **Check badge anchor links** (`#...`) at the top of your translation so the **Skills: 120** and **Upstreams: 4** badges jump to your translated **Complete skill catalog** and **Bundled upstream stacks** headings on GitHub.

## Translation guidelines

### Translate

- Section headings, body paragraphs, and callouts.
- Table headers and descriptions in **What to type**, **Core Touch Grass skills**, and **Bundled upstream stacks**.
- Natural-language labels inside the Mermaid diagram (keep command names intact).
- `<summary>` labels in the collapsible skill catalog and the "Contribute a translation" link label.

### Keep verbatim (do not translate)

- Slash commands and skill folder names (`/full-loop`, `/understand`, `/touch-grass`, `ub-mode`, `pstack-tdd`, `pstack-teach`).
- Shell commands, CLI flags, environment variables, and file paths (`./scripts/install.sh --target all`, `python3 scripts/check-skills.py`, `~/.claude/skills`, `skills/<name>/SKILL.md`, `upstream/manifest.json`).
- Upstream repository names and model names (`tstack`, `pstack`, `mattpocock/skills`, `GPT 6.2 Sol`, `Gemini 4 Neon`, `xhigh`).
- The inline code skill names inside the **Complete skill catalog** links (for example ``[`ask-tin`](../../skills/ask-tin/SKILL.md)``).
- The project name `touch-grass` and author name `Tín`.

### Style

- Keep sentences direct, concrete, and accurate to the English README.
- Prefer natural technical phrasing used by developers in your language over literal word-for-word translation.
- Preserve every command, link, and skill count (120 skills across 4 upstream stacks + 9 owned skills).

## Updating an existing translation

To see what changed in the English README since a translation was last updated:

```sh
git log -p -n 5 -- README.md
```

Sync only the changed sections in `docs/i18n/README.<locale>.md` so diffs stay small and easy to review.

## Verification before opening a PR

Run the integrity checker and test suite from the repository root:

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
```

`scripts/check-skills.py` validates every relative markdown link and checks for unresolved git conflict markers across `README.md`, all 120 skills, and every file in `docs/i18n/*.md`.

## Pull request checklist

- [ ] File is placed at `docs/i18n/README.<locale>.md` with a valid BCP 47 locale tag.
- [ ] All relative paths point to `../../...` and pass `python3 scripts/check-skills.py`.
- [ ] Language switcher bar is updated in `README.md`, all `docs/i18n/README.*.md` files, and the table in `docs/i18n/CONTRIBUTING.md`.
- [ ] All 120 skill links and CLI commands remain intact.
- [ ] PR title follows `docs(i18n): add <Language> README translation` or `docs(i18n): update <Language> README translation`.
