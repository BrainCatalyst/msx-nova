#ifndef GAME_H
#define GAME_H

#include <stdint.h>

#define GRID_W 96
#define GRID_H 96

#define FIELD_OX 4
#define FIELD_OY 10

/* Logical 4-bit cell values */
#define CELL_OOB      0
#define CELL_LAND     1
#define CELL_WATER    2
#define CELL_MOUNTAIN 3
#define CELL_P1       4
#define CELL_P2       5
#define CELL_ANCHOR   6
#define CELL_ITEM     7

/* Palette indices */
#define COL_BLACK     0
#define COL_INK       1
#define COL_SLATE     2
#define COL_MIDGRAY   3
#define COL_LTGRAY    4
#define COL_PAPER     5
#define COL_WHITE     6
#define COL_P1        7
#define COL_P1_DARK   8
#define COL_P2        9
#define COL_P2_DARK   10
#define COL_AMBER     11
#define COL_GOLD      12
#define COL_WATER     13
#define COL_FOAM      14
#define COL_MOUNTAIN  15

/* Game states */
#define ST_TITLE      0
#define ST_PLACE      1
#define ST_AIM        2
#define ST_CPU_THINK  3
#define ST_GAMEOVER   4

/* Shot results */
#define SHOT_CONTINUE 0
#define SHOT_CAPTURED 1
#define SHOT_LOST_OOB 2
#define SHOT_LOST_ENM 3
#define SHOT_LOST_WTR 4
#define SHOT_LOST_MTN 5
#define SHOT_CROSSED  6
#define SHOT_MAXSHOTS 7

void game_init(uint8_t vs_cpu);
void game_loop(void);

#endif /* GAME_H */
