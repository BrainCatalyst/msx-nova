#include "vdp.h"
#include "game.h"
#include "assets_data.h"

void main(void) {
    vdp_init_screen5();
    vdp_set_palette(PALETTE_DATA);
    game_loop();
}
