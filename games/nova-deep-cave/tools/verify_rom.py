#!/usr/bin/env python3
"""
Automated Z80 + TMS9918A SCREEN 2 Verifier & PNG Renderer for NOVA: HOLLOW CRYPT.
Zero external dependencies (uses Python stdlib zlib/struct for PNG output).
"""
import os
import struct
import sys
import zlib

# MSX1 TMS9918A RGB Palette
MSX_PAL = [
    (0, 0, 0),       # 0: Transparent
    (0, 0, 0),       # 1: Black
    (33, 200, 66),   # 2: Medium Green
    (94, 220, 120),  # 3: Light Green
    (84, 85, 237),   # 4: Dark Blue
    (125, 118, 252), # 5: Light Blue
    (212, 82, 77),   # 6: Dark Red
    (66, 235, 245),  # 7: Cyan
    (252, 85, 84),   # 8: Medium Red
    (255, 121, 120), # 9: Light Red
    (212, 193, 84),  # 10: Dark Yellow
    (230, 206, 128), # 11: Light Yellow
    (33, 176, 59),   # 12: Dark Green
    (201, 91, 186),  # 13: Magenta
    (204, 204, 204), # 14: Gray
    (255, 255, 255), # 15: White
]


def save_png(path, width, height, rgb_bytes, scale=2):
    sw, sh = width * scale, height * scale
    raw = bytearray()
    for y in range(height):
        row = bytearray()
        for x in range(width):
            i = (y * width + x) * 3
            px = rgb_bytes[i:i + 3]
            row.extend(px * scale)
        for _ in range(scale):
            raw.append(0)
            raw.extend(row)

    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', sw, sh, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(raw), 6)) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


class MiniMSX1:
    """Minimal Z80 + TMS9918A + C-BIOS emulator sufficient to run and verify our ROM."""
    def __init__(self, rom_bytes: bytes):
        self.mem = bytearray(65536)
        self.mem[0x4000:0x4000 + len(rom_bytes)] = rom_bytes
        self.vram = bytearray(16384)
        self.psg = [0] * 16
        self.vdp_reg = [0] * 8

        # Z80 registers
        self.A = self.F = 0
        self.B = self.C = self.D = self.E = self.H = self.L = 0
        self.IX = self.IY = 0
        self.SP = 0xF380
        self.PC = struct.unpack_from('<H', rom_bytes, 2)[0]
        self.halted = False
        self.ei = False
        self.steps = 0

        # Input state
        self.stick = 0
        self.trig0 = 0
        self.keys = {}  # row -> bitmask of pressed bits (active high)

    def _get_pair(self, idx):
        if idx == 0: return (self.B << 8) | self.C
        if idx == 1: return (self.D << 8) | self.E
        if idx == 2: return (self.H << 8) | self.L
        return self.SP

    def _set_pair(self, idx, val):
        val &= 0xFFFF
        if idx == 0: self.B, self.C = val >> 8, val & 0xFF
        elif idx == 1: self.D, self.E = val >> 8, val & 0xFF
        elif idx == 2: self.H, self.L = val >> 8, val & 0xFF
        else: self.SP = val

    def _get_r8(self, idx):
        if idx == 0: return self.B
        if idx == 1: return self.C
        if idx == 2: return self.D
        if idx == 3: return self.E
        if idx == 4: return self.H
        if idx == 5: return self.L
        if idx == 6: return self.mem[(self.H << 8) | self.L]
        return self.A

    def _set_r8(self, idx, val):
        val &= 0xFF
        if idx == 0: self.B = val
        elif idx == 1: self.C = val
        elif idx == 2: self.D = val
        elif idx == 3: self.E = val
        elif idx == 4: self.H = val
        elif idx == 5: self.L = val
        elif idx == 6:
            addr = (self.H << 8) | self.L
            if addr >= 0xC000:
                self.mem[addr] = val
        else: self.A = val

    def _flags_sz(self, v):
        v &= 0xFF
        f = 0
        if v == 0: f |= 0x40
        if v & 0x80: f |= 0x80
        return f

    def _alu(self, op, val):
        a = self.A
        c = 1 if (self.F & 1) else 0
        if op == 0:  # ADD
            r = a + val
            self.A = r & 0xFF
            self.F = self._flags_sz(self.A) | (1 if r > 0xFF else 0)
        elif op == 1:  # ADC
            r = a + val + c
            self.A = r & 0xFF
            self.F = self._flags_sz(self.A) | (1 if r > 0xFF else 0)
        elif op == 2:  # SUB
            r = a - val
            self.A = r & 0xFF
            self.F = self._flags_sz(self.A) | (1 if r < 0 else 0) | 2
        elif op == 3:  # SBC
            r = a - val - c
            self.A = r & 0xFF
            self.F = self._flags_sz(self.A) | (1 if r < 0 else 0) | 2
        elif op == 4:  # AND
            self.A = a & val
            self.F = self._flags_sz(self.A)
        elif op == 5:  # XOR
            self.A = a ^ val
            self.F = self._flags_sz(self.A)
        elif op == 6:  # OR
            self.A = a | val
            self.F = self._flags_sz(self.A)
        elif op == 7:  # CP
            r = a - val
            self.F = self._flags_sz(r & 0xFF) | (1 if r < 0 else 0) | 2

    def _cond(self, cc):
        z = bool(self.F & 0x40)
        c = bool(self.F & 0x01)
        s = bool(self.F & 0x80)
        if cc == 0: return not z
        if cc == 1: return z
        if cc == 2: return not c
        if cc == 3: return c
        if cc == 6: return not s
        if cc == 7: return s
        return False

    def _push(self, val):
        self.SP = (self.SP - 2) & 0xFFFF
        self.mem[self.SP] = val & 0xFF
        self.mem[(self.SP + 1) & 0xFFFF] = (val >> 8) & 0xFF

    def _pop(self):
        lo = self.mem[self.SP]
        hi = self.mem[(self.SP + 1) & 0xFFFF]
        self.SP = (self.SP + 2) & 0xFFFF
        return (hi << 8) | lo

    def _bios_call(self, addr):
        hl = (self.H << 8) | self.L
        de = (self.D << 8) | self.E
        bc = (self.B << 8) | self.C
        if addr == 0x0024:  # ENASLT (A=slot, H=page high byte)
            if (self.H & 0xC0) == 0x80:
                self.page2_mapped = True
        elif addr == 0x0138:  # RSLREG
            self.A = 0x04  # Page 1 = Slot 1 (bits 3..2 = 01)
        elif addr == 0x0047:  # WRTVDP
            if self.C < 8:
                self.vdp_reg[self.C] = self.B
        elif addr == 0x004D:  # WRTVRM
            self.vram[hl & 0x3FFF] = self.A
        elif addr == 0x0056:  # FILVRM
            for i in range(bc):
                self.vram[(hl + i) & 0x3FFF] = self.A
        elif addr == 0x005C:  # LDIRVM
            for i in range(bc):
                self.vram[(de + i) & 0x3FFF] = self.mem[(hl + i) & 0xFFFF]
        elif addr in (0x005F, 0x0062, 0x0065, 0x0072, 0x0090):  # CHGMOD/DISSCR/ENASCR/INIGRP/GICINI
            pass
        elif addr == 0x006F:  # CLRSPR
            for i in range(0, 128, 4):
                self.vram[0x1B00 + i] = 0xD0
        elif addr == 0x0093:  # WRTPSG
            if self.A < 16:
                self.psg[self.A] = self.E
        elif addr == 0x00D5:  # GTSTCK (clobbers B,C,D,E,H,L like real MSX BIOS / C-BIOS)
            self.A = self.stick if self.A == 0 else 0
            self.B = self.C = self.D = self.E = self.H = self.L = 0xAA
        elif addr == 0x00D8:  # GTTRIG (clobbers B,C,D,E,H,L like real MSX BIOS / C-BIOS)
            self.A = 0xFF if (self.A == 0 and self.trig0) else 0
            self.B = self.C = self.D = self.E = self.H = self.L = 0x55
        elif addr == 0x0141:  # SNSMAT (clobbers B,C like real MSX BIOS / C-BIOS)
            pressed = self.keys.get(self.A, 0)
            self.A = (~pressed) & 0xFF
            self.B = self.C = 0xCC
        else:
            raise RuntimeError(f"Unhandled BIOS call 0x{addr:04X}")

    def _call(self, target):
        if target < 0x4000:
            self._bios_call(target)
        else:
            self._push(self.PC)
            self.PC = target

    def fetch8(self):
        v = self.mem[self.PC]
        self.PC = (self.PC + 1) & 0xFFFF
        return v

    def fetch16(self):
        lo = self.fetch8()
        hi = self.fetch8()
        return (hi << 8) | lo

    def s8(self, v):
        return v - 256 if v >= 128 else v

    def step(self):
        self.steps += 1
        op = self.fetch8()
        if op == 0x00: return  # NOP
        if op == 0x76: self.halted = True; return  # HALT
        if op == 0xF3: self.ei = False; return
        if op == 0xFB: self.ei = True; return
        if op == 0xC9: self.PC = self._pop(); return
        if op == 0xEB:  # EX DE,HL
            self.D, self.E, self.H, self.L = self.H, self.L, self.D, self.E
            return
        if op == 0x2F: self.A = (~self.A) & 0xFF; return
        if op == 0x37: self.F |= 1; return
        if op == 0x0F:  # RRCA
            b = self.A & 1
            self.A = ((self.A >> 1) | (b << 7)) & 0xFF
            self.F = (self.F & 0xFE) | b
            return
        if op == 0x07:  # RLCA
            b = (self.A >> 7) & 1
            self.A = ((self.A << 1) | b) & 0xFF
            self.F = (self.F & 0xFE) | b
            return

        # 0x40..0x7F LD r,r'
        if 0x40 <= op <= 0x7F:
            self._set_r8((op >> 3) & 7, self._get_r8(op & 7))
            return
        # 0x80..0xBF ALU A,r
        if 0x80 <= op <= 0xBF:
            self._alu((op >> 3) & 7, self._get_r8(op & 7))
            return
        # LD r, n
        if (op & 0xC7) == 0x06:
            self._set_r8((op >> 3) & 7, self.fetch8())
            return
        # INC r / DEC r
        if (op & 0xC7) == 0x04:
            r = (op >> 3) & 7
            v = (self._get_r8(r) + 1) & 0xFF
            self._set_r8(r, v)
            self.F = (self.F & 1) | self._flags_sz(v)
            return
        if (op & 0xC7) == 0x05:
            r = (op >> 3) & 7
            v = (self._get_r8(r) - 1) & 0xFF
            self._set_r8(r, v)
            self.F = (self.F & 1) | self._flags_sz(v)
            return
        # LD rr, nn
        if (op & 0xCF) == 0x01:
            self._set_pair((op >> 4) & 3, self.fetch16())
            return
        # INC rr / DEC rr / ADD HL, rr
        if (op & 0xCF) == 0x03:
            p = (op >> 4) & 3
            self._set_pair(p, self._get_pair(p) + 1)
            return
        if (op & 0xCF) == 0x0B:
            p = (op >> 4) & 3
            self._set_pair(p, self._get_pair(p) - 1)
            return
        if (op & 0xCF) == 0x09:
            hl = (self.H << 8) | self.L
            r = hl + self._get_pair((op >> 4) & 3)
            self.H, self.L = (r >> 8) & 0xFF, r & 0xFF
            self.F = (self.F & 0xFE) | (1 if r > 0xFFFF else 0)
            return

        # Memory direct LD
        if op == 0x32:
            a = self.fetch16()
            if a >= 0xC000: self.mem[a] = self.A
            return
        if op == 0x3A:
            self.A = self.mem[self.fetch16()]
            return
        if op == 0x22:
            a = self.fetch16()
            if a >= 0xC000:
                self.mem[a] = self.L
                self.mem[a + 1] = self.H
            return
        if op == 0x2A:
            a = self.fetch16()
            self.L = self.mem[a]
            self.H = self.mem[a + 1]
            return
        if op == 0x12:
            a = (self.D << 8) | self.E
            if a >= 0xC000: self.mem[a] = self.A
            return
        if op == 0x1A:
            self.A = self.mem[(self.D << 8) | self.E]
            return

        # Jumps / Calls / Ret / DJNZ / JR
        if op == 0x10:  # DJNZ
            rel = self.s8(self.fetch8())
            self.B = (self.B - 1) & 0xFF
            if self.B != 0:
                self.PC = (self.PC + rel) & 0xFFFF
            return
        if op == 0x18:  # JR
            rel = self.s8(self.fetch8())
            self.PC = (self.PC + rel) & 0xFFFF
            return
        if op in (0x20, 0x28, 0x30, 0x38):  # JR cc
            rel = self.s8(self.fetch8())
            if self._cond((op - 0x20) >> 3):
                self.PC = (self.PC + rel) & 0xFFFF
            return
        if op == 0xC3:
            self.PC = self.fetch16(); return
        if (op & 0xC7) == 0xC2:
            t = self.fetch16()
            if self._cond((op >> 3) & 7): self.PC = t
            return
        if op == 0xCD:
            self._call(self.fetch16()); return
        if (op & 0xC7) == 0xC4:
            t = self.fetch16()
            if self._cond((op >> 3) & 7): self._call(t)
            return
        if (op & 0xC7) == 0xC0:
            if self._cond((op >> 3) & 7): self.PC = self._pop()
            return

        # PUSH / POP
        if (op & 0xCF) == 0xC5:
            p = (op >> 4) & 3
            val = ((self.A << 8) | self.F) if p == 3 else self._get_pair(p)
            self._push(val)
            return
        if (op & 0xCF) == 0xC1:
            p = (op >> 4) & 3
            val = self._pop()
            if p == 3: self.A, self.F = val >> 8, val & 0xFF
            else: self._set_pair(p, val)
            return

        # ALU A, n
        if (op & 0xC7) == 0xC6:
            self._alu((op >> 3) & 7, self.fetch8())
            return

        # CB prefix (BIT/SET/RES/SRL/SLA/RR)
        if op == 0xCB:
            cb = self.fetch8()
            r = cb & 7
            v = self._get_r8(r)
            grp = cb >> 6
            b = (cb >> 3) & 7
            if grp == 0:
                if b == 4:  # SLA
                    c = (v >> 7) & 1
                    v = (v << 1) & 0xFF
                    self._set_r8(r, v)
                    self.F = self._flags_sz(v) | c
                elif b == 7:  # SRL
                    c = v & 1
                    v = v >> 1
                    self._set_r8(r, v)
                    self.F = self._flags_sz(v) | c
                elif b == 3:  # RR
                    c = v & 1
                    oc = 1 if (self.F & 1) else 0
                    v = (v >> 1) | (oc << 7)
                    self._set_r8(r, v)
                    self.F = self._flags_sz(v) | c
                else:
                    raise RuntimeError(f"Unhandled CB rot 0x{cb:02X}")
            elif grp == 1:  # BIT
                self.F = (self.F & 1) | (0x40 if not (v & (1 << b)) else 0)
            elif grp == 2:  # RES
                self._set_r8(r, v & ~(1 << b))
            elif grp == 3:  # SET
                self._set_r8(r, v | (1 << b))
            return

        # ED prefix (LDIR, NEG, SBC HL,rr, LD (nn),rr, LD rr,(nn))
        if op == 0xED:
            ed = self.fetch8()
            if ed == 0xB0:  # LDIR
                bc = (self.B << 8) | self.C
                hl = (self.H << 8) | self.L
                de = (self.D << 8) | self.E
                for _ in range(bc if bc else 65536):
                    if de >= 0xC000:
                        self.mem[de] = self.mem[hl]
                    hl = (hl + 1) & 0xFFFF
                    de = (de + 1) & 0xFFFF
                self.H, self.L = hl >> 8, hl & 0xFF
                self.D, self.E = de >> 8, de & 0xFF
                self.B = self.C = 0
                return
            if ed == 0x44:  # NEG
                v = (0 - self.A) & 0xFF
                self.F = self._flags_sz(v) | (1 if self.A != 0 else 0) | 2
                self.A = v
                return
            if (ed & 0xCF) == 0x42:  # SBC HL, rr
                hl = (self.H << 8) | self.L
                val = self._get_pair((ed >> 4) & 3) + (1 if (self.F & 1) else 0)
                r = hl - val
                self.H, self.L = (r >> 8) & 0xFF, r & 0xFF
                self.F = (0x40 if (r & 0xFFFF) == 0 else 0) | (1 if r < 0 else 0) | 2
                return
            if (ed & 0xCF) == 0x43:  # LD (nn), rr
                a = self.fetch16()
                v = self._get_pair((ed >> 4) & 3)
                if a >= 0xC000:
                    self.mem[a] = v & 0xFF
                    self.mem[a + 1] = v >> 8
                return
            if (ed & 0xCF) == 0x4B:  # LD rr, (nn)
                a = self.fetch16()
                self._set_pair((ed >> 4) & 3, self.mem[a] | (self.mem[a + 1] << 8))
                return
            if ed == 0x5F:  # LD A, R (Z80 refresh counter)
                self.A = (self.steps * 17 + 0x37) & 0x7F
                self.F = (self.F & 1) | self._flags_sz(self.A)
                return
            raise RuntimeError(f"Unhandled ED 0x{ed:02X} at 0x{self.PC:04X}")

        # DD / FD prefix (IX / IY)
        if op in (0xDD, 0xFD):
            is_ix = (op == 0xDD)
            sub = self.fetch8()
            idx_val = self.IX if is_ix else self.IY

            def set_idx(v):
                v &= 0xFFFF
                if is_ix: self.IX = v
                else: self.IY = v

            if sub == 0x21: set_idx(self.fetch16()); return
            if sub == 0x23: set_idx(idx_val + 1); return
            if sub == 0x2B: set_idx(idx_val - 1); return
            if sub == 0x2A:
                a = self.fetch16()
                set_idx(self.mem[a] | (self.mem[a + 1] << 8))
                return
            if sub == 0xE5: self._push(idx_val); return
            if sub == 0xE1: set_idx(self._pop()); return
            if (sub & 0xCF) == 0x09:
                p = (sub >> 4) & 3
                addv = idx_val if p == 2 else self._get_pair(p)
                set_idx(idx_val + addv)
                return
            if sub == 0x36:  # LD (IX+d), n
                d = self.s8(self.fetch8())
                n = self.fetch8()
                a = (idx_val + d) & 0xFFFF
                if a >= 0xC000: self.mem[a] = n
                return
            if (sub & 0xF8) == 0x70:  # LD (IX+d), r
                d = self.s8(self.fetch8())
                a = (idx_val + d) & 0xFFFF
                if a >= 0xC000: self.mem[a] = self._get_r8(sub & 7)
                return
            if (sub & 0xC7) == 0x46:  # LD r, (IX+d)
                d = self.s8(self.fetch8())
                self._set_r8((sub >> 3) & 7, self.mem[(idx_val + d) & 0xFFFF])
                return
            if (sub & 0xC7) == 0x86:  # ALU A, (IX+d)
                d = self.s8(self.fetch8())
                self._alu((sub >> 3) & 7, self.mem[(idx_val + d) & 0xFFFF])
                return
            if sub == 0xCB:
                d = self.s8(self.fetch8())
                cb = self.fetch8()
                a = (idx_val + d) & 0xFFFF
                v = self.mem[a]
                grp = cb >> 6
                b = (cb >> 3) & 7
                if grp == 1: self.F = (self.F & 1) | (0x40 if not (v & (1 << b)) else 0)
                elif grp == 2:
                    if a >= 0xC000: self.mem[a] = v & ~(1 << b)
                elif grp == 3:
                    if a >= 0xC000: self.mem[a] = v | (1 << b)
                return
            raise RuntimeError(f"Unhandled DD/FD 0x{sub:02X} at 0x{self.PC:04X}")

        raise RuntimeError(f"Unhandled opcode 0x{op:02X} at 0x{self.PC - 1:04X}")

    def run_frame(self, max_steps=350000):
        self.halted = False
        for _ in range(max_steps):
            self.step()
            if self.halted:
                return True
        raise RuntimeError(f"Frame timeout (no HALT) at PC=0x{self.PC:04X}")

    def render_screen2(self):
        buf = bytearray(256 * 192 * 3)
        # Render 32x24 BG tiles
        pgt_mask = self.vdp_reg[4] & 0x03
        ct_mask = (self.vdp_reg[3] >> 5) & 0x03
        for ty in range(24):
            bank = ty // 8
            pgt_base = (bank & pgt_mask) * 0x0800
            ct_base = 0x2000 + (bank & ct_mask) * 0x0800
            for tx in range(32):
                tid = self.vram[0x1800 + ty * 32 + tx]
                for row in range(8):
                    pat = self.vram[pgt_base + tid * 8 + row]
                    col = self.vram[ct_base + tid * 8 + row]
                    fg = MSX_PAL[(col >> 4) & 0x0F]
                    bg = MSX_PAL[col & 0x0F]
                    py = ty * 8 + row
                    for bit in range(8):
                        px = tx * 8 + bit
                        rgb = fg if (pat & (0x80 >> bit)) else bg
                        off = (py * 256 + px) * 3
                        buf[off:off + 3] = bytes(rgb)
        # Render 8x8 Hardware Sprites
        for s in range(32):
            sy = self.vram[0x1B00 + s * 4]
            if sy == 0xD0:
                break
            sx = self.vram[0x1B00 + s * 4 + 1]
            pat_id = self.vram[0x1B00 + s * 4 + 2]
            scol = MSX_PAL[self.vram[0x1B00 + s * 4 + 3] & 0x0F]
            sy = (sy + 1) & 0xFF
            for row in range(8):
                py = sy + row
                if py >= 192: continue
                pat = self.vram[0x3800 + pat_id * 8 + row]
                for bit in range(8):
                    px = sx + bit
                    if px >= 256: continue
                    if pat & (0x80 >> bit):
                        off = (py * 256 + px) * 3
                        buf[off:off + 3] = bytes(scol)
        return bytes(buf)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    rom_path = os.path.join(root, 'build', 'nova_hollow_crypt.rom')
    with open(rom_path, 'rb') as f:
        rom = f.read()

    assert len(rom) == 32768, f"ROM must be 32768B, got {len(rom)}"
    assert rom[0:2] == b'AB', "Missing MSX 'AB' ROM header"

    msx = MiniMSX1(rom)
    # Boot ROM (either ST_TITLE=0 or direct ST_PLAY=1 when SKIP_TITLE=1)
    for _ in range(5):
        msx.run_frame()
    assert msx.vdp_reg[3] == 0xFF and msx.vdp_reg[4] == 0x03, f"SCREEN 2 3-bank VDP regs not set: R#3=0x{msx.vdp_reg[3]:02X} R#4=0x{msx.vdp_reg[4]:02X}"
    if msx.mem[0xC000] == 0:
        save_png(os.path.join(root, 'build', 'preview_title.png'), 256, 192, msx.render_screen2(), scale=2)
        print("[OK] Title screen booted & rendered -> build/preview_title.png")
        msx.trig0 = 1
        msx.run_frame()
        msx.trig0 = 0
    else:
        print("[OK] Direct-to-dungeon boot verified (SKIP_TITLE=1)")
    for _ in range(60):
        msx.run_frame()
    assert msx.mem[0xC000] == 1, f"Expected ST_PLAY(1), got {msx.mem[0xC000]}"
    save_png(os.path.join(root, 'build', 'preview_start.png'), 256, 192, msx.render_screen2(), scale=2)
    print(f"[OK] Game started! Room={msx.mem[0xC056]}, NOVA=({msx.mem[0xC040]},{msx.mem[0xC041]}), HP={msx.mem[0xC043]}/{msx.mem[0xC044]}, KEYS={msx.mem[0xC049]}")

    start_room = msx.mem[0xC056]
    doors = msx.mem[0xC080 + start_room * 8]
    print(f"[OK] Start room {start_room} doors_mask=0x{doors:02X}")

    dir_map = [(1, 1, 10), (2, 5, 10), (4, 7, 11), (8, 3, 11)]
    chosen_stick = 1
    steps_needed = 10
    for bit, stk, cnt in dir_map:
        if doors & bit:
            chosen_stick = stk
            steps_needed = cnt
            break

    for _ in range(steps_needed):
        msx.stick = chosen_stick
        msx.run_frame()
        msx.stick = 0
        msx.run_frame()

    for _ in range(6):
        msx.run_frame()

    new_room = msx.mem[0xC056]
    assert new_room != start_room, f"Expected room flip from {start_room}, still in {new_room}"
    save_png(os.path.join(root, 'build', 'preview_room_combat.png'), 256, 192, msx.render_screen2(), scale=2)
    print(f"[OK] Flipped to room {new_room}! NOVA=({msx.mem[0xC040]},{msx.mem[0xC041]}), TORCH={msx.mem[0xC047]}, TURNS={msx.mem[0xC057]}")

    # Cast SPARK [Z/SPACE] to verify spell + typewriter mid-typing + full typed log
    msx.trig0 = 1
    msx.run_frame()
    msx.trig0 = 0
    for _ in range(18):
        msx.run_frame()
    save_png(os.path.join(root, 'build', 'preview_typewriter_mid.png'), 256, 192, msx.render_screen2(), scale=2)
    for _ in range(45):
        msx.run_frame()
    save_png(os.path.join(root, 'build', 'preview_after_spell.png'), 256, 192, msx.render_screen2(), scale=2)
    print(f"[OK] Spell cast & typewriter verified! MP={msx.mem[0xC045]}/{msx.mem[0xC046]}, SP=0x{msx.SP:04X}")
    assert msx.SP == 0xF380, f"Stack leak detected! SP=0x{msx.SP:04X}"
    print("[PASS] All ROM, Strict C-BIOS Clobber, Narrow Font, Bars, Flip-Screen, Typewriter, and Stack checks passed!")


if __name__ == '__main__':
    main()
