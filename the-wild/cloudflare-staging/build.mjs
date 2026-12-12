import { execFileSync } from 'node:child_process';
import { writeFileSync } from 'node:fs';
const sha = execFileSync('git', ['rev-parse', 'HEAD'], {encoding: 'utf8'}).trim();
if (!/^[0-9a-f]{40}$/.test(sha)) throw new Error('Expected a Git commit SHA');
writeFileSync(new URL('./revision.mjs', import.meta.url), 'export const sourceRevision = ' + JSON.stringify(sha.slice(0,12)) + ';\n');
