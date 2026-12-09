#include "games/g4_gridpuzzle.h"
#include "core/vdp_core.h"
#include "core/math_input.h"
#include "core/psg_driver.h"
#include "assets_g4.h"

extern union { G4Workspace g4; uint8_t raw[7936]; } ws;
#define g4 (ws.g4)

#define G4_ORIGIN_X 16
#define G4_ORIGIN_Y 24

static void g4_update_hud(void) {
    char buf[33];
    uint32_t s = g4.score;
    uint8_t i;
    for (i = 0; i < 32; i++) buf[i] = ' ';
    buf[32] = '\0';
    buf[0] = 'S'; buf[1] = 'T'; buf[2] = 'G'; buf[3] = ':';
    buf[4] = (char)('1' + g4.stage_idx);
    buf[7] = 'L'; buf[8] = 'E'; buf[9] = 'F'; buf[10] = 'T'; buf[11] = ':';
    buf[12] = (char)('0' + (g4.ingots_left / 10));
    buf[13] = (char)('0' + (g4.ingots_left % 10));
    buf[16] = 'S'; buf[17] = 'C'; buf[18] = ':';
    for (i = 0; i < 6; i++) {
        buf[25 - i] = (char)('0' + (s % 10));
        s /= 10;
    }
    buf[27] = 'L'; buf[28] = ':'; buf[29] = (char)('0' + g4.lives);
    vdp_print_hud(0, 0, buf);
}

static void g4_load_stage(uint8_t st) {
    uint8_t r, c, i;
    static const uint8_t target_ingots[5] = {24, 28, 30, 32, 36};
    uint8_t placed = 0;

    g4.stage_idx = st;
    g4.reversible = (st == 2 || st == 3) ? 1 : 0;
    g4.bonus_timer = (st == 4) ? (30U * 60U) : 0;
    g4.stage_clear_timer = 0;
    g4.ingots_left = target_ingots[st];

    g4.px = INT_TO_FX(G4_ORIGIN_X + 5 * 16 + 8);
    g4.py = INT_TO_FX(G4_ORIGIN_Y + 4 * 16 + 8);
    g4.dir_x = 1;
    g4.dir_y = 0;
    g4.orbiting = 0;

    for (r = 0; r < G4_ROWS; r++) {
        for (c = 0; c < G4_COLS; c++) {
            G4Cell *cell = &g4.grid[r][c];
            cell->state = INGOT_NONE;
            cell->spin_timer = 0;
            cell->target_state = INGOT_NONE;
            cell->tile_prop = 0;

            /* Turn posts at odd coordinates */
            if ((r & 1) && (c & 1)) {
                cell->tile_prop = 1; /* Post */
            } else if (placed < target_ingots[st] && !((r == 4) && (c == 5))) {
                if (st == 4) {
                    cell->state = ((r + c) & 1) ? INGOT_BONUS_RED : INGOT_BONUS_GREEN;
                } else {
                    cell->state = INGOT_HIDDEN;
                }
                placed++;
            }
        }
    }

    /* Stage traps: Black holes & Rubber walls */
    if (st == 0 || st == 3) {
        g4.grid[2][2].tile_prop = 2; /* Hole */
        g4.grid[6][8].tile_prop = 2;
        if (st == 3) {
            g4.grid[2][8].tile_prop = 2;
            g4.grid[6][2].tile_prop = 2;
        }
    }
    if (st == 1 || st == 2 || st == 3) {
        g4.grid[0][5].tile_prop = 3; /* Rubber wall */
        g4.grid[8][5].tile_prop = 3;
    }

    /* Uniras */
    for (i = 0; i < G4_MAX_UNIRA; i++) {
        uint8_t u_cnt = (st == 4) ? 0 : (uint8_t)(2 + st);
        if (i < u_cnt) {
            g4.uniras[i].active = 1;
            g4.uniras[i].x = INT_TO_FX(G4_ORIGIN_X + ((i & 1) ? 144 : 16));
            g4.uniras[i].y = INT_TO_FX(G4_ORIGIN_Y + (i * 32 + 16));
            g4.uniras[i].vx = 0;
            g4.uniras[i].vy = 0;
            g4.uniras[i].color_type = (st >= 3) ? 1 : 0;
            g4.uniras[i].state = 0;
            g4.uniras[i].stun_timer = 0;
        } else {
            g4.uniras[i].active = 0;
        }
    }

    for (i = 0; i < G4_MAX_WAVES; i++) g4.waves[i].active = 0;
    g4_update_hud();
}

static void g4_init(void) {
    backdrop_color = COL_BLACK;
    vdp_write_reg(7, COL_BLACK);
    vdp_load_hud_font(COL_WHITE, COL_BLACK);
    vdp_clear_pnt(0);
    vdp_clear_sprites();

    g4.score = 0;
    g4.lives = 3;
    g4.loop_count = 0;
    g4_load_stage(0);
    psg_play_bgm(BGM_G4_A, 0, 0);
}

static void g4_try_grab_post(void) {
    uint8_t r, c;
    int16_t px_i = FX_TO_INT(g4.px);
    int16_t py_i = FX_TO_INT(g4.py);

    for (r = 1; r < G4_ROWS; r += 2) {
        for (c = 1; c < G4_COLS; c += 2) {
            int16_t cx = G4_ORIGIN_X + c * 16 + 8;
            int16_t cy = G4_ORIGIN_Y + r * 16 + 8;
            int16_t dx = px_i - cx;
            int16_t dy = py_i - cy;
            if (dx >= -20 && dx <= 20 && dy >= -20 && dy <= 20) {
                g4.orbiting = 1;
                g4.post_col = c;
                g4.post_row = r;
                /* Determine initial quadrant angle (0, 16, 32, 48) */
                if (dx > 8) g4.orbit_angle = 16;
                else if (dx < -8) g4.orbit_angle = 48;
                else if (dy > 8) g4.orbit_angle = 0;
                else g4.orbit_angle = 32;
                g4.orbit_dir = (input.held & (BTN_LEFT | BTN_UP)) ? -2 : 2;
                psg_play_sfx(SFX_MENU_MOVE);
                return;
            }
        }
    }
}

static void g4_update(void) {
    uint8_t r, c, i;
    int16_t px_i, py_i;

    if (g4.stage_clear_timer > 0) {
        g4.stage_clear_timer--;
        if (g4.stage_clear_timer == 0) {
            uint8_t next = (uint8_t)((g4.stage_idx + 1) % 5);
            if (next == 0) g4.loop_count++;
            g4_load_stage(next);
        }
        return;
    }

    if (g4.stage_idx == 4 && g4.bonus_timer > 0) {
        g4.bonus_timer--;
        if (g4.bonus_timer == 0) {
            g4.stage_clear_timer = 30;
            return;
        }
    }

    /* Turn-post Orbit vs Straight Glide */
    if (g4.orbiting) {
        int16_t cx = G4_ORIGIN_X + g4.post_col * 16 + 8;
        int16_t cy = G4_ORIGIN_Y + g4.post_row * 16 + 8;
        g4.orbit_angle = (uint8_t)((g4.orbit_angle + g4.orbit_dir) & 63);
        /* R = 16 px circular orbit */
        g4.px = INT_TO_FX(cx + ((SIN_LUT64[g4.orbit_angle] * 16) >> 7));
        g4.py = INT_TO_FX(cy + ((COS_LUT64(g4.orbit_angle) * 16) >> 7));

        if (!(input.held & (BTN_B | BTN_UP | BTN_DOWN | BTN_LEFT | BTN_RIGHT))) {
            /* Release along tangent */
            g4.orbiting = 0;
            if (g4.orbit_angle < 8 || g4.orbit_angle >= 56) {
                g4.dir_x = (g4.orbit_dir > 0) ? 1 : -1; g4.dir_y = 0;
            } else if (g4.orbit_angle < 24) {
                g4.dir_x = 0; g4.dir_y = (g4.orbit_dir > 0) ? -1 : 1;
            } else if (g4.orbit_angle < 40) {
                g4.dir_x = (g4.orbit_dir > 0) ? -1 : 1; g4.dir_y = 0;
            } else {
                g4.dir_x = 0; g4.dir_y = (g4.orbit_dir > 0) ? 1 : -1;
            }
        }
    } else {
        /* 1.5 px/f (24) normal or 2.25 px/f (36) boosted when holding travel key */
        fx16_t spd = 24;
        if ((g4.dir_x > 0 && (input.held & BTN_RIGHT)) ||
            (g4.dir_x < 0 && (input.held & BTN_LEFT)) ||
            (g4.dir_y > 0 && (input.held & BTN_DOWN)) ||
            (g4.dir_y < 0 && (input.held & BTN_UP))) {
            spd = 36;
        }
        g4.px += (g4.dir_x * spd);
        g4.py += (g4.dir_y * spd);

        if (FX_TO_INT(g4.px) < G4_ORIGIN_X + 8) {
            g4.px = INT_TO_FX(G4_ORIGIN_X + 8);
            g4.dir_x = 1;
        } else if (FX_TO_INT(g4.px) > G4_ORIGIN_X + (G4_COLS - 1) * 16 + 8) {
            g4.px = INT_TO_FX(G4_ORIGIN_X + (G4_COLS - 1) * 16 + 8);
            g4.dir_x = -1;
        }
        if (FX_TO_INT(g4.py) < G4_ORIGIN_Y + 8) {
            g4.py = INT_TO_FX(G4_ORIGIN_Y + 8);
            g4.dir_y = 1;
        } else if (FX_TO_INT(g4.py) > G4_ORIGIN_Y + (G4_ROWS - 1) * 16 + 8) {
            g4.py = INT_TO_FX(G4_ORIGIN_Y + (G4_ROWS - 1) * 16 + 8);
            g4.dir_y = -1;
        }

        /* Grab nearest post on orthogonal input or BTN_B */
        if ((input.pressed & BTN_B) ||
            (g4.dir_x != 0 && (input.held & (BTN_UP | BTN_DOWN))) ||
            (g4.dir_y != 0 && (input.held & (BTN_LEFT | BTN_RIGHT)))) {
            g4_try_grab_post();
        }
    }

    /* Fire Shockwave (BTN_A, 3.5 px/f = 56 fx/f) */
    if (input.pressed & BTN_A) {
        for (i = 0; i < G4_MAX_WAVES; i++) {
            if (!g4.waves[i].active) {
                g4.waves[i].active = 1;
                g4.waves[i].x = g4.px;
                g4.waves[i].y = g4.py;
                g4.waves[i].vx = (g4.dir_x * 56);
                g4.waves[i].vy = (g4.dir_y * 56);
                psg_play_sfx(SFX_SHOT);
                break;
            }
        }
    }

    /* Grid Ingot Reveal / Reversible Flip & 12F Spin Animation */
    px_i = FX_TO_INT(g4.px);
    py_i = FX_TO_INT(g4.py);
    c = (uint8_t)((px_i - G4_ORIGIN_X) >> 4);
    r = (uint8_t)((py_i - G4_ORIGIN_Y) >> 4);
    if (r < G4_ROWS && c < G4_COLS) {
        G4Cell *cell = &g4.grid[r][c];
        if (cell->spin_timer == 0) {
            if (cell->state == INGOT_HIDDEN) {
                cell->spin_timer = 12;
                cell->target_state = INGOT_VISIBLE;
                if (g4.ingots_left > 0) g4.ingots_left--;
                g4.score += 100;
                psg_play_sfx(SFX_COIN);
            } else if (g4.reversible && cell->state == INGOT_VISIBLE) {
                cell->spin_timer = 12;
                cell->target_state = INGOT_HIDDEN;
                g4.ingots_left++;
            } else if (cell->state == INGOT_BONUS_GREEN || cell->state == INGOT_BONUS_RED) {
                g4.score += (cell->state == INGOT_BONUS_RED) ? 500 : 300;
                cell->state = INGOT_NONE;
                if (g4.ingots_left > 0) g4.ingots_left--;
                psg_play_sfx(SFX_COIN);
            }
        }
        if (cell->tile_prop == 3) {
            g4.dir_x = -g4.dir_x;
            g4.dir_y = -g4.dir_y;
        }
    }

    for (r = 0; r < G4_ROWS; r++) {
        for (c = 0; c < G4_COLS; c++) {
            G4Cell *cell = &g4.grid[r][c];
            if (cell->spin_timer > 0) {
                cell->spin_timer--;
                if (cell->spin_timer == 9) cell->state = INGOT_SPIN_1;
                else if (cell->spin_timer == 6) cell->state = INGOT_SPIN_2;
                else if (cell->spin_timer == 0) cell->state = cell->target_state;
            }
        }
    }

    /* Update Shockwaves & Unira Enemies */
    for (i = 0; i < G4_MAX_WAVES; i++) {
        uint8_t u;
        if (!g4.waves[i].active) continue;
        g4.waves[i].x += g4.waves[i].vx;
        g4.waves[i].y += g4.waves[i].vy;
        if (FX_TO_INT(g4.waves[i].x) < 16 || FX_TO_INT(g4.waves[i].x) > 240 ||
            FX_TO_INT(g4.waves[i].y) < 16 || FX_TO_INT(g4.waves[i].y) > 184) {
            g4.waves[i].active = 0;
            continue;
        }
        for (u = 0; u < G4_MAX_UNIRA; u++) {
            if (g4.uniras[u].active && g4.uniras[u].state == 0) {
                int16_t dx = FX_TO_INT(g4.waves[i].x) - FX_TO_INT(g4.uniras[u].x);
                int16_t dy = FX_TO_INT(g4.waves[i].y) - FX_TO_INT(g4.uniras[u].y);
                if (dx > -12 && dx < 12 && dy > -12 && dy < 12) {
                    g4.uniras[u].state = 1;
                    g4.uniras[u].stun_timer = 180;
                    g4.waves[i].active = 0;
                    psg_play_sfx(SFX_STOMP);
                    break;
                }
            }
        }
    }

    for (i = 0; i < G4_MAX_UNIRA; i++) {
        G4Unira *u = &g4.uniras[i];
        int16_t dx, dy;
        if (!u->active) continue;
        if (u->state == 0) {
            /* Chase Player */
            u->x += (FX_TO_INT(g4.px) > FX_TO_INT(u->x)) ? 8 : -8;
            u->y += (FX_TO_INT(g4.py) > FX_TO_INT(u->y)) ? 8 : -8;
        } else if (u->state == 1) {
            u->stun_timer--;
            if (u->stun_timer == 0) u->state = 0;
        } else if (u->state == 2) {
            /* Knocked sliding 4.0 px/f (64 fx/f) into outer wall */
            u->x += u->vx;
            u->y += u->vy;
            if (FX_TO_INT(u->x) <= G4_ORIGIN_X + 8 || FX_TO_INT(u->x) >= 224 ||
                FX_TO_INT(u->y) <= G4_ORIGIN_Y + 8 || FX_TO_INT(u->y) >= 176) {
                u->active = 0;
                g4.score += 500;
                psg_play_sfx(SFX_EXPLODE);
            }
        }

        dx = FX_TO_INT(g4.px) - FX_TO_INT(u->x);
        dy = FX_TO_INT(g4.py) - FX_TO_INT(u->y);
        if (dx > -12 && dx < 12 && dy > -12 && dy < 12) {
            if (u->state == 1) {
                u->state = 2;
                u->vx = (g4.dir_x * 64);
                u->vy = (g4.dir_y * 64);
                psg_play_sfx(SFX_STOMP);
            }
        }
    }

    if (g4.ingots_left == 0) {
        if (g4.stage_idx == 4) g4.score += 10000;
        g4.stage_clear_timer = 60;
        psg_play_sfx(SFX_POWERUP);
    }

    if ((frame_cnt & 15) == 0) g4_update_hud();
}

static void g4_draw(void) {
    uint8_t r, c, i;
    uint8_t sp_idx = 0;

    /* Draw 11x9 Grid (2x2 tiles per cell) into ram_pnt via direct pointer */
    {
        uint8_t *row_ptr = &ram_pnt[3U * 32U + 2];
        for (r = 0; r < G4_ROWS; r++) {
            uint8_t *p = row_ptr;
            for (c = 0; c < G4_COLS; c++) {
                G4Cell *cell = &g4.grid[r][c];
                uint8_t tile = 0;
                if (cell->tile_prop == 1) tile = 0x10;
                else if (cell->tile_prop == 2) tile = 0x11;
                else if (cell->tile_prop == 3) tile = 0x12;
                else if (cell->state == INGOT_SPIN_1) tile = 0x13;
                else if (cell->state == INGOT_SPIN_2) tile = 0x14;
                else if (cell->state == INGOT_VISIBLE || cell->state >= INGOT_BONUS_GREEN) tile = 0x15;

                p[0] = tile;
                p[1] = tile;
                p[32] = tile;
                p[33] = tile;
                p += 2;
            }
            row_ptr += 64;
        }
    }

    /* 1P Sprites: Gloopie (2-layer), Uniras, Shockwaves */
    vdp_clear_sprites();
    vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g4.px), (uint8_t)FX_TO_INT(g4.py),
                   g4.orbiting ? 4 : 0, COL_MED_RED);
    vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g4.px), (uint8_t)FX_TO_INT(g4.py),
                   8, COL_WHITE);

    for (i = 0; i < G4_MAX_UNIRA && sp_idx < 28; i++) {
        if (g4.uniras[i].active) {
            uint8_t ucol = (g4.uniras[i].state == 1) ? COL_CYAN
                           : (g4.uniras[i].color_type ? COL_LT_RED : COL_MED_GREEN);
            vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g4.uniras[i].x),
                           (uint8_t)FX_TO_INT(g4.uniras[i].y), 12, ucol);
        }
    }
    for (i = 0; i < G4_MAX_WAVES && sp_idx < 32; i++) {
        if (g4.waves[i].active) {
            vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g4.waves[i].x),
                           (uint8_t)FX_TO_INT(g4.waves[i].y), 16, COL_LT_YELLOW);
        }
    }
}

const GameModule g4_module = { g4_init, g4_update, g4_draw };
