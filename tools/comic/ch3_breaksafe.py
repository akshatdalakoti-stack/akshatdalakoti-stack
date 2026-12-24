"""
Chapter 3 of the comic, breaksafe: "HARDENED".

Draws three panels into assets/comic/:
  07-hard-friday.svg  friday 17:58, he types the last line of a hardened pod spec, very pleased
  08-hard-crash.svg   the pod cube cracks in half: CrashLoopBackOff, read-only file system
  09-hard-replay.svg  a tape reel replays the same traffic into "before" and "after";
                      the one line that differs (/var/cache) gets a fix, and he points at it

Uses the shared kit (tools/comic/kit.py) so the look matches chapter 1.
Run from the repo root:
    python -I tools/comic/ch3_breaksafe.py
"""
import math
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))   # -I leaves the script folder off the path
import kit  # noqa: E402

num = kit.num
INK, PAPER, WHITE, RED = kit.INK, kit.PAPER, kit.WHITE, kit.RED


# --------------------------------------------------------------------------
# Small shapes only this chapter needs
# --------------------------------------------------------------------------
def wall_clock(cx, cy, r, hour, minute):
    """Round wall clock with 12 ticks; the hands show hour:minute."""
    out = [f'<circle cx="{num(cx)}" cy="{num(cy)}" r="{num(r)}" fill="{WHITE}" stroke="{INK}" stroke-width="3"/>']
    for i in range(12):
        a = math.radians(i * 30)
        r1 = r * (0.68 if i % 3 == 0 else 0.78)
        r2 = r * 0.88
        out.append(kit.line(cx + r1 * math.sin(a), cy - r1 * math.cos(a),
                            cx + r2 * math.sin(a), cy - r2 * math.cos(a), 2.4 if i % 3 == 0 else 1.5))
    ha = math.radians((hour % 12 + minute / 60) * 30)
    ma = math.radians(minute * 6)
    out.append(kit.line(cx, cy, cx + r * 0.48 * math.sin(ha), cy - r * 0.48 * math.cos(ha), 3.6))
    out.append(kit.line(cx, cy, cx + r * 0.74 * math.sin(ma), cy - r * 0.74 * math.cos(ma), 2.4))
    out.append(f'<circle cx="{num(cx)}" cy="{num(cy)}" r="2.6" fill="{INK}"/>')
    return "".join(out)


def sparkle(x, y, s=9):
    """A four-point twinkle, the comic sign for 'shiny and new'."""
    d = (f"M{num(x)},{num(y - s)} Q{num(x)},{num(y)} {num(x + s * 0.8)},{num(y)} "
         f"Q{num(x)},{num(y)} {num(x)},{num(y + s)} Q{num(x)},{num(y)} {num(x - s * 0.8)},{num(y)} "
         f"Q{num(x)},{num(y)} {num(x)},{num(y - s)} Z")
    return f'<path d="{d}" fill="{INK}"/>'


def keyboard(x, y, w=58, h=7):
    """Keyboard seen from the side on the desk: a slab with a row of key bumps."""
    keys = "".join(f'<rect x="{num(x + 5 + i * 9)}" y="{num(y - 3)}" width="6" height="3" fill="{INK}"/>'
                   for i in range(int((w - 8) // 9)))
    return (keys + f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="2" '
            f'fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>')


def poly(points, fill=WHITE, stroke=INK, sw=2.5):
    """Closed polygon with mitred ink corners."""
    return (f'<polygon points="{kit.pts(points)}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linejoin="round"/>')


def toned_poly(points, kind, sw=2.5):
    """Polygon filled white, then screentone over it, then the ink outline."""
    return (poly(points, WHITE, "none", 0)
            + f'<polygon points="{kit.pts(points)}" fill="{kit.tone(kind)}"/>'
            + poly(points, "none", INK, sw))


def shard(cx, cy, s, rot, fill=WHITE):
    """A small flying fragment: an uneven four-sided chip centred on (cx, cy)."""
    a = math.radians(rot)
    base = [(-s * 0.3, -s), (s * 0.9, -s * 0.2), (s * 0.4, s * 0.7), (-s * 0.85, s * 0.35)]
    p = [(cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)) for x, y in base]
    return poly(p, fill, INK, 1.8)


def figure_point_low(x, y, s=1, face="smile"):
    """The protagonist pointing down and to the left (at something on a table or a screen).

    Same head, hair and stick body as kit.figure_stand; only the pointing arm
    is lower than the kit's 'point' pose. Anchor (x, y) is the hip; feet land
    at y + 74*s. Fingertip: (x - 94*s, y - 30*s).
    """
    body = (kit._head(-6, -104, face)
            + kit._limbs("M-5,-81 L0,0 M0,0 L-22,74 M0,0 L26,74 "
                         "M-4,-62 L-46,-48 L-84,-34 l-10,4 "      # pointing arm, finger at (-94,-30)
                         "M-3,-58 L20,-36 L2,-12"))               # other hand on the hip
    return f'<g transform="translate({num(x)} {num(y)}) scale({num(s)})">{body}</g>'


# --------------------------------------------------------------------------
# Panel 7: friday, 17:58
# --------------------------------------------------------------------------
YAML = [   # (indent in characters, text, colour, weight)
    (0, "# deploy/api.yaml", kit.GREY, None),
    (0, "securityContext:", INK, None),
    (2, "runAsNonRoot: true", INK, None),
    (2, "readOnlyRootFilesystem: true", RED, 700),
]


def yaml_screen(sx, sy, sw, sh, size=14):
    """The editor on the monitor: the hardened securityContext, last line in red, cursor below."""
    out = []
    x0 = sx + 12
    ch = size * 0.6
    for i, (indent, text, colour, weight) in enumerate(YAML):
        y = sy + 22 + i * 21
        out.append(kit.mono_text(x0 + indent * ch, y, text, size if i else 12.5, fill=colour, weight=weight))
    cy = sy + 22 + len(YAML) * 21
    cursor = (f'<rect x="{num(x0 + 2 * ch)}" y="{num(cy - size * 0.82)}" width="{num(size * 0.56)}" '
              f'height="{num(size)}" fill="{INK}"/>')
    out.append(kit.animated("a-blink", cursor))
    return "".join(out)


def hard_friday():
    """Panel 7: seated at the keyboard, proud of a locked-down pod spec."""
    mon = (214, 40, 300, 140)
    screen = kit.monitor_screen(*mon)
    hip = (622, 226)
    kx, ky = kit.hand_pos(*hip, pose="type")             # keyboard top under the hands
    body = (
        kit.tone_rect(0, 0, 830, 300, "L")
        + kit.glow(364, 112, 250, 150)                     # light off the screen
        + kit.tone_rect(0, 272, 830, 30, "M")              # floor
        + kit.line(0, 272, 830, 272, 2)
        + wall_clock(96, 118, 30, 17, 58)
        + kit.desk(-10, 196, 594, 14)
        + f'<rect x="548" y="210" width="10" height="62" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
        + kit.monitor(*mon, content=yaml_screen(*screen))
        + kit.mug(150, 162, steam=False)
        + keyboard(kx - 42, ky - 1)
        + kit.figure_stand(*hip, pose="type", face="proud")
        + sparkle(526, 36, 10) + sparkle(542, 60, 6) + sparkle(202, 30, 7)
        + kit.sfx("tak!", 524, 174, 20, -10, fill=PAPER, sw=5)
        + kit.bubble(724, 80, ["hardened.", "secure. done."], tail_to=(636, 118), rx=78, ry=36)
    )
    top = (kit.caption(22, 22, "friday, 17:58.", size=15)
           + kit.chapter_tag("CH.3 \u00b7 HARDENED"))
    return kit.panel(
        "p07-hard-friday",
        "Chapter 3, Hardened: friday, 17:58",
        "Comic panel. Chapter 3, Hardened. Friday, 17:58 by the wall clock. The spiky-haired developer "
        "sits at his keyboard, chin up and grinning. His monitor shows a Kubernetes pod spec: "
        "securityContext, runAsNonRoot: true, and in red, readOnlyRootFilesystem: true. "
        "The keyboard goes tak! He says: hardened. secure. done.",
        body, top=top, css=kit.ANIM_BLINK)


# --------------------------------------------------------------------------
# Panel 8: the pod cracks
# --------------------------------------------------------------------------
CUBE = dict(x0=270, y0=82, a=96, dx=38, dy=-26)
# the crack: from the back edge of the top face, down the front face to the bottom edge
CRACK = [(358, 56), (350, 63), (355, 71), (342, 82), (350, 98), (336, 114),
         (348, 132), (337, 148), (345, 164), (339, 178)]


def pod_cube(face=True):
    """The pod as a box: white front, light-tone top, dark-tone side, 'pod' and a dead face on the front."""
    x0, y0, a, dx, dy = CUBE["x0"], CUBE["y0"], CUBE["a"], CUBE["dx"], CUBE["dy"]
    front = [(x0, y0), (x0 + a, y0), (x0 + a, y0 + a), (x0, y0 + a)]
    top = [(x0, y0), (x0 + a, y0), (x0 + a + dx, y0 + dy), (x0 + dx, y0 + dy)]
    side = [(x0 + a, y0), (x0 + a + dx, y0 + dy), (x0 + a + dx, y0 + a + dy), (x0 + a, y0 + a)]
    out = toned_poly(top, "L", 3) + toned_poly(side, "M", 3) + poly(front, WHITE, INK, 3)
    if face:
        for ex in (288, 314):                                   # x_x eyes
            out += kit.ink_path(f"M{ex - 5},{y0 + 19} l10,10 M{ex + 5},{y0 + 19} l-10,10", 2.6)
        out += kit.ink_path(f"M292,{y0 + 46} q4,-3 8,0 q4,3 8,0", 2.2)
        out += kit.hand_text(303, y0 + 82, "pod", 28, anchor="middle", weight=700)
    return out


def crack_defs():
    """Two clip regions, one each side of the crack."""
    left = [(-10, -10), (CRACK[0][0], -10)] + CRACK + [(CRACK[-1][0], 310), (-10, 310)]
    right = [(CRACK[0][0], -10), (840, -10), (840, 310), (CRACK[-1][0], 310)] + CRACK[::-1]
    return (f'<clipPath id="half-l"><polygon points="{kit.pts(left)}"/></clipPath>'
            f'<clipPath id="half-r"><polygon points="{kit.pts(right)}"/></clipPath>')


def broken_pod():
    """The cube drawn twice, each copy clipped to one side of the crack and pushed apart."""
    edge = f'<polyline points="{kit.pts(CRACK)}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="miter"/>'
    cube = pod_cube()
    left = (f'<g transform="translate(-12 6) rotate(-6 300 178)">'
            f'<g clip-path="url(#half-l)">{cube}</g>{edge}</g>')
    right = (f'<g transform="translate(16 -6) rotate(8 380 178)">'
             f'<g clip-path="url(#half-r)">{cube}</g>{edge}</g>')
    return left + right


SHARDS = [(352, 34, 8, 20, WHITE), (380, 20, 5, -30, INK), (324, 26, 6, 50, WHITE),
          (400, 40, 4, 10, INK), (342, 12, 4, 80, INK), (364, 52, 3.5, 0, INK),
          (358, 206, 7, 15, WHITE), (334, 214, 4, -20, INK), (378, 196, 5, 40, INK)]

CRASH_LINES = [
    ([("pod/api-7d4f9 0/1 ", kit.TERM_FG), ("CrashLoopBackOff", kit.TERM_RED)], kit.TERM_FG, 15, 700),
    ("open /var/cache: read-only file system", kit.TERM_PINK, 12.5),
]


def hard_crash():
    """Panel 8: the hardened pod cracks in two."""
    term = kit.terminal(30, 200, 366, 80, CRASH_LINES, title="kubectl get pods -w", rot=-2,
                        cursor=False, shadow=6)
    # let the crash-loop line flicker (wrap just that <text> in the animation group)
    i = term.index("<text", term.index("kubectl get pods -w") + 10)
    j = term.index("</text>", i) + len("</text>")
    term = term[:i] + kit.animated("a-flicker", term[i:j]) + term[j:]
    body = (
        kit.speed_burst(337, 118, (250, 120), r_out=700, n=150, seed=7)
        + kit.burst_star(337, 118, 236, 112, spikes=14, seed=12)
        + "".join(kit.line(*seg, 2.2) for seg in [(250, 70, 222, 62), (246, 120, 214, 122),
                                                  (252, 168, 226, 178), (440, 60, 468, 48),
                                                  (446, 112, 478, 110), (440, 160, 466, 172)])
        + '<g transform="translate(337 114) scale(1.1) translate(-337 -118)">'   # a touch bigger
        + broken_pod()
        + "".join(shard(*s) for s in SHARDS)
        + "</g>"
        + term
        + kit.sfx("KRASH", 498, 128, 66, -8, stroke=WHITE, sw=10)
    )
    top = kit.caption(806, 248, "it was safe. it was also dead.", size=14, align="right")
    return kit.panel(
        "p08-hard-crash",
        "Chapter 3: it was safe, it was also dead",
        "Comic panel. Inside an explosion of speed lines, a box labelled pod, with x-ed out eyes, "
        "cracks in two and shards fly off. Sound effect: KRASH. A terminal underneath shows "
        "pod/api-7d4f9 0 of 1 ready, CrashLoopBackOff in red, and the error: open /var/cache: "
        "read-only file system. Caption: it was safe. it was also dead.",
        body, top=top, extra_defs=crack_defs(), css=kit.ANIM_FLICKER, bg=WHITE)


# --------------------------------------------------------------------------
# Panel 9: replay it
# --------------------------------------------------------------------------
ANIM_SPIN = ("@keyframes spin{to{transform:rotate(360deg)}}"
             ".a-spin{transform-box:fill-box;transform-origin:center;animation:spin 9s linear infinite}")


def reel(cx, cy, r, cls=""):
    """A tape reel: dark wound tape under a paper flange with five round windows, small hub.

    The group is drawn about (0, 0) inside a translate, so cls can spin it.
    """
    holes = "".join(
        f'<circle cx="{num(r * 0.56 * math.cos(math.radians(k * 72 - 90)))}" '
        f'cy="{num(r * 0.56 * math.sin(math.radians(k * 72 - 90)))}" r="{num(r * 0.19)}" '
        f'fill="{kit.tone("D")}" stroke="{INK}" stroke-width="2"/>'
        for k in range(5))
    spokes = (f'<circle r="{num(r)}" fill="{PAPER}" stroke="{INK}" stroke-width="3.2"/>'
              f'<circle r="{num(r * 0.86)}" fill="none" stroke="{INK}" stroke-width="1.3"/>'
              + holes
              + f'<circle r="{num(r * 0.2)}" fill="{WHITE}" stroke="{INK}" stroke-width="2.4"/>'
              f'<rect x="{num(-r * 0.05)}" y="{num(-r * 0.2)}" width="{num(r * 0.1)}" height="{num(r * 0.12)}" fill="{INK}"/>'
              f'<circle r="{num(r * 0.06)}" fill="{INK}"/>')
    inner = kit.animated(cls, spokes) if cls else spokes
    return f'<g transform="translate({num(cx)} {num(cy)})">{inner}</g>'


ROWS = [("GET /cart", "200"), ("POST /checkout", "200"), ("write /var/cache", "ok")]


def window_rows(x, y, rows, bad_last=False):
    """Two columns of request -> result inside a terminal; optionally the last row in red."""
    out = []
    for i, (req, res) in enumerate(rows):
        by = y + 46 + i * 18
        bad = bad_last and i == len(rows) - 1
        colour = kit.TERM_RED if bad else (kit.TERM_FG if i == len(rows) - 1 else kit.TERM_DIM)
        out.append(kit.mono_text(x + 16, by, req, 12.5, fill=colour, weight=700 if bad else None))
        out.append(kit.mono_text(x + 170, by, res, 12.5, fill=colour, weight=700 if bad else None))
    return "".join(out)


def window_title(x, y, w, text):
    """Bold, bright title for a terminal's title bar.

    kit.terminal's own title is small and dim, which suits a path; here the
    titles "before" and "after" carry the panel, so they need to be read first.
    """
    return kit.mono_text(x + w / 2, y + 17, text, 13, anchor="middle", fill=kit.TERM_FG, weight=700)


def patch_note(x, y, w, h, text, rot=-3, size=13):
    """A white patch slip with a strip of tape, mono text: the fix being applied."""
    cx, cy = x + w / 2, y + h / 2
    return (f'<g transform="rotate({num(rot)} {num(cx)} {num(cy)})">'
            f'<rect x="{num(x + 3)}" y="{num(y + 4)}" width="{num(w)}" height="{num(h)}" fill="{INK}"/>'
            f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{WHITE}" '
            f'stroke="{INK}" stroke-width="2"/>'
            f'<rect x="{num(cx - 20)}" y="{num(y - 7)}" width="40" height="13" fill="{PAPER}" '
            f'fill-opacity="0.85" stroke="{INK}" stroke-width="1" transform="rotate(5 {num(cx)} {num(y)})"/>'
            + kit.mono_text(x + 14, cy + size * 0.36, text, size, weight=700)
            + "</g>")


def hard_replay():
    """Panel 9: same traffic into before and after; fix the one line that differs."""
    bx, by_before, by_after, bw, bh = 250, 20, 134, 236, 100
    after_bad_y = by_after + 46 + 2 * 18                     # baseline of the red row
    hip = (772, 204)
    body = (
        kit.tone_rect(0, 0, 830, 300, "L")
        + kit.tone_rect(0, 262, 830, 40, "M")              # floor
        + kit.line(0, 262, 830, 262, 2)
        # the reel, its tape, and the same traffic forking into both windows
        + f'<path d="M100,168 L176,168" stroke="{INK}" stroke-width="7"/>'
        + reel(96, 118, 52, cls="a-spin")
        + kit.line(96, 170, 96, 186, 1.6)
        + f'<rect x="56" y="186" width="80" height="30" fill="{PAPER}" stroke="{INK}" stroke-width="2.2" '
        f'transform="rotate(-4 96 201)"/>'
        + kit.hand_text(96, 207, "replay", 17, anchor="middle", rot=-4)
        + kit.ink_path("M176,168 Q194,168 198,150", 3)
        + kit.arrow(198, 150, 240, 74, sw=3)
        + kit.arrow(198, 150, 240, 184, sw=3)
        # the same two requests ride each branch
        + "".join(f'<rect x="{num(px - 4.5)}" y="{num(py - 3.5)}" width="9" height="7" rx="1" fill="{INK}" '
                  f'stroke="{PAPER}" stroke-width="1.2" transform="rotate({rot} {num(px)} {num(py)})"/>'
                  for px, py, rot in [(210, 129, -61), (224, 104, -61), (210, 166, 69), (224, 170, 69)])
        # the two windows
        + kit.terminal(bx, by_before, bw, bh, [], cursor=False, shadow=5)
        + window_title(bx, by_before, bw, "before")
        + window_rows(bx, by_before, ROWS)
        + kit.terminal(bx, by_after, bw, bh, [], cursor=False, shadow=5)
        + window_title(bx, by_after, bw, "after")
        + window_rows(bx, by_after, ROWS[:2] + [("write /var/cache", "EROFS")], bad_last=True)
        # red marker box round the row that differs
        + kit.ink_path(f"M{bx + 8},{after_bad_y - 15} L{bx + bw - 8},{after_bad_y - 17} "
                       f"L{bx + bw - 6},{after_bad_y + 6} L{bx + 6},{after_bad_y + 7} Z", 2.4, RED)
        # the fix
        + kit.arrow(bx + bw + 4, after_bad_y - 4, 512, after_bad_y - 6, sw=2.4)
        + patch_note(520, after_bad_y - 26, 198, 34, "+ emptyDir: /var/cache")
        + figure_point_low(*hip)
        + kit.emphasis(800, 98, 0.8)
        + kit.bubble(642, 66, ["safe.", "and alive."], tail_to=(740, 104))
    )
    top = kit.caption(22, 250, "replay the same traffic into both. fix what differs.", size=13.5,
                      accent="\u2192 breaksafe")
    return kit.panel(
        "p09-hard-replay",
        "Chapter 3: replay the same traffic, fix what differs",
        "Comic panel. A tape reel labelled replay feeds the same requests into two terminal windows, "
        "before and after. Both answer GET /cart 200 and POST /checkout 200. Before, write /var/cache "
        "is ok; after, it fails with EROFS, boxed in red. A patch reads: plus emptyDir: /var/cache. "
        "The developer points at it and says: safe. and alive. "
        "Caption: replay the same traffic into both. fix what differs, "
        "leading to breaksafe.",
        body, top=top, css=ANIM_SPIN)


if __name__ == "__main__":
    kit.save("07-hard-friday.svg", hard_friday())
    kit.save("08-hard-crash.svg", hard_crash())
    kit.save("09-hard-replay.svg", hard_replay())
