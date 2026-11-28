#!/usr/bin/env python3
"""Melody in Frame entry program (make.fun program/v1 harness).

Copies the pre-rendered entry image (entry.png, next to this script) to
$MAKEFUN_OUTPUT_DIR/entry.png after validating it against the competition
gate: a whole PNG, exactly 1024x1024, at most 1 MiB. The copy is verified
byte-identical by SHA-256 so a truncated write fails loudly instead of
submitting a broken image.

Stdlib only, no randomness, no network, no side effects beyond the single
output file. The image itself is rendered deterministically by render.py.
"""

import hashlib
import os
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1 << 20  # 1 MiB, the competition gate cap

OUTPUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
HERE = Path(__file__).resolve().parent
SOURCE = HERE / "entry.png"


def fail(msg):
    print(f"melody-in-frame: {msg}", file=sys.stderr)
    raise SystemExit(1)


def main():
    if not SOURCE.is_file():
        fail(f"missing {SOURCE}")

    data = SOURCE.read_bytes()
    if len(data) > MAX_BYTES:
        fail(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_MAGIC):
        fail("entry.png does not start with the PNG magic bytes")
    # IHDR is the first chunk: 8 magic + 4 length + 4 type, then w/h.
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"entry.png is {width}x{height}, expected {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")

    out_dir = Path(OUTPUT_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)

    if hashlib.sha256(target.read_bytes()).hexdigest() != hashlib.sha256(data).hexdigest():
        fail("copied entry.png does not match the source")

    print(f"melody-in-frame: wrote {target} ({len(data)} bytes, {width}x{height})")


if __name__ == "__main__":
    main()
