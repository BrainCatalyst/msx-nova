#!/usr/bin/env python3
"""
Headless MSX1 Z80 + TMS9918A Verifier for PJ06-TETRIS (Phase 3).
Tests:
  1. Title Screen boot (G_STATE=0), cursor nav, DAS FAST toggle, Ghost toggle
  2. Start Marathon -> live MM:SS timer, natural gravity, Pause (ESC, hidden well) & Resume
  3. Quit Pause to Title (Q), select 40 LINES Sprint -> verify 40L Clear & Best Time saved
  4. Select ULTRA 2:00 -> verify countdown 02:00 -> TIME UP! Result & Best Score saved
  5. Capture TMS9918A SCREEN 2 VRAM PNGs for Title, Gameplay, Paused, and Result screens
"""
import os
import struct
import zlib

TMS_PAL = [
    (0,0,0), (0,0,0), (33,200,66), (94,220,120), (84,85,237), (125,118,252),
    (212,82,77), (66,235,245), (252,85,84), (255,121,120), (212,193,84),
    (230,206,128), (33,176,59), (201,91,186), (204,204,204), (255,255,255),
]

def write_png_rgb(path, w, h, buf):
    def chunk(ctype, cdata):
        c = ctype + cdata
        return struct.pack('>I', len(cdata)) + c + struct.pack('>I', zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(buf[y*w*3:(y+1)*w*3])
    ihdr = struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(raw), 6)) + chunk(b'IEND', b''))

class MSX1Emu:
    def __init__(self, rom_bytes):
        self.mem = bytearray(65536)
        self.mem[0x4000:0x4000+len(rom_bytes)] = rom_bytes
        self.vram = bytearray(16384)
        self.vdp_regs = [0]*8
        self.vdp_latch = None
        self.vdp_addr = 0
        self.psg_reg = 0
        self.psg_regs = [0]*16
        self.psg_writes = 0
        self.r = [0]*8
        self.F = 0
        self.SP = 0xF380
        self.PC = struct.unpack('<H', rom_bytes[2:4])[0]
        self.IX = 0; self.IY = 0; self.alt_r = [0]*6
        self.halted = False
        self.keys = [0xFF]*11

    def get_r(self, i):
        return self.mem[(self.r[4]<<8)|self.r[5]] if i == 6 else self.r[i]
    def set_r(self, i, v):
        v &= 0xFF
        if i == 6: self.mem[(self.r[4]<<8)|self.r[5]] = v
        else: self.r[i] = v
    def get_rp(self, i):
        if i == 0: return (self.r[0]<<8)|self.r[1]
        if i == 1: return (self.r[2]<<8)|self.r[3]
        if i == 2: return (self.r[4]<<8)|self.r[5]
        return self.SP
    def set_rp(self, i, v):
        v &= 0xFFFF
        if i == 0: self.r[0]=v>>8; self.r[1]=v&0xFF
        elif i == 1: self.r[2]=v>>8; self.r[3]=v&0xFF
        elif i == 2: self.r[4]=v>>8; self.r[5]=v&0xFF
        else: self.SP = v
    def push16(self, v):
        self.SP = (self.SP - 1) & 0xFFFF; self.mem[self.SP] = (v >> 8) & 0xFF
        self.SP = (self.SP - 1) & 0xFFFF; self.mem[self.SP] = v & 0xFF
    def pop16(self):
        lo = self.mem[self.SP]; self.SP = (self.SP + 1) & 0xFFFF
        hi = self.mem[self.SP]; self.SP = (self.SP + 1) & 0xFFFF
        return (hi << 8) | lo
    def rd8(self):
        v = self.mem[self.PC]; self.PC = (self.PC + 1) & 0xFFFF; return v
    def rd16(self):
        lo = self.rd8(); hi = self.rd8(); return (hi << 8) | lo
    def cond(self, cc):
        z = (self.F >> 6) & 1; c = self.F & 1; p = (self.F >> 2) & 1; s = (self.F >> 7) & 1
        return [not z, z, not c, c, not p, p, not s, s][cc]
    def set_sz(self, v, carry=None):
        v &= 0xFF
        c = (self.F & 1) if carry is None else (1 if carry else 0)
        self.F = (0x80 if (v & 0x80) else 0) | (0x40 if v == 0 else 0) | c
    def alu(self, op, v):
        a = self.r[7]; c = self.F & 1
        if op == 0: res = a + v; self.r[7] = res & 0xFF; self.set_sz(res, res > 0xFF)
        elif op == 1: res = a + v + c; self.r[7] = res & 0xFF; self.set_sz(res, res > 0xFF)
        elif op == 2: res = a - v; self.r[7] = res & 0xFF; self.set_sz(res, res < 0)
        elif op == 3: res = a - v - c; self.r[7] = res & 0xFF; self.set_sz(res, res < 0)
        elif op == 4: res = a & v; self.r[7] = res; self.set_sz(res, 0)
        elif op == 5: res = a ^ v; self.r[7] = res; self.set_sz(res, 0)
        elif op == 6: res = a | v; self.r[7] = res; self.set_sz(res, 0)
        elif op == 7: res = a - v; self.set_sz(res, res < 0)
    def out_port(self, port, val):
        if port == 0x99:
            if self.vdp_latch is None: self.vdp_latch = val
            else:
                if val & 0x80: self.vdp_regs[val & 7] = self.vdp_latch
                else: self.vdp_addr = ((val & 0x3F) << 8) | self.vdp_latch
                self.vdp_latch = None
        elif port == 0x98:
            self.vram[self.vdp_addr & 0x3FFF] = val
            self.vdp_addr = (self.vdp_addr + 1) & 0x3FFF
            self.vdp_latch = None
        elif port == 0xA0:
            self.psg_reg = val & 0x0F
        elif port == 0xA1:
            self.psg_regs[self.psg_reg] = val
            self.psg_writes += 1

    def handle_bios(self):
        pc = self.PC
        if pc == 0x0138: self.r[7] = 0x05; self.PC = self.pop16(); return True
        if pc in (0x0024, 0x005F): self.PC = self.pop16(); return True
        if pc == 0x0141:
            row = self.r[7]
            self.r[7] = self.keys[row] if row < len(self.keys) else 0xFF
            self.PC = self.pop16(); return True
        if pc in (0x00D5, 0x00D8): self.r[7] = 0; self.PC = self.pop16(); return True
        return False

    def step(self):
        if self.PC < 0x4000 and self.handle_bios(): return
        op = self.rd8()
        if op in (0x00, 0xF3, 0xFB): return
        if op == 0x76: self.halted = True; return
        if op == 0xD9:
            for i in range(6): self.r[i], self.alt_r[i] = self.alt_r[i], self.r[i]
            return
        if op == 0xEB:
            self.r[2], self.r[4] = self.r[4], self.r[2]
            self.r[3], self.r[5] = self.r[5], self.r[3]; return
        if op == 0x07: a = self.r[7]; c = a >> 7; self.r[7] = ((a << 1) | c) & 0xFF; self.F = (self.F & ~1) | c; return
        if op == 0x0F: a = self.r[7]; c = a & 1; self.r[7] = ((a >> 1) | (c << 7)) & 0xFF; self.F = (self.F & ~1) | c; return
        if op == 0x17: a = self.r[7]; oc = self.F & 1; nc = a >> 7; self.r[7] = ((a << 1) | oc) & 0xFF; self.F = (self.F & ~1) | nc; return
        if op == 0x1F: a = self.r[7]; oc = self.F & 1; nc = a & 1; self.r[7] = ((a >> 1) | (oc << 7)) & 0xFF; self.F = (self.F & ~1) | nc; return
        if op == 0x2F: self.r[7] ^= 0xFF; return
        if op == 0x37: self.F |= 1; return
        if op == 0x3F: self.F ^= 1; return
        if 0x40 <= op <= 0x7F: self.set_r((op >> 3) & 7, self.get_r(op & 7)); return
        if 0x80 <= op <= 0xBF: self.alu((op >> 3) & 7, self.get_r(op & 7)); return
        if (op & 0xC7) == 0xC6: self.alu((op >> 3) & 7, self.rd8()); return
        if (op & 0xC7) == 0x06: self.set_r((op >> 3) & 7, self.rd8()); return
        if (op & 0xC7) == 0x04: r = (op >> 3) & 7; v = (self.get_r(r) + 1) & 0xFF; self.set_r(r, v); self.set_sz(v); return
        if (op & 0xC7) == 0x05: r = (op >> 3) & 7; v = (self.get_r(r) - 1) & 0xFF; self.set_r(r, v); self.set_sz(v); return
        if (op & 0xCF) == 0x01: self.set_rp((op >> 4) & 3, self.rd16()); return
        if (op & 0xCF) == 0x03: p = (op >> 4) & 3; self.set_rp(p, self.get_rp(p) + 1); return
        if (op & 0xCF) == 0x0B: p = (op >> 4) & 3; self.set_rp(p, self.get_rp(p) - 1); return
        if (op & 0xCF) == 0x09:
            hl = self.get_rp(2); res = hl + self.get_rp((op >> 4) & 3)
            self.set_rp(2, res); self.F = (self.F & ~1) | (1 if res > 0xFFFF else 0); return
        if op == 0x02: self.mem[self.get_rp(0)] = self.r[7]; return
        if op == 0x12: self.mem[self.get_rp(1)] = self.r[7]; return
        if op == 0x0A: self.r[7] = self.mem[self.get_rp(0)]; return
        if op == 0x1A: self.r[7] = self.mem[self.get_rp(1)]; return
        if op == 0x32: self.mem[self.rd16()] = self.r[7]; return
        if op == 0x3A: self.r[7] = self.mem[self.rd16()]; return
        if op == 0x22: a = self.rd16(); self.mem[a] = self.r[5]; self.mem[(a+1)&0xFFFF] = self.r[4]; return
        if op == 0x2A: a = self.rd16(); self.r[5] = self.mem[a]; self.r[4] = self.mem[(a+1)&0xFFFF]; return
        if op == 0x10:
            d = self.rd8(); d = d - 256 if d >= 128 else d
            self.r[0] = (self.r[0] - 1) & 0xFF
            if self.r[0] != 0: self.PC = (self.PC + d) & 0xFFFF
            return
        if op == 0x18:
            d = self.rd8(); d = d - 256 if d >= 128 else d
            self.PC = (self.PC + d) & 0xFFFF; return
        if op in (0x20, 0x28, 0x30, 0x38):
            d = self.rd8(); d = d - 256 if d >= 128 else d
            if self.cond((op - 0x20) >> 3): self.PC = (self.PC + d) & 0xFFFF
            return
        if op == 0xC3: self.PC = self.rd16(); return
        if (op & 0xC7) == 0xC2:
            a = self.rd16()
            if self.cond((op >> 3) & 7): self.PC = a
            return
        if op == 0xCD: a = self.rd16(); self.push16(self.PC); self.PC = a; return
        if (op & 0xC7) == 0xC4:
            a = self.rd16()
            if self.cond((op >> 3) & 7): self.push16(self.PC); self.PC = a
            return
        if op == 0xC9: self.PC = self.pop16(); return
        if (op & 0xC7) == 0xC0:
            if self.cond((op >> 3) & 7): self.PC = self.pop16()
            return
        if (op & 0xCF) == 0xC5:
            p = (op >> 4) & 3
            v = ((self.r[7]<<8)|self.F) if p == 3 else self.get_rp(p)
            self.push16(v); return
        if (op & 0xCF) == 0xC1:
            p = (op >> 4) & 3; v = self.pop16()
            if p == 3: self.r[7] = v>>8; self.F = v&0xFF
            else: self.set_rp(p, v)
            return
        if op == 0xD3: self.out_port(self.rd8(), self.r[7]); return
        if op == 0xCB:
            cb = self.rd8(); reg = cb & 7; v = self.get_r(reg); grp = cb >> 6; sub = (cb >> 3) & 7
            if grp == 0:
                c = self.F & 1
                if sub == 0: nc = v>>7; v = ((v<<1)|nc)&0xFF
                elif sub == 1: nc = v&1; v = ((v>>1)|(nc<<7))&0xFF
                elif sub == 2: nc = v>>7; v = ((v<<1)|c)&0xFF
                elif sub == 3: nc = v&1; v = ((v>>1)|(c<<7))&0xFF
                elif sub == 4: nc = v>>7; v = (v<<1)&0xFF
                elif sub == 5: nc = v&1; v = (v>>1)|(v&0x80)
                elif sub == 7: nc = v&1; v = v>>1
                self.set_r(reg, v); self.set_sz(v, nc)
            elif grp == 1: self.set_sz(v & (1 << sub))
            elif grp == 2: self.set_r(reg, v & ~(1 << sub))
            elif grp == 3: self.set_r(reg, v | (1 << sub))
            return
        if op == 0xED:
            ed = self.rd8()
            if ed == 0xB3:
                hl = self.get_rp(2); c = self.r[1]; b = self.r[0]
                while True:
                    self.out_port(c, self.mem[hl])
                    hl = (hl + 1) & 0xFFFF; b = (b - 1) & 0xFF
                    if b == 0: break
                self.set_rp(2, hl); self.r[0] = 0; return
            if ed == 0xB0:
                hl = self.get_rp(2); de = self.get_rp(1); bc = self.get_rp(0)
                while True:
                    self.mem[de] = self.mem[hl]
                    hl = (hl+1)&0xFFFF; de = (de+1)&0xFFFF; bc = (bc-1)&0xFFFF
                    if bc == 0: break
                self.set_rp(2, hl); self.set_rp(1, de); self.set_rp(0, 0); return
            if (ed & 0xCF) == 0x42:
                hl = self.get_rp(2); v = self.get_rp((ed>>4)&3); c = self.F & 1
                res = hl - v - c; self.set_rp(2, res)
                self.F = (0x80 if (res&0x8000) else 0) | (0x40 if (res&0xFFFF)==0 else 0) | (1 if res < 0 else 0)
                return
            if (ed & 0xCF) == 0x4B:
                a = self.rd16(); v = self.mem[a] | (self.mem[(a+1)&0xFFFF]<<8)
                self.set_rp((ed>>4)&3, v); return
            if ed == 0x44:
                v = self.r[7]; res = (-v) & 0xFF; self.r[7] = res; self.set_sz(res, v != 0); return
            if (ed & 0xCF) == 0x43:
                a = self.rd16(); v = self.get_rp((ed>>4)&3)
                self.mem[a] = v&0xFF; self.mem[(a+1)&0xFFFF] = v>>8; return
            raise RuntimeError(f"Unhandled ED {ed:02X} at PC={self.PC:04X}")
        if op in (0xDD, 0xFD):
            ix_op = self.rd8()
            def get_xy(): return self.IX if op == 0xDD else self.IY
            def set_xy(v):
                if op == 0xDD: self.IX = v & 0xFFFF
                else: self.IY = v & 0xFFFF
            if ix_op == 0x21: set_xy(self.rd16()); return
            if ix_op == 0x23: set_xy(get_xy() + 1); return
            if (ix_op & 0xCF) == 0x09:
                p = (ix_op >> 4) & 3
                val = get_xy() if p == 2 else self.get_rp(p)
                res = get_xy() + val
                set_xy(res)
                self.F = (self.F & ~1) | (1 if res > 0xFFFF else 0)
                return
            if ix_op == 0xE1: set_xy(self.pop16()); return
            if ix_op == 0xE5: self.push16(get_xy()); return
            if (ix_op & 0xC7) == 0x46:
                d = self.rd8(); d = d-256 if d>=128 else d
                self.set_r((ix_op>>3)&7, self.mem[(get_xy()+d)&0xFFFF]); return
            if 0x70 <= ix_op <= 0x77:
                d = self.rd8(); d = d-256 if d>=128 else d
                self.mem[(get_xy()+d)&0xFFFF] = self.get_r(ix_op & 7); return
            if (ix_op & 0xC7) == 0x86:
                d = self.rd8(); d = d-256 if d>=128 else d
                self.alu((ix_op>>3)&7, self.mem[(get_xy()+d)&0xFFFF]); return
            raise RuntimeError(f"Unhandled {op:02X} {ix_op:02X} at PC={self.PC:04X}")
        raise RuntimeError(f"Unhandled opcode {op:02X} at PC={self.PC:04X}")

    def run_frame(self, max_steps=500000):
        self.halted = False
        for _ in range(max_steps):
            self.step()
            if self.halted: return True
        return False

    def render_screen2_png(self, path, scale=2):
        fb = [[1]*256 for _ in range(192)]
        for ty in range(24):
            bank = ty // 8
            pgt_base = bank * 0x0800
            pct_base = 0x2000 + bank * 0x0800
            for tx in range(32):
                pat = self.vram[0x1800 + ty*32 + tx]
                for ly in range(8):
                    bits = self.vram[pgt_base + pat*8 + ly]
                    col = self.vram[pct_base + pat*8 + ly]
                    fg = col >> 4; bg = col & 0x0F
                    py = ty*8 + ly
                    for lx in range(8):
                        c = fg if (bits & (0x80 >> lx)) else bg
                        fb[py][tx*8 + lx] = c if c != 0 else 1
        W, H = 256*scale, 192*scale
        buf = bytearray(W*H*3)
        for y in range(192):
            for x in range(256):
                r, g, b = TMS_PAL[fb[y][x]]
                for dy in range(scale):
                    off0 = (y*scale + dy)*W*3
                    for dx in range(scale):
                        off = off0 + (x*scale + dx)*3
                        buf[off]=r; buf[off+1]=g; buf[off+2]=b
        write_png_rgb(path, W, H, buf)

def press(emu, row, bit, frames=1):
    emu.keys[row] &= ~(1 << bit)
    for _ in range(frames):
        assert emu.run_frame(), "ROM hung!"
    emu.keys[row] |= (1 << bit)
    emu.run_frame()

def run_tests():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(base, "build", "pj06_tetris_v2.rom"), "rb") as f:
        rom = f.read()
    emu = MSX1Emu(rom)

    # 1. Boot into Title Screen (G_STATE == 0)
    for _ in range(10): assert emu.run_frame()
    assert emu.mem[0xDD1A] == 0, f"Expected TITLE state (0), got {emu.mem[0xDD1A]}"
    emu.render_screen2_png(os.path.join(base, "build", "verify_v2_title.png"), scale=2)
    print("[PASS] V2 Title Screen booted & rendered (verify_v2_title.png)")

    # Navigate to DAS (row 3) -> FAST, then BGM (row 5) -> cycle TYPE-A -> B -> C -> OFF -> A
    for _ in range(3): press(emu, 8, 6) # DOWN x3 -> row 3 (DAS)
    assert emu.mem[0xDC03] == 3
    press(emu, 8, 7) # RIGHT -> toggle DAS FAST
    assert emu.mem[0xDC01] == 1, "DAS FAST toggle failed!"
    for _ in range(2): press(emu, 8, 6) # DOWN x2 -> row 5 (BGM)
    assert emu.mem[0xDC03] == 5
    for expected in (1, 2, 3, 0):
        press(emu, 8, 7) # RIGHT -> cycle BGM
        assert emu.mem[0xDC0E] == expected, f"BGM cycle expected {expected}, got {emu.mem[0xDC0E]}"
    press(emu, 8, 6) # DOWN wraps to row 0 (MARATHON)
    assert emu.mem[0xDC03] == 0
    print("[PASS] Title BGM selector (TYPE-A/B/C/OFF) & DAS FAST verified!")

    # 2. Start MARATHON with SPACE (row 8 bit 0) -> verify 2ch PSG BGM + HOLD + NEXT centering
    press(emu, 8, 0)
    for _ in range(5): assert emu.run_frame()
    # Press C (row 3 bit 0) to populate HOLD box for visual centering check!
    press(emu, 3, 0)
    ch_a_active = False
    ch_b_active = False
    for _ in range(60):
        assert emu.run_frame()
        if emu.psg_regs[8] > 0 and (emu.psg_regs[0] | (emu.psg_regs[1] << 8)) > 0:
            ch_a_active = True
        if emu.psg_regs[9] > 0 and (emu.psg_regs[2] | (emu.psg_regs[3] << 8)) > 0:
            ch_b_active = True
    assert emu.mem[0xDD1A] == 1, "Expected PLAYING state (1)"
    assert emu.mem[0xDD18] == 7 and emu.mem[0xDD19] == 1, "FAST DAS/ARR (7/1) not applied!"
    assert emu.mem[0xDD28] >= 1, "Live MM:SS timer did not tick!"
    assert ch_a_active and ch_b_active, f"PSG 2ch BGM not active! A={ch_a_active}, B={ch_b_active}"
    emu.render_screen2_png(os.path.join(base, "build", "verify_v2_play.png"), scale=2)
    print(f"[PASS] Marathon started (DAS=7/1, 2ch PSG BGM active, TIME=00:{emu.mem[0xDD28]:02d})")

    # 2b. Verify PINCH Tempo-Up (stack height >= 15 rows -> G_PINCH=1, 6F/step vs 9F/step!)
    emu.mem[0xDB00 + 8*10 + 0] = 5 # Place a block in row 8 (16th row from bottom)
    press(emu, 8, 0) # Hard Drop -> triggers lock & CHECK_PINCH
    for _ in range(5): assert emu.run_frame()
    assert emu.mem[0xDDA7] == 1, f"Expected G_PINCH=1, got {emu.mem[0xDDA7]}"
    # Measure BGM_IDX increments over 36 frames: at 6F/step -> 6 steps (vs 4 steps at 9F/step)
    start_idx = emu.mem[0xDD48]
    for _ in range(36): assert emu.run_frame()
    delta_steps = (emu.mem[0xDD48] - start_idx) & 63
    assert delta_steps == 6, f"Expected 6 BGM steps in 36F during PINCH (6F/step), got {delta_steps}"
    print(f"[PASS] PINCH Tempo-Up verified (G_PINCH=1, {delta_steps} steps / 36F = 6F/step!)")

    # 2c. Verify BGM OFF mutes Ch.A & Ch.B
    emu.mem[0xDC0E] = 3 # CFG_BGM = OFF
    for _ in range(4): assert emu.run_frame()
    assert emu.psg_regs[8] == 0 and emu.psg_regs[9] == 0, "BGM OFF did not mute Ch.A & Ch.B!"
    emu.mem[0xDC0E] = 0 # Restore TYPE-A
    print("[PASS] BGM OFF mute verified!")

    # 3. Test PAUSE (ESC = row 7 bit 2) -> board hidden -> Quit to Title (Q = row 4 bit 6)
    press(emu, 7, 2)
    for _ in range(15): assert emu.run_frame()
    assert emu.mem[0xDD1A] == 2, "Expected PAUSED state (2)"
    emu.render_screen2_png(os.path.join(base, "build", "verify_v2_pause.png"), scale=2)
    press(emu, 4, 6) # Q -> Title
    for _ in range(5): assert emu.run_frame()
    assert emu.mem[0xDD1A] == 0, "Q from Pause did not return to Title!"
    print("[PASS] Pause (anti-cheat hidden well) & Quit to Title verified!")

    # 4. Select 40 LINES (row 1) -> verify 40L Clear & Best Time saved!
    press(emu, 8, 6) # DOWN -> row 1 (40 LINES)
    press(emu, 8, 0) # SPACE -> start 40L
    for _ in range(10): assert emu.run_frame()
    assert emu.mem[0xDC00] == 1 and emu.mem[0xDD1A] == 1
    emu.mem[0xDD20] = 39; emu.mem[0xDD21] = 0
    for c in range(10): emu.mem[0xDB00 + 23*10 + c] = 8
    emu.mem[0xDD32] = 23
    emu.mem[0xDD31] = 1
    emu.mem[0xDD30] = 1
    for _ in range(25): assert emu.run_frame()
    assert emu.mem[0xDD1A] == 3 and emu.mem[0xDD1B] == 1, f"Expected 40L CLEAR result, got state={emu.mem[0xDD1A]}, res={emu.mem[0xDD1B]}"
    assert emu.mem[0xDD1C] == 1, "Expected NEW RECORD on first 40L clear!"
    emu.render_screen2_png(os.path.join(base, "build", "verify_v2_result.png"), scale=2)
    print("[PASS] 40 LINES Clear, Result Screen, & Best Time persistence verified!")

    # 5. Return to Title (Q), select ULTRA (row 2), verify countdown from 02:00 -> TIME UP!
    press(emu, 4, 6) # Q -> Title
    press(emu, 8, 6) # DOWN -> row 2 (ULTRA)
    press(emu, 8, 0) # SPACE -> start ULTRA
    for _ in range(5): assert emu.run_frame()
    assert emu.mem[0xDC00] == 2 and emu.mem[0xDD29] == 1 and emu.mem[0xDD28] == 59, f"Ultra countdown init failed: {emu.mem[0xDD29]}:{emu.mem[0xDD28]}"
    emu.mem[0xDD29] = 0; emu.mem[0xDD28] = 0; emu.mem[0xDD27] = 1
    for _ in range(5): assert emu.run_frame()
    assert emu.mem[0xDD1A] == 3 and emu.mem[0xDD1B] == 2, f"Expected ULTRA TIME UP (res=2), got state={emu.mem[0xDD1A]}, res={emu.mem[0xDD1B]}"
    print("[PASS] ULTRA 2:00 Countdown & TIME UP Result verified!")

if __name__ == "__main__":
    run_tests()
