"""
Chapter 1 of the comic, minidb: "THE TORN PAGE".

Draws three panels into assets/comic/:
  01-torn-night.svg  02:14, the protagonist from behind at his desk; the database died again
  02-torn-panic.svg  a tilted terminal screaming "panic: torn page" inside a speed-line burst
  03-torn-wal.svg    he writes a red WAL on a whiteboard: log first, then act

Geometry follows the approved mockup panel for panel. Run from the repo root:
    python -I tools/comic/ch1_minidb.py
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))   # -I leaves the script folder off the path
import kit  # noqa: E402


def torn_night():
    """Panel 1: night desk scene seen from behind."""
    body = (
        kit.tone_rect(0, 0, 830, 300, "M")
        + kit.window_moon(44, 78, 170, 150)
        + kit.glow(565, 135, 290, 175)                   # light from the monitor
        + kit.tone_rect(0, 222, 830, 80, "D")            # floor in shadow
        + kit.desk(250, 210, 600, 14)
        + kit.monitor(430, 52, 270, 142)                 # code on screen, one red line
        + kit.mug(732, 176, steam_class="a-steam")
        + kit.figure_desk_back(498, 178)
        + kit.sfx("tak", 640, 262, 22, -6, fill=kit.PAPER, sw=5)
        + kit.sfx("tak", 700, 278, 18, 5, fill=kit.PAPER, sw=5)
        + kit.bubble(336, 92, "...not again.", tail_to=(452, 150), rx=74, ry=34)
    )
    top = (kit.caption(22, 22, "02:14. the database died again.", w=318)
           + kit.chapter_tag("CH.1 \u00b7 THE TORN PAGE"))
    return kit.panel(
        "p01-torn-night",
        "Chapter 1, The Torn Page: 02:14, the database died again",
        "Comic panel. Chapter 1, The Torn Page. 02:14 at night. Seen from behind, a young developer "
        "with spiky hair sits at his desk by a dark window with a crescent moon. His monitor shows code "
        "with one red line. A coffee steams beside him. Caption: 02:14. the database died again. "
        "He says: ...not again. The keyboard goes tak, tak.",
        body, top=top, css=kit.ANIM_STEAM)


TERMINAL_LINES = [
    ("$ go run ./cmd/minidb --recover data/main.db", kit.TERM_FG, 12.5),
    ("pager: 4096-byte pages, pool=256 frames", kit.TERM_DIM, 12.5),
    ("read page 4117 ... checksum mismatch", kit.TERM_DIM, 12.5),
    ("panic: torn page", kit.TERM_RED, 31, 700),
    ("page 4117: header lsn=8812, tail lsn=8807", kit.TERM_PINK, 12),
    ("goroutine 1 [running]:", kit.TERM_DIM, 12),
    ("minidb/storage.(*Pager).ReadPage(0x1015)", kit.TERM_DIM, 12),
    ("$ ", kit.TERM_FG, 12),
]


def torn_panic():
    """Panel 2: the crash itself, a tilted terminal inside an explosion."""
    body = (
        kit.speed_burst(405, 150, (320, 170), r_out=700, n=150, seed=4)
        + kit.burst_star(405, 150, 290, 132, spikes=13, seed=9)
        + kit.terminal(190, 48, 430, 200, TERMINAL_LINES, title="~/projects/minidb",
                       rot=-2.5, cursor_class="a-blink")
        + kit.sfx("KRRK!", 646, 104, 56, 9, stroke=kit.WHITE, sw=9)
        + kit.sfx("!?", 70, 270, 34, -8, stroke=kit.WHITE, sw=7)
    )
    top = kit.caption(560, 248, "half old bytes. half new.", w=246, size=14)
    return kit.panel(
        "p02-torn-panic",
        "Chapter 1: panic, torn page",
        "Comic panel. A tilted terminal window bursts out of black speed lines. It ran "
        "go run ./cmd/minidb --recover and found a checksum mismatch on page 4117, then printed, "
        "large and red: panic: torn page. Page 4117 has header lsn 8812 but tail lsn 8807. "
        "Sound effect: KRRK! Caption: half old bytes. half new.",
        body, top=top, css=kit.ANIM_BLINK, bg=kit.WHITE)


# Big red "WAL" written with a marker, and the swoosh underneath it.
# (6px right of the mockup so the list text gets breathing room)
WAL_LETTERS = ("M362,74 L380,168 L400,104 L420,168 L438,74 "
               "M458,168 L480,74 L502,168 M466,134 L494,134 "
               "M524,74 L524,166 L560,166")


def torn_wal():
    """Panel 3: the fix, a write-ahead log sketched on a whiteboard."""
    hand = kit.hand_text
    board = (
        kit.whiteboard(54, 34, 530, 196)
        + kit.label_box(80, 62, 62, 34, "log")
        + kit.label_box(80, 150, 62, 34, "page")
        + kit.arrow(111, 98, 111, 147)
        + hand(122, 127, "fsync, then", 12.5)
        + hand(200, 78, "1. append the change", 13.5)
        + hand(200, 100, "2. flush the log", 13.5)
        + hand(200, 122, "3. only then touch", 13.5)
        + hand(218, 144, "the page", 13.5)                # continues step 3
        + hand(200, 182, "crash? replay it.", 13)
        + hand(200, 204, "(analysis / redo / undo)", 11.5, fill=kit.GREY)
        + kit.ink_path(WAL_LETTERS, sw=9, color=kit.RED)
        + kit.ink_path("M356,190 Q456,180 566,188", sw=4, color=kit.RED)
    )
    body = (
        kit.tone_rect(0, 0, 830, 300, "L")
        + kit.tone_rect(0, 262, 830, 40, "M")             # floor
        + kit.line(0, 262, 830, 262, 2)
        + f'<polygon points="700,8 822,8 822,190 760,262 640,262" fill="{kit.PAPER}" opacity="0.85"/>'
        + board
        + kit.figure_stand(646, 208, pose="write", steam_class="a-steam")
        + kit.emphasis(688, 92)
        + kit.sfx("skrrt", 574, 212, 16, -12, fill=kit.WHITE, sw=5)
        + kit.bubble(752, 56, ["log first.", "then act."], tail_to=(664, 92), rx=62, ry=36, size=14.5)
    )
    top = kit.caption(22, 250, "so he wrote it all down first.", w=380, size=14.5,
                      accent="\u2192 minidb")
    return kit.panel(
        "p03-torn-wal",
        "Chapter 1: log first, then act",
        "Comic panel. The stick-figure developer, coffee in one hand, writes a big red WAL on a "
        "whiteboard with a red marker. The board shows a log box, an arrow labelled fsync, then, "
        "down to a page box, and the steps: 1. append the change, 2. flush the log, 3. only then "
        "touch the page. crash? replay it. (analysis / redo / undo). He says: log first. then act. "
        "Caption: so he wrote it all down first, leading to minidb.",
        body, top=top, css=kit.ANIM_STEAM)


if __name__ == "__main__":
    kit.save("01-torn-night.svg", torn_night())
    kit.save("02-torn-panic.svg", torn_panic())
    kit.save("03-torn-wal.svg", torn_wal())
