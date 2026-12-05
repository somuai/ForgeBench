import test from 'node:test';
import assert from 'node:assert/strict';
import { parseJudgeReceipt, RELEASE_SHA, INPUT_SHA, RECEIPT_MAX_BYTES } from '../src/judge-receipt.js';

const trial = reward => ({expected:reward, actual:reward,status:'passed',
  counts:{feature_passed:reward*2,feature_required:2,regression_passed:2434,
    regression_required:2434,tests_reported:2461}});
const receipt = () => ({schema_version:1,kind:'your-run',run_id:'echo-6sgqtohs',
  release_sha: RELEASE_SHA, input_sha: INPUT_SHA, harbor_version:'0.25.0',
  status:'passed',stages:{'harbor-trials':'passed',scores:'passed'},
  trials:{oracle:trial(1),nop:trial(0)}});

test('loads both trials and visibly preserves a real zero', () => {
  const r=parseJudgeReceipt(JSON.stringify(receipt()));
  assert.equal(r.status,'passed');
  assert.deepEqual(r.trials.map(t=>t.reward),[1,0]);
  assert.deepEqual(r.trials.map(t=>t.regressionPassed),[2434,2434]);
});

test('does not show successful scores from failed or cancelled receipts', () => {
  for (const status of ['failed','cancelled']) {
    const raw={...receipt(),status};
    assert.deepEqual(parseJudgeReceipt(JSON.stringify(raw)).trials,[]);
  }
});

test('malformed, oversized, unsupported, captured-audit and mismatched release inputs are rejected', () => {
  for (const invalid of ['{', 'x'.repeat(RECEIPT_MAX_BYTES+1), '{}',
      JSON.stringify({...receipt(),schema_version:2}),
      JSON.stringify({...receipt(),kind:'captured'}),
      JSON.stringify({...receipt(),release_sha:'a'.repeat(40)})]) {
    assert.throws(()=>parseJudgeReceipt(invalid));
  }
});

test('missing rewards and mismatched mandatory counts cannot pass', () => {
  for (const change of [
    x => {delete x.trials.nop.actual},
    x => {x.trials.oracle.counts.regression_passed=2433},
    x => {x.trials.nop.actual='0'},
    x => {x.stages['harbor-trials']='failed'},
    x => {delete x.trials.oracle},
  ]) {
    const x=receipt();
    change(x);
    assert.throws(()=>parseJudgeReceipt(JSON.stringify(x)));
  }
});

test('extra receipt fields, hashes and local paths are not exposed', () => {
  const x=receipt();
  x.private_output='/Users/someone/secret';
  x.trials.oracle.path='/tmp/private';
  assert.doesNotMatch(JSON.stringify(parseJudgeReceipt(JSON.stringify(x))), /private|secret/);
});

test('the redacted judge example imports with exact observed scores', async () => {
  const { readFile } = await import('node:fs/promises');
  const captured = new URL('../data/examples/echo-release-result.json', import.meta.url);
  const r = parseJudgeReceipt(await readFile(captured, 'utf8'));
  assert.deepEqual(r.trials.map(t=>[t.reward,t.regressionPassed]),[[1,2434],[0,2434]]);
});
