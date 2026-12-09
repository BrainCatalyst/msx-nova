#!/usr/bin/env python3
"""
NOVA: MATRIX 25 - Master Zero-Dependency Build Script
Runs gen_puzzles.py, gen_assets.py, and z80asm.py to produce build/nova_matrix25.rom (32KB).
"""

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
SRC = os.path.join(ROOT, "src", "main.asm")
BUILD = os.path.join(ROOT, "build")
ROM_OUT = os.path.join(BUILD, "nova_matrix25.rom")


def run(cmd):
    res = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True)
    if res.stdout:
        print(res.stdout.strip())
    if res.stderr:
        print(res.stderr.strip(), file=sys.stderr)
    if res.returncode != 0:
        sys.exit(res.returncode)


def main():
    os.makedirs(BUILD, exist_ok=True)
    print("[1/3] Generating 86 canonical 5x5 Hamiltonian stages...")
    run([sys.executable, os.path.join(TOOLS, "gen_puzzles.py")])

    print("[2/3] Generating MSX1 SCREEN 2 tiles, font, and sprites...")
    run([sys.executable, os.path.join(TOOLS, "gen_assets.py")])

    print("[3/3] Assembling 32KB Flat ROM...")
    sys.path.insert(0, TOOLS)
    from z80asm import Z80Assembler
    asm = Z80Assembler()
    rom, syms = asm.assemble_file(SRC)
    assert len(rom) == 32768, f"Expected 32768 bytes, got {len(rom)}"
    with open(ROM_OUT, "wb") as f:
        f.write(rom)

    rom_end = syms["ROM_END"]
    used = rom_end - 0x4000
    free = 32768 - used
    print(f"OK: Built {ROM_OUT} (32,768B | {used:,}B used / {free:,}B free | ROM_END=0x{rom_end:04X})")


if __name__ == "__main__":
    main()
