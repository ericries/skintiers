"""site_health's hub-behind check must not treat a See Also link as a ranking signal.

Grounded in the queue row opened 2026-11-30 after two tier_list candidates were
rejected in one day for the same structural reason: the candidate linked the hub
only from its See Also list, as navigation, or linked it precisely to say the hub
covers a different problem. Measured 2026-12-11: 317 of 845 offered candidates
(37%) mentioned the hub ONLY inside a See Also section.
"""
import importlib.util
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("site_health", ROOT / "scripts" / "site_health.py")
sh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sh)


def test_see_also_section_is_stripped():
    raw = "Body prose here.\n\n## See Also\n\n- [[some-hub]]\n"
    assert "some-hub" not in sh.wikilinks(sh.outside_see_also(raw))


def test_body_prose_link_survives():
    raw = "Use it alongside [[some-hub]] routines.\n\n## See Also\n\n- [[other-hub]]\n"
    assert "some-hub" in sh.wikilinks(sh.outside_see_also(raw))


def test_a_heading_after_see_also_is_not_swallowed():
    """Stripping must stop at the next heading, or everything below See Also is lost."""
    raw = "## See Also\n\n- [[nav-hub]]\n\n## Sources\n\n[^1]: cites [[real-hub]]\n"
    kept = sh.wikilinks(sh.outside_see_also(raw))
    assert "nav-hub" not in kept
    assert "real-hub" in kept


def test_page_with_no_see_also_is_untouched():
    raw = "Prose mentioning [[some-hub]] and nothing else.\n"
    assert sh.outside_see_also(raw) == raw


def test_several_see_also_sections_are_all_stripped():
    raw = "## See Also\n\n- [[a-hub]]\n\n## Body\n\ntext\n\n## see also\n\n- [[b-hub]]\n"
    kept = sh.wikilinks(sh.outside_see_also(raw))
    assert "a-hub" not in kept and "b-hub" not in kept
