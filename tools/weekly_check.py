"""Weekly-log freshness check for the CodeCraftLab site.

The weekly promise ("a new entry every week") is only kept if something notices when
an entry is missing, so this script is run on a schedule by
.github/workflows/weekly-reminder.yml.

It reads the dates straight out of the published pages (weekly.html, weekly_ar.html),
so there is no second copy of the log to keep in sync:

    <section>
      <time datetime="2026-12-19">Week 1 / 2026-12-19</time>
      ...
    </section>

A file is stale when its newest entry is older than MAX_AGE_DAYS. When that happens
and GITHUB_TOKEN is present in the environment, the script opens one reminder issue
(label: weekly-update) and adds a comment to it instead of filing duplicates.

Exit status: 0 normally, 1 only with --strict (or if the pages are unreadable).
HTML comments are stripped before dates are read, so the copy-paste template at the top
of each weekly page can never be counted as a real entry.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import urllib.request

PAGES = ["weekly.html", "weekly_ar.html"]
MAX_AGE_DAYS = 8
LABEL = "weekly-update"
DATE_RE = re.compile(r'datetime="(20\d{2}-\d{2}-\d{2})"')
COMMENT_RE = re.compile(r'<!--.*?-->', re.DOTALL)

API = "https://api.github.com"


def repo_slug() -> str | None:
    slug = os.environ.get("GITHUB_REPOSITORY", "")
    return slug if "/" in slug else None


def newest(path: str) -> tuple[dt.date | None, int]:
    """Return (newest entry date, entry count) for one weekly page."""
    with open(path, encoding="utf-8") as handle:
        text = COMMENT_RE.sub("", handle.read())
    dates = [dt.date.fromisoformat(m) for m in DATE_RE.findall(text)]
    if not dates:
        return None, 0
    return max(dates), len(dates)


def api(method: str, path: str, body: dict | None = None) -> tuple[int, dict | list]:
    token = os.environ.get("GITHUB_TOKEN", "")
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Authorization", "token " + token)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "weekly-reminder")
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as exc:  # noqa: PERF203
        return exc.code, {"error": exc.read().decode("utf-8", "replace")[:300]}
    except Exception as exc:  # noqa: BLE001
        return -1, {"error": str(exc)}


def find_open_issue(slug: str) -> int | None:
    status, body = api("GET", "/repos/%s/issues?state=open&labels=%s&per_page=5" % (slug, LABEL))
    if status == 200 and isinstance(body, list) and body:
        return int(body[0]["number"])
    return None


def remind(slug: str, stale: list[tuple[str, str]], today: dt.date) -> None:
    week_start = today - dt.timedelta(days=today.weekday())
    lines = [
        "The weekly log on the course site has no entry for this week.",
        "",
        "| page | newest entry | entries |",
        "| --- | --- | --- |",
    ]
    for name, newest_date, count in stale:
        lines.append("| `%s` | %s | %s |" % (name, newest_date, count))
    lines += [
        "",
        "Add one `<section>` with a `<time datetime=\"%s\">` line to each page listed above,"
        " then push. This issue closes on its own once the entry is there." % week_start.isoformat(),
        "",
        "Template (also pasted as an HTML comment at the top of each weekly page):",
        "",
        "```html",
        "<section>",
        '  <time datetime="%s">Week N &middot; %s</time>' % (week_start, week_start),
        "  <h3>Title of this week</h3>",
        "  <ul class=\"tight\">",
        "    <li>What was added or changed.</li>",
        "    <li>What the students built.</li>",
        "    <li>What to practise or bring next week.</li>",
        "  </ul>",
        "</section>",
        "```",
    ]
    payload = "\n".join(lines)

    existing = find_open_issue(slug)
    if existing:
        api("POST", "/repos/%s/issues/%d/comments" % (slug, existing), {"body": payload})
        print("Updated reminder issue #%d." % existing)
        return

    status, body = api(
        "POST",
        "/repos/%s/issues" % slug,
        {
            "title": "Weekly update missing (week of %s)" % week_start.isoformat(),
            "body": payload,
            "labels": [LABEL],
        },
    )
    if status in (201, 200):
        print("Filed reminder issue %s" % body.get("html_url", ""))
    else:
        print("Could not file the reminder issue: HTTP %s %s" % (status, body))


def main() -> int:
    strict = "--strict" in sys.argv
    today = dt.date.today()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(root)

    stale: list[tuple[str, str, int]] = []
    for page in PAGES:
        try:
            newest_date, count = newest(page)
        except OSError as exc:
            print("FAIL  %s: %s" % (page, exc))
            return 1
        if newest_date is None:
            print("FAIL  %s has no dated entries" % page)
            stale.append((page, "none", 0))
            continue
        age = (today - newest_date).days
        if age > MAX_AGE_DAYS:
            print("STALE %s: newest entry %s is %d days old (limit %d)"
                  % (page, newest_date, age, MAX_AGE_DAYS))
            stale.append((page, newest_date.isoformat(), count))
        else:
            print("ok    %s: newest entry %s (%d day(s) old)" % (page, newest_date, age))

    if not stale:
        return 0

    slug, token = repo_slug(), os.environ.get("GITHUB_TOKEN", "")
    if slug and token:
        remind(slug, stale, today)
    else:
        print("No GITHUB_TOKEN/GITHUB_REPOSITORY in the environment: reminder not filed.")
    return 1 if strict else 0


if __name__ == "__main__":
    sys.exit(main())
