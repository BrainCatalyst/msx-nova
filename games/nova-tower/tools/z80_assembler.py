#!/usr/bin/env python3
"""
Self-contained Z80 Assembler and MegaROM Builder for MSX.
Case-insensitive symbol and local label resolution.
"""

import sys
import os
import re
import struct

COND_CODES = {'NZ': 0, 'Z': 1, 'NC': 2, 'C': 3, 'PO': 4, 'PE': 5, 'P': 6, 'M': 7}
REG8_CODES = {'B': 0, 'C': 1, 'D': 2, 'E': 3, 'H': 4, 'L': 5, '(HL)': 6, 'A': 7}
REG16_CODES = {'BC': 0, 'DE': 1, 'HL': 2, 'SP': 3}
REG16_AF_CODES = {'BC': 0, 'DE': 1, 'HL': 2, 'AF': 3}

class Z80Assembler:
    def __init__(self, base_dir="."):
        self.base_dir = base_dir
        self.symbols = {}
        self.current_bank = 0
        self.banks = {i: bytearray(16384) for i in range(8)}
        self.bank_ptrs = {i: 0 for i in range(8)}
        self.pass_num = 1
        self.errors = []

    def eval_expr(self, expr, pc=0, global_scope=""):
        expr = expr.strip()
        if not expr: return 0
        if expr == '$': return pc
        
        # 1. Expand local labels
        if global_scope:
            expr = re.sub(r'(?<![A-Za-z0-9_])\.([A-Za-z0-9_]+)', rf'{global_scope}.\1', expr)

        # 2. Convert Hex $FF -> 0xFF and %1010 -> 0b1010
        expr = re.sub(r'\$([0-9a-fA-F]+)', r'0x\1', expr)
        expr = re.sub(r'%([01]+)', r'0b\1', expr)

        # 3. Case-insensitive symbol replacement
        for sym in sorted(self.symbols.keys(), key=lambda s: len(s), reverse=True):
            pattern = r'(?<![A-Za-z0-9_])' + re.escape(sym) + r'(?![A-Za-z0-9_])'
            if re.search(pattern, expr, flags=re.IGNORECASE):
                expr = re.sub(pattern, str(self.symbols[sym]), expr, flags=re.IGNORECASE)
                
        try:
            val = eval(expr, {"__builtins__": None}, {})
            return int(val)
        except Exception as e:
            if self.pass_num == 1:
                return 0
            else:
                self.errors.append(f"Cannot evaluate expression '{expr}' at PC=${pc:04X}: {e}")
                return 0

    def parse_file(self, filename):
        full_path = os.path.join(self.base_dir, filename)
        if not os.path.exists(full_path):
            self.errors.append(f"Source file not found: {full_path}")
            return []
            
        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
            
        expanded = []
        for line in lines:
            line_str = line.strip()
            if line_str.upper().startswith('INCLUDE ') or line_str.upper().startswith('INCLUDE\t'):
                inc_fn = line_str.split(None, 1)[1].strip(' "\'')
                inc_dir = os.path.dirname(filename)
                target_inc = os.path.join(inc_dir, inc_fn) if inc_dir else inc_fn
                expanded.extend(self.parse_file(target_inc))
            else:
                expanded.append(line)
        return expanded

    def assemble_instruction(self, mnemonic, args, pc, bank, global_scope=""):
        if mnemonic == 'ORG':
            new_pc = self.eval_expr(args, pc, global_scope)
            return [], new_pc, bank
        elif mnemonic == 'BANK':
            new_bank = self.eval_expr(args, pc, global_scope)
            new_pc = 0x4000 if new_bank == 0 else 0x8000
            return [], new_pc, new_bank
        elif mnemonic == 'ALIGN':
            align = self.eval_expr(args, pc, global_scope)
            rem = pc % align
            if rem != 0:
                pad = align - rem
                return [0] * pad, pc + pad, bank
            return [], pc, bank
        elif mnemonic == 'DB':
            bytes_out = []
            items = []
            in_quote = False
            cur_item = ""
            for ch in args:
                if ch in ['"', "'"]:
                    in_quote = not in_quote
                    cur_item += ch
                elif ch == ',' and not in_quote:
                    items.append(cur_item.strip())
                    cur_item = ""
                else:
                    cur_item += ch
            if cur_item: items.append(cur_item.strip())
            
            for item in items:
                if (item.startswith('"') and item.endswith('"')) or (item.startswith("'") and item.endswith("'")):
                    bytes_out.extend(item[1:-1].encode('latin1'))
                else:
                    val = self.eval_expr(item, pc, global_scope) & 0xFF
                    bytes_out.append(val)
            return bytes_out, pc + len(bytes_out), bank
        elif mnemonic == 'DW':
            items = [x.strip() for x in args.split(',') if x.strip()]
            bytes_out = []
            for item in items:
                val = self.eval_expr(item, pc, global_scope) & 0xFFFF
                bytes_out.extend([val & 0xFF, (val >> 8) & 0xFF])
            return bytes_out, pc + len(bytes_out), bank
        elif mnemonic == 'DS':
            parts = [x.strip() for x in args.split(',') if x.strip()]
            count = self.eval_expr(parts[0], pc, global_scope)
            fill = self.eval_expr(parts[1], pc, global_scope) & 0xFF if len(parts) > 1 else 0
            bytes_out = [fill] * count
            return bytes_out, pc + count, bank
        elif mnemonic == 'INCBIN':
            fn = args.strip(' "\'')
            full_path = os.path.join(self.base_dir, fn)
            if not os.path.exists(full_path):
                self.errors.append(f"INCBIN file not found: {full_path}")
                return [], pc, bank
            with open(full_path, 'rb') as f:
                bdata = f.read()
            return list(bdata), pc + len(bdata), bank

        arg_list = [x.strip() for x in args.split(',', 1)] if args else []
        a0 = arg_list[0].upper() if len(arg_list) > 0 else ""
        a1 = arg_list[1].upper() if len(arg_list) > 1 else ""

        SIMPLE = {
            'NOP': [0x00], 'RLCA': [0x07], 'RRCA': [0x0F], 'RLA': [0x17], 'RRA': [0x1F],
            'DAA': [0x27], 'CPL': [0x2F], 'SCF': [0x37], 'CCF': [0x3F], 'HALT': [0x76],
            'EXX': [0xD9], 'DI': [0xF3], 'EI': [0xFB], 'RETI': [0xED, 0x4D], 'RETN': [0xED, 0x45]
        }
        if mnemonic in SIMPLE:
            return SIMPLE[mnemonic], pc + len(SIMPLE[mnemonic]), bank

        if mnemonic == 'RET':
            if not a0:
                return [0xC9], pc + 1, bank
            elif a0 in COND_CODES:
                return [0xC0 | (COND_CODES[a0] << 3)], pc + 1, bank

        if mnemonic == 'JP':
            if a0 == '(HL)': return [0xE9], pc + 1, bank
            if a0 == '(IX)': return [0xDD, 0xE9], pc + 2, bank
            if a0 == '(IY)': return [0xFD, 0xE9], pc + 2, bank
            if a0 in COND_CODES:
                val = self.eval_expr(a1, pc, global_scope) & 0xFFFF
                return [0xC2 | (COND_CODES[a0] << 3), val & 0xFF, (val >> 8) & 0xFF], pc + 3, bank
            else:
                val = self.eval_expr(a0, pc, global_scope) & 0xFFFF
                return [0xC3, val & 0xFF, (val >> 8) & 0xFF], pc + 3, bank

        if mnemonic == 'JR':
            if a0 in ['NZ', 'Z', 'NC', 'C']:
                target = self.eval_expr(a1, pc, global_scope)
                disp = (target - (pc + 2)) & 0xFF
                cc_code = {'NZ': 0, 'Z': 1, 'NC': 2, 'C': 3}[a0]
                return [0x20 | (cc_code << 3), disp], pc + 2, bank
            else:
                target = self.eval_expr(a0, pc, global_scope)
                disp = (target - (pc + 2)) & 0xFF
                return [0x18, disp], pc + 2, bank

        if mnemonic == 'DJNZ':
            target = self.eval_expr(a0, pc, global_scope)
            disp = (target - (pc + 2)) & 0xFF
            return [0x10, disp], pc + 2, bank

        if mnemonic == 'CALL':
            if a0 in COND_CODES:
                val = self.eval_expr(a1, pc, global_scope) & 0xFFFF
                return [0xC4 | (COND_CODES[a0] << 3), val & 0xFF, (val >> 8) & 0xFF], pc + 3, bank
            else:
                val = self.eval_expr(a0, pc, global_scope) & 0xFFFF
                return [0xCD, val & 0xFF, (val >> 8) & 0xFF], pc + 3, bank

        if mnemonic == 'RST':
            vec = self.eval_expr(a0, pc, global_scope)
            return [0xC7 | (vec & 0x38)], pc + 1, bank

        if mnemonic == 'PUSH':
            if a0 in REG16_AF_CODES:
                return [0xC5 | (REG16_AF_CODES[a0] << 4)], pc + 1, bank
            elif a0 == 'IX': return [0xDD, 0xE5], pc + 2, bank
            elif a0 == 'IY': return [0xFD, 0xE5], pc + 2, bank
        if mnemonic == 'POP':
            if a0 in REG16_AF_CODES:
                return [0xC1 | (REG16_AF_CODES[a0] << 4)], pc + 1, bank
            elif a0 == 'IX': return [0xDD, 0xE1], pc + 2, bank
            elif a0 == 'IY': return [0xFD, 0xE1], pc + 2, bank

        if mnemonic == 'EX':
            if a0 == 'DE' and a1 == 'HL': return [0xEB], pc + 1, bank
            if a0 == 'AF' and a1 == "AF'": return [0x08], pc + 1, bank
            if a0 == '(SP)':
                if a1 == 'HL': return [0xE3], pc + 1, bank
                if a1 == 'IX': return [0xDD, 0xE3], pc + 2, bank
                if a1 == 'IY': return [0xFD, 0xE3], pc + 2, bank

        SHIFT_OPS = {'RLC': 0, 'RRC': 1, 'RL': 2, 'RR': 3, 'SLA': 4, 'SRA': 5, 'SRL': 7}
        if mnemonic in SHIFT_OPS:
            op = SHIFT_OPS[mnemonic]
            if a0 in REG8_CODES:
                return [0xCB, (op << 3) | REG8_CODES[a0]], pc + 2, bank
            elif a0.startswith('(IX+') or a0.startswith('(IX-'):
                d = self.eval_expr(a0[4:-1], pc, global_scope) & 0xFF
                return [0xDD, 0xCB, d, (op << 3) | 6], pc + 4, bank
            elif a0.startswith('(IY+') or a0.startswith('(IY-'):
                d = self.eval_expr(a0[4:-1], pc, global_scope) & 0xFF
                return [0xFD, 0xCB, d, (op << 3) | 6], pc + 4, bank

        if mnemonic in ['BIT', 'SET', 'RES']:
            bit_op = {'BIT': 1, 'RES': 2, 'SET': 3}[mnemonic]
            b_val = self.eval_expr(a0, pc, global_scope) & 7
            if a1 in REG8_CODES:
                return [0xCB, (bit_op << 6) | (b_val << 3) | REG8_CODES[a1]], pc + 2, bank
            elif a1.startswith('(IX+') or a1.startswith('(IX-'):
                d = self.eval_expr(a1[4:-1], pc, global_scope) & 0xFF
                return [0xDD, 0xCB, d, (bit_op << 6) | (b_val << 3) | 6], pc + 4, bank
            elif a1.startswith('(IY+') or a1.startswith('(IY-'):
                d = self.eval_expr(a1[4:-1], pc, global_scope) & 0xFF
                return [0xFD, 0xCB, d, (bit_op << 6) | (b_val << 3) | 6], pc + 4, bank

        if mnemonic in ['INC', 'DEC']:
            op_bit = 0 if mnemonic == 'INC' else 1
            if a0 in REG8_CODES:
                return [0x04 | (REG8_CODES[a0] << 3) | op_bit], pc + 1, bank
            elif a0 in REG16_CODES:
                return [0x03 | (REG16_CODES[a0] << 4) | (op_bit << 3)], pc + 1, bank
            elif a0 == 'IX': return [0xDD, 0x23 if op_bit == 0 else 0x2B], pc + 2, bank
            elif a0 == 'IY': return [0xFD, 0x23 if op_bit == 0 else 0x2B], pc + 2, bank
            elif a0.startswith('(IX+') or a0.startswith('(IX-'):
                d = self.eval_expr(a0[4:-1], pc, global_scope) & 0xFF
                return [0xDD, 0x34 | op_bit, d], pc + 3, bank
            elif a0.startswith('(IY+') or a0.startswith('(IY-'):
                d = self.eval_expr(a0[4:-1], pc, global_scope) & 0xFF
                return [0xFD, 0x34 | op_bit, d], pc + 3, bank

        ALU_OPS = {'ADD': 0, 'ADC': 1, 'SUB': 2, 'SBC': 3, 'AND': 4, 'XOR': 5, 'OR': 6, 'CP': 7}
        if mnemonic in ALU_OPS:
            op = ALU_OPS[mnemonic]
            if mnemonic in ['ADD', 'ADC', 'SBC'] and a0 == 'HL' and a1 in REG16_CODES:
                if mnemonic == 'ADD':
                    return [0x09 | (REG16_CODES[a1] << 4)], pc + 1, bank
                elif mnemonic == 'ADC':
                    return [0xED, 0x4A | (REG16_CODES[a1] << 4)], pc + 2, bank
                elif mnemonic == 'SBC':
                    return [0xED, 0x42 | (REG16_CODES[a1] << 4)], pc + 2, bank
            if mnemonic == 'ADD' and a0 in ['IX', 'IY'] and a1 in ['BC', 'DE', a0, 'SP']:
                prefix = 0xDD if a0 == 'IX' else 0xFD
                code = {'BC': 0, 'DE': 1, a0: 2, 'SP': 3}[a1]
                return [prefix, 0x09 | (code << 4)], pc + 2, bank
            
            src = a1 if a1 else a0
            if src in REG8_CODES:
                return [0x80 | (op << 3) | REG8_CODES[src]], pc + 1, bank
            elif src.startswith('(IX+') or src.startswith('(IX-'):
                d = self.eval_expr(src[4:-1], pc, global_scope) & 0xFF
                return [0xDD, 0x86 | (op << 3), d], pc + 3, bank
            elif src.startswith('(IY+') or src.startswith('(IY-'):
                d = self.eval_expr(src[4:-1], pc, global_scope) & 0xFF
                return [0xFD, 0x86 | (op << 3), d], pc + 3, bank
            else:
                val = self.eval_expr(src, pc, global_scope) & 0xFF
                return [0xC6 | (op << 3), val], pc + 2, bank

        if mnemonic == 'IN':
            if a0 == 'A' and a1.startswith('(') and a1.endswith(')'):
                port = self.eval_expr(a1[1:-1], pc, global_scope) & 0xFF
                return [0xDB, port], pc + 2, bank
            elif a0 in REG8_CODES and a1 == '(C)':
                return [0xED, 0x40 | (REG8_CODES[a0] << 3)], pc + 2, bank
        if mnemonic == 'OUT':
            if a0.startswith('(') and a0.endswith(')') and a1 == 'A':
                port = self.eval_expr(a0[1:-1], pc, global_scope) & 0xFF
                return [0xD3, port], pc + 2, bank
            elif a0 == '(C)' and a1 in REG8_CODES:
                return [0xED, 0x41 | (REG8_CODES[a1] << 3)], pc + 2, bank

        if mnemonic == 'LDIR': return [0xED, 0xB0], pc + 2, bank
        if mnemonic == 'LDDR': return [0xED, 0xB8], pc + 2, bank
        if mnemonic == 'CPIR': return [0xED, 0xB1], pc + 2, bank
        if mnemonic == 'CPDR': return [0xED, 0xB9], pc + 2, bank

        if mnemonic == 'LD':
            if (a0.startswith('(IX+') or a0.startswith('(IX-')) and a1 not in REG8_CODES:
                d = self.eval_expr(a0[4:-1], pc, global_scope) & 0xFF
                n = self.eval_expr(a1, pc, global_scope) & 0xFF
                return [0xDD, 0x36, d, n], pc + 4, bank
            if (a0.startswith('(IY+') or a0.startswith('(IY-')) and a1 not in REG8_CODES:
                d = self.eval_expr(a0[4:-1], pc, global_scope) & 0xFF
                n = self.eval_expr(a1, pc, global_scope) & 0xFF
                return [0xFD, 0x36, d, n], pc + 4, bank
            if (a0.startswith('(IX+') or a0.startswith('(IX-')) and a1 in REG8_CODES:
                d = self.eval_expr(a0[4:-1], pc, global_scope) & 0xFF
                return [0xDD, 0x70 | REG8_CODES[a1], d], pc + 3, bank
            if (a0.startswith('(IY+') or a0.startswith('(IY-')) and a1 in REG8_CODES:
                d = self.eval_expr(a0[4:-1], pc, global_scope) & 0xFF
                return [0xFD, 0x70 | REG8_CODES[a1], d], pc + 3, bank
            if a0 in REG8_CODES and (a1.startswith('(IX+') or a1.startswith('(IX-')):
                d = self.eval_expr(a1[4:-1], pc, global_scope) & 0xFF
                return [0xDD, 0x46 | (REG8_CODES[a0] << 3), d], pc + 3, bank
            if a0 in REG8_CODES and (a1.startswith('(IY+') or a1.startswith('(IY-')):
                d = self.eval_expr(a1[4:-1], pc, global_scope) & 0xFF
                return [0xFD, 0x46 | (REG8_CODES[a0] << 3), d], pc + 3, bank

            if a0 in REG8_CODES and a1 in REG8_CODES:
                return [0x40 | (REG8_CODES[a0] << 3) | REG8_CODES[a1]], pc + 1, bank
            if a0 in REG8_CODES and a0 != '(HL)':
                val = self.eval_expr(a1, pc, global_scope) & 0xFF
                return [0x06 | (REG8_CODES[a0] << 3), val], pc + 2, bank
            if a0 == '(HL)':
                val = self.eval_expr(a1, pc, global_scope) & 0xFF
                return [0x36, val], pc + 2, bank

            if a0 in REG16_CODES:
                val = self.eval_expr(a1, pc, global_scope) & 0xFFFF
                return [0x01 | (REG16_CODES[a0] << 4), val & 0xFF, (val >> 8) & 0xFF], pc + 3, bank
            if a0 == 'IX':
                val = self.eval_expr(a1, pc, global_scope) & 0xFFFF
                return [0xDD, 0x21, val & 0xFF, (val >> 8) & 0xFF], pc + 4, bank
            if a0 == 'IY':
                val = self.eval_expr(a1, pc, global_scope) & 0xFFFF
                return [0xFD, 0x21, val & 0xFF, (val >> 8) & 0xFF], pc + 4, bank

            if a0 == '(BC)' and a1 == 'A': return [0x02], pc + 1, bank
            if a0 == '(DE)' and a1 == 'A': return [0x12], pc + 1, bank
            if a0 == 'A' and a1 == '(BC)': return [0x0A], pc + 1, bank
            if a0 == 'A' and a1 == '(DE)': return [0x1A], pc + 1, bank

            if a0.startswith('(') and a0.endswith(')') and a1 == 'HL':
                addr = self.eval_expr(a0[1:-1], pc, global_scope) & 0xFFFF
                return [0x22, addr & 0xFF, (addr >> 8) & 0xFF], pc + 3, bank
            if a0 == 'HL' and a1.startswith('(') and a1.endswith(')'):
                addr = self.eval_expr(a1[1:-1], pc, global_scope) & 0xFFFF
                return [0x2A, addr & 0xFF, (addr >> 8) & 0xFF], pc + 3, bank

            if a0.startswith('(') and a0.endswith(')') and a1 == 'A':
                addr = self.eval_expr(a0[1:-1], pc, global_scope) & 0xFFFF
                return [0x32, addr & 0xFF, (addr >> 8) & 0xFF], pc + 3, bank
            if a0 == 'A' and a1.startswith('(') and a1.endswith(')'):
                addr = self.eval_expr(a1[1:-1], pc, global_scope) & 0xFFFF
                return [0x3A, addr & 0xFF, (addr >> 8) & 0xFF], pc + 3, bank

            if a0.startswith('(') and a0.endswith(')') and a1 in REG16_CODES:
                addr = self.eval_expr(a0[1:-1], pc, global_scope) & 0xFFFF
                return [0xED, 0x43 | (REG16_CODES[a1] << 4), addr & 0xFF, (addr >> 8) & 0xFF], pc + 4, bank
            if a0 in REG16_CODES and a1.startswith('(') and a1.endswith(')'):
                addr = self.eval_expr(a1[1:-1], pc, global_scope) & 0xFFFF
                return [0xED, 0x4B | (REG16_CODES[a0] << 4), addr & 0xFF, (addr >> 8) & 0xFF], pc + 4, bank

            if a0 == 'SP' and a1 == 'HL': return [0xF9], pc + 1, bank

        self.errors.append(f"Unrecognized instruction: {mnemonic} {args} at PC=${pc:04X}")
        return [], pc, bank

    def parse_line_struct(self, line, global_scope):
        if ';' in line:
            line = line[:line.find(';')]
        line = line.strip()
        if not line: return None, None, global_scope

        label = None
        if ':' in line:
            parts = line.split(':', 1)
            lbl_candidate = parts[0].strip()
            if lbl_candidate.startswith('.'):
                label = f"{global_scope}{lbl_candidate}".upper()
            elif re.match(r'^[A-Za-z_][A-Za-z0-9_]*$', lbl_candidate):
                label = lbl_candidate.upper()
                global_scope = lbl_candidate.upper()
            line = parts[1].strip()

        if not line:
            return label, None, global_scope

        if ' EQU ' in line.upper() or ' = ' in line:
            parts = re.split(r'\s+EQU\s+|\s*=\s*', line, flags=re.IGNORECASE)
            sym = parts[0].strip().upper()
            if sym.startswith('.'): sym = f"{global_scope}{sym}"
            return label, ('EQU', (sym, parts[1].strip())), global_scope

        tokens = line.split(None, 1)
        mnemonic = tokens[0].upper()
        args = tokens[1].strip() if len(tokens) > 1 else ""
        return label, (mnemonic, args), global_scope

    def assemble(self, main_source):
        lines = self.parse_file(main_source)
        print(f"Total source lines: {len(lines)}")
        
        # Pass 1: Symbol resolution
        self.pass_num = 1
        global_scope = ""
        pc = 0x4000
        bank = 0
        for line in lines:
            label, stmt, global_scope = self.parse_line_struct(line, global_scope)
            if label:
                self.symbols[label] = pc
            if stmt:
                mnem, args = stmt
                if mnem == 'EQU':
                    sym, expr = args
                    val = self.eval_expr(expr, pc, global_scope)
                    self.symbols[sym] = val
                else:
                    _, pc, bank = self.assemble_instruction(mnem, args, pc, bank, global_scope)

        # Pass 2: Binary generation
        self.pass_num = 2
        global_scope = ""
        self.banks = {i: bytearray(16384) for i in range(8)}
        self.bank_ptrs = {i: 0 for i in range(8)}
        pc = 0x4000
        bank = 0
        
        for line in lines:
            label, stmt, global_scope = self.parse_line_struct(line, global_scope)
            if stmt:
                mnem, args = stmt
                if mnem != 'EQU':
                    bytes_out, pc, bank = self.assemble_instruction(mnem, args, pc, bank, global_scope)
                    if bytes_out:
                        ptr = self.bank_ptrs[bank]
                        if ptr + len(bytes_out) > 16384:
                            self.errors.append(f"Bank {bank} overflow: {ptr + len(bytes_out)} > 16384 bytes")
                        else:
                            for b in bytes_out:
                                self.banks[bank][ptr] = b
                                ptr += 1
                            self.bank_ptrs[bank] = ptr

        if self.errors:
            print(f"Assembly errors ({len(self.errors)}):")
            for err in self.errors[:25]:
                print(f"  {err}")
            return None

        rom_data = bytearray()
        for i in range(8):
            rom_data.extend(self.banks[i])
            print(f"Bank {i}: {self.bank_ptrs[i]} / 16384 bytes used ({self.bank_ptrs[i]*100//16384}%)")
            
        return rom_data

def build_rom(src_main, out_rom):
    asm = Z80Assembler(base_dir=os.path.dirname(src_main) or ".")
    rom = asm.assemble(os.path.basename(src_main))
    if rom:
        with open(out_rom, "wb") as f:
            f.write(rom)
        print(f"Successfully generated {out_rom} ({len(rom)} bytes, 128KB MegaROM).")
        return True
    return False

if __name__ == "__main__":
    if len(sys.argv) > 2:
        build_rom(sys.argv[1], sys.argv[2])
    else:
        print("Usage: python3 z80_assembler.py src/main.asm tower.rom")
