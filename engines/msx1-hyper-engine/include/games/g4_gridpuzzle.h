#ifndef G4_GRIDPUZZLE_H
#define G4_GRIDPUZZLE_H

#include <stdint.h>
#include "core/math_input.h"
#include "games/game_interface.h"

#define G4_COLS 11
#define G4_ROWS 9
#define G4_MAX_UNIRA 6
#define G4_MAX_WAVES 2

typedef enum {
    INGOT_NONE = 0,
    INGOT_HIDDEN,
    INGOT_SPIN_1,
    INGOT_SPIN_2,
    INGOT_VISIBLE,
    INGOT_BONUS_GREEN,
    INGOT_BONUS_RED
} G4IngotState;

typedef struct {
    uint8_t state;      /* G4IngotState */
    uint8_t spin_timer; /* 12F total, 3F per step */
    uint8_t target_state;
    uint8_t tile_prop;  /* 0: normal, 1: post, 2: hole, 3: rubber */
} G4Cell;

typedef struct {
    fx16_t x, y;
    fx16_t vx, vy;
    uint8_t active;
    uint8_t color_type; /* 0: green, 1: red */
    uint8_t state;      /* 0: chase, 1: stunned, 2: knocked_sliding */
    uint8_t stun_timer; /* 180F */
} G4Unira;

typedef struct {
    fx16_t x, y, vx, vy;
    uint8_t active;
} G4Wave;

typedef struct {
    fx16_t px, py;
    int8_t dir_x, dir_y;
    uint8_t orbiting;
    uint8_t post_col, post_row;
    uint8_t orbit_angle; /* 0..63 */
    int8_t orbit_dir;    /* +2 or -2 */

    uint8_t stage_idx;   /* 0..4 (Stage 1..5) */
    uint8_t loop_count;
    uint8_t ingots_left;
    uint8_t reversible;
    uint16_t bonus_timer; /* Stage 5: 30 sec * 60 */
    uint8_t stage_clear_timer;

    uint32_t score;
    uint8_t lives;

    G4Cell grid[G4_ROWS][G4_COLS];
    G4Unira uniras[G4_MAX_UNIRA];
    G4Wave waves[G4_MAX_WAVES];
} G4Workspace;

extern const GameModule g4_module;

#endif /* G4_GRIDPUZZLE_H */
