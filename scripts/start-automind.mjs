// Start AutoMind with the Python environments that `npm run setup` created, unless overridden.
import {existsSync} from 'node:fs';
import {resolve, dirname} from 'node:path';
import {fileURLToPath} from 'node:url';
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const pick = dir => { const p = resolve(root, dir, 'bin/python'); return existsSync(p) ? p : undefined; };
process.env.AUTOMIND_PYTHON ??= pick('.venv-resonance') ?? 'python3';
process.env.COMPUTER_PYTHON ??= pick('.venv-computer') ?? process.env.AUTOMIND_PYTHON;
await import('../src/automind-server.mjs');
