/**
 * vdp.c - High-Level SCREEN 2 Graphics Functions with Screen Buffer
 */

#include "vdp.h"

/* SDCC Z80 Special Function Registers for I/O ports */
__sfr __at (VDP_ADDR) vdp_port_addr;

#define SYS_JIFFY           (*(volatile uint16_t *)0xFC9E)
#define VDP_REGS_MIRROR     ((volatile uint8_t *)0xF3DF)

/* Screen layout buffer (32x24 = 768 bytes in CPU RAM) */
uint8_t g_screen_buf[768];
static uint8_t s_dirty_min_y = 0;
static uint8_t s_dirty_max_y = SCREEN_CHARS_Y - 1;

void vdp_set_register(uint8_t reg, uint8_t val)
{
    if (reg < 8) {
        VDP_REGS_MIRROR[reg] = val;
    }
    __asm di __endasm;
    vdp_port_addr = val;
    __asm
        nop
        nop
    __endasm;
    vdp_port_addr = (uint8_t)(reg | 0x80);
    __asm ei __endasm;
}

void vdp_init_screen2(void)
{
    /* Set SCREEN 2 Registers directly */
    vdp_set_register(0, 0x02); /* Mode Bit 3 = 1 */
    vdp_set_register(1, 0xA2); /* 16K VRAM, Display OFF, VSYNC Int, 16x16 Sprites */
    vdp_set_register(2, 0x06); /* Name Table: 0x1800 */
    vdp_set_register(3, 0xFF); /* Color Table: 0x2000 (3 banks) */
    vdp_set_register(4, 0x03); /* Pattern Generator: 0x0000 (3 banks) */
    vdp_set_register(5, 0x36); /* Sprite Attribute Table: 0x1B00 */
    vdp_set_register(6, 0x07); /* Sprite Generator Table: 0x3800 */
    vdp_set_register(7, 0x01); /* Backdrop: Color 1 (Black) */

    /* Clear RAM buffer */
    for (uint16_t i = 0; i < 768; ++i) {
        g_screen_buf[i] = 0x00;
    }
    s_dirty_min_y = 0;
    s_dirty_max_y = SCREEN_CHARS_Y - 1;
    vdp_flush_screen();

    /* Hide all 32 sprites by setting Y = 208 */
    vdp_fill(VRAM_SPRITE_ATTR_TABLE, 208, 128);
}

void vdp_wait_vsync(void)
{
    uint16_t current = SYS_JIFFY;
    while (SYS_JIFFY == current) {
        __asm
            ei
            halt
        __endasm;
    }
}

void vdp_put_char(uint8_t char_x, uint8_t char_y, uint8_t tile_id)
{
    if (char_x >= SCREEN_CHARS_X || char_y >= SCREEN_CHARS_Y) return;
    uint16_t idx = ((uint16_t)char_y * SCREEN_CHARS_X) + char_x;
    if (g_screen_buf[idx] != tile_id) {
        g_screen_buf[idx] = tile_id;
        if (char_y < s_dirty_min_y) s_dirty_min_y = char_y;
        if (char_y > s_dirty_max_y) s_dirty_max_y = char_y;
    }
}

void vdp_put_block(uint8_t block_x, uint8_t block_y, uint8_t base_tile_id)
{
    uint8_t cx = block_x * 2;
    uint8_t cy = block_y * 2;

    vdp_put_char(cx,     cy,     base_tile_id);
    vdp_put_char(cx + 1, cy,     base_tile_id + 1);
    vdp_put_char(cx,     cy + 1, base_tile_id + 2);
    vdp_put_char(cx + 1, cy + 1, base_tile_id + 3);
}

void vdp_flush_screen(void)
{
    if (s_dirty_min_y <= s_dirty_max_y) {
        uint16_t start_off = (uint16_t)s_dirty_min_y * SCREEN_CHARS_X;
        uint16_t len = (uint16_t)(s_dirty_max_y - s_dirty_min_y + 1) * SCREEN_CHARS_X;
        vdp_write_data(VRAM_NAME_TABLE + start_off, &g_screen_buf[start_off], len);
        s_dirty_min_y = SCREEN_CHARS_Y;
        s_dirty_max_y = 0;
    }
}

void vdp_update_sprites(const SpriteAttr *attrs, uint8_t count)
{
    if (count > 32) count = 32;
    vdp_write_data(VRAM_SPRITE_ATTR_TABLE, (const uint8_t *)attrs, count * sizeof(SpriteAttr));
    if (count < 32) {
        uint8_t terminator = 208;
        vdp_write_data(VRAM_SPRITE_ATTR_TABLE + (count * sizeof(SpriteAttr)), &terminator, 1);
    }
}
