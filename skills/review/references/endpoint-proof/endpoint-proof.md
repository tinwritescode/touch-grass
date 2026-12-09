---
name: endpoint-proof
description: Local test report for a branch diff. Runs the v2 curl harness (every changed endpoint, full app, fresh DB, real curl), gathers a proof per case kept on disk, and renders a report of what ran locally and the matrix with every case listed under it. Use when asked to test a branch or PR locally and prove it, for a v3 run, or for local test evidence on a PR.
---

# Diff Endpoint Proof (v3)

v3 uses v2's harness and its matrix. It adds two things: a stricter proof bar for each case, and a report that opens with **what ran locally** (the commit, the diff, the app, the fresh DB), so a reviewer sees this exact commit was tested on this machine.

Each case's **proof** is `evidence/<ID>.txt` in the run dir: the transcript of the case as it ran. Proofs stay local. The report lists every case and cites its proof path, never its content.

`$V2` is [`../endpoint-matrix`](../endpoint-matrix/endpoint-matrix.md). `$SKILL` is this file's directory. v3 owns only its report renderer. The scripts, the case DSL and the profiles live in `$V2`, so a fix there reaches both skills.

## Steps 1–5: run the cases

Read `$V2/SKILL.md` and follow its Steps 1 to 5 and its **Profiles** section. Stop after Step 5. Step 6 below replaces v2's Step 6.

When you write cases in Step 2, meet this proof bar on top of v2's case rules:
- The `meta` title states the claim as intended behaviour, for example `replay returns 409 and writes no row`. It heads the case in the report.
- A case on a route that writes queries the row before and after the request, so the proof shows the change.
- A case for the fix or attack the PR claims shows both sides in one proof: the state that the old code got wrong, then the response and state that the new code produces.
- A side effect outside HTTP and the DB (Redis, a queue, a file, a reboot) gets a `proof` line.

Done when each case's proof alone shows the request, the response, and the state change its title claims.

## Step 6: cleanup, then report

```bash
zsh $V2/scripts/cleanup.sh <run-dir>
node $SKILL/scripts/report.mjs <run-dir>     # prints <scratchpad>/<branch>-v3-local-test-report.md
```

The report has these sections:
1. What ran: commit, diff stat against the base, app URL and boots, fresh DB, and the local paths of the proofs, build log and boot logs
2. Scope: `endpoints.md`
3. Matrix: the table, then every case listed under it with its requests, each check and its proof path
4. BUGGING analysis: `notes.md`'s `## BUGGING analysis`
5. Stubs
6. Cleanup

Read every case's proof before you send the report. Each proof must support its verdict. A proof that falls short (a missing query, a masked value that hides the point) is a gap in the case file: fix the case, then rerun Steps 4 to 6.

Send the report path to the user. Never stage or commit it. Keep the proofs in the run dir: publish the report, never the `evidence/` files.
