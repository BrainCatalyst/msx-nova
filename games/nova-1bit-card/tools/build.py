#!/usr/bin/env python3
"""
One-command build script for NOVA: CRIMSON ECLIPSE (MSX1 32KB Flat ROM).
Usage: python3 tools/build.py
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM_PATH = os.path.join(ROOT, "build", "nova_crimson_eclipse.rom")

def run(cmd):
    print("+", " ".join(cmd))
    res = subprocess.run(cmd, cwd=ROOT)
    if res.returncode != 0:
        sys.exit(res.returncode)

def main():
    run([sys.executable, "tools/gen_assets.py"])
    run([sys.executable, "tools/z80asm.py", "src/main.asm", ROM_PATH, "32768"])
    with open(ROM_PATH, "rb") as f:
        rom = f.read()
    assert len(rom) == 32768, f"Expected 32768 bytes, got {len(rom)}"
    assert rom[:2] == b"AB", f"Invalid MSX ROM signature: {rom[:2]!r}"
    init_addr = rom[2] | (rom[3] << 8)
    print(f"OK: {ROM_PATH} ({len(rom)} bytes, header='AB', INIT=0x{init_addr:04X})")

if __name__ == "__main__":
    main()
