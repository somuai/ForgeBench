"""Bundled data is a bounded, hash-pinned summary of captured trials."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('dashboard_bundle', ROOT / 'web' / 'server.py')
dashboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dashboard)


def test_bundled_snapshot_is_path_free_and_preserves_provenance(monkeypatch):
    raw = dashboard.BUNDLED_SAVED.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == dashboard.BUNDLED_SHA256
    data = json.loads(raw)
    assert data['source_audit_sha256'] == dashboard.SAVED_SHA256
    assert b'/Volumes/' not in raw and b'/Users/' not in raw
    monkeypatch.setattr(dashboard, 'SAVED', dashboard.BUNDLED_SAVED)
    monkeypatch.setattr(dashboard, 'storage_ready', lambda: False)
    report = dashboard.saved_runs()[0]['report']
    assert (report['packages'], report['trials']) == (5, 21)
    assert report['source_audit_sha256'] == dashboard.SAVED_SHA256
    echo = next(p for p in report['package_rewards'] if p['id'] == 'F-19dcac5d9c')
    trial = next(t for t in echo['trials'] if t['case'] == 'semantic:ignore-no-newline')
    assert (trial['reward'], trial['regression_passes']) == (0, 1971)
