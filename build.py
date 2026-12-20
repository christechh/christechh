#!/usr/bin/env python3
"""Build the dot-matrix profile assets, README.md and a local preview page.

Usage: python3 build.py
Reads data/commits_daily.json, shots/*.png, sprites/*.png
Writes assets/*.svg, assets/shots/*.jpg, README.md, preview.html
"""
import datetime
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W = 880

THEMES = {
    "dark": dict(panel="#0d1117", board="#090d13", border="#30363d", off="#1a212b",
                 on="#ffb224", flash="#fff6d6", ticker="#f0883e", text="#e6edf3", mute="#8b949e",
                 lv=["#0e4429", "#006d32", "#26a641", "#39d353"], glow=True),
    "light": dict(panel="#ffffff", board="#f6f8fa", border="#d0d7de", off="#e1e6ec",
                  on="#c4500a", flash="#ff9a3d", ticker="#9a6700", text="#1f2328", mute="#59636e",
                  lv=["#9be9a8", "#40c463", "#30a14e", "#216e39"], glow=False),
}

FONT_SRC = """
A .###. #...# #...# ##### #...# #...# #...#
B ####. #...# #...# ####. #...# #...# ####.
C .###. #...# #.... #.... #.... #...# .###.
D ####. #...# #...# #...# #...# #...# ####.
E ##### #.... #.... ####. #.... #.... #####
F ##### #.... #.... ####. #.... #.... #....
G .###. #...# #.... #.### #...# #...# .###.
H #...# #...# #...# ##### #...# #...# #...#
I ##### ..#.. ..#.. ..#.. ..#.. ..#.. #####
J ..### ...#. ...#. ...#. ...#. #..#. .##..
K #...# #..#. #.#.. ##... #.#.. #..#. #...#
L #.... #.... #.... #.... #.... #.... #####
M #...# ##.## #.#.# #.#.# #...# #...# #...#
N #...# ##..# #.#.# #..## #...# #...# #...#
O .###. #...# #...# #...# #...# #...# .###.
P ####. #...# #...# ####. #.... #.... #....
Q .###. #...# #...# #...# #.#.# #..#. .##.#
R ####. #...# #...# ####. #.#.. #..#. #...#
S .#### #.... #.... .###. ....# ....# ####.
T ##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..
U #...# #...# #...# #...# #...# #...# .###.
V #...# #...# #...# #...# #...# .#.#. ..#..
W #...# #...# #...# #.#.# #.#.# ##.## #...#
X #...# #...# .#.#. ..#.. .#.#. #...# #...#
Y #...# #...# .#.#. ..#.. ..#.. ..#.. ..#..
Z ##### ....# ...#. ..#.. .#... #.... #####
0 .###. #...# #..## #.#.# ##..# #...# .###.
1 ..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.
2 .###. #...# ....# ...#. ..#.. .#... #####
3 ####. ....# ....# .###. ....# ....# ####.
4 ...#. ..##. .#.#. #..#. ##### ...#. ...#.
5 ##### #.... ####. ....# ....# #...# .###.
6 .###. #.... #.... ####. #...# #...# .###.
7 ##### ....# ...#. ..#.. .#... .#... .#...
8 .###. #...# #...# .###. #...# #...# .###.
9 .###. #...# #...# .#### ....# ....# .###.
* ..... ..... ..... ..#.. ..... ..... .....
. ..... ..... ..... ..... ..... ..... ..#..
, ..... ..... ..... ..... ..##. ..#.. .#...
- ..... ..... ..... .###. ..... ..... .....
> #.... .#... ..#.. ...#. ..#.. .#... #....
"""
FONT = {" ": ["....."] * 7}
for _line in FONT_SRC.strip().splitlines():
    _p = _line.split()
    FONT[_p[0]] = _p[1:]


def text_cells(s):
    """(col, row) of every lit dot for a string in the 5x7 font; returns cells and width in columns."""
    cells = []
    for i, ch in enumerate(s):
        g = FONT[ch]
        for r, row in enumerate(g):
            for c, v in enumerate(row):
                if v == "#":
                    cells.append((i * 6 + c, r))
    return cells, len(s) * 6 - 1


def dot_path(points):
    """One <path> that draws every point as a round dot (zero-length round-capped segments)."""
    return "".join(f"M{x:.1f} {y:.1f}h.01" for x, y in points)


def path(points, color, r, extra=""):
    if not points:
        return ""
    return f'<path d="{dot_path(points)}" stroke="{color}" stroke-width="{r * 2:.1f}" stroke-linecap="round" fill="none"{extra}/>'


def svg(h, body, style="", w=W):
    style += '@media (prefers-reduced-motion:reduce){*{animation:none!important;opacity:1!important}}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<style>{style}</style>{body}</svg>')


MONO = "font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"


def hero(t):
    name = "CHRIS HSIEH"
    ticker = ("FULL-STACK ENGINEER * 11 YEARS * LARAVEL * NEXT.JS * VUE * PYTHON * "
              "AI PRODUCTS * E-COMMERCE * FULLY REMOTE * ")
    cell, r, cols, rows = 12, 4.6, 71, 11
    ox, oy = (W - cols * cell) / 2, 14
    cells, tw = text_cells(name)
    c0, r0 = (cols - tw) // 2, 2
    grid = [(ox + (c + .5) * cell, oy + (rr + .5) * cell) for c in range(cols) for rr in range(rows)]
    by_col = {}
    for c, rr in cells:
        by_col.setdefault(c, []).append((ox + (c0 + c + .5) * cell, oy + (r0 + rr + .5) * cell))
    lit = "".join(
        f'<path class="n" style="animation-delay:{c * .03:.2f}s" d="{dot_path(pts)}"/>'
        for c, pts in sorted(by_col.items()))
    # ticker board
    tc, tr, tcols, trows = 6, 2.1, 142, 9
    tox, toy = (W - tcols * tc) / 2, oy + rows * cell + 14
    tgrid = [(tox + (c + .5) * tc, toy + (rr + .5) * tc) for c in range(tcols) for rr in range(trows)]
    tcells, ttw = text_cells(ticker)
    n = ttw + 1
    tpts = [(tox + (c + k * n + .5) * tc, toy + (rr + 1.5) * tc) for k in range(2) for c, rr in tcells]
    pbody, pcss, ph = parade(t, toy + trows * tc + 12, tox, tcols * tc)
    H = toy + trows * tc + 12 + ph + 8
    glow = ('<filter id="g" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>') if t["glow"] else ""
    gattr = ' filter="url(#g)"' if t["glow"] else ""
    style = (
        f'.n{{stroke:{t["on"]};stroke-width:{r * 2};stroke-linecap:round;fill:none;opacity:0;animation:lit 14s linear infinite both}}'
        f'@keyframes lit{{0%{{opacity:0}}1.5%{{opacity:1;stroke:{t["flash"]}}}5%{{stroke:{t["on"]}}}93%{{opacity:1}}96%,100%{{opacity:0}}}}'
        f'.tk{{animation:tk {n * .075:.1f}s steps({n}) infinite}}'
        f'@keyframes tk{{to{{transform:translateX(-{n * tc}px)}}}}'
        '.sc{animation:sc 7s linear infinite}@keyframes sc{from{transform:translateX(-160px)}to{transform:translateX(900px)}}' + pcss)
    body = (
        f'<defs>{glow}<clipPath id="c"><rect x="{tox}" y="{toy}" width="{tcols * tc}" height="{trows * tc}"/></clipPath>'
        f'<clipPath id="b"><rect x="{ox}" y="{oy}" width="{cols * cell}" height="{rows * cell}"/></clipPath>'
        '<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
        f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["board"]}" stroke="{t["border"]}"/>'
        + path(grid, t["off"], r) + f'<g{gattr}>{lit}</g>'
        + (f'<g clip-path="url(#b)"><rect class="sc" y="{oy}" width="160" height="{rows * cell}" fill="url(#s)"/></g>' if t["glow"] else "")
        + path(tgrid, t["off"], tr)
        + f'<g clip-path="url(#c)"><g class="tk">{path(tpts, t["ticker"], tr)}</g></g>' + pbody)
    return svg(H, body, style)


def week_grid():
    end = datetime.date(2026, 12, 20)
    start = end - datetime.timedelta(days=364)  # a Sunday
    data = json.load(open(os.path.join(HERE, "data/commits_daily.json")))["days"]
    days = [(start + datetime.timedelta(days=i)) for i in range(365)]
    vals = [data.get(d.isoformat(), 0) for d in days]
    nz = sorted(v for v in vals if v)
    qs = [nz[int(len(nz) * q)] for q in (.25, .5, .75)]

    def level(v):
        return 0 if v == 0 else 1 + sum(v > q for q in qs)
    return days, [level(v) for v in vals], sum(1 for v in vals if v)


def contrib(t, stats):
    days, levels, _ = week_grid()
    cell, r = 15.6, 5.4
    ox, oy = (W - 53 * cell) / 2, 58
    cols = {}
    for i, (d, lv) in enumerate(zip(days, levels)):
        c, rr = i // 7, i % 7
        cols.setdefault(c, {}).setdefault(lv, []).append((ox + (c + .5) * cell, oy + (rr + .5) * cell))
    g = ""
    for c in sorted(cols):
        inner = "".join(path(pts, t["off"] if lv == 0 else t["lv"][lv - 1], r) for lv, pts in sorted(cols[c].items()))
        g += f'<g class="w" style="animation-delay:{c * .025:.2f}s">{inner}</g>'
    months = ""
    seen = None
    for i, d in enumerate(days):
        if d.day <= 7 and i % 7 == 0 and d.month != seen:
            seen = d.month
            months += f'<text x="{ox + (i // 7) * cell:.1f}" y="48" class="m">{d.strftime("%b").upper()}</text>'
    sy = oy + 7 * cell + 22
    blocks = ""
    bw = (W - 2 * ox) / len(stats)
    for k, (num, label) in enumerate(stats):
        cells, tw = text_cells(num)
        sc, sr = 5, 1.9
        bx = ox + k * bw
        pts = [(bx + (c + .5) * sc, sy + (rr + .5) * sc) for c, rr in cells]
        blocks += path(pts, t["on"], sr) + f'<text x="{bx:.1f}" y="{sy + 54}" class="m">{label}</text>'
    H = sy + 72
    style = (f'.m{{{MONO};font-size:11px;letter-spacing:.08em;fill:{t["mute"]}}}'
             f'.h{{{MONO};font-size:12px;letter-spacing:.12em;fill:{t["text"]}}}'
             '.w{opacity:0;animation:w .5s ease-out both}@keyframes w{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}')
    body = (f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["board"]}" stroke="{t["border"]}"/>'
            f'<text x="{ox:.1f}" y="26" class="h">LAST 12 MONTHS</text>'
            f'<text x="{W - ox:.1f}" y="26" class="m" text-anchor="end">PUBLIC + PRIVATE WORK</text>'
            + months + g + blocks)
    return svg(H, body, style)


def header(t, label):
    cell, r = 4, 1.75
    cells, tw = text_cells("> " + label)
    ox, oy = 2, 6
    arrow = [(ox + (c + .5) * cell, oy + (rr + .5) * cell) for c, rr in cells if c < 6]
    rest = [(ox + (c + .5) * cell, oy + (rr + .5) * cell) for c, rr in cells if c >= 6]
    cx = ox + (tw + 2) * cell
    rule = [(x, oy + 3.5 * cell) for x in frange(cx + 5 * cell, W - 4, cell * 2)]
    H = oy * 2 + 7 * cell
    style = '.k{animation:k 1.1s steps(1) infinite}@keyframes k{50%{opacity:0}}'
    body = (path(rule, t["off"], r) + path(arrow, t["on"], r) + path(rest, t["text"], r)
            + f'<rect class="k" x="{cx}" y="{oy}" width="{cell * 3}" height="{cell * 7}" fill="{t["on"]}"/>')
    return svg(H, body, style)


def frange(a, b, step):
    while a < b:
        yield a
        a += step


def _clean(im):
    """Drop the magenta key-colour fringe left on the sprite edges."""
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a and r - g > 45 and b - g > 45:
                px[x, y] = (0, 0, 0, 0)
    return im


def _uri(im):
    import base64
    import io
    buf = io.BytesIO()
    im = im.quantize(colors=48, method=2, dither=0)
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def stand(cid):
    from PIL import Image
    return _clean(Image.open(os.path.join(HERE, f"sprites/char_{cid}.png")))


def frames(cid):
    """Split an action strip into its poses by the empty columns between them."""
    from PIL import Image
    im = _clean(Image.open(os.path.join(HERE, f"sprites/act_char_{cid}.png")))
    alpha = im.split()[3]
    cols = [any(alpha.getpixel((x, y)) for y in range(im.height)) for x in range(im.width)]
    runs, start = [], None
    for x, on in enumerate(cols + [False]):
        if on and start is None:
            start = x
        elif not on and start is not None:
            if runs and start - runs[-1][1] < 2:
                runs[-1] = (runs[-1][0], x)
            else:
                runs.append((start, x))
            start = None
    return [im.crop((a, 0, b, im.height)) for a, b in runs]


def img(im, x, y, scale, cls="", style=""):
    c = f' class="{cls}"' if cls else ""
    s = f' style="{style}"' if style else ""
    return (f'<image{c}{s} x="{x:.1f}" y="{y:.1f}" width="{im.width * scale}" height="{im.height * scale}" '
            f'href="{_uri(im)}" image-rendering="pixelated"/>')


PARADE = ["c2", "e1", "b1", "c1", "d1", "a3", "a2"]  # left to right; the lead walks in front


def parade(t, y, clip_x, clip_w):
    """A walking line of sprites that crosses the board, two walk poses each."""
    scale, gap = 2, 78
    out = ""
    for i, cid in enumerate(PARADE):
        fr = frames(cid)
        cx = i * gap + 40
        for k, f in enumerate(fr[1:3]):
            out += img(f, cx - f.width * scale / 2, y, scale, cls=f"wk w{k}", style=f"animation-delay:{-(i % 2) * .25:.2f}s")
    span = len(PARADE) * gap
    ground = path([(x, y + 56 * scale + 5) for x in frange(clip_x + 6, clip_x + clip_w, 12)], t["off"], 2)
    css = ('.wk{animation:wk .5s steps(1) infinite}.w1{animation-name:wk2}'
           '@keyframes wk{50%{opacity:0}}@keyframes wk2{0%{opacity:0}50%{opacity:1}100%{opacity:0}}'
           f'.pr{{animation:pr 26s linear infinite}}@keyframes pr{{from{{transform:translateX({clip_x - span}px)}}to{{transform:translateX({clip_x + clip_w}px)}}}}'
           '@media (prefers-reduced-motion:reduce){.w1{display:none}.pr{transform:translateX(160px)}}')
    body = (f'<clipPath id="pc"><rect x="{clip_x}" y="{y - 4}" width="{clip_w}" height="{56 * scale + 14}"/></clipPath>'
            + ground + f'<g clip-path="url(#pc)"><g class="pr">{out}</g></g>')
    return body, css, 56 * scale + 16


def sheet(t):
    """Character sheet: the player sprite with the facts a recruiter looks for."""
    H, scale = 268, 4
    me = stand("a2")
    px, py = 46, 18
    cells, _ = text_cells("LV 11")
    lc = 7
    lx, ly = 250, 34
    lv = [(lx + (c + .5) * lc, ly + (r + .5) * lc) for c, r in cells]
    rows = [("NAME", "CHRIS HSIEH"), ("CLASS", "FULL-STACK ENGINEER"), ("BASE", "TAIWAN, FULLY REMOTE"),
            ("GEAR", "LARAVEL / NEXT.JS / VUE / PYTHON"), ("QUESTS", "AI PRODUCTS, E-COMMERCE, BACK-OFFICE SYSTEMS")]
    txt = ""
    for i, (k, v) in enumerate(rows):
        y = 122 + i * 27
        txt += f'<text x="{lx}" y="{y}" class="k">{k}</text><text x="{lx + 92}" y="{y}" class="v">{v}</text>'
        txt += path([(x, y + 9) for x in frange(lx, W - 30, 8)], t["off"], 1)
    floor = path([(x, py + me.height * scale + 6) for x in frange(px - 10, px + me.width * scale + 14, 8)], t["on"], 1.6)
    style = (f'.k{{{MONO};font-size:12px;letter-spacing:.14em;fill:{t["mute"]}}}'
             f'.v{{{MONO};font-size:14px;letter-spacing:.06em;fill:{t["text"]}}}'
             '.bob{animation:bob 1.6s steps(1) infinite}@keyframes bob{50%{transform:translateY(-4px)}}'
             '.bl{animation:bl 1.2s steps(1) infinite}@keyframes bl{50%{opacity:.25}}')
    body = (f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["board"]}" stroke="{t["border"]}"/>'
            + floor + img(me, px, py, scale, cls="bob") + path(lv, t["on"], 2.7)
            + f'<text x="{W - 30}" y="60" class="k" text-anchor="end">PLAYER 1</text>'
            + f'<rect class="bl" x="{W - 132}" y="50" width="9" height="9" fill="{t["on"]}"/>' + txt)
    return svg(H, body, style)


SKILLS = [
    ("e1", "FRONT-END", [("VUE", 95), ("REACT", 90), ("NEXT.JS", 90), ("TYPESCRIPT", 85),
                         ("TAILWIND", 90), ("REACT NATIVE", 80), ("PLAYWRIGHT", 85), ("LLM APPS", 90)]),
    ("a3", "BACK-END", [("LARAVEL", 95), ("PHP", 95), ("NODE.JS", 85), ("PYTHON", 90),
                        ("MYSQL", 90), ("AWS / GCP", 80), ("DOCKER / CI", 80), ("PAYMENTS", 90)]),
]


def skills(t):
    """Skill levels in two columns, each led by one of the sprites."""
    n, pitch, r, rh, top = 20, 9, 3.2, 25, 50
    colw = W / 2
    rows_n = max(len(s[2]) for s in SKILLS)
    H = top + rows_n * rh + 16
    body = f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["board"]}" stroke="{t["border"]}"/>'
    for ci, (cid, title, rows) in enumerate(SKILLS):
        x0 = ci * colw + 22
        im = stand(cid)
        sy = top + (rows_n * rh - im.height * 2) / 2 - 6
        body += img(im, x0 + (70 - im.width * 2) / 2, sy, 2, cls="bob", style=f"animation-delay:{-ci * .6:.1f}s")
        body += f'<text x="{x0 + 84}" y="30" class="g">{title}</text>'
        body += path([(x, 38) for x in frange(x0 + 84, x0 + colw - 40, 8)], t["off"], 1)
        for i, (name, lv) in enumerate(rows):
            y = top + i * rh + rh / 2
            dx = x0 + 84 + 112
            lit = round(lv / 100 * n)
            body += f'<text x="{x0 + 84}" y="{y + 4:.1f}" class="l">{name}</text>'
            body += path([(dx + (c + .5) * pitch, y) for c in range(n)], t["off"], r)
            body += (f'<g class="b" style="animation-delay:{i * .08 + ci * .3:.2f}s">'
                     + path([(dx + (c + .5) * pitch, y) for c in range(lit)], t["on"], r) + '</g>')
            body += f'<text x="{dx + n * pitch + 12}" y="{y + 4:.1f}" class="p">{lv}</text>'
    style = (f'.l{{{MONO};font-size:12px;letter-spacing:.08em;fill:{t["text"]}}}'
             f'.g{{{MONO};font-size:12px;letter-spacing:.16em;fill:{t["mute"]}}}'
             f'.p{{{MONO};font-size:12px;fill:{t["on"]}}}'
             '.b{opacity:0;animation:b .6s ease-out both}@keyframes b{from{opacity:0}to{opacity:1}}'
             '.bob{animation:bob 1.6s steps(1) infinite}@keyframes bob{50%{transform:translateY(-2px)}}')
    return svg(H, body, style)



WORK = [
    ("shoowork", "ShooWork", "https://ai.js-store.com.tw/en", "Own product",
     "My own AI product, built and run end to end: 30 one-click Claude-powered tools, an AI video editor and an SEO article service, with sign-in and paid plans."),
    ("pandora", "Pandora", "https://pandora.js-store.com.tw/", "Own product",
     "The e-commerce platform I built that runs a live Taiwanese brand store: bundles, tiered pricing, card instalments, convenience-store shipping, membership and LINE support."),
    ("dimorder", "DimOrder", "https://www.dimorder.com/", "Core developer",
     "Hong Kong restaurant ordering system. About a year on the POS and customer app in React Native and the back office in React, used daily by real restaurants."),
    ("tocin", "Tocin", "https://www.tocin.com.tw/home", "Built solo",
     "Direct-sales platform for a Taiwanese company: a Vue web app plus iOS and Android apps from the same code via Cordova, from requirements through store release."),
    ("buy123", "Buy123", "https://www.buy123.com.tw/", "Core team",
     "A well-known Taiwanese group-buying store. Nearly 2 years as a software engineer: React storefront, PHP and Laravel back end, and internal systems."),
    ("onedaytailor", "OneDay Tailor", "https://onedaytailor.com/", "Client work",
     "Hong Kong tailoring and alteration service site, built as a modern SSR web app with an online booking flow."),
]
HEADERS = {"run": "WHAT I RUN", "work": "SELECTED WORK", "oss": "OPEN SOURCE", "skills": "SKILLS", "contact": "CONTACT"}
OSS = [
    ("claude-agents-installer", "https://github.com/christechh/claude-agents-installer",
     "Install Claude Code sub-agents and a CLAUDE.md into any repo, then let Claude adapt them to its stack.", "Shell"),
]


def oss_list():
    return "<table>" + "".join(
        f'<tr><td><b><a href="{u}">{n}</a></b> · <sub>{lang}</sub><br>{d}</td></tr>' for n, u, d, lang in OSS) + "</table>"

INTRO = ("<b>Hi, I'm Chris.</b> Full-stack engineer, 11 years in. I design, build and run products end to end: "
         "AI tools, e-commerce platforms and the back-office systems behind them.<br>"
         "Laravel · Next.js · Vue · Python · fully remote from Taiwan.")
CONTACT = ('<a href="mailto:christech1117@gmail.com">christech1117@gmail.com</a> · '
           '<a href="https://freeco.cc">freeco.cc</a> · Open to remote roles and contract work.')


def pic(name, alt, readme=True):
    if readme:
        return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
                f'<img src="assets/{name}-light.svg" alt="{alt}" width="100%"></picture>')
    return f'<img class="th" data-n="assets/{name}" src="assets/{name}-dark.svg" alt="{alt}">'


def cards(items, readme=True):
    out = "<table>"
    for i in range(0, len(items), 2):
        out += "<tr>"
        for key, title, url, role, desc in items[i:i + 2]:
            out += (f'<td width="50%" valign="top"><a href="{url}"><img src="assets/shots/{key}.jpg" alt="{title}" width="100%"></a>'
                    f'<br><b><a href="{url}">{title}</a></b> · <sub>{role}</sub><br>{desc}</td>')
        out += "</tr>"
    return out + "</table>"


def content(readme):
    p = lambda n, a: pic(n, a, readme)
    return "\n\n".join([
        p("hero", "Chris Hsieh, full-stack engineer"),
        p("sheet", "Character sheet: Chris Hsieh, level 11 full-stack engineer, Taiwan, fully remote"),
        f"<p>{INTRO}</p>",
        p("contrib", "Commits over the last 12 months"),
        p("h-run", HEADERS["run"]), cards(WORK[:2], readme),
        p("h-work", HEADERS["work"]), cards(WORK[2:], readme),
        p("h-oss", HEADERS["oss"]), oss_list(),
        p("h-skills", HEADERS["skills"]), p("skills", "Skill levels: " + ", ".join(f"{n.title()} {v}" for _, _, rows in SKILLS for n, v in rows)),
        p("h-contact", HEADERS["contact"]), f"<p>{CONTACT}</p>",
    ])


def shots():
    from PIL import Image
    os.makedirs(os.path.join(HERE, "assets/shots"), exist_ok=True)
    for key, *_ in WORK:
        im = Image.open(os.path.join(HERE, f"shots/{key}_1280x800.png")).convert("RGB")
        im.resize((640, 400), Image.LANCZOS).save(os.path.join(HERE, f"assets/shots/{key}.jpg"), quality=84)


PREVIEW = """<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>christechh 個人頁預覽</title><style>
:root{--bg:#0d1117;--fg:#e6edf3;--mute:#8b949e;--line:#30363d;--card:#0d1117;--link:#4493f8;--bar:#010409}
body.light{--bg:#fff;--fg:#1f2328;--mute:#59636e;--line:#d0d7de;--card:#fff;--link:#0969da;--bar:#f6f8fa}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,"Segoe UI","Noto Sans TC","PingFang TC",sans-serif;font-size:14px;line-height:1.5}
.note{background:#1f4a3a;color:#fff;padding:.6rem 1rem;display:flex;gap:1rem;align-items:center;flex-wrap:wrap;font-size:.9rem}
.note button{font:inherit;padding:.3rem .9rem;border-radius:6px;border:1px solid #fff;background:none;color:#fff;cursor:pointer}
.top{background:var(--bar);border-bottom:1px solid var(--line);padding:14px 24px;font-weight:600}
.wrap{max-width:1240px;margin:0 auto;padding:24px;display:grid;grid-template-columns:296px 1fr;gap:28px}
.side img{width:100%;border-radius:50%;border:1px solid var(--line)}
.side h1{font-size:24px;margin:14px 0 0;line-height:1.25}.side .login{font-size:20px;color:var(--mute);font-weight:300}
.side p{margin:12px 0;font-size:15px}.side ul{list-style:none;padding:0;margin:0;color:var(--fg)}.side li{margin:4px 0}
.box{border:1px solid var(--line);border-radius:6px;padding:24px 28px;background:var(--card)}
.box .path{font-size:12px;color:var(--mute);font-family:ui-monospace,Menlo,monospace;margin-bottom:14px}
.box img{max-width:100%;display:block}.box img.th{width:100%;margin:6px 0}
.box p{font-size:16px;margin:16px 0}.box a{color:var(--link);text-decoration:none}
.box table{border-collapse:collapse;width:100%;margin:4px 0 18px}.box td{border:1px solid var(--line);padding:12px;font-size:14px;vertical-align:top}
.box td img{border-radius:4px;margin-bottom:8px}.box sub{color:var(--mute);font-size:12px}
h2.s{font-size:16px;font-weight:400;margin:28px 0 10px}
.pins{display:grid;grid-template-columns:1fr 1fr;gap:16px}.pin{border:1px solid var(--line);border-radius:6px;padding:16px}
.pin b{color:var(--link)}.pin p{margin:6px 0 10px;color:var(--mute);font-size:12px}.pin span{font-size:12px;color:var(--mute)}
.plan{display:inline-block;white-space:nowrap;font-size:11px;border:1px solid var(--line);border-radius:2em;padding:0 7px;color:var(--mute);margin-left:6px}
@media(max-width:800px){.wrap{grid-template-columns:1fr;padding:16px}.side img{width:96px}.pins{grid-template-columns:1fr}.box{padding:16px}.box td{display:block;width:100%!important}}
</style></head><body>
<div class="note"><span>這是本機預覽，還沒放上 GitHub。圖都會動，重新整理可以再看一次開場。</span><button onclick="tg()">切換深色／淺色</button></div>
<div class="top">christechh</div>
<div class="wrap"><div class="side"><img src="https://github.com/christechh.png" alt="">
<h1>Chris Hsieh</h1><div class="login">christechh</div>
<p>Full-stack engineer, 11 years. Laravel · Next.js · Python. I build and run AI products and e-commerce platforms end to end. Fully remote.</p>
<ul><li>Taiwan</li><li>christech1117@gmail.com</li><li>freeco.cc</li></ul></div>
<div><div class="box"><div class="path">christechh / README.md</div>
__CONTENT__
</div>
<h2 class="s">Pinned <span class="plan">規劃中的 6 個開源專案，名稱暫定</span></h2>
<div class="pins">__PINS__</div></div></div>
<script>function tg(){var l=document.body.classList.toggle('light');document.querySelectorAll('img.th').forEach(function(i){i.src=i.dataset.n+(l?'-light':'-dark')+'.svg'})}</script>
</body></html>"""
PINS = [
    ("claude-agents-installer", "Reusable Claude Code agents installer with per-project tech-stack customization.", "Shell"),
    ("laravel-ai-visits", "Tell AI crawlers, live AI fetches and AI-referred visitors apart, and attribute orders to their source.", "PHP"),
    ("claude-stream", "Run claude -p reliably from scripts and collect every reply.", "Python"),
    ("loud-cron", "Stop scheduled jobs from failing silently: honest exit codes, deduplicated alerts.", "Python"),
    ("prod-e2e-kit", "Black-box end-to-end checks for live sites, run after every release.", "TypeScript"),
    ("quote-pdf", "One JSON file in, a clean HTML and PDF quotation out.", "Python"),
]


def main():
    os.makedirs(os.path.join(HERE, "assets"), exist_ok=True)
    _, _, active = week_grid()
    stats = [("6,245", "COMMITS"), ("631", "PULL REQUESTS"), (str(active), "ACTIVE DAYS")]
    for name, t in THEMES.items():
        out = {"hero": hero(t), "sheet": sheet(t), "skills": skills(t), "contrib": contrib(t, stats)}
        for k, label in HEADERS.items():
            out["h-" + k] = header(t, label)
        for k, v in out.items():
            open(os.path.join(HERE, f"assets/{k}-{name}.svg"), "w").write(v)
    shots()
    open(os.path.join(HERE, "README.md"), "w").write(content(True) + "\n")
    pins = "".join(f'<div class="pin"><b>{n}</b><p>{d}</p><span>{l}</span></div>' for n, d, l in PINS)
    open(os.path.join(HERE, "preview.html"), "w").write(
        PREVIEW.replace("__CONTENT__", content(False)).replace("__PINS__", pins))
    sizes = {f: os.path.getsize(os.path.join(HERE, "assets", f)) for f in sorted(os.listdir(os.path.join(HERE, "assets"))) if f.endswith(".svg")}
    print("active days", active, "| svg bytes", sizes)


if __name__ == "__main__":
    main()
