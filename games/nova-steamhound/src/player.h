/**
 * player.h - STEAM HOUND Player Physics, Jump, and Wire Action
 */

#ifndef PLAYER_H
#define PLAYER_H

#include "msx.h"
#include "game.h"

void player_init(void);
void player_update_input_wire(void);
void player_update_vertical_gravity(void);
void player_update_horizontal_push(void);
void player_render_sprites(SpriteAttr *out_sprites, uint8_t *inout_count);

#endif /* PLAYER_H */
