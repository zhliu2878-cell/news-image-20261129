#!/usr/bin/env python3
"""Validate and deliver the news-image-20261129 poster.

Reads ``entry.png`` next to this script, checks that it is a real PNG of
exactly 1024x1024 pixels and at most 1 MiB, then copies it byte-for-byte
to the output path (default ``/output/entry.png``).

Usage:
    python3 main.py [--out PATH] [--verify-only]

Standard library only. A byte-for-byte copy is deterministic by
construction: two runs produce identical bytes.
"""

import argparse
import struct
import sys
from pathlib import Path

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
MAX_BYTES = 1024 * 1024
SOURCE_NAME = "entry.png"
DEFAULT_OUT = "/output/entry.png"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def validate(data):
    """Check PNG magic, dimensions (IHDR) and file size."""
    if len(data) > MAX_BYTES:
        fail(f"entry.png is {len(data)} bytes, over the 1 MiB limit")
    if data[:8] != PNG_MAGIC:
        fail("entry.png does not start with the PNG magic bytes")
    if len(data) < 24:
        fail("entry.png is too short to contain an IHDR chunk")
    if data[12:16] != b"IHDR":
        fail("entry.png has no IHDR chunk where one is expected")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail(f"entry.png is {width}x{height}, expected "
             f"{EXPECTED_WIDTH}x{EXPECTED_HEIGHT}")
    if len(data) < 12 or data[-8:-4] != b"IEND":
        fail("entry.png is missing its IEND trailer (file may be truncated)")
    return width, height


def main():
    parser = argparse.ArgumentParser(
        description="Validate entry.png and copy it to the output path.")
    parser.add_argument("--out", default=DEFAULT_OUT,
                        help="output path (default: %(default)s)")
    parser.add_argument("--verify-only", action="store_true",
                        help="only validate entry.png, do not write output")
    args = parser.parse_args()

    source = Path(__file__).resolve().parent / SOURCE_NAME
    if not source.is_file():
        fail(f"{SOURCE_NAME} not found next to main.py")

    data = source.read_bytes()
    width, height = validate(data)

    if args.verify_only:
        print(f"OK: {SOURCE_NAME} is a valid PNG, "
              f"{width}x{height}, {len(data)} bytes")
        return 0

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(f"OK: wrote {len(data)} bytes to {out} "
          f"({width}x{height} PNG, byte-for-byte copy)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
