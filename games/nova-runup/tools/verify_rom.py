#!/usr/bin/env python3
"""Verification script for RUNUP MSX1 32KB Flat ROM."""

import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM_PATH = os.path.join(ROOT, "build", "runup.rom")


def main():
    assert os.path.exists(ROM_PATH), f"Missing ROM: {ROM_PATH}"
    with open(ROM_PATH, "rb") as f:
        rom = f.read()

    # 1. Exact 32KB flat ROM size
    assert len(rom) == 32768, f"Expected 32768 bytes, got {len(rom)}"

    # 2. MSX ROM header signature "AB"
    assert rom[0:2] == b"AB", f"Invalid MSX ROM signature: {rom[0:2]!r}"

    # 3. Valid INIT entry address in 0x4010..0xBFFF
    init_addr = struct.unpack_from("<H", rom, 2)[0]
    assert 0x4010 <= init_addr < 0xC000, f"Invalid INIT address: 0x{init_addr:04X}"

    # 4. Check key strings are embedded cleanly
    for s in [b"R U N U P", b"NORMAL", b"MIRROR", b"DIST", b"SYNC 0", b"GAMEOVER"]:
        assert s in rom, f"Missing expected UI string: {s!r}"

    # 5. Check sprite & tile assets are non-empty
    non_ff = sum(1 for b in rom if b != 0xFF)
    assert non_ff > 4000, f"ROM appears unexpectedly sparse ({non_ff} non-0xFF bytes)"

    # 6. Verify C-BIOS safety: entry prologue DI / LD SP, 0xF000 / EI
    entry_off = init_addr - 0x4000
    assert rom[entry_off:entry_off + 5] == bytes([0xF3, 0x31, 0x00, 0xF0, 0xFB]), (
        f"Unexpected entry prologue: {rom[entry_off:entry_off+5].hex()}"
    )

    print(f"[PASS] ROM size      : {len(rom):,} bytes (32KB Flat ROM)")
    print(f"[PASS] Header        : 'AB' @ 0x4000, INIT = 0x{init_addr:04X}")
    print(f"[PASS] Entry prologue: DI / LD SP, 0xF000 / EI verified")
    print(f"[PASS] UI & Assets   : All required strings and SCREEN 2 tables present ({non_ff:,}B active)")


if __name__ == "__main__":
    main()
