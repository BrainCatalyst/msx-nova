#!/usr/bin/env python3
"""
PJ02 (DQ1-MSX2) Phase 3 Full Alefgard Campaign Map Generator (12 Maps)
Outputs:
  - assets/dq1_overworld64.bin (64x64 = 4,096B -> Bank 10):
      Map 1: アレフガルド全土 (Full Alefgard Overworld)
  - assets/dq1_maps_p1.bin (6 x 32x32 = 6,144B -> Bank 3):
      Map 0: ラダトーム城 1F
      Map 2: ラダトームの町
      Map 3: ロトの洞窟 B1F (Darkness)
      Map 4: ガライの町
      Map 5: マイラの村
      Map 6: 沼地の洞窟 (Darkness + Boss Dragon + Princess Gwaelin!)
  - assets/dq1_maps_p2.bin (5 x 32x32 = 5,120B -> Bank 11):
      Map 7: リムルダールの町 (Magic Key Shop + Mid/High Armory)
      Map 8: メルキドの町 (Boss Golem at gate + Top Armory!)
      Map 9: ドムドーラ廃墟 (Boss Axe Knight -> Erdrick's Armor!)
      Map 10: 竜王の城 B1F (Darkness + Erdrick's Sword!)
      Map 11: 竜王の城 玉座 (Final Boss Dragonlord 2-Form -> Ending!)
"""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets")
os.makedirs(OUT_DIR, exist_ok=True)


def T(tid, attr=0):
    return ((attr & 3) << 6) | (tid & 0x3F)


GRASS      = T(0, 0)
FOREST     = T(1, 0)
SEA        = T(2, 1)
BRIDGE     = T(3, 0)
ROCK_MTN   = T(4, 1)
FLOOR      = T(5, 0)
WALL       = T(6, 1)
DOOR       = T(7, 3)
CHEST      = T(8, 3)
SIGN       = T(9, 3)
SWAMP      = T(10, 2)
HILL       = T(11, 0)
STAIR_DN   = T(12, 0)
STAIR_UP   = T(13, 0)
CASTLE     = T(14, 0)
TOWN       = T(15, 0)
CAVE       = T(16, 0)
COUNTER    = T(17, 3)
THRONE     = T(18, 0)
CHEST_OPEN = T(19, 0)
DARKNESS   = T(20, 1)
DESERT     = T(21, 0)
DL_CASTLE  = T(27, 0)  # Passable entrance to Charlock Castle once Rainbow Bridge is built!
DUNG_WALL  = T(28, 1)  # FC Gray Stone Dungeon Wall (FIELD_9.png)


def make_grid(fill, w=32, h=32):
    return [[fill for _ in range(w)] for _ in range(h)]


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


# --- MAP 1: FULL ALEFGARD OVERWORLD (64x64) ---
def build_map1_alefgard64():
    g = make_grid(SEA, 64, 64)
    # Main Alefgard landmass (x=5..58, y=5..58)
    fill_rect(g, 6, 6, 57, 57, GRASS)
    # Northern & Western mountain borders
    for x in range(6, 58):
        g[6][x] = ROCK_MTN
    for y in range(6, 26):
        g[y][6] = ROCK_MTN
    # Central Inland Sea isolating Charlock Island (x=22..38, y=26..42)
    fill_rect(g, 21, 25, 42, 43, SEA)
    # Charlock Island (Dragonlord's Castle island: x=26..35, y=29..38)
    fill_rect(g, 26, 29, 35, 38, SWAMP)
    fill_rect(g, 28, 31, 33, 36, HILL)
    g[33][30] = DL_CASTLE  # 竜王の城入口 (Map 10)
    # Rainbow Bridge strait at Rimuldar west cape: (39, 33) -> (36..41, 33) bridges when Rainbow Drop used!
    fill_rect(g, 42, 31, 45, 35, GRASS)  # Rimuldar west cape
    g[33][42] = SIGN                     # Cape hint: "ここで にじのしずくを つかえ！"

    # Regions & Biomes
    fill_rect(g, 8, 8, 18, 16, FOREST)       # NW Garinham woods
    fill_rect(g, 42, 8, 54, 17, FOREST)      # NE Kol (マイラ) woods
    fill_rect(g, 46, 20, 54, 28, SWAMP)      # East Swamp region
    fill_rect(g, 10, 36, 19, 46, DESERT)     # SW Hauksness (ドムドーラ) desert
    fill_rect(g, 24, 48, 38, 55, HILL)       # South Cantlin (メルキド) highlands
    fill_rect(g, 45, 44, 54, 53, FOREST)     # SE Rimuldar plains/woods

    # North-west bridge to Garinham & Erdrick's Cave
    for y in range(7, 25):
        g[y][22] = SEA
    g[16][22] = BRIDGE
    # East bridge to Kol & Swamp Cave
    for y in range(7, 25):
        g[y][40] = SEA
    g[14][40] = BRIDGE
    # South-west bridge to Hauksness & Cantlin
    for x in range(6, 21):
        g[32][x] = SEA
    g[32][14] = BRIDGE
    # South-east bridge to Rimuldar
    for x in range(43, 58):
        g[38][x] = SEA
    g[38][50] = BRIDGE

    # All Iconic Alefgard Landmarks!
    g[20][28] = CASTLE    # ラダトーム城 (Map 0) - south exit lands on (28, 21) GRASS
    g[20][32] = TOWN      # ラダトームの町 (Map 2) - south exit lands on (32, 21) GRASS
    g[12][16] = CAVE      # ロトの洞窟 (Map 3)
    g[10][10] = TOWN      # ガライの町 (Map 4)
    g[12][49] = TOWN      # マイラの村 (Map 5)
    g[24][50] = CAVE      # 沼地の洞窟 (Map 6 - Dragon & Princess Gwaelin!)
    g[44][50] = TOWN      # リムルダールの町 (Map 7 - Magic Key & High Shop)
    g[52][31] = TOWN      # メルキドの町 (Map 8 - Golem & Top Shop)
    g[42][14] = TOWN      # ドムドーラ廃墟 (Map 9 - Axe Knight & Erdrick's Armor)
    g[21][30] = SIGN      # Tantegel signpost
    return g


# --- 32x32 INTERIOR MAPS ---
def build_map0_tantegel_castle():
    g = make_grid(SEA)
    fill_rect(g, 8, 7, 23, 24, GRASS)
    fill_rect(g, 10, 9, 21, 22, FLOOR)
    border_rect(g, 10, 9, 21, 22, WALL)
    g[22][15] = g[22][16] = FLOOR
    g[23][15] = g[23][16] = BRIDGE
    g[24][15] = g[24][16] = GRASS
    fill_rect(g, 14, 11, 17, 15, THRONE)
    border_rect(g, 18, 10, 21, 15, WALL)
    fill_rect(g, 19, 11, 20, 14, FLOOR)
    g[13][18] = DOOR
    g[11][19] = CHEST
    g[11][20] = CHEST
    g[11][11] = CHEST
    g[15][12] = SIGN
    g[18][13] = g[18][18] = WALL
    return g


def build_map2_tantegel_town():
    g = make_grid(FOREST)
    fill_rect(g, 8, 8, 23, 23, FLOOR)
    border_rect(g, 8, 8, 23, 23, WALL)
    g[23][15] = g[23][16] = FLOOR
    border_rect(g, 9, 10, 13, 15, WALL)
    fill_rect(g, 10, 11, 12, 14, FLOOR)
    g[15][11] = FLOOR; g[13][11] = COUNTER
    border_rect(g, 18, 10, 22, 15, WALL)
    fill_rect(g, 19, 11, 21, 14, FLOOR)
    g[15][20] = FLOOR; g[13][20] = COUNTER
    border_rect(g, 14, 9, 17, 12, WALL)
    fill_rect(g, 15, 10, 16, 11, FLOOR)
    g[12][15] = DOOR; g[10][16] = CHEST
    g[18][15] = SIGN
    return g


def build_map3_erdrick_cave():
    g = make_grid(DUNG_WALL)
    fill_rect(g, 13, 22, 18, 27, FLOOR)
    g[26][15] = STAIR_UP
    g[23][16] = SIGN
    fill_rect(g, 7, 16, 16, 22, FLOOR)
    g[18][8] = CHEST
    fill_rect(g, 14, 9, 17, 17, FLOOR)
    fill_rect(g, 11, 7, 21, 11, FLOOR)
    g[8][15] = SIGN
    g[8][19] = CHEST
    fill_rect(g, 19, 11, 22, 20, FLOOR)
    fill_rect(g, 16, 18, 22, 20, FLOOR)
    g[15][20] = DOOR
    return g


def build_map4_garinham():
    """Map 4: ガライの町"""
    g = make_grid(FOREST)
    fill_rect(g, 9, 9, 22, 22, FLOOR)
    border_rect(g, 9, 9, 22, 22, WALL)
    g[22][15] = g[22][16] = FLOOR
    border_rect(g, 10, 10, 14, 14, WALL)
    fill_rect(g, 11, 11, 13, 13, FLOOR)
    g[14][12] = DOOR
    g[11][12] = CHEST  # Silver Harp / Treasure
    g[17][15] = SIGN
    return g


def build_map5_kol():
    """Map 5: マイラの村 (温泉＆ようせいのふえ)"""
    g = make_grid(FOREST)
    fill_rect(g, 9, 9, 22, 22, GRASS)
    border_rect(g, 9, 9, 22, 22, WALL)
    g[22][15] = g[22][16] = GRASS
    fill_rect(g, 14, 11, 17, 14, SEA)  # Hot spring!
    g[18][15] = CHEST  # Fairy Flute spot
    g[15][11] = COUNTER
    return g


def build_map6_swamp_cave():
    """Map 6: 沼地の洞窟 (暗闇 + ドラゴン + ローラ姫!)"""
    g = make_grid(DUNG_WALL)
    fill_rect(g, 13, 22, 18, 27, FLOOR)
    g[26][15] = STAIR_UP
    fill_rect(g, 14, 13, 17, 22, FLOOR)
    g[17][15] = DOOR
    fill_rect(g, 11, 7, 20, 13, FLOOR)
    fill_rect(g, 14, 8, 17, 10, THRONE)  # Princess chamber (Dragon guards at 15,12; Princess at 15,9)
    return g


def build_map7_rimuldar():
    """Map 7: リムルダールの町 (まほうのカギ屋 & 中級武具屋 & 聖なるほこら賢者)"""
    g = make_grid(SEA)
    fill_rect(g, 8, 8, 23, 23, FLOOR)
    border_rect(g, 8, 8, 23, 23, WALL)
    g[23][15] = g[23][16] = BRIDGE
    border_rect(g, 9, 10, 13, 14, WALL)
    fill_rect(g, 10, 11, 12, 13, FLOOR)
    g[14][11] = FLOOR; g[12][11] = COUNTER  # Key Shop
    border_rect(g, 18, 10, 22, 14, WALL)
    fill_rect(g, 19, 11, 21, 13, FLOOR)
    g[14][20] = FLOOR; g[12][20] = COUNTER  # Rimuldar Armory
    g[17][15] = SIGN
    return g


def build_map8_cantlin():
    """Map 8: メルキドの町 (ゴーレム守護 & 最強ショップ)"""
    g = make_grid(HILL)
    fill_rect(g, 8, 8, 23, 23, FLOOR)
    border_rect(g, 8, 8, 23, 23, WALL)
    g[23][15] = g[23][16] = FLOOR
    border_rect(g, 18, 10, 22, 14, WALL)
    fill_rect(g, 19, 11, 21, 13, FLOOR)
    g[14][20] = FLOOR; g[12][20] = COUNTER  # Top Armory
    g[13][11] = COUNTER                     # Inn
    return g


def build_map9_hauksness():
    """Map 9: ドムドーラ廃墟 (あくまのきし -> ロトのよろい!)"""
    g = make_grid(DESERT)
    fill_rect(g, 9, 9, 22, 22, FLOOR)
    border_rect(g, 9, 9, 22, 22, WALL)
    g[22][15] = g[22][16] = FLOOR
    fill_rect(g, 11, 14, 14, 17, SWAMP)
    fill_rect(g, 18, 11, 21, 14, SWAMP)
    g[12][19] = CHEST  # Erdrick's Armor chest (guarded by Axe Knight!)
    return g


def build_map10_charlock_b1f():
    """Map 10: 竜王の城 B1F (暗闇 + ロトのつるぎ + 玉座階段)"""
    g = make_grid(DUNG_WALL)
    fill_rect(g, 13, 22, 18, 27, FLOOR)
    g[26][15] = STAIR_UP
    fill_rect(g, 8, 16, 23, 22, FLOOR)
    g[18][9] = CHEST   # Erdrick's Sword!!
    fill_rect(g, 14, 9, 17, 16, FLOOR)
    g[14][15] = DOOR
    fill_rect(g, 12, 6, 19, 10, FLOOR)
    g[8][15] = STAIR_DN  # Down to Dragonlord's Throne (Map 11)
    return g


def build_map11_dragonlord_throne():
    """Map 11: 竜王の城 玉座 (ラスボス: りゅうおう2連戦!)"""
    g = make_grid(DUNG_WALL)
    fill_rect(g, 12, 21, 19, 26, FLOOR)
    g[25][15] = STAIR_UP
    fill_rect(g, 14, 13, 17, 21, THRONE)
    fill_rect(g, 11, 7, 20, 13, FLOOR)
    fill_rect(g, 13, 8, 18, 11, THRONE)  # Dragonlord awaits at (15, 9)!
    return g


def write_bin(filename, grids):
    out = bytearray()
    for g in grids:
        for row in g:
            out.extend(row)
    p = os.path.join(OUT_DIR, filename)
    with open(p, "wb") as f:
        f.write(out)
    print(f"Generated {filename} ({len(grids)} maps, {len(out)} bytes)")


def main():
    write_bin("dq1_overworld64.bin", [build_map1_alefgard64()])
    write_bin("dq1_maps_p1.bin", [
        build_map0_tantegel_castle(),
        build_map2_tantegel_town(),
        build_map3_erdrick_cave(),
        build_map4_garinham(),
        build_map5_kol(),
        build_map6_swamp_cave(),
    ])
    write_bin("dq1_maps_p2.bin", [
        build_map7_rimuldar(),
        build_map8_cantlin(),
        build_map9_hauksness(),
        build_map10_charlock_b1f(),
        build_map11_dragonlord_throne(),
    ])


if __name__ == "__main__":
    main()
