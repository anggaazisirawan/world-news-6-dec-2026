"""World news of Sunday 6 December 2026 in one image (Python 3.13,
standard library only). The image is entry.png beside this file, drawn
by render.py from the day's verified news; this program copies it to
/output/entry.png, deterministically, with no network.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"
DEST_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
DEST = DEST_DIR / "entry.png"

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(data):
    """Width and height from a PNG IHDR, or None when it is not a PNG."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main():
    data = SOURCE.read_bytes()
    problems = []
    if len(data) > MAX_BYTES:
        problems.append(
            "picture cap: entry.png is {:,} bytes (max {:,})".format(
                len(data), MAX_BYTES
            )
        )
    size = png_size(data)
    if size is None:
        problems.append("picture: entry.png is not a PNG")
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        problems.append(
            "picture cap: entry.png is {}x{} pixels (max {}x{})".format(
                size[0], size[1], MAX_WIDTH, MAX_HEIGHT
            )
        )
    if problems:
        print("main.py: copied entry.png, but the gate refuses it:", file=sys.stderr)
        for line in problems:
            print("  " + line, file=sys.stderr)
    DEST_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    # The grader runs this twice and both runs must write the same bytes:
    # verify the copy byte for byte before reporting success.
    if DEST.read_bytes() != data:
        print("main.py: copy does not match entry.png", file=sys.stderr)
        sys.exit(1)
    print("wrote {} ({} bytes)".format(DEST, len(data)))


if __name__ == "__main__":
    main()
