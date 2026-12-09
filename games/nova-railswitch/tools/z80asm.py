#!/usr/bin/env python3
"""
Zero-dependency Z80 Assembler for MSX1 32KB Flat ROMs.
Supports standard Z80 mnemonics, local labels (.label), INCLUDE, ORG, EQU, DB, DW, DS, ALIGN.
"""
import os
import re
import sys

REG8 = {'B': 0, 'C': 1, 'D': 2, 'E': 3, 'H': 4, 'L': 5, '(HL)': 6, 'A': 7}
REG16_DD = {'BC': 0, 'DE': 1, 'HL': 2, 'SP': 3}
REG16_QQ = {'BC': 0, 'DE': 1, 'HL': 2, 'AF': 3}
CC = {'NZ': 0, 'Z': 1, 'NC': 2, 'C': 3, 'PO': 4, 'PE': 5, 'P': 6, 'M': 7}
JR_CC = {'NZ': 0x20, 'Z': 0x28, 'NC': 0x30, 'C': 0x38}
ALU_OPS = {'ADD': 0, 'ADC': 1, 'SUB': 2, 'SBC': 3, 'AND': 4, 'XOR': 5, 'OR': 6, 'CP': 7}
ROT_OPS = {'RLC': 0, 'RRC': 1, 'RL': 2, 'RR': 3, 'SLA': 4, 'SRA': 5, 'SLL': 6, 'SRL': 7}
BIT_OPS = {'BIT': 0x40, 'RES': 0x80, 'SET': 0xC0}


class AsmError(Exception):
    pass


def strip_comment(line):
    in_str = None
    for i, ch in enumerate(line):
        if in_str:
            if ch == in_str:
                in_str = None
        else:
            if ch in ('"', "'"):
                in_str = ch
            elif ch == ';':
                return line[:i]
    return line


def split_args(s):
    args = []
    cur = []
    in_str = None
    depth = 0
    for ch in s:
        if in_str:
            cur.append(ch)
            if ch == in_str:
                in_str = None
        else:
            if ch in ('"', "'"):
                in_str = ch
                cur.append(ch)
            elif ch == '(':
                depth += 1
                cur.append(ch)
            elif ch == ')':
                depth -= 1
                cur.append(ch)
            elif ch == ',' and depth == 0:
                args.append(''.join(cur).strip())
                cur = []
            else:
                cur.append(ch)
    tail = ''.join(cur).strip()
    if tail:
        args.append(tail)
    return args


class Z80Assembler:
    def __init__(self):
        self.symbols = {}
        self.lines = []
        self.pc = 0
        self.pass_num = 1
        self.cur_global = ""

    def load_file(self, path):
        path = os.path.abspath(path)
        base_dir = os.path.dirname(path)
        with open(path, 'r', encoding='utf-8') as f:
            for lineno, raw in enumerate(f, 1):
                clean = strip_comment(raw).strip()
                if not clean:
                    continue
                m = re.match(r'^INCLUDE\s+["\']([^"\']+)["\']$', clean, re.IGNORECASE)
                if m:
                    inc_path = os.path.join(base_dir, m.group(1))
                    self.load_file(inc_path)
                else:
                    self.lines.append((path, lineno, clean))

    def resolve_local(self, name):
        if name.startswith('.'):
            return f"{self.cur_global}{name}"
        return name

    def eval_expr(self, expr, allow_undef=False):
        expr = expr.strip()
        if expr == '$':
            return self.pc

        # Replace character literals 'A'
        def repl_char(m):
            return str(ord(m.group(1)))
        s = re.sub(r"'(.)'", repl_char, expr)

        # Replace $hex, %bin, 0xhex, xxH
        s = re.sub(r'\$([0-9A-Fa-f]+)\b', lambda m: str(int(m.group(1), 16)), s)
        s = re.sub(r'%([01_]+)\b', lambda m: str(int(m.group(1).replace('_', ''), 2)), s)
        s = re.sub(r'\b0[xX]([0-9A-Fa-f]+)\b', lambda m: str(int(m.group(1), 16)), s)
        s = re.sub(r'\b([0-9][0-9A-Fa-f]*)[hH]\b', lambda m: str(int(m.group(1), 16)), s)

        # Replace LOW(x) and HIGH(x)
        # Replace standalone $ with PC
        s = re.sub(r'(?<![A-Za-z0-9_.])\$(?![0-9A-Fa-f])', str(self.pc), s)

        # Replace identifiers (including .local)
        def repl_sym(m):
            tok = m.group(0)
            up = tok.upper()
            if up in ('LOW', 'HIGH'):
                return up
            full = self.resolve_local(tok)
            if full in self.symbols:
                return str(self.symbols[full])
            if up in self.symbols:
                return str(self.symbols[up])
            if allow_undef:
                return '0'
            raise AsmError(f"Undefined symbol: {tok} (resolved: {full})")

        s = re.sub(r'\.?[A-Za-z_][A-Za-z0-9_.]*', repl_sym, s)

        env = {
            '__builtins__': {},
            'LOW': lambda v: v & 0xFF,
            'HIGH': lambda v: (v >> 8) & 0xFF,
        }
        try:
            val = eval(s, env, {})
        except Exception as e:
            if allow_undef:
                return 0
            raise AsmError(f"Bad expression '{expr}' -> '{s}': {e}")
        return int(val)

    def parse_idx(self, op):
        m = re.match(r'^\(\s*(IX|IY)\s*(?:([+-].*))?\)$', op, re.IGNORECASE)
        if not m:
            return None
        reg = m.group(1).upper()
        prefix = 0xDD if reg == 'IX' else 0xFD
        disp_str = m.group(2)
        if disp_str is None or disp_str.strip() == '':
            d = 0
        else:
            d = self.eval_expr(disp_str, allow_undef=(self.pass_num == 1))
        if self.pass_num == 2 and not (-128 <= d <= 127):
            raise AsmError(f"Index displacement out of range: {d}")
        return prefix, d & 0xFF

    def is_indirect(self, op):
        op = op.strip()
        if not (op.startswith('(') and op.endswith(')')):
            return False
        depth = 0
        for i, ch in enumerate(op):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0 and i != len(op) - 1:
                    return False
        return depth == 0

    def encode_inst(self, mnem, args_str):
        m = mnem.upper()
        args = split_args(args_str) if args_str else []
        undef = (self.pass_num == 1)

        # Directives
        if m in ('DB', 'DEFB'):
            out = bytearray()
            for a in args:
                if (a.startswith('"') and a.endswith('"')) or (a.startswith("'") and a.endswith("'") and len(a) > 3):
                    out.extend(a[1:-1].encode('ascii'))
                else:
                    out.append(self.eval_expr(a, allow_undef=undef) & 0xFF)
            return bytes(out)
        if m in ('DW', 'DEFW'):
            out = bytearray()
            for a in args:
                v = self.eval_expr(a, allow_undef=undef) & 0xFFFF
                out.extend((v & 0xFF, (v >> 8) & 0xFF))
            return bytes(out)
        if m in ('DS', 'DEFS'):
            count = self.eval_expr(args[0], allow_undef=False)
            fill = self.eval_expr(args[1], allow_undef=undef) & 0xFF if len(args) > 1 else 0
            return bytes([fill] * count)
        if m == 'ALIGN':
            bound = self.eval_expr(args[0], allow_undef=False)
            rem = self.pc % bound
            pad = (bound - rem) % bound
            return bytes(pad)

        # Simple 1-byte / 2-byte instructions
        SIMPLE = {
            'NOP': b'\x00', 'RLCA': b'\x07', 'RRCA': b'\x0F', 'RLA': b'\x17', 'RRA': b'\x1F',
            'DAA': b'\x27', 'CPL': b'\x2F', 'SCF': b'\x37', 'CCF': b'\x3F', 'HALT': b'\x76',
            'EXX': b'\xD9', 'DI': b'\xF3', 'EI': b'\xFB',
            'NEG': b'\xED\x44', 'RETN': b'\xED\x45', 'RETI': b'\xED\x4D',
            'LDI': b'\xED\xA0', 'CPI': b'\xED\xA1', 'INI': b'\xED\xA2', 'OUTI': b'\xED\xA3',
            'LDD': b'\xED\xA8', 'CPD': b'\xED\xA9', 'IND': b'\xED\xAA', 'OUTD': b'\xED\xAB',
            'LDIR': b'\xED\xB0', 'CPIR': b'\xED\xB1', 'INIR': b'\xED\xB2', 'OTIR': b'\xED\xB3',
            'LDDR': b'\xED\xB8', 'CPDR': b'\xED\xB9', 'INDR': b'\xED\xBA', 'OTDR': b'\xED\xBB',
        }
        if m in SIMPLE and not args:
            return SIMPLE[m]

        if m == 'IM':
            v = self.eval_expr(args[0])
            return {0: b'\xED\x46', 1: b'\xED\x56', 2: b'\xED\x5E'}[v]

        if m == 'RST':
            v = self.eval_expr(args[0])
            return bytes([0xC7 | (v & 0x38)])

        if m == 'RET':
            if not args:
                return b'\xC9'
            return bytes([0xC0 | (CC[args[0].upper()] << 3)])

        if m == 'PUSH':
            r = args[0].upper()
            if r == 'IX':
                return b'\xDD\xE5'
            if r == 'IY':
                return b'\xFD\xE5'
            return bytes([0xC5 | (REG16_QQ[r] << 4)])

        if m == 'POP':
            r = args[0].upper()
            if r == 'IX':
                return b'\xDD\xE1'
            if r == 'IY':
                return b'\xFD\xE1'
            return bytes([0xC1 | (REG16_QQ[r] << 4)])

        if m == 'EX':
            a, b = args[0].upper(), args[1].upper()
            if a == 'DE' and b == 'HL':
                return b'\xEB'
            if a == 'AF' and b in ("AF'", 'AF'):
                return b'\x08'
            if a == '(SP)':
                if b == 'HL':
                    return b'\xE3'
                if b == 'IX':
                    return b'\xDD\xE3'
                if b == 'IY':
                    return b'\xFD\xE3'
            raise AsmError(f"Invalid EX {args}")

        if m == 'DJNZ':
            tgt = self.eval_expr(args[0], allow_undef=undef)
            rel = tgt - (self.pc + 2)
            if self.pass_num == 2 and not (-128 <= rel <= 127):
                raise AsmError(f"DJNZ target out of range ({rel}): {args[0]}")
            return bytes([0x10, rel & 0xFF])

        if m == 'JR':
            if len(args) == 1:
                tgt = self.eval_expr(args[0], allow_undef=undef)
                rel = tgt - (self.pc + 2)
                if self.pass_num == 2 and not (-128 <= rel <= 127):
                    raise AsmError(f"JR target out of range ({rel}): {args[0]}")
                return bytes([0x18, rel & 0xFF])
            cc = JR_CC[args[0].upper()]
            tgt = self.eval_expr(args[1], allow_undef=undef)
            rel = tgt - (self.pc + 2)
            if self.pass_num == 2 and not (-128 <= rel <= 127):
                raise AsmError(f"JR {args[0]} target out of range ({rel}): {args[1]}")
            return bytes([cc, rel & 0xFF])

        if m == 'JP':
            if len(args) == 1:
                u = args[0].upper()
                if u == '(HL)':
                    return b'\xE9'
                if u == '(IX)':
                    return b'\xDD\xE9'
                if u == '(IY)':
                    return b'\xFD\xE9'
                v = self.eval_expr(args[0], allow_undef=undef) & 0xFFFF
                return bytes([0xC3, v & 0xFF, v >> 8])
            cc = CC[args[0].upper()]
            v = self.eval_expr(args[1], allow_undef=undef) & 0xFFFF
            return bytes([0xC2 | (cc << 3), v & 0xFF, v >> 8])

        if m == 'CALL':
            if len(args) == 1:
                v = self.eval_expr(args[0], allow_undef=undef) & 0xFFFF
                return bytes([0xCD, v & 0xFF, v >> 8])
            cc = CC[args[0].upper()]
            v = self.eval_expr(args[1], allow_undef=undef) & 0xFFFF
            return bytes([0xC4 | (cc << 3), v & 0xFF, v >> 8])

        if m in ('INC', 'DEC'):
            a = args[0]
            u = a.upper()
            is_dec = (m == 'DEC')
            if u in REG16_DD:
                return bytes([(0x0B if is_dec else 0x03) | (REG16_DD[u] << 4)])
            if u == 'IX':
                return bytes([0xDD, 0x2B if is_dec else 0x23])
            if u == 'IY':
                return bytes([0xFD, 0x2B if is_dec else 0x23])
            if u in REG8:
                return bytes([(0x05 if is_dec else 0x04) | (REG8[u] << 3)])
            idx = self.parse_idx(a)
            if idx:
                return bytes([idx[0], 0x35 if is_dec else 0x34, idx[1]])
            raise AsmError(f"Invalid {m} {a}")

        if m in ALU_OPS:
            op_idx = ALU_OPS[m]
            # Handle 16-bit ADD/ADC/SBC
            if len(args) == 2 and args[0].upper() in ('HL', 'IX', 'IY'):
                dst, src = args[0].upper(), args[1].upper()
                if m == 'ADD':
                    if dst == 'HL':
                        return bytes([0x09 | (REG16_DD[src] << 4)])
                    pref = 0xDD if dst == 'IX' else 0xFD
                    rmap = {'BC': 0, 'DE': 1, dst: 2, 'SP': 3}
                    return bytes([pref, 0x09 | (rmap[src] << 4)])
                if dst == 'HL' and m == 'ADC':
                    return bytes([0xED, 0x4A | (REG16_DD[src] << 4)])
                if dst == 'HL' and m == 'SBC':
                    return bytes([0xED, 0x42 | (REG16_DD[src] << 4)])
                raise AsmError(f"Invalid 16-bit {m} {args}")
            src = args[1] if (len(args) == 2 and args[0].upper() == 'A') else args[0]
            u = src.upper()
            if u in REG8:
                return bytes([0x80 | (op_idx << 3) | REG8[u]])
            idx = self.parse_idx(src)
            if idx:
                return bytes([idx[0], 0x86 | (op_idx << 3), idx[1]])
            v = self.eval_expr(src, allow_undef=undef) & 0xFF
            return bytes([0xC6 | (op_idx << 3), v])

        if m in ROT_OPS:
            op_idx = ROT_OPS[m]
            u = args[0].upper()
            if u in REG8:
                return bytes([0xCB, (op_idx << 3) | REG8[u]])
            idx = self.parse_idx(args[0])
            if idx:
                return bytes([idx[0], 0xCB, idx[1], (op_idx << 3) | 6])
            raise AsmError(f"Invalid {m} {args}")

        if m in BIT_OPS:
            base = BIT_OPS[m]
            bit = self.eval_expr(args[0], allow_undef=undef) & 7
            u = args[1].upper()
            if u in REG8:
                return bytes([0xCB, base | (bit << 3) | REG8[u]])
            idx = self.parse_idx(args[1])
            if idx:
                return bytes([idx[0], 0xCB, idx[1], base | (bit << 3) | 6])
            raise AsmError(f"Invalid {m} {args}")

        if m == 'IN':
            dst, src = args[0].upper(), args[1]
            if src.upper() == '(C)':
                return bytes([0xED, 0x40 | (REG8[dst] << 3)])
            if dst == 'A' and self.is_indirect(src):
                v = self.eval_expr(src[1:-1], allow_undef=undef) & 0xFF
                return bytes([0xDB, v])
            raise AsmError(f"Invalid IN {args}")

        if m == 'OUT':
            dst, src = args[0], args[1].upper()
            if dst.upper() == '(C)':
                return bytes([0xED, 0x41 | (REG8[src] << 3)])
            if src == 'A' and self.is_indirect(dst):
                v = self.eval_expr(dst[1:-1], allow_undef=undef) & 0xFF
                return bytes([0xD3, v])
            raise AsmError(f"Invalid OUT {args}")

        if m == 'LD':
            dst, src = args[0], args[1]
            du, su = dst.upper(), src.upper()
            # Special I/R
            if du == 'A' and su == 'I':
                return b'\xED\x57'
            if du == 'A' and su == 'R':
                return b'\xED\x5F'
            if du == 'I' and su == 'A':
                return b'\xED\x47'
            if du == 'R' and su == 'A':
                return b'\xED\x4F'
            # SP <- HL/IX/IY
            if du == 'SP':
                if su == 'HL':
                    return b'\xF9'
                if su == 'IX':
                    return b'\xDD\xF9'
                if su == 'IY':
                    return b'\xFD\xF9'
            # 8-bit reg to reg
            if du in REG8 and su in REG8:
                if du == '(HL)' and su == '(HL)':
                    raise AsmError("LD (HL), (HL) is HALT")
                return bytes([0x40 | (REG8[du] << 3) | REG8[su]])
            # A <-> (BC)/(DE)
            if du == 'A' and su == '(BC)':
                return b'\x0A'
            if du == 'A' and su == '(DE)':
                return b'\x1A'
            if du == '(BC)' and su == 'A':
                return b'\x02'
            if du == '(DE)' and su == 'A':
                return b'\x12'
            # Indexed (IX+d)/(IY+d)
            didx = self.parse_idx(dst)
            sidx = self.parse_idx(src)
            if didx:
                if su in REG8 and su != '(HL)':
                    return bytes([didx[0], 0x70 | REG8[su], didx[1]])
                v = self.eval_expr(src, allow_undef=undef) & 0xFF
                return bytes([didx[0], 0x36, didx[1], v])
            if sidx and du in REG8 and du != '(HL)':
                return bytes([sidx[0], 0x46 | (REG8[du] << 3), sidx[1]])
            # Indirect (nn) loads/stores
            if du == 'A' and self.is_indirect(src):
                v = self.eval_expr(src[1:-1], allow_undef=undef) & 0xFFFF
                return bytes([0x3A, v & 0xFF, v >> 8])
            if su == 'A' and self.is_indirect(dst):
                v = self.eval_expr(dst[1:-1], allow_undef=undef) & 0xFFFF
                return bytes([0x32, v & 0xFF, v >> 8])
            if du == 'HL' and self.is_indirect(src):
                v = self.eval_expr(src[1:-1], allow_undef=undef) & 0xFFFF
                return bytes([0x2A, v & 0xFF, v >> 8])
            if su == 'HL' and self.is_indirect(dst):
                v = self.eval_expr(dst[1:-1], allow_undef=undef) & 0xFFFF
                return bytes([0x22, v & 0xFF, v >> 8])
            if du in ('IX', 'IY') and self.is_indirect(src):
                v = self.eval_expr(src[1:-1], allow_undef=undef) & 0xFFFF
                return bytes([0xDD if du == 'IX' else 0xFD, 0x2A, v & 0xFF, v >> 8])
            if su in ('IX', 'IY') and self.is_indirect(dst):
                v = self.eval_expr(dst[1:-1], allow_undef=undef) & 0xFFFF
                return bytes([0xDD if su == 'IX' else 0xFD, 0x22, v & 0xFF, v >> 8])
            if du in REG16_DD and self.is_indirect(src):
                v = self.eval_expr(src[1:-1], allow_undef=undef) & 0xFFFF
                return bytes([0xED, 0x4B | (REG16_DD[du] << 4), v & 0xFF, v >> 8])
            if su in REG16_DD and self.is_indirect(dst):
                v = self.eval_expr(dst[1:-1], allow_undef=undef) & 0xFFFF
                return bytes([0xED, 0x43 | (REG16_DD[su] << 4), v & 0xFF, v >> 8])
            # 16-bit immediate
            if du in REG16_DD:
                v = self.eval_expr(src, allow_undef=undef) & 0xFFFF
                return bytes([0x01 | (REG16_DD[du] << 4), v & 0xFF, v >> 8])
            if du in ('IX', 'IY'):
                v = self.eval_expr(src, allow_undef=undef) & 0xFFFF
                return bytes([0xDD if du == 'IX' else 0xFD, 0x21, v & 0xFF, v >> 8])
            # 8-bit immediate
            if du in REG8:
                v = self.eval_expr(src, allow_undef=undef) & 0xFF
                return bytes([0x06 | (REG8[du] << 3), v])
            raise AsmError(f"Invalid LD {dst}, {src}")

        raise AsmError(f"Unknown instruction: {mnem} {args_str}")

    def assemble(self, entry_file, rom_origin=0x4000, rom_size=32768):
        self.load_file(entry_file)
        output = bytearray(b'\xFF' * rom_size)
        max_end = rom_origin

        for p in (1, 2):
            self.pass_num = p
            self.pc = rom_origin
            self.cur_global = ""
            for path, lineno, line in self.lines:
                try:
                    # EQU
                    m_eq = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s+EQU\s+(.+)$', line, re.IGNORECASE)
                    if m_eq:
                        val = self.eval_expr(m_eq.group(2), allow_undef=(p == 1))
                        self.symbols[m_eq.group(1)] = val
                        continue

                    # Label prefix (label: rest)
                    m_lbl = re.match(r'^(\.?[A-Za-z_][A-Za-z0-9_]*):(.*)$', line)
                    if m_lbl:
                        lbl = m_lbl.group(1)
                        if not lbl.startswith('.'):
                            self.cur_global = lbl
                            full = lbl
                        else:
                            full = f"{self.cur_global}{lbl}"
                        if p == 1 and full in self.symbols:
                            raise AsmError(f"Duplicate label: {full}")
                        self.symbols[full] = self.pc
                        line = m_lbl.group(2).strip()
                        if not line:
                            continue

                    # ORG
                    m_org = re.match(r'^ORG\s+(.+)$', line, re.IGNORECASE)
                    if m_org:
                        self.pc = self.eval_expr(m_org.group(1), allow_undef=False)
                        continue

                    parts = line.split(None, 1)
                    mnem = parts[0]
                    args_str = parts[1] if len(parts) > 1 else ''
                    encoded = self.encode_inst(mnem, args_str)
                    if p == 2:
                        off = self.pc - rom_origin
                        if off < 0 or off + len(encoded) > rom_size:
                            raise AsmError(f"PC 0x{self.pc:04X} outside ROM bounds")
                        output[off:off + len(encoded)] = encoded
                        if self.pc + len(encoded) > max_end:
                            max_end = self.pc + len(encoded)
                    self.pc += len(encoded)
                except AsmError as e:
                    raise AsmError(f"{os.path.basename(path)}:{lineno}: {e}\n  > {line}")

        return bytes(output), max_end - rom_origin, self.symbols


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: z80asm.py <input.asm> <output.rom>")
        sys.exit(1)
    asm = Z80Assembler()
    rom, used, syms = asm.assemble(sys.argv[1])
    with open(sys.argv[2], 'wb') as f:
        f.write(rom)
    print(f"Assembled {sys.argv[2]}: {used} bytes used / {len(rom) - used} bytes free (END=0x{0x4000+used:04X})")
