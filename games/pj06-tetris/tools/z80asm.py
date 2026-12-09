#!/usr/bin/env python3
"""
Pure-Python 2-Pass Z80 Assembler for MSX1 32KB Flat ROMs.
Supports standard Z80 mnemonics, expressions, labels, local labels (.lbl),
EQU, ORG, DB, DW, DS, INCBIN, and generates verified 32KB ROM binaries.
"""
import re, os, sys

REG8 = {'B':0, 'C':1, 'D':2, 'E':3, 'H':4, 'L':5, '(HL)':6, 'A':7}
REG16_BC = {'BC':0, 'DE':1, 'HL':2, 'SP':3}
REG16_AF = {'BC':0, 'DE':1, 'HL':2, 'AF':3}
COND = {'NZ':0, 'Z':1, 'NC':2, 'C':3, 'PO':4, 'PE':5, 'P':6, 'M':7}
ALU_OP = {'ADD':0, 'ADC':1, 'SUB':2, 'SBC':3, 'AND':4, 'XOR':5, 'OR':6, 'CP':7}
ROT_OP = {'RLC':0, 'RRC':1, 'RL':2, 'RR':3, 'SLA':4, 'SRA':5, 'SLL':6, 'SRL':7}

def strip_comment(line):
    in_str = None
    out = []
    for ch in line:
        if in_str:
            out.append(ch)
            if ch == in_str:
                in_str = None
        else:
            if ch in ('"', "'"):
                in_str = ch
                out.append(ch)
            elif ch == ';':
                break
            else:
                out.append(ch)
    return ''.join(out).strip()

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
    if cur:
        args.append(''.join(cur).strip())
    return args

class Z80Assembler:
    def __init__(self, base_dir="."):
        self.base_dir = base_dir
        self.symbols = {}
        self.pc = 0x4000
        self.mem = {}
        self.cur_global = ""

    def resolve_name(self, name):
        if name.startswith('.'):
            return self.cur_global + name
        return name

    def eval_expr(self, expr, pass_num):
        expr = expr.strip()
        if expr == '$':
            return self.pc
        # Character literal 'A'
        if len(expr) == 3 and expr[0] == "'" and expr[2] == "'":
            return ord(expr[1])
        # Replace $hex, 0xhex, %bin, and symbol names
        def repl_token(m):
            tok = m.group(0)
            if tok == '$':
                return str(self.pc)
            if tok.startswith('$') and len(tok) > 1:
                return str(int(tok[1:], 16))
            if tok.startswith('0x') or tok.startswith('0X'):
                return str(int(tok[2:], 16))
            if tok.startswith('%') and len(tok) > 1:
                return str(int(tok[1:], 2))
            if tok[0].isdigit():
                if tok.lower().endswith('h'):
                    return str(int(tok[:-1], 16))
                if tok.lower().endswith('b'):
                    return str(int(tok[:-1], 2))
                return tok
            if tok.startswith("'") and tok.endswith("'") and len(tok) == 3:
                return str(ord(tok[1]))
            # Symbol
            rname = self.resolve_name(tok)
            if rname in self.symbols:
                return str(self.symbols[rname])
            if tok in self.symbols:
                return str(self.symbols[tok])
            if pass_num == 1:
                return '0'
            raise ValueError(f"Undefined symbol: {tok} (resolved {rname}) in '{expr}'")

        py_expr = re.sub(r"'[^']'|\$[0-9A-Fa-f]+|0[xX][0-9A-Fa-f]+|%[01]+|[0-9][0-9A-Fa-f]*[hHbB]?|\.?[A-Za-z_][A-Za-z0-9_.]*|\$", repl_token, expr)
        py_expr = py_expr.replace('/', '//')
        return int(eval(py_expr, {"__builtins__": None}, {}))

    def emit(self, b_list, pass_num):
        if pass_num == 2:
            for b in b_list:
                self.mem[self.pc] = b & 0xFF
                self.pc += 1
        else:
            self.pc += len(b_list)

    def parse_idx(self, s, pass_num):
        """Parse (IX+d), (IX-d), (IX), (IY+d), (IY-d), (IY). Returns (prefix, disp) or None."""
        u = s.replace(' ', '').upper()
        m = re.match(r'^\((IX|IY)([+-].+)?\)$', u)
        if not m:
            return None
        prefix = 0xDD if m.group(1) == 'IX' else 0xFD
        if m.group(2):
            # Extract original case expression for symbols
            raw_m = re.match(r'^\(\s*[iI][xXyY]\s*([+-].+)\)$', s.strip())
            d = self.eval_expr(raw_m.group(1), pass_num)
        else:
            d = 0
        if pass_num == 2 and not (-128 <= d <= 127):
            raise ValueError(f"Index displacement out of range: {d} in {s}")
        return prefix, d & 0xFF

    def is_mem_expr(self, s):
        s = s.strip()
        if not (s.startswith('(') and s.endswith(')')):
            return False
        # Verify balanced parens belong to outer pair
        depth = 0
        for i, ch in enumerate(s):
            if ch == '(': depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0 and i != len(s) - 1:
                    return False
        return True

    def assemble_line(self, raw_line, lineno, pass_num):
        line = strip_comment(raw_line)
        if not line:
            return

        # Handle EQU: NAME EQU expr
        m_equ = re.match(r'^(\.?[A-Za-z_][A-Za-z0-9_.]*)\s*:?\s+EQU\s+(.+)$', line, re.IGNORECASE)
        if m_equ:
            name = self.resolve_name(m_equ.group(1))
            val = self.eval_expr(m_equ.group(2), pass_num)
            self.symbols[name] = val
            return

        # Handle label:
        m_lbl = re.match(r'^(\.?[A-Za-z_][A-Za-z0-9_.]*):(.*)$', line)
        if m_lbl:
            lbl = m_lbl.group(1)
            if not lbl.startswith('.'):
                self.cur_global = lbl
            rname = self.resolve_name(lbl)
            self.symbols[rname] = self.pc
            line = m_lbl.group(2).strip()
            if not line:
                return

        parts = line.split(None, 1)
        op = parts[0].upper()
        arg_str = parts[1].strip() if len(parts) > 1 else ''
        args = split_args(arg_str) if arg_str else []

        # Directives
        if op == 'ORG':
            self.pc = self.eval_expr(args[0], pass_num)
            return
        if op in ('DB', 'DEFB'):
            out = []
            for a in args:
                if (a.startswith('"') and a.endswith('"')) or (a.startswith("'") and a.endswith("'") and len(a) > 3):
                    s = a[1:-1]
                    out.extend(ord(c) for c in s)
                else:
                    out.append(self.eval_expr(a, pass_num) & 0xFF)
            self.emit(out, pass_num)
            return
        if op in ('DW', 'DEFW'):
            out = []
            for a in args:
                v = self.eval_expr(a, pass_num) & 0xFFFF
                out.extend([v & 0xFF, (v >> 8) & 0xFF])
            self.emit(out, pass_num)
            return
        if op in ('DS', 'DEFS'):
            cnt = self.eval_expr(args[0], pass_num)
            fill = self.eval_expr(args[1], pass_num) & 0xFF if len(args) > 1 else 0
            self.emit([fill] * cnt, pass_num)
            return
        if op == 'INCBIN':
            fn = args[0].strip().strip('"').strip("'")
            fpath = os.path.join(self.base_dir, fn)
            with open(fpath, 'rb') as f:
                data = list(f.read())
            self.emit(data, pass_num)
            return

        # Zero-operand instructions
        ZERO_OPS = {
            'NOP':[0x00], 'RLCA':[0x07], 'RRCA':[0x0F], 'RLA':[0x17], 'RRA':[0x1F],
            'DAA':[0x27], 'CPL':[0x2F], 'SCF':[0x37], 'CCF':[0x3F], 'HALT':[0x76],
            'EXX':[0xD9], 'DI':[0xF3], 'EI':[0xFB], 'NEG':[0xED,0x44], 'RETI':[0xED,0x4D],
            'RETN':[0xED,0x45], 'LDI':[0xED,0xA0], 'LDIR':[0xED,0xB0], 'LDD':[0xED,0xA8],
            'LDDR':[0xED,0xB8], 'CPI':[0xED,0xA1], 'CPIR':[0xED,0xB1], 'CPD':[0xED,0xA9],
            'CPDR':[0xED,0xB9], 'OTIR':[0xED,0xB3], 'INIR':[0xED,0xB2],
        }
        if op in ZERO_OPS and not args:
            self.emit(ZERO_OPS[op], pass_num)
            return

        # RET / RET cc
        if op == 'RET':
            if not args:
                self.emit([0xC9], pass_num)
            else:
                cc = COND[args[0].upper()]
                self.emit([0xC0 | (cc << 3)], pass_num)
            return

        # RST n
        if op == 'RST':
            v = self.eval_expr(args[0], pass_num)
            self.emit([0xC7 | (v & 0x38)], pass_num)
            return

        # PUSH / POP
        if op in ('PUSH', 'POP'):
            u = args[0].upper()
            base = 0xC5 if op == 'PUSH' else 0xC1
            if u == 'IX': self.emit([0xDD, base | 0x20], pass_num)
            elif u == 'IY': self.emit([0xFD, base | 0x20], pass_num)
            else: self.emit([base | (REG16_AF[u] << 4)], pass_num)
            return

        # EX
        if op == 'EX':
            a0, a1 = args[0].upper().replace(' ', ''), args[1].upper().replace(' ', '')
            if a0 == 'DE' and a1 == 'HL': self.emit([0xEB], pass_num)
            elif a0 == 'AF' and a1 == "AF'": self.emit([0x08], pass_num)
            elif a0 == '(SP)' and a1 == 'HL': self.emit([0xE3], pass_num)
            elif a0 == '(SP)' and a1 == 'IX': self.emit([0xDD, 0xE3], pass_num)
            elif a0 == '(SP)' and a1 == 'IY': self.emit([0xFD, 0xE3], pass_num)
            else: raise ValueError(f"Line {lineno}: Invalid EX {args}")
            return

        # JP
        if op == 'JP':
            if len(args) == 1:
                u = args[0].upper().replace(' ', '')
                if u == '(HL)': self.emit([0xE9], pass_num)
                elif u == '(IX)': self.emit([0xDD, 0xE9], pass_num)
                elif u == '(IY)': self.emit([0xFD, 0xE9], pass_num)
                else:
                    v = self.eval_expr(args[0], pass_num) & 0xFFFF
                    self.emit([0xC3, v & 0xFF, v >> 8], pass_num)
            else:
                cc = COND[args[0].upper()]
                v = self.eval_expr(args[1], pass_num) & 0xFFFF
                self.emit([0xC2 | (cc << 3), v & 0xFF, v >> 8], pass_num)
            return

        # CALL
        if op == 'CALL':
            if len(args) == 1:
                v = self.eval_expr(args[0], pass_num) & 0xFFFF
                self.emit([0xCD, v & 0xFF, v >> 8], pass_num)
            else:
                cc = COND[args[0].upper()]
                v = self.eval_expr(args[1], pass_num) & 0xFFFF
                self.emit([0xC4 | (cc << 3), v & 0xFF, v >> 8], pass_num)
            return

        # JR / DJNZ
        if op in ('JR', 'DJNZ'):
            if op == 'DJNZ':
                opc = 0x10; target = args[0]
            elif len(args) == 1:
                opc = 0x18; target = args[0]
            else:
                cc_map = {'NZ':0x20, 'Z':0x28, 'NC':0x30, 'C':0x38}
                opc = cc_map[args[0].upper()]; target = args[1]
            v = self.eval_expr(target, pass_num)
            rel = v - (self.pc + 2)
            if pass_num == 2 and not (-128 <= rel <= 127):
                raise ValueError(f"Line {lineno}: {op} target out of range ({rel}) -> {target}")
            self.emit([opc, rel & 0xFF], pass_num)
            return

        # INC / DEC
        if op in ('INC', 'DEC'):
            u = args[0].upper().replace(' ', '')
            if u in REG8:
                opc = (0x04 if op == 'INC' else 0x05) | (REG8[u] << 3)
                self.emit([opc], pass_num)
            elif u in REG16_BC:
                opc = (0x03 if op == 'INC' else 0x0B) | (REG16_BC[u] << 4)
                self.emit([opc], pass_num)
            elif u == 'IX': self.emit([0xDD, 0x23 if op == 'INC' else 0x2B], pass_num)
            elif u == 'IY': self.emit([0xFD, 0x23 if op == 'INC' else 0x2B], pass_num)
            else:
                idx = self.parse_idx(args[0], pass_num)
                if idx:
                    self.emit([idx[0], 0x34 if op == 'INC' else 0x35, idx[1]], pass_num)
                else:
                    raise ValueError(f"Line {lineno}: Invalid {op} {args}")
            return

        # ALU: ADD, ADC, SUB, SBC, AND, XOR, OR, CP
        if op in ALU_OP:
            # 16-bit ADD/ADC/SBC
            if len(args) == 2 and args[0].upper() in ('HL', 'IX', 'IY'):
                dst = args[0].upper(); src = args[1].upper()
                if op == 'ADD':
                    if dst == 'HL': self.emit([0x09 | (REG16_BC[src] << 4)], pass_num)
                    elif dst == 'IX':
                        r = {'BC':0,'DE':1,'IX':2,'SP':3}[src]
                        self.emit([0xDD, 0x09 | (r << 4)], pass_num)
                    elif dst == 'IY':
                        r = {'BC':0,'DE':1,'IY':2,'SP':3}[src]
                        self.emit([0xFD, 0x09 | (r << 4)], pass_num)
                    return
                elif dst == 'HL' and op == 'ADC':
                    self.emit([0xED, 0x4A | (REG16_BC[src] << 4)], pass_num); return
                elif dst == 'HL' and op == 'SBC':
                    self.emit([0xED, 0x42 | (REG16_BC[src] << 4)], pass_num); return
            # 8-bit ALU
            src_raw = args[1] if len(args) == 2 else args[0]
            u = src_raw.upper().replace(' ', '')
            code = ALU_OP[op]
            if u in REG8:
                self.emit([0x80 | (code << 3) | REG8[u]], pass_num)
            else:
                idx = self.parse_idx(src_raw, pass_num)
                if idx:
                    self.emit([idx[0], 0x86 | (code << 3), idx[1]], pass_num)
                else:
                    v = self.eval_expr(src_raw, pass_num) & 0xFF
                    self.emit([0xC6 | (code << 3), v], pass_num)
            return

        # CB Rotates/Shifts
        if op in ROT_OP:
            u = args[0].upper().replace(' ', '')
            code = ROT_OP[op]
            if u in REG8:
                self.emit([0xCB, (code << 3) | REG8[u]], pass_num)
            else:
                idx = self.parse_idx(args[0], pass_num)
                if idx:
                    self.emit([idx[0], 0xCB, idx[1], (code << 3) | 6], pass_num)
                else:
                    raise ValueError(f"Line {lineno}: Invalid {op} {args}")
            return

        # BIT / RES / SET
        if op in ('BIT', 'RES', 'SET'):
            bit = self.eval_expr(args[0], pass_num)
            u = args[1].upper().replace(' ', '')
            base = {'BIT':0x40, 'RES':0x80, 'SET':0xC0}[op]
            if u in REG8:
                self.emit([0xCB, base | (bit << 3) | REG8[u]], pass_num)
            else:
                idx = self.parse_idx(args[1], pass_num)
                if idx:
                    self.emit([idx[0], 0xCB, idx[1], base | (bit << 3) | 6], pass_num)
                else:
                    raise ValueError(f"Line {lineno}: Invalid {op} {args}")
            return

        # IN / OUT
        if op == 'OUT':
            a0, a1 = args[0].strip(), args[1].strip().upper()
            if a0.upper().replace(' ', '') == '(C)':
                self.emit([0xED, 0x41 | (REG8[a1] << 3)], pass_num)
            elif self.is_mem_expr(a0) and a1 == 'A':
                p = self.eval_expr(a0[1:-1], pass_num) & 0xFF
                self.emit([0xD3, p], pass_num)
            else: raise ValueError(f"Line {lineno}: Invalid OUT {args}")
            return
        if op == 'IN':
            a0, a1 = args[0].strip().upper(), args[1].strip()
            if a1.upper().replace(' ', '') == '(C)':
                self.emit([0xED, 0x40 | (REG8[a0] << 3)], pass_num)
            elif a0 == 'A' and self.is_mem_expr(a1):
                p = self.eval_expr(a1[1:-1], pass_num) & 0xFF
                self.emit([0xDB, p], pass_num)
            else: raise ValueError(f"Line {lineno}: Invalid IN {args}")
            return

        # LD
        if op == 'LD':
            dst_raw, src_raw = args[0].strip(), args[1].strip()
            dst_u = dst_raw.upper().replace(' ', '')
            src_u = src_raw.upper().replace(' ', '')

            # LD r, r'
            if dst_u in REG8 and src_u in REG8 and not (dst_u == '(HL)' and src_u == '(HL)'):
                self.emit([0x40 | (REG8[dst_u] << 3) | REG8[src_u]], pass_num); return
            # LD r, (IX/IY+d)
            idx_s = self.parse_idx(src_raw, pass_num)
            if dst_u in REG8 and dst_u != '(HL)' and idx_s:
                self.emit([idx_s[0], 0x46 | (REG8[dst_u] << 3), idx_s[1]], pass_num); return
            # LD (IX/IY+d), r / n
            idx_d = self.parse_idx(dst_raw, pass_num)
            if idx_d:
                if src_u in REG8 and src_u != '(HL)':
                    self.emit([idx_d[0], 0x70 | REG8[src_u], idx_d[1]], pass_num); return
                v = self.eval_expr(src_raw, pass_num) & 0xFF
                self.emit([idx_d[0], 0x36, idx_d[1], v], pass_num); return
            # LD A, (BC)/(DE)/(nn)
            if dst_u == 'A' and src_u == '(BC)': self.emit([0x0A], pass_num); return
            if dst_u == 'A' and src_u == '(DE)': self.emit([0x1A], pass_num); return
            if dst_u == '(BC)' and src_u == 'A': self.emit([0x02], pass_num); return
            if dst_u == '(DE)' and src_u == 'A': self.emit([0x12], pass_num); return
            if dst_u == 'A' and self.is_mem_expr(src_raw):
                v = self.eval_expr(src_raw[1:-1], pass_num) & 0xFFFF
                self.emit([0x3A, v & 0xFF, v >> 8], pass_num); return
            if self.is_mem_expr(dst_raw) and src_u == 'A':
                v = self.eval_expr(dst_raw[1:-1], pass_num) & 0xFFFF
                self.emit([0x32, v & 0xFF, v >> 8], pass_num); return
            # LD r, n
            if dst_u in REG8:
                v = self.eval_expr(src_raw, pass_num) & 0xFF
                self.emit([0x06 | (REG8[dst_u] << 3), v], pass_num); return
            # LD SP, HL/IX/IY
            if dst_u == 'SP' and src_u == 'HL': self.emit([0xF9], pass_num); return
            if dst_u == 'SP' and src_u == 'IX': self.emit([0xDD, 0xF9], pass_num); return
            if dst_u == 'SP' and src_u == 'IY': self.emit([0xFD, 0xF9], pass_num); return
            # LD dd, (nn) / LD (nn), dd
            if dst_u in ('BC','DE','HL','SP','IX','IY') and self.is_mem_expr(src_raw):
                v = self.eval_expr(src_raw[1:-1], pass_num) & 0xFFFF
                if dst_u == 'HL': self.emit([0x2A, v & 0xFF, v >> 8], pass_num)
                elif dst_u == 'IX': self.emit([0xDD, 0x2A, v & 0xFF, v >> 8], pass_num)
                elif dst_u == 'IY': self.emit([0xFD, 0x2A, v & 0xFF, v >> 8], pass_num)
                else: self.emit([0xED, 0x4B | (REG16_BC[dst_u] << 4), v & 0xFF, v >> 8], pass_num)
                return
            if self.is_mem_expr(dst_raw) and src_u in ('BC','DE','HL','SP','IX','IY'):
                v = self.eval_expr(dst_raw[1:-1], pass_num) & 0xFFFF
                if src_u == 'HL': self.emit([0x22, v & 0xFF, v >> 8], pass_num)
                elif src_u == 'IX': self.emit([0xDD, 0x22, v & 0xFF, v >> 8], pass_num)
                elif src_u == 'IY': self.emit([0xFD, 0x22, v & 0xFF, v >> 8], pass_num)
                else: self.emit([0xED, 0x43 | (REG16_BC[src_u] << 4), v & 0xFF, v >> 8], pass_num)
                return
            # LD dd, nn
            if dst_u in REG16_BC:
                v = self.eval_expr(src_raw, pass_num) & 0xFFFF
                self.emit([0x01 | (REG16_BC[dst_u] << 4), v & 0xFF, v >> 8], pass_num); return
            if dst_u == 'IX':
                v = self.eval_expr(src_raw, pass_num) & 0xFFFF
                self.emit([0xDD, 0x21, v & 0xFF, v >> 8], pass_num); return
            if dst_u == 'IY':
                v = self.eval_expr(src_raw, pass_num) & 0xFFFF
                self.emit([0xFD, 0x21, v & 0xFF, v >> 8], pass_num); return
            raise ValueError(f"Line {lineno}: Invalid LD {args}")

        raise ValueError(f"Line {lineno}: Unknown instruction '{op}' in '{raw_line}'")

    def assemble(self, src_text, rom_start=0x4000, rom_size=32768):
        lines = src_text.splitlines()
        for pass_num in (1, 2):
            self.pc = rom_start
            self.cur_global = ""
            if pass_num == 2:
                self.mem = {}
            for lineno, line in enumerate(lines, 1):
                self.assemble_line(line, lineno, pass_num)
        rom = bytearray([0x00] * rom_size)
        max_addr = rom_start
        for addr, val in self.mem.items():
            if rom_start <= addr < rom_start + rom_size:
                rom[addr - rom_start] = val
                if addr > max_addr:
                    max_addr = addr
            else:
                raise ValueError(f"Address 0x{addr:04X} outside ROM range 0x{rom_start:04X}..0x{rom_start+rom_size-1:04X}")
        used = (max_addr - rom_start) + 1 if self.mem else 0
        return bytes(rom), used, self.symbols

if __name__ == '__main__':
    # Quick self-test
    asm = Z80Assembler()
    test_src = """
    ORG $4000
    DB "AB"
    DW START
    DS 12, 0
START:
    DI
    LD HL, $1234
    LD A, (HL)
    ADD A, 5
    JR NZ, .loop
.loop:
    DJNZ .loop
    LD (IX+2), A
    RET
    """
    rom, used, syms = asm.assemble(test_src, 0x4000, 32768)
    assert rom[0:2] == b'AB'
    assert rom[2:4] == bytes([0x10, 0x40])
    assert rom[0x10:0x15] == bytes([0xF3, 0x21, 0x34, 0x12, 0x7E])
    print(f"z80asm.py self-test PASSED! used={used}B, START=0x{syms['START']:04X}")
