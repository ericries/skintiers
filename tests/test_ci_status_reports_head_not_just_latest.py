"""`ci_status.py` must say whether HEAD shipped, not only whether CI is green.

Why it exists. Every one of the 18 cron prompts ends with an "A PUSH IS NOT A
SHIP" step that calls this script right after pushing. The script reported on
the last COMPLETED run, which its docstring stated plainly, but in that calling
context the answer is read as "my commit shipped".

On 2026-12-05 that misread actually happened: a tick pushed 04377d9, called the
script, got `CI GREEN: last completed run succeeded`, and reported the page as
shipped. The green belonged to fd9308d, the PREVIOUS tick's commit; HEAD's own
run was still in progress and the page 404'd. The mistake was caught by fetching
the live URL, not by the CI gate that exists to catch exactly this.

So the verdict must distinguish three states that a single GREEN had been
collapsing: HEAD's run finished and succeeded; HEAD's run is still running; and
no run for HEAD exists yet (creation lags, which is itself on record). Pipeline
health is still reported, because catching a breakage within one tick-cycle is
the script's original job and remains useful.
"""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ci_status", ROOT / "scripts" / "ci_status.py")
ci = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ci)

HEAD = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
OTHER = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"


def _run(sha, status="completed", conclusion="success", rid=1):
    return {"status": status, "conclusion": conclusion, "headSha": sha,
            "displayTitle": "t", "databaseId": rid,
            "createdAt": "2026-12-05T21:00:00Z"}


def test_head_succeeded_is_reported_as_shipped():
    v = ci.verdict([_run(HEAD)], HEAD)
    assert v.head_state == "success", v
    assert "SHIPPED" in v.text or "shipped" in v.text.lower(), v.text
    assert v.exit_code == 0


def test_head_still_running_is_not_reported_as_shipped():
    """The exact 2026-12-05 misread: HEAD in flight, an older run green."""
    runs = [_run(HEAD, status="in_progress", conclusion=None, rid=2),
            _run(OTHER, rid=1)]
    v = ci.verdict(runs, HEAD)
    assert v.head_state == "pending", v
    low = v.text.lower()
    assert "not shipped" in low or "has not shipped" in low or "still" in low, v.text
    # It must NOT be a bare green that reads as confirmation.
    assert not v.text.startswith("CI GREEN"), v.text


def test_no_run_for_head_yet_is_its_own_state():
    v = ci.verdict([_run(OTHER, rid=1)], HEAD)
    assert v.head_state == "absent", v
    assert "no run" in v.text.lower(), v.text
    # Run creation lags; absence must not be reported as failure.
    assert v.exit_code != 1, v.text


def test_head_failed_is_red_and_exits_1():
    v = ci.verdict([_run(HEAD, conclusion="failure")], HEAD)
    assert v.head_state == "failure", v
    assert v.exit_code == 1
    assert "RED" in v.text or "FAILED" in v.text


def test_pipeline_health_is_still_reported_when_head_is_pending():
    runs = [_run(HEAD, status="in_progress", conclusion=None, rid=3),
            _run(OTHER, conclusion="failure", rid=2),
            _run(OTHER, conclusion="failure", rid=1)]
    v = ci.verdict(runs, HEAD)
    assert v.head_state == "pending"
    assert v.exit_code == 1, "an unrelated failing pipeline must still be RED"
    assert "fail" in v.text.lower()


def test_cancelled_runs_are_not_verdicts():
    runs = [_run(HEAD, conclusion="cancelled"), _run(OTHER, rid=1)]
    v = ci.verdict(runs, HEAD)
    assert v.head_state != "failure", v.text
