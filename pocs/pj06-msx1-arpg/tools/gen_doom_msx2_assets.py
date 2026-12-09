#!/usr/bin/env python3
"""
PJ06 CHALLENGE CH-2 — MSX2-DOOM: E1M1 HANGAR 86 (V9938 SCREEN 5: 256x212, 16 Custom RGB Colors!)
16-Color Atlas, Custom 512-Color DOOM Palette, Byte-RLE Compressor, & 64-Column Math LUT Generator
-> build/doom_msx2_assets/
"""
import os
import math
import shutil
import struct
import zlib

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
OUT_DIR = os.path.join(BASE_DIR, "build", "doom_msx2_assets")
V3_DIR = os.path.join(BASE_DIR, "build", "doom_ch1_v3_assets")
os.makedirs(OUT_DIR, exist_ok=True)

# Authentic 1993 DOOM E1M1 16-Color MSX2 V9938 Palette (R, G, B in 0..7):
DOOM_PAL_RGB7 = [
    (0, 0, 0),  # 0: Transparent / Pure Black
    (1, 1, 2),  # 1: Deep Void Shadow / Dark Gunmetal
    (2, 2, 3),  # 2: Dark UAC Steel (STARGR Far / Shaded)
    (4, 4, 5),  # 3: Mid UAC Steel (STARGR Mid & STBAR)
    (6, 6, 7),  # 4: Bright Brushed Steel / Highlight
    (3, 2, 1),  # 5: Dark Rust Brown (BROWN1 / Imp Fur)
    (5, 4, 2),  # 6: Authentic DOOM STARTAN Tan / Ochre
    (7, 6, 4),  # 7: Warm Tan Highlight / DOOMGUY Skin / Gold
    (4, 1, 1),  # 8: Deep Hell Crimson (RED-KEY Wall / Blood)
    (7, 2, 1),  # 9: Bright Hell Red (Imp Eyes, Red Key, Medkit Cross, Target Lock)
    (7, 5, 1),  # 10: Blazing Amber / Orange (Fireball, Muzzle Flash, HUD Digits)
    (1, 4, 1),  # 11: Dark Toxic Green (NUKAGE1 Base / Exit Frame)
    (2, 7, 2),  # 12: Glowing Acid Nukage Green (NUKAGE1 Glow / Exit Core / Barrel Slime)
    (1, 2, 4),  # 13: Deep DOOM FLAT14 Indigo-Blue Carpet / Distant Mountain
    (2, 4, 6),  # 14: Mid Phobos Sky Blue / Carpet Highlight
    (5, 7, 7),  # 15: Bright Phobos Horizon Cyan-White / Muzzle Core / Medkit White
]


def save_png_indexed(path, pixels_256x256, w=256, h=256):
    """Save 256x256 4-bit indexed preview PNG for visual inspection."""
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        row_off = y * w
        for x in range(w):
            r7, g7, b7 = DOOM_PAL_RGB7[pixels_256x256[row_off + x] & 15]
            raw.extend((r7 * 36, g7 * 36, b7 * 36))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def pack_4bpp(pixels_256x256):
    """Pack 256x256 pixel array (values 0..15) into 32,768B MSX2 SCREEN 5 VRAM page."""
    out = bytearray(256 * 128)
    idx = 0
    for i in range(0, len(pixels_256x256), 2):
        out[idx] = ((pixels_256x256[i] & 15) << 4) | (pixels_256x256[i + 1] & 15)
        idx += 1
    return out


def rle_encode_scanlines(data):
    """
    Ultra-compact Z80 Scanline-Aware Byte-RLE format (128B = 1 SCREEN 5 scanline):
      0x00          = End of stream
      0x80, N       = Repeat previous 128B scanline N times (1..128) via OTIR!
      0x01..0x7F    = Literal run of N bytes (1..127)
      0x81..0xFF    = Repeat run of (b & 0x7F) + 2 copies (3..129) of next byte
    """
    assert len(data) % 128 == 0
    out = bytearray()
    prev = None
    n_lines = len(data) // 128
    y = 0
    while y < n_lines:
        line = data[y * 128:(y + 1) * 128]
        if prev is not None and line == prev:
            cnt = 1
            while y + cnt < n_lines and cnt < 128 and data[(y + cnt) * 128:(y + cnt + 1) * 128] == prev:
                cnt += 1
            out.append(0x80)
            out.append(cnt)
            y += cnt
            continue
        i = 0
        while i < 128:
            r = 1
            while i + r < 128 and line[i + r] == line[i] and r < 128:
                r += 1
            if r >= 3:
                out.append(0x80 | (r - 2))
                out.append(line[i])
                i += r
            else:
                start = i
                while i < 128 and (i - start) < 127:
                    if i + 2 < 128 and line[i] == line[i + 1] == line[i + 2]:
                        break
                    i += 1
                out.append(i - start)
                out.extend(line[start:i])
        prev = line
        y += 1
    out.append(0x00)
    return bytes(out)


def build_palette_and_luts():
    # 1) 32B V9938 Palette Table (Port $9A: byte0=(R<<4)|B, byte1=G)
    pal = bytearray()
    for r, g, b in DOOM_PAL_RGB7:
        pal.append(((r & 7) << 4) | (b & 7))
        pal.append(g & 7)

    # 2) Trig & 8-bit DDA LUTs (1.0 cell = 16 units!)
    sin_tbl = bytearray()
    cos_tbl = bytearray()
    for a in range(256):
        rad = a * 2.0 * math.pi / 256.0
        sin_tbl.append(int(round(math.sin(rad) * 127.0)) & 0xFF)
        cos_tbl.append(int(round(math.cos(rad) * 127.0)) & 0xFF)

    dd_8 = bytearray()
    for r in range(128):
        v = 255 if r == 0 else min(255, int(round(2048.0 / r)))
        dd_8.append(v)

    # Half-height table in EXACT 1px units (2..64 -> 4px..128px tall inside 256x128 viewport!)
    # 1.0 cell (d=16) -> half_h = 64 (full 128px!), 2.0 cells (d=32) -> 32 (64px!), 4.0 cells (d=64) -> 16 (32px!)
    half_h = bytearray()
    for d in range(256):
        if d <= 16:
            h = 64
        else:
            h = max(2, min(64, int(round(1024.0 / d))))
        half_h.append(h)

    # 64-column ray angle offsets (67.5 deg FOV: -24..+23 across 64 crisp 4px columns!) & fisheye cos_fix!
    col_ang = bytearray()
    cos_fix = bytearray()
    for c in range(64):
        off = int(round((c - 31.5) * (48.0 / 64.0)))
        col_ang.append(off & 0xFF)
        rad = off * 2.0 * math.pi / 256.0
        cos_fix.append(min(255, int(round(math.cos(rad) * 256.0))))

    # 512-entry Quarter-Square LUT
    sq_lo = bytearray()
    sq_hi = bytearray()
    for i in range(512):
        q = (i * i) // 4
        sq_lo.append(q & 0xFF)
        sq_hi.append((q >> 8) & 0xFF)

    # Sprite 1/z reciprocal (d in 1/16-cell units -> min(255, round(1024/d)))
    spr_recip = bytearray()
    for d in range(256):
        spr_recip.append(255 if d <= 4 else min(255, int(round(1024.0 / d))))

    for fn, data in [
        ("palette32.bin", pal),
        ("sin256.bin", sin_tbl),
        ("cos256.bin", cos_tbl),
        ("dd_8bit128.bin", dd_8),
        ("half_h256.bin", half_h),
        ("col_ang64.bin", col_ang),
        ("cos_fix64.bin", cos_fix),
        ("sq_lo512.bin", sq_lo),
        ("sq_hi512.bin", sq_hi),
        ("spr_recip256.bin", spr_recip),
    ]:
        with open(os.path.join(OUT_DIR, fn), "wb") as f:
            f.write(data)


def build_page2_wall_atlas():
    """
    VRAM Page 2 (256x256, Y=512..767): 8 Rich 16-Color 64x128 DOOM E1M1 Architectural Wall Textures!
    Every texture is centered at local y=64 so HMMM(sy = base_y + 64 - half_h, ny = 2*half_h)
    ALWAYS centers the horizontal tech stripe / door hazard / exit switch at ANY distance!!
      Top Half (y=0..127):
        Tex 0 (x=0..63)   : STARGR UAC Steel (Bright E/W face) — brushed steel panels, bolts, glowing conduit!
        Tex 1 (x=64..127) : STARGR UAC Steel (Shaded N/S face) — dark steel contrast!
        Tex 2 (x=128..191): STARTAN / BROWN1 (Bright E/W face) — iconic DOOM tan armor plates & vents!
        Tex 3 (x=192..255): STARTAN / BROWN1 (Shaded N/S face) — deep rust-brown contrast!
      Bot Half (y=128..255):
        Tex 4 (x=0..63)   : BIGDOOR Heavy Steel Airlock — blast door seam + red/amber hazard band!
        Tex 5 (x=64..127) : EXIT Glowing Emerald Reactor Switch — armored UAC switch console!
        Tex 6 (x=128..191): RED-KEY Hell Crimson Tech — blood-red & rust tech brick panels!
        Tex 7 (x=192..255): SHADOW Far-Distance Fog Wall — deep dark gunmetal/shadow!
    """
    pg = bytearray(256 * 256)

    def px(x, y, c):
        if 0 <= x < 256 and 0 <= y < 256:
            pg[y * 256 + x] = c & 15

    # Helper: Paint a 64x128 wall block at (ox, oy)
    def paint_stargr(ox, oy, c_hi, c_mid, c_dk, c_seam, c_led):
        for ly in range(128):
            for lx in range(64):
                # 2 vertical steel armor panels per 64px (each 32px wide)
                u = lx & 31
                c = c_mid
                if u == 0 or u == 31:
                    c = c_seam                      # Crisp dark vertical panel seam!
                elif u == 1 or u == 2:
                    c = c_hi                        # Metallic left bevel highlight!
                elif u == 29 or u == 30:
                    c = c_dk                        # Right bevel shadow!
                elif (u % 8 == 0):
                    c = c_dk                        # Subtle vertical steel fluting!
                # Horizontal architectural ribs (centered around y=64!)
                dy = abs(ly - 64)
                if dy in (12, 13, 36, 37, 58, 59):
                    c = c_seam
                elif dy == 14 or dy == 38:
                    c = c_hi
                elif dy < 12:
                    # Centered recessed horizontal tech conduit & glowing UAC status bars!
                    c = c_dk if (ly & 1) == 0 else c_seam
                    if 6 <= u <= 25 and 58 <= ly <= 69:
                        if dy <= 2 and (u in (10, 11, 14, 15, 20, 21)):
                            c = c_led               # Glowing UAC LED indicator!
                        elif 60 <= ly <= 67 and u in (6, 25):
                            c = c_hi
                # Corner rivets on panels
                if (u in (4, 27)) and (dy in (18, 32, 46)):
                    c = c_seam if (lx & 1) else c_hi
                px(ox + lx, oy + ly, c)

    def paint_startan(ox, oy, c_hi, c_mid, c_dk, c_seam):
        for ly in range(128):
            for lx in range(64):
                u = lx & 31
                c = c_mid
                if u == 0 or u == 31:
                    c = c_seam                      # Deep armor plate seam!
                elif u == 1:
                    c = c_hi                        # Sunlit tan bevel!
                elif u == 30:
                    c = c_dk                        # Shadow bevel!
                elif u in (12, 19):
                    c = c_dk                        # Recessed armored center rib!
                # Horizontal panel breaks & dark vents
                dy = abs(ly - 64)
                if dy in (16, 42, 60):
                    c = c_seam
                elif dy == 17 or dy == 43:
                    c = c_hi
                elif dy < 8 and 8 <= u <= 23:
                    # Iconic STARTAN horizontal dark ribbed tech band!
                    c = c_seam if (ly & 1) == 0 else c_dk

                px(ox + lx, oy + ly, c)

    def paint_bigdoor(ox, oy):
        for ly in range(128):
            for lx in range(64):
                c = 3                               # Mid brushed steel
                # Heavy vertical blast door frame & center split
                if lx in (0, 1, 31, 32, 62, 63):
                    c = 1                           # Deep seam
                elif lx in (2, 3, 33, 34):
                    c = 4                           # Bright steel bevel
                elif lx in (29, 30, 60, 61):
                    c = 2                           # Shaded bevel
                elif (lx & 7) == 0:
                    c = 2                           # Industrial vertical ribs
                dy = abs(ly - 64)
                if dy in (10, 11, 34, 35):
                    c = 1
                elif dy < 8:
                    # Iconic Red/Amber Caution Hazard Stripe across Airlock Center!
                    stripe = ((lx + (ly & 0xFC)) >> 3) & 1
                    c = 9 if stripe == 0 else 10
                    if lx in (0, 1, 31, 32, 62, 63):
                        c = 1
                elif dy < 20 and 12 <= (lx & 31) <= 20:
                    c = 4 if (ly & 2) else 2        # Heavy lock bolts
                px(ox + lx, oy + ly, c)

    def paint_exit(ox, oy):
        for ly in range(128):
            for lx in range(64):
                c = 2
                if lx in (0, 1, 62, 63):
                    c = 1
                elif lx in (2, 3):
                    c = 3
                dy = abs(ly - 64)
                # Glowing Emerald Reactor Core & Switch Panel in center!
                if 14 <= lx <= 49 and dy <= 24:
                    if lx in (14, 15, 48, 49) or dy in (23, 24):
                        c = 4                       # Chrome bezel
                    elif 20 <= lx <= 43 and dy <= 16:
                        if dy <= 6 and 26 <= lx <= 37:
                            c = 15 if ((lx + ly) & 3) == 0 else 12  # Blazing green-white switch!
                        else:
                            c = 12 if ((lx ^ ly) & 1) else 11       # Glowing emerald panel!
                    else:
                        c = 1
                elif dy in (30, 31, 52, 53):
                    c = 11
                px(ox + lx, oy + ly, c)

    def paint_redkey_wall(ox, oy):
        for ly in range(128):
            for lx in range(64):
                # Staggered Hell Crimson-Brown Tech Bricks!
                row = ly >> 4
                bx = (lx + ((row & 1) * 16)) & 31
                by = ly & 15
                c = 8                               # Deep Hell Crimson
                if bx == 0 or by == 0:
                    c = 1                           # Dark mortar
                elif bx == 1 or by == 1:
                    c = 9                           # Red glow edge
                elif by >= 14 or bx >= 30:
                    c = 5                           # Rust brown shadow

                # Center crimson warning conduit
                if abs(ly - 64) <= 4 and by != 0:
                    c = 9 if (lx & 4) else 8
                px(ox + lx, oy + ly, c)

    def paint_shadow_wall(ox, oy):
        for ly in range(128):
            for lx in range(64):
                u = lx & 31
                c = 1                               # Deep void gunmetal
                if u in (2, 3, 16):
                    c = 2                           # Faint distant silhouette ribs!
                elif abs(ly - 64) <= 3 and (u & 3) == 0:
                    c = 2
                px(ox + lx, oy + ly, c)

    # Bake ALL 8 64x128 Textures into Page 2!
    paint_stargr(0,   0,   c_hi=4, c_mid=3, c_dk=2, c_seam=1, c_led=12)  # Tex 0: STARGR Bright
    paint_stargr(64,  0,   c_hi=3, c_mid=2, c_dk=1, c_seam=1, c_led=11)  # Tex 1: STARGR Shaded
    paint_startan(128, 0,  c_hi=7, c_mid=6, c_dk=5, c_seam=1)            # Tex 2: STARTAN Bright
    paint_startan(192, 0,  c_hi=6, c_mid=5, c_dk=1, c_seam=1)            # Tex 3: STARTAN Shaded
    paint_bigdoor(0,  128)                                               # Tex 4: BIGDOOR Airlock
    paint_exit(64,    128)                                               # Tex 5: EXIT Switch
    paint_redkey_wall(128, 128)                                          # Tex 6: RED-KEY Crimson
    paint_shadow_wall(192, 128)                                          # Tex 7: SHADOW Fog

    save_png_indexed(os.path.join(OUT_DIR, "preview_page2.png"), pg)
    rle = rle_encode_scanlines(pack_4bpp(pg))
    with open(os.path.join(OUT_DIR, "page2_rle.bin"), "wb") as f:
        f.write(rle)
    print(f"  Page 2 Wall Atlas (8 x 64x128 16-color DOOM textures): 32,768B -> {len(rle):,}B RLE!")


def build_page3_sprite_and_sky_atlas():
    """
    VRAM Page 3 (256x256, Y=768..1023):
      - Y=0..63   (256x64): TRUE NON-REPEATING PANORAMIC PHOBOS SKY & MOUNTAINS (smooth clouds + layered peaks!)
      - Y=64..103 (160x40): 5 Full-Color 16-Color DOOMGUY Portraits (32x40 each: Center, Left, Right, Grin, Pain!)
      - Y=104..151(176x48): 3 Full-Color 48x48 1st-Person Weapons (Pistol, Pump Shotgun, Chaingun) + 32x32 Muzzle Flash!
      - Y=152..183(256x32): 8 True 16-Color 32x32 Close 3D Things (Imp, ImpCharge, Barrel, Explosion, Medkit, Ammo, RedKey, Fireball)
      - Y=184..199(128x16): 8 True 16-Color 16x16 Far LOD 3D Things!
    """
    pg = bytearray(256 * 256)

    def px(x, y, c):
        if 0 <= x < 256 and 0 <= y < 256:
            pg[y * 256 + x] = c & 15

    def rect(x0, y0, w, h, c):
        for yy in range(y0, y0 + h):
            for xx in range(x0, x0 + w):
                px(xx, yy, c)

    def ellip(cx, cy, rx, ry, c, y_max=255):
        for yy in range(int(cy - ry) - 1, int(cy + ry) + 2):
            if yy > y_max:
                continue
            for xx in range(int(cx - rx) - 1, int(cx + rx) + 2):
                dx = (xx - cx) / max(0.5, rx)
                dy = (yy - cy) / max(0.5, ry)
                if dx * dx + dy * dy <= 1.0:
                    px(xx, yy, c)

    # ------------------------------------------------------------------
    # 1) TRUE NON-REPEATING 256x64 PANORAMIC PHOBOS SKYBOX & MOUNTAINS!
    # ------------------------------------------------------------------
    for x in range(256):
        # Smooth multi-harmonic mountain ridgelines (periodic over 256px -> seamless 360-deg wrap!)
        a = x * 2.0 * math.pi / 256.0
        far_ridge = int(34 + 10 * math.sin(a * 2.0) + 6 * math.cos(a * 5.0 + 0.7) + 3 * math.sin(a * 11.0))
        near_ridge = int(45 + 8 * math.sin(a * 3.0 + 1.4) + 5 * math.cos(a * 7.0) + 2 * math.sin(a * 13.0))
        for y in range(64):
            if y < far_ridge:
                # Smooth Atmospheric Phobos sky gradient (deep indigo -> mid sky -> bright cyan horizon!)
                if y < 12:
                    c = 13
                elif y < 18:
                    c = 14 if ((x + y) & 1) else 13
                elif y < 32:
                    c = 14
                elif y < 40:
                    c = 15 if ((x + y) & 1) else 14
                else:
                    c = 15
                # Natural flat horizontal Phobos cloud streaks!
                if y in (8, 9) and ((18 <= x <= 76) or (112 <= x <= 148) or (198 <= x <= 244)):
                    c = 14 if y == 8 else 15
                elif y in (20, 21) and ((38 <= x <= 100) or (176 <= x <= 228)):
                    c = 15 if y == 20 else 14
                # Distant Martian moon disc in the sky around x=168, y=14!
                if (x - 168) ** 2 + (y - 15) ** 2 <= 28:
                    c = 7 if (x - 166) < 0 else 6
            elif y < near_ridge:
                # Far mountain range (indigo-steel silhouette with sunlit ridge rim!)
                c = 4 if y == far_ridge else (3 if y < far_ridge + 3 else 13)
            else:
                # Near dramatic dark-steel volcanic Phobos peaks!
                c = 2 if y < near_ridge + 3 else 1
                if y >= 58:
                    c = 5                           # Warm canyon haze near horizon base
            px(x, y, c)

    # ------------------------------------------------------------------
    # 2) 5 FULL-COLOR 16-COLOR DOOMGUY PORTRAITS (32x40 each at Y=64..103)!
    # ------------------------------------------------------------------
    for expr in range(5):  # 0=Center, 1=Left, 2=Right, 3=EvilGrin, 4=PainBloody
        ox = expr * 32
        oy = 64
        rect(ox, oy, 32, 40, 1)                     # Dark steel portrait frame BG
        # Green UAC Marine Armor Shoulders (strictly clipped to y <= oy+39 = 103!)
        ellip(ox + 16, oy + 38, 13, 7, 11, y_max=oy + 39)
        ellip(ox + 16, oy + 37, 11, 5, 12, y_max=oy + 39)
        rect(ox + 12, oy + 30, 8, 6, 5)             # Neck shadow
        rect(ox + 13, oy + 30, 6, 5, 6)             # Neck skin
        # Iconic Square Jaw & Face (Warm Tan/Skin Ramp 5 -> 6 -> 7!)
        ellip(ox + 16, oy + 20, 9, 12, 5, y_max=oy + 39)   # Jaw shadow outline
        ellip(ox + 16, oy + 19, 8, 11, 6, y_max=oy + 39)   # Base skin
        ellip(ox + 15, oy + 17, 6, 8, 7, y_max=oy + 39)    # Lit forehead/cheeks
        rect(ox + 10, oy + 22, 12, 7, 6)            # Square jaw
        rect(ox + 11, oy + 22, 10, 5, 7)
        # Ears
        rect(ox + 6, oy + 16, 2, 6, 5)
        rect(ox + 24, oy + 16, 2, 6, 5)
        # Hair (Dark Rust Brown 5 + Highlight 6)
        rect(ox + 8, oy + 5, 16, 6, 5)
        rect(ox + 7, oy + 8, 18, 5, 5)
        rect(ox + 10, oy + 6, 12, 3, 6)
        rect(ox + 7, oy + 12, 3, 5, 5)              # Sideburns
        rect(ox + 22, oy + 12, 3, 5, 5)
        # Brow ridge
        rect(ox + 9, oy + 14, 14, 2, 5)
        # Eyes (shift pupils for Left/Right!)
        pupil_dx = -1 if expr == 1 else (1 if expr == 2 else 0)
        rect(ox + 10, oy + 16, 4, 3, 15)            # Left sclera
        rect(ox + 18, oy + 16, 4, 3, 15)            # Right sclera
        rect(ox + 11 + pupil_dx, oy + 17, 2, 2, 1)  # Left pupil
        rect(ox + 19 + pupil_dx, oy + 17, 2, 2, 1)  # Right pupil
        # Nose
        rect(ox + 15, oy + 18, 2, 4, 5)
        px(ox + 15, oy + 19, 7)
        # Mouth by expression
        if expr == 3:                               # Evil Grin!
            rect(ox + 11, oy + 24, 10, 3, 1)
            rect(ox + 12, oy + 25, 8, 1, 15)        # Flashing teeth!
        elif expr == 4:                             # Pain / Grimace + Blood!
            rect(ox + 11, oy + 24, 10, 4, 8)
            rect(ox + 12, oy + 25, 8, 2, 15)
            # Blood streaks on brow & cheek!
            rect(ox + 10, oy + 10, 2, 5, 9)
            rect(ox + 21, oy + 18, 2, 6, 9)
            rect(ox + 9, oy + 22, 3, 3, 8)
            rect(ox + 18, oy + 16, 4, 2, 9)         # Squinted bruised eye
        else:                                       # Determined DOOM Marine mouth
            rect(ox + 12, oy + 25, 8, 2, 5)
            rect(ox + 13, oy + 25, 6, 1, 1)

    # ------------------------------------------------------------------
    # 3) 3 FULL-COLOR 48x48 1ST-PERSON WEAPONS + 32x32 MUZZLE FLASH (Y=104..151)!
    # ------------------------------------------------------------------
    rect(0, 104, 256, 48, 0)                        # Ensure 100% clean transparent weapon strip!
    # Weapon 0 (X=0..47): Classic UAC Pistol
    ox, oy = 0, 104
    rect(ox + 18, oy + 12, 12, 26, 2)               # Slide shadow
    rect(ox + 19, oy + 10, 10, 24, 3)               # Steel slide
    rect(ox + 21, oy + 10, 6, 20, 4)                # Top highlight
    rect(ox + 22, oy + 8, 4, 4, 1)                  # Front sight + bore
    rect(ox + 23, oy + 8, 2, 2, 10)                 # Sight dot
    rect(ox + 16, oy + 32, 16, 16, 5)               # Armored glove grip
    rect(ox + 18, oy + 34, 12, 14, 6)
    rect(ox + 20, oy + 36, 8, 10, 7)

    # Weapon 1 (X=48..95): Iconic DOOM Pump Shotgun!
    ox, oy = 48, 104
    for y in range(4, 48):
        # Perspective taper: narrow barrel tip -> wide wooden stock!
        half_w = 4 + (y * 10) // 44
        for x in range(24 - half_w, 24 + half_w):
            dx = x - 24
            if y < 24:
                # Heavy twin-tube blued steel barrel
                c = 4 if abs(dx) <= 1 else (3 if abs(dx) <= 3 else (2 if abs(dx) < half_w - 1 else 1))
                if y in (6, 7) and abs(dx) <= 1:
                    c = 10                          # Brass bead front sight!
            elif y < 34:
                # Ribbed wood/polymer pump forend!
                c = 5 if (y & 2) == 0 else 6
                if abs(dx) <= 2:
                    c = 7 if (y & 2) else 6
                if abs(dx) >= half_w - 2:
                    c = 1
            else:
                # Receiver & rich mahogany/walnut stock!
                c = 8 if abs(dx) >= half_w - 3 else (5 if (x + y) & 1 else 6)
                if abs(dx) <= 3 and y < 40:
                    c = 3                           # Steel receiver bolt
            px(ox + x, oy + y, c)

    # Weapon 2 (X=96..143): 6-Barrel Rotary Chaingun!
    ox, oy = 96, 104
    # 4 visible rotating gunmetal barrels
    for bx in (14, 20, 26, 32):
        rect(ox + bx, oy + 6, 4, 24, 2)
        rect(ox + bx + 1, oy + 6, 2, 24, 4)
        rect(ox + bx + 1, oy + 6, 2, 2, 1)          # Bore hole
    # Barrel clamp rings
    rect(ox + 12, oy + 12, 26, 3, 3)
    rect(ox + 12, oy + 13, 26, 1, 4)
    rect(ox + 12, oy + 24, 26, 4, 3)
    rect(ox + 12, oy + 25, 26, 2, 10)               # Brass ammo belt gleam!
    # Heavy Chaingun Housing
    rect(ox + 10, oy + 28, 30, 20, 2)
    rect(ox + 13, oy + 30, 24, 18, 3)
    rect(ox + 18, oy + 32, 14, 14, 4)
    rect(ox + 20, oy + 34, 10, 4, 9)                # Red motor housing accent

    # Muzzle Flash Starburst (X=144..175, Y=112..143, 32x32px!)
    cx, cy = 160, 128
    for y in range(112, 144):
        for x in range(144, 176):
            dx, dy = x - cx, y - cy
            d2 = dx * dx + dy * dy
            ang = math.atan2(dy, dx)
            spike = 1.0 + 0.55 * math.cos(ang * 7.0)
            r = math.sqrt(d2) / spike
            if r < 4.5:
                px(x, y, 15)                        # Blazing white core
            elif r < 8.5:
                px(x, y, 10)                        # Bright gold-orange
            elif r < 11.5:
                px(x, y, 9)                         # Fiery red tips

    # ------------------------------------------------------------------
    # 4) 8 TRUE 16-COLOR 32x32 CLOSE + 16x16 FAR 3D THING SPRITES!
    # ------------------------------------------------------------------
    def draw_imp(ox, oy, sz, charging=False):
        s = sz / 32.0
        # Horns (white-tan spikes!)
        ellip(ox + 10 * s, oy + 5 * s, 2.2 * s, 3.5 * s, 7)
        ellip(ox + 22 * s, oy + 5 * s, 2.2 * s, 3.5 * s, 7)
        # Head & Muscular Torso (Brown-Red Demon!)
        ellip(ox + 16 * s, oy + 9 * s, 5.5 * s, 5 * s, 5)
        ellip(ox + 16 * s, oy + 9 * s, 4.2 * s, 3.8 * s, 8)
        ellip(ox + 16 * s, oy + 18 * s, 7.5 * s, 7 * s, 5)
        ellip(ox + 16 * s, oy + 17 * s, 5.5 * s, 5 * s, 8)
        ellip(ox + 16 * s, oy + 16 * s, 3.5 * s, 3 * s, 6)  # Chest highlight
        # Legs
        rect(ox + int(10 * s), oy + int(23 * s), max(2, int(4 * s)), max(3, int(8 * s)), 5)
        rect(ox + int(18 * s), oy + int(23 * s), max(2, int(4 * s)), max(3, int(8 * s)), 5)
        # Arms
        if charging:
            rect(ox + int(5 * s), oy + int(10 * s), max(2, int(5 * s)), max(3, int(7 * s)), 8)
            rect(ox + int(22 * s), oy + int(10 * s), max(2, int(5 * s)), max(3, int(7 * s)), 8)
            # Glowing Fireball Charge in Claws!!
            ellip(ox + 6 * s, oy + 9 * s, 3.8 * s, 3.8 * s, 9)
            ellip(ox + 6 * s, oy + 9 * s, 2.2 * s, 2.2 * s, 10)
            ellip(ox + 6 * s, oy + 9 * s, 1.1 * s, 1.1 * s, 15)
            ellip(ox + 26 * s, oy + 9 * s, 3.8 * s, 3.8 * s, 9)
            ellip(ox + 26 * s, oy + 9 * s, 2.2 * s, 2.2 * s, 10)
            ellip(ox + 26 * s, oy + 9 * s, 1.1 * s, 1.1 * s, 15)
        else:
            rect(ox + int(5 * s), oy + int(14 * s), max(2, int(4 * s)), max(3, int(9 * s)), 5)
            rect(ox + int(23 * s), oy + int(14 * s), max(2, int(4 * s)), max(3, int(9 * s)), 5)
        # Glowing Demon Eyes & Fangs!
        rect(ox + int(13 * s), oy + int(8 * s), max(1, int(2 * s)), max(1, int(2 * s)), 10)
        rect(ox + int(17 * s), oy + int(8 * s), max(1, int(2 * s)), max(1, int(2 * s)), 10)
        rect(ox + int(13 * s), oy + int(11 * s), max(2, int(6 * s)), max(1, int(2 * s)), 15)

    def draw_barrel(ox, oy, sz):
        s = sz / 32.0
        # Steel Drum Body with Cylindrical Shading!
        x0, x1 = int(7 * s), int(25 * s)
        y0, y1 = int(6 * s), int(30 * s)
        for y in range(y0, y1):
            for x in range(x0, x1):
                u = (x - x0) / max(1, x1 - x0)
                c = 1 if (u < 0.12 or u > 0.88) else (4 if 0.25 < u < 0.45 else (3 if u < 0.7 else 2))
                if y in (y0, y1 - 1, int(13 * s), int(22 * s)):
                    c = 1                           # Heavy steel drum ribs!
                px(ox + x, oy + y, c)
        # Bubbling Toxic Nukage Green Top Pool!
        ellip(ox + 16 * s, oy + 7 * s, 7.5 * s, 3.0 * s, 11)
        ellip(ox + 16 * s, oy + 7 * s, 5.5 * s, 2.0 * s, 12)
        ellip(ox + 14 * s, oy + 6.5 * s, 1.8 * s, 1.0 * s, 15)

    def draw_explosion(ox, oy, sz):
        cx, cy = ox + sz / 2.0, oy + sz / 2.0
        for y in range(oy, oy + sz):
            for x in range(ox, ox + sz):
                dx, dy = (x - cx) / (sz / 2.0), (y - cy) / (sz / 2.0)
                r = math.sqrt(dx * dx + dy * dy)
                ang = math.atan2(dy, dx)
                j = 1.0 + 0.25 * math.sin(ang * 6.0)
                rr = r / j
                if rr < 0.28:
                    px(x, y, 15)
                elif rr < 0.55:
                    px(x, y, 10)
                elif rr < 0.78:
                    px(x, y, 9)
                elif rr < 0.92:
                    px(x, y, 8)

    def draw_medkit(ox, oy, sz):
        s = sz / 32.0
        rect(ox + int(5 * s), oy + int(11 * s), int(22 * s), int(18 * s), 1)
        rect(ox + int(6 * s), oy + int(12 * s), int(20 * s), int(16 * s), 4)
        rect(ox + int(7 * s), oy + int(13 * s), int(18 * s), int(13 * s), 15)
        # Handle
        rect(ox + int(12 * s), oy + int(8 * s), int(8 * s), int(3 * s), 3)
        # Bold Red Cross!
        rect(ox + int(14 * s), oy + int(15 * s), max(2, int(4 * s)), max(4, int(10 * s)), 9)
        rect(ox + int(11 * s), oy + int(18 * s), max(4, int(10 * s)), max(2, int(4 * s)), 9)

    def draw_ammo(ox, oy, sz):
        s = sz / 32.0
        rect(ox + int(5 * s), oy + int(14 * s), int(22 * s), int(15 * s), 1)
        rect(ox + int(6 * s), oy + int(15 * s), int(20 * s), int(13 * s), 5)
        rect(ox + int(7 * s), oy + int(16 * s), int(18 * s), int(10 * s), 6)
        rect(ox + int(7 * s), oy + int(16 * s), int(18 * s), int(3 * s), 7)
        # Red Shotgun Shells with Brass Caps!
        for sx in (9, 14, 19):
            rect(ox + int(sx * s), oy + int(18 * s), max(2, int(3 * s)), max(3, int(6 * s)), 9)
            rect(ox + int(sx * s), oy + int(17 * s), max(2, int(3 * s)), max(1, int(2 * s)), 10)

    def draw_redkey(ox, oy, sz):
        s = sz / 32.0
        rect(ox + int(6 * s), oy + int(12 * s), int(20 * s), int(14 * s), 1)
        rect(ox + int(7 * s), oy + int(13 * s), int(18 * s), int(12 * s), 8)
        rect(ox + int(8 * s), oy + int(14 * s), int(16 * s), int(9 * s), 9)
        rect(ox + int(8 * s), oy + int(16 * s), int(16 * s), max(1, int(3 * s)), 15)  # Magnetic stripe
        rect(ox + int(20 * s), oy + int(20 * s), max(2, int(3 * s)), max(2, int(3 * s)), 10)  # Gold chip!

    def draw_fireball(ox, oy, sz):
        cx, cy = ox + sz / 2.0, oy + sz / 2.0
        for y in range(oy, oy + sz):
            for x in range(ox, ox + sz):
                dx, dy = (x - cx) / (sz * 0.42), (y - cy) / (sz * 0.42)
                r = math.sqrt(dx * dx + dy * dy)
                if r < 0.35:
                    px(x, y, 15)
                elif r < 0.65:
                    px(x, y, 10)
                elif r < 0.92:
                    px(x, y, 9)
                elif r < 1.05:
                    px(x, y, 8)

    # Row Y=152..183: 8 x 32x32 Close Sprites!
    draw_imp(0, 152, 32, charging=False)
    draw_imp(32, 152, 32, charging=True)
    draw_barrel(64, 152, 32)
    draw_explosion(96, 152, 32)
    draw_medkit(128, 152, 32)
    draw_ammo(160, 152, 32)
    draw_redkey(192, 152, 32)
    draw_fireball(224, 152, 32)

    # Row Y=184..199: 8 x 16x16 Far LOD Sprites!
    draw_imp(0, 184, 16, charging=False)
    draw_imp(16, 184, 16, charging=True)
    draw_barrel(32, 184, 16)
    draw_explosion(48, 184, 16)
    draw_medkit(64, 184, 16)
    draw_ammo(80, 184, 16)
    draw_redkey(96, 184, 16)
    draw_fireball(112, 184, 16)

    save_png_indexed(os.path.join(OUT_DIR, "preview_page3.png"), pg)
    rle = rle_encode_scanlines(pack_4bpp(pg))
    with open(os.path.join(OUT_DIR, "page3_rle.bin"), "wb") as f:
        f.write(rle)
    print(f"  Page 3 Sky+Sprites+Weapons+DOOMGUY Atlas: 32,768B -> {len(rle):,}B RLE!")


def copy_shared_assets():
    for fn in ("e1m1_map256.bin", "font4x8.bin"):
        shutil.copy2(os.path.join(V3_DIR, fn), os.path.join(OUT_DIR, fn))


if __name__ == "__main__":
    build_palette_and_luts()
    build_page2_wall_atlas()
    build_page3_sprite_and_sky_atlas()
    copy_shared_assets()
    print("Generated ALL MSX2 SCREEN 5 DOOM assets cleanly in", OUT_DIR)
