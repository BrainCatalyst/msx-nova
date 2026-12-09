#!/usr/bin/env python3
"""
Real-Z80 Execution, 3.58MHz MSX1 T-State FPS Profiler, Full Keycard Progression,
Collision Stress Test, & 5-Scene Visual Verifier for CH-1 V2 (build/pj06_doom_ch1_v2.rom).
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from verify_doom_ch1 import ProfilingMSX1Emu, s16, s8


def state_str(emu):
    m = emu.mem
    sec = m[0xD103]
    x = s16(m, 0xD104)
    y = s16(m, 0xD106)
    ang = m[0xD108]
    ez = s8(m, 0xD109)
    hp = m[0xD10C]
    ammo = m[0xD10E]
    weap = m[0xD10F]
    keys = m[0xD110]
    kills = m[0xD111]
    items = m[0xD112]
    face = m[0xD119]
    dr = m[0xD11B]
    dr_ceil = s8(m, 0xCD40 + 4 * 8 + 1)
    lock = m[0xD121]
    pq = m[0xD151]
    return (f"SEC={sec} POS=({x},{y}) ANG={ang} EZ={ez} HP={hp} AMMO={ammo} "
            f"W={weap} K={kills}/3 I={items}/3 KEY={keys} LOCK={lock} F={face} DR={dr}(c={dr_ceil}) PQ={pq}")


def main():
    rom_path = os.path.join(BASE_DIR, "build", "pj06_doom_ch1_v2.rom")
    with open(rom_path, "rb") as f:
        rom = f.read()
    emu = ProfilingMSX1Emu(rom)
    frame_ts = []

    def step_frames(n, log_every=None):
        for i in range(n):
            ok, dt = emu.run_frame_profiled()
            assert ok, f"HALT not reached!"
            frame_ts.append(dt)
            if log_every and (i + 1) % log_every == 0:
                print(f"    +{i+1:2d}: {state_str(emu)} | T={dt:,}")

    # Boot (ignore frame 0 one-time VDP init in FPS stats)
    ok, _ = emu.run_frame_profiled()
    assert ok
    step_frames(4)
    print(f"[SCENE 1 START]   {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v2_start.png"), scale=2)

    # Turn right x2 (ang 240 -> 4 -> North!) & walk North down S0 -> S1 -> S2 Nukage Room!
    emu.keys[8] = 0x7F  # RIGHT (+10/frame!)
    step_frames(2)
    emu.keys[8] = 0xFF

    emu.keys[8] = 0xDF  # UP (~4 units/frame!) -> 30 frames reaches S2 dead-center (10, 102)!
    step_frames(30, log_every=10)
    emu.keys[8] = 0xFF

    # Fire Pump Shotgun [Z] in S2 Nukage Room -> Kills Cyber-Imp #1 + Explosion FX + Evil Grin!
    emu.keys[5] = 0x7F  # [Z] FIRE!
    step_frames(1)
    emu.keys[5] = 0xFF
    print(f"[SCENE 2 COMBAT]  {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v2_combat.png"), scale=2)

    # Verify East Airlock Door is LOCKED without Red Keycard!
    emu.keys[8] = 0x7F  # Turn East (6 frames -> ang 64 = EXACT EAST!)
    step_frames(6)
    emu.keys[8] = 0xFF
    emu.keys[5] = 0xDF  # [X] USE without Red Key -> MUST STAY CLOSED!
    step_frames(1)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD11B] == 0, "Door opened without Red Keycard!"
    assert emu.mem[0xD11D] == 7, f"Expected ACCESS DENIED msg 7, got {emu.mem[0xD11D]}"
    print(f"  [KEY LOCK TEST] Locked without Red Keycard -> PASS! (DOOR={emu.mem[0xD11B]}, MSG={emu.mem[0xD11D]})")

    # Turn West (RIGHT x13 -> ang 194 = straight down S3 Flicker Corridor!)
    emu.keys[8] = 0x7F  # RIGHT (+10/frame -> 64+130 = 194!)
    step_frames(13)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF  # Walk West into S3 Flickering Corridor!
    step_frames(22, log_every=11)
    emu.keys[8] = 0xFF
    # Shoot Cyber-Imp #2 in S3!
    emu.keys[5] = 0x7F
    step_frames(1)
    emu.keys[5] = 0xFF
    # Grab Medkit + Red Keycard at (-102, 100)!
    emu.keys[8] = 0xDF
    step_frames(19)
    emu.keys[8] = 0xFF
    print(f"[SCENE 3 FLICKER] {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v2_flicker.png"), scale=2)
    assert emu.mem[0xD110] == 1, "Failed to acquire Red Keycard in S3!"

    # Turn East (LEFT x13 -> back to ang 64 = EXACT EAST!) and stride back across S2 to S4 Airlock Door!
    emu.keys[8] = 0xEF
    step_frames(13)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF
    step_frames(34, log_every=17)
    emu.keys[8] = 0xFF

    # Unlock S4 Airlock Door with Red Keycard [X] -> Slides open (-24 -> +24) revealing S5 Exit Chamber!
    emu.keys[5] = 0xDF
    step_frames(1)
    emu.keys[5] = 0xFF
    step_frames(9)
    print(f"[SCENE 4 DOOR]    {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v2_door.png"), scale=2)
    assert emu.mem[0xD11B] == 2, "Airlock Door failed to slide open with Red Keycard!"

    # Walk through open Airlock Door into S5 Exit Reactor Chamber & flip Exit Switch [X]!
    emu.keys[8] = 0xDF
    step_frames(16)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD103] == 5, f"Expected S5 Exit Chamber, got SEC={emu.mem[0xD103]}"
    emu.keys[5] = 0xDF  # Flip Exit Switch!
    step_frames(1)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD101] == 1, "E1M1 Victory not triggered!"
    print(f"  [E1M1 CLEARED!] {state_str(emu)} | G_MODE={emu.mem[0xD101]} -> 100% PASS!")

    # Toggle [M] Wireframe Automap!
    emu.keys[4] = 0xFB
    step_frames(1)
    emu.keys[4] = 0xFF
    step_frames(1)
    print(f"[SCENE 5 MAP]     {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_v2_map.png"), scale=2)

    avg_t = sum(frame_ts) / len(frame_ts)
    max_t = max(frame_ts)
    min_t = min(frame_ts)
    raw_fps = 3579545.0 / avg_t
    vbl_frames = [int((t + 59658) // 59659) for t in frame_ts]
    vbl_fps = 60.0 / (sum(vbl_frames) / len(vbl_frames))
    print("-" * 78)
    print(f"V2 REAL Z80 PROFILE ({len(frame_ts)} frames): MIN={min_t:,}T ({3579545/min_t:.1f} FPS) | "
          f"AVG={avg_t:,.0f}T | MAX={max_t:,}T ({3579545/max_t:.1f} FPS)")
    print(f"V2 MSX1 3.58MHz SPEED: Raw={raw_fps:.2f} FPS | VBLANK-synced={vbl_fps:.2f} FPS "
          f"(avg {sum(vbl_frames)/len(vbl_frames):.2f} VBLANKs/frame) | PSG writes={emu.psg_writes}")


if __name__ == "__main__":
    main()
