#!/usr/bin/env python3
"""
TMS9918A (MSX1) standard 16-color palette and color quantization / validation utilities.
Index 0 is reserved for Transparent ('.'). Indices 1..15 are opaque MSX1 colors.
"""

from typing import Dict, List, Optional, Tuple

# TMS9918A standard 16-color palette (index 0 = Transparent)
TMS9918A_PALETTE: List[Tuple[int, int, int]] = [
    (0, 0, 0),        # 0: Transparent
    (0, 0, 0),        # 1: Black
    (33, 200, 66),    # 2: Medium Green
    (94, 220, 120),   # 3: Light Green
    (84, 85, 237),    # 4: Dark Blue
    (125, 118, 252),  # 5: Light Blue
    (212, 82, 77),    # 6: Dark Red
    (66, 235, 245),   # 7: Cyan
    (252, 85, 84),    # 8: Medium Red
    (255, 121, 120),  # 9: Light Red
    (212, 193, 84),   # 10 (A): Dark Yellow
    (230, 206, 128),  # 11 (B): Light Yellow
    (33, 176, 59),    # 12 (C): Dark Green
    (201, 91, 186),   # 13 (D): Magenta
    (204, 204, 204),  # 14 (E): Gray
    (255, 255, 255),  # 15 (F): White
]

TMS9918A_NAMES: Dict[int, str] = {
    0: "Transparent",
    1: "Black",
    2: "Medium Green",
    3: "Light Green",
    4: "Dark Blue",
    5: "Light Blue",
    6: "Dark Red",
    7: "Cyan",
    8: "Medium Red",
    9: "Light Red",
    10: "Dark Yellow",
    11: "Light Yellow",
    12: "Dark Green",
    13: "Magenta",
    14: "Gray",
    15: "White",
}


def pixel_luma(r: int, g: int, b: int) -> int:
    """Rec.601 integer luminance (0..255)."""
    return (299 * r + 587 * g + 114 * b) // 1000


def otsu_threshold(values: List[int]) -> int:
    """Compute optimal binary threshold (0..255) maximizing between-class variance (Otsu's method)."""
    if not values:
        return 128
    hist = [0] * 256
    for v in values:
        hist[v] += 1
    total = len(values)
    sum_all = sum(i * hist[i] for i in range(256))
    sum_b = 0
    w_b = 0
    max_var = -1.0
    best_t = 128
    for t in range(256):
        w_b += hist[t]
        if w_b == 0:
            continue
        w_f = total - w_b
        if w_f == 0:
            break
        sum_b += t * hist[t]
        m_b = sum_b / w_b
        m_f = (sum_all - sum_b) / w_f
        var_between = w_b * w_f * (m_b - m_f) * (m_b - m_f)
        if var_between > max_var:
            max_var = var_between
            best_t = t
    return best_t


def color_distance_sq(c1: Tuple[int, int, int], c2: Tuple[int, int, int]) -> float:
    """Redmean-weighted perceptual RGB squared distance."""
    r1, g1, b1 = c1
    r2, g2, b2 = c2
    rmean = (r1 + r2) * 0.5
    dr = r1 - r2
    dg = g1 - g2
    db = b1 - b2
    return (
        (2.0 + rmean / 256.0) * dr * dr
        + 4.0 * dg * dg
        + (2.0 + (255.0 - rmean) / 256.0) * db * db
    )


def nearest_tms9918a(
    r: int, g: int, b: int, a: int, alpha_threshold: int = 128, allow_black: bool = True
) -> int:
    """Map an RGBA pixel to TMS9918A index (0 if transparent, else 1..15)."""
    if a < alpha_threshold:
        return 0
    start_idx = 1 if allow_black else 2
    best_idx = start_idx
    best_dist = float("inf")
    for idx in range(start_idx, 16):
        d = color_distance_sq((r, g, b), TMS9918A_PALETTE[idx])
        if d < best_dist:
            best_dist = d
            best_idx = idx
    return best_idx


def quantize_rgba_to_indices(
    pixels: List[List[Tuple[int, int, int, int]]],
    mode: str = "msx2",
    fg_color: int = 15,
    tint_color: Optional[int] = None,
    alpha_threshold: int = 128,
    colorkey: Optional[Tuple[int, int, int]] = None,
    mono_method: str = "auto",
) -> List[List[int]]:
    """
    Convert RGBA 2D pixel grid to TMS9918A index grid (0..15).
    - alpha < alpha_threshold OR (r,g,b) == colorkey -> 0 (Transparent).
    - mode == 'mono':
        * mono_method == 'alpha': all opaque pixels -> fg_color (for native 1-bit silhouettes).
        * mono_method == 'auto' (default):
            - If opaque pixels have only 1 distinct luminance (already native 1-bit), preserve silhouette.
            - If opaque pixels have multiple luminances (multi-color sprite/BG), use Otsu adaptive
              thresholding on opaque pixel luminances so dark outlines/eyes/mortar become 0 (off)
              and lit surfaces become fg_color (on).
        * mono_method == 'otsu': always apply Otsu adaptive luminance thresholding.
        * mono_method == 'luma:<N>': apply explicit luminance threshold N (luma > N -> fg_color).
        * mono_method == 'invert': same as Otsu but inverted (dark pixels -> fg_color).
    - tint_color: if set (1..15), all opaque pixels -> tint_color.
    - otherwise: nearest TMS9918A color (1..15) for each opaque pixel.
    """
    h = len(pixels)
    w = len(pixels[0]) if h else 0

    if mode == "mono":
        opaque_lumas: List[int] = []
        for y in range(h):
            for x in range(w):
                r, g, b, a = pixels[y][x]
                if a >= alpha_threshold and not (colorkey is not None and (r, g, b) == colorkey):
                    opaque_lumas.append(pixel_luma(r, g, b))

        uniq_lumas = sorted(set(opaque_lumas))
        use_luma = False
        thresh = 128
        invert = False

        if mono_method == "alpha":
            use_luma = False
        elif mono_method == "auto":
            if len(uniq_lumas) >= 2:
                has_transparency = len(opaque_lumas) < (w * h)
                if not has_transparency:
                    # Full-opaque BG tile (wall/floor): Otsu separates mortar/texture cleanly
                    use_luma = True
                    thresh = otsu_threshold(opaque_lumas)
                else:
                    # Transparent-background sprite/object:
                    # Drop dark outline/eye/shadow pixels (< 64) so internal details carve out
                    # without losing mid-tone bodies (red hair, blue tunic, green goblin, etc.).
                    dark_cnt = sum(1 for lv in opaque_lumas if lv < 64)
                    dark_ratio = dark_cnt / len(opaque_lumas)
                    if 0.0 < dark_ratio <= 0.65:
                        use_luma = True
                        thresh = 63
                    elif dark_ratio > 0.65:
                        # Mostly-black creature (e.g. shadow ghost, black bat with bright eyes):
                        # Keep silhouette white and carve out the bright eyes/highlights!
                        use_luma = True
                        thresh = otsu_threshold(opaque_lumas)
                        invert = True
                    else:
                        # All opaque pixels are mid/bright (e.g. Urizen 2bit gray+red):
                        # Preserve full 1-bit silhouette intact.
                        use_luma = False
        elif mono_method == "otsu":
            if len(uniq_lumas) >= 2:
                use_luma = True
                thresh = otsu_threshold(opaque_lumas)
        elif mono_method == "invert":
            if len(uniq_lumas) >= 2:
                use_luma = True
                thresh = otsu_threshold(opaque_lumas)
                invert = True
        elif mono_method.startswith("luma:"):
            use_luma = True
            thresh = int(mono_method.split(":", 1)[1])

        out: List[List[int]] = []
        for y in range(h):
            row = []
            for x in range(w):
                r, g, b, a = pixels[y][x]
                if a < alpha_threshold or (colorkey is not None and (r, g, b) == colorkey):
                    row.append(0)
                elif not use_luma:
                    row.append(fg_color)
                else:
                    lv = pixel_luma(r, g, b)
                    is_on = (lv <= thresh) if invert else (lv > thresh)
                    row.append(fg_color if is_on else 0)
            out.append(row)
        return out

    out = []
    for y in range(h):
        row = []
        for x in range(w):
            r, g, b, a = pixels[y][x]
            if a < alpha_threshold or (colorkey is not None and (r, g, b) == colorkey):
                row.append(0)
            elif tint_color is not None:
                row.append(tint_color)
            else:
                row.append(nearest_tms9918a(r, g, b, a, alpha_threshold=alpha_threshold))
        out.append(row)
    return out


def enforce_msx1_bg(indices: List[List[int]]) -> Tuple[List[List[int]], int]:
    """
    Enforce MSX1 SCREEN 2 BG constraint: at most 2 colors per 8px horizontal segment.
    Replaces any 3rd+ color in an 8px span with whichever of the top-2 colors is perceptually closest.
    Returns (adjusted_indices, pixels_changed).
    """
    h = len(indices)
    w = len(indices[0]) if h else 0
    out = [row[:] for row in indices]
    changed = 0
    for y in range(h):
        for seg_x in range(0, w, 8):
            seg_end = min(w, seg_x + 8)
            counts: Dict[int, int] = {}
            for x in range(seg_x, seg_end):
                c = out[y][x]
                counts[c] = counts.get(c, 0) + 1
            if len(counts) <= 2:
                continue
            top2 = [c for c, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:2]]
            for x in range(seg_x, seg_end):
                c = out[y][x]
                if c not in top2:
                    if c == 0 and 0 in top2:
                        continue
                    candidates = [t for t in top2 if t != 0] if c != 0 else top2
                    if not candidates:
                        candidates = top2
                    best = min(
                        candidates,
                        key=lambda t: color_distance_sq(TMS9918A_PALETTE[c], TMS9918A_PALETTE[t]),
                    )
                    out[y][x] = best
                    changed += 1
    return out, changed


def validate_constraints(indices: List[List[int]], mode: str) -> Dict[str, object]:
    """
    Validate hardware constraints for 'mono', 'msx1', and 'msx2'.
    Returns a report dict with 'ok', 'warnings', 'used_colors', 'msx1_bg_violations', 'msx1_spr_layers'.
    """
    h = len(indices)
    w = len(indices[0]) if h else 0
    used_all = sorted({c for row in indices for c in row})
    used_opaque = [c for c in used_all if c != 0]
    warnings: List[str] = []

    bg_violations = []
    for y in range(h):
        for seg_x in range(0, w, 8):
            seg = indices[y][seg_x : min(w, seg_x + 8)]
            uniq = sorted(set(seg))
            if len(uniq) > 2:
                bg_violations.append((y, seg_x, uniq))

    spr_layers = len(used_opaque)

    if mode == "mono":
        if len(used_opaque) > 1:
            warnings.append(
                f"MONO違反: 透過以外の色が {len(used_opaque)} 色使用されています ({used_opaque})"
            )
    elif mode == "msx1":
        if bg_violations:
            warnings.append(
                f"MSX1 BG違反: 横8pxあたり3色以上のラインが {len(bg_violations)} 箇所あります "
                f"(例: y={bg_violations[0][0]}, x={bg_violations[0][1]}.. -> colors={bg_violations[0][2]})"
            )
        if spr_layers > 1:
            warnings.append(
                f"MSX1 スプライト注意: 単色超過（{spr_layers}色: {used_opaque}）。スプライト利用時は {spr_layers} 枚重ねが必要"
            )

    return {
        "mode": mode,
        "size": f"{w}x{h}",
        "used_colors": used_all,
        "used_opaque_colors": used_opaque,
        "msx1_bg_violation_count": len(bg_violations),
        "msx1_spr_layers": spr_layers,
        "warnings": warnings,
        "ok": len(warnings) == 0,
    }
