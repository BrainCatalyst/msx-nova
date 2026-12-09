#ifndef PSG_H
#define PSG_H

#include <stdint.h>

#define BGM_PLAYER  0
#define BGM_ENEMY   1
#define BGM_NONE    2
#define BGM_PLAYER2 3
#define BGM_PLAYER3 4
#define BGM_PLAYER4 5
#define BGM_PLAYER5 6
#define BGM_PLAYER6 7
#define BGM_PLAYER7 8
#define BGM_PLAYER8 9
#define BGM_PLAYER9 10
#define BGM_CHINA   11

#define SFX_NONE      0
#define SFX_CURSOR    1
#define SFX_SELECT    2
#define SFX_MOVE      3
#define SFX_SWAP      4
#define SFX_EVOLVE    5
#define SFX_HIT       6
#define SFX_GUARD     7
#define SFX_CLEAR     8
#define SFX_FAIL      9
#define SFX_ALLY_DOWN 10

void psg_init(void);
void psg_update(void);
void psg_play_sfx(uint8_t sfx_id);
void psg_set_bgm(uint8_t bgm_id);
void psg_toggle_bgm(void);

#endif /* PSG_H */
