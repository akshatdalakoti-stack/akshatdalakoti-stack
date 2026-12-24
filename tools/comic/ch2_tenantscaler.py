"""
Chapter 2 of the comic, tenantscaler-k8s: "THE GREEDY TENANT".

Draws three panels into assets/comic/:
  04-tenant-crowd.svg   four GPU replicas packed with A-requests, a long A queue,
                        and one small sweating B waiting at the very end
  05-tenant-shares.svg  the protagonist draws a pie of guaranteed shares A / B / C
                        on a whiteboard, B's slice in red
  06-tenant-lanes.svg   the same four replicas fed from one lane per tenant; B is
                        being served and is happy, a gauge reads "fair share"

The requests are the kit's blob creatures. Because a panel holds dozens of them,
each kind of blob is drawn once inside <defs> and then placed with <use>, which
keeps the files small. Run from the repo root:
    python -I tools/comic/ch2_tenantscaler.py
"""
import math
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))   # -I leaves the script folder off the path
import kit  # noqa: E402

num = kit.num

# The four replicas sit on the floor at the same place in panels 4 and 6.
FLOOR = 252
REP_X0, REP_W, REP_GAP = 24, 88, 10
REP_Y, REP_H = 112, FLOOR - 112


def rep_x(i):
    """Left edge of replica i (0-based)."""
    return REP_X0 + i * (REP_W + REP_GAP)


# --------------------------------------------------------------------------
# Small helpers for this chapter
# --------------------------------------------------------------------------
def blob_def(ident, r, letter="A", mood="calm", stamp_color=kit.INK):
    """A blob drawn at (0, 0) inside a <g id=...>, for use in <defs>."""
    return f'<g id="{ident}">{kit.blob(0, 0, r, letter, mood, stamp_color=stamp_color)}</g>'


def use(ident, x, y):
    """Place a blob defined with blob_def at (x, y)."""
    return f'<use href="#{ident}" x="{num(x)}" y="{num(y)}"/>'


def foot_y(r):
    """Centre y that puts a blob of radius r standing on the floor."""
    return FLOOR - 1.03 * r


def blob_b(x, y, r, mood):
    """Tenant B: a kit blob with a larger red stamp, so the one that matters reads at a glance.

    The kit's own stamp is drawn invisibly (stamp_color="none") and replaced by a
    bigger box and letter sitting a little lower on the belly.
    """
    bs = r * 0.92
    by = y + r * 0.44
    return (kit.blob(x, y, r, "B", mood, stamp_color="none")
            + f'<g transform="rotate(-8 {num(x)} {num(by)})">'
            f'<rect x="{num(x - bs / 2)}" y="{num(by - bs / 2)}" width="{num(bs)}" height="{num(bs)}" '
            f'rx="{num(bs * 0.12)}" fill="{kit.WHITE}" stroke="{kit.RED}" stroke-width="{num(r * 0.1)}"/>'
            f'<text x="{num(x)}" y="{num(by + bs * 0.31)}" text-anchor="middle" font-family="{kit.SFX_FONT}" '
            f'font-size="{num(bs * 0.86)}" fill="{kit.RED}">B</text></g>')


def replica(i):
    """One GPU replica: white box, ink header with its name, vented GPU strip at the bottom."""
    x, y, w, h = rep_x(i), REP_Y, REP_W, REP_H
    vents = "".join(f"M{num(x + 44 + 7 * k)},{num(y + h - 13)} v8 " for k in range(5))
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{kit.WHITE}" '
            f'stroke="{kit.INK}" stroke-width="3"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="20" fill="{kit.INK}"/>'
            f'<text x="{num(x + w / 2)}" y="{num(y + 14.5)}" text-anchor="middle" font-family="{kit.MONO}" '
            f'font-size="11.5" font-weight="700" letter-spacing="0.6" fill="{kit.PAPER}">replica {i + 1}</text>'
            f'<path d="M{x},{num(y + h - 18)} h{w}" stroke="{kit.INK}" stroke-width="2"/>'
            + kit.mono_text(x + 8, y + h - 5, "GPU", 10.5, weight=700)
            + f'<path d="{vents}" stroke="{kit.INK}" stroke-width="2" stroke-linecap="round"/>')


def pool_bracket():
    """Hand-drawn bracket over the four replicas, labelled as the shared pool."""
    x1, x2 = rep_x(0), rep_x(3) + REP_W
    mid = (x1 + x2) / 2
    label = "one shared gpu pool"
    half = kit.hand_width(label, 14) / 2 + 10
    return (kit.ink_path(f"M{x1},104 L{x1},96 L{num(mid - half)},96 M{num(mid + half)},96 L{x2},96 L{x2},104", 2)
            + kit.hand_text(mid, 101, label, 14, anchor="middle"))


def packed_replica_blobs(i):
    """Twelve A-blobs crammed into replica i: four rows of three, alternate rows shifted."""
    x = rep_x(i)
    out = []
    kinds = ["aCalm", "aHappy", "aCalm", "aCalm", "aHappy", "aCalm"]
    for row in range(4):
        shift = 4 if (row + i) % 2 else -4
        for col in range(3):
            k = kinds[(row * 3 + col + i) % len(kinds)]
            out.append(use(k, x + 19 + 25 * col + shift, REP_Y + 34 + 24 * row))
    return "".join(out)


def base(floor_tone="M"):
    """Light-tone wall with a medium-tone floor, as in the whiteboard panel."""
    return (kit.tone_rect(0, 0, 830, 300, "L")
            + kit.tone_rect(0, FLOOR, 830, 50, floor_tone)
            + kit.line(0, FLOOR, 830, FLOOR, 2))


# --------------------------------------------------------------------------
# Panel 4: the greedy tenant
# --------------------------------------------------------------------------
R_FRONT, R_BACK = 16, 14     # queue blobs: front row, back row


def crowd_queue(x1, x2):
    """A long, two-deep queue of A-blobs on the floor: a back row peeking over a front row.

    Uses the "qA", "qA2" (front, radius R_FRONT) and "qAb" (back, R_BACK) blob defs.
    """
    out = []
    for n, x in enumerate(range(x1 + 14, x2 - 10, 27)):
        out.append(use("qAb", x, foot_y(R_BACK) - 17 + (2 if n % 3 == 1 else 0)))
    for n, x in enumerate(range(x1, x2, 33)):
        out.append(use("qA2" if n % 4 == 2 else "qA", x, foot_y(R_FRONT) + (1 if n % 2 else 0)))
    return "".join(out)


def wall_clock(cx, cy, r=24):
    """Plain wall clock, hands at ten to two, with three 'tick' marks beside it."""
    ticks = []
    for deg in range(0, 360, 30):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        ticks.append(kit.line(cx + (r - 5) * c, cy + (r - 5) * s, cx + (r - 1) * c, cy + (r - 1) * s, 2))
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{kit.WHITE}" stroke="{kit.INK}" stroke-width="3"/>'
            + "".join(ticks)
            + kit.ink_path(f"M{cx},{cy} L{cx - 9},{cy - 8} M{cx},{cy} L{cx + 11},{cy - 12}", sw=2.8)
            + f'<circle cx="{cx}" cy="{cy}" r="2.6" fill="{kit.INK}"/>'
            + kit.emphasis(cx + r + 4, cy, 0.6))


def tenant_crowd():
    """Panel 4: replicas packed with A, a long A queue, one sweating B at the end."""
    r_b = 14
    defs = (blob_def("aCalm", 11) + blob_def("aHappy", 11, mood="happy")
            + blob_def("qA", R_FRONT) + blob_def("qA2", R_FRONT, mood="happy")
            + blob_def("qAb", R_BACK, stamp_color="none"))      # back row: faces only, no stamp
    b = blob_b(790, foot_y(r_b), r_b, "sweat")
    body = (
        base()
        + pool_bracket()
        + "".join(replica(i) for i in range(4))
        + "".join(packed_replica_blobs(i) for i in range(4))
        + wall_clock(560, 132)
        + kit.arrow(438, FLOOR - 14, 414, FLOOR - 14, sw=2.2, head=8, spread=6)   # everyone, one queue
        + crowd_queue(452, 740)
        + kit.glow(790, 232, 44, 36)                    # a little light on B
        + kit.line(700, FLOOR, 830, FLOOR, 2)           # ...which must not wash out the floor line
        + kit.animated("a-bob", b)
        + kit.bubble(704, 118, ["...it's been", "forty seconds."], tail_to=(784, 214), size=15)
    )
    top = (kit.caption(22, 22, "tenant A brought 400 requests. tenant B brought one.", size=14.5)
           + kit.chapter_tag("CH.2 \u00b7 THE GREEDY TENANT"))
    return kit.panel(
        "p04-tenant-crowd",
        "Chapter 2, The Greedy Tenant: tenant A floods the pool",
        "Comic panel. Chapter 2, The Greedy Tenant. One shared GPU pool of four replica boxes, "
        "replica 1 to replica 4, each crammed full of little round creatures stamped A. A long queue "
        "of more A creatures, two deep, waits beside the pool under a wall clock. At the very end of "
        "the queue stands one small creature stamped B in red, sweating. It says: ...it's been forty seconds. "
        "Caption: tenant A brought 400 requests. tenant B brought one.",
        body, top=top, extra_defs=defs, css=kit.ANIM_BOB)


# --------------------------------------------------------------------------
# Panel 5: guaranteed shares
# --------------------------------------------------------------------------
PIE = (412, 146, 68)          # centre x, centre y, radius
SLICE_B = (120, 240)          # degrees, SVG convention (clockwise from +x)


def polar(deg, r=None):
    cx, cy, rad = PIE
    r = rad if r is None else r
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def slice_path(a1, a2):
    cx, cy, r = PIE
    p1, p2 = polar(a1), polar(a2)
    return (f"M{num(cx)},{num(cy)} L{num(p1[0])},{num(p1[1])} "
            f"A{r},{r} 0 0 1 {num(p2[0])},{num(p2[1])} Z")


def pie():
    """Pie of guaranteed shares: three equal slices A / B / C, B hatched in red marker."""
    cx, cy, r = PIE
    hatch = " ".join(f"M{num(x)},{num(cy + r + 4)} l{num(2 * r + 8)},{num(-2 * r - 8)}"
                     for x in range(cx - 3 * r, cx + r, 9))
    dividers = "".join(kit.line(cx, cy, *polar(a), 2.6) for a in (0, 240))
    out = [f'<path d="{hatch}" stroke="{kit.RED}" stroke-width="3.4" stroke-linecap="round" '
           f'clip-path="url(#sliceB)" opacity="0.9"/>',
           f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{kit.INK}" stroke-width="2.8"/>',
           dividers,
           kit.ink_path(slice_path(*SLICE_B), sw=3.6, color=kit.RED)]
    for letter, deg in (("A", 300), ("B", 180), ("C", 60)):
        lx, ly = polar(deg, r * 0.52)
        out.append(f'<text x="{num(lx)}" y="{num(ly + 9)}" text-anchor="middle" font-family="{kit.HAND}" '
                   f'font-size="25" font-weight="700" fill="{kit.INK}" stroke="{kit.WHITE}" stroke-width="6" '
                   f'stroke-linejoin="round" paint-order="stroke">{letter}</text>')
    return "".join(out)


def tenant_shares():
    """Panel 5: the protagonist draws guaranteed shares on a whiteboard."""
    hand = kit.hand_text
    fig_x, fig_y = 250, 208
    tip = kit.hand_pos(fig_x, fig_y, pose="write", facing="right")
    board = (
        kit.whiteboard(326, 34, 474, 196)
        + pie()
        + hand(508, 74, "guaranteed shares", 17)
        + kit.ink_path("M506,83 Q590,78 668,82", sw=2.4)
        + hand(508, 110, "1. every tenant gets a slice", 13.5)
        + hand(508, 134, "2. idle slice? lend it out.", 13.5)
        + hand(508, 158, "3. owner's back? take it back.", 13.5)
        + hand(508, 192, "(token-fair queue: VTC)", 11.5, fill=kit.GREY)
    )
    body = (
        base()
        # light falling on him, as in panel 3; it stops at the floor line
        + f'<polygon points="8,8 150,8 211,{FLOOR} 52,{FLOOR} 8,206" fill="{kit.PAPER}" opacity="0.85"/>'
        + board
        + kit.figure_stand(fig_x, fig_y, pose="write", facing="right", steam_class="a-steam")
        + kit.sfx("tik", tip[0] - 26, tip[1] + 40, 17, -10, fill=kit.WHITE, sw=5)
        + kit.bubble(116, 78, ["everyone gets", "a share they", "can count on."],
                     tail_to=(232, 98), size=14.5)
    )
    defs = f'<clipPath id="sliceB"><path d="{slice_path(*SLICE_B)}"/></clipPath>'
    return kit.panel(
        "p05-tenant-shares",
        "Chapter 2: everyone gets a share they can count on",
        "Comic panel. The stick-figure developer with spiky hair, coffee in one hand, draws on a "
        "whiteboard with a red marker. He has drawn a pie chart split into three equal guaranteed "
        "shares labelled A, B and C; B's slice is hatched in red. Notes beside it read: guaranteed "
        "shares. 1. every tenant gets a slice. 2. idle slice? lend it out. 3. owner's back? take it "
        "back. (token-fair queue: VTC). He says: everyone gets a share they can count on. "
        "The marker goes tik.",
        body, extra_defs=defs, css=kit.ANIM_STEAM)


# --------------------------------------------------------------------------
# Panel 6: one lane per tenant
# --------------------------------------------------------------------------
LANES = (("C", 168), ("B", 210), ("A", FLOOR))     # tenant, rail height
LANE_X1, LANE_X2 = 440, 806


def lane_rails():
    """Three rails, one per tenant, each with a lettered sign at the far end."""
    out = []
    for letter, y in LANES:
        if y != FLOOR:
            out.append(kit.line(LANE_X1, y, LANE_X2, y, 2.5))
        out.append(kit.arrow(LANE_X1 - 2, y - 14, 414, y - 14, sw=2.2, head=8, spread=6))
        sx, sy = 784, y - 30
        out.append(f'<rect x="{sx}" y="{sy}" width="24" height="24" fill="{kit.PAPER}" '
                   f'stroke="{kit.INK}" stroke-width="2.2"/>'
                   + kit.mono_text(sx + 12, sy + 17.5, letter, 15, anchor="middle", weight=700))
    return "".join(out)


def gauge(x, y):
    """Small dial gauge reading 'fair share', needle centred, with a check mark. (x, y) top-left."""
    w, h = 150, 84
    cx, cy, r = x + 60, y + 70, 34
    ticks = []
    for k in range(7):
        a = math.radians(180 + k * 30)
        r1 = r - (9 if k == 3 else 6)
        ticks.append(f"M{num(cx + r1 * math.cos(a))},{num(cy + r1 * math.sin(a))} "
                     f"L{num(cx + r * math.cos(a))},{num(cy + r * math.sin(a))}")
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{kit.PAPER}" '
            f'stroke="{kit.INK}" stroke-width="2.5"/>'
            + kit.mono_text(x + 12, y + 21, "fair share", 13, weight=700)
            + f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy} Z" fill="{kit.WHITE}" '
              f'stroke="{kit.INK}" stroke-width="2.4"/>'
            + kit.ink_path(" ".join(ticks), sw=2)
            + kit.ink_path(f"M{cx},{cy} L{cx + 3},{cy - r + 11}", sw=3)
            + f'<circle cx="{cx}" cy="{cy}" r="4" fill="{kit.INK}"/>'
            + kit.ink_path(f"M{x + 108},{y + 48} L{x + 119},{y + 61} L{x + 139},{y + 30}", sw=4.6))


def tenant_lanes():
    """Panel 6: same replicas, one lane per tenant, B served and happy."""
    r_a = R_FRONT
    defs = (blob_def("aCalm", 11) + blob_def("aHappy", 11, mood="happy")
            + blob_def("qA", r_a) + blob_def("qA2", r_a, mood="happy"))
    inside = []
    for i, row in ((0, ["aHappy", "aCalm", "aHappy"]), (2, ["aCalm", "aHappy", "aCalm"]),
                   (3, ["aHappy", "aCalm", "aCalm"])):
        for col, k in enumerate(row):
            inside.append(use(k, rep_x(i) + 19 + 25 * col, FLOOR - 18 - 1.03 * 11 - 1))
        for col, k in enumerate(row[:2]):
            inside.append(use(k, rep_x(i) + 31 + 25 * col, FLOOR - 18 - 1.03 * 11 - 25))
    bx, by = rep_x(1) + REP_W / 2, FLOOR - 18 - 1.03 * 14 - 2
    b = (blob_b(bx, by, 14, "happy")
         + kit.sfx("!", bx + 20, by - 22, 30, 12, stroke=kit.WHITE, sw=6))
    queue = "".join(use("qA2" if n % 4 == 2 else "qA", x, foot_y(r_a) + (1 if n % 2 else 0))
                    for n, x in enumerate(range(460, 770, 33)))
    c_waiting = kit.blob(462, 168 - 1.03 * 13, 13, "C")
    whoosh = kit.ink_path("M454,184 h30 M468,192 h44 M458,200 h24", sw=1.8)   # B just left its lane
    body = (
        base()
        + pool_bracket()
        + "".join(replica(i) for i in range(4))
        + "".join(inside)
        + kit.animated("a-bob", b)
        + lane_rails()
        + whoosh
        + c_waiting
        + queue
        + gauge(656, 24)
    )
    top = kit.caption(22, 22, "nobody waits behind someone else's crowd.", size=14,
                      accent="\u2192 tenantscaler-k8s")
    return kit.panel(
        "p06-tenant-lanes",
        "Chapter 2: nobody waits behind someone else's crowd",
        "Comic panel. The same shared GPU pool of four replicas, now fed by three separate lanes, "
        "one each for tenants A, B and C. The A creatures queue in their own lane and one C waits at "
        "the front of its lane. Lane B is empty, with speed lines where B just left: in replica 2 the "
        "small B creature, stamped in red, is being served and beams with an exclamation mark. "
        "A small gauge reads fair share, with a check mark. "
        "Caption: nobody waits behind someone else's crowd, leading to tenantscaler-k8s.",
        body, top=top, extra_defs=defs, css=kit.ANIM_BOB)


if __name__ == "__main__":
    kit.save("04-tenant-crowd.svg", tenant_crowd())
    kit.save("05-tenant-shares.svg", tenant_shares())
    kit.save("06-tenant-lanes.svg", tenant_lanes())
