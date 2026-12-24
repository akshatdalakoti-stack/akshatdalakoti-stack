"""
Shared drawing kit for the comic-strip README ("a story in three crashes").

Every function returns a piece of SVG as a plain string, so a panel script is
just string building:

    body = kit.window_moon(44, 78, 170, 150) + kit.bubble(336, 92, "...not again.", tail_to=(452, 150))
    kit.save("01-torn-night.svg", kit.panel("p01", "title", "aria text", body))

The look comes from the approved mockup and is baked in here so every panel
matches:

  * black ink #141414 on warm paper #f2eee3; speech bubbles are white #fff
  * screentones are halftone dots on a 45-degree grid: light, medium, dark
  * each panel is 830x300 with a 3.5px border inset 8px from the edge
  * captions sit in a mono box, speech is hand-lettered, sound effects are Impact
  * red #ff2d46 is the only accent colour: spend it on one key thing per panel

Coordinates are SVG user units inside the 830x300 panel. People and creatures
are drawn around an anchor point and take a scale `s`; each docstring says
where its anchor is. No external fonts, images or scripts are used, because
GitHub shows each panel through an <img> tag.
"""
import math
import random
import xml.etree.ElementTree as ET
from pathlib import Path

# --------------------------------------------------------------------------
# Palette and type
# --------------------------------------------------------------------------
INK = "#141414"
PAPER = "#f2eee3"
WHITE = "#fff"
RED = "#ff2d46"          # the only accent colour
GREY = "#555"            # quiet asides in handwriting
MULLION = "#cfcabd"      # window bars
SCREEN = "#fbf9f3"       # a lit monitor face

TERM_BG = "#05060f"      # terminal window colours
TERM_FG = "#e8ecff"
TERM_DIM = "#8a90ad"
TERM_RED = RED
TERM_PINK = "#ff6b7d"
TERM_CHROME = "#6b7090"  # title-bar dots and title text
TERM_RULE = "#2a2d3d"    # line under the title bar

MONO = "Consolas,'SFMono-Regular',Menlo,monospace"
HAND = "'Segoe Print','Bradley Hand','Comic Neue',cursive"
SFX_FONT = "Impact,'Arial Black',sans-serif"

W, H = 830, 300
FRAME = (8, 8, 814, 284)     # x, y, w, h of the panel border
MONO_EM = 0.6                # width of one mono character, in em (Menlo is widest)
HAND_EM = 0.58               # average width of a hand-lettered character, in em

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "assets" / "comic"
MAX_BYTES = 60 * 1024

# Ready-made animations. Pass one as panel(css=...) and put the class on a
# <g> that has NO transform attribute of its own (a CSS transform replaces it).
# Use at most one per panel; the still frame must already be complete.
ANIM_BLINK = ("@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
              ".a-blink{animation:blink 1.1s steps(1,end) infinite}")
ANIM_STEAM = ("@keyframes steam{0%{transform:translateY(0);opacity:.95}"
              "70%{opacity:.6}100%{transform:translateY(-5px);opacity:0}}"
              ".a-steam{animation:steam 2.6s ease-out infinite}")
ANIM_BOB = ("@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
            ".a-bob{animation:bob 1.6s ease-in-out infinite}")
ANIM_FLICKER = ("@keyframes flicker{0%,90%,94%,100%{opacity:1}92%{opacity:.55}96%{opacity:.75}}"
                ".a-flicker{animation:flicker 3.2s linear infinite}")


# --------------------------------------------------------------------------
# Escaping and number formatting
# --------------------------------------------------------------------------
def esc(text):
    """Escape text for use inside SVG text or an attribute.

    Non-ASCII characters become numeric references (e.g. a middle dot becomes
    &#183;) so the files stay plain ASCII and survive any editor.
    """
    out = (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
           .replace('"', "&quot;").replace("'", "&#39;"))
    return "".join(ch if ord(ch) < 128 else f"&#{ord(ch)};" for ch in out)


def num(v):
    """Format a coordinate with at most one decimal and no trailing zeros."""
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pts(points):
    """Turn [(x, y), ...] into an SVG points string."""
    return " ".join(f"{num(x)},{num(y)}" for x, y in points)


def mono_width(text, size):
    """Width a mono string can take, using the widest common mono font."""
    return len(text) * size * MONO_EM


def hand_width(text, size):
    """Rough width of hand-lettered text."""
    return len(text) * size * HAND_EM


# --------------------------------------------------------------------------
# The panel itself
# --------------------------------------------------------------------------
def tone_defs():
    """Pattern defs for the three screentones: toneL, toneM, toneD."""
    tones = {"L": (7, 1.0), "M": (5, 1.25), "D": (4, 1.45)}   # cell size, dot radius
    out = []
    for kind, (cell, r) in tones.items():
        c = num(cell / 2)
        out.append(f'<pattern id="tone{kind}" width="{cell}" height="{cell}" '
                   f'patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                   f'<circle cx="{c}" cy="{c}" r="{r}" fill="{INK}"/></pattern>')
    return "".join(out)


GLOW_DEF = ('<radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">'
            f'<stop offset="0" stop-color="{PAPER}" stop-opacity="1"/>'
            f'<stop offset="0.45" stop-color="{PAPER}" stop-opacity="0.92"/>'
            f'<stop offset="1" stop-color="{PAPER}" stop-opacity="0"/></radialGradient>')

FRAME_CLIP = '<clipPath id="frame"><rect x="8" y="8" width="814" height="284"/></clipPath>'


def panel(name_id, title, aria, body, top="", extra_defs="", css="", bg=PAPER):
    """Wrap drawing code into a complete, standalone 830x300 panel SVG.

    name_id    id for the root <svg> (e.g. "p01-torn-night")
    title      short <title> text
    aria       aria-label that narrates the panel for screen readers
    body       artwork; clipped to the frame, drawn over `bg`
    top        drawn after the artwork and above it (captions, chapter tag)
    extra_defs more <defs> content (patterns, clipPaths, gradients)
    css        CSS rules for the one animation; wrapped in
               @media (prefers-reduced-motion: no-preference) for you
    bg         fill inside the frame; the 8px gutter is always paper
    """
    style = ""
    if css:
        style = f"<style>@media (prefers-reduced-motion: no-preference){{{css}}}</style>"
    inner = "" if bg == PAPER else f'<rect x="8" y="8" width="814" height="284" fill="{bg}"/>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" id="{esc(name_id)}" viewBox="0 0 {W} {H}" '
        f'width="{W}" height="{H}" role="img" aria-label="{esc(aria)}">'
        f"<title>{esc(title)}</title>"
        f"<defs>{tone_defs()}{GLOW_DEF}{FRAME_CLIP}{extra_defs}</defs>{style}"
        f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
        f'<g clip-path="url(#frame)">{inner}{body}</g>{top}'
        f'<rect x="8" y="8" width="814" height="284" fill="none" stroke="{INK}" stroke-width="3.5"/>'
        "</svg>\n"
    )


def save(filename, svg):
    """Write a panel to assets/comic/<filename>, after checking it is valid XML under 60 KB."""
    ET.fromstring(svg)                      # raises if the markup is broken
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / filename
    path.write_text(svg, encoding="utf-8", newline="\n")
    size = path.stat().st_size
    if size > MAX_BYTES:
        raise SystemExit(f"{filename} is {size} bytes, over the {MAX_BYTES} limit")
    print(f"{filename}: {size / 1024:.1f} KB")
    return path


def animated(cls, inner):
    """Wrap `inner` in <g class=cls> so a ready-made animation can move it."""
    return f'<g class="{cls}">{inner}</g>'


# --------------------------------------------------------------------------
# Tone, light and basic marks
# --------------------------------------------------------------------------
def tone(kind):
    """Fill reference for a screentone: kind is "L", "M" or "D"."""
    return f"url(#tone{kind})"


def tone_rect(x, y, w, h, kind="M"):
    """A rectangle of screentone (light "L", medium "M", dark "D")."""
    return f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{tone(kind)}"/>'


def glow(cx, cy, rx, ry):
    """Soft paper-coloured light that fades out at the edges (a lamp or a screen)."""
    return f'<ellipse cx="{num(cx)}" cy="{num(cy)}" rx="{num(rx)}" ry="{num(ry)}" fill="url(#glow)"/>'


def line(x1, y1, x2, y2, sw=2, color=INK):
    """A plain ink line with round caps."""
    return (f'<line x1="{num(x1)}" y1="{num(y1)}" x2="{num(x2)}" y2="{num(y2)}" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>')


def ink_path(d, sw=2.2, color=INK, fill="none"):
    """A hand-drawn style path: round caps and joins."""
    return (f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def arrow(x1, y1, x2, y2, sw=2.2, head=9, spread=7, color=INK):
    """Hand-drawn arrow from (x1, y1) to the tip (x2, y2), with an open V head."""
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    px, py = -math.sin(a) * spread, math.cos(a) * spread
    d = (f"M{num(x1)},{num(y1)} L{num(x2)},{num(y2)} "
         f"M{num(bx + px)},{num(by + py)} L{num(x2)},{num(y2)} L{num(bx - px)},{num(by - py)}")
    return ink_path(d, sw, color)


def emphasis(x, y, s=1, side="right"):
    """Three short 'realisation' ticks fanning out from a head; (x, y) = the middle tick's inner end."""
    k = 1 if side == "right" else -1
    ticks = [((0, -22), (16, -30)), ((4, 0), (24, 0)), ((0, 22), (16, 30))]
    return "".join(line(x + k * a[0] * s, y + a[1] * s, x + k * b[0] * s, y + b[1] * s, 2 * s)
                   for a, b in ticks)


# --------------------------------------------------------------------------
# Lettering: captions, speech, sound effects, tags
# --------------------------------------------------------------------------
def hand_text(x, y, text, size=14, anchor="start", fill=INK, rot=0, weight=None):
    """Hand-lettered text with its baseline at y."""
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'
    wgt = f' font-weight="{weight}"' if weight else ""
    t = f' transform="rotate({num(rot)} {num(x)} {num(y)})"' if rot else ""
    return (f'<text x="{num(x)}" y="{num(y)}"{a} font-family="{HAND}" font-size="{num(size)}" '
            f'fill="{fill}"{wgt}{t}>{esc(text)}</text>')


def mono_text(x, y, text, size=13, anchor="start", fill=INK, rot=0, weight=None):
    """Mono (Consolas) text with its baseline at y."""
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'
    wgt = f' font-weight="{weight}"' if weight else ""
    t = f' transform="rotate({num(rot)} {num(x)} {num(y)})"' if rot else ""
    return (f'<text x="{num(x)}" y="{num(y)}"{a} font-family="{MONO}" font-size="{num(size)}" '
            f'fill="{fill}"{wgt}{t}>{esc(text)}</text>')


def caption(x, y, text, w=None, size=15, h=None, accent=None, align="left"):
    """Narration box: paper fill, 2px ink border, mono text.

    (x, y) is the top-left corner; with align="right", x is the right edge.
    text may be a string or a list of lines. `accent` is an optional tail such
    as "-> minidb" printed in bold red after the last line.
    Width and height are worked out from the text unless given.
    """
    lines = [text] if isinstance(text, str) else list(text)
    widest = max(len(ln) for ln in lines[:-1] + [lines[-1] + (" " + accent if accent else "")])
    if w is None:
        w = widest * size * MONO_EM + 38
    lh = size * 1.45
    if h is None:
        h = (38 if size >= 15 else 32) + lh * (len(lines) - 1)
    if align == "right":
        x = x - w
    out = [f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" '
           f'fill="{PAPER}" stroke="{INK}" stroke-width="2"/>']
    first = y + h / 2 - lh * (len(lines) - 1) / 2 + size * 0.36
    for i, ln in enumerate(lines):
        body = esc(ln)
        if accent and i == len(lines) - 1:
            body += f' <tspan fill="{RED}" font-weight="700">{esc(accent)}</tspan>'
        out.append(f'<text x="{num(x + 14)}" y="{num(first + i * lh)}" font-family="{MONO}" '
                   f'font-size="{size}" fill="{INK}">{body}</text>')
    return "".join(out)


def chapter_tag(text, size=12.5):
    """Black tab hanging from the top border at the right: e.g. "CH.1 · THE TORN PAGE"."""
    w = len(text) * (size * MONO_EM + 1.2) + 26
    x = FRAME[0] + FRAME[2] - 18 - w
    h = 28
    return (f'<rect x="{num(x)}" y="8" width="{num(w)}" height="{h}" fill="{INK}"/>'
            f'<text x="{num(x + w / 2)}" y="{num(8 + h / 2 + size * 0.36)}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="{size}" font-weight="700" letter-spacing="1.2" '
            f'fill="{PAPER}">{esc(text)}</text>')


def stamp(x, y, text, size=16, rot=-6, color=RED):
    """Rubber-stamp tag: outlined box with bold letters, centred on (x, y)."""
    w = len(text) * size * 0.62 + 18
    h = size + 12
    return (f'<g transform="rotate({num(rot)} {num(x)} {num(y)})">'
            f'<rect x="{num(x - w / 2)}" y="{num(y - h / 2)}" width="{num(w)}" height="{num(h)}" '
            f'fill="none" stroke="{color}" stroke-width="2.6"/>'
            f'<rect x="{num(x - w / 2 + 3.5)}" y="{num(y - h / 2 + 3.5)}" width="{num(w - 7)}" '
            f'height="{num(h - 7)}" fill="none" stroke="{color}" stroke-width="1"/>'
            f'<text x="{num(x)}" y="{num(y + size * 0.36)}" text-anchor="middle" font-family="{SFX_FONT}" '
            f'font-size="{size}" letter-spacing="1.5" fill="{color}">{esc(text)}</text></g>')


def sfx(text, x, y, size, rot, fill=INK, stroke=None, sw=None, spacing=None):
    """Sound effect in Impact with a thick outline (paint-order=stroke).

    Dark fill gets a paper outline; light fill gets an ink outline, unless
    `stroke` is given. Use stroke="#fff" on white backgrounds.
    (x, y) is the baseline start; the word is rotated `rot` degrees about it.
    """
    if stroke is None:
        stroke = PAPER if fill in (INK, RED) else INK
    if sw is None:
        sw = round(3.5 + size * 0.1, 1)
    if spacing is None:
        spacing = 1 if size >= 30 else 2
    return (f'<text x="{num(x)}" y="{num(y)}" font-family="{SFX_FONT}" font-size="{size}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}" paint-order="stroke" '
            f'letter-spacing="{spacing}" transform="rotate({num(rot)} {num(x)} {num(y)})">{esc(text)}</text>')


def bubble(cx, cy, lines, tail_to=None, rx=None, ry=None, size=15, kind="speech"):
    """Speech bubble: white ellipse, 2.2px ink outline, hand-lettered lines.

    lines    a string or list of strings, centred on (cx, cy)
    tail_to  (x, y) the tail points at (the speaker's mouth or head); None = no tail
    rx, ry   ellipse radii; worked out from the text when not given
    kind     "speech" (curved pointed tail) or "thought" (tail of small circles)
    """
    lines = [lines] if isinstance(lines, str) else list(lines)
    n = len(lines)
    lh = size * 1.25
    if rx is None:
        rx = max(hand_width(ln, size) for ln in lines) / 2 * 1.15 + 12 + 6 * (n - 1)
    if ry is None:
        ry = (n - 1) * lh / 2 + size * 0.5 + 24
    sw = 2.2
    out = [f'<ellipse cx="{num(cx)}" cy="{num(cy)}" rx="{num(rx)}" ry="{num(ry)}" '
           f'fill="{WHITE}" stroke="{INK}" stroke-width="{sw}"/>']
    if tail_to and kind == "speech":
        out.append(_speech_tail(cx, cy, rx, ry, tail_to, sw))
        # cover the tail's root so the bubble and tail read as one shape
        out.append(f'<ellipse cx="{num(cx)}" cy="{num(cy)}" rx="{num(rx - 1.6)}" ry="{num(ry - 1.6)}" fill="{WHITE}"/>')
    elif tail_to and kind == "thought":
        out.insert(0, _thought_tail(cx, cy, rx, ry, tail_to, sw))
    first = cy - (n - 1) * lh / 2 + size * 0.347
    for i, ln in enumerate(lines):
        out.append(hand_text(cx, first + i * lh, ln, size, anchor="middle"))
    return "".join(out)


def _speech_tail(cx, cy, rx, ry, tip, sw):
    """Tapered, slightly curved tail whose root sits inside the ellipse."""
    tx, ty = tip
    t = math.atan2((ty - cy) / ry, (tx - cx) / rx)           # ellipse angle facing the tip
    root_x, root_y = cx + 0.72 * rx * math.cos(t), cy + 0.72 * ry * math.sin(t)
    tan_x, tan_y = -rx * math.sin(t), ry * math.cos(t)       # tangent there
    k = math.hypot(tan_x, tan_y) or 1
    half = min(rx, ry) * 0.36
    b1 = (root_x - tan_x / k * half, root_y - tan_y / k * half)
    b2 = (root_x + tan_x / k * half, root_y + tan_y / k * half)
    # bend both edges the same way by a couple of pixels
    dx, dy = tx - root_x, ty - root_y
    d = math.hypot(dx, dy) or 1
    bx, by = -dy / d * 3, dx / d * 3
    c1 = ((b1[0] + tx) / 2 + bx, (b1[1] + ty) / 2 + by)
    c2 = ((b2[0] + tx) / 2 + bx, (b2[1] + ty) / 2 + by)
    d_attr = (f"M{num(b1[0])},{num(b1[1])} Q{num(c1[0])},{num(c1[1])} {num(tx)},{num(ty)} "
              f"Q{num(c2[0])},{num(c2[1])} {num(b2[0])},{num(b2[1])} Z")
    return (f'<path d="{d_attr}" fill="{WHITE}" stroke="{INK}" stroke-width="{sw}" '
            f'stroke-linejoin="round"/>')


def _thought_tail(cx, cy, rx, ry, tip, sw):
    """Three shrinking circles from the bubble edge to the thinker."""
    tx, ty = tip
    t = math.atan2((ty - cy) / ry, (tx - cx) / rx)
    ex, ey = cx + rx * math.cos(t), cy + ry * math.sin(t)
    out = []
    for f, r in ((0.25, 6.5), (0.58, 4.5), (0.88, 3)):
        out.append(f'<circle cx="{num(ex + (tx - ex) * f)}" cy="{num(ey + (ty - ey) * f)}" r="{r}" '
                   f'fill="{WHITE}" stroke="{INK}" stroke-width="{sw * 0.9:.1f}"/>')
    return "".join(out)


def sticky_note(x, y, w, h, lines, rot=-3, size=13, sub=None):
    """Paper sticky note with a strip of tape, hand-lettered.

    (x, y) top-left before rotation; rotated `rot` degrees about its centre.
    `sub` is an optional smaller, right-aligned last line (an attribution).
    """
    lines = [lines] if isinstance(lines, str) else list(lines)
    cx, cy = x + w / 2, y + h / 2
    lh = size * 1.3
    out = [f'<g transform="rotate({num(rot)} {num(cx)} {num(cy)})">',
           f'<rect x="{num(x + 3)}" y="{num(y + 4)}" width="{num(w)}" height="{num(h)}" fill="{INK}"/>',
           f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{PAPER}" '
           f'stroke="{INK}" stroke-width="2"/>',
           f'<rect x="{num(cx - 22)}" y="{num(y - 7)}" width="44" height="14" fill="{WHITE}" '
           f'fill-opacity="0.7" stroke="{INK}" stroke-width="1" transform="rotate(4 {num(cx)} {num(y)})"/>']
    for i, ln in enumerate(lines):
        out.append(hand_text(x + 12, y + 14 + size + i * lh, ln, size))
    if sub:
        out.append(hand_text(x + w - 12, y + h - 12, sub, size * 0.9, anchor="end"))
    out.append("</g>")
    return "".join(out)


# --------------------------------------------------------------------------
# Impact graphics
# --------------------------------------------------------------------------
def speed_burst(cx, cy, r_in, r_out=700, n=150, seed=1, fill=INK, jitter=0.2):
    """Radial speed lines: n thin ink wedges pointing at (cx, cy).

    r_in   where the wedges stop: a radius, or (rx, ry) for an oval clearing
    r_out  where the wedges start (put it well outside the panel)
    seed   same seed, same drawing
    """
    rng = random.Random(seed)
    rx, ry = (r_in, r_in) if isinstance(r_in, (int, float)) else r_in
    parts = []
    for i in range(n):
        a = (i + rng.uniform(-0.35, 0.35)) * 2 * math.pi / n
        half = math.radians(rng.uniform(0.3, 0.9))
        k = rng.uniform(1 - jitter, 1 + jitter * 0.25)
        p1 = (cx + r_out * math.cos(a - half), cy + r_out * math.sin(a - half))
        p2 = (cx + r_out * math.cos(a + half), cy + r_out * math.sin(a + half))
        tip = (cx + rx * k * math.cos(a), cy + ry * k * math.sin(a))
        parts.append(f"M{num(p1[0])},{num(p1[1])} L{num(p2[0])},{num(p2[1])} L{num(tip[0])},{num(tip[1])} Z")
    return f'<path d="{" ".join(parts)}" fill="{fill}"/>'


def burst_star(cx, cy, rx, ry, spikes=13, inner=0.82, jitter=0.09, seed=2,
               fill=WHITE, stroke=INK, sw=2.5):
    """Jagged explosion outline (a spiky star) centred on (cx, cy)."""
    rng = random.Random(seed)
    points = []
    for i in range(spikes * 2):
        a = i * math.pi / spikes
        base = 1.0 if i % 2 == 0 else inner
        k = base * rng.uniform(1 - jitter, 1 + jitter)
        points.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return (f'<polygon points="{pts(points)}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linejoin="miter"/>')


# --------------------------------------------------------------------------
# Props
# --------------------------------------------------------------------------
_STARS = [(26, 22, 1.6), (51, 72, 1.2), (86, 18, 1.4), (146, 97, 1.2),
          (26, 122, 1.4), (106, 127, 1.0), (156, 17, 1.0), (68, 102, 1.1)]


def window_moon(x, y, w=170, h=150):
    """Night window: dark glass, crescent moon, a few stars, cross bars, a sill.

    (x, y) is the top-left of the glass. Proportions follow a 170x150 window.
    """
    k = min(w / 170, h / 150)
    mx, my = x + w * 124 / 170, y + h * 40 / 150
    out = [f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{INK}"/>',
           f'<circle cx="{num(mx)}" cy="{num(my)}" r="{num(20 * k)}" fill="{PAPER}"/>',
           f'<circle cx="{num(mx + 10 * k)}" cy="{num(my - 6 * k)}" r="{num(18 * k)}" fill="{INK}"/>']
    for sx, sy, r in _STARS:
        out.append(f'<circle cx="{num(x + sx * w / 170)}" cy="{num(y + sy * h / 150)}" r="{r}" fill="{PAPER}"/>')
    out += [f'<rect x="{num(x + w / 2 - 3)}" y="{num(y)}" width="6" height="{num(h)}" fill="{MULLION}"/>',
            f'<rect x="{num(x)}" y="{num(y + h / 2 - 3)}" width="{num(w)}" height="6" fill="{MULLION}"/>',
            f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="none" '
            f'stroke="{INK}" stroke-width="5"/>',
            f'<rect x="{num(x - 8)}" y="{num(y + h)}" width="{num(w + 16)}" height="8" fill="{PAPER}" '
            f'stroke="{INK}" stroke-width="2.5"/>']
    return "".join(out)


def desk(x, y, w, h=14):
    """Desk top seen edge-on: a paper slab with a 3px outline."""
    return (f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{PAPER}" '
            f'stroke="{INK}" stroke-width="3"/>')


# (indent, length) of each scribbled code line, for a 270px-wide monitor
MONITOR_ROWS = [(0, 125), (28, 66), (14, 167), (28, 110), (28, 58), (28, 51), (14, 83), (28, 79), (0, 141)]


def monitor_screen(x, y, w, h):
    """(x, y, w, h) of the screen inside monitor(x, y, w, h); use it to place your own content."""
    return x + 12, y + 11, w - 24, h - 22


def monitor(x, y, w=270, h=142, rows=MONITOR_ROWS, red_row=7, content=None, stand=True):
    """Desk monitor: paper bezel, lit screen, stand.

    By default the screen shows scribbled code lines with row `red_row` in red
    (None for no red). Pass `content` (SVG) to draw your own screen instead;
    monitor_screen() gives the screen rectangle. The stand's foot ends at
    y + h + 17, so put the desk top there.
    """
    sx, sy, sw, sh = monitor_screen(x, y, w, h)
    out = []
    if stand:
        out += [f'<rect x="{num(x + w / 2 - 13)}" y="{num(y + h - 4)}" width="26" height="20" '
                f'fill="{PAPER}" stroke="{INK}" stroke-width="3"/>',
                f'<rect x="{num(x + w / 2 - 45)}" y="{num(y + h + 10)}" width="90" height="7" rx="2" '
                f'fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>']
    out += [f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="5" fill="{PAPER}" '
            f'stroke="{INK}" stroke-width="4"/>',
            f'<rect x="{num(sx)}" y="{num(sy)}" width="{num(sw)}" height="{num(sh)}" fill="{SCREEN}" '
            f'stroke="{INK}" stroke-width="1.2"/>']
    if content is not None:
        out.append(content)
    else:
        scale = sw / 246
        for i, (indent, length) in enumerate(rows):
            ly = sy + 13 + i * 12
            if ly > sy + sh - 6:
                break
            red = i == red_row
            x1 = sx + 10 + indent * scale
            out.append(line(x1, ly, x1 + length * scale, ly, 3 if red else 2, RED if red else INK))
    return "".join(out)


def mug(x, y, s=1, steam=True, steam_class=""):
    """Coffee mug, (x, y) = top-left of the cup (34x34 at s=1), handle on the right.

    steam_class: e.g. "a-steam" to let ANIM_STEAM move the steam.
    """
    cup = (f'<path d="M0,0 h34 v34 h-34 Z" fill="{PAPER}" stroke="{INK}" stroke-width="3"/>'
           f'<path d="M34,8 q14,0 14,9 q0,9 -14,9" fill="none" stroke="{INK}" stroke-width="3"/>')
    vapour = ""
    if steam:
        vapour = (f'<path d="M10,-8 q-6,-10 0,-18 q6,-8 0,-18 M24,-8 q-6,-10 0,-18 q6,-8 0,-18" '
                  f'fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>')
        if steam_class:
            vapour = animated(steam_class, vapour)
    return f'<g transform="translate({num(x)} {num(y)}) scale({s})">{cup}{vapour}</g>'


def whiteboard(x, y, w, h):
    """Whiteboard with a marker tray and two markers (one black, one red) along the bottom."""
    return (f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="3" fill="{WHITE}" '
            f'stroke="{INK}" stroke-width="4"/>'
            f'<rect x="{num(x)}" y="{num(y + h - 4)}" width="{num(w)}" height="10" fill="{PAPER}" '
            f'stroke="{INK}" stroke-width="2.5"/>'
            f'<rect x="{num(x + 36)}" y="{num(y + h - 11)}" width="26" height="7" fill="{INK}"/>'
            f'<rect x="{num(x + 70)}" y="{num(y + h - 10)}" width="18" height="6" fill="{RED}"/>')


def label_box(x, y, w, h, label, size=15):
    """Hand-drawn box with a centred hand-lettered label (diagram boxes on a board)."""
    return (f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="none" '
            f'stroke="{INK}" stroke-width="2.2"/>'
            + hand_text(x + w / 2, y + h / 2 + size * 0.4, label, size, anchor="middle"))


def terminal(x, y, w, h, lines, title="", rot=0, shadow=7, cursor=True, cursor_class="", pad=16):
    """Dark terminal window with a title bar, drop shadow and coloured lines.

    lines   list of (text, colour, size, weight); colour, size and weight are
            optional (defaults: TERM_FG, 12.5, normal). text may also be a list
            of (segment, colour) pairs to colour parts of one line.
            Leading spaces collapse, as SVG text does by default.
    rot     degrees, about the window centre
    cursor  draw a block cursor after the last line; cursor_class="a-blink"
            lets ANIM_BLINK blink it
    Baselines: the first sits 32 + size below the top; each later line moves
    down 1.4 x its own size.
    """
    cx, cy = x + w / 2, y + h / 2
    out = [f'<g transform="rotate({num(rot)} {num(cx)} {num(cy)})">' if rot else "<g>"]
    if shadow:
        out.append(f'<rect x="{num(x + shadow)}" y="{num(y + shadow)}" width="{num(w)}" height="{num(h)}" '
                   f'rx="6" fill="{INK}"/>')
    out += [f'<rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="6" fill="{TERM_BG}" '
            f'stroke="{INK}" stroke-width="3.5"/>',
            f'<path d="M{num(x)},{num(y + 24)} h{num(w)}" stroke="{TERM_RULE}" stroke-width="1.5"/>']
    for i in range(3):
        out.append(f'<circle cx="{num(x + 16 + 15 * i)}" cy="{num(y + 12)}" r="4.2" fill="none" '
                   f'stroke="{TERM_CHROME}" stroke-width="1.5"/>')
    if title:
        out.append(f'<text x="{num(cx)}" y="{num(y + 16)}" text-anchor="middle" font-family="{MONO}" '
                   f'font-size="10.5" fill="{TERM_CHROME}">{esc(title)}</text>')
    baseline = None
    last = None
    for item in lines:
        item = (item,) if isinstance(item, (str, list)) else tuple(item)
        text, colour, size, weight = (item + (TERM_FG, 12.5, None)[len(item) - 1:])[:4]
        baseline = y + 32 + size if baseline is None else baseline + size * 1.4
        wgt = f' font-weight="{weight}"' if weight else ""
        if isinstance(text, list):
            body = "".join(f'<tspan fill="{c}">{esc(seg)}</tspan>' for seg, c in text)
            plain = "".join(seg for seg, _ in text)
        else:
            body, plain = esc(text), text
        out.append(f'<text x="{num(x + pad)}" y="{num(baseline)}" font-family="{MONO}" font-size="{size}" '
                   f'fill="{colour}"{wgt}>{body}</text>')
        last = (plain, size, baseline)
    if cursor and last:
        plain, size, base = last
        cx0 = x + pad + len(plain) * size * 0.55 + 2
        block = (f'<rect x="{num(cx0)}" y="{num(base - size * 0.83)}" width="{num(size * 0.58)}" '
                 f'height="{num(size)}" fill="{TERM_FG}"/>')
        out.append(animated(cursor_class, block) if cursor_class else block)
    out.append("</g>")
    return "".join(out)


# --------------------------------------------------------------------------
# The protagonist
# --------------------------------------------------------------------------
# Side-view head pieces, in head-local coordinates (head centre = 0,0),
# facing left. Faces: calm, smile, proud, shock, tired, read.
_SIDE_HAIR = "M-22,-6 L-26,-24 L-12,-18 L-8,-34 L2,-22 L12,-34 L14,-18 L28,-22 L22,-4 Q10,-14 -4,-12 Z"
_FACES = {
    "calm":  '<path d="M-16,4 l6,0 M-14,14 q5,3 10,0" {s}/>',
    "smile": '<path d="M-16,4 l6,0 M-17,12 q6,6 13,0" {s}/>',
    "proud": '<path d="M-18,5 q3.5,-5 7,0" {s}/><path d="M-18,11 h15 q-4,9 -15,0 Z" fill="' + INK + '"/>',
    "shock": ('<circle cx="-13" cy="3" r="3.4" fill="' + PAPER + '" stroke="' + INK + '" stroke-width="1.8"/>'
              '<circle cx="-14" cy="3" r="1.4" fill="' + INK + '"/>'
              '<ellipse cx="-12" cy="15" rx="2.6" ry="3.6" fill="' + INK + '"/>'),
    "tired": '<path d="M-17,5 l7,0 M-18,1 l8,2 M-15,15 l8,-1" {s}/>',
    "read":  '<path d="M-16,7 l6,1 M-13,15 q3,2 6,0" {s}/>',
}
_FACE_STROKE = f'fill="none" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"'

# Front-view pieces (used by the read_sit pose), head-local.
_FRONT_HAIR = ("M-22,-5 L-29,-18 L-17,-16 L-17,-32 L-7,-22 L0,-38 L7,-22 L17,-32 L17,-16 L29,-18 "
               "L22,-5 Q11,-14 0,-13 Q-11,-14 -22,-5 Z")
_FRONT_FACE = '<path d="M-11,6 h5 M6,6 h5 M-3,14 q3,2 6,0" ' + _FACE_STROKE + '/>'


def _head(hx, hy, face="calm", tilt=0, front=False):
    """Paper-white round head (r=23) with the spiky black hair."""
    if front:
        features, hair = _FRONT_FACE, _FRONT_HAIR
    else:
        features = _FACES.get(face, _FACES["calm"]).replace("{s}", _FACE_STROKE)
        hair = _SIDE_HAIR
    rot = f" rotate({num(tilt)})" if tilt else ""
    return (f'<g transform="translate({num(hx)} {num(hy)}){rot}">'
            f'<circle r="23" fill="{PAPER}" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="{hair}" fill="{INK}"/>{features}</g>')


def _limbs(d, sw=4, halo=False):
    """Stick limbs in ink; halo=True adds a paper outline so they read over black."""
    under = ""
    if halo:
        under = (f'<path d="{d}" fill="none" stroke="{PAPER}" stroke-width="{num(sw + 4)}" '
                 f'stroke-linecap="round" stroke-linejoin="round"/>')
    return under + (f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{sw}" '
                    f'stroke-linecap="round" stroke-linejoin="round"/>')


def _marker(x, y, rot):
    """Red marker held in a hand, centred on (x, y)."""
    return (f'<rect x="{num(x - 9)}" y="{num(y - 3.5)}" width="18" height="7" rx="2" fill="{RED}" '
            f'stroke="{INK}" stroke-width="1.6" transform="rotate({num(rot)} {num(x)} {num(y)})"/>')


def _book_front(x, y):
    """Open book seen from its covers, spine towards the viewer, centred on (x, y)."""
    return (f'<path d="M{num(x)},{num(y - 12)} L{num(x - 20)},{num(y - 16)} L{num(x - 20)},{num(y + 9)} '
            f'L{num(x)},{num(y + 14)} Z M{num(x)},{num(y - 12)} L{num(x + 20)},{num(y - 16)} '
            f'L{num(x + 20)},{num(y + 9)} L{num(x)},{num(y + 14)} Z" fill="{INK}" stroke="{INK}" '
            f'stroke-width="2" stroke-linejoin="round"/>'
            f'<path d="M{num(x - 18)},{num(y - 17)} L{num(x)},{num(y - 14)} L{num(x + 18)},{num(y - 17)}" '
            f'fill="none" stroke="{PAPER}" stroke-width="1.6"/>'
            f'<path d="M{num(x)},{num(y - 12)} L{num(x)},{num(y + 14)}" stroke="{PAPER}" stroke-width="1.2"/>')


def _chair():
    """Office chair under a seated figure (hip at 0,0, facing left)."""
    return (f'<rect x="18" y="-52" width="8" height="54" rx="3" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
            f'<rect x="-14" y="3" width="40" height="7" rx="2" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
            + _limbs("M6,10 L6,38 M-14,46 L6,38 L26,46", 3))


# Main hand of each pose relative to the hip, at s=1, facing left.
HANDS = {
    "stand": (-14, -8),
    "write": (-94, -46),     # marker tip on the board
    "point": (-96, -82),     # fingertip
    "proud": (-6, -10),      # hand on hip
    "type": (-56, -36),      # hands on the keyboard: keyboard top goes here
    "read_sit": (0, -46),    # centre of the book
}
FIGURE_FOOT = 74             # standing feet land at y + 74*s; seated feet at y + 44*s


def _pose(pose, face, steam_class):
    """Body parts for one pose, hip at (0, 0), facing left."""
    if pose == "write":       # the mockup pose: marker to the board, coffee in the other hand
        cup = (f'<path d="M4,-8 h22 v22 h-22 Z" fill="{PAPER}" stroke="{INK}" stroke-width="2.6"/>')
        vapour = (f'<path d="M10,-14 q-4,-6 0,-11 M20,-14 q-4,-6 0,-11" fill="none" stroke="{INK}" '
                  f'stroke-width="1.5" stroke-linecap="round"/>')
        if steam_class:
            vapour = animated(steam_class, vapour)
        return (_head(-6, -104, face or "calm")
                + _limbs("M-5,-81 L0,0 M0,0 L-18,74 M0,0 L24,74 M-4,-62 L-44,-52 L-80,-42")
                + _marker(-85, -45, -18)
                + _limbs("M-3,-58 L22,-22 L16,-2") + cup + vapour)
    if pose == "point":       # arm straight out, other hand on the hip
        return (_head(-6, -104, face or "smile")
                + _limbs("M-5,-81 L0,0 M0,0 L-22,74 M0,0 L26,74 M-4,-62 L-48,-72 L-86,-80 l-10,-2 "
                         "M-3,-58 L20,-36 L2,-12"))
    if pose == "proud":       # chest out, chin up, both hands on hips
        return (_head(-8, -104, face or "proud", tilt=10)
                + _limbs("M-7,-81 Q-12,-40 0,0 M0,0 L-20,74 M0,0 L22,74 "
                         "M-8,-62 L-32,-36 L-6,-10 M-6,-60 L22,-34 L4,-10"))
    if pose == "type":        # seated on a chair, side view, hands on a keyboard
        return (_chair()
                + _limbs("M0,0 L-34,4 L-30,44 l-10,0")                       # far leg
                + _head(-20, -100, face or "calm", tilt=-4)
                + _limbs("M-19,-77 Q-8,-40 0,0 M0,0 L-38,0 L-40,44 l-11,0 "
                         "M-14,-62 L-22,-32 L-52,-32 M-16,-64 L-26,-36 L-56,-36"))
    if pose == "read_sit":    # front view, sitting on a ledge, legs dangling, reading
        return (_limbs("M-6,0 L-10,38 l-6,2 M6,0 L16,36 l6,0", halo=True)    # legs over the ledge
                + _limbs("M0,0 L0,-74")
                + _head(0, -98, front=True)
                + _limbs("M-2,-66 L-20,-50 L-18,-44 M2,-66 L20,-50 L18,-44", 3.6)
                + _book_front(0, -46))
    # "stand": arms hanging loose
    return (_head(-6, -104, face or "calm")
            + _limbs("M-5,-81 L0,0 M0,0 L-18,74 M0,0 L24,74 M-4,-62 L-14,-30 L-14,-8 M-3,-60 L10,-30 L12,-8"))


def figure_stand(x, y, s=1, pose="write", face=None, facing="left", steam_class=""):
    """The protagonist as an ink stick figure: round paper head, spiky black hair.

    Anchor (x, y) is the HIP joint. Standing feet land at y + 74*s; seated poses
    put the feet at y + 44*s and the seat at y. Head top (hair) is ~138*s above.
    pose     "write"    at a board, red marker out to the side, coffee in the other hand
             "point"    one arm straight out, the other hand on the hip
             "proud"    chin up, chest out, both hands on hips
             "type"     seated on an office chair (side view), hands on a keyboard
             "read_sit" front view, sitting on a ledge with legs dangling, reading a book
             "stand"    arms hanging loose
    face     None (pose default) or "calm", "smile", "proud", "shock", "tired", "read"
             (side-view poses only)
    facing   "left" (as drawn) or "right" (mirrored)
    Use hand_pos() to find where the main hand ended up.
    """
    sx = s if facing == "left" else -s
    return f'<g transform="translate({num(x)} {num(y)}) scale({num(sx)} {num(s)})">{_pose(pose, face, steam_class)}</g>'


def hand_pos(x, y, s=1, pose="write", facing="left"):
    """Panel coordinates of the main hand for figure_stand(x, y, s, pose, facing=...)."""
    hx, hy = HANDS[pose]
    return (x + hx * s * (1 if facing == "left" else -1), y + hy * s)


def figure_desk_back(x, y, s=1):
    """The protagonist from behind at a desk: solid ink head, spiky hair, broad shoulders.

    Anchor (x, y) is the centre of the head (r=34). Shoulders reach 122*s below
    and ~100*s either side; let them run off the bottom of the panel.
    """
    body = (f'<path d="M-100,122 C-96,84 -78,54 -40,44 L42,44 C76,54 92,84 98,122 Z" fill="{INK}"/>'
            f'<path d="M-16,48 L-18,28 L18,28 L16,48 Z" fill="{INK}"/>'
            f'<circle r="34" fill="{INK}"/>'
            f'<path d="M-32,-8 L-42,-28 L-22,-20 L-20,-40 L-6,-26 L2,-48 L10,-28 L24,-42 L24,-22 L42,-28 '
            f'L32,-8 Z" fill="{INK}"/>'
            f'<path d="M-20,-28 Q0,-38 22,-28" fill="none" stroke="{PAPER}" stroke-width="1.6" stroke-linecap="round"/>'
            f'<path d="M-36,50 Q0,42 38,50" fill="none" stroke="{PAPER}" stroke-width="1.4" stroke-linecap="round"/>')
    return f'<g transform="translate({num(x)} {num(y)}) scale({num(s)})">{body}</g>'


# --------------------------------------------------------------------------
# Chapter 2 creature
# --------------------------------------------------------------------------
def blob(x, y, r, letter="A", mood="calm", fill=WHITE, stamp_color=INK):
    """A round little request-creature with a letter stamped on its belly.

    (x, y) is the centre of the body, r its radius (12-20 reads well).
    mood: "calm" (dot eyes), "sweat" (worried brows, wobbly mouth, sweat drop),
    "happy" (^ ^ eyes, open smile). stamp_color=RED marks the one that matters.
    """
    sw = max(1.4, r * 0.13)
    k = r
    out = [f'<ellipse cx="{num(x - k * 0.42)}" cy="{num(y + k * 0.9)}" rx="{num(k * 0.26)}" ry="{num(k * 0.13)}" fill="{INK}"/>',
           f'<ellipse cx="{num(x + k * 0.42)}" cy="{num(y + k * 0.9)}" rx="{num(k * 0.26)}" ry="{num(k * 0.13)}" fill="{INK}"/>',
           f'<ellipse cx="{num(x)}" cy="{num(y)}" rx="{num(k * 1.06)}" ry="{num(k * 0.94)}" fill="{fill}" '
           f'stroke="{INK}" stroke-width="{num(sw)}"/>']
    ey = y - k * 0.36
    face_sw = num(max(1.1, k * 0.1))
    stroke = f'fill="none" stroke="{INK}" stroke-width="{face_sw}" stroke-linecap="round"'
    if mood == "happy":
        out.append(f'<path d="M{num(x - k * 0.48)},{num(ey + k * 0.06)} q{num(k * 0.14)},{num(-k * 0.2)} {num(k * 0.28)},0 '
                   f'M{num(x + k * 0.2)},{num(ey + k * 0.06)} q{num(k * 0.14)},{num(-k * 0.2)} {num(k * 0.28)},0" {stroke}/>')
        out.append(f'<path d="M{num(x - k * 0.2)},{num(y - k * 0.14)} h{num(k * 0.4)} q{num(-k * 0.2)},{num(k * 0.3)} '
                   f'{num(-k * 0.4)},0 Z" fill="{INK}"/>')
    else:
        for side in (-1, 1):
            out.append(f'<circle cx="{num(x + side * k * 0.32)}" cy="{num(ey)}" r="{num(k * 0.11)}" fill="{INK}"/>')
        if mood == "sweat":
            out.append(f'<path d="M{num(x - k * 0.52)},{num(ey - k * 0.16)} L{num(x - k * 0.2)},{num(ey - k * 0.3)} '
                       f'M{num(x + k * 0.52)},{num(ey - k * 0.16)} L{num(x + k * 0.2)},{num(ey - k * 0.3)}" {stroke}/>')
            out.append(f'<path d="M{num(x - k * 0.22)},{num(y - k * 0.1)} q{num(k * 0.11)},{num(-k * 0.1)} {num(k * 0.22)},0 '
                       f'q{num(k * 0.11)},{num(k * 0.1)} {num(k * 0.22)},0" {stroke}/>')
            dx, dy = x + k * 0.98, y - k * 0.72
            out.append(f'<path d="M{num(dx)},{num(dy - k * 0.36)} q{num(k * 0.2)},{num(k * 0.26)} 0,{num(k * 0.4)} '
                       f'q{num(-k * 0.2)},{num(-k * 0.14)} 0,{num(-k * 0.4)} Z" fill="{WHITE}" stroke="{INK}" '
                       f'stroke-width="{face_sw}" stroke-linejoin="round"/>')
    # the stamp: a letter in a small tilted box on the belly. The letter nearly
    # fills its box so it still reads on the small blobs packed into a replica.
    bs = k * 0.84
    by = y + k * 0.36
    out.append(f'<g transform="rotate(-8 {num(x)} {num(by)})">'
               f'<rect x="{num(x - bs / 2)}" y="{num(by - bs / 2)}" width="{num(bs)}" height="{num(bs)}" rx="{num(bs * 0.12)}" '
               f'fill="none" stroke="{stamp_color}" stroke-width="{num(max(1, k * 0.08))}"/>'
               f'<text x="{num(x)}" y="{num(by + bs * 0.38)}" text-anchor="middle" font-family="{SFX_FONT}" '
               f'font-size="{num(bs * 0.98)}" fill="{stamp_color}">{esc(letter)}</text></g>')
    return "".join(out)
