---
name: endpoint-matrix
description: V2 workflow. From a branch diff vs origin/<base>, list every changed endpoint, write a case file, boot the full app from a repo profile against a fresh Postgres DB with fresh seed rows, run real curl per case, and render a PASS/BUGGING matrix report that lists every case's requests and checks, with each case's proof stored locally. Use when asked for a v2 curl matrix, a diff-based endpoint matrix, or a per-case curl report for a branch.
---

# Diff Endpoint Matrix Curl (v2)

Turn a branch diff into a **case file**, run it with real `curl` against the real app, and report every case as `PASS` or `BUGGING`. The report is the matrix plus, under it, every case listed with the requests it sent and each check. Each case also gathers a **proof**, `evidence/<ID>.txt`: the transcript of the case as it ran. Proofs stay local, in the run dir: the report cites their paths, never their content. Judgement lives in two places: which cases exist (Steps 1–2) and why a case is BUGGING (Step 5). The scripts handle everything else, so two runs on the same diff take the same path.

`$SKILL` below is this file's directory. The scripts are zsh and Node: run them as `zsh $SKILL/scripts/<x>.sh` and `node $SKILL/scripts/<x>.mjs`.

## Inputs

- Worktree path, for example `~/Coding/my-api.fix-123`. Uncommitted changes are tested as they are.
- Base ref. Default: `origin/staging`.
- Profile: `$SKILL/profiles/<repo>/`. Git ignores `profiles/`: profiles hold service-specific keys and setup, so they stay on your machine. For a new repo, copy an existing profile and adapt it first (see **Profiles**).
- Scratch dir: the session scratchpad. Run artifacts and the report go there, never into the repo.

## Step 1: Plan, boot in the background, endpoints.md

1. `git fetch origin`, then draft the endpoint map:
   ```bash
   node $SKILL/scripts/plan.mjs --worktree <wt> --base origin/staging --profile <profile>
   ```
   It maps every changed non-spec `src/**/*.ts` line (committed, uncommitted, untracked) to the routes that reach it: **direct** (the line is in the handler) or **shared** (through a caller, a guard, `extends`, or a DTO type), with the link path in **Via**. It lists changed symbols it could not reach, and the feature flags the run boots with OFF.
2. Start Step 3's `setup.sh` now, in the background (`run_in_background`), adding `--set <FLAG>=true` for any OFF flag a planned route needs. Its first line is `RUN_DIR=...`. The build and boot run while you do the rest of this step and Step 2.
3. Review the draft against the diff (`git diff <base>...HEAD`; read the `*.spec.ts` changes for intent only):
   - drop a row whose Via is a name clash, not a real call
   - trace each unreached symbol by hand: a library route the code plugs into (for example an `oidc-provider` hook such as `renderError`, which runs on `/authorize/:uid`), module wiring, or no HTTP path
4. Write `endpoints.md` in the run dir: the reviewed table, then a line naming the shared routes you sample and the ones you skip.

Done when every changed non-spec hunk maps to at least one endpoint row, or is noted as not reachable over HTTP.

## Step 2: Case file

Write `cases.zsh` in the run dir. Each case is one function. Cases run in `CASES` order, in one shell. Browser jars belong to their case. A later case continues an earlier case's browser with `<CASE>/<name>` (a replay, for example) and declares that dependency in `NEEDS`, so a subset run (`run.sh <dir> C5`) still runs C4 first.

```zsh
CASES=(C1 C2)
typeset -A NEEDS=()                           # e.g. (C5 C4): C5 continues C4's browser

case_C1() {
  meta 'GET /authorize' 'valid request redirects to the SSO page'
  seed_oidc                                   # profile helper: fresh partner + user + client
  oidc_authorize victim
  check status "$CODE" eq 303
  check location "$LOC" eq "/sso/interaction/$LUID"
  check 'Interaction row' "$(interaction_rows $LUID)" eq 1
}

case_C2() {
  meta 'GET /authorize/:uid' 'cookieless resume by a second browser leaves the login alive'
  seed_oidc; oidc_to_consent victim
  req attacker GET "/authorize/$CUID"         # separate jar = separate browser
  check 'attacker location' "$LOC" like '*?error=expired'
  check 'Interaction row' "$(interaction_rows $CUID)" eq 1
}
```

DSL, from `scripts/lib.sh`:

| Call | Effect |
|---|---|
| `meta <endpoint> <title>` | First line of every case. Fills the report row. |
| `req <jar> <METHOD> <path-or-url> [curl args]` | Real curl. Sets `CODE`, `LOC` and `BODY` (a file path). Absolute URLs are cut to their path. The call becomes a row of `steps.tsv`, listed under its case in the report. The proof gets the command (values of `*key`, `*secret`, `*token`, `Authorization` and `Cookie` headers masked), the cookie names the browser sent, the status, `Location`, `Set-Cookie` names and the first 600 body bytes. |
| `jar <name>` / `jar_drop <name> <cookie-prefix>` | Cookie jar of one browser in this case (`<CASE>/<name>` for another case's) / delete cookies from it, for example a lost `_interaction_resume`. |
| `check <label> <actual> eq\|ne\|like\|set\|unset [expected]` | One assertion, also written to the proof as `[PASS]` or `[FAIL]`. `like` takes a zsh glob. A case is PASS only when every check passes and the function returns 0. |
| `record <kind> <id>` | Test-data id for the report. Profile seed helpers call it themselves. |
| `psqlq <sql>` | Query the run DB and print bare values. The query and its result go into the proof. |
| `proof <line...>` | Add lines to the proof, for a side effect that `req` and `psqlq` do not capture (a Redis write, a reboot, a file). |
| `PKCE_VERIFIER`, `PKCE_CHALLENGE` | A valid S256 pair, fixed for the run. |

The profile's `helpers.sh` adds seed and flow helpers. Read it before writing cases, and build cases from its helpers. A helper you write for this run that a later diff on the same domain would need again moves into `helpers.sh` before cleanup.

Required case types, where the diff touches them:
- success path
- each new condition the diff adds, both sides
- validation failure (missing or malformed field)
- auth failure (missing or invalid credential or cookie)
- conflict
- replay or idempotency on routes that write
- the attack or regression the PR claims to fix, run from a second browser jar when it is about who owns a session

Every case seeds its own rows. Every check proves its claim: check DB state with `psqlq` (the row exists, the column changed, nothing was written) next to the HTTP status, so the proof shows the effect, not only the response. Every check's expected value comes from the intended behaviour, never from what the app returned.

Write each `check` on its own line, starting with `check`. Write every expected value before any request reaches the app: the case file is the outline of expected behaviour, and the run only measures the app against it.

Done when every endpoint row in `endpoints.md` has at least one case, and each new condition has a case for each side. From here the expectations are **frozen**: the first `run.sh` locks each check's case, label, operator and expected value in `expected.lock`.

## Step 3: Setup and boot

Started in the background in Step 1; read its output here.

```bash
zsh $SKILL/scripts/setup.sh --worktree <wt> --profile <profile> --scratch <scratchpad> --base origin/staging [--set KEY=VALUE ...]
```

This one command:
- starts the infra containers
- creates a fresh DB, `v2_<branch>_<stamp>` (migrations run at boot)
- generates `v2.env` from `.env.example` plus the profile
- builds `dist/`
- boots the **full app**

The first and last lines print `RUN_DIR=...`. Boot prints `UP <log>` or `DIED <log>` followed by the first error.

When boot dies, classify the error before you touch anything:
- **Missing or placeholder env or infra**: fix the profile (`env.json` or `profile.sh`), not the run, so the next run boots clean. Then rerun `setup.sh`. A flag the run needs on goes in `--set` on that rerun.
- **Unrelated provider throws in code**: make the smallest stub. Guard it with `if (process.env.V2_STUB === '1')`, tag it `// V2-STUB:`, add `V2_STUB=1` to `v2.env`, rebuild, then `zsh $SKILL/scripts/boot.sh <run-dir>`. List each stub under `## Stubs` in `<run-dir>/notes.md`.
- **Changed code fails**: keep it real. That is a BUGGING candidate.

## Step 4: Run

```bash
zsh $SKILL/scripts/run.sh <run-dir>            # all cases; or: run.sh <run-dir> C3 C4
```

The output is one `PASS`/`BUGGING` line per case. The failing checks print under their case. Artifacts: `results.tsv`, `checks.tsv`, `steps.tsv`, `seeds.tsv`, and `evidence/<ID>.txt`, the local proof of each case.

Before you trust a BUGGING verdict, check the harness. Read `evidence/<ID>.txt` and the newest `logs/boot-*.log`. A wrong path, a missing seed, a bad cookie or a wrong actual expression is a case-file bug: fix the case and rerun. Fix the harness, keep the expectation: `run.sh` refuses (exit 2) a `cases.zsh` that edits or drops a frozen check, and `expected.lock` stays as written. A check whose expectation you now doubt stays BUGGING and goes to Step 5. A case added after the first run freezes on the run that adds it.

## Step 5: BUGGING analysis

For each BUGGING case that survives the harness check, add to `<run-dir>/notes.md` under `## BUGGING analysis`: the case id, the exact expected vs actual, and the changed line you suspect, as `file:line`, and the proof lines that show it, cited as `evidence/<ID>.txt:<line>`. When you doubt the expectation itself, say so there, with the reason, and leave the verdict to the user.

## Step 6: Cleanup, then report

```bash
zsh $SKILL/scripts/cleanup.sh <run-dir>        # --keep-db to keep the DB after a PASS-only run
node $SKILL/scripts/report.mjs <run-dir>       # prints the report path
```

`cleanup.sh` does four things:
- stops the app
- fails while any `V2-STUB` edit remains
- drops the DB only after a PASS-only run
- writes `cleanup.txt`

Revert the stubs first. `report.mjs` builds `<scratchpad>/<branch>-v2-matrix-report.md` from:
- `run.env`
- the result TSVs
- `endpoints.md`
- `steps.tsv`: section 3 lists every case under the matrix, with its requests, its checks and the path of its local proof
- `notes.md`
- `cleanup.txt`

Send the report file to the user. Never stage or commit it. Keep the proofs in the run dir: publish the report, never the `evidence/` files.

## Profiles

A profile is `profiles/<repo>/` with three files:
- `profile.sh`: `APP_ENTRY`, `BUILD_CMD`, `READY_PATH`, `APP_DEBUG`, the `DB_*` vars, `REDIS_CONTAINER`, and `profile_infra`. That function starts the containers and prints extra `KEY=VALUE` env lines.
- `env.json`: overrides, plus generated keys (`ecKeys`, `pemKeys`, `randomHex`, `secrets`). The field formats are documented at the top of `scripts/gen-env.mjs`.
- `helpers.sh`: seed and flow helpers for case files, plus `CURL_HEADERS`.

Each existing profile already encodes its service's gotchas (key formats, proxy headers, cookies seeded through Redis, debug flags for silent 500s), so read its files rather than rediscovering them.

When a run teaches you a new one, add it to the profile, not to this file.
