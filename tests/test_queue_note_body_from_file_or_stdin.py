"""`sk queue-note` must be able to take its body WITHOUT passing it through a shell.

Why it exists. The note body is prose, and prose is what shells mangle. Five
instances are on record in docs/cron-playbook.md: a colon broke
data/queues/products.yaml twice; zsh command-substituted the backticks inside a
`--text` argument and silently dropped two whole conditions out of the middle of
a sentence, leaving "selects pages where , i.e."; repairing that by re-dumping
the YAML reformatted all 153 rows; and the same shape later turned up in
`sk add-review`.

The append itself was never the bug. Once the text arrives intact the CLI
produces a clean diff, so the whole problem is getting the text there. These
tests pin the two routes that bypass the shell entirely: `--text-file <path>`
and `--text -` for stdin.

The adversarial content below is the point. Backticks, `$(...)`, a colon, a
glob, quotes and a trailing backslash are each something a shell would act on,
and each must survive byte-identically into the YAML.
"""
import subprocess
import sys
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
SK = ROOT / "scripts" / "sk"

NASTY = (
    "Note with `backticks` and $(command substitution) and a colon: here, "
    "a glob *.md, \"double\" and 'single' quotes, a #hash, "
    "and a trailing backslash \\"
)

QUEUE = """- name: Target Row
  type: list
  priority: 3
  status: pending
  source: original text
- name: Other Row
  type: list
  priority: 4
  status: pending
  source: must not be touched
"""


def _setup(tmp_path):
    d = tmp_path / "data"
    (d / "queues").mkdir(parents=True)
    (d / "queues" / "lists.yaml").write_text(QUEUE)
    return d


def _run(data_dir, extra, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(SK), "queue-note", "Target Row", "--type", "list"] + extra,
        capture_output=True, text=True, cwd=str(ROOT), input=stdin_text,
        env={"PATH": "/usr/bin:/bin", "SK_DATA": str(data_dir)},
    )


def _row(data_dir, name="Target Row"):
    rows = yaml.safe_load((data_dir / "queues" / "lists.yaml").read_text())
    return next(r for r in rows if r["name"] == name)


def test_body_from_a_file_survives_byte_identically(tmp_path):
    d = _setup(tmp_path)
    f = tmp_path / "note.txt"
    f.write_text(NASTY)
    r = _run(d, ["--text-file", str(f)])
    assert r.returncode == 0, r.stdout + r.stderr
    assert NASTY in _row(d)["source"], _row(d)["source"]


def test_body_from_stdin_survives_byte_identically(tmp_path):
    d = _setup(tmp_path)
    r = _run(d, ["--text", "-"], stdin_text=NASTY)
    assert r.returncode == 0, r.stdout + r.stderr
    assert NASTY in _row(d)["source"], _row(d)["source"]


def test_the_original_source_text_is_preserved_not_replaced(tmp_path):
    d = _setup(tmp_path)
    f = tmp_path / "note.txt"
    f.write_text("appended body")
    assert _run(d, ["--text-file", str(f)]).returncode == 0
    assert "original text" in _row(d)["source"]
    assert "must not be touched" in _row(d, "Other Row")["source"]


def test_plain_text_still_works(tmp_path):
    d = _setup(tmp_path)
    r = _run(d, ["--text", "a short plain note"])
    assert r.returncode == 0, r.stdout + r.stderr
    assert "a short plain note" in _row(d)["source"]


def test_exactly_one_body_source_is_required(tmp_path):
    d = _setup(tmp_path)
    f = tmp_path / "note.txt"
    f.write_text("body")
    # Neither given.
    assert _run(d, []).returncode != 0
    # Both given: ambiguous, must be refused rather than silently picking one.
    both = _run(d, ["--text", "inline", "--text-file", str(f)])
    assert both.returncode != 0, both.stdout + both.stderr
    assert "original text" == _row(d)["source"], "a refused call must not write"


def test_a_missing_text_file_fails_without_writing(tmp_path):
    d = _setup(tmp_path)
    r = _run(d, ["--text-file", str(tmp_path / "nope.txt")])
    assert r.returncode != 0
    assert "original text" == _row(d)["source"]
