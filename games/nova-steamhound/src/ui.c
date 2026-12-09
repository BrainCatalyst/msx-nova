/**
 * ui.c - STEAM HOUND UI Minimal Top-Header Implementation
 * Target: MSX1 SCREEN 2
 * Layout:
 *   Top Header Left (Cols 1-11, Rows 0-2):
 *     Row 0: STAGE 01
 *     Row 1: SCORE 00000
 *     Row 2: REST  @ @ @ (Red Steam Hound Life Icons)
 *   Top Header Center-Right (Blocks 6-12, Rows 0-3):
 *     Large Boiler (X=6..7), Upper Steam Pipe & Green Valve (X=8..10), Large Steam Engine (X=11..12)
 *   Playfield Below:
 *     Full-width 16 blocks (256px) Stage Area!
 */

#include "ui.h"
#include "vdp.h"
#include "game.h"
#include "map.h"
#include "data/graphics.h"

void ui_print_text(uint8_t cx, uint8_t cy, const char *str)
{
    while (*str) {
        char ch = *str++;
        uint8_t tile;
        if (ch >= 'a' && ch <= 'z') ch -= 32;
        if (ch >= 'A' && ch <= 'Z') {
            tile = TILE_FONT_BASE + (ch - '@');
        } else if (ch >= '0' && ch <= '9') {
            tile = 0x60 + (ch - '0');
        } else if (ch == ':') {
            tile = 0x5B;
        } else if (ch == '/') {
            tile = 0x5C;
        } else if (ch == '-') {
            tile = 0x5D;
        } else if (ch == '!') {
            tile = 0x5E;
        } else if (ch == '.') {
            tile = TILE_MAP_DOT;
        } else if (ch == '*') {
            tile = TILE_MAP_TREASURE;
        } else if (ch == '>') {
            tile = TILE_MAP_CURSOR;
        } else if (ch == '@') {
            tile = TILE_LIFE_ICON;
        } else if (ch == '_') {
            tile = TILE_SLOT_DASH;
        } else if (ch == '#') {
            tile = TILE_BRICK_H;
        } else if (ch == '|') {
            tile = TILE_BRICK_V;
        } else if (ch == '[') {
            tile = TILE_BRICK_L;
        } else if (ch == ']') {
            tile = TILE_BRICK_R;
        } else {
            tile = TILE_EMPTY; /* Space */
        }
        vdp_put_char(cx++, cy, tile);
    }
}

void ui_print_num(uint8_t cx, uint8_t cy, uint16_t num, uint8_t digits)
{
    char buf[8];
    for (int8_t i = digits - 1; i >= 0; --i) {
        buf[i] = '0' + (num % 10);
        num /= 10;
    }
    buf[digits] = '\0';
    ui_print_text(cx, cy, buf);
}

static void ui_draw_lives(uint8_t lives)
{
    /* Clear and draw up to 7 Steam Hound Life Icons: REST  @ @ @ @ @ @ @ */
    for (uint8_t i = 0; i < 7; ++i) {
        uint8_t cx = 7 + i;
        vdp_put_char(cx, 1, (i < lives) ? TILE_LIFE_ICON : TILE_EMPTY);
    }
}

static void ui_sync_life_icon_color(void)
{
    uint8_t col_buf[8];
    uint8_t c = g_ctx.hard_mode ? 0x91 : 0x31; /* NORA: Light Red, NOVA: Light Green */
    for (uint8_t r = 0; r < 8; ++r) col_buf[r] = c;
    vdp_write_data(VRAM_COLOR_TABLE + ((uint16_t)TILE_LIFE_ICON * 8), col_buf, 8);
}

void ui_init_panel(void)
{
    /* Draw compact 2-row, 2-column Top Header (Rows 0-1 only, never overlaps playfield) */
    ui_sync_life_icon_color();
    ui_print_text(1,  0, "STAGE 01");
    ui_print_text(15, 0, "SCORE 00000");
    ui_print_text(1,  1, "REST  ");
    ui_draw_lives(g_ctx.lives);
    ui_print_text(15, 1, "TIME  045");
}

void ui_update_status(void)
{
    /* Stage Number (2 digits) + Character/Mode (NOVA=Normal / NORA=Hard) */
    ui_sync_life_icon_color();
    ui_print_num(7, 0, g_ctx.current_stage, 2);
    ui_print_text(10, 0, g_ctx.hard_mode ? "NORA" : "NOVA");

    /* Score (5 digits) */
    ui_print_num(21, 0, g_ctx.score, 5);

    /* Lives Icons */
    ui_draw_lives(g_ctx.lives);

    /* Time Left (3 digits, with HURRY! prefix once <= 10s) */
    if (g_ctx.hurry_up) {
        ui_print_text(15, 1, "HURRY!");
    } else {
        ui_print_text(15, 1, "TIME  ");
    }
    ui_print_num(21, 1, g_ctx.time_left, 3);
}

void ui_draw_debug_menu(uint8_t stage_sel, uint8_t sound_track)
{
    /* 26-char wide clean panel at cx=3, cy=9..16 (no brick/jewel icons) */
    ui_print_text(3,  9, "--------------------------");
    ui_print_text(3, 10, " DEBUG MODE  " __DATE__ "  ");
    ui_print_text(3, 11, " L/R  : STAGE 01-16  :    ");
    ui_print_text(3, 12, " M    : CHARA        :    ");
    ui_print_text(3, 13, " L    : ADD LIVES    :    ");
    ui_print_text(3, 14, " S    : SOUND TEST   :    ");
    ui_print_text(3, 15, " SPACE: GO / ESC: RESUME  ");
    ui_print_text(3, 16, "--------------------------");

    /* Live stage (2 digits), mode, lives, and sound track count */
    ui_print_num(26, 11, stage_sel, 2);
    ui_print_text(25, 12, g_ctx.hard_mode ? "NORA" : "NOVA");
    ui_print_num(27, 13, g_ctx.lives, 1);
    ui_print_num(27, 14, sound_track, 1);
}

void ui_erase_debug_menu(void)
{
    for (uint8_t cy = 9; cy <= 16; ++cy) {
        for (uint8_t cx = 3; cx <= 28; ++cx) {
            vdp_put_char(cx, cy, TILE_EMPTY);
        }
    }
    for (uint8_t y = 4; y <= 9; ++y) {
        for (uint8_t x = 1; x <= 14; ++x) {
            map_redraw_cell(x, y);
        }
    }
}
