#!/usr/bin/env node
// gen-env.mjs --example <.env.example> --profile <env.json> --out <file> [--set KEY=VALUE ...]
// Copies .env.example, applies profile overrides, then --set values (last wins).
// Profile env.json fields:
//   overrides: { KEY: value }           fixed values
//   ecKeys:    [KEY]                     EC P-256 PKCS8 DER, base64 body only
//   pemKeys:   [KEY]                     EC P-256 PKCS8 PEM, quoted, newlines as \n
//   randomHex: { KEY: bytes }            0x-prefixed random hex
//   secrets:   [KEY]                     32 random bytes, hex, no prefix
import { generateKeyPairSync, randomBytes } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (name) => args[args.indexOf(name) + 1];
const sets = args.flatMap((a, i) => (a === '--set' ? [args[i + 1]] : []));
const profile = JSON.parse(readFileSync(opt('--profile'), 'utf8'));

const ec = () => generateKeyPairSync('ec', { namedCurve: 'P-256' }).privateKey;
const values = { ...(profile.overrides ?? {}) };
for (const k of profile.ecKeys ?? []) {
  values[k] = ec().export({ format: 'der', type: 'pkcs8' }).toString('base64');
}
for (const k of profile.pemKeys ?? []) {
  const pem = ec().export({ format: 'pem', type: 'pkcs8' }).trim();
  values[k] = `"${pem.replace(/\n/g, '\\n')}"`;
}
for (const [k, n] of Object.entries(profile.randomHex ?? {})) {
  values[k] = '0x' + randomBytes(n).toString('hex');
}
for (const k of profile.secrets ?? []) values[k] = randomBytes(32).toString('hex');
for (const s of sets) {
  const i = s.indexOf('=');
  values[s.slice(0, i)] = s.slice(i + 1);
}

const seen = new Set();
const lines = readFileSync(opt('--example'), 'utf8')
  .split('\n')
  .map((line) => {
    const m = /^([A-Z0-9_]+)=/.exec(line);
    if (!m || !(m[1] in values)) return line;
    seen.add(m[1]);
    return `${m[1]}=${values[m[1]]}`;
  });
for (const [k, v] of Object.entries(values)) if (!seen.has(k)) lines.push(`${k}=${v}`);
writeFileSync(opt('--out'), lines.join('\n') + '\n');
