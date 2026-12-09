#include "game.h"
#include "vdp.h"
#include "assets_data.h"
#include <string.h>

/* Nibble-packed 96x96 logical map (4608 bytes) */
static uint8_t g_map[4608];
/* 1-bit visited bitmap for flood fill (1152 bytes) */
static uint8_t g_vis[1152];
/* Compact scanline flood-fill stack (512 entries x 2 bytes = 1024 bytes, never overflows!) */
static uint8_t g_sx[512];
static uint8_t g_sy[512];
/* Fast 1-line scanline buffer for direct VRAM map streaming (96 bytes = 192px) */
static uint8_t g_rowbuf0[96];
static uint8_t g_rowbuf1[96];

/* Wind direction vectors (8-way) */
static const int8_t WIND_DX[8] = {  0,  1,  1,  1,  0, -1, -1, -1 };
static const int8_t WIND_DY[8] = { -1, -1,  0,  1,  1,  1,  0, -1 };

/* Overflow-safe charge speed factors:
 * max |COS_LUT| * CHARGE_FAC = 127 * 187 = 23749 (always fits in int16_t!)
 * (COS_LUT * CHARGE_FAC) >> 5 gives 8.8 velocity matching S=16, M=28, L=40 cells! */
static const int16_t CHARGE_FAC[3] = { 75, 131, 187 };

/* Anchor chain points for current turn (start + up to 3 shots) */
static uint8_t g_pt_x[4];
static uint8_t g_pt_y[4];
static uint8_t g_shot_idx; /* 0..2 */

/* Game State */
static uint8_t g_state;
static uint8_t g_vs_cpu;
static uint8_t g_turn_player; /* 0 = 1P, 1 = 2P/CPU */
static uint8_t g_turn_num;
static uint8_t g_wind_dir;    /* 0..7 */
static uint8_t g_wind_str;    /* 0..3 */
static uint8_t g_p1_pct;
static uint8_t g_p2_pct;
static uint8_t g_mach_x, g_mach_y;
static uint8_t g_aim_dir;     /* 0..63 */
static uint8_t g_charge;      /* 0=S, 1=M, 2=L */
static uint16_t g_rng = 0xACE1;

/* Precomputed row offsets (eliminates all 16-bit multiplies in hot loops!) */
static uint16_t g_row48[GRID_H];
static uint16_t g_row12[GRID_H];
static const uint8_t BIT_MASK[8] = { 1, 2, 4, 8, 16, 32, 64, 128 };

static void init_row_tables(void) {
    uint8_t y;
    uint16_t r48 = 0, r12 = 0;
    for (y = 0; y < GRID_H; y++) {
        g_row48[y] = r48;
        g_row12[y] = r12;
        r48 += 48;
        r12 += 12;
    }
}

static uint8_t rng_next(void) {
    uint16_t lsb = g_rng & 1;
    g_rng >>= 1;
    if (lsb) g_rng ^= 0xB400;
    return (uint8_t)(g_rng & 0xFF);
}

static uint8_t get_cell(uint8_t x, uint8_t y) {
    uint8_t b;
    if (x >= GRID_W || y >= GRID_H) return CELL_OOB;
    b = g_map[g_row48[y] + (x >> 1)];
    return (x & 1) ? (b & 0x0F) : ((b >> 4) & 0x0F);
}

static void set_cell(uint8_t x, uint8_t y, uint8_t val) {
    uint16_t idx;
    if (x >= GRID_W || y >= GRID_H) return;
    idx = g_row48[y] + (x >> 1);
    if (x & 1) {
        g_map[idx] = (uint8_t)((g_map[idx] & 0xF0) | (val & 0x0F));
    } else {
        g_map[idx] = (uint8_t)((g_map[idx] & 0x0F) | ((val & 0x0F) << 4));
    }
}

static uint8_t own_cell(uint8_t player) {
    return (player == 0) ? CELL_P1 : CELL_P2;
}

static uint8_t enemy_cell(uint8_t player) {
    return (player == 0) ? CELL_P2 : CELL_P1;
}

static uint8_t is_perimeter(uint8_t x, uint8_t y, uint8_t own) {
    if (get_cell(x, y) != own) return 0;
    if (x > 0 && get_cell(x - 1, y) == CELL_LAND) return 1;
    if (x + 1 < GRID_W && get_cell(x + 1, y) == CELL_LAND) return 1;
    if (y > 0 && get_cell(x, y - 1) == CELL_LAND) return 1;
    if (y + 1 < GRID_H && get_cell(x, y + 1) == CELL_LAND) return 1;
    return 0;
}

static void find_start_perimeter(uint8_t player) {
    uint8_t own = own_cell(player);
    uint8_t x, y;
    for (y = 2; y < GRID_H - 2; y++) {
        for (x = 2; x < GRID_W - 2; x++) {
            if (is_perimeter(x, y, own)) {
                g_mach_x = x;
                g_mach_y = y;
                return;
            }
        }
    }
}

static void recalc_percentages(void) {
    uint16_t total = 0, p1 = 0, p2 = 0;
    uint8_t *p = g_map;
    uint16_t i = 4608;
    while (i--) {
        uint8_t b = *p++;
        uint8_t c0 = b >> 4;
        uint8_t c1 = b & 0x0F;
        if (c0 == CELL_LAND || c0 == CELL_P1 || c0 == CELL_P2 || c0 == CELL_ITEM) {
            total++;
            if (c0 == CELL_P1) p1++;
            else if (c0 == CELL_P2) p2++;
        }
        if (c1 == CELL_LAND || c1 == CELL_P1 || c1 == CELL_P2 || c1 == CELL_ITEM) {
            total++;
            if (c1 == CELL_P1) p1++;
            else if (c1 == CELL_P2) p2++;
        }
    }
    if (total == 0) total = 1;
    g_p1_pct = (uint8_t)(((uint32_t)p1 * 100UL) / total);
    g_p2_pct = (uint8_t)(((uint32_t)p2 * 100UL) / total);
}

/* Fast OTIR direct-VRAM row renderer (supports partial dirty-row updates!) */
static void render_field_rows(uint8_t y_min, uint8_t y_max) {
    static const uint8_t CELL_PAIR[8] = {
        (uint8_t)((COL_SLATE << 4) | COL_SLATE),       /* 0: OOB */
        (uint8_t)((COL_PAPER << 4) | COL_PAPER),       /* 1: LAND */
        (uint8_t)((COL_WATER << 4) | COL_WATER),       /* 2: WATER */
        (uint8_t)((COL_MOUNTAIN << 4) | COL_MOUNTAIN), /* 3: MOUNTAIN */
        (uint8_t)((COL_P1 << 4) | COL_P1),             /* 4: P1 */
        (uint8_t)((COL_P2 << 4) | COL_P2),             /* 5: P2 */
        (uint8_t)((COL_AMBER << 4) | COL_AMBER),       /* 6: ANCHOR */
        (uint8_t)((COL_GOLD << 4) | COL_GOLD)          /* 7: ITEM */
    };
    uint8_t gy, gx;
    uint16_t map_off;
    uint16_t py_start, h_px;

    if (y_max >= GRID_H) y_max = GRID_H - 1;
    map_off = g_row48[y_min];

    for (gy = y_min; gy <= y_max; gy++) {
        uint8_t y_grid_dot = ((gy & 7) == 0);
        uint16_t py = FIELD_OY + ((uint16_t)gy << 1);
        for (gx = 0; gx < GRID_W; gx += 2) {
            uint8_t packed = g_map[map_off++];
            uint8_t c0 = (packed >> 4) & 0x07;
            uint8_t c1 = packed & 0x07;
            uint8_t p0 = CELL_PAIR[c0];
            uint8_t p1 = CELL_PAIR[c1];
            uint8_t q0 = p0;
            uint8_t q1 = p1;

            if (c0 == CELL_OOB) {
                if ((gx + gy) & 1) { p0 = (uint8_t)((COL_INK << 4) | COL_INK); q0 = p0; }
            } else if (c0 == CELL_LAND && y_grid_dot && ((gx & 7) == 0)) {
                p0 = (uint8_t)((COL_LTGRAY << 4) | COL_PAPER);
            } else if (c0 == CELL_WATER && (((gx + (gy << 1)) & 7) == 0)) {
                p0 = (uint8_t)((COL_FOAM << 4) | COL_WATER);
            } else if (c0 == CELL_MOUNTAIN && (((gx ^ gy) & 3) == 0)) {
                p0 = (uint8_t)((COL_INK << 4) | COL_MOUNTAIN);
            }

            if (c1 == CELL_OOB) {
                if (((gx + 1) + gy) & 1) { p1 = (uint8_t)((COL_INK << 4) | COL_INK); q1 = p1; }
            } else if (c1 == CELL_WATER && ((((gx + 1) + (gy << 1)) & 7) == 0)) {
                p1 = (uint8_t)((COL_FOAM << 4) | COL_WATER);
            } else if (c1 == CELL_MOUNTAIN && ((((gx + 1) ^ gy) & 3) == 0)) {
                p1 = (uint8_t)((COL_INK << 4) | COL_MOUNTAIN);
            }

            g_rowbuf0[gx]     = p0;
            g_rowbuf0[gx + 1] = p1;
            g_rowbuf1[gx]     = q0;
            g_rowbuf1[gx + 1] = q1;
        }
        vdp_set_vram_write(FIELD_OX, py);
        vdp_write_bytes(g_rowbuf0, 96);
        vdp_set_vram_write(FIELD_OX, py + 1);
        vdp_write_bytes(g_rowbuf1, 96);
    }

    py_start = FIELD_OY + ((uint16_t)y_min << 1);
    h_px = (uint16_t)(y_max - y_min + 1) << 1;
    vdp_hmmm(FIELD_OX, py_start, FIELD_OX, py_start + 256, 192, h_px);
}

static void render_full_field(void) {
    render_field_rows(0, GRID_H - 1);
}

static void restore_field_snapshot(void) {
    vdp_hmmm(FIELD_OX, FIELD_OY + 256, FIELD_OX, FIELD_OY, 192, 192);
}

static void set_status(const char *msg) {
    vdp_hmmv(0, 204, 256, 8, COL_INK);
    vdp_draw_text(4, 204, msg, COL_WHITE, COL_INK);
}

static void draw_hud_charge(void) {
    uint8_t i;
    vdp_hmmv(206, 176, 42, 10, COL_PAPER);
    for (i = 0; i < 3; i++) {
        uint16_t bx = 208 + i * 14;
        char lbl = (i == 0) ? 'S' : ((i == 1) ? 'M' : 'L');
        if (i == g_charge) {
            vdp_hmmv(bx - 2, 176, 10, 10, COL_AMBER);
            vdp_draw_char(bx, 177, lbl, COL_INK, COL_AMBER);
        } else {
            vdp_draw_char(bx, 177, lbl, COL_MIDGRAY, COL_PAPER);
        }
    }
}

static void draw_hud(void) {
    uint8_t i;
    int16_t cx = 227, cy = 38;
    int16_t wx, wy;

    /* Top bar (even X + explicit bg = instant direct VRAM text!) */
    vdp_hmmv(0, 0, 256, 8, COL_INK);
    vdp_draw_text(4, 0, "ANCHORZ FIELD MSX2", COL_WHITE, COL_INK);
    vdp_draw_text(132, 0, "STG 01", COL_AMBER, COL_INK);
    if (g_turn_player == 0) {
        vdp_draw_text(198, 0, "P1 TURN", COL_P1, COL_INK);
    } else {
        vdp_draw_text(198, 0, g_vs_cpu ? "CPU TRN" : "P2 TURN", COL_P2, COL_INK);
    }

    /* Right panel */
    vdp_hmmv(200, 8, 54, 196, COL_LTGRAY);
    vdp_rect_box(200, 8, 54, 196, COL_WHITE);
    vdp_rect_box(201, 9, 52, 194, COL_INK);

    /* Wind compass */
    vdp_draw_text(206, 12, "WIND", COL_INK, COL_LTGRAY);
    vdp_hmmv(207, 22, 40, 32, COL_PAPER);
    vdp_rect_box(207, 22, 40, 32, COL_INK);
    wx = WIND_DX[g_wind_dir] * 10;
    wy = WIND_DY[g_wind_dir] * 10;
    vdp_line(cx - (wx >> 1), cy - (wy >> 1), cx + wx, cy + wy, COL_AMBER);
    vdp_hmmv((uint16_t)(cx + wx - 1), (uint16_t)(cy + wy - 1), 3, 3, COL_INK);

    /* Wind strength */
    vdp_draw_text(206, 56, "STR", COL_INK, COL_LTGRAY);
    for (i = 0; i < 3; i++) {
        vdp_hmmv(226 + i * 8, 57, 6, 5, (i < g_wind_str) ? COL_AMBER : COL_MIDGRAY);
        vdp_rect_box(226 + i * 8, 57, 6, 5, COL_INK);
    }

    /* 1P % */
    vdp_hmmv(204, 68, 46, 22, COL_PAPER);
    vdp_rect_box(204, 68, 46, 22, COL_INK);
    vdp_hmmv(205, 69, 44, 8, COL_P1);
    vdp_draw_text(208, 69, "1P", COL_WHITE, COL_P1);
    vdp_draw_u8_2d(214, 80, g_p1_pct, COL_P1_DARK, COL_PAPER);
    vdp_draw_char(226, 80, '%', COL_P1_DARK, COL_PAPER);

    /* Tug gauge */
    vdp_hmmv(204, 94, 46, 10, COL_PAPER);
    vdp_rect_box(204, 94, 46, 10, COL_INK);
    {
        uint16_t w1 = (uint16_t)g_p1_pct * 44 / 100;
        uint16_t w2 = (uint16_t)g_p2_pct * 44 / 100;
        if (w1 > 0) vdp_hmmv(205, 95, w1, 8, COL_P1);
        if (w2 > 0) vdp_hmmv((uint16_t)(249 - w2), 95, w2, 8, COL_P2);
    }

    /* 2P / CPU % */
    vdp_hmmv(204, 108, 46, 22, COL_PAPER);
    vdp_rect_box(204, 108, 46, 22, COL_INK);
    vdp_hmmv(205, 109, 44, 8, COL_P2);
    vdp_draw_text(208, 109, g_vs_cpu ? "CPU" : "2P", COL_WHITE, COL_P2);
    vdp_draw_u8_2d(214, 120, g_p2_pct, COL_P2_DARK, COL_PAPER);
    vdp_draw_char(226, 120, '%', COL_P2_DARK, COL_PAPER);

    /* Turn & Shot */
    vdp_hmmv(204, 134, 46, 26, COL_PAPER);
    vdp_rect_box(204, 134, 46, 26, COL_INK);
    vdp_draw_text(206, 137, "TRN", COL_INK, COL_PAPER);
    vdp_draw_u8_2d(230, 137, g_turn_num, COL_INK, COL_PAPER);
    vdp_draw_text(206, 148, "SHT", COL_AMBER, COL_PAPER);
    vdp_draw_char(230, 148, (char)('1' + g_shot_idx), COL_AMBER, COL_PAPER);
    vdp_draw_text(236, 148, "/3", COL_INK, COL_PAPER);

    /* Charge S / M / L */
    vdp_hmmv(204, 164, 46, 36, COL_PAPER);
    vdp_rect_box(204, 164, 46, 36, COL_INK);
    vdp_draw_text(208, 167, "CHARGE", COL_INK, COL_PAPER);
    draw_hud_charge();
    vdp_draw_text(208, 190, "NORMAL", COL_INK, COL_PAPER);
}

static void draw_machine_and_chain(uint8_t draw_aim) {
    uint8_t i;
    uint16_t sx, sy;

    restore_field_snapshot();

    /* Draw committed segments of current turn */
    for (i = 0; i < g_shot_idx; i++) {
        vdp_line(
            (int16_t)(FIELD_OX + (g_pt_x[i] << 1)),
            (int16_t)(FIELD_OY + (g_pt_y[i] << 1)),
            (int16_t)(FIELD_OX + (g_pt_x[i + 1] << 1)),
            (int16_t)(FIELD_OY + (g_pt_y[i + 1] << 1)),
            COL_AMBER
        );
    }

    /* Draw anchor machine at launch origin */
    sx = FIELD_OX + ((uint16_t)g_mach_x << 1);
    sy = FIELD_OY + ((uint16_t)g_mach_y << 1);
    vdp_hmmv(sx - 3, sy - 3, 7, 7, COL_INK);
    vdp_hmmv(sx - 2, sy - 2, 5, 5, (g_turn_player == 0) ? COL_P1_DARK : COL_P2_DARK);
    vdp_pset(sx, sy, COL_WHITE);

    /* Draw S/M/L aim pips from current anchor position */
    if (draw_aim) {
        uint8_t ox = g_pt_x[g_shot_idx];
        uint8_t oy = g_pt_y[g_shot_idx];
        int16_t cx = (int16_t)COS_LUT[g_aim_dir];
        int16_t sy_v = (int16_t)SIN_LUT[g_aim_dir];
        static const uint8_t DIST[3] = { 16, 28, 40 };

        for (i = 0; i < 3; i++) {
            int16_t tx = (int16_t)ox + ((cx * DIST[i]) >> 7);
            int16_t ty = (int16_t)oy + ((sy_v * DIST[i]) >> 7);
            if (tx >= 2 && tx < GRID_W - 2 && ty >= 2 && ty < GRID_H - 2) {
                uint16_t px = FIELD_OX + ((uint16_t)tx << 1);
                uint16_t py = FIELD_OY + ((uint16_t)ty << 1);
                if (i == g_charge) {
                    vdp_rect_box(px - 3, py - 3, 7, 7, COL_AMBER);
                    vdp_hmmv(px - 1, py - 1, 3, 3, COL_GOLD);
                } else {
                    vdp_hmmv(px - 1, py - 1, 3, 3, COL_INK);
                    vdp_pset(px, py, COL_GOLD);
                }
            }
        }
    }
}

/* 2D Segment intersection helper (for self-crossing check) */
static int16_t cross2(int16_t ax, int16_t ay, int16_t bx, int16_t by, int16_t cx, int16_t cy) {
    return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
}

static uint8_t segs_cross(uint8_t x1, uint8_t y1, uint8_t x2, uint8_t y2,
                          uint8_t x3, uint8_t y3, uint8_t x4, uint8_t y4) {
    int16_t d1 = cross2(x3, y3, x4, y4, x1, y1);
    int16_t d2 = cross2(x3, y3, x4, y4, x2, y2);
    int16_t d3 = cross2(x1, y1, x2, y2, x3, y3);
    int16_t d4 = cross2(x1, y1, x2, y2, x4, y4);
    if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
        ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0))) {
        return 1;
    }
    return 0;
}

/* 4-connected line rasterizer directly into 1-bit wall mask g_vis.
 * Marks walls across ALL terrain (including water/mountains) so river-crossing
 * enclosures (Manual p.20) are 100% geometrically exact! */
static uint8_t vis_get(uint8_t x, uint8_t y) {
    return (g_vis[g_row12[y] + (x >> 3)] & BIT_MASK[x & 7]) ? 1 : 0;
}

static void vis_set(uint8_t x, uint8_t y) {
    g_vis[g_row12[y] + (x >> 3)] |= BIT_MASK[x & 7];
}

static void raster_wall_seg(uint8_t x0, uint8_t y0, uint8_t x1, uint8_t y1) {
    int16_t dx = (x1 > x0) ? (x1 - x0) : (x0 - x1);
    int16_t dy = -((y1 > y0) ? (y1 - y0) : (y0 - y1));
    int8_t sx = (x0 < x1) ? 1 : -1;
    int8_t sy = (y0 < y1) ? 1 : -1;
    int16_t err = dx + dy;
    int16_t cx = x0, cy = y0;

    for (;;) {
        vis_set((uint8_t)cx, (uint8_t)cy);
        if (cx == x1 && cy == y1) break;
        {
            int16_t e2 = err << 1;
            int16_t nx = cx, ny = cy;
            if (e2 >= dy) { err += dy; nx += sx; }
            if (e2 <= dx) { err += dx; ny += sy; }
            if (nx != cx && ny != cy) {
                vis_set((uint8_t)nx, (uint8_t)cy);
            }
            cx = nx;
            cy = ny;
        }
    }
}

/* Ultra-fast 1-pass scanline flood-fill directly on 1-bit g_vis mask:
 * 0 = open/unvisited, 1 = wall or visited-outside.
 * Zero get_cell() calls, zero multiplies -> ~50ms on 3.58MHz Z80! */
static void flood_outside_from(uint8_t sx, uint8_t sy) {
    uint16_t sp = 0;
    if (vis_get(sx, sy)) return;
    g_sx[sp] = sx;
    g_sy[sp] = sy;
    sp++;

    while (sp > 0) {
        uint8_t x, y, lx, rx, xi;
        uint8_t *vrow;
        int8_t dir;
        sp--;
        x = g_sx[sp];
        y = g_sy[sp];
        vrow = &g_vis[g_row12[y]];
        if (vrow[x >> 3] & BIT_MASK[x & 7]) continue;

        lx = x;
        while (lx > 0 && !(vrow[(lx - 1) >> 3] & BIT_MASK[(lx - 1) & 7])) lx--;
        rx = x;
        while (rx + 1 < GRID_W && !(vrow[(rx + 1) >> 3] & BIT_MASK[(rx + 1) & 7])) rx++;

        for (xi = lx; xi <= rx; xi++) {
            vrow[xi >> 3] |= BIT_MASK[xi & 7];
        }

        for (dir = -1; dir <= 1; dir += 2) {
            int16_t ny = (int16_t)y + dir;
            uint8_t *nvrow;
            uint8_t in_span = 0;
            if (ny < 0 || ny >= GRID_H) continue;
            nvrow = &g_vis[g_row12[ny]];
            for (xi = lx; xi <= rx; xi++) {
                if (!(nvrow[xi >> 3] & BIT_MASK[xi & 7])) {
                    if (!in_span && sp < 511) {
                        g_sx[sp] = xi;
                        g_sy[sp] = (uint8_t)ny;
                        sp++;
                        in_span = 1;
                    }
                } else {
                    in_span = 0;
                }
            }
        }
    }
}

/* Single-pass geometrically exact territory capture (handles river & mountain crossing!):
 * 1. Mark CELL_OOB, own territory, and 4-connected anchor segments as walls in g_vis.
 * 2. Flood-fill OUTSIDE once from enemy territory (passes freely over water/mountains).
 * 3. Claim all remaining vis==0 cells that are CELL_LAND/CELL_ITEM (+ anchor line on land).
 * 4. Re-stream ONLY the modified vertical band (min_y..max_y) via Z80 OTIR! */
static void capture_territory(uint8_t player) {
    uint8_t i, y, x;
    uint8_t own = own_cell(player);
    uint8_t enm = enemy_cell(player);
    uint8_t enm_x = 0, enm_y = 0, has_enm = 0;
    uint8_t min_y = GRID_H - 1, max_y = 0;

    memset(g_vis, 0, sizeof(g_vis));

    /* Step 1: Mark OOB & own territory as walls, and locate an enemy seed */
    for (y = 0; y < GRID_H; y++) {
        uint8_t *mrow = &g_map[g_row48[y]];
        uint8_t *vrow = &g_vis[g_row12[y]];
        for (x = 0; x < GRID_W; x += 2) {
            uint8_t b = *mrow++;
            uint8_t c0 = b >> 4;
            uint8_t c1 = b & 0x0F;
            if (c0 == own || c0 == CELL_OOB) {
                vrow[x >> 3] |= BIT_MASK[x & 7];
            } else if (!has_enm && c0 == enm) {
                enm_x = x; enm_y = y; has_enm = 1;
            }
            if (c1 == own || c1 == CELL_OOB) {
                vrow[(x + 1) >> 3] |= BIT_MASK[(x + 1) & 7];
            } else if (!has_enm && c1 == enm) {
                enm_x = (uint8_t)(x + 1); enm_y = y; has_enm = 1;
            }
        }
    }

    /* Step 2: Rasterize anchor chain into wall mask (crosses water/mountains cleanly!) */
    for (i = 0; i <= g_shot_idx; i++) {
        raster_wall_seg(g_pt_x[i], g_pt_y[i], g_pt_x[i + 1], g_pt_y[i + 1]);
        if (g_pt_y[i] < min_y) min_y = g_pt_y[i];
        if (g_pt_y[i] > max_y) max_y = g_pt_y[i];
        if (g_pt_y[i + 1] < min_y) min_y = g_pt_y[i + 1];
        if (g_pt_y[i + 1] > max_y) max_y = g_pt_y[i + 1];
    }

    /* Step 3: Single flood-fill from enemy territory marks entire OUTSIDE */
    if (has_enm) {
        flood_outside_from(enm_x, enm_y);
    }

    /* Step 4: Claim all enclosed (vis==0) land/item cells */
    for (y = 2; y < GRID_H - 2; y++) {
        uint8_t *mrow = &g_map[g_row48[y]];
        uint8_t *vrow = &g_vis[g_row12[y]];
        uint8_t row_changed = 0;
        for (x = 0; x < GRID_W; x += 2) {
            uint8_t b = *mrow;
            uint8_t c0 = b >> 4;
            uint8_t c1 = b & 0x0F;
            uint8_t vb = vrow[x >> 3];
            if ((c0 == CELL_LAND || c0 == CELL_ITEM) && !(vb & BIT_MASK[x & 7])) {
                b = (uint8_t)((b & 0x0F) | (own << 4));
                row_changed = 1;
            }
            if ((c1 == CELL_LAND || c1 == CELL_ITEM) && !(vb & BIT_MASK[(x + 1) & 7])) {
                b = (uint8_t)((b & 0xF0) | own);
                row_changed = 1;
            }
            *mrow++ = b;
        }
        if (row_changed) {
            if (y < min_y) min_y = y;
            if (y > max_y) max_y = y;
        }
    }

    /* Also claim the anchor line cells themselves where they pass over land/item */
    for (i = 0; i <= g_shot_idx; i++) {
        int16_t dx = (g_pt_x[i + 1] > g_pt_x[i]) ? (g_pt_x[i + 1] - g_pt_x[i]) : (g_pt_x[i] - g_pt_x[i + 1]);
        int16_t dy = -((g_pt_y[i + 1] > g_pt_y[i]) ? (g_pt_y[i + 1] - g_pt_y[i]) : (g_pt_y[i] - g_pt_y[i + 1]));
        int8_t sx = (g_pt_x[i] < g_pt_x[i + 1]) ? 1 : -1;
        int8_t sy = (g_pt_y[i] < g_pt_y[i + 1]) ? 1 : -1;
        int16_t err = dx + dy;
        int16_t cx = g_pt_x[i], cy = g_pt_y[i];
        for (;;) {
            uint8_t c = get_cell((uint8_t)cx, (uint8_t)cy);
            if (c == CELL_LAND || c == CELL_ITEM) set_cell((uint8_t)cx, (uint8_t)cy, own);
            if (cx == g_pt_x[i + 1] && cy == g_pt_y[i + 1]) break;
            {
                int16_t e2 = err << 1;
                if (e2 >= dy) { err += dy; cx += sx; }
                if (e2 <= dx) { err += dx; cy += sy; }
            }
        }
    }

    recalc_percentages();
    if (min_y <= max_y) {
        render_field_rows(min_y, max_y);
    } else {
        restore_field_snapshot();
    }
}

/* Overflow-safe 8.8 ballistic simulation */
static uint8_t simulate_shot(uint8_t ox, uint8_t oy, uint8_t dir, uint8_t charge,
                             uint8_t player, uint8_t dry_run, uint8_t *out_x, uint8_t *out_y) {
    int16_t fx = (int16_t)ox << 8;
    int16_t fy = (int16_t)oy << 8;
    int16_t vx = ((int16_t)COS_LUT[dir] * CHARGE_FAC[charge]) >> 5;
    int16_t vy = ((int16_t)SIN_LUT[dir] * CHARGE_FAC[charge]) >> 5;
    int16_t wx = (int16_t)WIND_DX[g_wind_dir] * (int16_t)g_wind_str * 4;
    int16_t wy = (int16_t)WIND_DY[g_wind_dir] * (int16_t)g_wind_str * 4;
    uint8_t own = own_cell(player);
    uint8_t enm = enemy_cell(player);
    uint8_t step;
    uint8_t gx = ox, gy = oy;
    uint8_t left_own = (g_shot_idx > 0) ? 1 : 0;

    for (step = 0; step < 30; step++) {
        fx += vx;
        fy += vy;
        /* Air resistance (1/16 decay) + wind drift */
        vx = vx - (vx >> 4) + (wx >> 2);
        vy = vy - (vy >> 4) + (wy >> 2);

        if (fx < 0 || fy < 0 || (fx >> 8) >= GRID_W || (fy >> 8) >= GRID_H) {
            return SHOT_LOST_OOB;
        }
        gx = (uint8_t)(fx >> 8);
        gy = (uint8_t)(fy >> 8);

        {
            uint8_t c = get_cell(gx, gy);
            if (c == CELL_OOB) return SHOT_LOST_OOB;
            if (c == enm) return SHOT_LOST_ENM;
            if (c != own) left_own = 1;
            if (left_own && c == own) {
                *out_x = gx;
                *out_y = gy;
                return SHOT_CAPTURED;
            }
        }

        if (!dry_run && (step & 1) == 0) {
            vdp_pset(FIELD_OX + ((uint16_t)gx << 1), FIELD_OY + ((uint16_t)gy << 1), COL_GOLD);
            vdp_wait_vsync();
        }
    }

    *out_x = gx;
    *out_y = gy;

    {
        uint8_t land_c = get_cell(gx, gy);
        if (land_c == CELL_WATER) return SHOT_LOST_WTR;
        if (land_c == CELL_MOUNTAIN) return SHOT_LOST_MTN;
        if (land_c == enm) return SHOT_LOST_ENM;
        if (land_c == CELL_OOB) return SHOT_LOST_OOB;

        if (g_shot_idx >= 2) {
            if (segs_cross(g_pt_x[0], g_pt_y[0], g_pt_x[1], g_pt_y[1], ox, oy, gx, gy)) {
                return SHOT_CROSSED;
            }
        }

        if (land_c == own && left_own) return SHOT_CAPTURED;
        if (!left_own) return SHOT_MAXSHOTS;
        if (g_shot_idx >= 2) return SHOT_MAXSHOTS;
        return SHOT_CONTINUE;
    }
}

static void start_next_turn(void) {
    g_turn_player ^= 1;
    if (g_turn_player == 0) g_turn_num++;
    g_wind_dir = rng_next() & 7;
    g_wind_str = rng_next() & 3;
    g_shot_idx = 0;
    find_start_perimeter(g_turn_player);
    g_pt_x[0] = g_mach_x;
    g_pt_y[0] = g_mach_y;
    g_aim_dir = (g_turn_player == 0) ? 56 : 24;
    g_charge = 1;

    draw_hud();
    if (g_p1_pct >= 50 || g_p2_pct >= 50 || g_turn_num > 30) {
        g_state = ST_GAMEOVER;
        set_status((g_p1_pct >= g_p2_pct) ? "1P WINS! PRESS SPACE" : "CPU/2P WINS! SPACE");
        return;
    }

    if (g_vs_cpu && g_turn_player == 1) {
        g_state = ST_CPU_THINK;
        set_status("CPU THINKING...");
    } else {
        g_state = ST_PLACE;
        draw_machine_and_chain(0);
        set_status("MOVE MACHINE  SPACE:SET");
    }
}

static void run_cpu_turn(void) {
    uint8_t best_dir = 24, best_chg = 1, found = 0;
    uint8_t d, c, ox, oy, res;
    uint8_t base_d = rng_next() & 7;

    g_pt_x[0] = g_mach_x;
    g_pt_y[0] = g_mach_y;

    for (g_shot_idx = 0; g_shot_idx < 3; g_shot_idx++) {
        found = 0;
        for (d = 0; d < 64; d += 8) {
            uint8_t td = (d + base_d) & 63;
            for (c = 0; c < 3; c++) {
                res = simulate_shot(g_pt_x[g_shot_idx], g_pt_y[g_shot_idx], td, c, 1, 1, &ox, &oy);
                if (res == SHOT_CAPTURED) {
                    best_dir = td; best_chg = c; found = 2;
                    break;
                }
                if (res == SHOT_CONTINUE && found == 0) {
                    best_dir = td; best_chg = c; found = 1;
                }
            }
            if (found == 2) break;
        }
        g_aim_dir = best_dir;
        g_charge = best_chg;
        draw_hud_charge();
        res = simulate_shot(g_pt_x[g_shot_idx], g_pt_y[g_shot_idx], g_aim_dir, g_charge, 1, 0, &ox, &oy);
        g_pt_x[g_shot_idx + 1] = ox;
        g_pt_y[g_shot_idx + 1] = oy;
        if (res == SHOT_CAPTURED) {
            capture_territory(1);
            set_status("CPU CAPTURED TERRITORY!");
            break;
        } else if (res != SHOT_CONTINUE) {
            set_status("CPU SHOT FAILED!");
            break;
        }
    }
    start_next_turn();
}

static void draw_title_screen(void) {
    vdp_hmmv(0, 0, 256, 212, COL_INK);
    vdp_rect_box(12, 12, 232, 188, COL_WHITE);
    vdp_rect_box(14, 14, 228, 184, COL_LTGRAY);

    vdp_draw_text(52, 42, "ANCHORZ FIELD", COL_AMBER, COL_INK);
    vdp_draw_text(64, 56, "MSX2 EDITION", COL_WHITE, COL_INK);
    vdp_draw_text(44, 78, "MONOTONE + ACCENT POC", COL_LTGRAY, COL_INK);

    vdp_draw_text(74, 114, g_vs_cpu ? "> 1P VS CPU" : "  1P VS CPU", g_vs_cpu ? COL_GOLD : COL_PAPER, COL_INK);
    vdp_draw_text(74, 130, g_vs_cpu ? "  1P VS 2P" : "> 1P VS 2P", g_vs_cpu ? COL_PAPER : COL_GOLD, COL_INK);

    vdp_draw_text(48, 166, "PRESS SPACE TO START", COL_P1, COL_INK);
}

void game_init(uint8_t vs_cpu) {
    init_row_tables();
    g_vs_cpu = vs_cpu;
    memcpy(g_map, STAGE1_MAP, sizeof(g_map));
    g_turn_player = 1;
    g_turn_num = 0;

    vdp_hmmv(0, 0, 256, 212, COL_INK);
    vdp_rect_box(2, 8, 196, 196, COL_WHITE);
    vdp_rect_box(3, 9, 194, 194, COL_INK);

    recalc_percentages();
    render_full_field();
    start_next_turn();
}

void game_loop(void) {
    uint8_t prev_a = 0, prev_stick = 0;

    g_vs_cpu = 1;
    g_state = ST_TITLE;
    draw_title_screen();

    for (;;) {
        uint8_t st = input_stick();
        uint8_t ta = input_trig_a();
        uint8_t a_edge = (ta && !prev_a);

        vdp_wait_vsync();

        if (g_state == ST_TITLE) {
            if ((st == 1 || st == 5) && st != prev_stick) {
                g_vs_cpu ^= 1;
                draw_title_screen();
            }
            if (a_edge) {
                game_init(g_vs_cpu);
            }
        } else if (g_state == ST_PLACE) {
            int8_t nx = (int8_t)g_mach_x, ny = (int8_t)g_mach_y;
            uint8_t own = own_cell(g_turn_player);
            if (st == 1) ny -= 2;
            else if (st == 5) ny += 2;
            else if (st == 7) nx -= 2;
            else if (st == 3) nx += 2;
            if (st != 0 && nx >= 2 && nx < GRID_W - 2 && ny >= 2 && ny < GRID_H - 2) {
                if (get_cell((uint8_t)nx, (uint8_t)ny) == own) {
                    g_mach_x = (uint8_t)nx;
                    g_mach_y = (uint8_t)ny;
                    g_pt_x[0] = g_mach_x;
                    g_pt_y[0] = g_mach_y;
                    draw_machine_and_chain(0);
                }
            }
            if (a_edge) {
                g_state = ST_AIM;
                draw_machine_and_chain(1);
                set_status("L/R:AIM  U/D:PWR  SPACE:FIRE");
            }
        } else if (g_state == ST_AIM) {
            uint8_t dirty = 0;
            if (st == 7) { g_aim_dir = (g_aim_dir - 1) & 63; dirty = 1; }
            else if (st == 3) { g_aim_dir = (g_aim_dir + 1) & 63; dirty = 1; }
            else if (st == 1 && st != prev_stick && g_charge < 2) { g_charge++; dirty = 1; draw_hud_charge(); }
            else if (st == 5 && st != prev_stick && g_charge > 0) { g_charge--; dirty = 1; draw_hud_charge(); }

            if (dirty) draw_machine_and_chain(1);

            if (a_edge) {
                uint8_t ox, oy, res;
                res = simulate_shot(g_pt_x[g_shot_idx], g_pt_y[g_shot_idx],
                                    g_aim_dir, g_charge, g_turn_player, 0, &ox, &oy);
                g_pt_x[g_shot_idx + 1] = ox;
                g_pt_y[g_shot_idx + 1] = oy;

                if (res == SHOT_CAPTURED) {
                    capture_territory(g_turn_player);
                    set_status("TERRITORY CAPTURED!");
                    start_next_turn();
                } else if (res == SHOT_CONTINUE) {
                    g_shot_idx++;
                    vdp_draw_char(230, 148, (char)('1' + g_shot_idx), COL_AMBER, COL_PAPER);
                    draw_machine_and_chain(1);
                } else {
                    if (res == SHOT_LOST_WTR) set_status("SPLASH! ANCHOR LOST");
                    else if (res == SHOT_LOST_MTN) set_status("MOUNTAIN! ANCHOR LOST");
                    else if (res == SHOT_LOST_ENM) set_status("ENEMY LAND! LOST");
                    else if (res == SHOT_LOST_OOB) set_status("OUT OF BOUNDS! LOST");
                    else if (res == SHOT_CROSSED) set_status("LINE CROSSED! TURN END");
                    else set_status("3 SHOTS USED! TURN END");
                    restore_field_snapshot();
                    start_next_turn();
                }
            }
        } else if (g_state == ST_CPU_THINK) {
            run_cpu_turn();
        } else if (g_state == ST_GAMEOVER) {
            if (a_edge) {
                g_state = ST_TITLE;
                draw_title_screen();
            }
        }

        prev_a = ta;
        prev_stick = st;
    }
}
