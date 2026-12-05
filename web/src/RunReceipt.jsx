import React, { useRef, useState } from 'react';
import { parseJudgeReceipt, RECEIPT_MAX_BYTES } from './judge-receipt.js';

export function RunReceipt({visible}) {
  const [value, setValue] = useState(null);
  const [message, setMessage] = useState('');
  const sequence = useRef(0);
  async function onFile(event) {
    const file = event.target.files?.[0];
    event.target.value = '';
    if (!file) return;
    const current = ++sequence.current;
    setValue(null);
    setMessage('');
    try {
      if (file.size > RECEIPT_MAX_BYTES) throw new Error('Choose a result.json file smaller than 64 KiB.');
      const parsed = parseJudgeReceipt(await file.text());
      if (current !== sequence.current) return;
      setValue(parsed);
      setMessage(parsed.status === 'passed' ? 'Terminal receipt loaded.' : 'This attempt did not complete successfully. No scores shown.');
    } catch (error) {
      if (current === sequence.current) setMessage(error instanceof Error ? error.message : 'Could not read the receipt.');
    }
  }
  return <section className="panel receipt-panel" hidden={!visible} aria-labelledby="your-run-title">
    <h2 id="your-run-title">Your run</h2>
    <p>Load the <code>result.json</code> written by the terminal command. The file stays in this browser. The captured audit is separate.</p>
    <label className="receipt-input" htmlFor="terminal-receipt">Load terminal result</label>
    <input type="file" id="terminal-receipt" accept=".json,application/json" onChange={onFile} />
    <p role="status">{message}</p>
    {value?.status === 'passed' && <div className="receipt-result">
      <p><strong>Echo terminator · Passed</strong> <code>{value.runId}</code></p>
      <p>Release <code>{value.releaseSha.slice(0,7)}</code> · Harbor {value.harborVersion} · Imported local receipt</p>
      <div className="table-wrap" role="region" tabIndex={0} aria-label="Imported Echo trial results">
        <table><thead><tr>{['Trial', 'Reward', 'Feature checks', 'Required regressions'].map(x=><th scope="col" key={x}>{x}</th>)}</tr></thead>
          <tbody>{value.trials.map(t=><tr key={t.name}><th scope="row">{t.name}</th><td>{t.reward}</td>
            <td>{t.featurePassed}/{t.featureRequired}</td>
            <td>{t.regressionPassed.toLocaleString()}/{t.regressionRequired.toLocaleString()}</td></tr>)}</tbody></table>
      </div>
    </div>}
  </section>;
}
