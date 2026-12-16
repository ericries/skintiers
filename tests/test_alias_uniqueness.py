"""An alias must identify ONE page, or `sk find` cannot resolve a name.

Every cron prompt tells the next tick to resolve a name with `sk find` instead
of guessing a slug. That only works if a name maps to one page. Nothing enforced
it until now: the alias pass of 2026-12-12 avoided creating four collisions only
because the applying script carried its own ad-hoc counter, and hub_link_gaps.py
has documented the defect as its false-positive class 8 since long before that.

The three dicts below are the state measured on 2026-12-15, not an endorsement.
They exist so this test FAILS on anything new while the existing cases are
triaged. Removing an entry when it is fixed is the point; adding one is a
decision that needs a reason in the commit message.
"""
import glob

import yaml

# Four distinct classes live in here, and only one is a simple mistake.
#
# (a) AUTHOR-YEAR STUDY ALIASES, inherently ambiguous: 'wang 2026' is three real
#     papers, 'zhang 2026' two, likewise draelos/kircik/queille-roussel/shah.
#     Picking a winner would be wrong; the fix is to stop using bare author-year
#     as an alias, which is a convention change, not a rename.
# (b) A TRADE NAME ON BOTH THE INGREDIENT AND ITS PRODUCT: jublia, mentax,
#     tinactin, 'lotrimin ultra', tripollar. Mechanically the same case fixed for
#     seven drugs on 2026-12-12, where the trade name belongs to the product.
#     Queued rather than done here, because each needs the generic re-verified
#     afterwards.
# (c) A TOPIC HUB AND A DEVICE SHARING A NAME OR A CLEARANCE NUMBER: 'nuface',
#     'dpl', 'rf microneedling', k141868, k232424, den150005. Defensible, since
#     the hub really does cover that clearance, but it still makes the query
#     ambiguous.
# (d) PAGES THAT LOOK LIKE DUPLICATES OF EACH OTHER, which is the serious one and
#     is NOT mine to resolve: see SHARED_NAMES.
SHARED_ALIASES = {
    'den150005': ['home-radiofrequency-skin-tightening', 'newa-skin-therapy-system'],
    'dpl': ['dpl', 'revive-light-therapy'],
    'draelos 2006': ['draelos-2006-cetaphil-cleanser-rosacea-skin-barrier', 'draelos-2006-niacinamide-2-facial-sebum-production'],
    'jublia': ['efinaconazole', 'jublia-efinaconazole-10-topical-solution'],
    'k141868': ['home-fractional-nonablative-laser', 'tria-fanp-age-defying-laser'],
    'k232424': ['currentbody-skin-rf', 'home-radiofrequency-skin-tightening'],
    'kircik 2025': ['kircik-2025-clindamycin-adapalene-benzoyl-peroxide-cab-gel-acne-by-age', 'kircik-2025-ruxolitinib-vs-triamcinolone-atopic-dermatitis-pmid-41037525'],
    'led technologies': ['dpl', 'revive-light-therapy'],
    'lotrimin ultra': ['butenafine', 'lotrimin-ultra-athletes-foot-cream', 'lotrimin-ultra-butenafine-1-cream'],
    'mentax': ['butenafine', 'mentax-butenafine-1-cream'],
    'microcurrent facial device': ['microcurrent-for-facial-skin', 'nuface-trinity-microcurrent-device'],
    'nuface': ['nuface', 'nuface-trinity-microcurrent-device'],
    'nuface trinity plus': ['nuface-trinity-microcurrent-device', 'nuface-trinity-plus-device'],
    'pdrn': ['pdrn', 'polydeoxyribonucleotide-pdrn'],
    'pmid 16766489': ['draelos-2006-niacinamide-2-facial-sebum-production', 'niacinamide-sebum-studies'],
    'polydeoxyribonucleotide': ['pdrn', 'polydeoxyribonucleotide-pdrn'],
    'queille roussel 2026': ['queille-roussel-2026-dermocosmetic-acne-split-face-rct', 'queille-roussel-2026-rapid-strong-and-visible-efficacy-of-a-dermocosme'],
    'radiofrequency microneedling': ['fractional-radiofrequency-microneedling', 'rf-microneedling-acne-scars'],
    'revive light therapy': ['revive-light-therapy', 'revive-light-therapy-wrinkle-and-acne-led-device'],
    'rf microneedling': ['fractional-radiofrequency-microneedling', 'microneedling', 'rf-microneedling-acne-scars'],
    'rfmn': ['fractional-radiofrequency-microneedling', 'rf-microneedling-acne-scars'],
    'shah 2026': ['shah-2026-a-randomized-controlled-trial-analyzing-the-likeability-usab', 'shah-2026-delayed-full-thickness-skin-grafting-after-skin-cancer-resec'],
    'tinactin': ['tinactin-antifungal-cream', 'tolnaftate'],
    'tria age-defying laser': ['home-fractional-nonablative-laser', 'tria-fanp-age-defying-laser'],
    'tria fanp': ['home-fractional-nonablative-laser', 'tria-fanp-age-defying-laser'],
    'tripollar': ['pollogen', 'pollogen-stop-u-tripollar'],
    'wang 2026': ['wang-2026-comprehensive-evaluation-of-body-lotion-in-alleviating-xeros', 'wang-2026-improved-skin-quality-with-a-novel-topical-body-serum-distal', 'wang-2026-ivarmacitinib-ointment-atopic-dermatitis-phase-iii-rct'],
    'zhang 2026': ['zhang-2026-comprehensive-evaluation-of-a-cream-with-advanced-soothing-', 'zhang-2026-pumecitinib-3-gel-atopic-dermatitis-phase-2b'],
}

# THESE THREE PAIRS EACH SHARE AN IDENTICAL `name:`, which is what a duplicate
# page looks like. Merging, renaming or deleting a published page is the user's
# call, so they are recorded and reported, not touched.
SHARED_NAMES = {
    'la roche-posay toleriane double repair face moisturizer': ['la-roche-posay-toleriane', 'la-roche-posay-toleriane-double-repair-face-moisturizer'],
    "paula's choice skin perfecting 2% bha liquid exfoliant": ['paulas-choice-skin-perfecting-2-bha', 'paulas-choice-skin-perfecting-2-bha-liquid-exfoliant'],
    "paula's choice skin perfecting 8% aha gel exfoliant": ['paulas-choice-skin-perfecting-8-aha-gel', 'paulas-choice-skin-perfecting-8-aha-gel-exfoliant'],
}

# An alias that is another page's NAME. The carcinoma pair is defensible: an
# umbrella page claiming the names of the two specific pages beneath it. The
# person case is not obviously defensible and is reported.
ALIAS_IS_ANOTHER_PAGE_NAME = {
    'basal cell carcinoma': ['basal-cell-carcinoma'],
    'squamous cell carcinoma': ['squamous-cell-carcinoma'],
}


def _owners():
    alias_owners, name_owners = {}, {}
    for f in glob.glob("data/*/*.md"):
        raw = open(f).read()
        if not raw.startswith("---"):
            continue
        try:
            d = yaml.safe_load(raw.split("---", 2)[1]) or {}
        except Exception:
            continue
        if d.get("status") != "published":
            continue
        slug = d.get("slug") or f.split("/")[-1][:-3]
        name = (d.get("name") or "").strip().lower()
        if name:
            name_owners.setdefault(name, set()).add(slug)
        for a in (d.get("aliases") or []):
            s = str(a).strip().lower()
            if s:
                alias_owners.setdefault(s, set()).add(slug)
    return alias_owners, name_owners


def test_no_new_alias_is_claimed_by_two_pages():
    alias_owners, _ = _owners()
    bad = {a: sorted(o) for a, o in alias_owners.items()
           if len(o) > 1 and sorted(o) != SHARED_ALIASES.get(a)}
    assert not bad, (
        "an alias must identify ONE page or `sk find` cannot resolve it:\n"
        + "\n".join(f"  {a!r} -> {o}" for a, o in sorted(bad.items()))
    )


def test_no_new_name_is_shared_by_two_pages():
    _, name_owners = _owners()
    bad = {n: sorted(o) for n, o in name_owners.items()
           if len(o) > 1 and sorted(o) != SHARED_NAMES.get(n)}
    assert not bad, (
        "two published pages share a name, which is what a duplicate looks like:\n"
        + "\n".join(f"  {n!r} -> {o}" for n, o in sorted(bad.items()))
    )


def test_no_new_alias_equals_another_pages_name():
    alias_owners, name_owners = _owners()
    bad = {}
    for a, owners in alias_owners.items():
        if a in name_owners and not (owners & name_owners[a]):
            if sorted(name_owners[a]) != ALIAS_IS_ANOTHER_PAGE_NAME.get(a):
                bad[a] = sorted(name_owners[a])
    assert not bad, (
        "an alias on one page is the NAME of another, so the query is ambiguous:\n"
        + "\n".join(f"  {a!r} is the name of {o}" for a, o in sorted(bad.items()))
    )


def test_recorded_collisions_still_exist():
    """Shrink the lists when a case is fixed; do not leave a stale entry."""
    alias_owners, name_owners = _owners()
    stale = [a for a, o in SHARED_ALIASES.items() if sorted(alias_owners.get(a, [])) != o]
    stale += [n for n, o in SHARED_NAMES.items() if sorted(name_owners.get(n, [])) != o]
    # This third dict was omitted when the test was written on 2026-12-15, so a fixed
    # entry would have rotted here unnoticed: exactly how the image allowlist went
    # stale. 'muneeb shah' was removed the same day the omission was found.
    for a, o in ALIAS_IS_ANOTHER_PAGE_NAME.items():
        owners = alias_owners.get(a, set())
        names = name_owners.get(a, set())
        if sorted(names) != o or not names or (owners & names) or not owners:
            stale.append(a)
    assert not stale, (
        "these recorded collisions no longer match reality, so remove them:\n"
        + "\n".join(f"  {s!r}" for s in stale)
    )
