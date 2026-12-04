"""A dashboard workspace can live on the judge's own filesystem."""

import importlib.util
from pathlib import Path


def test_internal_workspace_and_bundled_evidence(monkeypatch, tmp_path):
    root = Path(__file__).resolve().parents[1]
    workspace = tmp_path / "workspace"
    checkout = tmp_path / "click"
    workspace.mkdir()
    checkout.mkdir()
    monkeypatch.setenv("FORGEBENCH_DASHBOARD_HOME", str(workspace))
    monkeypatch.setenv("FORGEBENCH_CLICK_CHECKOUT", str(checkout))
    spec = importlib.util.spec_from_file_location("portable_dashboard", root / "web" / "server.py")
    dashboard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dashboard)

    assert dashboard.storage_ready()
    assert dashboard.CHECKOUT == checkout
    assert dashboard.RUNS == workspace / "runs" / "dashboard-analysis"
    assert dashboard.SAVED == dashboard.BUNDLED_SAVED
    assert len(dashboard.saved_runs()[0]["report"]["package_rewards"]) == 5
