"""A video card with no creator_slug renders on its page and vanishes from the
creator's feed, because build.py groups cards by that slug. Four such cards sat in
the tree until 2026-12-09, all naming creators who were on the roster all along, and
lint did not see any of them.
"""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("sklib", ROOT / "scripts" / "sklib.py")
sklib = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sklib)

BASE = {"name": "X", "slug": "x", "type": "ingredient", "status": "published",
        "updated": "2026-12-09", "analyzed": "2026-12-09", "assurance": "sonnet"}


def _errors(card):
    md = dict(BASE, videos=[card])
    errors, _ = sklib.check_profile(md, "body")
    return [e for e in errors if "creator_slug" in e]


def test_null_creator_slug_is_an_error():
    assert _errors({"title": "t", "creator": "Dr. A", "creator_slug": None})


def test_empty_creator_slug_is_an_error():
    assert _errors({"title": "t", "creator": "Dr. A", "creator_slug": ""})


def test_missing_creator_slug_key_is_an_error():
    assert _errors({"title": "t", "creator": "Dr. A"})


def test_present_creator_slug_is_clean():
    assert _errors({"title": "t", "creator": "Dr. A", "creator_slug": "dr-a"}) == []


def test_the_error_names_the_creator_so_it_can_be_fixed():
    (msg,) = _errors({"title": "t", "creator": "Dr. Lindsey Zubritsky", "creator_slug": None})
    assert "Dr. Lindsey Zubritsky" in msg
