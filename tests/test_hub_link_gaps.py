"""The hub link-gap detector's exclusions.

Each test here is a false-positive class that was found BY HAND while working the
"condition and goal hubs name pages they do not link" row, so each one is a
regression that already happened once.
"""
import importlib.util
import pathlib

import frontmatter
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "hub_link_gaps", ROOT / "scripts" / "hub_link_gaps.py")
hlg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hlg)


def test_already_linked_is_tested_against_the_unstripped_body():
    """The inflation bug: a hub that links [[retinoids]] once and also names
    retinoids in plain prose is NOT a gap. Stripping wikilinks before this test
    destroys the evidence the link exists, which inflated the count by a third."""
    body = "Start with [[retinoids]] at night. Retinoids take months to work."
    assert hlg.already_links(body, "retinoids") is True


def test_markdown_link_counts_as_linked():
    """False-positive class 6: a detector testing only for '[[slug' reports a
    markdown link as missing."""
    body = "Try [salicylic acid](/ingredients/salicylic-acid/) first."
    assert hlg.already_links(body, "salicylic-acid") is True


def test_plain_mention_with_no_link_is_a_gap():
    assert hlg.already_links("Salicylic acid can help here.", "salicylic-acid") is False


@pytest.mark.parametrize("body,name", [
    ('[^1]: FDA prescribing information (DailyMed), Galderma Laboratories', "Galderma"),
    ('it is [[prequel-gleanser-glycerin-cleanser|Prequel Gleanser]] here', "Glycerin"),
    ('the review found it "more effective than vehicle for melasma"', "Melasma"),
    ('see [salicylic acid](/ingredients/salicylic-acid/) for more', "Salicylic acid"),
])
def test_names_in_excluded_spans_leave_the_match_surface(body, name):
    """Classes 1, 2, 3 and 6: the name must not survive into the match surface."""
    assert name.lower() not in hlg.match_surface(body).lower()


def test_sources_section_is_not_a_match_surface():
    body = "Prose here.\n\n## Sources\n\nTretinoin prescribing information\n"
    assert "tretinoin" not in hlg.match_surface(body).lower()


def test_word_boundary_prevents_the_substring_collision():
    """Class 4: 'tretinoin' matched only as a substring of 'isotretinoin'."""
    post = frontmatter.loads(
        "---\nname: Hub\nslug: hub\nstatus: published\ntype: condition\n---\n"
        "Oral isotretinoin is the last resort.\n")
    import re
    surface = hlg.match_surface(post.content)
    assert re.search(r"\btretinoin\b", surface, re.I) is None
    assert re.search(r"\bisotretinoin\b", surface, re.I) is not None


def test_trailing_parenthetical_is_stripped_for_matching():
    """A page named "L-Carnitine (topical)" is written in prose as "L-carnitine";
    matching the raw name alone hid a real gap on oily-skin."""
    assert "L-Carnitine" in hlg.name_variants("L-Carnitine (topical)")


def test_short_acronym_is_allowed_but_case_sensitive():
    """EGCG is 4 characters, below MIN_NAME, and was silently excluded."""
    ok, cs = hlg.usable("EGCG")
    assert ok is True and cs is True


def test_short_lowercase_word_stays_excluded():
    ok, _ = hlg.usable("gel")
    assert ok is False


def test_hyphen_joined_qualifier_is_not_a_match():
    """Class 7, the dangerous one: tretinoin's alias "Retinoic acid" matched inside
    "13-cis-retinoic acid", which is isotretinoin, a DIFFERENT drug with its own
    page. A fixer trusting that match would plant a factual error."""
    import re
    surface = "gland size fell after 12 weeks of 13-cis-retinoic acid."
    assert re.search(hlg.pattern_for("Retinoic acid"), surface, re.I) is None
    assert re.search(hlg.pattern_for("Retinoic acid"),
                     "topical retinoic acid works", re.I) is not None
