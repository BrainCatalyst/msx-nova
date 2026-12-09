#!/usr/bin/env python3
"""
Exact 50-Floor PNG Map Renderer with Accurate Palette Index 0 Transparency.
Renders all 50 floors (1F to 50F) into pixel-perfect PNG images.
"""

import os
import struct
import zlib
import json
import shutil

def write_png(filepath, width, height, rgb_pixels):
    raw_data = bytearray()
    for y in range(height):
        raw_data.append(0)
        row = rgb_pixels[y]
        for r, g, b in row:
            raw_data.append(r)
            raw_data.append(g)
            raw_data.append(b)

    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr_crc = zlib.crc32(b'IHDR' + ihdr_data)
    ihdr_chunk = struct.pack('>I', len(ihdr_data)) + b'IHDR' + ihdr_data + struct.pack('>I', ihdr_crc)

    compressed = zlib.compress(raw_data, level=6)
    idat_crc = zlib.crc32(b'IDAT' + compressed)
    idat_chunk = struct.pack('>I', len(compressed)) + b'IDAT' + compressed + struct.pack('>I', idat_crc)

    iend_crc = zlib.crc32(b'IEND')
    iend_chunk = struct.pack('>I', 0) + b'IEND' + struct.pack('>I', iend_crc)

    with open(filepath, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')
        f.write(ihdr_chunk)
        f.write(idat_chunk)
        f.write(iend_chunk)

def load_chtable_indexed(filepath):
    with open(filepath, 'rb') as f:
        data = f.read()
    
    width, height = struct.unpack_from('<ii', data, 18)
    bpp = struct.unpack_from('<h', data, 28)[0]
    offset = struct.unpack_from('<I', data, 10)[0]
    
    palette = []
    for i in range(256):
        b, g, r, _ = struct.unpack_from('4B', data, 54 + i*4)
        palette.append((r, g, b))
    
    row_size = ((width * bpp + 31) // 32) * 4
    pixels_idx = []
    for y in range(height - 1, -1, -1):
        row_offset = offset + y * row_size
        pixels_idx.append(list(data[row_offset : row_offset + width]))
        
    # Extract 32x32 tiles with index & RGB
    cols = width // 32
    rows = height // 32
    tiles = {}
    for tid in range(cols * rows):
        tx = tid % cols
        ty = tid // cols
        tile_rows_idx = []
        for y in range(32):
            row = []
            for x in range(32):
                pal_i = pixels_idx[ty*32 + y][tx*32 + x]
                row.append((pal_i, palette[pal_i]))
            tile_rows_idx.append(row)
        tiles[tid] = tile_rows_idx
        
    return tiles, palette

def render_floor_exact(grid_11x11, tiles_dict, out_path, tile_size=32):
    img_size = 11 * tile_size
    img_pixels = [[(0, 0, 0) for _ in range(img_size)] for _ in range(img_size)]
    
    # Floor background tile (ID 8)
    floor_tile = tiles_dict.get(8)
    
    for gy in range(11):
        for gx in range(11):
            tid = grid_11x11[gy][gx]
            tile_data = tiles_dict.get(tid)
            
            px_base = gx * tile_size
            py_base = gy * tile_size
            
            for ty in range(32):
                for tx in range(32):
                    if tile_data:
                        pal_i, rgb = tile_data[ty][tx]
                        # ONLY palette index 0 is transparent!
                        if pal_i == 0 and tid not in [0, 6, 7, 8, 9] and floor_tile:
                            rgb = floor_tile[ty][tx][1]
                    else:
                        rgb = (30, 30, 30)
                    img_pixels[py_base + ty][px_base + tx] = rgb
                    
    write_png(out_path, img_size, img_size, img_pixels)

def render_overview_exact(floors, tiles_dict, out_path):
    cols_count = 10
    rows_count = 5
    margin = 8
    floor_px = 11 * 16 # 176x176
    
    atlas_width = cols_count * floor_px + (cols_count + 1) * margin
    atlas_height = rows_count * floor_px + (rows_count + 1) * margin
    atlas_pixels = [[(18, 20, 28) for _ in range(atlas_width)] for _ in range(atlas_height)]
    
    floor_tile = tiles_dict.get(8)
    
    for f_idx, fl in enumerate(floors):
        col_idx = f_idx % cols_count
        row_idx = f_idx // cols_count
        
        base_x = margin + col_idx * (floor_px + margin)
        base_y = margin + row_idx * (floor_px + margin)
        
        grid = fl["grid"]
        for gy in range(11):
            for gx in range(11):
                tid = grid[gy][gx]
                tile_data = tiles_dict.get(tid)
                
                px_start = base_x + gx * 16
                py_start = base_y + gy * 16
                
                for ty in range(16):
                    for tx in range(16):
                        if tile_data:
                            pal_i, rgb = tile_data[ty*2][tx*2]
                            if pal_i == 0 and tid not in [0, 6, 7, 8, 9] and floor_tile:
                                rgb = floor_tile[ty*2][tx*2][1]
                        else:
                            rgb = (30, 30, 30)
                        atlas_pixels[py_start + ty][px_start + tx] = rgb
                        
    write_png(out_path, atlas_width, atlas_height, atlas_pixels)

def main():
    tiles_dict, palette = load_chtable_indexed("original_game/data/Chtable.oz")
    
    with open("extracted_data/maps_summary.json", "r") as f:
        floors = json.load(f)
        
    print(f"Re-rendering {len(floors)} floors with exact transparency...")
    for fl in floors:
        f_num = fl["floor"]
        out_fn = f"maps_png/floors/floor_{f_num:02d}_{f_num:02d}F.png"
        render_floor_exact(fl["grid"], tiles_dict, out_fn, tile_size=32)
        
    render_overview_exact(floors, tiles_dict, "maps_png/all_floors_overview.png")
    
    # Update artifact directory
    artifact_dir = "/Users/tk/.gemini/antigravity/brain/0f00687e-9412-4df3-8097-ed6505b3e38b"
    shutil.copy("maps_png/all_floors_overview.png", os.path.join(artifact_dir, "all_floors_overview.png"))
    for fl_num in [1, 2, 10, 15, 20, 30, 40, 49, 50]:
        src_png = f"maps_png/floors/floor_{fl_num:02d}_{fl_num:02d}F.png"
        if os.path.exists(src_png):
            shutil.copy(src_png, os.path.join(artifact_dir, f"floor_{fl_num:02d}_{fl_num:02d}F.png"))
            
    print("Exact rendering complete!")

if __name__ == "__main__":
    main()
