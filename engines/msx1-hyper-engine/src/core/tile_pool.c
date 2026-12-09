#include "core/vdp_core.h"
#include "core/tile_pool.h"
#include "assets_common.h"

/* Fixed RAM Allocations (0xC000 - 0xC77F) */
uint8_t AT_ADDR(0xC000) ram_pnt[768];
uint8_t AT_ADDR(0xC300) ram_sat[128];
SpriteObj AT_ADDR(0xC380) logical_sprites[32];
TileTransferReq AT_ADDR(0xC480) dtq[16];
TilePoolState AT_ADDR(0xC680) pool_state;

volatile uint8_t frame_cnt = 0;
volatile uint8_t vblank_flag = 0;
uint8_t dtq_count = 0;
uint8_t scroll_step_shift = 0; /* 0: 1-DOT [8-STEP], 1: 2-DOT [4-STEP] */
uint8_t debug_cpu_meter = 0;
uint8_t air_control_mode = 0;
uint8_t backdrop_color = COL_BLACK;

static uint16_t dtq_frame_bytes = 0;

void vdp_clear_pnt(uint8_t tile_id) {
    uint16_t i;
    for (i = 0; i < 768; i++) {
        ram_pnt[i] = tile_id;
    }
}

void vdp_clear_sprites(void) {
    uint8_t i;
    for (i = 0; i < 32; i++) {
        logical_sprites[i].active = 0;
    }
}

void vdp_set_sprite(uint8_t idx, uint8_t x, uint8_t y, uint8_t pat, uint8_t col) {
    if (idx >= 32) return;
    logical_sprites[idx].x = x;
    logical_sprites[idx].y = y;
    logical_sprites[idx].pattern = pat;
    logical_sprites[idx].color = col;
    logical_sprites[idx].active = 1;
}

void vdp_load_hud_font(uint8_t fg_col, uint8_t bg_col) {
    uint8_t col_byte = (uint8_t)((fg_col << 4) | (bg_col & 0x0F));
    /* Load ASCII 32..95 into Bank 0, 1, 2 at tile indices 0x00..0x3F */
    vdp_write_vram(VRAM_PGT_BANK0, ASSET_FONT_HUD_PGT, 64U * 8U);
    vdp_write_vram(VRAM_PGT_BANK1, ASSET_FONT_HUD_PGT, 64U * 8U);
    vdp_write_vram(VRAM_PGT_BANK2, ASSET_FONT_HUD_PGT, 64U * 8U);
    vdp_fill_vram(VRAM_CT_BANK0, col_byte, 64U * 8U);
    vdp_fill_vram(VRAM_CT_BANK1, col_byte, 64U * 8U);
    vdp_fill_vram(VRAM_CT_BANK2, col_byte, 64U * 8U);
}

void vdp_print_hud(uint8_t tx, uint8_t ty, const char *str) {
    uint16_t addr;
    uint8_t buf[32];
    uint8_t len = 0;
    if (ty >= 24 || tx >= 32) return;
    addr = VRAM_PNT_BASE + ((uint16_t)ty << 5) + tx;
    while (str[len] != '\0' && (tx + len) < 32) {
        uint8_t ch = (uint8_t)str[len];
        uint8_t tile = (ch >= 32 && ch < 96) ? (uint8_t)(ch - 32) : 0;
        buf[len] = tile;
        ram_pnt[((uint16_t)ty << 5) + tx + len] = tile;
        len++;
    }
    if (len > 0) {
        vdp_write_vram(addr, buf, len);
    }
}

void tile_pool_init(void) {
    uint8_t i;
    for (i = 0; i < 12; i++) {
        pool_state.bank1_bitmap[i] = 0;
        pool_state.bank2_bitmap[i] = 0;
    }
    pool_state.bank1_next_cursor = 0;
    pool_state.bank2_next_cursor = 0;
    for (i = 0; i < 16; i++) {
        dtq[i].active = 0;
    }
    dtq_count = 0;
    dtq_frame_bytes = 0;
}

void tile_pool_reset_frame(void) {
    uint8_t i;
    for (i = 0; i < 12; i++) {
        pool_state.bank1_bitmap[i] = 0;
        pool_state.bank2_bitmap[i] = 0;
    }
    pool_state.bank1_next_cursor = 0;
    pool_state.bank2_next_cursor = 0;
    dtq_frame_bytes = 0;
}

uint8_t tile_pool_alloc(uint8_t bank, uint8_t count) {
    uint8_t *bm = (bank == 1) ? pool_state.bank1_bitmap : pool_state.bank2_bitmap;
    uint8_t *cursor = (bank == 1) ? &pool_state.bank1_next_cursor : &pool_state.bank2_next_cursor;
    uint8_t start = *cursor;
    uint8_t run = 0;
    uint8_t i;

    if (count == 0 || count > 16) return 0xFF;

    for (i = start; i < POOL_SLOTS_COUNT; i++) {
        if ((bm[i >> 3] & (1U << (i & 7))) == 0) {
            run++;
            if (run == count) {
                uint8_t base = (uint8_t)(i - count + 1);
                uint8_t k;
                for (k = base; k < base + count; k++) {
                    bm[k >> 3] |= (uint8_t)(1U << (k & 7));
                }
                *cursor = (uint8_t)(base + count);
                return (uint8_t)(POOL_BASE_TILE + base);
            }
        } else {
            run = 0;
        }
    }
    return 0xFF;
}

uint8_t dtq_enqueue(uint16_t vram_pgt, uint16_t vram_ct,
                    const uint8_t *src_pgt, const uint8_t *src_ct,
                    uint8_t byte_len, uint8_t priority) {
    uint8_t idx;
    if (dtq_count >= 16) return 0;
    /* Enforce 512 bytes/frame cap (256B PGT + 256B CT = 32 tiles) */
    if ((uint16_t)(dtq_frame_bytes + byte_len) > DTQ_MAX_BYTES_PER_FRAME) {
        return 0;
    }
    idx = dtq_count;
    dtq[idx].vram_pgt_addr = vram_pgt;
    dtq[idx].vram_ct_addr = vram_ct;
    dtq[idx].src_pgt = src_pgt;
    dtq[idx].src_ct = src_ct;
    dtq[idx].byte_len = byte_len;
    dtq[idx].priority = priority;
    dtq[idx].active = 1;
    dtq_count++;
    dtq_frame_bytes = (uint16_t)(dtq_frame_bytes + byte_len);
    return 1;
}

void tile_pool_blit_preshifted(uint8_t bank, uint8_t tx, uint8_t ty,
                               uint8_t x_px, const PreshiftedBgSprite *spr) {
    uint8_t count = (uint8_t)(spr->width_tiles * spr->height_tiles);
    uint8_t base_tile = tile_pool_alloc(bank, count);
    uint8_t x_sub;
    uint16_t pgt_base, ct_base;
    uint8_t r, c, t_off = 0;

    if (base_tile == 0xFF) return;

    /* Apply SCROLL_STEP_SHIFT (0: 8-step 1px, 1: 4-step 2px) */
    if (scroll_step_shift) {
        x_sub = (uint8_t)((x_px & 0x06U));
    } else {
        x_sub = (uint8_t)(x_px & 0x07U);
    }

    pgt_base = (bank == 1 ? VRAM_PGT_BANK1 : VRAM_PGT_BANK2) + ((uint16_t)base_tile << 3);
    ct_base  = (bank == 1 ? VRAM_CT_BANK1  : VRAM_CT_BANK2)  + ((uint16_t)base_tile << 3);

    if (dtq_enqueue(pgt_base, ct_base, spr->pgt_shifts[x_sub], spr->ct_shifts[x_sub],
                    (uint8_t)(count << 3), 1)) {
        for (r = 0; r < spr->height_tiles; r++) {
            uint8_t py = (uint8_t)(ty + r);
            if (py >= 24) continue;
            for (c = 0; c < spr->width_tiles; c++) {
                uint8_t px = (uint8_t)(tx + c);
                if (px < 32) {
                    ram_pnt[((uint16_t)py << 5) + px] = (uint8_t)(base_tile + t_off);
                }
                t_off++;
            }
        }
    }
}

void vdp_blit_vshifted(uint8_t bank, uint8_t tile_id, uint8_t y_sub,
                       const uint8_t *src_pgt, const uint8_t *src_ct,
                       uint8_t height_tiles) {
    uint16_t pgt_base = (bank == 0 ? VRAM_PGT_BANK0 : (bank == 1 ? VRAM_PGT_BANK1 : VRAM_PGT_BANK2));
    uint16_t ct_base  = (bank == 0 ? VRAM_CT_BANK0  : (bank == 1 ? VRAM_CT_BANK1  : VRAM_CT_BANK2));
    uint16_t off = (uint16_t)tile_id << 3;
    uint8_t sub = (uint8_t)(y_sub & 7U);

    dtq_enqueue((uint16_t)(pgt_base + off), (uint16_t)(ct_base + off),
                src_pgt + sub, src_ct + sub,
                (uint8_t)(height_tiles << 3), 2);
}
