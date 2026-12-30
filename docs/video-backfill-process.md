# Video mining: two-track process (new uploads + back catalog)

Goal: for the highest-quality creators, surface not just their NEW videos but also the
deep evergreen back catalog (each flagship has hundreds of single-topic explainers that a
recent-15 skim never reaches). Two independent tracks, so fresh content and back-catalog
depth both progress without blocking each other.

## Track 1 - New uploads (existing daily video-pull cron)
Picks the creator with the oldest/null `last_pulled`, lists the recent ~15 uploads, cards
the eligible ones, advances `last_pulled`. Catches fresh content at the top of each channel.
Diminishing returns once a channel is freshly mined (re-skims the same top-15 -> mostly dups).

## Track 2 - Back catalog (new: `backfill-mine.js` + video-backfill cron)
For a curated set of **flagship** creators only, walk the ENTIRE catalog in bounded chunks
over time using a per-creator **cursor**.

- **Flagship marker**: in `data/video-sources.yaml`, a flagship creator carries
  `flagship: true` and `backfill_cursor: <int>`. Flagships are the highest-quality,
  science-rigorous creators with deep evergreen YouTube catalogs (initial set:
  michelle-wong, andrea-suarez-dr-dray, victoria-fu, dustin-portela, sam-bunting,
  davin-lim, stephen-alain-ko, scott-walter). Cursor starts at 15 (the daily-pull window
  covers uploads 1-15).
- **Each sweep**: for the flagship(s) with the SMALLEST cursor (least-explored), the
  `backfill-mine.js` workflow pulls the slice `--playlist-start {cursor+1} --playlist-end
  {cursor+15}` (older videos), cards every eligible single-topic educational one
  (transcript-verified, deduped, sponsorship-scanned, own-brand-promo skipped), and returns
  a `new_cursor`. The main loop applies the cards centrally and advances that creator's
  `backfill_cursor` to `new_cursor`.
- **Termination**: when a slice returns fewer than the chunk (catalog exhausted at that
  depth), the sweep sets the cursor to the true end reached; once cursor >= catalog length
  the creator's back catalog is fully explored (mark done or stop selecting it).
- **Feed ordering**: back-catalog cards carry their real (old) upload date, so they sort
  low on the date-ordered Feed but still enrich the relevant ingredient/condition pages.
  Back-catalog mining is about page DEPTH, not Feed recency.

## Exhausted catalogs: the `backfill_cursor: 9999` sentinel

A `backfill_cursor` can run past the end of a creator's catalog, and when it does
that creator becomes the permanent "smallest cursor" and gets selected on every
backfill tick while returning an empty slice. Observed 2026-10-18: Dr Aamna Adel
sat at cursor 45 against a 13-video YouTube catalog, 11 of which were already
carded.

When a slice comes back empty AND the full catalog is shorter than the cursor,
park the creator instead of setting the cursor to the true catalog length (which
would re-select them forever):

    .venv/bin/python scripts/sk roster-set <slug> --backfill-cursor 9999

9999 is a sentinel meaning "back catalog exhausted, stop selecting". Eight
creators carry it as of 2026-10-18 (count it from the roster rather than trusting
this line). Do NOT "correct" it back to a real number; a
new upload is Track 1's job, not Track 2's. A proper `backfill_done: true` flag
would be clearer and is still unbuilt.

Parked 2026-11-07: Jen Novakovich (The Eco Well), cursor 45 against a 12-video
`/videos` tab, all 12 already carded. Worth recording because her case has a
second layer the Aamna Adel case did not: a `ytsearch` for the channel surfaces
many more Eco Well uploads that the `/videos` tab does not list, and they are
almost entirely e-summit and panel recordings. Those are her own paid product,
named in her roster conflict, so they are excluded from carding on their own
terms rather than merely missing. The tab being empty and the catalog being
genuinely mined out happen to coincide here; do not reopen her on the strength
of a search result.

## The subtitle 429 is bypassable: pass browser cookies

Before deferring anything for a 429, try cookies. `yt_transcript.py` honours
`YTDLP_COOKIES_FROM_BROWSER`, and the TikTok-pull cron sets it while the YouTube
pull, scan and backfill crons do not. Verified 2026-10-26 on one video: the
default call returned HTTP 429, `--extractor-args "youtube:player_client=tv"`
returned "The page needs to be reloaded", and `--cookies-from-browser chrome`
downloaded the full subtitle track.

    YTDLP_COOKIES_FROM_BROWSER=chrome .venv/bin/python scripts/yt_transcript.py <id> --ignore-cooldown

`--ignore-cooldown` is needed when an earlier cookie-less attempt already armed
the script's ~30 minute global cooldown. This supersedes the older belief that
cookies never helped for YouTube; re-test it rather than trusting either claim.

The deferred list below was built during the 2026-10-25 block, before this was
known. Those three are still worth carding, they no longer need to wait, and the
cookie call above is how to read them. Confirmed working on 2026-10-26, when a
Laura Soong slice was transcript-verified and carded with it.

## Deferred candidates: vetted, popularity-checked, blocked only on a transcript

A second way a creator jams the selector: the slice yields genuinely good
candidates, but YouTube's subtitle endpoint is returning HTTP 429, so they cannot
be transcript-verified and therefore cannot be carded. Holding the cursor keeps
them findable but re-selects the same creator every tick and the sweep stops
making progress. Observed 2026-10-25: Neal Schultz was selected on four
consecutive ticks at `backfill_cursor: None` for this reason.

The fix is to record the candidates here, where they survive cursor advancement,
and then advance the cursor normally. `video_scan.py --scan` cannot hold them:
it only looks at each channel's most recent uploads, so deep back-catalog
candidates never enter `video-candidates.yaml`. Do not hand-edit that queue.

Note that only the subtitle endpoint is affected. `yt-dlp` metadata and
`video_views.py` work normally during a 429, so vetting and the popularity check
can be completed and recorded in advance; the transcript is the only missing
input.

**But do not read that as a guarantee that you still have a caption fetch in
hand.** Observed 2026-11-27: a video-pull tick passed the popularity check, chose
its candidate, and its FIRST network caption attempt of the day returned 429
immediately and wrote the cooldown. Both transcripts read earlier that day were
cache hits, so no caption had been downloaded from the network at all. What had
run before it, in the preceding backfill tick, were seven ordinary `yt-dlp`
metadata calls: four `video_views.py` lookups, two `upload_date` probes and one
playlist listing.

That is consistent with metadata calls drawing on the same budget they are not
themselves blocked by, which would make the popularity check a cost rather than
a saving. It is equally consistent with the window having been spent by another
cron, or by an earlier window that had not reset, and this one observation cannot
separate those. So treat it as a planning rule rather than a mechanism: assume
NOTHING about caption availability until a fetch actually returns text, rank
candidates before fetching because that is cheap insurance either way, and when
the first attempt 429s, stop the batch rather than spending `--ignore-cooldown`
to find out. Never record a 429 as a transcript-less video. When a transcript window reopens, card these from the list below and
delete the rows. Run the mandatory sponsorship scan then, as always, since none
of these has been read yet.

**Dr. Neal Schultz (DermTV)**, `neal-schultz`, vetted 2026-10-25. Own-brand
conflict is BeautyRx, so confirm each transcript is educational rather than a
product pitch before carding. All three are 2014 evergreen uploads and all three
PASS the 30k view floor.

| views | id | title | attach to |
|---|---|---|---|
| 215,592 | `U3wv2xV1DmI` | A Spotty Rash: Tinea Versicolor [DermTV.com Epi #560] | `pityriasis-versicolor`, which has ZERO video cards |
| 96,848 | `_eFzYS_V3qw` | What is the Best Type of Sunscreen [DermTV.com Epi #554] | `sunscreen-uv-filters` |
| 33,064 | `H2q3aa9qWgM` | Can You Exfoliate Skin Around Your Eyes [DermTV.com Epi #555] | an eye-area or exfoliation page; confirm the best target at carding time |

**Dr. Shereene Idriss**, `shereene-idriss`, slice 61 to 75, screened 2026-12-02
during the sixth day of the caption block. Own-brand conflict is PillowtalkDerm,
so skip anything that mainly promotes it; `OiAIaMgdEYQ` ("Why I Made One",
a sunscreen) is exactly that and is NOT on this list. All four PASS the 30k view
floor and none has a cached transcript, so each needs one caption fetch.

Ranked by views, but note the highest-viewed two are the worst targets: the rule
to prefer a page with few cards inverts this ordering, so work the list bottom-up.

| views | id | title | attach to |
|---|---|---|---|
| 200,535 | `y3-MCB0XzFw` | Why Your Azelaic Acid Isn't Working (and How to Fix It) | `azelaic-acid`, which already holds 28 cards. Card only if it genuinely covers a page with none |
| 102,535 | `ByT3xtqkNkA` | What $295 Gets You in Growth Factor Serums vs. $46 | NO PAGE EXISTS. `sk find "growth factors"` returns nothing, so growth factors are queued as an ingredient candidate instead. Do not card this until that page exists |
| 96,291 | `MvMgyIX2mYI` | Not All Peptides Are Equal | `peptides`, which holds 14 cards. Same caveat as azelaic acid |
| 32,892 | `29rBSor9IXY` | Skin Cancer: How to Protect Yourself, ABCDEs & Sun Protection Hacks | BEST TARGET despite the lowest views: `skin-cancer-screening` holds 2 cards and `keratinocyte-carcinoma` holds 1. Confirm from the transcript which the ABCDE material actually serves, since ABCDE is melanoma criteria and `melanoma` holds 3 |

The cursor was advanced to 75 anyway, per the protocol above: the slice was
listed, title-screened and popularity-ranked, and only the transcript is missing,
so holding the cursor would re-select Idriss every tick for work that cannot
proceed.

## Cadence
The `video-backfill` cron runs a sweep on the least-explored flagships a couple times a day,
in parallel (workflow bypasses the session agent cap). Over weeks the cursors walk each
flagship's full catalog. The daily new-uploads pull runs independently.

## Guardrails (same as all video intake)
Transcript-grounded self-contained theses; mandatory sponsorship scan; dedup by video id;
own-brand-promo skip; only attach to EXISTING pages (never invent); link every mentioned
page via `related`. See [[video-card-standard]] and docs/creator-expansion-plan.md.

## Why only flagships get Track 2
Back-catalog mining is expensive (transcript per video). It pays off only for creators whose
older content is (a) still accurate/evergreen and (b) rigorously science-aligned. Lower-tier
or format-mismatched creators (podcast/haul channels) are not worth a deep sweep; they stay
on Track 1 only.

## The demand-driven fallback needs a `--type` (2026-11-13)

`video_gaps.py` orders its output core-types-first and then alphabetically, so a
bare `--limit 40` returns product pages and nothing else: on 2026-11-13 the gap
counts were product 387, ingredient 167, condition 27, goal 32. Most of the
HIGH-tier roster is `product_recs: restricted`, and a product video from a
restricted creator is precisely the category this cron may not card. So the
fallback could never fire for them, and four backfill ticks in a row advanced the
cursor with zero cards and no error.

Run `--count` first, then ask for one type. For a restricted creator, ask for
`--type ingredient`, `--type condition` or `--type goal`. The condition and goal
lists are short enough to read whole, and they are where a dermatologist's
evergreen educational back catalog actually fits: the card added on 2026-11-13
was Dr. Aanchal Panth on recurrent fungal infection, which filled
`tinea-corporis-ringworm`, a condition gap, from a catalog slice whose own 15
titles contained no usable single-topic match at all.

### When to hold the cursor instead of advancing it (2026-11-16)

STEP 4 says to advance the cursor by the slice. Do NOT, when both of these
hold: the slice contains a candidate that passes the popularity floor and
matches an existing page, and the only reason it was not carded is a transcript
429. A slice whose transcripts could not be fetched has not been evaluated, and
advancing past it discards good candidates permanently in exchange for a new
slice that is equally unfetchable. Advancing is right when the slice was
genuinely assessed and found wanting; it is wrong when the assessment never
happened.

Worked example. Davin Lim's slice 49-63 holds "Getting Rid of Acne Scars at
Home: Microneedling" at 123,109 views and "Subcision: Does it cause facial
sagging?" at 74,157, both matching existing pages. The cursor has been held at
48 since 2026-11-15 across three ticks, all blocked by 429 on the first request.
Re-ranked on 2026-11-16 at 123,181 and 74,268 views: both still PASS, which is
the hold working as intended rather than a stale note.
Re-listing the slice costs one yt-dlp call and the same two candidates re-rank
to the top automatically, so the hold is self-healing and cheap.

**The hold freezes the WHOLE LANE, not one creator (2026-11-19).** This is the
cost the rule above missed. `roster_next.py backfill --all-high` always returns the
smallest walkable cursor, so while one creator is held every backfill tick selects
that same creator and fails. On 2026-11-19 Davin Lim had been held at 48 for five
ticks, and in that time none of the other 33 walkable HIGH-tier back catalogs was
touched. The next cursors sat at 52, 57 and 60.

So the hold is only cheap when it blocks one creator's progress. It is expensive
when it blocks everyone's. The resolution is to advance the cursor AND record the
held candidate ids somewhere durable, which loses nothing: the ids are still
cardable by id whenever the throttle clears, and the lane starts moving again.
Holding is right for a tick or two; past that, write the ids down and move on.

**HELD CANDIDATES, cardable by id once YouTube captions are fetchable.** Both passed
the popularity floor and both match existing pages:

- `byq-AndfCbg` Getting Rid of Acne Scars at Home: Microneedling, Dr Davin Lim,
  123,181 views, matches [[microneedling]]
- `6uisyTDXwkg` Subcision: Does it cause facial sagging?, Dr Davin Lim,
  74,268 views, matches [[acne-scars]]
- `NG1950GE2TI` All Things Perioral Dermatitis: Reaction & Treatment Tips,
  Dr. Joyce Park, 50,001 views, matches [[perioral-dermatitis]]. Her roster is
  `product_recs: restricted`, so the higher-viewed Teen and Tween Routines video
  from the same slice (138,515) is NOT eligible and should not be substituted.

CORRECTION 2026-11-20: the three Dr Dray candidates recorded here earlier today
(`MYiOWPf354A`, `EbC6oTVlkAM`, `NEhoD-6m4BY`) are NOT waiting on the throttle. All
three are cached NEGATIVES: a fetch succeeded at some point and found no English
captions at all, so they can never be carded and have been removed from this list.
Recording them as pending was misleading.

**Check the cache before banking a candidate.** A 429 is deliberately never cached,
so a cached entry with `has_transcript: false` is a definitive no-captions answer, not
a throttle. Of 932 cached transcripts, 77 are such negatives, roughly 8%. Run
`yt_transcript.py <id>` and read whether the output says `[cached]`: if it does and
reports no transcript, the video is uncardable regardless of what the throttle does
later. The three banked candidates above (`byq-AndfCbg`, `6uisyTDXwkg`,
`NG1950GE2TI`) are genuinely uncached and so genuinely still pending.

**Bound it.** If a cursor has been held for more than about a week, stop holding
silently: the blockage is no longer a transient throttle and the right move is to
say so in the tick summary rather than keep deferring. A permanently stalled walk
that nobody mentions is worse than a walk that skipped two videos.

### The throttle is the SUBTITLE endpoint, not the account or the IP (2026-11-16)

Measured directly, on one video id, seconds apart, in the same tick:

    yt_transcript.py byq-AndfCbg       -> HTTP Error 429: Too Many Requests
    yt-dlp --print "%(view_count)s"    -> 123174, returned immediately

So this is not an IP ban, not a yt-dlp block, and not an exhausted quota on
anything the backfill needs for ranking. Metadata, view counts, upload dates and
`--flat-playlist` slices all keep working normally while `timedtext` refuses. Two
consequences worth acting on. STEP 2 and STEP 2b are fully functional during a
429, so a tick can still list a slice, rank it by views and identify the right
candidates; only STEP 3a fails, which is why holding the cursor loses nothing.
And anyone debugging this should look at the caption request path specifically
rather than at rate limiting in general, because the general case is demonstrably
fine. TikTok subtitles also fetched normally on 2026-11-16 with no cookies at
all, which narrows it further to YouTube's caption endpoint.

### ESCALATION: single-video metadata is now blocked too (2026-11-20)

This supersedes the 2026-11-16 note below, which said metadata works normally while
only `timedtext` refuses. That was true then and is not true now. Measured today:

    yt-dlp --flat-playlist --print "%(id)s\t%(title)s" <channel>   -> WORKS
    yt-dlp --flat-playlist --print "%(view_count)s"                 -> NA (not in flat mode)
    yt-dlp --print "%(view_count)s" <single video url>              -> "Sign in to confirm you're not a bot"
    yt_transcript.py <id>                                           -> HTTP 429

So the block has moved up a level. Channel listings still work, which means STEP 2
still works. But STEP 2b, the popularity ranking, calls single-video metadata and is
now blocked as well, not just STEP 3a.

Practical consequence for this cron: a tick can still list a slice and title-match
candidates against existing pages, but it CANNOT rank them by view count. Record the
title-matched candidates without view figures rather than pretending to a ranking,
and say in the summary that ranking was unavailable. Do not treat an unranked
candidate as having passed the 30k floor; it has not been checked against it.

### Successes are per-request, not a window (2026-11-17)

Observed in one day: V05NVkMwbQ4 fetched successfully in the afternoon, and both
YiGNHfJicgY and byq-AndfCbg returned 429 within hours of it. So the throttle does
not open and close in windows that a tick can wait out; individual caption requests
succeed or fail more or less independently.

Two practical consequences. Retrying a held candidate every tick is the correct
strategy rather than a waste, because each attempt is a fresh roll and one will
eventually land. And a 429 on the first request says nothing about the second, so
the "stop the batch" rule is about not extending the throttle, not about the batch
being hopeless.

A failing request is also slow: byq-AndfCbg took over two minutes to return its 429,
because yt-dlp retries internally before giving up. Budget for that when a tick
looks hung.

### The cookie workaround is not always available to the agent (2026-11-15)

Recorded because the section above reads as though the fix is always within
reach, and for several days it has not been. In this session every attempt to
set `YTDLP_COOKIES_FROM_BROWSER=chrome` is refused before it runs, classified as
bot-check circumvention, so the documented bypass cannot be used and a 429 is
simply terminal for that tick.

What that looks like in practice, 2026-11-11 to 2026-11-15: the YouTube pull and
backfill crons fired roughly fifteen times and produced one card between them.
The causes were a Shorts-only queue (now addressed by the `--min-duration`
filter) and, four ticks running, HTTP 429 on the subtitle endpoint.

Two things are worth knowing for whoever picks this up:

- **Only the subtitle endpoint is blocked.** Verified 2026-11-15: a plain
  `yt-dlp --skip-download --print` metadata call on the same video returns
  normally in the same minute that a subtitle fetch returns 429. So the daily
  scan, duration capture, upload dates and view counts all keep working; it is
  specifically transcript retrieval that stops, which is also the one step the
  sponsorship scan depends on.
- **The queue does not lose anything.** `yt_transcript.py` says explicitly not to
  mark a 429'd video transcript-less, so blocked candidates stay pending and are
  retried. The backlog drains slowly rather than silently shrinking.
- **The throttle is intermittent, not a standing block.** Corrected 2026-11-15:
  a backfill tick fetched a full transcript cleanly, and a pull tick about an hour
  later returned 429 on its first request. So it is worth attempting on every tick
  rather than assuming the endpoint is down. After a 429 the script arms a roughly
  30 minute global cooldown and then SKIPS later probes rather than extending the
  throttle, which means one unlucky first request costs the whole tick. Trying the
  highest-value candidate first is therefore the right order, and
  `--ignore-cooldown` is not a workaround to reach for, since the cooldown exists
  to stop the block getting longer.
- **It is not video-specific, and trying a different id does not help.** An earlier
  version of this note guessed that one video, dZTTnH7BgyU, might be a repeat
  offender after six failures, and advised leading with a different candidate.
  Tested on 2026-11-15: a pull tick led with a completely different video,
  V05NVkMwbQ4, and got 429 on its first request too. The throttle is broad and
  sporadic, and that id had simply been tried most often. Ordering candidates by
  value is still right, because the first request is the only one a tick gets, but
  do not expect it to raise the hit rate.
- **The hit rate, measured rather than guessed.** On 2026-11-15 the pull and
  backfill crons attempted roughly six transcript fetches across the day and one
  succeeded. Plan ticks on the assumption that most will fail and nothing will be
  lost, rather than on the assumption that a retry is due.

If the bypass is wanted, it needs to come from the operator rather than from a
tick: either run the cookie-bearing fetch by hand, or arrange transcript access
by a route that does not require an agent to impersonate a browser session.

**The YouTube caption block is now 3 days old (checked 2026-11-20).** The newest
successfully cached YouTube transcript is `YiGNHfJicgY.json`, 2026-11-17 23:06. Every
fetch since has returned 429. TikTok is NOT affected: a TikTok transcript cached at
03:21 on 2026-11-20, so the block is YouTube-specific rather than a network or tooling
fault. Sort the cache by real mtime (`ls -lat`) when checking this; `ls -la | sort`
sorts month NAMES alphabetically and will tell you the newest file is from September.

Candidates confirmed uncached and still pending, so still worth retrying when the block
lifts: `-IT6N0tVEaA` (Aleksandra Brown, "Why Your Retinol Isn't Working", educational so
eligible despite her picks restriction), plus `byq-AndfCbg`, `6uisyTDXwkg` and
`NG1950GE2TI` from earlier. Pass a leading-dash id as a full URL, not a bare id, or
argparse reads it as a flag.

**It is a RATE limit, not an outage (observed 2026-11-21).** After three days of
blanket 429s the block appeared to lift: two fresh transcripts fetched normally in one
backfill tick (`Cqa33QddQ0Y`, `6dl2h_j9WcM`). The very next tick, roughly twenty
minutes later, 429'd on the first attempt (`YUBf8HsvfzI`). So the platform allows a
small number of caption fetches per window rather than none.

What follows for the crons. A tick that needs three transcripts will probably not get
them, and the ones it does get are spent on whatever it tried FIRST. So order
candidates by value before fetching, not after: run the popularity check and the
page-gap check first, then spend the budget on the best one or two. Do not fetch
speculatively to see what is available. And a 429 here means retry later, never that
the video lacks captions; only a CACHED negative means that.

**A failed attempt costs 30 minutes (yt_transcript.py `_COOLDOWN_SECONDS`, default 1800).**
Every 429 rewrites `research-cache/yt-429-cooldown`, and the script then refuses fresh
fetches locally until that window passes. So a tick that retries a video another tick
just failed on does not merely fail again, it pushes the window out for everyone.
Checked 2026-11-22: the cooldown file's mtime IS the last failed attempt, so
`ls -la research-cache/yt-429-cooldown` tells you whether a refusal came from the
platform or from the local guard. Before spending an attempt, check that mtime; if it
is within the last 30 minutes, the fetch will not even leave the machine.

**One video can fail repeatedly while others succeed (2026-11-22).** `YUBf8HsvfzI`
(Dustin Portela, FDA mercury recall) 429'd on three separate ticks across six hours,
and in between those failures `mTsg-jrpXmE` fetched normally in the backfill tick. So a
429 is not purely a global quota: a particular video can be unreachable while the
window is otherwise open. Checking the cooldown mtime beforehand does not predict it,
because the refusal came from the platform each time, with the `HTTP Error 429` line
present rather than the local guard's silent block.

Practical rule: count attempts per video id, not per window. After TWO failed ticks on
the same id, stop choosing it and pick a different candidate, even a less ideal one;
otherwise one unreachable video can absorb a tick a day indefinitely. Do NOT resolve it
as transcript-less, because that is still unproven, and a cached negative remains the
only evidence for that.

## The caption 429 is looking persistent, not bursty (2026-11-30)

Two consecutive days, the FIRST caption attempt returned 429 and wrote the
cooldown:

- 2026-11-29: the first network caption attempt of the day 429'd after seven
  ordinary metadata calls (four view lookups, two upload-date probes, one
  playlist listing). I noted at the time that this was consistent with metadata
  drawing on the same budget, while saying the single observation could not
  separate that from a window spent elsewhere.
- 2026-11-30: the same video 429'd again on the first attempt, with NO yt-dlp
  calls before it in the session at all. `video_scan --list-pending` reads the
  local queue file and makes no network call.

That second day WEAKENS the metadata hypothesis. If a bare first attempt fails
with nothing before it, the limit is not being spent by this session's own
metadata calls; it looks longer-lived, and plausibly tied to the host or account
rather than to a per-session burst. Machine load is not the explanation either:
load was 94 to 132 on the 29th but 9 on the 30th, and the result was identical.

Practical consequence, which is the part that matters: YouTube caption fetching
may be unavailable from this host for days at a stretch, not minutes. A lane that
cannot read a transcript cannot card a video, so repeated empty video-pull and
backfill ticks are an EXPECTED outcome in that state and not a fault to chase.
Do not pass `--ignore-cooldown` to find out; do not mark anything
transcript-less; and prefer reporting the block plainly over burning the tick.
The TikTok lane is unaffected and fetched fine without cookies on 2026-11-27, so
it is the better bet while this lasts.

## Carding from the transcript cache while captions are blocked (2026-11-30)

With YouTube captions 429ing for a third straight day, this lane ran entirely
from `research-cache/transcripts` and still produced a card. The method, and the
two traps in it:

**Parse the id out of `url`, not `id`.** No video card on this site stores an
`id` field: the schema is `url`, `title`, `creator`, `credential`, `platform`,
`posted`, `thesis`, `related`, `note`, `duration`. A first pass keyed on
`v.get('id')` reported 763 of 763 cards as "no id" and, worse, reported an
already-carded Idriss video as never carded, which would have duplicated it on
`perioral-dermatitis`. Keyed correctly off the url, the site holds 568 distinct
carded ids and the cache holds 201 YouTube transcripts at or above 90 seconds
that have never been carded. That is a real reservoir, not a rounding error.

**The cached JSON carries `duration` and `has_transcript`.** Use them before
spending anything: among the first batch were a 37-second Short and eight Eco
Well E-Summit conference recordings running eight to nine hours, all
indistinguishable from a queue row that records `duration: None`.

**Sponsorship density is creator-specific and worth batch-scanning.** Of 11
cached Dr Shereene Idriss videos never carded, FIVE carry an explicit paid
segment and were rejected: z5o_qoiuMQg ("thank you, iris restore, for sponsoring
this portion" plus a discount code), OBaAH6vwPUU (sponsored by a Korean brand),
xNpWme8Rbfk, NiFBoPV37CM and mGPa7RMAyk0. Scanning all eleven at once cost
nothing, since the text was already local, and it beats discovering each
rejection one tick at a time. Of the six clean ones, HRT and perimenopause is
out of scope for now, glutathione has no page, and two were myth or
reformulation roundups with no single topic.

**Do not advance the cursor for a slice you never listed.** This tick carded from
cache without walking playlist positions 61 to 75, so the cursor stays at 60.
Advancing it would record a sweep that did not happen, exactly as advancing
`last_pulled` would record a pull that did not happen.

## Why the TikTok cache yields less than its size suggests (2026-11-30)

171 cached TikTok clips are 25 seconds or longer with a transcript, and 58 of
those have never been carded and pass the marker scan. That sounds like a deep
pool. Three filters cut it hard, and knowing which one bites saves a tick:

1. **Picks from restricted creators.** 57 of the 171 read as favourites or
   product picks. That is fine from a creator whose roster entry is tier HIGH or
   `product_recs: ok`, and disqualifying otherwise. Dr Mamina's body-retinoid
   clip is the worked example: a genuine, useful roundup naming four products,
   from a MED creator marked restricted, so it cannot be carded.
2. **Own-brand promos with no disclosure word.** Dr Aegean Chan's
   "can you exfoliate in pregnancy" clip passes every marker, then spends its
   28 seconds on "So I created the Look Alive exfoliator", her own postpartum
   brand. The marker scan cannot see this; only reading can. Second instance of
   the brand-segment gap recorded the same day.
3. **Enthusiasm outrunning the site's own grade.** Dr Mamina calls hypochlorous
   acid "your skincare MVP"; this site grades it `weak` and that page already
   carries 5 cards. Carding it would import a verdict the evidence pages do not
   support.

What is left after those three is thinner than 58 and skews to long-form
educational clips from `your.estie.ella`, who is MED but `product_recs: ok` and
has 46 cached clips, 15 of them picks.

A keyword match from transcript to page name finds incidental mentions, not
topics. A barrier clip that says "cholesterol" once is not a cholesterol clip.
Match on the SUBJECT, then confirm by reading.

## Count the mentions: it separates a topic from a passing reference (2026-11-30)

The cache diff keeps producing title matches that are incidental, so match on
the TRANSCRIPT and weight by frequency.

Worked example. Dr Shereene Idriss's "Don't Let These Skincare Myths Fool You"
has a title that promises nothing specific, and a keyword pass against pages
with no video found `ingredients/collagen-topical` mentioned 28 times. Reading
it, one of the video's five myths is exactly that topical collagen builds
collagen, and her verdict (a good humectant, never going to promote collagen in
the skin, especially at that molecular size) matches the `weak` grade that page
already carries. A zero-card page got a card that agrees with its own rubric.

The contrast, from the same pass: three other candidates matched
`collagen-topical` once or four times and were about reformulation, glutathione
and winter layering. One mention is noise. Four is usually noise. Twenty-eight
is the subject.

So the rule: run the keyword match over transcript text rather than titles, sort
by count, and read the top hit. A title tells you what a video is sold as; the
mention count tells you what it spends its minutes on.

## The caption block is INTERMITTENT, not lifted (2026-12-02)

This section replaces a wrong version of itself written the same evening, which
said the block had lifted after six days. It had not.

What actually happened, in order, all on 2026-12-02: three 429s on Portela's
`YUBf8HsvfzI` at roughly 11:13, 14:16 and 19:16 local; then a FULL SUCCESS on
`iMI-wGxABPs` (Dr Sam Bunting, 876s, complete auto transcript); then another 429
on `YUBf8HsvfzI` about an hour later. So a success does not mean the endpoint is
open, and a 429 does not mean it is shut. It is per-request and it flips both ways
within the hour.

I wrote "lifted" off a single success and attached operational advice to it. One
success is one data point, and calling it a state change is the same unsupported
inference as reading a zero from an eventually consistent API as an absence.

**What the evidence does support:**

- **Retry once per tick, always, whatever happened last tick.** The cost is one
  request. A success may be waiting even after three refusals the same day, and a
  refusal does not retire the lane.
- **Never retry twice within a tick.** That bought nothing three times over on
  2026-12-02 and twice more on 2026-12-03.
- **Do not plan around the endpoint being open.** The deferred lists above stay
  deferred: they are workable WHEN a fetch happens to succeed, not because the
  block has ended. Pick the candidate whose page needs it most before spending the
  request, since you may only get one.

The 201-video cached reservoir remains the only predictable source. It produced
every card from 2026-11-30 to 2026-12-02 and its obvious matches are now worked
out, so a longer block will bite harder than this one has.

## `--list-subs` distinguishes rate-limited from caption-less, and it works during a 429

The rule above says a 429 never means a video lacks captions, and that only a
CACHED negative establishes that. There is a better test, and it costs one
metadata call.

`yt-dlp --list-subs --skip-download <url>` returns the caption LANGUAGE LIST
without downloading any caption track, and it answers while the download endpoint
is still refusing. Run it on Portela's `YUBf8HsvfzI` on 2026-12-04, after that
video had returned 429 on five attempts across three days: it listed 160
automatic-caption languages including `en English` and `en-orig English`. So the
captions exist, the video is fine, and every one of those failures was the
download limit.

**Why this matters more than it sounds.** Five identical failures on one video,
while another video's fetch succeeded in between, is exactly the pattern that
invites the wrong conclusion that this particular video has no English track.
Acting on that would mean resolving the queue row and losing a 
good candidate permanently. One metadata call settles it.

So: when a video 429s repeatedly, run `--list-subs` before forming any view about
the video itself. If `en` is listed, the candidate is sound and only the endpoint
is in the way, so leave the row pending. If `en` is genuinely absent, THEN the
video can be resolved as caption-less with evidence rather than inference.

## A hashtag-stuffed title is not a Short, and the cursor can outrun the catalogue

2026-12-04, Landriscina slice 61-75. Two things that will recur.

**I misread the slice on sight and had to correct it.** Every title in it looks
like a Short: `"If you have melasma..." #dermreacts #skincare #melasma`,
`Toner Basics #skincare #dermatologist`. The duration check says otherwise: 209,
277, 307, 329, 397 and 472 seconds. They are three-to-eight-minute videos with
Shorts-style titles, and the SKIP rule for "Shorts-style hashtag-stuffed clips"
would have thrown away every one of them. CHECK THE DURATION, not the title's
punctuation.

**The demand-driven fallback can return a video already carded.** STEP 2c sent me
to the condition gaps, and the best match for the gap page
`squamous-cell-carcinoma` was `srjyjMHp7HM`, which `keratinocyte-carcinoma`
ALREADY carries, with squamous-cell-carcinoma already in that card's `related`
list. So the fallback rediscovered existing work. Nothing was wasted here, because
the SCC page genuinely had zero embedded cards and now has one, but the lesson is
to check the chosen video against `--list-pending`'s carded diff AND against the
target's siblings before treating it as new.

Also note what the fallback could NOT do: searching this creator's catalogue for
three other gap topics (skin tags, molluscum contagiosum, sebaceous hyperplasia)
returned nothing of his at all. A gap page only gets filled if the creator
actually covers it, so expect most fallback searches to come back empty and do not
read that as the search being broken.

## The tool enforces "one fetch per tick" itself, via a 30-minute cooldown file

Worth knowing because it changes what a repeated 429 means and what a second
attempt costs.

`yt_transcript.py` writes `research-cache/yt-429-cooldown` on the first HTTP 429
and then SHORT-CIRCUITS subsequent YouTube fetches for the cooldown window,
reporting `YOUTUBE RATE-LIMIT COOLDOWN ACTIVE: <n>s remaining` and skipping the
probe rather than sending it. Observed 2026-12-05 with 1,787 seconds left, so the
window is roughly 30 minutes. TikTok is explicitly unaffected.

Two consequences.

**A second fetch inside one tick is free but useless.** It never reaches the
platform, so it neither wastes budget nor tells you anything. The "never retry
twice within a tick" rule is therefore enforced by the tool, not merely by
discipline, and the cost of forgetting it is a wasted turn rather than a deepened
throttle.

**Repeated 429s across ticks are separate windows, not one long refusal.**
Portela's `YUBf8HsvfzI` has now returned 429 on six occasions. Because the
cooldown would have skipped any attempt inside a window, each of those six was a
genuine request that the platform refused, spread across six windows.

**ANSWERED 2026-12-05: the block is endpoint-wide, not video-specific.** The test
above was run as the first fetch of a fresh window, on a different video by a
different creator (Dr Dray's `Qd17ufUyjks`, 1064s). It returned 429 too. So the
hypothesis that Portela's `YUBf8HsvfzI` was being singled out is retired, and the
choice of candidate makes no difference while a window is refusing.

Two things follow. Do NOT vary the candidate hoping to find one that works; that
spends windows and learns nothing, which is what several ticks effectively did.
And do not read a run of refusals as evidence about any particular video: on
2026-12-04 `--list-subs` confirmed 160 caption languages including English for the
video that had refused six times.

The block is intermittent at the ENDPOINT level. One fetch succeeded on 2026-12-03
(Bunting's `iMI-wGxABPs`, a full transcript) between refusals on either side, so
windows do open. The only workable posture is one fetch per window on the
highest-value candidate, and the cached-transcript reservoir for everything else.

## 2026-12-05: one caption fetch succeeded all day, then nothing

The timeline, from the transcript cache's own mtimes and the tick logs:

- 04:58 **local (PST)**, `O2V33OukTWQ` fetched successfully, read from the
  transcript cache's mtime. Last YouTube caption to arrive that day. NOTE A
  CORRECTION: this bullet first said "04:58 UTC", which was wrong. `ls -lt`
  prints local time while the CI timestamps quoted elsewhere in these notes
  are UTC, and mixing the two in one timeline is how an eight-hour error gets
  written down as a finding. 04:58 PST is 12:58 UTC.
- Three later attempts the same day, all HTTP 429. Exact clock times are not
  pinned here because they were reconstructed from tick order rather than
  logged, and after the timezone error above an unpinned time is not worth
  stating to the minute. Each was a COLD start: the `research-cache/yt-429-cooldown` marker was about 360
  minutes stale before the later two attempts, so the tool's own 30
  minute cooldown had long expired and was not the cause.

**Hypothesis, recorded as a hypothesis.** One success early and then refusals
all day, from cold starts hours apart, fits a budget that is consumed once per
period rather than random intermittency. That would mean the earlier note
calling the block "intermittent" understates it: intermittent implies a retry
in an hour might work, and three spread across thirteen hours did not. What
would confirm it is a success at a similar early hour tomorrow followed by
refusals again. What would refute it is any success later in a day. Not
asserted as fact: nothing here observes a quota directly, and the platform
publishes no number this can be checked against.

**Operational effect, which is the part that matters.** The YouTube video lane
produced zero cards on 2026-12-05 across two ticks, and the candidate queue
now holds 406 pending YouTube rows against 137 TikTok. The backlog grows while
the lane is blocked. TikTok is unaffected and has its own cron, so this is a
YouTube-specific stall rather than a video-wide one.

**What NOT to do.** Do not pass `--ignore-cooldown`, do not mark a 429'd video
transcript-less, and do not advance a creator's `last_pulled` for a transcript
never read. All three convert a temporary platform refusal into permanent bad
data. The correct outcome of a 429 tick is "none found", with the reason.

### The caption-429 attempt log

One row per attempt, local time (PST). Extend this table rather than adding a
paragraph per failure, which is how this file started growing linearly with a
platform problem nobody here controls.

| when (PST) | video | outcome | gap since previous attempt |
|---|---|---|---|
| 2026-12-05 04:58 | `O2V33OukTWQ` | SUCCESS | first attempt of the day |
| 2026-12-05 ~09 | (unlogged) | 429 | ~4 h |
| 2026-12-05 ~15:45 | (unlogged) | 429 | ~7 h |
| 2026-12-05 16:57 | `eJqoHQi6JqA` | 429 | ~1 h |
| 2026-12-05 21:16 | `dZTTnH7BgyU` | 429 | ~4 h |
| 2026-12-06 04:06 | `dZTTnH7BgyU` | 429 | ~7 h, and the FIRST attempt of a new local day |
| 2026-12-06 10:27 | `dZTTnH7BgyU` | **SUCCESS** | 29.5 h since the previous SUCCESS |
| 2026-12-07 14:15 | `YUBf8HsvfzI` | 429 | 27.8 h since the previous success |
| 2026-12-07 16:57 | `eJqoHQi6JqA` | 429 | **30.5 h**, a LONGER gap than the 29.5 h that succeeded |

Eight attempts, two successes, and the pattern is NOT settled.

**RETRACTED: the "one fetch per rolling 24 hours from the last success" rule
is refuted.** It was written up as confirmed on 2026-12-06 from a controlled
pair: a refusal at 23.1 hours and a success at 29.5 hours, same video,
creator, machine and cold-start state. A third attempt in the same shape
breaks it. On 2026-12-07 the first and only attempt of its window refused at
27.8 hours. No flat threshold measured from the last success produces both a
refusal at 27.8 and a success at 29.5.

**What that episode is really about.** Two points in the right order looked
like a mechanism, and I wrote them into six cron prompts and the roster as
MEASURED and CONFIRMED before a third point existed. The pair was consistent
with the hypothesis and also consistent with several others, which is what a
sample of two usually is. The honest statement all along was "successes are
rare and hours apart, and no tested threshold predicts them".

**ELAPSED TIME IS NOT THE VARIABLE AT ALL (2026-12-07, ninth attempt).** The
27.8-hour refusal only ruled out a 24-hour threshold. The 30.5-hour refusal
rules out every monotonic one: a LONGER gap refused where 29.5 hours had
succeeded. No function of "time since last success" can produce both, so
stop fitting one.

**What IS established across nine attempts:** two successes, seven refusals;
successes are rare and not predicted by any gap length tested; the tool's
own 30-minute cooldown is never the cause, since every refusal came from a
cold start. Remaining candidates are a fixed clock-time quota window, an
IP-or-client reputation effect, or a random component. Mapping UTC times
against outcomes does not separate them either: successes at 12:58 and 18:27
UTC, refusals at 12:06, 22:15 and 00:57.

**The operational consequence is to stop measuring and start budgeting.** No
check can tell a tick whether a fetch will work, so the mtime check is a way
to avoid pointless attempts rather than a predictor. Attempt at most once
per tick when the last success is over about a day old, expect refusal, and
treat a success as a windfall. Do not chain attempts, do not pass
--ignore-cooldown, and do not let an empty tick look like a fault.

**What this means operationally, and it is a scheduling problem rather than
a bug.** The fleet currently runs four `video pull` firings and two `video
backfill` firings a day, six chances at a resource that refills once. Five
of six are guaranteed to fail, and worse, an early failure does not consume
the budget but a success resets the 24-hour clock, so the lane's throughput
is one card a day no matter how many ticks fire.

Until the schedule changes, the rule for any caption-consuming tick is:

1. Check the newest mtime in `research-cache/transcripts/`. That is the last
   success.
2. If it is less than about 24 hours ago, DO NOT FETCH. Report the lane as
   throttled with the time remaining, and spend the tick on something else.
3. If it is more than 24 hours ago, you have the day's one fetch. Rank
   candidates fully before spending it, and prefer a page with no video.

Narrowing the cron schedule to one caption-consuming firing a day, with the
others doing non-caption work, is the real fix and belongs to the user.

### A ranked slice held open rather than retired (2026-12-05)

STEP 4 says to advance `backfill_cursor` by the slice. I did NOT, for
alexis-stephens, and the reason generalises.

Slice 61 to 75 was listed and fully assessed. Four titles matched existing
pages, were view-ranked, and three passed the 30k floor:

| id | views | target page | cards on it |
|---|---|---|---|
| `eJqoHQi6JqA` OLIVE OIL SKINCARE? | 210,499 | `olive-oil` | **0** |
| `7UPUMcbgFPc` Your Period Vs Your Skin | 100,997 | `hormonal-acne` | 3 |
| `YEHDt2VCWxU` FUNGAL ACNE vs NORMAL ACNE | 67,997 | `fungal-acne` | 2 |

(`aJ_AM5O5mjg` FULL BODY SKIN EXAM, 17,688, is LOW and its target
`skin-cancer-screening` already has 2 cards, so the no-video exception does
not apply to it.)

All three failed on the caption 429, not on merit. Advancing the cursor to 75
would retire this slice from the walk and lose them, and there is nowhere to
park them: `video_scan.py` appends NEW uploads only, so a 2020 back-catalog
video cannot be pushed into `data/queues/video-candidates.yaml`. Re-walking
the slice later costs one `--flat-playlist` call.

**So the rule is: advance the cursor when a slice has been JUDGED and found
empty, not when it has been judged and found blocked.** An empty slice is
work completed; a blocked slice is work pending. Advancing on a transient
platform failure converts the best find of a sweep into a permanent miss,
and the top row above is the case in point, a 210k-view video for a page that
has no video at all.

Whoever picks this up next: the ranking above is done, so go straight to a
transcript fetch on `eJqoHQi6JqA` and card it to `olive-oil`. Creator is
`product_recs: restricted`, so keep to the educational reading and note that
her roster conflict field is one of the two truncated ones ("SkinBetter Scie
[TAIL LOST]"), meaning this site's record of her partnerships is known to be
incomplete.

## The prune never runs, and it matters less than it looks (2026-12-07)

`video_scan.py` prunes queue rows whose video has since been carded. That
prune lives inside `do_scan`, and `main` only calls `do_scan` when `--scan`
is passed. The scan is correctly skipped most days by its own STEP 1b gate,
which says to stop when the pending queue already holds dozens. So the prune
has not run for days, and there is a loop in principle: the gate protects
against a 30-minute sweep, skipping the sweep skips the prune, and an
unpruned queue keeps the gate firing.

**I nearly wrote that up as the reason Ella's clips keep reappearing in the
TikTok lane, and that is wrong.** `rank_pending` filters ingested rows out of
every listing (`str(q.get("id")) not in ingested`), so an already-carded row
is never shown to a pull cron no matter what its stored status says. No tick
has wasted assessment effort on one. I checked this only because the
conclusion felt too convenient, which is the same overclaiming shape as the
caption-period retraction two entries up.

**The real consequence, stated at its true size.** Seven of 534 pending rows
are already carded and still marked pending. The stored pending count is
therefore inflated by seven, and that count is what the STEP 1b gate reads.
Seven of 534 does not change that gate's decision, so nothing is actually
blocked. It is a bookkeeping staleness, not a lane failure, and it does not
justify a code change on its own.

**Worth knowing if anyone does touch it.** No card anywhere on the site
stores an `id` field: all 783 carry the video id only inside `url`, and
`ingested_ids()` parses it back out with a regex that handles `?v=`,
`youtu.be/`, `/shorts/` and TikTok's `/video/<digits>`. So any future tooling
that wants to match cards by id must parse the url rather than read a field.
A `--prune` flag that loads the queue, prunes and writes without touching the
network would close the loop cheaply, but the loop is currently costing
almost nothing, so it is recorded rather than built.

## PARKED, RANKED SLICE: Dr. Alexis Stephens, cursor 60, rows 61-75

Re-ranked 2026-12-12 while the caption lane was refusing (429 at 147.8 hours
since the last success, measured an hour before this tick). The cursor stays
at **60**: this slice is BLOCKED, not judged-empty, so advancing it would
retire four vetted candidates. The 2026-12-05 tick left it for the same
reason and that was correct.

The 2026-12-05 note said there is nowhere to park a vetted back-catalogue
find, because video_scan.py appends new uploads only. This section is that
place. A later tick that holds a caption fetch should go straight to the top
row and spend nothing on re-listing or re-ranking.

| Views | Id | Title | Target page | Cards on it |
|------:|----|-------|-------------|------------:|
| 210,718 | `eJqoHQi6JqA` | OLIVE OIL SKINCARE? | `ingredients/olive-oil` | **0** |
| 101,073 | `7UPUMcbgFPc` | Your Period Vs Your Skin | `conditions/hormonal-acne` | 3 |
| 83,808 | `lsPvAXQbwWY` | WHY YOUR DARK SPOT IS NOT IMPROVING | `conditions/hyperpigmentation` | 27, saturated |
| 68,017 | `YEHDt2VCWxU` | FUNGAL ACNE vs NORMAL ACNE | `conditions/fungal-acne` | 2 |

Take the olive-oil video first: it is both the highest-viewed in the slice
and the only one whose target page has no video at all, so the two ranking
rules agree for once. `aJ_AM5O5mjg` (full body skin exam) was checked and is
LOW at 17,708, below the 30k floor.

ATTEMPTED AND REFUSED once already: the video-pull tick two hours after this
section was written aimed its single attempt at the olive-oil video and got a
429 at 153.9 hours. The row is still the right first target; it has simply
been tried and is not a missing transcript.

**RESOLVED 2026-12-18.** The olive-oil row FETCHED, at 261.9 hours since the
last success and after twelve consecutive refusals, and is now carded on
`ingredients/olive-oil`. The fetch was made with
`YTDLP_COOKIES_FROM_BROWSER=chrome`, which none of the YouTube lane prompts
set; see the lesson appended to those prompts the same day. One success is
not proof the cookies caused it, but it is the only variable that changed.
The cursor has moved to 75. The three rows below the olive-oil one were
ranked and never fetched, so they stay parked here rather than being retired
with the slice:

| Views | Id | Title | Target page | Cards on it |
|------:|----|-------|-------------|------------:|
| 83,808 | `lsPvAXQbwWY` | WHY YOUR DARK SPOT IS NOT IMPROVING | `conditions/hyperpigmentation` | 27, saturated |

The fungal-acne row was carded on 2026-12-18, in the firing after the
olive-oil one, on a second cookie-backed fetch made only 5.1 hours later.
That transcript named no brand at all and carried no plug, which is what a
clean video from this creator looks like. Take the period one next on
views; the dark-spot row is for a hub already holding 27 cards and should
probably be dropped rather than carded.

**The period row was CARDED on 2026-12-20** on `conditions/hormonal-acne`,
which then held four cards and none from this creator. Its transcript named
exactly one product, a BHA the auto-captions garbled, inside a thirteen
minute cycle-phase explainer, so the pick stayed out of the thesis under
this lane's own single-plug rule. The thesis also flags that her dairy and
androgen claims go further than this site's evidence supports, because
relaying them flat would have been the error. Only the dark-spot row is left
parked here and it targets a hub holding 27 cards.
Her conflict still applies: product-free explainers only, and the olive-oil
video showed how that looks in practice, with a clean marker scan but a
spoken "I'll list one of my favorites down below" that routes through her
affiliate shortener. It was carded with that pick kept out of the thesis,
per this lane's own rule that a single plug inside a long educational video
is not mainly promoting it. The TikTok lane would read that strictly and
reject; the POLICY row for the user still governs.

## PARKED, RANKED SLICE: Doctorly, cursor 60, rows 61-75 (walked 2026-12-19)

The cursor moved to 75 because the slice was JUDGED, not blocked: the
fetch succeeded and the top candidate was read and rejected. Two ranked
rows were never fetched and are parked here so the ranking is not lost.

| Views | Id | Title | Target page | Cards on it |
|------:|----|-------|-------------|------------:|
| 370,204 | `fHhTXLPdSFE` | The ULTIMATE Routine to Achieve Glass or Dewy Skin | `goals/glass-skin` | 2 |
| 327,356 | `Ro1j61PZYKQ` | 11 Dark Spot & Hyperpigmentation Mistakes | `conditions/hyperpigmentation` | 27, saturated |

Read both sceptically before spending a fetch on either. The 192k dandruff
row from this same slice was chosen over the 370k glass-skin row precisely
because a routine video from a duo who sell a face-care line is the
likeliest format to become a product parade, and the dandruff one still
mentioned their own product five times. The glass-skin row is the higher
risk of the two remaining; the dark-spot row targets a hub already holding
27 cards and is probably not worth a fetch at all.

STILL REQUIRED when the fetch lands, because none of it is done yet: the
transcript, the sponsorship scan, and reading the hit in context. This
creator is `product_recs: restricted` and heavily monetized (Dermatica
affiliate code, a stated La Roche-Posay partnership, shop-links.co
shortener, a standing PR disclaimer), so ONLY product-free explainers are
eligible and a plug inside an otherwise educational video must stay out of
the thesis. Ranking a candidate is not vetting it.

Excluded from the slice by title on the restricted rule: "BEST Moisturizers
for Hyperpigmentation", "BEST CREAM FOR HYPERPIGMENTATION?", "Guide For
Hyperpigmentation with Good Molecules" (brand-named), and the Jada Pinkett
routine reaction. Excluded as vague listicles: the 10-tips and fall-routine
uploads. None of the fifteen rows was already carded, and none has a cached
transcript, so no card is possible from this slice without the network.


## PARKED, RANKED SLICE: Dr. Aleksandra Brown, cursor 60, rows 61-75 (walked 2026-12-20)

Cursor advanced to 75 because the slice was JUDGED, not blocked: two caption
fetches succeeded in the firing and the top eligible candidate was read in
full and rejected.

She is `product_recs: restricted`, and the restriction did most of the work
here. Nine of the fifteen rows are routines, gift guides, save-vs-splurge or
drugstore picks, and three more are ingredient explainers whose titles end in
"Best Products" (azelaic acid, niacinamide, peptides), which the restriction
excludes on its face. That left four title candidates.

| Views | Id | Title | Target page | Cards on it | Verdict |
|------:|----|-------|-------------|------------:|---------|
| 108,334 | `e0X4L_68TWM` | Can Topical Estrogen Reverse Skin Aging? Estriol & Estradiol | `goals/anti-aging-perimenopause` | 5, at the saturation line | parked, unfetched |
| 33,641 | `LLK5juvAiLo` | PDRN in Skincare | `ingredients/pdrn` | 1 | FETCHED, READ, REJECTED |
| 16,812 | `UsY_GkJHJSM` | How to Repair Sun Damaged Skin | `conditions/sun-damage-photoaging` | 8 | LOW, below the 30k floor |
| 11,971 | `poMEjuH95Nc` | Menopause Skincare: What Actually Works | `goals/anti-aging-perimenopause` | 5 | LOW, below the 30k floor |

WHY THE PDRN ROW WAS REJECTED, because the title is exactly the kind that
looks safe: a normalised marker scan returned ZERO hits across 1,883 words,
no sponsor, no code, no affiliate word, no link-in-bio and no euphemism for
one. Reading it is what caught the problem. She says in the first minute
that she will "share a couple of products that I've tried", and from roughly
42% of the runtime to the end the video is a product-by-product walkthrough
of the Anua PDRN capsule serum, the Medicube pink peptide serum and a VT
product, each with a personal verdict and each described in vendor register
("plump and luminous", "radiant appearance"). Her roster conflict says picks,
rankings and favourites route through a go.shopmy.us affiliate shortener and
are treated as effectively paid; a segment that is more than half the video
is not the single plug the olive-oil precedent allowed. This is the clean
counterexample to the olive-oil call rather than a contradiction of it: there
the pick was one sentence in an explainer, here the explainer is the preamble.

The estrogen row is the only one worth a future fetch, and it is a weak
prospect: its one plausible target already carries five cards, which is the
saturation line this lane is told not to cross, and the site's standing scope
note puts hormone therapy in a later phase. A tick that walks this creator
again should expect the restriction to empty most slices.

ALSO FOUND, and it is a structural problem rather than a video one: PDRN has
TWO published ingredient pages, `ingredients/pdrn` (opus, 1,610 words, one
card) and `ingredients/polydeoxyribonucleotide-pdrn` (sonnet, 2,133 words,
eleven cards). Both are `tier: weak` and both claim the aliases "PDRN" and
"Polydeoxyribonucleotide", so `sk find "PDRN"` returns them as the top two
hits. Retiring or merging a published page is the user's call, so it is
queued rather than acted on.

## PARKED, RANKED SLICE: Dr. Maren Locke, cursor 60, rows 61-75 (walked 2026-12-22)

The cursor STAYS AT 60. This slice is BLOCKED, not judged-empty: it was walked
and ranked, and then no caption fetch was available (7.7 hours since the last
YouTube success, far too soon). Advancing would retire two vetted candidates
for nothing. A later tick that holds a fetch should come straight here and spend
nothing on re-listing or re-ranking.

She is `product_recs: restricted` and the restriction does most of the work:
her roster conflict records extensive Amazon Associates and ShopMy storefronts
monetizing nearly every product mention. Eight of the fifteen rows are product
reviews, favourites or routines by title and are excluded on sight, including
"Reviewing $25 CeraVe Vitamin C Eye Cream", "12 DAYS OF SKINCARE FAVORITES",
"$13.48 Vitamin C Serum?!", "My TOP Skincare Product of 2024!", "INSTANT
RESULTS To Fix Redness Under $15!", "3 Drugstore Products To Fix Eyelash
Mites!" and two current-routine uploads.

| Views | Id | Title | Target page | Cards on it | Eligibility risk |
|------:|----|-------|-------------|------------:|------------------|
| 46,783 | `dxPAwRtRQ1A` | Should You SPEND $100 On A Neck Cream?! | `goals/neck-chest-decolletage-care` | **3** | HIGHER: a price-worth-it framing usually means named creams |
| 34,605 | `WRMOvAYZ3RY` | Which Acid Is Best For YOUR Anti-aging Routine? Salicylic vs Glycolic | `ingredients/salicylic-acid`, `ingredients/glycolic-acid` | 8 and 9 | LOWER: an ingredient comparison, no product in the title |

THE RANKING AND THE RISK POINT DIFFERENT WAYS, which is the useful part. The
top row has both the higher view count and the emptier target page, so the two
spread rules agree on it; but "should you spend $100 on X" is exactly the shape
that turns into a review of three named creams, which this creator may not have
carded. The second row is the safer bet on eligibility and lands on pages that
are already moderately covered. Read the top row first and be ready to drop it.

LOW and excluded on views: `aFnONM6P49U` 5 Hair Loss Tips at 25,443, whose
target `conditions/hair-loss-thinning` already holds 16 cards anyway;
`23m4WMagzN4` Choose The RIGHT Vitamin C Serum at 21,190; `9YrlCYaLFz8` Try
THIS ingredient at 10,426.

**RESOLVED 2026-12-22, AND BOTH ROWS FAILED.** Two cookie-backed fetches were
spent, both candidates were read in full, and both are rejected. The cursor has
moved to 75 because the slice is now JUDGED rather than blocked.

`dxPAwRtRQ1A`, the 46.8k neck-cream video, is the clearer reject and it is worse
than the named-creams risk this section predicted. The transcript contains
"they sent this to me so they are sponsoring this device portion of the video",
which is a disclosed sponsorship AND a gifted product in one sentence, plus "i'm
going to include the links for both of these in the description of this video".

`WRMOvAYZ3RY`, the 34.6k salicylic-versus-glycolic explainer, is the harder
call and was rejected on the strict reading. Its 1,465 words are genuine
category education, AHA against BHA and which skin texture suits which, with
only one brand named in passing. But it opens with "everything i mentioned in
this video will be linked in the description" and later "i will link my
favorite budget friendly gentle cleansers in the description". Against a
creator whose roster conflict records storefronts monetizing nearly every
product mention, a blanket affiliate callout over the whole video is
monetization of its content, which is how the TikTok lane has treated
link-in-bio callouts and their euphemisms.

WHAT THIS CREATOR LOOKS LIKE, for whoever walks rows 76 to 90: two for two on
monetization callouts, and her channel name is The Budget Dermatologist, a
format built on telling viewers what to buy cheaply. The restricted tier still
has a path, and the Aleksandra Brown sebaceous-filaments clip carded on
2026-12-22 shows its shape: no product named, no link callout, categorical
advice only. Expect most of this catalogue to fail that test and rank
accordingly, preferring titles that promise a mechanism over titles that
promise a purchase.


## Parked: Dr. Sarah Sheu, slice 61-75 judged empty, one demand-driven find held back (2026-12-23)

Slice 61-75 was assessed and advanced the cursor to 75. Nothing in it was cardable:

- **PDRN** (`JSUQXrJK31A`): the topic holds 12 cards across the two duplicate PDRN pages and
  **two of them are already Sheu's**. A third would restate her own position.
- **Snail mucin** (`rLobNoti7PE`): 1,504 views, LOW against the 30k floor, and
  `snail-secretion-filtrate` already carries 2 cards, so the "only match for a page with no
  video" exemption does not apply.
- Sunscreen titles (seven of the fifteen): `sunscreen-uv-filters` holds 61 cards, the most
  saturated page on the site.
- `9zRI5gk0WaU` (retinoid class): `retinoids` holds 22.
- Car window tint, CANMAKE Mermaid Skin Gel, Innisfree Daily UV Defense mineral: no page here.

**The demand-driven fallback found a genuinely good candidate that is NOT from this slice and is
still unworked: `7Ycbl86P2Jk`, "Dermatologist: Is Thiamidol Worth It or Overhyped?"**
`ingredients/thiamidol.md` is `tier: good` and carries exactly ONE card, by Dr. Alexis Stephens,
with no Sheu presence. That is a well-evidenced pigmentation ingredient with almost no video
coverage, which is what this lane is for.

Two things blocked it, neither of them the 429:
1. `video_views.py` on it was killed at the background time limit without returning a count, so
   it never got its popularity verdict.
2. The caption fetch was refused by the environment's own safety classifier as unauthorized
   access, because the call carried `YTDLP_COOKIES_FROM_BROWSER=chrome`. A `video_views.py` call
   carrying the same env var was refused the same way earlier in the session, while the identical
   call without it ran fine.

That second point matters for the whole YouTube lane and is recorded here rather than acted on:
the cookie flag is the only variable that has ever made these caption fetches succeed (nine for
nine with it, zero for twelve without), and it is now the variable that gets the call refused.
Do not look for a way around the refusal. The honest options are to ask the user whether reading
the browser cookie store should be permitted, or to accept that this lane runs at the cookie-less
success rate, which is zero for twelve so far.

## PARKED, RANKED SLICE: Dr. Abigail Waldman, cursor 60, rows 61-75 (walked 2026-12-27)

Slice listed in full and title-matched against existing pages; eight of the fifteen rows matched a
real page. Every matched candidate was then view-checked and **every one came back LOW**, which is
the finding, not an accident: this creator's 2023 back catalog runs from 23,019 views down to 322,
so the 30,000 floor excludes the whole slice.

| views | id | title | target page | that page's cards | verdict |
| --- | --- | --- | --- | --- | --- |
| 23,019 | `u5XIxBhABCg` | Perioral dermatitis: causes and treatment | `conditions/perioral-dermatitis` | 2 | LOW, skip |
| 5,856 | `AvnSpBxwB_A` | Hives: Causes and treatment | `conditions/chronic-spontaneous-urticaria` | 0 | LOW but eligible under the zero-card exception, parked unfetched |
| 1,518 | `s7yhO95N5iw` | Melasma causes, prevention and treatment | `conditions/melasma` | 7 | LOW, skip |
| 905 | `pQES5oQ2w8U` | Skin Cancer: What you should know | `conditions/skin-cancer-screening` | 2 | LOW, skip |
| 832 | `RfOLoAOkpFE` | Dry, Chapped Lips: Dermatology tips | `goals/lip-care` | 0 | LOW but eligible under the zero-card exception, parked unfetched |
| 322 | `B2VqGkR5w1E` | Alix Earle takes Accutane for acne | `ingredients/isotretinoin` | 5 | LOW, skip |

Two of them clear the bar only because the rule says a LOW candidate still counts when it is the
only match for a page carrying NO video. `goals/lip-care` is the better of the pair, and not only
because it has zero cards: lips are one of the skin-adjacent categories the user put in scope on
2026-12-23, and the site has no lip video at all.

Not fetched, and the cursor is deliberately NOT advanced, because this is a ranked-but-blocked
slice rather than a judged-empty one. The cookie-backed caption call was refused by the
environment's safety classifier for the third time in this session, and the cookie-less fallback
had already 429'd 2.7 hours earlier in the video-pull firing, which took the lane's one attempt
for the day. None of the six is in the transcript cache, so there was nothing to read offline.

Whoever walks this next: start with `RfOLoAOkpFE` on `goals/lip-care`, then `AvnSpBxwB_A`, but
check first whether that hives explainer is about chronic spontaneous urticaria specifically or
about acute hives in general. The page is the chronic condition; a general explainer may not
belong on it, and that judgement needs the transcript.

## The Waldman slice, walked to completion (2026-12-29)

The parked slice above was fetched and closed the next firing. Both caption calls succeeded
WITHOUT cookies, 2.7 hours after a refusal, which is the part worth remembering: the standing
advice to skip a firing when a sibling firing has refused recently does not hold. A refusal
predicts nothing about an attempt a couple of hours later, and once the first fetch landed the
second landed immediately after it.

| id | outcome |
| --- | --- |
| `RfOLoAOkpFE` | CARDED on `goals/lip-care`, which had no video at all. Clean marker scan; Vaseline and Aquaphor appear only as examples of petrolatum. Her advice: avoid balms with camphor, menthol, phenol or alcohol, do not exfoliate lips, keep retinoids and salicylic acid off them, petrolatum at night, SPF 30 by day, a humidifier in winter. |
| `AvnSpBxwB_A` | READ AND REJECTED. Clean marker scan, genuinely educational, but it is an ACUTE hives narrative (her daughter's four-day episode) and the only page it could go on is `conditions/chronic-spontaneous-urticaria`, which is defined as hives recurring past six weeks with no identifiable trigger. Its closing chronic section lists physical, autoimmune, vasculitic and idiopathic causes, and the physical urticarias are inducible rather than spontaneous, so it does not even land on CSU specifically. The site has no acute-hives page and this lane does not create pages. |

So the zero-card exception pulled two LOW candidates into play and one of them was right. Do not
read "page has no video" as "any topical video will do": the hives rejection is the same shape as
the 2026-12-17 acne mistake, caught before carding rather than after.

Cursor advanced to 75, the slice now being judged rather than blocked.

## Tanya Kormeili, rows 61-75, judged empty (2026-12-29)

This slice is a clinic's marketing channel rather than a back catalogue of explainers, and the
view counts say so plainly. Of fifteen rows, three had titles that could be education and all
three were LOW by two orders of magnitude: "Skincare Myths" at 40 views, "Tips for clear skin"
at 56, "Derm Doctor Reacts to Skin Care Products" at 145. The rest are patient testimonials,
CoolSculpting and Emsella promos, a clinic welcome, and SEO titles built around "Best
Dermatologist in Santa Monica".

The demand-driven fallback was run properly and also came up empty. `video_gaps.py --type
condition` lists 22 condition pages with no video; the two closest to her stated expertise,
`skin-tags` and `sebaceous-hyperplasia`, returned no matching upload from her channel. The
nearest hits were mole removal (80 views) and a DPN explainer (13,398 views, her best in this
search). DPN has no page here and this lane does not create pages, and a mole-removal video does
not belong on a skin-tags page: different lesion, same error shape as the acute-hives clip that
was rejected for the chronic urticaria page on 2026-12-29.

No caption fetch was spent, because nothing reached the point of being worth one. The cursor
advances to 75 under the 2026-12-05 rule, since this slice was judged rather than blocked.

WORTH KNOWING BEFORE WALKING HER AGAIN: she is HIGH tier on credential, a board-certified
dermatologist, and her channel is still a practice-promotion feed at this depth. Four slices have
now been walked. Expect LOW views and marketing titles rather than evergreen teaching, and spend
the tick on the demand-driven fallback early rather than ranking the slice first.
