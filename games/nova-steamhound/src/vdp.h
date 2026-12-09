/**
 * vdp.h - TMS9918A VDP driver & SCREEN 2 graphics library for MSX1
 */

#ifndef VDP_H
#define VDP_H

#include "msx.h"

typedef struct {
    uint8_t y;
    uint8_t x;
    uint8_t pattern;
    uint8_t color;
} SpriteAttr;

/* Initialize VDP to SCREEN 2 mode (Display OFF until assets are loaded) */
void vdp_init_screen2(void);
#define vdp_display_on() vdp_set_register(1, 0xE2)

/* Low-level Pure Z80 VDP routines */
void vdp_set_register(uint8_t reg, uint8_t val);
void vdp_write_data(uint16_t vram_addr, const uint8_t *src, uint16_t len) __sdcccall(0);
void vdp_fill(uint16_t vram_addr, uint8_t val, uint16_t len) __sdcccall(0);

/* Frame sync */
void vdp_wait_vsync(void);

/* Buffered Screen Layout (Name Table) */
extern uint8_t g_screen_buf[768];
void vdp_put_char(uint8_t char_x, uint8_t char_y, uint8_t tile_id);
void vdp_put_block(uint8_t block_x, uint8_t block_y, uint8_t base_tile_id);
void vdp_flush_screen(void);

/* Sprite handling */
void vdp_update_sprites(const SpriteAttr *attrs, uint8_t count);

#endif /* VDP_H */
