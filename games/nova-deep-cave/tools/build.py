#!/usr/bin/env python3
"""Build script for NOVA: HOLLOW CRYPT (MSX1 32KB Flat ROM)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import gen_assets
from z80asm import Z80Assembler


def main():
    gen_assets.main()
    src_dir = os.path.join(ROOT, 'src')
    out_rom = os.path.join(ROOT, 'build', 'nova_hollow_crypt.rom')

    asm = Z80Assembler(src_dir)
    rom = asm.assemble_file('main.asm', rom_size=32768, origin=0x4000)

    assert len(rom) == 32768, f"ROM size mismatch: {len(rom)}"
    assert rom[0:2] == b'AB', f"Invalid MSX ROM header: {rom[0:2]}"

    with open(out_rom, 'wb') as f:
        f.write(rom)
    used = asm.max_addr - 0x4000
    print(f"Built {out_rom}: {len(rom)} bytes (used {used}B / 32768B, top 0x{asm.max_addr:04X})")


if __name__ == '__main__':
    main()
