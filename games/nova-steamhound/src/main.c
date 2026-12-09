/**
 * main.c - STEAM HOUND Entry Point
 */

#include "msx.h"
#include "game.h"

void main(void)
{
    /* Initialize Game Engine, Hardware and First Stage */
    game_init();

    /* Main Game Loop (Step 1 -> Step 5 per frame, synced to VSYNC) */
    while (1) {
        game_update_frame();
    }
}
