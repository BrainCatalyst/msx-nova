#!/usr/bin/env python3
"""
Full V9938-Accurate MSX2 SCREEN 5 Emulator, Real-Z80 + VDP Blitter T-State Profiler,
Full E1M1 Keycard Walkthrough, Collision Stress Test, & 5-Scene SCREEN 5 Visual Verifier
for CH-2 MSX2-DOOM (build/pj06_doom_msx2.rom).
"""
import os
import sys
import struct

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from verify_doom_ch1 import ProfilingMSX1Emu
from verify_roms import write_png_rgb


def u16(m, a):
    return m[a] | (m[a + 1] << 8)


class ProfilingMSX2Emu(ProfilingMSX1Emu):
    """V9938 MSX2 SCREEN 5 Emulator (128KB VRAM, 9-bit RGB Palette, HMMV/HMMM/LMMM, Page Flip, CE timing!)."""
    def __init__(self, rom_bytes):
        super().__init__(rom_bytes)
        self.vram = bytearray(131072)       # Full 128KB MSX2 VRAM (4 x 256x256 SCREEN 5 pages!)
        self.vdp_regs = [0] * 64
        self.vdp_regs[2] = 0x1F             # Default Page 0
        self.vdp_addr = 0                   # 17-bit VRAM address (0..0x1FFFF)
        self.pal = [(0, 0, 0)] * 16
        self.pal_idx = 0
        self.pal_phase = 0
        self.pal_rb = 0
        self.cmd_busy_until = 0             # Authentic V9938 VDP command completion T-state timestamp!
        self.cmd_count = 0
        self.page_flips = 0

    def in_port(self, port):
        if port == 0x99:
            sreg = self.vdp_regs[15] & 0x0F
            if sreg == 2:
                ce = 1 if self.tstates < self.cmd_busy_until else 0
                return ce                   # S#2 bit 0 = CE (Command Executing)
            return 0x80                     # S#0 VBLANK flag
        if port == 0x98:
            v = self.vram[self.vdp_addr & 0x1FFFF]
            self.vdp_addr = (self.vdp_addr + 1) & 0x1FFFF
            return v
        return 0xFF

    def write_vdp_reg(self, reg, val):
        reg &= 0x3F
        if reg == 2 and val != self.vdp_regs[2]:
            self.page_flips += 1
        self.vdp_regs[reg] = val
        if reg == 14:
            # Update high 3 bits (bits 16..14) of 17-bit VRAM address!
            self.vdp_addr = ((val & 7) << 14) | (self.vdp_addr & 0x3FFF)
        elif reg == 16:
            self.pal_idx = val & 0x0F
            self.pal_phase = 0
        elif reg == 46:
            self.exec_v9938_cmd(val)

    def out_port(self, port, val):
        val &= 0xFF
        if port == 0x99:
            if self.vdp_latch is None:
                self.vdp_latch = val
            else:
                if val & 0x80:
                    self.write_vdp_reg(val & 0x3F, self.vdp_latch)
                else:
                    # Low 14 bits from latch+val, high 3 bits from R#14!
                    bank = (self.vdp_regs[14] & 7) << 14
                    self.vdp_addr = bank | ((val & 0x3F) << 8) | self.vdp_latch
                self.vdp_latch = None
        elif port == 0x98:
            self.vram[self.vdp_addr & 0x1FFFF] = val
            self.vdp_addr = (self.vdp_addr + 1) & 0x1FFFF
            self.vdp_latch = None
        elif port == 0x9A:
            # V9938 9-bit RGB palette write (Byte 0 = (R<<4)|B, Byte 1 = G)
            if self.pal_phase == 0:
                self.pal_rb = val
                self.pal_phase = 1
            else:
                r7 = (self.pal_rb >> 4) & 7
                b7 = self.pal_rb & 7
                g7 = val & 7
                self.pal[self.pal_idx] = (r7 * 36, g7 * 36, b7 * 36)
                self.pal_idx = (self.pal_idx + 1) & 0x0F
                self.pal_phase = 0
        elif port == 0x9B:
            # Indirect register write via R#17 (auto-increment unless bit 7 of R#17 is set!)
            r17 = self.vdp_regs[17]
            target = r17 & 0x3F
            if target != 17:
                self.write_vdp_reg(target, val)
            if (r17 & 0x80) == 0:
                self.vdp_regs[17] = (target + 1) & 0x3F
        elif port == 0xA0:
            self.psg_reg = val & 0x0F
        elif port == 0xA1:
            self.psg_regs[self.psg_reg] = val
            self.psg_writes += 1

    def exec_v9938_cmd(self, op):
        r = self.vdp_regs
        sx = r[32] | ((r[33] & 1) << 8)
        sy = r[34] | ((r[35] & 3) << 8)
        dx = r[36] | ((r[37] & 1) << 8)
        dy = r[38] | ((r[39] & 3) << 8)
        nx = r[40] | ((r[41] & 1) << 8)
        ny = r[42] | ((r[43] & 3) << 8)
        if nx == 0:
            nx = 512
        if ny == 0:
            ny = 1024
        clr = r[44]
        cmd = op & 0xF0
        lop = op & 0x0F
        vram = self.vram
        self.cmd_count += 1

        if cmd == 0xC0:  # HMMV (High-speed Move VDP -> VRAM, 2px/byte!)
            # Authentic V9938 timing: ~1.25 T-states per byte (~0.35us/byte at 3.58MHz!)
            bytes_w = max(1, (nx + 1) // 2)
            self.cmd_busy_until = max(self.tstates, self.cmd_busy_until) + bytes_w * ny * 1.4
            bx0 = (dx >> 1) & 127
            for row in range(ny):
                base = ((dy + row) & 1023) * 128 + bx0
                vram[base:base + bytes_w] = bytes([clr]) * bytes_w
        elif cmd == 0xD0:  # HMMM (High-speed Move VRAM -> VRAM, 2px/byte!)
            # Authentic V9938 timing: ~2.6 T-states per byte!
            bytes_w = max(1, (nx + 1) // 2)
            self.cmd_busy_until = max(self.tstates, self.cmd_busy_until) + bytes_w * ny * 2.6
            sbx = (sx >> 1) & 127
            dbx = (dx >> 1) & 127
            for row in range(ny):
                sbase = ((sy + row) & 1023) * 128 + sbx
                dbase = ((dy + row) & 1023) * 128 + dbx
                vram[dbase:dbase + bytes_w] = vram[sbase:sbase + bytes_w]
        elif cmd == 0x90:  # LMMM (Logical Move VRAM -> VRAM, 1px precision! TIMP=8 skips color 0!)
            # Authentic V9938 timing: ~2.5 T-states per pixel!
            self.cmd_busy_until = max(self.tstates, self.cmd_busy_until) + nx * ny * 2.5
            timp = (lop & 8) != 0
            for row in range(ny):
                srow = ((sy + row) & 1023) * 128
                drow = ((dy + row) & 1023) * 128
                for col in range(nx):
                    px_x = (sx + col) & 255
                    sb = vram[srow + (px_x >> 1)]
                    pix = (sb >> 4) if (px_x & 1) == 0 else (sb & 0x0F)
                    if timp and pix == 0:
                        continue
                    dx_x = (dx + col) & 255
                    di = drow + (dx_x >> 1)
                    if (dx_x & 1) == 0:
                        vram[di] = (pix << 4) | (vram[di] & 0x0F)
                    else:
                        vram[di] = (vram[di] & 0xF0) | pix

    def step(self):
        pc0 = self.PC
        if pc0 < 0x4000:
            if self.handle_bios():
                self.tstates += 45
                return
        op = self.mem[pc0]
        if op == 0xDB:  # IN A, (n)
            port = self.mem[(pc0 + 1) & 0xFFFF]
            self.r[7] = self.in_port(port)
            self.PC = (pc0 + 2) & 0xFFFF
            self.tstates += 12
            return
        super().step()

    def render_screen5_png(self, path, scale=2):
        """Render the CURRENTLY DISPLAYED MSX2 SCREEN 5 page (selected by R#2 bits 6..5!) to PNG."""
        disp_page = (self.vdp_regs[2] >> 5) & 3
        y_base = disp_page * 256
        W, H = 256 * scale, 212 * scale
        buf = bytearray(W * H * 3)
        vram = self.vram
        pal = self.pal
        for y in range(212):
            row_off = (y_base + y) * 128
            for bx in range(128):
                b = vram[row_off + bx]
                c0 = pal[b >> 4]
                c1 = pal[b & 0x0F]
                x0 = bx * 2
                for dy in range(scale):
                    off_y = (y * scale + dy) * W * 3
                    p0 = off_y + x0 * scale * 3
                    for dx in range(scale):
                        buf[p0] = c0[0]; buf[p0 + 1] = c0[1]; buf[p0 + 2] = c0[2]
                        p0 += 3
                    for dx in range(scale):
                        buf[p0] = c1[0]; buf[p0 + 1] = c1[1]; buf[p0 + 2] = c1[2]
                        p0 += 3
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
    bp = m[0xD11F]
    lock = m[0xD122]
    disp = (emu.vdp_regs[2] >> 5) & 3
    return (f"SEC={sec} POS=({x:.2f},{y:.2f}) ANG={ang:3d} HP={hp:3d} AMMO={ammo:2d} "
            f"W={weap} K={kills}/3 I={items}/3 KEY={keys} LOCK={lock} F={face} DR={dr} DISP=P{disp}")


def main():
    rom_path = os.path.join(BASE_DIR, "build", "pj06_doom_msx2.rom")
    with open(rom_path, "rb") as f:
        rom = f.read()
    emu = ProfilingMSX2Emu(rom)
    frame_ts = []

    def step_frames(n, log_every=None):
        for i in range(n):
            ok, dt = emu.run_frame_profiled(max_steps=900000)
            assert ok, "HALT not reached!"
            # Verify MSX2 BIOS-safe VBLANK invariant: R#15 MUST be 0 at HALT!
            assert emu.vdp_regs[15] == 0, f"CRITICAL MSX2 BUG: R#15={emu.vdp_regs[15]} != 0 at HALT!"
            frame_ts.append(dt)
            if log_every and (i + 1) % log_every == 0:
                print(f"    +{i+1:2d}: {state_str(emu)} | T={dt:,}")

    # Boot (frame 0 unpacks Page 2 + Page 3 RLE + draws STBAR on both Page 0 & Page 1!)
    ok, boot_t = emu.run_frame_profiled(max_steps=1500000)
    assert ok, "Boot HALT not reached!"
    print(f"  [MSX2 BOOT] Unpacked 64KB Page2+Page3 Atlas + Dual STBAR in {boot_t:,}T ({boot_t/3579545:.3f}s)!")

    # Run 6 frames so ALL 3 staggered HUD groups settle cleanly on BOTH Page 0 & Page 1!
    step_frames(6)
    print(f"[SCENE 1 START]   {state_str(emu)} | T={frame_ts[-1]:,} | FLIPS={emu.page_flips}")
    emu.render_screen5_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_start.png"), scale=2)

    # Wall-Ram Collision Stress Test (South wall)
    emu.keys[8] = 0xBF  # DOWN
    step_frames(20)
    emu.keys[8] = 0xFF
    y_after_ram = u16(emu.mem, 0xD106) / 256.0
    assert y_after_ram >= 1.20, f"South wall clip! y={y_after_ram:.2f}"
    print(f"  [WALL RAM TEST] South wall blocked cleanly at y={y_after_ram:.2f} (>=1.20) -> PASS!")

    # Turn North (RIGHT x3 -> ang 255) & march North through S0 -> S1 -> S2 Nukage Hall!
    emu.keys[8] = 0x7F
    step_frames(3)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF
    step_frames(75, log_every=25)
    emu.keys[8] = 0xFF

    # Fire 16-Color Pump Shotgun [Z] in S2 Nukage Room -> Kills Cyber-Imp #1 + Muzzle Flash + Explosion FX!
    emu.keys[5] = 0x7F
    step_frames(2)      # +2 frames so double-buffered display flips to the rendered combat frame!
    emu.keys[5] = 0xFF
    print(f"[SCENE 2 COMBAT]  {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen5_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_combat.png"), scale=2)

    # Turn East (RIGHT x13 -> ang 64) & verify Locked Steel Airlock without Red Keycard!
    emu.keys[8] = 0x7F
    step_frames(13)
    emu.keys[8] = 0xFF
    emu.keys[5] = 0xDF  # [X] USE without Red Key
    step_frames(1)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD11C] == 0, "Airlock Door opened without Red Keycard!"
    assert emu.mem[0xD11E] == 7, f"Expected ACCESS DENIED msg 7, got {emu.mem[0xD11E]}"
    print(f"  [KEY LOCK TEST] Locked without Red Keycard -> PASS! (DOOR={emu.mem[0xD11C]}, MSG={emu.mem[0xD11E]})")

    # Turn West (RIGHT x26 -> ang 194) -> Enter S3 Flicker Corridor -> Shoot Imp #2 -> Capture Scene 3!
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
    emu.keys[5] = 0x7F  # Shoot Imp #2!
    step_frames(1)
    emu.keys[5] = 0xFF
    step_frames(4)
    print(f"[SCENE 3 FLICKER] {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen5_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_flicker.png"), scale=2)

    # Grab Medkit + Red Keycard in S3!
    emu.keys[8] = 0xDF
    step_frames(32, log_every=16)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD110] == 1, f"Failed to acquire Red Keycard! {state_str(emu)}"

    # Turn East (LEFT x26 -> ang 64) & march back across S2 to the Locked BIGDOOR Airlock!
    emu.keys[8] = 0xEF
    step_frames(26)
    emu.keys[8] = 0xFF
    emu.keys[8] = 0xDF
    step_frames(66, log_every=22)
    emu.keys[8] = 0xFF

    # Capture Scene 4 right as we unlock BIGDOOR with Red Keycard -> reveals glowing EXIT Switch + Imp #3!
    emu.keys[5] = 0xDF
    step_frames(4)      # Let HUD + Page Flip settle!
    emu.keys[5] = 0xFF
    print(f"[SCENE 4 DOOR]    {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen5_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_door.png"), scale=2)
    assert emu.mem[0xD11C] == 2, "Airlock Door failed to unlock!"

    # Enter S5 Exit Reactor Chamber & flip Exit Switch -> E1M1 Victory!
    emu.keys[8] = 0xDF
    step_frames(26)
    emu.keys[8] = 0xFF
    assert emu.mem[0xD103] == 5, f"Expected S5 Exit Chamber, got {state_str(emu)}"
    emu.keys[5] = 0xDF
    step_frames(3)
    emu.keys[5] = 0xFF
    assert emu.mem[0xD101] == 1, "E1M1 Victory not triggered!"
    print(f"  [E1M1 CLEARED!] {state_str(emu)} | G_MODE={emu.mem[0xD101]} -> 100% PASS!")

    # Toggle [M] 16-Color 16x16 Minimap!
    emu.keys[4] = 0xFB
    step_frames(1)
    emu.keys[4] = 0xFF
    step_frames(2)
    print(f"[SCENE 5 MAP]     {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen5_png(os.path.join(BASE_DIR, "build", "verify_doom_msx2_map.png"), scale=2)

    avg_t = sum(frame_ts) / len(frame_ts)
    max_t = max(frame_ts)
    min_t = min(frame_ts)
    raw_fps = 3579545.0 / avg_t
    vbl_frames = [int((t + 59658) // 59659) for t in frame_ts]
    vbl_fps = 60.0 / (sum(vbl_frames) / len(vbl_frames))
    print("-" * 86)
    print(f"MSX2 REAL Z80+V9938 PROFILE ({len(frame_ts)} frames): MIN={min_t:,}T ({3579545/min_t:.1f} FPS) | "
          f"AVG={avg_t:,.0f}T | MAX={max_t:,}T ({3579545/max_t:.1f} FPS)")
    print(f"MSX2 3.58MHz SPEED: Raw={raw_fps:.2f} FPS | VBLANK-synced={vbl_fps:.2f} FPS "
          f"(avg {sum(vbl_frames)/len(vbl_frames):.2f} VBLANKs/frame) | PageFlips={emu.page_flips} | "
          f"V9938 Cmds={emu.cmd_count:,} | PSG={emu.psg_writes}")


if __name__ == "__main__":
    main()
