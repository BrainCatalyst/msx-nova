#!/usr/bin/env python3
"""
Headless MSX1 Z80 + TMS9918A Verifier for PJ06-TETRIS V2b (Ornate + VS CPU) & V1b (Standard + VS CPU).
Verifies both ROMs with $FF cold-boot RAM:
  1. Cold-boot ($FF RAM) -> Title screen (G_STATE==0), render title PNG, assert zero OTIR (ED B3) in code
  2. Navigate cursor to CPU: (row 7), cycle NORM(1) -> HARD(2) -> EASY(0) -> NORM(1), then start VS CPU (row 3)
  3. Press C (HOLD) + run 240 frames (4s) -> verify live CPU AI stacks pieces on CPU_BOARD ($E000)
  4. Trigger 1P Tetris -> verify CPU_GARB_Q >= 4, red warning bar (tile 7) on VRAM col 31, capture VS PNG
  5. Wait for CPU lock -> verify 1-hole gray garbage rows (tile 18 x 9 + 0 x 1) rise on CPU_BOARD
  6. Test garbage canceling: set P1_GARB_Q = 6, trigger 1P Tetris -> verify P1_GARB_Q decreases (6 -> 2)
  7. Test CPU top-out (fill cols 1..8 of rows 4..5 on CPU_BOARD) -> YOU WIN!! (G_STATE==3, G_RESULT==3, VS_P1_WINS==1)
  8. Return to Title (Q), start Solo MARATHON (row 0) -> verify CFG_MODE==0, G_STATE==1
"""
import os
import sys

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(TOOLS_DIR)
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

from verify_tetris_v2 import MSX1Emu, press

# RAM addresses (shared by V1b and V2b)
RAM_BOARD   = 0xDB00
CFG_MODE    = 0xDC00
MENU_CUR    = 0xDC03
CFG_CPU_LV  = 0xDC0F
VS_P1_WINS  = 0xDC10
VS_CPU_WINS = 0xDC11
G_STATE     = 0xDD1A
G_RESULT    = 0xDD1B
G_CLR_TMR   = 0xDD30
CLR_CNT     = 0xDD31
CLR_ROWS    = 0xDD32
P1_GARB_Q   = 0xDF00
CPU_GARB_Q  = 0xDF01
GARB_DIRTY  = 0xDF02
CPU_BOARD   = 0xE000


def verify_rom(rom_filename, tag, code_limit):
    rom_path = os.path.join(BASE_DIR, "build", rom_filename)
    with open(rom_path, "rb") as f:
        rom = f.read()
    assert len(rom) == 32768, f"{tag}: expected 32768B, got {len(rom)}B"

    # Assert zero OTIR (0xED 0xB3) in code area
    otir_idx = rom[:code_limit].find(b"\xed\xb3")
    assert otir_idx == -1, f"{tag}: found forbidden OTIR (ED B3) at offset 0x{otir_idx:04X}!"

    emu = MSX1Emu(rom)
    # Cold-boot $FF RAM safety test
    emu.mem[0xC000:0xF380] = bytes([0xFF] * (0xF380 - 0xC000))

    # 1. Cold-boot -> Title screen
    for _ in range(15):
        assert emu.run_frame(), f"{tag}: ROM hung during boot!"
    assert emu.mem[G_STATE] == 0, f"{tag}: expected TITLE (0), got {emu.mem[G_STATE]}"
    assert emu.mem[CFG_CPU_LV] == 1, f"{tag}: expected default CPU_LV=1 (NORM), got {emu.mem[CFG_CPU_LV]}"
    title_png = os.path.join(BASE_DIR, "build", f"verify_{tag}_title.png")
    emu.render_screen2_png(title_png, scale=2)
    print(f"[PASS] {tag} Test 1: Cold-boot $FF RAM -> Title booted (OTIR=0, PNG={os.path.basename(title_png)})")

    # 2. Navigate to CPU: (row 7), cycle NORM(1) -> HARD(2) -> EASY(0) -> NORM(1), then select VS CPU (row 3)
    for _ in range(7):
        press(emu, 8, 6)  # DOWN x7 -> row 7 (CPU:)
    assert emu.mem[MENU_CUR] == 7, f"{tag}: expected MENU_CUR=7, got {emu.mem[MENU_CUR]}"
    for expected in (2, 0, 1):
        press(emu, 8, 7)  # RIGHT -> cycle CPU level
        assert emu.mem[CFG_CPU_LV] == expected, f"{tag}: CPU_LV expected {expected}, got {emu.mem[CFG_CPU_LV]}"
    # Move UP x4 -> row 3 (VS CPU)
    for _ in range(4):
        press(emu, 8, 5)  # UP
    assert emu.mem[MENU_CUR] == 3, f"{tag}: expected MENU_CUR=3 (VS CPU), got {emu.mem[MENU_CUR]}"
    press(emu, 8, 0)  # SPACE -> start VS CPU
    for _ in range(10):
        assert emu.run_frame(), f"{tag}: ROM hung starting VS CPU!"
    assert emu.mem[CFG_MODE] == 3 and emu.mem[G_STATE] == 1, (
        f"{tag}: expected VS CPU PLAYING (mode=3, state=1), got mode={emu.mem[CFG_MODE]}, state={emu.mem[G_STATE]}"
    )
    print(f"[PASS] {tag} Test 2: CPU difficulty cycle (NORM/HARD/EASY) & VS CPU started")

    # 3. Press C (HOLD) and run 240 frames (4s) -> verify live CPU AI stacks pieces
    press(emu, 3, 0)  # C (HOLD)
    for _ in range(240):
        assert emu.run_frame(), f"{tag}: ROM hung during VS gameplay!"
    cpu_cells = sum(1 for b in emu.mem[CPU_BOARD:CPU_BOARD + 240] if b != 0)
    assert cpu_cells > 0, f"{tag}: CPU AI did not stack any pieces on CPU_BOARD after 240F!"
    print(f"[PASS] {tag} Test 3: Live CPU AI active ({cpu_cells} cells stacked on CPU_BOARD)")

    # 4. Trigger 1P Tetris -> verify CPU_GARB_Q >= 4 & red incoming bar (tile 7) on VRAM col 31
    for r in range(20, 24):
        for c in range(10):
            emu.mem[RAM_BOARD + r * 10 + c] = 5
    emu.mem[CLR_ROWS + 0] = 20
    emu.mem[CLR_ROWS + 1] = 21
    emu.mem[CLR_ROWS + 2] = 22
    emu.mem[CLR_ROWS + 3] = 23
    emu.mem[CLR_CNT] = 4
    emu.mem[G_CLR_TMR] = 1
    for _ in range(5):
        assert emu.run_frame(), f"{tag}: ROM hung during 1P Tetris clear!"
    cpu_q = emu.mem[CPU_GARB_Q]
    assert cpu_q >= 4, f"{tag}: expected CPU_GARB_Q >= 4 after 1P Tetris, got {cpu_q}"
    bar_tile = emu.vram[0x1800 + 21 * 32 + 31]
    assert bar_tile == 7, f"{tag}: expected red warning bar tile 7 at VRAM (31,21), got {bar_tile}"
    vs_png = os.path.join(BASE_DIR, "build", f"verify_{tag}_vs.png")
    emu.render_screen2_png(vs_png, scale=2)
    print(f"[PASS] {tag} Test 4: 1P Tetris sent {cpu_q} garbage lines (VRAM bar tile={bar_tile}, PNG={os.path.basename(vs_png)})")

    # 5. Wait for CPU lock -> verify 1-hole gray garbage row (tile 18 x 9 + 0 x 1) rises on CPU_BOARD
    garb_found = False
    for _ in range(360):
        assert emu.run_frame(), f"{tag}: ROM hung waiting for CPU garbage rise!"
        row23 = list(emu.mem[CPU_BOARD + 23 * 10:CPU_BOARD + 24 * 10])
        if row23.count(18) == 9 and row23.count(0) == 1:
            garb_found = True
            break
    assert garb_found, f"{tag}: 1-hole gray garbage row (tile 18 x 9 + 0 x 1) did not rise on CPU_BOARD!"
    print(f"[PASS] {tag} Test 5: 1-hole gray garbage row rose on CPU_BOARD")

    # 6. Test garbage canceling: set P1_GARB_Q = 6, trigger 1P Tetris -> verify P1_GARB_Q decreases (6 -> 2)
    emu.mem[P1_GARB_Q] = 6
    emu.mem[GARB_DIRTY] = 1
    for r in range(20, 24):
        for c in range(10):
            emu.mem[RAM_BOARD + r * 10 + c] = 6
    emu.mem[CLR_ROWS + 0] = 20
    emu.mem[CLR_ROWS + 1] = 21
    emu.mem[CLR_ROWS + 2] = 22
    emu.mem[CLR_ROWS + 3] = 23
    emu.mem[CLR_CNT] = 4
    emu.mem[G_CLR_TMR] = 1
    for _ in range(5):
        assert emu.run_frame(), f"{tag}: ROM hung during garbage cancel!"
    p1_q_after = emu.mem[P1_GARB_Q]
    assert p1_q_after <= 2, f"{tag}: expected P1_GARB_Q <= 2 after Tetris cancel from 6, got {p1_q_after}"
    print(f"[PASS] {tag} Test 6: Garbage canceling verified (P1_GARB_Q: 6 -> {p1_q_after})")

    # 7. Test CPU top-out: fill cols 1..8 of rows 4..5 on CPU_BOARD -> YOU WIN!! (G_STATE=3, G_RESULT=3, VS_P1_WINS=1)
    for r in (4, 5):
        for c in range(1, 9):
            emu.mem[CPU_BOARD + r * 10 + c] = 5
    won = False
    for _ in range(480):
        assert emu.run_frame(), f"{tag}: ROM hung waiting for CPU top-out!"
        if emu.mem[G_STATE] == 3:
            won = True
            break
    assert won and emu.mem[G_RESULT] == 3 and emu.mem[VS_P1_WINS] == 1, (
        f"{tag}: expected YOU WIN (state=3, res=3, p1_wins=1), got state={emu.mem[G_STATE]}, "
        f"res={emu.mem[G_RESULT]}, p1_wins={emu.mem[VS_P1_WINS]}"
    )
    print(f"[PASS] {tag} Test 7: CPU top-out -> YOU WIN!! (VS_P1_WINS={emu.mem[VS_P1_WINS]})")

    # 8. Wait for result screen input lockout, then return to Title (Q), select MARATHON (row 0), press SPACE
    for _ in range(45):
        assert emu.run_frame(), f"{tag}: ROM hung on result screen!"
    press(emu, 4, 6)  # Q -> Title
    for _ in range(5):
        assert emu.run_frame(), f"{tag}: ROM hung returning to Title!"
    assert emu.mem[G_STATE] == 0, f"{tag}: Q did not return to Title (state={emu.mem[G_STATE]})"
    while emu.mem[MENU_CUR] != 0:
        press(emu, 8, 5)  # UP
    press(emu, 8, 0)  # SPACE -> start MARATHON
    for _ in range(10):
        assert emu.run_frame(), f"{tag}: ROM hung starting Solo MARATHON!"
    assert emu.mem[CFG_MODE] == 0 and emu.mem[G_STATE] == 1, (
        f"{tag}: Solo MARATHON failed (mode={emu.mem[CFG_MODE]}, state={emu.mem[G_STATE]})"
    )
    print(f"[PASS] {tag} Test 8: Solo MARATHON regression check passed (mode=0, state=1)")
    print(f"=== {tag.upper()} ALL 8/8 TESTS PASSED! ===\n")


if __name__ == "__main__":
    verify_rom("pj06_tetris_v2b.rom", "v2b", code_limit=12257)
    verify_rom("pj06_tetris_v1b.rom", "v1b", code_limit=12278)
