#include "core/vdp_core.h"
#include "core/math_input.h"
#include "core/psg_driver.h"
#include "games/game_interface.h"

extern void switch_engine_mode(EngineMode next_mode);

static uint8_t menu_cursor = 0;

static void launcher_draw_menu(void) {
    uint8_t i;
    static const char *const titles[4] = {
        "MODE 1: SIDE-SCROLL (MSX-BROS)",
        "MODE 2: V-SCROLL (ICE CLIMBER)",
        "MODE 3: PSEUDO-3D (CONTRA BASE)",
        "MODE 4: GRID PUZZLE (CLU CLU)"
    };
    static const char *const tags[4] = {
        "  [X-1PX PRESHIFT + BG POOL]",
        "  [Y-1PX ADDR + HYBRID BG]",
        "  [8-STEP PERSP + Z-LUT]",
        "  [36-BG ROTATE + 64-ORBIT]"
    };

    for (i = 0; i < 4; i++) {
        uint8_t row = (uint8_t)(5 + i * 3);
        vdp_print_hud(1, row, (i == menu_cursor) ? ">" : " ");
        vdp_print_hud(2, row, titles[i]);
        vdp_print_hud(2, (uint8_t)(row + 1), tags[i]);
    }

    vdp_print_hud(1, 18, scroll_step_shift ? "F2:SCROLL [2-DOT 4-STEP] " : "F2:SCROLL [1-DOT 8-STEP] ");
    vdp_print_hud(1, 19, debug_cpu_meter   ? "F3:CPU METER [ON ]       " : "F3:CPU METER [OFF]       ");
    vdp_print_hud(1, 20, air_control_mode  ? "F4:M2 AIR [MODERN-AIR ]  " : "F4:M2 AIR [FC-ORIGINAL]  ");
    vdp_print_hud(1, 22, "SPACE/Z:START   F1:MENU RETURN");
}

static void launcher_init(void) {
    backdrop_color = COL_DK_BLUE;
    vdp_write_reg(7, COL_DK_BLUE);
    vdp_load_hud_font(COL_WHITE, COL_DK_BLUE);
    vdp_clear_pnt(0);
    vdp_clear_sprites();

    vdp_print_hud(1, 1, "MSX1 HYPER-ENGINE TECH SHOWCASE");
    vdp_print_hud(1, 2, "TMS9918A SCREEN 2 BENCHMARK");
    launcher_draw_menu();
    psg_play_bgm(BGM_LAUNCHER_A, 0, 0);
}

static void launcher_update(void) {
    uint8_t dirty = 0;

    if (input.pressed & BTN_UP) {
        menu_cursor = (menu_cursor == 0) ? 3 : (uint8_t)(menu_cursor - 1);
        psg_play_sfx(SFX_MENU_MOVE);
        dirty = 1;
    } else if (input.pressed & BTN_DOWN) {
        menu_cursor = (uint8_t)((menu_cursor + 1) & 3);
        psg_play_sfx(SFX_MENU_MOVE);
        dirty = 1;
    }

    if (input.pressed & BTN_F2) {
        scroll_step_shift ^= 1;
        psg_play_sfx(SFX_MENU_MOVE);
        dirty = 1;
    }
    if (input.sys_pressed & SYS_F3) {
        debug_cpu_meter ^= 1;
        psg_play_sfx(SFX_MENU_MOVE);
        dirty = 1;
    }
    if (input.sys_pressed & SYS_F4) {
        air_control_mode ^= 1;
        psg_play_sfx(SFX_MENU_MOVE);
        dirty = 1;
    }

    if (dirty) {
        launcher_draw_menu();
    }

    if (input.pressed & BTN_A) {
        psg_play_sfx(SFX_MENU_OK);
        switch (menu_cursor) {
            case 0: switch_engine_mode(MODE_G1_SIDESCROLL); break;
            case 1: switch_engine_mode(MODE_G2_VSCROLL); break;
            case 2: switch_engine_mode(MODE_G3_PSEUDO3D); break;
            case 3: switch_engine_mode(MODE_G4_GRIDPUZZLE); break;
        }
    }
}

static void launcher_draw(void) {
    /* Pulsing cursor indicator sprite */
    uint8_t cy = (uint8_t)(40 + menu_cursor * 24);
    vdp_set_sprite(0, 4, cy, 0, (frame_cnt & 16) ? COL_LT_YELLOW : COL_WHITE);
}

const GameModule launcher_module = {
    launcher_init,
    launcher_update,
    launcher_draw
};
