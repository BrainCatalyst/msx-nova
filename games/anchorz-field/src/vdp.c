#include "vdp.h"
#include "assets_data.h"

/* V9938 I/O Ports */
__sfr __at(0x98) VDP_DATA;
__sfr __at(0x99) VDP_CTRL;
__sfr __at(0x9A) VDP_PAL;
__sfr __at(0x9B) VDP_IND;

static inline void vdp_write_reg(uint8_t reg, uint8_t val) {
    __asm__("di");
    VDP_CTRL = val;
    VDP_CTRL = (uint8_t)(0x80 | reg);
    __asm__("ei");
}

static uint8_t vdp_read_status(uint8_t sreg) {
    uint8_t st;
    __asm__("di");
    VDP_CTRL = sreg;
    VDP_CTRL = 0x8F; /* R#15 = status register select */
    st = VDP_CTRL;
    VDP_CTRL = 0;
    VDP_CTRL = 0x8F; /* Restore S#0 for BIOS interrupt handler */
    __asm__("ei");
    return st;
}

void vdp_wait_cmd(void) {
    while (vdp_read_status(2) & 0x01) {
        /* Wait until CE (Command Executing) clears */
    }
}

void vdp_wait_vsync(void) {
    volatile uint8_t *jiffy = (volatile uint8_t *)0xFC9E;
    uint8_t cur = *jiffy;
    while (*jiffy == cur) {
        __asm__("halt");
    }
}

void vdp_init_screen5(void) {
    /* Call MSX2 BIOS CHGMOD (0x005F) with A = 5 (SCREEN 5) */
    __asm
        ld a, #5
        call 0x005F
    __endasm;

    vdp_write_reg(2, 0x1F); /* Display Page 0 */
    vdp_write_reg(7, 0x01); /* Border = Charcoal Ink (color 1) */
    vdp_write_reg(8, 0x2A); /* Color 0 opaque, 128KB VRAM, sprites off */
    vdp_write_reg(9, 0x80); /* 212 lines, NTSC 60Hz */
}

void vdp_set_palette(const uint8_t *pal32) {
    uint8_t i;
    __asm__("di");
    VDP_CTRL = 0;
    VDP_CTRL = 0x90; /* R#16 = palette index 0 */
    for (i = 0; i < 32; i++) {
        VDP_PAL = pal32[i];
    }
    __asm__("ei");
}

/* Set V9938 17-bit VRAM write address for SCREEN 5 Page 0 (y=0..255, 128 bytes/line) */
void vdp_set_vram_write(uint16_t x_even, uint16_t y) {
    uint16_t addr = (y << 7) + (x_even >> 1);
    uint8_t hi3 = (uint8_t)((addr >> 14) & 0x03);
    uint8_t lo  = (uint8_t)(addr & 0xFF);
    uint8_t mid = (uint8_t)(((addr >> 8) & 0x3F) | 0x40); /* Write bit */
    vdp_wait_cmd();
    __asm__("di");
    VDP_CTRL = hi3;
    VDP_CTRL = 0x8E; /* R#14 = A16..A14 */
    VDP_CTRL = lo;
    VDP_CTRL = mid;
    __asm__("ei");
}

/* Fast Z80 OTIR block write to VDP_DATA (0x98). Caller must have set VRAM address.
 * SDCC __sdcccall(1): HL = src, stack/A = count -> let's use __sdcccall(1): HL=src, (sp+2) or A?
 * For (const uint8_t *src, uint8_t count) in SDCC __sdcccall(1): HL = src, stack+2 = count?
 * Actually in SDCC 4.x __sdcccall(1): 1st param (ptr) in HL, 2nd param (uint8_t) on stack (sp+2).
 * To be 100% ABI-independent, pass via static globals or inline asm block inside normal C fn. */
static const uint8_t *vdp_otir_src;
static uint8_t vdp_otir_cnt;

void vdp_write_bytes(const uint8_t *src, uint8_t count) {
    if (count == 0) return;
    vdp_otir_src = src;
    vdp_otir_cnt = count;
    __asm
        di
        ld hl, (_vdp_otir_src)
        ld a, (_vdp_otir_cnt)
        ld b, a
        ld c, #0x98
        otir
        ei
    __endasm;
}

void vdp_pset(uint16_t x, uint16_t y, uint8_t color) {
    if (x >= 256 || y >= 512) return;
    vdp_wait_cmd();
    __asm__("di");
    VDP_CTRL = 36;
    VDP_CTRL = 0x91;
    VDP_IND = (uint8_t)(x & 0xFF);
    VDP_IND = (uint8_t)(x >> 8);
    VDP_IND = (uint8_t)(y & 0xFF);
    VDP_IND = (uint8_t)(y >> 8);
    VDP_CTRL = 44;
    VDP_CTRL = 0x91;
    VDP_IND = color & 0x0F;
    VDP_IND = 0x00;
    VDP_IND = 0x50; /* PSET (IMP) */
    __asm__("ei");
}

void vdp_hmmv(uint16_t x, uint16_t y, uint16_t w, uint16_t h, uint8_t color) {
    if (w == 0 || h == 0) return;
    vdp_wait_cmd();
    __asm__("di");
    VDP_CTRL = 36;
    VDP_CTRL = 0x91;
    VDP_IND = (uint8_t)(x & 0xFF);
    VDP_IND = (uint8_t)(x >> 8);
    VDP_IND = (uint8_t)(y & 0xFF);
    VDP_IND = (uint8_t)(y >> 8);
    VDP_IND = (uint8_t)(w & 0xFF);
    VDP_IND = (uint8_t)(w >> 8);
    VDP_IND = (uint8_t)(h & 0xFF);
    VDP_IND = (uint8_t)(h >> 8);
    VDP_IND = color & 0x0F;
    VDP_IND = 0x00;
    VDP_IND = 0x80; /* LMMV (IMP): exact 1px precision */
    __asm__("ei");
}

void vdp_hmmm(uint16_t sx, uint16_t sy, uint16_t dx, uint16_t dy, uint16_t w, uint16_t h) {
    if (w == 0 || h == 0) return;
    vdp_wait_cmd();
    __asm__("di");
    VDP_CTRL = 32;
    VDP_CTRL = 0x91;
    VDP_IND = (uint8_t)(sx & 0xFF);
    VDP_IND = (uint8_t)(sx >> 8);
    VDP_IND = (uint8_t)(sy & 0xFF);
    VDP_IND = (uint8_t)(sy >> 8);
    VDP_IND = (uint8_t)(dx & 0xFF);
    VDP_IND = (uint8_t)(dx >> 8);
    VDP_IND = (uint8_t)(dy & 0xFF);
    VDP_IND = (uint8_t)(dy >> 8);
    VDP_IND = (uint8_t)(w & 0xFF);
    VDP_IND = (uint8_t)(w >> 8);
    VDP_IND = (uint8_t)(h & 0xFF);
    VDP_IND = (uint8_t)(h >> 8);
    VDP_IND = 0x00;
    VDP_IND = 0x00;
    VDP_IND = 0xD0; /* HMMM */
    __asm__("ei");
}

void vdp_line(int16_t x0, int16_t y0, int16_t x1, int16_t y1, uint8_t color) {
    int16_t dx = x1 - x0;
    int16_t dy = y1 - y0;
    uint8_t arg = 0;
    uint16_t adx, ady, maj, min;

    if (dx < 0) {
        adx = (uint16_t)(-dx);
        arg |= 0x04;
    } else {
        adx = (uint16_t)dx;
    }
    if (dy < 0) {
        ady = (uint16_t)(-dy);
        arg |= 0x08;
    } else {
        ady = (uint16_t)dy;
    }

    if (adx >= ady) {
        maj = adx;
        min = ady;
    } else {
        maj = ady;
        min = adx;
        arg |= 0x01;
    }

    vdp_wait_cmd();
    __asm__("di");
    VDP_CTRL = 36;
    VDP_CTRL = 0x91;
    VDP_IND = (uint8_t)(x0 & 0xFF);
    VDP_IND = (uint8_t)(x0 >> 8);
    VDP_IND = (uint8_t)(y0 & 0xFF);
    VDP_IND = (uint8_t)(y0 >> 8);
    VDP_IND = (uint8_t)(maj & 0xFF);
    VDP_IND = (uint8_t)(maj >> 8);
    VDP_IND = (uint8_t)(min & 0xFF);
    VDP_IND = (uint8_t)(min >> 8);
    VDP_IND = color & 0x0F;
    VDP_IND = arg;
    VDP_IND = 0x70; /* LINE (IMP) */
    __asm__("ei");
}

void vdp_rect_box(uint16_t x, uint16_t y, uint16_t w, uint16_t h, uint8_t color) {
    if (w < 2 || h < 2) return;
    vdp_line((int16_t)x, (int16_t)y, (int16_t)(x + w - 1), (int16_t)y, color);
    vdp_line((int16_t)x, (int16_t)(y + h - 1), (int16_t)(x + w - 1), (int16_t)(y + h - 1), color);
    vdp_line((int16_t)x, (int16_t)y, (int16_t)x, (int16_t)(y + h - 1), color);
    vdp_line((int16_t)(x + w - 1), (int16_t)y, (int16_t)(x + w - 1), (int16_t)(y + h - 1), color);
}

/* Fast direct-VRAM 6x8 character draw (3 bytes/row, zero VDP command overhead!)
 * When bg != 0xFF and x is even, writes 24 bytes directly to SCREEN 5 VRAM. */
void vdp_draw_char(uint16_t x, uint16_t y, char ch, uint8_t fg, uint8_t bg) {
    uint8_t row, bits;
    uint16_t off;
    if (ch >= 'a' && ch <= 'z') ch = (char)(ch - 32);
    if (ch < 32 || ch > 95) ch = ' ';
    off = (uint16_t)(ch - 32) * 8;

    if (bg != 0xFF) {
        uint8_t b0, b1, b2;
        uint16_t xe = x & 0xFFFE;
        for (row = 0; row < 8; row++) {
            bits = FONT_8X8[off + row];
            b0 = (uint8_t)((((bits & 0x80) ? fg : bg) << 4) | ((bits & 0x40) ? fg : bg));
            b1 = (uint8_t)((((bits & 0x20) ? fg : bg) << 4) | ((bits & 0x10) ? fg : bg));
            b2 = (uint8_t)((((bits & 0x08) ? fg : bg) << 4) | ((bits & 0x04) ? fg : bg));
            vdp_set_vram_write(xe, y + row);
            __asm__("di");
            VDP_DATA = b0;
            VDP_DATA = b1;
            VDP_DATA = b2;
            __asm__("ei");
        }
    } else {
        uint8_t col;
        for (row = 0; row < 8; row++) {
            bits = FONT_8X8[off + row];
            if (!bits) continue;
            for (col = 0; col < 6; col++) {
                if (bits & (0x80 >> col)) {
                    vdp_pset(x + col, y + row, fg);
                }
            }
        }
    }
}

void vdp_draw_text(uint16_t x, uint16_t y, const char *s, uint8_t fg, uint8_t bg) {
    while (*s) {
        vdp_draw_char(x, y, *s++, fg, bg);
        x += 6;
    }
}

void vdp_draw_u8_2d(uint16_t x, uint16_t y, uint8_t val, uint8_t fg, uint8_t bg) {
    char buf[3];
    if (val > 99) val = 99;
    buf[0] = (char)('0' + (val / 10));
    buf[1] = (char)('0' + (val % 10));
    buf[2] = '\0';
    vdp_draw_text(x, y, buf, fg, bg);
}

static uint8_t bios_gtstck(uint8_t port) __naked {
    (void)port;
    __asm
        call 0x00D5
        ret
    __endasm;
}

static uint8_t bios_gttrig(uint8_t port) __naked {
    (void)port;
    __asm
        call 0x00D8
        ret
    __endasm;
}

static uint8_t bios_snsmat(uint8_t row) __naked {
    (void)row;
    __asm
        call 0x0141
        ret
    __endasm;
}

uint8_t input_stick(void) {
    uint8_t s = bios_gtstck(0);
    if (s == 0) s = bios_gtstck(1);
    return s;
}

uint8_t input_trig_a(void) {
    if (bios_gttrig(0)) return 1;
    if (bios_gttrig(1)) return 1;
    return 0;
}

uint8_t input_trig_b(void) {
    if (bios_gttrig(3)) return 1;
    if ((bios_snsmat(7) & 0x04) == 0) return 1;
    return 0;
}
