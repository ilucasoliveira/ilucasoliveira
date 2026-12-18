"""Generate the profile stats cards (streak, activity, languages) as SVG.

Reads public data from the GitHub GraphQL API with the workflow's token and
writes dark and light versions of each card to OUT_DIR. Standard library only.
"""

import json
import os
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from html import escape
from pathlib import Path

API = "https://api.github.com/graphql"
USER = os.environ.get("GH_USER", "ilucasoliveira")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_DIR = Path(os.environ.get("OUT_DIR", "stats"))
TOP_LANGS = 6

THEMES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "text": "#e6edf3", "muted": "#8b949e", "accent": "#3fb950", "line": "#58a6ff"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "text": "#1f2328", "muted": "#59636e", "accent": "#1a7f37", "line": "#0969da"},
}
FONT = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif\""


def query(gql, variables):
    body = json.dumps({"query": gql, "variables": variables}).encode()
    req = urllib.request.Request(API, data=body, headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        sys.exit(f"GraphQL error: {data['errors']}")
    return data["data"]


def contribution_days():
    years = query(
        "query($login:String!){user(login:$login){contributionsCollection{contributionYears}}}",
        {"login": USER},
    )["user"]["contributionsCollection"]["contributionYears"]
    days = {}
    today = datetime.now(timezone.utc).date()
    for year in sorted(years):
        start = datetime(year, 1, 1, tzinfo=timezone.utc)
        end = min(datetime(year, 12, 31, 23, 59, 59, tzinfo=timezone.utc), datetime.now(timezone.utc))
        cal = query(
            """query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){
              contributionsCollection(from:$from,to:$to){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}""",
            {"login": USER, "from": start.isoformat(), "to": end.isoformat()},
        )["user"]["contributionsCollection"]["contributionCalendar"]
        for week in cal["weeks"]:
            for d in week["contributionDays"]:
                day = date.fromisoformat(d["date"])
                if day <= today:
                    days[day] = d["contributionCount"]
    return dict(sorted(days.items()))


def streaks(days):
    ordered = list(days.items())
    longest = run = 0
    for _, count in ordered:
        run = run + 1 if count else 0
        longest = max(longest, run)
    # Today does not break the streak until it is over.
    current = 0
    items = ordered[:-1] if ordered and ordered[-1][1] == 0 else ordered
    for _, count in reversed(items):
        if not count:
            break
        current += 1
    return current, longest


def languages():
    repos = query(
        """query($login:String!){user(login:$login){repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){
          nodes{isArchived languages(first:20,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}}}""",
        {"login": USER},
    )["user"]["repositories"]["nodes"]
    totals, colors = {}, {}
    for repo in repos:
        if repo["isArchived"]:
            continue
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            totals[name] = totals.get(name, 0) + edge["size"]
            colors[name] = edge["node"]["color"] or "#8b949e"
    grand = sum(totals.values()) or 1
    top = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)[:TOP_LANGS]
    return [(name, size / grand * 100, colors[name]) for name, size in top]


def frame(theme, width, height, title, inner):
    t = THEMES[theme]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{escape(title)}">'
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="8" fill="{t["bg"]}" stroke="{t["border"]}"/>'
        f'<text x="20" y="32" {FONT} font-size="15" font-weight="600" fill="{t["text"]}">{escape(title)}</text>'
        f"{inner}</svg>\n"
    )


def streak_card(theme, total, current, longest, since):
    t = THEMES[theme]
    cols = [(f"{total:,}", "Total contributions", f"since {since:%b %Y}"), (str(current), "Current streak", "days"), (str(longest), "Longest streak", "days")]
    inner = ""
    for i, (value, label, sub) in enumerate(cols):
        x = 85 + i * 165
        color = t["accent"] if i == 1 else t["text"]
        inner += (
            f'<text x="{x}" y="88" text-anchor="middle" {FONT} font-size="30" font-weight="700" fill="{color}">{escape(value)}</text>'
            f'<text x="{x}" y="116" text-anchor="middle" {FONT} font-size="13" fill="{t["text"]}">{escape(label)}</text>'
            f'<text x="{x}" y="136" text-anchor="middle" {FONT} font-size="11" fill="{t["muted"]}">{escape(sub)}</text>'
        )
        if i:
            inner += f'<line x1="{x - 82}" y1="62" x2="{x - 82}" y2="140" stroke="{t["border"]}"/>'
    return frame(theme, 500, 160, "Contribution streak", inner)


def activity_card(theme, days):
    t = THEMES[theme]
    last = list(days.items())[-31:]
    width, height, left, right, top, bottom = 840, 240, 44, 20, 52, 196
    peak = max([c for _, c in last] + [1])
    step = (width - left - right) / max(len(last) - 1, 1)
    points = [(left + i * step, bottom - c / peak * (bottom - top)) for i, (_, c) in enumerate(last)]
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    area = f"{left},{bottom} {path} {points[-1][0]:.1f},{bottom}"
    inner = (
        f'<line x1="{left}" y1="{bottom}" x2="{width - right}" y2="{bottom}" stroke="{t["border"]}"/>'
        f'<text x="{left - 8}" y="{top + 4}" text-anchor="end" {FONT} font-size="11" fill="{t["muted"]}">{peak}</text>'
        f'<text x="{left - 8}" y="{bottom + 4}" text-anchor="end" {FONT} font-size="11" fill="{t["muted"]}">0</text>'
        f'<polygon points="{area}" fill="{t["line"]}" fill-opacity="0.15"/>'
        f'<polyline points="{path}" fill="none" stroke="{t["line"]}" stroke-width="2" stroke-linejoin="round"/>'
    )
    for (x, y), (day, count) in zip(points, last):
        inner += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{t["line"]}"><title>{day:%b %d}: {count}</title></circle>'
    for i in (0, len(last) // 2, len(last) - 1):
        inner += f'<text x="{points[i][0]:.1f}" y="{bottom + 22}" text-anchor="middle" {FONT} font-size="11" fill="{t["muted"]}">{last[i][0]:%b %d}</text>'
    return frame(theme, width, height, "Contributions in the last 31 days", inner)


def languages_card(theme, langs):
    t = THEMES[theme]
    x, bar_w = 20, 460
    inner = ""
    for name, pct, color in langs:
        w = bar_w * pct / 100
        inner += f'<rect x="{x:.2f}" y="48" width="{w:.2f}" height="10" fill="{color}"/>'
        x += w
    inner = f'<clipPath id="bar"><rect x="20" y="48" width="{bar_w}" height="10" rx="5"/></clipPath><g clip-path="url(#bar)">{inner}</g>'
    for i, (name, pct, color) in enumerate(langs):
        cx = 28 + (i % 2) * 235
        cy = 86 + (i // 2) * 26
        inner += (
            f'<circle cx="{cx}" cy="{cy - 4}" r="5" fill="{color}"/>'
            f'<text x="{cx + 12}" y="{cy}" {FONT} font-size="13" fill="{t["text"]}">{escape(name)} <tspan fill="{t["muted"]}">{pct:.1f}%</tspan></text>'
        )
    return frame(theme, 500, 160, "Most used languages", inner)


def main():
    if not TOKEN:
        sys.exit("GITHUB_TOKEN is not set")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    days = contribution_days()
    total = sum(days.values())
    current, longest = streaks(days)
    since = next((d for d, c in days.items() if c), min(days))
    langs = languages()
    for theme in THEMES:
        (OUT_DIR / f"streak-{theme}.svg").write_text(streak_card(theme, total, current, longest, since))
        (OUT_DIR / f"activity-{theme}.svg").write_text(activity_card(theme, days))
        (OUT_DIR / f"languages-{theme}.svg").write_text(languages_card(theme, langs))
    print(f"total={total} current={current} longest={longest} langs={[n for n, _, _ in langs]}")


if __name__ == "__main__":
    main()
