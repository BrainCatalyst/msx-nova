#!/usr/bin/env python3
"""Convert SDCC Intel HEX (.ihx) linked at 0x4000..0xBFFF into a 32KB MSX2 Flat ROM."""
import sys

if len(sys.argv) != 3:
    print("Usage: ihx2rom.py <in.ihx> <out.rom>")
    sys.exit(1)

BASE = 0x4000
SIZE = 0x8000  # 32KB
rom = bytearray([0xFF] * SIZE)
max_end = 0
min_start = SIZE

with open(sys.argv[1], "r", encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line.startswith(":"):
            continue
        cnt = int(line[1:3], 16)
        addr = int(line[3:7], 16)
        rectype = int(line[7:9], 16)
        if rectype == 1:
            break
        if rectype != 0:
            continue
        data = bytes.fromhex(line[9 : 9 + cnt * 2])
        for i, b in enumerate(data):
            a = addr + i
            if BASE <= a < BASE + SIZE:
                off = a - BASE
                rom[off] = b
                if off < min_start:
                    min_start = off
                if off + 1 > max_end:
                    max_end = off + 1
            else:
                print(f"ERROR: Address 0x{a:04X} outside 0x4000..0xBFFF!")
                sys.exit(1)

if rom[0:2] != b"AB":
    print(f"ERROR: Missing MSX ROM 'AB' header at 0x4000 (got {rom[0:2]!r})")
    sys.exit(1)

with open(sys.argv[2], "wb") as f:
    f.write(rom)

init_addr = rom[2] | (rom[3] << 8)
print(
    f"Built {sys.argv[2]}: {max_end} / {SIZE} bytes used "
    f"({SIZE - max_end} bytes free), Header='AB', Init=0x{init_addr:04X}"
)
