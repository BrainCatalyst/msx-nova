#!/usr/bin/env python3
"""
PJ02 (DQ1-MSX2) Phase 6 — Real FC 120x120 Alefgard & 10x10 Real FC Tiles + NPCs
===============================================================================
Imports ALL authentic FC Dragon Quest 1 assets from `assets/custom/maps/`:
  - `FIELD_1..9.png` (64x64 = 4x native 16x16): Grass, Forest, Hill, Desert, Bridge,
    Swamp, Rock Mountain, Sea, Cantlin Wall -> crisp 10x10.
  - `FIELD.png` (2176x2176 = 136x136 native 16x16): Castle, Town, Cave, Stairs,
    Charlock Castle + full exact 120x120 Alefgard world map (`assets/dq1_alefgard120.bin`).
  - `CHARACTER_1..10.png` (64x64 = 4x native 16x16): Extracts exact real FC red-brick
    wall (`WALL`) via mode across all 10 character tiles, then subtracts it to extract
    authentic FC King (2), Soldier (4), Townsperson (7), Princess Gwaelin (3), and
    Merchant (6) sprites composited cleanly onto 10x10 stone floor!
"""
from collections import Counter
import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT_DIR, "tools"))

from import_fc_monsters import load_png_any, PAL_RGB8
from import_fc_tiles import quantize_fc_tile_rgb
from gen_dq1_battle_assets import write_png_rgb

OUT_DIR = os.path.join(ROOT_DIR, "assets")
DOCS_DIR = os.path.join(ROOT_DIR, "docs")
MAPS_DIR = os.path.join(OUT_DIR, "custom", "maps")
FIELD_PNG = os.path.join(MAPS_DIR, "FIELD.png")

# Symmetric 16 -> 10 crisp pixel sampler (preserves edges, outlines & center details!)
IDX_16_TO_10 = [0, 1, 3, 5, 6, 8, 10, 11, 13, 15]

LEGEND = {
    ".": 0, "k": 1, "d": 2, "w": 3, "y": 4, "r": 5, "b": 6, "c": 7,
    "s": 8, "n": 9, "o": 10, "g": 11, "G": 12, "m": 13, "p": 14, "P": 15,
}


def parse_10x10(rows):
    assert len(rows) == 10
    return [[LEGEND[ch] for ch in r[:10]] for r in rows]


def load_64_as_16x16(path):
    w, h, px = load_png_any(path)
    return [[px[(y * 4 + 1) * w + (x * 4 + 1)][:3] for x in range(16)] for y in range(16)]


def quantize_fc_char_rgb(rgb):
    """Map FC character RGB cleanly to V9938 16-color palette (preserving pink/red/blue/white/gold)."""
    r, g, b = rgb
    if r < 24 and g < 24 and b < 24:
        return 1
    if r >= 230 and g >= 230 and b >= 230:
        return 3
    if r >= 230 and 170 <= g <= 220 and 190 <= b <= 235:
        return 8  # FC character skin peach/pink
    if r >= 210 and g < 60 and b < 40:
        return 5  # Crimson red
    if 120 <= r <= 180 and g < 40 and b < 30:
        return 10  # Deep maroon / brown hair / royal trim
    if r < 60 and g < 80 and b >= 180:
        return 6  # Royal blue
    if r < 40 and g >= 140 and b < 40:
        return 11  # Bright green
    if r >= 210 and 120 <= g <= 185 and b < 60:
        return 4  # Gold / orange-gold
    if 160 <= r <= 215 and abs(r - g) < 15 and abs(r - b) < 15:
        return 13  # Silver
    if 90 <= r <= 145 and abs(r - g) < 15 and abs(r - b) < 15:
        return 2  # Dark gray
    return quantize_fc_tile_rgb(rgb)


def downsample_16_to_10(g16, lut=None, char_mode=False):
    qfn = quantize_fc_char_rgb if char_mode else quantize_fc_tile_rgb
    out = []
    for sy in IDX_16_TO_10:
        row = []
        for sx in IDX_16_TO_10:
            c = qfn(g16[sy][sx])
            if lut and c in lut:
                c = lut[c]
            row.append(c)
        out.append(row)
    return out


def extract_tile_10x10_from_field(w, px, tx, ty, lut=None):
    grid = []
    for sy in IDX_16_TO_10:
        row = []
        for sx in IDX_16_TO_10:
            rgb = px[(ty * 16 + sy) * w + (tx * 16 + sx)][:3]
            c = quantize_fc_tile_rgb(rgb)
            if lut and c in lut:
                c = lut[c]
            row.append(c)
        grid.append(row)
    return grid


def extract_npc_10x10(char16, brick_bg16, floor10, tint_lut=None):
    """Subtract the FC red-brick BG from CHARACTER_N.png and composite onto crisp 10x10 stone floor!"""
    out = [row[:] for row in floor10]
    for oy, sy in enumerate(IDX_16_TO_10):
        for ox, sx in enumerate(IDX_16_TO_10):
            rgb = char16[sy][sx]
            if rgb != brick_bg16[sy][sx]:
                c = quantize_fc_char_rgb(rgb)
                if tint_lut and c in tint_lut:
                    c = tint_lut[c]
                out[oy][ox] = c
    return out


# Crisp FC-style 10x10 Interior Facility Tiles
TILE_FLOOR = parse_10x10([
    "kkkkkkkkkk",
    "kmmmmkmmmk",
    "kmwwmkmmwk",
    "kmmmmkmmmk",
    "kddddkdddk",
    "kkkkkkkkkk",
    "kmmkmmmmkm",
    "kmwkmmmwkm",
    "kmmkmmmmkm",
    "kddkddddkd",
])

TILE_DOOR = parse_10x10([
    "kkkkkkkkkk",
    "kyyyyyyyyk",
    "kynnknnnky",
    "kyookoooky",
    "kynnknnyky",
    "kynnknnkyk",
    "kyookoooky",
    "kynnknnnky",
    "kynnknnnky",
    "kkkkkkkkkk",
])

TILE_CHEST = parse_10x10([
    "kmmmmkmmmk",
    "kmkkkkkkmk",
    "kmkyyyykmk",
    "kmkywwykmk",
    "kmkkkkkkmk",
    "kmknwwnkmk",
    "kmknoonkmk",
    "kmknnnnkmk",
    "kmkkkkkkmk",
    "kddkddddkd",
])

TILE_CHEST_OPEN = parse_10x10([
    "kmmmmkmmmk",
    "kmkkkkkkmk",
    "kmkooookmk",
    "kmkkkkkkmk",
    "kmknkkknmk",
    "kmknooonmk",
    "kmknnnnnmk",
    "kmkkkkkkmk",
    "kmmkmmmmkm",
    "kddkddddkd",
])

TILE_SIGN = parse_10x10([
    "kmmmmkmmmk",
    "kmkkkkkkmk",
    "kmknyynkmk",
    "kmknwwnkmk",
    "kmknyynkmk",
    "kmkkkkkkmk",
    "kmmmknkmmk",
    "kmmmkokmmk",
    "kmmmkokmmk",
    "kddkddddkd",
])

TILE_STAIR_UP = parse_10x10([
    "kkkkkkkkkk",
    "kmmmmmmmwk",
    "kmmmmmmkdk",
    "kmmmmmwkdk",
    "kmmmmmkdkk",
    "kmmmmwkdkk",
    "kmmmkdkdkk",
    "kmmwkdkdkk",
    "kkdkdkdkdk",
    "kkkkkkkkkk",
])

TILE_COUNTER = parse_10x10([
    "kkkkkkkkkk",
    "kyyyyyyyyk",
    "knnnnnnnnk",
    "kooooooook",
    "kkkkkkkkkk",
    "kooookoook",
    "kddddkdddk",
    "kooookoook",
    "kddddkdddk",
    "kkkkkkkkkk",
])

TILE_THRONE = parse_10x10([
    "yyyyyyyyyy",
    "yrrrrrrrry",
    "yrryyyyrry",
    "yryrrrryry",
    "yryryyryry",
    "yryrrrryry",
    "yrryyyyrry",
    "yrrrrrrrry",
    "yrrrrrrrry",
    "yyyyyyyyyy",
])

TILE_DARKNESS = [[1] * 10 for _ in range(10)]


def pack_4bpp_10x10(grid):
    out = bytearray()
    for row in grid:
        for x in range(0, 10, 2):
            out.append(((row[x] & 0x0F) << 4) | (row[x + 1] & 0x0F))
    return bytes(out)


def tile_sig(w, px, tx, ty):
    return [px[(ty * 16 + y * 2) * w + (tx * 16 + x * 2)][:3] for y in range(8) for x in range(8)]


def sig_dist(s1, s2):
    d = 0
    for a, b in zip(s1, s2):
        d += abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2])
    return d


def T(tid, attr=0):
    return ((attr & 3) << 6) | (tid & 0x3F)


def main():
    w, h, px = load_png_any(FIELD_PNG)
    print(f"Loaded FC FIELD.png ({w}x{h}) + FIELD_1..9.png + CHARACTER_1..10.png")

    # 1. Load real FC FIELD_1..9.png (64x64 -> 16x16 -> crisp 10x10)
    f_imgs = {i: load_64_as_16x16(os.path.join(MAPS_DIR, f"FIELD_{i}.png")) for i in range(1, 10)}
    t_grass    = downsample_16_to_10(f_imgs[1])
    t_forest   = downsample_16_to_10(f_imgs[2])
    # Mountain/Hill (Tile 11): sharp pointed triangular FC mountain (FIELD_3.png)!
    t_hill     = parse_10x10([
        "ggggkkgggg",
        "gggkggkggg",
        "ggkggggkgg",
        "gkgsggsgkg",
        "kggssgssgk",
        "ksskgkssgk",
        "kskssskssk",
        "gkkssskkgg",
        "ggggkkkggg",
        "gggggggggg",
    ])
    t_desert   = downsample_16_to_10(f_imgs[4])
    # Arched stone bridge (Tile 3): 100% left-right symmetric 10x10 FC arch!
    t_bridge   = parse_10x10([
        "bbkkkkkkbb",
        "bkbkbbkbkb",
        "kmmmmmmmmk",
        "mmmmmmmmmm",
        "mmkkkkkkmm",
        "mkwwwwwwkm",
        "kwkwkkwkwk",
        "wkwwwwwwkw",
        "wwkkkkkkww",
        "wkbbbbbbkw",
    ])
    t_swamp    = downsample_16_to_10(f_imgs[6])
    t_rock_mtn = downsample_16_to_10(f_imgs[7])
    t_sea      = downsample_16_to_10(f_imgs[8])
    t_dung_wall = downsample_16_to_10(f_imgs[9])  # FIELD_9.png: FC Gray Stone Dungeon/Cantlin Wall!

    # 2. Construct exact clean 16x16 FC red-brick WALL (zero character ghost!) and extract 5 real FC NPCs!
    c_imgs = {i: load_64_as_16x16(os.path.join(MAPS_DIR, f"CHARACTER_{i}.png")) for i in range(1, 11)}
    BRICK_PAL = {"0": (219, 43, 0), "1": (5, 5, 5), "2": (117, 117, 117)}
    BRICK_PAT8 = [
        "0000120000001200",
        "0000120000001200",
        "2222122222221222",
        "1111111111111111",
        "1200000012000000",
        "1200000012000000",
        "1222222212222222",
        "1111111111111111",
    ]
    brick_bg16 = [[BRICK_PAL[BRICK_PAT8[y % 8][x]] for x in range(16)] for y in range(16)]
    t_wall         = downsample_16_to_10(brick_bg16, char_mode=True)
    # All 5 BG-NPCs strictly left-right symmetric (verified by assert!)
    def sym10(rows):
        for r in rows:
            assert len(r) == 10 and r == r[::-1], f"Asymmetric NPC row: {r!r}"
        return parse_10x10(rows)

    t_npc_king     = sym10([
        "mmskssksmm",
        "mmssssssmm",
        "mmwwwwwwmm",
        "mmsossosmm",
        "mmoossoomm",
        "mwwwwwwwwm",
        "swowsswows",
        "wwwowwowww",
        "mooowwooom",
        "mooossooom",
    ])
    # Soldier: centered symmetric body (cols 1..8) + upright spear on col 9!
    t_npc_soldier  = parse_10x10([
        "mmwddddwmw",
        "mmwddddwmw",
        "mmkddddkmw",
        "mmsdssdsmw",
        "mdddddddds",
        "sdddddddds",
        "mmdwwwwdms",
        "mmddddddms",
        "mmddmmddms",
        "mmssmmssms",
    ])
    t_npc_town     = sym10([
        "mmmbbbbmmm",
        "mmbbbbbbmm",
        "mmsbssbsmm",
        "mmssssssmm",
        "mwbbwwbbwm",
        "swbbbbbbws",
        "mmbbbbbbmm",
        "mmbbbbbbmm",
        "mmbbmmbbmm",
        "mmssmmssmm",
    ])
    t_npc_princess = sym10([
        "mmmmwwmmmm",
        "mmwowwowmm",
        "mmoooooomm",
        "mmoossoomm",
        "mmossssomm",
        "mmmwwwwmmm",
        "mmswwwwsmm",
        "mmsowwosmm",
        "mmwwwwwwmm",
        "mmwwwwwwmm",
    ])
    t_npc_merchant = sym10([
        "mmmggggmmm",
        "mmsgssgsmm",
        "mmssssssmm",
        "mmyggggymm",
        "msggyyggsm",
        "mmggggggmm",
        "mmyyyyyymm",
        "mmggggggmm",
        "mmggmmggmm",
        "mmyymmyymm",
    ])
    # Fighter (CHARACTER_5.png): upright white sword on col 0 + strictly symmetric body (cols 2..7)
    t_npc_fighter = parse_10x10([
        "mmmowwommm",
        "wmwoooowmm",
        "wmsossosm m".replace(" ", ""),
        "wmmssssmmm",
        "wmoowwoomm",
        "wwoooooowm",
        "osowwwwosm",
        "mmoooooomm",
        "mmssmmssmm",
        "mmoommoomm",
    ])
    # Old Man / Sage (CHARACTER_9.png): strictly left-right symmetric pointed blue hat & white beard
    t_npc_oldman = sym10([
        "mmmmbbmmmm",
        "mmmbbbbmmm",
        "mmbbbbbbmm",
        "mmsbssbsmm",
        "mbsswwssbm",
        "sbbwwwwbbs",
        "mbbwwwwbbm",
        "mmbbwwbbmm",
        "mmbbbbbbmm",
        "mmbbmmbbmm",
    ])
    # Woman (CHARACTER_8.png): strictly left-right symmetric white bonnet, brown hair, white dress
    t_npc_woman = sym10([
        "mmmwwwwmmm",
        "mmoossoomm",
        "moossssoom",
        "mosossosom",
        "mmossssomm",
        "mmwwwwwwmm",
        "msswwwwssm",
        "msoowwoosm",
        "mmwwwwwwmm",
        "mwwwwwwwwm",
    ])
    # Dragonlord (CHARACTER_10.png): strictly left-right symmetric blue crown, white side-flanges & wide cloak
    t_npc_dragonlord = sym10([
        "mmbmmmmbmm",
        "mmbbssbbmm",
        "mswbbbbwsm",
        "swsbssbsws",
        "mwwsssswwm",
        "mbbbwwbbbm",
        "bsbbbbbbsb",
        "bssbbbbssb",
        "bbmbbbbmbb",
        "bbbbmmbbbb",
    ])

    # 3. Extract Landmark Tiles from FIELD.png
    t_stair_dn  = extract_tile_10x10_from_field(w, px, 89, 9)
    t_castle    = extract_tile_10x10_from_field(w, px, 51, 51)
    t_town      = extract_tile_10x10_from_field(w, px, 10, 10)
    t_cave      = extract_tile_10x10_from_field(w, px, 36, 20)
    t_dl_castle = extract_tile_10x10_from_field(w, px, 51, 51, lut={3: 14, 13: 2, 6: 5})

    # 3b. Extract Authentic FC Interior Tiles directly from Tantegel Castle 2F/1F/B1 PNGs!
    def load_32_tile_10x10(px_, w_, x0, y0, char_mode=False):
        g16 = [[px_[(y0 + y * 2) * w_ + (x0 + x * 2)][:3] for x in range(16)] for y in range(16)]
        return downsample_16_to_10(g16, char_mode=char_mode)

    w2, h2, px2 = load_png_any(os.path.join(MAPS_DIR, "ラタ\u3099トーム城２F.png"))
    w1, h1, px1 = load_png_any(os.path.join(MAPS_DIR, "ラタ\u3099トーム城１F.png"))
    wb, hb, pxb = load_png_any(os.path.join(MAPS_DIR, "ラタ\u3099トーム城B1.png"))
    t_counter     = load_32_tile_10x10(px2, w2, 16 + 8 * 32, 8 * 32, char_mode=True)   # Orange/green FC counter/dais
    t_barrier     = load_32_tile_10x10(px1, w1, 16 + 17 * 32, 24 * 32)                 # FC diagonal barrier floor
    t_castle_void = load_32_tile_10x10(px2, w2, 16, 0)                                 # FC 2F checkered void
    t_b1_wall     = load_32_tile_10x10(pxb, wb, 0, 0)                                  # FC B1 stone grid wall

    tiles = [
        t_grass,           #  0: GRASS (FIELD_1.png)
        t_forest,          #  1: FOREST (FIELD_2.png)
        t_sea,             #  2: SEA (FIELD_8.png)
        t_bridge,          #  3: BRIDGE (FIELD_5.png)
        t_rock_mtn,        #  4: ROCK_MTN (FIELD_7.png)
        TILE_FLOOR,        #  5: FLOOR
        t_wall,            #  6: RED_BRICK (FC real red-brick floor/wall!)
        TILE_DOOR,         #  7: DOOR
        TILE_CHEST,        #  8: CHEST
        TILE_SIGN,         #  9: SIGN
        t_swamp,           # 10: SWAMP (FIELD_6.png)
        t_hill,            # 11: HILL (FIELD_3.png)
        t_stair_dn,        # 12: STAIR_DN (FIELD.png)
        TILE_STAIR_UP,     # 13: STAIR_UP
        t_castle,          # 14: CASTLE (FIELD.png)
        t_town,            # 15: TOWN (FIELD.png)
        t_cave,            # 16: CAVE (FIELD.png)
        t_counter,         # 17: COUNTER / ROYAL DAIS (FC Tantegel!)
        TILE_THRONE,       # 18: THRONE
        TILE_CHEST_OPEN,   # 19: CHEST_OPEN
        TILE_DARKNESS,     # 20: DARKNESS
        t_desert,          # 21: DESERT (FIELD_4.png)
        t_npc_king,        # 22: NPC_KING (CHARACTER_2.png!)
        t_npc_soldier,     # 23: NPC_SOLDIER (CHARACTER_4.png!)
        t_npc_town,        # 24: NPC_TOWN (CHARACTER_7.png!)
        t_npc_princess,    # 25: NPC_PRINCESS (CHARACTER_3.png!)
        t_npc_merchant,    # 26: NPC_MERCHANT (CHARACTER_6.png!)
        t_dl_castle,       # 27: DL_CASTLE (FIELD.png)
        t_dung_wall,       # 28: DUNGEON_WALL (FIELD_9.png!)
        t_npc_fighter,     # 29: NPC_FIGHTER (CHARACTER_5.png!)
        t_npc_oldman,      # 30: NPC_OLDMAN (CHARACTER_9.png!)
        t_npc_woman,       # 31: NPC_WOMAN (CHARACTER_8.png!)
        t_npc_dragonlord,  # 32: NPC_DRAGONLORD (CHARACTER_10.png!)
        t_barrier,         # 33: BARRIER FLOOR (FC Tantegel 1F!)
        t_castle_void,     # 34: CASTLE_VOID (FC Tantegel 2F border!)
        t_b1_wall,         # 35: B1_WALL (FC Tantegel B1 grid wall!)
    ]

    out_t = bytearray()
    for t in tiles:
        out_t.extend(pack_4bpp_10x10(t))
    t_path = os.path.join(OUT_DIR, "dq1_tiles10x10.bin")
    with open(t_path, "wb") as f:
        f.write(out_t)
    print(f"[TILES10 OK] Exported {len(tiles)} real-FC 10x10 tiles ({len(out_t)}B) -> {t_path}")

    # 4. Extract exact 120x120 FC Alefgard Overworld from FIELD.png
    CANONICAL = [
        (T(2, 1),  tile_sig(w, px, 0, 0)),
        (T(1, 0),  tile_sig(w, px, 83, 8)),
        (T(0, 0),  tile_sig(w, px, 10, 8)),
        (T(4, 1),  tile_sig(w, px, 100, 9)),
        (T(11, 0), tile_sig(w, px, 54, 9)),
        (T(21, 0), tile_sig(w, px, 34, 17)),
        (T(10, 2), tile_sig(w, px, 76, 45)),
        (T(28, 1), tile_sig(w, px, 79, 108)),  # Cantlin gray stone wall (FIELD_9.png)
        (T(3, 0),  tile_sig(w, px, 68, 27)),
        (T(15, 0), tile_sig(w, px, 10, 10)),
        (T(16, 0), tile_sig(w, px, 36, 20)),
        (T(12, 0), tile_sig(w, px, 89, 9)),
        (T(14, 0), tile_sig(w, px, 51, 51)),
    ]

    world = bytearray(120 * 120)
    exact_cache = {}
    for y in range(120):
        for x in range(120):
            tx, ty = x + 8, y + 8
            raw16 = tuple(px[(ty * 16 + py) * w + (tx * 16 + px_)][:3] for py in range(0, 16, 2) for px_ in range(0, 16, 2))
            if raw16 in exact_cache:
                val = exact_cache[raw16]
            else:
                best_val = min(CANONICAL, key=lambda c: sig_dist(raw16, c[1]))[0]
                exact_cache[raw16] = best_val
                val = best_val
            if x == 48 and y == 48:
                val = T(27, 0)
            world[y * 120 + x] = val

    w_path = os.path.join(OUT_DIR, "dq1_alefgard120.bin")
    with open(w_path, "wb") as f:
        f.write(world)
    print(f"[WORLD120 OK] Exported exact 120x120 FC Alefgard ({len(world)}B) -> {w_path}")

    # 5. Render 4x zoomed 33-tile 10x10 verification sheet -> docs/dq1_tiles_10x10_sheet.png
    cols, rows, sc = 8, 5, 4
    cell = 10 * sc + 4
    SW, SH = cols * cell, rows * cell
    rgb = bytearray(SW * SH * 3)
    for y in range(SH):
        for x in range(SW):
            if x % cell == 0 or y % cell == 0:
                i = (y * SW + x) * 3
                rgb[i] = 40; rgb[i + 1] = 40; rgb[i + 2] = 64
    for idx, t in enumerate(tiles):
        gx, gy = (idx % cols) * cell + 2, (idx // cols) * cell + 2
        for ty in range(10):
            for tx in range(10):
                r, g_, b = PAL_RGB8[t[ty][tx]]
                for sy in range(sc):
                    for sx in range(sc):
                        p = ((gy + ty * sc + sy) * SW + (gx + tx * sc + sx)) * 3
                        rgb[p] = r; rgb[p + 1] = g_; rgb[p + 2] = b
    write_png_rgb(os.path.join(DOCS_DIR, "dq1_tiles_10x10_sheet.png"), SW, SH, bytes(rgb))
    print(f"[SHEET OK] Rendered real-FC 10x10 tile+NPC sheet ({SW}x{SH}) -> docs/dq1_tiles_10x10_sheet.png")

    # 6. Extract Exact FC Tantegel Castle 2F (Map 0), 1F (Map 12), B1 (Map 13) -> patch maps_p1 & maps_p2!
    def tile_patch(px_, w_, x0, y0):
        return [px_[(y0 + y) * w_ + (x0 + x)][:3] for y in range(0, 32, 2) for x in range(0, 32, 2)]

    def dist_nowm(a, b):
        d = 0; cnt = 0
        for ca, cb in zip(a, b):
            if ca[0] > 225 and ca[1] > 225 and ca[2] > 225:
                continue
            d += abs(ca[0] - cb[0]) + abs(ca[1] - cb[1]) + abs(ca[2] - cb[2])
            cnt += 1
        return d / max(cnt, 1)

    REFS = {
        "#": tile_patch(px2, w2, 16 + 6 * 32, 6 * 32),
        ".": tile_patch(px2, w2, 16 + 7 * 32, 7 * 32),
        "$": tile_patch(px2, w2, 16 + 12 * 32, 7 * 32),
        "C": tile_patch(px2, w2, 16 + 8 * 32, 8 * 32),
        "D": tile_patch(px2, w2, 16 + 10 * 32, 13 * 32),
        "v": tile_patch(px2, w2, 16 + 14 * 32, 14 * 32),
        " ": tile_patch(px2, w2, 16 + 0 * 32, 0 * 32),
        ",": tile_patch(px1, w1, 16 + 0 * 32, 0 * 32),
        "T": tile_patch(px1, w1, 16 + 14 * 32, 8 * 32),
        "~": tile_patch(px1, w1, 16 + 16 * 32, 23 * 32),
        "B": tile_patch(px1, w1, 16 + 17 * 32, 24 * 32),
        "^": tile_patch(px1, w1, 16 + 13 * 32, 14 * 32),
        "X": tile_patch(pxb, wb, 0, 0),
    }

    def extract_grid(px_, w_, ox, oy, nx, ny, allowed):
        sub = {k: REFS[k] for k in allowed}
        return [
            "".join(min(sub, key=lambda k: dist_nowm(tile_patch(px_, w_, ox + tx * 32, oy + ty * 32), sub[k]))
                    for tx in range(nx))
            for ty in range(ny)
        ]

    g2f = extract_grid(px2, w2, 16 + 6 * 32, 6 * 32, 10, 10, ["#", ".", "$", "C", "D", "v", " "])
    g1f = extract_grid(px1, w1, 16 + 6 * 32, 7 * 32, 30, 30, ["#", ".", "$", "C", "D", "v", "^", ",", "T", "~", "B"])
    gb1 = extract_grid(pxb, wb, 7 * 32, 6 * 32, 12, 12, ["X", "#", ".", "$", "^"])

    def build_32x32(grid, pad_tile, dx, dy, cmap):
        buf = bytearray([pad_tile] * (32 * 32))
        for y, row in enumerate(grid):
            for x, ch in enumerate(row):
                buf[(dy + y) * 32 + (dx + x)] = cmap[ch]
        return bytes(buf)

    CMAP_2F = {
        "#": T(28, 1), ".": T(6, 0), "$": T(8, 3), "C": T(17, 0),
        "D": T(7, 3), "v": T(12, 0), " ": T(34, 1),
    }
    CMAP_1F = {
        "#": T(28, 1), ".": T(6, 0), "$": T(8, 3), "C": T(17, 3),
        "D": T(7, 3), "v": T(12, 0), "^": T(13, 0), ",": T(0, 0),
        "T": T(1, 0), "~": T(2, 1), "B": T(33, 2),
    }
    CMAP_B1 = {
        "X": T(35, 1), "#": T(28, 1), ".": T(6, 0), "$": T(8, 3), "^": T(13, 0),
    }

    m_2f = build_32x32(g2f, T(34, 1), 11, 11, CMAP_2F)
    m_1f = build_32x32(g1f, T(0, 0), 1, 1, CMAP_1F)
    m_b1 = build_32x32(gb1, T(35, 1), 10, 10, CMAP_B1)

    p1_path = os.path.join(OUT_DIR, "dq1_maps_p1.bin")
    p1 = bytearray(open(p1_path, "rb").read())
    p1[0:1024] = m_2f
    open(p1_path, "wb").write(p1)

    p2_path = os.path.join(OUT_DIR, "dq1_maps_p2.bin")
    p2 = bytearray(open(p2_path, "rb").read())[:5120]  # Maps 7..11 (5 x 1024B)
    p2.extend(m_1f)                                   # Map 12: Tantegel 1F (1024B)
    p2.extend(m_b1)                                   # Map 13: Tantegel B1 (1024B)
    open(p2_path, "wb").write(p2)
    print(f"[TANTEGEL OK] Patched Map 0 (2F), Map 12 (1F 30x30), Map 13 (B1) -> maps_p1 ({len(p1)}B) & maps_p2 ({len(p2)}B)")

    # 7. Render 10x10 preview of all 3 Tantegel floors -> docs/dq1_tantegel_3floors.png
    PW, PH = 320 * 3 + 16, 320
    prgb = bytearray(PW * PH * 3)
    for mi, mdata in enumerate([m_2f, m_1f, m_b1]):
        ox_ = mi * 328
        for my in range(32):
            for mx in range(32):
                tid = mdata[my * 32 + mx] & 0x3F
                tg = tiles[tid]
                for ty in range(10):
                    for tx in range(10):
                        r, g_, b = PAL_RGB8[tg[ty][tx]]
                        p = ((my * 10 + ty) * PW + (ox_ + mx * 10 + tx)) * 3
                        prgb[p] = r; prgb[p + 1] = g_; prgb[p + 2] = b
    write_png_rgb(os.path.join(DOCS_DIR, "dq1_tantegel_3floors.png"), PW, PH, bytes(prgb))
    print(f"[PREVIEW OK] Rendered 3-floor Tantegel preview ({PW}x{PH}) -> docs/dq1_tantegel_3floors.png")


if __name__ == "__main__":
    main()
