#!/usr/bin/env python3
"""Find condition/goal hubs that NAME a page the site already has and do not link it.

A hub exists to drive discovery, so naming an entity without linking it is the
condition/goal equivalent of a brand page that does not link its own products.

The naive version of this detector over-reports badly. Eight false-positive classes
were found by hand between 2026-12-02 and 2026-12-09. Six are excluded mechanically
here; classes 5 and 8 cannot be, so EVERY reported match still needs reading in its
own sentence before a link is added:

  1. CITATION         - the name appears only in a footnote definition.
  2. INSIDE A WIKILINK - "Glycerin" matching inside [[prequel-gleanser-glycerin-...]].
  3. INSIDE A QUOTE   - linking there would edit a quotation.
  4. SUBSTRING        - "tretinoin" inside "isotretinoin"; fixed by word boundaries.
  5. SAME WORD, DIFFERENT REFERENT - "rosacea-type cathelicidin peptides" are immune
     peptides, not the cosmetic signal peptides the target page is about. NOT
     mechanically catchable. Every reported match still needs reading in its sentence.
  6. ALREADY A MARKDOWN LINK - [salicylic acid](/ingredients/salicylic-acid/), which a
     detector testing only for "[[slug" reports as missing.
  7. ALIAS INSIDE A LONGER COMPOUND TERM, and the dangerous one, because it is false
     rather than merely unhelpful: tretinoin's legitimate alias "Retinoic acid"
     matched "13-cis-retinoic acid", which IS isotretinoin, a different drug with its
     own page. Excluded by refusing a match preceded by a hyphen (see pattern_for).
  8. AMBIGUOUS ALIAS SHARED BY TWO PAGES - "Draelos 2006" is an alias of two separate
     study pages, in a bold prose heading rather than a footnote, so the citation
     exclusion misses it and there is no single correct target. NOT catchable here.

 9. THE SAME WORD IN ANOTHER FIELD'S SENSE - rosacea-papulopustular names "cathelicidin
     peptides" and "rosacea-type cathelicidin peptides", which are innate-immune
     antimicrobial peptides, not the cosmetic signal peptides of ingredients/peptides.
     Linking them would send a reader to the wrong referent entirely. Observed
     2026-12-12; NOT fixed here, because a guard broad enough to catch it (a qualifier
     word before the name) would also suppress genuine hits like "topical minocycline",
     and the compound phrases cannot be enumerated in advance. Judge this one by reading
     the sentence, which is what --hub prints it for.

RECALL AND PRECISION TRADE OFF, so any count should say which matcher produced it.
Measured 2026-12-09: name-only matching gives 101 gaps over 53 hubs; adding aliases,
stripped parentheticals and case-sensitive acronyms gives 275 over 97. On oily-skin
the name-only hits were 5 genuine of 6 (83%), while the alias-only additions were
2 genuine of 8 (25%).

THE SHAPE THAT MATTERS, because the obvious implementation inflates the count by a
third: strip footnotes, wikilinks and quotes from the MATCH SURFACE only, and test
whether the page already links the target against the FULL untouched body. Stripping
wikilinks before the already-linked test destroys the evidence that a link exists, so
a hub linking [[retinoids]] once and also naming retinoids in prose counts as a gap.

Usage:
  python scripts/hub_link_gaps.py                  # hubs ranked by gap count
  python scripts/hub_link_gaps.py --hub oily-skin  # each match in its sentence
  python scripts/hub_link_gaps.py --totals
"""
import argparse
import glob
import pathlib
import re
import sys

import yaml
import frontmatter

ROOT = pathlib.Path(__file__).resolve().parent.parent
HUB_DIRS = ("conditions", "goals")
ALL_DIRS = ("products", "ingredients", "conditions", "goals", "brands",
            "people", "studies", "lists")
# Names shorter than this, or in this set, collide with ordinary prose too often to
# be worth reporting. Keep the list tiny and justified rather than growing it to
# silence real gaps.
MIN_NAME = 5
STOP_NAMES = {"skin", "acne", "sun", "aging", "oily skin", "dry skin"}
# An all-caps acronym is shorter than MIN_NAME but still unambiguous, so it is
# allowed below the floor and matched CASE-SENSITIVELY ("EGCG" yes, "egcg" no).
# Found because the 4-character alias EGCG was silently excluded while the page
# discussing a 5% EGCG trial went unflagged.
MIN_ACRONYM = 3


def name_variants(n):
    """The strings prose might actually use for a page called `n`.

    A trailing parenthetical qualifier never appears in prose: a page named
    "L-Carnitine (topical)" is written as "2% L-carnitine", which the raw name
    cannot match. That blind spot hid a real gap on oily-skin.
    """
    out = [n]
    base = re.sub(r"\s*\([^)]*\)\s*$", "", n).strip()
    if base and base != n:
        out.append(base)
    return out


def usable(n):
    """(ok, case_sensitive) for one candidate string."""
    if n.lower() in STOP_NAMES:
        return False, False
    if n.isupper() and n.isalnum() and len(n) >= MIN_ACRONYM:
        return True, True
    return len(n) >= MIN_NAME, False


def body_of(post):
    return post.content or ""


def match_surface(body):
    """The text a name must appear in to count as an unlinked mention."""
    s = body
    s = re.split(r"^##\s+Sources\s*$", s, flags=re.M)[0]      # Sources section
    s = re.sub(r"^\[\^[^\]]+\]:.*$", " ", s, flags=re.M)      # footnote definitions
    s = re.sub(r"\[\[[^\]]*\]\]", " ", s)                     # wikilinks
    s = re.sub(r"\[[^\]]*\]\([^)]*\)", " ", s)                # markdown links
    s = re.sub(r"\"[^\"]{0,400}\"", " ", s)                   # quoted spans
    s = re.sub(r"[“][^”]{0,400}[”]", " ", s)
    return s


def already_links(raw, slug, fm_slugs=None):
    """Tested against the FULL RAW FILE, frontmatter included, never the surface.

    Class 10 (measured 2026-12-13): a hub often links a page ONLY through
    frontmatter, via a tier_list entry or a video card's related: list, and the
    renderer turns those into real links. Testing post.content alone put
    anti-aging at 14 gaps where 3 are linked in frontmatter, so the real rate is
    3 of 14 (21%) on the high-precision name-only matcher. The same mistake
    outside this script recorded skinceuticals-phloretin-cf as not linking
    phloretin when its key_actives: field links it twice in the render.

    FIRST MEASUREMENT OF THIS WAS ITSELF WRONG and said 5 of 14 (36%): it
    substring-matched the frontmatter TEXT, which also hits a slug appearing
    inside a prose field such as a video card's thesis or a note. The exact
    check below compares field VALUES, which is the question being asked.
    """
    if f"[[{slug}" in raw:
        return True
    for m in re.finditer(r"\]\(([^)]*)\)", raw):
        if slug in m.group(1):
            return True
    # Any frontmatter field whose VALUE is exactly this slug: a tier_list entry's
    # slug:, a key_actives: item, a video card's related: list. Parsed rather than
    # matched, because the shapes differ ("- slug: x", "related: [x, y]", "- x")
    # and a regex covering one silently misses the others.
    # None means "work it out from raw". An empty-set default would make any
    # caller who forgets the argument silently under-report, which is the same
    # class of bug this whole function was just fixed for.
    if fm_slugs is None:
        fm_slugs = frontmatter_slugs(raw)
    return slug in fm_slugs


def frontmatter_slugs(raw):
    """Every string VALUE in the frontmatter, computed ONCE per file.

    The parse is per FILE; the membership test is per target. Hoisting it is
    right on principle, but do NOT credit it with fixing the 2026-12-13 timeout:
    a re-measurement was killed at the 30 minute ceiling that day, and a single
    hub then took 7m29s wall clock on 4.21s of user CPU at 0% cpu, so that run
    was starved by a machine at load 70, not by this function. Measure the
    machine before blaming the code.
    """
    if not raw.startswith("---"):
        return frozenset()
    try:
        fm = yaml.safe_load(raw.split("---", 2)[1]) or {}
    except Exception:
        return frozenset()
    out, stack = set(), [fm]
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            stack.extend(node.values())
        elif isinstance(node, (list, tuple)):
            stack.extend(node)
        elif isinstance(node, str):
            out.add(node.strip())
    return frozenset(out)


def load_targets():
    out = []
    for d in ALL_DIRS:
        for f in sorted(glob.glob(str(ROOT / "data" / d / "*.md"))):
            try:
                post = frontmatter.load(f)
            except Exception:
                continue
            if post.get("status") != "published":
                continue
            name, slug = post.get("name"), post.get("slug")
            if not name or not slug:
                continue
            # Aliases matter as much as the name. A page named "Green Tea Extract /
            # EGCG (Camellia sinensis)" is referred to in prose as "EGCG", and
            # matching the name alone missed two real gaps on oily-skin, so the
            # headline count is NOT purely a ceiling: it under-reports here.
            for raw in [name] + list(post.get("aliases") or []):
                if not isinstance(raw, str):
                    continue
                for n in name_variants(raw):
                    ok, cs = usable(n)
                    if ok:
                        out.append((slug, n, cs))
    return out


def pattern_for(name):
    """Word-boundary match that also refuses a hyphen-joined qualifier.

    Class 7: tretinoin's legitimate alias "Retinoic acid" matched inside
    "13-cis-retinoic acid", which IS isotretinoin, a different drug with its own
    page. The alias is not wrong, the matcher was: a name preceded by a hyphen is
    part of a longer compound term and means something else. The same guard stops
    a page named "Aging" matching "anti-aging".
    """
    return r"(?<![-\w])" + re.escape(name) + r"\b"


def sentence_for(surface, name, cs=False):
    m = re.search(pattern_for(name), surface, 0 if cs else re.I)
    if not m:
        return ""
    lo = max(0, surface.rfind(".", 0, m.start()) + 1)
    hi = surface.find(".", m.end())
    hi = len(surface) if hi < 0 else hi + 1
    return " ".join(surface[lo:hi].split())[:300]


def gaps_for(path, targets):
    post = frontmatter.load(path)
    if post.get("status") != "published":
        return None, []
    raw = pathlib.Path(path).read_text()
    fm_slugs = frontmatter_slugs(raw)
    body = body_of(post)
    surface = match_surface(body)
    me = post.get("slug")
    found = []
    seen = set()
    for slug, name, cs in targets:
        if slug == me or slug in seen:
            continue
        if already_links(raw, slug, fm_slugs):
            continue
        if re.search(pattern_for(name), surface, 0 if cs else re.I):
            seen.add(slug)
            found.append((slug, name, sentence_for(surface, name, cs)))
    return post, found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hub", help="show each match in its sentence for one hub")
    ap.add_argument("--totals", action="store_true")
    ap.add_argument("--limit", type=int, default=12)
    a = ap.parse_args()

    targets = load_targets()
    files = []
    for d in HUB_DIRS:
        files += sorted(glob.glob(str(ROOT / "data" / d / "*.md")))

    if a.hub:
        hits = [f for f in files if pathlib.Path(f).stem == a.hub]
        if not hits:
            print(f"no hub page named '{a.hub}'")
            return 1
        post, found = gaps_for(hits[0], targets)
        print(f"{a.hub}: {len(found)} gap(s)  (read each in its sentence; class 5 is "
              f"not mechanically catchable)")
        for slug, name, sent in found:
            print(f"\n  {slug}  <- names \"{name}\"")
            print(f"    {sent}")
        return 0

    ranked, total, hubs_with = [], 0, 0
    for f in files:
        post, found = gaps_for(f, targets)
        if post is None:
            continue
        if found:
            hubs_with += 1
            total += len(found)
            ranked.append((len(found), pathlib.Path(f).stem))
    ranked.sort(reverse=True)
    if a.totals:
        print(f"{total} gaps across {hubs_with} hubs "
              f"({sum(1 for n, _ in ranked if n >= 3)} with three or more)")
        return 0
    print(f"{total} gaps across {hubs_with} hubs. Worst:")
    for n, slug in ranked[:a.limit]:
        print(f"  {n:3d}  {slug}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
