/**
 * player.c - STEAM HOUND Player Movement, Manual/Remote Valve Operation & Wire Logic
 */

#include "player.h"
#include "map.h"
#include "vdp.h"
#include "ui.h"
#include "sound.h"
#include "data/graphics.h"

#define WALK_SPEED          2
#define JUMP_IMPULSE        -11     /* 1〜2段（32px〜48px）を余裕を持って登るジャンプ力 (到達高度 55px) */
#define GRAVITY_ACCEL       1
#define MAX_FALL_SPEED      6

static bool s_prev_down = false;
static bool s_prev_trig_a = false;
static bool s_prev_trig_b = false;

/* Joystick and Trigger BIOS read wrappers */
static uint8_t read_stick(void)
{
    uint8_t res = msx_get_stick(0); /* 0 = Cursor keys */
    if (res == STICK_IDLE) {
        res = msx_get_stick(1);     /* 1 = Joystick 1 */
    }
    return res;
}

static bool read_trigger_a(void)
{
    /* Space or Joystick Trigger 1 */
    if (msx_get_trigger(0) != 0) return true;
    if (msx_get_trigger(1) != 0) return true;
    return false;
}

static bool read_trigger_b(void)
{
    /* Joystick Trigger 2 or 'M' key */
    if (msx_get_trigger(3) != 0) return true;
    /* Keyboard matrix row 4 bit 2 is 'M' key (0 = pressed) */
    if ((msx_snsmat(4) & 0x04) == 0) return true;
    return false;
}

/* STEP 1: Input and Manual/Remote Valve Operation */
void player_update_input_wire(void)
{
    uint8_t stick = read_stick();
    bool raw_trig_a = read_trigger_a(); /* Space / Button A */
    bool trig_a = (raw_trig_a && !s_prev_trig_a);
    s_prev_trig_a = raw_trig_a;

    bool raw_trig_b = read_trigger_b(); /* Button B / M key */
    bool trig_b = (raw_trig_b && !s_prev_trig_b);
    s_prev_trig_b = raw_trig_b;

    bool is_z = ((msx_snsmat(5) & 0x80) == 0); /* 'Z' key (Row 5, Bit 7) */
    static bool s_prev_jump = false;
    bool raw_jump = raw_trig_a; /* Space / Button A */
    bool jump_pressed = (raw_jump && !s_prev_jump);
    s_prev_jump = raw_jump;

    bool raw_breath = (is_z || raw_trig_b); /* Z / Button B / M */
    static bool s_prev_breath = false;
    bool breath_pressed = (raw_breath && !s_prev_breath);
    s_prev_breath = raw_breath;

    bool is_down = (stick == STICK_DOWN);
    bool down_pressed = (is_down && !s_prev_down);
    s_prev_down = is_down;

    /* =====================================================================
     * Steam Breath Attack
     * ===================================================================== */
    if (breath_pressed && g_ctx.player.state == PSTATE_NORMAL) {
        if (g_ctx.breath_timer > 0) {
            map_clear_breath();
        }
        int8_t d = (g_ctx.player.dir == DIR_RIGHT) ? 1 : -1;
        uint8_t origin_bx = (uint8_t)((g_ctx.player.px + ((d > 0) ? 12 : 3)) / BLOCK_PIXEL_SIZE);
        uint8_t ty = g_ctx.player.by;
        g_ctx.breath_bx = 0xFF;
        g_ctx.breath_len = 0;
        g_ctx.breath_by = ty;
        g_ctx.breath_dir = g_ctx.player.dir;

        for (uint8_t step = 0; step <= g_ctx.breath_range; ++step) {
            int8_t tx = (int8_t)origin_bx + (int8_t)(d * step);
            bool hit_self_or_origin = (step == 0);
            if (!hit_self_or_origin) {
                if (tx < 0 || tx >= PUZZLE_BLOCKS_X || map_is_wall((uint8_t)tx, ty)) {
                    break;
                }
                if (step == 1) g_ctx.breath_bx = (uint8_t)tx;
                g_ctx.breath_len = step;
                g_ctx.breath_timer = 8;
                map_redraw_cell((uint8_t)tx, ty);
            }

            /* Trap any BG Enemy at player cell, origin cell, or breath cell! */
            for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
                BgEnemy *be = &g_ctx.bg_enemies[i];
                if (be->state == BGE_WALK && be->y == ty &&
                    (hit_self_or_origin ? (be->x == origin_bx || be->x == g_ctx.player.bx) : (be->x == (uint8_t)tx))) {
                    if (be->kind == 2) {
                        /* Armored type: deflects breath in HARD mode; 1st hit strips armor in EASY mode */
                        if (!g_ctx.hard_mode) {
                            be->kind = 0;
                            be->dir = g_ctx.player.dir;
                            g_ctx.score += 100;
                            ui_update_status();
                        }
                        sound_play_se(SE_PUSH_BLOCK);
                    } else {
                        be->state = BGE_TRAPPED;
                        be->timer = 240;
                        be->fast = false;
                    }
                    map_redraw_cell(be->x, be->y);
                }
            }
            /* Stun any Sprite Enemy in breath path! */
            for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
                Enemy *e = &g_ctx.enemies[i];
                if (e->active && e->y == ty &&
                    (hit_self_or_origin ? (e->x == origin_bx || e->x == g_ctx.player.bx) : (e->x == (uint8_t)tx))) {
                    e->stun_timer = 150;
                }
            }
        }
        if (g_ctx.breath_timer > 0 || breath_pressed) {
            sound_play_se(SE_SWITCH);
        }
    }

    /* Normal Jump input */
    if (jump_pressed && g_ctx.player.is_grounded && g_ctx.player.state == PSTATE_NORMAL) {
        g_ctx.player.vy = JUMP_IMPULSE;
        g_ctx.player.is_grounded = false;
        sound_play_se(SE_JUMP);
    }

    /* Variable Jump Height: releasing jump early cuts upward velocity */
    if (!raw_jump && !g_ctx.player.is_grounded && g_ctx.player.vy < -3 && g_ctx.player.state == PSTATE_NORMAL) {
        g_ctx.player.vy = -3;
    }
}

/* STEP 2: Y-Axis Gravity and Vertical Resolution (すり抜け床 / One-Way Platforms) */
void player_update_vertical_gravity(void)
{
    if (g_ctx.player.state != PSTATE_NORMAL) return;

    /* Apply gravity */
    if (!g_ctx.player.is_grounded) {
        g_ctx.player.vy += GRAVITY_ACCEL;
        if (g_ctx.player.vy > MAX_FALL_SPEED) g_ctx.player.vy = MAX_FALL_SPEED;
    }

    int16_t next_py = g_ctx.player.py + g_ctx.player.vy;

    if (g_ctx.player.vy > 0) {
        /* Falling downward */
        uint8_t check_by = (uint8_t)((uint16_t)(next_py + 15) >> 4);
        uint8_t check_bx_l = (uint8_t)((uint16_t)(g_ctx.player.px + 2) >> 4);
        uint8_t check_bx_r = (uint8_t)((uint16_t)(g_ctx.player.px + 13) >> 4);

        if (check_by >= PUZZLE_BLOCKS_Y) {
            /* Bottom screen boundary */
            g_ctx.player.py = (int16_t)(PUZZLE_BLOCKS_Y - 1) * BLOCK_PIXEL_SIZE;
            g_ctx.player.vy = 0;
            g_ctx.player.is_grounded = true;
        } else if (map_is_solid(check_bx_l, check_by) || map_is_solid(check_bx_r, check_by)) {
            int16_t surf_py = (int16_t)check_by * BLOCK_PIXEL_SIZE;
            if (check_by >= 3 && check_by <= 9 && (check_by & 1)) {
                surf_py += 8;
            }
            /* One-way landing: only land if feet crossed surf_py from strictly above */
            if ((g_ctx.player.py + 15) < surf_py && (next_py + 15) >= surf_py) {
                g_ctx.player.py = surf_py - 16;
                g_ctx.player.vy = 0;
                g_ctx.player.is_grounded = true;
            } else {
                g_ctx.player.py = next_py;
                g_ctx.player.is_grounded = false;
            }
        } else {
            g_ctx.player.py = next_py;
            g_ctx.player.is_grounded = false;
        }
    } else if (g_ctx.player.vy < 0) {
        /* Jumping upward (allow slight entry into lower info row) */
        if (next_py < 8) {
            g_ctx.player.py = 8;
            g_ctx.player.vy = 0;
        } else {
            g_ctx.player.py = next_py;
        }
        g_ctx.player.is_grounded = false;
    } else {
        /* vy == 0: Check if pipe floor disappeared beneath feet */
        uint8_t check_by = (g_ctx.player.py + 16) / BLOCK_PIXEL_SIZE;
        uint8_t check_bx_l = (g_ctx.player.px + 2) / BLOCK_PIXEL_SIZE;
        uint8_t check_bx_r = (g_ctx.player.px + 13) / BLOCK_PIXEL_SIZE;

        if (check_by < PUZZLE_BLOCKS_Y && !map_is_solid(check_bx_l, check_by) && !map_is_solid(check_bx_r, check_by)) {
            g_ctx.player.is_grounded = false;
            g_ctx.player.vy = 1;
        }
    }

    g_ctx.player.by = (g_ctx.player.py + 4) / BLOCK_PIXEL_SIZE;
}

/* Animation state variables for 4 actions */
static uint8_t s_anim_tick = 0;
static uint8_t s_brake_timer = 0;
static bool s_is_moving = false;

/* STEP 3: X-Axis Horizontal Movement & Block Pushing */
void player_update_horizontal_push(void)
{
    if (g_ctx.player.state != PSTATE_NORMAL) {
        s_is_moving = false;
        return;
    }

    uint8_t stick = read_stick();
    int8_t move_dir = 0;

    if (stick == STICK_LEFT || stick == STICK_UP_LEFT || stick == STICK_DN_LEFT) {
        move_dir = -1;
        if (g_ctx.player.dir == DIR_RIGHT && g_ctx.player.is_grounded && s_is_moving) {
            s_brake_timer = 6;
        }
        g_ctx.player.dir = DIR_LEFT;
    } else if (stick == STICK_RIGHT || stick == STICK_UP_RIGHT || stick == STICK_DN_RIGHT) {
        move_dir = 1;
        if (g_ctx.player.dir == DIR_LEFT && g_ctx.player.is_grounded && s_is_moving) {
            s_brake_timer = 6;
        }
        g_ctx.player.dir = DIR_RIGHT;
    }

    s_is_moving = (move_dir != 0);

    if (move_dir == 0) return;

    int16_t next_px = g_ctx.player.px + (move_dir * WALK_SPEED);
    if (next_px < 0) next_px = 0;
    if (next_px > (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE) next_px = (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE;

    uint8_t check_bx = (move_dir > 0) ? (uint8_t)((uint16_t)(next_px + 15) >> 4) : (uint8_t)((uint16_t)next_px >> 4);
    uint8_t check_by_top = (uint8_t)((uint16_t)(g_ctx.player.py + 2) >> 4);
    uint8_t check_by_bot = (uint8_t)((uint16_t)(g_ctx.player.py + 14) >> 4);

    if (!map_is_wall(check_bx, check_by_top) && !map_is_wall(check_bx, check_by_bot)) {
        g_ctx.player.px = next_px;
    }

    g_ctx.player.bx = (uint8_t)((uint16_t)(g_ctx.player.px + 8) >> 4);
}

void player_render_sprites(SpriteAttr *out_sprites, uint8_t *inout_count)
{
    uint8_t idx = *inout_count;
    if (idx >= 30) return;

    s_anim_tick++;
    if (s_brake_timer > 0) {
        s_brake_timer--;
    }

    uint8_t sx = (uint8_t)g_ctx.player.px;
    uint8_t sy = (uint8_t)g_ctx.player.py - 1; /* TMS9918 Y offset is -1 */

    bool right = (g_ctx.player.dir == DIR_RIGHT);
    uint8_t pattern;
    uint8_t acc_pat;

    /* Determine Action, Body Frame, and Matching White Accent Frame */
    if (!g_ctx.player.is_grounded) {
        if (g_ctx.player.vy < -3) {
            pattern = right ? SPRITE_PAT_DOG_JUMP_R(1) : SPRITE_PAT_DOG_JUMP_L(1);
            acc_pat = right ? SPRITE_PAT_ACC_JUMP_R_1  : SPRITE_PAT_ACC_JUMP_L_1;
        } else if (g_ctx.player.vy > 3) {
            pattern = right ? SPRITE_PAT_DOG_JUMP_R(3) : SPRITE_PAT_DOG_JUMP_L(3);
            acc_pat = right ? SPRITE_PAT_DOG_ACCENT_R  : SPRITE_PAT_DOG_ACCENT_L;
        } else {
            pattern = right ? SPRITE_PAT_DOG_JUMP_R(2) : SPRITE_PAT_DOG_JUMP_L(2);
            acc_pat = right ? SPRITE_PAT_ACC_JUMP_R_1  : SPRITE_PAT_ACC_JUMP_L_1;
        }
    } else if (s_brake_timer > 0) {
        uint8_t bf = (s_brake_timer > 3) ? 1 : 2;
        pattern = right ? SPRITE_PAT_DOG_BRAKE_R(bf) : SPRITE_PAT_DOG_BRAKE_L(bf);
        acc_pat = right ? SPRITE_PAT_ACC_BRAKE_R     : SPRITE_PAT_ACC_BRAKE_L;
    } else if (s_is_moving) {
        uint8_t df = (s_anim_tick / 4) & 3;
        pattern = right ? SPRITE_PAT_DOG_DRIVE_R(df) : SPRITE_PAT_DOG_DRIVE_L(df);
        acc_pat = (df == 1)
            ? (right ? SPRITE_PAT_ACC_RUN_R_1 : SPRITE_PAT_ACC_RUN_L_1)
            : (right ? SPRITE_PAT_DOG_ACCENT_R : SPRITE_PAT_DOG_ACCENT_L);
    } else {
        uint8_t idf = (s_anim_tick / 16) & 3;
        pattern = right ? SPRITE_PAT_DOG_IDLE_R(idf) : SPRITE_PAT_DOG_IDLE_L(idf);
        acc_pat = (idf == 3)
            ? (right ? SPRITE_PAT_ACC_IDLE_R_3 : SPRITE_PAT_ACC_IDLE_L_3)
            : (right ? SPRITE_PAT_DOG_ACCENT_R : SPRITE_PAT_DOG_ACCENT_L);
    }

    /* Player 2-Layer Composite Sprite:
     *   Layer 0 (Top Priority): Crisp White (Face, Wand Tip, Ribbon, Boots, Sparks)
     *   Layer 1 (Main Body):    NOVA (Normal) = Light Green | NORA (Hard) = Light Red */
    out_sprites[idx].x = sx;
    out_sprites[idx].y = sy;
    out_sprites[idx].pattern = acc_pat;
    out_sprites[idx].color = COLOR_WHITE;
    idx++;

    if (idx < 32) {
        out_sprites[idx].x = sx;
        out_sprites[idx].y = sy;
        out_sprites[idx].pattern = pattern;
        out_sprites[idx].color = g_ctx.hard_mode ? COLOR_LIGHT_RED : COLOR_LIGHT_GREEN;
        idx++;
    }

    *inout_count = idx;
}
