import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { test } from 'node:test';
import { deriveGapQueue } from './check-global-preview.mjs';

const read = name => JSON.parse(readFileSync(new URL('../project/' + name, import.meta.url), 'utf8'));
const registry = read('global-cities-queue.json');
const ledger = read('global-preview-coverage.json');
const mutation = change => {
  const candidate = structuredClone(ledger);
  change(candidate, candidate.batches.at(-1));
  return candidate;
};
const finalDeployment = keys => ({
  version: (ledger.batches.at(-1)?.version ?? ledger.baseline.version) + 1,
  commit: 'f'.repeat(40), deployment: 'appgdep_testfixture', proof: 'Synthetic fixture only.', viewableKeys: keys
});

test('real fixtures partition exact 25 × 23 without counting overlaps', () => {
  const q = deriveGapQueue(registry, ledger);
  const inputs = [ledger.baseline, ...ledger.batches].flatMap(record => record.viewableKeys);
  assert.equal(q.planned, 575);
  assert.equal(q.viewable, inputs.length);
  assert.equal(q.remaining + q.viewable, 575);
  const shardKeys = Object.values(q.shards).flat();
  assert.deepEqual(shardKeys.toSorted(), q.remainingKeys.toSorted());
  assert.equal(new Set(shardKeys).size, q.remaining);
  assert.ok(q.remainingKeys.every(key => !inputs.includes(key)));
  assert.deepEqual(deriveGapQueue(registry, ledger), q);
});

test('reject duplicate, unknown checkpoint, missing proof, and reused deployment', () => {
  assert.throws(() => deriveGapQueue(registry, mutation((c, b) => b.viewableKeys.push(c.baseline.viewableKeys[0]))), /duplicate/);
  assert.throws(() => deriveGapQueue(registry, mutation((c, b) => b.viewableKeys.push('26:1475'))), /unknown route/);
  assert.throws(() => deriveGapQueue(registry, mutation((c, b) => b.proof = ' ')), /missing deployment proof/);
  assert.throws(() => deriveGapQueue(registry, mutation((c, b) => b.deployment = c.batches[0].deployment)), /reused deployment/);
  assert.throws(() => deriveGapQueue({...registry, timeline: registry.timeline.slice(1)}, ledger), /23 exact/);
});

test('held leads never count; 574 cannot pass the 575 prerequisite', () => {
  const gaps = deriveGapQueue(registry, ledger).remainingKeys;
  const baseline = {...ledger, batches: []};
  const baselineGaps = deriveGapQueue(registry, baseline).remainingKeys;
  const withKeys = keys => ({...baseline, batches: [finalDeployment(keys)]});
  assert.equal(deriveGapQueue(registry, {...ledger, heldLeads: gaps}).remaining, gaps.length);
  assert.equal(deriveGapQueue(registry, withKeys(baselineGaps.slice(1))).readyForIndependentCompletionVerification, false);
  const full = deriveGapQueue(registry, withKeys(baselineGaps));
  assert.equal(full.viewable, 575);
  assert.equal(full.readyForIndependentCompletionVerification, true);
});
