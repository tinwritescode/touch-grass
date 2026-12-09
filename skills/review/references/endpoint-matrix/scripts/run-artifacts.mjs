// Shared reader and renderers of a run dir, for v2's report.mjs and v3's report.mjs.
// Proof transcripts (evidence/<ID>.txt) stay local: renderers cite their path, never their content.
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

export const cell = (s) => String(s ?? '').replace(/\|/g, '\\|');

// loadRun <dir>: exits 2 when a required artifact is missing.
export function loadRun(dir) {
  const read = (f) => readFileSync(join(dir, f), 'utf8');
  const need = (f) => {
    if (!existsSync(join(dir, f))) {
      console.error(`missing ${f} in ${dir}`);
      process.exit(2);
    }
    return read(f);
  };
  const tsv = (f) =>
    existsSync(join(dir, f))
      ? read(f).split('\n').filter(Boolean).map((l) => l.split('\t'))
      : [];
  const env = Object.fromEntries(
    need('run.env')
      .split('\n')
      .map((l) => /^([A-Z_]+)=(.*)$/.exec(l))
      .filter(Boolean)
      .map(([, k, v]) => [k, v.replace(/^"(.*)"$/, '$1')]),
  );
  const results = tsv('results.tsv');
  if (results.length === 0) {
    console.error('results.tsv is empty: run run.sh first');
    process.exit(2);
  }
  const notes = existsSync(join(dir, 'notes.md')) ? read('notes.md') : '';
  const section = (name) => {
    const m = new RegExp(`^## ${name}\\s*\\n([\\s\\S]*?)(?=^## |$(?![\\s\\S]))`, 'm').exec(notes);
    return m ? m[1].trim() : '';
  };
  return {
    env,
    results,
    checks: tsv('checks.tsv'),
    seeds: tsv('seeds.tsv'),
    steps: tsv('steps.tsv'),
    endpoints: need('endpoints.md').trim(),
    cleanup: need('cleanup.txt').trim(),
    section,
    slug: env.BRANCH.replace(/[^A-Za-z0-9._-]/g, '-'),
  };
}

// matrix: the table, one row per case, then every case listed under it with the requests it
// sent, each check, and where its local proof is.
export function matrix(dir, { results, checks, steps }) {
  const out = ['| ID | Endpoint | Case | Expected | Actual | Status |', '|---|---|---|---|---|---|'];
  for (const [id, ep, title, exp, act, st] of results) {
    out.push(`| ${id} | \`${cell(ep)}\` | ${cell(title)} | ${cell(exp)} | ${cell(act)} | ${st} |`);
  }
  out.push('', '### Cases', '');
  for (const [id, ep, title, , , st] of results) {
    out.push(`#### ${id} ${st}: ${title}`, '', `Endpoint: \`${ep}\``, '', 'Requests:');
    const mine = steps.filter(([sid]) => sid === id);
    if (!mine.length) out.push('- none');
    mine.forEach(([, jar, method, path, code], i) => out.push(`${i + 1}. browser \`${jar}\`: \`${method} ${path}\` returned ${code}`));
    out.push('', 'Checks:');
    for (const [cid, ok, label, exp, act] of checks) {
      if (cid === id) out.push(`- ${ok === '1' ? 'PASS' : 'FAIL'} ${label}: expected ${exp}, got ${act}`);
    }
    out.push('', `Proof (local): \`${join(dir, 'evidence', `${id}.txt`)}\``, '');
  }
  return out;
}
