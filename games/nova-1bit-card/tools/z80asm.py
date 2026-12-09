#!/usr/bin/env python3
"""
Clean, self-contained 2-pass Z80 Assembler for MSX1 ROM development.
Supports standard Z80 syntax: ORG, EQU, DB, DW, DS, INCBIN, INCLUDE, ALIGN,
labels, local labels (.loop), expressions (+, -, *, /, &, |, <<, >>, $).
"""
import os
import re
import sys

R8 = {"B":0, "C":1, "D":2, "E":3, "H":4, "L":5, "(HL)":6, "A":7}
R16_DD = {"BC":0, "DE":1, "HL":2, "SP":3}
R16_QQ = {"BC":0, "DE":1, "HL":2, "AF":3}
CC = {"NZ":0, "Z":1, "NC":2, "C":3, "PO":4, "PE":5, "P":6, "M":7}
ALU = {"ADD":0, "ADC":1, "SUB":2, "SBC":3, "AND":4, "XOR":5, "OR":6, "CP":7}
ROT = {"RLC":0, "RRC":1, "RL":2, "RR":3, "SLA":4, "SRA":5, "SLL":6, "SRL":7}

class AsmError(Exception):
    pass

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
                args.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
    if cur:
        args.append("".join(cur).strip())
    return args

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

class Z80Assembler:
    def __init__(self, base_dir):
        self.base_dir = base_dir
        self.symbols = {}
        self.pc = 0
        self.origin = None
        self.output = bytearray()
        self.pass_num = 1
        self.last_global = ""

    def resolve_local(self, name):
        if name.startswith("."):
            return self.last_global + name
        return name

    def eval_expr(self, expr):
        expr = expr.strip()
        if not expr:
            raise AsmError("Empty expression")
        # Replace char literals 'A'
        def repl_char(m):
            return str(ord(m.group(1)))
        expr = re.sub(r"'(.)'", repl_char, expr)
        # Replace hex $XXXX and 0xXXXX and binary %XXXX
        expr = re.sub(r"\$([0-9A-Fa-f]+)", lambda m: str(int(m.group(1), 16)), expr)
        expr = re.sub(r"%([01]+)", lambda m: str(int(m.group(1), 2)), expr)
        # Replace standalone $ with current PC
        expr = re.sub(r"(?<![A-Za-z0-9_])\$(?![0-9A-Fa-f])", str(self.pc), expr)
        # Replace symbols
        def repl_sym(m):
            tok = m.group(0)
            if tok.startswith("0x") or tok.startswith("0X"):
                return tok
            if tok[0].isdigit():
                if tok.endswith(('h','H')):
                    return str(int(tok[:-1], 16))
                return tok
            full = self.resolve_local(tok)
            if full in self.symbols:
                return str(self.symbols[full])
            if self.pass_num == 1:
                return "0"
            raise AsmError(f"Undefined symbol: {tok} (resolved: {full})")
        expr2 = re.sub(r"\.?[A-Za-z_][A-Za-z0-9_]*|0[xX][0-9A-Fa-f]+|[0-9][0-9A-Fa-f]*[hH]?", repl_sym, expr)
        try:
            val = eval(expr2, {"__builtins__": None}, {})
        except Exception as e:
            if self.pass_num == 1:
                return 0
            raise AsmError(f"Bad expression '{expr}' -> '{expr2}': {e}")
        return int(val)

    def emit(self, bs):
        if self.pass_num == 2:
            if self.origin is None:
                self.origin = self.pc
            offset = self.pc - self.origin
            if offset < 0:
                raise AsmError(f"PC {hex(self.pc)} below origin {hex(self.origin)}")
            if offset > len(self.output):
                self.output.extend(b"\x00" * (offset - len(self.output)))
            if offset == len(self.output):
                self.output.extend(bs)
            else:
                for i, b in enumerate(bs):
                    if offset + i < len(self.output):
                        self.output[offset + i] = b
                    else:
                        self.output.append(b)
        self.pc += len(bs)

    def parse_idx(self, op):
        """Parse (IX+d) / (IY-d) / (IX) -> (prefix, disp) or None."""
        m = re.match(r"^\(\s*(IX|IY)\s*(?:([+-].*))?\)$", op, re.I)
        if not m:
            return None
        prefix = 0xDD if m.group(1).upper() == "IX" else 0xFD
        disp = self.eval_expr(m.group(2)) if m.group(2) else 0
        if self.pass_num == 2 and not (-128 <= disp <= 127):
            raise AsmError(f"Index displacement out of range: {disp}")
        return (prefix, disp & 0xFF)

    def is_mem(self, op):
        return op.startswith("(") and op.endswith(")")

    def assemble_inst(self, mnem, args):
        m = mnem.upper()
        a0 = args[0] if len(args) > 0 else ""
        a1 = args[1] if len(args) > 1 else ""
        u0 = a0.upper()
        u1 = a1.upper()

        # Simple 0-operand instructions
        SIMPLE = {
            "NOP":[0x00], "RLCA":[0x07], "EX AF,AF'":[0x08], "RRCA":[0x0F],
            "RLA":[0x17], "RRA":[0x1F], "DAA":[0x27], "CPL":[0x2F],
            "SCF":[0x37], "CCF":[0x3F], "HALT":[0x76], "RET":[0xC9],
            "EXX":[0xD9], "DI":[0xF3], "EI":[0xFB],
            "NEG":[0xED,0x44], "RETN":[0xED,0x45], "RETI":[0xED,0x4D],
            "LDI":[0xED,0xA0], "CPI":[0xED,0xA1], "INI":[0xED,0xA2], "OUTI":[0xED,0xA3],
            "LDD":[0xED,0xA8], "CPD":[0xED,0xA9], "IND":[0xED,0xAA], "OUTD":[0xED,0xAB],
            "LDIR":[0xED,0xB0], "CPIR":[0xED,0xB1], "INIR":[0xED,0xB2], "OTIR":[0xED,0xB3],
            "LDDR":[0xED,0xB8], "CPDR":[0xED,0xB9], "INDR":[0xED,0xBA], "OTDR":[0xED,0xBB],
        }
        if m in SIMPLE and not args:
            self.emit(SIMPLE[m]); return

        # IM 0/1/2
        if m == "IM":
            v = self.eval_expr(a0)
            self.emit([0xED, {0:0x46, 1:0x56, 2:0x5E}[v]]); return

        # RST
        if m == "RST":
            v = self.eval_expr(a0)
            self.emit([0xC7 | (v & 0x38)]); return

        # EX
        if m == "EX":
            if u0 == "DE" and u1 == "HL": self.emit([0xEB]); return
            if u0 == "AF" and u1 == "AF'": self.emit([0x08]); return
            if u0 == "(SP)" and u1 == "HL": self.emit([0xE3]); return
            if u0 == "(SP)" and u1 == "IX": self.emit([0xDD, 0xE3]); return
            if u0 == "(SP)" and u1 == "IY": self.emit([0xFD, 0xE3]); return

        # PUSH / POP
        if m in ("PUSH", "POP"):
            base = 0xC5 if m == "PUSH" else 0xC1
            if u0 in R16_QQ:
                self.emit([base | (R16_QQ[u0] << 4)]); return
            if u0 == "IX": self.emit([0xDD, base | 0x20]); return
            if u0 == "IY": self.emit([0xFD, base | 0x20]); return

        # RET cc
        if m == "RET" and u0 in CC:
            self.emit([0xC0 | (CC[u0] << 3)]); return

        # JP
        if m == "JP":
            if len(args) == 1:
                if u0 == "(HL)": self.emit([0xE9]); return
                if u0 == "(IX)": self.emit([0xDD, 0xE9]); return
                if u0 == "(IY)": self.emit([0xFD, 0xE9]); return
                v = self.eval_expr(a0)
                self.emit([0xC3, v & 0xFF, (v >> 8) & 0xFF]); return
            elif u0 in CC:
                v = self.eval_expr(a1)
                self.emit([0xC2 | (CC[u0] << 3), v & 0xFF, (v >> 8) & 0xFF]); return

        # JR / DJNZ
        if m in ("JR", "DJNZ"):
            if m == "DJNZ":
                op = 0x10; target = self.eval_expr(a0)
            elif len(args) == 1:
                op = 0x18; target = self.eval_expr(a0)
            else:
                op = {"NZ":0x20, "Z":0x28, "NC":0x30, "C":0x38}[u0]
                target = self.eval_expr(a1)
            rel = target - (self.pc + 2)
            if self.pass_num == 2 and not (-128 <= rel <= 127):
                raise AsmError(f"{m} target out of range ({rel}) at {hex(self.pc)}")
            self.emit([op, rel & 0xFF]); return

        # CALL
        if m == "CALL":
            if len(args) == 1:
                v = self.eval_expr(a0)
                self.emit([0xCD, v & 0xFF, (v >> 8) & 0xFF]); return
            elif u0 in CC:
                v = self.eval_expr(a1)
                self.emit([0xC4 | (CC[u0] << 3), v & 0xFF, (v >> 8) & 0xFF]); return

        # IN / OUT
        if m == "OUT":
            if u0 == "(C)" and u1 in R8 and u1 != "(HL)":
                self.emit([0xED, 0x41 | (R8[u1] << 3)]); return
            if self.is_mem(a0) and u1 == "A":
                v = self.eval_expr(a0[1:-1])
                self.emit([0xD3, v & 0xFF]); return
        if m == "IN":
            if u0 in R8 and u0 != "(HL)" and u1 == "(C)":
                self.emit([0xED, 0x40 | (R8[u0] << 3)]); return
            if u0 == "A" and self.is_mem(a1):
                v = self.eval_expr(a1[1:-1])
                self.emit([0xDB, v & 0xFF]); return

        # INC / DEC
        if m in ("INC", "DEC"):
            if u0 in R16_DD:
                op = (0x03 if m == "INC" else 0x0B) | (R16_DD[u0] << 4)
                self.emit([op]); return
            if u0 in ("IX", "IY"):
                self.emit([0xDD if u0 == "IX" else 0xFD, 0x23 if m == "INC" else 0x2B]); return
            if u0 in R8:
                op = (0x04 if m == "INC" else 0x05) | (R8[u0] << 3)
                self.emit([op]); return
            idx = self.parse_idx(a0)
            if idx:
                self.emit([idx[0], 0x34 if m == "INC" else 0x35, idx[1]]); return

        # ALU (ADD/ADC/SUB/SBC/AND/XOR/OR/CP)
        if m in ALU:
            # 16-bit ADD/ADC/SBC
            if m == "ADD" and len(args) == 2 and u0 in ("HL", "IX", "IY"):
                if u0 == "HL" and u1 in R16_DD:
                    self.emit([0x09 | (R16_DD[u1] << 4)]); return
                if u0 in ("IX", "IY"):
                    pref = 0xDD if u0 == "IX" else 0xFD
                    r16 = {"BC":0, "DE":1, u0:2, "SP":3}[u1]
                    self.emit([pref, 0x09 | (r16 << 4)]); return
            if m in ("ADC", "SBC") and len(args) == 2 and u0 == "HL" and u1 in R16_DD:
                base = 0x4A if m == "ADC" else 0x42
                self.emit([0xED, base | (R16_DD[u1] << 4)]); return
            # 8-bit ALU
            op_s = a1 if (len(args) == 2 and u0 == "A") else a0
            u_s = op_s.upper()
            alu_code = ALU[m]
            if u_s in R8:
                self.emit([0x80 | (alu_code << 3) | R8[u_s]]); return
            idx = self.parse_idx(op_s)
            if idx:
                self.emit([idx[0], 0x86 | (alu_code << 3), idx[1]]); return
            v = self.eval_expr(op_s)
            self.emit([0xC6 | (alu_code << 3), v & 0xFF]); return

        # ROT / SHIFT
        if m in ROT:
            if u0 in R8:
                self.emit([0xCB, (ROT[m] << 3) | R8[u0]]); return
            idx = self.parse_idx(a0)
            if idx:
                self.emit([idx[0], 0xCB, idx[1], (ROT[m] << 3) | 6]); return

        # BIT / RES / SET
        if m in ("BIT", "RES", "SET"):
            b = self.eval_expr(a0) & 7
            base = {"BIT":0x40, "RES":0x80, "SET":0xC0}[m]
            if u1 in R8:
                self.emit([0xCB, base | (b << 3) | R8[u1]]); return
            idx = self.parse_idx(a1)
            if idx:
                self.emit([idx[0], 0xCB, idx[1], base | (b << 3) | 6]); return

        # LD
        if m == "LD":
            # Special I/R/SP
            if u0 == "SP" and u1 == "HL": self.emit([0xF9]); return
            if u0 == "SP" and u1 == "IX": self.emit([0xDD, 0xF9]); return
            if u0 == "SP" and u1 == "IY": self.emit([0xFD, 0xF9]); return
            if u0 == "I" and u1 == "A": self.emit([0xED, 0x47]); return
            if u0 == "R" and u1 == "A": self.emit([0xED, 0x4F]); return
            if u0 == "A" and u1 == "I": self.emit([0xED, 0x57]); return
            if u0 == "A" and u1 == "R": self.emit([0xED, 0x5F]); return
            # 8-bit r, r'
            if u0 in R8 and u1 in R8 and not (u0 == "(HL)" and u1 == "(HL)"):
                self.emit([0x40 | (R8[u0] << 3) | R8[u1]]); return
            # LD r, (IX+d) / LD (IX+d), r / LD (IX+d), n
            idx0 = self.parse_idx(a0)
            idx1 = self.parse_idx(a1)
            if u0 in R8 and u0 != "(HL)" and idx1:
                self.emit([idx1[0], 0x46 | (R8[u0] << 3), idx1[1]]); return
            if idx0 and u1 in R8 and u1 != "(HL)":
                self.emit([idx0[0], 0x70 | R8[u1], idx0[1]]); return
            if idx0:
                v = self.eval_expr(a1)
                self.emit([idx0[0], 0x36, idx0[1], v & 0xFF]); return
            # LD A, (BC)/(DE)/(nn) and reverse
            if u0 == "A" and u1 == "(BC)": self.emit([0x0A]); return
            if u0 == "A" and u1 == "(DE)": self.emit([0x1A]); return
            if u0 == "(BC)" and u1 == "A": self.emit([0x02]); return
            if u0 == "(DE)" and u1 == "A": self.emit([0x12]); return
            if u0 == "A" and self.is_mem(a1):
                v = self.eval_expr(a1[1:-1])
                self.emit([0x3A, v & 0xFF, (v >> 8) & 0xFF]); return
            if self.is_mem(a0) and u1 == "A":
                v = self.eval_expr(a0[1:-1])
                self.emit([0x32, v & 0xFF, (v >> 8) & 0xFF]); return
            # 8-bit LD r, n
            if u0 in R8:
                v = self.eval_expr(a1)
                self.emit([0x06 | (R8[u0] << 3), v & 0xFF]); return
            # 16-bit LD dd, (nn) / LD (nn), dd
            if u0 == "HL" and self.is_mem(a1):
                v = self.eval_expr(a1[1:-1])
                self.emit([0x2A, v & 0xFF, (v >> 8) & 0xFF]); return
            if self.is_mem(a0) and u1 == "HL":
                v = self.eval_expr(a0[1:-1])
                self.emit([0x22, v & 0xFF, (v >> 8) & 0xFF]); return
            if u0 in ("IX", "IY") and self.is_mem(a1):
                v = self.eval_expr(a1[1:-1])
                self.emit([0xDD if u0=="IX" else 0xFD, 0x2A, v & 0xFF, (v >> 8) & 0xFF]); return
            if self.is_mem(a0) and u1 in ("IX", "IY"):
                v = self.eval_expr(a0[1:-1])
                self.emit([0xDD if u1=="IX" else 0xFD, 0x22, v & 0xFF, (v >> 8) & 0xFF]); return
            if u0 in R16_DD and self.is_mem(a1):
                v = self.eval_expr(a1[1:-1])
                self.emit([0xED, 0x4B | (R16_DD[u0] << 4), v & 0xFF, (v >> 8) & 0xFF]); return
            if self.is_mem(a0) and u1 in R16_DD:
                v = self.eval_expr(a0[1:-1])
                self.emit([0xED, 0x43 | (R16_DD[u1] << 4), v & 0xFF, (v >> 8) & 0xFF]); return
            # 16-bit LD dd, nn
            if u0 in R16_DD:
                v = self.eval_expr(a1)
                self.emit([0x01 | (R16_DD[u0] << 4), v & 0xFF, (v >> 8) & 0xFF]); return
            if u0 in ("IX", "IY"):
                v = self.eval_expr(a1)
                self.emit([0xDD if u0=="IX" else 0xFD, 0x21, v & 0xFF, (v >> 8) & 0xFF]); return

        raise AsmError(f"Unsupported instruction: {mnem} {', '.join(args)}")

    def load_lines(self, filepath):
        lines = []
        with open(filepath, "r", encoding="utf-8") as f:
            for lineno, raw in enumerate(f, 1):
                s = strip_comment(raw).strip()
                if not s:
                    continue
                m = re.match(r'^INCLUDE\s+"([^"]+)"$', s, re.I)
                if m:
                    inc_path = os.path.join(os.path.dirname(filepath), m.group(1))
                    lines.extend(self.load_lines(inc_path))
                else:
                    lines.append((filepath, lineno, s))
        return lines

    def assemble(self, filepath):
        lines = self.load_lines(filepath)
        for p in (1, 2):
            self.pass_num = p
            self.pc = 0
            self.origin = None
            self.last_global = ""
            if p == 2:
                self.output = bytearray()
            for fname, lineno, line in lines:
                try:
                    self.process_line(line)
                except Exception as e:
                    raise AsmError(f"{fname}:{lineno}: {e}\n  >> {line}")
        return bytes(self.output)

    def process_line(self, line):
        # EQU syntax: NAME EQU expr
        m_equ = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s+EQU\s+(.+)$", line, re.I)
        if m_equ:
            self.symbols[m_equ.group(1)] = self.eval_expr(m_equ.group(2))
            return

        # Label prefix: label: ...
        while True:
            m_lbl = re.match(r"^(\.?[A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
            if not m_lbl:
                break
            lbl = m_lbl.group(1)
            if not lbl.startswith("."):
                self.last_global = lbl
            full = self.resolve_local(lbl)
            self.symbols[full] = self.pc
            line = m_lbl.group(2).strip()
            if not line:
                return

        parts = line.split(None, 1)
        mnem = parts[0].upper()
        rest = parts[1].strip() if len(parts) > 1 else ""

        if mnem == "ORG":
            self.pc = self.eval_expr(rest)
            if self.origin is None:
                self.origin = self.pc
            return
        if mnem == "ALIGN":
            align = self.eval_expr(rest)
            rem = self.pc % align
            if rem:
                self.emit(b"\x00" * (align - rem))
            return
        if mnem == "DS":
            args = split_args(rest)
            cnt = self.eval_expr(args[0])
            fill = self.eval_expr(args[1]) & 0xFF if len(args) > 1 else 0
            self.emit(bytes([fill]) * cnt)
            return
        if mnem in ("DB", "DEFB"):
            out = bytearray()
            for a in split_args(rest):
                if len(a) >= 2 and a[0] == '"' and a[-1] == '"':
                    out.extend(a[1:-1].encode("ascii"))
                else:
                    out.append(self.eval_expr(a) & 0xFF)
            self.emit(out)
            return
        if mnem in ("DW", "DEFW"):
            out = bytearray()
            for a in split_args(rest):
                v = self.eval_expr(a) & 0xFFFF
                out.append(v & 0xFF)
                out.append((v >> 8) & 0xFF)
            self.emit(out)
            return
        if mnem == "INCBIN":
            path = rest.strip('"')
            full_path = os.path.join(self.base_dir, path)
            with open(full_path, "rb") as f:
                self.emit(f.read())
            return

        args = split_args(rest) if rest else []
        self.assemble_inst(mnem, args)

def main():
    if len(sys.argv) < 3:
        print("Usage: z80asm.py <input.asm> <output.rom> [pad_size]")
        sys.exit(1)
    src = os.path.abspath(sys.argv[1])
    dst = os.path.abspath(sys.argv[2])
    pad = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    asm = Z80Assembler(os.path.dirname(os.path.dirname(src)))
    data = asm.assemble(src)
    if pad and len(data) < pad:
        data = data + b"\x00" * (pad - len(data))
    elif pad and len(data) > pad:
        raise AsmError(f"Output size {len(data)} exceeds pad size {pad}")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "wb") as f:
        f.write(data)
    sym_path = os.path.splitext(dst)[0] + ".sym"
    with open(sym_path, "w", encoding="utf-8") as f:
        for k, v in sorted(asm.symbols.items(), key=lambda kv: kv[1]):
            f.write(f"{v:04X} {k}\n")
    print(f"Assembled {src} -> {dst} ({len(data)} bytes, {len(asm.symbols)} symbols)")

if __name__ == "__main__":
    main()
