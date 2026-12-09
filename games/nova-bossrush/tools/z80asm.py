#!/usr/bin/env python3
"""
Clean, self-contained two-pass Z80 Assembler for MSX1 ROM development.
Supports standard Z80 instruction set, labels, EQU, ORG, DB/DEFB, DW/DEFW, DS/DEFS,
and arithmetic expressions.
"""

import re
import sys
from typing import Dict, List, Optional, Tuple

REG8 = {"B": 0, "C": 1, "D": 2, "E": 3, "H": 4, "L": 5, "(HL)": 6, "A": 7}
REG16_SP = {"BC": 0, "DE": 1, "HL": 2, "SP": 3}
REG16_AF = {"BC": 0, "DE": 1, "HL": 2, "AF": 3}
COND = {"NZ": 0, "Z": 1, "NC": 2, "C": 3, "PO": 4, "PE": 5, "P": 6, "M": 7}
ALU_OPS = {"ADD": 0, "ADC": 1, "SUB": 2, "SBC": 3, "AND": 4, "XOR": 5, "OR": 6, "CP": 7}
ROT_OPS = {"RLC": 0, "RRC": 1, "RL": 2, "RR": 3, "SLA": 4, "SRA": 5, "SLL": 6, "SRL": 7}
BIT_OPS = {"BIT": 1, "RES": 2, "SET": 3}

FIXED_INSNS: Dict[str, List[int]] = {
    "NOP": [0x00],
    "RLCA": [0x07],
    "RRCA": [0x0F],
    "RLA": [0x17],
    "RRA": [0x1F],
    "DAA": [0x27],
    "CPL": [0x2F],
    "SCF": [0x37],
    "CCF": [0x3F],
    "HALT": [0x76],
    "RET": [0xC9],
    "EXX": [0xD9],
    "DI": [0xF3],
    "EI": [0xFB],
    "NEG": [0xED, 0x44],
    "RETN": [0xED, 0x45],
    "RETI": [0xED, 0x4D],
    "RRD": [0xED, 0x67],
    "RLD": [0xED, 0x6F],
    "LDI": [0xED, 0xA0],
    "CPI": [0xED, 0xA1],
    "INI": [0xED, 0xA2],
    "OUTI": [0xED, 0xA3],
    "LDD": [0xED, 0xA8],
    "CPD": [0xED, 0xA9],
    "IND": [0xED, 0xAA],
    "OUTD": [0xED, 0xAB],
    "LDIR": [0xED, 0xB0],
    "CPIR": [0xED, 0xB1],
    "INIR": [0xED, 0xB2],
    "OTIR": [0xED, 0xB3],
    "LDDR": [0xED, 0xB8],
    "CPDR": [0xED, 0xB9],
    "INDR": [0xED, 0xBA],
    "OTDR": [0xED, 0xBB],
}


def strip_comment(line: str) -> str:
    in_str = False
    quote_ch = ""
    for i, ch in enumerate(line):
        if in_str:
            if ch == quote_ch:
                in_str = False
        else:
            if ch in ('"', "'"):
                in_str = True
                quote_ch = ch
            elif ch == ";":
                return line[:i]
    return line


def split_operands(op_str: str) -> List[str]:
    if not op_str.strip():
        return []
    parts = []
    cur = []
    in_str = False
    quote_ch = ""
    depth = 0
    for ch in op_str:
        if in_str:
            cur.append(ch)
            if ch == quote_ch:
                in_str = False
        else:
            if ch in ('"', "'"):
                in_str = True
                quote_ch = ch
                cur.append(ch)
            elif ch == "(":
                depth += 1
                cur.append(ch)
            elif ch == ")":
                depth -= 1
                cur.append(ch)
            elif ch == "," and depth == 0:
                parts.append("".join(cur).strip())
                cur = []
            else:
                cur.append(ch)
    if cur:
        parts.append("".join(cur).strip())
    return parts


class Z80Assembler:
    def __init__(self) -> None:
        self.symbols: Dict[str, int] = {}
        self.origin: int = 0x4000

    def eval_expr(self, expr: str, pc: int, pass_num: int) -> int:
        expr = expr.strip()
        # Replace character literals like 'A'
        def repl_char(m: re.Match) -> str:
            return str(ord(m.group(1)))

        expr = re.sub(r"'([^'])'", repl_char, expr)
        # Replace $xx hex or 0xxxxH or %binary
        expr = re.sub(r"\$([0-9A-Fa-f]+)", r"0x\1", expr)
        expr = re.sub(r"\b([0-9][0-9A-Fa-f]*)[Hh]\b", r"0x\1", expr)
        expr = re.sub(r"%([01]+)", r"0b\1", expr)
        # Current PC '$'
        expr = re.sub(r"(?<![0-9A-Za-z_])\$(?![0-9A-Za-z_])", str(pc), expr)

        def repl_ident(m: re.Match) -> str:
            ident = m.group(0)
            if ident.startswith(("0x", "0X", "0b", "0B")) or ident[0].isdigit():
                return ident
            if ident in self.symbols:
                return str(self.symbols[ident])
            if ident.upper() in self.symbols:
                return str(self.symbols[ident.upper()])
            if pass_num == 1:
                return "0"
            raise ValueError(f"Undefined symbol: {ident}")

        expr_resolved = re.sub(r"\b[A-Za-z_][A-Za-z0-9_.]*\b", repl_ident, expr)
        try:
            return int(eval(expr_resolved, {"__builtins__": None}, {}))
        except Exception as e:
            if pass_num == 1:
                return 0
            raise ValueError(f"Failed evaluating '{expr}' -> '{expr_resolved}': {e}")

    def is_indirect(self, op: str) -> Optional[str]:
        op = op.strip()
        if op.startswith("(") and op.endswith(")"):
            # Make sure the opening parenthesis matches the closing one at the end
            depth = 0
            for i, ch in enumerate(op):
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                if depth == 0 and i < len(op) - 1:
                    return None
            return op[1:-1].strip()
        return None

    def parse_ix_iy_disp(self, inner: str, pc: int, pass_num: int) -> Optional[Tuple[int, int]]:
        u = inner.upper().replace(" ", "")
        for prefix_reg, pbyte in (("IX", 0xDD), ("IY", 0xFD)):
            if u == prefix_reg:
                return (pbyte, 0)
            if u.startswith(prefix_reg + "+") or u.startswith(prefix_reg + "-"):
                disp_expr = inner.strip()[2:].strip()
                val = self.eval_expr(disp_expr, pc, pass_num)
                return (pbyte, val & 0xFF)
        return None

    def assemble_instruction(
        self, mnem: str, ops: List[str], pc: int, pass_num: int
    ) -> List[int]:
        u_mnem = mnem.upper()
        u_ops = [o.upper().strip() for o in ops]

        if u_mnem in FIXED_INSNS and len(ops) == 0:
            return list(FIXED_INSNS[u_mnem])

        # EX
        if u_mnem == "EX":
            if u_ops == ["DE", "HL"]:
                return [0xEB]
            if u_ops in (["AF", "AF'"], ["AF", "AF"]):
                return [0x08]
            if u_ops == ["(SP)", "HL"]:
                return [0xE3]
            if u_ops == ["(SP)", "IX"]:
                return [0xDD, 0xE3]
            if u_ops == ["(SP)", "IY"]:
                return [0xFD, 0xE3]

        # IM
        if u_mnem == "IM" and len(ops) == 1:
            mode = self.eval_expr(ops[0], pc, pass_num)
            return [0xED, {0: 0x46, 1: 0x56, 2: 0x5E}[mode]]

        # RST
        if u_mnem == "RST" and len(ops) == 1:
            v = self.eval_expr(ops[0], pc, pass_num)
            return [0xC7 | (v & 0x38)]

        # PUSH / POP
        if u_mnem in ("PUSH", "POP") and len(ops) == 1:
            base = 0xC5 if u_mnem == "PUSH" else 0xC1
            r = u_ops[0]
            if r in REG16_AF:
                return [base | (REG16_AF[r] << 4)]
            if r == "IX":
                return [0xDD, base | (2 << 4)]
            if r == "IY":
                return [0xFD, base | (2 << 4)]

        # INC / DEC
        if u_mnem in ("INC", "DEC") and len(ops) == 1:
            is_dec = 1 if u_mnem == "DEC" else 0
            r = u_ops[0]
            if r in REG8:
                return [(REG8[r] << 3) | (0x05 if is_dec else 0x04)]
            if r in REG16_SP:
                return [(REG16_SP[r] << 4) | (0x0B if is_dec else 0x03)]
            if r == "IX":
                return [0xDD, 0x2B if is_dec else 0x23]
            if r == "IY":
                return [0xFD, 0x2B if is_dec else 0x23]
            ind = self.is_indirect(ops[0])
            if ind:
                ixy = self.parse_ix_iy_disp(ind, pc, pass_num)
                if ixy:
                    return [ixy[0], 0x35 if is_dec else 0x34, ixy[1]]

        # DJNZ / JR
        if u_mnem == "DJNZ" and len(ops) == 1:
            target = self.eval_expr(ops[0], pc, pass_num)
            offset = target - (pc + 2)
            if pass_num == 2 and not (-128 <= offset <= 127):
                raise ValueError(f"DJNZ out of range ({offset}) to {ops[0]}")
            return [0x10, offset & 0xFF]

        if u_mnem == "JR":
            if len(ops) == 1:
                target = self.eval_expr(ops[0], pc, pass_num)
                offset = target - (pc + 2)
                if pass_num == 2 and not (-128 <= offset <= 127):
                    raise ValueError(f"JR out of range ({offset}) to {ops[0]}")
                return [0x18, offset & 0xFF]
            if len(ops) == 2 and u_ops[0] in ("NZ", "Z", "NC", "C"):
                c = COND[u_ops[0]]
                target = self.eval_expr(ops[1], pc, pass_num)
                offset = target - (pc + 2)
                if pass_num == 2 and not (-128 <= offset <= 127):
                    raise ValueError(f"JR {u_ops[0]} out of range ({offset}) to {ops[1]}")
                return [0x20 | (c << 3), offset & 0xFF]

        # JP
        if u_mnem == "JP":
            if len(ops) == 1:
                if u_ops[0] == "(HL)":
                    return [0xE9]
                if u_ops[0] == "(IX)":
                    return [0xDD, 0xE9]
                if u_ops[0] == "(IY)":
                    return [0xFD, 0xE9]
                addr = self.eval_expr(ops[0], pc, pass_num) & 0xFFFF
                return [0xC3, addr & 0xFF, (addr >> 8) & 0xFF]
            if len(ops) == 2 and u_ops[0] in COND:
                c = COND[u_ops[0]]
                addr = self.eval_expr(ops[1], pc, pass_num) & 0xFFFF
                return [0xC2 | (c << 3), addr & 0xFF, (addr >> 8) & 0xFF]

        # CALL
        if u_mnem == "CALL":
            if len(ops) == 1:
                addr = self.eval_expr(ops[0], pc, pass_num) & 0xFFFF
                return [0xCD, addr & 0xFF, (addr >> 8) & 0xFF]
            if len(ops) == 2 and u_ops[0] in COND:
                c = COND[u_ops[0]]
                addr = self.eval_expr(ops[1], pc, pass_num) & 0xFFFF
                return [0xC4 | (c << 3), addr & 0xFF, (addr >> 8) & 0xFF]

        # RET cc
        if u_mnem == "RET" and len(ops) == 1 and u_ops[0] in COND:
            return [0xC0 | (COND[u_ops[0]] << 3)]

        # IN / OUT
        if u_mnem == "OUT" and len(ops) == 2:
            if u_ops[0] == "(C)" and u_ops[1] in REG8:
                return [0xED, 0x41 | (REG8[u_ops[1]] << 3)]
            ind = self.is_indirect(ops[0])
            if ind and u_ops[1] == "A":
                port = self.eval_expr(ind, pc, pass_num) & 0xFF
                return [0xD3, port]

        if u_mnem == "IN" and len(ops) == 2:
            if u_ops[0] in REG8 and u_ops[1] == "(C)":
                return [0xED, 0x40 | (REG8[u_ops[0]] << 3)]
            ind = self.is_indirect(ops[1])
            if u_ops[0] == "A" and ind:
                port = self.eval_expr(ind, pc, pass_num) & 0xFF
                return [0xDB, port]

        # 16-bit ADD / ADC / SBC
        if u_mnem in ("ADD", "ADC", "SBC") and len(ops) == 2:
            if u_ops[0] == "HL" and u_ops[1] in REG16_SP:
                rp = REG16_SP[u_ops[1]]
                if u_mnem == "ADD":
                    return [0x09 | (rp << 4)]
                if u_mnem == "ADC":
                    return [0xED, 0x4A | (rp << 4)]
                if u_mnem == "SBC":
                    return [0xED, 0x42 | (rp << 4)]
            if u_mnem == "ADD" and u_ops[0] in ("IX", "IY"):
                pbyte = 0xDD if u_ops[0] == "IX" else 0xFD
                r2 = u_ops[1]
                rp_map = {"BC": 0, "DE": 1, u_ops[0]: 2, "SP": 3}
                if r2 in rp_map:
                    return [pbyte, 0x09 | (rp_map[r2] << 4)]

        # 8-bit ALU ops
        if u_mnem in ALU_OPS:
            alu_code = ALU_OPS[u_mnem]
            src_op = ops[1] if (len(ops) == 2 and u_ops[0] == "A") else (ops[0] if len(ops) == 1 else None)
            if src_op is not None:
                u_src = src_op.upper().strip()
                if u_src in REG8:
                    return [0x80 | (alu_code << 3) | REG8[u_src]]
                ind = self.is_indirect(src_op)
                if ind:
                    ixy = self.parse_ix_iy_disp(ind, pc, pass_num)
                    if ixy:
                        return [ixy[0], 0x86 | (alu_code << 3), ixy[1]]
                imm = self.eval_expr(src_op, pc, pass_num) & 0xFF
                return [0xC6 | (alu_code << 3), imm]

        # Rotate / shift CB
        if u_mnem in ROT_OPS and len(ops) == 1:
            rot_code = ROT_OPS[u_mnem]
            if u_ops[0] in REG8:
                return [0xCB, (rot_code << 3) | REG8[u_ops[0]]]
            ind = self.is_indirect(ops[0])
            if ind:
                ixy = self.parse_ix_iy_disp(ind, pc, pass_num)
                if ixy:
                    return [ixy[0], 0xCB, ixy[1], (rot_code << 3) | 6]

        # BIT / RES / SET
        if u_mnem in BIT_OPS and len(ops) == 2:
            bop = BIT_OPS[u_mnem]
            bit_num = self.eval_expr(ops[0], pc, pass_num) & 7
            if u_ops[1] in REG8:
                return [0xCB, (bop << 6) | (bit_num << 3) | REG8[u_ops[1]]]
            ind = self.is_indirect(ops[1])
            if ind:
                ixy = self.parse_ix_iy_disp(ind, pc, pass_num)
                if ixy:
                    return [ixy[0], 0xCB, ixy[1], (bop << 6) | (bit_num << 3) | 6]

        # LD
        if u_mnem == "LD" and len(ops) == 2:
            dst, src = ops[0].strip(), ops[1].strip()
            u_dst, u_src = u_ops[0], u_ops[1]

            # 8-bit reg to reg
            if u_dst in REG8 and u_src in REG8:
                if u_dst == "(HL)" and u_src == "(HL)":
                    raise ValueError("Invalid LD (HL),(HL)")
                return [0x40 | (REG8[u_dst] << 3) | REG8[u_src]]

            # IX/IY indexed loads
            dst_ind = self.is_indirect(dst)
            src_ind = self.is_indirect(src)
            if dst_ind:
                ixy = self.parse_ix_iy_disp(dst_ind, pc, pass_num)
                if ixy:
                    if u_src in REG8 and u_src != "(HL)":
                        return [ixy[0], 0x70 | REG8[u_src], ixy[1]]
                    imm = self.eval_expr(src, pc, pass_num) & 0xFF
                    return [ixy[0], 0x36, ixy[1], imm]
            if src_ind:
                ixy = self.parse_ix_iy_disp(src_ind, pc, pass_num)
                if ixy and u_dst in REG8 and u_dst != "(HL)":
                    return [ixy[0], 0x46 | (REG8[u_dst] << 3), ixy[1]]

            # Special A loads
            if u_dst == "A":
                if u_src == "(BC)":
                    return [0x0A]
                if u_src == "(DE)":
                    return [0x1A]
                if u_src == "I":
                    return [0xED, 0x57]
                if u_src == "R":
                    return [0xED, 0x5F]
                if src_ind:
                    addr = self.eval_expr(src_ind, pc, pass_num) & 0xFFFF
                    return [0x3A, addr & 0xFF, (addr >> 8) & 0xFF]

            if u_src == "A":
                if u_dst == "(BC)":
                    return [0x02]
                if u_dst == "(DE)":
                    return [0x12]
                if u_dst == "I":
                    return [0xED, 0x47]
                if u_dst == "R":
                    return [0xED, 0x4F]
                if dst_ind:
                    addr = self.eval_expr(dst_ind, pc, pass_num) & 0xFFFF
                    return [0x32, addr & 0xFF, (addr >> 8) & 0xFF]

            # 16-bit SP loads
            if u_dst == "SP":
                if u_src == "HL":
                    return [0xF9]
                if u_src == "IX":
                    return [0xDD, 0xF9]
                if u_src == "IY":
                    return [0xFD, 0xF9]

            # 16-bit register loads (immediate or indirect)
            if u_dst in REG16_SP:
                rp = REG16_SP[u_dst]
                if src_ind:
                    addr = self.eval_expr(src_ind, pc, pass_num) & 0xFFFF
                    if u_dst == "HL":
                        return [0x2A, addr & 0xFF, (addr >> 8) & 0xFF]
                    return [0xED, 0x4B | (rp << 4), addr & 0xFF, (addr >> 8) & 0xFF]
                val = self.eval_expr(src, pc, pass_num) & 0xFFFF
                return [0x01 | (rp << 4), val & 0xFF, (val >> 8) & 0xFF]

            if u_dst in ("IX", "IY"):
                pbyte = 0xDD if u_dst == "IX" else 0xFD
                if src_ind:
                    addr = self.eval_expr(src_ind, pc, pass_num) & 0xFFFF
                    return [pbyte, 0x2A, addr & 0xFF, (addr >> 8) & 0xFF]
                val = self.eval_expr(src, pc, pass_num) & 0xFFFF
                return [pbyte, 0x21, val & 0xFF, (val >> 8) & 0xFF]

            # 8-bit immediate load: LD r, n (including LD (HL), n)
            if u_dst in REG8:
                imm = self.eval_expr(src, pc, pass_num) & 0xFF
                return [0x06 | (REG8[u_dst] << 3), imm]

            # 16-bit store to memory: LD (nn), HL/BC/DE/SP/IX/IY
            if dst_ind and (u_src in REG16_SP or u_src in ("IX", "IY")):
                addr = self.eval_expr(dst_ind, pc, pass_num) & 0xFFFF
                if u_src == "HL":
                    return [0x22, addr & 0xFF, (addr >> 8) & 0xFF]
                if u_src in REG16_SP:
                    rp = REG16_SP[u_src]
                    return [0xED, 0x43 | (rp << 4), addr & 0xFF, (addr >> 8) & 0xFF]
                if u_src in ("IX", "IY"):
                    pbyte = 0xDD if u_src == "IX" else 0xFD
                    return [pbyte, 0x22, addr & 0xFF, (addr >> 8) & 0xFF]

        raise ValueError(f"Unrecognized instruction: {mnem} {', '.join(ops)}")

    def assemble(self, source: str) -> bytearray:
        lines = source.splitlines()
        output = bytearray()
        for pass_num in (1, 2):
            pc = self.origin
            output = bytearray()
            current_global_label = ""
            for line_no, raw_line in enumerate(lines, 1):
                line = strip_comment(raw_line).strip()
                if not line:
                    continue

                # Check for EQU without colon: NAME EQU EXPR
                m_equ = re.match(r"^([A-Za-z_.][A-Za-z0-9_.]*)\s+EQU\s+(.+)$", line, re.IGNORECASE)
                if m_equ:
                    lbl = m_equ.group(1)
                    if lbl.startswith("."):
                        lbl = current_global_label + lbl
                    val = self.eval_expr(m_equ.group(2), pc, pass_num)
                    self.symbols[lbl] = val
                    self.symbols[lbl.upper()] = val
                    continue

                # Check for label:
                while True:
                    m_lbl = re.match(r"^([A-Za-z_.][A-Za-z0-9_.]*):\s*(.*)$", line)
                    if not m_lbl:
                        break
                    lbl = m_lbl.group(1)
                    if lbl.startswith("."):
                        lbl = current_global_label + lbl
                    else:
                        current_global_label = lbl
                    self.symbols[lbl] = pc
                    self.symbols[lbl.upper()] = pc
                    line = m_lbl.group(2).strip()
                    if not line:
                        break

                if not line:
                    continue

                # Split mnemonic and operands
                parts = line.split(None, 1)
                mnem = parts[0]
                op_str = parts[1] if len(parts) > 1 else ""

                # Expand local labels (.foo) in op_str
                if current_global_label:
                    op_str = re.sub(
                        r"(?<![A-Za-z0-9_])\.([A-Za-z_][A-Za-z0-9_]*)",
                        lambda m: f"{current_global_label}.{m.group(1)}",
                        op_str,
                    )

                ops = split_operands(op_str)
                u_mnem = mnem.upper()

                try:
                    if u_mnem == "ORG":
                        new_pc = self.eval_expr(ops[0], pc, pass_num)
                        if len(output) == 0 and pc == self.origin:
                            self.origin = new_pc
                            pc = new_pc
                        else:
                            if new_pc < pc:
                                raise ValueError(f"ORG backwards from {pc:#x} to {new_pc:#x}")
                            output.extend(b"\x00" * (new_pc - pc))
                            pc = new_pc
                    elif u_mnem in ("DB", "DEFB", "DM", "DEFM"):
                        for op in ops:
                            if (op.startswith('"') and op.endswith('"')) or (
                                op.startswith("'") and op.endswith("'") and len(op) > 3
                            ):
                                s = op[1:-1]
                                for ch in s:
                                    output.append(ord(ch) & 0xFF)
                                    pc += 1
                            else:
                                v = self.eval_expr(op, pc, pass_num) & 0xFF
                                output.append(v)
                                pc += 1
                    elif u_mnem in ("DW", "DEFW"):
                        for op in ops:
                            v = self.eval_expr(op, pc, pass_num) & 0xFFFF
                            output.append(v & 0xFF)
                            output.append((v >> 8) & 0xFF)
                            pc += 2
                    elif u_mnem in ("DS", "DEFS"):
                        count = self.eval_expr(ops[0], pc, pass_num)
                        fill = self.eval_expr(ops[1], pc, pass_num) & 0xFF if len(ops) > 1 else 0
                        output.extend(bytes([fill]) * count)
                        pc += count
                    else:
                        insn_bytes = self.assemble_instruction(mnem, ops, pc, pass_num)
                        output.extend(insn_bytes)
                        pc += len(insn_bytes)
                except Exception as e:
                    raise RuntimeError(f"Line {line_no}: '{raw_line.strip()}' -> {e}") from e

        return output


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: z80asm.py <input.asm> <output.rom>")
        sys.exit(1)
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        src = f.read()
    asm = Z80Assembler()
    rom = asm.assemble(src)
    with open(sys.argv[2], "wb") as f:
        f.write(rom)
    print(f"Assembled {len(rom)} bytes to {sys.argv[2]}")
