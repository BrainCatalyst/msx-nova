/**
 * enemy.c - Enemy AI Implementation
 */

#include "enemy.h"
#include "map.h"
#include "ui.h"
#include "sound.h"
#include "data/graphics.h"

static uint8_t s_enemy_tick = 0;

void enemies_init(void)
{
    s_enemy_tick = 0;
}

static void update_helicopter(Enemy *e)
{
    /* Helicopter Floating Drone:
     * Flies freely in mid-air without getting stuck in narrow girder gaps!
     *   - crawl_face != 0: Full-width horizontal patrol with gentle vertical bobbing
     *   - crawl_face == 0: Full-height vertical patrol (Y=2..9) with gentle horizontal sway */
    uint8_t wave = (s_enemy_tick >> 3) & 3;
    int8_t offset = (wave == 1) ? -2 : ((wave == 3) ? 2 : 0);

    if (e->crawl_face != 0) {
        if ((s_enemy_tick & 0x1F) == 0) {
            int8_t dy = (int8_t)e->y - (int8_t)g_ctx.player.by;
            int8_t dx = (int8_t)g_ctx.player.bx - (int8_t)e->x;
            if (dy >= -1 && dy <= 1) {
                if (dx >= 2) e->dir = DIR_RIGHT;
                else if (dx <= -2) e->dir = DIR_LEFT;
            }
        }
        int16_t abs_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px + ((e->dir == DIR_RIGHT) ? 1 : -1);
        if (abs_px <= 0) {
            abs_px = 0;
            e->dir = DIR_RIGHT;
        } else if (abs_px >= (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE) {
            abs_px = (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE;
            e->dir = DIR_LEFT;
        }
        e->x = (uint8_t)((uint16_t)abs_px >> 4);
        e->px = (int8_t)(abs_px & 15);
        e->py = offset;
    } else {
        int16_t abs_py = (int16_t)e->y * BLOCK_PIXEL_SIZE + e->py + ((e->dir == DIR_DOWN || e->dir == DIR_RIGHT) ? 1 : -1);
        if (abs_py <= 2 * BLOCK_PIXEL_SIZE) {
            abs_py = 2 * BLOCK_PIXEL_SIZE;
            e->dir = DIR_DOWN;
        } else if (abs_py >= 10 * BLOCK_PIXEL_SIZE) {
            abs_py = 10 * BLOCK_PIXEL_SIZE;
            e->dir = DIR_UP;
        }
        e->y = (uint8_t)((uint16_t)abs_py >> 4);
        e->py = (int8_t)(abs_py & 15);
        e->px = offset;
    }
}

static void update_wall_crawler(Enemy *e)
{
    /* Vertical Ambush Spider: scuttles horizontally at top/bottom, then climbs/drops vertically! */
    if (e->dir != DIR_UP && e->dir != DIR_DOWN) {
        e->dir = DIR_DOWN;
    }

    /* Horizontal scuttle phase after reaching top or bottom */
    if (e->crawl_face > 0) {
        e->crawl_face--;
        int8_t hdir = (e->speed == 0) ? 1 : -1;
        int16_t next_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px + hdir;
        if (next_px < 0) {
            next_px = 0;
            e->speed = 0;
        } else if (next_px > (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE) {
            next_px = (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE;
            e->speed = 1;
        } else {
            uint8_t check_bx = (hdir > 0) ? (uint8_t)((uint16_t)(next_px + 15) >> 4)
                                          : (uint8_t)((uint16_t)next_px >> 4);
            if (map_is_solid(check_bx, e->y)) {
                next_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px;
                e->speed = (hdir > 0) ? 1 : 0;
            }
        }
        e->x = (uint8_t)((uint16_t)next_px >> 4);
        e->px = (int8_t)(next_px & 15);
        return;
    }

    int8_t dx = (int8_t)e->x - (int8_t)g_ctx.player.bx;
    if (dx < 0) dx = -dx;
    bool ambush = (e->dir == DIR_DOWN && dx <= 2 && g_ctx.player.by >= e->y);
    int8_t vstep = ambush ? 2 : 1;

    int16_t next_py = (int16_t)e->y * BLOCK_PIXEL_SIZE + e->py;
    if (e->dir == DIR_DOWN) {
        next_py += vstep;
        uint8_t foot_by = (uint8_t)((uint16_t)(next_py + 15) >> 4);
        if (foot_by >= PUZZLE_BLOCKS_Y - 1) {
            next_py = (int16_t)(PUZZLE_BLOCKS_Y - 2) * BLOCK_PIXEL_SIZE;
            e->dir = DIR_UP;
            e->speed = (g_ctx.player.bx < e->x) ? 1 : 0; /* Scuttle toward player! */
            e->crawl_face = 24;
        } else if (map_is_solid(e->x, foot_by)) {
            int16_t surf_py = (int16_t)foot_by * BLOCK_PIXEL_SIZE;
            if (g_ctx.is_sweep_stage && foot_by >= 3 && foot_by <= 9 && (foot_by & 1)) {
                surf_py += 8;
            }
            if (next_py + 15 >= surf_py) {
                next_py = surf_py - 16;
                e->dir = DIR_UP;
                e->speed = (g_ctx.player.bx < e->x) ? 1 : 0;
                e->crawl_face = 24;
            }
        }
    } else {
        next_py -= 1;
        if (next_py <= 2 * BLOCK_PIXEL_SIZE) {
            next_py = 2 * BLOCK_PIXEL_SIZE;
            e->dir = DIR_DOWN;
            e->speed = (g_ctx.player.bx < e->x) ? 1 : 0;
            e->crawl_face = 24;
        } else {
            uint8_t head_by = (uint8_t)((uint16_t)next_py >> 4);
            if (map_is_solid(e->x, head_by)) {
                int16_t bot_py = (int16_t)(head_by + 1) * BLOCK_PIXEL_SIZE;
                if (next_py < bot_py) {
                    next_py = bot_py;
                    e->dir = DIR_DOWN;
                    e->speed = (g_ctx.player.bx < e->x) ? 1 : 0;
                    e->crawl_face = 24;
                }
            }
        }
    }

    e->y = (uint8_t)((uint16_t)next_py >> 4);
    e->py = (int8_t)(next_py & 15);
}

#if 0
static void spawn_drop_item(uint8_t bx, uint8_t by)
{
    if (bx >= PUZZLE_BLOCKS_X || by >= PUZZLE_BLOCKS_Y) return;
    if (map_is_solid(bx, by)) return;

    for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
        if (g_ctx.items[i].active && !g_ctx.items[i].collected &&
            g_ctx.items[i].x == bx && g_ctx.items[i].y == by) {
            return;
        }
    }

    uint8_t slot = 0xFF;
    if (g_ctx.item_count < MAX_ITEMS) {
        slot = g_ctx.item_count++;
    } else {
        for (uint8_t i = 0; i < MAX_ITEMS; ++i) {
            if (g_ctx.items[i].collected || !g_ctx.items[i].active) {
                slot = i;
                break;
            }
        }
    }
    if (slot != 0xFF) {
        GameItem *it = &g_ctx.items[slot];
        it->x = bx;
        it->y = by;
        it->type = OBJ_TARGET_ITEM;
        it->amount = 1;
        it->collected = false;
        it->active = true;
        map_redraw_cell(bx, by);
    }
}
#endif

static void update_hopper(Enemy *e)
{
    /* Jumping Sprite Enemy: hops across platforms & changes floors! */
    int16_t abs_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px;
    int16_t abs_py = (int16_t)e->y * BLOCK_PIXEL_SIZE + e->py;

    /* 1. Horizontal movement */
    int8_t h_step = (e->dir == DIR_RIGHT) ? 1 : -1;
    int16_t next_px = abs_px + h_step;
    uint8_t check_bx = (h_step > 0) ? (uint8_t)((uint16_t)(next_px + 14) >> 4) : (uint8_t)((uint16_t)(next_px + 1) >> 4);
    uint8_t cur_by = (uint8_t)((uint16_t)(abs_py + 8) >> 4);

    if (next_px < 0 || next_px > (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE || map_is_wall(check_bx, cur_by)) {
        e->dir = (e->dir == DIR_RIGHT) ? DIR_LEFT : DIR_RIGHT;
    } else {
        abs_px = next_px;
    }

    /* Landing crouch pause before next leap (gives readable rhythm!) */
    if (e->crawl_face > 0) {
        e->crawl_face--;
        if (e->crawl_face == 0) {
            if (((s_enemy_tick + e->x) & 3) != 0 || g_ctx.player.by < e->y) {
                e->vy = (e->speed > 0 && g_ctx.player.by < e->y) ? -11 : -9;
            } else {
                e->vy = -6;
            }
        }
        return;
    }

    /* 2. Vertical gravity & jumping (one-way platforms!) */
    e->vy += 1;
    if (e->vy > 5) e->vy = 5;
    int16_t next_py = abs_py + e->vy;

    if (e->vy > 0) {
        uint8_t foot_by = (uint8_t)((uint16_t)(next_py + 15) >> 4);
        uint8_t bx_l = (uint8_t)((uint16_t)(abs_px + 2) >> 4);
        uint8_t bx_r = (uint8_t)((uint16_t)(abs_px + 13) >> 4);
        if (foot_by < PUZZLE_BLOCKS_Y &&
            (foot_by == PUZZLE_BLOCKS_Y - 1 || g_ctx.player.by <= e->y) &&
            (map_is_solid(bx_l, foot_by) || map_is_solid(bx_r, foot_by))) {
            int16_t surf_py = (int16_t)foot_by * BLOCK_PIXEL_SIZE;
            if (g_ctx.is_sweep_stage && foot_by >= 3 && foot_by <= 9 && (foot_by & 1)) {
                surf_py += 8;
            }
            if ((abs_py + 15) < surf_py && (next_py + 15) >= surf_py) {
                next_py = surf_py - 16;
                e->vy = 0;
                e->crawl_face = 10; /* Pause 10 ticks on landing before jumping! */
            }
        }
    } else if (e->vy < 0) {
        uint8_t head_by = (uint8_t)((uint16_t)next_py >> 4);
        uint8_t bx_l = (uint8_t)((uint16_t)(abs_px + 2) >> 4);
        uint8_t bx_r = (uint8_t)((uint16_t)(abs_px + 13) >> 4);
        if (next_py < 16 || map_is_wall(bx_l, head_by) || map_is_wall(bx_r, head_by)) {
            next_py = (int16_t)(head_by + 1) * BLOCK_PIXEL_SIZE;
            e->vy = 0;
        }
    }

    if (next_py > 10 * 16) {
        next_py = 10 * 16;
        e->vy = 0;
        e->crawl_face = 10;
    }

    e->x = (uint8_t)((uint16_t)abs_px >> 4);
    e->px = (int8_t)(abs_px & 15);
    e->y = (uint8_t)((uint16_t)next_py >> 4);
    e->py = (int8_t)(next_py & 15);
}

static uint16_t calc_chain_score(BgEnemy *be)
{
    be->combo++;
    uint8_t shift = (be->combo > 4) ? 4 : be->combo;
    return (uint16_t)250 << shift; /* 500 (2x), 1000 (4x), 2000 (8x), 4000 (16x) */
}

static void check_rolling_hits(BgEnemy *be, uint8_t self_idx, uint8_t check_x, uint8_t check_y)
{
    /* Crush any other BG enemies on the checked cell (chain multiplier!) */
    for (uint8_t j = 0; j < g_ctx.bg_enemy_count; ++j) {
        if (self_idx == j) continue;
        BgEnemy *other = &g_ctx.bg_enemies[j];
        if (other->state != BGE_NONE && other->x == check_x && other->y == check_y) {
            other->state = BGE_NONE;
            g_ctx.score += calc_chain_score(be);
            sound_play_se(SE_ENGINE_START);
            ui_update_status();
        }
    }

    /* Crush any Sprite enemies overlapping the ball (pixel AABB + chain multiplier!) */
    int16_t bx_px = (int16_t)check_x * BLOCK_PIXEL_SIZE + 8;
    int16_t by_px = (int16_t)check_y * BLOCK_PIXEL_SIZE + 8;
    for (uint8_t k = 0; k < g_ctx.enemy_count; ++k) {
        Enemy *se = &g_ctx.enemies[k];
        if (!se->active) continue;
        int16_t ex_px = (int16_t)se->x * BLOCK_PIXEL_SIZE + se->px + 8;
        int16_t ey_px = (int16_t)se->y * BLOCK_PIXEL_SIZE + se->py + 8;
        int16_t dx = bx_px - ex_px;
        int16_t dy = by_px - ey_px;
        if (dx < 0) dx = -dx;
        if (dy < 0) dy = -dy;
        if (dx < 14 && dy < 14) {
            se->active = false;
            g_ctx.score += calc_chain_score(be);
            sound_play_se(SE_ENGINE_START);
            ui_update_status();
        }
    }
}

void bg_enemies_update(void)
{
    for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
        BgEnemy *be = &g_ctx.bg_enemies[i];
        if (be->state == BGE_NONE) continue;

        if (be->state == BGE_TRAPPED) {
            if (g_ctx.hard_mode) {
                if (be->timer > 0) {
                    be->timer--;
                } else {
                    /* Break free and evolve into fast Armored type in HARD mode! */
                    be->state = BGE_WALK;
                    be->kind = 2;
                    be->fast = true;
                    be->timer = 0;
                    map_redraw_cell(be->x, be->y);
                }
            }
            continue;
        }

        if (be->state == BGE_ROLLING) {
            /* Always check hits EVERY frame so fast-moving enemies never slip through! */
            check_rolling_hits(be, i, be->x, be->y);

            be->timer++;
            if (be->timer < 3) continue;
            be->timer = 0;

            uint8_t old_x = be->x;
            uint8_t old_y = be->y;

            if (!be->fast) {
                /* Horizontal travel in kicked direction regardless of gaps */
                int8_t nx = (be->dir == DIR_RIGHT) ? (int8_t)be->x + 1 : (int8_t)be->x - 1;
                if (nx < 0 || nx >= PUZZLE_BLOCKS_X || map_is_wall((uint8_t)nx, be->y)) {
                    /* Reached screen edge/wall: start dropping if space below, else disappear */
                    if (be->y >= 10 || map_is_wall(be->x, be->y + 1)) {
                        be->state = BGE_NONE;
                        sound_play_se(SE_SWITCH);
                        map_redraw_cell(old_x, old_y);
                        continue;
                    }
                    be->fast = true; /* Edge-drop mode */
                    be->y++;
                    map_redraw_cell(old_x, old_y);
                    map_redraw_cell(be->x, be->y);
                } else {
                    be->x = (uint8_t)nx;
                    map_redraw_cell(old_x, old_y);
                    map_redraw_cell(be->x, be->y);
                }
            } else {
                /* Dropping vertically along screen edge until hitting bottom floor */
                if (be->y >= 10 || map_is_wall(be->x, be->y + 1)) {
                    be->state = BGE_NONE;
                    sound_play_se(SE_SWITCH);
                    map_redraw_cell(old_x, old_y);
                    continue;
                }
                be->y++;
                map_redraw_cell(old_x, old_y);
                map_redraw_cell(be->x, be->y);
            }

            /* Check both old and new cell after stepping to prevent head-on pass-through */
            check_rolling_hits(be, i, old_x, old_y);
            check_rolling_hits(be, i, be->x, be->y);
            continue;
        }

        /* BGE_WALK: Patrol horizontally on the same floor with kind-based AI */
        uint8_t interval = (be->kind == 2) ? 12 : 18;
        if (be->fast) {
            interval = 8;
        }
        if (be->kind >= 1 && be->y == g_ctx.player.by) {
            /* Charger & Armored: accelerate and turn toward player on the same floor! */
            interval = (be->kind == 2) ? 7 : 8;
            if (g_ctx.player.bx > be->x) be->dir = DIR_RIGHT;
            else if (g_ctx.player.bx < be->x) be->dir = DIR_LEFT;
        }
        if (g_ctx.current_stage >= 11) {
            interval -= (interval >> 2);
        }
        if (g_ctx.time_left <= 5) {
            interval >>= 2;
        } else if (g_ctx.hurry_up) {
            interval >>= 1;
        }
        if (interval < 3) interval = 3;

        be->timer++;
        if (be->timer < interval) {
            if (((s_enemy_tick + i) & 7) == 0) {
                map_redraw_cell(be->x, be->y); /* Staggered walk frame animation */
            }
            continue;
        }
        be->timer = 0;

        uint8_t old_x = be->x;
        int8_t nx = (be->dir == DIR_RIGHT) ? (int8_t)be->x + 1 : (int8_t)be->x - 1;
        bool has_floor = (be->y + 1 < PUZZLE_BLOCKS_Y) && map_is_solid((uint8_t)nx, be->y + 1);
        if (nx < 0 || nx >= PUZZLE_BLOCKS_X || map_is_wall((uint8_t)nx, be->y) || !has_floor) {
            be->dir = (be->dir == DIR_RIGHT) ? DIR_LEFT : DIR_RIGHT;
            map_redraw_cell(be->x, be->y);
        } else {
            be->x = (uint8_t)nx;
            map_redraw_cell(old_x, be->y);
            map_redraw_cell(be->x, be->y);
        }
    }
}

void enemies_update_ai(void)
{
    s_enemy_tick++;

    for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
        Enemy *e = &g_ctx.enemies[i];
        if (!e->active) continue;

        if (e->stun_timer > 0) {
            e->stun_timer--;
            continue;
        }

        if (e->type == OBJ_ENEMY_HOPPER) {
            if (g_ctx.time_left <= 5) {
                update_hopper(e);
                update_hopper(e);
            } else if (((s_enemy_tick + i) & 1) == 0 || e->speed > 0 || g_ctx.hurry_up) {
                update_hopper(e);
            }
            continue;
        }

        /* Speed modes:
         * <=10s (hurry_up): Stage 1 speedup (+1 tier)
         * <=5s: Stage 2 speedup (max speed, 2 steps/frame) */
        uint8_t spd = e->speed;
        if (g_ctx.time_left <= 5) {
            spd = 2;
        } else if (g_ctx.hurry_up && spd == 0) {
            spd = 1;
        }

        if (spd == 0 && ((s_enemy_tick + i) & 1) != 0) {
            continue;
        }

        uint8_t steps = (spd >= 2) ? 2 : 1;
        for (uint8_t s = 0; s < steps; ++s) {
            if (e->type == OBJ_ENEMY_CRAWL) {
                update_wall_crawler(e);
            } else if (e->type == OBJ_ENEMY_HELI) {
                update_helicopter(e);
            }
        }
    }
}

void enemies_render_sprites(SpriteAttr *out_sprites, uint8_t *inout_count)
{
    uint8_t idx = *inout_count;
    uint8_t n = g_ctx.enemy_count;
    if (n == 0) return;

    /* Rotate enemy sprite order each frame so MSX1 4-sprites-per-line limit
     * never permanently hides an enemy when Player + 4 Enemies share a row! */
    for (uint8_t k = 0; k < n; ++k) {
        uint8_t i = (k + s_enemy_tick) % n;
        Enemy *e = &g_ctx.enemies[i];
        if (!e->active || idx >= 31) continue;

        uint8_t sx = (uint8_t)(e->x * BLOCK_PIXEL_SIZE + e->px);
        uint8_t sy = (uint8_t)(e->y * BLOCK_PIXEL_SIZE + e->py) - 1;

        out_sprites[idx].x = sx;
        out_sprites[idx].y = sy;

        uint8_t fast_f = (s_enemy_tick >> 1) & 1;
        uint8_t col = COLOR_LIGHT_RED;

        if (e->type == OBJ_ENEMY_HOPPER) {
            out_sprites[idx].pattern = (e->dir == DIR_RIGHT) ? SPRITE_PAT_RAT_R(fast_f) : SPRITE_PAT_RAT_L(fast_f);
            col = (e->speed > 0 || g_ctx.hurry_up) ? COLOR_LIGHT_RED : COLOR_LIGHT_YELLOW;
        } else {
            out_sprites[idx].pattern = SPRITE_PAT_HELI(fast_f);
            if (e->type == OBJ_ENEMY_HELI) {
                col = (e->speed > 0 || g_ctx.hurry_up) ? COLOR_LIGHT_YELLOW : COLOR_CYAN;
            } else {
                col = COLOR_MAGENTA; /* Ambush/Crawler Drone */
            }
        }

        if (e->stun_timer > 0) {
            col = (s_enemy_tick & 4) ? COLOR_CYAN : COLOR_WHITE;
        }
        out_sprites[idx].color = col;
        idx++;
    }

    *inout_count = idx;
}
