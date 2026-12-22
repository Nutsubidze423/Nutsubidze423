"""Draws the top of the profile: the last year on GitHub as a city at night, every contribution a lit window.

    python city.py <out folder>     writes city.svg (wide) and city-phone.svg

The opening is nutsubidze.dev's Portal: the name rises, the view dives through its I, and the red light pours into the
sun. The file at rest is the finished picture, so a viewer that plays no animation (or asks for less motion) sees that.
"""
import datetime as dt
import json
import re
import sys
import urllib.request
from pathlib import Path

USER = "Nutsubidze423"
CREAM, RED = "#efe9e1", "#ff4d5e"
GLYPHS = json.loads(Path(__file__).with_name("glyphs.json").read_text())
FAR, CAMERA = 18, 9.5  # how far the viewer stands and how high, in blocks
FLOOR = 0.42  # a floor's height, in blocks; two windows on each


def year() -> list[tuple[dt.date, int]]:
    """The public contribution calendar, private work included as he shows it."""
    ask = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(ask, timeout=30).read().decode()
    ids = re.findall(r'data-date="([\d-]+)" id="([^"]+)"', page)
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)', page))
    days = sorted((dt.date.fromisoformat(d), int((re.match(r"\s*(\d+)", tips[i]) or [0, 0])[1])) for d, i in ids)
    if len(days) < 360 or not any(n for _, n in days):  # GitHub changed the page: keep yesterday's picture
        raise SystemExit(f"only {len(days)} days read, nothing drawn")
    return days


def write(font: str, text: str, x: float, y: float, size: float, tight: float = 0) -> str:
    k, out = size / 1000, []
    for c in text:
        w, d, _ = GLYPHS[font][c]
        if d:
            out.append(f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" d="{d}"/>')
        x += w * k + tight * size
    return "".join(out)


def mix(a: str, b: str, t: float) -> str:
    pair = [(int(a[i:i + 2], 16), int(b[i:i + 2], 16)) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(p + (q - p) * t):02x}" for p, q in pair)


def draw(days, W, H, block, middle, newest, ground, sun, lines, line, small, wide) -> str:
    """block: a block's width in px; middle: the vanishing point's x; newest: the x of this week; ground: the front's y."""
    horizon = ground - CAMERA * block
    first = days[0][0] - dt.timedelta((days[0][0].weekday() + 1) % 7)  # weeks begin on Sunday, as on GitHub
    weeks = (days[-1][0] - first).days // 7

    def at(x, y, z):
        s = FAR / (FAR + z)
        return middle + (x - middle) * s, horizon + (CAMERA - y) * block * s

    def poly(points):
        return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "z"

    plots, towers, names = [], [], []
    for day, n in days:
        week, row = divmod((day - first).days, 7)
        left = newest - (weeks - week) * block
        right, front, back, top = left + 0.76 * block, row * 1.05, row * 1.05 + 0.76, ((n + 1) // 2) * FLOOR + 0.12
        front, back = 6.3 - row * 1.05, 6.3 - row * 1.05 + 0.76  # Saturday stands in front, Sunday at the back
        if wide and row == 0 and day.day <= 7:
            names.append(write("medium", f"{day:%b}", left, ground + 1.5 * block, small * 0.7))
        if not n:
            plots.append(poly([at(left, 0, front), at(right, 0, front), at(right, 0, back), at(left, 0, back)]))
            continue
        a, b, c, d = at(left, top, front), at(right, top, front), at(right, 0, front), at(left, 0, front)
        lit = max(0.0, 1 - abs((left + right) / 2 - sun[0]) / (W * 0.55))
        inner = right if (left + right) / 2 < middle else left  # the side the viewer can see
        side = poly([at(inner, top, front), at(inner, top, back), at(inner, 0, back), at(inner, 0, front)])
        faces = sun[0] > left if inner == right else sun[0] < left  # it looks at the sun
        glass, face = [], b[0] - a[0]
        tall = (d[1] - a[1]) / (top / FLOOR)
        for w in range(n):
            floor, column = divmod(w, 2)
            glass.append(f"M{a[0] + face * (0.16 + 0.38 * column):.1f} {d[1] - tall * (floor + 0.86):.1f}h{face * 0.3:.1f}v{tall * 0.52:.1f}h-{face * 0.3:.1f}z")
        towers.append((front, -abs((left + right) / 2 - middle), f'<g class="t" style="animation-delay:{2.15 + 1.5 * (day - days[0][0]).days / len(days):.2f}s">'
            f'<path fill="{mix("#1c0d11", "#a32537" if faces else "#3a1218", lit)}" d="{side}"/>'
            f'<path fill="{mix("#3b1219", RED, lit * 0.8)}" d="{poly([a, b, at(right, top, back), at(left, top, back)])}"/>'
            f'<path fill="#0d0709" d="{poly([a, b, c, d])}"/><path fill="#ffe2bd" d="{"".join(glass)}"/></g>'))
    towers.sort(key=lambda t: (-t[0], t[1]))
    total = sum(n for _, n in days)
    said = [f"{total:,} contributions in the last year.", "Each one is a lit window."]
    said = [" ".join(said)] if wide else said
    spoken = " ".join(lines + said)

    # The Portal: the word, and where the middle of its I stands.
    long, name, eye = GLYPHS["name"]
    k = W * 0.88 / long
    size, x, base = 1000 * k, W * 0.06, H / 2 + 355 * k
    eye = x + eye * k
    head = "".join(write("gloock", t, W * 0.05, H * 0.05 + line * (i + 0.86), line * 0.9, -0.008) for i, t in enumerate(lines))
    r = sun[2]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{spoken}">
<title>{spoken}</title>
<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050506"/><stop offset="1" stop-color="#260c13"/></linearGradient>
<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffc2c9"/><stop offset=".3" stop-color="#ff7a86"/><stop offset=".55" stop-color="{RED}"/><stop offset="1" stop-color="#b3122a"/></linearGradient>
<radialGradient id="glow"><stop offset=".3" stop-color="{RED}" stop-opacity=".5"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient>
<linearGradient id="land" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a0f18"/><stop offset=".35" stop-color="#12080b"/><stop offset="1" stop-color="#050506"/></linearGradient>
<linearGradient id="light" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{long * 2.2:.0f}" y2="{long * 0.35:.0f}"><stop offset="0" stop-color="#ff7a4d"/><stop offset=".25" stop-color="{RED}"/><stop offset=".45" stop-color="#ffc2c9"/><stop offset=".62" stop-color="{RED}"/><stop offset=".85" stop-color="#b3122a"/><stop offset="1" stop-color="#ff7a4d"/><animateTransform attributeName="gradientTransform" type="translate" from="-{long * 1.2:.0f} 0" to="0 0" dur="1.8s" fill="freeze"/></linearGradient>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
<clipPath id="ground"><rect y="{horizon:.0f}" width="{W}" height="{H}"/></clipPath>
<clipPath id="line"><rect y="{base - size * 0.78:.0f}" width="{W}" height="{size * 0.84:.0f}"/></clipPath>
</defs>
<style>
.portal{{visibility:hidden}}
@media (prefers-reduced-motion:no-preference){{
.portal{{transform-origin:{eye:.1f}px {H / 2}px;animation:dive .62s cubic-bezier(.7,0,.92,.3) 1.1s both,there 1.72s step-end both}}
.word{{animation:rise .9s cubic-bezier(.16,1,.3,1) .1s both}}
.sun{{transform-origin:{sun[0]}px {sun[1]:.0f}px;animation:pour 1s cubic-bezier(.3,0,.1,1) 1.7s both}}
.late{{animation:show .9s ease-out 2.1s both}}
.said{{animation:show 1s ease-out 3.5s both}}
.t{{transform-box:fill-box;transform-origin:50% 100%;animation:grow .7s cubic-bezier(.16,1,.3,1) both}}
}}
@keyframes there{{0%{{visibility:visible}}100%{{visibility:hidden}}}}
@keyframes dive{{to{{transform:translate({W / 2 - eye:.1f}px,0) scale(60)}}}}
@keyframes rise{{from{{transform:translateY({size:.0f}px)}}}}
@keyframes pour{{from{{transform:scale({(W + H) / r:.1f})}}}}
@keyframes show{{from{{opacity:0}}}}
@keyframes grow{{from{{transform:scaleY(0)}}}}
</style>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<circle class="late" cx="{sun[0]}" cy="{sun[1]:.0f}" r="{r * 2.4:.0f}" fill="url(#glow)"/>
<circle class="sun" cx="{sun[0]}" cy="{sun[1]:.0f}" r="{r}" fill="url(#sun)"/>
<g class="late"><rect y="{horizon:.0f}" width="{W}" height="{H - horizon:.0f}" fill="url(#land)"/><ellipse cx="{sun[0]}" cy="{horizon:.0f}" rx="{r * 1.7:.0f}" ry="{r * 0.5:.0f}" fill="url(#glow)" clip-path="url(#ground)"/><path d="{"".join(plots)}" fill="#1d0e12"/><g fill="#a3958e">{"".join(names)}</g></g>
{"".join(t[2] for t in towers)}
<g class="said" fill="{CREAM}">{head}<g fill="#c9beb6">{"".join(write("medium", t, W * 0.052, H * 0.05 + line * len(lines) + small * (1.9 + 1.4 * i), small) for i, t in enumerate(said))}</g></g>
<g class="portal"><rect x="-{W}" y="-{H}" width="{W * 3}" height="{H * 3}" fill="#050506"/><g clip-path="url(#line)"><g class="word"><path fill="url(#light)" transform="translate({x:.1f} {base:.1f}) scale({k:.4f})" d="{name}"/></g></g></g>
</g>
</svg>
'''


if __name__ == "__main__":
    out, days = Path(sys.argv[1]), year()
    wide = draw(days, 1280, 660, 22, 640, 1202, 600, (900, 335, 190), ["Websites that win customers.", "CRMs that keep them."], 62, 22, True)
    tall = draw(days, 720, 940, 21, 360, 668, 885, (510, 625, 170), ["Websites that", "win customers.", "CRMs that", "keep them."], 84, 27, False)
    (out / "city.svg").write_text(wide, encoding="utf-8")
    (out / "city-phone.svg").write_text(tall, encoding="utf-8")
    print(f"{sum(n for _, n in days):,} contributions, {len(wide) // 1024} and {len(tall) // 1024} KB")
