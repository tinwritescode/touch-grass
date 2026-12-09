#!/usr/bin/env node
// plan.test.mjs <repo-with-typescript>: builds a tiny Nest-shaped git repo, changes a service and a guard, checks plan.mjs output.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const tsDir = dirname(dirname(createRequire(join(resolve(process.argv[2] ?? '.'), 'package.json')).resolve('typescript')));
const dir = mkdtempSync(join(tmpdir(), 'plan-test-'));
const sh = (...a) => execFileSync('git', ['-C', dir, ...a], { encoding: 'utf8' });
const put = (f, s) => { mkdirSync(dirname(join(dir, f)), { recursive: true }); writeFileSync(join(dir, f), s); };
try {
  put('package.json', '{}');
  mkdirSync(join(dir, 'node_modules'));
  symlinkSync(tsDir, join(dir, 'node_modules/typescript'));
  put('.gitignore', 'node_modules\n');
  put('src/main.ts', "app.enableVersioning({ type: VersioningType.URI, defaultVersion: '1' });\n");
  put('src/a.service.ts', 'export class AService {\n  check(x: number) {\n    return x > 0;\n  }\n  get(x: number) {\n    return x;\n  }\n}\n');
  put('src/a.guard.ts', 'export class AGuard {\n  canActivate() {\n    return true;\n  }\n}\n');
  put('src/a.controller.ts', [
    "@Controller({ path: 'a', version: '2' })",
    'export class AController {',
    '  constructor(private readonly svc: AService) {}',
    "  @Get(':id')",
    '  one() {',
    '    return this.svc.check(1);',
    '  }',
    "  @Post()",
    '  @UseGuards(AGuard)',
    '  make() {',
    '    return 1;',
    '  }',
    '}',
    '',
  ].join('\n'));
  // Same member name as AService.get, in a file that never names AService.
  put('src/b.controller.ts', "@Controller('b')\nexport class BController {\n  @Get('x')\n  x(m: Map<string, number>) {\n    return m.get('k');\n  }\n}\n");
  sh('init', '-q', '-b', 'main');
  sh('-c', 'user.email=t@t', '-c', 'user.name=t', 'add', '.');
  sh('-c', 'user.email=t@t', '-c', 'user.name=t', 'commit', '-qm', 'base');
  // Uncommitted changes: a service method, a guard body, a service member nobody in a controller file calls.
  put('src/a.service.ts', 'export class AService {\n  check(x: number) {\n    return x > 1;\n  }\n  get(x: number) {\n    return -x;\n  }\n}\n');
  put('src/a.guard.ts', 'export class AGuard {\n  canActivate() {\n    return false;\n  }\n}\n');
  const out = execFileSync('node', [join(dirname(fileURLToPath(import.meta.url)), 'plan.mjs'), '--worktree', dir, '--base', 'HEAD'], { encoding: 'utf8' });
  assert.match(out, /\| GET \/v2\/a\/:id \| shared \| `AService\.check` \| AController\.one \|/);
  assert.match(out, /\| POST \/v2\/a \| shared \| `AGuard\.canActivate` \| AController\.make \|/);
  assert.doesNotMatch(out, /\/v1\/b\/x/, 'Map#get in a file that never names AService is not a caller');
  assert.match(out, /- `AService\.get` src\/a\.service\.ts:6/);
  console.log('plan.test: ok');
} finally {
  rmSync(dir, { recursive: true, force: true });
}
