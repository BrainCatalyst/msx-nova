#ifndef TILE_POOL_H
#define TILE_POOL_H

#include <stdint.h>
#include "core/vdp_core.h"

/*
 * Bank 0 / 1 / 2 Tile Allocation:
 *   0x00 - 0x9F (160 tiles): Static & preshifted resident tiles
 *   0xA0 - 0xFF (96 tiles) : Dynamic BG Tile Pool (slots 0..95)
 */
#define POOL_BASE_TILE   0xA0U
#define POOL_SLOTS_COUNT 96U
#define DTQ_MAX_BYTES_PER_FRAME 256U /* 256B PGT + 256B CT = 512B VRAM/frame */

typedef struct {
    uint8_t bank1_bitmap[12]; /* 96 bits */
    uint8_t bank2_bitmap[12]; /* 96 bits */
    uint8_t bank1_next_cursor;
    uint8_t bank2_next_cursor;
    uint8_t reserved[230];
} TilePoolState;

typedef struct {
    uint8_t width_tiles;          /* e.g. 3 for 16px wide crossing tile boundary */
    uint8_t height_tiles;         /* e.g. 2 for 16px tall */
    const uint8_t *pgt_shifts[8]; /* X offset 0..7 pattern arrays */
    const uint8_t *ct_shifts[8];  /* X offset 0..7 color arrays */
} PreshiftedBgSprite;

extern TilePoolState AT_ADDR(0xC680) pool_state;

void tile_pool_init(void);
void tile_pool_reset_frame(void);
uint8_t tile_pool_alloc(uint8_t bank, uint8_t count);
uint8_t dtq_enqueue(uint16_t vram_pgt, uint16_t vram_ct,
                    const uint8_t *src_pgt, const uint8_t *src_ct,
                    uint8_t byte_len, uint8_t priority);

/* Allocates tiles from Bank 1 or 2, queues PGT/CT, and writes ram_pnt */
void tile_pool_blit_preshifted(uint8_t bank, uint8_t tx, uint8_t ty,
                               uint8_t x_px, const PreshiftedBgSprite *spr);

/* Vertical 1-dot address-offset blitting (no 8x preshift ROM data needed) */
void vdp_blit_vshifted(uint8_t bank, uint8_t tile_id, uint8_t y_sub,
                       const uint8_t *src_pgt, const uint8_t *src_ct,
                       uint8_t height_tiles);

#endif /* TILE_POOL_H */
