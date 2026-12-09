#!/usr/bin/env node
// report.mjs <run-dir>: render <scratch>/<branch>-v2-matrix-report.md from run artifacts.
// Needs: run.env, results.tsv, checks.tsv, steps.tsv, seeds.tsv, cleanup.txt (from cleanup.sh), endpoints.md.
// Optional notes.md with `## BUGGING analysis` and `## Stubs` sections (agent-written).
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { loadRun, matrix } from './run-artifacts.mjs';

const dir = process.argv[2];
const run = loadRun(dir);
const { env, results, seeds, endpoints, cleanup, section, slug } = run;

const pass = results.filter((r) => r[5] === 'PASS').length;
const bugging = results.length - pass;
const out = [];
out.push(`# V2 curl matrix: ${env.BRANCH}`, '');
out.push('## 1. Summary', '');
out.push('| | |', '|---|---|');
out.push(`| Result | **${pass} PASS / ${bugging} BUGGING** |`);
out.push(`| Base ref | \`${env.BASE_REF}\` |`);
out.push(`| Commit | \`${env.HEAD_SHA}\`${env.DIRTY_FILES ? ` + uncommitted: ${env.DIRTY_FILES}` : ''} |`);
out.push(`| Date | ${env.STARTED} |`);
out.push(`| App | \`${env.APP_ENTRY}\` on port ${env.PORT}, profile \`${env.PROFILE}\`, DB \`${env.DB_NAME}\` |`);
out.push('', '## 2. Endpoints', '', endpoints, '');
out.push('## 3. Matrix', '', ...matrix(dir, run));
out.push('## 4. BUGGING analysis', '', bugging === 0 ? 'None.' : section('BUGGING analysis') || 'See the FAIL checks under Cases.', '');
out.push('## 5. Stubs', '', section('Stubs') || 'None: no `V2-STUB` edits; env and infra from the profile only.', '');
out.push('## 6. Test data', '');
if (seeds.length) {
  out.push('| Case | Kind | Id |', '|---|---|---|');
  for (const [id, kind, value] of seeds) out.push(`| ${id} | ${kind} | \`${value}\` |`);
} else out.push('No rows recorded.');
out.push('', '## 7. Cleanup', '', cleanup, '');

const file = join(env.SCRATCH, `${slug}-v2-matrix-report.md`);
writeFileSync(file, out.join('\n'));
console.log(file);
