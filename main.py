#!/usr/bin/env python3
"""Entry program for make.fun's news-image-20261129 bounty (Python 3.13, stdlib only).

The picture is entry.png beside this file — a front page summing up the world
news of Sunday 29 November 2026, drawn by make_image.py. This program copies
it to the output directory as entry.png:

    python3 main.py                       # writes /output/entry.png
    MAKEFUN_OUTPUT_DIR=out python3 main.py

It runs with no network and no inputs, so two runs write the same bytes.
After copying, it checks the picture against the gate's limits (a whole PNG
or JPEG, at most 1 MiB and 1024x1024 pixels) and names any it is past on
stderr, so a local run shows a problem before the entry is submitted.
"""

import os
import shutil
import struct
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
PICTURE = HERE / "entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def picture_size(data: bytes):
    """(width, height) from a PNG's IHDR or a JPEG's frame header, else None."""
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if len(data) >= 3 and data[:3] == b"\xff\xd8\xff":
        at = 2
        while at + 9 <= len(data) and data[at] == 0xFF:
            marker = data[at + 1]
            if marker == 0xFF:
                at += 1
            elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
                at += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height, width = struct.unpack(">HH", data[at + 5:at + 9])
                return width, height
            elif marker in (0xD9, 0xDA):
                return None
            else:
                at += 2 + struct.unpack(">H", data[at + 2:at + 4])[0]
    return None


def png_whole(data: bytes) -> bool:
    """True when every PNG chunk is present with a correct checksum, through IEND."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return False
    at = 8
    while at + 12 <= len(data):
        length, kind = struct.unpack(">I", data[at:at + 4])[0], data[at + 4:at + 8]
        end = at + 12 + length
        if end > len(data):
            return False
        if zlib.crc32(data[at + 4:at + 8 + length]) & 0xFFFFFFFF != \
                struct.unpack(">I", data[end - 4:end])[0]:
            return False
        if kind == b"IEND":
            return end == len(data)
        at = end
    return False


def refusals(path: Path):
    """One line per gate limit the picture is past; empty when it is within them."""
    data = path.read_bytes()
    found = []
    if len(data) > MAX_BYTES:
        found.append(f"picture cap: {path.name} is {len(data):,} bytes (max {MAX_BYTES:,})")
    size = picture_size(data)
    if size is None:
        found.append(f"picture: {path.name} is neither a PNG nor a JPEG whose size can be read")
    elif size[0] > MAX_SIDE or size[1] > MAX_SIDE or size[0] < 1 or size[1] < 1:
        found.append(f"picture cap: {path.name} is {size[0]}x{size[1]} pixels (max {MAX_SIDE}x{MAX_SIDE})")
    if size is not None and data[:8] == b"\x89PNG\r\n\x1a\n" and not png_whole(data):
        found.append(f"picture: {path.name} is a truncated or corrupt PNG")
    return found


def main() -> int:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    shutil.copyfile(PICTURE, target)
    problems = refusals(PICTURE)
    for line in problems:
        print(f"main.py: copied entry.png, but the gate refuses it: {line}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
