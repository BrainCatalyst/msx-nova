#include <stdint.h>
#include "vdp.h"
#include "psg.h"
#include "assets.h"
#include "title_assets.h"

/* ============================================================
 * Constants & Tile IDs (SCREEN 2: 128..255 custom tiles)
 * ============================================================ */
#define GRID_W 9
#define GRID_H 5
#define BOARD_TX 2
#define BOARD_TY 2

#define TILE_ORB_BASE 1   /* 3x3 16x16 Large Orb (9 tiles: 1..9) */
#define TILE_GHOST    10  /* 3x3 Ghost (9 tiles: 10..18) */
#define TILE_GARGOYLE 19  /* 3x3 Gargoyle (9 tiles: 19..27) */
#define TILE_BOX_BOT_H   126
#define TILE_BOX_RIGHT_V 127
#define TILE_BOX_TL      128
#define TILE_BOX_TR      129
#define TILE_BOX_BL      130
#define TILE_BOX_BR      131
#define TILE_BOX_H       132
#define TILE_BOX_V       133

#define TILE_FLOOR    134
#define TILE_FLOOR_HL 135 /* Reachable highlight */
#define TILE_FLOOR_AK 136 /* Attackable highlight */
#define TILE_WALL     137
#define TILE_PIT      138
#define TILE_ORB      139
#define TILE_BRICK    140
#define TILE_PILLAR   141
#define TILE_TORCH0   142
#define TILE_TORCH1   143
#define TILE_VINE     144
#define TILE_ACTED    145 /* Gray acted/done badge */
#define TILE_EVOLVED  146 /* Lt Green evolved badge */

/* 3x3 Stone Floor tiles (9 tiles: 147..155) for crisp 24x24 cell borders */
#define TILE_FLOOR_BASE 147

/* 3x3 centered BG unit tile blocks (9 tiles each: 160..222) */
#define TILE_WOLF     160
#define TILE_FENRIR   169
#define TILE_GRIFFON  178
#define TILE_PEGASUS  187
#define TILE_BASILISK 196
#define TILE_HYDRA    205
#define TILE_IMP      214
#define TILE_NORA     223
#define TILE_GUARDIAN 232
#define TILE_PIT_BASE 241 /* 3x3 Sunken Pit (9 tiles: 241..249) */

/* Sprite pattern IDs (16x16) */
#define SPAT_CURSOR    0
#define SPAT_NORA_A    1
#define SPAT_NORA_B    2
#define SPAT_NORA_M_A  3
#define SPAT_NORA_M_B  4
#define SPAT_GUARD_A   5
#define SPAT_GUARD_B   6

/* Unit types */
#define U_NONE      0
#define U_SUMMONER  1
#define U_WOLF      2
#define U_GRIFFON   3
#define U_BASILISK  4
#define U_FENRIR    5
#define U_PEGASUS   6
#define U_HYDRA     7
#define U_IMP       8
#define U_GUARDIAN  9
#define U_GHOST     10
#define U_GARGOYLE  11

#define TEAM_ALLY   0
#define TEAM_ENEMY  1

#define GOAL_GUARDIAN 0
#define GOAL_ALL      1

#define STATUS_PLAYING 0
#define STATUS_VICTORY 1
#define STATUS_DEFEAT  2

/* ============================================================
 * Custom 8x8 Tile Patterns
 * ============================================================ */
static const uint8_t PAT_BOX[8][8] = {
    { 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0xFF, 0x00 }, /* 126: BOT_H */
    { 0x02, 0x02, 0x02, 0x02, 0x02, 0x02, 0x02, 0x02 }, /* 127: RIGHT_V */
    { 0x00, 0x7F, 0x40, 0x40, 0x40, 0x40, 0x40, 0x40 }, /* 128: TL */
    { 0x00, 0xFE, 0x02, 0x02, 0x02, 0x02, 0x02, 0x02 }, /* 129: TR */
    { 0x40, 0x40, 0x40, 0x40, 0x40, 0x40, 0x7F, 0x00 }, /* 130: BL */
    { 0x02, 0x02, 0x02, 0x02, 0x02, 0x02, 0xFE, 0x00 }, /* 131: BR */
    { 0x00, 0xFF, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00 }, /* 132: TOP_H */
    { 0x40, 0x40, 0x40, 0x40, 0x40, 0x40, 0x40, 0x40 }, /* 133: LEFT_V */
};

static const uint8_t PAT_FLOOR[8] = {
    0x00, 0x7E, 0x7E, 0x7E, 0x7E, 0x7E, 0x7E, 0x00
};
static const uint8_t PAT_HL_SUBTLE[8] = {
    0x22, 0x00, 0x88, 0x00, 0x22, 0x00, 0x88, 0x00
};
static const uint8_t PAT_WALL[8] = {
    0xFF, 0x81, 0xBD, 0xBD, 0xBD, 0xBD, 0x81, 0xFF
};
static const uint8_t PAT_PIT[8] = {
    0xFF, 0x81, 0x00, 0x00, 0x00, 0x00, 0x81, 0xFF
};
static const uint8_t PAT_ORB[8] = {
    0x00, 0x3C, 0x7E, 0x6E, 0x7E, 0x7E, 0x3C, 0x00
};
static const uint8_t PAT_BRICK[8] = {
    0xFE, 0xFE, 0xFE, 0x00, 0xEF, 0xEF, 0xEF, 0x00
};
static const uint8_t PAT_PILLAR[8] = {
    0xFF, 0x5A, 0x5A, 0x5A, 0x5A, 0x5A, 0x5A, 0xFF
};
static const uint8_t PAT_TORCH0[8] = {
    0x18, 0x3C, 0x3C, 0x18, 0x3C, 0x18, 0x18, 0x18
};
static const uint8_t PAT_TORCH1[8] = {
    0x08, 0x3C, 0x7E, 0x3C, 0x3C, 0x18, 0x18, 0x18
};
static const uint8_t PAT_VINE[8] = {
    0x60, 0x72, 0x36, 0x1C, 0x08, 0x14, 0x00, 0x00
};
static const uint8_t PAT_DOOR[8] = {
    0xFF, 0x81, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
};
static const uint8_t PAT_ACTED[8] = {
    0x00, 0x00, 0x3C, 0x20, 0x38, 0x20, 0x3C, 0x00
}; /* Small 'E' (End) badge */
static const uint8_t PAT_EVOLVED[8] = {
    0x00, 0x00, 0x2A, 0x3E, 0x3E, 0x00, 0x00, 0x00
};

/* ============================================================
 * Game State Structures (Fits easily in 16KB MSX1 RAM)
 * ============================================================ */
typedef struct {
    uint8_t type;
    uint8_t team;
    uint8_t x;
    uint8_t y;
    uint8_t evolved;
    uint8_t acted;
    uint8_t swapped;
    int8_t  dir;
} Unit;

#define MAX_UNITS 12
#define MAX_ORBS  4

typedef struct {
    uint8_t map[GRID_H][GRID_W];
    uint8_t orb_x[MAX_ORBS];
    uint8_t orb_y[MAX_ORBS];
    uint8_t orb_active[MAX_ORBS];
    Unit    units[MAX_UNITS];
    uint8_t turn;
    uint8_t status;
} Snapshot;

typedef struct {
    uint8_t goal_type;
    uint8_t max_turns;
    const char *goal_text;
    const char *map_rows[GRID_H];
    uint8_t orb_count;
    uint8_t orb_xy[MAX_ORBS][2];
    uint8_t unit_count;
    uint8_t unit_init[MAX_UNITS][4]; /* type, team, x, y */
} StageDef;

#include "stages_data.h"

static Snapshot g_state;
static uint8_t g_stage_idx = 0;
static uint8_t g_cur_x = 0, g_cur_y = 2;
static int8_t  g_sel_idx = -1;
static uint8_t g_mode_swap = 0;
static uint8_t g_reach[GRID_H][GRID_W];
static uint8_t g_atk[GRID_H][GRID_W];
static uint8_t g_swap[GRID_H][GRID_W];
static uint16_t g_tick = 0;
static const char *g_msg1 = "SELECT AN ALLY UNIT";
static const char *g_msg2 = "TO MOVE OR ATTACK.";
static const char *g_msg3 = "";
static const char *g_tw_prev1 = 0;
static const char *g_tw_prev2 = 0;
static const char *g_tw_prev3 = 0;
static uint8_t g_tw_line = 0;
static uint8_t g_tw_pos = 0;

/* Context command menu state (opened via ESC / Button B) */
#define CMD_SWAP     0
#define CMD_WAIT     1
#define CMD_ENDTURN  2
#define CMD_CANCEL   3
#define CMD_RESET    4
#define CMD_NEXTSTG  5

static uint8_t g_enemy_phase = 0; /* 0=off, 1=intro, 2=focus enemy, 3=post-action pause */
static uint8_t g_enemy_idx = 0;
static uint8_t g_enemy_timer = 0;
static uint8_t g_combat_pause = 0;
static uint8_t g_banner_timer = 0;
static uint8_t g_banner_bgm = BGM_PLAYER;
static uint8_t g_banner_drawn = 0;
static const char *g_banner_title = "";
static uint8_t g_on_title = 1;
static uint8_t g_title_stage = 0;
static uint8_t g_title_row = 0; /* 0=STAGE, 1=MODE */
static uint8_t g_hard_mode = 0; /* 0=EASY, 1=HARD */
static uint8_t g_menu_open = 0;
static uint8_t g_menu_idx = 0;
static uint8_t g_menu_count = 0;
static uint8_t g_menu_cmds[7];

/* ============================================================
 * Asset Registration into SCREEN 2 VRAM
 * ============================================================ */
static void register_bg_3x3(uint8_t base_tile, const uint8_t *pat72, uint8_t fg_bg) {
    uint8_t i;
    for (i = 0; i < 9; i++) {
        uint8_t pat[8];
        uint8_t r;
        for (r = 0; r < 8; r++) pat[r] = pat72[i * 8 + r];
        if (i < 3) pat[0] = 0xFF;
        if (i >= 6) pat[7] = 0xFF;
        if (i == 0 || i == 3 || i == 6) {
            for (r = 0; r < 8; r++) pat[r] |= 0x80;
        }
        if (i == 2 || i == 5 || i == 8) {
            for (r = 0; r < 8; r++) pat[r] |= 0x01;
        }
        vdp_set_tile_all_banks(base_tile + i, pat, fg_bg);
    }
}

static void register_bg_3x3_colored(uint8_t base_tile, const uint8_t *pat72, const uint8_t *col72, uint8_t border_fg) {
    uint8_t i;
    for (i = 0; i < 9; i++) {
        uint8_t pat[8];
        uint8_t col[8];
        uint8_t r;
        for (r = 0; r < 8; r++) {
            pat[r] = pat72[i * 8 + r];
            col[r] = col72[i * 8 + r];
        }
        if (i < 3) { pat[0] = 0xFF; col[0] = (uint8_t)((border_fg << 4) | COL_BLACK); }
        if (i >= 6) { pat[7] = 0xFF; col[7] = (uint8_t)((border_fg << 4) | COL_BLACK); }
        if (i == 0 || i == 3 || i == 6) {
            for (r = 0; r < 8; r++) pat[r] |= 0x80;
        }
        if (i == 2 || i == 5 || i == 8) {
            for (r = 0; r < 8; r++) pat[r] |= 0x01;
        }
        vdp_set_tile_all_banks(base_tile + i, pat, (uint8_t)((border_fg << 4) | COL_BLACK));
        vdp_set_tile_colors_all_banks(base_tile + i, col);
    }
}

static void init_orb_3x3_tiles(void) {
    /* Compact ~10x10 glowing Yellow orb centered (+4, +4) inside 24x24 cell */
    static const uint16_t ORB_16[16] = {
        0x0000, 0x0000, 0x0000, 0x03C0,
        0x07E0, 0x0CF0, 0x0870, 0x0FF0,
        0x0FF0, 0x0FF0, 0x07E0, 0x03C0,
        0x0000, 0x0000, 0x0000, 0x0000
    };
    uint8_t ty, tx, r, py, px;
    uint8_t canvas[24][24];
    for (py = 0; py < 24; py++)
        for (px = 0; px < 24; px++)
            canvas[py][px] = 0;
    for (py = 0; py < 16; py++) {
        for (px = 0; px < 16; px++) {
            if (ORB_16[py] & (1U << (15 - px))) canvas[py + 4][px + 4] = 1;
        }
    }
    for (ty = 0; ty < 3; ty++) {
        for (tx = 0; tx < 3; tx++) {
            uint8_t pat[8], col[8];
            for (r = 0; r < 8; r++) {
                uint8_t b = 0;
                uint8_t c = (COL_LYELLOW << 4) | COL_BLACK;
                for (px = 0; px < 8; px++) {
                    if (canvas[ty * 8 + r][tx * 8 + px]) b |= (uint8_t)(1 << (7 - px));
                }
                if (ty == 0 && r == 0) { b = 0xFF; c = (COL_GRAY << 4) | COL_BLACK; }
                else if (ty == 2 && r == 7) { b = 0xFF; c = (COL_GRAY << 4) | COL_BLACK; }
                else if (tx == 0) {
                    b |= 0x80;
                    if ((ty == 0 && r < 4) || (ty == 2 && r > 3) || b == 0x80) c = (COL_GRAY << 4) | COL_BLACK;
                } else if (tx == 2) {
                    b |= 0x01;
                    if ((ty == 0 && r < 4) || (ty == 2 && r > 3) || b == 0x01) c = (COL_GRAY << 4) | COL_BLACK;
                }
                pat[r] = b;
                col[r] = c;
            }
            vdp_set_tile_all_banks(TILE_ORB_BASE + ty * 3 + tx, pat, (COL_LYELLOW << 4) | COL_BLACK);
            vdp_set_tile_colors_all_banks(TILE_ORB_BASE + ty * 3 + tx, col);
        }
    }
}

static void init_floor_3x3_tiles(void) {
    /* Black floor with full 1px Gray outer grid lines */
    uint8_t ty, tx, r;
    for (ty = 0; ty < 3; ty++) {
        for (tx = 0; tx < 3; tx++) {
            uint8_t pat[8];
            for (r = 0; r < 8; r++) {
                uint8_t b = 0x00;
                if (ty == 0 && r == 0) b = 0xFF;
                if (ty == 2 && r == 7) b = 0xFF;
                if (tx == 0) b |= 0x80;
                if (tx == 2) b |= 0x01;
                pat[r] = b;
            }
            vdp_set_tile_all_banks(TILE_FLOOR_BASE + ty * 3 + tx, pat, (COL_GRAY << 4) | COL_BLACK);
        }
    }
}

static void init_pit_3x3_tiles(void) {
    /* 24x24 Concentric-Ring Pit in Dk Blue & Black (centered 16x16 + Gray 1px cell border) */
    static const uint16_t PIT_16[16] = {
        0xFFFF, 0x8001, 0xBFFD, 0xA005,
        0xAFF5, 0xA815, 0xABD5, 0xAA55,
        0xAA55, 0xABD5, 0xA815, 0xAFF5,
        0xA005, 0xBFFD, 0x8001, 0xFFFF
    };
    uint8_t ty, tx, r, py, px;
    uint8_t canvas[24][24];
    for (py = 0; py < 24; py++)
        for (px = 0; px < 24; px++)
            canvas[py][px] = 0;
    for (py = 0; py < 16; py++) {
        for (px = 0; px < 16; px++) {
            if (PIT_16[py] & (1U << (15 - px))) canvas[py + 4][px + 4] = 1;
        }
    }
    for (ty = 0; ty < 3; ty++) {
        for (tx = 0; tx < 3; tx++) {
            uint8_t pat[8], col[8];
            for (r = 0; r < 8; r++) {
                uint8_t b = 0;
                uint8_t c = (COL_DBLUE << 4) | COL_BLACK;
                for (px = 0; px < 8; px++) {
                    if (canvas[ty * 8 + r][tx * 8 + px]) b |= (uint8_t)(1 << (7 - px));
                }
                if (ty == 0 && r == 0) { b = 0xFF; c = (COL_GRAY << 4) | COL_BLACK; }
                else if (ty == 2 && r == 7) { b = 0xFF; c = (COL_GRAY << 4) | COL_BLACK; }
                else if (tx == 0) {
                    b |= 0x80;
                    if ((ty == 0 && r < 4) || (ty == 2 && r > 3)) c = (COL_GRAY << 4) | COL_BLACK;
                } else if (tx == 2) {
                    b |= 0x01;
                    if ((ty == 0 && r < 4) || (ty == 2 && r > 3)) c = (COL_GRAY << 4) | COL_BLACK;
                }
                pat[r] = b;
                col[r] = c;
            }
            vdp_set_tile_all_banks(TILE_PIT_BASE + ty * 3 + tx, pat, (COL_DBLUE << 4) | COL_BLACK);
            vdp_set_tile_colors_all_banks(TILE_PIT_BASE + ty * 3 + tx, col);
        }
    }
}

static void apply_enemy_region_colors(uint8_t stage_idx) {
    static const uint8_t REGION_ENEMY_COLS[5] = {
        COL_CYAN, COL_DYELLOW, COL_MAGENTA, COL_DRED, COL_MGREEN
    };
    uint8_t ec;
    if (stage_idx >= NUM_STAGES - 2) {
        ec = COL_WHITE; /* FINAL STAGES (11-12): ARCADIA */
    } else {
        uint8_t r = (uint8_t)((stage_idx >> 1) % 5);
        ec = REGION_ENEMY_COLS[r];
    }
    uint8_t attr = (uint8_t)((ec << 4) | COL_BLACK);
    register_bg_3x3(TILE_IMP,      BG_IMP,      attr);
    register_bg_3x3(TILE_GHOST,    BG_GHOST,    attr);
    register_bg_3x3(TILE_GARGOYLE, BG_GARGOYLE, attr);
    register_bg_3x3(TILE_GUARDIAN, BG_GUARDIAN, attr);
}

static void init_gfx_assets(void) {
    uint8_t i;
    for (i = 0; i < 8; i++) {
        vdp_set_tile_all_banks(TILE_BOX_BOT_H + i, PAT_BOX[i], (COL_WHITE << 4) | COL_BLACK);
    }
    init_floor_3x3_tiles();
    init_pit_3x3_tiles();
    init_orb_3x3_tiles();
    vdp_set_tile_all_banks(TILE_FLOOR,    PAT_FLOOR,     (COL_GRAY << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_FLOOR_HL, PAT_HL_SUBTLE, (COL_DYELLOW << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_FLOOR_AK, PAT_HL_SUBTLE, (COL_MRED << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_WALL,     PAT_BRICK,  (COL_GRAY << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_PIT,      PAT_PIT,    (COL_DBLUE << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_ORB,      PAT_ORB,    (COL_LGREEN << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_BRICK,    PAT_BRICK,  (COL_GRAY << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_PILLAR,   PAT_PILLAR, (COL_GRAY << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_TORCH0,   PAT_TORCH0, (COL_LYELLOW << 4) | COL_DRED);
    vdp_set_tile_all_banks(TILE_TORCH1,   PAT_TORCH1, (COL_MRED << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_VINE,     PAT_VINE,   (COL_MGREEN << 4) | COL_DBLUE);
    vdp_set_tile_all_banks(TILE_ACTED,    PAT_ACTED,  (COL_GRAY << 4) | COL_BLACK);
    vdp_set_tile_all_banks(TILE_EVOLVED,  PAT_EVOLVED,(COL_LGREEN << 4) | COL_BLACK);

    /* Cool-color Allies (3x3 centered multi-color SCREEN 2 BG) */
    register_bg_3x3_colored(TILE_WOLF,     BG_WOLF,     BG_WOLF_COL,     COL_CYAN);
    register_bg_3x3_colored(TILE_FENRIR,   BG_FENRIR,   BG_FENRIR_COL,   COL_CYAN);
    register_bg_3x3_colored(TILE_GRIFFON,  BG_GRIFFON,  BG_GRIFFON_COL,  COL_LBLUE);
    register_bg_3x3_colored(TILE_PEGASUS,  BG_PEGASUS,  BG_PEGASUS_COL,  COL_LBLUE);
    register_bg_3x3_colored(TILE_BASILISK, BG_BASILISK, BG_BASILISK_COL, COL_MAGENTA);
    register_bg_3x3_colored(TILE_HYDRA,    BG_HYDRA,    BG_HYDRA_COL,    COL_MAGENTA);

    /* Hybrid BG body for NORA & Regional Enemy Colors */
    register_bg_3x3(TILE_NORA,     BG_NORA,     (COL_MGREEN << 4) | COL_BLACK);
    apply_enemy_region_colors(0);

    /* 16x16 Sprites */
    vdp_set_sprite_pattern(SPAT_CURSOR,   SPR_CURSOR);
    vdp_set_sprite_pattern(SPAT_NORA_A,   SPR_NORA_F0_A);
    vdp_set_sprite_pattern(SPAT_NORA_B,   SPR_NORA_F0_B);
    vdp_set_sprite_pattern(SPAT_NORA_M_A, SPR_NORA_F1_A);
    vdp_set_sprite_pattern(SPAT_NORA_M_B, SPR_NORA_F1_B);
    vdp_set_sprite_pattern(SPAT_GUARD_A,  SPR_GUARDIAN_A);
    vdp_set_sprite_pattern(SPAT_GUARD_B,  SPR_GUARDIAN_B);
}

/* ============================================================
 * Logic Helpers
 * ============================================================ */
static int8_t find_unit_at(uint8_t x, uint8_t y) {
    uint8_t i;
    for (i = 0; i < MAX_UNITS; i++) {
        if (g_state.units[i].type != U_NONE && g_state.units[i].x == x && g_state.units[i].y == y) {
            return (int8_t)i;
        }
    }
    return -1;
}

static int8_t find_orb_at(uint8_t x, uint8_t y) {
    uint8_t i;
    for (i = 0; i < MAX_ORBS; i++) {
        if (g_state.orb_active[i] && g_state.orb_x[i] == x && g_state.orb_y[i] == y) {
            return (int8_t)i;
        }
    }
    return -1;
}

static void clear_highlights(void) {
    uint8_t x, y;
    for (y = 0; y < GRID_H; y++) {
        for (x = 0; x < GRID_W; x++) {
            g_reach[y][x] = 0;
            g_atk[y][x] = 0;
            g_swap[y][x] = 0;
        }
    }
}

static uint8_t is_wall(uint8_t ch) {
    return (ch == '#' || ch == '-' || ch == 'L' || ch == 'J' || ch == 'r' || ch == '7');
}

static void compute_actions(int8_t idx) {
    Unit *u;
    uint8_t dist[GRID_H][GRID_W];
    uint8_t x, y, step, move_max = 2, fly = 0, fly_wall = 0, leap = 0, ranged = 0, pierce = 0;
    static const int8_t dirs[4][2] = {{1,0},{-1,0},{0,1},{0,-1}};

    clear_highlights();
    if (idx < 0) return;
    u = &g_state.units[idx];
    if (u->team != TEAM_ALLY || u->acted) return;

    if (u->type == U_SUMMONER) { move_max = 2; }
    else if (u->type == U_WOLF) { move_max = 3; }
    else if (u->type == U_FENRIR) { move_max = 4; leap = 1; }
    else if (u->type == U_GRIFFON) { move_max = 3; fly = 1; }
    else if (u->type == U_PEGASUS) { move_max = 3; fly = 1; fly_wall = 1; }
    else if (u->type == U_BASILISK) { move_max = 2; ranged = 2; }
    else if (u->type == U_HYDRA) { move_max = 2; ranged = 3; pierce = 1; }

    for (y = 0; y < GRID_H; y++)
        for (x = 0; x < GRID_W; x++)
            dist[y][x] = 255;

    dist[u->y][u->x] = 0;

    for (step = 0; step < move_max; step++) {
        for (y = 0; y < GRID_H; y++) {
            for (x = 0; x < GRID_W; x++) {
                uint8_t d;
                if (dist[y][x] != step) continue;
                for (d = 0; d < 4; d++) {
                    int8_t nx = (int8_t)x + dirs[d][0];
                    int8_t ny = (int8_t)y + dirs[d][1];
                    int8_t occ;
                    uint8_t tile;
                    if (nx < 0 || nx >= GRID_W || ny < 0 || ny >= GRID_H) continue;
                    tile = g_state.map[ny][nx];
                    occ = find_unit_at((uint8_t)nx, (uint8_t)ny);

                    if (leap && (is_wall(tile) || tile == 'O' || occ >= 0) && step + 2 <= move_max) {
                        int8_t lx = nx + dirs[d][0];
                        int8_t ly = ny + dirs[d][1];
                        if (lx >= 0 && lx < GRID_W && ly >= 0 && ly < GRID_H) {
                            uint8_t lt = g_state.map[ly][lx];
                            int8_t lo = find_unit_at((uint8_t)lx, (uint8_t)ly);
                            if (!is_wall(lt) && lt != 'O') {
                                if (lo >= 0 && g_state.units[lo].team == TEAM_ENEMY) {
                                    g_atk[ly][lx] = 1;
                                } else if (lo < 0 && dist[ly][lx] > step + 2) {
                                    dist[ly][lx] = step + 2;
                                    g_reach[ly][lx] = 1;
                                }
                            }
                        }
                        continue;
                    }

                    if (is_wall(tile)) {
                        if (fly_wall && dist[ny][nx] > step + 1) {
                            dist[ny][nx] = step + 1; /* pass over wall without stopping */
                        }
                        continue;
                    }
                    if (tile == 'O' && !fly) continue;
                    if (occ >= 0) {
                        if (g_state.units[occ].team == TEAM_ENEMY && u->type != U_SUMMONER) {
                            g_atk[ny][nx] = 1;
                        }
                        continue;
                    }
                    if (dist[ny][nx] > step + 1) {
                        dist[ny][nx] = step + 1;
                        g_reach[ny][nx] = 1;
                    }
                }
            }
        }
    }

    if (ranged) {
        uint8_t r;
        int8_t fwd = (u->dir >= 0) ? 1 : -1;
        for (r = 1; r <= ranged; r++) {
            int8_t tx = (int8_t)u->x + fwd * (int8_t)r;
            int8_t ty = (int8_t)u->y;
            int8_t occ;
            if (tx < 0 || tx >= GRID_W) break;
            occ = find_unit_at((uint8_t)tx, (uint8_t)ty);
            if (occ >= 0 && g_state.units[occ].team == TEAM_ENEMY) {
                g_atk[ty][tx] = 1;
                if (!pierce) break;
            }
        }
    }

    if (u->type == U_SUMMONER && !u->swapped) {
        uint8_t d;
        for (d = 0; d < 4; d++) {
            int8_t sx = (int8_t)u->x + dirs[d][0];
            int8_t sy = (int8_t)u->y + dirs[d][1];
            int8_t tu;
            if (sx < 0 || sx >= GRID_W || sy < 0 || sy >= GRID_H) continue;
            tu = find_unit_at((uint8_t)sx, (uint8_t)sy);
            if ((tu >= 0 && g_state.units[tu].team == TEAM_ALLY) || find_orb_at((uint8_t)sx, (uint8_t)sy) >= 0) {
                g_swap[sy][sx] = 1;
            }
        }
    }
}

static void check_victory_defeat(void) {
    uint8_t i, has_summoner = 0, enemies = 0, guardians = 0;
    for (i = 0; i < MAX_UNITS; i++) {
        if (g_state.units[i].type == U_NONE) continue;
        if (g_state.units[i].type == U_SUMMONER) has_summoner = 1;
        if (g_state.units[i].team == TEAM_ENEMY) {
            enemies++;
            if (g_state.units[i].type == U_GUARDIAN) guardians++;
        }
    }
    if (!has_summoner) { g_state.status = STATUS_DEFEAT; return; }
    if (STAGES[g_stage_idx].goal_type == GOAL_GUARDIAN && guardians == 0) {
        g_state.status = STATUS_VICTORY;
    } else if (STAGES[g_stage_idx].goal_type == GOAL_ALL && enemies == 0) {
        g_state.status = STATUS_VICTORY;
    }
}

static void check_orb_evolve(Unit *u) {
    int8_t oi;
    if (u->type == U_SUMMONER || u->evolved) return;
    oi = find_orb_at(u->x, u->y);
    if (oi >= 0) {
        g_state.orb_active[oi] = 0;
        if (u->type == U_WOLF) u->type = U_FENRIR;
        else if (u->type == U_GRIFFON) u->type = U_PEGASUS;
        else if (u->type == U_BASILISK) u->type = U_HYDRA;
        u->evolved = 1;
        u->acted = 0; /* Instant extra action! */
    }
}

static void focus_leader(uint8_t team) {
    uint8_t i;
    int8_t fallback = -1;
    uint8_t target_type = (team == TEAM_ALLY) ? U_SUMMONER : U_GUARDIAN;
    for (i = 0; i < MAX_UNITS; i++) {
        Unit *u = &g_state.units[i];
        if (u->type != U_NONE && u->team == team) {
            if (fallback < 0) fallback = (int8_t)i;
            if (u->type == target_type) {
                g_cur_x = u->x;
                g_cur_y = u->y;
                return;
            }
        }
    }
    if (fallback >= 0) {
        g_cur_x = g_state.units[fallback].x;
        g_cur_y = g_state.units[fallback].y;
    }
}

static uint8_t player_bgm_for_stage(void) {
    static const uint8_t BGMS[5] = {
        BGM_PLAYER4, BGM_PLAYER2, BGM_CHINA, BGM_PLAYER3, BGM_PLAYER5
    };
    uint8_t region;
    if (g_stage_idx >= NUM_STAGES - 2) return BGM_PLAYER9; /* FINAL: ARCADIA */
    region = (uint8_t)((g_stage_idx >> 1) % 5); /* 2 stages per region */
    return BGMS[region];
}

static void show_turn_banner(const char *title, uint8_t next_bgm) {
    psg_set_bgm(BGM_NONE);
    psg_play_sfx(SFX_SELECT);
    g_banner_title = title;
    g_banner_bgm = next_bgm;
    g_banner_timer = 50;
    g_banner_drawn = 0;
}

static void begin_enemy_phase(void) {
    g_enemy_phase = 1;
    g_enemy_idx = 0;
    g_enemy_timer = 10;
    focus_leader(TEAM_ENEMY);
    show_turn_banner(" ENEMY TURN START!  ", BGM_ENEMY);
    g_msg1 = "ENEMY TURN!";
    g_msg2 = "FOES ARE THINKING...";
    g_msg3 = "";
}

static uint8_t step_enemy_phase(void) {
    if (!g_enemy_phase) return 0;

    if (g_enemy_timer > 0) {
        g_enemy_timer--;
        return 0;
    }

    if (g_enemy_phase == 1 || g_enemy_phase == 3) {
        if (g_enemy_phase == 3) g_enemy_idx++;
        while (g_enemy_idx < MAX_UNITS &&
               (g_state.units[g_enemy_idx].type == U_NONE || g_state.units[g_enemy_idx].team != TEAM_ENEMY)) {
            g_enemy_idx++;
        }
        if (g_enemy_idx >= MAX_UNITS) {
            uint8_t i;
            g_enemy_phase = 0;
            if (g_state.turn < 99) g_state.turn++;
            if (g_hard_mode && g_state.turn > STAGES[g_stage_idx].max_turns) {
                g_state.status = STATUS_DEFEAT;
                psg_set_bgm(BGM_NONE);
                psg_play_sfx(SFX_FAIL);
                g_msg1 = "TIME UP! (HARD MODE)";
                g_msg2 = "PRESS ESC -> RESET";
                g_msg3 = "";
                return 1;
            }
            for (i = 0; i < MAX_UNITS; i++) {
                g_state.units[i].acted = 0;
                g_state.units[i].swapped = 0;
            }
            focus_leader(TEAM_ALLY);
            show_turn_banner(" PLAYER TURN START! ", player_bgm_for_stage());
            g_msg1 = "PLAYER TURN!";
            g_msg2 = (g_state.turn <= STAGES[g_stage_idx].max_turns)
                ? "SELECT AN ALLY UNIT"
                : "OVER PAR - KEEP GOING!";
            g_msg3 = "";
            return 1;
        }
        /* Focus cursor on the active enemy */
        g_cur_x = g_state.units[g_enemy_idx].x;
        g_cur_y = g_state.units[g_enemy_idx].y;
        psg_play_sfx(SFX_CURSOR);
        {
            uint8_t et = g_state.units[g_enemy_idx].type;
            if (et == U_GUARDIAN) g_msg1 = "REAPER IS THINKING...";
            else if (et == U_GHOST) g_msg1 = "GHOST IS THINKING...";
            else if (et == U_GARGOYLE) g_msg1 = "GARGOYLE IS THINKING...";
            else g_msg1 = "GOBLIN IS THINKING...";
            g_msg2 = "";
        }
        g_enemy_phase = 2;
        g_enemy_timer = 38;
        return 1;
    }

    /* g_enemy_phase == 2: Execute single enemy action */
    {
        Unit *e = &g_state.units[g_enemy_idx];
        uint8_t j;
        int8_t best_a = -1;
        uint8_t best_d = 255;

        for (j = 0; j < MAX_UNITS; j++) {
            Unit *a = &g_state.units[j];
            uint8_t d;
            if (a->type == U_NONE || a->team != TEAM_ALLY) continue;
            d = (uint8_t)((a->x > e->x ? a->x - e->x : e->x - a->x) +
                          (a->y > e->y ? a->y - e->y : e->y - a->y));
            if (d < best_d) { best_d = d; best_a = (int8_t)j; }
        }

        if (best_a >= 0) {
            if (best_d == 1) {
                Unit *tgt = &g_state.units[best_a];
                g_cur_x = tgt->x;
                g_cur_y = tgt->y;
                if (tgt->evolved && !g_hard_mode) {
                    if (tgt->type == U_FENRIR) tgt->type = U_WOLF;
                    else if (tgt->type == U_PEGASUS) tgt->type = U_GRIFFON;
                    else if (tgt->type == U_HYDRA) tgt->type = U_BASILISK;
                    tgt->evolved = 0;
                    psg_play_sfx(SFX_GUARD);
                    g_msg1 = "BEAST DEVOLVED!";
                    g_msg2 = "RETURNED TO NORMAL FORM.";
                } else {
                    tgt->type = U_NONE;
                    psg_play_sfx(SFX_ALLY_DOWN);
                    check_victory_defeat();
                    if (g_state.status == STATUS_DEFEAT) {
                        g_enemy_phase = 0;
                        psg_set_bgm(BGM_NONE);
                        g_msg1 = "NOVA FELL! TRY AGAIN.";
                        g_msg2 = "PRESS ESC -> RESET";
                        return 1;
                    }
                    g_msg1 = "ALLY WAS DEFEATED!";
                    g_msg2 = "WATCH OUT FOR FOES!";
                }
            } else if (e->type == U_GUARDIAN) {
                g_msg1 = "REAPER HOLDS POSITION.";
                g_msg2 = "";
            } else {
                static const int8_t dirs[4][2] = {{-1,0},{0,1},{0,-1},{1,0}};
                int8_t bx = e->x, by = e->y;
                uint8_t tx = g_state.units[best_a].x;
                uint8_t ty = g_state.units[best_a].y;
                uint8_t bd = best_d, d;
                if (e->type == U_GARGOYLE) {
                    int8_t best_g = -1;
                    uint8_t best_gd = 255;
                    for (j = 0; j < MAX_UNITS; j++) {
                        Unit *gu = &g_state.units[j];
                        uint8_t gd;
                        if (gu->type != U_GUARDIAN) continue;
                        gd = (uint8_t)((gu->x > e->x ? gu->x - e->x : e->x - gu->x) +
                                       (gu->y > e->y ? gu->y - e->y : e->y - gu->y));
                        if (gd < best_gd) { best_gd = gd; best_g = (int8_t)j; }
                    }
                    if (best_g >= 0) {
                        tx = (g_state.units[best_g].x > 0) ? (uint8_t)(g_state.units[best_g].x - 1) : g_state.units[best_g].x;
                        ty = g_state.units[best_g].y;
                        bd = (uint8_t)((tx > e->x ? tx - e->x : e->x - tx) +
                                       (ty > e->y ? ty - e->y : e->y - ty));
                    } else {
                        bd = 0;
                    }
                }
                if (bd > 0) {
                    for (d = 0; d < 4; d++) {
                        int8_t nx = (int8_t)e->x + dirs[d][0];
                        int8_t ny = (int8_t)e->y + dirs[d][1];
                        uint8_t nd;
                        if (nx < 0 || nx >= GRID_W || ny < 0 || ny >= GRID_H) continue;
                        if (e->type != U_GHOST && (is_wall(g_state.map[ny][nx]) || g_state.map[ny][nx] == 'O')) continue;
                        if (find_unit_at((uint8_t)nx, (uint8_t)ny) >= 0) continue;
                        nd = (uint8_t)((tx > nx ? tx - nx : nx - tx) +
                                       (ty > ny ? ty - ny : ny - ty));
                        if (nd < bd) { bd = nd; bx = nx; by = ny; }
                    }
                }
                if (bx != e->x || by != e->y) {
                    psg_play_sfx(SFX_MOVE);
                    e->x = (uint8_t)bx;
                    e->y = (uint8_t)by;
                    g_cur_x = e->x;
                    g_cur_y = e->y;
                    g_msg1 = (e->type == U_GARGOYLE) ? "GARGOYLE GUARDS BOSS!" : "ENEMY ADVANCED!";
                    g_msg2 = "";
                } else {
                    g_msg1 = "ENEMY HELD POSITION.";
                    g_msg2 = "";
                }
            }
        }
    }

    g_enemy_phase = 3;
    g_enemy_timer = 45;
    return 1;
}

static void load_stage(uint8_t idx) {
    const StageDef *st = &STAGES[idx];
    uint8_t i, x, y;
    g_stage_idx = idx;
    apply_enemy_region_colors(idx);
    g_enemy_phase = 0;
    g_combat_pause = 0;
    show_turn_banner(" PLAYER TURN START! ", player_bgm_for_stage());
    g_sel_idx = -1;
    g_mode_swap = 0;
    clear_highlights();

    for (y = 0; y < GRID_H; y++)
        for (x = 0; x < GRID_W; x++)
            g_state.map[y][x] = (uint8_t)st->map_rows[y][x];

    for (i = 0; i < MAX_ORBS; i++) {
        g_state.orb_active[i] = (i < st->orb_count) ? 1 : 0;
        if (i < st->orb_count) {
            g_state.orb_x[i] = st->orb_xy[i][0];
            g_state.orb_y[i] = st->orb_xy[i][1];
        }
    }
    for (i = 0; i < MAX_UNITS; i++) {
        if (i < st->unit_count) {
            g_state.units[i].type = st->unit_init[i][0];
            g_state.units[i].team = st->unit_init[i][1];
            g_state.units[i].x    = st->unit_init[i][2];
            g_state.units[i].y    = st->unit_init[i][3];
            g_state.units[i].evolved = (st->unit_init[i][0] >= U_FENRIR && st->unit_init[i][0] <= U_HYDRA) ? 1 : 0;
            g_state.units[i].acted   = 0;
            g_state.units[i].swapped = 0;
            g_state.units[i].dir     = (g_state.units[i].team == TEAM_ALLY) ? 1 : -1;
        } else {
            g_state.units[i].type = U_NONE;
        }
    }
    g_state.turn = 1;
    g_state.status = STATUS_PLAYING;
    g_cur_x = 0;
    g_cur_y = 2;
    focus_leader(TEAM_ALLY);
    g_msg1 = "SELECT AN ALLY UNIT";
    g_msg2 = "TO MOVE OR ATTACK.";
    g_msg3 = "";
}

/* ============================================================
 * SCREEN 2 Rendering (Top-Down Board + Consolidated Bottom HUD)
 * ============================================================ */
static void draw_temple_backdrop(void) {
    uint8_t x, y;

    /* Clear screen */
    for (y = 0; y < 24; y++) {
        for (x = 0; x < 32; x++) {
            vdp_put_char(x, y, ' ');
        }
    }

    /* Left & Right Brick Side Walls (Row 2..16) */
    for (y = BOARD_TY; y < BOARD_TY + 15; y++) {
        vdp_put_char(1, y, TILE_BRICK);
        vdp_put_char(29, y, TILE_BRICK);
    }

    /* Bottom area (Row 18..23): Borderless 6-row full-width text area */
}

static void render_board_and_hud(void) {
    uint8_t gx, gy, i, spr_idx = 0;
    char buf[32];

    /* Row 0: Game Title + Stage Number */
    vdp_print(1, 0, "NOVA: ARCADIA RUINS");
    buf[0]='S'; buf[1]='T'; buf[2]='A'; buf[3]='G'; buf[4]='E'; buf[5]=' ';
    buf[6]=(char)('0' + ((g_stage_idx + 1) / 10));
    buf[7]=(char)('0' + ((g_stage_idx + 1) % 10));
    buf[8]=0;
    vdp_print(22, 0, buf);

    /* Row 1: Turn Owner + Turn Counter (1/4) */
    if (g_state.status == STATUS_VICTORY) vdp_print(1, 1, "STAGE CLEAR!");
    else if (g_state.status == STATUS_DEFEAT) vdp_print(1, 1, "GAME OVER!  ");
    else if (g_enemy_phase) vdp_print(1, 1, "ENEMY TURN  ");
    else vdp_print(1, 1, "PLAYER TURN ");

    vdp_print(14, 1, g_hard_mode ? "[HARD]  " : "[EASY]  ");

    buf[0]='T'; buf[1]='U'; buf[2]='R'; buf[3]='N';
    if (g_state.turn >= 10) {
        buf[4]=(char)('0' + (g_state.turn / 10));
        buf[5]=(char)('0' + (g_state.turn % 10));
    } else {
        buf[4]=' ';
        buf[5]=(char)('0' + g_state.turn);
    }
    buf[6]='/';
    buf[7]=(char)('0' + STAGES[g_stage_idx].max_turns); buf[8]=0;
    vdp_print(22, 1, buf);

    /* 9x5 Arena Cells (3x3 tiles each, Row 2..16) */
    for (gy = 0; gy < GRID_H; gy++) {
        for (gx = 0; gx < GRID_W; gx++) {
            uint8_t tx = BOARD_TX + gx * 3;
            uint8_t ty = BOARD_TY + gy * 3;
            uint8_t m = g_state.map[gy][gx];
            uint8_t base_ch = TILE_FLOOR;
            uint8_t dx, dy;
            int8_t ui = find_unit_at(gx, gy);
            int8_t oi = find_orb_at(gx, gy);

            if (is_wall(m)) base_ch = TILE_WALL;
            else if (m == 'O') base_ch = TILE_PIT;
            else if (g_atk[gy][gx]) base_ch = TILE_FLOOR_AK;
            else if (g_reach[gy][gx] || (g_mode_swap && g_swap[gy][gx])) base_ch = TILE_FLOOR_HL;
            else if (!g_hard_mode && g_sel_idx < 0 && !g_enemy_phase && g_state.status == STATUS_PLAYING) {
                uint8_t k;
                for (k = 0; k < MAX_UNITS; k++) {
                    Unit *eu = &g_state.units[k];
                    uint8_t d;
                    if (eu->type == U_NONE || eu->team != TEAM_ENEMY) continue;
                    d = (uint8_t)((eu->x > gx ? eu->x - gx : gx - eu->x) +
                                  (eu->y > gy ? eu->y - gy : gy - eu->y));
                    if (d == 1) { base_ch = TILE_FLOOR_AK; break; }
                }
            }

            if (ui >= 0) {
                Unit *u = &g_state.units[ui];
                uint8_t bt = 0;
                if (u->type == U_SUMMONER) bt = TILE_NORA;
                else if (u->type == U_GUARDIAN) bt = TILE_GUARDIAN;
                else if (u->type == U_WOLF) bt = TILE_WOLF;
                else if (u->type == U_FENRIR) bt = TILE_FENRIR;
                else if (u->type == U_GRIFFON) bt = TILE_GRIFFON;
                else if (u->type == U_PEGASUS) bt = TILE_PEGASUS;
                else if (u->type == U_BASILISK) bt = TILE_BASILISK;
                else if (u->type == U_HYDRA) bt = TILE_HYDRA;
                else if (u->type == U_IMP) bt = TILE_IMP;
                else if (u->type == U_GHOST) bt = TILE_GHOST;
                else if (u->type == U_GARGOYLE) bt = TILE_GARGOYLE;

                if (bt != 0) {
                    for (dy = 0; dy < 3; dy++) {
                        for (dx = 0; dx < 3; dx++) {
                            vdp_put_char(tx + dx, ty + dy, (uint8_t)(bt + dy * 3 + dx));
                        }
                    }
                    if (u->team == TEAM_ALLY && u->acted) {
                        vdp_put_char(tx + 2, ty + 2, TILE_ACTED);
                    }
                    continue;
                }
            }

            for (dy = 0; dy < 3; dy++) {
                for (dx = 0; dx < 3; dx++) {
                    uint8_t ch;
                    if (base_ch == TILE_FLOOR) {
                        ch = (uint8_t)(TILE_FLOOR_BASE + dy * 3 + dx);
                    } else if (base_ch == TILE_PIT) {
                        ch = (uint8_t)(TILE_PIT_BASE + dy * 3 + dx);
                    } else if (base_ch == TILE_WALL) {
                        uint8_t w = 0;
                        if (m == '#' && dx == 1) w = 1;
                        else if (m == '-' && dy == 1) w = 1;
                        else if (m == 'L' && ((dx == 1 && dy <= 1) || (dy == 1 && dx >= 1))) w = 1;
                        else if (m == 'J' && ((dx == 1 && dy <= 1) || (dy == 1 && dx <= 1))) w = 1;
                        else if (m == 'r' && ((dx == 1 && dy >= 1) || (dy == 1 && dx >= 1))) w = 1;
                        else if (m == '7' && ((dx == 1 && dy >= 1) || (dy == 1 && dx <= 1))) w = 1;
                        ch = w ? TILE_WALL : (uint8_t)(TILE_FLOOR_BASE + dy * 3 + dx);
                    } else {
                        ch = base_ch;
                    }
                    vdp_put_char(tx + dx, ty + dy, ch);
                }
            }

            if (oi >= 0) {
                for (dy = 0; dy < 3; dy++) {
                    for (dx = 0; dx < 3; dx++) {
                        vdp_put_char(tx + dx, ty + dy, (uint8_t)(TILE_ORB_BASE + dy * 3 + dx));
                    }
                }
            }
        }
    }

    /* Sprites: Cursor (always Sprite 0!) + NORA Layer B + Guardian Layer B = max 3 sprites/line */
    vdp_set_sprite_attr(
        spr_idx++,
        (int16_t)(BOARD_TX + g_cur_x * 3) * 8 + 4,
        (int16_t)(BOARD_TY + g_cur_y * 3) * 8 + 4,
        SPAT_CURSOR,
        COL_WHITE
    );

    for (i = 0; i < MAX_UNITS; i++) {
        Unit *u = &g_state.units[i];
        int16_t sx, sy;
        if (u->type == U_NONE) continue;
        sx = (int16_t)(BOARD_TX + u->x * 3) * 8 + 4;
        sy = (int16_t)(BOARD_TY + u->y * 3) * 8 + 4;
        if (u->type == U_SUMMONER) {
            uint8_t walk = (g_sel_idx == (int8_t)i && ((g_tick >> 3) & 1));
            vdp_set_sprite_attr(spr_idx++, sx, sy, walk ? SPAT_NORA_M_B : SPAT_NORA_B, COL_DYELLOW);
        }
    }
    vdp_hide_sprites_from(spr_idx);

    /* Full-width Bottom Text Information Area (Col 1..30, Row 17..23 = 7 lines) */
    {
        uint8_t r;
        for (r = 17; r <= 23; r++) {
            vdp_print(0, r, "                                ");
        }
    }

    {
        static const char * const UNAMES[12] = {
            "NONE    ", "NOVA    ", "WOLF    ", "HAWK    ", "LIZARD  ",
            "FENRIR  ", "PHOENIX ", "DRAGON  ", "GOBLIN  ", "REAPER  ",
            "GHOST   ", "GARGOYLE"
        };
        static const char * const UDESCS[12] = {
            "",
            "NON-COMBAT / SWAP ALLY OR ORB",
            "MOVE:3 / SWIFT STRIKE",
            "MOVE:3 / FLIES OVER WATER",
            "MOVE:2 / BREATH RANGE 2",
            "MOVE:4 / LEAPS OVER OBSTACLES",
            "MOVE:3 / FLY + OVER WALLS",
            "MOVE:2 / PIERCE BREATH 3",
            "ENEMY / ADVANCES TO NEAREST",
            "BOSS / HOLDS & GUARDS FRONT",
            "ENEMY / PHASES WALLS & PITS",
            "ENEMY / SHIELDS THE REAPER"
        };
        int8_t inspect_idx = (g_sel_idx >= 0) ? g_sel_idx : find_unit_at(g_cur_x, g_cur_y);
        if (inspect_idx >= 0) {
            Unit *su = &g_state.units[inspect_idx];
            vdp_print(1, 17, UNAMES[su->type]);
            if (su->team == TEAM_ENEMY) {
                vdp_print(10, 17, (su->type == U_GUARDIAN) ? "[BOSS]   " : "[ENEMY]  ");
            } else {
                vdp_print(10, 17, su->evolved ? "[EVOLVED]" : "[NORMAL] ");
                if (g_sel_idx >= 0 && g_mode_swap) vdp_print(21, 17, "[SWAP]");
                else if (su->acted) vdp_print(21, 17, "[DONE]");
            }
            vdp_print(1, 18, UDESCS[su->type]);
        } else if (find_orb_at(g_cur_x, g_cur_y) >= 0) {
            vdp_print(1, 17, "ORB      [POWER-UP]");
            vdp_print(1, 18, "EVOLVES BEAST + ACT AGAIN");
        } else if (g_state.map[g_cur_y][g_cur_x] == 'O') {
            vdp_print(1, 17, "PIT      [TERRAIN]");
            vdp_print(1, 18, "FLYING UNITS ONLY");
        } else if (is_wall(g_state.map[g_cur_y][g_cur_x])) {
            vdp_print(1, 17, "WALL     [TERRAIN]");
            vdp_print(1, 18, "BLOCKS GROUND & BREATH");
        } else {
            vdp_print(1, 17, "FLOOR    [OPEN]");
            vdp_print(1, 18, "WIN: DEFEAT ENEMY REAPER");
        }
    }

    if (g_msg1 != g_tw_prev1 || g_msg2 != g_tw_prev2 || g_msg3 != g_tw_prev3) {
        g_tw_prev1 = g_msg1;
        g_tw_prev2 = g_msg2;
        g_tw_prev3 = g_msg3;
        g_tw_line = 0;
        g_tw_pos = 0;
    } else if (g_tw_line == 0) {
        uint8_t k;
        for (k = 0; k < g_tw_pos && g_msg1[k]; k++) vdp_put_char((uint8_t)(1 + k), 20, (uint8_t)g_msg1[k]);
    } else if (g_tw_line == 1) {
        uint8_t k;
        vdp_print(1, 20, g_msg1);
        for (k = 0; k < g_tw_pos && g_msg2[k]; k++) vdp_put_char((uint8_t)(1 + k), 21, (uint8_t)g_msg2[k]);
    } else if (g_tw_line == 2) {
        uint8_t k;
        vdp_print(1, 20, g_msg1);
        vdp_print(1, 21, g_msg2);
        for (k = 0; k < g_tw_pos && g_msg3[k]; k++) vdp_put_char((uint8_t)(1 + k), 22, (uint8_t)g_msg3[k]);
    } else {
        vdp_print(1, 20, g_msg1);
        vdp_print(1, 21, g_msg2);
        vdp_print(1, 22, g_msg3);
    }

    /* Popup Command Menu near cursor when ESC is pressed */
    if (g_menu_open) {
        static const char * const CMD_LABELS[5] = {
            "SWAP   ", "WAIT   ", "END TRN", "CANCEL ", "RESET  "
        };
        uint8_t mx = (g_cur_x >= 5) ? (uint8_t)(BOARD_TX + g_cur_x * 3 - 9) : (uint8_t)(BOARD_TX + g_cur_x * 3 + 3);
        uint8_t my = (g_cur_y >= 3) ? (uint8_t)(BOARD_TY + g_cur_y * 3 - (g_menu_count + 1)) : (uint8_t)(BOARD_TY + g_cur_y * 3);
        uint8_t k, r;
        if (my < 2) my = 2;
        if (my + g_menu_count + 2 > 18) my = (uint8_t)(18 - (g_menu_count + 2));

        /* Clear interior & draw white box */
        for (r = 0; r < g_menu_count + 2; r++) {
            vdp_print(mx, my + r, "          ");
        }
        vdp_draw_box(mx, my, 10, (uint8_t)(g_menu_count + 2));
        for (k = 0; k < g_menu_count; k++) {
            vdp_put_char(mx + 1, my + 1 + k, (k == g_menu_idx) ? '>' : ' ');
            vdp_print(mx + 2, my + 1 + k, CMD_LABELS[g_menu_cmds[k]]);
        }
    }
}

static void open_context_menu(void) {
    g_menu_count = 0;
    if (g_sel_idx >= 0) {
        Unit *sel = &g_state.units[g_sel_idx];
        if (sel->type == U_SUMMONER && !sel->swapped) {
            g_menu_cmds[g_menu_count++] = CMD_SWAP;
        }
        g_menu_cmds[g_menu_count++] = CMD_WAIT;
        g_menu_cmds[g_menu_count++] = CMD_CANCEL;
    }
    g_menu_cmds[g_menu_count++] = CMD_ENDTURN;
    g_menu_cmds[g_menu_count++] = CMD_RESET;
    g_menu_idx = 0;
    g_menu_open = 1;
}

static void exec_menu_cmd(void) {
    uint8_t cmd = g_menu_cmds[g_menu_idx];
    g_menu_open = 0;
    if (cmd == CMD_SWAP && g_sel_idx >= 0) {
        g_mode_swap = !g_mode_swap;
        g_msg1 = g_mode_swap ? "PICK ADJACENT ALLY" : "MOVE OR ATTACK.";
        g_msg2 = g_mode_swap ? "OR ORB TO SWAP." : "OR ESC:MENU.";
    } else if (cmd == CMD_WAIT && g_sel_idx >= 0) {
        g_state.units[g_sel_idx].acted = 1;
        g_sel_idx = -1;
        clear_highlights();
        g_msg1 = "UNIT WAITED.";
        g_msg2 = "CHOOSE NEXT UNIT.";
    } else if (cmd == CMD_CANCEL) {
        g_sel_idx = -1;
        g_mode_swap = 0;
        clear_highlights();
        g_msg1 = "SELECTION CANCELED.";
        g_msg2 = "SELECT AN ALLY UNIT";
    } else if (cmd == CMD_ENDTURN) {
        g_sel_idx = -1;
        g_mode_swap = 0;
        clear_highlights();
        begin_enemy_phase();
    } else if (cmd == CMD_RESET) {
        load_stage(g_stage_idx);
    }
}

static void handle_confirm(void) {
    int8_t clicked;
    if (g_state.status != STATUS_PLAYING) {
        load_stage((uint8_t)((g_stage_idx + 1) % NUM_STAGES));
        return;
    }

    if (g_sel_idx >= 0) {
        Unit *sel = &g_state.units[g_sel_idx];
        if (g_mode_swap && g_swap[g_cur_y][g_cur_x]) {
            int8_t tu = find_unit_at(g_cur_x, g_cur_y);
            int8_t to = find_orb_at(g_cur_x, g_cur_y);
            if (tu >= 0) {
                uint8_t ox = sel->x, oy = sel->y;
                sel->x = g_state.units[tu].x; sel->y = g_state.units[tu].y;
                g_state.units[tu].x = ox; g_state.units[tu].y = oy;
            } else if (to >= 0) {
                uint8_t ox = sel->x, oy = sel->y;
                sel->x = g_state.orb_x[to]; sel->y = g_state.orb_y[to];
                g_state.orb_x[to] = ox; g_state.orb_y[to] = oy;
            }
            sel->swapped = 1;
            g_mode_swap = 0;
            psg_play_sfx(SFX_SWAP);
            g_msg1 = "SWAPPED POSITIONS!";
            g_msg2 = "MOVE OR WAIT.";
            compute_actions(g_sel_idx);
            return;
        }

        if (g_atk[g_cur_y][g_cur_x]) {
            int8_t ti = find_unit_at(g_cur_x, g_cur_y);
            if (ti >= 0) {
                Unit *tgt = &g_state.units[ti];
                uint8_t is_frontal = (g_cur_x < sel->x && tgt->dir < 0) || (sel->x < g_cur_x && tgt->dir < 0);
                if ((tgt->type == U_GUARDIAN || tgt->type == U_GARGOYLE) && !sel->evolved && is_frontal) {
                    /* Guardian blocks unevolved frontal attack */
                    psg_play_sfx(SFX_GUARD);
                    g_combat_pause = 20;
                    g_msg1 = "BLOCKED BY GUARDIAN!";
                    g_msg2 = "EVOLVE OR FLANK IT.";
                } else {
                    tgt->type = U_NONE;
                    psg_play_sfx(SFX_HIT);
                    g_combat_pause = 24;
                    g_msg1 = "ENEMY DEFEATED!";
                    g_msg2 = "CHOOSE NEXT UNIT.";
                    if (sel->type != U_BASILISK && sel->type != U_HYDRA && g_state.map[g_cur_y][g_cur_x] != 'O') {
                        sel->x = g_cur_x;
                        sel->y = g_cur_y;
                    }
                }
            }
            sel->acted = 1;
            check_orb_evolve(sel);
            if (!sel->acted) {
                psg_play_sfx(SFX_EVOLVE);
                g_msg1 = "ORB EVOLVED!";
                g_msg2 = "EXTRA ACTION READY!";
            }
            check_victory_defeat();
            if (g_state.status == STATUS_VICTORY) {
                psg_set_bgm(BGM_NONE);
                psg_play_sfx(SFX_CLEAR);
                g_msg1 = (g_state.turn <= STAGES[g_stage_idx].max_turns)
                    ? "PAR CLEAR! WELL DONE!"
                    : "STAGE CLEAR! (OVER PAR)";
                g_msg2 = "PRESS SPACE FOR NEXT";
            }
            if (sel->acted) { g_sel_idx = -1; clear_highlights(); }
            else compute_actions(g_sel_idx);
            return;
        }

        if (g_reach[g_cur_y][g_cur_x]) {
            sel->x = g_cur_x;
            sel->y = g_cur_y;
            sel->acted = 1;
            psg_play_sfx(SFX_MOVE);
            g_msg1 = "UNIT MOVED.";
            g_msg2 = "CHOOSE NEXT UNIT.";
            check_orb_evolve(sel);
            if (!sel->acted) {
                psg_play_sfx(SFX_EVOLVE);
                g_msg1 = "ORB EVOLVED!";
                g_msg2 = "EXTRA ACTION READY!";
            }
            check_victory_defeat();
            if (sel->acted) { g_sel_idx = -1; clear_highlights(); }
            else compute_actions(g_sel_idx);
            return;
        }
    }

    clicked = find_unit_at(g_cur_x, g_cur_y);
    if (clicked >= 0 && g_state.units[clicked].team == TEAM_ALLY && !g_state.units[clicked].acted) {
        g_sel_idx = clicked;
        g_mode_swap = 0;
        psg_play_sfx(SFX_SELECT);
        g_msg1 = "PICK CYAN/RED TILE";
        g_msg2 = (g_state.units[clicked].type == U_SUMMONER) ? "OR S:SWAP / W:WAIT." : "TO MOVE OR ATTACK.";
        compute_actions(g_sel_idx);
    } else {
        g_sel_idx = -1;
        g_mode_swap = 0;
        g_msg1 = "SELECT AN ALLY UNIT";
        g_msg2 = "TO MOVE OR ATTACK.";
        clear_highlights();
    }
}

static void step_typewriter(void) {
    if (g_msg1 != g_tw_prev1 || g_msg2 != g_tw_prev2 || g_msg3 != g_tw_prev3) {
        g_tw_prev1 = g_msg1;
        g_tw_prev2 = g_msg2;
        g_tw_prev3 = g_msg3;
        g_tw_line = 0;
        g_tw_pos = 0;
        vdp_print(1, 20, "                              ");
        vdp_print(1, 21, "                              ");
        vdp_print(1, 22, "                              ");
    }
    if (g_tw_line == 0) {
        char ch = g_msg1[g_tw_pos];
        if (ch == 0) {
            vdp_put_char((uint8_t)(1 + g_tw_pos), 20, ' ');
            g_tw_line = 1;
            g_tw_pos = 0;
        } else {
            vdp_put_char((uint8_t)(1 + g_tw_pos), 20, (uint8_t)ch);
            g_tw_pos++;
            if (g_msg1[g_tw_pos] != 0) vdp_put_char((uint8_t)(1 + g_tw_pos), 20, '_');
        }
    } else if (g_tw_line == 1) {
        char ch = g_msg2[g_tw_pos];
        if (ch == 0) {
            vdp_put_char((uint8_t)(1 + g_tw_pos), 21, ' ');
            g_tw_line = 2;
            g_tw_pos = 0;
        } else {
            vdp_put_char((uint8_t)(1 + g_tw_pos), 21, (uint8_t)ch);
            g_tw_pos++;
            if (g_msg2[g_tw_pos] != 0) vdp_put_char((uint8_t)(1 + g_tw_pos), 21, '_');
        }
    } else if (g_tw_line == 2) {
        char ch = g_msg3[g_tw_pos];
        if (ch == 0) {
            vdp_put_char((uint8_t)(1 + g_tw_pos), 22, ' ');
            g_tw_line = 3;
        } else {
            vdp_put_char((uint8_t)(1 + g_tw_pos), 22, (uint8_t)ch);
            g_tw_pos++;
            if (g_msg3[g_tw_pos] != 0) vdp_put_char((uint8_t)(1 + g_tw_pos), 22, '_');
        }
    }
}

static void render_anim_only(void) {
    uint8_t i, spr_idx = 1; /* skip cursor at 0 */
    for (i = 0; i < MAX_UNITS; i++) {
        Unit *u = &g_state.units[i];
        if (u->type == U_SUMMONER) {
            int16_t sx = (int16_t)(BOARD_TX + u->x * 3) * 8 + 4;
            int16_t sy = (int16_t)(BOARD_TY + u->y * 3) * 8 + 4;
            uint8_t walk = (g_sel_idx == (int8_t)i && ((g_tick >> 3) & 1));
            vdp_set_sprite_attr(spr_idx++, sx, sy, walk ? SPAT_NORA_M_B : SPAT_NORA_B, COL_DYELLOW);
        }
    }
}

static void render_title_options(void) {
    char buf[4];
    buf[0] = (char)('0' + ((g_title_stage + 1) / 10));
    buf[1] = (char)('0' + ((g_title_stage + 1) % 10));
    buf[2] = 0;
    vdp_put_char(8, 17, (g_title_row == 0) ? '>' : ' ');
    vdp_print(18, 17, buf);
    vdp_put_char(8, 18, (g_title_row == 1) ? '>' : ' ');
    vdp_print(17, 18, g_hard_mode ? "HARD" : "EASY");
}

static void draw_title_screen(void) {
    uint8_t x, y, i;
    psg_set_bgm(BGM_NONE);
    for (y = 0; y < 24; y++) {
        for (x = 0; x < 32; x++) {
            vdp_put_char(x, y, ' ');
        }
    }

    /* Bank 0 (rows 0..7): Custom golden-serif logo on pure black */
    for (i = 0; i < TITLE_TILE_COUNT; i++) {
        uint16_t off = (uint16_t)TITLE_TILE_IDS[i] * 8;
        vdp_write((uint16_t)(VRAM_PGT + off), &TITLE_PATS[(uint16_t)i * 8], 8);
        vdp_write((uint16_t)(VRAM_PCT + off), &TITLE_COLS[(uint16_t)i * 8], 8);
    }
    vdp_write(VRAM_PNT, TITLE_MAP, 32 * 8);

    vdp_print(6, 14, "PUSH SPACE TO START");
    vdp_print(8, 17, " STAGE: < 01 >");
    vdp_print(8, 18, " MODE : <EASY>");
    render_title_options();
    vdp_print(1, 21, "(C) 2022,2026 MSX-MAGAZINE.COM");
    vdp_print(2, 22, "TAK.H / ALL RIGHTS RESERVED.");

    vdp_hide_sprites_from(0);
}

void main(void) {
    uint8_t prev_stick = 0, prev_trig = 0;
    uint8_t prev_k4 = 0xFF, prev_k5 = 0xFF, prev_k3 = 0xFF, prev_k0 = 0xFF, prev_k7 = 0xFF;

    vdp_init_screen2();
    psg_init();
    init_gfx_assets();
    g_on_title = 1;
    draw_title_screen();

    while (1) {
        uint8_t st, tr, k0, k3, k4, k5, k7, esc_pressed, dirty = 0;
        vdp_wait_vblank();
        psg_update();
        g_tick++;

        if (g_on_title) {
            if ((g_tick & 15) == 0) {
                vdp_print(6, 14, ((g_tick & 32) == 0) ? "PUSH SPACE TO START" : "                   ");
            }
            st = input_read_stick();
            tr = input_read_trig();
            k7 = input_read_key_row(7);
            if (st != 0 && st != prev_stick) {
                if (st == 1 || st == 5) {
                    g_title_row = (uint8_t)(1 - g_title_row);
                    render_title_options();
                    psg_play_sfx(SFX_CURSOR);
                } else if (st == 7 || st == 3) {
                    if (g_title_row == 0) {
                        if (st == 7) {
                            g_title_stage = (g_title_stage > 0) ? (uint8_t)(g_title_stage - 1) : (uint8_t)(NUM_STAGES - 1);
                        } else {
                            g_title_stage = (uint8_t)((g_title_stage + 1) % NUM_STAGES);
                        }
                    } else {
                        g_hard_mode = (uint8_t)(1 - g_hard_mode);
                    }
                    render_title_options();
                    psg_play_sfx(SFX_CURSOR);
                }
            }
            if ((tr && !prev_trig) || (((k7 & 0x80) == 0) && ((prev_k7 & 0x80) != 0))) {
                psg_play_sfx(SFX_SELECT);
                g_on_title = 0;
                vdp_init_screen2();
                init_gfx_assets();
                draw_temple_backdrop();
                load_stage(g_title_stage);
                render_board_and_hud();
            }
            prev_stick = st;
            prev_trig = tr;
            prev_k7 = k7;
            continue;
        }

        if ((g_tick & 1) == 0 && !g_menu_open) step_typewriter();
        if ((g_tick & 7) == 0 && !g_menu_open && g_banner_timer == 0) render_anim_only();

        if (g_combat_pause > 0) {
            g_combat_pause--;
            continue;
        }
        if (g_banner_timer > 0) {
            if (!g_banner_drawn) {
                uint8_t bx, by;
                for (by = 8; by <= 10; by++) {
                    for (bx = 5; bx < 27; bx++) {
                        vdp_put_char(bx, by, ' ');
                    }
                }
                vdp_draw_box(5, 8, 22, 3);
                vdp_print(6, 9, g_banner_title);
                g_banner_drawn = 1;
            }
            g_banner_timer--;
            if (g_banner_timer == 0) {
                psg_set_bgm(g_banner_bgm);
                render_board_and_hud();
            }
            continue;
        }
        if (g_enemy_phase) {
            if (step_enemy_phase()) render_board_and_hud();
            continue;
        }

        st = input_read_stick();
        tr = input_read_trig();
        k0 = input_read_key_row(0);
        k3 = input_read_key_row(3);
        k4 = input_read_key_row(4);
        k5 = input_read_key_row(5);
        k7 = input_read_key_row(7); /* Row 7 bit 2 = ESC */

        esc_pressed = ((k7 & 0x04) == 0) && ((prev_k7 & 0x04) != 0);

        if (esc_pressed) {
            if (g_menu_open) g_menu_open = 0;
            else open_context_menu();
            psg_play_sfx(SFX_SELECT);
            dirty = 1;
        } else if (g_menu_open) {
            if (st != 0 && st != prev_stick) {
                if (st == 1) {
                    g_menu_idx = (g_menu_idx == 0) ? (uint8_t)(g_menu_count - 1) : (uint8_t)(g_menu_idx - 1);
                    psg_play_sfx(SFX_CURSOR);
                    dirty = 1;
                } else if (st == 5) {
                    g_menu_idx = (uint8_t)((g_menu_idx + 1) % g_menu_count);
                    psg_play_sfx(SFX_CURSOR);
                    dirty = 1;
                }
            }
            if (tr != 0 && prev_trig == 0) {
                exec_menu_cmd();
                dirty = 1;
            }
        } else {
            if (st != 0 && st != prev_stick) {
                if (st == 1 && g_cur_y > 0) { g_cur_y--; psg_play_sfx(SFX_CURSOR); dirty = 1; }
                else if (st == 5 && g_cur_y < GRID_H - 1) { g_cur_y++; psg_play_sfx(SFX_CURSOR); dirty = 1; }
                else if (st == 7 && g_cur_x > 0) { g_cur_x--; psg_play_sfx(SFX_CURSOR); dirty = 1; }
                else if (st == 3 && g_cur_x < GRID_W - 1) { g_cur_x++; psg_play_sfx(SFX_CURSOR); dirty = 1; }
            }
            if (((k4 & 0x04) == 0) && ((prev_k4 & 0x04) != 0)) { /* M: Mute BGM */
                psg_toggle_bgm();
            }
            if (tr != 0 && prev_trig == 0) {
                handle_confirm();
                dirty = 1;
            }
            if (((k5 & 0x01) == 0) && ((prev_k5 & 0x01) != 0) && g_sel_idx >= 0) {
                if (g_state.units[g_sel_idx].type == U_SUMMONER && !g_state.units[g_sel_idx].swapped) {
                    g_mode_swap = !g_mode_swap;
                    dirty = 1;
                }
            }
            if (((k5 & 0x10) == 0) && ((prev_k5 & 0x10) != 0) && g_sel_idx >= 0) { /* W: Wait */
                g_state.units[g_sel_idx].acted = 1;
                g_sel_idx = -1;
                clear_highlights();
                dirty = 1;
            }
            if (((k3 & 0x02) == 0) && ((prev_k3 & 0x02) != 0)) { /* E: End Turn */
                g_sel_idx = -1;
                clear_highlights();
                begin_enemy_phase();
                dirty = 1;
            }
            if (((k4 & 0x80) == 0) && ((prev_k4 & 0x80) != 0)) { /* R: Reset */
                load_stage(g_stage_idx);
                dirty = 1;
            }
            if (((k7 & 0x01) == 0) && ((prev_k7 & 0x01) != 0)) { /* F4: Stage Select (Next Stage) */
                psg_play_sfx(SFX_SELECT);
                load_stage((uint8_t)((g_stage_idx + 1) % NUM_STAGES));
                dirty = 1;
            }
            if (((k7 & 0x02) == 0) && ((prev_k7 & 0x02) != 0)) { /* F5: Evolve all allies cheat */
                uint8_t ui;
                for (ui = 0; ui < MAX_UNITS; ui++) {
                    Unit *eu = &g_state.units[ui];
                    if (eu->type == U_WOLF) { eu->type = U_FENRIR; eu->evolved = 1; }
                    else if (eu->type == U_GRIFFON) { eu->type = U_PEGASUS; eu->evolved = 1; }
                    else if (eu->type == U_BASILISK) { eu->type = U_HYDRA; eu->evolved = 1; }
                }
                g_msg1 = "CHEAT: ALL EVOLVED!";
                g_msg2 = "F5 TEST MODE";
                if (g_sel_idx >= 0) compute_actions(g_sel_idx);
                dirty = 1;
            }
        }

        if (dirty) render_board_and_hud();

        prev_stick = st;
        prev_trig = tr;
        prev_k0 = k0;
        prev_k3 = k3;
        prev_k4 = k4;
        prev_k5 = k5;
        prev_k7 = k7;
    }
}
