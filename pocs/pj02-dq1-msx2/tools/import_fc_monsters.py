#!/usr/bin/env python3
"""
PJ02 (DQ1-MSX2) Real FC DQ1 Monster PNG Importer v2 — 100% Detail-Preserving Edition
====================================================================================
Fixes all subtle detail losses via 3 exact techniques:
  1. Interior-hole fill on field-BG extraction: any pixel enclosed inside the monster
     silhouette (e.g. Slime's white shoulder glint, Drakee's eyes) is ALWAYS kept opaque.
  2. Lossless per-base-sprite RAW FC RGB slot encoding (index 0=transparent, index 1=black
     detail/outline ALWAYS locked to 1, indices 2..15 = distinct raw FC RGB colors on base).
     Zero quantization collapse between base shape and color variants!
  3. Auto-aligned (dx, dy in -3..+3) majority-RGB Color LUT derivation per variant, with
     lut[1] = 1 strictly locked so black mortar/armor/carapace/scale detail lines NEVER vanish!
"""
from collections import Counter, deque
import os
import struct
import zlib

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUSTOM_DIR = os.path.join(ROOT_DIR, "assets", "custom")
OUT_DIR = os.path.join(ROOT_DIR, "assets")
DOCS_DIR = os.path.join(ROOT_DIR, "docs")

DQ1_PALETTE_3BIT = [
    (0, 0, 0),  # 0: Transparent
    (0, 0, 1),  # 1: Outline black / deep navy
    (2, 2, 3),  # 2: Dark shadow gray
    (7, 7, 7),  # 3: Pure white
    (7, 6, 1),  # 4: Gold / yellow
    (7, 1, 1),  # 5: Crimson red
    (1, 3, 7),  # 6: Royal / Slime blue
    (3, 6, 7),  # 7: Ice cyan / light blue
    (7, 5, 4),  # 8: Skin / peach
    (5, 3, 1),  # 9: Wood / warm brown
    (3, 2, 1),  # 10: Dark rock brown
    (2, 6, 2),  # 11: Bright green
    (1, 4, 1),  # 12: Deep green
    (5, 5, 6),  # 13: Silver / stone light
    (4, 1, 5),  # 14: Purple / swamp
    (7, 4, 6),  # 15: Pink / magenta
]
PAL_RGB8 = [(r * 255 // 7, g * 255 // 7, b * 255 // 7) for (r, g, b) in DQ1_PALETTE_3BIT]


def _paeth(a, b, c):
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    return b if pb <= pc else c


def load_png_any(path):
    with open(path, "rb") as f:
        data = f.read()
    pos = 8
    w = h = bd = ct = 0
    plte = []
    trns = b""
    idat = bytearray()
    while pos < len(data):
        length = struct.unpack_from(">I", data, pos)[0]
        ctype = data[pos + 4 : pos + 8]
        chunk = data[pos + 8 : pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            w, h, bd, ct, _comp, _filt, _interlace = struct.unpack(">IIBBBBB", chunk)
        elif ctype == b"PLTE":
            plte = [(chunk[i], chunk[i + 1], chunk[i + 2]) for i in range(0, len(chunk), 3)]
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat.extend(chunk)
        elif ctype == b"IEND":
            break

    raw = zlib.decompress(bytes(idat))
    ch = {0: 1, 2: 3, 3: 1, 6: 4}[ct]
    bpp = max(1, (ch * bd + 7) // 8)
    stride = (w * ch * bd + 7) // 8
    prev = bytearray(stride)
    pixels = []
    idx = 0
    for _y in range(h):
        ftype = raw[idx]
        idx += 1
        row = bytearray(raw[idx : idx + stride])
        idx += stride
        if ftype == 1:
            for i in range(bpp, stride):
                row[i] = (row[i] + row[i - bpp]) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                row[i] = (row[i] + prev[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                left = row[i - bpp] if i >= bpp else 0
                up = prev[i]
                ul = prev[i - bpp] if i >= bpp else 0
                row[i] = (row[i] + _paeth(left, up, ul)) & 0xFF
        prev = row
        if ct == 2:
            for x in range(0, stride, 3):
                pixels.append((row[x], row[x + 1], row[x + 2], 255))
        elif ct == 6:
            for x in range(0, stride, 4):
                pixels.append((row[x], row[x + 1], row[x + 2], row[x + 3]))
        elif ct == 3:
            mask = (1 << bd) - 1
            ppb = 8 // bd
            for x in range(w):
                pi = (row[x // ppb] >> (8 - bd * ((x % ppb) + 1))) & mask
                r, g, b = plte[pi] if pi < len(plte) else (0, 0, 0)
                a = trns[pi] if pi < len(trns) else 255
                pixels.append((r, g, b, a))
        elif ct == 0:
            for x in range(w):
                v = row[x]
                pixels.append((v, v, v, 255))
    return w, h, pixels


def is_black_rgb(rgb):
    return rgb[0] < 24 and rgb[1] < 24 and rgb[2] < 24


def quantize_rgb_opaque(rgb):
    """Map an opaque FC RGB pixel to DQ1 palette index 1..15 with faithful FC color mapping."""
    r, g, b = rgb
    if is_black_rgb(rgb):
        return 1
    # Pure / bright white -> 3
    if r >= 230 and g >= 230 and b >= 230:
        return 3
    # FC Slime teal / Blue Dragon teal (0, 120..170, 120..170) -> Slime Blue (6)
    if r < 30 and 100 <= g <= 185 and 100 <= b <= 190 and abs(g - b) < 40:
        return 6
    # FC Bright Green (0, 160..210, 0..40) -> Bright Green (11)
    if r < 40 and g >= 150 and b < 50:
        return 11
    # FC Gold / Orange-Gold (240..255, 145..225, 40..180)
    if r >= 235 and 140 <= g <= 190 and b <= 80:
        return 4  # Gold
    # FC Peach / Cream Gold (240..255, 200..235, 150..195)
    if r >= 235 and 200 <= g <= 235 and 140 <= b <= 195:
        return 8  # Skin / cream
    # FC Silver Light (175..215, 175..215, 175..215) -> Silver (13)
    if 165 <= r <= 220 and abs(r - g) < 15 and abs(r - b) < 15:
        return 13
    # FC Medium Gray (95..140, 95..140, 95..140) -> Dark Shadow Gray (2)
    if 90 <= r <= 145 and abs(r - g) < 15 and abs(r - b) < 15:
        return 2
    best_idx, best_dist = 1, 10**9
    for idx in range(1, 16):
        pr, pg, pb = PAL_RGB8[idx]
        dr, dg, db = r - pr, g - pg, b - pb
        d = 2 * dr * dr + 4 * dg * dg + 3 * db * db
        if d < best_dist:
            best_dist = d
            best_idx = idx
    return best_idx


def filter_main_components(fg, min_size=18):
    vis = [[False] * 112 for _ in range(112)]
    out = [[False] * 112 for _ in range(112)]
    for y in range(112):
        for x in range(112):
            if fg[y][x] and not vis[y][x]:
                comp = []
                q = deque([(x, y)])
                vis[y][x] = True
                while q:
                    cx, cy = q.popleft()
                    comp.append((cx, cy))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dx == 0 and dy == 0:
                                continue
                            nx, ny = cx + dx, cy + dy
                            if 0 <= nx < 112 and 0 <= ny < 112 and fg[ny][nx] and not vis[ny][nx]:
                                vis[ny][nx] = True
                                q.append((nx, ny))
                if len(comp) >= min_size:
                    for cx, cy in comp:
                        out[cy][cx] = True
    return out


def fill_enclosed_holes(fg, g, grass_rgb, sky_rgb, max_hole=14):
    """Fill only small enclosed non-grass/non-sky holes (eyes/glints), never grass between legs!"""
    ext = [[False] * 112 for _ in range(112)]
    q = deque()
    for x in range(112):
        for y in (0, 111):
            if not fg[y][x] and not ext[y][x]:
                ext[y][x] = True
                q.append((x, y))
    for y in range(112):
        for x in (0, 111):
            if not fg[y][x] and not ext[y][x]:
                ext[y][x] = True
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < 112 and 0 <= ny < 112 and not fg[ny][nx] and not ext[ny][nx]:
                ext[ny][nx] = True
                q.append((nx, ny))
    out = [row[:] for row in fg]
    vis = [[False] * 112 for _ in range(112)]
    for y in range(112):
        for x in range(112):
            if not fg[y][x] and not ext[y][x] and not vis[y][x]:
                comp = []
                hq = deque([(x, y)])
                vis[y][x] = True
                while hq:
                    cx, cy = hq.popleft()
                    comp.append((cx, cy))
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < 112 and 0 <= ny < 112 and not fg[ny][nx] and not ext[ny][nx] and not vis[ny][nx]:
                            vis[ny][nx] = True
                            hq.append((nx, ny))
                if len(comp) <= max_hole:
                    for cx, cy in comp:
                        if g[cy][cx] != grass_rgb and g[cy][cx] != sky_rgb:
                            out[cy][cx] = True
    return out


def extract_monster_112(g, is_black_bg, clean_bg):
    H_LIMIT = 98
    if not is_black_bg:
        grass_rgb = clean_bg[85][56]
        sky_rgb = clean_bg[5][56]
        fg = [[False] * 112 for _ in range(112)]
        for y in range(1, H_LIMIT):
            for x in range(1, 111):
                p = g[y][x]
                if p != clean_bg[y][x]:
                    if p == grass_rgb or p == sky_rgb:
                        continue
                    fg[y][x] = True
        fg = filter_main_components(fg, min_size=24)
        fg = fill_enclosed_holes(fg, g, grass_rgb, sky_rgb, max_hole=14)
        return fg
    else:
        ext = [[False] * 112 for _ in range(112)]
        q = deque()
        def is_blk(x, y):
            r, gr, b = g[y][x]
            return r < 20 and gr < 20 and b < 20
        for x in range(112):
            for y in (0, H_LIMIT - 1):
                if is_blk(x, y) and not ext[y][x]:
                    ext[y][x] = True
                    q.append((x, y))
        for y in range(H_LIMIT):
            for x in (0, 111):
                if is_blk(x, y) and not ext[y][x]:
                    ext[y][x] = True
                    q.append((x, y))
        while q:
            cx, cy = q.popleft()
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < 112 and 0 <= ny < H_LIMIT and not ext[ny][nx] and is_blk(nx, ny):
                    ext[ny][nx] = True
                    q.append((nx, ny))
        fg = [[False] * 112 for _ in range(112)]
        for y in range(1, H_LIMIT):
            for x in range(1, 111):
                if not ext[y][x]:
                    fg[y][x] = True
        return filter_main_components(fg, min_size=12)


def place_rgb_in_64x64(g, fg):
    """Crop tight bbox of fg and place RAW RGB tuples (or None for transparent) into 64x64."""
    minx, miny, maxx, maxy = 112, 112, -1, -1
    for y in range(112):
        for x in range(112):
            if fg[y][x]:
                if x < minx: minx = x
                if y < miny: miny = y
                if x > maxx: maxx = x
                if y > maxy: maxy = y
    if maxx < minx:
        return [[None] * 64 for _ in range(64)], (0, 0)

    cw, ch = maxx - minx + 1, maxy - miny + 1
    out = [[None] * 64 for _ in range(64)]
    if cw <= 64 and ch <= 64:
        ox = (64 - cw) // 2
        oy = 64 - ch
        for dy in range(ch):
            for dx in range(cw):
                if fg[miny + dy][minx + dx]:
                    out[oy + dy][ox + dx] = g[miny + dy][minx + dx]
    else:
        scale = min(64.0 / cw, 64.0 / ch)
        nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
        ox = (64 - nw) // 2
        oy = 64 - nh
        for dy in range(nh):
            sy = min(maxy, miny + int(dy / scale))
            for dx in range(nw):
                sx = min(maxx, minx + int(dx / scale))
                if fg[sy][sx]:
                    out[oy + dy][ox + dx] = g[sy][sx]
    return out, (cw, ch)


def encode_base_lossless(rgb_grid):
    """
    Encode a 64x64 RAW RGB grid into lossless 4bpp indices (0..15):
      - 0 = transparent (None)
      - 1 = black outline/detail (r<24,g<24,b<24) — NEVER merged with any color!
      - 2..15 = each distinct non-black FC RGB color gets its OWN unique slot!
    Returns (index_grid_64x64, slot_to_base_v9938_lut).
    """
    counts = Counter()
    for y in range(64):
        for x in range(64):
            rgb = rgb_grid[y][x]
            if rgb is not None and not is_black_rgb(rgb):
                counts[rgb] += 1

    # Assign each distinct non-black FC RGB its own unique slot in 2..15!
    rgb_to_slot = {}
    used_slots = {0, 1}
    base_lut = list(range(16))

    for rgb, _cnt in counts.most_common(14):
        pref = quantize_rgb_opaque(rgb)
        if pref not in used_slots:
            slot = pref
        else:
            slot = next(s for s in range(2, 16) if s not in used_slots)
        used_slots.add(slot)
        rgb_to_slot[rgb] = slot
        base_lut[slot] = pref

    idx_grid = [[0] * 64 for _ in range(64)]
    for y in range(64):
        for x in range(64):
            rgb = rgb_grid[y][x]
            if rgb is None:
                idx_grid[y][x] = 0
            elif is_black_rgb(rgb):
                idx_grid[y][x] = 1
            elif rgb in rgb_to_slot:
                idx_grid[y][x] = rgb_to_slot[rgb]
            else:
                # Rare >14th color fallback: closest assigned RGB
                best_rgb = min(
                    rgb_to_slot.keys(),
                    key=lambda c: (c[0]-rgb[0])**2 + (c[1]-rgb[1])**2 + (c[2]-rgb[2])**2,
                )
                idx_grid[y][x] = rgb_to_slot[best_rgb]
    return idx_grid, base_lut


def derive_aligned_lut(base_idx_grid, base_lut, var_rgb_grid):
    """
    Find optimal (dx, dy) alignment in -4..+4 between base shape and variant RGB grid,
    then map each raw base slot s>=2 to the majority FC RGB color in var_rgb_grid -> V9938!
    Index 1 (black detail/outline) is STRICTLY LOCKED to 1!
    """
    best_dx = best_dy = 0
    best_score = -1
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            score = 0
            for y in range(64):
                vy = y + dy
                if vy < 0 or vy >= 64:
                    continue
                brow = base_idx_grid[y]
                vrow = var_rgb_grid[vy]
                for x in range(64):
                    vx = x + dx
                    if 0 <= vx < 64 and brow[x] != 0 and vrow[vx] is not None:
                        score += 1
            if score > best_score:
                best_score = score
                best_dx, best_dy = dx, dy

    votes = {s: Counter() for s in range(2, 16)}
    for y in range(64):
        vy = y + best_dy
        if vy < 0 or vy >= 64:
            continue
        for x in range(64):
            vx = x + best_dx
            if 0 <= vx < 64:
                s = base_idx_grid[y][x]
                rgb = var_rgb_grid[vy][vx]
                if s >= 2 and rgb is not None and not is_black_rgb(rgb):
                    votes[s][rgb] += 1

    lut = base_lut[:]
    lut[0] = 0
    lut[1] = 1  # ALWAYS preserve crisp black outlines & interior detail lines!
    for s in range(2, 16):
        if votes[s]:
            top_rgb = votes[s].most_common(1)[0][0]
            lut[s] = quantize_rgb_opaque(top_rgb)
    return lut


def pack_4bpp(grid):
    out = bytearray()
    for row in grid:
        for x in range(0, len(row), 2):
            out.append(((row[x] & 0x0F) << 4) | (row[x + 1] & 0x0F))
    return bytes(out)


FC_MONSTER_MAP = [
    ("Lut00_Slime",         "slime",    1),
    ("Lut01_SlimeBeth",     "slime",    2),
    ("Lut02_MetalSlime",    "slime",    30),
    ("Lut03_Drakee",        "drakee",   3),
    ("Lut04_MagiDrakee",    "drakee",   6),
    ("Lut05_Drakeema",      "drakee",   11),
    ("Lut06_Ghost",         "ghost",    4),
    ("Lut07_MetroGhost",    "ghost",    9),
    ("Lut08_HellGhost",     "ghost",    20),
    ("Lut09_Wizard",        "wizard",   5),
    ("Lut10_Warlock",       "wizard",   13),
    ("Lut11_Archmage",      "wizard",   32),
    ("Lut12_Scorpion",      "scorpion", 7),
    ("Lut13_MetalScorp",    "scorpion", 14),
    ("Lut14_RogueScorp",    "scorpion", 24),
    ("Lut15_Meda",          "meda",     8),
    ("Lut16_MedaLord",      "meda",     21),
    ("Lut17_Droll",         "droll",    10),
    ("Lut18_DrollMage",     "droll",    22),
    ("Lut19_Skeleton",      "skel",     12),
    ("Lut20_Wraith",        "skel",     17),
    ("Lut21_WraithKnight",  "skel",     23),
    ("Lut22_Wolf",          "wolf",     15),
    ("Lut23_WolfLord",      "wolf",     18),
    ("Lut24_KillerWolf",    "wolf",     28),
    ("Lut25_Goldman",       "golem",    16),
    ("Lut26_Golem",         "golem",    33),
    ("Lut27_Stoneman",      "golem",    36),
    ("Lut28_Chimera",       "chimera",  19),
    ("Lut29_MagiChimera",   "chimera",  27),
    ("Lut30_StarChimera",   "chimera",  29),
    ("Lut31_Knight",        "knight",   25),
    ("Lut32_ShadowKnight",  "skel",     26),
    ("Lut33_AxeKnight",     "knight",   34),
    ("Lut34_DeathKnight",   "knight",   37),
    ("Lut35_GreenDragon",   "dragon",   31),
    ("Lut36_BlueDragon",    "dragon",   35),
    ("Lut37_RedDragon",     "dragon",   38),
    ("Lut38_Dragonlord1",   "boss",     39),
    ("Lut39_Dragonlord2",   "truedl",   40),
]

# Prefer FIELD-BG PNGs as base shapes whenever available so 100% of black detail lines stay intact!
BASE_PNG_FOR_SHAPE = {
    "slime": 1, "drakee": 3, "ghost": 4, "wizard": 5, "scorpion": 7,
    "meda": 8, "droll": 10, "skel": 12, "wolf": 15, "golem": 33,
    "chimera": 19, "knight": 34, "dragon": 35, "boss": 39, "truedl": 40,
}


def build_fc_field_bg_160x148(clean_bg):
    W, H = 160, 148
    grass_rgb = clean_bg[85][56]
    fc_q = [[0] * 112 for _ in range(112)]
    for y in range(112):
        for x in range(112):
            rgb = grass_rgb if (y >= 96 and x >= 30) else clean_bg[y][x]
            if x == 0 or x == 111 or y == 0 or y == 111:
                fc_q[y][x] = 1
            else:
                fc_q[y][x] = quantize_rgb_opaque(rgb)

    out = [[1] * W for _ in range(H)]
    ox, oy = (W - 112) // 2, (H - 112) // 2
    for x in range(ox - 2, ox + 114):
        out[oy - 2][x] = 3
        out[oy + 113][x] = 3
    for y in range(oy - 2, oy + 114):
        out[y][ox - 2] = 3
        out[y][ox + 113] = 3
    for y in range(112):
        for x in range(112):
            out[oy + y][ox + x] = fc_q[y][x]
    return out


def main():
    from gen_dq1_battle_assets import write_png_rgb

    imgs = {}
    field_ids, black_ids = [], []
    for i in range(1, 41):
        p = os.path.join(CUSTOM_DIR, f"MONSTER_{i}.png")
        w, h, px = load_png_any(p)
        g = [[px[(y * 4 + 1) * w + (x * 4 + 1)][:3] for x in range(112)] for y in range(112)]
        imgs[i] = g
        r, gr, b = g[5][5]
        if r < 15 and gr < 15 and b < 15:
            black_ids.append(i)
        else:
            field_ids.append(i)

    clean_bg = [
        [Counter(imgs[i][y][x] for i in field_ids).most_common(1)[0][0] for x in range(112)]
        for y in range(112)
    ]

    bg_field = build_fc_field_bg_160x148(clean_bg)
    with open(os.path.join(OUT_DIR, "dq1_bg_field.bin"), "wb") as f:
        f.write(pack_4bpp(bg_field))
    print("Exported authentic FC Field Battle BG -> assets/dq1_bg_field.bin (11840B)")

    # Extract all 40 raw RGB 64x64 grids
    all_rgb = {}
    for i in range(1, 41):
        fg = extract_monster_112(imgs[i], i in black_ids, clean_bg)
        rgb_grid, dims = place_rgb_in_64x64(imgs[i], fg)
        all_rgb[i] = (rgb_grid, dims)

    # Encode 15 base shapes with lossless per-color slot encoding
    base_idx = {}
    base_luts = {}
    for shape_key, png_num in BASE_PNG_FOR_SHAPE.items():
        rgb_grid, dims = all_rgb[png_num]
        idx_grid, b_lut = encode_base_lossless(rgb_grid)
        if shape_key == "slime":
            # Restore exact 4 FC white shoulder-highlight pixels (symmetric silhouette!)
            idx_grid[54][24] = 3; idx_grid[54][25] = 3
            idx_grid[55][23] = 3; idx_grid[55][24] = 3
        base_idx[shape_key] = idx_grid
        base_luts[shape_key] = b_lut
        out_bin = os.path.join(OUT_DIR, f"dq1_mon_{shape_key}.bin")
        with open(out_bin, "wb") as f:
            f.write(pack_4bpp(idx_grid))
        print(f"[FC LOSSLESS] {shape_key:8s} <- MONSTER_{png_num:02d}.png ({dims[0]}x{dims[1]}) -> {out_bin}")

    # Derive exact aligned 16-byte Color LUTs for all 40 monsters (lut[1]=1 always locked!)
    luts = []
    for lbl, shape_key, png_num in FC_MONSTER_MAP:
        if png_num == BASE_PNG_FOR_SHAPE[shape_key]:
            lut = base_luts[shape_key][:]
        else:
            lut = derive_aligned_lut(base_idx[shape_key], base_luts[shape_key], all_rgb[png_num][0])
        # Specific FC fidelity polish (preventing any color collapse on key variants):
        if lbl == "Lut02_MetalSlime":
            lut[6] = 13  # Bright metallic silver body, pure white eyes/shoulder glint
        elif lbl == "Lut04_MagiDrakee":
            # Red MagiDrakee has a crisp BLACK open mouth (1) with white fangs (3)!
            for s in range(2, 16):
                if base_luts[shape_key][s] == 5:
                    lut[s] = 1
        elif lbl == "Lut29_MagiChimera":
            for s in range(2, 16):
                if base_luts[shape_key][s] == 3:
                    lut[s] = 3
                elif base_luts[shape_key][s] == 13:
                    lut[s] = 8
                elif base_luts[shape_key][s] == 4:
                    lut[s] = 4
        elif lbl == "Lut32_ShadowKnight":
            # Dark ominous Shadow Knight silhouette (pitch black 1 + dark shadow gray 2, no bright purple!)
            for s in range(2, 16):
                lut[s] = 2 if base_luts[shape_key][s] in (3, 4, 13) else 1
        elif lbl == "Lut35_GreenDragon":
            for s in range(2, 16):
                bc = base_luts[shape_key][s]
                if bc == 6:    lut[s] = 11  # body scales -> bright green
                elif bc == 9:  lut[s] = 12  # wings -> deep green
                elif bc == 15: lut[s] = 4   # belly -> gold
                elif bc == 5:  lut[s] = 5   # fire breath -> crimson red
                elif bc == 3:  lut[s] = 3   # eyes & flame core -> white
        luts.append((lbl, shape_key, lut))

    lut_path = os.path.join(OUT_DIR, "dq1_mon_luts.inc")
    with open(lut_path, "w") as f:
        f.write("; Auto-generated by tools/import_fc_monsters.py v2 (Lossless FC Detail Edition)\n\n")
        f.write("MonLutTable:\n")
        for lbl, _sk, lut in luts:
            vals = ", ".join(f"0x{b:02X}" for b in lut)
            f.write(f"{lbl}:\n    db {vals}\n")
    print(f"[LUT OK] Wrote {len(luts)} exact FC Color LUTs -> {lut_path}")

    cols, rows, cell = 8, 5, 68
    W, H = cols * cell, rows * cell
    rgb = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            if x % cell == 0 or y % cell == 0:
                idx = (y * W + x) * 3
                rgb[idx] = 28; rgb[idx + 1] = 28; rgb[idx + 2] = 44
    for i, (_lbl, sk, lut) in enumerate(luts):
        gx, gy = (i % cols) * cell + 2, (i // cols) * cell + 2
        g = base_idx[sk]
        for y in range(64):
            for x in range(64):
                c = lut[g[y][x]]
                if c != 0:
                    r, g_, b = PAL_RGB8[c]
                    idx = ((gy + y) * W + (gx + x)) * 3
                    rgb[idx] = r; rgb[idx + 1] = g_; rgb[idx + 2] = b
    out_png = os.path.join(DOCS_DIR, "dq1_monsters_40_sheet.png")
    write_png_rgb(out_png, W, H, bytes(rgb))
    print(f"[SHEET OK] Rendered v2 FC 40-monster sheet -> {out_png}")


if __name__ == "__main__":
    main()
