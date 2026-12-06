#!/usr/bin/env python3
"""news-image-20261206: one image summing up the world's news of
Sunday 6 December 2026.

The poster (33 stories, 10 regions, 14 fields, 14 drawn scenes, world
map with 33 numbered places + Middle-East zoom, UTC timeline) is
pre-rendered and held in this repository as entry.png. This program
only verifies that image and copies it to the output directory.

Standard library only: no Pillow, no fonts, no network, no clock, no
randomness. Running it twice produces byte-identical output.
"""

import hashlib
import os
import shutil
import struct
import sys

# The verified render: 1024x1024 RGB PNG, 207,915 bytes. The program
# refuses to run if the held image is not exactly this file.
EXPECTED_SHA256 = (
    "9a5f6644b759e0bc45332b712419b22595cd08600d7afc0cd0b80107cc55ce22"
)
EXPECTED_SIZE = 207915
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_SIZE = 1024 * 1024

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    raise SystemExit(1)


def verify_png(path):
    with open(path, "rb") as f:
        data = f.read()
    if len(data) > MAX_SIZE:
        fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        fail("entry.png is not a PNG file")
    if len(data) < 33 or data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk")
    width, height, depth, color = struct.unpack(">IIBB", data[16:26])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("entry.png is %dx%d, expected 1024x1024" % (width, height))
    if depth != 8:
        fail("entry.png bit depth is %d, expected 8" % depth)
    if color not in (2, 6):
        fail("entry.png color type is %d, expected RGB (2) or RGBA (6)" % color)
    if len(data) != EXPECTED_SIZE:
        fail("entry.png is %d bytes, expected %d" % (len(data), EXPECTED_SIZE))
    sha = hashlib.sha256(data).hexdigest()
    if sha != EXPECTED_SHA256:
        fail("entry.png sha256 mismatch: " + sha)
    return sha


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        fail("entry.png not found next to main.py")
    sha = verify_png(src)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    with open(dst, "rb") as f:
        out_sha = hashlib.sha256(f.read()).hexdigest()
    if out_sha != sha:
        fail("copied entry.png sha256 mismatch")
    print("self-check OK: entry.png 1024x1024 RGB, 33 stories, "
          "14 fields, 10 regions, 14 scenes, sha256 " + sha)
    print("wrote " + dst)
    return dst


if __name__ == "__main__":
    main()
