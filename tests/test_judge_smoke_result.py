from pathlib import Path
import runpy

smoke = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/judge-smoke.py"))


def test_nop_zero_is_distinct_from_missing_and_infrastructure():
    parse = smoke["trial_result"]
    trial = {"reward": 0, "grade": {"reward": 0, "infrastructure_failure": False,
             "feature": {"passed": 0, "total": 2},
             "regression": {"passed": 2434, "total": 2434}, "tests_reported": 2461}}
    assert parse(trial, 0)["status"] == "passed"
    assert parse({}, 0)["actual"] is None
    trial["grade"]["infrastructure_failure"] = True
    assert parse(trial, 0)["actual"] is None


def test_your_run_view_escapes_text():
    rendered = smoke["view"]("Your run", {"message": "<script>alert(1)</script>"})
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
    assert "Captured audit" not in rendered


def test_malformed_trial_has_no_score():
    parse = smoke["trial_result"]
    for record in ([], "bad", {"grade": 10}, {"grade": {"feature": ["bad"]}}):
        assert parse(record, 0) == {
            "expected": 0, "actual": None, "counts": None, "status": "inconclusive",
        }
