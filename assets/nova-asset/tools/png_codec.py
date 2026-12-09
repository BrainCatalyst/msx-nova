#!/usr/bin/env python3
"""
Pure-Python PNG codec (zero external dependencies).
Supports reading PNGs (color types 0, 2, 3, 4, 6; bit depths 1, 2, 4, 8)
and writing:
  - 16-color indexed transparent PNG (color_type=3, bit_depth=8, PLTE + tRNS)
  - 32-bit RGBA PNG (for preview sheets)
"""

import struct
import zlib
from typing import List, Optional, Tuple

PNG_SIG = b"\x89PNG\r\n\x1a\n"


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _make_chunk(chunk_type: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(chunk_type)
    crc = zlib.crc32(data, crc) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + chunk_type + data + struct.pack(">I", crc)


def read_png_rgba(path: str) -> Tuple[int, int, List[List[Tuple[int, int, int, int]]]]:
    """Read any standard non-interlaced PNG and return (width, height, pixels[y][x]=(r,g,b,a))."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != PNG_SIG:
        raise ValueError(f"Not a valid PNG file: {path}")

    pos = 8
    width = height = bit_depth = color_type = interlace = 0
    plte: List[Tuple[int, int, int]] = []
    trns: Optional[bytes] = None
    idat = bytearray()

    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, comp, filt, interlace = struct.unpack(
                ">IIBBBBB", chunk
            )
            if interlace != 0:
                raise ValueError("Interlaced PNG is not supported.")
            if bit_depth not in (1, 2, 4, 8):
                raise ValueError(f"Unsupported bit depth: {bit_depth}")
        elif ctype == b"PLTE":
            plte = [(chunk[i], chunk[i + 1], chunk[i + 2]) for i in range(0, len(chunk), 3)]
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break

    channels_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    channels = channels_map[color_type]
    bits_per_pixel = channels * bit_depth
    stride = (width * bits_per_pixel + 7) // 8
    bpp = max(1, bits_per_pixel // 8)

    raw = zlib.decompress(bytes(idat))
    recon = bytearray(height * stride)
    for y in range(height):
        row_start = y * (stride + 1)
        ft = raw[row_start]
        row = raw[row_start + 1 : row_start + 1 + stride]
        out_base = y * stride
        prev_base = (y - 1) * stride
        for x in range(stride):
            a = recon[out_base + x - bpp] if x >= bpp else 0
            b = recon[prev_base + x] if y > 0 else 0
            c = recon[prev_base + x - bpp] if (x >= bpp and y > 0) else 0
            val = row[x]
            if ft == 0:
                p = val
            elif ft == 1:
                p = (val + a) & 0xFF
            elif ft == 2:
                p = (val + b) & 0xFF
            elif ft == 3:
                p = (val + ((a + b) >> 1)) & 0xFF
            elif ft == 4:
                p = (val + _paeth(a, b, c)) & 0xFF
            else:
                raise ValueError(f"Unsupported PNG filter type: {ft}")
            recon[out_base + x] = p

    pixels: List[List[Tuple[int, int, int, int]]] = []
    for y in range(height):
        row_px: List[Tuple[int, int, int, int]] = []
        base = y * stride
        if color_type == 6:  # RGBA 8-bit
            for x in range(width):
                i = base + x * 4
                row_px.append((recon[i], recon[i + 1], recon[i + 2], recon[i + 3]))
        elif color_type == 2:  # RGB 8-bit
            trns_rgb = struct.unpack(">HHH", trns) if trns and len(trns) >= 6 else None
            for x in range(width):
                i = base + x * 3
                r, g, b = recon[i], recon[i + 1], recon[i + 2]
                a = 0 if (trns_rgb and (r, g, b) == trns_rgb) else 255
                row_px.append((r, g, b, a))
        elif color_type == 3:  # Indexed
            mask = (1 << bit_depth) - 1
            ppb = 8 // bit_depth
            for x in range(width):
                byte_val = recon[base + (x // ppb)]
                shift = 8 - bit_depth * ((x % ppb) + 1)
                idx = (byte_val >> shift) & mask
                r, g, b = plte[idx] if idx < len(plte) else (0, 0, 0)
                a = trns[idx] if (trns and idx < len(trns)) else 255
                row_px.append((r, g, b, a))
        elif color_type == 0:  # Grayscale
            mask = (1 << bit_depth) - 1
            ppb = 8 // bit_depth
            scale = 255 // mask
            trns_g = struct.unpack(">H", trns)[0] if trns and len(trns) >= 2 else None
            for x in range(width):
                byte_val = recon[base + (x // ppb)]
                shift = 8 - bit_depth * ((x % ppb) + 1)
                g_raw = (byte_val >> shift) & mask
                g = g_raw * scale
                a = 0 if (trns_g is not None and g_raw == trns_g) else 255
                row_px.append((g, g, g, a))
        elif color_type == 4:  # Grayscale + Alpha
            for x in range(width):
                i = base + x * 2
                g, a = recon[i], recon[i + 1]
                row_px.append((g, g, g, a))
        pixels.append(row_px)

    return width, height, pixels


def read_png_indexed(path: str) -> Tuple[int, int, List[List[int]], List[Tuple[int, int, int]]]:
    """Read an indexed PNG directly and return (width, height, indices[y][x], palette)."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != PNG_SIG:
        raise ValueError(f"Not a valid PNG file: {path}")

    pos = 8
    width = height = bit_depth = color_type = 0
    plte: List[Tuple[int, int, int]] = []
    idat = bytearray()

    while pos < len(data):
        length, ctype = struct.unpack(">I4s", data[pos : pos + 8])
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type = struct.unpack(">IIBB", chunk[:10])
            if color_type != 3:
                raise ValueError(f"Expected indexed PNG (color_type=3), got {color_type}")
        elif ctype == b"PLTE":
            plte = [(chunk[i], chunk[i + 1], chunk[i + 2]) for i in range(0, len(chunk), 3)]
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break

    stride = (width * bit_depth + 7) // 8
    raw = zlib.decompress(bytes(idat))
    recon = bytearray(height * stride)
    for y in range(height):
        row_start = y * (stride + 1)
        ft = raw[row_start]
        row = raw[row_start + 1 : row_start + 1 + stride]
        out_base = y * stride
        prev_base = (y - 1) * stride
        for x in range(stride):
            a = recon[out_base + x - 1] if x >= 1 else 0
            b = recon[prev_base + x] if y > 0 else 0
            c = recon[prev_base + x - 1] if (x >= 1 and y > 0) else 0
            val = row[x]
            if ft == 0:
                p = val
            elif ft == 1:
                p = (val + a) & 0xFF
            elif ft == 2:
                p = (val + b) & 0xFF
            elif ft == 3:
                p = (val + ((a + b) >> 1)) & 0xFF
            elif ft == 4:
                p = (val + _paeth(a, b, c)) & 0xFF
            else:
                raise ValueError(f"Unsupported filter type: {ft}")
            recon[out_base + x] = p

    mask = (1 << bit_depth) - 1
    ppb = 8 // bit_depth
    indices: List[List[int]] = []
    for y in range(height):
        base = y * stride
        row_idx = []
        for x in range(width):
            byte_val = recon[base + (x // ppb)]
            shift = 8 - bit_depth * ((x % ppb) + 1)
            row_idx.append((byte_val >> shift) & mask)
        indices.append(row_idx)
    return width, height, indices, plte


def write_png_indexed16(
    path: str,
    indices: List[List[int]],
    palette: List[Tuple[int, int, int]],
    transparent_index: int = 0,
) -> None:
    """
    Write a 16-color indexed transparent PNG (color_type=3, bit_depth=8).
    Palette must have 16 RGB entries (0..15). Index 0 is transparent via tRNS.
    """
    height = len(indices)
    width = len(indices[0]) if height else 0
    if len(palette) != 16:
        raise ValueError("Palette must contain exactly 16 RGB tuples.")

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 3, 0, 0, 0)
    plte_bytes = bytearray()
    for r, g, b in palette:
        plte_bytes.extend((r, g, b))

    trns_bytes = bytes(0 if i == transparent_index else 255 for i in range(16))

    raw = bytearray()
    for row in indices:
        raw.append(0)  # filter type 0 (None)
        raw.extend(max(0, min(15, idx)) for idx in row)

    compressed = zlib.compress(bytes(raw), level=9)

    with open(path, "wb") as f:
        f.write(PNG_SIG)
        f.write(_make_chunk(b"IHDR", ihdr))
        f.write(_make_chunk(b"PLTE", bytes(plte_bytes)))
        f.write(_make_chunk(b"tRNS", trns_bytes))
        f.write(_make_chunk(b"IDAT", compressed))
        f.write(_make_chunk(b"IEND", b""))


def write_png_rgba(
    path: str,
    pixels: List[List[Tuple[int, int, int, int]]],
) -> None:
    """Write a 32-bit RGBA PNG (used for zoomed comparison sheets)."""
    height = len(pixels)
    width = len(pixels[0]) if height else 0
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)

    raw = bytearray()
    for row in pixels:
        raw.append(0)
        for r, g, b, a in row:
            raw.extend((r, g, b, a))

    compressed = zlib.compress(bytes(raw), level=6)
    with open(path, "wb") as f:
        f.write(PNG_SIG)
        f.write(_make_chunk(b"IHDR", ihdr))
        f.write(_make_chunk(b"IDAT", compressed))
        f.write(_make_chunk(b"IEND", b""))
