#ifndef VDP_CORE_H
#define VDP_CORE_H

#include <stdint.h>

#ifdef __SDCC
#define AT_ADDR(addr) __at(addr)
#else
#define AT_ADDR(addr)
#endif

/* SCREEN 2 VRAM Memory Map (0x0000 - 0x3FFF) */
#define VRAM_PGT_BANK0  0x0000U
#define VRAM_PGT_BANK1  0x0800U
#define VRAM_PGT_BANK2  0x1000U
#define VRAM_PNT_BASE   0x1800U
#define VRAM_PNT_ACTIVE 0x1840U /* Rows 2..23 (704 bytes) */
#define VRAM_SAT_BASE   0x1B00U
#define VRAM_CT_BANK0   0x2000U
#define VRAM_CT_BANK1   0x2800U
#define VRAM_CT_BANK2   0x3000U
#define VRAM_SGT_BASE   0x3800U

/* MSX1 Palette Indices */
#define COL_TRANS       0x00
#define COL_BLACK       0x01
#define COL_MED_GREEN   0x02
#define COL_LT_GREEN    0x03
#define COL_DK_BLUE     0x04
#define COL_LT_BLUE     0x05
#define COL_DK_RED      0x06
#define COL_CYAN        0x07
#define COL_MED_RED     0x08
#define COL_LT_RED      0x09
#define COL_DK_YELLOW   0x0A
#define COL_LT_YELLOW   0x0B
#define COL_DK_GREEN    0x0C
#define COL_MAGENTA     0x0D
#define COL_GRAY        0x0E
#define COL_WHITE       0x0F

/* Logical Sprite Object (8 bytes * 32 = 256 bytes at 0xC380) */
typedef struct {
    uint8_t y;       /* 208 (0xD0) = hidden */
    uint8_t x;
    uint8_t pattern; /* SGT pattern * 4 for 16x16 mode */
    uint8_t color;   /* bit7: early clock, bits 0..3: color */
    uint8_t active;
    uint8_t priority;
    uint8_t pad[2];
} SpriteObj;

/* Dynamic Tile Transfer Queue Request (32 bytes * 16 = 512 bytes at 0xC480) */
typedef struct {
    uint16_t vram_pgt_addr;
    uint16_t vram_ct_addr;
    const uint8_t *src_pgt;
    const uint8_t *src_ct;
    uint8_t byte_len; /* Max 255 bytes per request; 1F cap = 512B total (PGT+CT) */
    uint8_t priority;
    uint8_t active;
    uint8_t reserved[21]; /* 32 bytes total on Z80 (16-bit pointers) */
} TileTransferReq;

/* Fixed RAM Map (0xC000 - 0xC8FF) */
extern uint8_t AT_ADDR(0xC000) ram_pnt[768];
extern uint8_t AT_ADDR(0xC300) ram_sat[128];
extern SpriteObj AT_ADDR(0xC380) logical_sprites[32];
extern TileTransferReq AT_ADDR(0xC480) dtq[16];

/* Shared Engine Runtime Flags & Counters */
extern volatile uint8_t frame_cnt;
extern volatile uint8_t vblank_flag;
extern uint8_t dtq_count;
extern uint8_t scroll_step_shift;   /* 0: 1-DOT [8-STEP], 1: 2-DOT [4-STEP] */
extern uint8_t debug_cpu_meter;     /* 0: OFF, 1: ON */
extern uint8_t air_control_mode;    /* 0: FC-ORIGINAL, 1: MODERN-AIR */
extern uint8_t backdrop_color;      /* Current VDP Reg 7 backdrop color */

/* Assembly VDP & Interrupt Routines (src/core/vdp_asm.s) */
void vdp_init_screen2(void);
void vdp_install_htimi(void);
void vdp_wait_vblank(void);
void vdp_write_reg(uint8_t reg, uint8_t val);
void vdp_write_vram(uint16_t vram_addr, const uint8_t *src, uint16_t len);
void vdp_fill_vram(uint16_t vram_addr, uint8_t val, uint16_t len);
void vdp_set_border_color(uint8_t color);

/* Helper Macros */
void vdp_clear_pnt(uint8_t tile_id);
void vdp_clear_sprites(void);
void vdp_set_sprite(uint8_t idx, uint8_t x, uint8_t y, uint8_t pat, uint8_t col);
void vdp_print_hud(uint8_t tx, uint8_t ty, const char *str);
void vdp_load_hud_font(uint8_t fg_col, uint8_t bg_col);

#ifdef DEBUG_CPU_METER
#define CPU_METER_LOGIC_END() do { if (debug_cpu_meter) vdp_set_border_color(COL_DK_RED); } while (0)
#else
#define CPU_METER_LOGIC_END() do { if (debug_cpu_meter) vdp_set_border_color(COL_DK_RED); } while (0)
#endif

#endif /* VDP_CORE_H */
