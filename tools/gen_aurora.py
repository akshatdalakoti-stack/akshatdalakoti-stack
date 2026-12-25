"""Profile README pictures: northern lights over a frozen lake.

One hero (830x340) and four project tiles (200x160), each a night scene:
  minidb       - a cabin keeps its window lit under a calm green aurora
  tenantscaler - three equal curtains of light over one shared lake
  breaksafe    - a keep on a crag in falling snow, still standing
  agentware    - a river winding toward the mountains, one bend at a time

The aurora is drawn as many thin vertical strips, each bright at its lower
edge and fading upward, then softly blurred: that gives the curtain its rays.
Standard library only.  Usage:  python tools/gen_aurora.py [output_dir]
(default: assets/aurora next to the tools folder).
"""
import math
import os
import random
import sys

SERIF = "Georgia, 'Times New Roman', serif"
EPI = "\u201cPeople who try to outbid destiny end up on pikes.\u201d"


def f1(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------ shapes
def ridge_pts(seed, w, base, amp, rough, peak_w):
    rnd = random.Random(seed)
    waves = [(rnd.uniform(0.7, 1.3) * f, rnd.uniform(0, 6.28), a)
             for f, a in ((1.2, 1.0), (2.7, 0.45), (5.9, 0.2 * rough), (12.5, 0.07 * rough))]
    peaks = [(rnd.uniform(0.05, 0.95) * w, rnd.uniform(0.5, 1.1), rnd.uniform(*peak_w) * w) for _ in range(3)]
    step = 3 if w > 300 else 2
    pts = []
    for x in range(0, w + step, step):
        u = x / w * 2 * math.pi
        y = sum(a * math.sin(f * u + p) for f, p, a in waves) / 1.7
        for px, ph, pw in peaks:
            y += ph * max(0.0, 1 - abs(x - px) / pw) ** 1.5
        pts.append((x, base - y * amp))
    return pts


def area_d(pts, bottom):
    return f"M0,{bottom} L" + " L".join(f"{x},{f1(y)}" for x, y in pts) + f" L{pts[-1][0]},{bottom} Z"


def line_d(pts):
    return "M" + " L".join(f"{x},{f1(y)}" for x, y in pts)


def y_at(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def pine(x, y, s):
    parts = []
    for k in range(4):
        ty = y - s * (0.85 + k * 0.5)
        hw = s * (0.5 - k * 0.1)
        parts.append(f"M{f1(x - hw)},{f1(ty + s * 0.7)} L{f1(x)},{f1(ty - s * 0.2)} L{f1(x + hw)},{f1(ty + s * 0.7)} Z")
    parts.append(f"M{f1(x - s * .05)},{f1(y)} V{f1(y - s * .9)} H{f1(x + s * .05)} V{f1(y)} Z")
    return " ".join(parts)


def cabin(x, y, s, col, lit, gid):
    """A small log cabin standing on (x, y), s = width, with one lit window and a chimney."""
    h = s * .55
    d = (f"M{f1(x - s / 2)},{f1(y)} V{f1(y - h)} L{f1(x)},{f1(y - h - s * .42)} L{f1(x + s / 2)},{f1(y - h)} V{f1(y)} Z "
         f"M{f1(x + s * .18)},{f1(y - h - s * .2)} V{f1(y - h - s * .42)} H{f1(x + s * .3)} V{f1(y - h - s * .1)} Z")
    win = (f'<defs><radialGradient id="{gid}"><stop offset="0" stop-color="{lit}" stop-opacity=".45"/>'
           f'<stop offset="1" stop-color="{lit}" stop-opacity="0"/></radialGradient></defs>'
           f'<circle cx="{f1(x - s * .12)}" cy="{f1(y - h * .5)}" r="{f1(s * .9)}" fill="url(#{gid})"/>')
    return (win + f'<path d="{d}" fill="{col}"/>'
            f'<rect x="{f1(x - s * .22)}" y="{f1(y - h * .66)}" width="{f1(s * .2)}" height="{f1(s * .17)}" fill="{lit}"/>')


def keep(x, y, s, col):
    """A squat fortress keep with two towers and a flag, standing on (x, y)."""
    w = s * 1.1
    t = y - s
    lx = x - w / 2
    d = [f"M{f1(lx)},{f1(y)} V{f1(t)} h{f1(s * .07)} v{f1(s * .06)} h{f1(s * .07)} v{f1(-s * .06)} "
         f"h{f1(s * .07)} v{f1(s * .06)} h{f1(s * .06)} V{f1(t + s * .38)}"]
    cx0, cx1 = lx + s * .27, x + w / 2 - s * .27
    seg = (cx1 - cx0) / 8
    d.append(f"H{f1(cx0)} V{f1(t + s * .45)}")
    for _ in range(4):
        d.append(f"h{f1(seg)} v{f1(-s * .06)} h{f1(seg)} v{f1(s * .06)}")
    d.append(f"H{f1(cx1)} V{f1(t + s * .05)} L{f1(cx1 + s * .135)},{f1(t - s * .22)} L{f1(x + w / 2)},{f1(t + s * .05)} V{f1(y)} Z")
    flag = (f"M{f1(cx1 + s * .135)},{f1(t - s * .22)} V{f1(t - s * .44)} l{f1(s * .17)},{f1(s * .06)} "
            f"l{f1(-s * .17)},{f1(s * .06)}")
    return (f'<path d="{" ".join(d)}" fill="{col}"/>'
            f'<path d="{flag}" fill="{col}" stroke="{col}" stroke-width="{f1(s * .02)}"/>')


# ------------------------------------------------------------ aurora
def curtain(rnd, uid, k, x0, x1, y0, slope, amp, height, colors, step, strength=1.0):
    """Many thin strips, each bright at the bottom and fading up; returns (defs, body)."""
    low, mid, top = colors
    grad = (f'<linearGradient id="{uid}a{k}" x1="0" y1="1" x2="0" y2="0">'
            f'<stop offset="0" stop-color="{low}" stop-opacity="0"/>'
            f'<stop offset=".05" stop-color="{low}" stop-opacity=".95"/>'
            f'<stop offset=".28" stop-color="{mid}" stop-opacity=".5"/>'
            f'<stop offset=".7" stop-color="{top}" stop-opacity=".16"/>'
            f'<stop offset="1" stop-color="{top}" stop-opacity="0"/></linearGradient>')
    p1, p2, p3, p4 = (rnd.uniform(0, 6.28) for _ in range(4))
    span = x1 - x0
    rects = []
    x = x0
    while x < x1:
        u = (x - x0) / span
        yb = (y0 + slope * (x - x0) + amp * math.sin(u * 5.1 + p1) + amp * .35 * math.sin(u * 13 + p2))
        ht = height * (.62 + .38 * (.5 + .5 * math.sin(u * 7.3 + p3)))
        fold = .5 + .5 * math.sin(u * 23 + p4)
        edge = min(1.0, u / .12, (1 - u) / .12)
        op = strength * edge * (.35 + .65 * fold) * rnd.uniform(.65, 1.0)
        rects.append(f'<rect x="{f1(x)}" y="{f1(yb - ht)}" width="{f1(step + .7)}" height="{f1(ht)}" '
                     f'opacity="{op:.2f}"/>')
        x += step
    return grad, f'<g fill="url(#{uid}a{k})">{"".join(rects)}</g>'


# ------------------------------------------------------------ scene
def scene(w, h, c, uid):
    big = w > 300
    rnd = random.Random(c["seed"])
    defs, o = [], []
    D, a = defs.append, o.append
    D(f'<clipPath id="{uid}clip"><rect width="{w}" height="{h}" rx="{12 if big else 10}"/></clipPath>')
    D(f'<linearGradient id="{uid}sky" x1="0" y1="0" x2="0" y2="1">'
      + "".join(f'<stop offset="{off}" stop-color="{col}"/>' for off, col in c["sky"]) + "</linearGradient>")
    D(f'<filter id="{uid}ab" x="-5%" y="-20%" width="110%" height="140%">'
      f'<feGaussianBlur stdDeviation="{"1.3 3" if big else ".8 1.8"}"/></filter>')
    D(f'<filter id="{uid}glow" x="-50%" y="-50%" width="200%" height="200%">'
      f'<feGaussianBlur stdDeviation="{14 if big else 7}"/></filter>')
    D(f'<filter id="{uid}soft"><feGaussianBlur stdDeviation="{2 if big else 1.2}"/></filter>')
    a(f'<rect width="{w}" height="{h}" fill="url(#{uid}sky)"/>')

    # milky way: a faint diagonal band with denser small stars
    if c.get("milky"):
        mx0, my0, mx1, my1 = c["milky"]
        ang = math.degrees(math.atan2(my1 - my0, mx1 - mx0))
        cx, cy = (mx0 + mx1) / 2, (my0 + my1) / 2
        ln = math.hypot(mx1 - mx0, my1 - my0)
        a(f'<ellipse cx="{f1(cx)}" cy="{f1(cy)}" rx="{f1(ln / 2)}" ry="{24 if big else 12}" fill="#a9b8ff" opacity=".07" '
          f'transform="rotate({f1(ang)} {f1(cx)} {f1(cy)})" filter="url(#{uid}glow)"/>')
        dots = []
        for _ in range(140 if big else 40):
            t = rnd.random()
            off = rnd.gauss(0, 10 if big else 5)
            x = mx0 + (mx1 - mx0) * t - math.sin(math.radians(ang)) * off
            y = my0 + (my1 - my0) * t + math.cos(math.radians(ang)) * off
            dots.append(f'<circle cx="{f1(x)}" cy="{f1(y)}" r="{rnd.choice([.35, .45, .55])}" opacity="{rnd.uniform(.25, .7):.2f}"/>')
        a(f'<g fill="#fff">{"".join(dots)}</g>')
    # stars
    n, ymax = c["stars"]
    st = []
    for _ in range(n):
        r = rnd.choice([.45, .55, .7, .9, .9, 1.2])
        st.append(f'<circle cx="{f1(rnd.uniform(0, w))}" cy="{f1(rnd.uniform(2, ymax))}" r="{r}" '
                  f'opacity="{rnd.uniform(.3, .95):.2f}"/>')
    a(f'<g fill="#fff" class="tw">{"".join(st)}</g>')
    if c.get("meteor"):
        mx, my, ml = c["meteor"]
        D(f'<linearGradient id="{uid}met" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
          f'<stop offset="1" stop-color="#fff" stop-opacity=".9"/></linearGradient>')
        a(f'<path d="M{mx - ml},{my - ml * .35} L{mx},{my}" stroke="url(#{uid}met)" stroke-width="1.2" stroke-linecap="round"/>')

    # aurora curtains, defined once so the lake can reflect them
    curt = []
    for k, cv in enumerate(c["curtains"]):
        g, body = curtain(rnd, uid, k, *cv)
        D(g)
        curt.append(body)
    D(f'<g id="{uid}aur" filter="url(#{uid}ab)">{"".join(curt)}</g>')
    gx, gy, gr, gcol, gop = c["haze"]
    a(f'<ellipse cx="{gx}" cy="{gy}" rx="{gr}" ry="{f1(gr * .35)}" fill="{gcol}" opacity="{gop}" filter="url(#{uid}glow)"/>')
    a(f'<g class="sway"><use href="#{uid}aur"/></g>')

    # mountains: snow tops lit by the aurora, then darker nearer ranges
    ridges = []
    for i, (bf, af, rough, top, bot, rimop) in enumerate(c["layers"]):
        pts = ridge_pts(c["seed"] * 10 + i, w, bf * h, af * h, rough, c.get("peak_w", (.05, .11)))
        ridges.append(pts)
        D(f'<linearGradient id="{uid}L{i}" x1="0" y1="{f1(min(p[1] for p in pts))}" x2="0" y2="{f1(bf * h + af * h)}" '
          f'gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient>')
        a(f'<path d="{area_d(pts, h)}" fill="url(#{uid}L{i})"/>')
        if rimop:
            a(f'<path d="{line_d(pts)}" fill="none" stroke="{c["rim"]}" stroke-opacity="{rimop}" stroke-width="{1 if big else .7}"/>')
        lm = c.get("landmark")
        if lm and lm[0] == i:
            _, xr, size, col = lm
            px, py = min((p for p in pts if xr[0] <= p[0] <= xr[1]), key=lambda p: p[1])
            a(keep(px, py + size * .05, size, col))

    # frozen lake: squashed reflection of the aurora, ice sheen, cracks
    lyf, wtop, wbot = c["lake"]
    ly = lyf * h
    D(f'<linearGradient id="{uid}ice" x1="0" y1="{f1(ly)}" x2="0" y2="{h}" gradientUnits="userSpaceOnUse">'
      f'<stop offset="0" stop-color="{wtop}"/><stop offset="1" stop-color="{wbot}"/></linearGradient>')
    D(f'<clipPath id="{uid}lake"><rect x="0" y="{f1(ly)}" width="{w}" height="{f1(h - ly)}"/></clipPath>')
    a(f'<rect x="0" y="{f1(ly)}" width="{w}" height="{f1(h - ly)}" fill="url(#{uid}ice)"/>')
    sq = c.get("squash", .5)
    a(f'<g clip-path="url(#{uid}lake)" opacity="{c.get("refl", .45)}"><g filter="url(#{uid}soft)">'
      f'<use href="#{uid}aur" transform="translate(0 {f1(ly * (1 + sq))}) scale(1 {-sq})"/></g>'
      f'<path d="{area_d(ridges[-1], h)}" transform="translate(0 {f1(ly * (1 + sq))}) scale(1 {-sq})" '
      f'fill="{c["layers"][-1][4]}" opacity=".8"/></g>')
    a(f'<path d="M0,{f1(ly)} H{w}" stroke="{c["rim"]}" stroke-opacity=".3" stroke-width="{1 if big else .7}"/>')
    cracks = []
    for _ in range(9 if big else 3):
        x = rnd.uniform(0, w)
        y = rnd.uniform(ly + 6, h - 4)
        cracks.append(f'M{f1(x)},{f1(y)} l{f1(rnd.uniform(20, 60) * (1 if big else .4))},{f1(rnd.uniform(-3, 3))} '
                      f'l{f1(rnd.uniform(15, 40) * (1 if big else .4))},{f1(rnd.uniform(-2, 4))}')
    a(f'<path d="{" ".join(cracks)}" fill="none" stroke="#cdeeff" stroke-opacity=".12" stroke-width=".8"/>')

    a(c.get("extra", ""))

    # snowy shores with pines
    col, spans = c["shores"]
    trees = []
    for xa, xb, side, top_y in spans:
        span = xb - xa
        pts = []
        for x in range(int(xa), int(xb) + 2, 2):
            t = (x - xa) / span if side == "left" else (xb - x) / span
            t = max(0.0, min(1.0, t))
            pts.append((x, top_y + (t ** 2.2) * (h - top_y + 12) + math.sin(x * .08) * 1.2))
        a(f'<path d="M{xa},{h} L' + " L".join(f"{x},{f1(y)}" for x, y in pts) + f' L{pts[-1][0]},{h} Z" fill="{col}"/>')
        a(f'<path d="{line_d(pts)}" fill="none" stroke="#bfe9ff" stroke-opacity=".18" stroke-width=".8"/>')
        x = xa + 3
        lim = c.get("pine_limit", .6)
        while x < xb - 3:
            t = (x - xa) / span if side == "left" else (xb - x) / span
            if 0 <= t < lim:
                s = rnd.uniform(.55, 1.0) * c["pine"] * (1 - t * .7)
                trees.append(pine(x, y_at(pts, x) + 2, s))
            x += rnd.uniform(.3, .75) * c["pine"]
    if trees:
        a(f'<path d="{" ".join(trees)}" fill="{col}"/>')
    a(c.get("front", ""))
    return "<defs>" + "".join(defs) + "</defs>" + f'<g clip-path="url(#{uid}clip)">' + "".join(o) + "</g>"


STYLE = ('<style>@media (prefers-reduced-motion: no-preference){'
         '.sway{animation:sw 16s ease-in-out infinite alternate;transform-origin:50% 100%}'
         '.tw{animation:tw 5s ease-in-out infinite alternate}'
         '.fall{animation:fall 9s linear infinite}'
         '@keyframes sw{to{transform:translateX(10px) skewX(-1.5deg)}}'
         '@keyframes tw{to{opacity:.75}}'
         '@keyframes fall{to{transform:translate(-6px,26px)}}}</style>')


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{label}">{STYLE}{body}</svg>\n')


GREEN = ("#8affcf", "#3fe39c", "#9b6bff")
TEAL = ("#8ff7ff", "#36d6cf", "#6f7dff")
VIOLET = ("#d3a6ff", "#9d6bff", "#ff6fb4")
PINK = ("#ffc2e0", "#ff7fbf", "#8a6bff")


# ------------------------------------------------------------------ hero
def hero():
    W, H = 830, 340
    c = dict(
        seed=7,
        sky=[(0, "#02040b"), (.45, "#061226"), (.72, "#0b2433"), (.82, "#103038")],
        milky=(380, 0, 830, 150), stars=(190, 250), meteor=(312, 38, 46),
        curtains=[
            (250, 830, 205, -.09, 18, 150, GREEN, 3, 1.0),
            (420, 830, 128, -.03, 12, 90, VIOLET, 3, .55),
            (0, 380, 168, .05, 10, 80, TEAL, 3, .35),
        ],
        haze=(600, 210, 300, "#2fe0a0", .16),
        layers=[(.73, .13, 1.0, "#2b4d58", "#0d1b25", .35), (.79, .09, .9, "#0c1922", "#070f16", .18)],
        rim="#8affcf", lake=(.84, "#0b1d27", "#040a10"), squash=.45, refl=.5,
        shores=("#060c12", [(0, 430, "left", 282), (650, 830, "right", 280)]), pine=16,
        front=cabin(744, 292, 24, "#060c12", "#ffc56b", "hcab"),
    )
    body = scene(W, H, c, "h")
    text = (
        f'<text x="56" y="86" font-family="{SERIF}" font-size="44" letter-spacing="3" fill="#f4fffb">Akshat Dalakoti</text>'
        f'<text x="58" y="117" font-family="{SERIF}" font-size="13" letter-spacing="3.2" fill="#d4f5ea" opacity=".85">'
        f'GO · STORAGE · SCHEDULING · KUBERNETES</text>'
        f'<text x="40" y="326" font-family="{SERIF}" font-size="13" font-style="italic" fill="#d8f2ea" opacity=".85">'
        f'{EPI}<tspan font-style="normal" font-size="11" letter-spacing="1.6" dx="10" opacity=".85">\u2014 MOUSESACK</tspan></text>'
    )
    return svg(W, H, body + text, "Akshat Dalakoti: the northern lights over mountains and a frozen lake, a cabin's window lit")


# ----------------------------------------------------------------- tiles
TW, TH = 200, 160


def snow(seed, n):
    rnd = random.Random(seed)
    return ('<g class="fall" fill="#fff">' + "".join(
        f'<circle cx="{f1(rnd.uniform(0, TW))}" cy="{f1(rnd.uniform(0, TH))}" r="{rnd.choice([.5, .7, .9, 1.1])}" '
        f'opacity="{rnd.uniform(.35, .85):.2f}"/>' for _ in range(n)) + "</g>")


TILES = [
    ("minidb", "log first, then act", dict(
        seed=21, sky=[(0, "#02040b"), (.5, "#071428"), (.8, "#0d2834")], stars=(60, 90),
        curtains=[(20, 200, 70, .05, 6, 55, GREEN, 2, 1.0)],
        haze=(120, 80, 90, "#2fe0a0", .18),
        layers=[(.64, .12, .8, "#2b4d58", "#0d1b25", .35), (.71, .07, .7, "#0c1922", "#070f16", 0)],
        peak_w=(.12, .22), rim="#8affcf", lake=(.76, "#0b1d27", "#040a10"), squash=.6, refl=.55,
        shores=("#060c12", [(0, 110, "left", 118), (150, 200, "right", 122)]), pine=10, pine_limit=.7,
        front=cabin(58, 122, 20, "#060c12", "#ffc56b", "t1cab"))),
    ("tenantscaler", "fair shares, one pool", dict(
        seed=22, sky=[(0, "#02040b"), (.5, "#081830"), (.8, "#0e2a3a")], stars=(50, 80),
        curtains=[(4, 66, 84, 0, 3, 58, GREEN, 2, 1.0), (69, 131, 84, 0, 3, 58, TEAL, 2, 1.0),
                  (134, 196, 84, 0, 3, 58, VIOLET, 2, 1.0)],
        haze=(100, 86, 100, "#36d6cf", .14),
        layers=[(.64, .08, .6, "#2a4656", "#0d1b25", .3)],
        peak_w=(.14, .26), rim="#8ff7ff", lake=(.7, "#0c2130", "#040a10"), squash=.75, refl=.7,
        shores=("#060c12", [(0, 50, "left", 128), (160, 200, "right", 128)]), pine=9)),
    ("breaksafe", "hardened, still standing", dict(
        seed=23, sky=[(0, "#04030c"), (.5, "#120c2a"), (.8, "#1c1736")], stars=(40, 70),
        curtains=[(10, 200, 64, .06, 8, 52, VIOLET, 2, 1.0), (0, 120, 50, .1, 6, 40, GREEN, 2, .45)],
        haze=(110, 70, 90, "#9d6bff", .18),
        layers=[(.62, .1, .8, "#3b3560", "#141026", .3), (.7, .15, 1.0, "#161230", "#0b0918", .25)],
        peak_w=(.1, .2), rim="#d3a6ff", landmark=(1, (90, 150), 22, "#0b0918"),
        lake=(.82, "#120f24", "#06050d"), squash=.5, refl=.4,
        shores=("#05040b", [(0, 80, "left", 136)]), pine=9,
        front=snow(3, 70))),
    ("agentware", "multi-step agents, scheduled", dict(
        seed=24, sky=[(0, "#05030c"), (.5, "#140d2c"), (.8, "#24183a")], stars=(55, 80),
        curtains=[(30, 200, 66, -.04, 7, 52, PINK, 2, 1.0), (0, 110, 76, .05, 5, 38, GREEN, 2, .5)],
        haze=(130, 76, 90, "#ff7fbf", .16),
        layers=[(.64, .1, .8, "#3c2f58", "#141026", .3), (.71, .07, .7, "#140f26", "#0a0816", 0)],
        peak_w=(.12, .22), rim="#ffc2e0", lake=(.76, "#140f26", "#06050d"), squash=.6, refl=.3,
        shores=("#05040b", [(0, 200, "left", 126)]), pine=9, pine_limit=.35,
        extra=('<g fill="none" stroke="#ffc6e2" stroke-linecap="round" opacity=".8">'
               '<path d="M150,104 C144,106 128,106 130,109" stroke-width="1"/>'
               '<path d="M130,109 C132,112 156,111 154,115" stroke-width="1.5"/>'
               '<path d="M154,115 C152,119 128,119 132,123" stroke-width="2.2"/>'
               '<path d="M132,123 C136,127 176,126 202,130" stroke-width="3.2"/></g>'))),
]


def tile(name, line, c, idx):
    body = scene(TW, TH, c, f"t{idx}")
    cap = (f'<defs><linearGradient id="t{idx}fade" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".5"/>'
           f'</linearGradient></defs>'
           f'<rect y="{TH - 52}" width="{TW}" height="52" fill="url(#t{idx}fade)"/>'
           f'<text x="14" y="{TH - 25}" font-family="{SERIF}" font-size="16" letter-spacing="1.2" fill="#f4fffb">{name}</text>'
           f'<text x="14" y="{TH - 10}" font-family="{SERIF}" font-size="11" font-style="italic" fill="#dff5ee" '
           f'opacity=".88">{line}</text>')
    return svg(TW, TH, body + cap, f"{name}: {line}")


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "aurora")
    os.makedirs(out, exist_ok=True)
    files = {"hero.svg": hero()}
    for i, (name, line, c) in enumerate(TILES, 1):
        files[f"{name}.svg"] = tile(name, line, c, i)
    for fname, s in files.items():
        with open(os.path.join(out, fname), "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
        print(f"{fname}: {len(s.encode()) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
