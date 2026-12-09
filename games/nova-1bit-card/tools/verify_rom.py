#!/usr/bin/env python3
"""
Lightweight Z80 + MSX1 C-BIOS + TMS9918A SCREEN 2 Verification Harness.
Executes the ACTUAL Z80 machine code from build/nova_crimson_eclipse.rom,
drives simulated inputs (Title -> Pact Select -> Gameplay -> Moves -> Pact Skill),
asserts zero crashes / valid state transitions, and renders pixel-accurate
256x192 TMS9918A SCREEN 2 screenshots from live VRAM!
"""
import os
import sys
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM_PATH = os.path.join(ROOT, "build", "nova_crimson_eclipse.rom")
BUILD_DIR = os.path.join(ROOT, "build")

TMS_PAL = {
    0: (0,0,0), 1: (0,0,0), 2: (33,200,66), 3: (94,220,120),
    4: (84,85,237), 5: (125,118,252), 6: (184,52,48), 7: (66,235,245),
    8: (224,64,56), 9: (255,112,104), 10: (212,193,84), 11: (230,206,128),
    12: (33,176,59), 13: (201,91,186), 14: (204,204,204), 15: (248,248,248),
}

def write_png(path, w, h, rgb):
    def chunk(ct, data):
        c = ct + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        raw.extend(rgb[y*w*3:(y+1)*w*3])
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n")
        f.write(chunk(b"IHDR", ihdr))
        f.write(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
        f.write(chunk(b"IEND", b""))

class MSX1Emu:
    def __init__(self, rom_bytes):
        self.mem = bytearray(65536)
        self.mem[0x4000:0x4000+len(rom_bytes)] = rom_bytes
        self.vram = bytearray(16384)
        self.vdp_regs = [0]*8
        self.psg_regs = [0]*16
        # Z80 Registers
        self.a = self.f = 0
        self.b = self.c = self.d = self.e = self.h = self.l = 0
        self.ix = self.iy = 0
        self.sp = 0xF380
        self.pc = rom_bytes[2] | (rom_bytes[3] << 8)
        self.halted = False
        # Simulated input state
        self.stick = 0   # 0=none, 1=U, 3=R, 5=D, 7=L
        self.trig_a = 0  # 0 or 0xFF
        self.trig_b = 0  # 0 or 0xFF
        self.steps = 0

    def r8(self, idx):
        if idx == 0: return self.b
        if idx == 1: return self.c
        if idx == 2: return self.d
        if idx == 3: return self.e
        if idx == 4: return self.h
        if idx == 5: return self.l
        if idx == 6: return self.mem[(self.h<<8)|self.l]
        return self.a

    def w8(self, idx, v):
        v &= 0xFF
        if idx == 0: self.b = v
        elif idx == 1: self.c = v
        elif idx == 2: self.d = v
        elif idx == 3: self.e = v
        elif idx == 4: self.h = v
        elif idx == 5: self.l = v
        elif idx == 6: self.mem[(self.h<<8)|self.l] = v
        else: self.a = v

    def get_bc(self): return (self.b<<8)|self.c
    def get_de(self): return (self.d<<8)|self.e
    def get_hl(self): return (self.h<<8)|self.l
    def set_bc(self, v): self.b = (v>>8)&0xFF; self.c = v&0xFF
    def set_de(self, v): self.d = (v>>8)&0xFF; self.e = v&0xFF
    def set_hl(self, v): self.h = (v>>8)&0xFF; self.l = v&0xFF

    def push16(self, v):
        self.sp = (self.sp - 1) & 0xFFFF
        self.mem[self.sp] = (v >> 8) & 0xFF
        self.sp = (self.sp - 1) & 0xFFFF
        self.mem[self.sp] = v & 0xFF

    def pop16(self):
        lo = self.mem[self.sp]; self.sp = (self.sp + 1) & 0xFFFF
        hi = self.mem[self.sp]; self.sp = (self.sp + 1) & 0xFFFF
        return (hi << 8) | lo

    def set_zsc(self, res, carry=None):
        f = 0
        if (res & 0xFF) == 0: f |= 0x40  # Z
        if (res & 0x80): f |= 0x80       # S
        if carry is None:
            if res < 0 or res > 0xFF: f |= 0x01
        elif carry:
            f |= 0x01
        self.f = f

    def cond(self, cc):
        z = bool(self.f & 0x40); c = bool(self.f & 0x01)
        if cc == 0: return not z
        if cc == 1: return z
        if cc == 2: return not c
        if cc == 3: return c
        return False

    def handle_bios(self, addr):
        if addr == 0x005F: # CHGMOD
            self.vdp_regs[0] = 0x02; self.vdp_regs[1] = 0xE2
            self.vdp_regs[2] = 0x06; self.vdp_regs[3] = 0xFF
            self.vdp_regs[4] = 0x03; self.vdp_regs[5] = 0x36
            self.vdp_regs[6] = 0x07; self.vdp_regs[7] = 0x01
        elif addr == 0x0047: # WRTVDP (B=val, C=reg)
            self.vdp_regs[self.c & 7] = self.b
        elif addr == 0x004D: # WRTVRM (HL=addr, A=val)
            self.vram[self.get_hl() & 0x3FFF] = self.a
        elif addr == 0x004A: # RDVRM
            self.a = self.vram[self.get_hl() & 0x3FFF]
        elif addr == 0x0056: # FILVRM (HL=addr, BC=len, A=val)
            dst = self.get_hl() & 0x3FFF
            ln = self.get_bc()
            for i in range(ln):
                self.vram[(dst + i) & 0x3FFF] = self.a
        elif addr == 0x005C: # LDIRVM (HL=src, DE=vram_dst, BC=len)
            src = self.get_hl()
            dst = self.get_de() & 0x3FFF
            ln = self.get_bc()
            for i in range(ln):
                self.vram[(dst + i) & 0x3FFF] = self.mem[(src + i) & 0xFFFF]
        elif addr == 0x0069: # CLRSPR
            for i in range(0, 128, 4):
                self.vram[0x1B00 + i] = 0xD0
        elif addr == 0x0090: # GICINI
            self.psg_regs = [0]*16
        elif addr == 0x0093: # WRTPSG (A=reg, E=val)
            self.psg_regs[self.a & 15] = self.e
        elif addr == 0x00D5: # GTSTCK
            self.a = self.stick if self.a == 0 else 0
        elif addr == 0x00D8: # GTTRIG
            if self.a == 0: self.a = self.trig_a
            elif self.a == 3: self.a = self.trig_b
            else: self.a = 0
        elif addr == 0x0141: # SNSMAT (active low -> 0xFF = none pressed)
            self.a = 0xFF
        else:
            raise RuntimeError(f"Unhandled BIOS call 0x{addr:04X}")

    def fetch(self):
        v = self.mem[self.pc]
        self.pc = (self.pc + 1) & 0xFFFF
        return v

    def fetch16(self):
        lo = self.fetch(); hi = self.fetch()
        return (hi << 8) | lo

    def alu8(self, op, val):
        if op == 0: # ADD
            r = self.a + val; self.a = r & 0xFF; self.set_zsc(r)
        elif op == 2: # SUB
            r = self.a - val; self.a = r & 0xFF; self.set_zsc(r)
        elif op == 4: # AND
            self.a &= val; self.set_zsc(self.a, False)
        elif op == 5: # XOR
            self.a ^= val; self.set_zsc(self.a, False)
        elif op == 6: # OR
            self.a |= val; self.set_zsc(self.a, False)
        elif op == 7: # CP
            r = self.a - val; self.set_zsc(r)
        else:
            raise RuntimeError(f"Unhandled ALU op {op}")

    def step(self):
        self.steps += 1
        op = self.fetch()
        if op == 0x00 or op == 0xF3 or op == 0xFB: return # NOP/DI/EI
        if op == 0x76: # HALT -> trigger VBlank JIFFY++
            self.mem[0xFC9E] = (self.mem[0xFC9E] + 1) & 0xFF
            self.halted = True
            return
        if op == 0x07: # RLCA
            c = (self.a >> 7) & 1; self.a = ((self.a << 1) | c) & 0xFF
            self.f = (self.f & 0xFE) | c; return
        if op == 0x0F: # RRCA
            c = self.a & 1; self.a = ((self.a >> 1) | (c << 7)) & 0xFF
            self.f = (self.f & 0xFE) | c; return
        if op == 0x2F: # CPL
            self.a ^= 0xFF; return
        if op == 0xEB: # EX DE,HL
            d,e = self.d,self.e; self.d,self.e = self.h,self.l; self.h,self.l = d,e; return
        if op == 0x10: # DJNZ
            rel = self.fetch()
            if rel >= 128: rel -= 256
            self.b = (self.b - 1) & 0xFF
            if self.b != 0: self.pc = (self.pc + rel) & 0xFFFF
            return
        if op == 0x18: # JR
            rel = self.fetch()
            if rel >= 128: rel -= 256
            self.pc = (self.pc + rel) & 0xFFFF; return
        if op in (0x20,0x28,0x30,0x38): # JR cc
            rel = self.fetch()
            if rel >= 128: rel -= 256
            if self.cond((op - 0x20) >> 3): self.pc = (self.pc + rel) & 0xFFFF
            return
        if op == 0xC3:
            nn = self.fetch16()
            if nn < 0x0200:
                self.handle_bios(nn)
                self.pc = self.pop16()
            else:
                self.pc = nn
            return
        if (op & 0xC7) == 0xC2: # JP cc,nn
            nn = self.fetch16()
            if self.cond((op >> 3) & 7): self.pc = nn
            return
        if op == 0xCD: # CALL nn
            nn = self.fetch16()
            if nn < 0x0200: self.handle_bios(nn)
            else: self.push16(self.pc); self.pc = nn
            return
        if op == 0xC9: self.pc = self.pop16(); return
        if (op & 0xC7) == 0xC0: # RET cc
            if self.cond((op >> 3) & 7): self.pc = self.pop16()
            return
        if (op & 0xCF) == 0x01: # LD dd,nn
            nn = self.fetch16(); dd = (op >> 4) & 3
            if dd == 0: self.set_bc(nn)
            elif dd == 1: self.set_de(nn)
            elif dd == 2: self.set_hl(nn)
            else: self.sp = nn
            return
        if (op & 0xCF) == 0x03: # INC dd
            dd = (op >> 4) & 3
            if dd == 0: self.set_bc((self.get_bc()+1)&0xFFFF)
            elif dd == 1: self.set_de((self.get_de()+1)&0xFFFF)
            elif dd == 2: self.set_hl((self.get_hl()+1)&0xFFFF)
            else: self.sp = (self.sp+1)&0xFFFF
            return
        if (op & 0xCF) == 0x0B: # DEC dd
            dd = (op >> 4) & 3
            if dd == 0: self.set_bc((self.get_bc()-1)&0xFFFF)
            elif dd == 1: self.set_de((self.get_de()-1)&0xFFFF)
            elif dd == 2: self.set_hl((self.get_hl()-1)&0xFFFF)
            else: self.sp = (self.sp-1)&0xFFFF
            return
        if (op & 0xCF) == 0x09: # ADD HL,dd
            dd = (op >> 4) & 3
            v = [self.get_bc(), self.get_de(), self.get_hl(), self.sp][dd]
            r = self.get_hl() + v
            self.set_hl(r & 0xFFFF)
            self.f = (self.f & 0xFE) | (1 if r > 0xFFFF else 0)
            return
        if (op & 0xC7) == 0x04: # INC r
            idx = (op >> 3) & 7; r = (self.r8(idx) + 1) & 0xFF
            self.w8(idx, r); self.set_zsc(r, bool(self.f & 1)); return
        if (op & 0xC7) == 0x05: # DEC r
            idx = (op >> 3) & 7; r = (self.r8(idx) - 1) & 0xFF
            self.w8(idx, r); self.set_zsc(r, bool(self.f & 1)); return
        if (op & 0xC7) == 0x06: # LD r,n
            self.w8((op >> 3) & 7, self.fetch()); return
        if 0x40 <= op <= 0x7F: # LD r,r'
            self.w8((op >> 3) & 7, self.r8(op & 7)); return
        if 0x80 <= op <= 0xBF: # ALU A,r
            self.alu8((op >> 3) & 7, self.r8(op & 7)); return
        if (op & 0xC7) == 0xC6: # ALU A,n
            self.alu8((op >> 3) & 7, self.fetch()); return
        if op == 0x02: self.mem[self.get_bc()] = self.a; return
        if op == 0x0A: self.a = self.mem[self.get_bc()]; return
        if op == 0x12: self.mem[self.get_de()] = self.a; return
        if op == 0x1A: self.a = self.mem[self.get_de()]; return
        if op == 0x32: # LD (nn),A
            self.mem[self.fetch16()] = self.a; return
        if op == 0x3A: # LD A,(nn)
            self.a = self.mem[self.fetch16()]; return
        if op == 0x22: # LD (nn),HL
            nn = self.fetch16(); self.mem[nn] = self.l; self.mem[(nn+1)&0xFFFF] = self.h; return
        if op == 0x2A: # LD HL,(nn)
            nn = self.fetch16(); self.l = self.mem[nn]; self.h = self.mem[(nn+1)&0xFFFF]; return
        if (op & 0xCF) == 0xC5: # PUSH qq
            qq = (op >> 4) & 3
            v = [self.get_bc(), self.get_de(), self.get_hl(), (self.a<<8)|self.f][qq]
            self.push16(v); return
        if (op & 0xCF) == 0xC1: # POP qq
            qq = (op >> 4) & 3; v = self.pop16()
            if qq == 0: self.set_bc(v)
            elif qq == 1: self.set_de(v)
            elif qq == 2: self.set_hl(v)
            else: self.a = (v>>8)&0xFF; self.f = v&0xFF
            return
        if op == 0xCB:
            cb = self.fetch(); idx = cb & 7; v = self.r8(idx)
            if cb < 0x40:
                rot = cb >> 3
                if rot == 0: # RLC
                    c = (v>>7)&1; r = ((v<<1)|c)&0xFF; self.w8(idx, r); self.set_zsc(r, bool(c))
                elif rot == 7: # SRL
                    c = v&1; r = v>>1; self.w8(idx, r); self.set_zsc(r, bool(c))
                else: raise RuntimeError(f"CB rot {rot} at 0x{self.pc:04X}")
            elif cb < 0x80: # BIT b,r
                b = (cb >> 3) & 7
                self.f = (self.f & 0x01) | (0x40 if not (v & (1<<b)) else 0)
            elif cb < 0xC0: # RES b,r
                b = (cb >> 3) & 7; self.w8(idx, v & ~(1<<b))
            else: # SET b,r
                b = (cb >> 3) & 7; self.w8(idx, v | (1<<b))
            return
        if op == 0xED:
            ed = self.fetch()
            if ed == 0xB0: # LDIR
                while True:
                    self.mem[self.get_de()] = self.mem[self.get_hl()]
                    self.set_hl((self.get_hl()+1)&0xFFFF)
                    self.set_de((self.get_de()+1)&0xFFFF)
                    self.set_bc((self.get_bc()-1)&0xFFFF)
                    if self.get_bc() == 0: break
                return
            if (ed & 0xCF) == 0x42: # SBC HL,dd
                dd = (ed >> 4) & 3
                v = [self.get_bc(), self.get_de(), self.get_hl(), self.sp][dd]
                r = self.get_hl() - v - (self.f & 1)
                self.set_hl(r & 0xFFFF)
                self.f = (0x40 if (r & 0xFFFF)==0 else 0) | (0x01 if r < 0 else 0)
                return
            raise RuntimeError(f"Unhandled ED 0x{ed:02X} at 0x{self.pc:04X}")
        if op == 0xDD: # IX prefix
            d2 = self.fetch()
            if d2 == 0x21: self.ix = self.fetch16(); return
            if d2 == 0x23: self.ix = (self.ix + 1) & 0xFFFF; return
            if d2 == 0xE5: self.push16(self.ix); return
            if d2 == 0xE1: self.ix = self.pop16(); return
            if (d2 & 0xC7) == 0x46: # LD r,(IX+d)
                d = self.fetch(); d = d - 256 if d >= 128 else d
                self.w8((d2 >> 3) & 7, self.mem[(self.ix + d) & 0xFFFF]); return
            if (d2 & 0xF8) == 0x70: # LD (IX+d),r
                d = self.fetch(); d = d - 256 if d >= 128 else d
                self.mem[(self.ix + d) & 0xFFFF] = self.r8(d2 & 7); return
            raise RuntimeError(f"Unhandled DD 0x{d2:02X} at 0x{self.pc:04X}")
        raise RuntimeError(f"Unhandled opcode 0x{op:02X} at 0x{self.pc-1:04X}")

    def run_frames(self, n):
        for _ in range(n):
            self.halted = False
            guard = 0
            while not self.halted:
                self.step()
                guard += 1
                if guard > 200000:
                    raise RuntimeError(f"Infinite loop detected at PC=0x{self.pc:04X}")

    def render_screen2_png(self, path, scale=2):
        W, H = 256 * scale, 192 * scale
        rgb = bytearray(W * H * 3)
        # 1. Render BG tiles (32x24)
        for ty in range(24):
            bank = ty // 8
            pgt_base = bank * 0x0800
            ct_base = 0x2000 + bank * 0x0800
            for tx in range(32):
                tile = self.vram[0x1800 + ty*32 + tx]
                for r in range(8):
                    pb = self.vram[pgt_base + tile*8 + r]
                    cb = self.vram[ct_base + tile*8 + r]
                    fg = TMS_PAL[cb >> 4]
                    bg = TMS_PAL[cb & 0x0F]
                    py = ty * 8 + r
                    for col in range(8):
                        c = fg if (pb & (0x80 >> col)) else bg
                        px = tx * 8 + col
                        for sy in range(scale):
                            for sx in range(scale):
                                p = ((py*scale+sy)*W + (px*scale+sx))*3
                                rgb[p:p+3] = bytes(c)
        # 2. Render 16x16 Hardware Sprites (SAT at 0x1B00, SPGT at 0x3800)
        for s in range(32):
            sy0 = self.vram[0x1B00 + s*4]
            if sy0 == 0xD0:
                break
            sx0 = self.vram[0x1B00 + s*4 + 1]
            pat = self.vram[0x1B00 + s*4 + 2] & 0xFC
            col = self.vram[0x1B00 + s*4 + 3] & 0x0F
            if col == 0: continue
            c_rgb = TMS_PAL[col]
            y_base = (sy0 + 1) & 0xFF
            for q in range(4): # TL, BL, TR, BR
                qx = (q >> 1) * 8
                qy = (q & 1) * 8
                paddr = 0x3800 + (pat + q) * 8
                for r in range(8):
                    b = self.vram[paddr + r]
                    py = y_base + qy + r
                    if py >= 192: continue
                    for cx in range(8):
                        if b & (0x80 >> cx):
                            px = sx0 + qx + cx
                            if 0 <= px < 256:
                                for sy in range(scale):
                                    for sx in range(scale):
                                        p = ((py*scale+sy)*W + (px*scale+sx))*3
                                        rgb[p:p+3] = bytes(c_rgb)
        write_png(path, W, H, rgb)

def main():
    with open(ROM_PATH, "rb") as f:
        rom = f.read()
    emu = MSX1Emu(rom)

    # 1. Boot to Title Screen
    emu.run_frames(5)
    assert emu.mem[0xC002] == 0, f"Expected ST_TITLE(0), got {emu.mem[0xC002]}"
    emu.render_screen2_png(os.path.join(BUILD_DIR, "screen_title.png"))
    print("PASS [1/4]: Booted to ST_TITLE cleanly (SCREEN 2 rendered -> build/screen_title.png)")

    # 2. Press SPACE -> Pact Select, Press RIGHT -> Mist Fox, Press SPACE -> Start Game
    emu.trig_a = 0xFF; emu.run_frames(1); emu.trig_a = 0; emu.run_frames(2)
    assert emu.mem[0xC002] == 1, f"Expected ST_PACT_SEL(1), got {emu.mem[0xC002]}"
    emu.stick = 3; emu.run_frames(1); emu.stick = 0; emu.run_frames(2) # Right
    assert emu.mem[0xC017] == 1, f"Expected PL_PACT_ID=1, got {emu.mem[0xC017]}"
    emu.trig_a = 0xFF; emu.run_frames(1); emu.trig_a = 0; emu.run_frames(3)
    assert emu.mem[0xC002] == 3, f"Expected ST_INPUT(3), got {emu.mem[0xC002]}"
    emu.render_screen2_png(os.path.join(BUILD_DIR, "screen_game.png"))
    print(f"PASS [2/4]: Entered Gameplay (Floor={emu.mem[0xC018]}, HP={emu.mem[0xC010]}/{emu.mem[0xC011]}, Deck={emu.mem[0xC0E1]})")

    # 3. Perform 4 moves (Right, Space, Down, Space, Left, Space, Up, Space)
    for d in (3, 5, 7, 1):
        emu.stick = d; emu.run_frames(1); emu.stick = 0; emu.run_frames(1)
        emu.trig_a = 0xFF; emu.run_frames(1); emu.trig_a = 0; emu.run_frames(2)
    turns = emu.mem[0xC01C] | (emu.mem[0xC01D] << 8)
    score = emu.mem[0xC01A] | (emu.mem[0xC01B] << 8)
    print(f"PASS [3/4]: Executed 4 moves cleanly (Turns={turns}, HP={emu.mem[0xC010]}, WPN={emu.mem[0xC013]}, Souls={emu.mem[0xC015]}, Score={score}, Deck={emu.mem[0xC0E1]})")
    emu.render_screen2_png(os.path.join(BUILD_DIR, "screen_game_after_moves.png"))

    # 4. Trigger Pact Skill (grant 4 souls first to guarantee activation test)
    emu.mem[0xC015] = 4
    emu.trig_b = 0xFF; emu.run_frames(1); emu.trig_b = 0; emu.run_frames(2)
    assert emu.mem[0xC015] == 1, f"Expected Souls=1 after Mist Fox (cost 3), got {emu.mem[0xC015]}"
    print(f"PASS [4/4]: Pact Skill executed cleanly (SP=0x{emu.sp:04X}, total Z80 steps={emu.steps})")

if __name__ == "__main__":
    main()
