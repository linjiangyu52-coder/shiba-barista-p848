"""Holding His Breath for the Rosetta.

Entry program for the make.fun competition "Shiba Barista Latte Art
Sprint". It writes the square picture to /output/entry.png: a red Shiba
Inu barista in a green apron, bow tie and slipping round glasses,
holding his breath over one careful pour while a crisp rosetta forms
in the big ceramic cup and the steam curls into a tiny heart.

Before writing, it checks the picture against the competition gate
(a whole JPEG, 1024 by 1024 pixels, at most 1 MiB) using only the
standard library, so a bad file fails loudly instead of scoring 0.
"""

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "artwork.jpg")
TARGET = "/output/entry.png"
MAX_BYTES = 1024 * 1024
WANT = (1024, 1024)
# Start-of-frame markers that carry the image dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from a JPEG byte string."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"lost JPEG marker sync at byte {pos}")
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xD9:
            break
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError("no start-of-frame marker found")


def check_gate(path: str) -> tuple[int, int, int]:
    """Validate the picture; return (size_bytes, width, height)."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise ValueError(f"{len(data)} bytes exceeds the 1 MiB gate")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("truncated JPEG (missing EOI marker)")
    width, height = jpeg_size(data)
    if (width, height) != WANT:
        raise ValueError(f"picture is {width}x{height}, gate wants "
                         f"{WANT[0]}x{WANT[1]}")
    return len(data), width, height


def main() -> int:
    try:
        size, width, height = check_gate(SOURCE)
    except (OSError, ValueError) as exc:
        print(f"gate check failed: {exc}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    shutil.copyfile(SOURCE, TARGET)
    print(f"wrote {TARGET}: {size} bytes, {width}x{height} JPEG, gate ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
