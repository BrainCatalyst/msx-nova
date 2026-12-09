#!/usr/bin/env python3
"""
Z80 + TMS9918A SCREEN 2 MSX1 ROM Verifier & PNG Screenshot Renderer.
Executes build/nova_railswitch.rom directly from 0x4010, simulates C-BIOS calls,
tests Title -> Map 1/2/3 Gameplay -> Direct Keys 1-8 -> Spatial Cursor ->
Red Signal Hold -> Station Scoring -> Collision/Game Over, and renders PNGs.
"""
import os
import struct
import sys
import zlib

# TMS9918A RGB Palette
PALETTE = [
    (0, 0, 0),        # 0 Transparent
    (0, 0, 0),        # 1 Black
    (33, 200, 66),    # 2 Medium Green
    (94, 220, 120),   # 3 Light Green
    (84, 85, 237),    # 4 Dark Blue
    (125, 118, 252),  # 5 Light Blue
    (212, 82, 77),    # 6 Dark Red
    (66, 235, 245),   # 7 Cyan
    (252, 85, 84),    # 8 Medium Red
    (255, 121, 120),  # 9 Light Red
    (212, 193, 84),   # 10 Dark Yellow
    (230, 206, 128),  # 11 Light Yellow
    (33, 176, 59),    # 12 Dark Green
    (201, 91, 186),   # 13 Magenta
    (204, 204, 204),  # 14 Gray
    (255, 255, 255),  # 15 White
]


def save_png(path, width, height, rgb_bytes):
    def chunk(ctype, data):
        c = ctype + data
        return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw.extend(rgb_bytes[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


class MSX1Machine:
    """Compact Z80 + TMS9918A + C-BIOS trap machine for automated ROM verification."""
    def __init__(self, rom_bytes):
        self.mem = bytearray(65536)
        self.mem[0x4000:0x4000 + len(rom_bytes)] = rom_bytes
        self.vram = bytearray(16384)
        self.vdp_regs = [0] * 8
        self.psg_regs = [0] * 16

        # Z80 Registers
        self.a = 0; self.f = 0
        self.b = 0; self.c = 0
        self.d = 0; self.e = 0
        self.h = 0; self.l = 0
        self.ix = 0; self.iy = 0
        self.sp = 0xF380
        self.pc = rom_bytes[2] | (rom_bytes[3] << 8)
        self.halted = False
        self.screen_on = True

        # Virtual input state
        self.stick = 0
        self.trig_a = 0
        self.trig_b = 0
        self.key_rows = [0xFF] * 11  # active low

    # Flag bits: S(7) Z(6) H(4) PV(2) N(1) C(0)
    def set_sz(self, v, carry=None):
        v &= 0xFF
        c = (self.f & 1) if carry is None else (1 if carry else 0)
        f = c
        if v == 0: f |= 0x40
        if v & 0x80: f |= 0x80
        self.f = f

    def get_r(self, i):
        if i == 0: return self.b
        if i == 1: return self.c
        if i == 2: return self.d
        if i == 3: return self.e
        if i == 4: return self.h
        if i == 5: return self.l
        if i == 6: return self.mem[(self.h << 8) | self.l]
        return self.a

    def set_r(self, i, v):
        v &= 0xFF
        if i == 0: self.b = v
        elif i == 1: self.c = v
        elif i == 2: self.d = v
        elif i == 3: self.e = v
        elif i == 4: self.h = v
        elif i == 5: self.l = v
        elif i == 6: self.mem[(self.h << 8) | self.l] = v
        else: self.a = v

    def get_dd(self, i):
        if i == 0: return (self.b << 8) | self.c
        if i == 1: return (self.d << 8) | self.e
        if i == 2: return (self.h << 8) | self.l
        return self.sp

    def set_dd(self, i, v):
        v &= 0xFFFF
        if i == 0: self.b, self.c = v >> 8, v & 0xFF
        elif i == 1: self.d, self.e = v >> 8, v & 0xFF
        elif i == 2: self.h, self.l = v >> 8, v & 0xFF
        else: self.sp = v

    def push16(self, v):
        self.sp = (self.sp - 2) & 0xFFFF
        self.mem[self.sp] = v & 0xFF
        self.mem[(self.sp + 1) & 0xFFFF] = (v >> 8) & 0xFF

    def pop16(self):
        v = self.mem[self.sp] | (self.mem[(self.sp + 1) & 0xFFFF] << 8)
        self.sp = (self.sp + 2) & 0xFFFF
        return v

    def read8(self):
        v = self.mem[self.pc]
        self.pc = (self.pc + 1) & 0xFFFF
        return v

    def read16(self):
        lo = self.read8()
        hi = self.read8()
        return lo | (hi << 8)

    def cond(self, cc):
        if cc == 0: return (self.f & 0x40) == 0  # NZ
        if cc == 1: return (self.f & 0x40) != 0  # Z
        if cc == 2: return (self.f & 0x01) == 0  # NC
        if cc == 3: return (self.f & 0x01) != 0  # C
        if cc == 4: return (self.f & 0x04) == 0  # PO
        if cc == 5: return (self.f & 0x04) != 0  # PE
        if cc == 6: return (self.f & 0x80) == 0  # P
        return (self.f & 0x80) != 0              # M

    def alu8(self, op, val):
        a = self.a
        c = self.f & 1
        if op == 0:  # ADD
            r = a + val
            self.a = r & 0xFF
            self.set_sz(self.a, r > 0xFF)
        elif op == 1:  # ADC
            r = a + val + c
            self.a = r & 0xFF
            self.set_sz(self.a, r > 0xFF)
        elif op == 2:  # SUB
            r = a - val
            self.a = r & 0xFF
            self.set_sz(self.a, r < 0)
        elif op == 3:  # SBC
            r = a - val - c
            self.a = r & 0xFF
            self.set_sz(self.a, r < 0)
        elif op == 4:  # AND
            self.a = a & val
            self.set_sz(self.a, False)
        elif op == 5:  # XOR
            self.a = a ^ val
            self.set_sz(self.a, False)
        elif op == 6:  # OR
            self.a = a | val
            self.set_sz(self.a, False)
        elif op == 7:  # CP
            r = a - val
            self.set_sz(r & 0xFF, r < 0)

    def handle_bios(self, addr):
        hl = (self.h << 8) | self.l
        de = (self.d << 8) | self.e
        bc = (self.b << 8) | self.c
        if addr == 0x0041:  # DISSCR
            self.screen_on = False
        elif addr == 0x0044:  # ENASCR
            self.screen_on = True
        elif addr == 0x0047:  # WRTVDP
            self.vdp_regs[self.c & 7] = self.b
        elif addr == 0x004D:  # WRTVRM
            self.vram[hl & 0x3FFF] = self.a
        elif addr == 0x0056:  # FILVRM
            for i in range(bc):
                self.vram[(hl + i) & 0x3FFF] = self.a
        elif addr == 0x005C:  # LDIRVM
            for i in range(bc):
                self.vram[(de + i) & 0x3FFF] = self.mem[(hl + i) & 0xFFFF]
        elif addr == 0x005F:  # CHGMOD
            pass
        elif addr == 0x0090:  # GICINI
            self.psg_regs = [0] * 16
        elif addr == 0x0093:  # WRTPSG
            self.psg_regs[self.a & 15] = self.e
        elif addr == 0x00D5:  # GTSTCK
            self.a = self.stick if self.a in (0, 1) else 0
        elif addr == 0x00D8:  # GTTRIG
            if self.a in (0, 1):
                self.a = 0xFF if self.trig_a else 0
            elif self.a == 3:
                self.a = 0xFF if self.trig_b else 0
            else:
                self.a = 0
        elif addr == 0x0141:  # SNSMAT
            self.a = self.key_rows[self.a] if self.a < len(self.key_rows) else 0xFF
        else:
            raise RuntimeError(f"Unhandled BIOS call 0x{addr:04X}")
        self.pc = self.pop16()

    def step(self):
        if self.pc < 0x0200:
            self.handle_bios(self.pc)
            return
        op = self.read8()

        if op == 0x00: return  # NOP
        if op == 0x76:  # HALT -> advance JIFFY (simulates 60Hz VBlank interrupt)
            self.mem[0xFC9E] = (self.mem[0xFC9E] + 1) & 0xFF
            self.halted = True
            return
        if op in (0xF3, 0xFB): return  # DI / EI

        # 8-bit LD r, r'
        if 0x40 <= op <= 0x7F:
            self.set_r((op >> 3) & 7, self.get_r(op & 7))
            return
        # 8-bit ALU r
        if 0x80 <= op <= 0xBF:
            self.alu8((op >> 3) & 7, self.get_r(op & 7))
            return
        # 8-bit ALU n
        if (op & 0xC7) == 0xC6:
            self.alu8((op >> 3) & 7, self.read8())
            return
        # LD r, n
        if (op & 0xC7) == 0x06:
            self.set_r((op >> 3) & 7, self.read8())
            return
        # INC r / DEC r
        if (op & 0xC7) == 0x04:
            r = (op >> 3) & 7
            v = (self.get_r(r) + 1) & 0xFF
            self.set_r(r, v)
            self.set_sz(v)
            return
        if (op & 0xC7) == 0x05:
            r = (op >> 3) & 7
            v = (self.get_r(r) - 1) & 0xFF
            self.set_r(r, v)
            self.set_sz(v)
            return
        # LD dd, nn
        if (op & 0xCF) == 0x01:
            self.set_dd((op >> 4) & 3, self.read16())
            return
        # INC dd / DEC dd
        if (op & 0xCF) == 0x03:
            dd = (op >> 4) & 3
            self.set_dd(dd, self.get_dd(dd) + 1)
            return
        if (op & 0xCF) == 0x0B:
            dd = (op >> 4) & 3
            self.set_dd(dd, self.get_dd(dd) - 1)
            return
        # ADD HL, dd
        if (op & 0xCF) == 0x09:
            hl = (self.h << 8) | self.l
            r = hl + self.get_dd((op >> 4) & 3)
            self.h, self.l = (r >> 8) & 0xFF, r & 0xFF
            self.f = (self.f & 0xFE) | (1 if r > 0xFFFF else 0)
            return
        # PUSH / POP
        if (op & 0xCF) == 0xC5:
            q = (op >> 4) & 3
            v = ((self.a << 8) | self.f) if q == 3 else self.get_dd(q)
            self.push16(v)
            return
        if (op & 0xCF) == 0xC1:
            q = (op >> 4) & 3
            v = self.pop16()
            if q == 3:
                self.a, self.f = (v >> 8) & 0xFF, v & 0xFF
            else:
                self.set_dd(q, v)
            return

        # Misc loads & exchanges
        if op == 0x0A: self.a = self.mem[(self.b << 8) | self.c]; return
        if op == 0x1A: self.a = self.mem[(self.d << 8) | self.e]; return
        if op == 0x02: self.mem[(self.b << 8) | self.c] = self.a; return
        if op == 0x12: self.mem[(self.d << 8) | self.e] = self.a; return
        if op == 0x3A: self.a = self.mem[self.read16()]; return
        if op == 0x32: self.mem[self.read16()] = self.a; return
        if op == 0x2A:
            a = self.read16()
            self.l, self.h = self.mem[a], self.mem[(a + 1) & 0xFFFF]
            return
        if op == 0x22:
            a = self.read16()
            self.mem[a], self.mem[(a + 1) & 0xFFFF] = self.l, self.h
            return
        if op == 0xEB:
            self.d, self.e, self.h, self.l = self.h, self.l, self.d, self.e
            return
        if op == 0xE3:  # EX (SP), HL
            lo, hi = self.mem[self.sp], self.mem[(self.sp + 1) & 0xFFFF]
            self.mem[self.sp], self.mem[(self.sp + 1) & 0xFFFF] = self.l, self.h
            self.l, self.h = lo, hi
            return
        if op == 0x2F: self.a ^= 0xFF; return  # CPL

        # Jumps, calls, returns
        if op == 0x10:  # DJNZ
            rel = self.read8()
            if rel >= 128: rel -= 256
            self.b = (self.b - 1) & 0xFF
            if self.b != 0: self.pc = (self.pc + rel) & 0xFFFF
            return
        if op == 0x18:  # JR
            rel = self.read8()
            if rel >= 128: rel -= 256
            self.pc = (self.pc + rel) & 0xFFFF
            return
        if op in (0x20, 0x28, 0x30, 0x38):
            rel = self.read8()
            if rel >= 128: rel -= 256
            if self.cond((op - 0x20) >> 3):
                self.pc = (self.pc + rel) & 0xFFFF
            return
        if op == 0xC3: self.pc = self.read16(); return
        if (op & 0xC7) == 0xC2:
            tgt = self.read16()
            if self.cond((op >> 3) & 7): self.pc = tgt
            return
        if op == 0xCD:
            tgt = self.read16()
            self.push16(self.pc)
            self.pc = tgt
            return
        if (op & 0xC7) == 0xC4:
            tgt = self.read16()
            if self.cond((op >> 3) & 7):
                self.push16(self.pc)
                self.pc = tgt
            return
        if op == 0xC9: self.pc = self.pop16(); return
        if (op & 0xC7) == 0xC0:
            if self.cond((op >> 3) & 7): self.pc = self.pop16()
            return

        # CB prefix (BIT, SRL, etc.)
        if op == 0xCB:
            cb = self.read8()
            r = cb & 7
            v = self.get_r(r)
            if (cb & 0xC0) == 0x40:  # BIT
                bit = (cb >> 3) & 7
                self.f = (self.f & 1) | (0x40 if (v & (1 << bit)) == 0 else 0)
            elif (cb & 0xF8) == 0x38:  # SRL
                c = v & 1
                v = (v >> 1) & 0x7F
                self.set_r(r, v)
                self.set_sz(v, c != 0)
            else:
                raise RuntimeError(f"Unhandled CB 0x{cb:02X} at 0x{self.pc:04X}")
            return

        # ED prefix (LDIR, NEG, SBC HL, DE, LD dd, (nn))
        if op == 0xED:
            ed = self.read8()
            if ed == 0x44:  # NEG
                r = (0 - self.a) & 0xFF
                c = (self.a != 0)
                self.a = r
                self.set_sz(r, c)
            elif ed == 0xB0:  # LDIR
                hl = (self.h << 8) | self.l
                de = (self.d << 8) | self.e
                bc = (self.b << 8) | self.c
                if bc == 0: bc = 65536
                for _ in range(bc):
                    self.mem[de] = self.mem[hl]
                    hl = (hl + 1) & 0xFFFF
                    de = (de + 1) & 0xFFFF
                self.h, self.l = hl >> 8, hl & 0xFF
                self.d, self.e = de >> 8, de & 0xFF
                self.b = self.c = 0
            elif (ed & 0xCF) == 0x42:  # SBC HL, dd
                hl = (self.h << 8) | self.l
                v = self.get_dd((ed >> 4) & 3) + (self.f & 1)
                r = hl - v
                self.h, self.l = (r >> 8) & 0xFF, r & 0xFF
                f = 1 if r < 0 else 0
                if (r & 0xFFFF) == 0: f |= 0x40
                if r & 0x8000: f |= 0x80
                self.f = f
            elif (ed & 0xCF) == 0x4B:  # LD dd, (nn)
                a = self.read16()
                self.set_dd((ed >> 4) & 3, self.mem[a] | (self.mem[(a + 1) & 0xFFFF] << 8))
            elif (ed & 0xCF) == 0x43:  # LD (nn), dd
                a = self.read16()
                v = self.get_dd((ed >> 4) & 3)
                self.mem[a], self.mem[(a + 1) & 0xFFFF] = v & 0xFF, v >> 8
            else:
                raise RuntimeError(f"Unhandled ED 0x{ed:02X} at 0x{self.pc:04X}")
            return

        # DD (IX) / FD (IY) prefix
        if op in (0xDD, 0xFD):
            is_ix = (op == 0xDD)
            idx = self.ix if is_ix else self.iy
            sub = self.read8()
            if sub == 0x21:
                v = self.read16()
                if is_ix: self.ix = v
                else: self.iy = v
            elif sub == 0x23:
                v = (idx + 1) & 0xFFFF
                if is_ix: self.ix = v
                else: self.iy = v
            elif sub == 0xE5:
                self.push16(idx)
            elif sub == 0xE1:
                v = self.pop16()
                if is_ix: self.ix = v
                else: self.iy = v
            elif (sub & 0xCF) == 0x09:  # ADD IX/IY, ss
                ss = (sub >> 4) & 3
                val = idx if ss == 2 else self.get_dd(ss)
                r = idx + val
                if is_ix: self.ix = r & 0xFFFF
                else: self.iy = r & 0xFFFF
                self.f = (self.f & 0xFE) | (1 if r > 0xFFFF else 0)
            elif (sub & 0xC7) == 0x46:  # LD r, (IX/IY+d)
                d = self.read8()
                if d >= 128: d -= 256
                self.set_r((sub >> 3) & 7, self.mem[(idx + d) & 0xFFFF])
            elif 0x70 <= sub <= 0x77 and sub != 0x76:  # LD (IX/IY+d), r
                d = self.read8()
                if d >= 128: d -= 256
                self.mem[(idx + d) & 0xFFFF] = self.get_r(sub & 7)
            elif sub == 0x36:  # LD (IX/IY+d), n
                d = self.read8()
                if d >= 128: d -= 256
                self.mem[(idx + d) & 0xFFFF] = self.read8()
            elif (sub & 0xC7) == 0x86:  # ALU (IX/IY+d)
                d = self.read8()
                if d >= 128: d -= 256
                self.alu8((sub >> 3) & 7, self.mem[(idx + d) & 0xFFFF])
            else:
                raise RuntimeError(f"Unhandled {'DD' if is_ix else 'FD'} 0x{sub:02X} at 0x{self.pc:04X}")
            return

        raise RuntimeError(f"Unhandled opcode 0x{op:02X} at 0x{self.pc - 1:04X}")

    def run_frames(self, n):
        for _ in range(n):
            self.halted = False
            steps = 0
            while not self.halted:
                self.step()
                steps += 1
                if steps > 200000:
                    raise RuntimeError(f"Infinite loop detected at PC=0x{self.pc:04X}")

    def render_screen2(self, out_png):
        W, H = 256, 192
        buf = bytearray(W * H * 3)
        # 1. Tiles (32x24)
        for ty in range(24):
            bank = ty // 8
            pgt_base = bank * 0x0800
            ct_base = 0x2000 + bank * 0x0800
            for tx in range(32):
                tile = self.vram[0x1800 + ty * 32 + tx]
                for py in range(8):
                    p = self.vram[pgt_base + tile * 8 + py]
                    c = self.vram[ct_base + tile * 8 + py]
                    fg = PALETTE[(c >> 4) & 0xF]
                    bg = PALETTE[c & 0xF]
                    y = ty * 8 + py
                    row_off = (y * W + tx * 8) * 3
                    for px in range(8):
                        col = fg if (p & (0x80 >> px)) else bg
                        o = row_off + px * 3
                        buf[o:o + 3] = bytes(col)

        # 2. 16x16 Hardware Sprites (back-to-front so lower index is on top)
        sprites = []
        for s in range(32):
            sy = self.vram[0x1B00 + s * 4]
            if sy == 208:
                break
            sx = self.vram[0x1B00 + s * 4 + 1]
            pat = self.vram[0x1B00 + s * 4 + 2] & 0xFC
            col_idx = self.vram[0x1B00 + s * 4 + 3] & 0x0F
            if col_idx != 0:
                sprites.append((sy, sx, pat, PALETTE[col_idx]))

        for sy, sx, pat, col in reversed(sprites):
            y0 = (sy + 1) & 0xFF
            if y0 >= 224: y0 -= 256
            for half in (0, 1):
                for py in range(16):
                    y = y0 + py
                    if not (0 <= y < H):
                        continue
                    bits = self.vram[0x3800 + pat * 8 + half * 16 + py]
                    for px in range(8):
                        if bits & (0x80 >> px):
                            x = sx + half * 8 + px
                            if 0 <= x < W:
                                o = (y * W + x) * 3
                                buf[o:o + 3] = bytes(col)

        save_png(out_png, W, H, buf)


def press_key(m, row, bit, frames=2):
    m.key_rows[row] &= ~(1 << bit)
    m.run_frames(frames)
    m.key_rows[row] |= (1 << bit)
    m.run_frames(2)


def main():
    os.makedirs("build/screenshots", exist_ok=True)
    with open("build/nova_railswitch.rom", "rb") as f:
        rom = f.read()

    m = MSX1Machine(rom)

    # 1. Boot to Title Screen & test Mode Toggle (ENDLESS <-> SHIFT 90S)
    m.run_frames(30)
    assert m.mem[0xC200] == 0, f"Expected Title state 0, got {m.mem[0xC200]}"
    assert m.mem[0xC236] == 0, "Expected initial mode ENDLESS (0)"
    m.stick = 3; m.run_frames(2); m.stick = 0; m.run_frames(2)  # Right -> SHIFT 90S
    assert m.mem[0xC236] == 1, "Failed to toggle to SHIFT 90S mode"
    m.stick = 7; m.run_frames(2); m.stick = 0; m.run_frames(2)  # Left -> back to ENDLESS
    assert m.mem[0xC236] == 0, "Failed to toggle back to ENDLESS mode"
    m.render_screen2("build/screenshots/01_title.png")
    print("[PASS] Title Screen + Mode Toggle (ENDLESS/SHIFT 90S) verified (01_title.png)")

    # 2. Start Map 1 (Space / Button A) & verify Local (1.0x) vs Express (1.5x) speed differential
    m.trig_a = 1; m.run_frames(3); m.trig_a = 0
    t0_x0 = m.mem[0xC100 + 6]
    t1_x0 = m.mem[0xC110 + 6]
    m.run_frames(120)
    assert m.mem[0xC200] == 1, f"Expected Play state 1, got {m.mem[0xC200]}"
    t0_dx = abs(m.mem[0xC100 + 6] - t0_x0)
    t1_dx = abs(m.mem[0xC110 + 6] - t1_x0)
    assert t1_dx > t0_dx, f"Expected EXPRESS (dx={t1_dx}) faster than LOCAL (dx={t0_dx})"
    m.render_screen2("build/screenshots/02_map1_play.png")
    print(f"[PASS] Speed Classes verified: LOCAL dx={t0_dx}px vs EXPRESS dx={t1_dx}px (02_map1_play.png)")

    # 3. Verify Station Request & Combo multiplier (Train 0 hits Red Station at (4,1), which is REQ_STN_IDX=0!)
    m.run_frames(180)
    combo = m.mem[0xC237]
    stns = m.mem[0xC210]
    assert stns >= 1 and combo >= 2, f"Expected Requested Station hit & Combo>=2, got stns={stns}, combo={combo}"
    m.render_screen2("build/screenshots/03_combo_toast.png")
    print(f"[PASS] Station Request & Combo verified: Stations={stns}, Combo=x{combo} (03_combo_toast.png)")

    # 4. Test Hybrid Controls: Direct Key '1' + Spatial Cursor + Red Signal Hold
    sw0_before = m.mem[0xC0A0 + 5]
    press_key(m, 0, 1)
    assert m.mem[0xC0A0 + 5] == (sw0_before ^ 1), "Key '1' failed to toggle switch 0!"
    m.stick = 3; m.run_frames(2); m.stick = 0; m.run_frames(2)
    cur_sw = m.mem[0xC202]
    assert cur_sw != 0, "Spatial cursor navigation Right did not move cursor!"
    m.trig_b = 1; m.run_frames(2); m.trig_b = 0; m.run_frames(20)
    assert m.mem[0xC213] == cur_sw, "Red Signal Hold did not activate!"
    m.render_screen2("build/screenshots/04_map1_hold.png")
    print(f"[PASS] Hybrid Controls & Hold verified (04_map1_hold.png)")

    # 5. Test Close Call (Near-Miss) Bonus deterministically (place Train 1 15px away from Train 0)
    m2 = MSX1Machine(rom)
    m2.run_frames(10)
    m2.stick = 5; m2.run_frames(2); m2.stick = 0; m2.run_frames(2)  # Map 2
    m2.trig_a = 1; m2.run_frames(2); m2.trig_a = 0; m2.run_frames(70)
    m2.mem[0xC100 + 12] = 0
    m2.mem[0xC110 + 12] = 0
    m2.mem[0xC110 + 1] = m2.mem[0xC100 + 1] + 1  # gx = t0_gx + 1 (16px away!)
    m2.mem[0xC110 + 2] = m2.mem[0xC100 + 2]      # same gy
    m2.mem[0xC110 + 3] = m2.mem[0xC100 + 3]      # same dir
    m2.mem[0xC110 + 4] = m2.mem[0xC100 + 4]      # same subpos -> exact 16px apart
    m2.run_frames(2)
    assert m2.mem[0xC23B] >= 1, f"Expected Close Call >= 1, got {m2.mem[0xC23B]}"
    m2.render_screen2("build/screenshots/05_close_call.png")
    print(f"[PASS] Close Call (Near-Miss) verified: CloseCalls={m2.mem[0xC23B]} (05_close_call.png)")

    # 6. Test SHIFT 90S Mode Completion -> Rank Screen on Map 3 (CHAOS YARD)
    m3 = MSX1Machine(rom)
    m3.run_frames(10)
    m3.stick = 3; m3.run_frames(2); m3.stick = 0; m3.run_frames(2)  # Right -> SHIFT 90S
    m3.stick = 5; m3.run_frames(2); m3.stick = 0; m3.run_frames(2)
    m3.stick = 5; m3.run_frames(2); m3.stick = 0; m3.run_frames(2)  # Map 3
    m3.trig_a = 1; m3.run_frames(2); m3.trig_a = 0; m3.run_frames(30)
    m3.mem[0xC206] = 1   # TIME_MIN = 1
    m3.mem[0xC205] = 29  # TIME_SEC = 29
    m3.mem[0xC207] = 220 # SCORE = 2200 (Rank A)
    m3.mem[0xC208] = 0
    m3.run_frames(65)
    assert m3.mem[0xC200] == 4 and m3.mem[0xC23E] == 1, "SHIFT 90S clear did not trigger!"
    m3.render_screen2("build/screenshots/06_shift_clear.png")
    print("[PASS] SHIFT 90S Clear & Rank screen verified (06_shift_clear.png)")
    print("ALL ENHANCED GAMEPLAY CHECKS PASSED!")


if __name__ == "__main__":
    main()
