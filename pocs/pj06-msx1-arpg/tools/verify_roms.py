#!/usr/bin/env python3
"""
Headless MSX1 (Z80 + TMS9918A SCREEN 2 + BIOS stubs) Verifier for PJ06 ROMs.
Executes the REAL compiled 32KB Z80 ROM machine code, simulates key presses,
and renders genuine TMS9918A SCREEN 2 VRAM snapshots to PNG for visual inspection!
"""
import struct, zlib, os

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
        # BIOS RET stubs at MSX1 entry points (intercepted by PC)
        self.vram = bytearray(16384)
        self.vdp_regs = [0]*8
        self.vdp_latch = None
        self.vdp_addr = 0
        self.psg_reg = 0
        self.psg_regs = [0]*16
        self.psg_writes = 0
        # Z80 regs: B,C,D,E,H,L,A,F, SP, PC, IX, IY
        self.r = [0]*8 # B=0,C=1,D=2,E=3,H=4,L=5, (HL)=6, A=7
        self.F = 0     # bit7=S, 6=Z, 4=H, 2=PV, 1=N, 0=C
        self.SP = 0xF380
        self.PC = struct.unpack('<H', rom_bytes[2:4])[0]
        self.IX = 0; self.IY = 0; self.alt_r = [0]*6
        self.halted = False
        # Key matrix (11 rows, active low -> 0xFF = none pressed)
        self.keys = [0xFF]*11

    def get_r(self, i):
        if i == 6: return self.mem[(self.r[4]<<8)|self.r[5]]
        return self.r[i]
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
            if self.vdp_latch is None:
                self.vdp_latch = val
            else:
                if val & 0x80:
                    self.vdp_regs[val & 7] = self.vdp_latch
                else:
                    self.vdp_addr = ((val & 0x3F) << 8) | self.vdp_latch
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
        if pc == 0x0138: # RSLREG
            self.r[7] = 0x05; self.PC = self.pop16(); return True
        if pc == 0x0024: # ENASLT
            self.PC = self.pop16(); return True
        if pc == 0x005F: # CHGMOD
            self.PC = self.pop16(); return True
        if pc == 0x0141: # SNSMAT
            row = self.r[7]
            self.r[7] = self.keys[row] if row < len(self.keys) else 0xFF
            self.PC = self.pop16(); return True
        if pc == 0x00D5: # GTSTCK
            self.r[7] = 0; self.PC = self.pop16(); return True
        if pc == 0x00D8: # GTTRIG
            self.r[7] = 0; self.PC = self.pop16(); return True
        return False

    def step(self):
        if self.PC < 0x4000 and self.handle_bios():
            return
        op = self.rd8()
        if op == 0x00 or op == 0xF3 or op == 0xFB: return # NOP/DI/EI
        if op == 0x76: self.halted = True; return
        if op == 0xD9: # EXX
            for i in range(6): self.r[i], self.alt_r[i] = self.alt_r[i], self.r[i]
            return
        if op == 0xEB: # EX DE, HL
            self.r[2], self.r[4] = self.r[4], self.r[2]
            self.r[3], self.r[5] = self.r[5], self.r[3]; return
        if op == 0x07: # RLCA
            a = self.r[7]; c = a >> 7; self.r[7] = ((a << 1) | c) & 0xFF; self.F = (self.F & ~1) | c; return
        if op == 0x0F: # RRCA
            a = self.r[7]; c = a & 1; self.r[7] = ((a >> 1) | (c << 7)) & 0xFF; self.F = (self.F & ~1) | c; return
        if op == 0x17: # RLA
            a = self.r[7]; oc = self.F & 1; nc = a >> 7; self.r[7] = ((a << 1) | oc) & 0xFF; self.F = (self.F & ~1) | nc; return
        if op == 0x1F: # RRA
            a = self.r[7]; oc = self.F & 1; nc = a & 1; self.r[7] = ((a >> 1) | (oc << 7)) & 0xFF; self.F = (self.F & ~1) | nc; return
        if op == 0x2F: self.r[7] ^= 0xFF; return # CPL
        if op == 0x37: self.F |= 1; return # SCF
        if op == 0x3F: self.F ^= 1; return # CCF
        # LD r, r'
        if 0x40 <= op <= 0x7F:
            self.set_r((op >> 3) & 7, self.get_r(op & 7)); return
        # ALU A, r
        if 0x80 <= op <= 0xBF:
            self.alu((op >> 3) & 7, self.get_r(op & 7)); return
        # ALU A, n
        if (op & 0xC7) == 0xC6:
            self.alu((op >> 3) & 7, self.rd8()); return
        # LD r, n
        if (op & 0xC7) == 0x06:
            self.set_r((op >> 3) & 7, self.rd8()); return
        # INC/DEC r
        if (op & 0xC7) == 0x04:
            r = (op >> 3) & 7; v = (self.get_r(r) + 1) & 0xFF; self.set_r(r, v); self.set_sz(v); return
        if (op & 0xC7) == 0x05:
            r = (op >> 3) & 7; v = (self.get_r(r) - 1) & 0xFF; self.set_r(r, v); self.set_sz(v); return
        # LD dd, nn
        if (op & 0xCF) == 0x01:
            self.set_rp((op >> 4) & 3, self.rd16()); return
        # INC/DEC dd
        if (op & 0xCF) == 0x03:
            p = (op >> 4) & 3; self.set_rp(p, self.get_rp(p) + 1); return
        if (op & 0xCF) == 0x0B:
            p = (op >> 4) & 3; self.set_rp(p, self.get_rp(p) - 1); return
        # ADD HL, dd
        if (op & 0xCF) == 0x09:
            hl = self.get_rp(2); res = hl + self.get_rp((op >> 4) & 3)
            self.set_rp(2, res); self.F = (self.F & ~1) | (1 if res > 0xFFFF else 0); return
        # LD A/(nn), (HL)/(nn), (BC)/(DE)
        if op == 0x02: self.mem[self.get_rp(0)] = self.r[7]; return
        if op == 0x12: self.mem[self.get_rp(1)] = self.r[7]; return
        if op == 0x0A: self.r[7] = self.mem[self.get_rp(0)]; return
        if op == 0x1A: self.r[7] = self.mem[self.get_rp(1)]; return
        if op == 0x32: self.mem[self.rd16()] = self.r[7]; return
        if op == 0x3A: self.r[7] = self.mem[self.rd16()]; return
        if op == 0x22: a = self.rd16(); self.mem[a] = self.r[5]; self.mem[(a+1)&0xFFFF] = self.r[4]; return
        if op == 0x2A: a = self.rd16(); self.r[5] = self.mem[a]; self.r[4] = self.mem[(a+1)&0xFFFF]; return
        # Jumps / Calls / Ret / DJNZ / JR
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
        # PUSH / POP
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
            elif grp == 1:
                self.set_sz(v & (1 << sub))
            elif grp == 2:
                self.set_r(reg, v & ~(1 << sub))
            elif grp == 3:
                self.set_r(reg, v | (1 << sub))
            return
        if op == 0xED:
            ed = self.rd8()
            if ed == 0xB3: # OTIR
                hl = self.get_rp(2); c = self.r[1]; b = self.r[0]
                while True:
                    self.out_port(c, self.mem[hl])
                    hl = (hl + 1) & 0xFFFF; b = (b - 1) & 0xFF
                    if b == 0: break
                self.set_rp(2, hl); self.r[0] = 0; return
            if ed == 0xB0: # LDIR
                hl = self.get_rp(2); de = self.get_rp(1); bc = self.get_rp(0)
                while True:
                    self.mem[de] = self.mem[hl]
                    hl = (hl+1)&0xFFFF; de = (de+1)&0xFFFF; bc = (bc-1)&0xFFFF
                    if bc == 0: break
                self.set_rp(2, hl); self.set_rp(1, de); self.set_rp(0, 0); return
            if (ed & 0xCF) == 0x42: # SBC HL, dd
                hl = self.get_rp(2); v = self.get_rp((ed>>4)&3); c = self.F & 1
                res = hl - v - c; self.set_rp(2, res)
                self.F = (0x80 if (res&0x8000) else 0) | (0x40 if (res&0xFFFF)==0 else 0) | (1 if res < 0 else 0)
                return
            if (ed & 0xCF) == 0x4B: # LD dd, (nn)
                a = self.rd16(); v = self.mem[a] | (self.mem[(a+1)&0xFFFF]<<8)
                self.set_rp((ed>>4)&3, v); return
            if ed == 0x44: # NEG
                v = self.r[7]; res = (-v) & 0xFF; self.r[7] = res; self.set_sz(res, v != 0); return
            if (ed & 0xCF) == 0x43: # LD (nn), dd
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
            if ix_op == 0xE1: set_xy(self.pop16()); return
            if ix_op == 0xE5: self.push16(get_xy()); return
            if ix_op == 0x19: set_xy(get_xy() + self.get_rp(1)); return
            if ix_op == 0x09: set_xy(get_xy() + self.get_rp(0)); return
            if ix_op == 0x34:
                d = self.rd8(); d = d-256 if d>=128 else d; a = (get_xy()+d)&0xFFFF
                v = (self.mem[a]+1)&0xFF; self.mem[a]=v; self.set_sz(v); return
            if ix_op == 0x35:
                d = self.rd8(); d = d-256 if d>=128 else d; a = (get_xy()+d)&0xFFFF
                v = (self.mem[a]-1)&0xFF; self.mem[a]=v; self.set_sz(v); return
            if ix_op == 0x36:
                d = self.rd8(); d = d-256 if d>=128 else d; v = self.rd8()
                self.mem[(get_xy()+d)&0xFFFF] = v; return
            if (ix_op & 0xC7) == 0x46: # LD r, (IX+d)
                d = self.rd8(); d = d-256 if d>=128 else d
                self.set_r((ix_op>>3)&7, self.mem[(get_xy()+d)&0xFFFF]); return
            if 0x70 <= ix_op <= 0x77: # LD (IX+d), r
                d = self.rd8(); d = d-256 if d>=128 else d
                self.mem[(get_xy()+d)&0xFFFF] = self.get_r(ix_op & 7); return
            if (ix_op & 0xC7) == 0x86: # ALU A, (IX+d)
                d = self.rd8(); d = d-256 if d>=128 else d
                self.alu((ix_op>>3)&7, self.mem[(get_xy()+d)&0xFFFF]); return
            raise RuntimeError(f"Unhandled {op:02X} {ix_op:02X} at PC={self.PC:04X}")
        raise RuntimeError(f"Unhandled opcode {op:02X} at PC={self.PC:04X}")

    def run_frame(self, max_steps=500000):
        self.halted = False
        for _ in range(max_steps):
            self.step()
            if self.halted:
                return True
        return False

    def render_screen2_png(self, path, scale=2):
        # Decode real TMS9918A SCREEN 2 VRAM!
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
        # Render authentic TMS9918A sprites (8x8 or 16x16 per VDP Reg 1 bit 1, strictly <=4 sprites/scanline!)
        size16 = bool(self.vdp_regs[1] & 0x02)
        spr_h = 16 if size16 else 8
        sprites = []
        for s in range(32):
            sy = self.vram[0x1B00 + s*4]
            if sy == 0xD0: break
            sx = self.vram[0x1B00 + s*4 + 1]
            sp = self.vram[0x1B00 + s*4 + 2]
            attr = self.vram[0x1B00 + s*4 + 3]
            sc = attr & 0x0F
            if attr & 0x80:
                sx -= 32  # TMS9918A Early Clock bit
            y = (sy + 1) & 0xFF
            if y >= 224:
                y -= 256  # Wrap-around top of screen
            sprites.append((sx, y, sp, sc))
        # Per-scanline authentic TMS9918A 4-sprite limit & priority (lowest index on top!)
        self.max_sprites_on_line = 0
        for py in range(192):
            active = []
            for sx, y, sp, sc in sprites:
                if y <= py < y + spr_h:
                    active.append((sx, y, sp, sc))
            if len(active) > self.max_sprites_on_line:
                self.max_sprites_on_line = len(active)
            # Hardware renders only first 4 active sprites on this scanline; lowest index wins overlap
            for sx, y, sp, sc in reversed(active[:4]):
                if sc == 0:
                    continue
                dy = py - y
                if size16:
                    base_sp = sp & 0xFC
                    left_bits  = self.vram[0x3800 + (base_sp + (0 if dy < 8 else 1))*8 + (dy & 7)]
                    right_bits = self.vram[0x3800 + (base_sp + (2 if dy < 8 else 3))*8 + (dy & 7)]
                    for dx in range(8):
                        px = sx + dx
                        if 0 <= px < 256 and (left_bits & (0x80 >> dx)):
                            fb[py][px] = sc
                    for dx in range(8):
                        px = sx + 8 + dx
                        if 0 <= px < 256 and (right_bits & (0x80 >> dx)):
                            fb[py][px] = sc
                else:
                    bits = self.vram[0x3800 + sp*8 + dy]
                    for dx in range(8):
                        px = sx + dx
                        if 0 <= px < 256 and (bits & (0x80 >> dx)):
                            fb[py][px] = sc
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

base = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06/build"
for tag, fn in [("edA", "pj06_edA_slide.rom"), ("edC", "pj06_edC_smooth2px.rom")]:
    with open(os.path.join(base, fn), "rb") as f:
        rom = f.read()
    emu = MSX1Emu(rom)
    # Run 30 frames at boot (mid-typewriter!)
    for _ in range(30):
        assert emu.run_frame(), f"{tag} failed to reach HALT!"
    emu.render_screen2_png(os.path.join(base, f"verify_{tag}_boot_tw.png"), scale=2)

    # Hold RIGHT arrow (row 8 bit 7 = 0) for 15 frames to trigger walking + 2px mid-scroll in Ed.C!
    emu.keys[8] = 0x7F
    for _ in range(15):
        assert emu.run_frame(), f"{tag} failed during movement!"
    emu.keys[8] = 0xFF
    cam_x = emu.mem[0xD230] | (emu.mem[0xD231] << 8)
    pl_x  = emu.mem[0xD210] | (emu.mem[0xD211] << 8)
    emu.render_screen2_png(os.path.join(base, f"verify_{tag}_walk.png"), scale=2)
    print(f"[{tag}] VERIFIED! PL_X={pl_x}, CAM_X={cam_x} (sub_x={cam_x&7}), PSG writes={emu.psg_writes}")
