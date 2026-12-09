#!/usr/bin/env python3
"""
Real-Z80 Execution, 3.58MHz MSX1 T-State FPS & Exact VBLANK-Blit Profiler,
Full E1M1 Keycard Progression, Collision Stress Test, & 5-Scene Visual Verifier
for CH-1 V3 (build/pj06_doom_ch1_v3.rom — PNT-Only VBLANK-Complete 20-30 FPS!).
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from verify_doom_ch1 import ProfilingMSX1Emu


def u16(m, a):
    return m[a] | (m[a + 1] << 8)


def state_str(emu):
    m = emu.mem
    sec = m[0xD103]
    x = u16(m, 0xD104) / 256.0
    y = u16(m, 0xD106) / 256.0
    ang = m[0xD108]
    hp = m[0xD10C]
    ammo = m[0xD10E]
    weap = m[0xD10F]
    keys = m[0xD110]
    kills = m[0xD111]
    items = m[0xD112]
    face = m[0xD119]
    dr = m[0xD11B]
    lock = m[0xD121]
    sat_cnt = m[0xD19D]
    return (f"SEC={sec} POS=({x:.2f},{y:.2f}) ANG={ang:3d} HP={hp:3d} AMMO={ammo:2d} "
            f"W={weap} K={kills}/3 I={items}/3 KEY={keys} LOCK={lock} F={face} DR={dr} SAT={sat_cnt}")


def measure_blit_tstates(emu, blit_addr):
    """Run one frame while timing exact T-states spent inside BLIT_PNT_AND_SAT (from entry to RET)."""
    start_t = emu.tstates
    in_blit = False
    blit_t0 = 0
    blit_dt = 0
    ret_sp = None
    for _ in range(300000):
        pc = emu.PC
        if not in_blit and pc == blit_addr:
            in_blit = True
            blit_t0 = emu.tstates
            ret_sp = emu.SP
        elif in_blit and emu.SP == ret_sp + 2:
            blit_dt = emu.tstates - blit_t0
            in_blit = False
        if emu.mem[pc] == 0x76:  # HALT
            emu.PC = (pc + 1) & 0xFFFF
            return True, emu.tstates - start_t, blit_dt
        emu.step()
    return False, emu.tstates - start_t, blit_dt


def main():
    # Find BLIT_PNT_AND_SAT address from fresh symbol table
    sys.path.insert(0, os.path.join(BASE_DIR, "src"))
    from build_doom_ch1_v3_rom import make_doom_ch1_v3_z80
    from z80asm import Z80Assembler
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_doom_ch1_v3.rom")
    _, _, syms = asm.assemble(make_doom_ch1_v3_z80(), rom_start=0x4000, rom_size=32768)
    blit_addr = syms["BLIT_PNT_AND_SAT"]

    with open(rom_path, "rb") as f:
        rom = f.read()
    emu = ProfilingMSX1Emu(rom)
    frame_ts = []
    blit_ts = []

    def step_frames(n, log_every=None):
        for i in range(n):
            ok, dt, bdt = measure_blit_tstates(emu, blit_addr)
            assert ok, f"HALT not reached!"
            frame_ts.append(dt)
            if bdt > 0:
                blit_ts.append(bdt)
            if log_every and (i + 1) % log_every == 0:
                print(f"    +{i+1:2d}: {state_str(emu)} | T={dt:,} (BLIT={bdt:,}T)")

    # Boot (frame 0 = one-time VDP setup)
    ok, _ = emu.run_frame_profiled()
    assert ok
    step_frames(5)
    print(f"[SCENE 1 START]   {state_str(emu)} | T={frame_ts[-1]:,} | BLIT={blit_ts[-1]:,}T")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v3_start.png"), scale=2)

    # Collision Stress Test: ram straight into South/West wall & confirm player never escapes Hangar!
    emu.keys[8] = 0xBF  # DOWN (walk backward toward South wall y=0!)
    step_frames(20)
    emu.keys[8] = 0xFF
    y_after_ram = u16(emu.mem, 0xD106) / 256.0
    assert y_after_ram >= 1.20, f"Wall clip detected on South wall! y={y_after_ram:.2f}"
    print(f"  [WALL RAM TEST] South wall blocked cleanly at y={y_after_ram:.2f} (>=1.20) -> PASS!")

    # Turn North (RIGHT x3: ang 240 -> 255 ~ North!) and walk North into S0 -> S1 -> S2 Nukage Room!
    emu.keys[8] = 0x7F  # RIGHT (+5/frame -> 240 + 15 = 255!)
    step_frames(3)
    emu.keys[8] = 0xFF

    # Center X cleanly on corridor (x=7.5..8.5) and blast S0 Barrel if in front, then march North into S2!
    emu.keys[8] = 0xDF  # UP into S0 -> S1 -> S2
    step_frames(75, log_every=25)
    emu.keys[8] = 0xFF

    # Fire Pump Shotgun [Z] in S2 Nukage Room -> Kills Cyber-Imp #1 + Explosion FX + Evil Grin!
    emu.keys[5] = 0x7F  # [Z] FIRE!
    step_frames(1)
    emu.keys[5] = 0xFF
    print(f"[SCENE 2 COMBAT]  {state_str(emu)} | T={frame_ts[-1]:,} | BLIT={blit_ts[-1]:,}T")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v3_combat.png"), scale=2)

    # Turn East (RIGHT x13 -> ang 64 = EXACT EAST!) and verify Locked Door without Red Keycard!
    emu.keys[8] = 0x7F
    step_frames(13)
    emu.keys[8] = 0xFF
    emu.keys[5] = 0xDF  # [X] USE without Red Key -> MUST STAY LOCKED!
    step_frames(1)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD11B] == 0, "Airlock Door opened without Red Keycard!"
    assert emu.mem[0xD11D] == 7, f"Expected ACCESS DENIED msg 7, got {emu.mem[0xD11D]}"
    print(f"  [KEY LOCK TEST] Locked without Red Keycard -> PASS! (DOOR={emu.mem[0xD11B]}, MSG={emu.mem[0xD11D]})")

    # Turn West (RIGHT x26 -> ang 194 ~ EXACT WEST!) & stride into S3 West Red-Key Corridor!
    # First nudge Y to ~10.5 so we enter the 1-cell corridor at y=10 cleanly!
    emu.keys[8] = 0x7F
    step_frames(26)
    emu.keys[8] = 0xFF
    # Walk slightly North/West: check current y and align to y=10.5 via strafe-right (+Y when facing West!)
    cur_y = u16(emu.mem, 0xD106) / 256.0
    if cur_y < 10.4:
        emu.keys[3] = 0xFD  # [D] Strafe Right (North when facing West!)
        step_frames(int((10.5 - cur_y) / 0.12) + 1)
        emu.keys[3] = 0xFF

    # Walk West into S3 Flicker Corridor -> shoot Imp #2 -> pick up Medkit + Red Keycard at (1.5, 10.5)!
    emu.keys[8] = 0xDF
    step_frames(30, log_every=15)
    emu.keys[8] = 0xFF
    emu.keys[5] = 0x7F  # Shoot Imp #2!
    step_frames(1)
    emu.keys[5] = 0xFF
    step_frames(3)
    print(f"[SCENE 3 FLICKER] {state_str(emu)} | T={frame_ts[-1]:,} | BLIT={blit_ts[-1]:,}T")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v3_flicker.png"), scale=2)
    emu.keys[8] = 0xDF
    step_frames(32, log_every=16)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD110] == 1, f"Failed to acquire Red Keycard in S3! {state_str(emu)}"

    # Turn East (LEFT x26 -> ang 64!) and march East across S2 to the Locked Steel Airlock Door (x=11)!
    emu.keys[8] = 0xEF
    step_frames(26)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF
    step_frames(66, log_every=22)
    emu.keys[8] = 0xFF

    # Capture Scene 4 right as we unlock S4 Steel Airlock Door with Red Keycard!
    emu.keys[5] = 0xDF  # [X] USE with Red Keycard -> Unlocks Airlock Door!
    step_frames(2)
    emu.keys[5] = 0xFF
    print(f"[SCENE 4 DOOR]    {state_str(emu)} | T={frame_ts[-1]:,} | BLIT={blit_ts[-1]:,}T")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v3_door.png"), scale=2)
    assert emu.mem[0xD11B] == 2, "Airlock Door failed to unlock!"

    # Walk through open Airlock Door into S5 Exit Reactor Chamber & trigger Victory!
    emu.keys[8] = 0xDF
    step_frames(26)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD103] == 5, f"Expected S5 Exit Chamber, got {state_str(emu)}"
    emu.keys[5] = 0xDF  # Flip Glowing Emerald Exit Switch!
    step_frames(1)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD101] == 1, "E1M1 Victory not triggered!"
    print(f"  [E1M1 CLEARED!] {state_str(emu)} | G_MODE={emu.mem[0xD101]} -> 100% PASS!")

    # Toggle [M] 16x16 Minimap!
    emu.keys[4] = 0xFB
    step_frames(1)
    emu.keys[4] = 0xFF
    step_frames(1)
    print(f"[SCENE 5 MAP]     {state_str(emu)} | T={frame_ts[-1]:,} | BLIT={blit_ts[-1]:,}T")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v3_map.png"), scale=2)

    avg_t = sum(frame_ts) / len(frame_ts)
    max_t = max(frame_ts)
    min_t = min(frame_ts)
    avg_b = sum(blit_ts) / len(blit_ts)
    max_b = max(blit_ts)
    raw_fps = 3579545.0 / avg_t
    vbl_frames = [int((t + 59658) // 59659) for t in frame_ts]
    vbl_fps = 60.0 / (sum(vbl_frames) / len(vbl_frames))
    print("-" * 82)
    print(f"V3 REAL Z80 PROFILE ({len(frame_ts)} frames): MIN={min_t:,}T ({3579545/min_t:.1f} FPS) | "
          f"AVG={avg_t:,.0f}T | MAX={max_t:,}T ({3579545/max_t:.1f} FPS)")
    print(f"V3 VBLANK-BLIT TIME: AVG={avg_b:,.0f}T | MAX={max_b:,}T (MSX1 1 VBLANK ~12,000-14,000T -> "
          f"{'100% VBLANK-COMPLETE ZERO TEARING!!' if max_b < 12000 else 'OVERFLOW'})")
    print(f"V3 MSX1 3.58MHz SPEED: Raw={raw_fps:.2f} FPS | VBLANK-synced={vbl_fps:.2f} FPS "
          f"(avg {sum(vbl_frames)/len(vbl_frames):.2f} VBLANKs/frame) | PSG writes={emu.psg_writes}")


if __name__ == "__main__":
    main()
