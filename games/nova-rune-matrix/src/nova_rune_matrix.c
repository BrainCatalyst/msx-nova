/*
 * NOVA: RUNE MATRIX — MSX1 SDCC C Core Reference & Inline Z80 Architecture
 * Target Hardware: MSX1 Standard (Z80A @ 3.58MHz / 16KB RAM / 16KB VRAM / 32KB Plain ROM)
 * Display Mode   : SCREEN 1 (256x192, 32x24 tiles, 256-char common PGT, 32-byte Color Table)
 */

#include <stdint.h>
#include "stages_data.h"

/* Section 2.2: 12 Line Clear Constant Masks (5 Horizontal, 5 Vertical, 2 Diagonal) */
static const uint32_t LINES[12] = {
    /* Horizontal Rows 0..4 */
    0x000001FUL, 0x00003E0UL, 0x0007C00UL, 0x00F8000UL, 0x1F00000UL,
    /* Vertical Cols 0..4 */
    0x0108421UL, 0x0210842UL, 0x0421084UL, 0x0842108UL, 0x1084210UL,
    /* Diagonals 0..1 */
    0x1041041UL, 0x0111110UL
};

/* Section 2.1 & 2.4: Core 25-bit Board State */
uint32_t g_board        = 0;
uint32_t g_blocked_mask = 0;
uint32_t g_anchor_mask  = 0;
uint32_t g_clear_mask   = 0;
uint8_t  g_lines_cleared = 0;

/* Section 2.4: 1-Turn Placement, XOR Inversion, and Simultaneous Line Clear Flow */
void execute_turn_placement(uint32_t piece_mask) {
    /* 1. Apply XOR inversion */
    g_board ^= piece_mask;

    /* 2. Force-maintain always-lit anchor squares */
    g_board |= g_anchor_mask;

    /* 3. Simultaneous 12-line detection */
    g_clear_mask = 0;
    g_lines_cleared = 0;
    for (uint8_t i = 0; i < 12; i++) {
        if ((g_board & LINES[i]) == LINES[i]) {
            g_clear_mask |= LINES[i];
            g_lines_cleared++;
        }
    }

    /* 4. Line clear execution & anchor re-application (after flash effect) */
    if (g_lines_cleared > 0) {
        g_board &= ~g_clear_mask;
        g_board |= g_anchor_mask;
    }
}
