"""
Title page and epilogue of the comic: the two panels around the three chapters.

Draws two panels into assets/comic/:
  00-title.svg     "AKSHAT DALAKOTI" in big Impact lettering inside a speed-line
                   burst; the protagonist sits on the T, reading; VOL. 1 stamp
  10-epilogue.svg  a callback to panel 1: 02:14 the next night, the same desk and
                   window, a short list of what is next on the monitor and a
                   sticky note on its edge; "to be continued..."

Run from the repo root:
    python -I tools/comic/titles.py
"""
import math
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))   # -I leaves the script folder off the path
import kit  # noqa: E402

# --------------------------------------------------------------------------
# Title lettering
# --------------------------------------------------------------------------
CAP_HEIGHT = 0.79        # Impact capital height, in em (1619 / 2048 units)

# Natural Impact advance widths in em, measured in Chrome (84px text, divided
# by 84). Each word is drawn as its own run so the gap between them can be
# wider than Impact's thin space, which the T's shadow nearly filled.
WORDS = (("AKSHAT", 3.014), ("DALAKOTI", 3.787))
T_IN_DALAKOTI = (3.038, 3.380)  # left and right edge of its T, from the D


def rotate_point(x, y, cx, cy, deg):
    """Rotate (x, y) about (cx, cy) by deg degrees, the way SVG rotate() does."""
    a = math.radians(deg)
    dx, dy = x - cx, y - cy
    return cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)


class NameLayout:
    """Where the two words of the name go.

    cx, base  centre and baseline of the whole name
    size      font size
    stretch   how much wider than natural Impact the letters are drawn
    gap       space between the words
    rot       slight tilt in degrees, about the middle of the capitals
    """

    def __init__(self, cx, base, size, stretch, gap, rot):
        self.base, self.size, self.rot = base, size, rot
        self.widths = [em * size * stretch for _, em in WORDS]
        total = sum(self.widths) + gap
        self.starts = [cx - total / 2, cx - total / 2 + self.widths[0] + gap]
        self.stretch = stretch
        self.pivot = (cx, base - size * CAP_HEIGHT / 2)

    def svg(self, depth=6):
        """Black letters, a paper outline and a halftone extrusion down and right, tilted.

        Returns (defs, art): `defs` goes into the panel's <defs>.
        The extrusion's shape is the words stamped `depth` times, one step
        further each time, used as a mask over one even patch of dark
        screentone. (Solid ink here, cut off from the black letters by the paper
        outline, read as an apostrophe after each T; stamping the tone itself
        shifted the dots on every copy and came out streaky.)
        textLength pins each word's width, so a fallback font (Arial Black, or a
        plain sans on machines without Impact) cannot run past the frame.
        """
        side, front = [], []
        for (word, _), x, w in zip(WORDS, self.starts, self.widths):
            common = (f'x="{kit.num(x)}" y="{kit.num(self.base)}" font-family="{kit.SFX_FONT}" '
                      f'font-size="{self.size}" textLength="{kit.num(w)}" lengthAdjust="spacingAndGlyphs"')
            side.append(f'<text {common}>{word}</text>')
            front.append(f'<text {common} fill="{kit.INK}" stroke="{kit.PAPER}" stroke-width="9" '
                         f'stroke-linejoin="round" paint-order="stroke">{word}</text>')
        steps = "".join(f'<g transform="translate({kit.num(i)} {kit.num(i * 7 / 6)})">{"".join(side)}</g>'
                        for i in range(1, depth + 1))
        defs = (f'<mask id="name-side" maskUnits="userSpaceOnUse" x="0" y="0" width="{kit.W}" height="{kit.H}">'
                f'<g fill="#fff" stroke="#fff" stroke-width="10" stroke-linejoin="round">{steps}</g></mask>')
        px, py = self.pivot
        art = (f'<g transform="rotate({kit.num(self.rot)} {kit.num(px)} {kit.num(py)})">'
               f'<rect width="{kit.W}" height="{kit.H}" fill="{kit.tone("D")}" mask="url(#name-side)"/>'
               f'{"".join(front)}</g>')
        return defs, art

    def seat_on_t(self):
        """Middle of the top bar of the T in DALAKOTI, after the tilt."""
        left, right = T_IN_DALAKOTI
        tx = self.starts[1] + (left + right) / 2 * self.size * self.stretch
        ty = self.base - self.size * CAP_HEIGHT
        return rotate_point(tx, ty, self.pivot[0], self.pivot[1], self.rot)


def speed_burst_around(cx, cy, r_in, hole, r_out=760, n=170, seed=11, jitter=0.16):
    """kit.speed_burst, except the lines also stop short of a circle `hole` = (hx, hy, r).

    A line whose path crosses the circle ends where it first meets it, so the
    lines point at whatever sits in the circle (the reader) instead of cutting
    through it. Same random sequence, so the same marks, as kit.speed_burst.
    """
    rng = kit.random.Random(seed)
    rx, ry = r_in
    hx, hy, hr = hole
    parts = []
    for i in range(n):
        a = (i + rng.uniform(-0.35, 0.35)) * 2 * math.pi / n
        half = math.radians(rng.uniform(0.3, 0.9))
        k = rng.uniform(1 - jitter, 1 + jitter * 0.25)
        p1 = (cx + r_out * math.cos(a - half), cy + r_out * math.sin(a - half))
        p2 = (cx + r_out * math.cos(a + half), cy + r_out * math.sin(a + half))
        tip = (cx + rx * k * math.cos(a), cy + ry * k * math.sin(a))
        # walk from the middle of the wide end towards the tip; stop at the hole
        bx, by = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        dx, dy = tip[0] - bx, tip[1] - by
        fx, fy = bx - hx, by - hy
        qa = dx * dx + dy * dy
        qb = 2 * (fx * dx + fy * dy)
        qc = fx * fx + fy * fy - hr * hr
        disc = qb * qb - 4 * qa * qc
        if disc > 0:
            t = (-qb - math.sqrt(disc)) / (2 * qa)
            if 0 < t < 1:
                tip = (bx + t * dx, by + t * dy)
        parts.append(f"M{kit.num(p1[0])},{kit.num(p1[1])} L{kit.num(p2[0])},{kit.num(p2[1])} "
                     f"L{kit.num(tip[0])},{kit.num(tip[1])} Z")
    return f'<path d="{" ".join(parts)}" fill="{kit.INK}"/>'


def stamp_on_paper(x, y, text, size, rot):
    """kit.stamp with a paper card behind it, so it stays readable over speed lines."""
    w = len(text) * size * 0.62 + 18 + 8
    h = size + 12 + 8
    card = (f'<rect x="{kit.num(x - w / 2)}" y="{kit.num(y - h / 2)}" width="{kit.num(w)}" '
            f'height="{kit.num(h)}" fill="{kit.PAPER}" '
            f'transform="rotate({kit.num(rot)} {kit.num(x)} {kit.num(y)})"/>')
    return card + kit.stamp(x, y, text, size=size, rot=rot)


def title():
    """Panel 0: the title page."""
    name = NameLayout(cx=415, base=214, size=86, stretch=1.15, gap=30, rot=-3)
    name_defs, name_art = name.svg()
    sx, sy = name.seat_on_t()
    s = 0.6
    body = (
        kit.animated("a-flicker", speed_burst_around(name.pivot[0], name.pivot[1], (372, 66),
                                                     hole=(sx, sy - 72 * s, 104 * s)))
        + name_art
        + kit.figure_stand(sx, sy + 1, s=s, pose="read_sit")
    )
    top = (kit.caption(22, 22, "builds things, then takes them apart to see why they worked.", size=14)
           + stamp_on_paper(120, 98, "VOL. 1", 17, -7)
           + kit.caption(808, 248, "a story in three crashes", size=13, align="right"))
    return kit.panel(
        "p00-title",
        "Akshat Dalakoti: a story in three crashes, volume 1",
        "Comic title page, volume 1. The name AKSHAT DALAKOTI is hand-lettered in big black capitals "
        "that burst out of black speed lines. The spiky-haired stick figure from the story sits on top "
        "of the T, legs dangling over the letters, reading a book. Caption: builds things, then takes "
        "them apart to see why they worked. A red stamp says VOL. 1. A small caption says: a story in "
        "three crashes.",
        body, top=top, extra_defs=name_defs, css=kit.ANIM_FLICKER)


# --------------------------------------------------------------------------
# Epilogue
# --------------------------------------------------------------------------
def next_list(x, y, w, h):
    """What is on the monitor: a short list of the next projects, the first one in red.

    (x, y, w, h) is the screen rectangle from kit.monitor_screen().
    """
    left = x + 108
    return (kit.mono_text(left, y + 25, "$ ls ~/next", 12, fill=kit.GREY)
            + kit.mono_text(left, y + 50, "> mini-redis", 15, fill=kit.RED, weight=700)
            + kit.mono_text(left + 18, y + 72, "agentware", 15)
            + kit.mono_text(left + 18, y + 94, "smartchunk", 15))


def to_be_continued(x, y, size=21, rot=-3):
    """Hand-lettered "to be continued..." on a small tilted paper card centred on (x, y)."""
    text = "to be continued..."
    w = kit.hand_width(text, size) * 0.82 + 30      # Segoe Print runs a little narrower than hand_width
    h = size + 18
    rect = f'x="{kit.num(x - w / 2)}" y="{kit.num(y - h / 2)}" width="{kit.num(w)}" height="{kit.num(h)}"'
    return (f'<g transform="rotate({kit.num(rot)} {kit.num(x)} {kit.num(y)})">'
            f'<rect {rect} fill="{kit.INK}" transform="translate(3 4)"/>'
            f'<rect {rect} fill="{kit.PAPER}" stroke="{kit.INK}" stroke-width="2"/>'
            + kit.hand_text(x, y + size * 0.35, text, size, anchor="middle")
            + "</g>")


def epilogue():
    """Panel 10: the next night, at the same desk."""
    mx, my, mw, mh = 392, 52, 300, 146
    screen = kit.monitor_screen(mx, my, mw, mh)
    body = (
        kit.tone_rect(0, 0, 830, 300, "M")
        + kit.window_moon(44, 78, 170, 150)
        + kit.glow(542, 128, 300, 178)                    # light from the monitor
        + kit.tone_rect(0, 226, 830, 80, "D")             # floor in shadow
        + kit.desk(250, mh + my + 16, 600, 14)
        + kit.monitor(mx, my, mw, mh, content=next_list(*screen))
        + kit.sticky_note(648, 40, 152, 96, ["People who try to", "outbid destiny", "end up on pikes."],
                          rot=4, size=13, sub="\u2014 Mousesack")
        + kit.mug(270, mh + my + 16 - 34, steam_class="a-steam")
        + kit.figure_desk_back(452, 182)
    )
    top = kit.caption(22, 22, "02:14. the next night.") + to_be_continued(700, 258)
    return kit.panel(
        "p10-epilogue",
        "Epilogue: 02:14, the next night",
        "Comic panel, epilogue. 02:14, the next night. Seen from behind, the same spiky-haired developer "
        "sits at his desk by the dark window with the crescent moon, a coffee steaming beside him. His "
        "monitor lists what is next: mini-redis, in red, then agentware and smartchunk. A sticky note on "
        "the edge of the monitor reads: People who try to outbid destiny end up on pikes. Signed, "
        "Mousesack. Hand-lettered in the corner: to be continued...",
        body, top=top, css=kit.ANIM_STEAM)


if __name__ == "__main__":
    kit.save("00-title.svg", title())
    kit.save("10-epilogue.svg", epilogue())
