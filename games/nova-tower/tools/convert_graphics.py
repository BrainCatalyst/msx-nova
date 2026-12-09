#!/usr/bin/env python3
"""
Convert original Tower of the Sorcerer tiles (Chtable.oz / BMP)
into MSX SCREEN 2 format (Pattern Generator Table + Color Table).

MSX SCREEN 2 Tile Format:
- Each game tile is 16x16 pixels = 2x2 characters (8x8 pixels each).
- TMS9918 color limitation: each 8-pixel horizontal line within an 8x8 character can have at most 2 colors (FG and BG).
- Palette: 16 standard MSX colors.
"""

import os
import struct

# Standard MSX TMS9918 16-color RGB palette (approximate RGB values)
TMS9918_PALETTE = [
    (0, 0, 0),        # 0: Transparent (Black)
    (0, 0, 0),        # 1: Black
    (33, 200, 66),    # 2: Medium Green
    (94, 220, 120),   # 3: Light Green
    (84, 85, 237),    # 4: Dark Blue
    (125, 118, 252),  # 5: Light Blue
    (212, 82, 77),    # 6: Dark Red
    (66, 235, 245),   # 7: Cyan
    (252, 85, 84),    # 8: Medium Red
    (255, 121, 120),  # 9: Light Red
    (212, 193, 77),   # 10: Dark Yellow
    (230, 206, 128),  # 11: Light Yellow
    (33, 176, 59),    # 12: Dark Green
    (201, 91, 186),   # 13: Magenta
    (204, 204, 204),  # 14: Gray
    (255, 255, 255),  # 15: White
]

def color_distance_sq(c1, c2):
    return (c1[0]-c2[0])**2 + (c1[1]-c2[1])**2 + (c1[2]-c2[2])**2

def match_msx_color(rgb):
    # Ignore color 0 (transparent) during direct color matching -> 1..15
    best_idx = 1
    best_dist = color_distance_sq(rgb, TMS9918_PALETTE[1])
    for idx in range(2, 16):
        d = color_distance_sq(rgb, TMS9918_PALETTE[idx])
        if d < best_dist:
            best_dist = d
            best_idx = idx
    return best_idx

def load_bmp(filepath):
    with open(filepath, 'rb') as f:
        data = f.read()
    
    width, height = struct.unpack_from('<ii', data, 18)
    bpp = struct.unpack_from('<h', data, 28)[0]
    offset = struct.unpack_from('<I', data, 10)[0]
    
    # Read color palette if 8bpp
    palette = []
    if bpp == 8:
        for i in range(256):
            b, g, r, _ = struct.unpack_from('4B', data, 54 + i*4)
            palette.append((r, g, b))
    
    pixels = []
    # BMP is stored bottom-to-top
    row_size = ((width * bpp + 31) // 32) * 4
    for y in range(height - 1, -1, -1):
        row_offset = offset + y * row_size
        row_pixels = []
        for x in range(width):
            if bpp == 8:
                pal_idx = data[row_offset + x]
                row_pixels.append(palette[pal_idx])
            elif bpp == 24:
                b, g, r = struct.unpack_from('3B', data, row_offset + x*3)
                row_pixels.append((r, g, b))
        pixels.append(row_pixels)
    
    return width, height, pixels

def convert_8x8_to_msx(pixels_8x8):
    """
    Convert an 8x8 RGB block to 8 bytes pattern and 8 bytes color.
    Enforces MSX SCREEN 2 restriction: max 2 colors per line.
    """
    pattern_bytes = []
    color_bytes = []
    
    for row in range(8):
        line_rgb = pixels_8x8[row]
        msx_colors = [match_msx_color(rgb) for rgb in line_rgb]
        
        # Count frequencies
        freq = {}
        for c in msx_colors:
            freq[c] = freq.get(c, 0) + 1
        
        sorted_colors = sorted(freq.keys(), key=lambda c: freq[c], reverse=True)
        if len(sorted_colors) == 1:
            fg = sorted_colors[0]
            bg = 1 # Black
        else:
            fg = sorted_colors[0]
            bg = sorted_colors[1]
        
        # Build 8-bit pattern
        pat = 0
        for x in range(8):
            c = msx_colors[x]
            # Match closer to fg or bg
            dfg = color_distance_sq(line_rgb[x], TMS9918_PALETTE[fg])
            dbg = color_distance_sq(line_rgb[x], TMS9918_PALETTE[bg])
            if dfg <= dbg:
                pat |= (1 << (7 - x))
        
        col = (fg << 4) | (bg & 0x0F)
        pattern_bytes.append(pat)
        color_bytes.append(col)
        
    return bytes(pattern_bytes), bytes(color_bytes)

def convert_tile_16x16_from_image(img_pixels, tx, ty, src_tile_size=32):
    """
    Extract a 16x16 tile (downsampled from 32x32 if src_tile_size=32)
    and return 4 characters (TL, TR, BL, BR) patterns and colors.
    """
    tile_16 = []
    for y in range(16):
        row = []
        for x in range(16):
            if src_tile_size == 32:
                sx = tx * 32 + x * 2
                sy = ty * 32 + y * 2
                row.append(img_pixels[sy][sx])
            else:
                sx = tx * 16 + x
                sy = ty * 16 + y
                row.append(img_pixels[sy][sx])
        tile_16.append(row)
    
    chars = []
    for cy in [0, 8]:
        for cx in [0, 8]:
            blk_8x8 = [tile_16[cy + r][cx : cx + 8] for r in range(8)]
            pat, col = convert_8x8_to_msx(blk_8x8)
            chars.append((pat, col))
            
    return chars

def convert_chtable(src_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    w, h, pixels = load_bmp(src_path)
    print(f"Loaded {src_path}: {w}x{h}")
    
    cols = w // 32
    rows = h // 32
    total_tiles = cols * rows
    print(f"Converting {total_tiles} tiles ({cols}x{rows})...")
    
    all_patterns = bytearray()
    all_colors = bytearray()
    
    for tid in range(total_tiles):
        tx = tid % cols
        ty = tid // cols
        chars = convert_tile_16x16_from_image(pixels, tx, ty, src_tile_size=32)
        for pat, col in chars:
            all_patterns.extend(pat)
            all_colors.extend(col)
            
    with open(os.path.join(out_dir, "tiles_pattern.bin"), "wb") as f:
        f.write(all_patterns)
    with open(os.path.join(out_dir, "tiles_color.bin"), "wb") as f:
        f.write(all_colors)
        
    print(f"Generated tiles_pattern.bin ({len(all_patterns)} bytes) and tiles_color.bin ({len(all_colors)} bytes).")

if __name__ == "__main__":
    convert_chtable("original_game/data/Chtable.oz", "build/assets")
