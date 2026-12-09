#!/usr/bin/env python3
"""Build script for RUNUP (MSX1 32KB Flat ROM)."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import gfx_data
from z80asm import Assembler


def main():
    assets_dir = os.path.join(ROOT, "build", "assets")
    pat_sz, clr_sz, spr_sz = gfx_data.build_assets(assets_dir)
    print(f"[GFX] Built SCREEN 2 assets: pat={pat_sz}B, clr={clr_sz}B, sprites={spr_sz}B")

    asm_path = os.path.join(ROOT, "src", "runup.asm")
    with open(asm_path, "r", encoding="utf-8") as f:
        source = f.read()

    asm = Assembler(base_dir=ROOT)
    code, origin, symbols = asm.assemble(source, org_default=0x4000)

    if origin != 0x4000:
        raise RuntimeError(f"Expected ROM origin 0x4000, got 0x{origin:04X}")
    if len(code) > 32768:
        raise RuntimeError(f"ROM overflow: {len(code)} bytes > 32768 bytes")

    rom = bytearray(code)
    rom.extend(b'\xFF' * (32768 - len(rom)))

    out_rom = os.path.join(ROOT, "build", "runup.rom")
    with open(out_rom, "wb") as f:
        f.write(rom)

    used = len(code)
    free = 32768 - used
    entry = symbols.get("MAIN_ENTRY", 0)
    print(f"[ROM] Built {out_rom}")
    print(f"[ROM] Size: 32,768B | Used: {used:,}B | Free: {free:,}B | Entry: 0x{entry:04X}")


if __name__ == "__main__":
    main()
