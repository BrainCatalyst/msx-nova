/**
 * map.h - STEAM HOUND Map, Collision, Blocks, Valve & Boiler Pipeline Mechanics
 */

#ifndef MAP_H
#define MAP_H

#include "msx.h"
#include "game.h"

/* Collision & Tile Queries */
bool map_is_solid(uint8_t bx, uint8_t by);
bool map_is_wall(uint8_t bx, uint8_t by);
bool map_is_enemy_at(uint8_t bx, uint8_t by);

/* Stage Loading */
void map_load_stage(const StageData *stage);

/* Map Redraw & Animation Tick */
void map_redraw_cell(uint8_t bx, uint8_t by);
void map_clear_breath(void);
void map_update_animations(void);

#endif /* MAP_H */
