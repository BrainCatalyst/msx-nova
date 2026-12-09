#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 移動・経路・図形系第4弾 (5本) Real-Z80 検証 & 60.0 FPS プロファイラ
Executes ALL 5 compiled 32KB Flat ROMs on authentic MSX1 Z80 + TMS9918A emulation:
  1) pj06_pearl.rom     — PEARL 86
  2) pj06_tracks.rom    — TRACKS 86
  3) pj06_signpost.rom  — SIGNPOST 86
  4) pj06_inertia.rom   — INERTIA 86
  5) pj06_galaxies.rom  — GALAXIES 86
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

from verify_doom_ch1 import ProfilingMSX1Emu
from verify_wave11_roms import press_key, run_frames, summarize, used_bytes


def verify_pearl():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_pearl.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Lock snake-draw [Z] and draw R, R, D, L!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Draw Lock ON
    press_key(emu, 8, 0x7F, hold=2, release=5, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0x7F, hold=2, release=5, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0xBF, hold=2, release=5, ts_out=ts)  # DOWN
    press_key(emu, 8, 0xEF, hold=2, release=5, ts_out=ts)  # LEFT
    cnt = emu.mem[0xC506]
    assert cnt == 5, f"Pearl draw failed: cnt={cnt}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz4_pearl.png"), scale=2)
    summarize("PEARL 86", len(rom), used_bytes(rom), ts, emu,
              f"LineCells={cnt} DegErr={emu.mem[0xC507]} PearlErr={emu.mem[0xC508]}")


def verify_tracks():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_tracks.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Lock [Z] at (0,0) and draw RIGHT, RIGHT, DOWN!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Draw Lock ON
    press_key(emu, 8, 0x7F, hold=2, release=5, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0x7F, hold=2, release=5, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0xBF, hold=2, release=5, ts_out=ts)  # DOWN
    cnt = emu.mem[0xC508]
    assert cnt >= 4, f"Tracks draw failed: cnt={cnt}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz4_tracks.png"), scale=2)
    summarize("TRACKS 86", len(rom), used_bytes(rom), ts, emu,
              f"Tracks={cnt} ClueErr={emu.mem[0xC50A]} PathOK={emu.mem[0xC50B]}")


def verify_signpost():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_signpost.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: (0,0)=01 points RIGHT -> pick [Z], move RIGHT x3 to (3,0), link [Z] -> 02!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Pick (0,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (3,0)
    press_key(emu, 5, 0x7F, hold=2, release=5, ts_out=ts)  # [Z] Link -> 02!
    linked = emu.mem[0xC506]
    assert linked == 3, f"Signpost link failed: linked={linked}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz4_signpost.png"), scale=2)
    summarize("SIGNPOST 86", len(rom), used_bytes(rom), ts, emu,
              f"Linked={linked}/16")


def verify_inertia():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_inertia.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: Slide RIGHT from (0,0) -> collects gem at (3,0) and stops at (5,0) before wall (6,0)!
    press_key(emu, 8, 0x7F, hold=2, release=20, ts_out=ts)  # RIGHT & watch slide
    px, py = emu.mem[0xC503], emu.mem[0xC504]
    left = emu.mem[0xC508]
    assert px == 5 and py == 0 and left == 3, f"Inertia failed: pos={(px,py)}, gems_left={left}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz4_inertia.png"), scale=2)
    summarize("INERTIA 86", len(rom), used_bytes(rom), ts, emu,
              f"Pos=({px},{py}) GemsLeft={left}/{emu.mem[0xC509]}")


def verify_galaxies():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_galaxies.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: Star 1 is at (1,0). Assign '1' to (0,0) and (2,0) -> symmetric!
    press_key(emu, 0, 0xFD, hold=2, release=5, ts_out=ts)  # Key '1' at (0,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 0, 0xFD, hold=2, release=8, ts_out=ts)  # Key '1' at (2,0)
    filled = emu.mem[0xC505]
    sym = emu.mem[0xC506]
    assert filled == 8 and sym == 0, f"Galaxies failed: filled={filled}, sym_err={sym}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz4_galaxies.png"), scale=2)
    summarize("GALAXIES 86", len(rom), used_bytes(rom), ts, emu,
              f"Filled={filled}/36 SymErr={sym} ConnErr={emu.mem[0xC507]}")


def main():
    print("=" * 96)
    print("PJ06 NOVA_PUZZLE 移動・経路・図形系第4弾 (5本) Real-Z80 & 60.0 FPS 検証")
    print("=" * 96)
    verify_pearl()
    verify_tracks()
    verify_signpost()
    verify_inertia()
    verify_galaxies()
    print("=" * 96)
    print("ALL 5 NOVA_PUZZLE PATH & SPATIAL PACK 4 ROMS VERIFIED AT LOCKED 60.0 FPS!")


if __name__ == "__main__":
    main()
