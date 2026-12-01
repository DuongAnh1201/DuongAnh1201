#!/usr/bin/env python3
"""Build the profile README images from live GitHub data.

Writes:
  assets/header.svg     animated profile header with live stats
  assets/skyline.svg    3D (isometric) contribution graph for the last year
  assets/languages.svg  repository-weighted language stack

Standard library only. Needs GITHUB_TOKEN in the environment.
Usage: python3 scripts/build_assets.py [username]
"""

import json
import math
import os
import sys
import urllib.request
from datetime import date
from xml.sax.saxutils import escape

USER = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GH_USER", "DuongAnh1201")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets")

# Theme
BG = "#0d1117"
PANEL = "#0f1722"
BORDER = "#1f3b33"
MINT = "#3ddc97"
CYAN = "#58c4dc"
TEXT = "#e6edf3"
MUTED = "#8b949e"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date weekday } }
      }
    }
  }
}
"""


def fetch():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN is not set")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(json.dumps(data["errors"], indent=2))
    return data["data"]["user"]


def fmt(n):
    return f"{n:,}"


def write(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", os.path.join("assets", name))


# --------------------------------------------------------------------------
# Header
# --------------------------------------------------------------------------

# Pixel character: a keynote presenter in a black turtleneck, round glasses,
# jeans and grey sneakers. One cell = PX pixels.
CHAR = [
    ".....hSSSSh.....",
    "....hSSSSSSh....",
    "....HSSSSSSH....",
    "...sGLEGGELGs...",
    "...sSGGSSGGSs...",
    "....SSSSSSSS....",
    "....bSSSSSSb....",
    "....bbSmmSbb....",
    ".....bbbbbb.....",
    "......KKKK......",
    "...KKKKKKKKKK...",
    "..kKKKKKKKKKK...",
    "..kKKKKKKKKKK...",
    "..kKKKKKKKKKK...",
    "..kKKKKKKKKKK...",
    "..SKKKKKKKKKK...",
    "....JJJJJJJJ....",
    "....JJJJJJJJ....",
    "....JJJ..JJJ....",
    "....JJJ..JJJ....",
    "....JJJ..JJJ....",
    "....jjj..jjj....",
    "...WWWW..WWWW...",
]
# Right arm, resting and waving (drawn separately so it can animate).
ARM_DOWN = [(13, 11, "k"), (13, 12, "k"), (13, 13, "k"), (13, 14, "k"), (13, 15, "S")]
ARM_UP = [(13, 10, "k"), (14, 9, "k"), (14, 8, "k"), (15, 7, "k"), (15, 6, "S")]
PALETTE = {
    "h": "#9aa0a6", "H": "#6e7379", "S": "#f2c48d", "s": "#d9a066",
    "G": "#d0d7de", "L": "#a5d8ff", "E": "#2b2f36", "b": "#8a8f96", "m": "#b5524a",
    "K": "#1b1f24", "k": "#2a3038", "J": "#3f63a8", "j": "#2c4a80",
    "W": "#d7dce1",
}


def pixels(cells, ox, oy, px):
    out = []
    for x, y, c in cells:
        out.append(f'<rect x="{ox + x * px}" y="{oy + y * px}" width="{px}" height="{px}" fill="{PALETTE[c]}"/>')
    return "".join(out)


def character(ox, oy, px):
    body = [(x, y, c) for y, row in enumerate(CHAR) for x, c in enumerate(row) if c != "."]
    lenses = [(x, y) for x, y, c in body if c in "LE"]
    blink = "".join(
        f'<rect x="{ox + x * px}" y="{oy + y * px}" width="{px}" height="{px}" fill="{PALETTE["S"]}"/>'
        for x, y in lenses
    )
    return (
        '<g class="bob">'
        f"{pixels(body, ox, oy, px)}"
        f'<g class="arm-down">{pixels(ARM_DOWN, ox, oy, px)}</g>'
        f'<g class="arm-up">{pixels(ARM_UP, ox, oy, px)}</g>'
        f'<g class="blink">{blink}</g>'
        "</g>"
    )


def chip(x, y, label, color):
    w = round(len(label) * 7.3 + 28)
    return (
        f'<g transform="translate({x},{y})">'
        f'<rect width="{w}" height="24" rx="12" fill="#161f2b" stroke="#26384a"/>'
        f'<circle cx="13" cy="12" r="4" fill="{color}"/>'
        f'<text x="23" y="16" font-family="{MONO}" font-size="12" fill="{TEXT}">{escape(label)}</text>'
        "</g>",
        w,
    )


ICONS = {
    # 16x16 outline icons
    "repo": '<path d="M3 2.5h9.5v11H4.5A1.5 1.5 0 0 1 3 12V2.5zM3 12a1.5 1.5 0 0 1 1.5-1.5h8" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/>',
    "star": '<path d="M8 1.8l1.9 3.9 4.3.6-3.1 3 .7 4.3L8 11.6l-3.8 2 .7-4.3-3.1-3 4.3-.6z" fill="none" stroke="{c}" stroke-width="1.4" stroke-linejoin="round"/>',
    "commit": '<circle cx="8" cy="8" r="3" fill="none" stroke="{c}" stroke-width="1.4"/><path d="M1 8h4M11 8h4" stroke="{c}" stroke-width="1.4"/>',
    "people": '<circle cx="8" cy="5.2" r="2.8" fill="none" stroke="{c}" stroke-width="1.4"/><path d="M2.5 14c.6-3 2.8-4.6 5.5-4.6s4.9 1.6 5.5 4.6" fill="none" stroke="{c}" stroke-width="1.4" stroke-linecap="round"/>',
}


def header(stats):
    W, H = 960, 320
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="Duong Anh (Tom) Nguyen. AI Engineer, Robotics, ML Systems.">',
        "<defs>",
        f'<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{MINT}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>',
        '<radialGradient id="spot" cx="0.5" cy="0.45" r="0.55">'
        '<stop offset="0" stop-color="#cfe9ff" stop-opacity="0.38"/>'
        '<stop offset="0.6" stop-color="#58c4dc" stop-opacity="0.10"/>'
        '<stop offset="1" stop-color="#58c4dc" stop-opacity="0"/></radialGradient>',
        '<clipPath id="type"><rect x="56" y="112" width="430" height="56">'
        '<animate attributeName="width" values="0;430" dur="2.2s" begin="0s" fill="freeze"/></rect></clipPath>',
        "</defs>",
        "<style>",
        ".bob{animation:bob 2.4s ease-in-out infinite}",
        "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}",
        ".arm-up{animation:up 4s steps(1) infinite}.arm-down{animation:down 4s steps(1) infinite}",
        "@keyframes up{0%,60%{opacity:0}62%,72%{opacity:1}74%,84%{opacity:0}86%,96%{opacity:1}98%,100%{opacity:0}}",
        "@keyframes down{0%,60%{opacity:1}62%,72%{opacity:0}74%,84%{opacity:1}86%,96%{opacity:0}98%,100%{opacity:1}}",
        ".blink{opacity:0;animation:blink 5s steps(1) infinite}",
        "@keyframes blink{0%,94%{opacity:0}95%,98%{opacity:1}99%{opacity:0}}",
        ".say{opacity:0;animation:say 12s infinite}",
        ".say.b{animation-delay:4s}.say.c{animation-delay:8s}",
        "@keyframes say{0%{opacity:0}3%,28%{opacity:1}31%,100%{opacity:0}}",
        ".tw{animation:tw 3s ease-in-out infinite}",
        "@keyframes tw{0%,100%{opacity:.15}50%{opacity:.9}}",
        ".caret{animation:caret 1s steps(1) infinite}",
        "@keyframes caret{0%,49%{opacity:1}50%,100%{opacity:0}}",
        ".fade{opacity:0;animation:fade .8s ease-out forwards}",
        "@keyframes fade{to{opacity:1}}",
        ".pulse{animation:pulse 2s ease-in-out infinite}",
        "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}",
        "</style>",
        # Card and window chrome
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{BG}" stroke="url(#edge)" stroke-width="2"/>',
        '<circle cx="30" cy="28" r="6" fill="#ff5f57"/><circle cx="50" cy="28" r="6" fill="#febc2e"/><circle cx="70" cy="28" r="6" fill="#28c840"/>',
        f'<text x="94" y="33" font-family="{MONO}" font-size="13" fill="{MUTED}">~/DuongAnh1201/README.md</text>',
        f'<g class="pulse"><circle cx="{W - 118}" cy="28" r="4" fill="{MINT}"/></g>',
        f'<text x="{W - 106}" y="33" font-family="{MONO}" font-size="12" fill="{MINT}">building</text>',
        f'<rect x="20" y="52" width="{W - 40}" height="{H - 72}" rx="14" fill="{PANEL}" stroke="{BORDER}"/>',
    ]
    # Twinkling stars
    for i, (sx, sy) in enumerate([(470, 80), (520, 250), (612, 72), (700, 262), (905, 84), (742, 96), (380, 270), (900, 236)]):
        parts.append(f'<circle class="tw" style="animation-delay:{i * 0.4:.1f}s" cx="{sx}" cy="{sy}" r="1.6" fill="{TEXT}"/>')

    # Left column: handle, name (typed), role, chips
    parts += [
        f'<text x="56" y="100" font-family="{MONO}" font-size="15" fill="{MINT}">@{escape(stats["login"])}</text>',
        '<g clip-path="url(#type)">',
        f'<text x="56" y="152" font-family="{SANS}" font-size="34" font-weight="700" fill="{TEXT}">Duong Anh (Tom) Nguyen</text>',
        "</g>",
        f'<rect class="caret" x="470" y="126" width="3" height="32" fill="{MINT}">'
        '<animate attributeName="x" values="58;470" dur="2.2s" begin="0s" fill="freeze"/></rect>',
        f'<g class="fade" style="animation-delay:1.6s">'
        f'<text x="56" y="188" font-family="{MONO}" font-size="15" fill="{MUTED}">AI Engineer · Robotics · ML Systems</text>'
        f'<text x="56" y="212" font-family="{MONO}" font-size="13" fill="#6e7681">CS @ SF Bay University · Fremont, CA</text>'
        "</g>",
    ]
    x = 56
    chips = []
    for label, color in [("Python", "#3572A5"), ("C++", "#f34b7d"), ("TypeScript", "#3178c6"), ("PyTorch", "#ee4c2c"), ("ROS 2", "#22314e")]:
        svg, w = chip(x, 238, label, color if label != "ROS 2" else "#8fb3ff")
        chips.append(svg)
        x += w + 8
    parts.append(f'<g class="fade" style="animation-delay:2s">{"".join(chips)}</g>')

    # Middle column: live stats
    rows = [
        ("repo", f'{fmt(stats["repos"])}', "Repositories"),
        ("star", f'{fmt(stats["stars"])}', "Stars"),
        ("commit", f'{fmt(stats["contributions"])}', "Contributions"),
        ("people", f'{fmt(stats["followers"])}', "Followers"),
    ]
    sx, sy = 560, 106
    for i, (icon, num, label) in enumerate(rows):
        y = sy + i * 38
        parts.append(
            f'<g class="fade" style="animation-delay:{0.6 + i * 0.25:.2f}s" transform="translate({sx},{y})">'
            f'<g transform="translate(0,-13)">{ICONS[icon].format(c=CYAN)}</g>'
            f'<text x="28" y="0" font-family="{MONO}" font-size="16" font-weight="700" fill="{MINT}">{num}</text>'
            f'<text x="{28 + len(num) * 10 + 10}" y="0" font-family="{MONO}" font-size="14" fill="{MUTED}">{label}</text>'
            "</g>"
        )

    # Right column: spotlight, stage, character, speech bubble
    cx = 838
    parts += [
        f'<ellipse cx="{cx}" cy="176" rx="104" ry="118" fill="url(#spot)"/>',
        f'<ellipse cx="{cx}" cy="279" rx="70" ry="7" fill="#000" opacity="0.45"/>',
    ]
    px = 7
    ox, oy = cx - 8 * px, 280 - len(CHAR) * px
    parts.append(character(ox, oy, px))
    bx, by = cx - 66, 64
    parts.append(
        f'<g transform="translate({bx},{by})">'
        f'<rect width="132" height="34" rx="10" fill="#161f2b" stroke="{MINT}" stroke-opacity="0.6"/>'
        f'<path d="M58 33l8 10 8-10" fill="#161f2b" stroke="{MINT}" stroke-opacity="0.6" stroke-linejoin="round"/>'
        f'<rect x="57" y="31" width="18" height="3.5" fill="#161f2b"/>'
        f'<text class="say a" x="66" y="22" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{TEXT}">One more thing…</text>'
        f'<text class="say b" x="66" y="22" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{TEXT}">Stay hungry.</text>'
        f'<text class="say c" x="66" y="22" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{TEXT}">Stay foolish.</text>'
        "</g>"
    )
    parts.append("</svg>")
    return "".join(parts)


# --------------------------------------------------------------------------
# 3D contribution skyline
# --------------------------------------------------------------------------

LEVELS = [  # (top, left, front) for 4 intensity levels
    ("#1d5c45", "#164a37", "#10382a"),
    ("#2a8f63", "#20714e", "#18563b"),
    ("#36c487", "#2a9b6a", "#1f7550"),
    ("#6ff2b8", "#45c98f", "#2f9a6b"),
]
EMPTY = ("#1b2430", "#151c26", "#10161e")


def skyline(cal):
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    total = cal["totalContributions"]
    counts = [d["contributionCount"] for d in days]
    mx = max(counts) or 1
    active = sum(1 for c in counts if c > 0)
    busiest = max(days, key=lambda d: d["contributionCount"])
    streak = best = 0
    for c in counts:
        streak = streak + 1 if c > 0 else 0
        best = max(best, streak)

    W, H = 960, 380
    ux, uy = 11.2, -3.0   # one week step
    vx, vy = 7.0, 5.0     # one weekday step
    ox, oy = 262, 330
    gap = 0.82
    hmax = 95

    cells = []
    for wi, week in enumerate(cal["weeks"]):
        for d in week["contributionDays"]:
            cells.append((wi, d["weekday"], d["contributionCount"]))
    cells.sort(key=lambda c: (c[1] - c[0], c[1]))

    def pt(x, y):
        return f"{x:.1f},{y:.1f}"

    shapes = []
    for wi, wd, n in cells:
        px_ = ox + wi * ux + wd * vx
        py_ = oy + wi * uy + wd * vy
        if n == 0:
            h, (top, left, front), cls = 2.0, EMPTY, ""
        else:
            lvl = min(3, int(math.ceil(4 * n / mx)) - 1)
            h = 4 + hmax * math.sqrt(n / mx)
            top, left, front = LEVELS[lvl]
            cls = f' class="rise" style="animation-duration:{0.6 + wi * 0.03:.2f}s"'
        a = (px_, py_)
        b = (px_ + ux * gap, py_ + uy * gap)
        c = (px_ + (ux + vx) * gap, py_ + (uy + vy) * gap)
        d = (px_ + vx * gap, py_ + vy * gap)
        up = lambda p: (p[0], p[1] - h)
        shapes.append(
            f"<g{cls}>"
            f'<polygon points="{pt(*a)} {pt(*d)} {pt(*up(d))} {pt(*up(a))}" fill="{left}"/>'
            f'<polygon points="{pt(*d)} {pt(*c)} {pt(*up(c))} {pt(*up(d))}" fill="{front}"/>'
            f'<polygon points="{pt(*up(a))} {pt(*up(b))} {pt(*up(c))} {pt(*up(d))}" fill="{top}"/>'
            "</g>"
        )

    bday = date.fromisoformat(busiest["date"]).strftime("%b %-d")
    info = [
        ("CONTRIBUTIONS", fmt(total), 32),
        ("ACTIVE DAYS", fmt(active), 20),
        ("LONGEST STREAK", f"{best} days", 20),
        ("BUSIEST DAY", f'{busiest["contributionCount"]} · {bday}', 20),
    ]
    left = []
    y = 112
    for label, value, size in info:
        left.append(
            f'<text x="44" y="{y}" font-family="{MONO}" font-size="11" letter-spacing="1.5" fill="{MUTED}">{label}</text>'
            f'<text x="44" y="{y + size + 6}" font-family="{MONO}" font-size="{size}" font-weight="700" fill="{MINT if size > 20 else TEXT}">{escape(value)}</text>'
        )
        y += size + 40

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="3D contribution graph: {fmt(total)} contributions in the last year">'
        "<style>.rise{transform-box:fill-box;transform-origin:50% 100%;animation:rise .9s cubic-bezier(.2,.8,.2,1)}"
        "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}</style>"
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>'
        f'<text x="44" y="56" font-family="{MONO}" font-size="20" font-weight="700" fill="{TEXT}">Commit skyline</text>'
        f'<text x="44" y="78" font-family="{MONO}" font-size="12" fill="{MUTED}">last 12 months, one tower per day</text>'
        f'<text x="{W - 44}" y="56" text-anchor="end" font-family="{MONO}" font-size="13" fill="{CYAN}">&gt; github-skyline-3d_</text>'
        + "".join(left)
        + "".join(shapes)
        + "</svg>"
    )


# --------------------------------------------------------------------------
# Language stack
# --------------------------------------------------------------------------

def languages(repos):
    # Each repo contributes a total weight of 1, split by its byte share.
    weight, color = {}, {}
    for r in repos:
        edges = r["languages"]["edges"]
        total = sum(e["size"] for e in edges)
        for e in edges:
            name = e["node"]["name"]
            weight[name] = weight.get(name, 0) + e["size"] / total
            color[name] = e["node"]["color"] or MUTED
    s = sum(weight.values()) or 1
    top = sorted(weight.items(), key=lambda kv: -kv[1])[:7]

    W = 960
    H = 96 + len(top) * 30
    bar_x, bar_w = 250, 600
    rows = []
    for i, (name, wt) in enumerate(top):
        pct = 100 * wt / s
        y = 92 + i * 30
        w = max(4, bar_w * wt / top[0][1])
        rows.append(
            f'<circle cx="52" cy="{y - 5}" r="6" fill="{color[name]}"/>'
            f'<text x="68" y="{y}" font-family="{MONO}" font-size="14" fill="{TEXT}">{escape(name)}</text>'
            f'<text x="{bar_x - 20}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="13" fill="{MINT}">{pct:.0f}%</text>'
            f'<rect x="{bar_x}" y="{y - 11}" width="{bar_w}" height="10" rx="5" fill="#1b2430"/>'
            f'<rect x="{bar_x}" y="{y - 11}" width="{w:.1f}" height="10" rx="5" fill="{color[name]}">'
            f'<animate attributeName="width" values="0;{w:.1f}" dur="1s" begin="{i * 0.12:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1"/></rect>'
        )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Language stack">'
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>'
        f'<text x="44" y="46" font-family="{MONO}" font-size="20" font-weight="700" fill="{TEXT}">Language stack</text>'
        f'<text x="244" y="46" font-family="{MONO}" font-size="12" fill="{MUTED}">weighted by repository</text>'
        f'<text x="{W - 44}" y="46" text-anchor="end" font-family="{MONO}" font-size="13" fill="{CYAN}">&gt; stack.scan_</text>'
        + "".join(rows)
        + "</svg>"
    )


def main():
    u = fetch()
    repos = [r for r in u["repositories"]["nodes"] if r["name"] != USER and r["languages"]["edges"]]
    cal = u["contributionsCollection"]["contributionCalendar"]
    stats = {
        "login": u["login"],
        "repos": u["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "contributions": cal["totalContributions"],
        "followers": u["followers"]["totalCount"],
    }
    write("header.svg", header(stats))
    write("skyline.svg", skyline(cal))
    write("languages.svg", languages(repos))


if __name__ == "__main__":
    main()
