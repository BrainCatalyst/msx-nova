#!/usr/bin/env python3
"""
Stage B: MSX Graphic DB (16-color indexed PNG) -> Game-Ready Code Exporter
Output formats (--format):
  - c   : C const unsigned char array (.h / .c)
  - asm : Z80 Assembler DB statements (.asm / .inc)
  - bin : Raw binary (.bin)

Encoding modes (--encode):
  - mono     : 1bpp (1px = 1bit, MSB first). 10x10 / 12x12 padded to 2 bytes/row (16-bit).
  - msx1-bg  : 8x8 tile-ordered PGT (1bpp) + Color Table (fg<<4 | bg per row).
               For 10x10 / 12x12 custom engine: 2 bytes/row 1bpp + 1 color byte/row.
  - msx1-spr : 1bpp hardware sprite pattern(s).
               - 8x8   : 8 bytes linear
               - 16x16 : 32 bytes in TMS9918A 16x16 quadrant order (TL, BL, TR, BR)
               - 10x10 / 12x12 : 2 bytes/row padded (custom engine)
               Supports automatic multi-color layer splitting (1 layer per opaque color).
  - msx2     : SCREEN 5 4bpp linear packed pixels (1 byte = 2 horizontal pixels: left<<4 | right).
               10x10 -> 5 bytes/row (50B), 12x12 -> 6 bytes/row (72B), 16x16 -> 8 bytes/row (128B).
"""

import argparse
import os
import re
import sys
from typing import Dict, List, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from msx_palette import TMS9918A_NAMES
from png_codec import read_png_indexed


def sanitize_symbol(name: str) -> str:
    sym = re.sub(r"[^A-Za-z0-9_]", "_", name)
    if sym and sym[0].isdigit():
        sym = "_" + sym
    return sym


def pack_1bpp_row(bits: List[int]) -> bytes:
    """Pack bit list (0/1) MSB-first into ceil(len/8) bytes (right-padded with 0)."""
    out = bytearray()
    for i in range(0, len(bits), 8):
        b = 0
        for bit_idx in range(8):
            if i + bit_idx < len(bits) and bits[i + bit_idx]:
                b |= 1 << (7 - bit_idx)
        out.append(b)
    return bytes(out)


def encode_mono(indices: List[List[int]]) -> List[Tuple[str, bytes, str]]:
    h = len(indices)
    w = len(indices[0]) if h else 0
    buf = bytearray()
    for y in range(h):
        bits = [1 if c != 0 else 0 for c in indices[y]]
        buf.extend(pack_1bpp_row(bits))
    bpr = (w + 7) // 8
    note = f"mono 1bpp {w}x{h} ({bpr} bytes/row, total {len(buf)} bytes)"
    return [("", bytes(buf), note)]


def encode_msx1_bg(indices: List[List[int]]) -> List[Tuple[str, bytes, str]]:
    h = len(indices)
    w = len(indices[0]) if h else 0
    pgt = bytearray()
    ct = bytearray()

    if w % 8 == 0 and h % 8 == 0:
        # Standard TMS9918A 8x8 tile order (row-major tiles)
        for ty in range(0, h, 8):
            for tx in range(0, w, 8):
                for dy in range(8):
                    row = indices[ty + dy][tx : tx + 8]
                    uniq = sorted(set(row))
                    if len(uniq) == 1:
                        fg, bg = (uniq[0], 0) if uniq[0] != 0 else (0, 0)
                    else:
                        bg = 0 if 0 in uniq else uniq[0]
                        fg_candidates = [c for c in uniq if c != bg]
                        fg = fg_candidates[0]
                    bits = [1 if c == fg and fg != bg else 0 for c in row]
                    pgt.extend(pack_1bpp_row(bits))
                    ct.append(((fg & 0x0F) << 4) | (bg & 0x0F))
        tiles = (w // 8) * (h // 8)
        return [
            ("_pgt", bytes(pgt), f"msx1-bg PGT {w}x{h} ({tiles} tiles, {len(pgt)} bytes)"),
            ("_ct", bytes(ct), f"msx1-bg Color Table {w}x{h} ({len(ct)} bytes)"),
        ]
    else:
        # Non-multiple of 8 (e.g., 10x10, 12x12 custom engine): 2 bytes/row 1bpp + 1 color byte/row
        for y in range(h):
            row = indices[y]
            uniq = sorted(set(row))
            if len(uniq) == 1:
                fg, bg = (uniq[0], 0) if uniq[0] != 0 else (0, 0)
            else:
                bg = 0 if 0 in uniq else uniq[0]
                fg_candidates = [c for c in uniq if c != bg]
                fg = fg_candidates[0]
            bits = [1 if c == fg and fg != bg else 0 for c in row]
            pgt.extend(pack_1bpp_row(bits))
            ct.append(((fg & 0x0F) << 4) | (bg & 0x0F))
        bpr = (w + 7) // 8
        return [
            ("_pgt", bytes(pgt), f"msx1-bg custom {w}x{h} PGT ({bpr} bytes/row, {len(pgt)} bytes)"),
            ("_ct", bytes(ct), f"msx1-bg custom {w}x{h} Color Table ({len(ct)} bytes)"),
        ]


def _encode_16x16_quadrants(bit_grid: List[List[int]]) -> bytes:
    """TMS9918A 16x16 hardware sprite order: TL(8x8), BL(8x8), TR(8x8), BR(8x8)."""
    out = bytearray()
    for qx, qy in ((0, 0), (0, 8), (8, 0), (8, 8)):
        for dy in range(8):
            out.extend(pack_1bpp_row(bit_grid[qy + dy][qx : qx + 8]))
    return bytes(out)


def encode_msx1_spr(
    indices: List[List[int]], split_layers: bool = True
) -> List[Tuple[str, bytes, str]]:
    h = len(indices)
    w = len(indices[0]) if h else 0
    opaque_colors = sorted({c for row in indices for c in row if c != 0})
    if not opaque_colors:
        opaque_colors = [15]

    layers = opaque_colors if split_layers else [opaque_colors[0]]
    results: List[Tuple[str, bytes, str]] = []

    for layer_idx, color in enumerate(layers):
        if split_layers:
            bit_grid = [[1 if c == color else 0 for c in row] for row in indices]
        else:
            bit_grid = [[1 if c != 0 else 0 for c in row] for row in indices]

        if w == 16 and h == 16:
            data = _encode_16x16_quadrants(bit_grid)
            layout = "TMS9918A 16x16 quadrant order"
        else:
            buf = bytearray()
            for row in bit_grid:
                buf.extend(pack_1bpp_row(row))
            data = bytes(buf)
            layout = f"linear {(w + 7) // 8} bytes/row"

        cname = TMS9918A_NAMES.get(color, str(color))
        suffix = f"_l{layer_idx}_c{color:02d}" if len(layers) > 1 else f"_c{color:02d}"
        note = f"msx1-spr {w}x{h} color={color} ({cname}), {layout}, {len(data)} bytes"
        results.append((suffix, data, note))

    return results


def encode_msx2_4bpp(indices: List[List[int]]) -> List[Tuple[str, bytes, str]]:
    """MSX2 SCREEN 5 4bpp linear packed pixels (1 byte = 2px: left<<4 | right)."""
    h = len(indices)
    w = len(indices[0]) if h else 0
    buf = bytearray()
    for y in range(h):
        row = indices[y]
        for x in range(0, w, 2):
            left = row[x] & 0x0F
            right = (row[x + 1] & 0x0F) if (x + 1 < w) else 0
            buf.append((left << 4) | right)
    bpr = (w + 1) // 2
    note = f"msx2 SCREEN 5 4bpp {w}x{h} ({bpr} bytes/row, total {len(buf)} bytes)"
    return [("", bytes(buf), note)]


def format_c(symbol: str, chunks: List[Tuple[str, bytes, str]], bytes_per_line: int = 16) -> str:
    lines = []
    for suffix, data, note in chunks:
        sym = symbol + suffix
        lines.append(f"/* {note} */")
        lines.append(f"const unsigned char {sym}[{len(data)}] = {{")
        for i in range(0, len(data), bytes_per_line):
            seg = data[i : i + bytes_per_line]
            hex_str = ", ".join(f"0x{b:02X}" for b in seg)
            comma = "," if (i + bytes_per_line) < len(data) else ""
            lines.append(f"    {hex_str}{comma}")
        lines.append("};")
        lines.append("")
    return "\n".join(lines)


def format_asm(
    symbol: str,
    chunks: List[Tuple[str, bytes, str]],
    hex_style: str = "dollar",
    bytes_per_line: int = 8,
) -> str:
    def fmt_b(b: int) -> str:
        if hex_style == "dollar":
            return f"${b:02X}"
        if hex_style == "0x":
            return f"0x{b:02X}"
        return f"0{b:02X}h"

    lines = []
    for suffix, data, note in chunks:
        sym = symbol + suffix
        lines.append(f"; {note}")
        lines.append(f"{sym}:")
        for i in range(0, len(data), bytes_per_line):
            seg = data[i : i + bytes_per_line]
            lines.append("    DB " + ", ".join(fmt_b(b) for b in seg))
        lines.append("")
    return "\n".join(lines)


def export_asset(
    src_path: str,
    encode_mode: str,
    out_format: str,
    out_path: str,
    symbol: str = "",
    split_layers: bool = True,
    asm_hex: str = "dollar",
) -> Dict[str, object]:
    w, h, indices, _ = read_png_indexed(src_path)
    if not symbol:
        symbol = sanitize_symbol(os.path.splitext(os.path.basename(src_path))[0])

    if encode_mode == "mono":
        chunks = encode_mono(indices)
    elif encode_mode == "msx1-bg":
        chunks = encode_msx1_bg(indices)
    elif encode_mode == "msx1-spr":
        chunks = encode_msx1_spr(indices, split_layers=split_layers)
    elif encode_mode == "msx2":
        chunks = encode_msx2_4bpp(indices)
    else:
        raise ValueError(f"Unsupported encode mode: {encode_mode}")

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    if out_format == "bin":
        combined = b"".join(d for _, d, _ in chunks)
        with open(out_path, "wb") as f:
            f.write(combined)
        total_bytes = len(combined)
    elif out_format == "c":
        text = format_c(symbol, chunks)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
        total_bytes = sum(len(d) for _, d, _ in chunks)
    elif out_format == "asm":
        text = format_asm(symbol, chunks, hex_style=asm_hex)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(text)
        total_bytes = sum(len(d) for _, d, _ in chunks)
    else:
        raise ValueError(f"Unsupported format: {out_format}")

    return {
        "src": src_path,
        "out": out_path,
        "symbol": symbol,
        "size": f"{w}x{h}",
        "encode": encode_mode,
        "format": out_format,
        "chunks": [(s, len(d), n) for s, d, n in chunks],
        "total_bytes": total_bytes,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Stage B: Export MSX DB 16-color indexed PNG to C / Z80 ASM / BIN."
    )
    parser.add_argument("inputs", nargs="+", help="Input DB PNG file(s) or directory")
    parser.add_argument(
        "--encode",
        choices=["mono", "msx1-bg", "msx1-spr", "msx2"],
        required=True,
        help="Target MSX encoding format",
    )
    parser.add_argument("--format", choices=["c", "asm", "bin"], default="c")
    parser.add_argument("--out", required=True, help="Output file path (or directory for bin/multi)")
    parser.add_argument("--symbol", default="", help="Override C/ASM symbol name (single file)")
    parser.add_argument("--no-split-layers", action="store_true", help="Do not split msx1-spr by color")
    parser.add_argument("--asm-hex", choices=["dollar", "0x", "h"], default="dollar")
    args = parser.parse_args()

    # Collect PNG files
    pngs: List[str] = []
    for p in args.inputs:
        if os.path.isdir(p):
            for root, _, files in os.walk(p):
                for fn in sorted(files):
                    if fn.lower().endswith(".png"):
                        pngs.append(os.path.join(root, fn))
        else:
            pngs.append(p)

    if not pngs:
        raise SystemExit("No PNG files found.")

    if len(pngs) == 1 and not os.path.isdir(args.out):
        rep = export_asset(
            src_path=pngs[0],
            encode_mode=args.encode,
            out_format=args.format,
            out_path=args.out,
            symbol=args.symbol,
            split_layers=not args.no_split_layers,
            asm_hex=args.asm_hex,
        )
        print(f"[Stage B] {rep['out']} ({rep['encode']}, {rep['total_bytes']} bytes)")
        for s, sz, note in rep["chunks"]:
            print(f"  - {rep['symbol']}{s}: {note}")
        return

    # Multi-file bundle for C / ASM into a single header/include file, or per-file .bin in out dir
    if args.format in ("c", "asm") and not os.path.isdir(args.out):
        parts = []
        total = 0
        for p in pngs:
            w, h, indices, _ = read_png_indexed(p)
            sym = sanitize_symbol(os.path.splitext(os.path.basename(p))[0])
            if args.encode == "mono":
                chunks = encode_mono(indices)
            elif args.encode == "msx1-bg":
                chunks = encode_msx1_bg(indices)
            elif args.encode == "msx1-spr":
                chunks = encode_msx1_spr(indices, split_layers=not args.no_split_layers)
            else:
                chunks = encode_msx2_4bpp(indices)
            total += sum(len(d) for _, d, _ in chunks)
            if args.format == "c":
                parts.append(format_c(sym, chunks))
            else:
                parts.append(format_asm(sym, chunks, hex_style=args.asm_hex))
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            if args.format == "c":
                f.write("/* Auto-generated by MSX Graphic Pipeline Stage B */\n\n")
            else:
                f.write("; Auto-generated by MSX Graphic Pipeline Stage B\n\n")
            f.write("\n".join(parts))
        print(f"[Stage B] Bundled {len(pngs)} assets -> {args.out} ({args.encode}, {total} bytes)")
    else:
        os.makedirs(args.out, exist_ok=True)
        ext = {"c": ".h", "asm": ".asm", "bin": ".bin"}[args.format]
        for p in pngs:
            stem = os.path.splitext(os.path.basename(p))[0]
            out_file = os.path.join(args.out, stem + ext)
            rep = export_asset(
                src_path=p,
                encode_mode=args.encode,
                out_format=args.format,
                out_path=out_file,
                split_layers=not args.no_split_layers,
                asm_hex=args.asm_hex,
            )
            print(f"[Stage B] {rep['out']} ({rep['total_bytes']} bytes)")


if __name__ == "__main__":
    main()
