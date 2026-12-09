#ifndef VDP_H
#define VDP_H

#include <stdint.h>

/* MSX2 SCREEN 5 (256x212, 4bpp) hardware VDP helpers */
void vdp_init_screen5(void);
void vdp_set_palette(const uint8_t *pal32);
void vdp_wait_cmd(void);
void vdp_wait_vsync(void);

/* Fast direct VRAM streaming (SCREEN 5: 128 bytes/line, 2 pixels/byte) */
void vdp_set_vram_write(uint16_t x_even, uint16_t y);
void vdp_write_bytes(const uint8_t *src, uint8_t count);

/* V9938 Hardware Commands */
void vdp_pset(uint16_t x, uint16_t y, uint8_t color);
void vdp_hmmv(uint16_t x, uint16_t y, uint16_t w, uint16_t h, uint8_t color);
void vdp_hmmm(uint16_t sx, uint16_t sy, uint16_t dx, uint16_t dy, uint16_t w, uint16_t h);
void vdp_line(int16_t x0, int16_t y0, int16_t x1, int16_t y1, uint8_t color);

/* Fast UI Drawing Helpers (x should be even for max speed) */
void vdp_rect_box(uint16_t x, uint16_t y, uint16_t w, uint16_t h, uint8_t color);
void vdp_draw_char(uint16_t x, uint16_t y, char ch, uint8_t fg, uint8_t bg);
void vdp_draw_text(uint16_t x, uint16_t y, const char *s, uint8_t fg, uint8_t bg);
void vdp_draw_u8_2d(uint16_t x, uint16_t y, uint8_t val, uint8_t fg, uint8_t bg);

/* MSX BIOS Input (C-BIOS compatible) */
uint8_t input_stick(void);  /* 0=center, 1=U, 2=UR, 3=R, 4=DR, 5=D, 6=DL, 7=L, 8=UL */
uint8_t input_trig_a(void); /* SPACE / Joystick A */
uint8_t input_trig_b(void); /* ESC / Joystick B */

#endif /* VDP_H */
