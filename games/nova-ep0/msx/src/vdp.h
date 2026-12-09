#ifndef VDP_H
#define VDP_H

#include <stdint.h>

/* TMS9918A 15-color palette indices */
#define COL_TRANS    0
#define COL_BLACK    1
#define COL_MGREEN   2
#define COL_LGREEN   3
#define COL_DBLUE    4
#define COL_LBLUE    5
#define COL_DRED     6
#define COL_CYAN     7
#define COL_MRED     8
#define COL_LRED     9
#define COL_DYELLOW  10
#define COL_LYELLOW  11
#define COL_DGREEN   12
#define COL_MAGENTA  13
#define COL_GRAY     14
#define COL_WHITE    15

/* SCREEN 2 VRAM addresses */
#define VRAM_PGT   0x0000
#define VRAM_PNT   0x1800
#define VRAM_SAT   0x1B00
#define VRAM_PCT   0x2000
#define VRAM_SPGT  0x3800

void vdp_init_screen2(void);
void vdp_wait_vblank(void);
void vdp_fill(uint16_t addr, uint8_t val, uint16_t len);
void vdp_write(uint16_t addr, const uint8_t *src, uint16_t len);
void vdp_poke(uint16_t addr, uint8_t val);

void vdp_set_tile_all_banks(uint8_t ch, const uint8_t *pat8, uint8_t fg_bg_color);
void vdp_set_tile_colors_all_banks(uint8_t ch, const uint8_t *col8);
void vdp_put_char(uint8_t tx, uint8_t ty, uint8_t ch);
void vdp_print(uint8_t tx, uint8_t ty, const char *str);
void vdp_draw_box(uint8_t tx, uint8_t ty, uint8_t w, uint8_t h);

void vdp_set_sprite_pattern(uint8_t pat_id, const uint8_t *pat32);
void vdp_set_sprite_attr(uint8_t idx, int16_t x, int16_t y, uint8_t pat_id, uint8_t color);
void vdp_hide_sprites_from(uint8_t start_idx);

uint8_t input_read_stick(void);
uint8_t input_read_trig(void);
uint8_t input_read_trig_b(void);
uint8_t input_read_key_row(uint8_t row);

#endif /* VDP_H */
