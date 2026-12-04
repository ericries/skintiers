"""The image cron must select pages by whether they HAVE a photo, not by whether
a key is present.

Why it exists. The lane's original listing command was:

    for f in data/products/*.md; do
      grep -qE "^(images|image_unresolvable):" "$f" || basename "$f" .md
    done

That tests for the KEY. A page carrying an empty list, `images: []`, matches the
grep and is skipped, so a product with no photo at all reads as done.
omnilux-new-u sat in exactly that state (found 2026-11-22) and was invisible to
the lane until the pages were re-counted in Python.

This is the same class as the shell-glob error in docs/cron-playbook.md: an
absence claim made with an idiom that cannot express the question being asked.
That one cost a false report of 57 broken links; this one cost a product page
silently skipped on every firing. One instance is bad luck, two is a pattern,
so the fix is pinned rather than just applied.

The roster is the source: research-cache/cron-prompts/*.txt are regenerated from
it by scripts/cron_watchdog.py on every run, so a fix applied only to the .txt
survives until the next firing and then vanishes. These tests therefore read the
ROSTER.
"""
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
ROSTER = ROOT / "data" / "cron-roster.yaml"


def _image_cron_prompt():
    roster = yaml.safe_load(ROSTER.read_text())
    for c in roster["crons"]:
        text = c.get("prompt") or ""
        if "[SkinTiers product images]" in text:
            return text
    raise AssertionError("no [SkinTiers product images] cron in the roster")


def test_the_image_lane_does_not_select_pages_by_key_presence():
    """The exact idiom that hid omnilux-new-u must not come back."""
    prompt = _image_cron_prompt()
    assert 'grep -qE "^(images|image_unresolvable):"' not in prompt, (
        "the image lane is selecting pages by KEY presence again; a page with "
        "`images: []` will be skipped as though it had a photo"
    )


def test_the_image_lane_selects_on_a_falsy_value():
    """Whatever the command is, it must ask whether the VALUE is empty."""
    prompt = _image_cron_prompt()
    assert "not frontmatter.load(f).get('images')" in prompt, prompt[:400]
    assert "not frontmatter.load(f).get('image_unresolvable')" in prompt, prompt[:400]


def test_no_product_page_is_currently_in_the_hidden_state():
    """The state itself: an images KEY that is present but empty, with no marker.

    That is the only state invisible to the old key-grep idiom, and it is what
    hid omnilux-new-u. A page with NO images key at all is a different thing: the
    value test finds it correctly, and it is the normal state of a page between
    being written and the image lane reaching it.

    This test originally asserted that every product page carries a photo or a
    marker, which is a stronger claim than its own title and broke CI on
    2026-12-04 when lightstim-for-wrinkles shipped with neither. That page was
    correct: leaving the marker off is how a new page tells the image lane it is
    a real gap rather than a closed case. The test was over-reaching, so it now
    checks the hidden state it names.
    """
    import frontmatter

    hidden = []
    for f in sorted((ROOT / "data" / "products").glob("*.md")):
        m = frontmatter.load(f)
        keys = m.keys()
        key_present_but_empty = "images" in keys and not m.get("images")
        if key_present_but_empty and not m.get("image_unresolvable"):
            hidden.append(f.stem)
    assert not hidden, (
        "product pages with an EMPTY images key and no marker (invisible to a "
        "key-based lane query): " + ", ".join(hidden)
    )
