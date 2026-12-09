/**
 * graphics.c - Tile Patterns, Colors, Font, and Sprite Definitions
 * ADVENTURES OF NOVA: STEAM HOUND (MSX1 SCREEN 2)
 * - Player Sprites: Comical Chibi NOVA (Normal / Green) & NORA (Hard / Red)
 * - Enemy Sprites: Preserved verbatim from original STEAM HOUND
 */

#include "graphics.h"
#include "graphics_data.h"
#include "nova_sprites_gen.inc"
#include "../vdp.h"

/* =========================================================================
 * 16x16 Sprites (32 bytes each: TL 8B, BL 8B, TR 8B, BR 8B)
 * ========================================================================= */
static const uint8_t sprite_patterns[] = {
    /* Slots 0..31 (0..124): NOVA / NORA Body (Idle/Run/Jump/Brake R & L) */
    NOVA_BODY_SPRITES

    /* ========================================================
     * ENEMIES (Preserved verbatim!)
     * ======================================================== */
    /* Slot 32 (128): ENEMY 1 - Mono-Wheel Clockwork Rat (Left Frame 1) */
    0x01, 0x03, 0x07, 0x0F, 0x19, 0x3D, 0x7F, 0x3F,
    0x1F, 0x0F, 0x03, 0x07, 0x06, 0x06, 0x03, 0x00,
    0x80, 0xCC, 0xE8, 0xE8, 0xEE, 0xEE, 0xFE, 0xFE,
    0xFE, 0xFC, 0xF0, 0xF8, 0xD8, 0x18, 0xF0, 0x00,

    /* Slot 33 (132): ENEMY 1 - Mono-Wheel Clockwork Rat (Left Frame 2) */
    0x01, 0x03, 0x07, 0x0F, 0x19, 0x3D, 0x7F, 0x3F,
    0x1F, 0x0F, 0x03, 0x07, 0x05, 0x07, 0x03, 0x00,
    0x86, 0xC8, 0xE8, 0xE0, 0xEE, 0xEE, 0xFE, 0xFE,
    0xFE, 0xFC, 0xF0, 0x38, 0xE8, 0x38, 0xF0, 0x00,

    /* Slot 34 (136): ENEMY 1 - Mono-Wheel Clockwork Rat (Right Frame 1) */
    0x01, 0x33, 0x17, 0x17, 0x77, 0x77, 0x7F, 0x7F,
    0x7F, 0x3F, 0x0F, 0x1F, 0x1B, 0x18, 0x0F, 0x00,
    0x80, 0xC0, 0xE0, 0xF0, 0x98, 0xBC, 0xFE, 0xFC,
    0xF8, 0xF0, 0xC0, 0xE0, 0x60, 0x60, 0xC0, 0x00,

    /* Slot 35 (140): ENEMY 1 - Mono-Wheel Clockwork Rat (Right Frame 2) */
    0x61, 0x13, 0x17, 0x07, 0x77, 0x77, 0x7F, 0x7F,
    0x7F, 0x3F, 0x0F, 0x1C, 0x17, 0x1C, 0x0F, 0x00,
    0x80, 0xC0, 0xE0, 0xF0, 0x98, 0xBC, 0xFE, 0xFC,
    0xF8, 0xF0, 0xC0, 0xE0, 0xA0, 0xE0, 0xC0, 0x00,

    /* Slot 36 (144): ENEMY 2 - Pipe Mechanical Spider */
    0x40, 0x27, 0x1F, 0x39, 0x59, 0x5F, 0x1F, 0x3F,
    0x3F, 0x1F, 0x5F, 0x48, 0x28, 0x20, 0x40, 0x00,
    0x02, 0xE4, 0xF8, 0x9C, 0x9A, 0xFA, 0xF8, 0xFC,
    0xFC, 0xF8, 0xFA, 0x12, 0x14, 0x04, 0x02, 0x00,

    /* Slot 37 (148): NOVA/NORA White Accent Overlay (Idle Right) */
    NOVA_ACC_IDLE_R_DATA

    /* Slot 38 (152): NOVA/NORA White Accent Overlay (Idle Left) */
    NOVA_ACC_IDLE_L_DATA

    /* Slot 39 (156): ENEMY 3 - Helicopter Floating Drone (Frame 0: Wide Rotor) */
    0x3F, 0x03, 0x01, 0x07, 0x0D, 0x19, 0x1B, 0x19,
    0x1B, 0x0D, 0x07, 0x03, 0x06, 0x04, 0x00, 0x00,
    0xFC, 0xC0, 0x80, 0xE0, 0xB0, 0x98, 0xD8, 0x98,
    0xD8, 0xB0, 0xE0, 0xC0, 0x60, 0x20, 0x00, 0x00,

    /* Slot 40 (160): ENEMY 3 - Helicopter Floating Drone (Frame 1: Narrow Rotor) */
    0x03, 0x0F, 0x01, 0x07, 0x0D, 0x19, 0x1B, 0x19,
    0x1B, 0x0D, 0x07, 0x03, 0x06, 0x04, 0x00, 0x00,
    0xC0, 0xF0, 0x80, 0xE0, 0xB0, 0x98, 0xD8, 0x98,
    0xD8, 0xB0, 0xE0, 0xC0, 0x60, 0x20, 0x00, 0x00,

    /* Slots 41..56 (164..224): Extra NOVA/NORA White Accent Overlays */
    NOVA_EXTRA_ACCENT_SPRITES
};

void graphics_load_sprites(void)
{
    /* Load all 57 16x16 Sprite Patterns into VRAM (57 * 32 = 1824 bytes <= 2048B) */
    vdp_write_data(VRAM_SPRITE_PAT_TABLE, sprite_patterns, sizeof(sprite_patterns));
}

void graphics_load_all(void)
{
    /* Load Patterns and Colors into all 3 VRAM Banks of SCREEN 2 */
    for (uint8_t bank = 0; bank < 3; ++bank) {
        uint16_t pat_dest = VRAM_PATTERN_TABLE + ((uint16_t)bank * 0x0800);
        uint16_t col_dest = VRAM_COLOR_TABLE + ((uint16_t)bank * 0x0800);

        vdp_write_data(pat_dest, g_pat_table, 2048);
        vdp_write_data(col_dest, g_col_table, 2048);
    }

    graphics_load_sprites();
}

static void load_title_glyph(uint8_t code, const uint8_t *pat, uint8_t color)
{
    uint8_t col_buf[8];
    uint16_t pat_dst = VRAM_PATTERN_TABLE + 0x1000 + ((uint16_t)code * 8);
    uint16_t col_dst = VRAM_COLOR_TABLE   + 0x1000 + ((uint16_t)code * 8);
    vdp_write_data(pat_dst, pat, 8);
    for (uint8_t r = 0; r < 8; ++r) col_buf[r] = color;
    vdp_write_data(col_dst, col_buf, 8);
}

static uint8_t font_idx(char ch)
{
    if (ch >= 'A' && ch <= 'Z') return (uint8_t)(0x41 + (ch - 'A'));
    if (ch == ':') return 0x5B;
    return 0x00;
}

void title_draw_mode(bool hard_mode)
{
    /* Load NOVA:NORMAL (0xC0..0xC7) and NORA:HARD (0xD0..0xD6) + cursor (0xCE) in Bank 2 */
    static const char nova_chars[8] = { 'N', 'O', 'V', 'A', ':', 'R', 'M', 'L' };
    static const char nora_chars[7] = { 'N', 'O', 'R', 'A', ':', 'H', 'D' };
    static const uint8_t arrow[8] = { 0x00, 0x30, 0x3C, 0x3F, 0x3C, 0x30, 0x00, 0x00 };

    uint8_t nova_col = (!hard_mode) ? 0x31 : 0xE1; /* Light Green / Gray */
    uint8_t nora_col = (hard_mode)  ? 0x91 : 0xE1; /* Light Red / Gray */

    for (uint8_t i = 0; i < 8; ++i) {
        load_title_glyph((uint8_t)(0xC0 + i), &g_pat_table[(uint16_t)font_idx(nova_chars[i]) * 8], nova_col);
    }
    for (uint8_t i = 0; i < 7; ++i) {
        load_title_glyph((uint8_t)(0xD0 + i), &g_pat_table[(uint16_t)font_idx(nora_chars[i]) * 8], nora_col);
    }
    load_title_glyph(0xCE, arrow, 0xF1); /* Bright White cursor */

    /* Row 16 (Bank 2, Y=128): "> NOVA : NORMAL" (centered at col 9) */
    uint8_t row_nova[15] = {
        (uint8_t)(!hard_mode ? 0xCE : 0x00), 0x00,
        0xC0, 0xC1, 0xC2, 0xC3, 0x00, 0xC4, 0x00,
        0xC0, 0xC1, 0xC5, 0xC6, 0xC3, 0xC7
    };
    /* Row 17 (Bank 2, Y=136): "> NORA : HARD  " (centered at col 9) */
    uint8_t row_nora[15] = {
        (uint8_t)(hard_mode ? 0xCE : 0x00), 0x00,
        0xD0, 0xD1, 0xD2, 0xD3, 0x00, 0xD4, 0x00,
        0xD5, 0xD3, 0xD2, 0xD6, 0x00, 0x00
    };

    vdp_write_data(VRAM_NAME_TABLE + (16 * 32) + 8, row_nova, 15);
    vdp_write_data(VRAM_NAME_TABLE + (17 * 32) + 8, row_nora, 15);
}
