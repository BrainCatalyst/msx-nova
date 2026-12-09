#!/usr/bin/env python3
"""
Full V9938-Accurate MSX2 SCREEN 4 (GRAPHIC 3 + SPRITE MODE 2) Emulator,
Real-Z80 T-State + VBLANK-Lockstep Profiler, Full E1M1 Keycard Walkthrough,
Collision Stress Test, & 5-Scene SCREEN 4 Visual Verifier
for CH-2 V2 MSX2-DOOM SCREEN 4 Edition (build/pj06_doom_msx2_v2.rom).
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from verify_doom_msx2 import ProfilingMSX2Emu, u16
from verify_roms import write_png_rgb


class ProfilingMSX2Screen4Emu(ProfilingMSX2Emu):
    """V9938 SCREEN 4 (Graphic 3) + Sprite Mode 2 (8 sprites/line, per-scanline SCT, R#2 PNT Page Flip!)."""
    def __init__(self, rom_bytes):
        super().__init__(rom_bytes)
        self.vdp_regs[2] = 0x06             # Default SCREEN 4 PNT = $1800
        self.vdp_regs[5] = 0x3F             # Default SCREEN 4 SAT = $1E00, SCT = $1C00
        self.vdp_regs[6] = 0x07             # Default SCREEN 4 SPG = $3800

    def render_screen4_png(self, path, scale=2):
        """Render the CURRENTLY DISPLAYED MSX2 SCREEN 4 (Graphic 3) PNT + Sprite Mode 2 to PNG."""
        r = self.vdp_regs
        pnt_base = (r[2] & 0x7F) << 10      # R#2 bits 6..0 * $0400 ($1800 or $4000!)
        pgt_base = (r[4] & 0x3C) << 11      # $0000
        ct_base = ((r[10] & 7) << 14) | ((r[3] & 0x80) << 6)  # $2000
        spg_base = (r[6] & 0x3F) << 11      # $3800
        # Sprite Mode 2 SAT & SCT:
        sat_base = ((r[11] & 3) << 15) | ((r[5] & 0xFC) << 7)  # $1E00 for R#5=$3F
        sct_base = sat_base & (~0x0200)                         # $1C00!
        bd_col = r[7] & 0x0F
        spr_on = (r[8] & 0x02) == 0

        W0, H0 = 256, 192
        fb = [bd_col] * (W0 * H0)
        vram = self.vram

        # 1) Render 32x24 Graphic 3 (SCREEN 4) Background Tiles from CURRENT PNT!
        for row in range(24):
            bank = row >> 3
            pgt_b = pgt_base + bank * 0x800
            ct_b = ct_base + bank * 0x800
            for col in range(32):
                ch = vram[(pnt_base + row * 32 + col) & 0x1FFFF]
                p_off = pgt_b + ch * 8
                c_off = ct_b + ch * 8
                for ly in range(8):
                    bits = vram[(p_off + ly) & 0x1FFFF]
                    cb = vram[(c_off + ly) & 0x1FFFF]
                    fg = (cb >> 4) & 0x0F
                    bg = cb & 0x0F
                    y = row * 8 + ly
                    base = y * 256 + col * 8
                    for lx in range(8):
                        c = fg if (bits & (0x80 >> lx)) else bg
                        fb[base + lx] = bd_col if c == 0 else c

        # 2) Render V9938 Sprite Mode 2 (up to 32 sprites, 8 per scanline, per-scanline SCT, Y=$D8 terminator!)
        if spr_on:
            sprites = []
            for idx in range(32):
                a = sat_base + idx * 4
                sy = vram[a & 0x1FFFF]
                if sy == 0xD8:              # CRITICAL Sprite Mode 2 Terminator!
                    break
                sx = vram[(a + 1) & 0x1FFFF]
                pat = vram[(a + 2) & 0x1FFFF] & 0xFC  # 16x16 ignores bits 1..0
                y_top = (sy + 1) if sy < 240 else (sy - 255)
                sprites.append((idx, y_top, sx, pat))

            for y in range(192):
                line_drawn = 0
                pix_owner = [None] * 256    # Track drawn pixels for exact Sprite Mode 2 priority + CC=1 OR!
                row_off = y * 256
                for idx, y_top, sx, pat in sprites:
                    dy = y - y_top
                    if dy < 0 or dy >= 16:
                        continue
                    line_drawn += 1
                    if line_drawn > 8:      # Authentic V9938 8-sprites-per-scanline hardware limit!
                        break
                    sc = vram[(sct_base + idx * 16 + dy) & 0x1FFFF]
                    col = sc & 0x0F
                    cc = (sc & 0x40) != 0
                    ec = (sc & 0x80) != 0
                    if col == 0:
                        continue
                    x0 = sx - 32 if ec else sx
                    b_left = vram[(spg_base + pat * 8 + dy) & 0x1FFFF]
                    b_right = vram[(spg_base + pat * 8 + 16 + dy) & 0x1FFFF]
                    bits16 = (b_left << 8) | b_right
                    for lx in range(16):
                        if (bits16 & (0x8000 >> lx)) == 0:
                            continue
                        px = x0 + lx
                        if 0 <= px < 256:
                            if pix_owner[px] is None:
                                fb[row_off + px] = col
                                pix_owner[px] = col
                            elif cc:
                                # Authentic V9938 CC=1 OR-color mixing!
                                fb[row_off + px] = (pix_owner[px] | col) & 0x0F
                                pix_owner[px] = fb[row_off + px]

        # 3) Convert Palette Indices via Custom 9-bit RGB Palette -> Scaled RGB PNG!
        W, H = W0 * scale, H0 * scale
        buf = bytearray(W * H * 3)
        pal = self.pal
        for y in range(H0):
            for x in range(W0):
                r8, g8, b8 = pal[fb[y * W0 + x] & 0x0F]
                for dy in range(scale):
                    off = ((y * scale + dy) * W + x * scale) * 3
                    for dx in range(scale):
                        buf[off] = r8; buf[off + 1] = g8; buf[off + 2] = b8
                        off += 3
        write_png_rgb(path, W, H, buf)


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
    dr = m[0xD11C]
    lock = m[0xD122]
    scnt = m[0xD180]
    pnt = (emu.vdp_regs[2] & 0x7F) << 10
    return (f"SEC={sec} POS=({x:.2f},{y:.2f}) ANG={ang:3d} HP={hp:3d} AMMO={ammo:2d} "
            f"W={weap} K={kills}/3 I={items}/3 KEY={keys} LOCK={lock} SPR={scnt:2d} F={face} DR={dr} PNT=${pnt:04X}")


def main():
    rom_path = os.path.join(BASE_DIR, "build", "pj06_doom_msx2_v2.rom")
    with open(rom_path, "rb") as f:
        rom = f.read()
    emu = ProfilingMSX2Screen4Emu(rom)
    frame_ts = []

    def step_frames(n, log_every=None):
        for i in range(n):
            ok, dt = emu.run_frame_profiled(max_steps=600000)
            assert ok, "HALT not reached!"
            assert emu.vdp_regs[15] == 0, f"R#15={emu.vdp_regs[15]} != 0 at HALT!"
            assert emu.vdp_regs[14] == 0, f"R#14={emu.vdp_regs[14]} != 0 at HALT!"
            frame_ts.append(dt)
            if log_every and (i + 1) % log_every == 0:
                print(f"    +{i+1:2d}: {state_str(emu)} | T={dt:,}")

    # Boot
    ok, boot_t = emu.run_frame_profiled(max_steps=800000)
    assert ok, "Boot HALT not reached!"
    print(f"  [MSX2 SC4 BOOT] Uploaded Bank0/1/2 + SPG + Dual PNT in {boot_t:,}T ({boot_t/3579545:.3f}s)!")

    # Settle 4 frames so all 3 HUD groups & PNT flip settle!
    step_frames(4)
    print(f"[SCENE 1 START]   {state_str(emu)} | T={frame_ts[-1]:,} | FLIPS={emu.page_flips}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v2_start.png"), scale=2)

    # Wall-Ram Collision Test (South wall)
    emu.keys[8] = 0xBF
    step_frames(20)
    emu.keys[8] = 0xFF
    y_after_ram = u16(emu.mem, 0xD106) / 256.0
    assert y_after_ram >= 1.20, f"South wall clip! y={y_after_ram:.2f}"
    print(f"  [WALL RAM TEST] South wall blocked cleanly at y={y_after_ram:.2f} (>=1.20) -> PASS!")

    # Turn North & march into S2 Nukage Hall!
    emu.keys[8] = 0x7F
    step_frames(3)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF
    step_frames(75, log_every=25)
    emu.keys[8] = 0xFF

    # Fire 32x32 Multi-Color Pump Shotgun [Z] -> Kills Imp #1 + Muzzle Flash + Explosion!
    emu.keys[5] = 0x7F
    step_frames(2)
    emu.keys[5] = 0xFF
    print(f"[SCENE 2 COMBAT]  {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v2_combat.png"), scale=2)

    # Turn East & verify Locked Airlock without Red Keycard!
    emu.keys[8] = 0x7F
    step_frames(13)
    emu.keys[8] = 0xFF
    emu.keys[5] = 0xDF
    step_frames(1)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD11C] == 0, "Door opened without Red Key!"
    assert emu.mem[0xD11E] == 7, f"Expected MSG 7, got {emu.mem[0xD11E]}"
    print(f"  [KEY LOCK TEST] Locked without Red Keycard -> PASS! (DOOR=0, MSG=7)")

    # Turn West -> Enter S3 Flicker Corridor -> Shoot Imp #2 -> Capture Scene 3!
    emu.keys[8] = 0x7F
    step_frames(26)
    emu.keys[8] = 0xFF
    cur_y = u16(emu.mem, 0xD106) / 256.0
    if cur_y < 10.4:
        emu.keys[3] = 0xFD
        step_frames(int((10.5 - cur_y) / 0.12) + 1)
        emu.keys[3] = 0xFF

    emu.keys[8] = 0xDF
    step_frames(30, log_every=15)
    emu.keys[8] = 0xFF
    emu.keys[5] = 0x7F
    step_frames(1)
    emu.keys[5] = 0xFF
    step_frames(3)
    print(f"[SCENE 3 FLICKER] {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v2_flicker.png"), scale=2)

    # Grab Medkit + Red Keycard!
    emu.keys[8] = 0xDF
    step_frames(32, log_every=16)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD110] == 1, f"Failed to acquire Red Key! {state_str(emu)}"

    # Turn East & march back to BIGDOOR Airlock!
    emu.keys[8] = 0xEF
    step_frames(26)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF
    step_frames(66, log_every=22)
    emu.keys[8] = 0xFF

    # Unlock BIGDOOR with Red Keycard -> Reveals glowing EXIT Switch + Imp #3!
    emu.keys[5] = 0xDF
    step_frames(3)
    emu.keys[5] = 0xFF
    print(f"[SCENE 4 DOOR]    {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v2_door.png"), scale=2)
    assert emu.mem[0xD11C] == 2, "Door failed to unlock!"

    # Enter S5 Exit Chamber & clear E1M1!
    emu.keys[8] = 0xDF
    step_frames(26)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD103] == 5, f"Expected S5, got {state_str(emu)}"
    emu.keys[5] = 0xDF
    step_frames(3)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD101] == 1, "Victory not triggered!"
    print(f"  [E1M1 CLEARED!] {state_str(emu)} | G_MODE=1 -> 100% PASS!")

    # Toggle [M] 16-Color Minimap!
    emu.keys[4] = 0xFB
    step_frames(1)
    emu.keys[4] = 0xFF
    step_frames(2)
    print(f"[SCENE 5 MAP]     {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen4_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_v2_map.png"), scale=2)

    avg_t = sum(frame_ts) / len(frame_ts)
    max_t = max(frame_ts)
    min_t = min(frame_ts)
    raw_fps = 3579545.0 / avg_t
    vbl_frames = [int((t + 59658) // 59659) for t in frame_ts]
    vbl_fps = 60.0 / (sum(vbl_frames) / len(vbl_frames))
    print("-" * 88)
    print(f"MSX2 SC4 REAL Z80 PROFILE ({len(frame_ts)} frames): MIN={min_t:,}T ({3579545/min_t:.1f} FPS) | "
          f"AVG={avg_t:,.0f}T | MAX={max_t:,}T ({3579545/max_t:.1f} FPS)")
    print(f"MSX2 SC4 3.58MHz SPEED: Raw={raw_fps:.2f} FPS | VBLANK-synced={vbl_fps:.2f} FPS "
          f"(avg {sum(vbl_frames)/len(vbl_frames):.2f} VBLANKs/frame) | PageFlips={emu.page_flips} | PSG={emu.psg_writes}")


if __name__ == "__main__":
    main()
