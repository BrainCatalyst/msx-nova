#include "games/g3_pseudo3d.h"
#include "core/vdp_core.h"
#include "core/math_input.h"
#include "core/psg_driver.h"
#include "assets_g3.h"

extern union { G3Workspace g3; uint8_t raw[7936]; } ws;
#define g3 (ws.g3)

static const uint8_t *const G3_CORRIDOR_TABLES[8] = {
    G3_CORRIDOR_PHASE_0, G3_CORRIDOR_PHASE_1, G3_CORRIDOR_PHASE_2, G3_CORRIDOR_PHASE_3,
    G3_CORRIDOR_PHASE_4, G3_CORRIDOR_PHASE_5, G3_CORRIDOR_PHASE_6, G3_CORRIDOR_PHASE_7
};

static uint8_t g3_project_x(uint8_t wx, uint8_t z) {
    int16_t dx = (int16_t)wx - 128;
    int16_t sx = 128 + ((dx * (int16_t)SCALE_LUT256[z]) >> 8);
    if (sx < 0) sx = 0;
    if (sx > 240) sx = 240;
    return (uint8_t)sx;
}

static uint8_t g3_project_y(uint8_t wy, uint8_t z) {
    int16_t dy = (int16_t)wy - 88;
    int16_t sy = 88 + ((dy * (int16_t)SCALE_LUT256[z]) >> 8);
    if (sy < 16) sy = 16;
    if (sy > 176) sy = 176;
    return (uint8_t)sy;
}

static uint8_t g3_z_size_pat(uint8_t base_slot, uint8_t z) {
    /* z < 85 -> 8x8 (+8), 85 <= z < 170 -> 12x12 (+4), z >= 170 -> 16x16 (+0) */
    uint8_t sz_off = (z < 85) ? 8 : ((z < 170) ? 4 : 0);
    return (uint8_t)(base_slot * 12 + sz_off);
}

static void g3_setup_room(uint8_t r_idx) {
    uint8_t i;
    g3.room_idx = r_idx;
    g3.barrier_cycle = 0;
    g3.barrier_on = 0;
    g3.roller_x = INT_TO_FX(40);
    g3.roller_vx = 24;
    g3.room3_timer = 45U * 60U;

    for (i = 0; i < G3_MAX_ENEMIES; i++) g3.enemies[i].active = 0;
    for (i = 0; i < G3_MAX_EBULLETS; i++) g3.ebullets[i].active = 0;

    if (r_idx == 0) {
        /* Room 1: 1 Core (HP 16) + 2 Turrets (HP 8) */
        g3.enemies[0] = (G3Enemy){128, 72, 20, 0, 0, 1, 0, 16, 40, 0};
        g3.enemies[1] = (G3Enemy){72,  76, 30, 0, 0, 1, 1, 8,  60, 0};
        g3.enemies[2] = (G3Enemy){184, 76, 30, 0, 0, 1, 1, 8,  75, 0};
    } else if (r_idx == 1) {
        /* Room 2: 2 Cores + Periodic Electric Barrier */
        g3.enemies[0] = (G3Enemy){96,  72, 20, 0, 0, 1, 0, 16, 50, 0};
        g3.enemies[1] = (G3Enemy){160, 72, 20, 0, 0, 1, 0, 16, 70, 0};
    } else if (r_idx == 2) {
        /* Room 3: 2 Cores + Roller + 45s Timer */
        g3.enemies[0] = (G3Enemy){88,  72, 20, 0, 0, 1, 0, 16, 45, 0};
        g3.enemies[1] = (G3Enemy){168, 72, 20, 0, 0, 1, 0, 16, 65, 0};
    } else if (r_idx == 3) {
        /* Room 4: 3 Cores + 2 Turrets + Barrier + Rush Soldiers */
        g3.enemies[0] = (G3Enemy){80,  72, 20, 0, 0, 1, 0, 16, 40, 0};
        g3.enemies[1] = (G3Enemy){128, 72, 20, 0, 0, 1, 0, 16, 55, 0};
        g3.enemies[2] = (G3Enemy){176, 72, 20, 0, 0, 1, 0, 16, 70, 0};
        g3.enemies[3] = (G3Enemy){64,  88, 35, 0, 0, 1, 1, 8,  45, 0};
        g3.enemies[4] = (G3Enemy){192, 88, 35, 0, 0, 1, 1, 8,  65, 0};
    } else {
        /* Boss Room: Defense System GARAF */
        g3.enemies[0] = (G3Enemy){80,  72, 24, 0, 0, 1, 4, 24, 40, 0}; /* Left Sensor */
        g3.enemies[1] = (G3Enemy){176, 72, 24, 0, 0, 1, 4, 24, 55, 0}; /* Right Sensor */
        g3.enemies[2] = (G3Enemy){128, 64, 16, 0, 0, 1, 5, 48, 30, 0}; /* Central Core */
    }
    /* Powerup Capsule */
    g3.enemies[6] = (G3Enemy){40, 48, 40, 2, 0, 1, 3, 2, 0, (uint8_t)((r_idx % 6) + 1)};
}

static void g3_load_3d_sgt(void) {
    /* Load 3-stage scaled SGT patterns into VRAM 0x3800 */
    vdp_write_vram(VRAM_SGT_BASE + 0 * 32,  G3_SPRITE0_SZ16, 32);
    vdp_write_vram(VRAM_SGT_BASE + 4 * 32,  G3_SPRITE0_SZ12, 32);
    vdp_write_vram(VRAM_SGT_BASE + 8 * 32,  G3_SPRITE0_SZ8,  32);
    vdp_write_vram(VRAM_SGT_BASE + 12 * 32, G3_SPRITE1_SZ16, 32);
    vdp_write_vram(VRAM_SGT_BASE + 16 * 32, G3_SPRITE1_SZ12, 32);
    vdp_write_vram(VRAM_SGT_BASE + 20 * 32, G3_SPRITE1_SZ8,  32);
}

static void g3_update_hud(void) {
    char buf[33];
    uint8_t i;
    static const char wpn_ch[7] = {'N', 'M', 'S', 'L', 'F', 'B', 'R'};
    for (i = 0; i < 32; i++) buf[i] = ' ';
    buf[32] = '\0';
    buf[0] = 'R'; buf[1] = 'O'; buf[2] = 'O'; buf[3] = 'M';
    buf[5] = (char)('1' + g3.room_idx);
    buf[8] = 'W'; buf[9] = 'P'; buf[10] = 'N'; buf[11] = ':';
    buf[12] = wpn_ch[g3.weapon];
    buf[15] = 'L'; buf[16] = 'I'; buf[17] = 'V'; buf[18] = ':';
    buf[19] = (char)('0' + g3.lives);
    vdp_print_hud(0, 0, buf);
}

static void g3_init(void) {
    uint8_t i;
    backdrop_color = COL_BLACK;
    vdp_write_reg(7, COL_BLACK);
    vdp_load_hud_font(COL_WHITE, COL_BLACK);
    g3_load_3d_sgt();
    vdp_clear_pnt(0);
    vdp_clear_sprites();

    g3.px = INT_TO_FX(128);
    g3.py = INT_TO_FX(152);
    g3.jump_vy = 0;
    g3.jumping = 0;
    g3.ducking = 0;
    g3.aim_dir = 0;
    g3.weapon = WPN_NORMAL;
    g3.rapid_level = 0;
    g3.barrier_timer = 0;
    g3.fire_cooldown = 0;
    g3.invuln_timer = 0;
    g3.advance_timer = 0;
    g3.depth_phase = 0;
    g3.cleared = 0;
    g3.score = 0;
    g3.lives = 3;

    for (i = 0; i < G3_MAX_BULLETS; i++) g3.bullets[i].active = 0;
    g3_setup_room(0);
    g3_update_hud();
    psg_play_bgm(BGM_G3_A, 0, 0);
}

static void g3_fire_weapon(void) {
    uint8_t i;
    int8_t spread_vx[5] = {-24, -12, 0, 12, 24};
    uint8_t count = (g3.weapon == WPN_SPREAD) ? 5 : 1;
    uint8_t spawned = 0;

    for (i = 0; i < G3_MAX_BULLETS && spawned < count; i++) {
        if (!g3.bullets[i].active) {
            g3.bullets[i].active = 1;
            g3.bullets[i].x = g3.px;
            g3.bullets[i].y = g3.ducking ? (g3.py + INT_TO_FX(8)) : g3.py;
            g3.bullets[i].z = 232;
            g3.bullets[i].vz = (g3.weapon == WPN_MACHINE || g3.rapid_level) ? -12 : -8;
            g3.bullets[i].vx = (g3.weapon == WPN_SPREAD) ? spread_vx[spawned]
                               : ((g3.aim_dir == 1) ? -12 : ((g3.aim_dir == 2) ? 12 : 0));
            g3.bullets[i].vy = (g3.aim_dir > 0) ? -12 : -6;
            g3.bullets[i].kind = (g3.weapon == WPN_LASER) ? 1 : ((g3.weapon == WPN_FIRE) ? 2 : 0);
            g3.bullets[i].angle_phase = 0;
            spawned++;
        }
    }
    if (spawned > 0) psg_play_sfx(SFX_SHOT);
}

static void g3_update(void) {
    uint8_t i, j, cores_alive = 0;

    if (g3.cleared) return;

    /* 32-frame 8-phase corridor advance animation */
    if (g3.advance_timer > 0) {
        g3.advance_timer--;
        g3.depth_phase = (uint8_t)((g3.depth_phase + 1) & 7);
        if (g3.advance_timer == 0) {
            if (g3.room_idx < 4) {
                g3_setup_room((uint8_t)(g3.room_idx + 1));
                g3_update_hud();
            } else {
                g3.cleared = 1;
            }
        }
        return;
    }

    if (g3.barrier_timer > 0) g3.barrier_timer--;
    if (g3.fire_cooldown > 0) g3.fire_cooldown--;
    if (g3.invuln_timer > 0) g3.invuln_timer--;

    /* Player Horizontal Move (1.5 px/f = 24 fx/f, X=24..232) */
    if (input.held & BTN_LEFT) {
        g3.px -= 24;
        if (FX_TO_INT(g3.px) < 24) g3.px = INT_TO_FX(24);
    }
    if (input.held & BTN_RIGHT) {
        g3.px += 24;
        if (FX_TO_INT(g3.px) > 232) g3.px = INT_TO_FX(232);
    }

    g3.ducking = (!g3.jumping && (input.held & BTN_DOWN)) ? 1 : 0;
    if (input.held & BTN_UP) {
        g3.aim_dir = (input.held & BTN_LEFT) ? 1 : ((input.held & BTN_RIGHT) ? 2 : 0);
    } else {
        g3.aim_dir = 0;
    }

    /* Somersault Jump (BTN_B) */
    if (!g3.jumping && (input.pressed & BTN_B)) {
        g3.jumping = 1;
        g3.jump_vy = -64;
        psg_play_sfx(SFX_JUMP);
    }
    if (g3.jumping) {
        g3.jump_vy += 4;
        g3.py += g3.jump_vy;
        if (FX_TO_INT(g3.py) >= 152) {
            g3.py = INT_TO_FX(152);
            g3.jumping = 0;
        }
    }

    /* Shooting (BTN_A) */
    if (g3.fire_cooldown == 0 && ((input.pressed & BTN_A) ||
        (g3.weapon == WPN_MACHINE && (input.held & BTN_A)))) {
        g3_fire_weapon();
        g3.fire_cooldown = (g3.weapon == WPN_MACHINE) ? 6 : (g3.rapid_level ? 5 : 10);
    }

    /* Room 2/4 Periodic Electric Barrier (90F ON / 60F OFF) */
    if (g3.room_idx == 1 || g3.room_idx == 3) {
        g3.barrier_cycle = (uint16_t)((g3.barrier_cycle + 1) % 150);
        g3.barrier_on = (g3.barrier_cycle < 90) ? 1 : 0;
    }

    /* Room 3 Spiked Roller */
    if (g3.room_idx == 2) {
        g3.roller_x += g3.roller_vx;
        if (FX_TO_INT(g3.roller_x) < 32 || FX_TO_INT(g3.roller_x) > 216) g3.roller_vx = -g3.roller_vx;
        if (!g3.jumping && g3.barrier_timer == 0 && g3.invuln_timer == 0) {
            int16_t dx = FX_TO_INT(g3.px) - FX_TO_INT(g3.roller_x);
            if (dx > -12 && dx < 12) g3.invuln_timer = 90;
        }
    }

    /* Update Player Bullets & Hit Enemies */
    for (i = 0; i < G3_MAX_BULLETS; i++) {
        G3Bullet *b = &g3.bullets[i];
        uint8_t bx, by;
        if (!b->active) continue;
        b->x += b->vx;
        b->y += b->vy;
        if (b->kind == 2) { /* Spiral Fireball */
            b->angle_phase = (uint8_t)((b->angle_phase + 4) & 63);
            b->x += (SIN_LUT64[b->angle_phase] >> 3);
        }
        if ((int16_t)b->z + b->vz <= 16) {
            b->active = 0;
            continue;
        }
        b->z = (uint8_t)(b->z + b->vz);
        bx = g3_project_x((uint8_t)FX_TO_INT(b->x), b->z);
        by = g3_project_y((uint8_t)FX_TO_INT(b->y), b->z);

        if (g3.barrier_on && b->z < 50) {
            b->active = 0; /* Reflected by electric barrier */
            continue;
        }

        for (j = 0; j < G3_MAX_ENEMIES; j++) {
            G3Enemy *e = &g3.enemies[j];
            int16_t dx, dy;
            if (!e->active) continue;
            /* Boss Core (kind 5) protected until both sensors (kind 4) are destroyed */
            if (e->kind == 5 && (g3.enemies[0].active || g3.enemies[1].active)) continue;

            dx = (int16_t)bx - (int16_t)g3_project_x(e->x, e->z);
            dy = (int16_t)by - (int16_t)g3_project_y(e->y, e->z);
            if (dx > -16 && dx < 16 && dy > -16 && dy < 16) {
                uint8_t dmg = (b->kind == 1 || b->kind == 2) ? 2 : 1;
                if (b->kind != 1) b->active = 0; /* Laser pierces */
                if (e->hp <= dmg) {
                    e->active = 0;
                    g3.score += 500;
                    psg_play_sfx(SFX_EXPLODE);
                    if (e->kind == 3 && e->drop_wpn > 0) {
                        if (e->drop_wpn == WPN_BARRIER) g3.barrier_timer = 900;
                        else if (e->drop_wpn == WPN_RAPID) g3.rapid_level = 1;
                        else g3.weapon = (G3WeaponType)e->drop_wpn;
                        psg_play_sfx(SFX_POWERUP);
                        g3_update_hud();
                    }
                } else {
                    e->hp -= dmg;
                }
                break;
            }
        }
    }

    /* Enemy AI & Room Clear Check */
    for (i = 0; i < G3_MAX_ENEMIES; i++) {
        G3Enemy *e = &g3.enemies[i];
        if (!e->active) continue;
        if (e->kind == 0 || e->kind == 4 || e->kind == 5) cores_alive++;
        if (e->kind == 3) {
            e->x += e->vx;
            if (e->x > 220) e->active = 0;
        }
        if (e->fire_timer > 0) {
            e->fire_timer--;
        } else if (e->kind != 3) {
            e->fire_timer = 90;
            for (j = 0; j < G3_MAX_EBULLETS; j++) {
                if (!g3.ebullets[j].active) {
                    g3.ebullets[j].active = 1;
                    g3.ebullets[j].x = INT_TO_FX(e->x);
                    g3.ebullets[j].y = INT_TO_FX(e->y);
                    g3.ebullets[j].z = e->z;
                    g3.ebullets[j].vz = 4;
                    g3.ebullets[j].vx = (FX_TO_INT(g3.px) - (int16_t)e->x) >> 4;
                    g3.ebullets[j].vy = 4;
                    break;
                }
            }
        }
    }

    /* Enemy Bullets approaching foreground */
    for (i = 0; i < G3_MAX_EBULLETS; i++) {
        G3Bullet *eb = &g3.ebullets[i];
        if (!eb->active) continue;
        eb->x += eb->vx;
        eb->y += eb->vy;
        if ((uint16_t)eb->z + eb->vz >= 248) {
            if (!g3.jumping && g3.barrier_timer == 0 && g3.invuln_timer == 0) {
                int16_t dx = FX_TO_INT(g3.px) - FX_TO_INT(eb->x);
                if (dx > -10 && dx < 10 && !g3.ducking) {
                    g3.invuln_timer = 90;
                }
            }
            eb->active = 0;
        } else {
            eb->z = (uint8_t)(eb->z + eb->vz);
        }
    }

    if (cores_alive == 0) {
        g3.advance_timer = 32;
        psg_play_sfx(SFX_POWERUP);
    }
}

static void g3_draw(void) {
    uint8_t row, col, i;
    uint8_t sp_idx = 0;
    const uint8_t *persp = G3_CORRIDOR_TABLES[g3.depth_phase];

    /* 8-phase perspective corridor PNT (rows 4..19, mirrored left->right) */
    {
        static uint8_t last_phase = 0xFF;
        if (g3.depth_phase != last_phase) {
            uint8_t *dst = &ram_pnt[4U * 32U];
            const uint8_t *src = persp;
            last_phase = g3.depth_phase;
            for (row = 0; row < 16; row++) {
                for (col = 0; col < 16; col++) {
                    uint8_t t = *src++;
                    dst[col] = t;
                    dst[31 - col] = t;
                }
                dst += 32;
            }
        }
    }

    vdp_clear_sprites();

    /* Player Bill (2-layer multicolor sprite at z=240) */
    if (g3.invuln_timer == 0 || (frame_cnt & 2)) {
        uint8_t py = (uint8_t)FX_TO_INT(g3.py);
        uint8_t pcol = (g3.barrier_timer > 0 && (frame_cnt & 4)) ? COL_CYAN : COL_LT_RED;
        vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g3.px), py, 0, pcol);
        if (!g3.ducking) {
            vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g3.px), (uint8_t)(py + 12), 0, COL_DK_BLUE);
        }
    }

    /* Z-Scaled Enemies */
    for (i = 0; i < G3_MAX_ENEMIES && sp_idx < 24; i++) {
        G3Enemy *e = &g3.enemies[i];
        if (!e->active) continue;
        vdp_set_sprite(sp_idx++, g3_project_x(e->x, e->z), g3_project_y(e->y, e->z),
                       g3_z_size_pat(1, e->z), (e->kind == 3) ? COL_LT_YELLOW : COL_MED_RED);
    }

    /* Bullets */
    for (i = 0; i < G3_MAX_BULLETS && sp_idx < 30; i++) {
        G3Bullet *b = &g3.bullets[i];
        if (!b->active) continue;
        vdp_set_sprite(sp_idx++, g3_project_x((uint8_t)FX_TO_INT(b->x), b->z),
                       g3_project_y((uint8_t)FX_TO_INT(b->y), b->z),
                       g3_z_size_pat(1, b->z), COL_WHITE);
    }
    for (i = 0; i < G3_MAX_EBULLETS && sp_idx < 32; i++) {
        G3Bullet *eb = &g3.ebullets[i];
        if (!eb->active) continue;
        vdp_set_sprite(sp_idx++, g3_project_x((uint8_t)FX_TO_INT(eb->x), eb->z),
                       g3_project_y((uint8_t)FX_TO_INT(eb->y), eb->z),
                       g3_z_size_pat(1, eb->z), COL_MAGENTA);
    }
}

const GameModule g3_module = { g3_init, g3_update, g3_draw };
