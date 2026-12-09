#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE ロジック系第2弾 (5本) Real-Z80 検証 & 60.0 FPS プロファイラ
Executes ALL 5 compiled 32KB Flat ROMs on authentic MSX1 Z80 + TMS9918A emulation:
  1) pj06_hitori.rom   — HITORI 86
  2) pj06_slant.rom    — SLANT 86
  3) pj06_bridges.rom  — BRIDGES 86
  4) pj06_mosaic.rom   — MOSAIC 86
  5) pj06_net.rom      — NET 86
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

from verify_doom_ch1 import ProfilingMSX1Emu
from verify_wave11_roms import press_key, run_frames, summarize, used_bytes


def u16(mem, addr):
    return mem[addr] | (mem[addr + 1] << 8)


def verify_hitori():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_hitori.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Shade (0,0), move right to (1,0) & shade -> triggers adjacent error, then unshade & mark safe [X]!
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Shade (0,0)
    assert emu.mem[0xC505] == 1, f"Expected SHADE_CNT=1, got {emu.mem[0xC505]}"
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT -> (1,0)
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Shade (1,0)
    assert emu.mem[0xC507] == 1, f"Expected ADJ_ERR=1, got {emu.mem[0xC507]}"
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Unshade (1,0)
    press_key(emu, 5, 0xDF, hold=2, release=5, ts_out=ts)  # [X] Safe Mark (1,0)
    assert emu.mem[0xC507] == 0 and emu.mem[0xC570 + 1] == 2
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz2_hitori.png"), scale=2)
    summarize("HITORI 86", len(rom), used_bytes(rom), ts, emu,
              f"Shaded={emu.mem[0xC505]} Dups={emu.mem[0xC506]} AdjErr={emu.mem[0xC507]}")


def verify_slant():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_slant.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Place '/' at (0,0), '\' at (1,0), '/' at (1,1), '\' at (0,1) -> diamond loop!
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # (0,0) -> '/'
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # '/'
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # '\'
    press_key(emu, 8, 0xBF, hold=2, release=2, ts_out=ts)  # DOWN (1,1)
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # '/'
    press_key(emu, 8, 0xEF, hold=2, release=2, ts_out=ts)  # LEFT (0,1)
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # '/'
    press_key(emu, 5, 0x7F, hold=2, release=5, ts_out=ts)  # '\'
    assert emu.mem[0xC505] == 4 and emu.mem[0xC506] == 1, f"Slant loop check failed: cnt={emu.mem[0xC505]}, loop={emu.mem[0xC506]}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz2_slant.png"), scale=2)
    summarize("SLANT 86", len(rom), used_bytes(rom), ts, emu,
              f"Slants={emu.mem[0xC505]}/36 LoopErr={emu.mem[0xC506]} ClueErr={emu.mem[0xC507]}")


def verify_bridges():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_bridges.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Lock island at (0,0), link RIGHT to (0,3), then lock (0,0) again & link DOWN to (3,0)!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Lock (0,0)
    press_key(emu, 8, 0x7F, hold=2, release=5, ts_out=ts)  # RIGHT -> bridge x1
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Lock (0,0)
    press_key(emu, 8, 0xBF, hold=2, release=5, ts_out=ts)  # DOWN -> bridge x1
    deg0 = emu.mem[0xC600]
    assert deg0 == 2, f"Expected DEG_NOW[0]=2, got {deg0}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz2_bridges.png"), scale=2)
    summarize("BRIDGES 86", len(rom), used_bytes(rom), ts, emu,
              f"Deg(0,0)={deg0} IslOK={emu.mem[0xC507]}/{emu.mem[0xC506]} Conn={emu.mem[0xC508]}")


def verify_mosaic():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_mosaic.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Shade (0,0), (1,0), (2,0) & mark (3,0) white!
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Shade (0,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Shade (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Shade (2,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 5, 0xDF, hold=2, release=5, ts_out=ts)  # [X] White dot (3,0)
    sh = emu.mem[0xC507]
    assert sh == 3, f"Expected SHADE_CNT=3, got {sh}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz2_mosaic.png"), scale=2)
    summarize("MOSAIC 86", len(rom), used_bytes(rom), ts, emu,
              f"Shaded={sh} CluesOK={emu.mem[0xC506]}/{emu.mem[0xC505]}")


def verify_net():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_net.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Rotate server (2,2) CW and neighbor (3,2) CW!
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Rotate CW at (2,2)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT -> (3,2)
    press_key(emu, 5, 0x7F, hold=2, release=5, ts_out=ts)  # [Z] Rotate CW at (3,2)
    moves = u16(emu.mem, 0xC507)
    pwr = emu.mem[0xC505]
    assert moves == 2 and pwr >= 1, f"Net failed: moves={moves}, pwr={pwr}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz2_net.png"), scale=2)
    summarize("NET 86", len(rom), used_bytes(rom), ts, emu,
              f"Moves={moves} Powered={pwr}/36 Loop={emu.mem[0xC506]}")


def main():
    print("=" * 96)
    print("PJ06 NOVA_PUZZLE ロジック系第2弾 (5本) Real-Z80 & 60.0 FPS 検証")
    print("=" * 96)
    verify_hitori()
    verify_slant()
    verify_bridges()
    verify_mosaic()
    verify_net()
    print("=" * 96)
    print("ALL 5 NOVA_PUZZLE LOGIC PACK 2 ROMS VERIFIED AT LOCKED 60.0 FPS!")


if __name__ == "__main__":
    main()
