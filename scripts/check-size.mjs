// GitHub Pages refuses sites over 1 GB. Warn well before that.
import { readdir, stat } from 'node:fs/promises';
import { join } from 'node:path';

const WARN_MB = 700;
const LIMIT_MB = 1000;
let bytes = 0;
for (const entry of await readdir('dist', { recursive: true, withFileTypes: true })) {
  if (entry.isFile()) bytes += (await stat(join(entry.parentPath, entry.name))).size;
}
const mb = bytes / 1024 / 1024;
console.log(`Published site size: ${mb.toFixed(1)} MB of about ${LIMIT_MB} MB`);
if (mb > WARN_MB) {
  console.log(`::warning title=Site is getting large::${mb.toFixed(0)} MB. GitHub Pages stops at 1 GB. Time to move photos to external storage.`);
}
