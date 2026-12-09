#!/usr/bin/env python3
"""
Automated Z80 + TMS9918A SCREEN 2 Verifier & Playtest Suite for NOVA: DEEP CAVE PoC.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

from verify_rom import MiniMSX1, save_png


class PocMSX1(MiniMSX1):
    """Extends MiniMSX1 with RRA (0x1F) and RLA (0x17) support for full Z80 fidelity."""
    def step(self):
        op = self.mem[self.PC]
        if op == 0x1F:  # RRA
            self.steps += 1
            self.PC = (self.PC + 1) & 0xFFFF
            old_c = 1 if (self.F & 1) else 0
            new_c = self.A & 1
            self.A = ((self.A >> 1) | (old_c << 7)) & 0xFF
            self.F = (self.F & 0xFE) | new_c
            return
        if op == 0x17:  # RLA
            self.steps += 1
            self.PC = (self.PC + 1) & 0xFFFF
            old_c = 1 if (self.F & 1) else 0
            new_c = (self.A >> 7) & 1
            self.A = (((self.A << 1) & 0xFF) | old_c)
            self.F = (self.F & 0xFE) | new_c
            return
        if op in (0xDD, 0xFD) and self.mem[(self.PC + 1) & 0xFFFF] == 0x22:  # LD (nn), IX/IY
            self.steps += 1
            self.PC = (self.PC + 2) & 0xFFFF
            addr = self.fetch16()
            val = self.IX if op == 0xDD else self.IY
            if addr >= 0xC000:
                self.mem[addr] = val & 0xFF
                self.mem[(addr + 1) & 0xFFFF] = (val >> 8) & 0xFF
            return
        super().step()


def press_key(msx, row, bit, frames=2):
    msx.keys[row] = msx.keys.get(row, 0) | (1 << bit)
    for _ in range(frames):
        msx.run_frame()
    msx.keys[row] = msx.keys.get(row, 0) & ~(1 << bit)
    for _ in range(2):
        msx.run_frame()


def press_dir(msx, stick_val, steps=1):
    for _ in range(steps):
        msx.stick = stick_val
        msx.run_frame()
        msx.stick = 0
        msx.run_frame()


def main():
    rom_path = os.path.join(ROOT, 'build', 'nova_deep_cave_poc.rom')
    with open(rom_path, 'rb') as f:
        rom = f.read()

    assert len(rom) == 32768, f"ROM size must be 32768B, got {len(rom)}"
    assert rom[0:2] == b'AB', "Missing MSX 'AB' header"

    msx = PocMSX1(rom)
    for _ in range(5):
        msx.run_frame()

    # 1. Verify Title Screen
    assert msx.mem[0xC000] == 0, f"Expected ST_TITLE(0), got {msx.mem[0xC000]}"
    save_png(os.path.join(ROOT, 'build', 'poc_title.png'), 256, 192, msx.render_screen2(), scale=2)
    print("[OK] 1. Title screen rendered -> build/poc_title.png")

    # 2. Start New Run (press SPACE / trig0)
    msx.trig0 = 1
    msx.run_frame()
    msx.trig0 = 0
    for _ in range(4):
        msx.run_frame()

    assert msx.mem[0xC000] == 1, f"Expected ST_PLAY(1), got {msx.mem[0xC000]}"
    hp, mhp = msx.mem[0xC043], msx.mem[0xC044]
    mp, mmp = msx.mem[0xC045], msx.mem[0xC046]
    torch = msx.mem[0xC047]
    dk_cnt, dr_cnt, ds_cnt = msx.mem[0xC080], msx.mem[0xC081], msx.mem[0xC082]
    assert (hp, mhp, mp, mmp, torch) == (25, 25, 3, 3, 30), f"Bad init stats: {(hp, mhp, mp, mmp, torch)}"
    assert (dk_cnt, dr_cnt, ds_cnt) == (8, 5, 0), f"Bad init deck counts: {(dk_cnt, dr_cnt, ds_cnt)}"
    save_png(os.path.join(ROOT, 'build', 'poc_b1f.png'), 256, 192, msx.render_screen2(), scale=2)
    print(f"[OK] 2. B1F started: HP={hp}/{mhp} MP={mp}/{mmp} TORCH={torch} DECK={dk_cnt} DRAW={dr_cnt} DISC={ds_cnt}")

    # 3. Toggle V Detail Inspector (Row 5, bit 3)
    press_key(msx, 5, 3)
    assert msx.mem[0xC00C] == 1, "DETAIL_MODE should be 1 after pressing V"
    save_png(os.path.join(ROOT, 'build', 'poc_detail.png'), 256, 192, msx.render_screen2(), scale=2)
    press_key(msx, 5, 3)
    assert msx.mem[0xC00C] == 0, "DETAIL_MODE should be 0 after toggling V off"
    print("[OK] 3. V-Key Detail Inspector toggled & rendered -> build/poc_detail.png")

    # 4. Play a non-targeted card (GUARD or TORCH OIL) if in hand, then End Turn with SPACE
    played_any = False
    for slot_idx, (row, bit) in enumerate([(5, 7), (5, 5), (3, 0)]):
        d_idx = msx.mem[0xC083 + slot_idx]
        if d_idx != 0xFF:
            cid = msx.mem[0xC090 + d_idx] & 0x3F
            if cid in (1, 3):  # GUARD or TORCH OIL
                press_key(msx, row, bit)
                played_any = True
                break
    assert msx.mem[0xC04F] == 0, f"Playing card must NOT end turn! turns={msx.mem[0xC04F]}"
    print(f"[OK] 4. Free-action card check passed (played={played_any}, DEF={msx.mem[0xC04C]}, MP={msx.mem[0xC045]}, TRN={msx.mem[0xC04F]})")

    # 5. End Turn via SPACE (trig0)
    msx.trig0 = 1
    msx.run_frame()
    msx.trig0 = 0
    for _ in range(3):
        msx.run_frame()
    assert msx.mem[0xC04F] == 1, f"Expected TRN=1 after End Turn, got {msx.mem[0xC04F]}"
    assert msx.mem[0xC045] == 3, f"Expected MP refilled to 3, got {msx.mem[0xC045]}"
    assert msx.mem[0xC04C] == 0, f"Expected DEF reset to 0, got {msx.mem[0xC04C]}"
    assert msx.mem[0xC047] == 29, f"Expected TORCH=29, got {msx.mem[0xC047]}"
    print("[OK] 5. End Turn cycle verified (TRN=1, MP=3, DEF=0, TORCH=29)")

    # 6. Move East toward Corridor Slime so Enemy Intent Bar lights up!
    press_dir(msx, 3, steps=4)  # Stick 3 = Right
    save_png(os.path.join(ROOT, 'build', 'poc_combat.png'), 256, 192, msx.render_screen2(), scale=2)
    print(f"[OK] 6. Moved East to ({msx.mem[0xC040]},{msx.mem[0xC041]}), target_slot={msx.mem[0xC068]} -> build/poc_combat.png")

    # 7. Trigger Card Reward (F1 = Row 6, bit 5)
    press_key(msx, 6, 5)
    assert msx.mem[0xC000] == 2, f"Expected ST_REWARD(2), got {msx.mem[0xC000]}"
    save_png(os.path.join(ROOT, 'build', 'poc_reward.png'), 256, 192, msx.render_screen2(), scale=2)
    # Pick Card 0 (press Z = Row 5, bit 7)
    press_key(msx, 5, 7)
    assert msx.mem[0xC000] == 1, f"Expected ST_PLAY(1) after reward pick, got {msx.mem[0xC000]}"
    assert msx.mem[0xC080] == 9, f"Expected DECK_COUNT=9 after picking reward, got {msx.mem[0xC080]}"
    assert msx.mem[0xC04E] == 1, f"Expected P_FLOOR=1 (B2F), got {msx.mem[0xC04E]}"
    print("[OK] 7. Card Reward screen & selection verified (DECK=9, B2F) -> build/poc_reward.png")

    # 8. Advance to B3F (F1 -> SKIP), grant +50 SHARDS (F2 = Row 6, bit 6), grant Relic (F3 = Row 6, bit 7)
    press_key(msx, 6, 5)  # F1 -> Reward
    press_dir(msx, 5, steps=3)  # Down x3 -> SKIP (+10 SHARDS)
    press_key(msx, 5, 7)  # Z -> Confirm SKIP
    assert msx.mem[0xC04E] == 2, f"Expected B3F (2), got {msx.mem[0xC04E]}"
    shards_after_skip = msx.mem[0xC049] | (msx.mem[0xC04A] << 8)
    assert shards_after_skip >= 10, f"Expected >=10 SHARDS after SKIP, got {shards_after_skip}"
    press_key(msx, 6, 6)  # F2 -> +50 SHARDS
    press_key(msx, 6, 7)  # F3 -> BLUE CRYSTAL
    press_key(msx, 6, 7)  # F3 -> BROKEN SHIELD
    assert msx.mem[0xC04D] == 0x03, f"Expected relics 0x03, got 0x{msx.mem[0xC04D]:02X}"
    # Walk directly onto B3F Altar (15, 3) by moving player to (14, 3) and stepping right
    msx.mem[0xC040] = 14
    msx.mem[0xC041] = 3
    press_dir(msx, 3, steps=1)  # Step onto Altar at (15, 3)!
    assert msx.mem[0xC000] == 3, f"Expected ST_ALTAR(3), got {msx.mem[0xC000]}"
    save_png(os.path.join(ROOT, 'build', 'poc_altar.png'), 256, 192, msx.render_screen2(), scale=2)
    # Enter PURGE sub-menu (Z) -> PURGE first card (Z)
    press_key(msx, 5, 7)  # Z -> pick card to purge
    press_key(msx, 5, 7)  # Z -> purge card 0
    assert msx.mem[0xC000] == 1, f"Expected ST_PLAY(1) after purge, got {msx.mem[0xC000]}"
    assert msx.mem[0xC080] == 8, f"Expected DECK_COUNT=8 after purge, got {msx.mem[0xC080]}"
    print("[OK] 8. B3F Altar PURGE & Relics verified (DECK compressed back to 8) -> build/poc_altar.png")

    # 9. Jump to B10F Boss Arena (F4 = Row 7, bit 0)
    press_key(msx, 7, 0)
    assert msx.mem[0xC04E] == 9, f"Expected B10F (9), got {msx.mem[0xC04E]}"
    assert msx.mem[0xC400] == 1 and msx.mem[0xC404] == 70, f"Expected B10F Boss HP 70, got alive={msx.mem[0xC400]} hp={msx.mem[0xC404]}"
    # Move North 4 steps into Boss sight!
    press_dir(msx, 1, steps=4)  # Stick 1 = Up
    save_png(os.path.join(ROOT, 'build', 'poc_b10f_boss.png'), 256, 192, msx.render_screen2(), scale=2)
    print(f"[OK] 9. B10F Boss Arena verified! NOVA=({msx.mem[0xC040]},{msx.mem[0xC041]}), Boss HP={msx.mem[0xC404]}/70 -> build/poc_b10f_boss.png")

    # 10. Simulate Boss Defeat -> Verify ST_BOSS_CLEAR (RETURN vs DESCEND)
    msx.mem[0xC404] = 1  # Set Boss HP to 1
    # Place NOVA right below Boss (boss is 2x2 at 9,5 -> tiles 9..10, 5..6 -> NOVA at 9,7 facing Up)
    msx.mem[0xC040] = msx.mem[0xC402]
    msx.mem[0xC041] = msx.mem[0xC403] + 2
    press_dir(msx, 1, steps=1)  # Bump-attack Boss!
    assert msx.mem[0xC000] == 4, f"Expected ST_BOSS_CLEAR(4), got {msx.mem[0xC000]}"
    save_png(os.path.join(ROOT, 'build', 'poc_boss_clear.png'), 256, 192, msx.render_screen2(), scale=2)
    # Select RETURN TO SURFACE (Z)
    press_key(msx, 5, 7)
    assert msx.mem[0xC000] == 6, f"Expected ST_VICTORY(6), got {msx.mem[0xC000]}"
    save_png(os.path.join(ROOT, 'build', 'poc_victory.png'), 256, 192, msx.render_screen2(), scale=2)
    print("[OK] 10. B10F Boss Defeat -> Return/Descend Branch -> Victory verified!")

    # 11. Zero Stack Leak Check
    assert msx.SP == 0xF380, f"Stack leak detected! SP=0x{msx.SP:04X}"
    print(f"[PASS] All 11 PoC automated tests passed with ZERO stack leaks (SP=0x{msx.SP:04X})!")


if __name__ == '__main__':
    main()
