#include "core/vdp_core.h"
#include "core/tile_pool.h"
#include "core/math_input.h"
#include "core/psg_driver.h"
#include "games/game_interface.h"
#include "games/g1_sidescroll.h"
#include "games/g2_vscroll.h"
#include "games/g3_pseudo3d.h"
#include "games/g4_gridpuzzle.h"

/* Exclusive 7,936-byte overlay workspace (0xC900 - 0xE7FF) */
typedef union {
    G1Workspace g1;
    G2Workspace g2;
    G3Workspace g3;
    G4Workspace g4;
    uint8_t raw[7936];
} GameWorkspace;

GameWorkspace AT_ADDR(0xC900) ws;

extern const GameModule launcher_module;
EngineMode current_mode = MODE_LAUNCHER;
static const GameModule *active_mod = &launcher_module;

void switch_engine_mode(EngineMode next_mode) {
    current_mode = next_mode;
    vdp_clear_sprites();
    tile_pool_init();
    psg_stop_bgm();

    switch (next_mode) {
        case MODE_G1_SIDESCROLL: active_mod = &g1_module; break;
        case MODE_G2_VSCROLL:    active_mod = &g2_module; break;
        case MODE_G3_PSEUDO3D:   active_mod = &g3_module; break;
        case MODE_G4_GRIDPUZZLE: active_mod = &g4_module; break;
        default:                 active_mod = &launcher_module; break;
    }
    active_mod->init();
}

int main(void) {
    backdrop_color = COL_BLACK;
    vdp_init_screen2();
    tile_pool_init();
    input_init();
    psg_init();
    vdp_install_htimi();

    switch_engine_mode(MODE_LAUNCHER);

    while (1) {
        vdp_wait_vblank();
        tile_pool_reset_frame();
        input_update();

        /* Global F1: Instant return to launcher from any game mode */
        if (current_mode != MODE_LAUNCHER && (input.pressed & BTN_F1)) {
            psg_play_sfx(SFX_MENU_OK);
            switch_engine_mode(MODE_LAUNCHER);
            continue;
        }

        active_mod->update();
        active_mod->draw();
        CPU_METER_LOGIC_END();
    }
}
