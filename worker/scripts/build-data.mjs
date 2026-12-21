// Regenerate worker/src/data.js from the repo's single sources of truth.
// Run from the worker/ directory: npm run build:data
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..', '..');

const servers = JSON.parse(readFileSync(resolve(root, 'servers.json'), 'utf8'));
const rules = JSON.parse(readFileSync(resolve(root, 'isp-rules.json'), 'utf8'));
const version = readFileSync(resolve(root, 'VERSION'), 'utf8').trim();

const output = `// GENERATED FILE - do not edit. Regenerate: cd worker && npm run build:data
// Sources: servers.json, isp-rules.json, VERSION at the repo root.
export const APP_VERSION = ${JSON.stringify(version)};
export const SERVERS = ${JSON.stringify(servers, null, 2)};
export const ISP_RULES = ${JSON.stringify(rules, null, 2)};
`;

writeFileSync(resolve(here, '..', 'src', 'data.js'), output);
console.log(`data.js written: ${servers.length} servers, version ${version}`);
