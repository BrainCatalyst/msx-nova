#!/usr/bin/env python3
"""
Build pipeline for NOVA: RAILSWITCH (MSX1 SCREEN 2 32KB Flat ROM).
Runs tools/gen_data.py -> tools/z80asm.py -> build/nova_railswitch.rom
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import gen_data
import z80asm


def main():
    os.chdir(ROOT)
    os.makedirs("build", exist_ok=True)
    os.makedirs("src", exist_ok=True)

    print("[1/2] Generating tiles, sprites, and topology-verified maps...")
    gen_data.write_data_asm("src/data.asm")

    print("[2/2] Assembling 32KB MSX1 Flat ROM...")
    asm = z80asm.Z80Assembler()
    rom, used, syms = asm.assemble("src/main.asm", rom_origin=0x4000, rom_size=32768)

    out_rom = "build/nova_railswitch.rom"
    with open(out_rom, "wb") as f:
        f.write(rom)

    # Verify standard MSX ROM header
    assert rom[0:2] == b"AB", "Invalid MSX ROM signature"
    entry = rom[2] | (rom[3] << 8)
    assert 0x4000 <= entry < 0xC000, f"Invalid entry point 0x{entry:04X}"
    assert len(rom) == 32768, f"Expected 32768B ROM, got {len(rom)}"

    print(f"SUCCESS: {out_rom} ({len(rom)}B)")
    print(f"  Entry Point : 0x{entry:04X}")
    print(f"  ROM Used    : {used} bytes / {len(rom) - used} bytes free (ROM_END=0x{0x4000 + used:04X})")


if __name__ == "__main__":
    main()
