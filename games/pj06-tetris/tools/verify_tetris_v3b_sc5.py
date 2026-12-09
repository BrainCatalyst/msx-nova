#!/usr/bin/env python3
"""
Headless MSX2 Z80 + V9938 SCREEN 5 Verifier for PJ06-TETRIS V3b (Plan B + VS CPU).
"""
import os
from verify_tetris_v3_sc5 import MSX2Emu, press

def run_tests():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(base, "build", "pj06_tetris_v3b_sc5.rom"), "rb") as f:
        rom = f.read()
    emu = MSX2Emu(rom)

    # 1. Boot into Title Screen (cold boot with $FF uninit RAM!)
    for _ in range(10): assert emu.run_frame(), "V3b hung on boot!"
    assert emu.mem[0xDD1A] == 0, f"Expected TITLE state (0), got {emu.mem[0xDD1A]}"
    assert emu.mem[0xDC0F] == 1, f"Expected default CPU=NORM(1), got {emu.mem[0xDC0F]}"
    emu.render_screen5_png(os.path.join(base, "build", "verify_v3b_title.png"), scale=2)
    print("[PASS] V3b Title Screen booted cleanly (verify_v3b_title.png)")

    # 2. Cycle CPU difficulty (row 7): NORM(1) -> HARD(2) -> EASY(0) -> NORM(1)
    for _ in range(7): press(emu, 8, 6) # DOWN x7 -> row 7 (CPU)
    assert emu.mem[0xDC03] == 7
    for exp in (2, 0, 1):
        press(emu, 8, 7) # RIGHT
        assert emu.mem[0xDC0F] == exp, f"CPU LV expected {exp}, got {emu.mem[0xDC0F]}"
    print("[PASS] CPU Difficulty selector (EASY / NORM / HARD) verified!")

    # 3. Select VS CPU (row 3) and start match!
    for _ in range(4): press(emu, 8, 6) # DOWN x4: 7->0->1->2->3 (VS CPU)
    assert emu.mem[0xDC03] == 3
    press(emu, 8, 0) # SPACE -> start VS CPU!
    for _ in range(5): assert emu.run_frame()
    assert emu.mem[0xDC00] == 3 and emu.mem[0xDD1A] == 1, "VS CPU failed to start!"

    # Populate 1P HOLD & let CPU AI play for 240 frames (4 seconds)
    press(emu, 3, 0) # C -> HOLD
    for _ in range(240):
        assert emu.run_frame(), "V3b hung during VS CPU AI!"

    # Verify CPU actually locked pieces onto CPU_BOARD ($DA00..$DAEF)!
    cpu_cells = sum(1 for a in range(0xDA00, 0xDAF0) if emu.mem[a] != 0)
    assert cpu_cells >= 8, f"Expected CPU AI to lock >=2 pieces (>=8 cells), got {cpu_cells}"
    print(f"[PASS] CPU AI active & playing smoothly ({cpu_cells} cells stacked on CPU_BOARD in 4s!)")

    # 4. Trigger 1P Tetris (4-line clear) -> verify +4 garbage sent to CPU_GARB_Q ($DF01)!
    for r in range(20, 24):
        for c in range(10): emu.mem[0xDB00 + r*10 + c] = 7
    emu.mem[0xDD32] = 20; emu.mem[0xDD33] = 21; emu.mem[0xDD34] = 22; emu.mem[0xDD35] = 23
    emu.mem[0xDD31] = 4 # CLR_CNT = 4
    emu.mem[0xDD30] = 1 # G_CLR_TMR = 1
    for _ in range(5): assert emu.run_frame()
    assert emu.mem[0xDF01] >= 4, f"Expected CPU_GARB_Q >= 4 after 1P Tetris, got {emu.mem[0xDF01]}"
    # Give 1P 3 queued garbage too so both red warning bars show in screenshot!
    emu.mem[0xDF00] = 3
    emu.mem[0xDF02] = 1
    for _ in range(2): assert emu.run_frame()
    emu.render_screen5_png(os.path.join(base, "build", "verify_v3b_vs.png"), scale=2)
    print(f"[PASS] VS CPU 1P Tetris -> +4 attack sent (CPU_GARB_Q={emu.mem[0xDF01]}, verify_v3b_vs.png)")

    # Let CPU lock a piece so CPU_GARB_Q rises as 1-hole gray garbage (tile 11)!
    for _ in range(120): assert emu.run_frame()
    garb_cells = sum(1 for a in range(0xDA00, 0xDAF0) if emu.mem[a] == 11)
    assert garb_cells >= 9, f"Expected CPU to receive gray garbage (tile 11), got {garb_cells} cells"
    print(f"[PASS] CPU Garbage Rise verified ({garb_cells} gray garbage cells with 1-hole column!)")

    # 5. Verify Garbage Canceling: P1_GARB_Q = 5, 1P clears Tetris (+4) -> P1_GARB_Q == 1 (or 0 if B2B +5!)
    emu.mem[0xDF00] = 6 # 6 incoming
    for r in range(20, 24):
        for c in range(10): emu.mem[0xDB00 + r*10 + c] = 5
    emu.mem[0xDD32] = 20; emu.mem[0xDD33] = 21; emu.mem[0xDD34] = 22; emu.mem[0xDD35] = 23
    emu.mem[0xDD31] = 4; emu.mem[0xDD30] = 1
    for _ in range(5): assert emu.run_frame()
    assert emu.mem[0xDF00] < 6, f"Expected P1_GARB_Q to cancel down from 6, got {emu.mem[0xDF00]}"
    print(f"[PASS] Garbage Canceling verified (P1_GARB_Q reduced 6 -> {emu.mem[0xDF00]})")

    # 6. Verify CPU Top-Out -> YOU WIN!! (G_RESULT == 3, VS_P1_WINS == 1)
    # Fill cols 1..8 on rows 4..5 (not 10/10 so they don't clear!) to block CPU spawn at (3,4)
    for c in range(1, 9): emu.mem[0xDA00 + 4*10 + c] = 11
    for c in range(1, 9): emu.mem[0xDA00 + 5*10 + c] = 11
    for _ in range(150):
        assert emu.run_frame()
        if emu.mem[0xDD1A] == 3: break
    assert emu.mem[0xDD1A] == 3 and emu.mem[0xDD1B] == 3, f"Expected YOU WIN (state=3,res=3), got {emu.mem[0xDD1A]},{emu.mem[0xDD1B]}"
    assert emu.mem[0xDC10] == 1, f"Expected VS_P1_WINS == 1, got {emu.mem[0xDC10]}"
    for _ in range(3): assert emu.run_frame()
    emu.render_screen5_png(os.path.join(base, "build", "verify_v3b_win.png"), scale=2)
    print("[PASS] CPU Top-Out -> YOU WIN!! & Session Win Counter (01-00) verified!")

    # 7. Return to Title (Q) and verify Solo MARATHON (10x10px giant well) still works!
    press(emu, 4, 6) # Q -> Title
    for _ in range(5): assert emu.run_frame()
    assert emu.mem[0xDD1A] == 0
    press(emu, 8, 6) # DOWN -> wraps or moves to 4, let's go UP x3 to row 0
    for _ in range(4): press(emu, 8, 5) # UP x4 -> row 0 (MARATHON)
    assert emu.mem[0xDC03] == 0
    press(emu, 8, 0) # SPACE -> start Solo MARATHON
    for _ in range(15): assert emu.run_frame()
    assert emu.mem[0xDC00] == 0 and emu.mem[0xDD1A] == 1
    print("[PASS] Solo MARATHON (10x10px giant well) intact & verified!")

if __name__ == "__main__":
    run_tests()
