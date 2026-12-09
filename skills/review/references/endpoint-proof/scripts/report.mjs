#!/usr/bin/env node
// report.mjs <run-dir>: render <scratch>/<branch>-v3-local-test-report.md: what ran locally, the
// matrix with every case listed under it, and where each case's proof is stored. Proofs stay local.
import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { loadRun, matrix } from '../../endpoint-matrix/scripts/run-artifacts.mjs';

const dir = process.argv[2];
const run = loadRun(dir);
const { env, results, endpoints, cleanup, section, slug } = run;

const git = (...args) => {
  try {
    return execFileSync('git', ['-C', env.WORKTREE, ...args], { encoding: 'utf8' }).trim();
  } catch {
    return '(git failed)';
  }
};
const boots = existsSync(join(dir, 'logs')) ? readdirSync(join(dir, 'logs')).filter((f) => /^boot-\d+\.log$/.test(f)).length : 0;

const pass = results.filter((r) => r[5] === 'PASS').length;
const bugging = results.length - pass;
const out = [];
out.push(`# Local test report: ${env.BRANCH}`, '');
out.push(
  `Built from this worktree, booted as the full app on \`${env.BASE_URL}\` against a fresh database, and tested with ${results.length} real \`curl\` cases: **${pass} PASS / ${bugging} BUGGING**.`,
  '',
);
out.push('## 1. What ran', '');
out.push('| | |', '|---|---|');
out.push(`| Code | \`${env.HEAD_SHA}\` on \`${env.BRANCH}\`${env.DIRTY_FILES ? `, plus uncommitted: ${env.DIRTY_FILES}` : ''} |`);
out.push(`| Change vs \`${env.BASE_REF}\` | ${git('diff', '--shortstat', `${env.BASE_REF}...${env.HEAD_SHA}`) || '(no diff)'} |`);
out.push(`| App | \`node ${env.APP_ENTRY}\` on \`${env.BASE_URL}\`, ready on \`${env.READY_PATH}\`, ${boots} boot(s) |`);
out.push(`| Database | fresh \`${env.DB_NAME}\`, profile \`${env.PROFILE}\` |`);
out.push(`| Started | ${env.STARTED} |`);
out.push(`| Proofs | stored locally only: \`${join(dir, 'evidence')}/<ID>.txt\`, build log \`${join(dir, 'build.log')}\`, boot logs \`${join(dir, 'logs')}/\` |`);
out.push('', '## 2. Scope', '', endpoints, '');
out.push('## 3. Matrix', '', ...matrix(dir, run));
out.push('## 4. BUGGING analysis', '', bugging === 0 ? 'None.' : section('BUGGING analysis') || 'See the FAIL checks under Cases.', '');
out.push('## 5. Stubs', '', section('Stubs') || 'None: no `V2-STUB` edits; env and infra from the profile only.', '');
out.push('## 6. Cleanup', '', cleanup, '');

const file = join(env.SCRATCH, `${slug}-v3-local-test-report.md`);
writeFileSync(file, out.join('\n'));
console.log(file);
