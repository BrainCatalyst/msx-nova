#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 盤面操作・カラー系第5弾 (5本) Real-Z80 検証 & 60.0 FPS プロファイラ
Executes ALL 5 compiled 32KB Flat ROMs on authentic MSX1 Z80 + TMS9918A emulation:
  1) pj06_flip.rom     — FLIP 86
  2) pj06_flood.rom    — FLOOD 86
  3) pj06_sixteen.rom  — SIXTEEN 86
  4) pj06_twiddle.rom  — TWIDDLE 86
  5) pj06_cube.rom     — CUBE 86
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

from verify_doom_ch1 import ProfilingMSX1Emu
from verify_wave11_roms import press_key, run_frames, summarize, used_bytes


def verify_flip():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_flip.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    lit0 = emu.mem[0xC505]
    # Flip (0,0) -> Stage 1 first click was (0,0), so flipping (0,0) reduces LIT_CNT!
    press_key(emu, 5, 0x7F, hold=2, release=5, ts_out=ts)  # [Z] Flip (0,0)
    lit1 = emu.mem[0xC505]
    mv = emu.mem[0xC506]
    assert mv == 1 and lit1 != lit0, f"Flip failed: lit0={lit0}, lit1={lit1}, mv={mv}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz5_flip.png"), scale=2)
    summarize("FLIP 86", len(rom), used_bytes(rom), ts, emu,
              f"Lit={lit1}/25 Moves={mv}")


def verify_flood():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_flood.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    reg0 = emu.mem[0xC507]
    # Stage 1 (0,0)=1, neighbor (2,0)=2 -> press '2' (row 0, bit 2 = 0xFB)
    press_key(emu, 0, 0xFB, hold=2, release=6, ts_out=ts)
    reg1 = emu.mem[0xC507]
    mv = emu.mem[0xC505]
    assert mv == 1 and reg1 > reg0, f"Flood failed: reg0={reg0}, reg1={reg1}, mv={mv}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz5_flood.png"), scale=2)
    summarize("FLOOD 86", len(rom), used_bytes(rom), ts, emu,
              f"Region={reg1}/64 Moves={mv}/{emu.mem[0xC506]}")


def verify_sixteen():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_sixteen.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Lock [Z], shift row 0 LEFT (inverse of Stage 1's ('R', 0, 1))!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Shift Lock ON
    press_key(emu, 8, 0xEF, hold=2, release=6, ts_out=ts)  # LEFT -> shifts row 0 left!
    ok = emu.mem[0xC506]
    mv = emu.mem[0xC507]
    assert mv == 1 and ok >= 4, f"Sixteen shift failed: ok={ok}, mv={mv}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz5_sixteen.png"), scale=2)
    summarize("SIXTEEN 86", len(rom), used_bytes(rom), ts, emu,
              f"Aligned={ok}/16 Moves={mv}")


def verify_twiddle():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_twiddle.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Rotate (0,0) 2x2 block CW [Z]
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] Rotate CW
    mv = emu.mem[0xC506]
    ok = emu.mem[0xC505]
    assert mv == 1, f"Twiddle rotate failed: mv={mv}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz5_twiddle.png"), scale=2)
    summarize("TWIDDLE 86", len(rom), used_bytes(rom), ts, emu,
              f"Aligned={ok}/9 Moves={mv}")


def verify_cube():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_cube.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: start (0,0), blue tile at (1,0) -> Roll RIGHT!
    press_key(emu, 8, 0x7F, hold=2, release=6, ts_out=ts)  # RIGHT -> (1,0) picks up paint!
    px, py = emu.mem[0xC503], emu.mem[0xC504]
    paint = emu.mem[0xC505]
    assert px == 1 and py == 0 and paint == 1, f"Cube failed: pos={(px,py)}, paint={paint}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz5_cube.png"), scale=2)
    summarize("CUBE 86", len(rom), used_bytes(rom), ts, emu,
              f"Pos=({px},{py}) Faces={paint}/6")


def main():
    print("=" * 96)
    print("PJ06 NOVA_PUZZLE 盤面操作・カラー系第5弾 (5本) Real-Z80 & 60.0 FPS 検証")
    print("=" * 96)
    verify_flip()
    verify_flood()
    verify_sixteen()
    verify_twiddle()
    verify_cube()
    print("=" * 96)
    print("ALL 5 NOVA_PUZZLE PACK 5 ROMS VERIFIED AT LOCKED 60.0 FPS!")


if __name__ == "__main__":
    main()
