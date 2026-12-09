#!/usr/bin/env python3
"""Pad raw binary into a 32KB MSX2 Flat ROM (0x8000 bytes)."""
import sys

if len(sys.argv) != 3:
    print("Usage: pad_rom.py <in.bin> <out.rom>")
    sys.exit(1)

with open(sys.argv[1], "rb") as f:
    data = f.read()

if len(data) > 32768:
    print(f"ERROR: Binary exceeds 32KB ({len(data)} bytes)")
    sys.exit(1)

padded = data + bytes([0xFF] * (32768 - len(data)))
with open(sys.argv[2], "wb") as f:
    f.write(padded)

print(f"Built {sys.argv[2]} ({len(data)} / 32768 bytes used, {32768 - len(data)} bytes free)")
