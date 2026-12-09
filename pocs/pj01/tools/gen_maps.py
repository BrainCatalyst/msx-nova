#!/usr/bin/env python3
"""
Chapter 1 & 2 Maps Generator for SHARD OF THE ECLIPSE (11 x 32x32 maps)
Outputs:
  assets/maps_ch1.bin (5 maps: Map 0..4, 5,120 bytes)
    Map 0: SOLIS SANCTUM (SAFE ZONE)
    Map 1: VALE OF SOLIS (OVERWORLD - expanded with Ch2 gates: Ashen Mine, Mist Tower, Ancient Crypt)
    Map 2: LINDEN TOWN (SAFE ZONE)
    Map 3: SUNKEN KEEP B1F
    Map 4: SUNKEN KEEP B2F (STONE WARDEN -> DAWN SHARD)
  assets/maps_ch2.bin (6 maps: Map 5..10, 6,144 bytes)
    Map 5: ASHEN MINE B1F (DARKNESS FLOOR)
    Map 6: ASHEN MINE B2F (DARKNESS FLOOR + CINDER WYRM -> NOON SHARD)
    Map 7: MIST TOWER 1F
    Map 8: MIST TOWER 2F (MIRAGE WITCH -> DUSK SHARD)
    Map 9: ANCIENT CRYPT B1F (WEST -> NORTH BRAZIER PUZZLE)
    Map 10: ANCIENT CRYPT B2F (CRYPT LORD -> SUNBLADE + LIFE ELIXIR)
"""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
os.makedirs(OUT_DIR, exist_ok=True)

W, H = 32, 32

def T(tid, attr=0):
    return ((attr & 3) << 6) | (tid & 0x3F)

GRASS    = T(0, 0)
TREE     = T(1, 1)
WATER    = T(2, 1)
BRIDGE   = T(3, 0)
MTN      = T(4, 1)
ROAD     = T(5, 0)
WALL     = T(6, 1)
DOOR     = T(7, 3)   # Locked iron door
CHEST    = T(8, 3)   # Treasure chest
MONOLITH = T(9, 3)   # Hint stone
POISON   = T(10, 2)  # Poison mire
BRAZIER  = T(11, 3)  # Sacred brazier / puzzle brazier
STAIR_DN = T(12, 0)  # Passable warp trigger
STAIR_UP = T(13, 0)  # Passable warp trigger
GATE     = T(14, 0)  # Town/Dungeon entrance warp
COUNTER  = T(15, 3)  # Shop/Inn counter
ALTAR    = T(16, 3)  # Sunstone altar
SEAL     = T(18, 1)  # Seal rock / puzzle seal wall
BOSS     = T(19, 3)  # Boss pedestal

def make_grid(fill):
    return [[fill for _ in range(W)] for _ in range(H)]

def fill_rect(g, x0, y0, x1, y1, val):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            g[y][x] = val

def border_rect(g, x0, y0, x1, y1, val):
    for x in range(x0, x1 + 1):
        g[y0][x] = val
        g[y1][x] = val
    for y in range(y0, y1 + 1):
        g[y][x0] = val
        g[y][x1] = val

# --- CHAPTER 1 MAPS (0..4) ---
def build_map0_sanctum():
    g = make_grid(TREE)
    fill_rect(g, 10, 10, 21, 21, ROAD)
    border_rect(g, 10, 10, 21, 21, WALL)
    g[21][15] = ROAD
    g[21][16] = ROAD
    for px in (12, 19):
        for py in (13, 18):
            g[py][px] = WALL
    g[12][15] = ALTAR
    g[12][16] = ALTAR
    g[15][13] = BRAZIER
    g[15][18] = MONOLITH
    return g

def build_map1_overworld():
    g = make_grid(GRASS)
    border_rect(g, 0, 0, 31, 31, MTN)
    border_rect(g, 1, 1, 30, 30, TREE)
    # North river (y=6)
    for x in range(2, 30):
        g[6][x] = WATER
    g[6][15] = BRIDGE
    g[6][16] = BRIDGE
    g[5][15] = SEAL
    g[5][16] = SEAL
    # North Ch2 road: West to ASHEN MINE (6,3), East to MIST TOWER (25,3)
    for x in range(6, 26):
        g[3][x] = ROAD
    g[4][15] = ROAD
    g[4][16] = ROAD
    g[3][6] = GATE       # ASHEN MINE entrance
    g[3][25] = GATE      # MIST TOWER entrance
    g[2][15] = MONOLITH  # North crossroads sign

    # Central river (x=15..16, y=7..29)
    for y in range(7, 30):
        g[y][15] = WATER
        g[y][16] = WATER
    g[19][15] = BRIDGE
    g[19][16] = BRIDGE

    # Main roads (Sanctum 8,9 -> Linden 8,19 -> Keep 23,19 -> North Bridge)
    for y in range(9, 28):
        g[y][8] = ROAD
    for x in range(5, 9):
        g[27][x] = ROAD
    for x in range(8, 24):
        g[19][x] = ROAD
    g[19][15] = BRIDGE
    g[19][16] = BRIDGE
    for y in range(7, 20):
        g[y][12] = ROAD
    for x in range(12, 16):
        g[7][x] = ROAD

    # Gates
    g[9][8] = GATE       # SOLIS SANCTUM
    g[19][8] = GATE      # LINDEN TOWN
    g[19][23] = GATE     # SUNKEN KEEP
    g[27][5] = GATE      # ANCIENT CRYPT (Optional Ch2 dungeon southwest!)

    # Scenic forests & swamp
    for y in range(12, 16):
        for x in range(4, 7):
            g[y][x] = TREE
    for y in range(11, 16):
        for x in range(20, 26):
            if (x + y) % 2 == 0:
                g[y][x] = TREE
    for y in range(22, 26):
        for x in range(20, 25):
            g[y][x] = POISON
    return g

def build_map2_linden():
    g = make_grid(TREE)
    fill_rect(g, 9, 10, 22, 21, ROAD)
    border_rect(g, 9, 10, 22, 21, WALL)
    g[21][15] = ROAD
    g[21][16] = ROAD
    border_rect(g, 10, 12, 12, 16, WALL)
    g[14][12] = COUNTER
    g[14][11] = ROAD
    border_rect(g, 14, 10, 17, 12, WALL)
    g[12][15] = COUNTER
    g[12][16] = COUNTER
    border_rect(g, 19, 12, 21, 16, WALL)
    g[14][19] = COUNTER
    g[14][20] = ROAD
    g[17][15] = MONOLITH
    g[19][11] = CHEST
    return g

def build_map3_keep_b1f():
    g = make_grid(WALL)
    fill_rect(g, 13, 22, 18, 28, ROAD)
    g[28][15] = STAIR_UP
    fill_rect(g, 14, 15, 16, 22, ROAD)
    fill_rect(g, 7, 18, 14, 22, ROAD)
    g[20][8] = CHEST
    fill_rect(g, 16, 18, 24, 22, ROAD)
    g[20][23] = CHEST
    g[14][15] = DOOR
    fill_rect(g, 10, 7, 23, 13, ROAD)
    fill_rect(g, 12, 9, 14, 11, WATER)
    fill_rect(g, 17, 9, 19, 11, POISON)
    g[8][22] = STAIR_DN
    return g

def build_map4_keep_b2f():
    g = make_grid(WALL)
    fill_rect(g, 19, 7, 24, 12, ROAD)
    g[8][22] = STAIR_UP
    fill_rect(g, 21, 12, 23, 22, ROAD)
    fill_rect(g, 8, 20, 22, 22, ROAD)
    fill_rect(g, 8, 17, 11, 21, ROAD)
    g[18][9] = CHEST
    fill_rect(g, 13, 13, 17, 20, ROAD)
    g[16][15] = BRAZIER
    g[12][15] = DOOR
    fill_rect(g, 12, 5, 18, 11, ROAD)
    g[6][13] = WATER
    g[6][17] = WATER
    g[7][15] = BOSS
    return g

# --- CHAPTER 2 MAPS (5..10) ---
def build_map5_mine_b1f():
    """ASHEN MINE B1F (DARKNESS FLOOR - use TORCH for full visibility)"""
    g = make_grid(WALL)
    fill_rect(g, 13, 23, 18, 28, ROAD)
    g[28][15] = STAIR_UP  # Back to Overworld (6, 4)
    g[25][17] = MONOLITH  # Hint: Use TORCH in darkness!
    # Winding cavern tunnels with poison pockets
    fill_rect(g, 8, 17, 16, 23, ROAD)
    fill_rect(g, 10, 19, 12, 21, POISON)
    g[18][9] = CHEST      # Chest 4: TORCH x2 & IRON KEY x1
    fill_rect(g, 15, 11, 24, 18, ROAD)
    fill_rect(g, 19, 13, 21, 15, POISON)
    g[12][23] = STAIR_DN  # Down to ASHEN MINE B2F
    return g

def build_map6_mine_b2f():
    """ASHEN MINE B2F (DARKNESS FLOOR + Boss CINDER WYRM -> NOON SHARD)"""
    g = make_grid(WALL)
    fill_rect(g, 20, 10, 25, 14, ROAD)
    g[12][23] = STAIR_UP  # Back to Mine B1F
    fill_rect(g, 21, 14, 23, 22, ROAD)
    fill_rect(g, 11, 20, 22, 22, ROAD)
    fill_rect(g, 13, 13, 17, 20, ROAD)
    g[17][15] = BRAZIER   # Heal before Cinder Wyrm
    g[12][15] = DOOR      # Locked iron door
    fill_rect(g, 12, 5, 18, 11, ROAD)
    g[7][15] = BOSS       # CINDER WYRM -> NOON SHARD!
    return g

def build_map7_tower_1f():
    """MIST TOWER 1F"""
    g = make_grid(WALL)
    fill_rect(g, 10, 22, 21, 27, ROAD)
    g[27][15] = STAIR_UP  # Back to Overworld (25, 4)
    fill_rect(g, 10, 10, 12, 22, ROAD)
    fill_rect(g, 19, 10, 21, 22, ROAD)
    fill_rect(g, 10, 10, 21, 12, ROAD)
    g[11][11] = CHEST     # Chest 5: ETHER x2 & HI-POTION x1
    g[11][20] = STAIR_DN  # Up to MIST TOWER 2F
    return g

def build_map8_tower_2f():
    """MIST TOWER 2F (Boss MIRAGE WITCH -> DUSK SHARD)"""
    g = make_grid(WALL)
    fill_rect(g, 18, 9, 22, 14, ROAD)
    g[11][20] = STAIR_UP  # Back to Tower 1F
    fill_rect(g, 13, 14, 20, 22, ROAD)
    g[19][15] = BRAZIER   # Heal before Mirage Witch
    fill_rect(g, 12, 5, 18, 13, ROAD)
    g[7][15] = BOSS       # MIRAGE WITCH -> DUSK SHARD!
    return g

def build_map9_crypt_b1f():
    """ANCIENT CRYPT B1F (Optional Dungeon: West -> North Brazier Puzzle)"""
    g = make_grid(WALL)
    fill_rect(g, 12, 22, 18, 27, ROAD)
    g[27][15] = STAIR_UP  # Back to Overworld (5, 26)
    fill_rect(g, 7, 13, 23, 22, ROAD)
    g[19][15] = MONOLITH  # Hint: 'LIGHT WEST, THEN NORTH BRAZIER!'
    g[15][8] = BRAZIER    # WEST Puzzle Brazier
    g[13][15] = BRAZIER   # NORTH Puzzle Brazier
    # Sealed gate at (15, 11) -> opens when West -> North puzzle solved!
    fill_rect(g, 14, 11, 16, 12, WALL)
    g[11][15] = SEAL
    g[12][15] = ROAD
    fill_rect(g, 13, 5, 17, 10, ROAD)
    g[7][15] = STAIR_DN   # Down to ANCIENT CRYPT B2F
    return g

def build_map10_crypt_b2f():
    """ANCIENT CRYPT B2F (Optional Boss CRYPT LORD -> SUNBLADE + MaxHP+30)"""
    g = make_grid(WALL)
    fill_rect(g, 13, 21, 17, 26, ROAD)
    g[25][15] = STAIR_UP  # Back to Crypt B1F
    fill_rect(g, 14, 13, 16, 21, ROAD)
    g[19][15] = BRAZIER   # Heal before Crypt Lord
    fill_rect(g, 12, 6, 18, 12, ROAD)
    g[10][15] = BOSS      # CRYPT LORD (HP 240)
    g[7][15] = CHEST      # Chest 6: SUNBLADE (+32) & SUN ELIXIR (MaxHP +30)!
    return g

# --- CHAPTER 3/4 FINAL DUNGEON MAPS (11..13) ---
def build_map11_citadel_b1f():
    """DARK CITADEL B1F (SOLIS MAIL & AEGIS SHLD chests + Iron Door)"""
    g = make_grid(WALL)
    fill_rect(g, 13, 23, 17, 27, ROAD)
    g[27][15] = STAIR_UP  # Back to SOLIS SANCTUM (15, 15)
    fill_rect(g, 14, 15, 16, 23, ROAD)
    fill_rect(g, 8, 15, 23, 18, ROAD)
    g[16][9] = CHEST      # Chest 7: SOLIS MAIL (+26 DEF)
    g[16][22] = CHEST     # Chest 8: AEGIS SHLD (+20 DEF + 25% magic resist)
    g[14][15] = ROAD      # Passage to Iron Door!
    g[13][15] = DOOR      # Locked iron door
    fill_rect(g, 12, 7, 18, 12, ROAD)
    g[8][15] = STAIR_DN   # Down to DARK CITADEL B2F
    return g

def build_map12_citadel_b2f():
    """DARK CITADEL B2F (Poison gauntlet, supply chest, Sacred Brazier)"""
    g = make_grid(WALL)
    fill_rect(g, 13, 22, 17, 27, ROAD)
    g[26][15] = STAIR_UP  # Back to Citadel B1F
    fill_rect(g, 13, 11, 17, 22, ROAD)
    fill_rect(g, 8, 11, 13, 14, ROAD)
    g[12][9] = CHEST      # Chest 9: HI-POTION x2 + ETHER x2
    g[19][15] = BRAZIER   # Sacred Brazier
    fill_rect(g, 13, 15, 13, 17, POISON)
    fill_rect(g, 17, 15, 17, 17, POISON)
    fill_rect(g, 12, 7, 18, 11, ROAD)
    g[8][15] = STAIR_DN   # Down to DARK CITADEL THRONE
    return g

def build_map13_citadel_throne():
    """DARK CITADEL THRONE (Final Brazier + ECLIPSE LORD MALAKOR)"""
    g = make_grid(WALL)
    fill_rect(g, 13, 22, 17, 27, ROAD)
    g[26][15] = STAIR_UP  # Back to Citadel B2F
    fill_rect(g, 14, 14, 16, 22, ROAD)
    g[20][15] = BRAZIER   # Final heal before Malakor
    fill_rect(g, 11, 6, 19, 13, ROAD)
    g[8][12] = WATER
    g[8][18] = WATER
    g[8][15] = BOSS       # ECLIPSE LORD MALAKOR (HP 420) -> ENDING!
    return g

def write_maps(filename, maps):
    out = bytearray()
    for g in maps:
        for row in g:
            out.extend(row)
    path = os.path.join(OUT_DIR, filename)
    with open(path, "wb") as f:
        f.write(out)
    print(f"Generated {len(maps)} maps ({len(out)} bytes) -> {path}")

if __name__ == "__main__":
    write_maps("maps_ch1.bin", [
        build_map0_sanctum(),
        build_map1_overworld(),
        build_map2_linden(),
        build_map3_keep_b1f(),
        build_map4_keep_b2f(),
    ])
    write_maps("maps_ch2.bin", [
        build_map5_mine_b1f(),
        build_map6_mine_b2f(),
        build_map7_tower_1f(),
        build_map8_tower_2f(),
        build_map9_crypt_b1f(),
        build_map10_crypt_b2f(),
    ])
    write_maps("maps_ch3.bin", [
        build_map11_citadel_b1f(),
        build_map12_citadel_b2f(),
        build_map13_citadel_throne(),
    ])
