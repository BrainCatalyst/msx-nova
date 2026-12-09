#ifndef G1_SIDESCROLL_H
#define G1_SIDESCROLL_H

#include <stdint.h>
#include "core/math_input.h"
#include "games/game_interface.h"

#define G1_MAX_ENEMIES   18
#define G1_MAX_FIREBALLS 2
#define G1_MAX_DEBRIS    4
#define G1_MAX_BLOCKS    32

typedef enum {
    G1_STATE_SMALL = 0,
    G1_STATE_SUPER,
    G1_STATE_FIRE
} G1PlayerForm;

typedef struct {
    fx16_t x, y;
    fx16_t vx, vy;
    uint8_t active;
    uint8_t type;     /* 0: goomba, 1: koopa, 2: shell_idle, 3: shell_slide, 4: mushroom, 5: flower, 6: star, 7: 1up */
    uint8_t state;    /* squashed timer / shell recover timer */
    int8_t dir;
} G1Entity;

typedef struct {
    fx16_t x, y, vx, vy;
    uint8_t active;
} G1Fireball;

typedef struct {
    uint8_t x_tile, y_tile;
    uint8_t kind;     /* 0: q_coin, 1: q_power, 2: hidden_1up, 3: brick, 4: brick_star, 5: brick_10coin, 6: empty */
    uint8_t hits_left;
    uint16_t timer;
} G1BlockState;

typedef struct {
    fx16_t px, py, pvx, pvy;
    G1PlayerForm form;
    uint8_t grounded;
    uint8_t coyote_timer;
    uint8_t facing;
    uint8_t ducking;
    uint16_t star_timer;
    uint16_t invuln_timer;
    uint8_t warp_hold_timer;
    uint8_t in_underground;
    uint8_t goal_sequence;
    uint8_t goal_timer;
    uint8_t shell_combo;

    uint16_t cam_x_px;
    uint32_t score;
    uint8_t coins;
    uint8_t lives;
    uint16_t time_frames; /* 400 sec * 60 */

    G1Entity entities[G1_MAX_ENEMIES];
    G1Fireball fireballs[G1_MAX_FIREBALLS];
    G1Fireball debris[G1_MAX_DEBRIS];
    G1BlockState blocks[G1_MAX_BLOCKS];
    uint8_t coin_pop_x, coin_pop_y, coin_pop_timer;
} G1Workspace;

extern const GameModule g1_module;

#endif /* G1_SIDESCROLL_H */
