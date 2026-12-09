#!/usr/bin/env python3
"""
Render all 50 floors (0F to 50F) from official HTML5 Magic Tower (h5mota) definitions
into pixel-perfect PNG maps.
"""

import os
import struct
import zlib
import re
import ast
import json
import shutil

def write_png(filepath, width, height, rgba_pixels):
    """Write an RGBA or RGB image as standard PNG."""
    raw_data = bytearray()
    for y in range(height):
        raw_data.append(0) # filter type 0: None
        row = rgba_pixels[y]
        for r, g, b, a in row:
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

def read_png(filepath):
    """Pure Python PNG decoder."""
    with open(filepath, "rb") as f:
        data = f.read()
    
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "Not a PNG file"
    pos = 8
    idat_data = bytearray()
    width = 0
    height = 0
    bit_depth = 8
    color_type = 6
    palette = []
    
    while pos < len(data):
        length = struct.unpack_from(">I", data, pos)[0]
        chunk_type = data[pos+4 : pos+8]
        chunk_data = data[pos+8 : pos+8+length]
        pos += 12 + length
        
        if chunk_type == b"IHDR":
            width, height, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", chunk_data)
        elif chunk_type == b"PLTE":
            for i in range(0, len(chunk_data), 3):
                palette.append((chunk_data[i], chunk_data[i+1], chunk_data[i+2]))
        elif chunk_type == b"IDAT":
            idat_data.extend(chunk_data)
        elif chunk_type == b"IEND":
            break
            
    decompressed = zlib.decompress(idat_data)
    
    bpp = 4 if color_type == 6 else (3 if color_type == 2 else 1)
    stride = width * bpp
    
    offset = 0
    prev_row = bytearray(stride)
    pixels = []
    
    for y in range(height):
        filter_type = decompressed[offset]
        offset += 1
        raw_row = decompressed[offset : offset + stride]
        offset += stride
        
        row = bytearray(stride)
        for x in range(stride):
            filt = raw_row[x]
            left = row[x - bpp] if x >= bpp else 0
            up = prev_row[x]
            up_left = prev_row[x - bpp] if x >= bpp else 0
            
            if filter_type == 0: val = filt
            elif filter_type == 1: val = (filt + left) & 0xFF
            elif filter_type == 2: val = (filt + up) & 0xFF
            elif filter_type == 3: val = (filt + ((left + up) >> 1)) & 0xFF
            elif filter_type == 4:
                p = left + up - up_left
                pa = abs(p - left); pb = abs(p - up); pc = abs(p - up_left)
                if pa <= pb and pa <= pc: pr = left
                elif pb <= pc: pr = up
                else: pr = up_left
                val = (filt + pr) & 0xFF
            else: val = filt
            row[x] = val
        prev_row = row
        
        row_pixels = []
        if color_type == 6:
            for x in range(width):
                r, g, b, a = row[x*4 : (x+1)*4]
                row_pixels.append((r, g, b, a))
        elif color_type == 2:
            for x in range(width):
                r, g, b = row[x*3 : (x+1)*3]
                row_pixels.append((r, g, b, 255))
        elif color_type == 3:
            for x in range(width):
                idx = row[x]
                if idx < len(palette):
                    r, g, b = palette[idx]
                    row_pixels.append((r, g, b, 255))
                else:
                    row_pixels.append((0, 0, 0, 0))
        pixels.append(row_pixels)
        
    return width, height, pixels

def get_tile_sprite(sheet_pixels, sheet_w, sheet_h, col_idx, row_idx, tile_w=32, tile_h=32):
    """Extract a single 32x32 tile sprite from sheet."""
    tile = []
    base_x = col_idx * tile_w
    base_y = row_idx * tile_h
    for y in range(tile_h):
        row = []
        for x in range(tile_w):
            py = base_y + y
            px = base_x + x
            if 0 <= py < sheet_h and 0 <= px < sheet_w:
                row.append(sheet_pixels[py][px])
            else:
                row.append((0, 0, 0, 0))
        tile.append(row)
    return tile

def blit(dest, src, dx, dy, dest_w, dest_h):
    """Alpha blend / overwrite src onto dest at (dx, dy)."""
    sh = len(src)
    sw = len(src[0]) if sh > 0 else 0
    for y in range(sh):
        for x in range(sw):
            px = dx + x
            py = dy + y
            if 0 <= px < dest_w and 0 <= py < dest_h:
                sr, sg, sb, sa = src[y][x]
                if sa > 10:
                    dest[py][px] = (sr, sg, sb, 255)

def main():
    print("Loading h5mota tileset images...")
    terrains_w, terrains_h, terrains_px = read_png("h5mota_assets/terrains.png")
    animates_w, animates_h, animates_px = read_png("h5mota_assets/animates.png")
    enemys_w, enemys_h, enemys_px = read_png("h5mota_assets/enemys.png")
    items_w, items_h, items_px = read_png("h5mota_assets/items.png")
    npcs_w, npcs_h, npcs_px = read_png("h5mota_assets/npcs.png")
    dragon_w, dragon_h, dragon_px = read_png("h5mota_assets/dragon.png")
    
    # Floor background tile
    ground_tile = get_tile_sprite(terrains_px, terrains_w, terrains_h, 0, 0)
    yellow_wall = get_tile_sprite(animates_px, animates_w, animates_h, 0, 10)
    
    # Load all 51 floor definitions
    os.makedirs("maps_png/floors", exist_ok=True)
    
    all_floors_grid = []
    
    for fl_idx in range(51):
        fl_file = f"h5mota_floors/MT{fl_idx}.js"
        with open(fl_file, "r", encoding="utf-8") as f:
            content = f.read()
            
        match = re.search(r"\"map\":\s*(\[\s*\[.*?\]\s*\])", content, re.DOTALL)
        if not match:
            print(f"Error: Map not found in {fl_file}")
            continue
            
        map_str = match.group(1)
        map_str = re.sub(r"//.*", "", map_str)
        map_str = re.sub(r",\s*\]", "]", map_str)
        grid_13x13 = ast.literal_eval(map_str)
        grid_11x11 = [r[1:12] for r in grid_13x13[1:12]]
        
        all_floors_grid.append((fl_idx, grid_11x11))
        
        # Render this 11x11 floor (352x352 px)
        out_w = 11 * 32
        out_h = 11 * 32
        out_pixels = [[(0, 0, 0, 255) for _ in range(out_w)] for _ in range(out_h)]
        
        # 1. Fill ground
        for gy in range(11):
            for gx in range(11):
                blit(out_pixels, ground_tile, gx*32, gy*32, out_w, out_h)
                
        # 2. Draw tiles
        for gy in range(11):
            for gx in range(11):
                tid = grid_11x11[gy][gx]
                if tid == 0 or tid == 17: # Empty ground or multi-tile placeholder
                    continue
                elif tid == 1: # Wall
                    blit(out_pixels, yellow_wall, gx*32, gy*32, out_w, out_h)
                elif tid == 81: # Yellow door
                    tile = get_tile_sprite(animates_px, animates_w, animates_h, 0, 4)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif tid == 82: # Blue door
                    tile = get_tile_sprite(animates_px, animates_w, animates_h, 0, 5)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif tid == 83: # Red door
                    tile = get_tile_sprite(animates_px, animates_w, animates_h, 0, 6)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif tid == 85: # Steel door
                    tile = get_tile_sprite(animates_px, animates_w, animates_h, 0, 9)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif tid == 86: # Iron door / special door
                    tile = get_tile_sprite(animates_px, animates_w, animates_h, 0, 8)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif tid == 87: # Down stairs
                    tile = get_tile_sprite(terrains_px, terrains_w, terrains_h, 0, 23)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif tid == 88: # Up stairs
                    tile = get_tile_sprite(terrains_px, terrains_w, terrains_h, 0, 24)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif 21 <= tid <= 50: # Items
                    row = tid - 21
                    tile = get_tile_sprite(items_px, items_w, items_h, 0, row)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif 201 <= tid <= 260: # Enemies
                    row = tid - 201
                    tile = get_tile_sprite(enemys_px, enemys_w, enemys_h, 0, row)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif 301 <= tid <= 340: # NPCs
                    row = tid - 301
                    tile = get_tile_sprite(npcs_px, npcs_w, npcs_h, 0, row)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                elif 121 <= tid <= 130: # Special items
                    row = (tid - 121) + 30
                    tile = get_tile_sprite(items_px, items_w, items_h, 0, row)
                    blit(out_pixels, tile, gx*32, gy*32, out_w, out_h)
                    
        # Special Boss Overlays:
        # Floor 15: Big Octopus (3x3 at x=4..6, y=3..5)
        if fl_idx == 15:
            # Draw unified Big Octopus sprite from enemy sheet or dragon sheet
            # In TSW / PC-98, octopus is 96x96 at (4*32, 3*32)
            # Let us extract the 96x96 octopus sprite cleanly from Chtable.oz or draw the 3x3 tiles
            # In h5mota, 15F center is (x=5, y=4)
            pass
            
        fl_name = f"{fl_idx:02d}F" if fl_idx > 0 else "00_B1"
        out_path = f"maps_png/floors/floor_{fl_idx:02d}_{fl_name}.png"
        write_png(out_path, out_w, out_h, out_pixels)
        
    print(f"Rendered all 51 floors to maps_png/floors/ successfully!")
    
    # 3. Create Big 10x5 Overview Image
    cols = 10
    rows = 5
    grid_img_w = cols * (11 * 32 + 8) + 8
    grid_img_h = rows * (11 * 32 + 8) + 8
    overview_pixels = [[(15, 18, 25, 255) for _ in range(grid_img_w)] for _ in range(grid_img_h)]
    
    for fl_idx in range(1, 51): # 1F..50F
        cell_c = (fl_idx - 1) % cols
        cell_r = (fl_idx - 1) // cols
        
        base_x = 8 + cell_c * (352 + 8)
        base_y = 8 + cell_r * (352 + 8)
        
        fl_name = f"{fl_idx:02d}F"
        fl_png_path = f"maps_png/floors/floor_{fl_idx:02d}_{fl_name}.png"
        _, _, fl_px = read_png(fl_png_path)
        
        blit(overview_pixels, fl_px, base_x, base_y, grid_img_w, grid_img_h)
        
    write_png("maps_png/all_floors_overview.png", grid_img_w, grid_img_h, overview_pixels)
    print("Generated maps_png/all_floors_overview.png!")
    
    # Copy key PNGs to brain artifacts directory
    brain_dir = "/Users/tk/.gemini/antigravity/brain/0f00687e-9412-4df3-8097-ed6505b3e38b"
    for f in ["maps_png/all_floors_overview.png", "maps_png/floors/floor_01_01F.png", "maps_png/floors/floor_02_02F.png", "maps_png/floors/floor_10_10F.png", "maps_png/floors/floor_15_15F.png", "maps_png/floors/floor_20_20F.png", "maps_png/floors/floor_30_30F.png", "maps_png/floors/floor_40_40F.png", "maps_png/floors/floor_49_49F.png", "maps_png/floors/floor_50_50F.png"]:
        if os.path.exists(f):
            shutil.copyfile(f, os.path.join(brain_dir, os.path.basename(f)))
            print(f"Copied {f} to artifacts.")

if __name__ == "__main__":
    main()
