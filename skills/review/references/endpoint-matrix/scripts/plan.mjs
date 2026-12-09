#!/usr/bin/env node
// plan.mjs --worktree <wt> [--base origin/staging] [--profile <name>]
// Step 1 draft: maps every changed non-spec src/**/*.ts line (committed since the merge-base, uncommitted, untracked)
// to the NestJS routes that reach it, and prints an endpoints.md draft on stdout.
//   direct: the changed line is inside the route handler.
//   shared: reached through callers, @UseGuards / custom decorators, `extends`, or a DTO used as a parameter type.
// Matching is by name with the TypeScript parser, not the type checker: a common method name can over-match
// (the Via column shows the path; names with more than MAX_REFS references are reported, not followed).
// With --profile, also lists the feature flags the run boots with OFF, so setup.sh can --set the ones a route needs.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const MAX_REFS = 40;
const HTTP = new Set(['Get', 'Post', 'Put', 'Patch', 'Delete', 'Options', 'Head', 'All']);
const CLASS_HOOK = /(Guard|Strategy|Interceptor|Pipe|Filter|Middleware|Decorator)$/;
// A member of such a class, a property or a constructor is reached through its class name too.
const viaClass = (n) => n.cls && (CLASS_HOOK.test(n.cls.key) || n.isProp || n.key === n.cls.key);

const args = process.argv.slice(2);
const opt = (name, dflt) => (args.includes(name) ? args[args.indexOf(name) + 1] : dflt);
const wt = resolve(opt('--worktree', '.'));
const base = opt('--base', 'origin/staging');
const profile = opt('--profile');
const ts = createRequire(join(wt, 'package.json'))('typescript');
const git = (...a) => execFileSync('git', ['-C', wt, ...a], { encoding: 'utf8', maxBuffer: 1 << 28 });
const isSrc = (f) => /^src\/.*\.ts$/.test(f) && !/\.(spec|e2e-spec|test)\.ts$/.test(f) && existsSync(join(wt, f));

// 1. Changed lines, on the working-tree side.
const changed = new Map(); // file -> Set<line>
const mark = (f, l) => (changed.get(f) ?? changed.set(f, new Set()).get(f)).add(l);
let file = null;
for (const l of git('diff', '-U0', git('merge-base', base, 'HEAD').trim(), '--', 'src').split('\n')) {
  if (l.startsWith('+++ ')) file = l.slice(6);
  const m = /^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@/.exec(l);
  if (!m || !isSrc(file)) continue;
  const n = m[2] === undefined ? 1 : +m[2];
  for (let i = 0; i < Math.max(n, 1); i++) mark(file, Math.max(+m[1] + i, 1)); // n=0: a deletion after line m[1]
}
const untracked = git('ls-files', '--others', '--exclude-standard', 'src').split('\n').filter(isSrc);
for (const f of untracked) readFileSync(join(wt, f), 'utf8').split('\n').forEach((_, i) => mark(f, i + 1));

// 2. Index every source file: named nodes (class, member, function, variable), routes, identifier references.
const files = [...new Set([...git('ls-files', 'src').split('\n'), ...untracked])].filter(isSrc);
const nodes = new Map(); // file -> named node list
const refs = new Map(); // identifier -> [{file, pos, prop, thisRecv}]
const bareNames = new Map(); // file -> Set of identifiers it uses bare
const decoName = (d) => (ts.isCallExpression(d.expression) ? d.expression.expression : d.expression).getText();
const decoArgs = (d) => (ts.isCallExpression(d.expression) ? d.expression.arguments : []);
const decos = (n) => (ts.canHaveDecorators?.(n) ? (ts.getDecorators(n) ?? []) : (n.decorators ?? []));
const str = (e) => (e && (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e)) ? [e.text] : null);
const strs = (e) => str(e) ?? (e && ts.isArrayLiteralExpression(e) ? e.elements.flatMap((x) => str(x) ?? []) : null);
const prop = (o, k) => o.properties.find((p) => p.name?.getText() === k)?.initializer;

// @Controller('p') | @Controller(['a','b']) | @Controller({ path, version }) -> { paths, versions }
function controllerOf(cls) {
  const d = decos(cls).find((x) => decoName(x) === 'Controller');
  if (!d) return null;
  const a = decoArgs(d)[0];
  if (a && ts.isObjectLiteralExpression(a)) return { paths: strs(prop(a, 'path')) ?? [''], versions: strs(prop(a, 'version')) };
  return { paths: strs(a) ?? [''], versions: null };
}

for (const f of files) {
  const sf = ts.createSourceFile(f, readFileSync(join(wt, f), 'utf8'), ts.ScriptTarget.Latest, true);
  const list = [];
  const bare = new Set(); // identifiers this file names outside a property access (its imports and locals)
  bareNames.set(f, bare);
  const line =(p) => sf.getLineAndCharacterOfPosition(p).line + 1;
  const add = (node, key, label, extra = {}) => {
    const n = { file: f, node, key, label, start: node.getStart(sf), end: node.end, line: line(node.getStart(sf)), endLine: line(node.end), ...extra };
    list.push(n);
    return n;
  };
  const visit = (node, cls) => {
    let next = cls;
    if (ts.isClassDeclaration(node) && node.name) {
      next = add(node, node.name.text, node.name.text, { controller: controllerOf(node), routes: [], bodyStart: node.name.end });
    } else if (cls && node.parent === cls.node && node.name && (ts.isMethodDeclaration(node) || ts.isPropertyDeclaration(node) || ts.isGetAccessor(node))) {
      const key = node.name.getText();
      const n = add(node, key, `${cls.key}.${key}`, { cls, isProp: ts.isPropertyDeclaration(node) });
      const http = decos(node).find((d) => HTTP.has(decoName(d)));
      if (http && cls.controller) {
        const ver = decos(node).find((d) => decoName(d) === 'Version');
        n.route = { verb: decoName(http).toUpperCase(), paths: strs(decoArgs(http)[0]) ?? [''], versions: ver ? strs(decoArgs(ver)[0]) : null };
        cls.routes.push(n);
      }
    } else if (cls && node.parent === cls.node && ts.isConstructorDeclaration(node)) {
      add(node, cls.key, `${cls.key}.constructor`, { cls });
    } else if (ts.isFunctionDeclaration(node) && node.name && ts.isSourceFile(node.parent)) {
      add(node, node.name.text, node.name.text);
    } else if (ts.isVariableDeclaration(node) && ts.isIdentifier(node.name) && node.initializer && ts.isSourceFile(node.parent.parent.parent)) {
      add(node, node.name.text, node.name.text); // top level only: a local is reached through its enclosing function
    }
    if (ts.isIdentifier(node) || ts.isPrivateIdentifier(node)) {
      const p = node.parent;
      const prop = ts.isPropertyAccessExpression(p) && p.name === node;
      if (prop || p.name !== node) {
        const r = { file: f, pos: node.getStart(sf), prop, thisRecv: prop && p.expression.kind === ts.SyntaxKind.ThisKeyword };
        (refs.get(node.text) ?? refs.set(node.text, []).get(node.text)).push(r);
        if (!prop) bare.add(node.text);
      }
    }
    ts.forEachChild(node, (c) => visit(c, next));
  };
  visit(sf, null);
  nodes.set(f, list);
}

const innermost = (f, pos) => (nodes.get(f) ?? []).filter((n) => n.start <= pos && pos < n.end).sort((a, b) => b.start - a.start)[0];
const routeOf = (f, pos) => (nodes.get(f) ?? []).find((n) => n.route && n.start <= pos && pos < n.end);
const atLine = (f, l) => (nodes.get(f) ?? []).filter((n) => n.line <= l && l <= n.endLine).sort((a, b) => b.start - a.start)[0];

// 3. Route path, as Nest URI versioning builds it: [/prefix]/v<version>/<controller path>/<method path>
const main = existsSync(join(wt, 'src/main.ts')) ? readFileSync(join(wt, 'src/main.ts'), 'utf8') : '';
const prefix = /setGlobalPrefix\(\s*['"`]([^'"`]+)/.exec(main)?.[1] ?? '';
const defaultVersion = /defaultVersion:\s*['"`]([^'"`]+)/.exec(main)?.[1];
const uriVersioning = /VersioningType\.URI/.test(main);
const endpoints = (r) => {
  const c = r.cls.controller;
  const versions = (uriVersioning && (r.route.versions ?? c.versions ?? (defaultVersion ? [defaultVersion] : null))) || [null];
  return c.paths.flatMap((cp) => r.route.paths.flatMap((mp) => versions.map((v) => {
    const parts = [prefix, v && /^\d/.test(v) ? `v${v}` : null, cp, mp].filter(Boolean).join('/');
    return `${r.route.verb} /${parts.replace(/\/+/g, '/').replace(/^\/|\/$/g, '')}`;
  })));
};

// 4. From each changed symbol, walk references outward until they land in route handlers.
const hits = new Map(); // endpoint -> { direct, symbols:Set, via }
const hit = (r, kind, symbol, via) => {
  for (const ep of endpoints(r)) {
    const h = hits.get(ep) ?? hits.set(ep, { direct: false, symbols: new Set(), via: null, file: r.file, line: r.line }).get(ep);
    h.direct ||= kind === 'direct';
    h.symbols.add(symbol);
    if (kind === 'shared' && (!h.via || via.length < h.via.length)) h.via = via;
  }
};
const unreached = [];
const skippedNames = new Map();
const outside = new Map(); // file -> lines in no named node

function walk(seed) {
  const seen = new Set([seed.key]);
  const queue = [{ n: seed, via: [] }];
  const enqueue = (n, via) => {
    for (const k of [n.key, viaClass(n) ? n.cls.key : null].filter(Boolean)) {
      if (!seen.has(k)) { seen.add(k); queue.push({ n: { ...n, key: k }, via }); }
    }
  };
  let reached = false;
  if (viaClass(seed)) enqueue(seed, []);
  while (queue.length) {
    const { n, via } = queue.shift();
    // A member is reached as `this.key` inside its class, or `x.key` in a file that names the class;
    // a class, function or top-level const is reached by its bare name.
    const member = n.cls && n.key !== n.cls.key;
    const rs = (refs.get(n.key) ?? []).filter((r) => !(r.file === n.file && r.pos >= n.start && r.pos < n.end) && (member
      ? r.prop && ((r.thisRecv && r.file === n.file && r.pos >= n.cls.start && r.pos < n.cls.end) || bareNames.get(r.file).has(n.cls.key))
      : !r.prop));
    if (rs.length > MAX_REFS) { skippedNames.set(n.key, rs.length); continue; }
    for (const r of rs) {
      const route = routeOf(r.file, r.pos);
      if (route) { hit(route, 'shared', seed.label, [...via, route.label]); reached = true; continue; }
      const enc = innermost(r.file, r.pos);
      if (!enc) continue;
      if (enc.controller !== undefined && r.pos < enc.bodyStart) { // a class decorator: @UseGuards(X) on a controller
        if (enc.controller) { enc.routes.forEach((rt) => hit(rt, 'shared', seed.label, [...via, `${enc.key} (class decorator)`])); reached = true; }
        else if (/APP_GUARD|APP_INTERCEPTOR|APP_PIPE/.test(enc.node.getText())) { hits.set(`* (global via ${enc.key})`, { direct: false, symbols: new Set([seed.label]), via: [...via, enc.key] }); reached = true; }
        continue;
      }
      enqueue(enc, [...via, enc.label]);
    }
  }
  if (!reached) unreached.push(seed);
}

for (const [f, lines] of changed) {
  const seeds = new Map();
  for (const l of [...lines].sort((a, b) => a - b)) {
    const n = atLine(f, l);
    if (!n) { (outside.get(f) ?? outside.set(f, []).get(f)).push(l); continue; }
    const route = routeOf(f, n.start) ?? (n.route ? n : null);
    if (route) { hit(route, 'direct', n.label, []); continue; }
    seeds.set(n.label, { ...n, lines: [...(seeds.get(n.label)?.lines ?? []), l] });
  }
  for (const s of seeds.values()) walk(s);
}

// 5. Print the draft.
const ranges = (ls) => ls.reduce((out, l) => { const last = out.at(-1); last && l === last[1] + 1 ? (last[1] = l) : out.push([l, l]); return out; }, []).map(([a, b]) => (a === b ? `${a}` : `${a}-${b}`)).join(',');
const out = ['<!-- Draft from plan.mjs: check each row, the Via column, and the lists below before writing cases. -->', '',
  '| Endpoint | Direct/shared | Changed symbol | Via |', '|---|---|---|---|'];
for (const [ep, h] of [...hits].sort(([a, x], [b, y]) => Number(y.direct) - Number(x.direct) || a.localeCompare(b))) {
  out.push(`| ${ep} | ${h.direct ? 'direct' : 'shared'} | ${[...h.symbols].map((s) => `\`${s}\``).join(', ')} | ${h.direct ? '' : h.via.join(' → ')} |`);
}
if (!hits.size) out.push('| (none found) | | | |');
if (unreached.length) out.push('', 'Changed symbols with no route found (module wiring, workers, or name-only links the walk missed; trace by hand):',
  ...unreached.map((s) => `- \`${s.label}\` ${s.file}:${ranges(s.lines)}`));
if (outside.size) out.push('', 'Changed lines outside any class, function or variable (imports, re-exports, formatting):',
  ...[...outside].map(([f, ls]) => `- ${f}:${ranges(ls)}`));
if (skippedNames.size) out.push('', `Names too common to follow (> ${MAX_REFS} references): ${[...skippedNames].map(([k, c]) => `\`${k}\` (${c})`).join(', ')}`);

if (profile) {
  const P = join(dirname(dirname(fileURLToPath(import.meta.url))), 'profiles', profile, 'env.json');
  const env = Object.fromEntries((existsSync(join(wt, '.env.example')) ? readFileSync(join(wt, '.env.example'), 'utf8') : '')
    .split('\n').map((l) => /^([A-Z0-9_]+)=(.*)$/.exec(l)).filter(Boolean).map((m) => [m[1], m[2].trim()]));
  Object.assign(env, JSON.parse(readFileSync(P, 'utf8')).overrides ?? {});
  const off = Object.entries(env).filter(([k, v]) => /^(ENABLE|FEATURE)_|_ENABLED$/.test(k) && /^(false|0|)$/i.test(v)).map(([k]) => k);
  if (off.length) out.push('', `Feature flags OFF in this run: ${off.map((k) => `\`${k}\``).join(', ')}. If a route above needs one, pass \`--set <FLAG>=true\` to setup.sh (profile.sh says which ones cannot boot).`);
}
process.stdout.write(out.join('\n') + '\n');
