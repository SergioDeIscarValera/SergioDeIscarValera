"""Draw the live numbers of the profile from the GitHub API.

    GITHUB_TOKEN=... python3 tools/stats.py OUTDIR [login]

Writes three cards into OUTDIR:

- skyline.svg  the contribution calendar of the last year as a 3D skyline,
               with the streaks, the best day, releases and stars above it;
- clock.svg    when the commits land, by hour and weekday, Madrid time;
- orbit.svg    the languages of the code, by bytes, as planets round a sun.

With GITHUB_TOKEN alone it reads the public repositories the user owns, forks
left out. With PROFILE_TOKEN set (a token of the user's own) it also reads the
private ones for the clock and the languages; their names are never written.
Stars and releases count public repositories only. Standard library only, so
the workflow runs it without installing anything.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path

from brand import (
    BG,
    CREAM,
    EDGE,
    GOLD,
    GOLD_DIM,
    MUTED,
    PANEL,
    RED,
    RED_BRIGHT,
    card_back,
    card_edge,
    esc,
    slab_title,
    finish,
    svg_open,
)

try:
    from zoneinfo import ZoneInfo

    LOCAL = ZoneInfo("Europe/Madrid")
except Exception:  # no tz database on the machine: fall back to UTC
    LOCAL = dt.timezone.utc

API = "https://api.github.com/graphql"

# Build files, markup and shaders say little about what someone writes.
SKIP = {"HTML", "CSS", "SCSS", "Shell", "Makefile", "Dockerfile", "Batchfile", "CMake",
        "PowerShell", "ShaderLab", "HLSL", "GLSL", "Procfile", "Jupyter Notebook"}

SWATCHES = [GOLD, RED_BRIGHT, CREAM, "#d9822b", "#7fb0a8", "#b48ead"]

USER_QUERY = """
query($login: String!) {
  user(login: $login) {
    id
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""

REPO_QUERY = """
query($login: String!, $privacy: RepositoryPrivacy, $after: String) {
  user(login: $login) {
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, isFork: false, privacy: $privacy) {
      pageInfo { hasNextPage endCursor }
      nodes {
        name
        isPrivate
        stargazerCount
        releases { totalCount }
        defaultBranchRef { name }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""

HISTORY = """
history(author: {id: $id}, since: $since, first: 100%s) {
  nodes { committedDate }
  pageInfo { hasNextPage endCursor }
}
"""

WEEKDAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]


# Fetching.

def graphql(token: str, query: str, variables: dict) -> dict:
    body = json.dumps({"query": query, "variables": variables}).encode()
    req = urllib.request.Request(
        API,
        data=body,
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    if data.get("errors") and not data.get("data"):
        raise SystemExit(f"GitHub API refused the query: {data['errors'][0].get('message')}")
    return data["data"]


def fetch_repos(token: str, login: str, private: bool) -> list[dict]:
    repos, after = [], None
    while True:
        data = graphql(token, REPO_QUERY, {"login": login, "privacy": None if private else "PUBLIC", "after": after})
        page = data["user"]["repositories"]
        repos.extend(page["nodes"])
        if not page["pageInfo"]["hasNextPage"]:
            return repos
        after = page["pageInfo"]["endCursor"]


def fetch_commit_times(token: str, login: str, user_id: str, repos: list[dict]) -> list[dt.datetime]:
    """Commit times of the user on the default branch of each repository, last year."""
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=365)).strftime("%Y-%m-%dT%H:%M:%SZ")
    times: list[dt.datetime] = []
    pending = [(r["name"], None) for r in repos if r.get("defaultBranchRef")]
    while pending:
        batch, pending = pending[:8], pending[8:]
        parts = []
        for i, (name, cursor) in enumerate(batch):
            after = f", after: {json.dumps(cursor)}" if cursor else ""
            parts.append(
                f"r{i}: repository(owner: $login, name: {json.dumps(name)}) {{ defaultBranchRef {{ target {{"
                f" ... on Commit {{ {HISTORY % after} }} }} }} }}"
            )
        query = "query($login: String!, $id: ID!, $since: GitTimestamp!) {\n" + "\n".join(parts) + "\n}"
        data = graphql(token, query, {"login": login, "id": user_id, "since": since})
        for i, (name, _) in enumerate(batch):
            repo = (data or {}).get(f"r{i}") or {}
            target = ((repo.get("defaultBranchRef") or {}).get("target")) or {}
            history = target.get("history")
            if not history:
                continue
            for node in history["nodes"]:
                times.append(dt.datetime.fromisoformat(node["committedDate"].replace("Z", "+00:00")))
            if history["pageInfo"]["hasNextPage"]:
                pending.append((name, history["pageInfo"]["endCursor"]))
    return times


# Summaries.

def streaks(days: list[tuple[dt.date, int]]) -> tuple[int, int]:
    longest = run = 0
    for _, count in days:
        run = run + 1 if count else 0
        longest = max(longest, run)
    current = 0
    tail = list(reversed(days))
    if tail and tail[0][1] == 0:  # today may still be empty
        tail = tail[1:]
    for _, count in tail:
        if not count:
            break
        current += 1
    return current, longest


def summarise(user: dict, repos: list[dict], times: list[dt.datetime]) -> dict:
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [[(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]]
             for w in cal["weeks"]]
    days = [d for w in weeks for d in w]
    current, longest = streaks(days)
    best = max(days, key=lambda d: d[1]) if days else (dt.date.today(), 0)

    public = [r for r in repos if not r["isPrivate"]]
    langs: dict[str, int] = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name not in SKIP:
                langs[name] = langs.get(name, 0) + edge["size"]
    total = sum(langs.values()) or 1
    ranked = sorted(langs.items(), key=lambda kv: kv[1], reverse=True)

    grid = [[0] * 24 for _ in range(7)]
    for t in times:
        local = t.astimezone(LOCAL)
        grid[local.weekday()][local.hour] += 1

    return {
        "weeks": weeks,
        "contributions": cal["totalContributions"],
        "current_streak": current,
        "longest_streak": longest,
        "best_day": best,
        "releases": sum(r["releases"]["totalCount"] for r in public),
        "stars": sum(r["stargazerCount"] for r in public),
        "languages": [(name, size / total) for name, size in ranked[:6]],
        "bytes": total,
        "grid": grid,
        "commits": len(times),
    }


# Drawing helpers.

def shade(hex_colour: str, factor: float) -> str:
    r, g, b = (int(hex_colour[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(c * factor))) for c in (r, g, b))


def mix(a: str, b: str, t: float) -> str:
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(ca, cb))


def pts(*points: tuple[float, float]) -> str:
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def human_bytes(n: int) -> tuple[str, str]:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1000 or unit == "GB":
            return (f"{n:.1f}" if unit != "B" and n < 100 else f"{n:.0f}"), unit
        n /= 1000
    return f"{n:.0f}", "GB"


def stars_field(w: int, h: int, count: int, seed: int, period: float, top: int = 0, phases: int = 4) -> str:
    """Twinkling stars, in a few groups that share one animation each: one per star costs a frame budget."""
    rnd = random.Random(seed)
    groups: list[list[str]] = [[] for _ in range(phases)]
    for i in range(count):
        x, y = rnd.uniform(16, w - 16), rnd.uniform(top, h - 16)
        r = rnd.choice((0.6, 0.8, 1.1))
        groups[i % phases].append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}"/>')
    return "".join(f'<g class="twinkle" style="animation-delay:-{k * period / phases:.1f}s" fill="{CREAM}" opacity=".35">'
                   f'{"".join(g)}</g>' for k, g in enumerate(groups))


# 1. The skyline.

def draw_skyline(s: dict, today: dt.date) -> str:
    w, h = 1280, 700
    weeks = s["weeks"]
    counts = sorted(c for wk in weeks for _, c in wk if c)
    peak = counts[-1] if counts else 1
    hot = counts[int(len(counts) * 0.95)] if counts else peak + 1  # top 5% of active days

    css = f"""
.lead{{font:500 19px Sans,system-ui,sans-serif;fill:{MUTED}}}
.big{{font-family:Slab,Georgia,serif;font-size:40px;fill:{GOLD}}}
.unit{{font:600 15px Mono,ui-monospace,monospace;fill:{GOLD_DIM};letter-spacing:1px}}
.label{{font:600 13px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:2px}}
.month{{font:500 13px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:2px}}
.foot{{font:500 13px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:2px}}
.tile{{animation:rise .5s ease-out both}}
.t{{transform-box:fill-box;transform-origin:center bottom;animation:up .9s cubic-bezier(.2,.9,.3,1.15) both}}
@keyframes rise{{from{{opacity:0;transform:translateY(8px)}}}}
@keyframes up{{from{{transform:scaleY(0)}}}}
"""
    best_date, best_count = s["best_day"]
    tiles = [
        (f"{s['contributions']:,}", "", "CONTRIBUTIONS"),
        (str(s["current_streak"]), "DAYS", "CURRENT STREAK"),
        (str(s["longest_streak"]), "DAYS", "LONGEST STREAK"),
        (str(best_count), best_date.strftime("%d %b").upper(), "BEST DAY"),
        (str(s["releases"]), "", "RELEASES"),
        (str(s["stars"]), "", "STARS EARNED"),
    ]
    out = svg_open(
        w, h, "The numbers",
        f"The contribution calendar of the last year drawn as a 3D skyline. "
        f"{s['contributions']} contributions, a current streak of {s['current_streak']} days, "
        f"a longest streak of {s['longest_streak']} days, {best_count} on the best day, "
        f"{s['releases']} releases shipped and {s['stars']} stars earned.",
        css, ("Slab", "Mono", "Sans"),
    )
    out += card_back(w, h)
    out += slab_title(48, 82, "THE NUMBERS", 46, shadow=4)
    out += '<text class="lead" x="48" y="116">The last twelve months, straight from the GitHub API. Redrawn twice a day.</text>\n'

    tile_w, gap, ty = (1184 - 5 * 14) / 6, 14, 146
    for i, (value, unit, label) in enumerate(tiles):
        x = 48 + i * (tile_w + gap)
        out += f'<g class="tile" style="animation-delay:{0.05 + i * 0.07:.2f}s">'
        out += f'<rect x="{x:.1f}" y="{ty}" width="{tile_w:.1f}" height="100" rx="12" fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>'
        out += f'<rect x="{x + 20:.1f}" y="{ty}" width="34" height="3" fill="{RED if i in (1, 3) else GOLD_DIM}"/>'
        out += f'<text x="{x + 20:.1f}" y="{ty + 54}"><tspan class="big">{esc(value)}</tspan>'
        if unit:
            out += f'<tspan class="unit" dx="8">{esc(unit)}</tspan>'
        out += "</text>"
        out += f'<text class="label" x="{x + 21:.1f}" y="{ty + 80}">{esc(label)}</text></g>\n'

    # Oblique projection: weeks run along u, weekdays along v, height straight up.
    ux, uy, vx, vy = 19.6, 2.0, -7.0, 8.4
    ox, oy = 128.0, 466.0
    max_h = 210.0
    inset = 0.14

    def corner(wi: float, di: float) -> tuple[float, float]:
        return ox + wi * ux + di * vx, oy + wi * uy + di * vy

    # The ground plate under the year.
    n = len(weeks)
    out += (f'<polygon points="{pts(corner(-0.4, -0.4), corner(n + 0.4, -0.4), corner(n + 0.4, 7.4), corner(-0.4, 7.4))}" '
            f'fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>\n')

    towers = []
    last = None
    for wi, wk in enumerate(weeks):
        for date, count in wk:
            di = (date.weekday() + 1) % 7  # Sunday first, as GitHub draws it
            towers.append((di, wi, date, count))
            last = (wi, di, count)
    towers.sort(key=lambda t: (t[0], t[1]))

    for di, wi, date, count in towers:
        a = corner(wi + inset, di + inset)
        b = corner(wi + 1 - inset, di + inset)
        c = corner(wi + 1 - inset, di + 1 - inset)
        d = corner(wi + inset, di + 1 - inset)
        if not count:
            out += f'<polygon points="{pts(a, b, c, d)}" fill="#1d1b17"/>'
            continue
        level = math.sqrt(count / peak)
        hgt = 3 + max_h * level
        top = RED_BRIGHT if count >= hot else mix(GOLD_DIM, GOLD, min(1.0, level * 1.25))
        up = lambda p: (p[0], p[1] - hgt)  # noqa: E731
        delay = 0.15 + wi * 0.025 + di * 0.01
        out += f'<g class="t" style="animation-delay:{delay:.2f}s">'
        out += f'<polygon points="{pts(d, c, up(c), up(d))}" fill="{shade(top, 0.62)}"/>'
        out += f'<polygon points="{pts(b, c, up(c), up(b))}" fill="{shade(top, 0.42)}"/>'
        out += f'<polygon points="{pts(up(a), up(b), up(c), up(d))}" fill="{top}"/>'
        out += "</g>"
    out += "\n"

    # Today: a pulsing beacon on the last day of the calendar.
    if last:
        wi, di, count = last
        cx, cy = corner(wi + 0.5, di + 0.5)
        lift = 3 + max_h * math.sqrt(count / peak) if count else 0
        out += f'<circle id="today" cx="{cx:.1f}" cy="{cy - lift - 10:.1f}" r="5" fill="{RED_BRIGHT}"/>\n'

    # Month labels along the front edge.
    seen = None
    for wi, wk in enumerate(weeks):
        month = wk[0][0].month
        if month != seen and wi < n - 2:
            seen = month
            x, y = corner(wi, 7.4)
            out += f'<text class="month" x="{x:.1f}" y="{y + 22:.1f}">{wk[0][0].strftime("%b").upper()}</text>'
    out += "\n"
    out += f'<text class="foot" x="48" y="{h - 26}">LOW</text>'
    for i, col in enumerate([GOLD_DIM, mix(GOLD_DIM, GOLD, .5), GOLD, RED_BRIGHT]):
        out += f'<rect x="{92 + i * 22}" y="{h - 38}" width="16" height="14" rx="3" fill="{col}"/>'
    out += f'<text class="foot" x="186" y="{h - 26}">HIGH</text>'
    out += f'<text class="foot" x="{w - 48}" y="{h - 26}" text-anchor="end">UPDATED {today.isoformat()}</text>\n'
    return out + card_edge(w, h)


# 2. The clock.

def draw_clock(s: dict) -> str:
    w, h = 640, 640
    cx, cy = 320, 334
    r0, step = 64, 19
    rings = [r0 + i * step for i in range(7)]
    grid = s["grid"]
    flat = sorted(((grid[d][hr], d, hr) for d in range(7) for hr in range(24)), reverse=True)
    peak = flat[0][0] or 1
    hot = {(d, hr) for c, d, hr in flat[:3] if c}

    by_hour = [sum(grid[d][hr] for d in range(7)) for hr in range(24)]
    by_day = [sum(row) for row in grid]
    peak_hour = max(range(24), key=lambda hr: by_hour[hr])
    busy_day = max(range(7), key=lambda d: by_day[d])

    css = f"""
.sub{{font:600 12px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:2px}}
.hour{{font:600 14px Mono,ui-monospace,monospace;fill:{MUTED}}}
.day{{font:700 11px Mono,ui-monospace,monospace;fill:{GOLD_DIM};paint-order:stroke;stroke:{PANEL};stroke-width:4px}}
.val{{font-family:Slab,Georgia,serif;font-size:26px;fill:{GOLD}}}
.label{{font:600 11px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:2px}}
#sweep{{transform-box:view-box;transform-origin:{cx}px {cy}px;animation:spin 6s linear infinite}}
.dot{{transform-box:fill-box;transform-origin:center;animation:pop .5s ease-out both}}
#hot{{animation:glow 2s ease-in-out infinite}}
.twinkle{{animation:tw 6s ease-in-out infinite}}
#core{{animation:glow 1.5s ease-in-out infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
@keyframes pop{{from{{transform:scale(0)}}}}
@keyframes glow{{50%{{opacity:.55}}}}
@keyframes tw{{50%{{opacity:.05}}}}"""
    out = svg_open(
        w, h, "When I code",
        f"A radial punchcard of {s['commits']} commits of the last year by hour and weekday, Madrid time. "
        f"The peak hour is {peak_hour:02d}:00 and the busiest day is {WEEKDAYS[busy_day].title()}.",
        css, ("Slab", "Mono", "Sans"),
    )
    out += card_back(w, h)
    out += stars_field(w, h, 40, 7, period=6, top=110)
    out += slab_title(40, 72, "WHEN I CODE", 40, shadow=4)
    out += '<text class="sub" x="42" y="100">COMMITS BY HOUR AND WEEKDAY · MADRID</text>\n'

    outer = rings[-1] + 12
    out += f'<circle cx="{cx}" cy="{cy}" r="{outer}" fill="{PANEL}" stroke="{EDGE}" stroke-width="2"/>'
    for r in rings:
        out += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{EDGE}" stroke-width="1"/>'
    for hr in range(24):
        a = math.radians(hr * 15 - 90)
        x1, y1 = cx + (r0 - 10) * math.cos(a), cy + (r0 - 10) * math.sin(a)
        x2, y2 = cx + outer * math.cos(a), cy + outer * math.sin(a)
        wide = hr % 6 == 0
        out += (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{EDGE}" '
                f'stroke-width="{2 if wide else 1}"/>')
        tx, ty = cx + (outer + 10) * math.cos(a), cy + (outer + 10) * math.sin(a)
        tick_end = (cx + (outer + 4) * math.cos(a), cy + (outer + 4) * math.sin(a))
        out += (f'<line x1="{x2:.1f}" y1="{y2:.1f}" x2="{tick_end[0]:.1f}" y2="{tick_end[1]:.1f}" '
                f'stroke="{GOLD_DIM if wide else EDGE}" stroke-width="2"/>')
        if wide:
            lx, ly = cx + (outer + 26) * math.cos(a), cy + (outer + 26) * math.sin(a)
            out += f'<text class="hour" x="{lx:.1f}" y="{ly + 5:.1f}" text-anchor="middle">{hr:02d}</text>'
        del tx, ty
    out += "\n"

    # The radar sweep: a wedge of fading slices that turns forever.
    out += '<g id="sweep">'
    slices = 14
    for i in range(slices):
        a1 = math.radians(-90 - (i + 1) * 2.4)
        a2 = math.radians(-90 - i * 2.4)
        p1 = (cx + outer * math.cos(a1), cy + outer * math.sin(a1))
        p2 = (cx + outer * math.cos(a2), cy + outer * math.sin(a2))
        op = 0.22 * (1 - i / slices) ** 1.6
        out += (f'<path d="M{cx} {cy}L{p1[0]:.1f} {p1[1]:.1f}A{outer} {outer} 0 0 1 {p2[0]:.1f} {p2[1]:.1f}Z" '
                f'fill="{GOLD}" opacity="{op:.3f}"/>')
    out += f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - outer}" stroke="{GOLD}" stroke-width="2" opacity=".8"/>'
    out += "</g>\n"

    hot_dots = []  # drawn last, in one group that glows: one animation, not one per dot
    for d in range(7):
        for hr in range(24):
            c = grid[d][hr]
            a = math.radians(hr * 15 + 7.5 - 90)
            x, y = cx + rings[d] * math.cos(a), cy + rings[d] * math.sin(a)
            if not c:
                out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.2" fill="{EDGE}"/>'
                continue
            r = 1.8 + 7.4 * math.sqrt(c / peak)
            colour = RED_BRIGHT if (d, hr) in hot else mix(GOLD_DIM, GOLD, math.sqrt(c / peak))
            delay = 0.1 + hr * 0.03 + d * 0.02
            dot = (f'<circle class="dot" style="animation-delay:{delay:.2f}s" cx="{x:.1f}" cy="{y:.1f}" '
                   f'r="{r:.1f}" fill="{colour}"/>')
            if (d, hr) in hot:
                out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 6:.1f}" fill="{RED_BRIGHT}" opacity=".18"/>'
                hot_dots.append(dot)
            else:
                out += dot
    out += f'<g id="hot">{"".join(hot_dots)}</g>\n'
    # Weekday initials on the midnight spoke, between the 23h and the 00h dots.
    a = math.radians(-90)
    for d, r in enumerate(rings):
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        out += f'<text class="day" x="{x:.1f}" y="{y + 3.5:.1f}" text-anchor="middle">{WEEKDAYS[d][0]}</text>'
    out += "\n"

    out += f'<circle cx="{cx}" cy="{cy}" r="{r0 - 16}" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>'
    out += f'<circle cx="{cx}" cy="{cy}" r="22" fill="none" stroke="{GOLD_DIM}" stroke-width="2" stroke-dasharray="3 5"/>'
    out += f'<circle id="core" cx="{cx}" cy="{cy}" r="7" fill="{RED_BRIGHT}"/>\n'

    readouts = [
        (f"{peak_hour:02d}:00", "PEAK HOUR"),
        (WEEKDAYS[busy_day][:3], "BUSIEST DAY"),
        (f"{s['commits']:,}", "COMMITS READ"),
    ]
    for i, (value, label) in enumerate(readouts):
        x = 40 + i * 200
        out += f'<rect x="{x}" y="566" width="3" height="44" fill="{RED if i == 0 else GOLD_DIM}"/>'
        out += f'<text class="val" x="{x + 16}" y="590">{esc(value)}</text>'
        out += f'<text class="label" x="{x + 17}" y="608">{esc(label)}</text>'
    out += "\n"
    return out + card_edge(w, h)


# 3. The orbit.

def _lerp_quarters(t: float, values: tuple[float, ...]) -> float:
    """Piecewise linear through values at t = 0, .25, .5, .75 and 1."""
    k = min(int(t * 4), 3)
    f = t * 4 - k
    return values[k] + (values[k + 1] - values[k]) * f


def _lerp_steps(t: float, points: tuple[tuple[float, float], ...]) -> float:
    for (t0, v0), (t1, v1) in zip(points, points[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ((t - t0) / (t1 - t0) if t1 > t0 else 0)
    return points[-1][1]


def draw_orbit(s: dict) -> str:
    w, h = 640, 640
    cx, cy = 320, 380
    langs = s["languages"]
    value, unit = human_bytes(s["bytes"])
    css = f"""
.sub{{font:600 12px Mono,ui-monospace,monospace;fill:{MUTED};letter-spacing:2px}}
.sun{{font-family:Slab,Georgia,serif;font-size:24px;fill:{BG}}}
.sununit{{font:700 11px Mono,ui-monospace,monospace;fill:{BG};letter-spacing:2px}}
.name{{font:600 14px Sans,system-ui,sans-serif;fill:{CREAM}}}
.pct{{font:600 12px Mono,ui-monospace,monospace;fill:{MUTED}}}
.twinkle{{animation:tw 4s ease-in-out infinite}}
#corona{{transform-box:fill-box;transform-origin:center;animation:breathe 5s ease-in-out infinite}}
.planet{{transform-origin:0 0;animation-timing-function:linear;animation-iteration-count:infinite}}
@keyframes tw{{50%{{opacity:.05}}}}
@keyframes breathe{{50%{{transform:scale(1.08);opacity:.7}}}}"""
    out = svg_open(
        w, h, "What I write",
        f"{value} {unit} of code. " + ", ".join(f"{n} {p:.0%}" for n, p in langs) + ".",
        css, ("Slab", "Mono", "Sans"),
    )
    out += card_back(w, h)
    out += stars_field(w, h, 70, 11, period=4, top=110)
    out += slab_title(40, 72, "WHAT I WRITE", 40, shadow=4)
    out += '<text class="sub" x="42" y="100">LANGUAGES BY BYTES OF CODE</text>\n'
    out += ('<defs><radialGradient id="glow"><stop offset="0" stop-color="#f1c32d" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#f1c32d" stop-opacity="0"/></radialGradient></defs>')

    tilt = 0.52
    radii = [118 + i * 26 for i in range(len(langs))]
    for r in radii:  # far halves of the orbits, behind the sun
        out += (f'<path d="M{cx - r} {cy}A{r} {r * tilt:.1f} 0 0 1 {cx + r} {cy}" fill="none" '
                f'stroke="{EDGE}" stroke-width="1.5"/>')
    out += f'<circle id="corona" cx="{cx}" cy="{cy}" r="92" fill="url(#glow)"/>'
    out += f'<circle cx="{cx}" cy="{cy}" r="52" fill="{GOLD}"/>'
    out += f'<circle cx="{cx - 12}" cy="{cy - 14}" r="18" fill="#f7d65e" opacity=".55"/>'
    out += f'<text class="sun" x="{cx}" y="{cy + 3}" text-anchor="middle">{esc(value)} {unit}</text>'
    out += f'<text class="sununit" x="{cx}" y="{cy + 21}" text-anchor="middle">OF CODE</text>\n'
    for r in radii:  # near halves, in front of the sun
        out += (f'<path d="M{cx + r} {cy}A{r} {r * tilt:.1f} 0 0 1 {cx - r} {cy}" fill="none" '
                f'stroke="{EDGE}" stroke-width="1.5"/>')
    out += "\n"

    # Each planet is two animations: its body and its label, each one keyframe list that walks the
    # ellipse. A running animation repaints the whole chart every frame, so fewer is lighter; and the
    # label never scales, since text redrawn at a new size each frame is what costs most.
    periods = [20, 30, 30, 60, 60, 60]  # all back in place after a minute, where the phone loop closes
    stops = sorted({k / 32 for k in range(33)} | {.12, .38})
    keyframes = []
    for i, ((name, share), r) in enumerate(zip(langs, radii)):
        pr = 6 + 22 * math.sqrt(share)
        colour = SWATCHES[i % len(SWATCHES)]
        period = periods[i % len(periods)]
        phase = (i * 0.37 + (0.5 if i % 2 else 0)) % 1.0
        above, below = -pr * 1.18 - 9, pr * 1.18 + 19
        body, label = [], []
        for t in stops:
            a = 2 * math.pi * t
            x, y = cx + r * math.cos(a), cy + r * tilt * math.sin(a)
            # Nearer (bottom of the orbit) is bigger and brighter: 1, 1.18, 1, .72 at the quarters.
            scale = _lerp_quarters(t, (1, 1.18, 1, .72, 1))
            fade = _lerp_quarters(t, (1, 1, 1, .45, 1))
            # The label slips below the planet while it passes in front of the sun.
            dy = above + (below - above) * _lerp_steps(t, ((0, 0), (.12, 1), (.38, 1), (.5, 0), (1, 0)))
            pct = f"{t * 100:.2f}".rstrip("0").rstrip(".") + "%"
            body.append(f"{pct}{{transform:translate({x:.1f}px,{y:.1f}px) scale({scale:.3f});opacity:{fade:.2f}}}")
            label.append(f"{pct}{{transform:translate({x:.1f}px,{y + dy:.1f}px);opacity:{fade:.2f}}}")
        keyframes.append(f"@keyframes p{i}{{{''.join(body)}}}@keyframes l{i}{{{''.join(label)}}}")
        timing = f"animation-duration:{period}s;animation-delay:-{phase * period:.1f}s"
        out += f'<g class="planet" style="animation-name:p{i};{timing}">'
        out += f'<circle r="{pr + 5:.1f}" fill="{colour}" opacity=".14"/>'
        out += f'<circle r="{pr:.1f}" fill="{colour}"/>'
        out += f'<circle cx="{-pr * .3:.1f}" cy="{-pr * .3:.1f}" r="{pr * .35:.1f}" fill="#fff" opacity=".18"/></g>'
        out += (f'<text class="name planet" style="animation-name:l{i};{timing}" text-anchor="middle">'
                f'{esc(name)} <tspan class="pct">{share:.0%}</tspan></text>\n')
    out = out.replace("</style>", "\n".join(keyframes) + "\n</style>", 1)
    return out + card_edge(w, h)


def main() -> None:
    outdir = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")
    login = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("GITHUB_REPOSITORY_OWNER", "SergioDeIscarValera")
    private_token = os.environ.get("PROFILE_TOKEN", "").strip() or None
    public_token = os.environ.get("GITHUB_TOKEN", "").strip() or None
    token = private_token or public_token
    if not token:
        raise SystemExit("Set GITHUB_TOKEN, or PROFILE_TOKEN to count private repositories too.")

    try:
        user = graphql(token, USER_QUERY, {"login": login})["user"]
    except urllib.error.HTTPError as err:
        # A revoked or expired PROFILE_TOKEN should cost the private repos, not the charts.
        if err.code != 401 or not private_token or not public_token:
            raise
        print("::warning::PROFILE_TOKEN was refused (401). Drawing public repositories only; "
              "renew the token and set the secret again.")
        private_token, token = None, public_token
        user = graphql(token, USER_QUERY, {"login": login})["user"]
    repos = fetch_repos(token, login, private=bool(private_token))
    times = fetch_commit_times(token, login, user["id"], repos)
    stats = summarise(user, repos, times)

    outdir.mkdir(parents=True, exist_ok=True)
    today = dt.date.today()
    for name, svg in (("skyline", draw_skyline(stats, today)), ("clock", draw_clock(stats)), ("orbit", draw_orbit(stats))):
        path = outdir / f"{name}.svg"
        svg = finish(svg)
        path.write_text(svg, encoding="utf-8")
        print(f"wrote {path}  {len(svg) / 1024:.0f} KiB")
    print(json.dumps({
        "repositories_read": len(repos),
        "private_included": bool(private_token),
        "contributions": stats["contributions"],
        "current_streak": stats["current_streak"],
        "longest_streak": stats["longest_streak"],
        "best_day": [stats["best_day"][0].isoformat(), stats["best_day"][1]],
        "releases": stats["releases"],
        "stars": stats["stars"],
        "commits": stats["commits"],
        "bytes": stats["bytes"],
        "languages": [(n, round(p, 3)) for n, p in stats["languages"]],
    }))


if __name__ == "__main__":
    main()
