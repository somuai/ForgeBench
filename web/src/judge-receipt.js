export const RELEASE_SHA = '5492b4435ada1eb1218579e18c4150598a776f11';
export const INPUT_SHA = 'cf19179e8e2fd54c601378cec9e0d21bb12b6fb1';
export const RECEIPT_MAX_BYTES = 64 * 1024;

function validTrial(t, allowedReward) {
  const c = t?.counts;
  return t?.expected === allowedReward && t.actual === allowedReward && t.status === 'passed'
    && c?.feature_required === 2 && c.feature_passed === 2 * allowedReward
    && c.regression_required === 2434 && c.regression_passed === 2434
    && Number.isSafeInteger(c.tests_reported) && c.tests_reported >= 2436;
}

export function parseJudgeReceipt(text) {
  if (typeof text !== 'string' || new TextEncoder().encode(text).length > RECEIPT_MAX_BYTES) {
    throw new Error('Choose a result.json file smaller than 64 KiB.');
  }
  let raw;
  try { raw = JSON.parse(text); }
  catch { throw new Error('This file is not a valid result.json receipt.'); }
  if (raw?.kind !== 'your-run' || raw.schema_version !== 1) {
    throw new Error('Choose result.json from the ForgeBench terminal smoke, not the captured audit.');
  }
  if (raw.release_sha !== RELEASE_SHA || raw.input_sha !== INPUT_SHA || !['passed', 'failed', 'cancelled'].includes(raw.status)) {
    throw new Error('This receipt does not match the frozen Click judge release.');
  }
  if (raw.status !== 'passed') {
    return {status: raw.status, trials: []};
  }
  if (raw.harbor_version !== '0.25.0' || raw.stages?.['harbor-trials'] !== 'passed' || raw.stages?.scores !== 'passed'
      || !validTrial(raw.trials?.oracle, 1) || !validTrial(raw.trials?.nop, 0)) {
    throw new Error('The receipt is missing matching Harbor trial evidence. No scores shown.');
  }
  if (typeof raw.run_id !== 'string' || !/^echo-[a-z0-9_]{1,32}$/.test(raw.run_id)) {
    throw new Error('The Echo run ID is missing or malformed.');
  }
  return {status: 'passed', runId: raw.run_id, releaseSha: RELEASE_SHA, harborVersion: '0.25.0',
    trials: [['Reference', 1, raw.trials.oracle], ['Unchanged baseline', 0, raw.trials.nop]].map(([name, reward, t]) =>
      ({name, reward, featurePassed: t.counts.feature_passed, featureRequired: t.counts.feature_required,
        regressionPassed: t.counts.regression_passed, regressionRequired: t.counts.regression_required}))};
}
