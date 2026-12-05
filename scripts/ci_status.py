#!/usr/bin/env python3
"""Report whether the deploy pipeline is actually shipping.

Why this exists: between 2026-10-18 and 2026-11-06 the site did not deploy
once. `build.yml` gates deploy on the test suite, two tests went red, and 96
consecutive runs failed. Nothing noticed, because every tick's definition of
done ended at `git push` and no part of the loop ever read CI back. Content
lint passed the whole time; the content was fine and simply never shipped.

This is the missing feedback edge. It is deliberately CHEAP (one `gh run list`
call, no waiting on the current run) so a tick can afford to call it every
time.

IT ANSWERS TWO QUESTIONS, and conflating them caused a real misreport. The
original version reported only on the last COMPLETED run, which catches a
breakage within one tick-cycle. But every cron prompt calls this immediately
after pushing, under "A PUSH IS NOT A SHIP", where a bare `CI GREEN` is read as
"my commit shipped". On 2026-12-05 a tick pushed 04377d9, saw GREEN belonging to
fd9308d (the previous tick's commit), and reported a page as shipped while
HEAD's own run was still in flight and the URL 404'd. A live fetch caught it;
this gate did not.

So the output now leads with HEAD's OWN state (shipped / still running / no run
yet / failed) and reports pipeline health second.

Exit codes: 0 nothing is failing, 1 something FAILED (HEAD's run or the last
completed run), 2 cannot tell. An exit of 0 does NOT by itself mean HEAD
shipped; read the first line.
"""
import collections
import json
import subprocess
import sys

LIMIT = 15

Verdict = collections.namedtuple("Verdict", "head_state text exit_code")

CONCLUSIVE = ("success", "failure")


def _runs():
    try:
        out = subprocess.run(
            ["gh", "run", "list", "--limit", str(LIMIT),
             "--json", "status,conclusion,displayTitle,databaseId,createdAt,headSha"],
            capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"could not run gh ({exc})"
    if out.returncode != 0:
        return None, (out.stderr or "gh failed").strip().splitlines()[0]
    try:
        return json.loads(out.stdout), None
    except json.JSONDecodeError:
        return None, "gh returned unparseable json"


def _head_sha():
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"],
                             capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return out.stdout.strip() or None if out.returncode == 0 else None


def verdict(runs, head_sha):
    """Decide what to say. Pure, so the states can be tested directly.

    `head_state` is one of success, failure, pending, absent, unknown.
    """
    done = [r for r in runs
            if r.get("status") == "completed"
            and r.get("conclusion") in CONCLUSIVE]
    streak = 0
    for r in done:
        if r.get("conclusion") == "failure":
            streak += 1
        else:
            break

    def health():
        if not done:
            return ("  CI STATUS UNKNOWN: no conclusive run in the last %d "
                    "(only in-flight, cancelled or skipped)." % LIMIT), 2
        latest = done[0]
        if latest.get("conclusion") == "success":
            return ("  CI GREEN: last completed run succeeded (%s, %s)"
                    % (latest["createdAt"][:16], latest["databaseId"])), 0
        lines = ["  CI RED: the last completed run FAILED (%s, run %s)"
                 % (latest["createdAt"][:16], latest["databaseId"]),
                 "  title: %s" % str(latest.get("displayTitle", ""))[:70]]
        if streak > 1:
            lines.append("  consecutive failures: %d" % streak)
            lines.append("  NOTHING HAS DEPLOYED since before that streak "
                         "began. Content pushed meanwhile is in the repo but "
                         "not on the site.")
        lines.append("  diagnose: gh run view <id> --log-failed")
        lines.append("  note: `gh run rerun --failed` does NOT work on this "
                     "single-job workflow (it uploads a second pages "
                     "artifact). Re-trigger with `gh workflow run build.yml`.")
        return "\n".join(lines), 1

    health_text, health_exit = health()

    if head_sha is None:
        return Verdict("unknown",
                       "CI: cannot determine HEAD (git rev-parse failed), so "
                       "whether YOUR commit shipped is unknown.\n" + health_text,
                       max(health_exit, 2) if health_exit == 2 else health_exit)

    mine = [r for r in runs if (r.get("headSha") or "") == head_sha]
    short = head_sha[:8]

    done_mine = [r for r in mine if r.get("status") == "completed"
                 and r.get("conclusion") in CONCLUSIVE]
    if done_mine:
        r = done_mine[0]
        if r.get("conclusion") == "success":
            return Verdict("success",
                           "SHIPPED: HEAD %s ran and SUCCEEDED (run %s).\n%s"
                           % (short, r["databaseId"], health_text),
                           health_exit)
        return Verdict("failure",
                       "CI RED FOR YOUR COMMIT: HEAD %s FAILED (run %s). It "
                       "is NOT on the site.\n%s"
                       % (short, r["databaseId"], health_text), 1)

    if mine:
        return Verdict("pending",
                       "NOT SHIPPED YET: HEAD %s has a run still in flight "
                       "(%s). Any CI GREEN line below belongs to an EARLIER "
                       "commit, not yours.\n%s"
                       % (short, mine[0].get("status"), health_text),
                       health_exit)

    return Verdict("absent",
                   "NOT SHIPPED YET: no run exists for HEAD %s. Run creation "
                   "lags (observed ~38 min) and the runs API is itself "
                   "eventually consistent, so this is not evidence of "
                   "failure.\n%s" % (short, health_text),
                   health_exit)


def main():
    runs, err = _runs()
    if runs is None:
        # Never fail a tick just because CI is unreachable; say so and move on.
        print(f"CI STATUS UNKNOWN: {err}")
        return 2
    # `cancelled` is not breakage. build.yml sets concurrency
    # cancel-in-progress, so pushing twice in quick succession cancels the
    # first run; treating that as RED would cry wolf and train the operator to
    # ignore the check. Only success and failure are verdicts.
    v = verdict(runs, _head_sha())
    print(v.text)
    return v.exit_code


if __name__ == "__main__":
    sys.exit(main())
