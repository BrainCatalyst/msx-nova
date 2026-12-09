#!/usr/bin/env python3
"""
Real-Z80 Execution, 3.58MHz MSX1 T-State FPS Profiler, & 4-Scene Playtest Verifier
for CH-1 MSX-DOOM: E1M1 HANGAR 86 (build/pj06_doom_ch1.rom).
"""
import os
import sys
import struct

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))

# Import MSX1Emu without running bottom test block — load class via exec/import safely
import importlib.util

def load_msx1_emu():
    path = os.path.join(BASE_DIR, "tools", "verify_roms.py")
    with open(path, "r") as f:
        src = f.read()
    # Cut off the top-level execution block starting at `base = "`
    idx = src.find('\nbase = "')
    if idx != -1:
        src = src[:idx]
    ns = {}
    exec(src, ns)
    return ns["MSX1Emu"]

MSX1Emu = load_msx1_emu()

class ProfilingMSX1Emu(MSX1Emu):
    """MSX1Emu with MSX1 M1-wait-state Z80 T-state cycle counter."""
    def __init__(self, rom_bytes):
        super().__init__(rom_bytes)
        self.tstates = 0

    def step(self):
        pc0 = self.PC
        if pc0 < 0x4000:
            if self.handle_bios():
                self.tstates += 45  # BIOS stub call overhead
                return
        op = self.mem[pc0]
        if op == 0xF9:  # LD SP, HL (standard Z80 opcode!)
            self.SP = self.get_rp(2)
            self.PC = (pc0 + 1) & 0xFFFF
            self.tstates += 7
            return
        # Approximate authentic MSX1 (Z80 + 1 M1 wait state per opcode fetch) T-states
        if op == 0xED:
            ed = self.mem[(pc0 + 1) & 0xFFFF]
            if ed == 0xB0:  # LDIR
                bc = self.get_rp(0) or 65536
                self.tstates += bc * 23 - 5
            elif ed == 0xB3:  # OTIR
                b = self.r[0] or 256
                self.tstates += b * 23 - 5
            else:
                self.tstates += 16
        elif op in (0xDD, 0xFD):
            self.tstates += 19
        elif op == 0xCB:
            self.tstates += 10
        elif op in (0xCD, 0xC4, 0xCC, 0xD4, 0xDC, 0xE4, 0xEC, 0xF4, 0xFC):
            self.tstates += 18
        elif op in (0xC9, 0xC0, 0xC8, 0xD0, 0xD8, 0xE0, 0xE8, 0xF0, 0xF8):
            self.tstates += 11
        elif op in (0x10, 0x18, 0x20, 0x28, 0x30, 0x38, 0xC3):
            self.tstates += 12
        elif (op & 0xCF) == 0x09:  # ADD HL, dd
            self.tstates += 12
        elif (op & 0xCF) in (0xC5, 0xC1):  # PUSH / POP
            self.tstates += 12
        elif op == 0xD3:  # OUT
            self.tstates += 12
        else:
            self.tstates += 7
        super().step()

    def run_frame_profiled(self, max_steps=600000):
        t0 = self.tstates
        ok = self.run_frame(max_steps=max_steps)
        return ok, self.tstates - t0

def s16(mem, addr):
    v = mem[addr] | (mem[addr + 1] << 8)
    return v - 65536 if v >= 32768 else v

def s8(mem, addr):
    v = mem[addr]
    return v - 256 if v >= 128 else v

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
    kills = m[0xD111]
    face = m[0xD117]
    dr = m[0xD119]
    dr_ceil = s8(m, 0xCD40 + 4*8 + 1)
    pq = m[0xD151]
    return (f"SEC={sec} POS=({x},{y}) ANG={ang} EYE_Z={ez} HP={hp} AMMO={ammo} "
            f"W={weap} KILLS={kills} FACE={face} DOOR={dr}(c={dr_ceil}) PQ={pq}")

def main():
    rom_path = os.path.join(BASE_DIR, "build", "pj06_doom_ch1.rom")
    with open(rom_path, "rb") as f:
        rom = f.read()
    emu = ProfilingMSX1Emu(rom)

    frame_ts = []
    # Boot + initial 6 frames (let HUD dirty bits settle & idle glance start)
    for i in range(6):
        ok, dt = emu.run_frame_profiled()
        assert ok, f"Failed to reach HALT on boot frame {i}"
        if i >= 1:
            frame_ts.append(dt)
    print(f"[SCENE 1 START]  {state_str(emu)} | T={frame_ts[-1]:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_ch1_start.png"), scale=2)

    # Turn right ~3 frames (ang 240 -> 2 -> North!) then walk North down S0 -> S1 -> S2 Nukage Room!
    emu.keys[8] = 0x7F  # RIGHT (bit 7 = 0)
    for _ in range(3):
        ok, dt = emu.run_frame_profiled()
        assert ok
        frame_ts.append(dt)
    emu.keys[8] = 0xFF

    # Hold UP (row 8 bit 5 = 0 -> 0xDF) for 36 frames to walk North down S0 -> S1 (-12) -> S2 Nukage (-24)!
    emu.keys[8] = 0xDF
    for step in range(36):
        ok, dt = emu.run_frame_profiled()
        assert ok
        frame_ts.append(dt)
        if step in (12, 22, 30, 35):
            print(f"  walk step {step:2d}: {state_str(emu)} | T={dt:,}")
    emu.keys[8] = 0xFF

    # Fire Pump Shotgun (Z = row 5 bit 7 = 0 -> 0x7F) inside S2 Nukage Room at Barrel / Imp #1!
    emu.keys[5] = 0x7F
    ok, dt = emu.run_frame_profiled()
    assert ok
    frame_ts.append(dt)
    emu.keys[5] = 0xFF
    print(f"[SCENE 2 NUKAGE] {state_str(emu)} | T={dt:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_ch1_nukage.png"), scale=2)

    # Turn East (RIGHT x 10 frames -> ang ~62) facing Sector 4 Sliding Airlock Door!
    emu.keys[8] = 0x7F
    for _ in range(10):
        ok, dt = emu.run_frame_profiled()
        assert ok
        frame_ts.append(dt)
    emu.keys[8] = 0xFF

    # Press [X] (row 5 bit 5 = 0 -> 0xDF) to slide Airlock Door open!
    emu.keys[5] = 0xDF  # [X] USE!
    ok, dt = emu.run_frame_profiled()
    assert ok
    frame_ts.append(dt)
    emu.keys[5] = 0xFF

    # Wait 8 frames as Airlock Door slides smoothly open (-24 -> +8 -> +24), revealing S5 Exit Reactor Chamber!
    for k in range(8):
        ok, dt = emu.run_frame_profiled()
        assert ok
        frame_ts.append(dt)
    print(f"[SCENE 3 DOOR]   {state_str(emu)} | T={dt:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_ch1_door.png"), scale=2)

    # Press [M] (row 4 bit 2 = 0 -> 0xFB) to toggle Top-Down Wireframe Automap!
    emu.keys[4] = 0xFB
    ok, dt = emu.run_frame_profiled()
    assert ok
    frame_ts.append(dt)
    emu.keys[4] = 0xFF
    ok, dt = emu.run_frame_profiled()
    assert ok
    print(f"[SCENE 4 MAP]    {state_str(emu)} | T={dt:,}")
    emu.render_screen2_png(os.path.join(BASE_DIR, "build", "verify_doom_ch1_map.png"), scale=2)

    avg_t = sum(frame_ts) / len(frame_ts)
    max_t = max(frame_ts)
    min_t = min(frame_ts)
    raw_fps = 3579545.0 / avg_t
    vbl_frames = [int((t + 59658) // 59659) for t in frame_ts]
    vbl_fps = 60.0 / (sum(vbl_frames) / len(vbl_frames))
    print("-" * 72)
    print(f"REAL Z80 PROFILE ({len(frame_ts)} 3D frames): "
          f"MIN={min_t:,}T | AVG={avg_t:,.0f}T | MAX={max_t:,}T")
    print(f"MSX1 3.58MHz SPEED: Raw={raw_fps:.2f} FPS | VBLANK-synced={vbl_fps:.2f} FPS "
          f"(avg {sum(vbl_frames)/len(vbl_frames):.2f} VBLANKs/frame) | PSG writes={emu.psg_writes}")

if __name__ == "__main__":
    main()
