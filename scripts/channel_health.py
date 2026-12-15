#!/usr/bin/env python3
"""Flag roster channels that no longer resolve.

Creators rename their YouTube channels, which silently 404s a roster URL and
makes video-pull/backfill return empty for an active creator (this bit us on
Scott Walter and Dustin Portela). This sweep asks yt-dlp for the single newest
upload from each channel; a channel that cannot produce one is flagged so the
URL can be re-pinned (YouTube: to the stable /channel/UC... form) or the handle
muted/replaced before it wastes pulls.

TikTok handles have their own silent failure mode: the account page returns
HTTP 200 but yt-dlp cannot list its videos ("Unable to extract secondary user
ID", or "does not have any videos posted"), so the TikTok rotation keeps
handing the dead handle back and every pull wastes a tick (this bit us on
@gohealio and @drsharimarchbein). We now probe TikTok handles too, using
browser cookies (TikTok blocks cookieless fetches), at low concurrency to stay
under TikTok's rate limit. Instagram/other non-pullable channels are still
skipped. Exit status is nonzero if any checked channel is broken, so a cron can
surface it.

Usage: .venv/bin/python scripts/channel_health.py [--timeout SECONDS]
                                                   [--tiktok-cookies BROWSER]
                                                   [--skip-tiktok]
"""
import argparse
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
ROSTER = ROOT / "data" / "video-sources.yaml"


def partition(roster):
    """Split the roster into (youtube, tiktok, muted, other).

    `muted` are entries with a truthy `channel_broken` marker — already known
    broken and awaiting a re-pin/replace, so we don't re-flag them every run.
    `youtube` and `tiktok` are the pullable channels we probe; `other` is
    Instagram and anything else we cannot pull here. Pure (no network) so it
    can be unit-tested.
    """
    youtube, tiktok, muted, other = [], [], [], []
    for c in roster:
        chan = c.get("channel") or ""
        if c.get("channel_broken"):
            muted.append(c)
        elif "youtube.com" in chan:
            youtube.append(c)
        elif "tiktok.com" in chan:
            tiktok.append(c)
        else:
            other.append(c)
    return youtube, tiktok, muted, other


def check_channel(url, timeout, cookies_browser=None):
    """Return (ok, detail). ok=True if yt-dlp lists >=1 entry from the channel.

    When cookies_browser is set (required for TikTok), yt-dlp reads that
    browser's cookies via the YTDLP_COOKIES_FROM_BROWSER env var, which the
    project's other scripts also honor.
    """
    env = os.environ.copy()
    if cookies_browser:
        env["YTDLP_COOKIES_FROM_BROWSER"] = cookies_browser
    cmd = ["yt-dlp", "--flat-playlist", "--playlist-end", "1",
           "--print", "id", "--no-warnings"]
    if cookies_browser:
        cmd += ["--cookies-from-browser", cookies_browser]
    cmd.append(url)
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout, env=env,
        )
    except FileNotFoundError:
        return False, "yt-dlp not installed"
    except subprocess.TimeoutExpired:
        return False, f"timed out after {timeout}s"
    if proc.returncode == 0 and proc.stdout.strip():
        return True, proc.stdout.strip().splitlines()[0]
    err = (proc.stderr or proc.stdout or "no output").strip().splitlines()
    return False, err[-1] if err else "empty"


def probe(entries, timeout, workers, cookies_browser=None):
    """Probe a set of channels concurrently; return list of (entry, detail) broken."""
    broken = []
    if not entries:
        return broken
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(check_channel, c["channel"], timeout, cookies_browser): c
                for c in entries}
        for fut in concurrent.futures.as_completed(futs):
            c = futs[fut]
            ok, detail = fut.result()
            if not ok:
                broken.append((c, detail))
    return broken



def newest_dated_upload_on_record(roster_slugs):
    """Newest upload date ON RECORD per creator, from data already on disk.

    Sources: every carded video's posted: date across data/, plus any
    video-candidates row carrying one. No network calls.

    READ THE NAME LITERALLY. This is NOT a dormancy measure, and it was built
    as one before being measured on 2026-12-13: of 1,419 candidate rows, 554
    carry a usable posted date and ALL 554 ARE TIKTOK. No YouTube candidate row
    carries one. So for a YouTube creator this reduces to "newest video we
    CARDED", which the caption bottleneck governs rather than the creator: with
    the lane managing roughly one card a week, an active channel looks silent.
    muneeb-shah (@dermdoctor) proved it, showing 2025-02-11 while unbroken and
    pulled 2026-09-12.

    So a flag here means "we hold no recent dated upload", which is a prompt to
    check the channel and nothing more.

    WHY THE OBVIOUS FIX DOES NOT EXIST (established 2026-12-15, correcting what
    this docstring said before). It is NOT that video_scan.py skips the field for
    YouTube: it asks yt-dlp for %(upload_date)s identically on both platforms and
    maps it to posted:. YouTube's FLAT-PLAYLIST EXTRACTOR RETURNS "NA" for it,
    verified directly against a channel, while TikTok's returns a real date. So
    the only way to date a YouTube candidate is a per-video metadata call, which
    at roster scale is a call per upload on every sweep.
    That is also why video_scan.py tags each row with _feed_rank (0 = newest on
    that channel) and the pending list sorts on feed_rank ascending with posted
    only as a tie-break: freshest-first ordering for YouTube is ALREADY handled
    and does not depend on a date. An earlier queue row of mine claimed it was
    broken; it is not.
    """
    import glob
    import yaml as _yaml
    newest = {}
    def note(slug, posted):
        if not slug or not posted:
            return
        s = str(posted).strip()
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
            return
        if slug not in newest or s > newest[slug]:
            newest[slug] = s
    for f in glob.glob("data/*/*.md"):
        raw = pathlib.Path(f).read_text()
        if "videos:" not in raw:
            continue
        try:
            fm = _yaml.safe_load(raw.split("---", 2)[1]) or {}
        except Exception:
            continue
        for card in (fm.get("videos") or []):
            if isinstance(card, dict):
                note(card.get("creator_slug"), card.get("posted"))
    qf = pathlib.Path("data/queues/video-candidates.yaml")
    if qf.exists():
        try:
            for row in (_yaml.safe_load(qf.read_text()) or []):
                if isinstance(row, dict):
                    note(row.get("creator_slug"), row.get("posted"))
        except Exception:
            pass
    return {s: newest.get(s) for s in roster_slugs}

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--timeout", type=int, default=40)
    ap.add_argument("--dormant-days", type=int, default=365,
                    help="flag creators with no DATED upload on record newer than this")
    ap.add_argument("--tiktok-cookies", default="chrome",
                    help="browser to read cookies from for TikTok checks")
    ap.add_argument("--skip-tiktok", action="store_true",
                    help="do not probe TikTok handles (YouTube only)")
    args = ap.parse_args(argv)

    roster = yaml.safe_load(ROSTER.read_text())
    youtube, tiktok, muted, other = partition(roster)

    yt_broken = probe(youtube, args.timeout, 8)
    tk_broken = []
    if not args.skip_tiktok:
        # low concurrency to stay under TikTok's rate limit
        tk_broken = probe(tiktok, args.timeout, 2, cookies_browser=args.tiktok_cookies)

    tk_note = "skipped" if args.skip_tiktok else f"{len(tiktok)} checked"
    print(f"checked {len(youtube)} YouTube channels; TikTok {tk_note}; "
          f"{len(other)} other/IG skipped; {len(muted)} known-broken muted")
    if muted:
        print("known-broken (muted; re-pin or replace to clear): "
              + ", ".join(c["creator_slug"] for c in muted))

    if not yt_broken and not tk_broken:
        print("all checked channels resolve.")

    # Dormancy, from data already on disk. A resolving channel can still be dead.
    import datetime as _dt
    cutoff = (_dt.date.today() - _dt.timedelta(days=args.dormant_days)).isoformat()
    slugs = [e["creator_slug"] for e in (youtube + (tiktok if not args.skip_tiktok else []))]
    newest = newest_dated_upload_on_record(slugs)
    stale = sorted(((s, d) for s, d in newest.items() if d and d < cutoff), key=lambda x: x[1])
    unknown = sorted(s for s, d in newest.items() if not d)
    if stale:
        print(f"\n{len(stale)} creator(s) with no DATED upload on record since {cutoff}.")
        print("  NOT a dormancy list: YouTube flat-playlist returns NA for upload_date,")
        print("  so for YouTube creators this tracks carding recency, not publication.")
        for s, d in stale:
            print(f"  - {s}: newest detected upload {d}")
    if unknown:
        print(f"\n{len(unknown)} creator(s) with NO detected upload date at all "
              f"(never scanned, or never carded): {', '.join(unknown)}")
        return 0

    if yt_broken:
        print(f"\n{len(yt_broken)} YouTube BROKEN — re-pin to a stable /channel/UC... URL:")
        for c, detail in sorted(yt_broken, key=lambda x: x[0]["creator_slug"]):
            flag = " [FLAGSHIP]" if c.get("flagship") else ""
            print(f"  - {c['creator_slug']}{flag}: {c['channel']}\n      -> {detail}")
    if tk_broken:
        print(f"\n{len(tk_broken)} TikTok UN-PULLABLE — mark channel_broken (mute) "
              f"and replace the creator, or fix the handle:")
        for c, detail in sorted(tk_broken, key=lambda x: x[0]["creator_slug"]):
            flag = " [FLAGSHIP]" if c.get("flagship") else ""
            print(f"  - {c['creator_slug']}{flag}: {c['channel']}\n      -> {detail}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
