/**
 * enemy.h - STEAM HOUND Enemy AI (Falling Walker & Wall Crawler)
 */

#ifndef ENEMY_H
#define ENEMY_H

#include "msx.h"
#include "game.h"

void enemies_init(void);
void enemies_update_ai(void);
void bg_enemies_update(void);
void enemies_render_sprites(SpriteAttr *out_sprites, uint8_t *inout_count);

#endif /* ENEMY_H */
