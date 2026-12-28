import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const repoRoot = fileURLToPath(new URL('../', import.meta.url));
const dataDir = join(repoRoot, 'data');
const readJson = async (file) => JSON.parse(await readFile(join(dataDir, file), 'utf8'));

test('letter files, letter counts, index, and README word count stay in sync', async () => {
  const letters = await readJson('letters.json');
  const index = await readJson('index.json');
  assert.ok(Array.isArray(letters) && letters.length > 0, 'letters.json must list data files');
  assert.ok(Array.isArray(index), 'index.json must be an array');

  let total = 0;
  for (const item of letters) {
    assert.equal(typeof item.file, 'string');
    assert.equal(item.file, item.file.split(/[\\/]/).at(-1), 'letter filename must stay inside data/');
    assert.ok(Number.isInteger(item.count) && item.count >= 0, `${item.file} count must be non-negative`);
    const entries = await readJson(item.file);
    assert.ok(Array.isArray(entries), `${item.file} must contain an array`);
    assert.equal(entries.length, item.count, `${item.file} entry count differs from letters.json`);
    assert.ok(entries.every((entry) => entry && typeof entry === 'object' && !Array.isArray(entry)), `${item.file} entries must be objects`);
    total += entries.length;
  }

  assert.equal(index.length, total, 'search index length must equal the total dictionary entries');
  const readme = await readFile(join(repoRoot, 'README.md'), 'utf8');
  const formattedCount = total.toLocaleString('en-US');
  const uzbekCount = formattedCount.replace(',', ' ');
  assert.ok(readme.includes(formattedCount) && readme.includes(uzbekCount), 'README counts must match the data');
});
