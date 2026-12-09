/**
 * game.c - STEAM HOUND Game Loop & Steampunk Pipeline Controller
 */

#include "game.h"
#include "map.h"
#include "player.h"
#include "enemy.h"
#include "ui.h"
#include "vdp.h"
#include "data/graphics.h"
#include "data/stage1.h"
#include "data/title_data.h"
#include "sound.h"

GameContext g_ctx;
static bool s_prev_retry_key = false;
static bool s_prev_esc_key = false;
static bool s_prev_l_key = false;
static bool s_prev_c_key = false;
static bool s_prev_s_key = false;
static uint8_t s_sound_track = 1;
static uint8_t s_state_timer = 0;
static uint8_t s_debug_stage = 1;
static bool s_prev_space_key = false;
static const uint8_t s_stage_bgms[3] = {
    BGM_STAGE_LOCOMOTIVE, BGM_STAGE_WALTZ, BGM_STAGE_NOCTURNE
};

static void render_all_sprites(void)
{
    SpriteAttr sprites[32];
    uint8_t sprite_count = 0;
    player_render_sprites(sprites, &sprite_count);
    enemies_render_sprites(sprites, &sprite_count);
    vdp_update_sprites(sprites, sprite_count);
}

static void draw_popup_box(const char *l1, const char *l2)
{
    static const char s_border[] = "#----------------#";
    ui_print_text(7, 10, s_border);
    ui_print_text(7, 11, l1);
    ui_print_text(7, 12, l2);
    ui_print_text(7, 13, s_border);
}

void game_init(void)
{
    g_ctx.state = GAME_STATE_TITLE;
    g_ctx.current_stage = 1;
    g_ctx.hard_mode = false;
    g_ctx.score = 0;
    g_ctx.lives = 5;

    sound_init();
    title_show();
    sound_set_bgm(BGM_TITLE_PROPOSAL_1);
}

#define SYS_JIFFY (*(volatile uint16_t *)0xFC9E)
static uint16_t s_prev_jiffy = 0;

void game_start_stage(uint8_t stage_num)
{
    g_ctx.current_stage = stage_num;
    g_ctx.stage_start_score = g_ctx.score;

    uint8_t st_idx = (stage_num - 1) % NUM_STAGES;
    map_load_stage(&g_stages[st_idx]);
    ui_init_panel();
    ui_update_status();

    /* Show Stage Start banner & freeze gameplay briefly so player doesn't die immediately */
    draw_popup_box("| STAGE    START |", g_ctx.hard_mode ? "|   NORA  HARD   |" : "|  NOVA  NORMAL  |");
    ui_print_num(15, 11, g_ctx.current_stage, 2);
    vdp_flush_screen();
    vdp_write_data(VRAM_NAME_TABLE, g_screen_buf, 768);
    render_all_sprites();

    g_ctx.state = GAME_STATE_STAGE_START;
    s_state_timer = 75;
    s_prev_jiffy = SYS_JIFFY;
    sound_set_bgm(BGM_STAGE_START);
}

static void trigger_player_hit(void);

static void update_stage_timer(void)
{
    uint16_t now = SYS_JIFFY;
    uint16_t dt = now - s_prev_jiffy;
    s_prev_jiffy = now;
    if (dt == 0) dt = 1;
    if (dt > 10) dt = 10;

    g_ctx.time_tick += (uint8_t)dt;
    if (g_ctx.time_tick >= 60) {
        g_ctx.time_tick -= 60;
        if (g_ctx.hard_mode && g_ctx.potion_timer > 0) {
            g_ctx.potion_timer--;
            if (g_ctx.potion_timer == 0) {
                g_ctx.breath_range = 2;
            }
        }
        if (g_ctx.time_left > 0) {
            g_ctx.time_left--;

            /* At 10 seconds left: HURRY UP! Speed up all enemies & switch BGM! */
            if (g_ctx.time_left == 10 && !g_ctx.hurry_up) {
                g_ctx.hurry_up = true;
                sound_set_bgm(BGM_HURRY_OVERHEAT);
            }
            ui_update_status();
            if (g_ctx.time_left == 0) {
                trigger_player_hit();
                return;
            }
        }
    }
}

static void check_item_pickup(void)
{
    uint8_t pbx = g_ctx.player.bx;
    uint8_t pby = g_ctx.player.by;

    for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
        GameItem *it = &g_ctx.items[i];
        if (it->active && !it->collected && it->x == pbx && it->y == pby) {
            it->collected = true;
            map_redraw_cell(it->x, it->y);

            g_ctx.score += 500;
            if (it->type == OBJ_STEAM_UP_ITEM) {
                g_ctx.breath_range = 4;
                g_ctx.potion_timer = g_ctx.hard_mode ? 15 : 0;
                sound_play_se(SE_POTION);
            } else if (it->type == OBJ_TARGET_ITEM) {
                g_ctx.targets_collected++;
                sound_play_se(SE_ITEM_COIN);

                /* Count total target items in stage */
                uint8_t total_targets = 0;
                for (uint8_t k = 0; k < g_ctx.item_count; ++k) {
                    if (g_ctx.items[k].type == OBJ_TARGET_ITEM) total_targets++;
                }

                /* If all target items collected: Clear Sweep Stage! */
                if (total_targets > 0 && g_ctx.targets_collected >= total_targets) {
                    g_ctx.door_open = true;
                }
            }
            ui_update_status();
        }
    }
}

static void trigger_player_hit(void)
{
    if (g_ctx.lives > 0) g_ctx.lives--;
    ui_update_status();
    sound_stop();

    if (g_ctx.lives == 0) {
        g_ctx.state = GAME_STATE_GAME_OVER;
        s_state_timer = 150;
        draw_popup_box("|   GAME  OVER   |", "| SCORE    00000 |");
        ui_print_num(18, 12, g_ctx.score, 5);
        vdp_flush_screen();
        vdp_update_sprites(0, 0);
        sound_set_bgm(BGM_GAME_OVER);
        sound_play_se(SE_DAMAGE);
        return;
    }

    game_start_stage(g_ctx.current_stage);
    sound_play_se(SE_DAMAGE);
}

static bool player_hits_box(uint8_t ex, uint8_t ey)
{
    int16_t dx = (int16_t)g_ctx.player.px - (int16_t)ex;
    int16_t dy = (int16_t)g_ctx.player.py - (int16_t)ey;
    return ((uint16_t)(dx + 7) < 15) && ((uint16_t)(dy + 7) < 15);
}

static void check_enemy_collision(void)
{
    for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
        Enemy *e = &g_ctx.enemies[i];
        if (!e->active) continue;

        uint8_t ex = (uint8_t)((e->x << 4) + e->px);
        uint8_t ey = (uint8_t)((e->y << 4) + e->py);

        /* AABB collision check (12x12 inner box) */
        if (player_hits_box(ex, ey)) {
            if (e->stun_timer > 0) {
                /* Kick stunned sprite enemy! */
                e->active = false;
                g_ctx.score += 500;
                sound_play_se(SE_ENGINE_START);
                ui_update_status();
                continue;
            }
            trigger_player_hit();
            return;
        }
    }

    /* Check collision with BG Character-based Enemies */
    uint8_t pbx = g_ctx.player.bx;
    uint8_t pby = g_ctx.player.by;
    for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
        BgEnemy *be = &g_ctx.bg_enemies[i];
        if (be->state == BGE_NONE) continue;
        if (be->state == BGE_TRAPPED && be->x == pbx && be->y == pby) {
            /* Kick trapped Steam Ball! */
            be->state = BGE_ROLLING;
            be->dir = g_ctx.player.dir;
            be->fast = false;
            be->timer = 0;
            be->combo = 0;
            sound_play_se(SE_JUMP);
            map_redraw_cell(be->x, be->y);
        } else if (be->state == BGE_WALK) {
            uint8_t ex = (uint8_t)(be->x << 4);
            uint8_t ey = (uint8_t)(be->y << 4);
            if (g_ctx.is_sweep_stage && be->y >= 2 && be->y <= 8 && !(be->y & 1)) {
                ey += 8;
            }
            if (player_hits_box(ex, ey)) {
                trigger_player_hit();
                return;
            }
        }
    }
}

/* STEP 1 -> STEP 5 PIPELINE */
void game_update_frame(void)
{
    if (g_ctx.state == GAME_STATE_TITLE) {
        vdp_wait_vsync();
        title_update();
        sound_update();

        static bool s_prev_lr = false;
        uint8_t row8_t = msx_snsmat(8);
        uint8_t stick_t = msx_get_stick(0);
        if (stick_t == 0) stick_t = msx_get_stick(1);
        bool lr_pressed = ((row8_t & 0xF0) != 0xF0) ||
                          (stick_t == STICK_LEFT) || (stick_t == STICK_RIGHT) ||
                          (stick_t == STICK_UP)   || (stick_t == STICK_DOWN);
        if (lr_pressed && !s_prev_lr) {
            g_ctx.hard_mode = !g_ctx.hard_mode;
            sound_play_se(SE_SWITCH);
            title_draw_mode(g_ctx.hard_mode);
        }
        s_prev_lr = lr_pressed;

        /* Check Space key (trigger 0) or Joystick 1 (trigger 1) */
        if (msx_get_trigger(0) || msx_get_trigger(1)) {
            vdp_init_screen2();
            graphics_load_all();
            game_start_stage(1);
            vdp_display_on();
        }
        return;
    }

    if (g_ctx.state == GAME_STATE_STAGE_START) {
        vdp_wait_vsync();
        sound_update();
        if (s_state_timer > 0) {
            s_state_timer--;
        } else {
            ui_erase_debug_menu();
            vdp_flush_screen();
            g_ctx.state = GAME_STATE_PLAYING;
            s_prev_jiffy = SYS_JIFFY;
            sound_set_bgm(s_stage_bgms[g_ctx.current_stage % 3]);
        }
        return;
    }

    if (g_ctx.state == GAME_STATE_STAGE_CLEAR) {
        map_update_animations();
        vdp_wait_vsync();
        sound_update();
        vdp_flush_screen();

        if (s_state_timer > 0) {
            s_state_timer--;
        } else if (g_ctx.current_stage >= NUM_STAGES) {
            vdp_update_sprites(0, 0);
            draw_popup_box("|CONGRATULATIONS!|", "| ALL 16 STAGES! |");
            vdp_flush_screen();
            g_ctx.state = GAME_STATE_ALL_CLEAR;
            s_state_timer = 240;
        } else {
            game_start_stage(g_ctx.current_stage + 1);
        }
        return;
    }

    if (g_ctx.state == GAME_STATE_ALL_CLEAR) {
        vdp_wait_vsync();
        sound_update();
        if (s_state_timer > 0) {
            s_state_timer--;
            if (s_state_timer < 210 && (msx_get_trigger(0) || msx_get_trigger(1))) {
                s_state_timer = 0;
            }
        } else {
            g_ctx.state = GAME_STATE_TITLE;
            g_ctx.lives = 5;
            g_ctx.score = 0;
            title_show();
            sound_set_bgm(BGM_TITLE_MAIN);
        }
        return;
    }

    if (g_ctx.state == GAME_STATE_GAME_OVER) {
        vdp_wait_vsync();
        sound_update();
        if (s_state_timer > 0) {
            s_state_timer--;
        } else {
            g_ctx.state = GAME_STATE_TITLE;
            g_ctx.lives = 5;
            g_ctx.score = 0;
            title_show();
            sound_set_bgm(BGM_TITLE_MAIN);
        }
        return;
    }

    /* Check ESC key to enter or resume Debug Mode */
    bool esc_pressed = ((msx_snsmat(7) & 0x04) == 0);
    if (g_ctx.state == GAME_STATE_DEBUG) {
        vdp_wait_vsync();
        sound_update();

        /* ESC: Resume current game without changing stage */
        if (esc_pressed && !s_prev_esc_key) {
            s_prev_esc_key = true;
            ui_erase_debug_menu();
            g_ctx.state = GAME_STATE_PLAYING;
            sound_set_bgm(g_ctx.hurry_up ? BGM_HURRY_OVERHEAT : s_stage_bgms[g_ctx.current_stage % 3]);
            vdp_flush_screen();
            return;
        }
        s_prev_esc_key = esc_pressed;

        /* Check SPACE key, RETURN key, or Joystick Trigger to START selected stage */
        uint8_t row8_dbg = msx_snsmat(8);
        uint8_t row7_dbg = msx_snsmat(7);
        bool space_pressed = ((row8_dbg & 0x01) == 0) || ((row7_dbg & 0x80) == 0) || msx_get_trigger(0) || msx_get_trigger(1);
        if (space_pressed && !s_prev_space_key) {
            s_prev_space_key = true;
            ui_erase_debug_menu();
            g_ctx.state = GAME_STATE_PLAYING;
            game_start_stage(s_debug_stage);
            return;
        }
        s_prev_space_key = space_pressed;

        /* Stage Select [<-] / [->] or Joystick Left/Right: only updates selection! */
        static bool s_prev_left_key = false;
        static bool s_prev_right_key = false;
        bool dbg_redraw = false;
        bool left_pressed = ((row8_dbg & (1 << 4)) == 0) || (msx_get_stick(0) == STICK_LEFT) || (msx_get_stick(1) == STICK_LEFT);
        bool right_pressed = ((row8_dbg & (1 << 7)) == 0) || (msx_get_stick(0) == STICK_RIGHT) || (msx_get_stick(1) == STICK_RIGHT);

        if (left_pressed && !s_prev_left_key) {
            s_debug_stage = (s_debug_stage > 1) ? (s_debug_stage - 1) : NUM_STAGES;
            dbg_redraw = true;
        }
        s_prev_left_key = left_pressed;

        if (right_pressed && !s_prev_right_key) {
            s_debug_stage = (s_debug_stage < NUM_STAGES) ? (s_debug_stage + 1) : 1;
            dbg_redraw = true;
        }
        s_prev_right_key = right_pressed;

        /* Add Lives [L] (Row 4, Bit 1) */
        bool l_pressed = ((msx_snsmat(4) & (1 << 1)) == 0);
        if (l_pressed && !s_prev_l_key) {
            s_prev_l_key = true;
            g_ctx.lives = (g_ctx.lives < 7) ? (g_ctx.lives + 1) : 1;
            ui_update_status();
            dbg_redraw = true;
        }
        s_prev_l_key = l_pressed;

        /* Sound Test [S] (Row 5, Bit 0) */
        bool s_pressed = ((msx_snsmat(5) & (1 << 0)) == 0);
        if (s_pressed && !s_prev_s_key) {
            s_prev_s_key = true;
            s_sound_track = (s_sound_track & 7) + 1;
            sound_set_bgm(s_sound_track - 1);
            dbg_redraw = true;
        }
        s_prev_s_key = s_pressed;

        /* Toggle EASY / HARD Mode [M] (Row 4, Bit 2) */
        bool m_pressed = ((msx_snsmat(4) & (1 << 2)) == 0);
        if (m_pressed && !s_prev_c_key) {
            s_prev_c_key = true;
            g_ctx.hard_mode = !g_ctx.hard_mode;
            sound_play_se(SE_SWITCH);
            dbg_redraw = true;
        }
        s_prev_c_key = m_pressed;

        if (dbg_redraw) {
            ui_draw_debug_menu(s_debug_stage, s_sound_track);
            vdp_flush_screen();
        }
        return;
    }

    if (esc_pressed && !s_prev_esc_key) {
        s_prev_esc_key = true;
        g_ctx.state = GAME_STATE_DEBUG;
        s_debug_stage = g_ctx.current_stage;
        sound_stop();
        vdp_update_sprites(0, 0); /* Hide sprites under debug window */
        ui_draw_debug_menu(s_debug_stage, s_sound_track);
        vdp_wait_vsync();
        vdp_flush_screen();
        return;
    }
    s_prev_esc_key = esc_pressed;

    /* Allow Stage Reset with 'R' key (Row 4, Bit 7) */
    bool retry_key = ((msx_snsmat(4) & 0x80) == 0);
    if (retry_key && !s_prev_retry_key) {
        s_prev_retry_key = true;
        game_start_stage(g_ctx.current_stage);
        return;
    }

    s_prev_retry_key = retry_key;

    /* STEP 1: Player Input, Manual Valve & Wire Handling */
    player_update_input_wire();

    /* STEP 2: Y-Axis Gravity */
    player_update_vertical_gravity();

    /* STEP 3: X-Axis Horizontal Movement */
    player_update_horizontal_push();

    /* STEP 4: Enemy AI Movement & Stage Countdown Timer */
    update_stage_timer();
    if (g_ctx.state != GAME_STATE_PLAYING) {
        return;
    }
    if (g_ctx.breath_timer > 0) {
        g_ctx.breath_timer--;
        if (g_ctx.breath_timer == 0) {
            map_clear_breath();
        }
    }
    enemies_update_ai();
    bg_enemies_update();

    /* STEP 5: Items & Enemy Collision */
    check_item_pickup();
    check_enemy_collision();
    if (g_ctx.state != GAME_STATE_PLAYING) {
        return;
    }

    /* Stage Clear Check: collect all target items (or sweep all enemies if no target items) */
    bool sweep_cleared = g_ctx.door_open;
    if (!sweep_cleared && g_ctx.targets_total == 0) {
        sweep_cleared = true;
        for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
            if (g_ctx.bg_enemies[i].state != BGE_NONE) {
                sweep_cleared = false;
                break;
            }
        }
        if (sweep_cleared) {
            for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
                if (g_ctx.enemies[i].active) {
                    sweep_cleared = false;
                    break;
                }
            }
        }
    }

    if (sweep_cleared) {
        bool pacifist = true;
        for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
            if (g_ctx.bg_enemies[i].state != BGE_WALK) {
                pacifist = false;
                break;
            }
        }
        if (pacifist) {
            for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
                if (!g_ctx.enemies[i].active) {
                    pacifist = false;
                    break;
                }
            }
        }

        uint16_t item_bonus = (uint16_t)g_ctx.targets_collected * 500;
        g_ctx.score += 1000 + (g_ctx.time_left * 10) + item_bonus;
        if ((pacifist || (uint16_t)(g_ctx.score - g_ctx.stage_start_score) >= 8000) && g_ctx.lives < 7) {
            g_ctx.lives++;
        }
        ui_update_status();
        if (pacifist) {
            draw_popup_box("|  STAGE CLEAR!  |", "| PACIFIST 1UP!  |");
            sound_play_se(SE_POTION);
        } else {
            draw_popup_box("|  STAGE CLEAR!  |", "| ITEM BONUS     |");
            ui_print_num(19, 12, item_bonus, 4);
        }

        g_ctx.state = GAME_STATE_STAGE_CLEAR;
        s_state_timer = 130; /* ~2.17 seconds for the 96-frame Stage Clear Fanfare */
        sound_set_bgm(BGM_STAGE_CLEAR);

        vdp_wait_vsync();
        sound_update();
        vdp_flush_screen();

        /* Render player inside the open exit door (hide enemies during victory fanfare) */
        SpriteAttr clear_sprites[32];
        uint8_t clear_count = 0;
        player_render_sprites(clear_sprites, &clear_count);
        vdp_update_sprites(clear_sprites, clear_count);
        return;
    }

    /* Update dynamic animations (flywheel spin, smokestack puffs) */
    map_update_animations();

    /* Wait VSYNC before updating VRAM Sprites, Tiles, and PSG BGM */
    vdp_wait_vsync();
    sound_update();

    /* Flush background tiles to VRAM Name Table */
    vdp_flush_screen();

    /* Render Sprites */
    render_all_sprites();
}
