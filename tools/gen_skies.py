"""Profile README pictures: a sunset over mountains (830x340) and four sky tiles (200x160).

A scene is drawn back to front:
  sky gradient -> sun/moon glow -> light rays -> stars -> cloud banks (lit from
  below and from the sun's side) -> thin cirrus -> sun/moon disc -> mountain
  ridges (hazier when far, with a rim of light facing the sun) -> landmark ->
  lake with reflections -> dark foreground shores with pines -> text.
Writes assets/skies/{hero,minidb,tenantscaler,breaksafe,agentware}.svg.
Standard library only: python tools/gen_skies.py
"""
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "skies")
SERIF = "Georgia, 'Times New Roman', serif"


def f1(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------ geometry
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


def pine(x, y, s, col):
    parts = []
    for k in range(4):
        ty = y - s * (0.85 + k * 0.5)
        hw = s * (0.5 - k * 0.1)
        parts.append(f"M{f1(x - hw)},{f1(ty + s * 0.7)} L{f1(x)},{f1(ty - s * 0.2)} L{f1(x + hw)},{f1(ty + s * 0.7)} Z")
    parts.append(f"M{f1(x - s * .05)},{f1(y)} V{f1(y - s * .9)} H{f1(x + s * .05)} V{f1(y)} Z")
    return " ".join(parts)


def birds(points, col, op):
    out = []
    for x, y, s in points:
        out.append(f'<path d="M{f1(x - 5 * s)},{f1(y - 1.4 * s)} Q{f1(x - 2.2 * s)},{f1(y - 3 * s)} {f1(x)},{f1(y)} '
                   f'Q{f1(x + 2.2 * s)},{f1(y - 3 * s)} {f1(x + 5 * s)},{f1(y - 1.4 * s)}" fill="none" stroke="{col}" '
                   f'stroke-width="{f1(1.1 * s)}" stroke-linecap="round" opacity="{op}"/>')
    return "".join(out)


def ruin_tower(x, y, s, col, lit=None):
    """A ruined watchtower standing on (x, y); s = height. Broken top on the right."""
    w = s * 0.34
    t = y - s
    d = (f"M{f1(x - w / 2 - s * .06)},{f1(y)} L{f1(x - w / 2)},{f1(t + s * .12)} "
         f"H{f1(x - w / 2 - s * .03)} V{f1(t)} H{f1(x - w / 2 + s * .06)} V{f1(t + s * .05)} "
         f"H{f1(x - s * .02)} V{f1(t)} H{f1(x + s * .07)} V{f1(t + s * .1)} "
         f"L{f1(x + w / 2)},{f1(t + s * .26)} L{f1(x + w / 2 + s * .06)},{f1(y)} Z")
    out = f'<path d="{d}" fill="{col}"/>'
    if lit:
        out += (f'<rect x="{f1(x - s * .035)}" y="{f1(t + s * .32)}" width="{f1(s * .07)}" height="{f1(s * .11)}" '
                f'rx="{f1(s * .035)}" fill="{lit}"/>'
                f'<circle cx="{f1(x)}" cy="{f1(t + s * .38)}" r="{f1(s * .22)}" fill="{lit}" opacity=".18"/>')
    return out


def keep(x, y, s, col):
    """A squat fortress keep with two towers, standing on (x, y)."""
    w = s * 1.1
    t = y - s
    c = []
    d = [f"M{f1(x - w / 2)},{f1(y)} V{f1(t + s * .35)}"]
    lx = x - w / 2
    d.append(f"H{f1(lx)} V{f1(t)} h{f1(s * .07)} v{f1(s * .06)} h{f1(s * .07)} v{f1(-s * .06)} "
             f"h{f1(s * .07)} v{f1(s * .06)} h{f1(s * .06)} V{f1(t + s * .38)}")
    cx0 = lx + s * .27
    cx1 = x + w / 2 - s * .27
    n = 4
    seg = (cx1 - cx0) / (n * 2)
    d.append(f"H{f1(cx0)} V{f1(t + s * .45)}")
    for i in range(n):
        d.append(f"h{f1(seg)} v{f1(-s * .06)} h{f1(seg)} v{f1(s * .06)}")
    d.append(f"H{f1(cx1)} V{f1(t + s * .05)}")
    d.append(f"L{f1(cx1 + s * .135)},{f1(t - s * .22)} L{f1(x + w / 2)},{f1(t + s * .05)} V{f1(y)} Z")
    c.append(f'<path d="{" ".join(d)}" fill="{col}"/>')
    c.append(f'<path d="M{f1(cx1 + s * .135)},{f1(t - s * .22)} V{f1(t - s * .42)} l{f1(s * .16)},{f1(s * .06)} '
             f'l{f1(-s * .16)},{f1(s * .06)}" fill="{col}" stroke="{col}" stroke-width="{f1(s * .02)}"/>')
    return "".join(c)


# --------------------------------------------------------------- scene
def build(w, h, c, uid):
    """Return SVG markup (without the outer <svg>) for one scene config c."""
    o = []
    a = o.append
    big = w > 300
    sx, sy = c["sun"]
    defs = []
    D = defs.append
    D(f'<linearGradient id="{uid}sky" x1="0" y1="0" x2="0" y2="1">'
      + "".join(f'<stop offset="{off}" stop-color="{col}"/>' for off, col in c["sky"]) + "</linearGradient>")
    gcol, gr, gop = c["glow"]
    D(f'<radialGradient id="{uid}glow" cx="{sx}" cy="{sy}" r="{gr}" gradientUnits="userSpaceOnUse">'
      f'<stop offset="0" stop-color="{gcol}" stop-opacity="{gop}"/>'
      f'<stop offset=".15" stop-color="{gcol}" stop-opacity="{gop * .55:.2f}"/>'
      f'<stop offset=".45" stop-color="{gcol}" stop-opacity="{gop * .12:.2f}"/>'
      f'<stop offset="1" stop-color="{gcol}" stop-opacity="0"/></radialGradient>')
    lcol, lr = c["sunlit"]
    D(f'<radialGradient id="{uid}lit" cx="{sx}" cy="{sy}" r="{lr}" gradientUnits="userSpaceOnUse">'
      f'<stop offset="0" stop-color="{lcol}" stop-opacity="1"/>'
      f'<stop offset=".45" stop-color="{lcol}" stop-opacity=".45"/>'
      f'<stop offset="1" stop-color="{lcol}" stop-opacity="0"/></radialGradient>')
    D(f'<linearGradient id="{uid}rim" x1="{sx - c.get("rim_w", 300)}" y1="0" x2="{sx + c.get("rim_w", 300)}" y2="0" '
      f'gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{c["rim"]}" stop-opacity="0"/>'
      f'<stop offset=".5" stop-color="{c["rim"]}" stop-opacity="1"/>'
      f'<stop offset="1" stop-color="{c["rim"]}" stop-opacity="0"/></linearGradient>')
    D(f'<filter id="{uid}soft" x="-10%" y="-60%" width="120%" height="220%">'
      f'<feGaussianBlur stdDeviation="{1.1 if big else .6}"/></filter>')
    D(f'<filter id="{uid}haze" x="-10%" y="-200%" width="120%" height="500%">'
      f'<feGaussianBlur stdDeviation="{2.2 if big else 1.2}"/></filter>')
    D(f'<linearGradient id="{uid}mist" x1="0" y1="0" x2="0" y2="1">'
      f'<stop offset="0" stop-color="{c["mist"]}" stop-opacity="0"/>'
      f'<stop offset=".55" stop-color="{c["mist"]}" stop-opacity="1"/>'
      f'<stop offset="1" stop-color="{c["mist"]}" stop-opacity="0"/></linearGradient>')
    D(f'<clipPath id="{uid}clip"><rect width="{w}" height="{h}" rx="{12 if big else 10}"/></clipPath>')

    # ---- sky, glow
    a(f'<rect width="{w}" height="{h}" fill="url(#{uid}sky)"/>')
    a(f'<rect width="{w}" height="{h}" fill="url(#{uid}glow)"/>')

    # ---- light rays from the sun
    rays = c.get("rays")
    if rays:
        rcol, rop, angles, R = rays
        D(f'<radialGradient id="{uid}ray" cx="{sx}" cy="{sy}" r="{R}" gradientUnits="userSpaceOnUse">'
          f'<stop offset="0" stop-color="{rcol}" stop-opacity="1"/>'
          f'<stop offset="1" stop-color="{rcol}" stop-opacity="0"/></radialGradient>')
        ps = []
        for ang, wid in angles:
            a0, a1 = math.radians(ang - wid / 2), math.radians(ang + wid / 2)
            ps.append(f"M{sx},{sy} L{f1(sx + R * math.cos(a0))},{f1(sy + R * math.sin(a0))} "
                      f"L{f1(sx + R * math.cos(a1))},{f1(sy + R * math.sin(a1))} Z")
        a(f'<path d="{" ".join(ps)}" fill="url(#{uid}ray)" opacity="{rop}" filter="url(#{uid}haze)"/>')

    # ---- stars
    rnd = random.Random(sum(map(ord, uid)) + 7)
    if c.get("stars"):
        n, ymax = c["stars"]
        st = []
        for _ in range(n):
            st.append(f'<circle cx="{f1(rnd.uniform(0, w))}" cy="{f1(rnd.uniform(3, ymax))}" '
                      f'r="{rnd.choice([.45, .55, .7, .9])}" opacity="{rnd.uniform(.25, .95):.2f}"/>')
        a(f'<g fill="#fff">{"".join(st)}</g>')

    # ---- cloud banks: defined once, drawn twice (base gradient + sunlit overlay)
    for k, (x0, x1, cy, puff, top, bot, litop) in enumerate(c.get("banks", [])):
        crnd = random.Random(k * 31 + len(uid) + c["seed"])
        shapes = []
        x = x0
        while x < x1:
            r = crnd.uniform(0.55, 1.0) * puff
            shapes.append(f'<ellipse cx="{f1(x)}" cy="{f1(cy - r * crnd.uniform(.15, .55))}" '
                          f'rx="{f1(r * crnd.uniform(1.5, 2.3))}" ry="{f1(r)}"/>')
            x += r * crnd.uniform(1.0, 1.7)
        x = x0 - puff
        while x < x1 + puff:  # a flatter under-layer gives the bank a level base
            r = crnd.uniform(0.35, 0.6) * puff
            shapes.append(f'<ellipse cx="{f1(x)}" cy="{f1(cy + r * .2)}" rx="{f1(r * 3)}" ry="{f1(r * .7)}"/>')
            x += r * 2.6
        D(f'<g id="{uid}c{k}">{"".join(shapes)}</g>')
        D(f'<linearGradient id="{uid}cg{k}" x1="0" y1="{f1(cy - 1.5 * puff)}" x2="0" y2="{f1(cy + .6 * puff)}" '
          f'gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{top}"/>'
          f'<stop offset="1" stop-color="{bot}"/></linearGradient>')
        a(f'<g class="drift{k % 2}" filter="url(#{uid}soft)">'
          f'<use href="#{uid}c{k}" fill="url(#{uid}cg{k})"/>'
          f'<use href="#{uid}c{k}" fill="url(#{uid}lit)" opacity="{litop}"/></g>')

    # ---- cirrus streaks
    if c.get("cirrus"):
        cs = []
        for yy, n, col, op in c["cirrus"]:
            for _ in range(n):
                cx = rnd.uniform(-0.05, 1.05) * w
                rx = rnd.uniform(0.07, 0.2) * w
                cs.append(f'<ellipse cx="{f1(cx)}" cy="{f1(yy * h + rnd.uniform(-5, 5) * h / 340)}" rx="{f1(rx)}" '
                          f'ry="{f1(rnd.uniform(.9, 2.2) * (1 if big else .6))}" fill="{col}" opacity="{op}"/>')
        a(f'<g class="drift1" filter="url(#{uid}soft)">{"".join(cs)}</g>')

    # ---- sun or moon disc
    disc = c.get("disc")
    if disc:
        col, r, halo = disc
        if halo:
            a(f'<circle cx="{sx}" cy="{sy}" r="{f1(r * 2.6)}" fill="{col}" opacity=".12"/>'
              f'<circle cx="{sx}" cy="{sy}" r="{f1(r * 1.6)}" fill="{col}" opacity=".18"/>')
        a(f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="{col}"/>')

    # ---- birds (behind the ridges)
    if c.get("birds"):
        a(f'<g class="fly">{birds(*c["birds"])}</g>')

    # ---- ridges
    ridges = []
    for i, (bf, af, rough, top, bot, rimop) in enumerate(c["layers"]):
        pts = ridge_pts(c["seed"] * 10 + i, w, bf * h, af * h, rough, c.get("peak_w", (.06, .14)))
        ridges.append(pts)
        D(f'<linearGradient id="{uid}L{i}" x1="0" y1="{f1(min(p[1] for p in pts))}" x2="0" y2="{h}" '
          f'gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="{top}"/>'
          f'<stop offset="1" stop-color="{bot}"/></linearGradient>')
        a(f'<path d="{area_d(pts, h)}" fill="url(#{uid}L{i})"/>')
        if rimop:
            a(f'<path d="{line_d(pts)}" fill="none" stroke="url(#{uid}rim)" stroke-width="{1.3 if big else .9}" '
              f'opacity="{rimop}"/>')
        # landmark sitting on this ridge
        lm = c.get("landmark")
        if lm and lm[0] == i:
            _, kind, xr, size, col, lit = lm
            xs = [p for p in pts if xr[0] <= p[0] <= xr[1]]
            px, py = min(xs, key=lambda p: p[1])
            if c.get("landmark_rim"):
                a(f'<circle cx="{f1(px)}" cy="{f1(py - size * .5)}" r="{f1(size * .9)}" fill="{c["rim"]}" opacity=".07"/>')
            if kind == "tower":
                a(ruin_tower(px, py + size * .06, size, col, lit))
            else:
                a(keep(px, py + size * .05, size, col))
        # valley mist in front of every ridge but the last
        if i < len(c["layers"]) - 1:
            base = bf * h
            a(f'<rect x="0" y="{f1(base - h * .03)}" width="{w}" height="{f1(h * .1)}" fill="url(#{uid}mist)" '
              f'opacity="{.18 + .04 * (len(c["layers"]) - i):.2f}"/>')

    # ---- extra pieces (rain, river, ...)
    a(c.get("extra", ""))

    # ---- lake
    lake = c.get("lake")
    if lake:
        lyf, wtop, wbot, refl_i, gl_col = lake
        ly = lyf * h
        D(f'<linearGradient id="{uid}water" x1="0" y1="{f1(ly)}" x2="0" y2="{h}" gradientUnits="userSpaceOnUse">'
          f'<stop offset="0" stop-color="{wtop}"/><stop offset="1" stop-color="{wbot}"/></linearGradient>')
        D(f'<clipPath id="{uid}wclip"><rect x="0" y="{f1(ly)}" width="{w}" height="{f1(h - ly)}"/></clipPath>')
        a(f'<rect x="0" y="{f1(ly)}" width="{w}" height="{f1(h - ly)}" fill="url(#{uid}water)"/>')
        rp = ridges[refl_i]
        a(f'<g clip-path="url(#{uid}wclip)"><path d="{area_d(rp, h)}" transform="translate(0 {f1(2 * ly)}) scale(1 -1)" '
          f'fill="{c["layers"][refl_i][3]}" opacity=".55"/></g>')
        gl = []
        y = ly + 2
        while y < h:
            t = (y - ly) / (h - ly)
            half = (0.6 + t * 2.2) * (14 if big else 7) * rnd.uniform(.4, 1.0)
            gl.append(f'<rect x="{f1(sx - half + rnd.uniform(-2, 2))}" y="{f1(y)}" width="{f1(half * 2)}" '
                      f'height="{1 if big else .7}" opacity="{max(.08, .75 - t * .8):.2f}"/>')
            y += (2.2 if big else 1.6) + t * 2.5
        a(f'<g class="shim" fill="{gl_col}">{"".join(gl)}</g>')
        a(f'<rect x="0" y="{f1(ly - .5)}" width="{w}" height="1" fill="{gl_col}" opacity=".35"/>')

    # ---- foreground shores with pines
    sh = c.get("shores")
    if sh:
        col, spans, py0 = sh
        trees = []
        for (xa, xb, side) in spans:
            ly = py0 * h
            pts = []
            span = xb - xa
            for x in range(int(xa), int(xb) + 2, 2):
                t = (x - xa) / span if side == "left" else (xb - x) / span
                t = max(0.0, min(1.0, t))
                y = ly - 4 + (t ** 2.4) * (h - ly + 10) + math.sin(x * .09) * 1.5
                pts.append((x, min(y, h + 2)))
            d = f"M{xa},{h} L" + " L".join(f"{x},{f1(y)}" for x, y in pts) + f" L{pts[-1][0]},{h} Z"
            a(f'<path d="{d}" fill="{col}"/>')
            x = xa + 4
            while x < xb - 4:
                t = (x - xa) / span if side == "left" else (xb - x) / span
                if t < (.6 if w > 300 else .78):  # keep the hero's quote clear of the trees
                    base = y_at(pts, x) + 2
                    s = rnd.uniform(.55, 1.0) * (c.get("pine", 15)) * (1 - t * .6)
                    trees.append(pine(x, base, s, col))
                x += rnd.uniform(.35, .8) * c.get("pine", 15)
        if trees:
            a(f'<path d="{" ".join(trees)}" fill="{col}"/>')

    a(c.get("front", ""))
    return "<defs>" + "".join(defs) + "</defs>" + f'<g clip-path="url(#{uid}clip)">' + "".join(o) + "</g>"


STYLE = ('<style>@media (prefers-reduced-motion: no-preference){'
         '.drift0{animation:d0 70s ease-in-out infinite alternate}'
         '.drift1{animation:d1 90s ease-in-out infinite alternate}'
         '.fly{animation:fly 45s linear infinite}'
         '.shim{animation:sh 4s ease-in-out infinite alternate}'
         '@keyframes d0{to{transform:translateX(-14px)}}'
         '@keyframes d1{to{transform:translateX(10px)}}'
         '@keyframes fly{to{transform:translateX(-140px)}}'
         '@keyframes sh{to{opacity:.6}}}</style>')


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'role="img" aria-label="{label}">{STYLE}{body}</svg>\n')


# ------------------------------------------------------------------ hero
def hero():
    W, H = 830, 340
    c = dict(
        seed=5, sun=(612, 196),
        sky=[(0, "#0e1330"), (.22, "#262b58"), (.38, "#5b4677"), (.48, "#a65f7c"), (.55, "#e08a70"),
             (.61, "#ffbd7e"), (.67, "#ffe0a6"), (1, "#ffe9bd")],
        glow=("#ffd395", 420, .95), sunlit=("#ffe4ad", 300), rim="#ffd9a3", rim_w=330,
        rays=("#ffe7bd", .13, [(-162, 5), (-141, 3), (-119, 6), (-97, 4), (-74, 6), (-52, 3), (-31, 5), (-14, 3)], 460),
        banks=[(470, 740, 152, 10, "#4a3a66", "#ef9f7c", .55),
               (660, 830, 120, 8, "#3b3260", "#d98c80", .4),
               (310, 480, 174, 7, "#4b3d66", "#e68f78", .5),
               (0, 190, 166, 8, "#33305a", "#b9707e", .3),
               (660, 830, 56, 7, "#25264c", "#7c5476", .2)],
        cirrus=[(.27, 4, "#e9a38a", .45), (.37, 5, "#f7bd8c", .5), (.44, 4, "#ffd7a0", .45)],
        disc=("#fff6dc", 12, True),
        birds=([(520, 128, 1.0), (535, 121, .8), (546, 131, .7), (500, 140, .6)], "#2b1f33", .75),
        layers=[(.6, .085, .6, "#c99199", "#eab69c", .75),
                (.665, .09, .8, "#9a748d", "#bf9295", .55),
                (.735, .1, 1.0, "#5f4a6b", "#7d6079", .35),
                (.8, .045, .5, "#382c48", "#493a54", 0)],
        peak_w=(.05, .11), mist="#f3c49a",
        landmark=(2, "tower", (150, 330), 30, "#5f4a6b", "#ffcf8a"),
        lake=(.855, "#e0a07e", "#2a2240", 3, "#ffdca8"),
        shores=("#120e19", [(0, 470, "left"), (700, 830, "right")], .84), pine=17,
    )
    # sit the sun half-sunk into the lowest dip of the far ridge between x 540 and 650
    far = ridge_pts(c["seed"] * 10, W, c["layers"][0][0] * H, c["layers"][0][1] * H, c["layers"][0][2], c["peak_w"])
    dx, dy = max((p for p in far if 540 <= p[0] <= 650), key=lambda p: p[1])
    c["sun"] = (dx, round(dy - 3, 1))
    body = build(W, H, c, "h")
    text = (
        f'<text x="56" y="86" font-family="{SERIF}" font-size="44" letter-spacing="3" fill="#000" opacity=".25" '
        f'transform="translate(1 2)">Akshat Dalakoti</text>'
        f'<text x="56" y="86" font-family="{SERIF}" font-size="44" letter-spacing="3" fill="#fff6ea">Akshat Dalakoti</text>'
        f'<text x="58" y="117" font-family="{SERIF}" font-size="13" letter-spacing="3.2" fill="#fff1e0" opacity=".8">'
        f'GO · STORAGE · SCHEDULING · KUBERNETES</text>'
        f'<text x="40" y="324" font-family="{SERIF}" font-size="13" font-style="italic" fill="#f3e2d0" opacity=".82">'
        f'\u201cPeople who try to outbid destiny end up on pikes.\u201d'
        f'<tspan font-style="normal" font-size="11" letter-spacing="1.6" dx="10" opacity=".85">\u2014 MOUSESACK</tspan></text>'
    )
    return svg(W, H, body + text, "Akshat Dalakoti: a lake and mountains at sunset")


# ----------------------------------------------------------------- tiles
TW, TH = 200, 160

TILES = [
    # minidb: a moonlit night; the old tower keeps one window lit (the log kept through the dark)
    dict(name="minidb", line="log first, then act", c=dict(
        seed=12, sun=(148, 40),
        sky=[(0, "#050915"), (.45, "#0f1832"), (.68, "#22305a"), (1, "#2c3c68")],
        glow=("#a9bdf0", 150, .7), sunlit=("#c9d6ff", 90), rim="#c8d6ff", rim_w=120,
        stars=(46, 85), disc=("#eef2ff", 8, False),
        banks=[(96, 200, 62, 4.5, "#121a33", "#56679a", .6)],
        cirrus=[(.5, 2, "#40507e", .5)],
        layers=[(.58, .1, .5, "#33426d", "#3b4b78", .6), (.66, .1, .7, "#222f53", "#29375e", .4),
                (.74, .06, .6, "#141d38", "#18223f", 0)],
        peak_w=(.12, .22), mist="#6d80b5",
        landmark=(1, "tower", (40, 120), 22, "#222f53", "#ffd27a"),
        lake=(.79, "#3a4a7a", "#0b1124", 2, "#dfe6ff"),
        shores=("#070b16", [(0, 120, "left"), (150, 200, "right")], .8), pine=11)),
    # tenantscaler: dawn; the sun's rays fan out evenly (a fair share each)
    dict(name="tenantscaler", line="fair shares, one pool", c=dict(
        seed=22, sun=(100, 92),
        sky=[(0, "#1f2f55"), (.3, "#5a6c9a"), (.5, "#c89fae"), (.6, "#f6c9a6"), (.66, "#ffe3bd"), (1, "#ffefd2")],
        glow=("#ffe2b5", 160, .95), sunlit=("#fff0d2", 110), rim="#ffe9c4", rim_w=120,
        rays=("#fff3dc", .3, [(-180 + i * 30, 8) for i in range(7)], 170),
        disc=("#fffaf0", 9, False),
        banks=[(0, 70, 66, 4, "#5f6f9c", "#f2c3b0", .5), (128, 200, 58, 4.5, "#56679a", "#f0bba8", .5)],
        layers=[(.6, .07, .5, "#b5aec4", "#d6c4c8", .7), (.68, .09, .7, "#8a8daf", "#a5a2bb", .5),
                (.76, .07, .6, "#555d83", "#646a8e", .25)],
        peak_w=(.14, .26), mist="#fbe3d2",
        lake=(.81, "#f0d0bc", "#3a4366", 2, "#fff4e0"),
        shores=("#1b1f36", [(0, 70, "left"), (125, 200, "right")], .82), pine=10)),
    # breaksafe: the storm breaks; a shaft of light finds the keep, still standing
    dict(name="breaksafe", line="hardened, still standing", c=dict(
        seed=32, sun=(168, 6),
        sky=[(0, "#151b24"), (.35, "#2d3a47"), (.6, "#6b7c86"), (.75, "#b9b8a6"), (1, "#cfc8b2")],
        glow=("#f3e4bd", 130, .55), sunlit=("#f7e7c0", 80), rim="#f6e3b6", rim_w=70,
        rays=("#fff1cc", .45, [(121, 13), (123, 5)], 200),
        banks=[(-10, 210, 26, 9, "#0f141b", "#3b4752", .25), (-10, 120, 52, 6, "#1a222c", "#56626b", .1)],
        cirrus=[(.42, 2, "#8d9aa1", .4)],
        layers=[(.6, .08, .5, "#77848a", "#8c9796", .3), (.68, .1, .8, "#4a5760", "#56626a", .7),
                (.77, .06, .6, "#262f38", "#2b343d", 0)],
        peak_w=(.12, .2), mist="#b9c0bc",
        landmark=(1, "keep", (100, 125), 18, "#4a5760", None),
        extra=("<g stroke=\"#9fb0bb\" stroke-width=\".6\" opacity=\".35\">"
               + "".join(f'<path d="M{x},{y} l-5,16"/>' for x, y in
                         [(8, 58), (20, 66), (31, 54), (43, 70), (12, 82), (27, 88), (38, 78), (52, 60),
                          (4, 96), (47, 92), (60, 74), (66, 90)]) + "</g>"),
        shores=("#0e1318", [(0, 200, "left")], .86), pine=10)),
    # agentware: dusk; a river winds through the valleys, one bend at a time
    dict(name="agentware", line="multi-step agents, scheduled", c=dict(
        seed=42, sun=(150, 88),
        sky=[(0, "#0c1030"), (.3, "#262b62"), (.5, "#5c4682"), (.62, "#c0708e"), (.7, "#f0a090"), (1, "#f6b39a")],
        glow=("#ffb3a0", 150, .8), sunlit=("#ffc9b0", 90), rim="#ffc3b0", rim_w=110,
        stars=(30, 55),
        banks=[(70, 200, 62, 4, "#3a3166", "#e08f98", .55)],
        cirrus=[(.3, 2, "#7d5f9a", .4)],
        layers=[(.6, .08, .5, "#a07a9c", "#c08fa4", .7), (.68, .09, .7, "#6c5684", "#7e6690", .45),
                (.77, .07, .6, "#3a3058", "#433862", 0)],
        peak_w=(.12, .22), mist="#e6a7b8",
        extra=("<g fill=\"none\" stroke=\"#ffc4b4\" stroke-linecap=\"round\" opacity=\".8\">"
               '<path d="M152,102 C146,105 128,104 130,108" stroke-width="1"/>'
               '<path d="M130,108 C132,112 156,111 154,116" stroke-width="1.6"/>'
               '<path d="M154,116 C152,121 124,121 128,126" stroke-width="2.4"/>'
               '<path d="M128,126 C132,132 170,130 172,137" stroke-width="3.4"/>'
               '<path d="M172,137 C174,142 186,144 198,150" stroke-width="4.6"/></g>'),
        shores=("#100d1e", [(0, 80, "left"), (160, 200, "right")], .86), pine=10)),
]


def tile(t, idx):
    body = build(TW, TH, t["c"], f"t{idx}")
    cap = (f'<defs><linearGradient id="t{idx}fade" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".45"/>'
           f'</linearGradient></defs>'
           f'<rect y="{TH - 52}" width="{TW}" height="52" fill="url(#t{idx}fade)"/>'
           f'<text x="14" y="{TH - 25}" font-family="{SERIF}" font-size="16" letter-spacing="1.2" '
           f'fill="#fff6ea">{t["name"]}</text>'
           f'<text x="14" y="{TH - 10}" font-family="{SERIF}" font-size="11" font-style="italic" '
           f'fill="#f3e6d8" opacity=".85">{t["line"]}</text>')
    return svg(TW, TH, body + cap, f'{t["name"]}: {t["line"]}')


def main():
    os.makedirs(OUT, exist_ok=True)
    files = {"hero.svg": hero()}
    for i, t in enumerate(TILES, 1):
        files[f'{t["name"]}.svg'] = tile(t, i)
    for name, s in files.items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
        print(f"{name}: {len(s.encode()) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
