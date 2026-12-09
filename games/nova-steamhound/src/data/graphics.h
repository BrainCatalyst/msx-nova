/**
 * graphics.h - PCG Tile Patterns, Color Attributes, and Sprite Data
 * MSX1 SCREEN 2 Graphics Data
 *
 * Pipe Color Coding (Per User Sketch):
 *   - Water Pipe (水)       : Blue-Gray (青灰色)
 *   - Steam Pipe (Steam)    : Reddish-Brown (赤茶色)
 *   - Fuel Gas Pipe (GAS)   : Yellow (黄色)
 *
 * Inline Valves (T-handle + round body inline with pipe):
 *   - Colored by Remote Control Channel (Red / Blue / Green)
 */

#ifndef GRAPHICS_H
#define GRAPHICS_H

#include "msx.h"

/* =========================================================================
 * Tile IDs (Each 16x16 block occupies 4 consecutive 8x8 character codes)
 * ========================================================================= */
#define TILE_EMPTY              0x00    /* 0x00-0x03: Blank Space (Black) */

/* Horizontal Pipes & U-Hump Tops (Solid Walkable Platforms) */
#define TILE_PIPE_W_H           0x04    /* 0x04-0x07: Water Pipe Horiz (Blue-Gray 青灰色) */
#define TILE_PIPE               0x04    /* Legacy alias */
#define TILE_WALL               0x04    /* Legacy alias */
#define TILE_BLOCK              0x08    /* 0x08-0x0B: Movable Brass Weight Block */

/* Remote Control Consoles (Selects & toggles all valves of matching color) */
#define TILE_SW_RED_OFF         0x0C    /* 0x0C-0x0F: Red Remote Console (Off) */
#define TILE_SW_RED_ON          0x10    /* 0x10-0x13: Red Remote Console (On) */

#define TILE_PIPE_S_H           0x14    /* 0x14-0x17: Steam Pipe Horiz (Red-Brown 赤茶色) */
#define TILE_PIPE_G_H           0x18    /* 0x18-0x1B: Fuel Gas Pipe Horiz (Yellow 黄色) */

#define TILE_SW_BLUE_OFF        0x1C    /* 0x1C-0x1F: Blue Remote Console (Off) */
#define TILE_SW_BLUE_ON         0x20    /* 0x20-0x23: Blue Remote Console (On) */

/* Vertical Riser Pipes & T-Joints (Passable Background Piping) */
#define TILE_PIPE_W_V           0x24    /* 0x24-0x27: Water Pipe Vert (Blue-Gray 青灰色) */
#define TILE_PIPE_S_V           0x28    /* 0x28-0x2B: Steam Pipe Vert (Red-Brown 赤茶色) */

#define TILE_TARGET_ITEM        0x2C    /* 0x2C-0x2F: Target Core Item */
#define TILE_STEAM_UP_ITEM      0x04    /* 0x04-0x07: Steam Range +1 Power-Up Bottle */
#define TILE_GIRDER             0x30    /* 0x30-0x31: Foreground Steel Catwalk Girder (乗れる鉄骨足場) */
#define TILE_WIRE_ITEM          0x30    /* Legacy alias */

/* UI Tiles (8x8 single characters) */
#define TILE_WIRE_HORIZ         0x34
#define TILE_WIRE_VERT          0x35
#define TILE_WIRE_HOOK_R        0x36
#define TILE_WIRE_HOOK_L        0x37
#define TILE_WIRE_HOOK_U        0x38    /* 0x38: Wire hook facing up */
#define TILE_WIRE_HOOK_D        0x39    /* 0x39: Wire hook facing down */

/* HUD and Brick Tiles */
#define TILE_BRICK_H            0x3A    /* White Brick Horizontal */
#define TILE_BRICK_V            0x3B    /* White Brick Vertical separator */
#define TILE_BRICK_L            0x3C    /* White Brick Left piece '[' */
#define TILE_BRICK_R            0x3D    /* White Brick Right piece ']' */
#define TILE_LIFE_ICON          0x3E    /* Red Steam Hound Life Icon */
#define TILE_SLOT_DASH          0x3F    /* Slot Dash '-' */

/* ASCII Font: 0x40 ('@'), 0x41 ('A') - 0x5A ('Z'), 0x60 ('0') - 0x69 ('9') */
#define TILE_FONT_BASE          0x40

/* Map Radar Tiles */
#define TILE_MAP_TREASURE       0x6A    /* Yellow Treasure / Gem '*' */
#define TILE_MAP_DOT            0x6B    /* White Room Dot '.' */
#define TILE_MAP_CURSOR         0x6C    /* Yellow Current Room Cursor '>' */

/* Vertical Gas Pipe, Nozzles (=]) and High-Pressure Jets (彡) */
#define TILE_PIPE_G_V           0x70    /* 0x70-0x73: Fuel Gas Pipe Vert (Yellow 黄色) */
#define TILE_NOZZLE_R           0x74    /* 0x74-0x77: Right-facing Pipe Nozzle (=]) */
#define TILE_JET_R_ON           0x78    /* 0x78-0x7B: Right-facing Jet Spray (彡) */
#define TILE_NOZZLE_L           0x7C    /* 0x7C-0x7F: Left-facing Pipe Nozzle ([=) */

/* =========================================================================
 * Inline Valves (T-handle + round valve inline with pipe: 0x80 - 0x97)
 * ========================================================================= */
#define TILE_VALVE_RED_CLOSE    0x80    /* 0x80-0x83: Red Inline Valve (Closed) */
#define TILE_VALVE_RED_OPEN     0x84    /* 0x84-0x87: Red Inline Valve (Open) */
#define TILE_VALVE_BLUE_CLOSE   0x88    /* 0x88-0x8B: Blue Inline Valve (Closed) */
#define TILE_VALVE_BLUE_OPEN    0x8C    /* 0x8C-0x8F: Blue Inline Valve (Open) */
#define TILE_VALVE_GRN_CLOSE    0x90    /* 0x90-0x93: Green Inline Valve (Closed) */
#define TILE_VALVE_GRN_OPEN     0x94    /* 0x94-0x97: Green Inline Valve (Open) */

/* Legacy aliases for Yellow/Green 3rd channel */
#define TILE_VALVE_YEL_CLOSE    TILE_VALVE_GRN_CLOSE
#define TILE_VALVE_YEL_OPEN     TILE_VALVE_GRN_OPEN
#define TILE_SW_GRN_OFF         0x98    /* 0x98-0x9B: Green Remote Console (Off) */
#define TILE_SW_GRN_ON          0x9C    /* 0x9C-0x9F: Green Remote Console (On) */
#define TILE_SW_YEL_OFF         TILE_SW_GRN_OFF
#define TILE_SW_YEL_ON          TILE_SW_GRN_ON

/* Tanks, Boiler, Steam Engine, Exit Door, and Left Jet (0xA0 - 0xCF) */
#define TILE_TANK_WATER         0xA0    /* 0xA0-0xA3: Water Supply Tank [W] (Blue-Gray) */
#define TILE_TANK_GAS           0xA4    /* 0xA4-0xA7: Fuel Gas Tank [G] (Yellow) */
#define TILE_BOILER_OFF         0xA8    /* 0xA8-0xAB: Boiler Cold / Off */
#define TILE_BOILER_ON          0xAC    /* 0xAC-0xAF: Boiler Ignited (Generating Steam) */
#define TILE_ENGINE_OFF         0xB0    /* 0xB0-0xB3: Steam Engine Stopped */
#define TILE_ENGINE_ON          0xB4    /* 0xB4-0xB7: Steam Engine Running */
#define TILE_EXIT_CLOSE         0xB8    /* 0xB8-0xBB: Steam Exit Door Closed */
#define TILE_EXIT_OPEN          0xBC    /* 0xBC-0xBF: Steam Exit Door Open (Goal!) */
#define TILE_JET_L_ON           0xC0    /* 0xC0-0xC3: Left-facing Jet Spray (彡) */

/* =========================================================================
 * 8x8 Single-Character Pipe Primitives (6px tube in 8x8 char for seamless
 * elbows ┏ ┓ ┗ ┛, T-joints ┳ ┻, and 1-char thin horizontal/vertical pipes!)
 * Offset +0: H(━), +1: V(┃), +2: TL(┏), +3: TR(┓),
 *        +4: BL(┗), +5: BR(┛), +6: TD(┳), +7: TU(┻)
 * ========================================================================= */
#define TILE_PIPE8_W_BASE       0xC4    /* 0xC4-0xCB: Water 8x8 Pipe Primitives (Gray Steel) */
#define TILE_PIPE8_S_BASE       0xC4    /* Unified Gray Steel 8x8 Pipe Primitives */
#define TILE_PIPE8_G_BASE       0xC4    /* Unified Gray Steel 8x8 Pipe Primitives */

/* BG Enemy & Trapped Steam Ball Tiles (Zero-sprite flicker free!) */
#define TILE_BG_ENEMY_A         0xCC    /* 0xCC-0xCF: Clockwork Minion Frame A */
#define TILE_BG_ENEMY_B         0xD0    /* 0xD0-0xD3: Clockwork Minion Frame B */
#define TILE_BG_CHARGER_A       0xEC    /* 0xEC-0xEF: Red Charger Cat Frame A */
#define TILE_BG_CHARGER_B       0xF0    /* 0xF0-0xF3: Red Charger Cat Frame B */
#define TILE_BG_ARMOR_A         0xD4    /* 0xD4-0xD7: Armored Cat Frame A */
#define TILE_BG_ARMOR_B         0xE4    /* 0xE4-0xE7: Armored Cat Frame B */
#define TILE_STEAM_BALL         0xD8    /* 0xD8-0xDB: Fluffy White/Cyan Steam Ball */

/* Steam Piston Shutter Gates (Color-linked Open/Close Doors) */
#define TILE_SHUTTER_RED_CLOSE  0x14    /* 0x14-0x17: Red Shutter Gate Closed */
#define TILE_SHUTTER_RED_OPEN   0x18    /* 0x18-0x1B: Red Shutter Gate Open */
#define TILE_SHUTTER_BLUE_CLOSE 0x24    /* 0x24-0x27: Blue Shutter Gate Closed */
#define TILE_SHUTTER_BLUE_OPEN  0x28    /* 0x28-0x2B: Blue Shutter Gate Open */
#define TILE_SHUTTER_GRN_CLOSE  0x70    /* 0x70-0x73: Green Shutter Gate Closed */
#define TILE_SHUTTER_GRN_OPEN   0xD4    /* 0xD4-0xD7: Green Shutter Gate Open */

#define PIPE8_H                 0       /* ━ Horizontal 8x8 */
#define PIPE8_V                 1       /* ┃ Vertical 8x8 */
#define PIPE8_TL                2       /* ┏ Top-Left Elbow */
#define PIPE8_TR                3       /* ┓ Top-Right Elbow */
#define PIPE8_BL                4       /* ┗ Bottom-Left Elbow */
#define PIPE8_BR                5       /* ┛ Bottom-Right Elbow */
#define PIPE8_TD                6       /* ┳ T-Joint Down */
#define PIPE8_TU                7       /* ┻ T-Joint Up */

/* =========================================================================
 * Large 32x32 (2x2 Blocks = 4x4 Chars) Boiler & Steam Engine Quadrants
 * ========================================================================= */
#define TILE_BOILER_TOP_L       0xDC    /* 0xDC-0xDF: Large Boiler Top-Left (Dome & Sight Glass) */
#define TILE_BOILER_TOP_R       0xE0    /* 0xE0-0xE3: Large Boiler Top-Right (Dome & Gauge) */
#define TILE_BOILER_BOT_R_OFF   0xE4    /* 0xE4-0xE7: Large Boiler Bot-Right (Firebox Cold) */
#define TILE_BOILER_BOT_R_ON    0xE8    /* 0xE8-0xEB: Large Boiler Bot-Right (Firebox Glowing!) */

#define TILE_ENGINE_TOP_L       0xB0    /* 0xB0-0xB3: Large Engine Top-Left (Governor & Cylinder) */
#define TILE_ENGINE_BOT_L       0xB4    /* 0xB4-0xB7: Large Engine Bot-Left (Steam Cylinder & Bed) */
#define TILE_ENGINE_TOP_R_OFF   0xEC    /* 0xEC-0xEF: Large Engine Top-Right (Flywheel Stopped) */
#define TILE_ENGINE_BOT_R_OFF   0xF0    /* 0xF0-0xF3: Large Engine Bot-Right (Flywheel Stopped) */
#define TILE_ENGINE_TOP_R_ON    0xF4    /* 0xF4-0xF7: Large Engine Top-Right (Flywheel Spinning!) */
#define TILE_ENGINE_BOT_R_ON    0xF8    /* 0xF8-0xFB: Large Engine Bot-Right (Flywheel Spinning!) */

#define TILE_VALVE_HANDLE_CL    0xFC    /* 0xFC: 8x8 T-Handle above Closed Valve */
#define TILE_VALVE_HANDLE_OP    0xFD    /* 0xFD: 8x8 T-Handle above Open Valve */

/* Governor Rotating Animation Tiles (Frames 1 & 2 in range 0x34-0x37) */
#define TILE_GOVERNOR_ON_L1     0x34    /* 0x34: Spinning Governor Left (Frame 1: Flung Wide Open) */
#define TILE_GOVERNOR_ON_R1     0x35    /* 0x35: Spinning Governor Right (Frame 1: Flung Wide Open) */
#define TILE_GOVERNOR_ON_L2     0x36    /* 0x36: Spinning Governor Left (Frame 2: Perspective Spin) */
#define TILE_GOVERNOR_ON_R2     0x37    /* 0x37: Spinning Governor Right (Frame 2: Perspective Spin) */

/* Boiler Smokestack (煙突) & Animated Smoke Puffs above Large Boiler (Y=0) */
#define TILE_CHIMNEY_PIPE       0xFE    /* 0xFE: 8x8 Riveted Smokestack Barrel & Crown Rim */
#define TILE_SMOKE_1A           0x6D    /* 0x6D: Smoke Puff Frame 1 Left */
#define TILE_SMOKE_1B           0x6E    /* 0x6E: Smoke Puff Frame 1 Right */
#define TILE_SMOKE_2A           0x6F    /* 0x6F: Smoke Puff Frame 2 Left */
#define TILE_SMOKE_2B           0xFF    /* 0xFF: Smoke Puff Frame 2 Right */

/* Legacy gate aliases */
#define TILE_GATE_RED_OPEN      TILE_EMPTY
#define TILE_GATE_RED_CLOSE     TILE_JET_R_ON
#define TILE_GATE_BLUE_OPEN     TILE_EMPTY
#define TILE_GATE_BLUE_CLOSE    TILE_JET_R_ON

/* Legacy box aliases */
#define TILE_BOX_H              TILE_BRICK_H
#define TILE_BOX_V              TILE_BRICK_V

/* Total defined pattern count (256 chars = 2048 bytes per bank) */
#define NUM_PATTERNS            256

/* Sprite Patterns (32 bytes per 16x16 sprite: Left-Top, Left-Bottom, Right-Top, Right-Bottom) */
#define SPRITE_PAT_DOG_IDLE_R(f)    (0 + (((f) & 3) * 4))
#define SPRITE_PAT_DOG_IDLE_L(f)    (16 + (((f) & 3) * 4))
#define SPRITE_PAT_DOG_DRIVE_R(f)   (32 + (((f) & 3) * 4))
#define SPRITE_PAT_DOG_DRIVE_L(f)   (48 + (((f) & 3) * 4))
#define SPRITE_PAT_DOG_JUMP_R(f)    (64 + (((f) & 3) * 4))
#define SPRITE_PAT_DOG_JUMP_L(f)    (80 + (((f) & 3) * 4))
#define SPRITE_PAT_DOG_BRAKE_R(f)   (96 + (((f) & 3) * 4))
#define SPRITE_PAT_DOG_BRAKE_L(f)   (112 + (((f) & 3) * 4))

/* Enemy Sprite Patterns (Preserved verbatim!):
 * - Mono-Wheel Clockwork Rat (機械ネズミ): Facing Left & Right, 2 Animation Frames
 * - Pipe Mechanical Spider (配管メカ蜘蛛): Wall Crawler
 * - Helicopter Floating Drone: 2 Animation Frames
 */
#define SPRITE_PAT_RAT_L(f)         (128 + (((f) & 1) * 4)) /* 128, 132 */
#define SPRITE_PAT_RAT_R(f)         (136 + (((f) & 1) * 4)) /* 136, 140 */
#define SPRITE_PAT_DOG_ACCENT_R     148 /* Slot 37: NOVA/NORA White Accent Idle R0 */
#define SPRITE_PAT_DOG_ACCENT_L     152 /* Slot 38: NOVA/NORA White Accent Idle L0 */
#define SPRITE_PAT_HELI(f)          (156 + (((f) & 1) * 4)) /* Slots 39-40: Helicopter Drone */

/* Extra NOVA/NORA White Accent Overlay Sprites (Slots 41..48 -> 164..192) */
#define SPRITE_PAT_ACC_RUN_R_1      164
#define SPRITE_PAT_ACC_RUN_L_1      168
#define SPRITE_PAT_ACC_JUMP_R_1     172
#define SPRITE_PAT_ACC_JUMP_L_1     176
#define SPRITE_PAT_ACC_BRAKE_R      180
#define SPRITE_PAT_ACC_BRAKE_L      184
#define SPRITE_PAT_ACC_IDLE_R_3     188
#define SPRITE_PAT_ACC_IDLE_L_3     192

void graphics_load_all(void);
void graphics_load_sprites(void);
void title_draw_mode(bool hard_mode);

#endif /* GRAPHICS_H */
