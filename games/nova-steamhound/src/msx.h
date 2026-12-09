/**
 * msx.h - MSX1 Hardware Definitions, BIOS Calls & VDP Constants
 * Target: MSX1 (Z80 + TMS9918A)
 */

#ifndef MSX_H
#define MSX_H

#include <stdint.h>
#include <stdbool.h>

/* =========================================================================
 * VDP Ports (MSX Standard)
 * ========================================================================= */
#define VDP_DATA        0x98    /* VRAM Read/Write Data Port */
#define VDP_STATUS      0x99    /* VDP Status Register (Read) */
#define VDP_ADDR        0x99    /* VRAM Address / Register Set (Write) */

/* =========================================================================
 * VDP TMS9918A SCREEN 2 Memory Map (Default Configuration)
 * ========================================================================= */
#define VRAM_NAME_TABLE         0x1800
#define VRAM_PATTERN_TABLE      0x0000
#define VRAM_COLOR_TABLE        0x2000
#define VRAM_SPRITE_ATTR_TABLE  0x1B00
#define VRAM_SPRITE_PAT_TABLE   0x3800

/* TMS9918A Colors */
#define COLOR_TRANSPARENT   0x00
#define COLOR_BLACK         0x01
#define COLOR_MEDIUM_GREEN  0x02
#define COLOR_LIGHT_GREEN   0x03
#define COLOR_DARK_BLUE     0x04
#define COLOR_LIGHT_BLUE    0x05
#define COLOR_DARK_RED      0x06
#define COLOR_CYAN          0x07
#define COLOR_MEDIUM_RED    0x08
#define COLOR_LIGHT_RED     0x09
#define COLOR_DARK_YELLOW   0x0A
#define COLOR_LIGHT_YELLOW  0x0B
#define COLOR_DARK_GREEN    0x0C
#define COLOR_MAGENTA       0x0D
#define COLOR_GRAY          0x0E
#define COLOR_WHITE         0x0F

/* Macro to combine Foreground (high nibble) and Background (low nibble) */
#define COLOR_ATTR(fg, bg)  ((uint8_t)(((uint8_t)(fg) << 4) | ((uint8_t)(bg) & 0x0F)))

/* Joystick Directions */
#define STICK_IDLE      0
#define STICK_UP        1
#define STICK_UP_RIGHT  2
#define STICK_RIGHT     3
#define STICK_DN_RIGHT  4
#define STICK_DOWN      5
#define STICK_DN_LEFT   6
#define STICK_LEFT      7
#define STICK_UP_LEFT   8

/* Layout Geometry */
#define SCREEN_CHARS_X      32
#define SCREEN_CHARS_Y      24
#define PUZZLE_BLOCKS_X     16
#define PUZZLE_BLOCKS_Y     12
#define UI_BLOCKS_X         0
#define UI_BLOCKS_Y         0
#define BLOCK_PIXEL_SIZE    16
#define CHAR_PIXEL_SIZE     8

/* BIOS Function Wrappers with explicit stack calling convention */
void msx_chgmod(uint8_t mode) __sdcccall(0);
void msx_wrtvdp(uint8_t reg, uint8_t val) __sdcccall(0);
uint8_t msx_get_stick(uint8_t id) __sdcccall(0);
uint8_t msx_get_trigger(uint8_t id) __sdcccall(0);
uint8_t msx_snsmat(uint8_t row) __sdcccall(0);
void msx_gicini(void) __sdcccall(0);
void msx_wrtpsg(uint8_t reg, uint8_t val) __sdcccall(0);
uint8_t msx_rdpsg(uint8_t reg) __sdcccall(0);

#endif /* MSX_H */
