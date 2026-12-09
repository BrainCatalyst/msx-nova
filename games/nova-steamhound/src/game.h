/**
 * game.h - STEAM HOUND Main Game Engine, Definitions & State Machine
 * Sketch-Based 3-Color Piping, Inline Valves, Nozzles (=] 彡), Boiler & Steam Engine
 */

#ifndef GAME_H
#define GAME_H

#include "msx.h"
#include "vdp.h"

/* Max dynamic objects per stage */
#define MAX_BLOCKS      16
#define MAX_ITEMS       24
#define MAX_ENEMIES     8
#define MAX_BG_ENEMIES  12
#define NUM_STAGES      16

/* Remote Control Valve Colors (Selects which color valves toggle) */
#define VALVE_COLOR_NONE    0
#define VALVE_COLOR_RED     1   /* Red Inline Valves */
#define VALVE_COLOR_BLUE    2   /* Blue Inline Valves */
#define VALVE_COLOR_GRN     3   /* Green Inline Valves */
#define VALVE_COLOR_YEL     3   /* Alias */

/* Tile IDs in 12x12 Map array (1 byte per cell) */
#define MAP_EMPTY               0x00

/* 1. Horizontal Pipes & U-Hump Tops (Solid Walkable Platforms, Colored by Fluid) */
#define MAP_PIPE_W_H            0x01    /* Water Pipe Horiz (Blue-Gray 青灰色 - Solid) */
#define MAP_PIPE                0x01    /* Default alias */
#define MAP_WALL                0x01    /* Legacy alias */
#define MAP_PIPE_S_H            0x05    /* Steam Pipe Horiz (Red-Brown 赤茶色 - Solid) */
#define MAP_PIPE_G_H            0x06    /* Fuel Gas Pipe Horiz (Yellow 黄色 - Solid) */

/* 2. Vertical Riser Pipes & T-Branches (Passable Background Piping, Colored by Fluid) */
#define MAP_PIPE_W_V            0x07    /* Water Pipe Vert (Blue-Gray 青灰色 - Passable) */
#define MAP_PIPE_S_V            0x08    /* Steam Pipe Vert (Red-Brown 赤茶色 - Passable) */
#define MAP_PIPE_G_V            0x09    /* Fuel Gas Pipe Vert (Yellow 黄色 - Passable) */

/* 2B. Foreground Walkable Steel Catwalk / Girder Platform (Solid Floor) */
#define MAP_GIRDER              0x0A    /* Steel Catwalk Girder (白い鉄骨の足場 - Solid) */

/* 3. Remote Control Consoles (Toggles all Inline Valves of matching color) */
#define MAP_SW_RED              0x02    /* Red Remote Console */
#define MAP_SW_BLUE             0x03    /* Blue Remote Console */
#define MAP_SW_GRN              0x04    /* Green Remote Console */
#define MAP_SW_YEL              0x04    /* Alias */

/* 4. Nozzles (=]) and High-Pressure Jet Sprays (彡) */
#define MAP_NOZZLE_R            0x10    /* Right-facing Pipe Nozzle (=] - Solid) */
#define MAP_NOZZLE_L            0x11    /* Left-facing Pipe Nozzle ([= - Solid) */
#define MAP_JET_R_ON            0x12    /* Active Right Jet Spray (彡 - Blocks path & blasts enemies) */
#define MAP_JET_R_OFF           0x13    /* Stopped Right Jet (Passable empty air) */
#define MAP_JET_L_ON            0x14    /* Active Left Jet Spray (彡 - Blocks path & blasts enemies) */
#define MAP_JET_L_OFF           0x15    /* Stopped Left Jet (Passable empty air) */

/* 5. Inline Valves (Solid Pipe Segments with T-Handle, Colored by Remote Channel) */
#define MAP_VALVE_RED_CLOSED    0x20
#define MAP_VALVE_RED_OPEN      0x21
#define MAP_VALVE_BLUE_CLOSED   0x22
#define MAP_VALVE_BLUE_OPEN     0x23
#define MAP_VALVE_GRN_CLOSED    0x24
#define MAP_VALVE_GRN_OPEN      0x25
#define MAP_VALVE_YEL_CLOSED    0x24    /* Alias */
#define MAP_VALVE_YEL_OPEN      0x25    /* Alias */

/* 5B. Steam Piston Shutter Gates (Toggled by matching Color Switch! Blocks path when CLOSED) */
#define MAP_SHUTTER_RED_CLOSED  0x26
#define MAP_SHUTTER_RED_OPEN    0x27
#define MAP_SHUTTER_BLUE_CLOSED 0x28
#define MAP_SHUTTER_BLUE_OPEN   0x29
#define MAP_SHUTTER_GRN_CLOSED  0x2A
#define MAP_SHUTTER_GRN_OPEN    0x2B

/* 6. Industrial Machinery & Goal Door */
#define MAP_TANK_WATER          0x30    /* Water Supply Source [W] */
#define MAP_TANK_GAS            0x31    /* Fuel Gas Source [G] */
#define MAP_BOILER_OFF          0x32    /* Boiler Cold */
#define MAP_BOILER_ON           0x33    /* Boiler Ignited (Water + Gas -> Steam!) */
#define MAP_ENGINE_OFF          0x34    /* Steam Engine Stopped */
#define MAP_ENGINE_ON           0x35    /* Steam Engine Running (Steam -> Power!) */
#define MAP_EXIT_CLOSED         0x36    /* Goal Door Closed */
#define MAP_EXIT_OPEN           0x37    /* Goal Door Raised by Steam Engine! */

/* Object Types for dynamic spawn list */
#define OBJ_PLAYER          1
#define OBJ_TARGET_ITEM     2
#define OBJ_STEAM_UP_ITEM   3
#define OBJ_BLOCK           4
#define OBJ_ENEMY_FALL      5
#define OBJ_ENEMY_CRAWL     6
#define OBJ_ENEMY_HELI      7   /* Helicopter Floating Enemy (ヘリコプター型浮遊敵) */
#define OBJ_ENEMY_SPARK     8   /* Anti-Stall Diagonal Bouncing Fireball (永パ防止：暴走ボイラー火球) */
#define OBJ_BG_ENEMY        9   /* Character-based Ground Patrol Minion (BGキャラザコ敵：大量配置可能) */
#define OBJ_ENEMY_HOPPER    10  /* Sprite Jumping Enemy (ぴょんぴょん跳ねて段を移動する敵) */

/* Stage Time Limit (Seconds before Hurry-Up Fireball spawns from Boiler!) */
#define STAGE_TIME_LIMIT    45

/* Game State */
typedef enum {
    GAME_STATE_TITLE,
    GAME_STATE_STAGE_START,
    GAME_STATE_PLAYING,
    GAME_STATE_STAGE_CLEAR,
    GAME_STATE_ALL_CLEAR,
    GAME_STATE_GAME_OVER,
    GAME_STATE_DEBUG,
} GameState;

/* Direction */
typedef enum {
    DIR_LEFT = 0,
    DIR_RIGHT = 1,
    DIR_UP = 2,
    DIR_DOWN = 3,
} Direction;

/* Player State */
typedef enum {
    PSTATE_NORMAL,
    PSTATE_DEAD,
    PSTATE_CLEAR,
} PlayerState;

/* Movable Block */
typedef struct {
    uint8_t bx, by;     /* Block coordinates (0-11) */
    uint8_t py;         /* Sub-pixel / animation offset */
    bool is_falling;
    bool active;
} MovableBlock;

/* Collectible Item */
typedef struct {
    uint8_t x, y;       /* Block coordinates (0-11) */
    uint8_t type;       /* OBJ_TARGET_ITEM or OBJ_WIRE_ITEM */
    uint8_t amount;     /* e.g. +1 wire */
    bool collected;
    bool active;
} GameItem;

/* Enemy Entity */
typedef struct {
    uint8_t type;       /* OBJ_ENEMY_FALL, CRAWL, HELI, SPARK, HOPPER */
    uint8_t x, y;       /* Block coordinates (0-15, 0-11) */
    int8_t px, py;      /* Fine pixel coordinates within block */
    int8_t vy;          /* Vertical velocity (for HOPPER jumping enemy) */
    Direction dir;      /* Current movement direction */
    Direction crawl_face; /* For crawler/heli orientation */
    uint8_t speed;      /* 0: normal (30px/s), 1: fast (60px/s), 2: dash (120px/s) */
    uint8_t stun_timer; /* Stun / trapped countdown when hit by Steam Breath */
    bool active;
} Enemy;

/* Character-based (BG) Enemy State */
typedef enum {
    BGE_NONE = 0,
    BGE_WALK,           /* Patrolling same floor horizontally */
    BGE_TRAPPED,        /* Encased in fluffy Steam Ball! Ready to kick! */
    BGE_ROLLING         /* Kicked! Rolling fast & crushing other enemies! */
} BgEnemyState;

typedef struct {
    uint8_t x, y;       /* Block coordinates (0-15, 0-11) */
    Direction dir;      /* DIR_LEFT / DIR_RIGHT */
    BgEnemyState state;
    uint8_t kind;       /* 0: Normal Patrol, 1: Steam Charger (dashes on same floor), 2: Armored (2 hits) */
    uint8_t timer;      /* Walk tick / Trap countdown / Roll tick */
    uint8_t combo;      /* Chain crush combo counter */
    bool fast;          /* Faster after breaking free / Edge-drop flag while rolling */
} BgEnemy;

/* Stage Definition structure */
typedef struct {
    const uint8_t *bg_map;          /* 192 bytes: 16x12 static tiles */
    const uint8_t *spawn_data;      /* [Type, X, Y, Param] terminated with 0xFF */
    uint8_t time_limit;             /* Stage time limit in seconds (0 = default 45s) */
} StageData;

/* Global Game Context */
typedef struct {
    GameState state;
    uint8_t current_stage;
    bool hard_mode;
    uint16_t score;
    uint16_t stage_start_score;
    uint8_t lives;
    uint8_t targets_collected;
    uint8_t targets_total;

    /* Remote Switch visual states */
    bool sw_red_pressed;
    bool sw_blue_pressed;
    bool sw_yel_pressed;
    uint8_t last_sw_bx;
    uint8_t last_sw_by;

    /* Steampunk Pipeline Status: Water + Gas -> Boiler -> Steam -> Engine -> Exit Door */
    bool water_ok;
    bool gas_ok;
    bool boiler_on;
    bool steam_ok;
    bool engine_on;
    bool door_open;

    /* Stage Timer & Anti-Stall Hurry-Up State */
    uint8_t time_left;          /* Remaining seconds (099 -> 000) */
    uint8_t time_tick;          /* VSYNC frame counter (0..59) */
    bool hurry_up;              /* True when time_left == 0 and Fireball has spawned! */

    /* 12x12 Dynamic runtime grid (represents current map state) */
    uint8_t grid[PUZZLE_BLOCKS_Y][PUZZLE_BLOCKS_X];

    /* Dynamic entities */
    MovableBlock blocks[MAX_BLOCKS];
    uint8_t block_count;

    GameItem items[MAX_ITEMS];
    uint8_t item_count;

    Enemy enemies[MAX_ENEMIES];
    uint8_t enemy_count;

    BgEnemy bg_enemies[MAX_BG_ENEMIES];
    uint8_t bg_enemy_count;
    bool is_sweep_stage;

    /* Player Steam Breath Attack */
    uint8_t breath_bx, breath_len, breath_by;
    uint8_t breath_dir;
    uint8_t breath_timer;
    uint8_t breath_range;       /* 2 = default, 4 = powered up by Steam Bottle! */
    uint8_t potion_timer;       /* Remaining seconds for 2x Steam Potion */

    /* Player data */
    struct {
        uint8_t bx, by;         /* Current block coordinate (0-11) */
        int16_t px, py;         /* Fine pixel position (0-191) */
        int8_t vx, vy;          /* Velocity */
        Direction dir;          /* Facing DIR_LEFT or DIR_RIGHT */
        PlayerState state;
        bool is_grounded;
    } player;

} GameContext;

extern GameContext g_ctx;

/* Core pipeline functions */
void game_init(void);
void game_start_stage(uint8_t stage_num);
void game_update_frame(void);

#endif /* GAME_H */
