#!/usr/bin/env python3
"""Zero-dependency two-pass Z80 assembler for MSX1 32KB Flat ROMs."""

import re
import os
import sys

REG8 = {'B': 0, 'C': 1, 'D': 2, 'E': 3, 'H': 4, 'L': 5, '(HL)': 6, 'A': 7}
REG16_DD = {'BC': 0, 'DE': 1, 'HL': 2, 'SP': 3}
REG16_QQ = {'BC': 0, 'DE': 1, 'HL': 2, 'AF': 3}
REG16_IX = {'BC': 0, 'DE': 1, 'IX': 2, 'SP': 3}
REG16_IY = {'BC': 0, 'DE': 1, 'IY': 2, 'SP': 3}
COND = {'NZ': 0, 'Z': 1, 'NC': 2, 'C': 3, 'PO': 4, 'PE': 5, 'P': 6, 'M': 7}
COND_JR = {'NZ': 0, 'Z': 1, 'NC': 2, 'C': 3}
ALU_OPS = {'ADD': 0, 'ADC': 1, 'SUB': 2, 'SBC': 3, 'AND': 4, 'XOR': 5, 'OR': 6, 'CP': 7}
ROT_OPS = {'RLC': 0, 'RRC': 1, 'RL': 2, 'RR': 3, 'SLA': 4, 'SRA': 5, 'SRL': 7}


class AsmError(Exception):
    pass


def strip_comment(line: str) -> str:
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


def split_operands(text: str):
    parts = []
    cur = []
    depth = 0
    in_str = None
    for ch in text:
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
                parts.append(''.join(cur).strip())
                cur = []
            else:
                cur.append(ch)
    if cur:
        parts.append(''.join(cur).strip())
    return [p for p in parts if p != '']


def eval_expr(expr: str, symbols: dict, pc: int, allow_undef: bool = False) -> int:
    s = expr.strip()
    if not s:
        raise AsmError("Empty expression")

    # Replace char literals like 'A'
    def repl_char(m):
        return str(ord(m.group(1)))
    s = re.sub(r"'(.)'", repl_char, s)

    # Replace $XXXX hex
    s = re.sub(r'\$([0-9A-Fa-f]+)\b', lambda m: str(int(m.group(1), 16)), s)
    # Replace %0101 binary
    s = re.sub(r'%([01_]+)\b', lambda m: str(int(m.group(1).replace('_', ''), 2)), s)
    # Replace 0xXXXX hex
    s = re.sub(r'\b0[xX]([0-9A-Fa-f]+)\b', lambda m: str(int(m.group(1), 16)), s)
    # Replace XXXXh hex
    s = re.sub(r'\b([0-9][0-9A-Fa-f]*)[hH]\b', lambda m: str(int(m.group(1), 16)), s)
    # Replace standalone $ (current PC)
    s = re.sub(r'(?<![A-Za-z0-9_])\$(?![0-9A-Fa-f])', str(pc), s)

    # Replace identifiers
    def repl_ident(m):
        name = m.group(0)
        if name in symbols:
            return str(symbols[name])
        if name.upper() in symbols:
            return str(symbols[name.upper()])
        if allow_undef:
            return '0'
        raise AsmError(f"Undefined symbol: {name}")

    s = re.sub(r'\b[A-Za-z_][A-Za-z0-9_]*\b', repl_ident, s)
    # Replace / with // for integer division
    s = re.sub(r'(?<!/)/(?!/)', '//', s)
    try:
        val = eval(s, {"__builtins__": None}, {})
    except Exception as e:
        raise AsmError(f"Invalid expression '{expr}' -> '{s}': {e}")
    return int(val)


def is_mem(op: str) -> bool:
    op = op.strip()
    if not (op.startswith('(') and op.endswith(')')):
        return False
    # Check parentheses balance so (A+1)+(B+2) is not treated as memory
    depth = 0
    for i, ch in enumerate(op):
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
            if depth == 0 and i < len(op) - 1:
                return False
    return depth == 0


def parse_indexed(op: str, symbols: dict, pc: int, allow_undef: bool):
    """Parse (IX+d), (IX-d), (IX), (IY+d), (IY-d), (IY). Returns (prefix, disp) or None."""
    if not is_mem(op):
        return None
    inner = op.strip()[1:-1].strip()
    u = inner.upper()
    if u == 'IX':
        return (0xDD, 0)
    if u == 'IY':
        return (0xFD, 0)
    m = re.match(r'^(IX|IY)\s*([+-].*)$', inner, re.IGNORECASE)
    if m:
        prefix = 0xDD if m.group(1).upper() == 'IX' else 0xFD
        d = eval_expr(m.group(2), symbols, pc, allow_undef)
        if not allow_undef and not (-128 <= d <= 127):
            raise AsmError(f"Index displacement out of range: {d}")
        return (prefix, d & 0xFF)
    return None


def byte_lo_hi(val: int):
    return [val & 0xFF, (val >> 8) & 0xFF]


class Assembler:
    def __init__(self, base_dir: str = "."):
        self.base_dir = base_dir
        self.symbols = {}

    def assemble_instruction(self, mnem: str, ops: list, pc: int, pass_num: int) -> list:
        allow_undef = (pass_num == 1)
        m = mnem.upper()

        # Simple 0-operand instructions
        SIMPLE = {
            'NOP': [0x00], 'RLCA': [0x07], 'RRCA': [0x0F], 'RLA': [0x17], 'RRA': [0x1F],
            'DAA': [0x27], 'CPL': [0x2F], 'SCF': [0x37], 'CCF': [0x3F], 'HALT': [0x76],
            'RET': [0xC9], 'EXX': [0xD9], 'DI': [0xF3], 'EI': [0xFB],
            'NEG': [0xED, 0x44], 'RETN': [0xED, 0x45], 'RETI': [0xED, 0x4D],
            'LDI': [0xED, 0xA0], 'CPI': [0xED, 0xA1], 'INI': [0xED, 0xA2], 'OUTI': [0xED, 0xA3],
            'LDD': [0xED, 0xA8], 'CPD': [0xED, 0xA9], 'IND': [0xED, 0xAA], 'OUTD': [0xED, 0xAB],
            'LDIR': [0xED, 0xB0], 'CPIR': [0xED, 0xB1], 'INIR': [0xED, 0xB2], 'OTIR': [0xED, 0xB3],
            'LDDR': [0xED, 0xB8], 'CPDR': [0xED, 0xB9], 'INDR': [0xED, 0xBA], 'OTDR': [0xED, 0xBB],
        }
        if m in SIMPLE and len(ops) == 0:
            return list(SIMPLE[m])

        if m == 'IM':
            v = eval_expr(ops[0], self.symbols, pc, allow_undef)
            return {0: [0xED, 0x46], 1: [0xED, 0x56], 2: [0xED, 0x5E]}[v]

        if m == 'RST':
            v = eval_expr(ops[0], self.symbols, pc, allow_undef)
            if v not in (0x00, 0x08, 0x10, 0x18, 0x20, 0x28, 0x30, 0x38):
                raise AsmError(f"Invalid RST vector: {v}")
            return [0xC7 | v]

        if m == 'RET' and len(ops) == 1:
            cc = ops[0].upper()
            return [0xC0 | (COND[cc] << 3)]

        if m == 'PUSH':
            r = ops[0].upper()
            if r == 'IX': return [0xDD, 0xE5]
            if r == 'IY': return [0xFD, 0xE5]
            return [0xC5 | (REG16_QQ[r] << 4)]

        if m == 'POP':
            r = ops[0].upper()
            if r == 'IX': return [0xDD, 0xE1]
            if r == 'IY': return [0xFD, 0xE1]
            return [0xC1 | (REG16_QQ[r] << 4)]

        if m == 'EX':
            a, b = ops[0].upper(), ops[1].upper()
            if a == 'DE' and b == 'HL': return [0xEB]
            if a == 'AF' and b in ("AF'", 'AF'): return [0x08]
            if a == '(SP)' and b == 'HL': return [0xE3]
            if a == '(SP)' and b == 'IX': return [0xDD, 0xE3]
            if a == '(SP)' and b == 'IY': return [0xFD, 0xE3]
            raise AsmError(f"Unsupported EX {ops}")

        if m == 'DJNZ':
            target = eval_expr(ops[0], self.symbols, pc, allow_undef)
            rel = target - (pc + 2)
            if not allow_undef and not (-128 <= rel <= 127):
                raise AsmError(f"DJNZ out of range ({rel}) to {ops[0]}")
            return [0x10, rel & 0xFF]

        if m == 'JR':
            if len(ops) == 1:
                target = eval_expr(ops[0], self.symbols, pc, allow_undef)
                rel = target - (pc + 2)
                if not allow_undef and not (-128 <= rel <= 127):
                    raise AsmError(f"JR out of range ({rel}) to {ops[0]}")
                return [0x18, rel & 0xFF]
            cc = ops[0].upper()
            target = eval_expr(ops[1], self.symbols, pc, allow_undef)
            rel = target - (pc + 2)
            if not allow_undef and not (-128 <= rel <= 127):
                raise AsmError(f"JR {cc} out of range ({rel}) to {ops[1]}")
            return [0x20 | (COND_JR[cc] << 3), rel & 0xFF]

        if m == 'JP':
            if len(ops) == 1:
                u = ops[0].upper().replace(' ', '')
                if u == '(HL)': return [0xE9]
                if u == '(IX)': return [0xDD, 0xE9]
                if u == '(IY)': return [0xFD, 0xE9]
                addr = eval_expr(ops[0], self.symbols, pc, allow_undef)
                return [0xC3] + byte_lo_hi(addr)
            cc = ops[0].upper()
            addr = eval_expr(ops[1], self.symbols, pc, allow_undef)
            return [0xC2 | (COND[cc] << 3)] + byte_lo_hi(addr)

        if m == 'CALL':
            if len(ops) == 1:
                addr = eval_expr(ops[0], self.symbols, pc, allow_undef)
                return [0xCD] + byte_lo_hi(addr)
            cc = ops[0].upper()
            addr = eval_expr(ops[1], self.symbols, pc, allow_undef)
            return [0xC4 | (COND[cc] << 3)] + byte_lo_hi(addr)

        if m == 'OUT':
            a, b = ops[0].strip(), ops[1].strip()
            if a.upper().replace(' ', '') == '(C)' and b.upper() in REG8 and b.upper() != '(HL)':
                return [0xED, 0x41 | (REG8[b.upper()] << 3)]
            if is_mem(a) and b.upper() == 'A':
                port = eval_expr(a[1:-1], self.symbols, pc, allow_undef)
                return [0xD3, port & 0xFF]
            raise AsmError(f"Unsupported OUT {ops}")

        if m == 'IN':
            a, b = ops[0].strip(), ops[1].strip()
            if a.upper() in REG8 and a.upper() != '(HL)' and b.upper().replace(' ', '') == '(C)':
                return [0xED, 0x40 | (REG8[a.upper()] << 3)]
            if a.upper() == 'A' and is_mem(b):
                port = eval_expr(b[1:-1], self.symbols, pc, allow_undef)
                return [0xDB, port & 0xFF]
            raise AsmError(f"Unsupported IN {ops}")

        if m in ('INC', 'DEC'):
            op = ops[0].strip()
            u = op.upper().replace(' ', '')
            if u in REG16_DD:
                base = 0x03 if m == 'INC' else 0x0B
                return [base | (REG16_DD[u] << 4)]
            if u == 'IX': return [0xDD, 0x23 if m == 'INC' else 0x2B]
            if u == 'IY': return [0xFD, 0x23 if m == 'INC' else 0x2B]
            idx = parse_indexed(op, self.symbols, pc, allow_undef)
            if idx:
                return [idx[0], 0x34 if m == 'INC' else 0x35, idx[1]]
            if u in REG8:
                base = 0x04 if m == 'INC' else 0x05
                return [base | (REG8[u] << 3)]
            raise AsmError(f"Unsupported {m} {ops}")

        if m in ALU_OPS:
            # 16-bit ADD/ADC/SBC
            if len(ops) == 2:
                dst = ops[0].upper().replace(' ', '')
                src = ops[1].upper().replace(' ', '')
                if m == 'ADD' and dst == 'HL' and src in REG16_DD:
                    return [0x09 | (REG16_DD[src] << 4)]
                if m == 'ADD' and dst == 'IX' and src in REG16_IX:
                    return [0xDD, 0x09 | (REG16_IX[src] << 4)]
                if m == 'ADD' and dst == 'IY' and src in REG16_IY:
                    return [0xFD, 0x09 | (REG16_IY[src] << 4)]
                if m == 'ADC' and dst == 'HL' and src in REG16_DD:
                    return [0xED, 0x4A | (REG16_DD[src] << 4)]
                if m == 'SBC' and dst == 'HL' and src in REG16_DD:
                    return [0xED, 0x42 | (REG16_DD[src] << 4)]
                if dst != 'A':
                    raise AsmError(f"Unsupported {m} {ops}")
                operand = ops[1].strip()
            else:
                operand = ops[0].strip()

            code = ALU_OPS[m]
            u = operand.upper().replace(' ', '')
            idx = parse_indexed(operand, self.symbols, pc, allow_undef)
            if idx:
                return [idx[0], 0x86 | (code << 3), idx[1]]
            if u in REG8:
                return [0x80 | (code << 3) | REG8[u]]
            val = eval_expr(operand, self.symbols, pc, allow_undef)
            return [0xC6 | (code << 3), val & 0xFF]

        if m in ROT_OPS:
            op = ops[0].strip()
            u = op.upper().replace(' ', '')
            idx = parse_indexed(op, self.symbols, pc, allow_undef)
            if idx:
                return [idx[0], 0xCB, idx[1], (ROT_OPS[m] << 3) | 6]
            if u in REG8:
                return [0xCB, (ROT_OPS[m] << 3) | REG8[u]]
            raise AsmError(f"Unsupported {m} {ops}")

        if m in ('BIT', 'RES', 'SET'):
            b = eval_expr(ops[0], self.symbols, pc, allow_undef)
            if not (0 <= b <= 7):
                raise AsmError(f"Bit index out of range: {b}")
            base = {'BIT': 0x40, 'RES': 0x80, 'SET': 0xC0}[m]
            op = ops[1].strip()
            u = op.upper().replace(' ', '')
            idx = parse_indexed(op, self.symbols, pc, allow_undef)
            if idx:
                return [idx[0], 0xCB, idx[1], base | (b << 3) | 6]
            if u in REG8:
                return [0xCB, base | (b << 3) | REG8[u]]
            raise AsmError(f"Unsupported {m} {ops}")

        if m == 'LD':
            dst_raw, src_raw = ops[0].strip(), ops[1].strip()
            dst = dst_raw.upper().replace(' ', '')
            src = src_raw.upper().replace(' ', '')

            # LD SP, HL / IX / IY
            if dst == 'SP' and src == 'HL': return [0xF9]
            if dst == 'SP' and src == 'IX': return [0xDD, 0xF9]
            if dst == 'SP' and src == 'IY': return [0xFD, 0xF9]

            # LD A, (BC)/(DE) and reverse
            if dst == 'A' and src == '(BC)': return [0x0A]
            if dst == 'A' and src == '(DE)': return [0x1A]
            if dst == '(BC)' and src == 'A': return [0x02]
            if dst == '(DE)' and src == 'A': return [0x12]

            # Indexed loads
            idx_d = parse_indexed(dst_raw, self.symbols, pc, allow_undef)
            idx_s = parse_indexed(src_raw, self.symbols, pc, allow_undef)
            if idx_d:
                if src in REG8 and src != '(HL)':
                    return [idx_d[0], 0x70 | REG8[src], idx_d[1]]
                val = eval_expr(src_raw, self.symbols, pc, allow_undef)
                return [idx_d[0], 0x36, idx_d[1], val & 0xFF]
            if idx_s:
                if dst in REG8 and dst != '(HL)':
                    return [idx_s[0], 0x46 | (REG8[dst] << 3), idx_s[1]]
                raise AsmError(f"Unsupported LD {ops}")

            # 8-bit reg/mem loads
            if dst in REG8 and src in REG8:
                if dst == '(HL)' and src == '(HL)':
                    raise AsmError("Invalid LD (HL), (HL)")
                return [0x40 | (REG8[dst] << 3) | REG8[src]]

            # LD A, (nn) / LD (nn), A
            if dst == 'A' and is_mem(src_raw) and src not in ('(HL)', '(BC)', '(DE)'):
                addr = eval_expr(src_raw[1:-1], self.symbols, pc, allow_undef)
                return [0x3A] + byte_lo_hi(addr)
            if is_mem(dst_raw) and dst not in ('(HL)', '(BC)', '(DE)') and src == 'A':
                addr = eval_expr(dst_raw[1:-1], self.symbols, pc, allow_undef)
                return [0x32] + byte_lo_hi(addr)

            # LD HL/IX/IY/dd, (nn) and reverse
            if dst == 'HL' and is_mem(src_raw):
                addr = eval_expr(src_raw[1:-1], self.symbols, pc, allow_undef)
                return [0x2A] + byte_lo_hi(addr)
            if is_mem(dst_raw) and src == 'HL':
                addr = eval_expr(dst_raw[1:-1], self.symbols, pc, allow_undef)
                return [0x22] + byte_lo_hi(addr)
            if dst == 'IX' and is_mem(src_raw):
                addr = eval_expr(src_raw[1:-1], self.symbols, pc, allow_undef)
                return [0xDD, 0x2A] + byte_lo_hi(addr)
            if is_mem(dst_raw) and src == 'IX':
                addr = eval_expr(dst_raw[1:-1], self.symbols, pc, allow_undef)
                return [0xDD, 0x22] + byte_lo_hi(addr)
            if dst == 'IY' and is_mem(src_raw):
                addr = eval_expr(src_raw[1:-1], self.symbols, pc, allow_undef)
                return [0xFD, 0x2A] + byte_lo_hi(addr)
            if is_mem(dst_raw) and src == 'IY':
                addr = eval_expr(dst_raw[1:-1], self.symbols, pc, allow_undef)
                return [0xFD, 0x22] + byte_lo_hi(addr)
            if dst in REG16_DD and is_mem(src_raw):
                addr = eval_expr(src_raw[1:-1], self.symbols, pc, allow_undef)
                return [0xED, 0x4B | (REG16_DD[dst] << 4)] + byte_lo_hi(addr)
            if is_mem(dst_raw) and src in REG16_DD:
                addr = eval_expr(dst_raw[1:-1], self.symbols, pc, allow_undef)
                return [0xED, 0x43 | (REG16_DD[src] << 4)] + byte_lo_hi(addr)

            # LD dd/IX/IY, nn
            if dst in REG16_DD:
                val = eval_expr(src_raw, self.symbols, pc, allow_undef)
                return [0x01 | (REG16_DD[dst] << 4)] + byte_lo_hi(val)
            if dst == 'IX':
                val = eval_expr(src_raw, self.symbols, pc, allow_undef)
                return [0xDD, 0x21] + byte_lo_hi(val)
            if dst == 'IY':
                val = eval_expr(src_raw, self.symbols, pc, allow_undef)
                return [0xFD, 0x21] + byte_lo_hi(val)

            # LD r/(HL), n
            if dst in REG8:
                val = eval_expr(src_raw, self.symbols, pc, allow_undef)
                return [0x06 | (REG8[dst] << 3), val & 0xFF]

            raise AsmError(f"Unsupported LD {ops}")

        raise AsmError(f"Unknown instruction: {mnem} {ops}")

    def assemble(self, source: str, org_default: int = 0x4000):
        raw_lines = source.splitlines()
        self.symbols = {}
        origin = org_default

        for pass_num in (1, 2):
            pc = org_default
            output = bytearray()
            base_pc = None

            for lineno, raw in enumerate(raw_lines, 1):
                line = strip_comment(raw)
                if not line:
                    continue

                # Handle EQU: NAME EQU expr
                m_equ = re.match(r'^([A-Za-z_][A-Za-z0-9_]*)\s+EQU\s+(.+)$', line, re.IGNORECASE)
                if m_equ:
                    name = m_equ.group(1)
                    val = eval_expr(m_equ.group(2), self.symbols, pc, allow_undef=(pass_num == 1))
                    self.symbols[name] = val
                    continue

                # Handle label:
                while True:
                    m_lbl = re.match(r'^([A-Za-z_][A-Za-z0-9_]*):(.*)$', line)
                    if m_lbl:
                        lbl = m_lbl.group(1)
                        if pass_num == 1:
                            if lbl in self.symbols:
                                raise AsmError(f"Line {lineno}: Duplicate label '{lbl}'")
                            self.symbols[lbl] = pc
                        line = m_lbl.group(2).strip()
                        if not line:
                            break
                    else:
                        break
                if not line:
                    continue

                # Split mnemonic and operands
                parts = line.split(None, 1)
                mnem = parts[0].upper()
                rest = parts[1].strip() if len(parts) > 1 else ""
                ops = split_operands(rest) if rest else []

                try:
                    if mnem == 'ORG':
                        new_pc = eval_expr(ops[0], self.symbols, pc, allow_undef=(pass_num == 1))
                        if base_pc is None:
                            base_pc = new_pc
                            origin = new_pc
                        elif new_pc > pc:
                            if pass_num == 2:
                                output.extend(b'\x00' * (new_pc - pc))
                        elif new_pc < pc:
                            raise AsmError(f"ORG 0x{new_pc:04X} moves backward from 0x{pc:04X}")
                        pc = new_pc
                    elif mnem == 'DB':
                        if base_pc is None:
                            base_pc = pc
                        for op in ops:
                            if len(op) >= 2 and op[0] == '"' and op[-1] == '"':
                                b = op[1:-1].encode('ascii')
                                if pass_num == 2:
                                    output.extend(b)
                                pc += len(b)
                            else:
                                v = eval_expr(op, self.symbols, pc, allow_undef=(pass_num == 1))
                                if pass_num == 2:
                                    output.append(v & 0xFF)
                                pc += 1
                    elif mnem == 'DW':
                        if base_pc is None:
                            base_pc = pc
                        for op in ops:
                            v = eval_expr(op, self.symbols, pc, allow_undef=(pass_num == 1))
                            if pass_num == 2:
                                output.extend(byte_lo_hi(v))
                            pc += 2
                    elif mnem == 'DS':
                        if base_pc is None:
                            base_pc = pc
                        cnt = eval_expr(ops[0], self.symbols, pc, allow_undef=(pass_num == 1))
                        fill = eval_expr(ops[1], self.symbols, pc, allow_undef=(pass_num == 1)) if len(ops) > 1 else 0
                        if pass_num == 2:
                            output.extend(bytes([fill & 0xFF]) * cnt)
                        pc += cnt
                    elif mnem == 'INCBIN':
                        if base_pc is None:
                            base_pc = pc
                        fname = ops[0].strip().strip('"').strip("'")
                        fpath = os.path.join(self.base_dir, fname)
                        with open(fpath, 'rb') as f:
                            data = f.read()
                        if pass_num == 2:
                            output.extend(data)
                        pc += len(data)
                    else:
                        if base_pc is None:
                            base_pc = pc
                        code = self.assemble_instruction(mnem, ops, pc, pass_num)
                        if pass_num == 2:
                            output.extend(code)
                        pc += len(code)
                except AsmError as e:
                    raise AsmError(f"Line {lineno} ({raw.strip()}): {e}")
                except KeyError as e:
                    raise AsmError(f"Line {lineno} ({raw.strip()}): Unknown operand/key {e}")

        return bytes(output), origin, self.symbols


if __name__ == '__main__':
    print("z80asm.py module loaded successfully.")
