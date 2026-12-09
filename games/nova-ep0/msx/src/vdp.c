#include "vdp.h"

__sfr __at 0x98 VDP_DATA;
__sfr __at 0x99 VDP_CTRL;

/* MSX BIOS System Vars */
static const uint8_t * const * const BIOS_CGTABL = (const uint8_t * const * const)0x0004;
#define FORCLR (*(volatile uint8_t *)0xF3E9)
#define BAKCLR (*(volatile uint8_t *)0xF3EA)
#define BDRCLR (*(volatile uint8_t *)0xF3EB)
#define RG1SAV (*(volatile uint8_t *)0xF3E0)

static void vdp_set_write_addr(uint16_t addr) {
    __asm__("di");
    VDP_CTRL = (uint8_t)(addr & 0xFF);
    VDP_CTRL = (uint8_t)(((addr >> 8) & 0x3F) | 0x40);
}

static void vdp_end_io(void) {
    __asm__("ei");
}

void vdp_wait_vblank(void) __naked {
    __asm
        halt
        ret
    __endasm;
}

void vdp_poke(uint16_t addr, uint8_t val) {
    vdp_set_write_addr(addr);
    VDP_DATA = val;
    vdp_end_io();
}

void vdp_fill(uint16_t addr, uint8_t val, uint16_t len) {
    vdp_set_write_addr(addr);
    while (len--) {
        VDP_DATA = val;
    }
    vdp_end_io();
}

void vdp_write(uint16_t addr, const uint8_t *src, uint16_t len) {
    vdp_set_write_addr(addr);
    while (len--) {
        VDP_DATA = *src++;
    }
    vdp_end_io();
}

static void bios_chgmod_2(void) __naked {
    __asm
        ld      a, #2
        call    0x005F      ; CHGMOD
        ret
    __endasm;
}

static void bios_set_reg1_16x16(void) __naked {
    __asm
        ld      a, (0xF3E0) ; RG1SAV
        or      #0x02       ; SI = 1 (16x16 sprites)
        ld      b, a
        ld      c, #1
        call    0x0047      ; WRTVDP
        ret
    __endasm;
}

void vdp_init_screen2(void) {
    uint8_t bank;
    const uint8_t *font = *BIOS_CGTABL;

    FORCLR = COL_WHITE;
    BAKCLR = COL_BLACK;
    BDRCLR = COL_BLACK;
    bios_chgmod_2();
    bios_set_reg1_16x16();

    /* Clear Name Table */
    vdp_fill(VRAM_PNT, 0x20, 768);

    /* Copy BIOS font to all 3 PGT banks with bold 2px thickening (b | (b >> 1)) */
    for (bank = 0; bank < 3; bank++) {
        uint16_t base = VRAM_PGT + ((uint16_t)bank * 0x0800);
        uint16_t i;
        vdp_set_write_addr(base);
        for (i = 0; i < 2048; i++) {
            uint8_t ch = (uint8_t)(i >> 3);
            uint8_t b = font[i];
            if (ch >= 0x21 && ch <= 0x7E) {
                b = (uint8_t)(b | (b >> 1));
            }
            VDP_DATA = b;
        }
        vdp_end_io();
        vdp_fill(VRAM_PCT + ((uint16_t)bank * 0x0800), (COL_WHITE << 4) | COL_BLACK, 2048);
    }

    /* Hide all 32 sprites */
    vdp_hide_sprites_from(0);
}

void vdp_set_tile_all_banks(uint8_t ch, const uint8_t *pat8, uint8_t fg_bg_color) {
    uint8_t bank;
    for (bank = 0; bank < 3; bank++) {
        uint16_t off = ((uint16_t)bank * 0x0800) + ((uint16_t)ch * 8);
        vdp_write(VRAM_PGT + off, pat8, 8);
        vdp_fill(VRAM_PCT + off, fg_bg_color, 8);
    }
}

void vdp_set_tile_colors_all_banks(uint8_t ch, const uint8_t *col8) {
    uint8_t bank;
    for (bank = 0; bank < 3; bank++) {
        uint16_t off = ((uint16_t)bank * 0x0800) + ((uint16_t)ch * 8);
        vdp_write(VRAM_PCT + off, col8, 8);
    }
}

void vdp_put_char(uint8_t tx, uint8_t ty, uint8_t ch) {
    vdp_poke(VRAM_PNT + ((uint16_t)ty * 32) + tx, ch);
}

void vdp_print(uint8_t tx, uint8_t ty, const char *str) {
    uint16_t addr = VRAM_PNT + ((uint16_t)ty * 32) + tx;
    vdp_set_write_addr(addr);
    while (*str) {
        VDP_DATA = (uint8_t)(*str++);
    }
    vdp_end_io();
}

void vdp_draw_box(uint8_t tx, uint8_t ty, uint8_t w, uint8_t h) {
    uint8_t x, y;
    /* Tile indices:
       126=BOT_H, 127=RIGHT_V,
       128=TL, 129=TR, 130=BL, 131=BR, 132=TOP_H, 133=LEFT_V */
    vdp_put_char(tx, ty, 128);
    vdp_put_char(tx + w - 1, ty, 129);
    vdp_put_char(tx, ty + h - 1, 130);
    vdp_put_char(tx + w - 1, ty + h - 1, 131);
    for (x = 1; x < w - 1; x++) {
        vdp_put_char(tx + x, ty, 132);
        vdp_put_char(tx + x, ty + h - 1, 126);
    }
    for (y = 1; y < h - 1; y++) {
        vdp_put_char(tx, ty + y, 133);
        vdp_put_char(tx + w - 1, ty + y, 127);
    }
}

void vdp_set_sprite_pattern(uint8_t pat_id, const uint8_t *pat32) {
    vdp_write(VRAM_SPGT + ((uint16_t)pat_id * 32), pat32, 32);
}

void vdp_set_sprite_attr(uint8_t idx, int16_t x, int16_t y, uint8_t pat_id, uint8_t color) {
    uint8_t attr[4];
    uint8_t ec = 0;
    if (x < 0) {
        x += 32;
        ec = 0x80;
    }
    attr[0] = (uint8_t)(y - 1); /* TMS9918A Y is +1 */
    attr[1] = (uint8_t)x;
    attr[2] = (uint8_t)(pat_id * 4); /* 16x16 mode uses 4x pattern IDs */
    attr[3] = (uint8_t)((color & 0x0F) | ec);
    vdp_write(VRAM_SAT + ((uint16_t)idx * 4), attr, 4);
}

void vdp_hide_sprites_from(uint8_t start_idx) {
    uint8_t i;
    for (i = start_idx; i < 32; i++) {
        vdp_poke(VRAM_SAT + ((uint16_t)i * 4), 208); /* Y=208 hides sprites in SCREEN 2 */
    }
}

uint8_t input_read_stick(void) __naked {
    __asm
        xor     a           ; 0 = cursor keys
        call    0x00D5      ; GTSTCK
        or      a
        jr      nz, stick_done
        ld      a, #1       ; 1 = joystick port 1
        call    0x00D5
stick_done:
        ret                 ; return value in A (__sdcccall(1))
    __endasm;
}

uint8_t input_read_trig(void) __naked {
    __asm
        xor     a           ; 0 = space key
        call    0x00D8      ; GTTRIG
        or      a
        jr      nz, trig_done
        ld      a, #1       ; 1 = joystick 1 button A
        call    0x00D8
trig_done:
        ret
    __endasm;
}

uint8_t input_read_trig_b(void) __naked {
    __asm
        ld      a, #3       ; 3 = joystick 1 button B
        call    0x00D8
        ret
    __endasm;
}

uint8_t input_read_key_row(uint8_t row) __naked {
    (void)row;
    __asm
        ; __sdcccall(1): 1st uint8_t arg is in A
        call    0x0141      ; SNSMAT
        ret                 ; return value in A
    __endasm;
}
