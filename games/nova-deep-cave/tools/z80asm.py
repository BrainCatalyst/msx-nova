#!/usr/bin/env python3
"""
Zero-dependency two-pass Z80 Assembler for MSX1 32KB Flat ROMs.
Supports ORG, EQU, DB, DW, DS, INCBIN, INCLUDE, and standard Z80 instructions.
"""
import os
import re
import sys

REG8 = {'B': 0, 'C': 1, 'D': 2, 'E': 3, 'H': 4, 'L': 5, '(HL)': 6, 'A': 7}
REG16_BC = {'BC': 0, 'DE': 1, 'HL': 2, 'SP': 3}
REG16_AF = {'BC': 0, 'DE': 1, 'HL': 2, 'AF': 3}
COND = {'NZ': 0, 'Z': 1, 'NC': 2, 'C': 3, 'PO': 4, 'PE': 5, 'P': 6, 'M': 7}
COND_JR = {'NZ': 0x20, 'Z': 0x28, 'NC': 0x30, 'C': 0x38}
ALU_OPS = {'ADD': 0, 'ADC': 1, 'SUB': 2, 'SBC': 3, 'AND': 4, 'XOR': 5, 'OR': 6, 'CP': 7}
ROT_OPS = {'RLC': 0, 'RRC': 1, 'RL': 2, 'RR': 3, 'SLA': 4, 'SRA': 5, 'SLL': 6, 'SRL': 7}


class AsmError(Exception):
    pass


def strip_comment(line: str) -> str:
    in_str = False
    q = ''
    for i, ch in enumerate(line):
        if in_str:
            if ch == q:
                in_str = False
        else:
            if ch in ('"', "'"):
                in_str = True
                q = ch
            elif ch == ';':
                return line[:i]
    return line


def split_args(s: str):
    args = []
    cur = []
    in_str = False
    q = ''
    depth = 0
    for ch in s:
        if in_str:
            cur.append(ch)
            if ch == q:
                in_str = False
        else:
            if ch in ('"', "'"):
                in_str = True
                q = ch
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
    if cur or args:
        tail = ''.join(cur).strip()
        if tail or args:
            args.append(tail)
    return [a for a in args if a != '']


def parse_ix_iy(op: str):
    m = re.match(r'^\(\s*(IX|IY)\s*(?:([+-])\s*(.+))?\s*\)$', op, re.I)
    if not m:
        return None
    reg = m.group(1).upper()
    sign = m.group(2)
    expr = m.group(3)
    prefix = 0xDD if reg == 'IX' else 0xFD
    if sign is None:
        return (prefix, '0')
    return (prefix, f"{sign}({expr})")


class Z80Assembler:
    def __init__(self, base_dir='.'):
        self.base_dir = base_dir
        self.symbols = {}
        self.equs = {}
        self.pc = 0x4000
        self.pass_num = 1
        self.out = bytearray()
        self.origin = 0x4000
        self.cur_global = ''

    def resolve_local(self, expr: str) -> str:
        if not self.cur_global:
            return expr
        return re.sub(r'(?<![A-Za-z0-9_])(\.[A-Za-z_][A-Za-z0-9_]*)', lambda m: f"{self.cur_global}{m.group(1)}", expr)

    def eval_expr(self, expr: str, allow_undef=False) -> int:
        s = self.resolve_local(expr.strip())
        if len(s) == 3 and s[0] == "'" and s[2] == "'":
            return ord(s[1])

        def repl(m):
            tok = m.group(0)
            if tok == '$':
                return str(self.pc)
            if tok.startswith('0x') or tok.startswith('0X'):
                return str(int(tok, 16))
            if tok.startswith('$') and len(tok) > 1:
                return str(int(tok[1:], 16))
            if tok.startswith('%') and len(tok) > 1:
                return str(int(tok[1:], 2))
            if tok.endswith(('h', 'H')) and re.match(r'^[0-9][0-9a-fA-F]*[hH]$', tok):
                return str(int(tok[:-1], 16))
            if tok.endswith(('b', 'B')) and re.match(r'^[01]+[bB]$', tok):
                return str(int(tok[:-1], 2))
            if tok.isdigit():
                return tok
            if tok in self.symbols:
                return str(self.symbols[tok])
            if tok.upper() in self.symbols:
                return str(self.symbols[tok.upper()])
            if allow_undef:
                return '0'
            raise AsmError(f"Undefined symbol '{tok}' in '{expr}'")

        # Replace character literals like 'A'
        s = re.sub(r"'(.)'", lambda m: str(ord(m.group(1))), s)
        # Replace tokens
        py_expr = re.sub(r'0[xX][0-9a-fA-F]+|\$[0-9a-fA-F]+|%[01]+|\b[0-9][0-9a-fA-F]*[hH]\b|\b[01]+[bB]\b|\$|\b[A-Za-z_][A-Za-z0-9_.]*\b', repl, s)
        try:
            val = eval(py_expr, {"__builtins__": None}, {})
            return int(val)
        except Exception as e:
            if allow_undef:
                return 0
            raise AsmError(f"Cannot evaluate expression '{expr}' -> '{py_expr}': {e}")

    def load_lines(self, filepath: str):
        lines = []
        full = filepath if os.path.isabs(filepath) else os.path.join(self.base_dir, filepath)
        with open(full, 'r', encoding='utf-8') as f:
            raw_lines = f.readlines()
        inc_dir = os.path.dirname(full)
        for lineno, raw in enumerate(raw_lines, 1):
            clean = strip_comment(raw).strip()
            if not clean:
                continue
            m = re.match(r'^INCLUDE\s+["\'](.+)["\']$', clean, re.I)
            if m:
                inc_path = os.path.join(inc_dir, m.group(1))
                lines.extend(self.load_lines(inc_path))
            else:
                lines.append((full, lineno, clean))
        return lines

    def assemble_file(self, entry_file: str, rom_size: int = 32768, origin: int = 0x4000) -> bytes:
        self.origin = origin
        lines = self.load_lines(entry_file)
        for p in (1, 2):
            self.pass_num = p
            self.pc = origin
            self.cur_global = ''
            self.buf = bytearray([0xFF] * rom_size)
            self.max_addr = origin
            for fname, lineno, line in lines:
                try:
                    self.process_line(line, os.path.dirname(fname))
                except AsmError as e:
                    raise AsmError(f"{fname}:{lineno}: {e}  [line: {line}]")
        return bytes(self.buf)

    def emit(self, bs):
        for b in bs:
            if self.pass_num == 2:
                off = self.pc - self.origin
                if off < 0 or off >= len(self.buf):
                    raise AsmError(f"Address 0x{self.pc:04X} out of ROM bounds")
                self.buf[off] = b & 0xFF
            self.pc += 1
            if self.pc > self.max_addr:
                self.max_addr = self.pc

    def process_line(self, line: str, cur_dir: str):
        # Check EQU: NAME EQU expr
        m_equ = re.match(r'^([A-Za-z_][A-Za-z0-9_.]*):?\s+EQU\s+(.+)$', line, re.I)
        if m_equ:
            name = m_equ.group(1)
            val = self.eval_expr(m_equ.group(2), allow_undef=(self.pass_num == 1))
            self.symbols[name] = val
            return

        # Label prefix (supports .local labels scoped to last global label)
        while True:
            m_lbl = re.match(r'^(\.?[A-Za-z_][A-Za-z0-9_.]*):(.*)$', line)
            if m_lbl:
                lbl = m_lbl.group(1)
                if lbl.startswith('.'):
                    lbl = f"{self.cur_global}{lbl}"
                else:
                    self.cur_global = lbl
                self.symbols[lbl] = self.pc
                line = m_lbl.group(2).strip()
                if not line:
                    return
            else:
                break

        parts = line.split(None, 1)
        mnem = parts[0].upper()
        rest = parts[1].strip() if len(parts) > 1 else ''
        args = split_args(rest) if rest else []

        # Directives
        if mnem == 'ORG':
            self.pc = self.eval_expr(args[0])
            return
        if mnem in ('DB', 'DEFB'):
            for a in args:
                if (len(a) >= 2) and ((a[0] == '"' and a[-1] == '"') or (a[0] == "'" and a[-1] == "'")):
                    for ch in a[1:-1]:
                        self.emit([ord(ch)])
                else:
                    v = self.eval_expr(a, allow_undef=(self.pass_num == 1))
                    self.emit([v & 0xFF])
            return
        if mnem in ('DW', 'DEFW'):
            for a in args:
                v = self.eval_expr(a, allow_undef=(self.pass_num == 1))
                self.emit([v & 0xFF, (v >> 8) & 0xFF])
            return
        if mnem in ('DS', 'DEFS'):
            cnt = self.eval_expr(args[0], allow_undef=(self.pass_num == 1))
            fill = self.eval_expr(args[1], allow_undef=(self.pass_num == 1)) if len(args) > 1 else 0
            self.emit([fill & 0xFF] * cnt)
            return
        if mnem == 'INCBIN':
            path = args[0].strip('"\'')
            full = path if os.path.isabs(path) else os.path.join(cur_dir, path)
            with open(full, 'rb') as f:
                data = f.read()
            self.emit(data)
            return

        # Zero-arg instructions
        SIMPLE = {
            'NOP': [0x00], 'RLCA': [0x07], 'RRCA': [0x0F], 'RLA': [0x17], 'RRA': [0x1F],
            'DAA': [0x27], 'CPL': [0x2F], 'SCF': [0x37], 'CCF': [0x3F], 'HALT': [0x76],
            'EXX': [0xD9], 'DI': [0xF3], 'EI': [0xFB], 'NEG': [0xED, 0x44],
            'RETN': [0xED, 0x45], 'RETI': [0xED, 0x4D],
            'LDI': [0xED, 0xA0], 'CPI': [0xED, 0xA1], 'INI': [0xED, 0xA2], 'OUTI': [0xED, 0xA3],
            'LDD': [0xED, 0xA8], 'CPD': [0xED, 0xA9], 'IND': [0xED, 0xAA], 'OUTD': [0xED, 0xAB],
            'LDIR': [0xED, 0xB0], 'CPIR': [0xED, 0xB1], 'INIR': [0xED, 0xB2], 'OTIR': [0xED, 0xB3],
            'LDDR': [0xED, 0xB8], 'CPDR': [0xED, 0xB9], 'INDR': [0xED, 0xBA], 'OTDR': [0xED, 0xBB],
        }
        if mnem in SIMPLE and not args:
            self.emit(SIMPLE[mnem])
            return

        uargs = [a.upper() for a in args]

        if mnem == 'IM':
            v = self.eval_expr(args[0])
            self.emit([0xED, {0: 0x46, 1: 0x56, 2: 0x5E}[v]])
            return

        if mnem == 'RST':
            v = self.eval_expr(args[0])
            self.emit([0xC7 | (v & 0x38)])
            return

        if mnem == 'RET':
            if not args:
                self.emit([0xC9])
            else:
                self.emit([0xC0 | (COND[uargs[0]] << 3)])
            return

        if mnem in ('PUSH', 'POP'):
            base = 0xC5 if mnem == 'PUSH' else 0xC1
            r = uargs[0]
            if r == 'IX':
                self.emit([0xDD, base + 0x20])
            elif r == 'IY':
                self.emit([0xFD, base + 0x20])
            else:
                self.emit([base | (REG16_AF[r] << 4)])
            return

        if mnem == 'EX':
            a, b = uargs[0], uargs[1]
            if a == 'DE' and b == 'HL':
                self.emit([0xEB])
            elif a == 'AF' and b in ("AF'", 'AF'):
                self.emit([0x08])
            elif a == '(SP)' and b == 'HL':
                self.emit([0xE3])
            elif a == '(SP)' and b == 'IX':
                self.emit([0xDD, 0xE3])
            elif a == '(SP)' and b == 'IY':
                self.emit([0xFD, 0xE3])
            else:
                raise AsmError(f"Unsupported EX {args}")
            return

        if mnem == 'DJNZ':
            target = self.eval_expr(args[0], allow_undef=(self.pass_num == 1))
            rel = target - (self.pc + 2)
            if self.pass_num == 2 and not (-128 <= rel <= 127):
                raise AsmError(f"DJNZ out of range: {rel}")
            self.emit([0x10, rel & 0xFF])
            return

        if mnem == 'JR':
            if len(args) == 1:
                target = self.eval_expr(args[0], allow_undef=(self.pass_num == 1))
                rel = target - (self.pc + 2)
                if self.pass_num == 2 and not (-128 <= rel <= 127):
                    raise AsmError(f"JR out of range: {rel}")
                self.emit([0x18, rel & 0xFF])
            else:
                op = COND_JR[uargs[0]]
                target = self.eval_expr(args[1], allow_undef=(self.pass_num == 1))
                rel = target - (self.pc + 2)
                if self.pass_num == 2 and not (-128 <= rel <= 127):
                    raise AsmError(f"JR {uargs[0]} out of range: {rel}")
                self.emit([op, rel & 0xFF])
            return

        if mnem == 'JP':
            if len(args) == 1:
                if uargs[0] == '(HL)':
                    self.emit([0xE9])
                elif uargs[0] == '(IX)':
                    self.emit([0xDD, 0xE9])
                elif uargs[0] == '(IY)':
                    self.emit([0xFD, 0xE9])
                else:
                    v = self.eval_expr(args[0], allow_undef=(self.pass_num == 1))
                    self.emit([0xC3, v & 0xFF, (v >> 8) & 0xFF])
            else:
                v = self.eval_expr(args[1], allow_undef=(self.pass_num == 1))
                self.emit([0xC2 | (COND[uargs[0]] << 3), v & 0xFF, (v >> 8) & 0xFF])
            return

        if mnem == 'CALL':
            if len(args) == 1:
                v = self.eval_expr(args[0], allow_undef=(self.pass_num == 1))
                self.emit([0xCD, v & 0xFF, (v >> 8) & 0xFF])
            else:
                v = self.eval_expr(args[1], allow_undef=(self.pass_num == 1))
                self.emit([0xC4 | (COND[uargs[0]] << 3), v & 0xFF, (v >> 8) & 0xFF])
            return

        if mnem in ('INC', 'DEC'):
            r = uargs[0]
            if r in REG16_BC:
                op = (0x03 if mnem == 'INC' else 0x0B) | (REG16_BC[r] << 4)
                self.emit([op])
            elif r == 'IX':
                self.emit([0xDD, 0x23 if mnem == 'INC' else 0x2B])
            elif r == 'IY':
                self.emit([0xFD, 0x23 if mnem == 'INC' else 0x2B])
            elif r in REG8:
                op = (0x04 if mnem == 'INC' else 0x05) | (REG8[r] << 3)
                self.emit([op])
            else:
                ixy = parse_ix_iy(args[0])
                if ixy:
                    d = self.eval_expr(ixy[1], allow_undef=(self.pass_num == 1)) & 0xFF
                    self.emit([ixy[0], 0x34 if mnem == 'INC' else 0x35, d])
                else:
                    raise AsmError(f"Unsupported {mnem} {args}")
            return

        if mnem in ALU_OPS:
            # Handle 16-bit ADD/ADC/SBC
            if len(args) == 2 and uargs[0] in ('HL', 'IX', 'IY'):
                dst, src = uargs[0], uargs[1]
                if mnem == 'ADD' and dst == 'HL':
                    self.emit([0x09 | (REG16_BC[src] << 4)])
                    return
                if mnem == 'ADD' and dst in ('IX', 'IY'):
                    pref = 0xDD if dst == 'IX' else 0xFD
                    r16 = {'BC': 0, 'DE': 1, dst: 2, 'SP': 3}[src]
                    self.emit([pref, 0x09 | (r16 << 4)])
                    return
                if mnem == 'ADC' and dst == 'HL':
                    self.emit([0xED, 0x4A | (REG16_BC[src] << 4)])
                    return
                if mnem == 'SBC' and dst == 'HL':
                    self.emit([0xED, 0x42 | (REG16_BC[src] << 4)])
                    return
            # 8-bit ALU
            src_raw = args[1] if len(args) == 2 else args[0]
            src_u = src_raw.upper()
            idx = ALU_OPS[mnem]
            if src_u in REG8:
                self.emit([0x80 | (idx << 3) | REG8[src_u]])
            else:
                ixy = parse_ix_iy(src_raw)
                if ixy:
                    d = self.eval_expr(ixy[1], allow_undef=(self.pass_num == 1)) & 0xFF
                    self.emit([ixy[0], 0x86 | (idx << 3), d])
                else:
                    v = self.eval_expr(src_raw, allow_undef=(self.pass_num == 1))
                    self.emit([0xC6 | (idx << 3), v & 0xFF])
            return

        if mnem in ROT_OPS:
            idx = ROT_OPS[mnem]
            r = uargs[0]
            if r in REG8:
                self.emit([0xCB, (idx << 3) | REG8[r]])
            else:
                ixy = parse_ix_iy(args[0])
                if ixy:
                    d = self.eval_expr(ixy[1], allow_undef=(self.pass_num == 1)) & 0xFF
                    self.emit([ixy[0], 0xCB, d, (idx << 3) | 6])
                else:
                    raise AsmError(f"Unsupported {mnem} {args}")
            return

        if mnem in ('BIT', 'RES', 'SET'):
            base = {'BIT': 0x40, 'RES': 0x80, 'SET': 0xC0}[mnem]
            b = self.eval_expr(args[0])
            r = uargs[1]
            if r in REG8:
                self.emit([0xCB, base | (b << 3) | REG8[r]])
            else:
                ixy = parse_ix_iy(args[1])
                if ixy:
                    d = self.eval_expr(ixy[1], allow_undef=(self.pass_num == 1)) & 0xFF
                    self.emit([ixy[0], 0xCB, d, base | (b << 3) | 6])
                else:
                    raise AsmError(f"Unsupported {mnem} {args}")
            return

        if mnem == 'OUT':
            if uargs[0] == '(C)' and uargs[1] in REG8 and uargs[1] != '(HL)':
                self.emit([0xED, 0x41 | (REG8[uargs[1]] << 3)])
            elif uargs[0].startswith('(') and uargs[0].endswith(')') and uargs[1] == 'A':
                p = self.eval_expr(args[0][1:-1], allow_undef=(self.pass_num == 1))
                self.emit([0xD3, p & 0xFF])
            else:
                raise AsmError(f"Unsupported OUT {args}")
            return

        if mnem == 'IN':
            if uargs[1] == '(C)' and uargs[0] in REG8 and uargs[0] != '(HL)':
                self.emit([0xED, 0x40 | (REG8[uargs[0]] << 3)])
            elif uargs[0] == 'A' and uargs[1].startswith('(') and uargs[1].endswith(')'):
                p = self.eval_expr(args[1][1:-1], allow_undef=(self.pass_num == 1))
                self.emit([0xDB, p & 0xFF])
            else:
                raise AsmError(f"Unsupported IN {args}")
            return

        if mnem == 'LD':
            self.emit_ld(args[0], args[1])
            return

        raise AsmError(f"Unknown instruction '{mnem}'")

    def emit_ld(self, dst_raw: str, src_raw: str):
        dst, src = dst_raw.upper(), src_raw.upper()

        # 8-bit reg to reg
        if dst in REG8 and src in REG8:
            if dst == '(HL)' and src == '(HL)':
                raise AsmError("Invalid LD (HL),(HL)")
            self.emit([0x40 | (REG8[dst] << 3) | REG8[src]])
            return

        # Special A/I/R
        if dst == 'I' and src == 'A':
            self.emit([0xED, 0x47]); return
        if dst == 'R' and src == 'A':
            self.emit([0xED, 0x4F]); return
        if dst == 'A' and src == 'I':
            self.emit([0xED, 0x57]); return
        if dst == 'A' and src == 'R':
            self.emit([0xED, 0x5F]); return

        # LD SP, HL/IX/IY
        if dst == 'SP' and src == 'HL':
            self.emit([0xF9]); return
        if dst == 'SP' and src == 'IX':
            self.emit([0xDD, 0xF9]); return
        if dst == 'SP' and src == 'IY':
            self.emit([0xFD, 0xF9]); return

        # LD A,(BC)/(DE) and LD (BC)/(DE),A
        if dst == 'A' and src == '(BC)':
            self.emit([0x0A]); return
        if dst == 'A' and src == '(DE)':
            self.emit([0x1A]); return
        if dst == '(BC)' and src == 'A':
            self.emit([0x02]); return
        if dst == '(DE)' and src == 'A':
            self.emit([0x12]); return

        # IX/IY indexed
        ixy_d = parse_ix_iy(dst_raw)
        ixy_s = parse_ix_iy(src_raw)
        if ixy_d and src in REG8 and src != '(HL)':
            d = self.eval_expr(ixy_d[1], allow_undef=(self.pass_num == 1)) & 0xFF
            self.emit([ixy_d[0], 0x70 | REG8[src], d]); return
        if ixy_s and dst in REG8 and dst != '(HL)':
            d = self.eval_expr(ixy_s[1], allow_undef=(self.pass_num == 1)) & 0xFF
            self.emit([ixy_s[0], 0x46 | (REG8[dst] << 3), d]); return
        if ixy_d:
            d = self.eval_expr(ixy_d[1], allow_undef=(self.pass_num == 1)) & 0xFF
            v = self.eval_expr(src_raw, allow_undef=(self.pass_num == 1)) & 0xFF
            self.emit([ixy_d[0], 0x36, d, v]); return

        # Memory indirect (nn)
        is_dst_mem = dst_raw.startswith('(') and dst_raw.endswith(')')
        is_src_mem = src_raw.startswith('(') and src_raw.endswith(')')

        if dst == 'A' and is_src_mem:
            v = self.eval_expr(src_raw[1:-1], allow_undef=(self.pass_num == 1))
            self.emit([0x3A, v & 0xFF, (v >> 8) & 0xFF]); return
        if is_dst_mem and src == 'A':
            v = self.eval_expr(dst_raw[1:-1], allow_undef=(self.pass_num == 1))
            self.emit([0x32, v & 0xFF, (v >> 8) & 0xFF]); return
        if dst == 'HL' and is_src_mem:
            v = self.eval_expr(src_raw[1:-1], allow_undef=(self.pass_num == 1))
            self.emit([0x2A, v & 0xFF, (v >> 8) & 0xFF]); return
        if is_dst_mem and src == 'HL':
            v = self.eval_expr(dst_raw[1:-1], allow_undef=(self.pass_num == 1))
            self.emit([0x22, v & 0xFF, (v >> 8) & 0xFF]); return
        if dst in ('IX', 'IY') and is_src_mem:
            v = self.eval_expr(src_raw[1:-1], allow_undef=(self.pass_num == 1))
            self.emit([0xDD if dst == 'IX' else 0xFD, 0x2A, v & 0xFF, (v >> 8) & 0xFF]); return
        if is_dst_mem and src in ('IX', 'IY'):
            v = self.eval_expr(dst_raw[1:-1], allow_undef=(self.pass_num == 1))
            self.emit([0xDD if src == 'IX' else 0xFD, 0x22, v & 0xFF, (v >> 8) & 0xFF]); return
        if dst in REG16_BC and is_src_mem:
            v = self.eval_expr(src_raw[1:-1], allow_undef=(self.pass_num == 1))
            self.emit([0xED, 0x4B | (REG16_BC[dst] << 4), v & 0xFF, (v >> 8) & 0xFF]); return
        if is_dst_mem and src in REG16_BC:
            v = self.eval_expr(dst_raw[1:-1], allow_undef=(self.pass_num == 1))
            self.emit([0xED, 0x43 | (REG16_BC[src] << 4), v & 0xFF, (v >> 8) & 0xFF]); return

        # Immediate 16-bit
        if dst in REG16_BC:
            v = self.eval_expr(src_raw, allow_undef=(self.pass_num == 1))
            self.emit([0x01 | (REG16_BC[dst] << 4), v & 0xFF, (v >> 8) & 0xFF]); return
        if dst in ('IX', 'IY'):
            v = self.eval_expr(src_raw, allow_undef=(self.pass_num == 1))
            self.emit([0xDD if dst == 'IX' else 0xFD, 0x21, v & 0xFF, (v >> 8) & 0xFF]); return

        # Immediate 8-bit
        if dst in REG8:
            v = self.eval_expr(src_raw, allow_undef=(self.pass_num == 1))
            self.emit([0x06 | (REG8[dst] << 3), v & 0xFF]); return

        raise AsmError(f"Unsupported LD {dst_raw}, {src_raw}")


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: z80asm.py <entry.asm> <out.rom>")
        sys.exit(1)
    asm = Z80Assembler(os.path.dirname(os.path.abspath(sys.argv[1])))
    rom = asm.assemble_file(os.path.basename(sys.argv[1]))
    with open(sys.argv[2], 'wb') as f:
        f.write(rom)
    print(f"Assembled {sys.argv[2]} ({len(rom)} bytes, max addr 0x{asm.max_addr:04X})")
