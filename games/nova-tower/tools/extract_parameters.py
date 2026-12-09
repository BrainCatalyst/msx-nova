#!/usr/bin/env python3
"""
Extract monster parameters, item parameters, and exactly 50 floors map data (1F to 50F)
and export them as MSX Z80 Assembly source files and JSON summary.
"""

import os
import struct
import json

def generate_asm():
    os.makedirs("src/generated", exist_ok=True)
    os.makedirs("extracted_data", exist_ok=True)
    
    # 1. Load exact 50 floors map binary (6050 bytes = 50 floors x 121 bytes)
    with open("extracted_data/maps_50floors.bin", "rb") as f:
        map_bytes = f.read()
        
    assert len(map_bytes) == 6050, f"Expected 6050 bytes, got {len(map_bytes)}"

    with open("src/generated/data_maps.asm", "w") as f:
        f.write("; ====================================================\n")
        f.write("; Tower of the Sorcerer - 50 Floors Initial Map Data\n")
        f.write("; Exactly 1F to 50F (11x11 = 121 bytes per floor, Total: 6,050 bytes)\n")
        f.write("; ====================================================\n\n")
        f.write("MAP_DATA_START:\n")
        for fl_idx in range(50):
            fl_num = fl_idx + 1 # 1F..50F
            f.write(f"\n; --- Floor {fl_num} ({fl_num}F) ---\n")
            f.write(f"MAP_FLOOR_{fl_num:02d}:\n")
            fl_data = map_bytes[fl_idx*121 : (fl_idx+1)*121]
            for row in range(11):
                row_bytes = fl_data[row*11 : (row+1)*11]
                f.write(f"    DB {','.join(f'${b:02X}' for b in row_bytes)}\n")
        f.write("\nMAP_DATA_END:\n")
    print("Generated src/generated/data_maps.asm (50 floors, 6050 bytes)")

    # 2. Monster definitions
    MONSTERS = [
        # TileID, Name, HP, ATK, DEF, Gold, Exp, Special
        (61, "Green Slime",      50,    20,    1,   1,  1, 0),
        (63, "Red Slime",        70,    15,    2,   2,  2, 0),
        (65, "Big Slime",       200,    35,   10,   5,  5, 0),
        (67, "Skeleton A",      110,    25,    5,   5,  4, 0),
        (69, "Skeleton B",      150,    40,   20,   8,  6, 0),
        (71, "Skeleton C",      400,    90,   50,  15, 12, 0),
        (77, "Bat",             100,    20,    5,   3,  2, 0),
        (79, "Big Bat",         150,    65,   30,  10,  8, 0),
        (83, "Vampire",         444,   199,   66,  32, 24, 2), # 2x attack
        (85, "Magician A",      250,   120,   70,  20, 17, 0),
        (87, "Magician B",      500,   400,  260,  45, 38, 0),
        (93, "Knight",          850,   350,  200,  45, 40, 0),
        (137, "Gate-Keeper A", 1200,   620,  520,  65, 55, 0),
        (139, "Gate-Keeper B", 2000,   680,  590,  70, 65, 0),
        (141, "Gate-Keeper C",  450,   150,   90,  22, 19, 0),
        (149, "Dragon",        5000,  1000,  800, 200,180, 0),
        (151, "Superion Priest",800,   500,  450,  55, 48, 0),
        (153, "Magic Master",  1500,   820,  700,  80, 75, 0),
        (155, "Zeno (Sorcerer)",9999, 1200, 1000, 500,500, 0),
    ]

    with open("src/generated/data_monsters.asm", "w") as f:
        f.write("; ====================================================\n")
        f.write("; Tower of the Sorcerer - Monster Parameters Table\n")
        f.write("; ====================================================\n\n")
        f.write(f"MONSTER_COUNT EQU {len(MONSTERS)}\n\n")
        f.write("MONSTER_TABLE:\n")
        for tid, name, hp, atk, defense, gold, exp, spec in MONSTERS:
            hp_lo = hp & 0xFFFF
            hp_hi = (hp >> 16) & 0xFFFF
            f.write(f"    ; {name} (Tile ${tid:02X})\n")
            f.write(f"    DB ${tid:02X}, $00\n")
            f.write(f"    DW ${hp_lo:04X}, ${hp_hi:04X} ; HP: {hp}\n")
            f.write(f"    DW ${atk:04X}               ; ATK: {atk}\n")
            f.write(f"    DW ${defense:04X}           ; DEF: {defense}\n")
            f.write(f"    DW ${gold:04X}              ; GOLD: {gold}\n")
            f.write(f"    DW ${exp:04X}               ; EXP: {exp}\n")
            f.write(f"    DW ${spec:04X}              ; SPECIAL: {spec}\n\n")
            
    print("Generated src/generated/data_monsters.asm")

    # 3. Export clean 50 floors summary JSON
    floors_summary = []
    for fl_idx in range(50):
        fl_num = fl_idx + 1
        fl_data = list(map_bytes[fl_idx*121 : (fl_idx+1)*121])
        tile_counts = {}
        for t in fl_data:
            tile_counts[t] = tile_counts.get(t, 0) + 1
        floors_summary.append({
            "floor": fl_num,
            "name": f"{fl_num}F",
            "grid": [fl_data[y*11 : (y+1)*11] for y in range(11)],
            "tile_counts": tile_counts
        })

    with open("extracted_data/maps_summary.json", "w") as f:
        json.dump(floors_summary, f, indent=2)
    print("Generated extracted_data/maps_summary.json (50 floors)")

if __name__ == "__main__":
    generate_asm()
