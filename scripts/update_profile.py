#!/usr/bin/env python3
"""Draws the profile README's SVGs and fills in its projects list.

The header, the link buttons and the stack come from the settings below and need no network.
Projects and activity come from GitHub and need a token in GH_TOKEN. GitHub Actions provides one.
To run it locally: GH_TOKEN=$(gh auth token) python3 scripts/update_profile.py
"""
import json
import math
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path

# Profile settings. Edit these, then run the script (or push: the workflow runs it).
USERNAME = "wynnsea"
NAME = "wynnsea"
ROLE = "AI engineer"
TAGLINE = "Building clean, fast web apps"
LOCATION = "Bekasi, Indonesia"
STACK = [
    ("AI", ["LLM", "RAG", "Qdrant"]),
    ("Languages", ["Go", "TypeScript"]),
    ("Web", ["Laravel", "Next.js", "Tailwind CSS"]),
    ("Data", ["Supabase", "MySQL"]),
    ("Tools", ["Docker", "Linux", "Git", "Antigravity"]),
]
# (file key, label, icon, filled). The links themselves live in README.md.
BUTTONS = [("portfolio", "Portfolio", "globe", True), ("linkedin", "LinkedIn", "linkedin", False)]

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PROJECTS = ASSETS / "projects"
LIST_START, LIST_END = "<!-- projects:start -->", "<!-- projects:end -->"

W = 840  # GitHub's README column, so every SVG shows at its real size on desktop.
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

# The header is a night ocean and looks the same on light and dark pages.
OCEAN = dict(sky_top="#05172A", sky_low="#0E3352", glow="#2D7FA8", sea_top="#0B2F4D", sea_deep="#03111F",
             foam="#EAF7FB", mist="#9DC4D6", swell="#7FDCEB", current_a="#0E4C70", current_b="#138592")
# Everything else sits on the page: GitHub's own text and border colors, plus one ocean accent.
THEMES = {
    "light": dict(ink="#1F2328", muted="#59636E", line="#D1D9E0", accent="#0A6C8C"),
    "dark": dict(ink="#E6EDF3", muted="#9198A1", line="#3D444D", accent="#5CCFE6"),
}


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(label)}" font-family="{SANS}">\n{body}\n</svg>\n')


def plural(n, word):
    return f"{n:,} {word}" + ("" if n == 1 else "s")


# Header: the name on the horizon of a night sea, its reflection rippling below and swells rolling past.

HORIZON = 134


def swell(y, amp, length):
    """A sine wave as quadratic curves, one wavelength longer than the frame so it can scroll seamlessly."""
    d, x, up = f"M0 {y}", 0, True
    while x < W + length:
        d += f"Q{x + length / 4:.1f} {y - 2 * amp if up else y + 2 * amp:.1f} {x + length / 2:.1f} {y}"
        x += length / 2
        up = not up
    return d


def header():
    o, h = OCEAN, 226
    base = HORIZON - 5
    css, defs, layers = [], [], []

    for i, (depth, amp, length, opacity, seconds) in enumerate(
            [(22, 1.6, 120, .22, 11), (46, 2.4, 168, .15, 15), (74, 3.2, 210, .10, 19)]):
        layers.append(f'<path class="s{i}" d="{swell(HORIZON + depth, amp, length)}" fill="none" '
                      f'stroke="{o["swell"]}" stroke-opacity="{opacity}" stroke-width="1.2"/>')
        css.append(f".s{i}{{animation:s{i} {seconds}s linear infinite}}@keyframes s{i}{{to{{transform:translateX(-{length}px)}}}}")

    y, i = HORIZON + 2, 0
    while y < h:
        size = 2 + i * 0.8
        depth = (y - HORIZON) / (h - HORIZON)
        amp = 0.6 + 5 * depth
        defs.append(f'<clipPath id="b{i}"><rect x="-20" y="{y:.1f}" width="{W + 40}" height="{size:.1f}"/></clipPath>')
        layers.append(
            f'<g clip-path="url(#b{i})" opacity="{0.34 * (1 - depth) ** 1.3:.3f}"><g class="r{i}" '
            f'transform="translate({amp * math.sin(i * 1.7):.2f} 0)"><use href="#name" transform="matrix(1 0 0 -1 0 {2 * HORIZON})"/></g></g>')
        css.append(f".r{i}{{animation:r{i} 7s ease-in-out {-i * 0.45:.2f}s infinite alternate}}"
                   f"@keyframes r{i}{{from{{transform:translateX({-amp:.2f}px)}}to{{transform:translateX({amp:.2f}px)}}}}")
        y += size + 1 + i * 0.3
        i += 1

    body = f'''<style>@media (prefers-reduced-motion:no-preference){{{"".join(css)}}}</style>
<defs>
<linearGradient id="sky" x2="0" y2="1"><stop offset="0" stop-color="{o["sky_top"]}"/><stop offset="1" stop-color="{o["sky_low"]}"/></linearGradient>
<linearGradient id="glow" x2="0" y2="1"><stop offset="0" stop-color="{o["glow"]}" stop-opacity="0"/><stop offset="1" stop-color="{o["glow"]}" stop-opacity=".45"/></linearGradient>
<linearGradient id="sea" x2="0" y2="1"><stop offset="0" stop-color="{o["sea_top"]}"/><stop offset="1" stop-color="{o["sea_deep"]}"/></linearGradient>
<clipPath id="frame"><rect width="{W}" height="{h}" rx="14"/></clipPath>
<text id="name" x="40" y="{base}" font-size="96" font-weight="700" letter-spacing="-2.5" fill="{o["foam"]}">{escape(NAME)}</text>
{"".join(defs)}
</defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{HORIZON}" fill="url(#sky)"/>
<rect y="{HORIZON - 70}" width="{W}" height="70" fill="url(#glow)"/>
<rect y="{HORIZON}" width="{W}" height="{h - HORIZON}" fill="url(#sea)"/>
{chr(10).join(layers)}
<line x1="0" y1="{HORIZON}" x2="{W}" y2="{HORIZON}" stroke="{o["swell"]}" stroke-opacity=".6"/>
<use href="#name"/>
<g text-anchor="end">
<text x="{W - 40}" y="{HORIZON - 60}" font-size="19" font-weight="600" fill="{o["foam"]}">{escape(ROLE)}</text>
<text x="{W - 40}" y="{HORIZON - 35}" font-size="16" fill="{o["mist"]}">{escape(TAGLINE)}</text>
<text x="{W - 40}" y="{HORIZON - 12}" font-size="16" fill="{o["mist"]}">{escape(LOCATION)}</text>
</g>
</g>'''
    return svg(W, h, f"{NAME}, {ROLE} in {LOCATION}", body)


# Link buttons. Text in a link would render blue and underlined, so each link is an image.

def icon(kind, color):
    if kind == "globe":
        return (f'<g fill="none" stroke="{color}" stroke-width="1.4">'
                f'<circle cx="27" cy="20" r="7.5"/><ellipse cx="27" cy="20" rx="3.2" ry="7.5"/>'
                f'<path d="M19.5 20h15"/></g>')
    return (f'<mask id="in"><rect x="19" y="12" width="16" height="16" fill="#fff"/><g fill="#000">'
            f'<circle cx="22.9" cy="15.9" r="1.35"/><rect x="21.8" y="18.3" width="2.2" height="6.4"/>'
            f'<path d="M25.6 18.3h2.1v.9c.4-.7 1.2-1.1 2.2-1.1 1.7 0 2.5 1.1 2.5 3v3.6h-2.2v-3.3c0-.9-.3-1.5-1.1-1.5'
            f'-.8 0-1.3.6-1.3 1.5v3.3h-2.2z"/></g></mask>'
            f'<rect x="19" y="12" width="16" height="16" rx="3" fill="{color}" mask="url(#in)"/>')


def button(t, label, kind, filled):
    w, h = 43 + round(len(label) * 7.7) + 20, 40
    if filled:  # The same current that runs through the header.
        o = OCEAN
        fg = o["foam"]
        frame = (f'<defs><linearGradient id="current"><stop offset="0" stop-color="{o["current_a"]}"/>'
                 f'<stop offset="1" stop-color="{o["current_b"]}"/></linearGradient></defs>'
                 f'<rect width="{w}" height="{h}" rx="20" fill="url(#current)"/>')
    else:
        fg = t["ink"]
        frame = f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="19.5" fill="none" stroke="{t["line"]}"/>'
    body = (f'{frame}{icon(kind, fg)}'
            f'<text x="43" y="25.5" font-size="15" font-weight="600" fill="{fg}">{escape(label)}</text>')
    return svg(w, h, label, body)


# Stack: one column per group.

def stack(t):
    col = W / len(STACK)
    h = 46 + max(len(items) for _, items in STACK) * 26
    cols = []
    for c, (group, items) in enumerate(STACK):
        x = round(c * col)
        rows = "".join(f'<text x="{x}" y="{50 + k * 26}" font-size="16" fill="{t["ink"]}">{escape(item)}</text>'
                       for k, item in enumerate(items))
        cols.append(f'<text x="{x}" y="18" font-size="15" fill="{t["accent"]}">{escape(group)}</text>{rows}')
    return svg(W, h, stack_label(), "\n".join(cols))


def stack_label():
    return ". ".join(f"{group}: {', '.join(items)}" for group, items in STACK) + "."


# Projects: one full-width row per repository, so the whole row is the link.

def squeeze(text):
    return " ".join((text or "").split())


def clip(text, limit):
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


def project(t, repo):
    description = clip(squeeze(repo["description"]), 68)
    h = 78 if description else 58
    y = 32 if description else 35
    language = repo["primaryLanguage"] or {}
    parts = [f'<text x="0" y="{y}" font-size="17" font-weight="600" fill="{t["ink"]}">{escape(repo["name"])}</text>']
    if description:
        parts.append(f'<text x="0" y="{y + 24}" font-size="15" fill="{t["muted"]}">{escape(description)}</text>')
    if language:
        parts.append(f'<circle cx="621" cy="{y - 5}" r="5" fill="{language.get("color") or t["muted"]}"/>'
                     f'<text x="634" y="{y}" font-size="15" fill="{t["muted"]}">{escape(language["name"])}</text>')
    if repo["stargazerCount"]:
        parts.append(f'<path d="M752 {y - 11}l1.9 3.9 4.3.6-3.1 3 .7 4.3-3.8-2-3.8 2 .7-4.3-3.1-3 4.3-.6z" '
                     f'fill="none" stroke="{t["muted"]}" stroke-width="1.3" stroke-linejoin="round"/>'
                     f'<text x="764" y="{y}" font-size="15" fill="{t["muted"]}">{repo["stargazerCount"]:,}</text>')
    parts.append(f'<path d="M826 {y}l9-9m-7 0h7v7" fill="none" stroke="{t["accent"]}" stroke-width="1.5" '
                 f'stroke-linecap="round" stroke-linejoin="round"/>')
    parts.append(f'<line x1="0" y1="{h - .5}" x2="{W}" y2="{h - .5}" stroke="{t["line"]}"/>')
    label = ", ".join(filter(None, [repo["name"], description, language.get("name")]))
    return svg(W, h, label, "\n".join(parts))


def project_markup(repo):
    name = repo["name"]
    alt = escape(", ".join(filter(None, [name, squeeze(repo["description"]), (repo["primaryLanguage"] or {}).get("name")])))
    # No whitespace inside the link: GitHub underlines links, and a stray space would show as a blue dash.
    return (f'<a href="{repo["url"]}"><picture>'
            f'<source media="(prefers-color-scheme: dark)" srcset="assets/projects/{name}-dark.svg">'
            f'<img src="assets/projects/{name}-light.svg" alt="{alt}" width="100%">'
            f'</picture></a>')


def write_projects(repos):
    PROJECTS.mkdir(parents=True, exist_ok=True)
    keep = set()
    for repo in repos:
        for theme, t in THEMES.items():
            path = PROJECTS / f"{repo['name']}-{theme}.svg"
            path.write_text(project(t, repo))
            keep.add(path.name)
    for stale in PROJECTS.glob("*.svg"):
        if stale.name not in keep:
            stale.unlink()
    block = "\n".join(project_markup(r) for r in repos) if repos else "Nothing public yet."
    readme = ROOT / "README.md"
    text = readme.read_text()
    if LIST_START not in text or LIST_END not in text:
        sys.exit(f"README.md is missing the {LIST_START} and {LIST_END} markers.")
    before, rest = text.split(LIST_START, 1)
    after = rest.split(LIST_END, 1)[1]
    readme.write_text(f"{before}{LIST_START}\n{block}\n{LIST_END}{after}")


# Activity: commits per month drawn as a tide.

def curve(pts):
    """Catmull-Rom spline as cubic Beziers, clamped so the tide never overshoots between months."""
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        c1y = min(max(p1[1] + (p2[1] - p0[1]) / 6, min(p1[1], p2[1])), max(p1[1], p2[1]))
        c2y = min(max(p2[1] - (p3[1] - p1[1]) / 6, min(p1[1], p2[1])), max(p1[1], p2[1]))
        d += f"C{p1[0] + (p2[0] - p0[0]) / 6:.1f} {c1y:.1f} {p2[0] - (p3[0] - p1[0]) / 6:.1f} {c2y:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return d


def activity(t, commits, contributions):
    top, base, h = 96, 204, 238
    slot = W / len(commits)
    peak = max(range(len(commits)), key=lambda i: commits[i][1])
    most = max(commits[peak][1], 1)
    pts = [(slot * i + slot / 2, base - v / most * (base - top)) for i, (_, v) in enumerate(commits)]
    line = curve(pts)
    first, last = pts[0][0], pts[-1][0]
    parts = [
        f'<defs><linearGradient id="tide" x2="0" y2="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity=".38"/>'
        f'<stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></linearGradient></defs>',
        f'<text x="0" y="22" font-size="17" font-weight="600" fill="{t["ink"]}">{plural(contributions, "contribution")} in the last year</text>',
        f'<text x="0" y="47" font-size="15" fill="{t["muted"]}">{plural(sum(v for _, v in commits), "commit")} over the last 12 months, by month</text>',
        f'<line x1="0" y1="{base}" x2="{W}" y2="{base}" stroke="{t["line"]}"/>',
        f'<path d="{line}L{last:.1f} {base}L{first:.1f} {base}Z" fill="url(#tide)"/>',
        f'<path d="{line}" fill="none" stroke="{t["accent"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    ]
    if commits[peak][1]:
        px, py = pts[peak]
        parts.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.5" fill="{t["accent"]}"/>'
                     f'<text x="{px:.1f}" y="{py - 14:.1f}" text-anchor="middle" font-size="14" font-weight="600" '
                     f'fill="{t["accent"]}">{commits[peak][1]:,}</text>')
    parts += [f'<text x="{x:.1f}" y="{base + 26}" text-anchor="middle" font-size="13" fill="{t["muted"]}">{m}</text>'
              for (m, _), (x, _) in zip(commits, pts)]
    label = f"{plural(contributions, 'contribution')} in the last year. Commits per month: " + ", ".join(
        f"{m} {v}" for m, v in commits)
    return svg(W, h, label, "\n".join(parts))


# GitHub data.

def graphql(query):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-readme-updater"},
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
    except urllib.error.URLError as error:
        sys.exit(f"GitHub API request failed: {error}")
    if result.get("errors"):
        sys.exit(f"GitHub API returned errors: {result['errors']}")
    return result["data"]["user"]


def last_12_months(now):
    """(short month name, start, end) for each month, oldest first, ending with the current month."""
    months = []
    for back in range(11, -1, -1):
        total = now.year * 12 + now.month - 1 - back
        start = datetime(total // 12, total % 12 + 1, 1, tzinfo=timezone.utc)
        following = total + 1
        end = datetime(following // 12, following % 12 + 1, 1, tzinfo=timezone.utc)
        months.append((start.strftime("%b"), start, min(end, now)))
    return months


REPO_FIELDS = "name url description isPrivate stargazerCount primaryLanguage { name color }"


def fetch(now):
    months = last_12_months(now)
    ranges = "\n".join(
        f'm{i}: contributionsCollection(from: "{start.isoformat()}", to: "{end.isoformat()}") {{ totalCommitContributions }}'
        for i, (_, start, end) in enumerate(months)
    )
    user = graphql(f"""{{ user(login: "{USERNAME}") {{
        {ranges}
        pinnedItems(first: 6, types: REPOSITORY) {{ nodes {{ ... on Repository {{ {REPO_FIELDS} }} }} }}
        contributionsCollection {{ contributionCalendar {{ totalContributions }} }}
        repositories(first: 7, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                     orderBy: {{field: PUSHED_AT, direction: DESC}}) {{ nodes {{ {REPO_FIELDS} }} }}
    }} }}""")
    commits = [(m[0], user[f"m{i}"]["totalCommitContributions"]) for i, m in enumerate(months)]
    # Pinned repos win. Recently pushed public repos fill in until something is pinned.
    # A token that can read private repos could return private pins, so those are always dropped.
    pinned = [r for r in user["pinnedItems"]["nodes"] if not r["isPrivate"]]
    recent = [r for r in user["repositories"]["nodes"] if r["name"] != USERNAME][:6]
    contributions = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    return commits, pinned or recent, contributions


def main():
    (ASSETS / "header.svg").write_text(header())
    for theme, t in THEMES.items():
        (ASSETS / f"stack-{theme}.svg").write_text(stack(t))
        for key, label, kind, filled in BUTTONS:
            (ASSETS / f"button-{key}-{theme}.svg").write_text(button(t, label, kind, filled))
    if not os.environ.get("GH_TOKEN"):
        sys.exit("Drew the header, buttons and stack. Projects and activity need a token: "
                 "GH_TOKEN=$(gh auth token) python3 scripts/update_profile.py")
    commits, repos, contributions = fetch(datetime.now(timezone.utc))
    for theme, t in THEMES.items():
        (ASSETS / f"activity-{theme}.svg").write_text(activity(t, commits, contributions))
    write_projects(repos)
    print(f"{sum(v for _, v in commits)} commits, {contributions} contributions, {len(repos)} projects")


if __name__ == "__main__":
    main()
