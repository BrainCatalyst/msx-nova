#include "games/g2_vscroll.h"
#include "core/vdp_core.h"
#include "core/tile_pool.h"
#include "core/math_input.h"
#include "core/psg_driver.h"
#include "assets_g2.h"

extern union { G2Workspace g2; uint8_t raw[7936]; } ws;
#define g2 (ws.g2)

/* Static 16px tall vertical source pattern/color for vdp_blit_vshifted */
static const uint8_t G2_FLOOR_PGT[16] = {
    0xFF, 0xFF, 0xBD, 0xFF, 0xDB, 0xFF, 0x7E, 0xFF,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00
};
static const uint8_t G2_FLOOR_CT[16] = {
    0x31, 0x21, 0xC1, 0x21, 0x31, 0x21, 0xC1, 0x21,
    0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x11
};

static const PreshiftedBgSprite TOPI_BG_SPR = {
    3, 2,
    { G2_TOPI_PGT_S0, G2_TOPI_PGT_S1, G2_TOPI_PGT_S2, G2_TOPI_PGT_S3,
      G2_TOPI_PGT_S4, G2_TOPI_PGT_S5, G2_TOPI_PGT_S6, G2_TOPI_PGT_S7 },
    { G2_TOPI_CT, G2_TOPI_CT, G2_TOPI_CT, G2_TOPI_CT,
      G2_TOPI_CT, G2_TOPI_CT, G2_TOPI_CT, G2_TOPI_CT }
};

static void g2_draw_side_hud(void) {
    char buf[5];
    uint32_t s = g2.score;
    uint8_t i;
    vdp_print_hud(0, 2, "SCOR");
    for (i = 0; i < 4; i++) { buf[3 - i] = (char)('0' + (s % 10)); s /= 10; }
    buf[4] = '\0';
    vdp_print_hud(0, 3, buf);

    vdp_print_hud(28, 2, "FLR ");
    buf[0] = 'F';
    buf[1] = (char)('0' + ((g2.current_floor + 1) / 10));
    buf[2] = (char)('0' + ((g2.current_floor + 1) % 10));
    buf[3] = ' ';
    vdp_print_hud(28, 3, buf);

    vdp_print_hud(28, 5, "LIVE");
    buf[0] = 'x';
    buf[1] = (char)('0' + g2.lives);
    buf[2] = ' ';
    buf[3] = ' ';
    vdp_print_hud(28, 6, buf);
}

static void g2_init(void) {
    uint8_t fl, c, i;
    static const uint16_t veg_pts[8] = {300, 500, 800, 1200, 1500, 2000, 2500, 3000};

    backdrop_color = COL_BLACK;
    vdp_write_reg(7, COL_BLACK);
    vdp_load_hud_font(COL_WHITE, COL_BLACK);
    vdp_clear_pnt(0);
    vdp_clear_sprites();

    g2.px = INT_TO_FX(120);
    g2.py = INT_TO_FX(16);
    g2.pvx = 0;
    g2.pvy = 0;
    g2.grounded = 1;
    g2.facing = 1;
    g2.hammer_timer = 0;
    g2.current_floor = 0;
    g2.stall_timer = 0;
    g2.bear_active = 0;
    g2.camera_y = 0;
    g2.target_camera_y = 0;
    g2.in_bonus = 0;
    g2.bonus_timer = 40U * 60U;
    g2.cleared = 0;
    g2.score = 0;
    g2.lives = 3;

    /* Build Floor 1..8 (indices 0..7) + Bonus platforms (8..13) */
    for (fl = 0; fl < G2_NUM_FLOORS; fl++) {
        for (c = 0; c < G2_FLOOR_COLS; c++) {
            if (fl < 2) {
                g2.cells[fl][c] = 1; /* Normal Ice */
            } else if (fl < 4) {
                g2.cells[fl][c] = 2; /* Hard Ice (2 hits) */
            } else if (fl < 6) {
                g2.cells[fl][c] = (fl == 4) ? 4 : 5; /* Conveyor L / R */
            } else if (fl < 8) {
                g2.cells[fl][c] = (c < 4 || c >= 20) ? 6 : 1; /* Unbreakable rock + narrow ice */
            } else {
                g2.cells[fl][c] = (c >= 6 && c < 18) ? 1 : 0;
            }
        }
    }

    /* Topis on Floor 2 & 3 */
    for (i = 0; i < 4; i++) {
        g2.topis[i].active = (i < 2) ? 1 : 0;
        g2.topis[i].x = INT_TO_FX((i == 0) ? 64 : 176);
        g2.topis[i].y = INT_TO_FX((i == 0) ? 96 : 136);
        g2.topis[i].vx = (i == 0) ? 10 : -10; /* 0.6 px/f */
        g2.topis[i].state = 0;
        g2.topis[i].dir = (i == 0) ? 1 : -1;
    }

    /* Icicles on Floor 5..6 */
    for (i = 0; i < G2_MAX_ICICLES; i++) {
        g2.icicles[i].x_px = (uint8_t)(56 + i * 40);
        g2.icicles[i].floor_idx = (uint8_t)(4 + (i & 1));
        g2.icicles[i].phase = 0;
        g2.icicles[i].timer = (uint16_t)(i * 45);
    }

    /* Moving Clouds in Bonus Stage */
    for (i = 0; i < G2_MAX_CLOUDS; i++) {
        g2.clouds[i].x = INT_TO_FX(48 + (i & 1) * 80);
        g2.clouds[i].y_px = (uint16_t)(352 + i * 32);
        g2.clouds[i].width_px = (i & 1) ? 32 : 48;
        g2.clouds[i].vx = (i & 1) ? -12 : 16; /* 0.75..1.0 px/f */
    }

    /* 8 Bonus Vegetables */
    for (i = 0; i < G2_MAX_VEGGIES; i++) {
        g2.veggies[i].x_px = (uint8_t)(64 + ((i * 29) % 120));
        g2.veggies[i].y_px = (uint16_t)(360 + i * 24);
        g2.veggies[i].points = veg_pts[i];
        g2.veggies[i].collected = 0;
    }

    g2.nitpicker_active = 1;
    g2.nitpicker_x = INT_TO_FX(48);
    g2.nitpicker_y = INT_TO_FX(260);
    g2.nitpicker_vx = 18;
    g2.nitpicker_vy = 6;
    g2.condor_x = INT_TO_FX(128);
    g2.condor_dir = 1;

    g2_draw_side_hud();
    psg_play_bgm(BGM_G2_A, 0, 0);
}

static void g2_update(void) {
    uint8_t fl, c, i;
    int16_t py_i;

    if (g2.cleared) return;
    if (g2.hammer_timer > 0) g2.hammer_timer--;

    /* Smooth camera vertical tracking */
    if (g2.camera_y < g2.target_camera_y) g2.camera_y += 2;
    else if (g2.camera_y > g2.target_camera_y) g2.camera_y -= 2;
    if (g2.camera_y > 560) g2.camera_y = 560;

    /* Bonus stage timer */
    if (g2.in_bonus && g2.bonus_timer > 0) {
        g2.bonus_timer--;
        if (g2.bonus_timer == 0) {
            g2.in_bonus = 0;
            g2.py = INT_TO_FX(296);
            g2.target_camera_y = 240;
        }
    }

    /* Horizontal Control (FC-Original vs Modern-Air) */
    if (g2.grounded) {
        fx16_t accel = (g2.current_floor < 2) ? 1 : 2;
        if (input.held & BTN_LEFT) {
            g2.facing = 0;
            g2.pvx -= accel;
            if (g2.pvx < -28) g2.pvx = -28;
        } else if (input.held & BTN_RIGHT) {
            g2.facing = 1;
            g2.pvx += accel;
            if (g2.pvx > 28) g2.pvx = 28;
        } else if (g2.current_floor >= 2) {
            if (g2.pvx > 0) g2.pvx -= 2;
            else if (g2.pvx < 0) g2.pvx += 2;
        }
    } else if (air_control_mode == 1) {
        /* MODERN-AIR: allow +-1.0 px/f (+-16) mid-air steering */
        if (input.held & BTN_LEFT) {
            g2.facing = 0;
            g2.pvx -= 2;
            if (g2.pvx < -16) g2.pvx = -16;
        } else if (input.held & BTN_RIGHT) {
            g2.facing = 1;
            g2.pvx += 2;
            if (g2.pvx > 16) g2.pvx = 16;
        }
    }

    /* Hammer swing (B button) */
    if (input.pressed & BTN_B) {
        g2.hammer_timer = 12;
        psg_play_sfx(SFX_SHOT);
    }

    /* Jump with 4F pre-input buffer */
    if (g2.grounded && input_consume_buffer(BTN_A)) {
        g2.pvy = 76; /* upward in world Y (Y=0 at bottom, Y=560 at peak) */
        g2.grounded = 0;
        psg_play_sfx(SFX_JUMP);
    }

    /* Gravity (downward = -Y) */
    g2.pvy -= 4;
    if (g2.pvy < -64) g2.pvy = -64;

    g2.px += g2.pvx;
    if (FX_TO_INT(g2.px) < 32) g2.px = INT_TO_FX(212);
    if (FX_TO_INT(g2.px) > 212) g2.px = INT_TO_FX(32);

    g2.py += g2.pvy;
    if (FX_TO_INT(g2.py) < 8) {
        g2.py = INT_TO_FX(8);
        g2.pvy = 0;
        g2.grounded = 1;
    }

    py_i = FX_TO_INT(g2.py);
    fl = (uint8_t)(py_i / 40);
    if (fl < G2_NUM_FLOORS) {
        int16_t local_y = py_i - (int16_t)(fl * 40);
        c = (uint8_t)((FX_TO_INT(g2.px) - 32) >> 3);
        if (c < G2_FLOOR_COLS) {
            /* Head-butt block above (3px corner nudge) */
            if (g2.pvy > 0 && local_y >= 32 && fl + 1 < G2_NUM_FLOORS) {
                uint8_t cell = g2.cells[fl + 1][c];
                if (cell > 0 && cell < 6) {
                    if (cell == 2) g2.cells[fl + 1][c] = 3;
                    else {
                        g2.cells[fl + 1][c] = 0;
                        g2.score += 10;
                        psg_play_sfx(SFX_BREAK);
                    }
                    g2.pvy = -8;
                } else if (cell == 6) {
                    g2.pvy = -8;
                }
            }
            /* Landing on floor */
            if (g2.pvy <= 0 && local_y <= 8 && g2.cells[fl][c] > 0) {
                g2.py = INT_TO_FX((int16_t)(fl * 40 + 8));
                g2.pvy = 0;
                g2.grounded = 1;
                if (g2.cells[fl][c] == 4) g2.px -= 12; /* Conveyor L */
                if (g2.cells[fl][c] == 5) g2.px += 12; /* Conveyor R */
            }
        }
    }

    /* Update current_floor & White Bear 600F stall timer */
    if (fl != g2.current_floor) {
        g2.current_floor = fl;
        g2.stall_timer = 0;
        if (fl >= 8) g2.in_bonus = 1;
        if (fl * 40 > (int16_t)g2.target_camera_y + 80) {
            g2.target_camera_y = (uint16_t)(fl * 40 - 40);
        }
    } else {
        g2.stall_timer++;
        if (g2.stall_timer >= 600) {
            g2.stall_timer = 0;
            g2.bear_active = 1;
            g2.target_camera_y += 40; /* Force scroll up 1 floor */
            psg_play_sfx(SFX_WARP);
        }
    }

    /* Topi AI (hole detection + ice block repair) */
    for (i = 0; i < 4; i++) {
        G2Topi *t = &g2.topis[i];
        if (!t->active) continue;
        if (t->state == 1) {
            t->stun_timer--;
            if (t->stun_timer == 0) t->state = 0;
            continue;
        }
        t->x += t->vx;
        if (FX_TO_INT(t->x) < 36 || FX_TO_INT(t->x) > 204) {
            t->vx = -t->vx;
            t->dir = -t->dir;
        }
        if (g2.hammer_timer > 0) {
            int16_t dx = FX_TO_INT(g2.px) - FX_TO_INT(t->x);
            int16_t dy = FX_TO_INT(g2.py) - FX_TO_INT(t->y);
            if (dx > -18 && dx < 18 && dy > -14 && dy < 14) {
                t->state = 1;
                t->stun_timer = 120;
                g2.score += 400;
                psg_play_sfx(SFX_STOMP);
            }
        }
    }

    /* Icicle Growth -> Shake -> Fall */
    for (i = 0; i < G2_MAX_ICICLES; i++) {
        G2Icicle *ic = &g2.icicles[i];
        ic->timer++;
        if (ic->phase == 0 && ic->timer >= 180) {
            ic->phase = 1;
            ic->timer = 0;
        } else if (ic->phase == 1 && ic->timer >= 30) {
            ic->phase = 2;
            ic->y_px = INT_TO_FX((int16_t)(ic->floor_idx * 40 + 32));
        } else if (ic->phase == 2) {
            ic->y_px -= 48; /* 3.0 px/f downward */
            if (FX_TO_INT(ic->y_px) < (int16_t)g2.camera_y) {
                ic->phase = 0;
                ic->timer = 0;
            }
        }
    }

    /* Moving Clouds & Bonus Vegetables & Condor */
    for (i = 0; i < G2_MAX_CLOUDS; i++) {
        g2.clouds[i].x += g2.clouds[i].vx;
        if (FX_TO_INT(g2.clouds[i].x) < 32 || FX_TO_INT(g2.clouds[i].x) > 192) {
            g2.clouds[i].vx = -g2.clouds[i].vx;
        }
    }
    for (i = 0; i < G2_MAX_VEGGIES; i++) {
        if (!g2.veggies[i].collected) {
            int16_t dx = FX_TO_INT(g2.px) - (int16_t)g2.veggies[i].x_px;
            int16_t dy = FX_TO_INT(g2.py) - (int16_t)g2.veggies[i].y_px;
            if (dx > -12 && dx < 12 && dy > -12 && dy < 12) {
                g2.veggies[i].collected = 1;
                g2.score += g2.veggies[i].points;
                psg_play_sfx(SFX_COIN);
            }
        }
    }
    g2.condor_x += (g2.condor_dir * 16);
    if (FX_TO_INT(g2.condor_x) < 48 || FX_TO_INT(g2.condor_x) > 200) g2.condor_dir = -g2.condor_dir;
    if (FX_TO_INT(g2.py) >= 540) {
        int16_t dx = FX_TO_INT(g2.px) - FX_TO_INT(g2.condor_x);
        if (dx > -16 && dx < 16) {
            g2.cleared = 1;
            g2.score += 3000 + (g2.bonus_timer / 60) * 100;
            psg_play_sfx(SFX_POWERUP);
        }
    }

    if ((frame_cnt & 15) == 0) g2_draw_side_hud();
}

static void g2_draw(void) {
    uint8_t row, col, i;
    uint8_t y_sub = (uint8_t)(g2.camera_y & 7);
    uint8_t sp_idx = 0;
    int16_t sy;
    uint16_t wy;
    uint8_t fl = 0;
    uint8_t in_fl;
    uint8_t *dst;

    /* Vertical 1-dot address-offset blitting for floor tile */
    vdp_blit_vshifted(1, 0x40, y_sub, G2_FLOOR_PGT, G2_FLOOR_CT, 1);
    vdp_blit_vshifted(2, 0x40, y_sub, G2_FLOOR_PGT, G2_FLOOR_CT, 1);

    /* Compute starting floor/offset for row 23 (bottom) without division */
    wy = g2.camera_y;
    while (wy >= 40) { wy -= 40; fl++; }
    in_fl = (uint8_t)wy;

    /* Render center 24 columns (X=4..27) bottom-up, zero divisions */
    dst = &ram_pnt[23U * 32U + 4];
    for (row = 0; row < 22; row++) {
        if (fl < G2_NUM_FLOORS && in_fl < 8) {
            const uint8_t *crow = g2.cells[fl];
            for (col = 0; col < 24; col++) {
                dst[col] = crow[col] ? 0x40 : 0;
            }
        } else {
            for (col = 0; col < 24; col++) {
                dst[col] = 0;
            }
        }
        dst -= 32;
        in_fl += 8;
        if (in_fl >= 40) {
            in_fl -= 40;
            fl++;
        }
    }

    /* Render Topis via Dynamic BG Tile Pool */
    for (i = 0; i < 4; i++) {
        if (!g2.topis[i].active) continue;
        sy = 184 - (FX_TO_INT(g2.topis[i].y) - (int16_t)g2.camera_y);
        if (sy >= 16 && sy < 176) {
            uint8_t tx = (uint8_t)(FX_TO_INT(g2.topis[i].x) >> 3);
            uint8_t ty = (uint8_t)(sy >> 3);
            tile_pool_blit_preshifted((ty < 16) ? 1 : 2, tx, ty,
                                      (uint8_t)FX_TO_INT(g2.topis[i].x), &TOPI_BG_SPR);
        }
    }

    /* Hardware Sprites: Popo (2-layer), Vegetables, Icicles, Condor */
    vdp_clear_sprites();
    sy = 184 - (FX_TO_INT(g2.py) - (int16_t)g2.camera_y);
    if (sy >= 0 && sy < 192) {
        vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g2.px), (uint8_t)sy, 0, COL_LT_BLUE);
        vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g2.px), (uint8_t)sy, 4, COL_WHITE);
    }
    for (i = 0; i < G2_MAX_VEGGIES && sp_idx < 28; i++) {
        if (!g2.veggies[i].collected) {
            int16_t vy = 184 - ((int16_t)g2.veggies[i].y_px - (int16_t)g2.camera_y);
            if (vy >= 0 && vy < 192) {
                vdp_set_sprite(sp_idx++, g2.veggies[i].x_px, (uint8_t)vy, 8, COL_LT_GREEN);
            }
        }
    }
    if (g2.camera_y > 400) {
        int16_t cy = 184 - (550 - (int16_t)g2.camera_y);
        if (cy >= 0 && cy < 192) {
            vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g2.condor_x), (uint8_t)cy, 12, COL_DK_YELLOW);
        }
    }
}

const GameModule g2_module = { g2_init, g2_update, g2_draw };
