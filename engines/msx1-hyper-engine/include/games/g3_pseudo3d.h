#ifndef G3_PSEUDO3D_H
#define G3_PSEUDO3D_H

#include <stdint.h>
#include "core/math_input.h"
#include "games/game_interface.h"

#define G3_MAX_BULLETS  10
#define G3_MAX_ENEMIES  8
#define G3_MAX_EBULLETS 8

typedef enum {
    WPN_NORMAL = 0,
    WPN_MACHINE,
    WPN_SPREAD,
    WPN_LASER,
    WPN_FIRE,
    WPN_BARRIER,
    WPN_RAPID
} G3WeaponType;

typedef struct {
    fx16_t x, y;
    fx16_t vx, vy;
    uint8_t z;
    int8_t vz;
    uint8_t active;
    uint8_t kind; /* 0: player_bullet, 1: laser, 2: fire */
    uint8_t angle_phase;
} G3Bullet;

typedef struct {
    uint8_t x, y;
    uint8_t z;
    int8_t vx, vz;
    uint8_t active;
    uint8_t kind; /* 0: core, 1: turret, 2: soldier, 3: capsule, 4: boss_sensor, 5: boss_core */
    uint8_t hp;
    uint8_t fire_timer;
    uint8_t drop_wpn;
} G3Enemy;

typedef struct {
    fx16_t px, py;
    fx16_t jump_vy;
    uint8_t jumping;
    uint8_t ducking;
    uint8_t aim_dir; /* 0: front, 1: diag_up_L, 2: diag_up_R */
    G3WeaponType weapon;
    uint8_t rapid_level;
    uint16_t barrier_timer; /* 900F */
    uint8_t fire_cooldown;
    uint8_t invuln_timer;

    uint8_t room_idx;       /* 0..3 = Room 1..4, 4 = Boss GARAF */
    uint8_t advance_timer;  /* 32F corridor advance animation */
    uint8_t depth_phase;    /* 0..7 */
    uint16_t barrier_cycle; /* Room 2/4 electric barrier */
    uint8_t barrier_on;
    fx16_t roller_x;        /* Room 3 spiked roller */
    int8_t roller_vx;
    uint16_t room3_timer;   /* 45 sec * 60 */

    uint8_t boss_arm_timer;
    uint8_t boss_arm_x[2];
    uint8_t cleared;
    uint32_t score;
    uint8_t lives;

    G3Bullet bullets[G3_MAX_BULLETS];
    G3Enemy enemies[G3_MAX_ENEMIES];
    G3Bullet ebullets[G3_MAX_EBULLETS];
} G3Workspace;

extern const GameModule g3_module;

#endif /* G3_PSEUDO3D_H */
