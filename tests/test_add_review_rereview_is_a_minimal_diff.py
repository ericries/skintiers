"""A re-review must rewrite ONE entry, not reformat the whole log.

Why it exists. data/review-log.yaml is a slug-keyed mapping of ~1300 entries.
`sk add-review` already appends new slugs surgically, but its repeat-slug path
reloaded the mapping and re-dumped all of it. Measured 2026-12-05, replacing a
single entry that way produced a 17,859-line diff on a 9,817-line file: valid
YAML, every unrelated entry reformatted, and the actual change invisible in
review.

That is the same failure as the queue-wide safe_dump recorded in
docs/cron-playbook.md, which reformatted 929 of 1123 lines to repair one row
and had to be reverted and redone through the CLI. Two instances of one shape,
so it gets pinned rather than just fixed.

The entry is still serialized by yaml.safe_dump, so escaping stays the
library's job; only the placement is manual.
"""
import subprocess
import sys
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
SK = ROOT / "scripts" / "sk"

SAMPLE = """alpha-page:
  last_reviewed: '2026-01-01'
  note: 'A deliberately long note that the real review-log wraps across several lines
    with a continuation indent, because that is exactly the formatting a whole-file
    re-dump at width 1000 silently unwraps into one very long line: it also contains
    a colon and an apostrophe so the quoting style matters.'
  score: 7
  verdict: publish
beta-page:
  last_reviewed: '2026-01-02'
  note: the entry under test
  score: 8
  verdict: publish
gamma-page:
  last_reviewed: '2026-01-03'
  note: 'Another wrapped note, present so the test can prove the entry AFTER the target
    is left alone as well as the one before it.'
  score: 9
  verdict: publish
"""


def _run(data_dir, slug, note):
    return subprocess.run(
        [sys.executable, str(SK), "add-review", slug, "--verdict", "publish",
         "--score", "10", "--note", note, "--date", "2026-12-05"],
        capture_output=True, text=True, cwd=str(ROOT),
        env={"PATH": "/usr/bin:/bin", "SK_DATA": str(data_dir)},
    )


def _setup(tmp_path):
    d = tmp_path / "data"
    d.mkdir()
    (d / "review-log.yaml").write_text(SAMPLE)
    return d


def test_rereview_touches_only_the_target_entry(tmp_path):
    d = _setup(tmp_path)
    before = (d / "review-log.yaml").read_text().splitlines()
    r = _run(d, "beta-page", "rewritten by the re-review path")
    assert r.returncode == 0, r.stdout + r.stderr
    after = (d / "review-log.yaml").read_text().splitlines()

    # Every line belonging to another entry must survive byte-identically.
    for keep in ("alpha-page:", "gamma-page:", "  score: 7",
                 "  last_reviewed: '2026-01-03'",
                 # Wrapped continuation lines: a whole-file re-dump unwraps these.
                 "    with a continuation indent, because that is exactly the formatting a whole-file",
                 "    is left alone as well as the one before it.'"):
        assert keep in after, "re-review reformatted an unrelated entry: %r" % keep

    changed = [l for l in after if l not in before]
    assert len(changed) <= 4, (
        "a re-review changed %d lines; it must rewrite only the one entry: %r"
        % (len(changed), changed))


def test_rereview_keeps_entry_order_and_count(tmp_path):
    d = _setup(tmp_path)
    r = _run(d, "beta-page", "order check")
    assert r.returncode == 0, r.stdout + r.stderr
    loaded = yaml.safe_load((d / "review-log.yaml").read_text())
    assert list(loaded) == ["alpha-page", "beta-page", "gamma-page"]
    assert loaded["beta-page"]["note"] == "order check"
    assert loaded["beta-page"]["score"] == 10
    assert loaded["alpha-page"]["note"].startswith("A deliberately long note")


def test_rereview_escaping_is_still_library_handled(tmp_path):
    d = _setup(tmp_path)
    nasty = "quotes \" and ' and a colon: plus a #hash and a trailing backslash \\"
    r = _run(d, "beta-page", nasty)
    assert r.returncode == 0, r.stdout + r.stderr
    loaded = yaml.safe_load((d / "review-log.yaml").read_text())
    assert loaded["beta-page"]["note"] == nasty
