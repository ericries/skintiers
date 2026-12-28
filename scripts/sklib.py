"""SkinTiers shared helpers. Pure, importable, test-first."""
import os
import pathlib

import frontmatter

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = pathlib.Path(os.environ.get("SK_DATA", ROOT / "data"))
OUTPUT_DIR = pathlib.Path(os.environ.get("SK_OUTPUT", ROOT / "_site"))
TEMPLATES_DIR = pathlib.Path(os.environ.get("SK_TEMPLATES", ROOT / "templates"))
STATIC_DIR = pathlib.Path(os.environ.get("SK_STATIC", ROOT / "static"))

ENTITY_TYPES = ("product", "ingredient", "condition", "goal")
# Gated profile types: they have their own research queues/crons but are drafted
# and human-signed-off rather than auto-published. Valid in frontmatter; they are
# cited roll-ups (a brand portfolio, a person's biography, a study writeup), not
# graded like products/ingredients, so they carry no Rubric/Evidence structure.
GATED_TYPES = ("brand", "person", "study", "list")
PROFILE_TYPES = ENTITY_TYPES + GATED_TYPES
# `list` is a curated collection that cross-references products/ingredients. Its
# `kind` says what shape it is: a best-of ranking or a step-by-step routine.
VALID_LIST_KIND = ("best-of", "routine")


def load_profiles(data_dir):
    data_dir = pathlib.Path(data_dir)
    posts = []
    for md in sorted(data_dir.glob("*/*.md")):
        posts.append(frontmatter.load(md))
    return posts


def filter_published(posts):
    return [p for p in posts if p.get("status") == "published"]


def audit_stuck(data_dir, tracked_files, review_log):
    """Surface work that got drafted but never reached the live site.

    The failure mode this catches: a page is drafted and critic-cleared inside a
    workflow, but the publish tail (flip status -> published, commit, push) is a
    separate manual step that a context-switch can drop. The page then sits
    invisibly in the working tree. Three categories, each a distinct leak:

      untracked        - a data/*/*.md file git is not tracking: drafted, never
                         committed. Would vanish on a clean checkout.
      stuck_publish    - status==draft but the review-log verdict is 'publish'.
                         Under ship-live this is a bug: the critic said ship it,
                         nothing shipped it.
      unreviewed_draft - status==draft with no publish verdict yet: legitimately
                         in flight, listed so it is never simply forgotten.

    `tracked_files` is a set of absolute paths git tracks under data/; `review_log`
    is the parsed data/review-log.yaml (slug -> {verdict, ...}). Both are passed in
    so this stays a pure function the tests can drive without git or disk state.
    """
    data_dir = pathlib.Path(data_dir)
    review_log = review_log or {}
    untracked, stuck_publish, unreviewed_draft = [], [], []
    for md in sorted(data_dir.glob("*/*.md")):
        post = frontmatter.load(md)
        slug = post.get("slug") or md.stem
        status = post.get("status")
        verdict = (review_log.get(slug) or {}).get("verdict")
        if str(md.resolve()) not in tracked_files:
            untracked.append((slug, status))
        if status == "draft" and verdict == "publish":
            stuck_publish.append((slug, verdict))
        elif status == "draft":
            # any draft not yet cleared to publish (no verdict, or revise/sign-off)
            unreviewed_draft.append((slug, verdict or "unreviewed"))
    return {
        "untracked": untracked,
        "stuck_publish": stuck_publish,
        "unreviewed_draft": unreviewed_draft,
    }


def _type_rank(typ):
    try:
        return ENTITY_TYPES.index(typ)
    except ValueError:
        return len(ENTITY_TYPES)


def build_tag_index(posts):
    """Map each tag slug -> [posts declaring it], ordered by (type, name).

    A profile declares tags via a `tags:` frontmatter list. Profiles with no
    `tags` contribute nothing. Type order follows ENTITY_TYPES.
    """
    index = {}
    for post in posts:
        for tag in post.get("tags") or []:
            index.setdefault(tag, []).append(post)
    for tag, tagged in index.items():
        tagged.sort(key=lambda p: (_type_rank(p.get("type")), p.get("name") or ""))
    return index


def find_profile(data_dir, slug):
    for md in pathlib.Path(data_dir).glob("*/*.md"):
        if md.stem == slug:
            return md
    return None


import re

REQUIRED_FIELDS = ("name", "slug", "type", "status", "updated")
VALID_STATUS = ("stub", "draft", "published")
# `assurance` is an OPTIONAL, separate axis from `status` (publish state): it
# records how much scrutiny the page's content has had, shown as a reader-facing
# badge. stub = placeholder; sonnet = auto-drafted + lint/verify/style/voice
# clean, single pass; opus = independently critic-verified (sources re-fetched,
# quotes/stats checked); reviewed = human sign-off. Backfilled from review-log.
VALID_ASSURANCE = ("stub", "sonnet", "opus", "reviewed")
# Page types whose fill workflow runs an independent Opus profile-reviewer critic
# (sources re-fetched, quotes/stats checked) because they make health/efficacy
# claims. ONLY these may carry assurance: opus. Person/brand/list pages are lean
# discovery aids / curatorial with no critic, so their self-check stays 'sonnet'.
# Shared by cmd_publish (which stamps it) and check_profile (which lints it) so
# the two can never disagree.
CRITIC_TYPES = ("product", "ingredient", "study", "condition", "goal")

_REF_RE = re.compile(r"\[\^([^\]]+)\](?!:)")
_DEF_RE = re.compile(r"^\[\^([^\]]+)\]:", re.MULTILINE)


def check_profile(metadata, content):
    errors, warnings = [], []
    for field in REQUIRED_FIELDS:
        if not metadata.get(field):
            errors.append(f"missing frontmatter field: {field}")
    if metadata.get("type") and metadata["type"] not in PROFILE_TYPES:
        errors.append(f"invalid type: {metadata['type']} (must be one of {PROFILE_TYPES})")
    if metadata.get("status") and metadata["status"] not in VALID_STATUS:
        errors.append(f"invalid status: {metadata['status']}")
    if metadata.get("assurance") and metadata["assurance"] not in VALID_ASSURANCE:
        errors.append(f"invalid assurance: {metadata['assurance']} (must be one of {VALID_ASSURANCE})")
    if metadata.get("assurance") == "opus" and metadata.get("type") not in CRITIC_TYPES:
        errors.append(
            f"assurance: opus is only valid for critic-backed types {CRITIC_TYPES}; "
            f"a '{metadata.get('type')}' page has no Opus critic (use 'sonnet')"
        )
    # A card whose creator_slug is empty or null is NOT a cosmetic defect: build.py
    # groups cards onto creator feeds by that slug, so the card renders on its page
    # and silently vanishes from the creator's feed. Four such cards sat in the tree
    # until 2026-12-09, all four naming creators who were on the roster all along.
    for i, card in enumerate(metadata.get("videos") or []):
        if not isinstance(card, dict):
            errors.append(f"videos[{i}] is not a card mapping")
            continue
        if not card.get("creator_slug"):
            who = card.get("creator") or "unknown creator"
            errors.append(
                f"videos[{i}] ({who}) has an empty creator_slug, so the card cannot "
                f"be grouped onto that creator's feed and disappears from it"
            )

    if metadata.get("type") == "list":
        kind = metadata.get("kind")
        if not kind:
            errors.append("list requires a 'kind' field (one of {})".format(VALID_LIST_KIND))
        elif kind not in VALID_LIST_KIND:
            errors.append(f"invalid kind: {kind} (must be one of {VALID_LIST_KIND})")

    refs = set(_REF_RE.findall(content))
    defs = _DEF_RE.findall(content)
    seen = set()
    for d in defs:
        if d in seen:
            errors.append(f"duplicate footnote definition: [^{d}]")
        seen.add(d)
    for r in sorted(refs):
        if r not in seen:
            errors.append(f"footnote [^{r}] referenced but never defined")
    for d in sorted(seen):
        if d not in refs:
            warnings.append(f"footnote [^{d}] defined but never referenced")

    # Structural requirements. Stubs are placeholder pages and stay exempt.
    if metadata.get("status") != "stub":
        if not _has_section(content, "Sources"):
            errors.append("missing required section: Sources")
        # Products carry grades in frontmatter now; the old "## The Rubric"
        # body heading is still accepted for back-compat. A product must have
        # one or the other.
        if metadata.get("type") == "product":
            grades = metadata.get("grades")
            has_grades = isinstance(grades, list) and len(grades) > 0
            if not has_grades and not _has_section(content, "The Rubric"):
                errors.append(
                    "product requires a non-empty 'grades:' frontmatter list "
                    "or a '## The Rubric' section"
                )
    return errors, warnings


# Per-type required body sections (the summary-first + how-to-know standards).
# Kept SEPARATE from check_profile so it does not perturb the core lint contract;
# cmd_lint appends these warnings. Advisory (WARNING): pre-standard pages predate
# these requirements, so it must not break the build. Stubs are exempt.
REQUIRED_SECTIONS = {
    "product": ("Summary", "'## Summary' (summary-first standard)"),
    "condition": ("How to know you have this", "'How to know you have this' (condition-page opener)"),
}


def check_required_sections(metadata, content):
    """Warn if a page of a given type lacks its required body section."""
    if metadata.get("status") == "stub":
        return []
    req = REQUIRED_SECTIONS.get(metadata.get("type"))
    if not req:
        return []
    heading, label = req
    if _has_section(content, heading):
        return []
    return [f"missing required section: {label}"]


_SOURCES_HEADING_RE = re.compile(r"^##\s+sources\s*$", re.IGNORECASE | re.MULTILINE)
_URL_RE = re.compile(r"https?://\S+")


def _sources_block(content):
    """Return the text of the ## Sources section (footnote defs), or ""."""
    m = _SOURCES_HEADING_RE.search(content)
    if not m:
        return ""
    rest = content[m.end():]
    nxt = re.search(r"^##\s+", rest, re.MULTILINE)
    return rest[: nxt.start()] if nxt else rest


def _source_defs(content):
    """Return the raw text of each footnote definition line in ## Sources."""
    return [ln for ln in _sources_block(content).splitlines() if _DEF_RE.match(ln)]


def extract_source_urls(content):
    """Every URL found in ## Sources footnote definition lines."""
    urls = []
    for line in _source_defs(content):
        m = _URL_RE.search(line)
        if m:
            urls.append(m.group(0))
    return urls


_PRIMARY_DOMAINS = (
    "pubmed.ncbi.nlm.nih.gov", "pmc.ncbi.nlm.nih.gov", "ncbi.nlm.nih.gov",
    "cochrane.org", "cochranelibrary.com", "clinicaltrials.gov", ".fda.gov",
    "dailymed.nlm.nih.gov", "jamanetwork.com", "thelancet.com", "nature.com",
    "nejm.org", "bmj.com", "sciencedirect.com", "onlinelibrary.wiley.com",
    "karger.com", "dpcj.org", "jaad.org", "ema.europa.eu", "bfr.bund.de",
    "who.int", "medicaljournals.se",
    # Official US government publishers of federal law/regulation (primary,
    # same class as .fda.gov): the eCFR/CFR and the Federal Register.
    "govinfo.gov", "ecfr.gov", "federalregister.gov",
    # US Securities and Exchange Commission (EDGAR filings, full-text search):
    # a federal regulator/registry, the primary record for corporate facts
    # (ownership, M&A, filings) that brand/company pages rely on.
    ".sec.gov",
    # US National Plan and Provider Enumeration System (CMS/HHS): the
    # authoritative federal registry for clinician identity, license, and
    # specialty, the primary record person pages rely on for credentials.
    "npiregistry.cms.hhs.gov", ".cms.hhs.gov",
)
_AGGREGATOR_DOMAINS = (
    "ewg.org", "incidecoder.com", "wikipedia.org", "reddit.com", "healthline.com",
    "webmd.com", "byrdie.com", "realself.com", "medium.com", "blogspot.",
    "amazon.", "sephora.", "ulta.",
)


def classify_domain(url):
    """Classify a URL as 'primary', 'aggregator', or 'unknown' (case-insensitive)."""
    u = url.lower()
    if any(d in u for d in _AGGREGATOR_DOMAINS):
        return "aggregator"
    if any(d in u for d in _PRIMARY_DOMAINS):
        return "primary"
    return "unknown"


_REQUIRED_SECTIONS = ("The Rubric", "The Evidence", "Sources")
_QUARANTINE_SECTIONS = ("Manufacturer Claims", "Common Marketing Claims")
_STAT_RE = re.compile(r"\d+(\.\d+)?\s*%|\bn\s*=\s*\d+|95%\s*C[rI]|\bP\s*[<=]\s*\.?\d")
# Uncited-statistic check fires only under evidence-bearing section headings.
_EVIDENCE_SECTION_KEYWORDS = ("rubric", "evidence", "what we actually know")


def _has_section(content, name):
    name = name.lower()
    for line in content.splitlines():
        if line.startswith("## ") and name in line.lower():
            return True
    return False


_CACHE_REF_RE = re.compile(r"research-cache/[\w/.-]+\.md")


def missing_cache_refs(content, root=None):
    """Cache entries a page cites that are not actually in the cache.

    "cached verbatim at research-cache/web/<hash>.md" is the most
    verifiable-looking sentence a page can carry, and nothing checked it. Two
    published product pages were each citing a path that matched no file on disk
    and no url on their own page (2026-11-27). The key is sha1(url)[:16], so a
    citation that is not the key of any source on the page was never a capture
    of it.
    """
    base = pathlib.Path(root) if root is not None else pathlib.Path(".")
    out = []
    for ref in dict.fromkeys(_CACHE_REF_RE.findall(content or "")):
        if not (base / ref).exists():
            out.append(ref)
    return out


def verify_profile(metadata, content):
    """Deterministic, offline source-quality / structure / uncited-stat checks."""
    errors, warnings = [], []

    # Source quality (D1) — runs for stubs and non-stubs alike.
    for line in _source_defs(content):
        n = _DEF_RE.match(line).group(1)
        m = _URL_RE.search(line)
        if not m:
            errors.append(f"source [^{n}] has no URL")
            continue
        url = m.group(0)
        kind = classify_domain(url)
        if kind == "aggregator":
            errors.append(f"aggregator/marketing source cited as evidence: {url}")
        elif kind == "unknown":
            warnings.append(f"source domain not on primary allowlist (verify manually): {url}")

    # Source quality, part 2: URLs attributed in PROSE inside ## Sources.
    # _source_defs sees only footnote-definition lines, so a page that named a
    # retailer in a running sentence bypassed classification entirely and exited
    # clean (found 2026-11-27). These WARN and never error: a footnote is a
    # citation, whereas prose attribution does sanctioned work here, above all
    # naming incidecoder as where an INCI was decoded.
    _footnoted = set(extract_source_urls(content))
    for url in dict.fromkeys(_URL_RE.findall(_sources_block(content))):
        if url in _footnoted:
            continue
        kind = classify_domain(url)
        if kind == "aggregator":
            warnings.append(
                f"aggregator attributed in prose, not usable as evidence: {url}"
            )
        elif kind == "unknown":
            warnings.append(
                f"prose source domain not on primary allowlist (verify manually): {url}"
            )

    # A Sources block that names its sources in words and links none of them
    # cannot be re-fetched, cached or re-verified by anyone later. Scoped to the
    # claim-bearing types: a list's Sources legitimately carries no URL, because
    # each claim is sourced on the page the list is curating.
    if metadata.get("type") in ("product", "ingredient", "study"):
        _block = _sources_block(content)
        if _block.strip() and not _URL_RE.findall(_block):
            warnings.append(
                "## Sources names its sources but gives no citable url, so "
                "nothing on this page can be re-verified"
            )

    for _ref in missing_cache_refs(content):
        warnings.append(
            f"cites a source cache entry that is not in the cache: {_ref}"
        )

    if metadata.get("status") == "stub":
        return errors, warnings

    # Required sections (D5). Product/ingredient carry the full rubric structure;
    # condition/goal profiles are kept lenient (finalized in content) — Sources is
    # the only hard requirement, with a warning when Evidence is absent.
    if metadata.get("type") in ("condition", "goal"):
        if not _has_section(content, "Sources"):
            errors.append("missing required section: Sources")
        if not _has_section(content, "The Evidence"):
            warnings.append("missing recommended section: The Evidence")
    elif metadata.get("type") in GATED_TYPES:
        # Brand/person/study pages are cited roll-ups, not graded dossiers: the
        # only hard structural requirement is Sources. No Rubric/Evidence, and no
        # quarantine warning (a brand page handles positioning claims in prose).
        if not _has_section(content, "Sources"):
            errors.append("missing required section: Sources")
    else:
        required = _REQUIRED_SECTIONS
        # Products now carry the rubric in `grades:` frontmatter; when present,
        # the "## The Rubric" body section is no longer required (matches
        # check_profile). Ingredients still require it.
        if metadata.get("type") == "product" and metadata.get("grades"):
            required = tuple(s for s in _REQUIRED_SECTIONS if s != "The Rubric")
        for name in required:
            if not _has_section(content, name):
                errors.append(f"missing required section: {name}")
        if not any(_has_section(content, q) for q in _QUARANTINE_SECTIONS):
            warnings.append("no quarantined marketing-claims section")

    # Uncited statistics (D1/D2) — only in evidence-bearing sections, outside ## Sources.
    body = content
    m = _SOURCES_HEADING_RE.search(body)
    if m:
        body = body[: m.start()]
    current_section = ""
    for para in re.split(r"\n\s*\n", body):
        if not para.strip():
            continue
        # Track the nearest preceding ## / ### heading (may appear in this block).
        for line in para.splitlines():
            if line.startswith("## ") or line.startswith("### "):
                current_section = line
        section_lc = current_section.lower()
        if not any(k in section_lc for k in _EVIDENCE_SECTION_KEYWORDS):
            continue
        if _STAT_RE.search(para) and not _REF_RE.search(para):
            snippet = " ".join(para.split())[:60]
            warnings.append(f"uncited statistic in paragraph: '{snippet}...'")

    return errors, warnings


# --- Anti-AI-ese style linter (advisory) ---------------------------------
# Enforces docs/anti-ai-ese.md. All checks are warnings only. Keep this list
# extendable: add phrases here and they are picked up automatically.
AI_ESE_TERMS = (
    "delve", "tapestry", "testament to", "underscore", "underscores",
    "underscoring", "boasts", "meticulous", "meticulously", "pivotal",
    "showcase", "showcases", "showcasing", "plays a crucial role",
    "plays a vital role", "plays a key role", "plays a pivotal role",
    "plays a significant role", "stands as", "serves as a testament",
    "it is worth noting", "it's worth noting", "it is important to note",
    "in the realm of", "ever-evolving", "game-changer", "game changer",
    "seamless", "leverage", "harness", "unlock", "elevate", "myriad",
    "plethora", "cutting-edge", "state-of-the-art", "rich tapestry",
    "vibrant", "renowned", "nestled", "in the heart of",
    "at the end of the day", "in conclusion", "when it comes to",
    "not just", "it's not just", "not only ... but",
)

_CURLY_QUOTES = ("‘", "’", "“", "”")  # ‘ ’ “ ”
_EM_DASH = "—"  # —
_EN_DASH = "–"  # –


def _term_pattern(term):
    """Word-boundary-ish regex for an AI-ese term.

    Multi-word terms allow flexible whitespace; the special "not only ... but"
    entry matches "not only <anything> but". Hyphenated terms are matched
    literally. Boundaries use \\b where the term edges are word chars.
    """
    if term == "not only ... but":
        return re.compile(r"\bnot only\b.*?\bbut\b", re.IGNORECASE | re.DOTALL)
    parts = [re.escape(w) for w in term.split()]
    core = r"\s+".join(parts)
    left = r"\b" if term[:1].isalnum() else ""
    right = r"\b" if term[-1:].isalnum() else ""
    return re.compile(left + core + right, re.IGNORECASE)


_AI_ESE_PATTERNS = [(t, _term_pattern(t)) for t in AI_ESE_TERMS]


def _style_body(content):
    """The text to lint: everything before the ## Sources heading."""
    m = _SOURCES_HEADING_RE.search(content)
    return content[: m.start()] if m else content


# --- House-voice violations (docs/writing-guide.md, docs/anti-ai-ese.md) ---
# Deterministic guardrail for the voice rules a critic used to catch by hand:
# site self-reference, defensive meta-commentary, and process/roadmap language.
# Advisory (WARNING), surfaced through check_style so `sk style` catches them.
# Patterns are deliberately specific to avoid false positives (e.g. the
# substantive phrase "not a finding of harm" must NOT match).
_VOICE_PATTERNS = [
    (re.compile(r"SkinTiers"),
     "site self-reference by name (never name the site on a content page)"),
    (re.compile(r"This page grades", re.I),
     "defensive meta-commentary ('This page grades ...')"),
    (re.compile(r"What follows is", re.I),
     "defensive meta-commentary ('What follows is ...')"),
    (re.compile(r"not (?:our|a) verdict", re.I),
     "defensive meta-commentary ('not a/our verdict')"),
    (re.compile(r"not a finding(?! of harm)", re.I),
     "defensive meta-commentary ('not a finding')"),
    (re.compile(r"matching INCI is not proof", re.I),
     "defensive meta-commentary ('a matching INCI is not proof')"),
    (re.compile(r"\bqueued\b", re.I),
     "process/roadmap language ('queued')"),
    (re.compile(r"a later phase", re.I),
     "process/roadmap language ('a later phase')"),
    (re.compile(r"not yet on the site", re.I),
     "process/roadmap language ('not yet on the site')"),
    (re.compile(r"coming soon", re.I),
     "process/roadmap language ('coming soon')"),
    (re.compile(r"first\b.{0,40}\bon the site", re.I),
     "self-referential meta ('first ... on the site')"),
    (re.compile(r"in-house", re.I),
     "process meta ('in-house' / 'assembled in-house')"),
    # A universal claim about the whole literature is unverifiable, and we have
    # been wrong: clascoterone.md said "no head-to-head trial exists" while Trifu
    # 2011 (PMID 21428978) compared it with tretinoin 0.05% under the molecule's
    # older name. Only the unambiguous existence form is flagged; scoped phrasing
    # ("no trial cited here", "no published trial of this cream") stays clean.
    (re.compile(r"\bno\b[^.]{0,60}?\b(?:trial|study|studies|evidence)s?\s+(?:exists?|exist)\b", re.I),
     "absolute absence-of-evidence claim ('no trial exists'); scope it to what was "
     "checked, e.g. 'no trial cited here' or 'no published trial of this product', "
     "since an older name or an unindexed journal can hide one"),
]



# The category-wide cousin of the absence rule. "No published trial has tested this
# exact cream" is checkable: one product, one literature search. "No cosmetic azelaic
# acid PRODUCT has been tested in its own clinical trial" quantifies over an entire
# market and cannot be verified; the azelaic best-of list asserted exactly that.
# Scoped versions ("no product HERE", "no product IN THIS TIER") are fine, so the
# scope test is done per sentence in Python: a negative lookahead with a variable
# lazy prefix backtracks into always succeeding, which silently disabled the rule.
_CATEGORY_ABSENCE = re.compile(
    r"\bno\b[^.]{0,40}?\b(?:product|products|cosmetic|cosmetics|formulation|"
    r"formulations|brand|brands)\b[^.]{0,40}?(?:has|have)\b[^.]{0,30}?"
    r"(?:been tested|its own)\b[^.]{0,25}?(?:trial|study)", re.I)
_ABSENCE_SCOPED = re.compile(
    r"\b(here|in this|on this|ranked|listed|below|above|in the evidence reviewed|"
    r"identified)\b", re.I)


def check_category_absence(content):
    """One WARNING if any sentence makes an unscoped category-wide absence claim."""
    body = _style_body(content)
    for sentence in re.split(r"(?<=[.!?])\s+", body):
        if _CATEGORY_ABSENCE.search(sentence) and not _ABSENCE_SCOPED.search(sentence):
            return ["category-wide absence claim ('no cosmetic X product has been "
                    "tested'); this quantifies over a whole market and cannot be "
                    "verified. Scope it to the search actually done, e.g. 'none of "
                    "the products ranked here has a trial of its own' or 'no such "
                    "trial was identified in the evidence reviewed'"]
    return []


def check_voice(content):
    """Advisory house-voice warnings for a markdown body (excludes ## Sources).

    Returns one WARNING string per distinct violated pattern. Catches the class
    of voice violations (self-reference, defensive meta, process language) that
    previously depended on a critic or a manual grep.
    """
    body = _style_body(content)
    warnings = []
    for pat, msg in _VOICE_PATTERNS:
        if pat.search(body):
            warnings.append(msg)
    warnings += check_category_absence(content)
    return warnings


def check_style(content):
    """Advisory anti-AI-ese + house-voice warnings for a markdown body.

    Excludes the ## Sources section (citation text/URLs are not flagged).
    Returns a list of WARNING strings, one per distinct hit (repeated hits of
    the same term are de-duped into a single line).
    """
    body = _style_body(content)
    warnings = []

    if _EM_DASH in body:
        warnings.append(
            "em dash (—) is AI-ese; use a period/comma/colon/parentheses"
        )
    if _EN_DASH in body:
        warnings.append(
            "en dash (–) is AI-ese; use a period/comma/colon/parentheses"
        )
    if any(q in body for q in _CURLY_QUOTES):
        warnings.append("curly quote; use ASCII")

    for term, pat in _AI_ESE_PATTERNS:
        if pat.search(body):
            warnings.append(f"AI-ese phrase: '{term}'")

    warnings.extend(check_voice(content))
    return warnings


import markdown as _markdown

_XREF_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")


def render_markdown(text):
    # `toc` gives every heading a slug `id` (e.g. "## The Evidence" -> id
    # "the-evidence") so in-page summary links like [phrase](#the-evidence) resolve.
    return _markdown.markdown(text, extensions=["tables", "footnotes", "smarty", "toc"])


def linkify_xrefs(text, published_slugs, slug_to_name):
    def repl(m):
        slug = m.group(1).strip()
        label = (m.group(2) or slug_to_name.get(slug, slug)).strip()
        if slug in published_slugs:
            return f"[{label}]({slug}.html)"
        return label
    return _XREF_RE.sub(repl, text)


def known_slugs(data_dir=None):
    """Every declared slug across all pages (published, draft, or stub). Used to
    tell an unresolved xref (a real broken link) from a resolved one."""
    import frontmatter
    data_dir = pathlib.Path(data_dir or DATA_DIR)
    slugs = set()
    for md in data_dir.glob("*/*.md"):
        try:
            s = frontmatter.load(md).metadata.get("slug")
        except Exception:
            s = None
        if s:
            slugs.add(s)
    return slugs


def check_xrefs(content, known):
    """Warn on a bare [[slug]] xref (no |display alias) whose target is not a real
    page slug: at build time an unresolved xref renders as its raw target text, so a
    hyphenated slug like [[sebaceous-glands]] shows as literal 'sebaceous-glands' to
    the reader (the iscotrizinol-on-Relief-Sun bug). An unresolved [[slug|alias]] is
    fine (it renders the alias), so only the alias-less form is flagged. Fix by
    creating the page, adding a |display alias, or correcting a mistyped slug."""
    warnings = []
    seen = set()
    for m in _XREF_RE.finditer(content):
        target = m.group(1).split("#")[0].strip()
        alias = m.group(2)
        if alias is not None or not target or target in known or target in seen:
            continue
        seen.add(target)
        # A single lowercase word renders acceptably as that word; a hyphenated or
        # spaced target renders as broken-looking raw slug text. Flag the latter.
        if "-" in target or " " in target:
            warnings.append(
                f"unresolved xref [[{target}]] renders as raw slug text "
                f"(create the page, add a |display alias, or fix the slug)")
    return warnings


import datetime as _datetime


# --- Cross-page consistency (Phase C) ------------------------------------
# Catches the class of bug that recurs and that a single-page lint can't see: a
# product mis-tagged relative to its own name, a key_active/tier-list slug that
# points at no published page (a 404 or raw-render), or an images: file that was
# renamed/untracked. All source-level, so they run in `sk lint` AND in CI (a test
# that scans the whole tree and fails the build), enforcing consistency by default.

# Product names that unambiguously imply one specific active. A product NAMED after
# one of these should carry it in key_actives; the value is the ingredient slug.
# Deliberately excludes ambiguous families (a "Vitamin C serum" may use any of
# several C forms; a "retinoid" may be retinol/retinal/an ester) to avoid false
# positives. Order matters: longer phrases first so "hyaluronic acid" wins over "acid".
NAME_ACTIVE_MAP = [
    ("hyaluronic acid", "hyaluronic-acid"),
    ("salicylic acid", "salicylic-acid"),
    ("glycolic acid", "glycolic-acid"),
    ("mandelic acid", "mandelic-acid"),
    ("lactic acid", "lactic-acid"),
    ("azelaic acid", "azelaic-acid"),
    ("ferulic acid", "ferulic-acid"),
    ("tranexamic acid", "tranexamic-acid"),
    ("gluconolactone", "gluconolactone-pha"),
    ("lactobionic acid", "lactobionic-acid"),
    ("niacinamide", "niacinamide"),
    ("benzoyl peroxide", "benzoyl-peroxide"),
    ("adapalene", "adapalene"),
    ("tretinoin", "tretinoin"),
    ("tazarotene", "tazarotene"),
    ("clascoterone", "clascoterone"),
    ("cysteamine", "cysteamine"),
    ("hydroquinone", "hydroquinone"),
    ("panthenol", "panthenol"),
    ("colloidal oatmeal", "colloidal-oatmeal"),
]


def published_indexes(data_dir=None):
    """Return (published_slugs, published_by_type, slug_to_name) over PUBLISHED pages
    only. Used by the consistency checks so a reference to a draft/stub/missing page
    is treated as broken (it would 404 or render raw for a reader)."""
    data_dir = pathlib.Path(data_dir or DATA_DIR)
    slugs, by_type, names = set(), {}, {}
    for p in filter_published(load_profiles(data_dir)):
        s = p.metadata.get("slug")
        if not s:
            continue
        slugs.add(s)
        by_type.setdefault(p.metadata.get("type"), set()).add(s)
        names[s] = p.metadata.get("name") or s
    return slugs, by_type, names


def check_key_actives(metadata, published_ingredient_slugs):
    """ERROR-level: every key_actives slug must be a PUBLISHED ingredient page. Catches
    a rename/typo (a key_active pointing at a draft or non-existent ingredient), which
    otherwise silently mis-derives the evidence box and drops the product from concern
    feeds."""
    errors = []
    for slug in metadata.get("key_actives") or []:
        slug = str(slug).strip()
        if slug and slug not in published_ingredient_slugs:
            errors.append(
                f"key_active '{slug}' is not a published ingredient page "
                f"(rename/typo, or the ingredient page is still a draft/stub)")
    return errors


def check_name_actives(metadata, published_ingredient_slugs):
    """If the product NAME names an unambiguous active (NAME_ACTIVE_MAP) whose page is
    published, that slug should be in key_actives. Returns (errors, warnings):
      - ERROR (a SUBSTITUTION): the named active is missing AND a DIFFERENT mapped
        active is present instead - the-ordinary-lactic bug (named 'Lactic Acid', but
        key_actives listed glycolic-acid). Near-zero false positive, so build-blocking.
      - WARN (plain absence): the named active is missing with no substitution - it may
        legitimately be a secondary ingredient (a sunscreen 'with niacinamide'), so
        surfaced for review rather than failing the build."""
    if metadata.get("type") != "product":
        return [], []
    name = (metadata.get("name") or "").lower()
    have = {str(s).strip() for s in (metadata.get("key_actives") or [])}
    map_slugs = {slug for _, slug in NAME_ACTIVE_MAP}
    named = {slug for term, slug in NAME_ACTIVE_MAP
             if term in name and slug in published_ingredient_slugs}
    missing = named - have
    if not missing:
        return [], []
    substituted = sorted(s for s in have if s in map_slugs and s not in named)
    errors, warnings = [], []
    for slug in sorted(missing):
        if substituted:
            errors.append(
                f"name implies active '{slug}' but key_actives lists {substituted} "
                f"instead and omits it (mis-tag, the-ordinary-lactic-acid class of bug)")
        else:
            warnings.append(
                f"name says '{slug}' but key_actives is missing it "
                f"(confirm it is not just a secondary ingredient)")
    return errors, warnings


def check_images_exist(metadata, static_dir=None):
    """ERROR-level: every images: entry must resolve to a real self-hosted file under
    static/images/. Catches a renamed/untracked image that would 404 for readers (the
    scoped-git-add glob-miss bug)."""
    static_dir = pathlib.Path(static_dir or STATIC_DIR)
    errors = []
    for entry in metadata.get("images") or []:
        f = entry.get("file") if isinstance(entry, dict) else entry
        if not f:
            continue
        f = str(f)
        if f.startswith("http"):
            continue  # a full URL is used as-is, nothing to self-host
        if not (static_dir / "images" / f).exists():
            errors.append(f"images: references missing file 'static/images/{f}'")
    return errors


_INGREDIENT_TIERS = ("best", "good", "mid", "weak")


def check_tier_enum(metadata):
    """ERROR-level: an ingredient's top-level `tier:` must be best/good/mid/weak.

    build.py's _TIER_ALIASES folds top/strong/moderate/minimal onto the real four,
    so an off-enum value renders correctly and hides. Anything NOT in that alias
    table resolves to None instead, which silently drops the ingredient out of the
    routine builder's evidence grouping. Both failures are invisible on the page,
    which is why this is checked here and not left to the eye."""
    if (metadata.get("type") or "") != "ingredient":
        return []                      # lists/hubs grade rungs in their own words
    if "tier" not in metadata or metadata.get("tier") is None:
        return []                      # unrated is legitimate; a wrong value is not
    tier = str(metadata.get("tier")).strip()
    if tier in _INGREDIENT_TIERS:
        return []
    return [f"tier: {metadata.get('tier')!r} is not one of "
            f"{'/'.join(_INGREDIENT_TIERS)} (it must match the page's own rubric; "
            f"build.py may alias it so the page still looks right)"]


def check_tier_list_slugs(metadata, published_slugs):
    """ERROR-level: every tier_list item slug must be a PUBLISHED page. A ladder or
    best-of that lists a draft/typo/unprofiled slug renders a dead link (404) or, for
    a ladder rung, raw text - the class the render-smoke test misses because it is a
    link target, not a bare [[xref]]."""
    tl = metadata.get("tier_list") or {}
    errors = []
    for raw in tl.get("items") or []:
        slug = (raw.get("slug") if isinstance(raw, dict) else str(raw)).strip()
        if slug and slug not in published_slugs:
            errors.append(
                f"tier_list item '{slug}' is not a published page "
                f"(renders a dead link / raw text; profile it or fix the slug)")
    return errors


# --- Cross-page grade-consistency (WARNING only, Phase C) -------------------------
#
# A product's `grades:` entry is use-specific ("For melasma...", "Facial redness /
# papulopustular rosacea"); the ingredient page's own "## The Rubric" grades the
# active generally, use-case by use-case, in bolded "Effect size: ..." prose (there
# is no structured `grades:` list on ingredient pages). Divergence between the two is
# usually LEGITIMATE - a product may use a lower concentration than the ingredient
# page's studied dose (see the azelaic-acid-10%-vs-FINACEA-15% case this check finds
# below) - so this is advisory only and must never fail the build.
#
# Vocabulary: both sides draw their effect-size adjective from the same five-word
# scale used across every product `effect:` field: none < minimal < modest < notable
# < strong. RULE (deliberately narrow, to keep false positives near zero): only warn
# when one side is HIGH (notable/strong) and the other is LOW (none/minimal) for the
# SAME use-case - a directional flip, the Mela B3/Melasyl and Cyspera class of bug.
# "modest", any hedged/free-text phrasing outside the five-word vocabulary (e.g. "not
# established in humans", "unresolved for skin"), and any grade with no topical
# keyword overlap with an ingredient-page heading are all left silent.
_EFFECT_VOCAB = {"none", "minimal", "modest", "notable", "strong"}
_EFFECT_LOW = {"none", "minimal"}
_EFFECT_HIGH = {"notable", "strong"}

# Generic words that appear in nearly every use/heading on this site and would
# otherwise cause an off-topic keyword "match" (e.g. "Barrier support..." matching
# "...cosmetic-to-barrier" on an unrelated hydration heading). Excluded from the
# topic-overlap check below; kept short and reviewed for precision, not recall.
_GRADE_TOPIC_STOPWORDS = {
    "topical", "cosmetic", "health", "mechanism", "mechanistic", "support",
    "claims", "general", "active", "actives", "class", "combination", "product",
    "products", "treatment", "treatments", "evidence", "formula", "marketed",
    "positioning", "adjunct", "preliminary", "safety", "facial", "using", "skin",
    "daily", "serum", "cream", "gentle", "other", "concentration",
    "concentrations", "level", "levels", "appearance", "contribution",
    "topically", "controlled", "claim", "disease", "moderate", "mild", "severe",
    "only", "tested", "specific", "overall", "barrier",
}
_RUBRIC_SECTION_RE = re.compile(r"\n## The Rubric\b(.*?)(?:\n## |\Z)", re.DOTALL)
_RUBRIC_HEADING_RE = re.compile(r"^\*\*([^*]+)\*\*$")
_RUBRIC_EFFECT_RE = re.compile(r"^-\s*\*\*Effect size:\s*([^*]+?)\.?\*\*")


def _leading_effect_word(text):
    """The first word of a free-text effect-size phrase, lowercased, IF it is one of
    the five known grade adjectives; otherwise None. Hedged prose ("unresolved for
    skin", "substantial in the laboratory, not established in humans") is real
    content but not safely comparable, so it is left unparsed rather than guessed
    at - the same 'leave it out' discipline as the rest of this site."""
    text = (text or "").strip()
    if not text:
        return None
    word = text.split()[0].lower().strip(",.;:")
    return word if word in _EFFECT_VOCAB else None


def _ingredient_rubric_effects(ingredient_body):
    """Parse an ingredient page's '## The Rubric' section into a list of
    (use_case_heading, effect_word_or_None) pairs, one per bolded use-case bullet
    ('**Heading**' followed by '- **Effect size: ...**')."""
    m = _RUBRIC_SECTION_RE.search(ingredient_body or "")
    if not m:
        return []
    out = []
    heading = None
    for line in m.group(1).splitlines():
        line = line.strip()
        hm = _RUBRIC_HEADING_RE.match(line)
        if hm:
            heading = hm.group(1).strip()
            continue
        em = _RUBRIC_EFFECT_RE.match(line)
        if em and heading:
            out.append((heading, _leading_effect_word(em.group(1))))
            heading = None  # only the first Effect-size bullet per heading counts
    return out


def _grade_topic_keywords(text, exclude):
    words = re.findall(r"[a-z]+", (text or "").lower())
    return {w for w in words if len(w) >= 5 and w not in _GRADE_TOPIC_STOPWORDS} - exclude


_PREVENTION_RE = re.compile(r"\b(prevent\w*|prophyla\w*|recurrence|maintenance)\b")
_TREATMENT_RE = re.compile(r"\b(treat\w*|curing|cures|clearing|clearance|healing)\b")


_SCOPE_NEGATION_RE = re.compile(r"\b(other than|apart from|besides|except|outside of|anywhere but)\b")


def _negates_scope(text):
    """True when a use is phrased as everything EXCEPT some named scope.

    A product grade reading "any site other than between the toes" and a rubric
    heading reading "between the toes" share their keywords and mean opposite
    things, so overlap alone reports a disagreement between two statements that
    never disagreed (naftin-gel-2-naftifine, 2026-12-28). Second instance of the
    same family as _grade_action_class."""
    return bool(_SCOPE_NEGATION_RE.search((text or "").lower()))


def _grade_action_class(text):
    """'prevention', 'treatment', or None when the text does not commit to either.

    Keyword overlap alone matches a product's 'Preventing athlete's foot' against an
    ingredient rubric's 'Treating athlete's foot' on the shared body site, and the two
    are not the same question: prophylaxis and therapy are graded off different trials
    (tinactin-antifungal-cream, 2026-12-27). The topic matched, the ACTION did not."""
    s = (text or "").lower()
    prevention = bool(_PREVENTION_RE.search(s))
    treatment = bool(_TREATMENT_RE.search(s))
    if prevention == treatment:
        return None            # both or neither: no determinate action to compare
    return "prevention" if prevention else "treatment"


def check_grade_consistency(metadata, ingredient_bodies):
    """WARNING-level, advisory only (see module comment above): flags a product grade
    for a key_active that directionally disagrees with that ingredient page's own
    rubric grade for the same use. Scoped to products with EXACTLY ONE key_active, so
    a grade entry is never compared against the wrong active on a multi-active
    product (grade entries don't name which active they're for)."""
    if metadata.get("type") != "product":
        return []
    key_actives = [str(s).strip() for s in (metadata.get("key_actives") or [])]
    if len(key_actives) != 1:
        return []
    active = key_actives[0]
    body = ingredient_bodies.get(active)
    if not body:
        return []
    rubric = _ingredient_rubric_effects(body)
    if not rubric:
        return []
    name_stop = set(active.split("-"))
    warnings = []
    for g in metadata.get("grades") or []:
        product_effect = _leading_effect_word(g.get("effect"))
        if product_effect is None:
            continue
        use = str(g.get("use") or "")
        use_kw = _grade_topic_keywords(use, name_stop)
        if not use_kw:
            continue
        for heading, ing_effect in rubric:
            if ing_effect is None:
                continue
            heading_kw = _grade_topic_keywords(heading, name_stop)
            if not (use_kw & heading_kw):
                continue
            use_action, heading_action = _grade_action_class(use), _grade_action_class(heading)
            if use_action and heading_action and use_action != heading_action:
                continue       # same condition, different question - not a disagreement
            if _negates_scope(use) != _negates_scope(heading):
                continue       # one names a scope, the other excludes it
            flip = ((product_effect in _EFFECT_HIGH and ing_effect in _EFFECT_LOW) or
                    (product_effect in _EFFECT_LOW and ing_effect in _EFFECT_HIGH))
            if flip:
                warnings.append(
                    f"grade for key_active '{active}' on use '{use}' is "
                    f"'{product_effect}', but [[{active}]]'s '{heading}' rubric grades "
                    f"it '{ing_effect}' - a directional disagreement worth a human "
                    f"check (use-specific divergence, e.g. a lower concentration than "
                    f"the ingredient page's studied dose, is often legitimate)")
    return warnings


# --- Referenced-but-uncharted UV filter guard (ERROR, Phase C) --------------------
#
# A sunscreen product's own text often names its UV filters in prose, sometimes ONLY
# in prose (key_actives can be incomplete - e.g. la-roche-posay-anthelios-melt-in-
# milk-spf-60 names avobenzone/homosalate/octisalate/octocrylene in its opening
# sentence with an EMPTY key_actives list). A filter named as this product's own
# active that has no published ingredient page would silently under-cite the
# product's central claim. check_key_actives can't catch this class of gap because
# it only checks slugs that ARE in key_actives.
#
# Decision: ERROR (build-blocking), matching the other structural consistency
# checks above. Verified against real data before choosing this: every filter this
# scan finds named as an active, across all published sunscreen products, already
# has a page (see tests/test_consistency.py). The scan is sentence-scoped and skips
# any sentence containing a negation cue ("free of", "without", "-free", "no ", ...)
# so "free of oxybenzone and octinoxate" / "PABA-free/oxybenzone-free" marketing
# claims - real, common, and NOT a reference to this product's own actives - do not
# false-positive (verified: every 'oxybenzone'/'benzophenone-3' mention in current
# product data is one of these exclusion claims). If a future product legitimately
# names an uncharted filter as its own active before that filter gets its own page,
# flip this to a WARNING rather than looping the check tighter.
#
# Alias map built from each published filter page's own name/trade names (avoids
# hand-typed drift from the source of truth). The bare "_UNCHARTED_UV_FILTER_NAMES"
# list is other real, named organic UV filters (FDA/EU/Asia-approved) that have no
# page here yet; matching one of these means "uncharted" by definition.
_UV_FILTER_ALIASES = {
    "avobenzone": "avobenzone",
    "bemotrizinol": "bemotrizinol", "tinosorb s": "bemotrizinol",
    "bisoctrizole": "bisoctrizole", "tinosorb m": "bisoctrizole",
    "diethylamino hydroxybenzoyl hexyl benzoate": "diethylamino-hydroxybenzoyl-hexyl-benzoate",
    "uvinul a plus": "diethylamino-hydroxybenzoyl-hexyl-benzoate",
    "ethylhexyl triazone": "ethylhexyl-triazone",
    "uvinul t150": "ethylhexyl-triazone", "uvinul t 150": "ethylhexyl-triazone",
    "ecamsule": "ecamsule", "mexoryl sx": "ecamsule",
    "terephthalylidene dicamphor sulfonic acid": "ecamsule",
    "drometrizole trisiloxane": "drometrizole-trisiloxane",
    "mexoryl xl": "drometrizole-trisiloxane",
    "homosalate": "homosalate",
    "iscotrizinol": "iscotrizinol",
    "diethylhexyl butamido triazone": "iscotrizinol", "uvasorb heb": "iscotrizinol",
    "mexoryl 400": "mexoryl-400-mce", "mexoryl mce": "mexoryl-400-mce",
    "octocrylene": "octocrylene",
    "octinoxate": "octinoxate", "octyl methoxycinnamate": "octinoxate",
    "ethylhexyl methoxycinnamate": "octinoxate",
    "octisalate": "octisalate", "ethylhexyl salicylate": "octisalate",
    "octyl salicylate": "octisalate",
    "titanium dioxide": "titanium-dioxide",
    "zinc oxide": "zinc-oxide",
    "oxybenzone": "oxybenzone", "benzophenone-3": "oxybenzone",
}
_UNCHARTED_UV_FILTER_NAMES = (
    "cinoxate", "dioxybenzone", "ensulizole",
    "phenylbenzimidazole sulfonic acid", "meradimate", "menthyl anthranilate",
    "padimate o", "sulisobenzone", "trolamine salicylate", "enzacamene",
    "aminobenzoic acid",
)
_UV_FILTER_NAME_RE = re.compile(
    r"\b(" + "|".join(re.escape(n) for n in sorted(
        set(_UV_FILTER_ALIASES) | set(_UNCHARTED_UV_FILTER_NAMES),
        key=len, reverse=True)) + r")\b",
    re.IGNORECASE)
# Sentence containing any of these is an exclusion/marketing claim ("free of X",
# "X-free"), not a reference to this product's own active - skip it entirely.
_UV_FILTER_NEGATION_CUES = ("free of", "without", "-free", " free ", "not contain",
                             "excludes", "excluding", "no ")


def check_uv_filter_coverage(metadata, content, published_ingredient_slugs):
    """ERROR-level (see module comment above): every UV filter named as an active in
    a sunscreen product's own text (grade notes + body) must have a published
    ingredient page. Restricted to the 'Sunscreens' category to avoid matching an
    unrelated product whose text happens to mention a filter chemical by name."""
    if metadata.get("type") != "product":
        return []
    if "sunscreen" not in (metadata.get("category") or "").lower():
        return []
    parts = [content or ""]
    for g in metadata.get("grades") or []:
        if g.get("note"):
            parts.append(str(g["note"]))
    text = " ".join(parts)
    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)
    seen, errors = set(), []
    for sentence in sentences:
        low = sentence.lower()
        if any(cue in low for cue in _UV_FILTER_NEGATION_CUES):
            continue
        for m in _UV_FILTER_NAME_RE.finditer(sentence):
            matched = m.group(1)
            slug = _UV_FILTER_ALIASES.get(matched.lower())
            key = slug or matched.lower()
            if key in seen:
                continue
            seen.add(key)
            if slug is None or slug not in published_ingredient_slugs:
                errors.append(
                    f"UV filter '{matched}' is named as an active in this "
                    f"sunscreen's own text but has no published ingredient page "
                    f"(referenced-but-uncharted filter)")
    return errors


def published_ingredient_bodies(data_dir=None):
    """slug -> markdown body, PUBLISHED ingredient pages only. Feeds
    check_grade_consistency, which needs the ingredient page's own '## The Rubric'
    prose (there is no structured grades: list on ingredient pages)."""
    data_dir = pathlib.Path(data_dir or DATA_DIR)
    return {p.metadata.get("slug"): p.content
            for p in filter_published(load_profiles(data_dir))
            if p.metadata.get("type") == "ingredient" and p.metadata.get("slug")}


# Structured price backing (accuracy gate). The `price:` frontmatter is a list of
# {amount, currency, size, as_of, source} entries. It exists ONLY to make a price the
# page already states in prose/sources queryable; it must never introduce a new number.
# So every structured amount has to be backed by a verbatim price string somewhere on
# the page. This check is the mechanical enforcement of that rule.
_PAGE_PRICE_RE = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?")
_ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _page_price_floats(content):
    """Every dollar amount that literally appears in the page body, as a set of
    floats rounded to cents (so $185, $185.00 and $185.0 all compare equal)."""
    out = set()
    for m in _PAGE_PRICE_RE.finditer(content):
        raw = m.group(0).replace("$", "").replace(",", "").replace(" ", "")
        try:
            out.add(round(float(raw), 2))
        except ValueError:
            continue
    return out


def check_price_backing(metadata, content):
    """ERROR-level: every structured `price.amount` must correspond to a verbatim
    price string already present in the page prose or its ## Sources footnotes. This
    enforces the non-negotiable rule that the structured field only mirrors a price
    the page already states, never invents, rounds, or looks one up."""
    price = metadata.get("price")
    if not price:
        return []
    errors = []
    if not isinstance(price, list):
        return ["price: must be a list of {amount, currency, size, as_of, source} entries"]
    page_prices = _page_price_floats(content)
    for i, entry in enumerate(price):
        if not isinstance(entry, dict):
            errors.append(f"price[{i}]: must be a mapping, not {type(entry).__name__}")
            continue
        amount = entry.get("amount")
        if not isinstance(amount, (int, float)) or isinstance(amount, bool):
            errors.append(f"price[{i}]: missing numeric 'amount'")
            continue
        as_of = entry.get("as_of")
        if as_of is not None and not _ISO_DATE_RE.match(str(as_of)):
            errors.append(f"price[{i}]: as_of '{as_of}' is not YYYY-MM-DD")
        if round(float(amount), 2) not in page_prices:
            errors.append(
                f"price[{i}]: amount {amount} has no verbatim price string on the page "
                f"(a structured price must mirror one the page already states, never invent one)")
    return errors


def consistency_issues(data_dir=None, static_dir=None):
    """Scan the whole tree, returning (errors, warnings) as lists of (slug, message).
    errors should fail the build; warnings surface for review. This is the cross-page
    accuracy gate: a page can be internally clean yet inconsistent with another page."""
    data_dir = pathlib.Path(data_dir or DATA_DIR)
    published_slugs, by_type, _ = published_indexes(data_dir)
    ing = by_type.get("ingredient", set())
    ing_bodies = published_ingredient_bodies(data_dir)
    errors, warnings = [], []
    for p in filter_published(load_profiles(data_dir)):
        m = p.metadata
        slug = m.get("slug") or "?"
        for e in check_key_actives(m, ing):
            errors.append((slug, e))
        for e in check_images_exist(m, static_dir):
            errors.append((slug, e))
        for e in check_tier_list_slugs(m, published_slugs):
            errors.append((slug, e))
        for e in check_tier_enum(m):
            errors.append((slug, e))
        for e in check_uv_filter_coverage(m, p.content, ing):
            errors.append((slug, e))
        for e in check_price_backing(m, p.content):
            errors.append((slug, e))
        na_errors, na_warnings = check_name_actives(m, ing)
        for e in na_errors:
            errors.append((slug, e))
        for w in na_warnings:
            warnings.append((slug, w))
        for w in check_grade_consistency(m, ing_bodies):
            warnings.append((slug, w))
    return errors, warnings


def _today():
    return _datetime.date.today().isoformat()


def set_status(path, status, mark_analyzed=False):
    post = frontmatter.load(path)
    post["status"] = status
    post["updated"] = _today()
    if mark_analyzed:
        post["analyzed"] = _today()
    with open(path, "wb") as f:
        frontmatter.dump(post, f)


def set_assurance(path, level):
    """Set the assurance level. A human 'reviewed' sign-off is never downgraded
    by an automated caller (publish sets 'opus'; only a person confers 'reviewed')."""
    post = frontmatter.load(path)
    if post.get("assurance") == "reviewed":
        return
    post["assurance"] = level
    with open(path, "wb") as f:
        frontmatter.dump(post, f)


import yaml as _yaml

# Per-type queue storage. Each entity type gets its own prioritized list file
# under data/queues/<plural>.yaml so a research cron can work one list at a time.
TYPE_TO_LIST = {
    "product": "products",
    "ingredient": "ingredients",
    "condition": "conditions",
    "goal": "goals",
    "brand": "brands",
    "person": "people",
    "study": "studies",
    "list": "lists",
}
LIST_TO_TYPE = {v: k for k, v in TYPE_TO_LIST.items()}
QUEUE_TYPES = tuple(TYPE_TO_LIST)

# Types whose profiles a research cron may auto-publish (rather than draft).
# All types now ship live once the critic gate clears; there is no draft-for-
# sign-off hold. (GATED_TYPES still classifies brand/person/study as cited
# roll-up pages for lint/verify, but no longer gates publishing.)
AUTOPUBLISH_TYPES = {"product", "ingredient", "goal", "condition",
                     "brand", "person", "study", "list"}


def type_autopublishes(type):
    return type in AUTOPUBLISH_TYPES


def queue_path(data_dir, type):
    """Path to the per-type queue file, data/queues/<plural>.yaml."""
    plural = TYPE_TO_LIST[type]
    return pathlib.Path(data_dir) / "queues" / f"{plural}.yaml"


def load_queue(data_dir, type):
    path = queue_path(data_dir, type)
    if not path.exists():
        return []
    return _yaml.safe_load(path.read_text()) or []


def save_queue(data_dir, type, items):
    path = queue_path(data_dir, type)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_yaml.safe_dump(items, sort_keys=False))


def load_all_queues(data_dir):
    """Return {type: [items]} for all queue types (empty list if file missing)."""
    return {t: load_queue(data_dir, t) for t in QUEUE_TYPES}


_PAREN_RE = re.compile(r"\([^)]*\)")


def _slugify(text):
    t = (text or "").encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


# Regulatory and literature identifiers that uniquely name a thing: an FDA
# 510(k) number and a PubMed id. Both are exact tokens, which is why they are
# safe to resolve individually where a descriptive name is not.
_IDENTIFIER_RES = (
    re.compile(r"\bK\d{6}\b"),
    re.compile(r"\bPMID[:\s]*(\d{7,8})\b", re.I),
)


def _identifiers_in(name):
    """Every regulatory/literature identifier mentioned in a queue name.

    A PubMed id is emitted in the repo's own alias spelling, "PMID 30756451",
    as well as bare, because study pages carry the prefixed form in `aliases:`
    and find_entities matches aliases literally."""
    out = []
    for rx in _IDENTIFIER_RES:
        for m in rx.finditer(name or ""):
            if m.groups():                      # PMID: group(1) is the number
                forms = ["PMID " + m.group(1), m.group(1)]
            else:
                forms = [m.group(0).upper()]
            for tok in forms:
                if tok not in out:
                    out.append(tok)
    return out


def _identifier_identifies_existing_page(data_dir, name, type):
    """True when a queue name's identifier really is an existing page's identity.

    A queue name mentions identifiers for several reasons, and only one of them
    means "this page already exists". Run loose against the live queues on
    2026-11-07, matching any identifier matched 9 pending rows and 4 were wrong:

      "TheraFace Mask (K230293, ... K212155 ...)"   cites its PREDICATE, which
                                                    another page owns
      "Tria FRX ... (K141868, K130459)"             cites a SIBLING model
      "illuMask Anti-Aging ... (K123999 sibling)"   says sibling in so many words
      "Sweep the footnotes ... for K180445"         is a maintenance task, not a
                                                    page request

    So two conditions, both required:

      1. Exactly ONE identifier in the name. More than one means the row is
         relating devices to each other, which is the predicate/sibling shape.
      2. The name with parentheticals stripped must independently resolve to
         the SAME page at >= 80 (find_entities' "all tokens present" grade), so
         the words have to agree too, not just the number.

    This is deliberately lossy. "dpl Therapy System (K081570, ...)" is a true
    duplicate that scores 74 and therefore stays pending. A stale row costs one
    tick; a false close silently discards real work under a reason that claims
    the page exists. The cheaper mistake wins.
    """
    idents = _identifiers_in(name)
    # _identifiers_in emits a PMID twice (prefixed and bare); collapse to the
    # distinct underlying ids before counting.
    distinct = {i.upper().replace("PMID ", "") for i in idents}
    if len(distinct) != 1:
        return False
    stripped = _PAREN_RE.sub(" ", name).strip()
    try:
        id_hits = find_entities(idents[0], data_dir=data_dir, typ=type, limit=3)
        name_hits = find_entities(stripped, data_dir=data_dir, typ=type, limit=3)
    except Exception:
        return False
    owners = {h.get("slug") for h in id_hits
              if h.get("score", 0) >= PAGE_IDENTITY_MATCH_SCORE}
    if not owners:
        return False
    return any(h.get("slug") in owners and h.get("score", 0) >= IDENTIFIER_NAME_AGREEMENT_SCORE
               for h in name_hits)


# find_entities grade required of the WORDS when an identifier already points at
# a page: 80 is its "all tokens present" rung. Below that the row is naming some
# other device that merely cites the same filing.
IDENTIFIER_NAME_AGREEMENT_SCORE = 80


def page_exists_for(data_dir, name, type):
    """Dedup guard: True if a data page probably already exists for this queued name.

    Slugs are author-assigned, so a descriptive queue name ("Hydroquinone (topical
    depigmenting agent)") does not map deterministically to its page slug
    ("hydroquinone"). We check the slugified full name AND the name with any
    parenthetical stripped against data/<plural>/<slug>.md, which catches the common
    `<Existing thing> (descriptor)` harvest pattern that keeps re-queuing live pages."""
    plural = TYPE_TO_LIST.get(type)
    if not plural:
        return False
    base = pathlib.Path(data_dir) / plural
    cands = {_slugify(name), _slugify(_PAREN_RE.sub(" ", name))}
    cands.discard("")
    if any((base / (s + ".md")).exists() for s in cands):
        return True
    # The slug guesses above only catch pages whose filename happens to match
    # the queued wording. A row for "Dr. Sheila Farhang" slugifies to
    # "dr-sheila-farhang" and sailed past this guard for months while
    # people/sheila-farhang.md carried exactly that `name:`. find_entities is
    # the repo's real identity index and resolves it at 95 (exact name), so ask
    # it rather than re-guessing filenames.
    #
    # Threshold 90 is deliberate and must stay conservative: find_entities
    # documents <80 as a guess, and it scored "Luzu (luliconazole 1% cream)"
    # against an unrelated cream at 69. Blocking on a weak match would silently
    # discard real work, which is a worse failure than a duplicate row.
    try:
        hits = find_entities(name, data_dir=data_dir, typ=type, limit=3)
    except Exception:
        return False   # a resolver problem must never block queueing work
    if any(h.get("score", 0) >= PAGE_IDENTITY_MATCH_SCORE for h in hits):
        return True
    # Resolving the whole name misses the row that is a page's own regulatory
    # identifier wearing different words. "Tanda Mini (K124042, blue-light acne
    # handheld)" scores 69 against "Tanda Mini Skincare System", so it reached
    # the queue head six days after that page was written from K124042 in full;
    # the same shape produced a duplicate of K180445 the day before. Resolve
    # each identifier in the name on its own.
    #
    # Two guard rails, both learned by running the loose version against the
    # real queues on 2026-11-07, where it matched 9 rows and 4 of those were
    # wrong. See _identifier_identifies_existing_page.
    return _identifier_identifies_existing_page(data_dir, name, type)


# find_entities score at or above which a hit is treated as the SAME entity.
# Its scale: 100 exact slug, 95 exact name, 92 exact alias, 90 normalised
# equality, 80 all-tokens-present, 60-79 partial. Only the exact grades may
# block a queue-add.
PAGE_IDENTITY_MATCH_SCORE = 90


# Queue priority convention: 1 = most important, 10 = least. 5 is the default
# applied to anything nobody triaged. Stated here because it was never written
# down anywhere, which let `queue_next` sort the scale backwards while every
# author filled the queues the ordinary way round.
DEFAULT_QUEUE_PRIORITY = 5


def queue_add(data_dir, name, type, priority=DEFAULT_QUEUE_PRIORITY, discovered_from=None, source=None):
    items = load_queue(data_dir, type)
    for it in items:
        if it.get("name") == name and it.get("type") == type:
            return False
    items.append({
        "name": name, "type": type, "priority": int(priority),
        "status": "pending", "discovered_from": discovered_from, "source": source,
    })
    save_queue(data_dir, type, items)
    return True


def queue_note(data_dir, name, text, type=None, substring=False):
    """Append a note to the `source` field of matching queue items.

    Hand-editing a queue YAML to add a note has broken the file twice (a colon
    inside the appended prose turns an unquoted plain scalar into a mapping).
    This routes the edit through the same safe_load/safe_dump path queue_add
    already uses, so quoting is the serializer's problem, not the author's.
    Returns the list of names touched."""
    types = [type] if type is not None else list(QUEUE_TYPES)
    touched = []
    for typ in types:
        items = load_queue(data_dir, typ)
        hit = False
        for it in items:
            n = it.get("name") or ""
            match = (name.lower() in n.lower()) if substring else (n == name)
            if match:
                src = (it.get("source") or "").rstrip()
                it["source"] = (src + " " + text).strip() if src else text
                touched.append(n)
                hit = True
        if hit:
            save_queue(data_dir, typ, items)
    return touched


def queue_next(data_dir, type):
    """Most important PENDING item for a type, FIFO on ties, or None.

    Priority follows the ordinary convention and the one the corpus uses:
    **1 is the most important, 10 the least**, with 5 the default applied by
    `queue_add`. This selector is the scheduler for every fill cron, so the
    order here decides what the site builds next.

    It previously sorted by DESCENDING priority number, which inverted all of
    that: on 2026-11-06 it offered a placeholder queued at priority 8, whose
    own note said the default answer was no, as the top goal on the site while
    priority-4 work waited.

    A missing or null `priority` means "nobody triaged this", so it ranks as
    the DEFAULT, not as 0. Roughly 647 of 1,193 pending rows carry no priority
    key; ranking them 0 would float the whole untriaged backlog above work
    somebody deliberately marked urgent. A null also has to be handled rather
    than assumed absent, since `priority:` with no value parses to None.
    """
    pending = [it for it in load_queue(data_dir, type) if it.get("status") == "pending"]
    if not pending:
        return None

    def rank(it):
        p = it.get("priority")
        if not isinstance(p, int) or isinstance(p, bool):
            return DEFAULT_QUEUE_PRIORITY
        return p

    # sorted() is stable, so equal ranks keep insertion (FIFO) order.
    return sorted(pending, key=rank)[0]


def migrate_queue(data_dir):
    """Split a legacy flat data/queue.yaml into per-type queue files.

    Merges into any existing per-type files, deduping by (name, type) and
    preserving all fields and statuses (including 'done'). Renames the legacy
    file to queue.yaml.migrated. Idempotent: a no-op returning 0 when the
    legacy file is absent. Returns the number of legacy items migrated.
    """
    legacy = pathlib.Path(data_dir) / "queue.yaml"
    if not legacy.exists():
        return 0
    legacy_items = _yaml.safe_load(legacy.read_text()) or []
    buckets = load_all_queues(data_dir)
    seen = {t: {(it.get("name"), it.get("type")) for it in items}
            for t, items in buckets.items()}
    migrated = 0
    for it in legacy_items:
        typ = it.get("type")
        if typ not in TYPE_TO_LIST:
            continue
        key = (it.get("name"), typ)
        if key in seen[typ]:
            continue
        seen[typ].add(key)
        buckets[typ].append(it)
        migrated += 1
    for typ, items in buckets.items():
        if items:
            save_queue(data_dir, typ, items)
    legacy.rename(legacy.with_suffix(".yaml.migrated"))
    return migrated


def review_verdict(data_dir, slug):
    """Return the review verdict for slug from review-log.yaml, or None if absent.

    review-log.yaml maps slug -> {last_reviewed, score, verdict, note}.
    """
    path = pathlib.Path(data_dir) / "review-log.yaml"
    if not path.exists():
        return None
    data = _yaml.safe_load(path.read_text()) or {}
    entry = data.get(slug)
    if not isinstance(entry, dict):
        return None
    return entry.get("verdict")


def review_entry(data_dir, slug):
    """The full review-log entry for slug (dict), or {} if absent. Callers that
    need to know WHO reviewed (critic vs main-loop self-verify) use this rather
    than review_verdict, which only reports the pass/fail."""
    path = pathlib.Path(data_dir) / "review-log.yaml"
    if not path.exists():
        return {}
    data = _yaml.safe_load(path.read_text()) or {}
    entry = data.get(slug)
    return entry if isinstance(entry, dict) else {}


def queue_resolve(data_dir, name, type=None):
    """Mark items named `name` as done. If `type` is given, act only on that
    type's file; otherwise search all queue files. Returns True if anything
    changed."""
    types = [type] if type is not None else list(QUEUE_TYPES)
    changed = False
    for typ in types:
        items = load_queue(data_dir, typ)
        touched = False
        for it in items:
            if it.get("name") == name and it.get("status") != "done":
                it["status"] = "done"
                touched = True
        if touched:
            save_queue(data_dir, typ, items)
            changed = True
    return changed


def creator_display_name(creator, creator_slug, name_by_slug):
    """Best byline text for a video card, or None if there is none.

    Returning None rather than "" matters: the template must omit the anchor
    entirely, not emit `<a href="...">` with nothing inside it. 84 cards carried
    a blank `creator` alongside a valid `creator_slug`, which produced 226 empty
    anchors across the built site: invisible, unreachable by keyboard and
    meaningless to a screen reader, while the card's thesis still named the
    creator so the page looked fine.

    The card's own `creator` wins when set, because it is what the author wrote.
    `name_by_slug` is the fallback index (person pages, then the creator roster).
    """
    text = (creator or "").strip()
    if text:
        return text
    if not creator_slug:
        return None
    return ((name_by_slug or {}).get(creator_slug) or "").strip() or None


# Types that describe the SAME entity from different angles, so a page under
# one genuinely satisfies a queue row filed under the other. Deliberately tiny:
# a condition ("periorbital wrinkles" as a thing you have) and a goal (as a
# thing you want to fix) are the same subject, but a product and a person that
# share a name are not, which is why this is an explicit allowlist and not a
# sweep over every type.
_ALIAS_TYPES = {"condition": ("goal",), "goal": ("condition",)}


def _token_index(data_dir):
    """type -> set of every token in a page's name, slug, brand or aliases.

    A cheap pre-filter for the scored fallback in `queue_reconcile`. find_entities
    walks the whole tree per call, and _identity_index records what that costs:
    ~2,400 tree walks over 1,193 rows, blowing a 600s timeout. The 80-point rule it
    applies is "every query token present", so a row with ANY token absent from this
    type's corpus cannot score 80 and need not be scored at all. One extra pass over
    the files, never one per row.
    """
    index = {}
    base = pathlib.Path(data_dir)
    for typ, plural in TYPE_TO_LIST.items():
        toks = set()
        d = base / plural
        if d.is_dir():
            for f in d.glob("*.md"):
                try:
                    post = frontmatter.load(f)
                except Exception:
                    continue
                parts = [str(post.get("name") or ""), str(post.get("slug") or f.stem),
                         str(post.get("brand") or "")]
                parts += [str(a) for a in (post.get("aliases") or [])]
                for part in parts:
                    toks.update(_tokens(part))
        toks.discard("")
        index[typ] = toks
    return index


def _identity_index(data_dir):
    """type -> set of normalised identity keys (name, slug, every alias).

    Built ONCE per sweep. `page_exists_for` walks the tree per call, which is
    fine for the two or three calls a queue-add makes but took 20 minutes over
    1,193 queue rows. The keys here are exactly the exact-grade matches
    find_entities scores >= 90 (exact slug, exact name, exact alias, normalised
    equality), so a sweep using this index agrees with the single-row guard.
    """
    index = {}
    base = pathlib.Path(data_dir)
    for typ, plural in TYPE_TO_LIST.items():
        keys = set()
        d = base / plural
        if d.is_dir():
            for f in d.glob("*.md"):
                try:
                    post = frontmatter.load(f)
                except Exception:
                    continue
                keys.add(_norm(post.get("name") or ""))
                keys.add(_norm(post.get("slug") or f.stem))
                for a in (post.get("aliases") or []):
                    keys.add(_norm(str(a)))
        keys.discard("")
        index[typ] = keys
    return index


def queue_reconcile(data_dir, dry_run=False):
    """Close PENDING rows whose page now exists. Returns how many were closed.

    The dedup guard in `queue_add` runs only at INSERT time, so a row queued
    before its page was written stays pending forever once somebody builds that
    page by another route, or under a differently-worded row. Nothing re-checked
    until this existed: a single pass on 2026-11-06 found 13 such rows, and each
    costs a whole tick, because the staleness is only discovered at the END,
    after the research is done.

    Deliberately conservative and auditable. It marks `status: done` and writes
    `resolved_reason` naming the page that satisfied it, so every close is
    reviewable in git rather than being a silent deletion. It removes nothing,
    skips rows already done, and is idempotent. `dry_run` reports the count
    without writing.
    """
    closed = 0
    index = _identity_index(data_dir)
    token_index = _token_index(data_dir)
    for typ in QUEUE_TYPES:
        keys = index.get(typ) or set()
        tokens_for_type = token_index.get(typ) or set()
        items = load_queue(data_dir, typ)
        touched = False
        for it in items:
            if it.get("status") != "pending":
                continue
            name = str(it.get("name") or "")
            if not name:
                continue
            scored_slug = None
            cands = {_norm(name), _norm(_PAREN_RE.sub(" ", name))}
            cands.discard("")
            match_type = None
            if cands & keys:
                match_type = typ
            else:
                # Fall back to the identifier test the single-row guard uses, so
                # the sweep keeps the agreement its docstring promises. It is
                # strict on purpose; see _identifier_identifies_existing_page.
                #
                # That test calls find_entities, which walks the whole tree, so
                # it is gated behind a cheap index lookup first. Without the
                # gate a sweep over ~1,200 rows made ~2,400 tree walks and blew
                # a 600s timeout, which is exactly how this function's first
                # version failed on 2026-11-06.
                idents = _identifiers_in(name)
                if (any(_norm(i) in keys for i in idents)
                        and _identifier_identifies_existing_page(data_dir, name, typ)):
                    match_type = typ
                else:
                    # The page may exist under a type that ALIASES this one.
                    # Reading only the row's own index is what let the condition
                    # queue keep a pending "Periorbital wrinkles" while
                    # data/goals/periorbital-wrinkles.md already existed; a later
                    # tick then wrote a SECOND page at that slug, and two pages
                    # with one slug silently overwrite each other at build.
                    #
                    # Only within an alias group, never across all types. A
                    # person page named "La Roche-Posay" must NOT close a
                    # product row of that name, and an earlier version of this
                    # fix that swept every type did exactly that.
                    #
                    # EXACT identity only here, never the identifier fallback:
                    # crossing a type boundary is the looser claim, so it gets
                    # the stricter test. Cheap, since these are set
                    # intersections over the already-built index, with no tree
                    # walk.
                    for other_typ in _ALIAS_TYPES.get(typ, ()):
                        if cands & (index.get(other_typ) or set()):
                            match_type = other_typ
                            break
            if match_type is None:
                # LAST resort, deliberately narrow. The exact index cannot match a row
                # filed under a short or variant name against the page carrying the
                # full one: "Prequel Lucent-C" vs the Lucent-C Brightening Vitamin C
                # Serum, "Bisabolol" vs alpha-bisabolol, "Dipotassium Glycyrrhizate"
                # vs a licorice page that names it in its title. Five such rows cost a
                # tick each in the week to 2026-11-22.
                #
                # Two conditions, both required. Top score at least 80, find_entities'
                # "every query token present" grade; AND exactly one page holding that
                # top score. Score alone is NOT enough: "Retinol" as a product row
                # scores 80 against ten pages and "Niacinamide" likewise, so closing on
                # score would discard real work.
                if tokens_for_type and cands:
                    row_tokens = set(_tokens(name))
                    if row_tokens and row_tokens <= tokens_for_type:
                        hits = find_entities(name, data_dir, typ=typ)
                        if hits and (hits[0].get("score") or 0) >= 80:
                            top = hits[0]["score"]
                            if sum(1 for h in hits if h.get("score") == top) == 1:
                                match_type = typ
                                scored_slug = hits[0].get("slug")
            if match_type is None:
                continue
            closed += 1
            if dry_run:
                continue
            it["status"] = "done"
            if scored_slug:
                # Reached by scoring, not exact identity, so NAME the page. A reader
                # checking the close needs to see what satisfied it, because the row
                # name and the page name differ by definition in this branch.
                it["resolved_reason"] = (
                    f"auto-reconciled: the {typ} page {scored_slug!r} is the single "
                    f"best match for {name!r} at find_entities score >= 80 "
                    f"(queue_reconcile)")
            elif match_type == typ:
                it["resolved_reason"] = (
                    f"auto-reconciled: a {typ} page already exists for "
                    f"{name!r} (queue_reconcile)")
            else:
                # Say plainly that another type satisfied this, or the close
                # reads like the matcher guessing.
                it["resolved_reason"] = (
                    f"auto-reconciled: a {match_type} page already exists for "
                    f"{name!r}, though this row was filed under {typ} "
                    f"(queue_reconcile)")
            touched = True
        if touched and not dry_run:
            save_queue(data_dir, typ, items)
    return closed


def profile_counts(data_dir, type):
    """Return {status: count} for profiles of `type` (statuses stub/draft/published)."""
    counts = {s: 0 for s in VALID_STATUS}
    for post in load_profiles(data_dir):
        if post.get("type") != type:
            continue
        status = post.get("status")
        if status in counts:
            counts[status] += 1
    return counts

# --- name -> file resolution -------------------------------------------------
# An agent knows a product by its marketed name; this repo is organised by slug,
# and the two often differ ("Anua Azelaic Acid 10% Hyaluron Redness Soothing
# Serum" lives at anua-azelaic-acid-serum.md). Without a resolver, agents grep
# the tree, which is slow, misses aliases, and was observed failing on real
# lookups (AZ15, TIRTIR). `sk find` is the deterministic answer.

def _norm(s):
    """lowercase, drop everything but alphanumerics: 'AZ-20 Serum' -> 'az20serum'."""
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def _tokens(s):
    return [w for w in re.split(r"[^a-z0-9]+", (s or "").lower()) if w]


def find_entities(query, data_dir=None, typ=None, limit=10):
    """Resolve a human/marketed name to the page(s) that could be it.

    Returns a ranked list of {slug, name, type, path, brand, score, why}, best
    first. Scoring is deterministic and explainable rather than fuzzy, so an agent
    can tell an exact hit (100) from a guess (<80) and decide whether to trust it:

      100 exact slug            95 exact name            92 exact alias
       90 normalised name/alias equality
       80 every query token present (brand match adds confidence)
       60..79 most tokens present, scaled by coverage

    Searches name, slug, brand and the optional `aliases:` list, so regional and
    version names ("AZ15") resolve without the caller knowing the slug.
    """
    data_dir = pathlib.Path(data_dir or DATA_DIR)
    q_norm, q_tokens = _norm(query), _tokens(query)
    if not q_tokens:
        return []
    out = []
    for md in sorted(data_dir.glob("*/*.md")):
        try:
            post = frontmatter.load(md)
        except Exception:
            continue
        ptype = post.get("type")
        if typ and ptype != typ:
            continue
        slug = post.get("slug") or md.stem
        name = post.get("name") or slug
        brand = post.get("brand") or ""
        aliases = [str(a) for a in (post.get("aliases") or [])]

        score, why = 0, ""
        if query.strip().lower() == slug.lower():
            score, why = 100, "exact slug"
        elif query.strip().lower() == str(name).lower():
            score, why = 95, "exact name"
        elif any(query.strip().lower() == a.lower() for a in aliases):
            score, why = 92, "exact alias"
        elif q_norm and q_norm in (_norm(name), _norm(slug)) or \
                any(q_norm == _norm(a) for a in aliases):
            score, why = 90, "normalised name match"
        else:
            hay_tokens = set(_tokens(name)) | set(_tokens(slug)) | set(_tokens(brand))
            for a in aliases:
                hay_tokens |= set(_tokens(a))
            hay_norm = _norm(name) + " " + _norm(slug) + " " + " ".join(_norm(a) for a in aliases)
            hit = sum(1 for tk in q_tokens
                      if tk in hay_tokens or (len(tk) > 2 and tk in hay_norm))
            if hit == len(q_tokens):
                score = 80 + (3 if _norm(brand) and _norm(brand) in q_norm else 0)
                why = "all query terms present"
            elif hit:
                score = int(60 + 19 * (hit / len(q_tokens)))
                why = f"{hit} of {len(q_tokens)} terms present"
        if score:
            out.append({"slug": slug, "name": str(name), "type": ptype,
                        "path": str(md), "brand": str(brand) or None,
                        "score": score, "why": why})
    out.sort(key=lambda r: (-r["score"], len(r["name"]), r["slug"]))
    return out[:limit]

def search_inci(term, data_dir=None, typ="product", limit=40):
    """Products whose page TEXT contains `term`, for composition questions.

    Why this exists separately from products_with.py: that tool matches an
    ingredient SLUG (via key_actives or an [[xref]]), so it missed COSRX 6 Peptide
    Skin Booster for "copper-peptides" even though the page names copper
    tripeptide-1 six times. An agent asking "does this contain copper peptides" got
    a false negative. Declared ingredient lists use INCI names, not slugs, so
    composition search has to be textual.

    Matching ignores case, punctuation and spacing, so "PALMITOYL tripeptide 1",
    "palmitoyl-tripeptide-1" and "Palmitoyl Tripeptide-1" all match.

    Returns [{slug, name, type, path, snippet}]. A hit is a MENTION, not proof of a
    declaration: the snippet is returned so the caller reads the context rather than
    trusting the match.
    """
    data_dir = pathlib.Path(data_dir or DATA_DIR)
    needle = re.sub(r"[^a-z0-9]+", "", (term or "").lower())
    if not needle:
        return []
    out = []
    for md in sorted(data_dir.glob("*/*.md")):
        try:
            post = frontmatter.load(md)
        except Exception:
            continue
        if typ and post.get("type") != typ:
            continue
        if post.get("status") != "published":
            continue
        body = post.content
        flat = re.sub(r"[^a-z0-9]+", "", body.lower())
        i = flat.find(needle)
        if i < 0:
            continue
        # map the flattened hit back to a readable snippet in the original text
        keep, pos = [], 0
        for ch in body:
            if re.match(r"[a-z0-9]", ch.lower()):
                keep.append(pos)
            pos += 1
        start = keep[i] if i < len(keep) else 0
        end = keep[min(i + len(needle), len(keep) - 1)] if keep else 0
        out.append({"slug": post.get("slug") or md.stem,
                    "name": str(post.get("name") or md.stem),
                    "type": post.get("type"), "path": str(md),
                    "snippet": body[max(0, start - 60):end + 60].replace("\n", " ").strip()})
        if len(out) >= limit:
            break
    return out


# --- Roster policy-note integrity ----------------------------------------
# A creator's `conflict:` note tells every video-pull tick what is eligible from
# that creator, so a note cut mid-sentence silently drops a rule. Six of the eight
# damaged notes found on 2026-11-09 were cut at exactly 130 characters, i.e. a
# fixed-width display truncation that got stored. Most healthy notes simply end
# without a full stop (45 of 56), so the tell is not missing punctuation: it is an
# unterminated clause with a suffix appended AFTER it.

_NOTE_SUFFIX_RE = re.compile(
    r"\s*;\s*(?:no YouTube|TikTok/IG intake|transcript-verified)[^;]*$", re.I)
_NOTE_TERMINATED_RE = re.compile(r"[.!?)\]\"’”]$")
_NOTE_MIN_CORE = 40


# Empirical write caps: 13 notes sit at exactly 130 characters, 10 at exactly 140,
# and 7 at exactly 160 (a 130-char core plus an appended suffix, re-capped). A
# shared exact length across many rows is a cap, not a coincidence.
_NOTE_WRITE_CAPS = (130, 140, 160)
_NOTE_LOSS_MARKER_RE = re.compile(r"TAIL LOST|TEXT TRUNCATED", re.I)


def truncated_policy_note(note):
    """True when `note` shows any sign of having been cut by a capped write.

    Three independent signals, unioned, because no single one catches them all:
      1. an unclosed "(" / "[" or an odd number of double quotes - a complete note
         closes what it opens, and this works whatever the cap was;
      2. an unterminated clause with a platform suffix appended AFTER it - nobody
         appends to an unfinished sentence on purpose;
      3. an unterminated note sitting exactly on a known write cap.
    Missing final punctuation alone is deliberately NOT a signal: 45 of 56 healthy
    notes end without a full stop, so using it would make the gate pure noise.
    """
    if not isinstance(note, str) or not note.strip():
        return False
    text = note.strip()

    # (0) an explicit in-place annotation. A row whose punctuation has been repaired
    # but whose lost text is still lost must stay on the repair list.
    if _NOTE_LOSS_MARKER_RE.search(text):
        return True

    # (1) unbalanced delimiters. Also catches a cut landing after "(e." , where the
    # period reads as a sentence end but is really a severed "e.g.".
    if text.count("(") > text.count(")") or text.count("[") > text.count("]"):
        return True
    if text.count('"') % 2:
        return True

    core, had_suffix = text, False
    while True:
        stripped = _NOTE_SUFFIX_RE.sub("", core)
        if stripped == core:
            break
        core, had_suffix = stripped.rstrip().rstrip(";").rstrip(), True
    if len(core) < _NOTE_MIN_CORE:
        return False
    terminated = bool(_NOTE_TERMINATED_RE.search(core))
    if had_suffix and not terminated:
        return True                                              # (2)
    return len(text) in _NOTE_WRITE_CAPS and not terminated      # (3)


def truncated_roster_notes(roster_path=None):
    """[(creator_slug, note)] for roster rows whose conflict note was truncated."""
    import yaml
    path = roster_path or (ROOT / "data" / "video-sources.yaml")
    rows = yaml.safe_load(open(path, encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows.get("sources") or []
    out = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        note = row.get("conflict")
        if truncated_policy_note(note):
            out.append((row.get("creator_slug"), note))
    return out
