/**
 * stage1.h - STEAM HOUND 16 Sweep Arena Stages (Varied Platforms, Enemies & Items)
 */

#ifndef STAGE1_H
#define STAGE1_H

#include "game.h"

#define _ MAP_EMPTY
#define G MAP_GIRDER

/* =========================================================================
 * STAGE 1: CLASSIC ARENA (基本アリーナ)
 * ========================================================================= */
static const uint8_t stage1_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,_,_,_,_,G,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,G,G,G,G,G,G,G,G,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,_,_,G,G,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,G,G,G,_,_,_,_,G,G,G,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage1_spawn[] = {
    OBJ_PLAYER,       8, 10, 1,
    OBJ_BG_ENEMY,     2,  2, 1,
    OBJ_BG_ENEMY,    13,  2, 4,
    OBJ_BG_ENEMY,     6,  4, 3,
    OBJ_BG_ENEMY,    14,  6, 0,
    OBJ_ENEMY_HOPPER, 3, 10, 8,
    OBJ_ENEMY_HELI,   7,  4, 2,
    OBJ_ENEMY_CRAWL,  8,  6, 0,
    OBJ_TARGET_ITEM,  1,  2, 0,
    OBJ_TARGET_ITEM, 14,  2, 0,
    OBJ_TARGET_ITEM,  7,  4, 0,
    OBJ_TARGET_ITEM,  8,  4, 0,
    OBJ_TARGET_ITEM,  4,  6, 0,
    OBJ_TARGET_ITEM, 11,  6, 0,
    OBJ_STEAM_UP_ITEM,4,  8, 0,
    OBJ_TARGET_ITEM, 11,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 2: TWIN TOWERS (ツインタワー)
 * ========================================================================= */
static const uint8_t stage2_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,_,_,_,_,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,_,G,G,_,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,_,_,_,_,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,_,G,G,_,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage2_spawn[] = {
    OBJ_PLAYER,       7, 10, 1,
    OBJ_BG_ENEMY,     2,  2, 1,
    OBJ_BG_ENEMY,    13,  2, 0,
    OBJ_BG_ENEMY,     1,  4, 3,
    OBJ_BG_ENEMY,    14,  4, 2,
    OBJ_BG_ENEMY,     3,  6, 5,
    OBJ_ENEMY_HOPPER, 12, 6, 8,
    OBJ_ENEMY_HELI,   7,  2, 2,
    OBJ_ENEMY_CRAWL,  8,  5, 0,
    OBJ_TARGET_ITEM,  1,  2, 0,
    OBJ_TARGET_ITEM, 14,  2, 0,
    OBJ_TARGET_ITEM,  2,  6, 0,
    OBJ_TARGET_ITEM, 13,  6, 0,
    OBJ_STEAM_UP_ITEM,1,  8, 0,
    OBJ_TARGET_ITEM, 14,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 3: PYRAMID PEAK (ピラミッド)
 * ========================================================================= */
static const uint8_t stage3_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,G,G,G,G,G,G,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,G,G,G,G,_,_,G,G,G,G,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,_,_,_,_,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,_,G,G,_,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage3_spawn[] = {
    OBJ_PLAYER,       1, 10, 1,
    OBJ_BG_ENEMY,     7,  2, 1,
    OBJ_BG_ENEMY,     4,  4, 3,
    OBJ_BG_ENEMY,    11,  4, 2,
    OBJ_BG_ENEMY,     2,  6, 5,
    OBJ_BG_ENEMY,    13,  6, 4,
    OBJ_ENEMY_HOPPER,14, 10, 8,
    OBJ_ENEMY_HELI,   3,  4, 2,
    OBJ_ENEMY_CRAWL, 12,  3, 0,
    OBJ_TARGET_ITEM,  6,  2, 0,
    OBJ_TARGET_ITEM,  9,  2, 0,
    OBJ_TARGET_ITEM,  3,  4, 0,
    OBJ_TARGET_ITEM, 12,  4, 0,
    OBJ_STEAM_UP_ITEM,7,  8, 0,
    OBJ_TARGET_ITEM,  8,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 4: FUNNEL DECK (逆ピラミッド)
 * ========================================================================= */
static const uint8_t stage4_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,_,_,_,_,_,_,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,G,_,_,G,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,G,G,G,G,G,G,G,G,G,G,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,_,_,G,G,_,_,_,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage4_spawn[] = {
    OBJ_PLAYER,       8, 10, 0,
    OBJ_BG_ENEMY,     2,  2, 1,
    OBJ_BG_ENEMY,    13,  2, 0,
    OBJ_BG_ENEMY,     4,  4, 3,
    OBJ_BG_ENEMY,    11,  4, 2,
    OBJ_BG_ENEMY,     7,  6, 5,
    OBJ_ENEMY_HOPPER, 1, 10, 8,
    OBJ_ENEMY_HELI,   8,  4, 2,
    OBJ_ENEMY_CRAWL,  5,  5, 0,
    OBJ_ENEMY_CRAWL, 10,  5, 1,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  2,  4, 0,
    OBJ_TARGET_ITEM, 13,  4, 0,
    OBJ_STEAM_UP_ITEM,1,  8, 0,
    OBJ_TARGET_ITEM, 14,  8, 0,
    OBJ_TARGET_ITEM,  7,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 5: ZIG-ZAG STAIRS (ジグザグ階段)
 * ========================================================================= */
static const uint8_t stage5_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,_,_,_,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,G,G,G,G,G,G,G,G,G,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,_,_,_,_,_,G,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,G,G,G,G,G,_,_,G,G,G,G,G,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage5_spawn[] = {
    OBJ_PLAYER,       1, 10, 1,
    OBJ_BG_ENEMY,     3,  2, 1,
    OBJ_BG_ENEMY,    12,  2, 4,
    OBJ_BG_ENEMY,     5,  4, 3,
    OBJ_BG_ENEMY,     9,  4, 2,
    OBJ_BG_ENEMY,     2,  6, 1,
    OBJ_BG_ENEMY,    13,  6, 0,
    OBJ_ENEMY_HOPPER,14, 10, 8,
    OBJ_ENEMY_HELI,   8,  2, 2,
    OBJ_ENEMY_CRAWL,  7,  6, 0,
    OBJ_TARGET_ITEM,  4,  4, 0,
    OBJ_TARGET_ITEM, 10,  4, 0,
    OBJ_TARGET_ITEM,  1,  6, 0,
    OBJ_TARGET_ITEM, 14,  6, 0,
    OBJ_STEAM_UP_ITEM,4,  8, 0,
    OBJ_TARGET_ITEM, 11,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 6: TRIPLE ISLANDS (3つの浮島)
 * ========================================================================= */
static const uint8_t stage6_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,G,G,G,G,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,_,_,_,G,G,_,_,_,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,G,G,G,G,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,_,_,_,G,G,_,_,_,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage6_spawn[] = {
    OBJ_PLAYER,       5, 10, 1,
    OBJ_BG_ENEMY,     1,  2, 1,
    OBJ_BG_ENEMY,     7,  2, 3,
    OBJ_BG_ENEMY,    13,  2, 4,
    OBJ_BG_ENEMY,     2,  6, 5,
    OBJ_BG_ENEMY,     8,  6, 1,
    OBJ_BG_ENEMY,    14,  6, 2,
    OBJ_ENEMY_HOPPER,11, 10, 8,
    OBJ_ENEMY_HELI,   4,  4, 2,
    OBJ_ENEMY_HELI,  11,  4, 2,
    OBJ_ENEMY_CRAWL,  7,  5, 0,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  2,  4, 0,
    OBJ_TARGET_ITEM, 13,  4, 0,
    OBJ_TARGET_ITEM,  1,  6, 0,
    OBJ_TARGET_ITEM, 14,  6, 0,
    OBJ_STEAM_UP_ITEM,7,  8, 0,
    OBJ_TARGET_ITEM,  8,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 7: TWIN BRIDGES (ダブルブリッジ)
 * ========================================================================= */
static const uint8_t stage7_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,G,_,_,G,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,G,G,G,G,G,G,_,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,G,_,_,G,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,G,G,G,G,G,G,_,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage7_spawn[] = {
    OBJ_PLAYER,       8, 10, 0,
    OBJ_BG_ENEMY,     3,  2, 1,
    OBJ_BG_ENEMY,    12,  2, 4,
    OBJ_BG_ENEMY,     7,  4, 3,
    OBJ_BG_ENEMY,     9,  4, 2,
    OBJ_BG_ENEMY,     2,  6, 5,
    OBJ_BG_ENEMY,    13,  6, 0,
    OBJ_ENEMY_HOPPER, 3, 10, 8,
    OBJ_ENEMY_HOPPER,13, 10, 8,
    OBJ_ENEMY_HELI,   7,  2, 2,
    OBJ_ENEMY_CRAWL,  8,  6, 0,
    OBJ_TARGET_ITEM,  1,  2, 0,
    OBJ_TARGET_ITEM, 14,  2, 0,
    OBJ_TARGET_ITEM,  0,  4, 0,
    OBJ_TARGET_ITEM, 15,  4, 0,
    OBJ_TARGET_ITEM,  4,  6, 0,
    OBJ_TARGET_ITEM, 11,  6, 0,
    OBJ_STEAM_UP_ITEM,6,  8, 0,
    OBJ_TARGET_ITEM,  9,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 8: FORTRESS CHAMBER (要塞の広間)
 * ========================================================================= */
static const uint8_t stage8_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,G,G,G,G,G,G,_,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,_,G,G,_,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,G,G,G,G,_,_,G,G,G,G,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,G,G,G,G,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage8_spawn[] = {
    OBJ_PLAYER,       1, 10, 1,
    OBJ_BG_ENEMY,     7,  2, 1,
    OBJ_BG_ENEMY,     9,  2, 4,
    OBJ_BG_ENEMY,     1,  4, 3,
    OBJ_BG_ENEMY,    14,  4, 2,
    OBJ_BG_ENEMY,     4,  6, 5,
    OBJ_BG_ENEMY,    11,  6, 4,
    OBJ_BG_ENEMY,     8,  8, 1,
    OBJ_ENEMY_HOPPER,14, 10, 8,
    OBJ_ENEMY_HELI,   4,  4, 2,
    OBJ_ENEMY_HELI,  11,  6, 2,
    OBJ_ENEMY_CRAWL,  7,  5, 0,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  2,  4, 0,
    OBJ_TARGET_ITEM, 13,  4, 0,
    OBJ_TARGET_ITEM,  5,  6, 0,
    OBJ_TARGET_ITEM, 10,  6, 0,
    OBJ_STEAM_UP_ITEM,7,  8, 0,
    OBJ_TARGET_ITEM, 14,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 9: STEPPING STONES (飛び石アリーナ)
 * ========================================================================= */
static const uint8_t stage9_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,_,_,G,G,G,G,_,_,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,_,_,G,G,G,_,_,G,G,G,_,_,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,_,_,G,G,G,G,_,_,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,_,_,G,G,G,_,_,G,G,G,_,_,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage9_spawn[] = {
    OBJ_PLAYER,       8, 10, 1,
    OBJ_BG_ENEMY,     2,  2, 1,
    OBJ_BG_ENEMY,     7,  2, 4,
    OBJ_BG_ENEMY,    13,  2, 0,
    OBJ_BG_ENEMY,     5,  4, 3,
    OBJ_BG_ENEMY,    10,  4, 2,
    OBJ_BG_ENEMY,     2,  6, 5,
    OBJ_BG_ENEMY,    13,  6, 4,
    OBJ_ENEMY_HOPPER, 2, 10, 8,
    OBJ_ENEMY_HOPPER,14, 10, 8,
    OBJ_ENEMY_HELI,   5,  4, 2,
    OBJ_ENEMY_CRAWL, 11,  3, 0,
    OBJ_TARGET_ITEM,  1,  2, 0,
    OBJ_TARGET_ITEM, 14,  2, 0,
    OBJ_TARGET_ITEM,  0,  4, 0,
    OBJ_TARGET_ITEM, 15,  4, 0,
    OBJ_TARGET_ITEM,  7,  6, 0,
    OBJ_STEAM_UP_ITEM,5,  8, 0,
    OBJ_TARGET_ITEM, 10,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 10: HOURGLASS (砂時計)
 * ========================================================================= */
static const uint8_t stage10_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,_,_,G,G,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,G,G,G,G,_,_,G,G,G,G,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,G,G,G,G,G,G,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,_,_,_,_,_,_,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage10_spawn[] = {
    OBJ_PLAYER,       7, 10, 1,
    OBJ_BG_ENEMY,     2,  2, 1,
    OBJ_BG_ENEMY,     5,  2, 3,
    OBJ_BG_ENEMY,    10,  2, 2,
    OBJ_BG_ENEMY,    13,  2, 4,
    OBJ_BG_ENEMY,     4,  4, 5,
    OBJ_BG_ENEMY,    11,  4, 0,
    OBJ_BG_ENEMY,     7,  6, 3,
    OBJ_ENEMY_HOPPER, 2, 10, 8,
    OBJ_ENEMY_HOPPER,13, 10, 8,
    OBJ_ENEMY_HELI,   8,  4, 2,
    OBJ_ENEMY_CRAWL,  3,  6, 0,
    OBJ_ENEMY_CRAWL, 12,  6, 1,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  3,  4, 0,
    OBJ_TARGET_ITEM, 12,  4, 0,
    OBJ_STEAM_UP_ITEM,1,  8, 0,
    OBJ_TARGET_ITEM, 14,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 11: ARENA RING (リングアリーナ)
 * ========================================================================= */
static const uint8_t stage11_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,_,_,_,_,_,_,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,_,G,G,G,G,_,_,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,_,_,_,_,_,_,_,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,_,_,G,G,_,_,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage11_spawn[] = {
    OBJ_PLAYER,       8, 10, 0,
    OBJ_BG_ENEMY,     1,  2, 1,
    OBJ_BG_ENEMY,    14,  2, 0,
    OBJ_BG_ENEMY,     1,  4, 3,
    OBJ_BG_ENEMY,     7,  4, 5,
    OBJ_BG_ENEMY,    14,  4, 2,
    OBJ_BG_ENEMY,     1,  6, 5,
    OBJ_BG_ENEMY,    14,  6, 4,
    OBJ_ENEMY_HOPPER, 3, 10, 8,
    OBJ_ENEMY_HOPPER,12, 10, 8,
    OBJ_ENEMY_HELI,   8,  2, 10,
    OBJ_ENEMY_CRAWL,  5,  4, 8,
    OBJ_ENEMY_CRAWL, 10,  4, 9,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  6,  4, 0,
    OBJ_TARGET_ITEM,  9,  4, 0,
    OBJ_STEAM_UP_ITEM,7,  8, 0,
    OBJ_TARGET_ITEM,  2,  8, 0,
    OBJ_TARGET_ITEM, 13,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 12: CASCADE FALLS (カスケード段差)
 * ========================================================================= */
static const uint8_t stage12_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,_,_,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,G,G,G,G,G,G,G,G,G,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,G,G,G,G,G,G,G,G,G,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,_,_,G,G,G,G,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage12_spawn[] = {
    OBJ_PLAYER,       1, 10, 1,
    OBJ_BG_ENEMY,     2,  2, 1,
    OBJ_BG_ENEMY,     6,  2, 4,
    OBJ_BG_ENEMY,    13,  2, 0,
    OBJ_BG_ENEMY,     4,  4, 3,
    OBJ_BG_ENEMY,     9,  4, 2,
    OBJ_BG_ENEMY,     6,  6, 5,
    OBJ_BG_ENEMY,    11,  6, 4,
    OBJ_BG_ENEMY,    10,  8, 1,
    OBJ_ENEMY_HOPPER,14, 10, 8,
    OBJ_ENEMY_HELI,   9,  2, 2,
    OBJ_ENEMY_HELI,   2,  6, 10,
    OBJ_ENEMY_CRAWL,  5,  3, 0,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  2,  4, 0,
    OBJ_TARGET_ITEM, 10,  4, 0,
    OBJ_TARGET_ITEM,  4,  6, 0,
    OBJ_STEAM_UP_ITEM,1,  8, 0,
    OBJ_TARGET_ITEM, 14,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 13: CROSSROAD (クロスロード)
 * ========================================================================= */
static const uint8_t stage13_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,G,G,G,G,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,G,G,G,G,G,G,G,G,G,G,G,G,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,_,_,G,G,G,G,_,_,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,G,G,G,G,_,_,_,_,G,G,G,G,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage13_spawn[] = {
    OBJ_PLAYER,       8, 10, 1,
    OBJ_BG_ENEMY,     1,  2, 1,
    OBJ_BG_ENEMY,     7,  2, 4,
    OBJ_BG_ENEMY,    14,  2, 0,
    OBJ_BG_ENEMY,     4,  4, 3,
    OBJ_BG_ENEMY,    11,  4, 2,
    OBJ_BG_ENEMY,     2,  6, 5,
    OBJ_BG_ENEMY,     8,  6, 1,
    OBJ_BG_ENEMY,    13,  6, 4,
    OBJ_ENEMY_HOPPER, 2, 10, 8,
    OBJ_ENEMY_HOPPER,14, 10, 8,
    OBJ_ENEMY_HELI,   5,  4, 2,
    OBJ_ENEMY_HELI,  11,  6, 10,
    OBJ_ENEMY_CRAWL,  7,  6, 0,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  2,  4, 0,
    OBJ_TARGET_ITEM, 13,  4, 0,
    OBJ_TARGET_ITEM,  1,  6, 0,
    OBJ_STEAM_UP_ITEM,4,  8, 0,
    OBJ_TARGET_ITEM, 11,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 14: GAUNTLET DECKS (大連鎖ガントレット)
 * ========================================================================= */
static const uint8_t stage14_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,G,G,G,G,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,_,_,G,G,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,G,G,G,G,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,_,_,_,_,G,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage14_spawn[] = {
    OBJ_PLAYER,       8, 10, 0,
    OBJ_BG_ENEMY,     2,  2, 1,
    OBJ_BG_ENEMY,     6,  2, 3,
    OBJ_BG_ENEMY,    10,  2, 2,
    OBJ_BG_ENEMY,    13,  2, 4,
    OBJ_BG_ENEMY,     1,  4, 5,
    OBJ_BG_ENEMY,    14,  4, 4,
    OBJ_BG_ENEMY,     4,  6, 1,
    OBJ_BG_ENEMY,    11,  6, 0,
    OBJ_BG_ENEMY,     3,  8, 3,
    OBJ_ENEMY_HOPPER, 1, 10, 8,
    OBJ_ENEMY_HOPPER,14, 10, 8,
    OBJ_ENEMY_HELI,   8,  4, 10,
    OBJ_ENEMY_CRAWL,  5,  5, 0,
    OBJ_ENEMY_CRAWL, 10,  5, 1,
    OBJ_TARGET_ITEM,  1,  2, 0,
    OBJ_TARGET_ITEM, 14,  2, 0,
    OBJ_TARGET_ITEM,  0,  4, 0,
    OBJ_TARGET_ITEM, 15,  4, 0,
    OBJ_TARGET_ITEM,  2,  6, 0,
    OBJ_STEAM_UP_ITEM,1,  8, 0,
    OBJ_TARGET_ITEM, 14,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 15: SKY PILLARS (空中ピラー)
 * ========================================================================= */
static const uint8_t stage15_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,G,G,G,_,_,G,G,G,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,_,_,G,G,G,G,_,_,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,G,G,_,_,G,G,_,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,G,G,G,_,_,G,G,_,_,G,G,G,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage15_spawn[] = {
    OBJ_PLAYER,       1, 10, 1,
    OBJ_BG_ENEMY,     1,  2, 1,
    OBJ_BG_ENEMY,     5,  2, 3,
    OBJ_BG_ENEMY,    10,  2, 2,
    OBJ_BG_ENEMY,    14,  2, 4,
    OBJ_BG_ENEMY,     2,  4, 5,
    OBJ_BG_ENEMY,     8,  4, 1,
    OBJ_BG_ENEMY,    13,  4, 4,
    OBJ_BG_ENEMY,     1,  6, 3,
    OBJ_BG_ENEMY,    14,  6, 2,
    OBJ_ENEMY_HOPPER, 8, 10, 8,
    OBJ_ENEMY_HOPPER,14, 10, 8,
    OBJ_ENEMY_HELI,   4,  4, 10,
    OBJ_ENEMY_HELI,  11,  6, 11,
    OBJ_ENEMY_CRAWL,  7,  6, 8,
    OBJ_ENEMY_CRAWL,  8,  6, 9,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  3,  4, 0,
    OBJ_TARGET_ITEM, 12,  4, 0,
    OBJ_STEAM_UP_ITEM,7,  8, 0,
    OBJ_TARGET_ITEM,  3,  8, 0,
    0xFF
};

/* =========================================================================
 * STAGE 16: FINAL STEAM CITADEL (最終決戦：大蒸気アリーナ)
 * ========================================================================= */
static const uint8_t stage16_bg[PUZZLE_BLOCKS_Y * PUZZLE_BLOCKS_X] = {
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,_,G,G,G,G,_,G,G,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,G,_,_,_,_,G,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,_,_,G,G,G,G,G,G,_,_,G,G,G,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    _,G,G,G,G,_,_,G,G,_,_,G,G,G,G,_,
    _,_,_,_,_,_,_,_,_,_,_,_,_,_,_,_,
    G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,G,
};
static const uint8_t stage16_spawn[] = {
    OBJ_PLAYER,       8, 10, 1,
    OBJ_BG_ENEMY,     1,  2, 1,
    OBJ_BG_ENEMY,     7,  2, 5,
    OBJ_BG_ENEMY,    14,  2, 4,
    OBJ_BG_ENEMY,     3,  4, 3,
    OBJ_BG_ENEMY,    12,  4, 2,
    OBJ_BG_ENEMY,     1,  6, 5,
    OBJ_BG_ENEMY,     8,  6, 3,
    OBJ_BG_ENEMY,    14,  6, 4,
    OBJ_BG_ENEMY,     2,  8, 1,
    OBJ_BG_ENEMY,    13,  8, 0,
    OBJ_ENEMY_HOPPER, 3, 10, 8,
    OBJ_ENEMY_HOPPER,12, 10, 8,
    OBJ_ENEMY_HELI,   5,  4, 10,
    OBJ_ENEMY_HELI,  10,  6, 11,
    OBJ_ENEMY_CRAWL,  4,  5, 8,
    OBJ_ENEMY_CRAWL, 11,  5, 9,
    OBJ_TARGET_ITEM,  0,  2, 0,
    OBJ_TARGET_ITEM, 15,  2, 0,
    OBJ_TARGET_ITEM,  2,  4, 0,
    OBJ_TARGET_ITEM, 13,  4, 0,
    OBJ_STEAM_UP_ITEM,7,  8, 0,
    OBJ_TARGET_ITEM,  3,  8, 0,
    0xFF
};

#undef _
#undef G

static const StageData g_stages[NUM_STAGES] = {
    { stage1_bg,  stage1_spawn,  60 },
    { stage2_bg,  stage2_spawn,  60 },
    { stage3_bg,  stage3_spawn,  60 },
    { stage4_bg,  stage4_spawn,  60 },
    { stage5_bg,  stage5_spawn,  60 },
    { stage6_bg,  stage6_spawn,  60 },
    { stage7_bg,  stage7_spawn,  60 },
    { stage8_bg,  stage8_spawn,  60 },
    { stage9_bg,  stage9_spawn,  65 },
    { stage10_bg, stage10_spawn, 65 },
    { stage11_bg, stage11_spawn, 55 },
    { stage12_bg, stage12_spawn, 55 },
    { stage13_bg, stage13_spawn, 55 },
    { stage14_bg, stage14_spawn, 55 },
    { stage15_bg, stage15_spawn, 50 },
    { stage16_bg, stage16_spawn, 50 },
};

#endif /* STAGE1_H */
