# Cron playbook (shared standing instructions)

Every `[SkinTiers daily fill: <TYPE>]` tick used to carry these instructions inline.
Measured, they were ~1,537 tokens of the ~1,750-token prompt, identical across all
eight fill crons, re-sent on roughly 25 firings a day and then resident in context
for the rest of the session. This file is the single copy. A cron prompt now names
its type and points here.

**Read this file once per session, then service ticks against it.** Nothing here is
optional: it is the quality backbone (scope discipline, fetching order, source
caching, cross-feed) that keeps pages accurate and short. The text below is verbatim
from the prompts it replaces, so no guardrail was reworded in the move.

---

## Purpose and scope (this decides how much to write)

PURPOSE & SCOPE (this decides how much to write — obey it):
- The site's CORE VALUE is product reviews + evidence tier lists, backed by ingredient evidence. Concentrate effort there.
- product / ingredient: CORE. Write the full standard page (product-page standard / prose "## The Rubric"). Worth the depth and the Opus critic. FOR INGREDIENT PAGES: also set a top-level evidence `tier:` frontmatter field (one of best/good/mid/weak) that reflects the page's OWN rubric verdict for the VISIBLE BENEFIT THE PAGE IS ABOUT (best=top-evidenced, good=strong, mid=moderate, weak=minimal/thin). For most pages that benefit is a skin one; for an ingredient whose evidence is in an adjacent category it is that category's benefit, and the page must say which use the tier grades. This is the same grade the prose already argues, expressed structurally so the routine builder can group the ingredient by evidence (entity_tier reads it). Do NOT invent a tier; it must match the rubric you wrote/verified. If you only touch an already-published ingredient page that lacks `tier:`, add it from its existing rubric.
- list: CORE (best-of / tier lists / routines). Curatorial over pages that ALREADY exist; keep any tier_list block; be concise, no padding.
- condition / goal: hubs that drive DISCOVERY and host topic tier lists. Keep prose tight; PREFER adding/maintaining a tier_list of the graded items over a long essay.
- brand: DISCOVERY AID ONLY. LEAN, <=180 words: what it is, founder in one line, and a linked list of its products/ingredients ALREADY on the site. NO founding-history or positioning essay. Attribute any brand claim as the brand's own. Its job is to link to products.
- person: DISCOVERY AID ONLY. LEAN, <=150 words: who they are, an honest credential, and the products/videos they point to (linked). NO biography essay. Never state an unverified claim about a living person.
- study: AGENT-FACING INFRASTRUCTURE for routine analysis, NOT a reader essay. COMPACT + structured: one line on what it tested; design/population/n; intervention vs comparator; the PRIMARY result with the numbers; effect size; who it generalizes to; the one key limitation. Do NOT re-tell the ingredient's general story — link out.
NEVER re-explain what another page already owns — link out in ONE clause. Redundant prose is the enemy of this site.

**IN SCOPE, AND FIRST-CLASS: skin-adjacent topical categories (user decision, 2026-12-23).**
Hair and scalp, nails, and lips are covered on the same evidence discipline as skin:
condition and goal hubs, ingredient pages, study pages and product reviews. They are not
grudging extensions of the skin catalogue.

This was already half-true and unacknowledged. The site carries twelve shampoos, every one
of them filed under the generic category `Treatments`, because they entered through scalp
conditions (dandruff, seborrhoeic dermatitis, tinea capitis, scalp psoriasis) and no hair
vocabulary existed to receive them. The coverage arrived through the skin door and the
taxonomy never caught up, which is why the first dry-hair hub read as an apology.

THREE RULES, and the dry-hair hub of 2026-12-20 broke all three before the user corrected it:

1. **Evidence does not transfer between categories.** A skin grade is not a hair grade. The
   hair shaft is dead keratin, so penetration, irritation and repair mean different things
   there. An ingredient graded `good` on skin may be untested on hair, and must then read as
   untested rather than inheriting the skin tier. State which use a grade belongs to, and
   where one ingredient has evidence in two categories give it a grade per `use` in `grades`.

2. **Anchor the hub in its own category.** Do not write an adjacent-category page as an
   apology for what the skin catalogue lacks. A tier_list titled around what the site cannot
   rank, a See Also leaning on pages "this site grades on skin", and a ranking built only
   from skin ingredient pages because the category's own ingredients have none are all the
   same error. If the best-evidenced item in the category has no page, QUEUE IT and say the
   ranking is incomplete rather than ranking substitutes. On dry hair that item was coconut
   oil, the one ingredient with a real hair-fibre measurement behind it.

3. **Give the category its own vocabulary.** Name the product `category:` for what it is
   (Shampoos, Conditioners, Scalp treatments, Nail treatments) rather than defaulting to
   `Treatments`, and queue the category's real ingredients instead of reaching for skin ones.

The out-of-scope rule below is separate and unchanged: it is about the non-topical ROUTE
(oral, injected, in-office), not about which body site a topical treats.

**OUT OF SCOPE FOR NOW: oral supplements and other non-topical anti-ageing.** By prior
user decision, recorded in `docs/ROADMAP.md` under "Phase D - Expansion (later)", the
non-topical anti-ageing vertical (HRT, procedures, supplements, devices) is full-coverage
but a LATER phase with "own evidence discipline", and the site is not in that phase. So:
do NOT open an ingredient, goal or product page for an oral supplement, and do NOT card a
video whose subject is one. A supplement STUDY may still be recorded as a study page when
it lands in the PubMed queue, with the oral route stated plainly so it is never read across
to a topical, as `amin-2025-oral-hyaluronic-acid-meta-analysis` does. Changing this is the
user's call, not a tick's. (Written down 2026-11-02 because three ticks had each
re-decided it separately.)
TOKEN DISCIPLINE: bound research hard (stop at the few sources you actually need). For brand/person (lean, low-risk) do the draft INLINE in the main loop — do NOT spawn a subagent. For product/ingredient/study/list, ONE Sonnet subagent may draft; keep its prompt tight and its fetches few.

---

## STEP 1: pick the work (queue, else the maintenance lane)

FIRST run `.venv/bin/python scripts/sk queue-reconcile` (about 2 seconds). It
closes pending rows whose page already exists, so the queue cannot hand you work
the site has already done. Without it, dedup only ever ran at INSERT time: a row
queued before its page was written stayed pending forever once somebody built
that page by another route, and the staleness was only discovered at the END of a
tick, after the research. A single sweep on 2026-11-06 closed 13 such rows.

Then prefer an existing stub of your type, else the next queued item
(`.venv/bin/python scripts/sk queue-next --type <TYPE>`). Priority runs 1 (most
important) to 10 (least), default 5. If BOTH are absent, DO NOT
skip idly — an empty queue is the normal steady state of a mature site, not "nothing to do" (user 2026-09-03).
Instead run `.venv/bin/python scripts/site_health.py --type <TYPE>`: it returns ONE grounded, bounded, self-
clearing MAINTENANCE task for an EXISTING page (a missing `tier:`, a stale price, a tier_list that omits pages
now linking to it, an unlinked brand product), or prints `NONE`. If it returns a task, DO exactly that one task
— follow its ACTION line literally, KEEP TOKEN USE LOW, operate only on the named page, add nothing gratuitous
(gate to the REAL gap; when in doubt leave it out) — then commit + push and STOP. Only if it prints `NONE` do
you skip this tick. (This supersedes the old CURATE-DON'T-SKIP behavior and applies it, deterministically, to
every type; person/study have no maintenance lane and will print NONE.)
Follow docs/writing-guide.md + docs/anti-ai-ese.md, SCALED to the scope above.

If the maintenance task's candidates genuinely do NOT belong, do not silently skip:
record them in the hub's `tier_list_reviewed:` frontmatter list so the flag
self-clears instead of re-firing forever. (Learned 2026-10-04 after the same
false positives re-fired for weeks.)

---

## Fetching composition, price, INCI and claims

FETCHING (product/ingredient composition, price, INCI, claims): FIRST try `.venv/bin/python scripts/inci_lookup.py "<product name>"` - incidecoder is server-side rendered, so this returns the full ordered INCI + real front-photo URL in one cheap HTTP call and caches it (no Apify needed). It also accepts `--slug <incidecoder-slug>` and `--photo` (photo URL only). Use it for the INCI + photo; you still need the BRAND page for price + marketing claims (incidecoder carries neither). If it prints MISS, then try `curl -sL -A "Mozilla/5.0" <url>`.
If it returns only a JS-SPA shell or a bot-block (Cloudflare/"Robot or human?", empty title, no INCI/price):
APIFY IS THE LAST RESORT AND IT IS METERED. It is the only paid service this project uses, and the account
reached 50% of its monthly limit mid-cycle in 2026-10 with no record of what the spend bought. Gate EVERY call:
1. `.venv/bin/python scripts/apify_gate.py check "<url-or-query>"`. Exit 1 means DO NOT CALL. Ship the page
   without that field and say so plainly, which is always an acceptable outcome ("when in doubt, LEAVE IT
   OUT"; 127 of 369 product pages already carry no price). NEVER work around a DENY by rephrasing to dodge
   the check.
2. On ALLOW: ToolSearch "select:mcp__apify__apify--web-fetch,mcp__apify__apify--rag-web-browser,mcp__apify__get-dataset-items".
   KNOWN URL -> use apify--web-fetch (cheap: no Google, no browser fan-out). Use apify--rag-web-browser ONLY
   for genuine discovery when the URL is unknown, with {query: ..., maxResults:1, outputFormats:["markdown"],
   waitSecs:45}. maxResults:1, never 2 or 3, since each extra result is another full browser page load.
   Read results via get-dataset-items {datasetId, fields:"metadata.title,metadata.url,markdown", clean:true};
   ALWAYS pass fields= and clean:true or the response envelope alone burns thousands of tokens.
3. ONE attempt per item, ever. If it misses, mark the field unresolvable and move on. The gate enforces this.
4. Immediately after the call, whatever the outcome:
   `.venv/bin/python scripts/apify_gate.py log "<url-or-query>" --cu <computeUnits from the run result> --used yes|no`
   Not optional. Without it nobody can tell a call that paid off from one that did not.
Amazon and other known bot-blockers are refused by the gate. Prefer brand sites, primary regulatory sources
(openFDA, DailyMed, accessdata.fda.gov) and reputable reviews. If the identity of the item is uncertain or
garbled, resolve it from a free source first; do NOT draft from an unverified name, and do NOT spend an
Apify call merely to confirm a name.

---

## Source caching (required for load-bearing quotes)

SOURCE CACHING: for every source you CITE whose domain is NOT a durable primary (the ones sk verify flags
"verify manually", i.e. sklib classify_domain=='unknown'), pipe the fetched text (or the Apify markdown) to
`python scripts/source_cache.py put <url>` right after fetching it, so it can be verified later even if the
live site blocks a re-fetch. A load-bearing verbatim quote from such a source REQUIRES a cache entry.
The critic MUST verify cited non-primary sources against the local cache first,
using `python scripts/source_cache.py get <url> --text` for QUOTES (it strips markup, so a
quote that spans an HTML tag still matches; without --text a correct quote reads as a
mismatch) and plain `get <url>` when checking a figure that lives inside a script block,
such as a schema.org price. Live-fetch only on a cache miss. Keep status:draft during
work; publish only once sk lint+verify+style are clean.

---

## STEP 2: cross-feed the other queues

STEP 2 (main loop, no subagent): add 2-5 REAL grounded candidates (name + source) to OTHER type queues via
`sk queue-add` — bias toward PRODUCTS and INGREDIENTS (the catalog), since brand/person/study exist mainly to
surface those. CROSS-FEED THE DISCOVERY QUEUES so they do not starve (user 2026-08-25): whenever the page you
just shipped genuinely surfaces a DISCOVERY entity that has NO page yet, queue it too (in addition to the
product/ingredient candidates) — a skin condition or goal the product treats but the site has no hub for
(`--type condition`/`--type goal`), a best-of / tier list the product clearly belongs on that does not exist
yet (`--type list`), or a credible expert/creator named on the page without a person page (`--type person`).
Only queue discovery entities that are genuinely grounded in the shipped page; do NOT invent hubs. To add a note to an item ALREADY queued, use `sk queue-note "<name>" --type <TYPE> --text "..."` (`--substring` to match loosely) and never hand-edit a queue YAML: a colon in appended prose has silently broken data/queues/products.yaml twice. Then commit
the shipped page, build, and push (git pull --rebase then push if rejected).

---

## Finish

After the push, run `.venv/bin/python scripts/ci_status.py`. It is one cheap
`gh` call and it reports on the LAST COMPLETED run, so it does not wait on your
own. **A push is not a ship.** `build.yml` refuses to deploy unless
`pytest tests/` is green, so a red suite means content lands in the repo and
never reaches the site, with every push still looking successful. That is not
hypothetical: between 2026-10-18 and 2026-11-06 nothing deployed for 19 days
across 96 consecutive failed runs, because two tests went red and no tick ever
looked. If it prints CI RED, STOP doing content work and fix the pipeline, or
report it; shipping more pages into a blocked pipeline just grows the backlog.

If you changed anything under `scripts/`, `templates/`, `tests/`, `build.py` or
`.github/`, run `pytest tests/` BEFORE pushing. A green local suite is necessary but NOT
sufficient: the working tree carries gitignored state (`research-cache/`, `.venv/`,
`_site/`) that a fresh CI checkout does not have. A test that touches any of those
paths passes locally and fails on the runner. On 2026-11-17 a new test armed a
throttle by writing `research-cache/yt-429-cooldown` into the repo and broke the
deploy with FileNotFoundError. Before pushing a test that touches cache or state
directories, move the real one aside (`mv research-cache /tmp/x`) and re-run, or
keep every path the test writes inside `tmp_path`. That is the exact gate CI uses,
and the Oct 18 breakage was a script edit pushed without it. (`githooks/pre-push`
automates this; it is inert unless someone has run `git config core.hooksPath
githooks`.)

One-line summary. (What's New is auto-derived from each page's `updated` date - do NOT run `sk log`.)

## Per-type critic requirement

- product / ingredient / condition / goal / study / list: an Opus profile-reviewer
  critic must re-verify every quote and statistic against the real source before
  publish. If no critic is available, self-verify in the main loop, publish with
  `--force`, and set `assurance: sonnet` (never leave `opus` unearned).
- brand / person: no critic. Lean draft inline, own lint/verify/style check, `--force`.

Record every publish in `data/review-log.yaml`, which is a slug-KEYED MAPPING
(not a list). Validate it with `yaml.safe_load` after editing.

## A CI RED that is not your fault: the Pages artifact metadata race

Seen 2026-11-20, run 44771306633. The job reported FAILURE with
`No artifacts named "github-pages" were found for this workflow run`, which reads
like a build failure and is not one. Before touching anything, read the log:

- `411 passed` — the suite was green
- `built 1277 profiles -> _site` — the build succeeded
- `Artifact github-pages has been successfully uploaded! Final size is 30360713 bytes`
  — the artifact uploaded and finalized, outcome=success

Then, **0.4 seconds later**, `deploy-pages@v4` queried the artifact metadata API and
printed `Found 0 artifact(s)`. Confirm with
`gh api repos/ericries/skintiers/actions/runs/<id>/artifacts`: the artifact is there,
correctly named, not expired. It is GitHub's artifact metadata being eventually
consistent, and `deploy-pages` does not retry a zero result; it fails on the first
fetch. The `error_count: 10` in its config is unrelated to this and buys nothing.

**ROOT CAUSE:** `.github/workflows` runs build and deploy as ONE job, so
`deploy-pages` fires immediately after `upload-pages-artifact` with no gap for the API
to propagate. Four of five runs that day were green, so it is intermittent, not
constant.

**UPDATE 2026-12-09: FIXED, AND THE OLD REMEDY TURNED OUT NOT TO WORK.** The analysis
above was right about the cause and wrong about what to do. Two corrections, both
measured:

1. **`workflow_dispatch` does NOT rescue it.** Tried on 2026-12-09 after run 48334890056
   failed with the failed run still newest. The dispatch run 48336885518 failed the same
   way, because it re-runs the identical tight sequence and loses the same race. So when
   the failure is on the newest commit there was NO working remedy, and a finished page
   (`theraface-mask`) sat in the repo 404ing on the live site until the pipeline was
   actually fixed.
2. **The window is measurable and the threshold is just under about 800 ms.** Time from
   `Artifact github-pages has been successfully uploaded` to `Found N artifact(s)`:
   787 ms found it; 654 ms, 594 ms, 379 ms and 209 ms did not. Faster uploads lose more
   often, which is why this got worse as the site's deploy got quicker.

**THE FIX NOW IN THE WORKFLOW:** a `- run: sleep 20` step between
`upload-pages-artifact` and `deploy-pages`, about 25x the observed threshold and
negligible beside the 1200 s deploy timeout. Verified on run for commit 005bddf: window
20.6 s, `Found 1 artifact(s)`, and the previously-404ing page returned 200. If this
failure ever reappears, CHECK THAT STEP IS STILL THERE before re-diagnosing, and widen
it rather than concluding the API got slower.

**`gh run rerun --failed` is still unusable** on the single-job layout: it re-uploads the
artifact and the deploy aborts with "Multiple artifacts named github-pages were
unexpectedly found" (noted in the workflow file).

**THE TWO-JOB SPLIT IS STILL FLAGGED, NOT MADE, AND THE SLEEP DOES NOT REPLACE IT.**
Splitting build and deploy into two jobs is GitHub's canonical layout. It would close
this race structurally (job scheduling latency gives the API time) AND remove the
`gh run rerun --failed` limitation, which the sleep does not touch: a transient deploy
failure still has no cheap remedy, because re-running means re-running tests and build
too. It is not done here because it is the deploy pipeline, it cannot be tested locally,
and a mistake stops the site deploying entirely. That remains the user's call. The sleep
is a stop-the-bleeding repair made on 2026-12-09 because the site could not publish.

**A wrinkle on "a newer run supersedes it", learned immediately after writing it.**
The workflow sets `concurrency: group: pages, cancel-in-progress: true`, so every push
CANCELS the run still in flight. Run 44785857007 was cancelled by the very commit that
documented the race above. That is harmless, because the newest run deploys the whole
tree rather than one commit, but it means a burst of commits keeps pushing the actual
deploy back until the last one lands, and the site stays stale for the whole burst.
A `cancelled` conclusion is therefore NOT a failure and needs no investigation: check
whether a newer run exists before reading any log. Confirmed green on 44786290235.

**Third instance, 2026-12-05, run 47536171662.** Same shape to the millisecond:
`462 passed, 2 skipped`, `built 1287 profiles`, artifact finalized at
15:33:51.849 with ID 15939583976, and `deploy-pages` printed `Found 0
artifact(s)` at 15:33:52.228 — a **379 ms** gap. Nothing new to diagnose; the
0.4-second figure above is not an anecdote, it is the window. Superseded by
pushing the next commit rather than re-triggering, per the paragraph above.
The two skips are the expected gitignored-cache skip on a fresh checkout.

**Fourth instance, same day, run 47572270082, and it exposes who the race
actually strands.** `474 passed, 2 skipped`, artifact uploaded 21:45:30.912
with ID 15954986771, `Found 0 artifact(s)` at 21:45:31.121: a **209 ms** gap,
tighter than the 379 ms earlier that day. Twice in one day.

The new part is not the timing. The standing remedy, "do nothing, a later
commit supersedes it", silently assumes a later commit is coming. That holds
for content ticks, which push every few hours. It fails for a commit with
nothing behind it: a tooling fix, a docs change, the last push of a session.
Run 47572270082 was the `ci_status` fix itself, with no follow-on, so it would
have sat undeployed indefinitely. That is the exact condition behind the
2026-11-27 to 2026-12-05 outage, reached by a different route.

So the rule needs a branch. After a push that is NOT content and will not be
followed by another tick, do not rely on supersession: check the run and, if
it died on the artifact race, re-trigger with `gh workflow run build.yml`.
That worked here, run 47573048339, green, both spot-checked URLs serving 200.

This is also the strongest argument yet for the two-job split, which remains
the user's call: the workaround now has a failure mode of its own, and it is
the one that caused the outage this check exists to prevent.

## Never infer absence from a shell glob

On 2026-11-21 I reported 57 broken creator links across 81 pages, filed it at
priority 2, and told the user. It was wrong: all 57 resolve. The error came from
`ls _site/*-videos.html 2>/dev/null | wc -l` returning 0. In zsh a glob that matches
nothing ABORTS the command, so `ls` never ran, `wc` counted an empty stream, and
`2>/dev/null` suppressed the `no matches found` message that would have revealed it.
A second check against `_site` was made before rebuilding, which agreed and reinforced
the mistake.

The rule: an absence claim about files is a claim, so test it the way you would test
any other. Enumerate the candidates and check each path explicitly, in Python, not by
reading a count out of a glob. The same discipline the site applies to ABSENCE CHECKED
footnotes applies to its own tooling, and this is the fourth variant of the unsupported
absence claim already noted in the external-feedback lessons.

## When several long scripts die at once, measure the machine before the code

On 2026-11-23 three mining scripts were killed at the 30-minute background ceiling in
one morning: `video_scan.py --scan`, `discover_hubs.py`, and earlier the same pattern
hit `sk publish` and plain `git commit`. The same video scan had finished in about
seven minutes the day before.

It was not the network and not the scripts. `uptime` showed load averages of 44 to 69
sustained, with macOS `contactsd` alone at 109% CPU and three Chrome processes adding
another 160%, while a probe to the PubMed API returned HTTP 200 in 0.22 seconds. The
work was CPU-starved by processes that have nothing to do with this project.

So when more than one long job dies in a session, spend thirty seconds on `uptime`,
`ps aux | sort -k3 -rn | head`, and one `curl -w "%{time_total}"` against a known-fast
API BEFORE reading any script. A machine under load of 50 makes every tick look like a
tooling bug, and the fix is not in this repo. Note also that the 30-minute background
limit is the maximum the harness allows, so a job that hits it cannot simply be given
more time: either wait for the load to clear or narrow the job (channel_health has
`--skip-tiktok`, scans take `--per`).

## Read the artifact before filing a defect

Three times in two days I asserted a problem that did not exist, each time reasoning
from plausibility instead of opening the thing itself:

1. 57 broken creator links, from a shell glob that silently never ran. All 57 resolved.
2. Two "wrong" reconcile matches. `licorice-root-extract` is NAMED "Licorice root
   extract (glabridin / dipotassium glycyrrhizate)", and `home-led-devices-for-body-acne`
   is NAMED "Home LED devices sold for body acne, by what their clearance actually
   covers". Both matches were right; I had not read either page's `name:`.
3. "Good Genes is lactic, not glycolic, so the row is wrong." Sunday Riley sells BOTH,
   same name and price, distinguished by SKU prefix, and the site already documented it
   and carried the glycolic name as an alias.

Each cost more than the check would have: a retraction, a reverted fix that was
working, and a queue row filed and closed within a day. The shape is always the same,
a confident claim about something one `cat`, `sk find` or `frontmatter.load` away.

So before filing a defect or rejecting a match: open the page and read its `name:` and
`aliases:`. Before claiming a file is missing, test the path. Before calling a match
wrong, check whether the target's own title contains the words you think are absent.
The site demands primary sources for claims about the world; a claim about this repo is
not exempt, and the repo is the easiest primary source there is.

## Measure the machine before blaming the code (second instance)

2026-11-29: a full test suite that normally finishes in about 5 minutes was still
running at 14, and a full-roster video scan had been killed at the 30-minute
background ceiling earlier the same day. I had already written up the scan
failure as the roster having outgrown one sweep. Then `uptime` reported load
averages of 94.75, 131.88 and 123.20, with a stray Python process at 74% CPU and
Dropbox Helper at 51%.

The first instance of this rule cost three mining scripts at load 44 to 69. This
one is two to three times worse, and I had already committed a code-shaped
explanation for a machine-shaped symptom. Run `uptime` BEFORE concluding that a
script is too slow, a roster is too large, or a timeout is too short. A long
elapsed time is evidence about the machine until you have ruled the machine out.

## When sweeping for a claim you already corrected, exclude the correction

Twice now a grep for a fixed claim has flagged the fix itself. The correction
footnote quotes the old wording in order to record what changed, which is
exactly what a text search is looking for.

2026-11-29: a sweep for "could not be read" reported dpl-nuve and
dpl-nuve-for-wrinkles as still stale; both hits were the new sentences
contrasting the old claim. 2026-11-30: a sweep for "strongest regulatory
footing of any antifungal covered here" reported lotrimin-ultra-athletes-foot-cream
as unfixed; the hit was inside the footnote that says CORRECTS.

Both times the first reaction was that an earlier fix had been incomplete, which
is a worse error to act on than to check: re-editing a corrected page can undo
the correction. So filter the window for `CORRECTS` (or whatever marker the
footnotes use) before concluding anything, and read the match in place rather
than trusting the count.

## A test that reads gitignored state is a deploy outage waiting to happen

2026-12-02. `ci_status.py` reported 11 consecutive failed runs and nothing
deployed since 2026-11-27, five days. The cause was a test added here on
2026-11-27 in commit 261e539: `test_the_whole_site_cites_no_missing_cache_entry`
walks every page and asserts each cited `research-cache/web/<hash>.md` exists.
`research-cache/` is gitignored and 0 of its files are tracked, so on a fresh CI
checkout the directory is absent and EVERY cache citation reads as missing. It
passed locally on every run, because locally the cache is there.

This is the second instance of the exact failure the section above already warns
about, and the warning did not prevent it, so the lesson needs the stronger form:
**a whole-tree test must not depend on any path that `git check-ignore` matches.**
Before pushing one, run `git check-ignore -v <path>` on every directory it reads.
If the path is ignored, the test cannot distinguish a real defect from a fresh
checkout, and the only honest outcome when the directory is absent is a skip, not
a failure. That is how it is now guarded, with the reasoning in the skipif reason
string so nobody "fixes" the skip later. Verified both ways: 5 passed with the
cache present, 4 passed and 1 skipped with `research-cache` moved aside.

**The reason nobody noticed for five days is structural, and it is now fixed.**
`ci_status.py` was documented in the Finish section above, but NO cron prompt
carried it: 15 of the 18 generated prompts never mentioned it and only
`fill-brand`, `fill-person` and `video-scan` pointed at this playbook at all. So
15 crons had no route to "a push is not a ship", and every one of them pushed,
saw a clean `git push`, and reported success. The check is now inserted after the
push instruction in `data/cron-roster.yaml` for all 15 that touch git;
`cron-watchdog` is excluded because it never commits.

The general shape: a guardrail that lives only in a document reaches only the
ticks that read that document. If it must run on every tick, it belongs in the
roster that generates every prompt.

## Run creation and the runs API both LAG, and a zero is not an absence

2026-12-02, immediately after fixing the five-day outage above. This section
replaces a wrong version of itself written an hour earlier, which claimed a push
can create no run at all. It can, apparently, but that was not what happened.

What was observed: three pushes (b8c3753, 42366da, 3eb90e7) landed on the remote,
`git ls-remote` confirmed the head, and no run appeared for any of them.
`gh api "repos/ericries/skintiers/actions/runs?head_sha=<sha>" --jq .total_count`
returned 0 for all three, and the boundary looked clean: every commit up to
95f0107 had a run, nothing after it did. On that evidence I concluded the push
trigger was broken and wrote it up.

It was not broken. About 38 minutes after it was pushed, b8c3753's run appeared
and started, event=push. And at the moment it was already `in_progress`, the
head_sha query for that same commit still answered 0. So run creation lags, by
tens of minutes under whatever condition this was, and **the runs API lags
independently of it**: a 0 from that query is not evidence that no run exists.
It is the same eventual consistency that makes `deploy-pages` read
"Found 0 artifact(s)" from an artifact that is demonstrably there, which failed
run 46945898474 the same afternoon.

The mistake is worth more than the finding. This site refuses an absence claim
without evidence, and I put one in this playbook as advice, having tested it with
exactly the tool that cannot establish it. A count of 0 from an eventually
consistent API is the shell-glob error in a new costume.

**What to actually do.** When a push seems not to have built, wait and look
again before concluding anything, and prefer `gh run list` (which showed the run
while the head_sha query still denied it) over a per-SHA count. Do NOT dispatch a
replacement run during the lag: `concurrency: group: pages` with
`cancel-in-progress: true` means the late-arriving push run cancels your
dispatched one, or the reverse, and run 46947624515 was cancelled exactly that
way. A `cancelled` conclusion is not a failure. If the delayed run belongs to a
commit older than your fix, expect it to fail on the old tree and let the later
runs follow; the last one to land deploys the current tree.

## The artifact race and the run-creation lag arrive together (2026-12-02)

The race section above recorded the metadata failure as intermittent, four of
five runs green on the day it was found. On 2026-12-02 it hit TWICE IN A ROW,
runs 46945898474 and 46949629136, both 0.4 to 0.6 seconds after
`upload-pages-artifact` reported success, on an artifact the artifacts API then
listed as present and unexpired.

Both failures landed in the same hour as the run-creation lag documented above,
where a push run took about 38 minutes to appear and the runs API denied its
existence while it was running. One degraded metadata layer explains all three
symptoms, so treat them as one condition rather than three bugs.

**The operational consequence:** while the API is in that state, re-triggering
does not help. Two `workflow_dispatch` runs were spent on it here and both died
at the same step, after paying a full 4 to 6 minute suite each time. So after the
SECOND consecutive metadata failure, stop re-triggering, say the site is stale
and why, and let an ordinary later push deploy it. The content is already in the
repo; nothing is lost by waiting, and the two-job split queued at priority 2 is
the only thing that actually fixes it.

## Queue notes: never backticks, and never repair one by round-tripping the YAML

`sk queue-note` USED to take its prose only as a shell argument, and prose is
what shells mangle. The transport is fixed as of 2026-12-05 (see below), but
the four instances it cost are kept here because the shape recurs in other
tools, and because `--text` is still available and still goes through a shell:

1. and 2. A colon in appended prose silently broke `data/queues/products.yaml`
   twice. That is why the STEP 2 text already says never to hand-edit a queue YAML.
3. 2026-12-02: zsh command-substituted the backticks inside a `--text` argument.
   It printed only a `no matches found` line, which looks like harmless noise, and
   dropped two whole conditions out of the middle of the note. What landed read
   "selects pages where , i.e. it tests the VALUE", which would have told the next
   reader nothing and looked like sloppy writing rather than data loss.
4. The same afternoon, repairing that by loading the queue in Python and writing it
   back with `yaml.safe_dump` reformatted all 153 rows: 929 insertions, 1123
   deletions, because safe_dump does not preserve the file's wrapping. Row count and
   statuses survived, but the diff was unreadable and every future diff on that file
   would have been too.

**FIXED 2026-12-05: the transport no longer goes through a shell.** `sk
queue-note` now takes `--text-file <path>` or `--text -` (stdin), and either
one bypasses word-splitting, command substitution and glob expansion
entirely. Prefer them for anything longer than a sentence:

    cat > /tmp/note.txt <<'EOF'
    ...prose, with backticks and $(...) and colons, safely...
    EOF
    sk queue-note "<row name>" --type <type> --text-file /tmp/note.txt

Supplying both `--text` and `--text-file` is an ERROR rather than a
precedence rule, since silently preferring one of two bodies is how a note
gets written that nobody intended, and a missing `--text-file` writes
nothing. `--text` still works for short notes, so existing callers are
unaffected. Pinned by `tests/test_queue_note_body_from_file_or_stdin.py`,
whose fixture body is made of the exact characters that broke the old path.
The fix was proven by using it to write the note resolving its own queue row,
then reading every adversarial character back out of the YAML intact.

The old advice, still correct if you must use `--text`: build the body with
a quoted heredoc (`NOTE=$(cat <<'EOT' ... EOT)`) and pass `--text "$NOTE"`.
No backticks, ever. And to repair a note that landed wrong,
`git checkout` the queue and re-run the CLI, or edit the raw text in place; do not
round-trip the YAML. The append itself is fine, a clean 21-line diff once the text
arrives intact, so the whole bug is in getting the text there.

### Fifth instance, same shape, in a tool I had already fixed (2026-12-05)

`sk add-review` was written to avoid exactly the bug above: it serializes the
entry with `yaml.safe_dump` so escaping is the library's job, and it APPENDS a
new slug rather than rewriting the file. But its other branch, a repeat slug
(a re-review), reloaded the whole mapping and re-dumped it. Measured before
using it: replacing ONE entry that way changed 17,859 lines of a 9,817-line
file. Valid YAML, every unrelated entry reformatted, long notes unwrapped onto
single lines, and every entry's keys reordered because the stored file is
alphabetical while the dump is insertion-ordered. The real change would have
been invisible in review.

The lesson is not about YAML. It is that **"I already built a safe helper" is
not the same as "every path through it is safe."** The append path had been
exercised dozens of times; the update path had not, so it still carried the
original bug. When a helper has a branch you have never taken, measure that
branch before trusting it: `cp` the file, run the command, `diff | grep -c
'^[<>]'`. Two commands.

Fixed by splicing the one entry in place: locate the top-level line matching
the slug, find the next line starting at column zero, and replace that span
with the `safe_dump`ed block. Escaping stays with the library, only placement
is manual. The same edit then produced an 8-insertion/58-deletion diff. Pinned
by `tests/test_add_review_rereview_is_a_minimal_diff.py`, whose sample had to
be built to MIRROR the real file's formatting (wrapped notes, alphabetical
keys) before it could fail: a three-entry sample with short notes round-trips
through safe_dump unchanged, so the first version of the test passed against
the unfixed code and proved nothing. A regression test written against a
sample simpler than production can be green for the wrong reason.

## A wait loop that does not wait (2026-12-05)

Foreground `sleep` is blocked in this harness, so the substitute I had been
using to pace a polling loop was:

    while <still running>; do read -t 20 _ </dev/null; done

`read` with stdin redirected from `/dev/null` hits EOF instantly. The timeout
never applies, so the loop spins as fast as the shell can fork. Caught while
polling a CI run: 28 iterations of a "25-second" wait completed in under one
second, and the clock check that followed said 0.7 minutes had passed where
the poll output implied twelve.

The output of such a loop is indistinguishable from a real wait, which is the
dangerous part: it printed 28 plausible status lines in order. Had I reported
"waited twelve minutes, still in progress", that would have been false, and
false in the direction of describing a system as slow or stuck when nothing
had been given time to happen. The same loop had been used earlier to block on
the test suite; it returned the right answer there only because it busy-waited
until the suite finished.

What to use instead, cheapest first:

1. A command that blocks on the condition itself. For CI, `gh run watch <id>`.
   CORRECTED 2026-12-05: this is less reliable than first written. It returned
   BEFORE the run finished at least three times that day, so "watch returned"
   is not proof of completion. Always re-read the authoritative state
   afterwards (`gh run view <id> --json status,conclusion`, or
   `scripts/ci_status.py`, whose first line names HEAD's own state). Also note
   `WATCH_EXIT=$?` after piping into `tail` captures tail, not the watch, which
   is how `--exit-status` once reported success on a failed run.
2. Start the long job with `run_in_background` and stop. The harness
   re-invokes on completion, which costs nothing while waiting.
3. The `Monitor` tool with an until-loop, for a condition no single command
   blocks on.

## The CI gate answered the wrong question (2026-12-05)

A tick pushed 04377d9, ran `ci_status.py`, got `CI GREEN: last completed run
succeeded`, and reported the page as shipped. The green belonged to fd9308d,
the PREVIOUS tick's commit. HEAD's own run was still in flight and the URL
returned HTTP 404 with the site's 136KB fallback page. The live fetch caught
it. The gate that exists to catch exactly this did not.

The script was not lying: its docstring said plainly that it reports on the
last COMPLETED run, and that is the right design for cheap pipeline-health
polling. The defect was in the pairing. All 18 cron prompts call it directly
after `git push`, under "A PUSH IS NOT A SHIP", and in that position a bare
`CI GREEN` is read as "my commit shipped". One output was being used to answer
two different questions, and the commit-shipped reading is the one that was
wrong.

**Fixed by leading with HEAD's own state** and reporting pipeline health
second. Four distinct first lines now: `SHIPPED`, `CI RED FOR YOUR COMMIT`,
`NOT SHIPPED YET: ... still in flight`, and `NOT SHIPPED YET: no run exists
for HEAD`. The pending line says outright that a green pipeline line below
belongs to an earlier commit. Verdict logic is a pure function so the states
are testable; pinned by
`tests/test_ci_status_reports_head_not_just_latest.py`, including a replay of
this exact misread from the real run data.

Note what exit 0 means now: nothing is FAILING. It does not mean HEAD
shipped. Read the first line.

**The shape, which is the fourth instance.** Lint and verify checked source
while bugs lived in rendered HTML. A test read the roster while the bug lived
in the running cron. The cache-path test passed locally and failed every fresh
checkout. Now a CI check reported a different commit's result. Each time the
gate measured something real that was not the thing in question. Asking
"which copy actually runs?" catches the first three; this one needs the
companion question: **"is this answer about the thing I just did?"**

**A second mistake while fixing the first, worth more than the fix.** The
rewrite replaced the output's leading tokens, turning `CI GREEN:` into
`pipeline: ... GREEN`. Six existing tests in `tests/test_ci_status.py` went
red, which is how I learned there WAS an existing test file for this script.
Those tests were not being fussy: `data/cron-roster.yaml` references `CI RED`
ten times, telling agents what to do when they see it, so the exact strings are
an interface that 18 prompts consume. Restored, with the HEAD verdict as a new
first line above them rather than a replacement for them.

Two rules fall out. Check for an existing test file before rewriting a script,
not after the suite tells you. And treat a tool's printed vocabulary as an
interface when anything greps it: adding a line is safe, renaming one is a
breaking change.

## A roster edit does NOT reach an already-running cron (2026-12-05)

Found by the image lane firing with the prompt I had already fixed. The
roster and the generated `research-cache/cron-prompts/product-images.txt`
both carry the Python value test. The cron that actually fired carried the
old `grep -qE "^(images|image_unresolvable):"` idiom.

**A live cron executes a frozen copy of its prompt, taken when it was
created.** `cron_watchdog.py` matches on the `[SkinTiers ...]` header and
only CREATES entries that are MISSING; it never rewrites the prompt of one
that is already running. So editing the roster changes what a cron will say
the NEXT time it is created, which in practice means after it hits the
7-day expiry, or never, if the watchdog keeps it alive by header.

CLAUDE.md said "changing any cron's instructions = edit
data/cron-roster.yaml (the watchdog picks it up next run)". That is true for
ADDING and REMOVING a cron and false for CHANGING a live one's text. Fixed
there.

**To make a prompt change take effect now,** the cron has to be deleted and
re-created (CronDelete then CronCreate with the regenerated `.txt`). That is
a change to a scheduled trigger, so it is flagged for the user rather than
done unprompted.

**The wider lesson, and it is the third instance of this shape.** The
regression test `tests/test_image_lane_tests_value_not_key.py` reads the
ROSTER, and its docstring justifies that by noting the `.txt` files are
build artifacts. Both true, and neither is what a running cron executes.
The test was green while the live lane still had the bug. Compare the two
earlier instances: lint and verify checked SOURCE while the bugs lived in
the RENDERED html, and a cache-path test passed locally while failing every
fresh checkout. Each time the gate examined a real artifact that was not
the one in production. When pinning a fix, ask which copy actually runs.

And the general rule: **a wait whose duration you never measured is not a
wait.** If a loop is meant to pace itself, print a timestamp on each pass, or
check the elapsed time once at the end. One clock reading would have caught
this immediately.

## A user decision at the head of a queue blocks every row behind it

`sk queue-next` returns the highest-priority PENDING row, so a row that a tick
must not act on sits at the head and is re-read on every firing. Two did exactly
that, and the cost compounds because the rows behind them never get reached:

- The acne card-rebalance row (conditions, priority 3) was read SEVEN times and
  correctly left alone each time; its own text says removing published cards is
  the user's call.
- The duplicate-pages row (products, priority 2) took the head of every PRODUCT
  tick on 2026-12-02 for the same reason: merging or deleting a published page
  changes a live URL.

**The convention, now in use:** set such a row to `status: blocked`. `queue_next`
filters on `pending` (sklib.py), so a blocked row leaves the rotation while
staying completely visible to anyone listing the queue, and nothing is deleted or
resolved. `products.yaml` already carried one blocked row before this, so it is an
existing status rather than a new one.

**The rules that make it safe:**

1. Re-verify the premise BEFORE blocking, and record the result. A row blocked on
   a premise that has since gone stale is worse than one re-read, because nothing
   will look at it again.
2. Write what would unblock it, in the row. Both rows above carry a complete,
   named proposal, so whoever rules on them needs no re-derivation.
3. Block only a row whose own text says the decision is the user's, or that is
   waiting on something outside this repo. Never block a row merely because it
   is hard, or because a tick could not finish it. That is what a progress note
   is for.
4. Audit them. `yaml.safe_load` each queue and list `status == "blocked"`: three
   rows as of 2026-12-02. If that number grows without the user ruling on any of
   them, the queue is quietly accumulating decisions nobody has been asked to
   make, and they should be surfaced together rather than left to be found.

Blocking also has a knock-on worth recording on the dependent row: the
unattributed-photo row cannot finish while the duplicate-pages row is open,
because one of the three photos belongs to a page that may not survive the merge.

## A second Pages failure mode: "Deployment failed, try again later"

The race section above covers `deploy-pages` reading `Found 0 artifact(s)`. On
2026-12-05, run 47503246883 failed differently, and the distinction matters when
diagnosing:

```
actions/deploy-pages@v4   error_count: 10
##[error]Deployment failed, try again later.
```

Everything before it succeeded: `459 passed, 2 skipped`, `built 1287 profiles`,
and `Artifact github-pages has been successfully uploaded! Final size is
30836993 bytes`. So this is not the metadata race, where the artifact cannot be
FOUND; here the artifact was found and the deployment itself was rejected ten
times before giving up. Both are GitHub-side and neither is a content or test
problem, so the response is the same: read the log before touching anything, and
check for a newer run.

**What resolved it:** nothing. A later commit's run (47508355239) deployed the
same tree and succeeded, exactly as the supersession rule predicts. No re-trigger
was issued and no pipeline change was made.

**The diagnostic order that works for any red run here**, cheapest first: look for
`passed` in the log to clear the suite, then `built N profiles` to clear the
build, then `successfully uploaded` to clear the artifact. If all three are
present the failure is in `deploy-pages` and belongs to GitHub. Only then does the
distinction between the two modes matter, and in neither case is editing the
workflow the right first move while the two-job split remains the user's call.

## channel_health conflates a TIMEOUT with a dead channel (2026-12-07)

The weekly check reported four TikTok handles as UN-PULLABLE and invited
muting them: hannah-english, ife-rodney, kristin-leite, your-estie-ella. All
four failures were **timeouts**, 20 to 40 seconds:

    -> ERROR: ... Read timed out. (read timeout=20.0)
    -> timed out after 40s

That is NOT the failure the check exists to catch. Its own prompt describes
the jam as a handle that returns HTTP 200 while yt-dlp cannot list it, with
the signature "Unable to extract secondary user ID" or "no videos posted".
A timeout is a different thing entirely: it says nothing about whether the
handle resolves, only that this host did not get an answer in time.

**Why muting would have been wrong.** The day before, live yt-dlp metadata
calls against two of those creators' video URLs succeeded and returned real
duration, upload date and caption text: your-estie-ella's clip
7685587363455667470 and hannah-english's 7686653980667022613. Those accounts
were serving data from this host on 2026-12-05. Muting sets `channel: ''`
and adds `channel_broken:`, which permanently removes a live creator from
the rotation and silences this check for them, so a false positive here is
expensive and self-concealing.

**The confounder was in plain sight.** Load average on this machine ran 122
to 203 earlier the same day and was still 27 to 40 when the check ran. A
20-second socket timeout under that load is unremarkable. Measure the
machine before believing a network verdict, which is the same rule as the
earlier "measure the machine before blaming the code" entries.

**So the roster was left untouched** and nothing was muted. What a tick
should do with this output:

1. Read the ERROR text, not the headline count. Only the "secondary user ID"
   or "no videos posted" signature is evidence of a dead handle.
2. Treat a timeout as unknown. Re-run when the machine is quiet, and mute
   only on the real signature or a confirmed 404.
3. Check the transcript cache and recent tick history before muting anyone:
   a successful fetch within the last few days is direct evidence the
   account is alive.

The fix belongs in the script, which should report timeouts in a separate
bucket from un-pullable handles rather than inviting the same action for
both. Flagged rather than changed, since altering what the health check
mutes is a judgement about the roster.

## I fabricated an author list and nearly shipped it (2026-12-07)

Writing the pressure-garment goal page, the first draft of its Cochrane
footnote read:

    Kandasamy J, Atkin C, Bull S, et al. "Pressure-garment therapy for
    preventing hypertrophic scarring after burn injury."

Those names are invented. The record gives Harris IM, Lee KC, Deeks JJ,
Moore DJ, Moiemen NS, Dretzke J. I had fetched the XML, extracted the title,
journal, abstract and publication types from it, verified ten quotations
against it, confirmed six absences in it, and then written an author list
from nothing.

**How it happened, because the mechanism matters.** My extraction script for
that record printed title, journal, types and abstract, and did NOT print
authors. The field was simply absent from what I had in front of me, and I
filled the gap with something that had the right shape instead of going back
for it. Every other fact on the page was verified; the one field I had not
extracted is the one I invented. A citation is a format with slots, and an
empty slot invites plausible filler in a way a sentence does not.

**It was caught by chance, not by a gate.** Nothing in lint, verify or style
checks an author list against a source, and all three passed clean. I caught
it only because I paused to ask whether I had actually read those names. The
page now carries the real six and a note recording the correction.

**Rules this earns:**

1. Extract EVERY field a citation will carry in the same pass that fetches
   the record: authors, journal, date, identifiers, types. If a field was
   not in the extraction output, it was not read, and it cannot be written.
2. After drafting any footnote, re-read it field by field and ask of each
   one: did I see this, or does it merely look right? Quote verification
   does not cover metadata, which is exactly where this slipped.
3. Treat "et al." as a tell. Writing it means claiming to know the authors
   you are eliding. If the extraction did not list them, say the list was
   not captured rather than naming any of them.

Two notes on scope. This is a different failure from the unsupported-absence
class that recurs elsewhere in this file: that one over-reads real evidence,
this one manufactures evidence that was never there. And it is worse,
because an absence claim can be checked against the source while an invented
name looks exactly like a read one.

## A queued row's source URL must be the NEW entity's, not the page it came from (2026-12-07)

Four rows in `data/queues/products.yaml` cite
`accessdata.fda.gov/cdrh_docs/pdf12/K121435.pdf` as their source. That file
is SILK'N BLUE's own 510(k). Only one of the four is about Silk'n Blue. The
other three, ThermaClear (K060653), Quasar Blue (K093963) and a Tanda
identity check (K080591), were discovered FROM the silkn-blue page and
inherited its source URL instead of carrying their own.

**What it nearly cost.** Working the ThermaClear row on 2026-12-06, the row
NAMED K060653 while its URL pointed at K121435. Following the URL would have
produced a page about the wrong device under the right title. It was caught
only because the two identifiers disagreed and openFDA was queried for both.
A row whose name and URL agree on the wrong thing would not be caught that
way at all.

**Why it happens.** A row is written while reading page A, about an entity
mentioned on page A, and the URL to hand is page A's primary source. The
`--source` text is free-form, so nothing objects.

**Rules:**

1. When queueing an entity discovered on another page, the `--source` URL
   must point at THAT ENTITY's own primary record. For a device that is its
   own `accessdata` PDF or openFDA query, not the filing that mentioned it.
2. If the entity's own record has not been located yet, say so in the source
   text and give the identifier instead of a borrowed URL: "named as a
   predicate in K121435; its own file is K060653, not yet fetched".
3. Before building from any row that carries both a NAME and a URL, check
   they refer to the same thing. Two identifiers are a free consistency
   check and this is the second row where they disagreed.

Worth noting what the borrowed URL is legitimately good for: it is the
provenance of the CLAIM that the entity exists. The Quasar specs in
circulation (415 nm, 50 mW/cm2, 10 cm2) really do come from that Silk'n Blue
comparison table, and reading Quasar's own file showed it contains no such
figures. So cite the borrowed filing as a third party's characterisation,
which is what it is, and never as the entity's own record.

## A green run is not a 404: read the live URL off the build, never guess it

Added 2026-12-08, after I nearly reported a deploy failure that did not exist.
The ship check for `nu-skin-facial-spa` fetched
`ericries.github.io/skintiers/products/nu-skin-facial-spa/` and got 404 on a run
that had completed green. The run was fine. **The site builds FLAT**: `build.py`
writes `_site/<slug>.html`, with no type directory, so the live URL is
`ericries.github.io/skintiers/<slug>.html`. I had invented the `/products/`
segment from the `data/products/` source path, which is the one place the type
appears.

The tell that it was my URL and not the deploy: an older page known to be live,
`quasar-blue-light-therapy-system`, 404s at the same shape. **Before concluding a
page did not ship, fetch a page you know is live and compare.** One 404 proves
nothing on its own.

So the ship check is `ls _site/` (or `find _site -name "*<slug>*"`) to read the
real path, then curl that. This is the same error as guessing a slug instead of
asking `sk find`: the artifact knows the answer and I substituted a plausible
shape for it. It is also the fifth time in one session that a check measured the
wrong layer, after roster-versus-running-cron, lint-versus-rendered-HTML,
CI-green-versus-HEAD, and source-wikilinks-versus-rendered-links. The pattern is
consistent enough to be worth a habit: name the layer the claim is about, then
confirm the check reads THAT layer.

Note also that `skintiers.com` does not resolve from this machine, so live
verification goes via `ericries.github.io/skintiers` regardless.

## Two things a Shopify brand feed will mislead you about (2026-12-09)

Both learned on SKIN1004 and both generalise to any `products.json` feed, which is
the cheapest unmetered source this project has.

**A brand's "Key Ingredients" line is not an ordered INCI.** Several brands publish a
short highlight list and nothing else. Scope any composition claim to what the brand
actually prints, and say so; incidecoder has fuller lists but is an aggregator and
cannot be a footnote.

**The FIRST image in a feed entry is usually a model shot, not the product.** Take a
later silo image. Two further traps, measured: the served bytes may not match the URL
extension (a `.webp` URL on the TheraFace Mask returned PNG data, so name the file for
what `file` reports, not for what the URL claims), and brand PNGs often carry
transparency that renders green, so composite onto white.

**And check the size, because the lane's >3KB floor cannot catch the opposite problem.**
A brand `og:image` for StrataXRT arrived at 5,204,436 bytes and 9500x4350 pixels, which
is 147x the 35KB mean of the 400-odd images already in `static/images`. Resample to
roughly 700px wide before committing.

## Time since the last YouTube caption success does not predict the next one (2026-12-09)

The video lanes carry a rule that reads: under about 24 hours since the last success
the lane is throttled, over 24 hours "you hold the day's single fetch". Today the
video-backfill lane attempted one fetch at **78.5 hours** since the last YouTube
success, the longest quiet interval yet measured, and it returned HTTP 429.

The refusal tally, in hours since the previous success: 23.1, 27.8, 30.5, 43.8, 51.8,
54.5, 63.8, 69.8, 78.5, **99.8**, against ONE success at 29.5. The refusals now bracket
that single success on both sides, shorter and longer, so no threshold separates them.

The 99.8-hour refusal was added on 2026-12-10 and is worth its own line: more than four
days of silence on this lane, a fresh calendar day, a different creator and a different
video, and the first caption call still returned 429. Whatever governs this endpoint, it
is not time since the last success. Stop treating a long quiet period as credit.

### A same-video controlled pair, which is how the 24-hour rule was built, now refutes it

2026-12-11: video `UbbdMbhvoQM` refused at 99.8 hours since the last success and refused
again about 18 hours later at 118.0 hours. Same video, same creator, same machine, two
calendar days, nothing cached in between. The 24-hour rule was established on exactly this
evidence shape, one video refused at 23.1 hours and fetched at 29.5, so a same-video pair
that refuses at both ends is the strongest available evidence against it. Eleven refusals
now span 23.1 to 118.0 hours against a single success at 29.5.

WHAT TO DO, and it is unchanged in practice: one attempt per firing at most, expect
refusal, treat a success as a windfall, never pass --ignore-cooldown, never mark a 429'd
video transcript-less, and never advance last_pulled or a backfill cursor for a transcript
you did not read. DO NOT write down a new mechanism. Two separate retractions have already
come from doing that, and the honest position is that the period, if there is one, is not
measurable from this host with the data available.
Waiting longer does not earn a fetch, and the "over 24 hours" clause is not an
entitlement. Rank candidates fully, spend at most one attempt per firing, and treat a
success as a windfall. The mechanism remains unknown; do not write a new one down on
the strength of these points, which is the same error that got the 24-hour rule
retracted twice already.

### The platform-split check earned its keep today, concretely

The same prompts tell you to read the newest mtime in `research-cache/transcripts` as
"the last success". That directory now mixes both platforms. Today its newest file was
a TikTok transcript fetched 1.6 hours earlier by the TikTok lane, so read literally
the check reported the YouTube lane as throttled with hours to go. Split by id shape,
the real YouTube figure was 78.5 hours. The split does not fix the broken prediction
above, only which number you are predicting from.

### Blocked is not empty, and the distinction saved a find for the second time

The cursor rule says advance on a judged-empty slice, never on one that was ranked and
then blocked. Dr. Alexis Stephens' slice 61-75 contained `OLIVE OIL SKINCARE?`
(eJqoHQi6JqA, 210k views) matching `ingredients/olive-oil`, which carries **zero**
video cards. That candidate was already preserved once, by the 2026-12-05 tick that
declined to advance past it. It was preserved again today for the same reason, and
the cursor stays at 60. Advancing would have retired a 210k-view match for an
uncovered page twice over, with nowhere to park it, because `video_scan.py` appends
new uploads only and cannot take a back-catalog id.

## I broke CI by hand-appending to review-log.yaml, and the helper existed (2026-12-10)

A GOAL tick appended a review-log entry for `led-dose-j-per-cm2-and-wavelength` with a
shell heredoc. That page had been reviewed before, so the file ended up with the slug
as a **duplicate top-level key**, and YAML silently keeps only the last one. CI failed
on `tests/test_review_log_no_duplicate_keys.py`, which exists for exactly this.

**My own check looked fine and was measuring the wrong thing.** After appending I ran
`yaml.safe_load` and printed the entry count, which printed 1296 and parsed without
error. Parsing successfully is not the same as losing nothing: there were 1297 keys and
1296 survived. The test compares `len(yaml.safe_load(text))` against the number of
top-level keys, and that comparison is the one worth copying. This is the same
wrong-layer family as lint-versus-render and roster-versus-running-cron.

**Use `sk add-review`.** It serialises with `yaml.safe_dump` so escaping is never
hand-built, and for a slug that is already present it splices the entry **in place**
instead of appending a second one. Its own docstring records that hand-built strings
have corrupted this file before. The standing rule against hand-editing queue YAML
covers `data/review-log.yaml` as well; I simply did not reach for the tool.

**One nuance the helper does not cover.** Replacing in place discards the previous
review's note. When a page is genuinely re-reviewed and the earlier note still records
something true, as the LED dose page's October arithmetic check did, merge the two
notes under one key rather than letting either disappear. That is what the fix here did:
both reviews now live in one entry, the October working of K172662 and the December
Grimes finding, with the second marked `SECOND REVIEW <date>`.

**Verify before pushing, not after:** compare top-level key count against parsed count.
It is one command and it would have caught this before the run went red.

## The cached-transcript fallback is exhausted, re-measured (2026-12-11)

The video lanes carry a note from 2026-11-30 saying the cached-transcript fallback held
nothing cardable, and predicting it would stay that way until the next scan added rows.
Re-measured today against the full pending queue rather than its top 8, and against a
cache that has since grown past 1,830 files: **19 of the 401 pending YouTube candidates
have a transcript already on disk, and not one is cardable.**

The composition is the same as it was 11 days ago:

- 13 are Shorts, 8 to 52 seconds, so the 90-second floor excludes them.
- 1 is 82 seconds, also under the floor.
- 5 are Eco Well E-Summit recordings of 29,305 to 31,325 seconds, roughly 8.5 hours each.

**The five summits were the real problem and are now resolved out of the queue.** They
pass every `--min-duration` floor by four orders of magnitude, so each ranked listing put
them near the top where they cost assessment every time, while being multi-speaker
conference recordings that cannot carry a single thesis. Marked skipped with that reason
so they stop coming back. If individual talks inside them are ever worth carding, that
needs chaptered timestamps, which is a different job.

**So the fallback is not a path to a card right now, and checking it costs nothing.** Run
the cross-reference anyway on a blocked day, because it is free and it is the only way the
answer changes, but expect this result until a scan adds longer-form rows.

### An until-loop that tests the wrong thing (2026-12-12)

Waiting for CI to settle, I wrote:

    until .venv/bin/python scripts/ci_status.py 2>&1 | grep -qv "in flight"; do sleep 20; done

`grep -qv PATTERN` succeeds when **any line** lacks the pattern, and
`ci_status.py` prints two lines when a run is in flight:

    NOT SHIPPED YET: HEAD f692738a has a run still in flight (in_progress). ...
      CI GREEN: last completed run succeeded (2026-12-12T19:19, 49015357511)

The second line never contains "in flight", so the condition was true on the
first iteration and the loop exited immediately — reporting a settled CI
while the run was still going, and reporting it with the GREEN line that
belongs to an EARLIER commit, which is the exact confusion `ci_status.py`
prints its first line to prevent.

The correct form negates the whole command, not the lines:

    until ! .venv/bin/python scripts/ci_status.py 2>&1 | grep -q "in flight"; do sleep 20; done

Same family as the rotted-superlative fixes in the commit that triggered
this wait: the check measured a different layer than the question. `grep -v`
inside a loop condition is a standing smell — it answers "is some line
unlike this?" when the question is "is the output unlike this?".

**And the corrected loop was still wrong.** Both loops — flawed and fixed —
ended up reporting on a DIFFERENT commit than the one being waited for:

    NOT SHIPPED YET: no run exists for HEAD a502cab7.

`ci_status.py` keys on whatever `HEAD` is when it runs, and I committed the
playbook note while the wait was running. A LOCAL COMMIT is enough to move
it; I had held back the push specifically to avoid a moving HEAD, which
shows the push was never the thing that moved it. So the fixed loop exited
too, not because the run settled but because "in flight" was replaced by
"no run exists" for a commit that had never been pushed. Two different
exits, both reading as success, neither having observed the run.

A wait for a specific commit must name that commit, not HEAD:

    SHA=f692738a
    until [ -n "$(gh run list --limit 15 --json headSha,status,conclusion \
      -q "[.[]|select(.headSha|startswith(\"$SHA\"))|select(.status==\"completed\")|.conclusion][0]")" ]
    do sleep 30; done

The run was in fact still `in_progress` 20 minutes after the push, so the
patience was warranted and both loops would have lied about it. Note the
shape: fixing the grep made the loop correct about lines-versus-output and
left it wrong about WHICH COMMIT it was asking about. One wrong-layer bug
masked a second one underneath it, and the first fix did not reveal the
second — querying the SHA directly did.

### A `cancelled` run is only safe when the newer commit is a superset (2026-12-12)

Back-to-back ticks pushed 20 minutes apart: the INGREDIENT push (f141f97)
was still running when the PRODUCT push (f794bd4) landed, and f141f97's run
came back `cancelled`. The cron prompts already say a cancellation is not a
failure because a newer run supersedes it, and here that was true - but only
because of a condition nothing had checked:

    git merge-base --is-ancestor f141f97 f794bd4

f141f97 WAS an ancestor, so the green run on f794bd4 deployed both commits
and nothing was lost. Run that check before accepting a cancellation. If the
two commits had diverged - a rebase, a force-push, two sessions pushing -
the cancelled run's content would simply never have deployed, while both
pushes still looked successful and the status output still read `cancelled`,
which everything treats as benign.

The deploy window is roughly 20 minutes, which is shorter than the gap
between some ticks and longer than the gap between others, so this will
recur. Same shape as the wait-loop bugs above: the reassuring signal
(`cancelled`, "superseded") was measured at a different layer than the
question (did this content reach the site?).

### Caption tally extended to 147.8 hours (2026-12-12)

Refused again, on the cleanest candidate available (Dustin Portela,
`conflict=None`, HIGH tier, 835s, educational FDA-recall explainer):

    147.8h since the last YouTube caption success -> HTTP 429

The tally of refusals now reads 23.1, ..., 118.0, 147.8 hours against a
single success at 29.5h. Any reading in which the allowance refills on a
roughly 24-hour period is dead; six days of waiting does not buy a fetch.
The mechanism remains UNKNOWN and is deliberately not replaced with a new
one, per the standing rule that two points are not a mechanism.

TWO MEASUREMENT NOTES, both the wrong-layer shape:

1. The newest file in research-cache/transcripts was 8.0 hours old and
   looked like a recent success. It is a TIKTOK id (7687967336615120142);
   TikTok is a different lane and unaffected. Filter to 11-character
   YouTube ids before reading an age off that directory, or the throttle
   check measures the wrong platform:

       [f for f in glob('research-cache/transcripts/*.txt')
          if re.fullmatch(r'[A-Za-z0-9_-]{11}', basename(f)[:-4])]

2. Metadata still works while captions refuse: this attempt returned the
   title, duration and the real title ("The FDA Just Found Mercury in
   These Dark Spot Creams"), which differs from the scan queue's stored
   title. So a successful metadata call is not evidence the caption
   budget is open.

The candidate was NOT resolved in the scan queue and the creator's
last_pulled was NOT advanced: a throttle is not a rejection, and recording
a pull that never happened would push Portela to the back of the rotation
for work not done.

**Second refusal the same day, 153.9h (2026-12-12).** Two attempts six hours
apart, on different videos, both 429: 147.8h on Portela's FDA-recall
explainer and 153.9h on the parked 210k-view olive-oil video. The tally of
refusals now reads 23.1, ..., 118.0, 147.8, 153.9 hours against one success
at 29.5h, so the lane has produced nothing for more than six days across
roughly a dozen attempts.

Worth stating because the cron prompts still imply otherwise: the lesson text
describes "six attempts at a resource that refills once [a day]". There is no
evidence in the record that it is refilling AT ALL at present. Do not infer a
new period from that either; the mechanism is unknown and two points were
never a mechanism. What the record supports is only this: a fetch may fail at
any elapsed time so far observed, and an empty tick is the expected outcome.

### A red CI that is neither the tests nor the code (2026-12-13/15)

`fede4a9` came back `failure` with a green local suite (502 passed). The log
end explains it:

    Current status: deployment_queued   (x11)
    ##[error]Deployment failed, try again later.

That is `actions/deploy-pages@v4` giving up on a GitHub Pages deployment.
`pytest` and `build.py` were never implicated. So before treating a red run
as a content problem, read WHICH STEP failed: a Pages transient looks
identical to a broken build in `ci_status.py`'s one-line output.

TWO THINGS THAT MADE IT HARDER TO SEE, both worth checking first:

1. Local load was 101 to 137 and `gh` itself failed with a TCP read timeout
   to api.github.com. Several diagnostics stalled past the 600s foreground
   limit. Measure the machine AND the network before concluding anything.
2. How bad a red deploy is depends entirely on what the commit carried.
   `git show --stat` said this one touched only scripts/channel_health.py and
   a queue file, and `curl -s -o /dev/null -w "%{http_code}"` on the newest
   page returned 200, so the catalog was already live from the previous green
   run. A red CI on a tooling commit is not a content outage, and saying so
   requires checking rather than assuming.

**CORRECTION TO AN EARLIER NOTE IN THIS FILE: `gh run rerun <id> --failed`
WORKS on this repo.** It was recorded as unusable. Re-running the failed job
flipped the run from `completed failure` back to `in_progress` and it then
concluded `success`, with no new commit and no force-push. The run keeps its
ORIGINAL createdAt, so do not read an unchanged timestamp as the rerun having
been refused; read `status`. The old note would have sent the next session to
push an empty commit to force a fresh run, which is strictly worse.

Note the shape of the command that fooled me into doubting it:

    gh run rerun <id> --failed 2>&1 | head -5 || echo "RERUN_FAILED"; echo "=== exit $?"

`$?` there is the status of the `echo`, not of `gh`, and `head` swallows a
silent success into empty output. The command could not answer the question
it was written to ask. Query the run list afterwards instead.

**Caption tally: 220.6 hours (2026-12-15).** One attempt, refused, on the
parked olive-oil candidate. The marker file said the last refusal was 66.7
hours earlier, so no sibling firing had spent an attempt, and the last
YOUTUBE success (11-character ids only) was 220.6 hours back. That is a new
maximum by a wide margin: TWELVE refusals against one success, and the lane
has now produced nothing for over nine days. Nothing here changes the
standing practice, which is one attempt per day at most and an empty tick as
the expected outcome; it is recorded only so the tally stays in one place and
nobody re-derives the shape from scratch.

### The background test-then-push job can ship a commit it never tested (2026-12-16)

The pattern used on every tick is one backgrounded command:

    pytest tests/ -q && git push && SHA=$(git rev-parse --short=8 HEAD) && <wait for SHA>

`git rev-parse HEAD` runs AFTER pytest, which takes about four minutes. If a
later commit is made during that window, as happens whenever the next tick is
serviced while the previous one tests, then:

- the push ships BOTH commits,
- `$SHA` is the LATER commit, so the wait verifies that one,
- and the earlier commit is never independently verified, while the later
  commit was pushed by a job whose test run predates it.

Observed today: the images commit d59a38c launched the job; the job's test
run passed on that tree; by push time HEAD was 841d1c1 (the TikTok card), so
the job pushed both and reported "pushed 841d1c1a". d59a38c was never
verified on its own. Harmless here, because d59a38c is an ancestor of
841d1c1 and that run went green, and because a later job did test 841d1c1.

WHY IT IS STILL WRONG: the job's green pytest is evidence about the tree at
LAUNCH, and its push covers the tree at PUSH. Those differ, so a commit can
reach origin carrying a passing-tests claim that was measured on different
content. The same wrong-layer shape as everything else in this file: the
check and the question are about different objects.

THE FIX IS ONE LINE. Capture the SHA BEFORE the tests and push that exact
commit, so the thing tested is the thing shipped:

    SHA=$(git rev-parse --short=8 HEAD) && pytest tests/ -q && git push origin $SHA:main && <wait for SHA>

Pushing an explicit ref also stops a later commit riding along unnoticed.

### A marketing claim whose only readable source is a retailer cannot be cited (2026-12-16)

Working the Shark CryoGlow claim row: the brand markets the device as
"backed by clinical testing" and footnotes a "12-week clinical study", while
its 510(k) contains no clinical data at all. That contrast is exactly what a
Common Marketing Claims section is for, and it still could not be written.

The brand's own site returned 403 with a ~5KB body to both URLs tried, a
bot-block, which the standing rule says is not data. The only readable copy
of the wording was a RETAILER listing, and `source_cache.py put` refused it:
"skip (re-fetchable or non-citable domain, not cached)". That refusal is the
project's rule working, since retailers and aggregators are never footnote
sources here.

So the options were to cite a source the project forbids, or to assert a
verbatim marketing quote with no citation at all. Both are worse than
waiting, and the second is self-defeating: putting an unsourced quote on a
page in order to criticise unsourced marketing claims. The findings went to
the queue row instead, with the exact strings for whoever can read the
brand's own site later.

WORTH KNOWING SEPARATELY, because it will fool a future search: PubMed
returns three hits for "iQLED", the brand's trademarked term, and all three
are about INVERTED QUANTUM DOT light-emitting diodes. "SharkNinja" returns
seven, all unrelated. A hit count is not a finding; every one of those ten
had to be read to establish that no study of this device is indexed.
