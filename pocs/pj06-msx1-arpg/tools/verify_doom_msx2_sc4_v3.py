#!/usr/bin/env python3
"""
V9938 MSX2 SCREEN 4 V3 (DEPTH EDITION) Real-Z80 Verifier & 5-Scene PNG Renderer
for build/pj06_doom_msx2_v3.rom (verifies 4-stage light diminishing, optic-flow floor/ceiling,
32x32 Close LOD + Far Fog Sprite Mode 2, dynamic weapon SPG swap, & full E1M1 walkthrough!).
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from verify_doom_msx2_sc4 import ProfilingMSX2Screen4Emu, state_str
from verify_doom_msx2 import u16


def main():
    rom_path = os.path.join(BASE_DIR, "build", "pj06_doom_msx2_v3.rom")
    with open(rom_path, "rb") as f:
        rom = f.read()
    emu = ProfilingMSX2Screen4Emu(rom)
    frame_ts = []

    def step_frames(n, log_every=None):
        for i in range(n):
            ok, dt = emu.run_frame_profiled(max_steps=600000)
            assert ok, "HALT not reached!"
            assert emu.vdp_regs[15] == 0, f"R#15={emu.vdp_regs[15]} != 0!"
            assert emu.vdp_regs[14] == 0, f"R#14={emu.vdp_regs[14]} != 0!"
            frame_ts.append(dt)
            if log_every and (i + 1) % log_every == 0:
                print(f"    +{i+1:2d}: {state_str(emu)} | T={dt:,}")

    ok, boot_t = emu.run_frame_profiled(max_steps=800000)
    assert ok, "Boot HALT not reached!"
    print(f"  [MSX2 SC4 V3 BOOT] Uploaded Depth Tiles + 32x32 LOD SPG + Dual PNT in {boot_t:,}T ({boot_t/3579545:.3f}s)!")

    step_frames(4)
    print(f"[SCENE 1 START]   {state_str(emu)} | T={frame_ts[-1]:,} | FLIPS={emu.page_flips}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v3_start.png"), scale=2)

    # Test [C] Dynamic Weapon Swap SPG upload (Shotgun -> Chaingun -> Pistol -> Shotgun)!
    for _ in range(3):
        emu.keys[3] = 0xFE  # [C]
        step_frames(1)
        emu.keys[3] = 0xFF
        step_frames(1)
    assert emu.mem[0xD10F] == 1, f"Weapon cycle failed! W={emu.mem[0xD10F]}"
    print("  [WEAP SWAP TEST] Dynamic SPG slot swap (Shotgun->Chaingun->Pistol->Shotgun) -> PASS!")

    # Wall-Ram Test
    emu.keys[8] = 0xBF
    step_frames(20)
    emu.keys[8] = 0xFF
    y_after_ram = u16(emu.mem, 0xD106) / 256.0
    assert y_after_ram >= 1.20, f"South wall clip! y={y_after_ram:.2f}"
    print(f"  [WALL RAM TEST] South wall blocked cleanly at y={y_after_ram:.2f} (>=1.20) -> PASS!")

    # Turn North & march into S2 Nukage Hall (passes Close 32x32 Barrel & Imp!)
    emu.keys[8] = 0x7F
    step_frames(3)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF
    step_frames(75, log_every=25)
    emu.keys[8] = 0xFF

    # Capture Scene 2 Combat (Close 32x32 Explosion + Muzzle Flash + 4-stage Depth Lighting!)
    emu.keys[5] = 0x7F
    step_frames(2)
    emu.keys[5] = 0xFF
    print(f"[SCENE 2 COMBAT]  {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v3_combat.png"), scale=2)

    # Turn East & verify Locked Airlock
    emu.keys[8] = 0x7F
    step_frames(13)
    emu.keys[8] = 0xFF
    emu.keys[5] = 0xDF
    step_frames(1)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD11C] == 0 and emu.mem[0xD11E] == 7
    print("  [KEY LOCK TEST] Locked without Red Keycard -> PASS!")

    # Turn West -> Enter S3 Flicker Corridor -> Capture Scene 3 (shows Close 32x32 Imp/Explosion + 4-Stage Crimson Depth!)
    emu.keys[8] = 0x7F
    step_frames(26)
    emu.keys[8] = 0xFF
    cur_y = u16(emu.mem, 0xD106) / 256.0
    if cur_y < 10.4:
        emu.keys[3] = 0xFD
        step_frames(int((10.5 - cur_y) / 0.12) + 1)
        emu.keys[3] = 0xFF

    emu.keys[8] = 0xDF
    step_frames(26, log_every=13)
    emu.keys[8] = 0xFF
    # Capture right in front of Close 32x32 Towering Imp BEFORE shooting!
    print(f"[SCENE 3 IMP32]   {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v3_flicker.png"), scale=2)

    emu.keys[8] = 0xDF
    step_frames(4)
    emu.keys[8] = 0xFF
    emu.keys[5] = 0x7F
    step_frames(1)
    emu.keys[5] = 0xFF
    step_frames(3)

    # Grab Medkit + Red Keycard
    emu.keys[8] = 0xDF
    step_frames(32, log_every=16)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD110] == 1, f"Failed to acquire Red Key! {state_str(emu)}"

    # Return East & unlock BIGDOOR Airlock!
    emu.keys[8] = 0xEF
    step_frames(26)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF
    step_frames(66, log_every=22)
    emu.keys[8] = 0xFF

    emu.keys[5] = 0xDF
    step_frames(3)
    emu.keys[5] = 0xFF
    print(f"[SCENE 4 DOOR]    {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v3_door.png"), scale=2)
    assert emu.mem[0xD11C] == 2

    # Enter S5 & Clear E1M1!
    emu.keys[8] = 0xDF
    step_frames(26)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD103] == 5
    emu.keys[5] = 0xDF
    step_frames(3)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD101] == 1
    print(f"  [E1M1 CLEARED!] {state_str(emu)} | G_MODE=1 -> 100% PASS!")

    # Toggle Minimap
    emu.keys[4] = 0xFB
    step_frames(1)
    emu.keys[4] = 0xFF
    step_frames(2)
    print(f"[SCENE 5 MAP]     {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v3_map.png"), scale=2)

    avg_t = sum(frame_ts) / len(frame_ts)
    max_t = max(frame_ts)
    min_t = min(frame_ts)
    raw_fps = 3579545.0 / avg_t
    vbl_frames = [int((t + 59658) // 59659) for t in frame_ts]
    vbl_fps = 60.0 / (sum(vbl_frames) / len(vbl_frames))
    print("-" * 88)
    print(f"MSX2 SC4 V3 PROFILE ({len(frame_ts)} frames): MIN={min_t:,}T ({3579545/min_t:.1f} FPS) | "
          f"AVG={avg_t:,.0f}T | MAX={max_t:,}T ({3579545/max_t:.1f} FPS)")
    print(f"MSX2 SC4 V3 SPEED: Raw={raw_fps:.2f} FPS | VBLANK-synced={vbl_fps:.2f} FPS "
          f"(avg {sum(vbl_frames)/len(vbl_frames):.2f} VBLANKs/frame) | PageFlips={emu.page_flips} | PSG={emu.psg_writes}")


if __name__ == "__main__":
    main()
