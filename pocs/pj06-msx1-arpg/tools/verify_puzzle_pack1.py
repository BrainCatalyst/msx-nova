#!/usr/bin/env python3
"""
PJ06 NOVA_PUZZLE 定番第1弾 (5本) Real-Z80 検証 & 60.0 FPS プロファイラ
Executes ALL 5 compiled 32KB Flat ROMs on authentic MSX1 Z80 + TMS9918A emulation:
  1) pj06_fifteen.rom   — FIFTEEN 86
  2) pj06_samegame.rom  — SAMEGAME 86
  3) pj06_lightup.rom   — LIGHT UP 86
  4) pj06_tents.rom     — TENTS 86
  5) pj06_sudoku.rom    — SUDOKU 86
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

from verify_doom_ch1 import ProfilingMSX1Emu
from verify_wave11_roms import press_key, run_frames, summarize, used_bytes


def u16(mem, addr):
    return mem[addr] | (mem[addr + 1] << 8)


def verify_fifteen():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_fifteen.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Move cursor adjacent to EMP_IDX (0xC505) and slide tile!
    emp = emu.mem[0xC505]
    ex, ey = emp & 3, emp >> 2
    tx = ex - 1 if ex > 0 else ex + 1
    ty = ey
    for _ in range(tx):
        press_key(emu, 8, 0x7F, hold=2, release=3, ts_out=ts)
    for _ in range(ty):
        press_key(emu, 8, 0xBF, hold=2, release=3, ts_out=ts)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] Slide!
    moves = u16(emu.mem, 0xC506)
    assert moves == 1, f"Expected MOVES=1, got {moves}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz1_fifteen.png"), scale=2)
    summarize("FIFTEEN 86", len(rom), used_bytes(rom), ts, emu,
              f"Moves={moves} InPlace={emu.mem[0xC508]}/15")


def verify_samegame():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_samegame.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Find any cell (x,y) that has a same-color right or down neighbor and pop it!
    grid = [emu.mem[0xC540 + i] for i in range(98)]
    tx, ty = 0, 0
    for y in range(7):
        for x in range(13):
            if grid[y * 14 + x] != 0 and grid[y * 14 + x] == grid[y * 14 + x + 1]:
                tx, ty = x, y
                break
        else:
            continue
        break
    for _ in range(tx):
        press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)
    for _ in range(ty):
        press_key(emu, 8, 0xBF, hold=2, release=2, ts_out=ts)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] Pop group!
    left = emu.mem[0xC505]
    score = u16(emu.mem, 0xC508)
    assert left < 98 and score > 0, f"SameGame pop failed: left={left}, score={score}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz1_samegame.png"), scale=2)
    summarize("SAMEGAME 86", len(rom), used_bytes(rom), ts, emu,
              f"Score={score} Left={left}/98 LastPop={emu.mem[0xC506]}")


def verify_lightup():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_lightup.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Place bulbs at (0,0) and (2,2) to illuminate corridors!
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Bulb at (0,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0xBF, hold=2, release=2, ts_out=ts)  # DOWN
    press_key(emu, 8, 0xBF, hold=2, release=2, ts_out=ts)  # DOWN
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] Bulb at (2,2)
    lit = emu.mem[0xC505]
    bulbs = emu.mem[0xC507]
    assert bulbs == 2 and lit > 5, f"LightUp failed: bulbs={bulbs}, lit={lit}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz1_lightup.png"), scale=2)
    summarize("LIGHT UP 86", len(rom), used_bytes(rom), ts, emu,
              f"Bulbs={bulbs} Lit={lit}/{emu.mem[0xC506]} Err={emu.mem[0xC508]}")


def verify_tents():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_tents.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Place tent at (0,0) and grass mark at (1,0), plus tent at (5,0) (valid non-touching tents for Stage 1!)
    press_key(emu, 5, 0x7F, hold=2, release=4, ts_out=ts)  # [Z] Tent at (0,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 5, 0xDF, hold=2, release=4, ts_out=ts)  # [X] Grass mark at (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (5,0)
    press_key(emu, 5, 0x7F, hold=2, release=6, ts_out=ts)  # [Z] Tent at (5,0)
    tents = emu.mem[0xC506]
    assert tents == 2, f"Tents failed: tents={tents}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz1_tents.png"), scale=2)
    summarize("TENTS 86", len(rom), used_bytes(rom), ts, emu,
              f"Tents={tents}/{emu.mem[0xC505]} AdjErr={emu.mem[0xC507]}")


def verify_sudoku():
    rom = open(os.path.join(BASE_DIR, "build", "pj06_sudoku.rom"), "rb").read()
    emu = ProfilingMSX1Emu(rom)
    ts = []
    run_frames(emu, 10)
    # Move to (2,0) which is empty in Stage 1 ("530070000") and enter '4' directly!
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (1,0)
    press_key(emu, 8, 0x7F, hold=2, release=2, ts_out=ts)  # RIGHT (2,0)
    press_key(emu, 0, 0xEF, hold=2, release=6, ts_out=ts)  # Key '4' (row 0 bit 4 = 0)!
    val = emu.mem[0xC5A0 + 2]
    filled = emu.mem[0xC505]
    assert val == 4 and filled == 31, f"Sudoku entry failed: val={val}, filled={filled}"
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_pz1_sudoku.png"), scale=2)
    summarize("SUDOKU 86", len(rom), used_bytes(rom), ts, emu,
              f"Cell(2,0)={val} Filled={filled}/81 Conflicts={emu.mem[0xC506]}")


def main():
    print("=" * 96)
    print("PJ06 NOVA_PUZZLE 定番第1弾 (5本) Real-Z80 & 60.0 FPS 検証")
    print("=" * 96)
    verify_fifteen()
    verify_samegame()
    verify_lightup()
    verify_tents()
    verify_sudoku()
    print("=" * 96)
    print("ALL 5 NOVA_PUZZLE PACK 1 ROMS VERIFIED AT LOCKED 60.0 FPS!")


if __name__ == "__main__":
    main()
