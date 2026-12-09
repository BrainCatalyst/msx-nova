/**
 * map.c - Sweep Action Map Collision, Redraw & Stage Loader
 */

#include "map.h"
#include "vdp.h"
#include "data/graphics.h"

static uint8_t s_anim_tick = 0;

bool map_is_solid(uint8_t bx, uint8_t by)
{
    if (bx >= PUZZLE_BLOCKS_X || by >= PUZZLE_BLOCKS_Y) return true;
    return (g_ctx.grid[by][bx] == MAP_GIRDER);
}

bool map_is_wall(uint8_t bx, uint8_t by)
{
    return (bx >= PUZZLE_BLOCKS_X || by >= PUZZLE_BLOCKS_Y);
}

bool map_is_enemy_at(uint8_t bx, uint8_t by)
{
    for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
        if (g_ctx.enemies[i].active && g_ctx.enemies[i].x == bx && g_ctx.enemies[i].y == by) {
            return true;
        }
    }
    return false;
}

void map_update_animations(void)
{
    s_anim_tick++;
}

static void put_sweep_2x2(uint8_t bx, uint8_t by, uint8_t base_tile_id)
{
    uint8_t cx = bx * 2;
    uint8_t cy = by * 2;
    if (g_ctx.is_sweep_stage && by >= 2 && by <= 8 && !(by & 1)) {
        cy++;
    }
    vdp_put_char(cx,     cy,     base_tile_id);
    vdp_put_char(cx + 1, cy,     base_tile_id + 1);
    vdp_put_char(cx,     cy + 1, base_tile_id + 2);
    vdp_put_char(cx + 1, cy + 1, base_tile_id + 3);
}

static bool is_breath_cell(uint8_t bx, uint8_t by)
{
    if (g_ctx.breath_timer == 0 || g_ctx.breath_bx == 0xFF || g_ctx.breath_by != by) return false;
    int8_t diff = (int8_t)bx - (int8_t)g_ctx.breath_bx;
    if (g_ctx.breath_dir != DIR_RIGHT) diff = -diff;
    return (diff >= 0 && (uint8_t)diff < g_ctx.breath_len);
}

static bool cell_has_fg_obj(uint8_t bx, uint8_t by)
{
    if (is_breath_cell(bx, by)) {
        return true;
    }
    for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
        if (g_ctx.bg_enemies[i].state != BGE_NONE &&
            g_ctx.bg_enemies[i].x == bx && g_ctx.bg_enemies[i].y == by) {
            return true;
        }
    }
    for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
        if (g_ctx.items[i].active && !g_ctx.items[i].collected &&
            g_ctx.items[i].x == bx && g_ctx.items[i].y == by) {
            return true;
        }
    }
    return false;
}

void map_redraw_cell(uint8_t bx, uint8_t by)
{
    if (bx >= PUZZLE_BLOCKS_X || by >= PUZZLE_BLOCKS_Y) return;

    /* Check active Steam Breath Attack overlay */
    if (is_breath_cell(bx, by)) {
        put_sweep_2x2(bx, by, (g_ctx.breath_dir == DIR_RIGHT) ? TILE_JET_R_ON : TILE_JET_L_ON);
        return;
    }

    /* Check BG Character-based Enemy / Trapped Steam Ball */
    for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
        BgEnemy *be = &g_ctx.bg_enemies[i];
        if (be->state != BGE_NONE && be->x == bx && be->y == by) {
            static const uint8_t s_bge_tiles[3][2] = {
                { TILE_BG_ENEMY_A,   TILE_BG_ENEMY_B },
                { TILE_BG_CHARGER_A, TILE_BG_CHARGER_B },
                { TILE_BG_ARMOR_A,   TILE_BG_ARMOR_B }
            };
            uint8_t btile = (be->state == BGE_WALK)
                ? s_bge_tiles[be->kind % 3][(s_anim_tick & 8) ? 1 : 0]
                : TILE_STEAM_BALL;
            put_sweep_2x2(bx, by, btile);
            return;
        }
    }

    /* Check collectible items */
    for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
        if (g_ctx.items[i].active && !g_ctx.items[i].collected &&
            g_ctx.items[i].x == bx && g_ctx.items[i].y == by) {
            uint8_t itile = (g_ctx.items[i].type == OBJ_STEAM_UP_ITEM) ? TILE_STEAM_UP_ITEM : TILE_TARGET_ITEM;
            put_sweep_2x2(bx, by, itile);
            return;
        }
    }

    uint8_t tile = g_ctx.grid[by][bx];

    /* Protect Top 2-row HUD area (STAGE / SCORE / REST / TIME) */
    if (by == 0 && bx <= 12 && tile == MAP_EMPTY) {
        return;
    }

    if (tile == MAP_GIRDER) {
        uint8_t cx = bx * 2;
        uint8_t cy = by * 2;
        if (g_ctx.is_sweep_stage && by >= 3 && by <= 9 && (by & 1)) {
            if (!cell_has_fg_obj(bx, by - 1)) {
                vdp_put_char(cx,     cy,     TILE_EMPTY);
                vdp_put_char(cx + 1, cy,     TILE_EMPTY);
            } else {
                map_redraw_cell(bx, by - 1);
            }
            vdp_put_char(cx,     cy + 1, TILE_GIRDER);
            vdp_put_char(cx + 1, cy + 1, TILE_GIRDER);
            return;
        }
        vdp_put_char(cx,     cy,     TILE_GIRDER);
        vdp_put_char(cx + 1, cy,     TILE_GIRDER);
        vdp_put_char(cx,     cy + 1, TILE_EMPTY);
        vdp_put_char(cx + 1, cy + 1, TILE_EMPTY);
        return;
    }

    put_sweep_2x2(bx, by, TILE_EMPTY);
}

void map_clear_breath(void)
{
    uint8_t bx = g_ctx.breath_bx;
    uint8_t len = g_ctx.breath_len;
    uint8_t by = g_ctx.breath_by;
    uint8_t dir = g_ctx.breath_dir;
    g_ctx.breath_timer = 0;
    g_ctx.breath_bx = 0xFF;
    g_ctx.breath_len = 0;
    if (bx != 0xFF) {
        int8_t d = (dir == DIR_RIGHT) ? 1 : -1;
        for (uint8_t i = 0; i < len; ++i) {
            map_redraw_cell((uint8_t)((int8_t)bx + d * (int8_t)i), by);
        }
    }
}

void map_load_stage(const StageData *stage)
{
    g_ctx.block_count = 0;
    g_ctx.item_count = 0;
    g_ctx.enemy_count = 0;
    g_ctx.bg_enemy_count = 0;
    g_ctx.is_sweep_stage = false;
    g_ctx.breath_timer = 0;
    g_ctx.breath_bx = 0xFF;
    g_ctx.breath_len = 0;
    g_ctx.breath_range = 2;
    g_ctx.targets_collected = 0;
    g_ctx.targets_total = 0;
    g_ctx.time_left = stage->time_limit ? stage->time_limit : STAGE_TIME_LIMIT;
    g_ctx.time_tick = 0;
    g_ctx.hurry_up  = false;
    g_ctx.door_open = false;
    g_ctx.potion_timer = 0;

    /* 1. Copy 192 bytes static background into runtime grid */
    for (uint8_t y = 0; y < PUZZLE_BLOCKS_Y; ++y) {
        for (uint8_t x = 0; x < PUZZLE_BLOCKS_X; ++x) {
            g_ctx.grid[y][x] = stage->bg_map[(y * PUZZLE_BLOCKS_X) + x];
        }
    }

    /* 2. Parse dynamic spawn list: [Type, X, Y, Param] */
    const uint8_t *p = stage->spawn_data;
    while (*p != 0xFF) {
        uint8_t type = *p++;
        uint8_t x = *p++;
        uint8_t y = *p++;
        uint8_t param = *p++;

        if (type == OBJ_PLAYER) {
            g_ctx.player.bx = x;
            g_ctx.player.by = y;
            g_ctx.player.px = (int16_t)x * BLOCK_PIXEL_SIZE;
            g_ctx.player.py = (int16_t)y * BLOCK_PIXEL_SIZE;
            g_ctx.player.dir = (param == 0) ? DIR_LEFT : DIR_RIGHT;
            g_ctx.player.vx = 0;
            g_ctx.player.vy = 0;
            g_ctx.player.state = PSTATE_NORMAL;
            g_ctx.player.is_grounded = true;
        } else if (type == OBJ_TARGET_ITEM || type == OBJ_STEAM_UP_ITEM) {
            if (g_ctx.item_count < MAX_ITEMS) {
                GameItem *it = &g_ctx.items[g_ctx.item_count++];
                it->x = x;
                it->y = y;
                it->type = type;
                it->amount = param ? param : 1;
                it->collected = false;
                it->active = true;
                if (type == OBJ_TARGET_ITEM) {
                    g_ctx.targets_total++;
                }
            }
        } else if (type == OBJ_BG_ENEMY) {
            g_ctx.is_sweep_stage = true;
            if (g_ctx.bg_enemy_count < MAX_BG_ENEMIES) {
                BgEnemy *be = &g_ctx.bg_enemies[g_ctx.bg_enemy_count++];
                be->x = x;
                be->y = y;
                be->dir = (param & 1) ? DIR_RIGHT : DIR_LEFT;
                be->state = BGE_WALK;
                be->kind = (param >> 1) & 3;
                be->timer = (uint8_t)(g_ctx.bg_enemy_count * 3);
                be->combo = 0;
                be->fast = false;
            }
        } else if (type == OBJ_ENEMY_CRAWL || type == OBJ_ENEMY_HELI || type == OBJ_ENEMY_HOPPER) {
            if (type == OBJ_ENEMY_HOPPER) g_ctx.is_sweep_stage = true;
            if (g_ctx.enemy_count < MAX_ENEMIES) {
                Enemy *e = &g_ctx.enemies[g_ctx.enemy_count++];
                e->type = type;
                e->x = x;
                e->y = y;
                e->px = 0;
                e->py = 0;
                e->vy = 0;
                e->dir = (param & 1) ? DIR_RIGHT : DIR_LEFT;
                e->crawl_face = (Direction)((param >> 1) & 3);
                e->speed = (param >> 3) & 3;
                e->stun_timer = 0;
                e->active = true;
            }
        }
    }

    for (uint8_t y = 0; y < PUZZLE_BLOCKS_Y; ++y) {
        for (uint8_t x = 0; x < PUZZLE_BLOCKS_X; ++x) {
            map_redraw_cell(x, y);
        }
    }
}
