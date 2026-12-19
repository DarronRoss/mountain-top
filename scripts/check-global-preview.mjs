#!/usr/bin/env node
// This reads deployed preview receipts, not canonical R/C/Q/I or release approvals.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { assess } from './check-global-cities.mjs';

const shardIds = ['06-10', '11-15', '16-20', '21-25'];
const hasText = value => typeof value === 'string' && value.trim().length > 0;
const isCommit = value => typeof value === 'string' && /^[0-9a-f]{40}$/.test(value);

export function deriveGapQueue(registry, ledger) {
  assess(registry, {}); // Reuse the canonical roster, timeline, and slot checks.
  assert.equal(ledger.schema, 1, 'unsupported preview ledger schema');
  assert.equal(ledger.baseline?.version, 16, 'unexpected coverage baseline');
  assert.ok(isCommit(ledger.baseline.commit), 'missing baseline commit');
  assert.ok(Array.isArray(ledger.batches), 'expected deployment batches');
  const ids = Object.keys(registry.cities).sort();
  const keys = registry.firstPassOrder.flatMap(year => ids.map(id => id + ':' + year));
  const expected = new Set(keys);
  const viewable = new Set();
  const deployments = new Set();
  let latestVersion = ledger.baseline.version;
  const append = record => {
    assert.ok(Array.isArray(record.viewableKeys) && record.viewableKeys.length, 'empty or missing viewable batch');
    for (const key of record.viewableKeys) {
      assert.ok(expected.has(key), 'unknown route/checkpoint: ' + key);
      assert.ok(!viewable.has(key), 'duplicate viewable stop: ' + key);
      viewable.add(key);
    }
  };
  append(ledger.baseline);
  assert.equal(viewable.size, 138, 'unexpected baseline count');
  for (const batch of ledger.batches) {
    assert.ok(Number.isSafeInteger(batch.version) && batch.version > latestVersion, 'deployment versions must increase');
    assert.ok(isCommit(batch.commit), 'missing batch commit');
    assert.ok(typeof batch.deployment === 'string' && /^appgdep_[a-z0-9]+$/.test(batch.deployment)
      && !deployments.has(batch.deployment), 'missing or reused deployment receipt');
    assert.ok(hasText(batch.proof), 'missing deployment proof');
    deployments.add(batch.deployment);
    append(batch);
    latestVersion = batch.version;
  }
  const remainingKeys = keys.filter(key => !viewable.has(key));
  const shardKeys = range => {
    const [first, last] = range.split('-').map(Number);
    return remainingKeys.filter(key => {
      const id = Number(key.slice(0, 2));
      return id >= first && id <= last;
    });
  };
  const shards = Object.fromEntries(['01-05', ...shardIds].map(id => [id, shardKeys(id)]));
  assert.equal(new Set(Object.values(shards).flat()).size, remainingKeys.length, 'shards must partition the queue');
  return {
    scope: 'Owner-private preview only; this does not attest to historical, media, or release approval.',
    latestVersion, planned: keys.length, viewable: viewable.size, remaining: remainingKeys.length,
    readyForIndependentCompletionVerification: remainingKeys.length === 0,
    byYear: Object.fromEntries(registry.timeline.map(year => [
      year, remainingKeys.filter(key => key.endsWith(':' + year)).length
    ])),
    remainingKeys, shards
  };
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const args = process.argv.slice(2);
  const read = name => JSON.parse(readFileSync(new URL('../project/' + name, import.meta.url), 'utf8'));
  const queue = deriveGapQueue(read('global-cities-queue.json'), read('global-preview-coverage.json'));
  if (args.length === 0) {
    console.log(JSON.stringify(queue, null, 2));
  } else if (args[0] === '--shard' && args.length === 2 && Object.hasOwn(queue.shards, args[1])) {
    console.log(JSON.stringify(queue.shards[args[1]], null, 2));
  } else {
    console.error('Usage: node scripts/check-global-preview.mjs [--shard 06-10|11-15|16-20|21-25|01-05]');
    process.exitCode = 2;
  }
}
