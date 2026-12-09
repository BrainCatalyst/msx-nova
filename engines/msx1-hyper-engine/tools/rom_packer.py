#!/usr/bin/env python3
"""
tools/rom_packer.py
Packs SDCC Intel HEX (.ihx) into a 32KB Plain MSX1 ROM (0x4000-0xBFFF)
or ASCII 8KB MegaROM, verifies the cartridge header ('AB'), and prints
a detailed capacity report.
"""

import argparse
import os
import sys


def parse_ihx(ihx_path: str):
    """Parse Intel HEX into a dict of {addr: byte}."""
    memory = {}
    upper_addr = 0
    with open(ihx_path, "r", encoding="ascii") as f:
        for line_no, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or not line.startswith(":"):
                continue
            byte_count = int(line[1:3], 16)
            addr = int(line[3:7], 16)
            rec_type = int(line[7:9], 16)
            data_hex = line[9 : 9 + byte_count * 2]
            if rec_type == 0x00:
                base = upper_addr + addr
                for i in range(byte_count):
                    memory[base + i] = int(data_hex[i * 2 : i * 2 + 2], 16)
            elif rec_type == 0x01:
                break
            elif rec_type == 0x02:
                upper_addr = int(data_hex, 16) << 4
            elif rec_type == 0x04:
                upper_addr = int(data_hex, 16) << 16
    return memory


def main():
    parser = argparse.ArgumentParser(description="MSX1 ROM Packer & Capacity Reporter")
    parser.add_argument("--mapper", choices=["plain32k", "ascii8"], default="plain32k")
    parser.add_argument("--input", required=True, help="Input .ihx file")
    parser.add_argument("--output", required=True, help="Output .rom file")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"ERROR: Input IHX not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    mem = parse_ihx(args.input)
    if not mem:
        print("ERROR: Empty IHX file.", file=sys.stderr)
        sys.exit(1)

    rom_base = 0x4000
    if args.mapper == "plain32k":
        rom_size = 32768
        rom_end = 0xBFFF
        rom_buf = bytearray([0xFF] * rom_size)
        used_bytes = 0
        overflow_bytes = 0
        for addr, val in mem.items():
            if rom_base <= addr <= rom_end:
                rom_buf[addr - rom_base] = val
                used_bytes += 1
            elif addr > rom_end:
                overflow_bytes += 1

        if overflow_bytes > 0:
            print(
                f"ERROR: 32KB Plain ROM overflow by {overflow_bytes} bytes! "
                "Rebuild with ROM_MAPPER_ASCII8=1.",
                file=sys.stderr,
            )
            sys.exit(1)
    else:
        # ASCII 8KB MegaROM (minimum 64KB / 8 banks, expands in 8KB units)
        max_addr = max(a for a in mem.keys() if a >= rom_base)
        total_span = max(65536, ((max_addr - rom_base + 8192) // 8192) * 8192)
        rom_size = total_span
        rom_buf = bytearray([0xFF] * rom_size)
        used_bytes = 0
        for addr, val in mem.items():
            if addr >= rom_base and (addr - rom_base) < rom_size:
                rom_buf[addr - rom_base] = val
                used_bytes += 1

    # Verify MSX cartridge header ('A', 'B' at 0x4000..0x4001)
    if rom_buf[0] != 0x41 or rom_buf[1] != 0x42:
        print(
            f"WARNING: Missing MSX 'AB' cartridge header at 0x4000 "
            f"(got {rom_buf[0]:02X} {rom_buf[1]:02X}).",
            file=sys.stderr,
        )

    os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)
    with open(args.output, "wb") as f:
        f.write(rom_buf)

    free_bytes = rom_size - used_bytes
    pct = (used_bytes / rom_size) * 100.0
    print("=" * 56)
    print(f"MSX1 ROM Packer Report ({args.mapper.upper()})")
    print("=" * 56)
    print(f"  Output File : {args.output}")
    print(f"  ROM Size    : {rom_size:6d} bytes ({rom_size // 1024} KB)")
    print(f"  Used Space  : {used_bytes:6d} bytes ({pct:5.1f}%)")
    print(f"  Free Space  : {free_bytes:6d} bytes")
    print("=" * 56)


if __name__ == "__main__":
    main()
