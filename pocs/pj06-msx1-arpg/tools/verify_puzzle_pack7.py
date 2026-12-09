#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 光学・推理・ネットワーク系第7弾 (5本) Real-Z80 検証 & 60.0 FPS プロファイラ
Executes ALL 5 compiled 32KB Flat ROMs on authentic MSX1 Z80 + TMS9918A emulation:
  1) pj06_netslide.rom — NETSLIDE 86
  2) pj06_palisade.rom — PALISADE 86
  3) pj06_blackbox.rom — BLACKBOX 86
  4) pj06_undead.rom   — UNDEAD 86
  5) pj06_untangle.rom — UNTANGLE 86
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

from verify_doom_ch1 import ProfilingMSX1Emu
from verify_wave11_roms import press_key, run_frames, summarize, used_bytes


def verify_netslide():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_netslide.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Lock [Z], shift row 0 LEFT!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Shift Lock ON
    press_key(emu, 8, 0xEF, hold=2, release=6, ts_out=ts)  # LEFT -> shifts row 0!
    lit = emu.mem[0xC506]
    mv = emu.mem[0xC507]
    assert mv == 1 and lit >= 1, f"Netslide failed: lit={lit}, mv={mv}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz7_netslide.png"), scale=2)
    summarize("NETSLIDE 86", len(rom), used_bytes(rom), ts, emu,
              f"Lit={lit}/16 Moves={mv}")


def verify_palisade():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_palisade.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Lock [Z], toggle wall RIGHT of (0,0), then DOWN of (0,0) -> (0,0) has 4 walls!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Wall Lock ON
    press_key(emu, 8, 0x7F, hold=2, release=5, ts_out=ts)  # RIGHT -> toggle R wall of (0,0)
    press_key(emu, 8, 0xBF, hold=2, release=6, ts_out=ts)  # DOWN -> toggle D wall of (0,0)
    w0 = emu.mem[0xC550]  # WALLS[0]
    assert (w0 & 0x0F) == 0x0F, f"Palisade wall toggle failed: w0={w0:#x}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz7_palisade.png"), scale=2)
    summarize("PALISADE 86", len(rom), used_bytes(rom), ts, emu,
              f"ClueErr={emu.mem[0xC506]} RegErr={emu.mem[0xC507]}")


def verify_blackbox():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_blackbox.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Cursor starts at top port (1,0): fire [Z], then move RIGHT to (2,0) (hits ball (1,1)!) and fire [Z]!
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Fire (1,0) -> R or 1!
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Fire (2,0) -> Hit!
    # Move DOWN into box (2,1) and place a ball guess [Z]
    press_key(emu, 8, 0xBF, hold=2, release=2, ts_out=ts)  # DOWN (2,1)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] Place ball
    p1 = emu.mem[0xC5A1]  # PORTS[1]
    p2 = emu.mem[0xC5A2]  # PORTS[2]
    gcnt = emu.mem[0xC505]
    assert p1 > 0 and p2 == 10 and gcnt == 1, f"Blackbox failed: p1={p1}, p2={p2}, gcnt={gcnt}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz7_blackbox.png"), scale=2)
    summarize("BLACKBOX 86", len(rom), used_bytes(rom), ts, emu,
              f"Port1={p1} Port2=H Balls={gcnt}/4")


def verify_undead():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_undead.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Stage 1: (0,0)='/', move RIGHT to (1,0) and press [Z] -> Ghost ('G')!
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] -> G
    cg = emu.mem[0xC507]
    assert cg == 1, f"Undead failed: cur_g={cg}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz7_undead.png"), scale=2)
    summarize("UNDEAD 86", len(rom), used_bytes(rom), ts, emu,
              f"G={cg} ClueErr={emu.mem[0xC505]}")


def verify_untangle():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_untangle.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 65)  # Wait for initial crossing + clear/dots + 24px/frame 9-edge draw + 9-frame blit!
    # Node 0 is at (0,0): pick [Z], move RIGHT to (1,0), drop [Z] -> triggers redraw + blit!
    press_key(emu, 5, 0x7F, hold=2, release=2, ts_out=ts)  # [Z] Pick Node 0
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 5, 0x7F, hold=2, release=65, ts_out=ts) # [Z] Drop Node 0 + wait draw & blit!
    nx0 = emu.mem[0xC540]
    cr = emu.mem[0xC506]
    assert nx0 == 1, f"Untangle move failed: node0_x={nx0}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz7_untangle.png"), scale=2)
    summarize("UNTANGLE 86", len(rom), used_bytes(rom), ts, emu,
              f"Node0X={nx0} Crossings={cr}")


def main():
    print("=" * 96)
    print("PJ06 NOVA_PUZZLE 光学・推理・ネットワーク系第7弾 (5本) Real-Z80 & 60.0 FPS 検証")
    print("=" * 96)
    verify_netslide()
    verify_palisade()
    verify_blackbox()
    verify_undead()
    verify_untangle()
    print("=" * 96)
    print("ALL 5 NOVA_PUZZLE PACK 7 ROMS VERIFIED AT LOCKED 60.0 FPS!")


if __name__ == "__main__":
    main()
