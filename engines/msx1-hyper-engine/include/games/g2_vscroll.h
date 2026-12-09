#ifndef G2_VSCROLL_H
#define G2_VSCROLL_H

#include <stdint.h>
#include "core/math_input.h"
#include "games/game_interface.h"

#define G2_NUM_FLOORS     14
#define G2_FLOOR_COLS     24
#define G2_MAX_ICICLES    4
#define G2_MAX_CLOUDS     6
#define G2_MAX_VEGGIES    8

typedef struct {
    fx16_t x, y, vx;
    uint8_t active;
    uint8_t state;   /* 0: walk, 1: stunned, 2: fetching_ice, 3: pushing_ice */
    uint8_t target_col;
    uint8_t stun_timer;
    int8_t dir;
} G2Topi;

typedef struct {
    uint8_t x_px;
    uint8_t floor_idx;
    uint8_t phase;   /* 0: growing, 1: shaking, 2: falling */
    uint16_t timer;
    fx16_t y_px;
} G2Icicle;

typedef struct {
    fx16_t x;
    uint16_t y_px;
    uint8_t width_px;
    fx16_t vx;
} G2Cloud;

typedef struct {
    uint8_t x_px;
    uint16_t y_px;
    uint16_t points;
    uint8_t collected;
} G2Veggie;

typedef struct {
    fx16_t px, py, pvx, pvy;
    uint8_t grounded;
    uint8_t facing;
    uint8_t hammer_timer;
    uint8_t current_floor;
    uint16_t stall_timer;     /* 600F -> White Bear spawn */
    uint8_t bear_active;
    uint16_t camera_y;        /* 0..560 */
    uint16_t target_camera_y;
    uint8_t in_bonus;
    uint16_t bonus_timer;     /* 40 sec * 60 */
    uint8_t cleared;

    uint32_t score;
    uint32_t top_score;
    uint8_t lives;

    /* Floor cell states: 0=empty, 1=ice, 2=hard_2hp, 3=hard_1hp, 4=conveyor_L, 5=conveyor_R, 6=rock */
    uint8_t cells[G2_NUM_FLOORS][G2_FLOOR_COLS];
    G2Topi topis[4];
    G2Icicle icicles[G2_MAX_ICICLES];
    G2Cloud clouds[G2_MAX_CLOUDS];
    G2Veggie veggies[G2_MAX_VEGGIES];
    fx16_t nitpicker_x, nitpicker_y, nitpicker_vx, nitpicker_vy;
    uint8_t nitpicker_active;
    fx16_t condor_x;
    int8_t condor_dir;
} G2Workspace;

extern const GameModule g2_module;

#endif /* G2_VSCROLL_H */
