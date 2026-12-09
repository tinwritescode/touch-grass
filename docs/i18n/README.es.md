![touch-grass](../../assets/touch-grass-banner.svg)

# touch-grass

[![Licencia: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](../../LICENSE)
[![Skills: 120](https://img.shields.io/badge/skills-120-2ea44f.svg)](#catálogo-completo-de-skills)
[![Upstreams: 4](https://img.shields.io/badge/upstream%20stacks-4-6f42c1.svg)](#stacks-upstream-incluidos)

[English](../../README.md) · [Tiếng Việt](README.vi.md) · [简体中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · **Español** · [Contribuir una traducción](CONTRIBUTING.md)

Skills curados para agentes de código, diseñados para que puedas lanzar un agente, alejarte del teclado y volver a encontrar pull requests verificados en lugar de código basura.

`touch-grass` reúne 120 skills de cuatro repositorios upstream (`tstack`, `pstack`, `mattpocock/skills` y `ub-mode`), los flujos diarios de orquestación de Tín y un actualizador determinista con fusión a tres vías que mantiene cada stack upstream al día sin sobrescribir las personalizaciones locales.

## Inicio rápido

Clona el repositorio y ejecuta el instalador idempotente.

```sh
git clone https://github.com/tinwritescode/touch-grass.git ~/Coding/side/touch-grass
cd ~/Coding/side/touch-grass
./scripts/install.sh --dry-run
./scripts/install.sh
```

El instalador crea enlaces simbólicos de los 120 skills en `~/.claude/skills` y de las definiciones de subagentes incluidas en `~/.claude/agents`. Migra automáticamente los enlaces simbólicos heredados de `tinwritescode/skills` y advierte si una caché independiente del plugin `pstack` duplicaría skills.

Para instalar en Claude Code, Codex y Gemini al mismo tiempo:

```sh
./scripts/install.sh --target all
```

Los valores disponibles para `--target` son `claude` (predeterminado), `codex`, `gemini` y `all`. Pasa `--force` para reemplazar enlaces simbólicos existentes que apunten a otro destino. Los directorios existentes que no sean enlaces simbólicos nunca se sobrescriben.

## Cómo funciona el pipeline de Touch Grass

```mermaid
flowchart LR
    A["/understand<br/>Contextualizar, enmarcar, decidir"] --> B["ub-mode + /tdd<br/>Cambio mínimo verificado"]
    B --> C["Etapa 1: Limpieza<br/>no-comments + unslop"]
    C --> D["Etapa 2: code-review<br/>Bucle de Standards + Spec"]
    D --> E["Etapa 3: interrogate<br/>Pruebas adversarias con evidencia"]
    E --> F["Etapa 4: council<br/>Panel de 3 proveedores hasta 9/10"]
    F --> G["Etapa 5: Entrega<br/>PR + babysit-pr"]
    G --> H{"Modo"}
    H -->|predeterminado| I["full-stop<br/>Abierto antes del merge"]
    H -->|activación explícita| J["full-send<br/>Merge al pasar CI"]
```

La mayor parte del trabajo sigue cuatro pasos:

1. Ejecuta [`/understand`](../../skills/understand/SKILL.md) cuando la intención, el historial, los límites o el radio de impacto no estén claros. Solo carga los 1 a 3 sub-skills necesarios para tus dudas concretas.
2. Implementa con [`ub-mode`](../../skills/ub-mode/SKILL.md) y [`/tdd`](../../skills/tdd/SKILL.md) en incrementos pequeños y verificables.
3. Delega la entrega a [`/full-loop`](../../skills/full-loop/SKILL.md). Limpia comentarios y prosa, itera `code-review` hasta que Standards y Spec queden limpios, ejecuta `interrogate` para detectar errores reproducibles antes de la revisión, ejecuta `council` hasta alcanzar 9/10, abre o actualiza el PR con pruebas de antes y después, y ejecuta `babysit-pr` hasta que CI y los bots terminen.
4. Mantén los PRs y las revisiones del equipo avanzando de forma autónoma con [`/babysit-pr`](../../skills/babysit-pr/SKILL.md), [`/babysit-comments`](../../skills/babysit-comments/SKILL.md) y [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md).

## Qué escribir

Usa esta tabla como referencia rápida de comandos diarios.

| Situación | Comando a ejecutar |
|---|---|
| No sabes qué skill encaja con tu tarea | `/ask-tin I need to refactor auth middleware without breaking mobile clients` |
| Necesitas historial, radio de impacto, límites o un alcance más preciso antes de programar | `/understand why does billing retry twice and what breaks if I change the window?` |
| Ejecutar los playbooks completos de `poteto-mode` (rendimiento, hillclimb, análisis forense, paridad visual, ejecución autónoma) sin Opus/Fable | `/touch-grass trace why list scroll janks at 60fps, fix the root cause, and prove the gain` |
| Iniciar una implementación autónoma y dejar el PR listo para merge | `/full-loop add rate-limit headers to /v1/tokens and prove with curl` |
| Iniciar una implementación autónoma y permitir que el agente haga merge cuando CI esté en verde | `/full-loop full-send fix the off-by-one pagination bug in listOrders` |
| Ejecución autónoma más rápida con revisión de `sol-loop`, deteniéndose antes del merge | `/full-stop update webhook signature verification` |
| Solo revisión de código iterativa y enfocada, sin ciclo de vida de PR | `/sol-loop review my uncommitted diff` |
| Implementar un ticket guiado por pruebas con `tdd` y `code-review`, deteniéndose en el PR | `/implement-stop LIN-412` |
| Atacar un diff arriesgado con modelos adversarios y conservar solo los bugs demostrados | `/interrogate review this branch before I open the PR` |
| Eliminar comentarios narrativos y prosa de relleno generada por IA antes de un PR o RFC | `/no-comments`, luego `/unslop` y `/technical-writing` |
| Encontrar comentarios sin responder de compañeros en tus PRs y tickets de Linear | `/babysit-comments` |
| Configurar revisiones automáticas en los PRs de compañeros que solicitan tu revisión | `/pr-review-bot` |
| Convertir correcciones repetidas al agente en reglas de lint, tipos o checks de CI | `/correct` |
| Traer actualizaciones upstream de `tstack`, `pstack`, `aihero` y `ub-mode` | `/update-stacks` |

## Skills principales de Touch Grass

Nueve skills pertenecen directamente a `touch-grass` y nunca se sobrescriben durante las sincronizaciones con upstream.

| Skill | Propósito |
|---|---|
| [`/touch-grass`](../../skills/touch-grass/SKILL.md) | El `poteto-mode` de Tín: los 22 playbooks y 24 principios de ingeniería adaptados para evitar los costosos modelos Anthropic Opus 5.5 y Fable, usando la escalera Sol 6.2+ `xhigh`, Gemini 4 Neon `xhigh`, modelo de frontera u omisión. |
| [`/ask-tin`](../../skills/ask-tin/SKILL.md) | Enrutador sobre los 120 skills de `touch-grass`. Lee el `SKILL.md` elegido y devuelve un prompt listo para ejecutar. |
| [`/understand`](../../skills/understand/SKILL.md) | Enrutador previo al código con divulgación progresiva sobre `why`, `how`, `pstack-teach`, `blast-radius`, `reframe`, `sharpen`, `architect` y `grill-with-docs` o `grilling`. Se ejecuta siempre en orden estricto: contextualizar, enmarcar y decidir. |
| [`/full-loop`](../../skills/full-loop/SKILL.md) | Pipeline de entrega de extremo a extremo que combina `full-stop` o `full-send`, `no-comments`, `unslop`, `technical-writing`, `code-review` (Gemini 4 Neon), `interrogate` (limitado a 2 rondas, omitido en diffs sin cambios de comportamiento), `council` (hasta 9/10) y `babysit-pr`. |
| [`/implement-stop`](../../skills/implement-stop/SKILL.md) | Flujo TDD guiado por tickets (`tdd` más `code-review`) que abre y supervisa el PR y se detiene abierto antes del merge. |
| [`/pr-review-bot`](../../skills/pr-review-bot/SKILL.md) | Sondeador con launchd y T3 Code que revisa los PRs de compañeros que solicitan tu revisión y vigila los checks de CI. Incluye pruebas unitarias en [`scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py). |
| [`/babysit-comments`](../../skills/babysit-comments/SKILL.md) | Explora PRs abiertos e issues vinculados en Linear en busca de comentarios sin responder de tus compañeros, y luego corrige, responde o te pide una decisión. |
| [`/sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md) | Traduce `~/.claude/CLAUDE.md` y sus documentos enlazados a `~/.codex/AGENTS.md` y `~/.gemini/GEMINI.md`. |
| [`/update-stacks`](../../skills/update-stacks/SKILL.md) | Ejecuta [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) para comprobar y aplicar actualizaciones mediante fusión a tres vías desde los cuatro repositorios upstream preservando los ajustes locales. |

## Escalera de prioridad de modelos

`touch-grass` no requiere modelos costosos de Anthropic como `claude-opus-5-5` o `claude-fable-5-2`. En [`/sol-loop`](../../skills/sol-loop/SKILL.md), [`/full-send`](../../skills/full-send/SKILL.md) y los skills incluidos de `pstack` (`poteto-mode`, `arena`, `interrogate`, `swarm`, `setup-pstack`, `agents/poteto-agent.md` y los playbooks de `poteto-mode`), la selección de subagentes y revisores sigue una única escalera de prioridad compartida:

1. **GPT 6.2 Sol en `xhigh`** (o cualquier versión más reciente de Sol en `xhigh`).
2. **Gemini 4 Neon en `xhigh`** (o su máximo esfuerzo de razonamiento disponible).
3. **Cualquier otro modelo de frontera disponible** en su máximo esfuerzo de razonamiento, priorizando un proveedor distinto al de la sesión principal durante las revisiones y evaluaciones cruzadas.
4. **Omisión controlada.** Si ningún modelo candidato está disponible o todos fallan por cuota, facturación o autenticación, omite el paso o puesto opcional e informa el motivo en lugar de bloquear la ejecución.

## Stacks upstream incluidos

Cada skill del repositorio vive en `skills/<name>/SKILL.md` y está registrado en [`upstream/manifest.json`](../../upstream/manifest.json).

| Stack | Repositorio upstream | Skills | Gestión local |
|---|---|---:|---|
| `touch-grass` | Este repositorio | 9 | Propiedad directa. Nunca se sobrescribe en sincronizaciones upstream. |
| `tstack` | [`t3dotgg/tstack`](https://github.com/t3dotgg/tstack) | 10 | Se preservan las sobrescrituras locales en `sol-loop`, `full-send`, `council` y `leaving-pr-comments`. |
| `aihero` | [`mattpocock/skills`](https://github.com/mattpocock/skills) | 40 | Todos los skills activos de `engineering`, `productivity`, `misc` e `in-progress`. Los skills obsoletos quedan excluidos. |
| `pstack` | [`cursor/plugins`](https://github.com/cursor/plugins) (`harness/pstack/claude-code`) | 60 | Incluye `agents/` y `docs/`. Modelos predeterminados adaptados a la escalera de `touch-grass`. Las colisiones se renombran automáticamente: `tdd` pasa a `pstack-tdd` y `teach` pasa a `pstack-teach`. |
| `ub-mode` | [`unclebob/ub-mode`](https://github.com/unclebob/ub-mode) | 1 | Se preserva la sobrescritura local del disparador automático. |

Total: **120 skills**, 2 subagentes (`agents/comment-sicko.md`, `agents/poteto-agent.md`) y el adaptador de Claude Code (`docs/harness/claude-code.md`).

### Resolución de colisiones

Tanto `mattpocock/skills` como `pstack` incluyen skills llamados `tdd` y `teach`. `touch-grass` conserva ambas versiones sin perder ninguna:

- `skills/tdd` y `skills/teach` provienen de `mattpocock/skills` porque `implement`, `implement-spec`, `implement-stop` y `ask-matt` dependen directamente de ellos.
- Las versiones de `pstack` (TDD para pruebas de regresión en corrección de errores y `teach` para explicar código) viven en [`skills/pstack-tdd`](../../skills/pstack-tdd/SKILL.md) y [`skills/pstack-teach`](../../skills/pstack-teach/SKILL.md). [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) vuelve a aplicar el renombrado en el frontmatter de forma determinista en cada actualización upstream.

## Mantener actualizados los stacks upstream

Nunca copies archivos upstream manualmente sobre este repositorio. Usa [`scripts/sync-stacks.py`](../../scripts/sync-stacks.py) o invoca [`/update-stacks`](../../skills/update-stacks/SKILL.md).

Comprueba qué cambió en upstream sin modificar ningún archivo local:

```sh
python3 scripts/sync-stacks.py --check
python3 scripts/sync-stacks.py --check --stack pstack
```

Aplica actualizaciones limpias y fusiones a tres vías:

```sh
python3 scripts/sync-stacks.py --apply
```

Cómo protege la fusión a tres vías las personalizaciones de `touch-grass`:

1. Cada archivo importado tiene registrados su `source_path` y su `base_sha256` en [`upstream/manifest.json`](../../upstream/manifest.json).
2. Los 18 archivos con sobrescrituras intencionales de `touch-grass` también conservan su instantánea base exacta de upstream en `upstream/bases/`.
3. Si solo upstream modificó un archivo, `sync-stacks.py` lo actualiza mediante fast-forward.
4. Si solo `touch-grass` modificó un archivo, `sync-stacks.py` lo deja intacto.
5. Si ambos lados modificaron un archivo, `sync-stacks.py` ejecuta `git merge-file` contra la base registrada. Las fusiones limpias se aplican automáticamente y actualizan la instantánea base. Las ediciones superpuestas dejan marcadores de conflicto estándar y retienen `base_commit` hasta que los resuelvas.

## Verificación

Ejecuta el verificador de integridad estática y las suites de pruebas automatizadas desde la raíz del repositorio.

```sh
python3 scripts/check-skills.py
python3 -m unittest -v scripts/test_touch_grass.py
python3 -m unittest -v skills/pr-review-bot/scripts/test_pr_review_bot.py
```

Qué valida cada comprobación:

- [`scripts/check-skills.py`](../../scripts/check-skills.py) verifica que los 120 skills tengan un frontmatter YAML válido que coincida con el nombre de su carpeta, nombres únicos, cero enlaces markdown relativos rotos, un `.claude-plugin/plugin.json` válido, cero marcadores de conflicto sin resolver, 100% de cobertura en el manifiesto e instantáneas base existentes para cada `local_override`.
- [`scripts/test_touch_grass.py`](../../scripts/test_touch_grass.py) comprueba la detección de defectos en `check-skills.py`, prueba los ciclos de fusión a tres vías (fast-forward, fusión limpia, seguridad ante conflictos superpuestos, preservación de renombrados por colisión y protección de skills propios) y ejecuta pruebas de instalación limpia y de migración en un `$HOME` temporal.
- [`skills/pr-review-bot/scripts/test_pr_review_bot.py`](../../skills/pr-review-bot/scripts/test_pr_review_bot.py) verifica los periodos de silencio, límites diarios, solicitudes de comentarios de Sol y la lógica de reintentos de `pr-review-bot`.

## Estructura del repositorio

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

## Catálogo completo de skills

<details>
<summary>touch-grass personalizados (9 skills)</summary>

[`ask-tin`](../../skills/ask-tin/SKILL.md), [`babysit-comments`](../../skills/babysit-comments/SKILL.md), [`full-loop`](../../skills/full-loop/SKILL.md), [`implement-stop`](../../skills/implement-stop/SKILL.md), [`pr-review-bot`](../../skills/pr-review-bot/SKILL.md), [`sync-agent-rules`](../../skills/sync-agent-rules/SKILL.md), [`touch-grass`](../../skills/touch-grass/SKILL.md), [`understand`](../../skills/understand/SKILL.md), [`update-stacks`](../../skills/update-stacks/SKILL.md).

</details>

<details>
<summary>tstack (10 skills)</summary>

[`babysit-pr`](../../skills/babysit-pr/SKILL.md), [`catch-up`](../../skills/catch-up/SKILL.md), [`council`](../../skills/council/SKILL.md), [`file-pr`](../../skills/file-pr/SKILL.md), [`full-send`](../../skills/full-send/SKILL.md), [`full-stop`](../../skills/full-stop/SKILL.md), [`leaving-pr-comments`](../../skills/leaving-pr-comments/SKILL.md), [`modernize`](../../skills/modernize/SKILL.md), [`sol-loop`](../../skills/sol-loop/SKILL.md), [`takeover`](../../skills/takeover/SKILL.md).

</details>

<details>
<summary>AI Hero / mattpocock/skills (40 skills)</summary>

[`ask-matt`](../../skills/ask-matt/SKILL.md), [`chief-of-staff`](../../skills/chief-of-staff/SKILL.md), [`claude-handoff`](../../skills/claude-handoff/SKILL.md), [`code-review`](../../skills/code-review/SKILL.md), [`codebase-design`](../../skills/codebase-design/SKILL.md), [`diagnosing-bugs`](../../skills/diagnosing-bugs/SKILL.md), [`domain-modeling`](../../skills/domain-modeling/SKILL.md), [`git-guardrails-claude-code`](../../skills/git-guardrails-claude-code/SKILL.md), [`grill-me`](../../skills/grill-me/SKILL.md), [`grill-with-docs`](../../skills/grill-with-docs/SKILL.md), [`grilling`](../../skills/grilling/SKILL.md), [`handoff`](../../skills/handoff/SKILL.md), [`implement`](../../skills/implement/SKILL.md), [`implement-spec`](../../skills/implement-spec/SKILL.md), [`improve-codebase-architecture`](../../skills/improve-codebase-architecture/SKILL.md), [`loop-me`](../../skills/loop-me/SKILL.md), [`migrate-to-shoehorn`](../../skills/migrate-to-shoehorn/SKILL.md), [`perfect-docs`](../../skills/perfect-docs/SKILL.md), [`pr`](../../skills/pr/SKILL.md), [`prototype`](../../skills/prototype/SKILL.md), [`research`](../../skills/research/SKILL.md), [`retro`](../../skills/retro/SKILL.md), [`scaffold-exercises`](../../skills/scaffold-exercises/SKILL.md), [`setup-matt-pocock-skills`](../../skills/setup-matt-pocock-skills/SKILL.md), [`setup-pre-commit`](../../skills/setup-pre-commit/SKILL.md), [`setup-ts-deep-modules`](../../skills/setup-ts-deep-modules/SKILL.md), [`software-factory`](../../skills/software-factory/SKILL.md), [`tdd`](../../skills/tdd/SKILL.md), [`teach`](../../skills/teach/SKILL.md), [`to-questionnaire`](../../skills/to-questionnaire/SKILL.md), [`to-spec`](../../skills/to-spec/SKILL.md), [`to-tickets`](../../skills/to-tickets/SKILL.md), [`triage`](../../skills/triage/SKILL.md), [`wait-what`](../../skills/wait-what/SKILL.md), [`wayfinder`](../../skills/wayfinder/SKILL.md), [`wizard`](../../skills/wizard/SKILL.md), [`writing-beats`](../../skills/writing-beats/SKILL.md), [`writing-for-agents`](../../skills/writing-for-agents/SKILL.md), [`writing-fragments`](../../skills/writing-fragments/SKILL.md), [`writing-shape`](../../skills/writing-shape/SKILL.md).

</details>

<details>
<summary>pstack (60 skills: 36 skills de flujo de trabajo + 24 principios)</summary>

Skills de flujo de trabajo: [`architect`](../../skills/architect/SKILL.md), [`arena`](../../skills/arena/SKILL.md), [`automate-me`](../../skills/automate-me/SKILL.md), [`benchmark-checklist`](../../skills/benchmark-checklist/SKILL.md), [`blast-radius`](../../skills/blast-radius/SKILL.md), [`bro`](../../skills/bro/SKILL.md), [`correct`](../../skills/correct/SKILL.md), [`create-formal-verification-skill`](../../skills/create-formal-verification-skill/SKILL.md), [`create-verification-skill`](../../skills/create-verification-skill/SKILL.md), [`figure-it-out`](../../skills/figure-it-out/SKILL.md), [`how`](../../skills/how/SKILL.md), [`in-your-own-words`](../../skills/in-your-own-words/SKILL.md), [`interrogate`](../../skills/interrogate/SKILL.md), [`ketchup`](../../skills/ketchup/SKILL.md), [`ketchup-video`](../../skills/ketchup-video/SKILL.md), [`maintain-formal-verification-skill`](../../skills/maintain-formal-verification-skill/SKILL.md), [`maintain-verification-skill`](../../skills/maintain-verification-skill/SKILL.md), [`make-bot-ui`](../../skills/make-bot-ui/SKILL.md), [`no-comments`](../../skills/no-comments/SKILL.md), [`no-prose`](../../skills/no-prose/SKILL.md), [`poteto-help`](../../skills/poteto-help/SKILL.md), [`poteto-mode`](../../skills/poteto-mode/SKILL.md), [`pstack-tdd`](../../skills/pstack-tdd/SKILL.md), [`pstack-teach`](../../skills/pstack-teach/SKILL.md), [`recall`](../../skills/recall/SKILL.md), [`reflect`](../../skills/reflect/SKILL.md), [`reframe`](../../skills/reframe/SKILL.md), [`setup-pstack`](../../skills/setup-pstack/SKILL.md), [`sharpen`](../../skills/sharpen/SKILL.md), [`show-me-your-work`](../../skills/show-me-your-work/SKILL.md), [`statechart`](../../skills/statechart/SKILL.md), [`swarm`](../../skills/swarm/SKILL.md), [`technical-writing`](../../skills/technical-writing/SKILL.md), [`typescript-best-practices`](../../skills/typescript-best-practices/SKILL.md), [`unslop`](../../skills/unslop/SKILL.md), [`why`](../../skills/why/SKILL.md).

Principios: [`principle-attack-the-premise`](../../skills/principle-attack-the-premise/SKILL.md), [`principle-boundary-discipline`](../../skills/principle-boundary-discipline/SKILL.md), [`principle-build-the-lever`](../../skills/principle-build-the-lever/SKILL.md), [`principle-encode-lessons-in-structure`](../../skills/principle-encode-lessons-in-structure/SKILL.md), [`principle-exhaust-the-design-space`](../../skills/principle-exhaust-the-design-space/SKILL.md), [`principle-experience-first`](../../skills/principle-experience-first/SKILL.md), [`principle-explain-the-number`](../../skills/principle-explain-the-number/SKILL.md), [`principle-fix-root-causes`](../../skills/principle-fix-root-causes/SKILL.md), [`principle-foundational-thinking`](../../skills/principle-foundational-thinking/SKILL.md), [`principle-guard-the-context-window`](../../skills/principle-guard-the-context-window/SKILL.md), [`principle-laziness-protocol`](../../skills/principle-laziness-protocol/SKILL.md), [`principle-make-operations-idempotent`](../../skills/principle-make-operations-idempotent/SKILL.md), [`principle-migrate-callers-then-delete-legacy-apis`](../../skills/principle-migrate-callers-then-delete-legacy-apis/SKILL.md), [`principle-minimize-reader-load`](../../skills/principle-minimize-reader-load/SKILL.md), [`principle-model-the-domain`](../../skills/principle-model-the-domain/SKILL.md), [`principle-never-block-on-the-human`](../../skills/principle-never-block-on-the-human/SKILL.md), [`principle-outcome-oriented-execution`](../../skills/principle-outcome-oriented-execution/SKILL.md), [`principle-prove-it-works`](../../skills/principle-prove-it-works/SKILL.md), [`principle-redesign-from-first-principles`](../../skills/principle-redesign-from-first-principles/SKILL.md), [`principle-separate-before-serializing-shared-state`](../../skills/principle-separate-before-serializing-shared-state/SKILL.md), [`principle-sequence-verifiable-units`](../../skills/principle-sequence-verifiable-units/SKILL.md), [`principle-subtract-before-you-add`](../../skills/principle-subtract-before-you-add/SKILL.md), [`principle-test-behavior-not-implementation`](../../skills/principle-test-behavior-not-implementation/SKILL.md), [`principle-type-system-discipline`](../../skills/principle-type-system-discipline/SKILL.md).

</details>

<details>
<summary>ub-mode (1 skill)</summary>

[`ub-mode`](../../skills/ub-mode/SKILL.md).

</details>

## Licencia y créditos

Publicado bajo la [Licencia MIT](../../LICENSE). Las atribuciones y licencias completas de los proyectos upstream están documentadas en [NOTICE.md](../../NOTICE.md).
