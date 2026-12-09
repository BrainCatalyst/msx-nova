#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 数学系第3弾 (5本) Real-Z80 検証 & 60.0 FPS プロファイラ
Executes ALL 5 compiled 32KB Flat ROMs on authentic MSX1 Z80 + TMS9918A emulation:
  1) pj06_unequal.rom   — UNEQUAL 86
  2) pj06_keen.rom      — KEEN 86
  3) pj06_towers.rom    — TOWERS 86
  4) pj06_range.rom     — RANGE 86
  5) pj06_dominosa.rom  — DOMINOSA 86
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

from verify_doom_ch1 import ProfilingMSX1Emu
from verify_wave11_roms import press_key, run_frames, summarize, used_bytes


def verify_unequal():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_unequal.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # (0,0) is fixed=1; move right to (1,0) and enter '2', then (2,0) enter '3'!
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 0, 0xFB, hold=2, release=4, ts_out=ts)  # Key '2' (row 0 bit 2)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 0, 0xF7, hold=2, release=5, ts_out=ts)  # Key '3' (row 0 bit 3)
    assert emu.mem[0xC5A0 + 1] == 2 and emu.mem[0xC5A0 + 2] == 3
    assert emu.mem[0xC505] == 6 and emu.mem[0xC506] == 0 and emu.mem[0xC507] == 0
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz3_unequal.png"), scale=2)
    summarize("UNEQUAL 86", len(rom), used_bytes(rom), ts, emu,
              f"Filled={emu.mem[0xC505]}/25 Dups={emu.mem[0xC506]} IneqErr={emu.mem[0xC507]}")


def verify_keen():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_keen.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Enter '1' at (0,0), '2' at (1,0), '3' at (2,0) (matches 1- cage between (1,0)&(2,0)!)
    press_key(emu, 0, 0xFD, hold=2, release=4, ts_out=ts)  # Key '1'
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 0, 0xFB, hold=2, release=4, ts_out=ts)  # Key '2'
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 0, 0xF7, hold=2, release=5, ts_out=ts)  # Key '3'
    assert emu.mem[0xC505] == 3 and emu.mem[0xC506] == 0 and emu.mem[0xC507] == 0
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz3_keen.png"), scale=2)
    summarize("KEEN 86", len(rom), used_bytes(rom), ts, emu,
              f"Filled={emu.mem[0xC505]}/16 Dups={emu.mem[0xC506]} CageErr={emu.mem[0xC507]}")


def verify_towers():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_towers.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Fill row 0 of Stage 1: [2, 1, 4, 5, 3] -> matches TOP/LEFT clues!
    keys = [0xFB, 0xFD, 0xEF, 0xDF, 0xF7]  # '2', '1', '4', '5', '3'
    for i, k in enumerate(keys):
        press_key(emu, 0, k, hold=2, release=4, ts_out=ts)
        if i < 4:
            press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)
    assert emu.mem[0xC505] == 5 and emu.mem[0xC506] == 0 and emu.mem[0xC507] == 0
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz3_towers.png"), scale=2)
    summarize("TOWERS 86", len(rom), used_bytes(rom), ts, emu,
              f"Filled={emu.mem[0xC505]}/25 Dups={emu.mem[0xC506]} ClueErr={emu.mem[0xC507]}")


def verify_range():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_range.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Move right to (1,0) and shade [Z], then move to (2,0) and mark white [X]!
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 5, 0x7F, hold=2, release=5, ts_out=ts)  # [Z] Shade (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 5, 0xDF, hold=2, release=5, ts_out=ts)  # [X] White mark (2,0)
    assert emu.mem[0xC505] == 1 and emu.mem[0xC508] == 0 and emu.mem[0xC509] == 0
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz3_range.png"), scale=2)
    summarize("RANGE 86", len(rom), used_bytes(rom), ts, emu,
              f"Shaded={emu.mem[0xC505]} CluesOK={emu.mem[0xC507]}/{emu.mem[0xC506]} AdjErr={emu.mem[0xC508]}")


def verify_dominosa():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_dominosa.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Pair (0,0)-(1,0) horizontally [Z], move to (2,0) and pair vertically [X]!
    press_key(emu, 5, 0x7F, hold=2, release=5, ts_out=ts)  # [Z] Pair H at (0,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 5, 0xDF, hold=2, release=5, ts_out=ts)  # [X] Pair V at (2,0)
    cnt = emu.mem[0xC505]
    assert cnt == 2, f"Expected DOMINO_CNT=2, got {cnt}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz3_dominosa.png"), scale=2)
    summarize("DOMINOSA 86", len(rom), used_bytes(rom), ts, emu,
              f"Pairs={cnt}/10 Unique={emu.mem[0xC507]} DupErr={emu.mem[0xC506]}")


def main():
    print("=" * 96)
    print("PJ06 NOVA_PUZZLE 数学系第3弾 (5本) Real-Z80 & 60.0 FPS 検証")
    print("=" * 96)
    verify_unequal()
    verify_keen()
    verify_towers()
    verify_range()
    verify_dominosa()
    print("=" * 96)
    print("ALL 5 NOVA_PUZZLE MATH PACK 3 ROMS VERIFIED AT LOCKED 60.0 FPS!")


if __name__ == "__main__":
    main()
