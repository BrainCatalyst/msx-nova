#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 領域分割・制約配置系第6弾 (5本) Real-Z80 検証 & 60.0 FPS プロファイラ
Executes ALL 5 compiled 32KB Flat ROMs on authentic MSX1 Z80 + TMS9918A emulation:
  1) pj06_unruly.rom     — UNRULY 86
  2) pj06_filling.rom    — FILLING 86
  3) pj06_rectangles.rom — RECTANGLES 86
  4) pj06_magnets.rom    — MAGNETS 86
  5) pj06_map.rom        — MAP 86
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

from verify_doom_ch1 import ProfilingMSX1Emu
from verify_wave11_roms import press_key, run_frames, summarize, used_bytes


def verify_unruly():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_unruly.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: (0,0)=1 fixed, move RIGHT to (1,0) and toggle [Z] twice -> Black (2)!
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] -> 1
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] -> 2
    filled = emu.mem[0xC505]
    trip = emu.mem[0xC506]
    bal = emu.mem[0xC507]
    assert filled == 15 and trip == 0 and bal == 0, f"Unruly failed: filled={filled}, trip={trip}, bal={bal}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz6_unruly.png"), scale=2)
    summarize("UNRULY 86", len(rom), used_bytes(rom), ts, emu,
              f"Filled={filled}/36 TripErr={trip} BalErr={bal}")


def verify_filling():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_filling.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: (0,0)=3 fixed, move RIGHT to (1,0) and press '3' (row 0, bit 3 = 0xF7)!
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 0, 0xF7, hold=2, release=6, ts_out=ts)  # Key '3'
    filled = emu.mem[0xC505]
    assert filled == 17, f"Filling failed: filled={filled}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz6_filling.png"), scale=2)
    summarize("FILLING 86", len(rom), used_bytes(rom), ts, emu,
              f"Filled={filled}/36 BadReg={emu.mem[0xC506]}")


def verify_rectangles():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_rectangles.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: (0,1)=6 -> draw rect (0,0)..(2,1) = 3x2 = 6!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Anchor (0,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 8, 0xBF, hold=2, release=2, ts_out=ts)  # DOWN (2,1)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] Draw 3x2=6!
    cov = emu.mem[0xC507]
    assert cov == 6, f"Rectangles draw failed: covered={cov}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz6_rectangles.png"), scale=2)
    summarize("RECTANGLES 86", len(rom), used_bytes(rom), ts, emu,
              f"Covered={cov}/36")


def verify_magnets():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_magnets.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: (0,0)-(0,1) domino -> press [Z] at (0,0) to set '+' / '-'!
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] -> +-
    filled = emu.mem[0xC507]
    adj = emu.mem[0xC505]
    assert filled == 2 and adj == 0, f"Magnets failed: filled={filled}, adj={adj}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz6_magnets.png"), scale=2)
    summarize("MAGNETS 86", len(rom), used_bytes(rom), ts, emu,
              f"Filled={filled}/16 AdjErr={adj} ClueErr={emu.mem[0xC506]}")


def verify_map():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_map.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Color region 0 at (0,0) with Red ('1', 0xFD), then move to (2,0) region 1 and color Blue ('2', 0xFB)
    press_key(emu, 0, 0xFD, hold=2, release=4, ts_out=ts)  # '1' Red
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 0, 0xFB, hold=2, release=6, ts_out=ts)  # '2' Blue
    reg = emu.mem[0xC505]
    adj = emu.mem[0xC506]
    assert reg == 2 and adj == 0, f"Map failed: reg={reg}, adj={adj}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz6_map.png"), scale=2)
    summarize("MAP 86", len(rom), used_bytes(rom), ts, emu,
              f"Regions={reg}/8 AdjErr={adj}")


def main():
    print("=" * 96)
    print("PJ06 NOVA_PUZZLE 領域分割・制約配置系第6弾 (5本) Real-Z80 & 60.0 FPS 検証")
    print("=" * 96)
    verify_unruly()
    verify_filling()
    verify_rectangles()
    verify_magnets()
    verify_map()
    print("=" * 96)
    print("ALL 5 NOVA_PUZZLE PACK 6 ROMS VERIFIED AT LOCKED 60.0 FPS!")


if __name__ == "__main__":
    main()
