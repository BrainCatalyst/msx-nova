#!/usr/bin/env python3
"""
Minimal, rock-solid two-pass Z80 assembler in pure Python 3 (zero dependencies).
Supports all standard Z80 instructions needed for MSX1 ROM development,
including EQU, ORG, DB, DW, DS, INCLUDE, local labels, and expressions.
"""

import os
import re
import sys

REG8 = {"B": 0, "C": 1, "D": 2, "E": 3, "H": 4, "L": 5, "(HL)": 6, "A": 7}
REG16_RP = {"BC": 0, "DE": 1, "HL": 2, "SP": 3}
REG16_RP2 = {"BC": 0, "DE": 1, "HL": 2, "AF": 3}
COND = {"NZ": 0, "Z": 1, "NC": 2, "C": 3, "PO": 4, "PE": 5, "P": 6, "M": 7}
ALU_OPS = {"ADD": 0, "ADC": 1, "SUB": 2, "SBC": 3, "AND": 4, "XOR": 5, "OR": 6, "CP": 7}
ROT_OPS = {"RLC": 0, "RRC": 1, "RL": 2, "RR": 3, "SLA": 4, "SRA": 5, "SLL": 6, "SRL": 7}
BIT_OPS = {"BIT": 1, "RES": 2, "SET": 3}


class AsmError(Exception):
    pass


def strip_comment(line):
    in_str = False
    quote = None
    out = []
    for ch in line:
        if in_str:
            out.append(ch)
            if ch == quote:
                in_str = False
        else:
            if ch in ('"', "'"):
                in_str = True
                quote = ch
                out.append(ch)
            elif ch == ';':
                break
            else:
                out.append(ch)
    return "".join(out).strip()


def split_args(s):
    args = []
    cur = []
    in_str = False
    quote = None
    depth = 0
    for ch in s:
        if in_str:
            cur.append(ch)
            if ch == quote:
                in_str = False
        else:
            if ch in ('"', "'"):
                in_str = True
                quote = ch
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
    if cur or args:
        tail = "".join(cur).strip()
        if tail or args:
            args.append(tail)
    return args


class Z80Assembler:
    def __init__(self):
        self.symbols = {}
        self.pc = 0
        self.pass_num = 1
        self.out = bytearray()
        self.origin = None

    def eval_expr(self, expr):
        expr = expr.strip()
        if not expr:
            raise AsmError("Empty expression")

        # Handle character literals like 'A'
        def repl_char(m):
            return str(ord(m.group(1)))

        e = re.sub(r"'(.)'", repl_char, expr)
        # Convert $XXXX hex to 0xXXXX
        e = re.sub(r"\$([0-9A-Fa-f]+)", r"0x\1", e)
        # Convert XXXXh hex to 0xXXXX
        e = re.sub(r"\b([0-9][0-9A-Fa-f]*)[Hh]\b", r"0x\1", e)
        # Convert %0101 binary to 0b0101
        e = re.sub(r"%([01]+)", r"0b\1", e)
        # Replace standalone $ with current PC
        e = re.sub(r"\$", str(self.pc), e)

        # Replace symbols (skip hex/bin prefixes like 0x1234 / 0b0101)
        tokens = re.findall(r"\b[A-Za-z_][A-Za-z0-9_\.]*\b", e)
        env = {}
        for tok in tokens:
            if tok in ("and", "or", "not"):
                continue
            if tok in self.symbols:
                env[tok] = self.symbols[tok]
            elif self.pass_num == 1:
                env[tok] = 0
            else:
                raise AsmError(f"Undefined symbol: {tok} in '{expr}'")

        # Replace dots in local labels if any
        try:
            val = eval(e, {"__builtins__": {}}, env)
        except Exception as ex:
            if self.pass_num == 1:
                return 0
            raise AsmError(f"Bad expression '{expr}': {ex}")
        return int(val)

    def emit(self, *bs):
        for b in bs:
            self.out.append(b & 0xFF)
            self.pc += 1

    def emit16(self, val):
        self.emit(val & 0xFF, (val >> 8) & 0xFF)

    def parse_idx(self, arg):
        """Parse (IX+d) or (IY+d) or (IX-d) or (IX). Returns (prefix, disp) or None."""
        u = arg.replace(" ", "").upper()
        m = re.match(r"^\((IX|IY)([+-].+)?\)$", u)
        if not m:
            return None
        prefix = 0xDD if m.group(1) == "IX" else 0xFD
        if m.group(2):
            # Evaluate original expression preserving case for symbols
            m_orig = re.match(r"^\s*\(\s*(?:IX|IY|ix|iy)\s*([+-].+)\)\s*$", arg)
            disp = self.eval_expr(m_orig.group(1))
        else:
            disp = 0
        return (prefix, disp & 0xFF)

    def is_indirect(self, arg):
        s = arg.strip()
        if not (s.startswith("(") and s.endswith(")")):
            return False
        depth = 0
        for i, ch in enumerate(s):
            if ch == '(':
                depth += 1
            elif ch == ')':
                depth -= 1
                if depth == 0 and i != len(s) - 1:
                    return False
        return depth == 0

    def load_lines(self, path):
        lines = []
        base_dir = os.path.dirname(os.path.abspath(path))
        with open(path, "r", encoding="utf-8") as f:
            for lineno, raw in enumerate(f, 1):
                clean = strip_comment(raw)
                m = re.match(r'^INCLUDE\s+"([^"]+)"$', clean, re.IGNORECASE)
                if m:
                    inc_path = os.path.join(base_dir, m.group(1))
                    lines.extend(self.load_lines(inc_path))
                else:
                    lines.append((path, lineno, clean))
        return lines

    def assemble_file(self, path):
        lines = self.load_lines(path)
        for p in (1, 2):
            self.pass_num = p
            self.pc = 0
            self.out = bytearray()
            self.origin = None
            for fpath, lineno, line in lines:
                if not line:
                    continue
                try:
                    self.assemble_line(line)
                except AsmError as e:
                    raise AsmError(f"{fpath}:{lineno}: {e}  [line: {line}]")
        return bytes(self.out), self.symbols

    def assemble_line(self, line):
        # Check EQU: NAME EQU expr
        m_equ = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s+EQU\s+(.+)$", line, re.IGNORECASE)
        if m_equ:
            name = m_equ.group(1)
            val = self.eval_expr(m_equ.group(2))
            self.symbols[name] = val
            return

        # Check label:
        m_lbl = re.match(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$", line)
        if m_lbl:
            lbl = m_lbl.group(1)
            if self.pass_num == 1 and lbl in self.symbols:
                raise AsmError(f"Duplicate label: {lbl}")
            self.symbols[lbl] = self.pc
            line = m_lbl.group(2).strip()
            if not line:
                return

        parts = line.split(None, 1)
        op = parts[0].upper()
        arg_str = parts[1].strip() if len(parts) > 1 else ""
        args = split_args(arg_str) if arg_str else []

        # Directives
        if op == "ORG":
            addr = self.eval_expr(args[0])
            if self.origin is None:
                self.origin = addr
                self.pc = addr
            else:
                if addr < self.pc:
                    raise AsmError(f"ORG 0x{addr:04X} < current PC 0x{self.pc:04X}")
                pad = addr - self.pc
                self.out.extend(b"\x00" * pad)
                self.pc = addr
            return

        if op in ("DB", "DEFB"):
            for a in args:
                if (a.startswith('"') and a.endswith('"')) or (a.startswith("'") and a.endswith("'") and len(a) > 3):
                    s = a[1:-1]
                    for ch in s:
                        self.emit(ord(ch))
                else:
                    self.emit(self.eval_expr(a))
            return

        if op in ("DW", "DEFW"):
            for a in args:
                self.emit16(self.eval_expr(a))
            return

        if op in ("DS", "DEFS"):
            count = self.eval_expr(args[0])
            fill = self.eval_expr(args[1]) if len(args) > 1 else 0
            if count < 0:
                raise AsmError(f"Negative DS count: {count}")
            for _ in range(count):
                self.emit(fill)
            return

        # Zero-operand instructions
        SIMPLE = {
            "NOP": (0x00,), "RLCA": (0x07,), "RRCA": (0x0F,), "RLA": (0x17,), "RRA": (0x1F,),
            "DAA": (0x27,), "CPL": (0x2F,), "SCF": (0x37,), "CCF": (0x3F,),
            "HALT": (0x76,), "EXX": (0xD9,), "DI": (0xF3,), "EI": (0xFB,),
            "NEG": (0xED, 0x44), "RETN": (0xED, 0x45), "RETI": (0xED, 0x4D),
            "RRD": (0xED, 0x67), "RLD": (0xED, 0x6F),
            "LDI": (0xED, 0xA0), "CPI": (0xED, 0xA1), "INI": (0xED, 0xA2), "OUTI": (0xED, 0xA3),
            "LDD": (0xED, 0xA8), "CPD": (0xED, 0xA9), "IND": (0xED, 0xAA), "OUTD": (0xED, 0xAB),
            "LDIR": (0xED, 0xB0), "CPIR": (0xED, 0xB1), "INIR": (0xED, 0xB2), "OTIR": (0xED, 0xB3),
            "LDDR": (0xED, 0xB8), "CPDR": (0xED, 0xB9), "INDR": (0xED, 0xBA), "OTDR": (0xED, 0xBB),
        }
        if op in SIMPLE and not args:
            self.emit(*SIMPLE[op])
            return

        if op == "IM":
            m = self.eval_expr(args[0])
            self.emit(0xED, {0: 0x46, 1: 0x56, 2: 0x5E}[m])
            return

        if op == "RET":
            if not args:
                self.emit(0xC9)
            else:
                self.emit(0xC0 | (COND[args[0].upper()] << 3))
            return

        if op == "RST":
            v = self.eval_expr(args[0])
            self.emit(0xC7 | (v & 0x38))
            return

        if op == "DJNZ":
            target = self.eval_expr(args[0])
            rel = target - (self.pc + 2)
            if self.pass_num == 2 and not (-128 <= rel <= 127):
                raise AsmError(f"DJNZ out of range: {rel}")
            self.emit(0x10, rel & 0xFF)
            return

        if op == "JR":
            if len(args) == 1:
                target = self.eval_expr(args[0])
                rel = target - (self.pc + 2)
                if self.pass_num == 2 and not (-128 <= rel <= 127):
                    raise AsmError(f"JR out of range: {rel}")
                self.emit(0x18, rel & 0xFF)
            else:
                cc = args[0].upper()
                if cc not in ("NZ", "Z", "NC", "C"):
                    raise AsmError(f"Invalid JR condition: {cc}")
                target = self.eval_expr(args[1])
                rel = target - (self.pc + 2)
                if self.pass_num == 2 and not (-128 <= rel <= 127):
                    raise AsmError(f"JR {cc} out of range: {rel}")
                self.emit(0x20 | (COND[cc] << 3), rel & 0xFF)
            return

        if op == "JP":
            if len(args) == 1:
                u = args[0].replace(" ", "").upper()
                if u == "(HL)":
                    self.emit(0xE9)
                elif u == "(IX)":
                    self.emit(0xDD, 0xE9)
                elif u == "(IY)":
                    self.emit(0xFD, 0xE9)
                else:
                    self.emit(0xC3)
                    self.emit16(self.eval_expr(args[0]))
            else:
                cc = args[0].upper()
                self.emit(0xC2 | (COND[cc] << 3))
                self.emit16(self.eval_expr(args[1]))
            return

        if op == "CALL":
            if len(args) == 1:
                self.emit(0xCD)
                self.emit16(self.eval_expr(args[0]))
            else:
                cc = args[0].upper()
                self.emit(0xC4 | (COND[cc] << 3))
                self.emit16(self.eval_expr(args[1]))
            return

        if op in ("PUSH", "POP"):
            r = args[0].upper()
            base = 0xC5 if op == "PUSH" else 0xC1
            if r in REG16_RP2:
                self.emit(base | (REG16_RP2[r] << 4))
            elif r == "IX":
                self.emit(0xDD, base | (2 << 4))
            elif r == "IY":
                self.emit(0xFD, base | (2 << 4))
            else:
                raise AsmError(f"Invalid {op} arg: {r}")
            return

        if op == "EX":
            a0 = args[0].replace(" ", "").upper()
            a1 = args[1].replace(" ", "").upper()
            if (a0, a1) == ("DE", "HL"):
                self.emit(0xEB)
            elif (a0, a1) == ("AF", "AF'"):
                self.emit(0x08)
            elif (a0, a1) == ("(SP)", "HL"):
                self.emit(0xE3)
            elif (a0, a1) == ("(SP)", "IX"):
                self.emit(0xDD, 0xE3)
            elif (a0, a1) == ("(SP)", "IY"):
                self.emit(0xFD, 0xE3)
            else:
                raise AsmError(f"Invalid EX: {args}")
            return

        if op in ("INC", "DEC"):
            a = args[0].strip()
            au = a.replace(" ", "").upper()
            is_inc = (op == "INC")
            if au in REG16_RP:
                self.emit((0x03 if is_inc else 0x0B) | (REG16_RP[au] << 4))
            elif au == "IX":
                self.emit(0xDD, 0x23 if is_inc else 0x2B)
            elif au == "IY":
                self.emit(0xFD, 0x23 if is_inc else 0x2B)
            elif au in REG8:
                self.emit((0x04 if is_inc else 0x05) | (REG8[au] << 3))
            else:
                idx = self.parse_idx(a)
                if idx:
                    self.emit(idx[0], 0x34 if is_inc else 0x35, idx[1])
                else:
                    raise AsmError(f"Invalid {op}: {a}")
            return

        if op in ALU_OPS:
            # Handle 16-bit ADD/ADC/SBC
            if len(args) == 2:
                dst = args[0].replace(" ", "").upper()
                src = args[1].strip()
                srcu = src.replace(" ", "").upper()
                if op == "ADD" and dst in ("HL", "IX", "IY"):
                    if dst == "IX":
                        self.emit(0xDD)
                        rp_map = {"BC": 0, "DE": 1, "IX": 2, "SP": 3}
                    elif dst == "IY":
                        self.emit(0xFD)
                        rp_map = {"BC": 0, "DE": 1, "IY": 2, "SP": 3}
                    else:
                        rp_map = REG16_RP
                    self.emit(0x09 | (rp_map[srcu] << 4))
                    return
                if op in ("ADC", "SBC") and dst == "HL":
                    self.emit(0xED, (0x4A if op == "ADC" else 0x42) | (REG16_RP[srcu] << 4))
                    return
                if dst != "A":
                    raise AsmError(f"Invalid {op} destination: {dst}")
                operand = src
            else:
                operand = args[0].strip()

            alu_code = ALU_OPS[op]
            opu = operand.replace(" ", "").upper()
            if opu in REG8:
                self.emit(0x80 | (alu_code << 3) | REG8[opu])
            else:
                idx = self.parse_idx(operand)
                if idx:
                    self.emit(idx[0], 0x86 | (alu_code << 3), idx[1])
                else:
                    self.emit(0xC6 | (alu_code << 3), self.eval_expr(operand))
            return

        if op in ROT_OPS:
            a = args[0].strip()
            au = a.replace(" ", "").upper()
            code = ROT_OPS[op]
            if au in REG8:
                self.emit(0xCB, (code << 3) | REG8[au])
            else:
                idx = self.parse_idx(a)
                if idx:
                    self.emit(idx[0], 0xCB, idx[1], (code << 3) | 6)
                else:
                    raise AsmError(f"Invalid {op}: {a}")
            return

        if op in BIT_OPS:
            bit = self.eval_expr(args[0])
            a = args[1].strip()
            au = a.replace(" ", "").upper()
            base = BIT_OPS[op] << 6
            if au in REG8:
                self.emit(0xCB, base | (bit << 3) | REG8[au])
            else:
                idx = self.parse_idx(a)
                if idx:
                    self.emit(idx[0], 0xCB, idx[1], base | (bit << 3) | 6)
                else:
                    raise AsmError(f"Invalid {op}: {args}")
            return

        if op == "IN":
            dst = args[0].replace(" ", "").upper()
            src = args[1].replace(" ", "").upper()
            if src == "(C)" and dst in REG8 and dst != "(HL)":
                self.emit(0xED, 0x40 | (REG8[dst] << 3))
            elif dst == "A" and self.is_indirect(args[1]):
                port = self.eval_expr(args[1].strip()[1:-1])
                self.emit(0xDB, port)
            else:
                raise AsmError(f"Invalid IN: {args}")
            return

        if op == "OUT":
            dst = args[0].replace(" ", "").upper()
            src = args[1].replace(" ", "").upper()
            if dst == "(C)" and src in REG8 and src != "(HL)":
                self.emit(0xED, 0x41 | (REG8[src] << 3))
            elif src == "A" and self.is_indirect(args[0]):
                port = self.eval_expr(args[0].strip()[1:-1])
                self.emit(0xD3, port)
            else:
                raise AsmError(f"Invalid OUT: {args}")
            return

        if op == "LD":
            self.assemble_ld(args[0].strip(), args[1].strip())
            return

        raise AsmError(f"Unknown instruction: {op}")

    def assemble_ld(self, dst, src):
        du = dst.replace(" ", "").upper()
        su = src.replace(" ", "").upper()

        # Special I/R loads
        if (du, su) == ("I", "A"):
            self.emit(0xED, 0x47); return
        if (du, su) == ("R", "A"):
            self.emit(0xED, 0x4F); return
        if (du, su) == ("A", "I"):
            self.emit(0xED, 0x57); return
        if (du, su) == ("A", "R"):
            self.emit(0xED, 0x5F); return

        # LD SP, HL/IX/IY
        if du == "SP" and su == "HL":
            self.emit(0xF9); return
        if du == "SP" and su == "IX":
            self.emit(0xDD, 0xF9); return
        if du == "SP" and su == "IY":
            self.emit(0xFD, 0xF9); return

        # 8-bit reg to reg
        if du in REG8 and su in REG8:
            if du == "(HL)" and su == "(HL)":
                raise AsmError("Invalid LD (HL),(HL)")
            self.emit(0x40 | (REG8[du] << 3) | REG8[su])
            return

        # Indexed (IX+d)/(IY+d)
        didx = self.parse_idx(dst)
        sidx = self.parse_idx(src)
        if didx and su in REG8 and su != "(HL)":
            self.emit(didx[0], 0x70 | REG8[su], didx[1]); return
        if sidx and du in REG8 and du != "(HL)":
            self.emit(sidx[0], 0x46 | (REG8[du] << 3), sidx[1]); return
        if didx:
            self.emit(didx[0], 0x36, didx[1], self.eval_expr(src)); return

        # LD A, (BC)/(DE)/(nn) and reverse
        if du == "A" and su == "(BC)":
            self.emit(0x0A); return
        if du == "A" and su == "(DE)":
            self.emit(0x1A); return
        if du == "(BC)" and su == "A":
            self.emit(0x02); return
        if du == "(DE)" and su == "A":
            self.emit(0x12); return
        if du == "A" and self.is_indirect(src):
            self.emit(0x3A); self.emit16(self.eval_expr(src[1:-1])); return
        if su == "A" and self.is_indirect(dst):
            self.emit(0x32); self.emit16(self.eval_expr(dst[1:-1])); return

        # 8-bit reg, n
        if du in REG8:
            self.emit(0x06 | (REG8[du] << 3), self.eval_expr(src))
            return

        # 16-bit loads
        if du in REG16_RP:
            if self.is_indirect(src):
                addr = self.eval_expr(src[1:-1])
                if du == "HL":
                    self.emit(0x2A); self.emit16(addr); return
                else:
                    self.emit(0xED, 0x4B | (REG16_RP[du] << 4)); self.emit16(addr); return
            else:
                self.emit(0x01 | (REG16_RP[du] << 4)); self.emit16(self.eval_expr(src)); return

        if du in ("IX", "IY"):
            pfx = 0xDD if du == "IX" else 0xFD
            if self.is_indirect(src):
                self.emit(pfx, 0x2A); self.emit16(self.eval_expr(src[1:-1])); return
            else:
                self.emit(pfx, 0x21); self.emit16(self.eval_expr(src)); return

        if self.is_indirect(dst):
            addr = self.eval_expr(dst[1:-1])
            if su == "HL":
                self.emit(0x22); self.emit16(addr); return
            if su == "IX":
                self.emit(0xDD, 0x22); self.emit16(addr); return
            if su == "IY":
                self.emit(0xFD, 0x22); self.emit16(addr); return
            if su in REG16_RP:
                self.emit(0xED, 0x43 | (REG16_RP[su] << 4)); self.emit16(addr); return

        raise AsmError(f"Unsupported LD: {dst}, {src}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: z80asm.py <input.asm> <output.rom>")
        sys.exit(1)
    asm = Z80Assembler()
    data, syms = asm.assemble_file(sys.argv[1])
    with open(sys.argv[2], "wb") as f:
        f.write(data)
    print(f"Assembled {len(data)} bytes (origin=0x{asm.origin:04X}, end=0x{asm.pc:04X}).")
