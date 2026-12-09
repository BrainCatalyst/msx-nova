#ifndef GAME_INTERFACE_H
#define GAME_INTERFACE_H

#include <stdint.h>

typedef struct {
    void (*init)(void);
    void (*update)(void);
    void (*draw)(void);
} GameModule;

typedef enum {
    MODE_LAUNCHER = 0,
    MODE_G1_SIDESCROLL,
    MODE_G2_VSCROLL,
    MODE_G3_PSEUDO3D,
    MODE_G4_GRIDPUZZLE
} EngineMode;

extern EngineMode current_mode;

#endif /* GAME_INTERFACE_H */
