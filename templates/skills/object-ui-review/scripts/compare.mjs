// Compares two manifests written by capture.mjs by the SHA-256 of each screenshot.
// Usage: node compare.mjs <earlier manifest.json> <later manifest.json> [--repeat]
// Prints JSON with the keys that are new, changed, unchanged and missing.
// With --repeat (two captures of identical code) it exits with 1 when any view differs.
import { readFileSync } from 'node:fs';

const args = process.argv.slice(2);
const repeat = args.includes('--repeat');
const [earlierPath, laterPath] = args.filter((a) => a !== '--repeat');
if (!earlierPath || !laterPath) {
  console.error('usage: node compare.mjs <earlier manifest.json> <later manifest.json> [--repeat]');
  process.exit(2);
}

function load(path) {
  const map = new Map();
  for (const entry of JSON.parse(readFileSync(path, 'utf8')).entries) map.set(entry.key, entry);
  return map;
}

const earlier = load(earlierPath);
const later = load(laterPath);
const result = { new: [], changed: [], unchanged: [], missing: [], failed: [] };

for (const [key, entry] of later) {
  const before = earlier.get(key);
  if (entry.error || before?.error) result.failed.push(key);
  else if (!before) result.new.push(key);
  else if (before.sha256 === entry.sha256) result.unchanged.push(key);
  else result.changed.push({ key, earlier: before.file, later: entry.file });
}
for (const key of earlier.keys()) if (!later.has(key)) result.missing.push(key);

console.log(JSON.stringify(result, null, 2));
const differs = result.new.length + result.changed.length + result.missing.length + result.failed.length > 0;
process.exit(repeat && differs ? 1 : 0);
