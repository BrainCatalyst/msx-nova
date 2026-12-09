#include "games/g1_sidescroll.h"
#include "core/vdp_core.h"
#include "core/tile_pool.h"
#include "core/math_input.h"
#include "core/psg_driver.h"
#include "assets_g1.h"

extern union { G1Workspace g1; uint8_t raw[7936]; } ws;
#define g1 (ws.g1)

/* World 1-1 Tile IDs in Bank 0..2 */
#define T_SKY      0x00
#define T_GROUND   0x40
#define T_BRICK    0x41
#define T_QBLOCK   0x42
#define T_EMPTY    0x43
#define T_PIPE_L   0x44
#define T_PIPE_R   0x45
#define T_UG_BRICK 0x46
#define T_POLE     0x47
#define T_COIN_BG  0x48

static const PreshiftedBgSprite GOOMBA_BG_SPR = {
    3, 2,
    { G1_GOOMBA_PGT_S0, G1_GOOMBA_PGT_S1, G1_GOOMBA_PGT_S2, G1_GOOMBA_PGT_S3,
      G1_GOOMBA_PGT_S4, G1_GOOMBA_PGT_S5, G1_GOOMBA_PGT_S6, G1_GOOMBA_PGT_S7 },
    { G1_GOOMBA_CT, G1_GOOMBA_CT, G1_GOOMBA_CT, G1_GOOMBA_CT,
      G1_GOOMBA_CT, G1_GOOMBA_CT, G1_GOOMBA_CT, G1_GOOMBA_CT }
};

static const PreshiftedBgSprite KOOPA_BG_SPR = {
    3, 2,
    { G1_KOOPA_PGT_S0, G1_KOOPA_PGT_S1, G1_KOOPA_PGT_S2, G1_KOOPA_PGT_S3,
      G1_KOOPA_PGT_S4, G1_KOOPA_PGT_S5, G1_KOOPA_PGT_S6, G1_KOOPA_PGT_S7 },
    { G1_KOOPA_CT, G1_KOOPA_CT, G1_KOOPA_CT, G1_KOOPA_CT,
      G1_KOOPA_CT, G1_KOOPA_CT, G1_KOOPA_CT, G1_KOOPA_CT }
};

/* Static World 1-1 Pipes (x, height) */
static const uint8_t PIPE_DATA[6][3] = {
    { 28, 2, 0 }, { 38, 3, 0 }, { 46, 4, 0 },
    { 57, 4, 1 }, /* Warp pipe */
    { 163, 2, 0 }, { 179, 2, 0 }
};

static uint8_t is_gap_col(uint16_t tx) {
    if (tx >= 69 && tx <= 70) return 1;
    if (tx >= 86 && tx <= 88) return 1;
    if (tx >= 153 && tx <= 154) return 1;
    return 0;
}

static void g1_init_blocks(void) {
    static const uint8_t blk_def[26][3] = {
        {16,9,0}, {20,9,3}, {21,9,1}, {22,9,3}, {23,9,0}, {24,9,3}, {22,5,0},
        {64,8,2}, /* Hidden 1UP */
        {77,9,3}, {78,9,1}, {79,9,3}, {80,5,3}, {91,5,3},
        {94,9,5}, /* 10-coin brick */
        {100,9,3}, {101,9,4}, /* Star brick */
        {106,9,0}, {109,9,0}, {109,5,1}, {112,9,0},
        {129,5,0}, {130,5,0}, {168,9,3}, {169,9,3}, {170,9,0}, {171,9,3}
    };
    uint8_t i;
    for (i = 0; i < G1_MAX_BLOCKS; i++) {
        if (i < 26) {
            g1.blocks[i].x_tile = blk_def[i][0];
            g1.blocks[i].y_tile = blk_def[i][1];
            g1.blocks[i].kind = blk_def[i][2];
            g1.blocks[i].hits_left = (blk_def[i][2] == 5) ? 10 : 1;
            g1.blocks[i].timer = 0;
        } else {
            g1.blocks[i].kind = 6;
            g1.blocks[i].x_tile = 255;
        }
    }
}

static void g1_init_enemies(void) {
    static const uint8_t en_def[17][3] = {
        {22,13,0}, {40,13,0}, {51,13,0}, {52,13,0},
        {80,5,0},  {82,5,0},  {97,13,0}, {98,13,0},
        {107,13,1}, /* Koopa */
        {114,13,0},{115,13,0},{124,13,0},{125,13,0},
        {128,13,0},{129,13,0},{174,13,0},{175,13,0}
    };
    uint8_t i;
    for (i = 0; i < G1_MAX_ENEMIES; i++) {
        if (i < 17) {
            g1.entities[i].x = INT_TO_FX((int16_t)en_def[i][0] * 8);
            g1.entities[i].y = INT_TO_FX((int16_t)en_def[i][1] * 8);
            g1.entities[i].vx = -8; /* -0.5 px/f */
            g1.entities[i].vy = 0;
            g1.entities[i].type = en_def[i][2];
            g1.entities[i].active = 1;
            g1.entities[i].state = 0;
            g1.entities[i].dir = -1;
        } else {
            g1.entities[i].active = 0;
        }
    }
}

static uint8_t g1_tile_at(uint16_t tx, uint8_t ty) {
    uint8_t i;
    if (g1.in_underground) {
        if (ty >= 21 || ty == 2 || tx == 0 || tx == 31) return T_UG_BRICK;
        if (ty >= 12 && ty <= 14 && tx >= 8 && tx <= 18) return T_COIN_BG;
        return T_SKY;
    }
    if (ty >= 20 && !is_gap_col(tx)) return T_GROUND;
    for (i = 0; i < 6; i++) {
        uint8_t px = PIPE_DATA[i][0];
        uint8_t ph = PIPE_DATA[i][1];
        if (tx == px || tx == (uint16_t)(px + 1)) {
            if (ty >= (uint8_t)(20 - ph * 2) && ty < 20) {
                return (tx == px) ? T_PIPE_L : T_PIPE_R;
            }
        }
    }
    if (tx == G1_GOAL_X_TILES && ty >= 10 && ty < 20) return T_POLE;
    for (i = 0; i < G1_MAX_BLOCKS; i++) {
        if (g1.blocks[i].x_tile == tx && g1.blocks[i].y_tile == ty) {
            if (g1.blocks[i].kind == 2) return T_SKY; /* Hidden 1UP until hit */
            if (g1.blocks[i].kind == 6) return T_EMPTY;
            if (g1.blocks[i].kind <= 1) return T_QBLOCK;
            return T_BRICK;
        }
    }
    return T_SKY;
}

static uint8_t g1_is_solid(uint8_t tile) {
    return (tile == T_GROUND || tile == T_BRICK || tile == T_QBLOCK ||
            tile == T_EMPTY || tile == T_PIPE_L || tile == T_PIPE_R || tile == T_UG_BRICK);
}

static void g1_spawn_item(uint8_t tx, uint8_t ty, uint8_t item_type) {
    uint8_t i;
    for (i = 0; i < G1_MAX_ENEMIES; i++) {
        if (!g1.entities[i].active) {
            g1.entities[i].active = 1;
            g1.entities[i].type = item_type; /* 4:mushroom, 5:flower, 6:star, 7:1up */
            g1.entities[i].x = INT_TO_FX((int16_t)tx * 8);
            g1.entities[i].y = INT_TO_FX((int16_t)(ty - 2) * 8);
            g1.entities[i].vx = (item_type == 5) ? 0 : 12; /* 0.75 px/f */
            g1.entities[i].vy = (item_type == 6) ? -32 : 0;
            g1.entities[i].state = 0;
            break;
        }
    }
}

static void g1_hit_block(uint8_t tx, uint8_t ty) {
    uint8_t i;
    for (i = 0; i < G1_MAX_BLOCKS; i++) {
        G1BlockState *b = &g1.blocks[i];
        if (b->x_tile == tx && b->y_tile == ty) {
            if (b->kind == 0) {
                g1.coins++;
                g1.score += 200;
                b->kind = 6;
                g1.coin_pop_x = tx;
                g1.coin_pop_y = (uint8_t)(ty - 2);
                g1.coin_pop_timer = 16;
                psg_play_sfx(SFX_COIN);
            } else if (b->kind == 1) {
                g1_spawn_item(tx, ty, (g1.form == G1_STATE_SMALL) ? 4 : 5);
                b->kind = 6;
                psg_play_sfx(SFX_POWERUP);
            } else if (b->kind == 2) {
                g1_spawn_item(tx, ty, 7); /* 1UP */
                b->kind = 6;
                psg_play_sfx(SFX_POWERUP);
            } else if (b->kind == 4) {
                g1_spawn_item(tx, ty, 6); /* Star */
                b->kind = 6;
                psg_play_sfx(SFX_POWERUP);
            } else if (b->kind == 5) {
                if (b->timer == 0) b->timer = 240;
                g1.coins++;
                g1.score += 200;
                b->hits_left--;
                psg_play_sfx(SFX_COIN);
                if (b->hits_left == 0) b->kind = 6;
            } else if (b->kind == 3) {
                if (g1.form >= G1_STATE_SUPER) {
                    b->x_tile = 255;
                    g1.score += 50;
                    psg_play_sfx(SFX_BREAK);
                } else {
                    psg_play_sfx(SFX_STOMP);
                }
            }
            break;
        }
    }
}

static void g1_update_hud(void) {
    char buf[33];
    uint16_t sec = g1.time_frames / 60;
    uint32_t s = g1.score;
    uint8_t i;
    for (i = 0; i < 32; i++) buf[i] = ' ';
    buf[32] = '\0';
    buf[0] = 'M'; buf[1] = 'A'; buf[2] = 'R'; buf[3] = 'I'; buf[4] = 'O';
    for (i = 0; i < 6; i++) {
        buf[11 - i] = (char)('0' + (s % 10));
        s /= 10;
    }
    buf[14] = 'C';
    buf[15] = (char)('0' + (g1.coins / 10));
    buf[16] = (char)('0' + (g1.coins % 10));
    buf[19] = 'W'; buf[20] = '1'; buf[21] = '-'; buf[22] = '1';
    buf[25] = 'T';
    buf[27] = (char)('0' + ((sec / 100) % 10));
    buf[28] = (char)('0' + ((sec / 10) % 10));
    buf[29] = (char)('0' + (sec % 10));
    vdp_print_hud(0, 0, buf);
}

static void g1_init(void) {
    uint8_t i;
    backdrop_color = COL_LT_BLUE;
    vdp_write_reg(7, COL_LT_BLUE);
    vdp_load_hud_font(COL_WHITE, COL_LT_BLUE);
    vdp_clear_pnt(T_SKY);
    vdp_clear_sprites();

    g1.px = INT_TO_FX(32);
    g1.py = INT_TO_FX(144);
    g1.pvx = 0;
    g1.pvy = 0;
    g1.form = G1_STATE_SMALL;
    g1.grounded = 1;
    g1.coyote_timer = 0;
    g1.facing = 1;
    g1.ducking = 0;
    g1.star_timer = 0;
    g1.invuln_timer = 0;
    g1.warp_hold_timer = 0;
    g1.in_underground = 0;
    g1.goal_sequence = 0;
    g1.goal_timer = 0;
    g1.shell_combo = 0;
    g1.cam_x_px = 0;
    g1.score = 0;
    g1.coins = 0;
    g1.lives = 3;
    g1.time_frames = 400U * 60U;
    g1.coin_pop_timer = 0;

    for (i = 0; i < G1_MAX_FIREBALLS; i++) g1.fireballs[i].active = 0;
    for (i = 0; i < G1_MAX_DEBRIS; i++) g1.debris[i].active = 0;

    g1_init_blocks();
    g1_init_enemies();
    g1_update_hud();
    psg_play_bgm(BGM_G1_A, BGM_G1_B, BGM_G1_C);
}

static void g1_update(void) {
    fx16_t max_spd, accel;
    uint16_t ptx, pty;
    uint8_t i;

    if (g1.time_frames > 0 && !g1.goal_sequence) g1.time_frames--;
    if (g1.star_timer > 0) g1.star_timer--;
    if (g1.invuln_timer > 0) g1.invuln_timer--;
    if (g1.coin_pop_timer > 0) g1.coin_pop_timer--;

    /* Goal Pole Sequence */
    if (g1.goal_sequence) {
        g1.goal_timer++;
        if (FX_TO_INT(g1.py) < 144) {
            g1.py += 32; /* slide down pole */
        } else {
            g1.px += 16; /* walk to castle */
        }
        if (g1.time_frames >= 60) {
            g1.time_frames -= 60;
            g1.score += 50;
        }
        if ((frame_cnt & 7) == 0) g1_update_hud();
        return;
    }

    /* Horizontal Physics (12.4 Fixed-Point) */
    max_spd = (input.held & BTN_B) ? 40 : 24; /* 2.5 px/f dash vs 1.5 px/f walk */
    accel = (input.held & BTN_B) ? 2 : 1;
    g1.ducking = (g1.form >= G1_STATE_SUPER && (input.held & BTN_DOWN) && g1.grounded) ? 1 : 0;

    if (!g1.ducking && (input.held & BTN_LEFT)) {
        g1.facing = 0;
        g1.pvx -= (g1.pvx > 0) ? 3 : accel; /* 3 = brake decel */
        if (g1.pvx < -max_spd) g1.pvx = -max_spd;
    } else if (!g1.ducking && (input.held & BTN_RIGHT)) {
        g1.facing = 1;
        g1.pvx += (g1.pvx < 0) ? 3 : accel;
        if (g1.pvx > max_spd) g1.pvx = max_spd;
    } else {
        if (g1.pvx > 0) g1.pvx -= 1;
        else if (g1.pvx < 0) g1.pvx += 1;
    }

    /* Coyote Time & 4F Pre-Input Jump Buffer */
    if (g1.grounded) {
        g1.coyote_timer = 4;
    } else if (g1.coyote_timer > 0) {
        g1.coyote_timer--;
    }

    if (g1.coyote_timer > 0 && input_consume_buffer(BTN_A)) {
        fx16_t abs_vx = (g1.pvx < 0) ? -g1.pvx : g1.pvx;
        g1.pvy = (abs_vx > 24) ? -76 : -64; /* -4.75 px/f dash jump vs -4.0 px/f */
        g1.grounded = 0;
        g1.coyote_timer = 0;
        psg_play_sfx(SFX_JUMP);
    }

    /* Fireball Shoot (STATE_FIRE + BTN_B) */
    if (g1.form == G1_STATE_FIRE && (input.pressed & BTN_B)) {
        for (i = 0; i < G1_MAX_FIREBALLS; i++) {
            if (!g1.fireballs[i].active) {
                g1.fireballs[i].active = 1;
                g1.fireballs[i].x = g1.px;
                g1.fireballs[i].y = g1.py;
                g1.fireballs[i].vx = g1.facing ? 48 : -48; /* 3.0 px/f */
                g1.fireballs[i].vy = 16;
                psg_play_sfx(SFX_SHOT);
                break;
            }
        }
    }

    /* Gravity */
    g1.pvy += ((input.held & BTN_A) && g1.pvy < 0) ? 3 : 7;
    if (g1.pvy > 64) g1.pvy = 64;

    /* Integrate X & Y with tile collision */
    g1.px += g1.pvx;
    if (FX_TO_INT(g1.px) < (int16_t)g1.cam_x_px) {
        g1.px = INT_TO_FX((int16_t)g1.cam_x_px);
        g1.pvx = 0;
    }
    g1.py += g1.pvy;

    ptx = (uint16_t)(FX_TO_INT(g1.px) + 6) / 8;
    pty = (uint16_t)(FX_TO_INT(g1.py) + 14) / 8;

    /* Head bonk & 4px corner nudge */
    if (g1.pvy < 0) {
        uint8_t head_ty = (uint8_t)(FX_TO_INT(g1.py) / 8);
        if (g1_is_solid(g1_tile_at(ptx, head_ty))) {
            int16_t rem = (FX_TO_INT(g1.px) + 6) & 7;
            if (rem <= 3 && !g1_is_solid(g1_tile_at((uint16_t)(ptx - 1), head_ty))) {
                g1.px -= INT_TO_FX(rem + 1);
            } else if (rem >= 5 && !g1_is_solid(g1_tile_at((uint16_t)(ptx + 1), head_ty))) {
                g1.px += INT_TO_FX(8 - rem);
            } else {
                g1.pvy = 0;
                g1_hit_block((uint8_t)ptx, head_ty);
            }
        }
    }

    /* Floor landing */
    if (g1.pvy >= 0 && g1_is_solid(g1_tile_at(ptx, (uint8_t)pty))) {
        g1.py = INT_TO_FX((int16_t)(pty * 8 - 14));
        g1.pvy = 0;
        g1.grounded = 1;
    } else {
        g1.grounded = 0;
    }

    /* Pipe Warp Check (Pipe #4 at X=57, hold Down 15F) */
    if (!g1.in_underground && ptx >= 57 && ptx <= 58 && g1.grounded && (input.held & BTN_DOWN)) {
        g1.warp_hold_timer++;
        if (g1.warp_hold_timer >= 15) {
            g1.in_underground = 1;
            g1.warp_hold_timer = 0;
            g1.cam_x_px = 0;
            g1.px = INT_TO_FX(24);
            g1.py = INT_TO_FX(32);
            backdrop_color = COL_BLACK;
            vdp_write_reg(7, COL_BLACK);
            psg_play_sfx(SFX_WARP);
        }
    } else if (g1.in_underground && ptx >= 28 && (input.held & BTN_RIGHT)) {
        g1.in_underground = 0;
        g1.cam_x_px = 160 * 8;
        g1.px = INT_TO_FX(163 * 8);
        g1.py = INT_TO_FX(128);
        backdrop_color = COL_LT_BLUE;
        vdp_write_reg(7, COL_LT_BLUE);
        psg_play_sfx(SFX_WARP);
    } else {
        g1.warp_hold_timer = 0;
    }

    /* Camera forward scroll */
    if (!g1.in_underground) {
        int16_t px_i = FX_TO_INT(g1.px);
        if (px_i > (int16_t)g1.cam_x_px + 112) {
            g1.cam_x_px = (uint16_t)(px_i - 112);
            if (g1.cam_x_px > (G1_WORLD_LEN_TILES - 32) * 8) {
                g1.cam_x_px = (G1_WORLD_LEN_TILES - 32) * 8;
            }
        }
        if (ptx >= G1_GOAL_X_TILES) {
            g1.goal_sequence = 1;
            g1.score += (FX_TO_INT(g1.py) < 96) ? 5000 : 800;
            psg_play_sfx(SFX_POWERUP);
        }
    }

    /* Fireball update */
    for (i = 0; i < G1_MAX_FIREBALLS; i++) {
        if (!g1.fireballs[i].active) continue;
        g1.fireballs[i].x += g1.fireballs[i].vx;
        g1.fireballs[i].vy += 4;
        g1.fireballs[i].y += g1.fireballs[i].vy;
        if (FX_TO_INT(g1.fireballs[i].y) >= 152) {
            g1.fireballs[i].y = INT_TO_FX(152);
            g1.fireballs[i].vy = -36;
        }
        if (FX_TO_INT(g1.fireballs[i].x) > (int16_t)g1.cam_x_px + 256 ||
            FX_TO_INT(g1.fireballs[i].x) < (int16_t)g1.cam_x_px) {
            g1.fireballs[i].active = 0;
        }
    }

    /* Entity AI & Collisions */
    for (i = 0; i < G1_MAX_ENEMIES; i++) {
        G1Entity *e = &g1.entities[i];
        int16_t dx, dy;
        if (!e->active) continue;

        if (e->type == 0 && e->state > 0) {
            /* Squashed Goomba */
            e->state--;
            if (e->state == 0) e->active = 0;
            continue;
        }
        if (e->type == 2) {
            /* Idle Koopa Shell recovery timer (420F) */
            e->state++;
            if (e->state >= 250) { /* 420F scaled or 250 ticks */
                e->type = 1;
                e->vx = -8;
                e->state = 0;
            }
        }

        e->x += e->vx;
        if (e->type == 6) { /* Bouncing Star */
            e->vy += 3;
            e->y += e->vy;
            if (FX_TO_INT(e->y) >= 144) {
                e->y = INT_TO_FX(144);
                e->vy = -40;
            }
        }

        dx = FX_TO_INT(g1.px) - FX_TO_INT(e->x);
        dy = FX_TO_INT(g1.py) - FX_TO_INT(e->y);
        if (dx > -12 && dx < 12 && dy > -14 && dy < 14) {
            if (e->type >= 4) {
                /* Powerup item */
                if (e->type == 4 && g1.form == G1_STATE_SMALL) g1.form = G1_STATE_SUPER;
                else if (e->type == 5) g1.form = G1_STATE_FIRE;
                else if (e->type == 6) g1.star_timer = 600;
                else if (e->type == 7) g1.lives++;
                g1.score += 1000;
                e->active = 0;
                psg_play_sfx(SFX_POWERUP);
            } else if (g1.star_timer > 0) {
                e->active = 0;
                g1.score += 200;
                psg_play_sfx(SFX_STOMP);
            } else if (g1.pvy > 0 && dy < -4) {
                /* Stomp */
                g1.pvy = -56; /* -3.5 px/f bounce */
                psg_play_sfx(SFX_STOMP);
                if (e->type == 0) {
                    e->state = 30;
                    e->vx = 0;
                    g1.score += 100;
                } else if (e->type == 1) {
                    e->type = 2; /* Idle shell */
                    e->vx = 0;
                    e->state = 0;
                } else if (e->type == 2) {
                    e->type = 3; /* Sliding shell 4.5 px/f */
                    e->vx = (dx < 0) ? 72 : -72;
                    g1.score += 500;
                }
            } else if (e->type == 2) {
                e->type = 3;
                e->vx = (dx < 0) ? 72 : -72;
                psg_play_sfx(SFX_STOMP);
            } else if (g1.invuln_timer == 0) {
                if (g1.form > G1_STATE_SMALL) {
                    g1.form = G1_STATE_SMALL;
                    g1.invuln_timer = 90;
                } else {
                    g1_init();
                    return;
                }
            }
        }
    }

    if ((frame_cnt & 15) == 0) g1_update_hud();
}

static void g1_draw(void) {
    uint8_t row, col, i;
    uint16_t cam_tx = g1.cam_x_px >> 3;
    uint8_t sp_idx = 0;
    int16_t sx, sy;
    uint8_t *dst;

    /* 1. Fast O(W + objects) visible tilemap render into ram_pnt (rows 2..23) */
    dst = &ram_pnt[64]; /* row 2 */
    if (g1.in_underground) {
        for (col = 0; col < 32; col++) dst[col] = T_UG_BRICK;
        dst += 32;
        for (row = 3; row < 21; row++) {
            dst[0] = T_UG_BRICK;
            for (col = 1; col < 31; col++) dst[col] = T_SKY;
            dst[31] = T_UG_BRICK;
            dst += 32;
        }
        for (row = 21; row < 24; row++) {
            for (col = 0; col < 32; col++) dst[col] = T_UG_BRICK;
            dst += 32;
        }
        for (row = 12; row <= 14; row++) {
            uint8_t *cr = &ram_pnt[((uint16_t)row << 5) + 8];
            for (col = 0; col < 11; col++) cr[col] = T_COIN_BG;
        }
    } else {
        uint16_t n = 18U * 32U;
        while (n--) *dst++ = T_SKY;

        for (col = 0; col < 32; col++) {
            uint8_t t = is_gap_col((uint16_t)(cam_tx + col)) ? T_SKY : T_GROUND;
            ram_pnt[20U * 32U + col] = t;
            ram_pnt[21U * 32U + col] = t;
            ram_pnt[22U * 32U + col] = t;
            ram_pnt[23U * 32U + col] = t;
        }

        for (i = 0; i < 6; i++) {
            int16_t px = (int16_t)PIPE_DATA[i][0] - (int16_t)cam_tx;
            uint8_t top_r = (uint8_t)(20 - (PIPE_DATA[i][1] << 1));
            if (px >= -1 && px < 32) {
                for (row = top_r; row < 20; row++) {
                    uint16_t r_off = (uint16_t)row << 5;
                    if (px >= 0) ram_pnt[r_off + (uint8_t)px] = T_PIPE_L;
                    if (px + 1 < 32) ram_pnt[r_off + (uint8_t)(px + 1)] = T_PIPE_R;
                }
            }
        }

        for (i = 0; i < 26; i++) {
            G1BlockState *b = &g1.blocks[i];
            int16_t bx;
            if (b->x_tile == 255 || b->kind == 2) continue;
            bx = (int16_t)b->x_tile - (int16_t)cam_tx;
            if (bx >= 0 && bx < 32) {
                uint8_t bt = (b->kind == 6) ? T_EMPTY : ((b->kind <= 1) ? T_QBLOCK : T_BRICK);
                ram_pnt[((uint16_t)b->y_tile << 5) + (uint8_t)bx] = bt;
            }
        }

        {
            int16_t gx = (int16_t)G1_GOAL_X_TILES - (int16_t)cam_tx;
            if (gx >= 0 && gx < 32) {
                for (row = 10; row < 20; row++) {
                    ram_pnt[((uint16_t)row << 5) + (uint8_t)gx] = T_POLE;
                }
            }
        }
    }

    /* 2. Render Preshifted BG Enemies via Dynamic BG Tile Pool */
    for (i = 0; i < G1_MAX_ENEMIES; i++) {
        G1Entity *e = &g1.entities[i];
        int16_t ex;
        if (!e->active || e->type > 1) continue;
        ex = FX_TO_INT(e->x) - (int16_t)g1.cam_x_px;
        if (ex >= 0 && ex < 232) {
            uint8_t etx = (uint8_t)(ex >> 3);
            uint8_t ety = (uint8_t)(FX_TO_INT(e->y) >> 3);
            uint8_t bank = (ety < 16) ? 1 : 2;
            const PreshiftedBgSprite *spr = (e->type == 0) ? &GOOMBA_BG_SPR : &KOOPA_BG_SPR;
            tile_pool_blit_preshifted(bank, etx, ety, (uint8_t)ex, spr);
        }
    }

    /* 3. Render Player & Items as Hardware Sprites */
    vdp_clear_sprites();
    sx = FX_TO_INT(g1.px) - (int16_t)g1.cam_x_px;
    sy = FX_TO_INT(g1.py);
    if (sx >= 0 && sx < 248 && (g1.invuln_timer == 0 || (frame_cnt & 2))) {
        uint8_t pcol = (g1.star_timer > 0) ? (uint8_t)((frame_cnt & 7) + 2)
                       : ((g1.form == G1_STATE_FIRE) ? COL_WHITE : COL_MED_RED);
        vdp_set_sprite(sp_idx++, (uint8_t)sx, (uint8_t)sy, 0, pcol);
        vdp_set_sprite(sp_idx++, (uint8_t)sx, (uint8_t)sy, 4, COL_LT_YELLOW);
        if (g1.form >= G1_STATE_SUPER && !g1.ducking) {
            vdp_set_sprite(sp_idx++, (uint8_t)sx, (uint8_t)(sy - 16), 0, pcol);
        }
    }
    for (i = 0; i < G1_MAX_FIREBALLS && sp_idx < 30; i++) {
        if (g1.fireballs[i].active) {
            int16_t fx = FX_TO_INT(g1.fireballs[i].x) - (int16_t)g1.cam_x_px;
            if (fx >= 0 && fx < 252) {
                vdp_set_sprite(sp_idx++, (uint8_t)fx, (uint8_t)FX_TO_INT(g1.fireballs[i].y), 8, COL_LT_RED);
            }
        }
    }
    for (i = 0; i < G1_MAX_ENEMIES && sp_idx < 31; i++) {
        if (g1.entities[i].active && g1.entities[i].type >= 2) {
            int16_t ex = FX_TO_INT(g1.entities[i].x) - (int16_t)g1.cam_x_px;
            if (ex >= 0 && ex < 248) {
                vdp_set_sprite(sp_idx++, (uint8_t)ex, (uint8_t)FX_TO_INT(g1.entities[i].y), 12,
                               (g1.entities[i].type == 6) ? COL_LT_YELLOW : COL_MED_GREEN);
            }
        }
    }
}

const GameModule g1_module = { g1_init, g1_update, g1_draw };
