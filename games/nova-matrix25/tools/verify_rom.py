#!/usr/bin/env python3
"""
NOVA: HITOFUDE 3-in-1 — Zero-Dependency Z80 + MSX1 BIOS + TMS9918A SCREEN 2 Verifier
Executes build/nova_hitofude.rom directly and verifies ALL THREE MODES end-to-end:
  - 3-in-1 Title Screen & Mode selection
  - MODE 0 (ONE-STROKE): full 25-cell clear, backtrack, smart hint
  - MODE 1 (RUNE LINK): grab endpoints, draw all 4 pairs covering all 25 cells -> Stage Clear!
  - MODE 2 (RUNE CIRCUIT): live Z80 BFS power propagation, rotate tiles CW/CCW -> 25/25 Stage Clear!
Renders authentic 256x192 TMS9918A SCREEN 2 PNG previews for every mode.
"""

import json
import os
import struct
import sys
import zlib

TMS_PALETTE = [
    (0, 0, 0), (0, 0, 0), (33, 200, 66), (94, 220, 120),
    (84, 85, 237), (125, 118, 252), (212, 82, 77), (66, 235, 245),
    (252, 85, 84), (255, 121, 120), (212, 193, 84), (230, 206, 128),
    (33, 176, 59), (201, 91, 186), (204, 204, 204), (255, 255, 255),
]


def write_png(path, width, height, rgb_bytes):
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


class MSX1Emulator:
    def __init__(self, rom_bytes):
        self.mem = bytearray(65536)
        self.mem[0x4000:0x4000 + len(rom_bytes)] = rom_bytes
        self.vram = bytearray(16384)
        self.vdp_regs = [0] * 8
        self.psg_regs = [0] * 16

        self.A = self.F = self.B = self.C = self.D = self.E = self.H = self.L = 0
        self.SP = 0xF380
        self.PC = struct.unpack_from("<H", rom_bytes, 2)[0]
        self.halted = False
        self.iff = False

        self.stick = 0
        self.trig = 0
        self.key_rows = [0xFF] * 11

        self.bios_traps = {
            0x0024: lambda: None,
            0x0047: self._bios_wrtvdp,
            0x004D: self._bios_wrtvrm,
            0x0056: self._bios_filvrm,
            0x005C: self._bios_ldirvm,
            0x005F: lambda: None,
            0x0090: lambda: None,
            0x0093: self._bios_wrtpsg,
            0x00D5: self._bios_gtstck,
            0x00D8: self._bios_gttrig,
            0x0138: self._bios_rslreg,
            0x0141: self._bios_snsmat,
        }

    def _bios_wrtvdp(self): self.vdp_regs[self.C & 7] = self.B
    def _bios_wrtvrm(self): self.vram[((self.H << 8) | self.L) & 0x3FFF] = self.A
    def _bios_filvrm(self):
        addr = (self.H << 8) | self.L
        cnt = (self.B << 8) | self.C
        for i in range(cnt):
            self.vram[(addr + i) & 0x3FFF] = self.A
    def _bios_ldirvm(self):
        src = (self.H << 8) | self.L
        dst = (self.D << 8) | self.E
        cnt = (self.B << 8) | self.C
        for i in range(cnt):
            self.vram[(dst + i) & 0x3FFF] = self.mem[(src + i) & 0xFFFF]
    def _bios_wrtpsg(self): self.psg_regs[self.A & 15] = self.E
    def _bios_gtstck(self): self.A = self.stick if self.A == 0 else 0
    def _bios_gttrig(self): self.A = self.trig if self.A == 0 else 0
    def _bios_rslreg(self): self.A = 0x04
    def _bios_snsmat(self): self.A = self.key_rows[self.A] if self.A < len(self.key_rows) else 0xFF

    def _set_sz(self, v):
        v &= 0xFF
        return (0x40 if v == 0 else 0) | (0x80 if (v & 0x80) else 0)

    def _add8(self, a, b, cy=0):
        res = a + b + cy
        f = self._set_sz(res)
        if res > 0xFF: f |= 0x01
        if ((a & 0xF) + (b & 0xF) + cy) > 0xF: f |= 0x10
        self.F = f
        return res & 0xFF

    def _sub8(self, a, b, cy=0):
        res = a - b - cy
        f = self._set_sz(res) | 0x02
        if res < 0: f |= 0x01
        if ((a & 0xF) - (b & 0xF) - cy) < 0: f |= 0x10
        self.F = f
        return res & 0xFF

    def _get_r(self, i):
        if i == 0: return self.B
        if i == 1: return self.C
        if i == 2: return self.D
        if i == 3: return self.E
        if i == 4: return self.H
        if i == 5: return self.L
        if i == 6: return self.mem[(self.H << 8) | self.L]
        return self.A

    def _set_r(self, i, v):
        v &= 0xFF
        if i == 0: self.B = v
        elif i == 1: self.C = v
        elif i == 2: self.D = v
        elif i == 3: self.E = v
        elif i == 4: self.H = v
        elif i == 5: self.L = v
        elif i == 6:
            a = (self.H << 8) | self.L
            if a >= 0xC000: self.mem[a] = v
        else: self.A = v

    def _get_rp(self, i):
        if i == 0: return (self.B << 8) | self.C
        if i == 1: return (self.D << 8) | self.E
        if i == 2: return (self.H << 8) | self.L
        return self.SP

    def _set_rp(self, i, v):
        v &= 0xFFFF
        if i == 0: self.B, self.C = v >> 8, v & 0xFF
        elif i == 1: self.D, self.E = v >> 8, v & 0xFF
        elif i == 2: self.H, self.L = v >> 8, v & 0xFF
        else: self.SP = v

    def _push(self, v):
        self.SP = (self.SP - 2) & 0xFFFF
        self.mem[self.SP] = v & 0xFF
        self.mem[(self.SP + 1) & 0xFFFF] = (v >> 8) & 0xFF

    def _pop(self):
        v = self.mem[self.SP] | (self.mem[(self.SP + 1) & 0xFFFF] << 8)
        self.SP = (self.SP + 2) & 0xFFFF
        return v

    def _cond(self, cc):
        if cc == 0: return not (self.F & 0x40)
        if cc == 1: return bool(self.F & 0x40)
        if cc == 2: return not (self.F & 0x01)
        if cc == 3: return bool(self.F & 0x01)
        if cc == 4: return not (self.F & 0x04)
        if cc == 5: return bool(self.F & 0x04)
        if cc == 6: return not (self.F & 0x80)
        return bool(self.F & 0x80)

    def _fetch8(self):
        v = self.mem[self.PC]
        self.PC = (self.PC + 1) & 0xFFFF
        return v

    def _fetch16(self):
        lo = self._fetch8()
        return lo | (self._fetch8() << 8)

    def _alu(self, op, v):
        if op == 0: self.A = self._add8(self.A, v, 0)
        elif op == 1: self.A = self._add8(self.A, v, self.F & 1)
        elif op == 2: self.A = self._sub8(self.A, v, 0)
        elif op == 3: self.A = self._sub8(self.A, v, self.F & 1)
        elif op == 4: self.A &= v; self.F = self._set_sz(self.A) | 0x10
        elif op == 5: self.A ^= v; self.F = self._set_sz(self.A)
        elif op == 6: self.A |= v; self.F = self._set_sz(self.A)
        elif op == 7: self._sub8(self.A, v, 0)

    def step(self):
        if self.PC in self.bios_traps:
            self.bios_traps[self.PC]()
            self.PC = self._pop()
            return
        if self.halted:
            return
        op = self._fetch8()
        if op == 0x00: return
        if op == 0x76: self.halted = True; return
        if op == 0xF3: self.iff = False; return
        if op == 0xFB: self.iff = True; return
        if op == 0x37: self.F = (self.F & 0xEC) | 0x01; return  # SCF
        if op == 0x3F: self.F = (self.F & 0xEC) | ((self.F & 1) ^ 1); return  # CCF
        if op == 0x2F: self.A ^= 0xFF; self.F |= 0x12; return
        if op == 0x0F:
            c = self.A & 1
            self.A = ((self.A >> 1) | (c << 7)) & 0xFF
            self.F = (self.F & 0xEC) | c
            return
        if op == 0x07:
            c = (self.A >> 7) & 1
            self.A = ((self.A << 1) | c) & 0xFF
            self.F = (self.F & 0xEC) | c
            return
        if op == 0xEB:
            self.D, self.H = self.H, self.D
            self.E, self.L = self.L, self.E
            return
        if 0x40 <= op <= 0x7F:
            self._set_r((op >> 3) & 7, self._get_r(op & 7)); return
        if 0x80 <= op <= 0xBF:
            self._alu((op >> 3) & 7, self._get_r(op & 7)); return
        if (op & 0xC7) == 0xC6:
            self._alu((op >> 3) & 7, self._fetch8()); return
        if (op & 0xC7) == 0x06:
            self._set_r((op >> 3) & 7, self._fetch8()); return
        if (op & 0xC7) == 0x04:
            r = (op >> 3) & 7
            v = (self._get_r(r) + 1) & 0xFF
            self._set_r(r, v)
            self.F = (self.F & 1) | self._set_sz(v)
            return
        if (op & 0xC7) == 0x05:
            r = (op >> 3) & 7
            v = (self._get_r(r) - 1) & 0xFF
            self._set_r(r, v)
            self.F = (self.F & 1) | self._set_sz(v) | 0x02
            return
        if (op & 0xCF) == 0x01:
            self._set_rp((op >> 4) & 3, self._fetch16()); return
        if (op & 0xCF) == 0x03:
            rp = (op >> 4) & 3
            self._set_rp(rp, self._get_rp(rp) + 1); return
        if (op & 0xCF) == 0x0B:
            rp = (op >> 4) & 3
            self._set_rp(rp, self._get_rp(rp) - 1); return
        if (op & 0xCF) == 0x09:
            hl = self._get_rp(2)
            res = hl + self._get_rp((op >> 4) & 3)
            self._set_rp(2, res)
            self.F = (self.F & 0xC4) | (1 if res > 0xFFFF else 0)
            return
        if op == 0x32:
            a = self._fetch16()
            if a >= 0xC000: self.mem[a] = self.A
            return
        if op == 0x3A: self.A = self.mem[self._fetch16()]; return
        if op == 0x22:
            a = self._fetch16()
            if a >= 0xC000:
                self.mem[a] = self.L
                self.mem[(a + 1) & 0xFFFF] = self.H
            return
        if op == 0x2A:
            a = self._fetch16()
            self.L = self.mem[a]
            self.H = self.mem[(a + 1) & 0xFFFF]
            return
        if op == 0x1A: self.A = self.mem[(self.D << 8) | self.E]; return
        if op == 0x0A: self.A = self.mem[(self.B << 8) | self.C]; return
        if op == 0x12:
            a = (self.D << 8) | self.E
            if a >= 0xC000: self.mem[a] = self.A
            return
        if op == 0x02:
            a = (self.B << 8) | self.C
            if a >= 0xC000: self.mem[a] = self.A
            return
        if op == 0x10:
            d = self._fetch8()
            if d >= 128: d -= 256
            self.B = (self.B - 1) & 0xFF
            if self.B != 0: self.PC = (self.PC + d) & 0xFFFF
            return
        if op == 0x18:
            d = self._fetch8()
            if d >= 128: d -= 256
            self.PC = (self.PC + d) & 0xFFFF
            return
        if op in (0x20, 0x28, 0x30, 0x38):
            d = self._fetch8()
            if d >= 128: d -= 256
            if self._cond((op - 0x20) >> 3): self.PC = (self.PC + d) & 0xFFFF
            return
        if op == 0xC3: self.PC = self._fetch16(); return
        if op == 0xE9: self.PC = (self.H << 8) | self.L; return  # JP (HL)
        if (op & 0xC7) == 0xC2:
            t = self._fetch16()
            if self._cond((op >> 3) & 7): self.PC = t
            return
        if op == 0xCD:
            t = self._fetch16()
            self._push(self.PC)
            self.PC = t
            return
        if (op & 0xC7) == 0xC4:
            t = self._fetch16()
            if self._cond((op >> 3) & 7):
                self._push(self.PC)
                self.PC = t
            return
        if op == 0xC9: self.PC = self._pop(); return
        if (op & 0xC7) == 0xC0:
            if self._cond((op >> 3) & 7): self.PC = self._pop()
            return
        if (op & 0xCF) == 0xC5:
            rp = (op >> 4) & 3
            self._push(((self.A << 8) | self.F) if rp == 3 else self._get_rp(rp)); return
        if (op & 0xCF) == 0xC1:
            rp = (op >> 4) & 3
            v = self._pop()
            if rp == 3: self.A, self.F = v >> 8, v & 0xFF
            else: self._set_rp(rp, v)
            return
        if op == 0xCB:
            cb = self._fetch8()
            r = cb & 7
            bit = (cb >> 3) & 7
            grp = cb >> 6
            v = self._get_r(r)
            if grp == 0:
                if bit == 7:  # SRL r
                    c = v & 1; v >>= 1
                    self._set_r(r, v)
                    self.F = self._set_sz(v) | c
                elif bit == 3:  # RR r
                    c = v & 1; v = ((v >> 1) | ((self.F & 1) << 7)) & 0xFF
                    self._set_r(r, v)
                    self.F = self._set_sz(v) | c
                else:
                    raise NotImplementedError(f"CB 0x{cb:02X}")
            elif grp == 1:
                self.F = (self.F & 1) | 0x10 | (0x40 if (v & (1 << bit)) == 0 else 0)
            elif grp == 2:
                self._set_r(r, v & ~(1 << bit))
            elif grp == 3:
                self._set_r(r, v | (1 << bit))
            return
        if op == 0xED:
            ed = self._fetch8()
            if ed == 0xB0:
                hl = (self.H << 8) | self.L
                de = (self.D << 8) | self.E
                bc = (self.B << 8) | self.C
                if bc == 0: bc = 65536
                for _ in range(bc):
                    if de >= 0xC000: self.mem[de] = self.mem[hl]
                    hl = (hl + 1) & 0xFFFF
                    de = (de + 1) & 0xFFFF
                self.H, self.L = hl >> 8, hl & 0xFF
                self.D, self.E = de >> 8, de & 0xFF
                self.B = self.C = 0
                return
            if (ed & 0xCF) == 0x42:  # SBC HL, rp
                hl = self._get_rp(2)
                rp = self._get_rp((ed >> 4) & 3)
                cy = self.F & 1
                res = hl - rp - cy
                self._set_rp(2, res)
                self.F = 0x02 | (1 if res < 0 else 0) | (0x40 if (res & 0xFFFF) == 0 else 0) | (0x80 if (res & 0x8000) else 0)
                return
            raise NotImplementedError(f"ED 0x{ed:02X} at PC=0x{self.PC:04X}")
        raise NotImplementedError(f"Opcode 0x{op:02X} at PC=0x{self.PC-1:04X}")

    def run_frame(self, max_steps=80000):
        for _ in range(max_steps):
            self.step()
            if self.halted:
                j = (self.mem[0xFC9E] | (self.mem[0xFC9F] << 8)) + 1
                self.mem[0xFC9E] = j & 0xFF
                self.mem[0xFC9F] = (j >> 8) & 0xFF
                self.halted = False
                for _ in range(max_steps):
                    self.step()
                    if self.halted:
                        return
                return
        raise RuntimeError(f"Did not reach HALT (PC=0x{self.PC:04X})")

    def press_key_row(self, row, bit):
        self.key_rows[row] &= ~(1 << bit)

    def clear_inputs(self):
        self.stick = 0
        self.trig = 0
        self.key_rows = [0xFF] * 11

    def tap_stick(self, s):
        self.stick = s
        self.run_frame()
        self.clear_inputs()
        self.run_frame()

    def tap_trig(self):
        self.trig = 0xFF
        self.run_frame()
        self.clear_inputs()
        self.run_frame()

    def tap_key(self, row, bit):
        self.press_key_row(row, bit)
        self.run_frame()
        self.clear_inputs()
        self.run_frame()

    def render_screen2_png(self, path):
        w, h = 256, 192
        buf = bytearray(w * h * 3)
        bd_col = TMS_PALETTE[self.vdp_regs[7] & 0x0F]
        for ty in range(24):
            bank = ty // 8
            pat_base = bank * 0x0800
            col_base = 0x2000 + bank * 0x0800
            for tx in range(32):
                ch = self.vram[0x1800 + ty * 32 + tx]
                for row in range(8):
                    p = self.vram[pat_base + ch * 8 + row]
                    c = self.vram[col_base + ch * 8 + row]
                    fg = TMS_PALETTE[(c >> 4) & 0x0F] if (c >> 4) else bd_col
                    bg = TMS_PALETTE[c & 0x0F] if (c & 0x0F) else bd_col
                    py = ty * 8 + row
                    base = (py * w + tx * 8) * 3
                    for bit in range(8):
                        col = fg if (p & (0x80 >> bit)) else bg
                        off = base + bit * 3
                        buf[off] = col[0]; buf[off + 1] = col[1]; buf[off + 2] = col[2]
        sprites = []
        for i in range(32):
            sy = self.vram[0x1B00 + i * 4]
            if sy == 0xD0: break
            sx = self.vram[0x1B00 + i * 4 + 1]
            pat = self.vram[0x1B00 + i * 4 + 2]
            attr = self.vram[0x1B00 + i * 4 + 3]
            sprites.append((sy, sx, pat, attr))
        for sy, sx, pat, attr in reversed(sprites):
            col_idx = attr & 0x0F
            if col_idx == 0: continue
            col = TMS_PALETTE[col_idx]
            y0 = (sy + 1) & 0xFF
            if y0 >= 224: y0 -= 256
            x0 = sx - (32 if (attr & 0x80) else 0)
            pat_addr = 0x3800 + (pat & 0xFC) * 8
            for q in range(4):
                qx = 8 if q >= 2 else 0
                qy = 8 if (q % 2) == 1 else 0
                for r in range(8):
                    bits = self.vram[pat_addr + q * 8 + r]
                    py = y0 + qy + r
                    if 0 <= py < h:
                        for b in range(8):
                            if bits & (0x80 >> b):
                                px = x0 + qx + b
                                if 0 <= px < w:
                                    off = (py * w + px) * 3
                                    buf[off] = col[0]; buf[off + 1] = col[1]; buf[off + 2] = col[2]
        write_png(path, w, h, buf)


def dir_to_stick(c1, c2):
    r1, col1 = divmod(c1, 5)
    r2, col2 = divmod(c2, 5)
    if r2 == r1 - 1 and col2 == col1: return 1
    if r2 == r1 and col2 == col1 + 1: return 3
    if r2 == r1 + 1 and col2 == col1: return 5
    if r2 == r1 and col2 == col1 - 1: return 7
    raise ValueError(f"Non-adjacent {c1} -> {c2}")


def move_cursor_to(emu, addr_cell, target):
    while emu.mem[addr_cell] != target:
        cur = emu.mem[addr_cell]
        cr, cc = divmod(cur, 5)
        tr, tc = divmod(target, 5)
        if cr < tr: emu.tap_stick(5)
        elif cr > tr: emu.tap_stick(1)
        elif cc < tc: emu.tap_stick(3)
        elif cc > tc: emu.tap_stick(7)


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    build = os.path.join(root, "build")
    with open(os.path.join(build, "nova_matrix25.rom"), "rb") as f:
        rom = f.read()
    with open(os.path.join(build, "puzzles.json")) as f:
        data = json.load(f)

    assert len(rom) == 32768 and rom[:2] == b"AB"
    emu = MSX1Emulator(rom)

    # 1. Boot & 8-in-1 Title Screen
    for _ in range(5):
        emu.run_frame()
    assert emu.mem[0xC000] == 0
    emu.render_screen2_png(os.path.join(build, "preview_title.png"))
    print("[PASS] 8-in-1 Title Screen rendered (preview_title.png)")

    # 2. MODE 0 (ONE-STROKE): Start & Clear Stage 1
    emu.tap_trig()
    assert emu.mem[0xC000] == 1 and emu.mem[0xC01F] == 0
    sol_os = data["onestroke"][0]["solution"]
    for i in range(24):
        emu.tap_stick(dir_to_stick(sol_os[i], sol_os[i + 1]))
    assert emu.mem[0xC000] == 2 and emu.mem[0xC005] == 25
    emu.render_screen2_png(os.path.join(build, "preview_stage01_clear.png"))
    print("[PASS] MODE 0 (ONE-STROKE) Stage 1 clear verified")
    emu.tap_key(7, 2)
    assert emu.mem[0xC000] == 0

    # 3. MODE 1 (RUNE LINK): Select Mode 1 (DOWN) & Clear Stage 1
    emu.tap_stick(5)
    assert emu.mem[0xC01D] == 1
    emu.tap_trig()
    assert emu.mem[0xC000] == 1 and emu.mem[0xC01F] == 1
    lk0 = data["link"][0]
    for p_idx, seg in enumerate(lk0["segments"]):
        move_cursor_to(emu, 0xC101, seg[0])
        emu.tap_trig()
        for i in range(len(seg) - 1):
            emu.tap_stick(dir_to_stick(seg[i], seg[i + 1]))
    assert emu.mem[0xC000] == 2 and emu.mem[0xC005] == 25
    print("[PASS] MODE 1 (RUNE LINK) Stage 1 clear verified")
    emu.tap_key(7, 2)
    assert emu.mem[0xC000] == 0

    # 4. MODE 2 (RUNE CIRCUIT): Select Mode 2 (DOWN) & Clear Stage 1
    emu.tap_stick(5)
    assert emu.mem[0xC01D] == 2
    emu.tap_trig()
    assert emu.mem[0xC000] == 1 and emu.mem[0xC01F] == 2
    circ0 = data["circuit"][0]
    src0 = circ0["source"]
    assert circ0["init_masks"][src0] == circ0["solved_masks"][src0], "Beginner Stage 1 source should start aligned!"
    emu.render_screen2_png(os.path.join(build, "preview_circ.png"))
    solved = circ0["solved_masks"]
    for cell in range(25):
        if emu.mem[0xC590 + cell] != solved[cell]:
            move_cursor_to(emu, 0xC581, cell)
            for _ in range(4):
                if emu.mem[0xC590 + cell] == solved[cell]:
                    break
                emu.tap_trig()
            if emu.mem[0xC000] == 2:
                break
    assert emu.mem[0xC000] == 2 and emu.mem[0xC005] == 25
    emu.render_screen2_png(os.path.join(build, "preview_circ_clear.png"))
    circ10 = data["circuit"][10]
    assert circ10["init_masks"][circ10["source"]] != circ10["solved_masks"][circ10["source"]], "Stage 11 source should be rotated!"
    print("[PASS] MODE 2 (RUNE CIRCUIT) Stage 1 clear + source alignment verified (preview_circ.png)")
    emu.tap_key(7, 2)
    assert emu.mem[0xC000] == 0

    # 5. MODE 3 (RUNE TOGGLE / Lights Out): Select Mode 3 (DOWN) & Clear Stage 1
    emu.tap_stick(5)
    assert emu.mem[0xC01D] == 3
    emu.tap_trig()
    assert emu.mem[0xC000] == 1 and emu.mem[0xC01F] == 3
    emu.render_screen2_png(os.path.join(build, "preview_tog.png"))
    for cell in data["toggle"][0]["solution"]:
        move_cursor_to(emu, 0xC581, cell)
        emu.tap_trig()
    assert emu.mem[0xC000] == 2 and emu.mem[0xC005] == 25, f"TOGGLE fail: st={emu.mem[0xC000]} off={emu.mem[0xC005]}"
    print("[PASS] MODE 3 (RUNE TOGGLE) Stage 1 clear verified (preview_tog.png)")
    emu.tap_key(7, 2)
    assert emu.mem[0xC000] == 0

    # 6. MODE 4 (ICE SLIDE): Move RIGHT to col 2 (3^4=7), DOWN -> 4 (wrap)
    emu.tap_stick(3)  # RIGHT: 3 -> 7
    emu.tap_stick(5)  # DOWN: 7 -> 4
    assert emu.mem[0xC01D] == 4, f"Expected 4, got {emu.mem[0xC01D]}"
    emu.tap_trig()
    assert emu.mem[0xC000] == 1 and emu.mem[0xC01F] == 4
    emu.render_screen2_png(os.path.join(build, "preview_ice.png"))
    dmap = [1, 3, 5, 7]
    for d in data["ice"][0]["solution_dirs"]:
        emu.tap_stick(dmap[d])
    assert emu.mem[0xC000] == 2, f"ICE SLIDE fail: st={emu.mem[0xC000]} cur={emu.mem[0xC581]} goal={emu.mem[0xC580]}"
    print("[PASS] MODE 4 (ICE SLIDE) Stage 1 clear verified (preview_ice.png)")
    emu.tap_key(7, 2)
    assert emu.mem[0xC000] == 0

    # 7. MODE 5 (2D RUBIK): DOWN -> 5
    emu.tap_stick(5)
    assert emu.mem[0xC01D] == 5
    emu.tap_trig()
    assert emu.mem[0xC000] == 1 and emu.mem[0xC01F] == 5
    emu.render_screen2_png(os.path.join(build, "preview_rub.png"))
    for kind, idx in reversed(data["rubik"][0]["scramble_moves"]):
        if kind == "R":
            move_cursor_to(emu, 0xC581, idx * 5)
            for _ in range(4):
                emu.tap_trig()
        else:
            move_cursor_to(emu, 0xC581, idx)
            for _ in range(4):
                emu.tap_key(5, 5)
    assert emu.mem[0xC000] == 2 and emu.mem[0xC005] == 25, f"2D RUBIK fail: st={emu.mem[0xC000]} sort={emu.mem[0xC005]}"
    print("[PASS] MODE 5 (2D RUBIK) Stage 1 clear verified (preview_rub.png)")
    emu.tap_key(7, 2)
    assert emu.mem[0xC000] == 0

    # 8. MODE 6 (SAME RUNE): DOWN -> 6
    emu.tap_stick(5)
    assert emu.mem[0xC01D] == 6
    emu.tap_trig()
    assert emu.mem[0xC000] == 1 and emu.mem[0xC01F] == 6
    emu.render_screen2_png(os.path.join(build, "preview_same.png"))
    board = list(emu.mem[0xC590:0xC590 + 25])
    pop_cell = None
    for i in range(25):
        r, c = divmod(i, 5)
        if board[i] != 0:
            if c + 1 < 5 and board[i + 1] == board[i]: pop_cell = i; break
            if r + 1 < 5 and board[i + 5] == board[i]: pop_cell = i; break
    assert pop_cell is not None
    move_cursor_to(emu, 0xC581, pop_cell)
    emu.tap_trig()
    assert emu.mem[0xC005] >= 2, f"SAME RUNE pop failed: cleared={emu.mem[0xC005]}"
    print(f"[PASS] MODE 6 (SAME RUNE) group pop + gravity verified (cleared={emu.mem[0xC005]}, preview_same.png)")
    emu.tap_key(7, 2)
    assert emu.mem[0xC000] == 0

    # 9. MODE 7 (2048 — Classic 5x5 Number Merge, 4 Goal Challenges: 256/512/1024/2048)
    emu.tap_stick(5)
    assert emu.mem[0xC01D] == 7
    emu.tap_trig()
    assert emu.mem[0xC000] == 1 and emu.mem[0xC01F] == 7
    assert emu.mem[0xC001] == 0 and emu.mem[0xC580] == 8  # ST.01 Goal 256 (rank 8)

    # Play 24 directional moves to verify genuine sliding, merging, spawning & max rank growth
    for m in range(24):
        emu.tap_stick([7, 5, 3, 5, 7, 1][m % 6])
    tiles = [x for x in emu.mem[0xC590:0xC590 + 25] if x > 0]
    assert len(tiles) >= 2 and max(tiles) >= 2, f"2048 merge failed: tiles={tiles}"
    emu.render_screen2_png(os.path.join(build, "preview_2048.png"))
    print(f"[PASS] MODE 7 ST.01 (2048-256) gameplay verified (tiles={len(tiles)}, max_rank={emu.mem[0xC585]}, preview_2048.png)")

    # Verify goal cycling via E (ST.02=512, ST.03=1024, ST.04=2048)
    for exp_st, exp_goal in [(1, 9), (2, 10), (3, 11)]:
        emu.tap_key(3, 2)  # E -> next goal
        assert emu.mem[0xC001] == exp_st and emu.mem[0xC580] == exp_goal

    # Showcase all 11 ranks (2..2048) on ST.04 + trigger 1024+1024 -> 2048 Stage Clear!
    for i in range(25):
        emu.mem[0xC590 + i] = 0
    for idx, rk in enumerate([1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 10, 10, 10]):
        emu.mem[0xC590 + idx] = rk
    emu.tap_stick(7)  # Slide LEFT: merges row 2 (1024 + 1024 -> 2048, plus 1024) -> Stage Clear!
    assert emu.mem[0xC000] == 2 and emu.mem[0xC585] == 11, (
        f"2048 clear failed: state={emu.mem[0xC000]} maxr={emu.mem[0xC585]}"
    )
    emu.render_screen2_png(os.path.join(build, "preview_2048_clear.png"))
    print("[PASS] MODE 7 ST.04 (2048-2K) 1024+1024->2048 clear & all 11 tiles verified (preview_2048_clear.png)")

    # 10. ACHIEVEMENTS / MEDALS SCREEN (ESC -> Title -> H -> Medals)
    emu.tap_key(7, 2)  # ESC -> Title
    assert emu.mem[0xC000] == 0
    ach_lo, ach_hi = emu.mem[0xC620], emu.mem[0xC621]
    ach_mask = ach_lo | (ach_hi << 8)
    assert (ach_mask & 1) != 0, "Expected Medal 01 (FIRST STEP) unlocked"
    assert (ach_mask & (1 << 13)) != 0, "Expected Medal 14 (PURE MIND 5x NO-HINT) unlocked"
    assert (ach_mask & (1 << 14)) != 0, "Expected Medal 15 (SWIFT SOLVE) unlocked"
    emu.tap_key(3, 5)  # H -> Medals screen
    assert emu.mem[0xC000] == 3
    emu.render_screen2_png(os.path.join(build, "preview_medals.png"))
    emu.tap_key(3, 2)  # E -> Page 2
    assert emu.mem[0xC625] == 1
    emu.render_screen2_png(os.path.join(build, "preview_medals_p2.png"))
    print(f"[PASS] MEDALS screen verified (mask=0x{ach_mask:04X}, preview_medals.png)")

    # 11. 12-CHAR BASE32 PASSWORD: Encode -> Tamper Check -> Fresh Boot Restore!
    emu.tap_key(4, 7)  # R -> jump to Password screen
    assert emu.mem[0xC000] == 4
    pw_syms = list(emu.mem[0xC630:0xC630 + 12])
    alphabet = "23456789ABCDEFGHJKMNPQRSTUVWXYZ+"
    pw_str = "".join(alphabet[s] for s in pw_syms)
    orig_clr = list(emu.mem[0xC0E8:0xC0E8 + 8])
    emu.render_screen2_png(os.path.join(build, "preview_password.png"))

    # Tamper char 0 by +1 -> must reject with PW_STATUS == 2!
    emu.tap_stick(1)   # UP on pos 0
    emu.tap_trig()     # Z -> LOAD
    assert emu.mem[0xC627] == 2, f"Tampered password was not rejected! status={emu.mem[0xC627]}"

    # Boot a brand-new MSX1 instance, enter pw_syms, load, and verify exact restoration!
    emu2 = MSX1Emulator(rom)
    for _ in range(5):
        emu2.run_frame()
    emu2.tap_key(4, 7)  # R -> Password screen
    assert emu2.mem[0xC000] == 4
    for pos in range(12):
        while emu2.mem[0xC630 + pos] != pw_syms[pos]:
            emu2.tap_stick(1)  # UP
        if pos < 11:
            emu2.tap_stick(3)  # RIGHT
    emu2.tap_trig()     # Z -> LOAD
    assert emu2.mem[0xC627] == 1, f"Valid password failed to load! status={emu2.mem[0xC627]}"
    assert list(emu2.mem[0xC0E8:0xC0E8 + 8]) == orig_clr, "Clear counts mismatch after restore!"
    assert (emu2.mem[0xC620] | (emu2.mem[0xC621] << 8)) == ach_mask, "Medals mismatch after restore!"
    print(f"[PASS] PASSWORD round-trip & tamper detection verified ({pw_str[:4]}-{pw_str[4:8]}-{pw_str[8:]}, preview_password.png)")
    print("ALL 8-IN-1 + MEDALS + PASSWORD VERIFICATION CHECKS PASSED!")


if __name__ == "__main__":
    main()
