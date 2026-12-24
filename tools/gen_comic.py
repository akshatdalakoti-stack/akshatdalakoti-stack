"""
Rebuilds every comic panel in assets/comic/ by running each generator script
in tools/comic/ one after another.

The comic ("a story in three crashes") is eleven 830x300 SVG panels. They are
drawn by small scripts, one per chapter plus one for the title and epilogue,
which all share the drawing kit in tools/comic/kit.py. kit.py is a library, not
a generator, so it is skipped. The rest run in name order (ch1, ch2, ch3,
titles), each in its own Python process with -I, exactly as you would run them
by hand. The first script that fails stops the build.

Run from anywhere:  python tools/gen_comic.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMIC = ROOT / "tools" / "comic"
LIBRARIES = {"kit.py"}


def main():
    scripts = sorted(p for p in COMIC.glob("*.py") if p.name not in LIBRARIES)
    if not scripts:
        sys.exit(f"no generator scripts found in {COMIC}")
    for script in scripts:
        print(f"--- {script.relative_to(ROOT).as_posix()}", flush=True)
        result = subprocess.run([sys.executable, "-I", str(script)], cwd=ROOT)
        if result.returncode != 0:
            sys.exit(f"{script.name} failed with exit code {result.returncode}")
    panels = sorted((ROOT / "assets" / "comic").glob("*.svg"))
    print(f"--- {len(panels)} panels in assets/comic/")


if __name__ == "__main__":
    main()
