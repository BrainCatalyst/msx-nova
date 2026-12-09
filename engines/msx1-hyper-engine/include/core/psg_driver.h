#ifndef PSG_DRIVER_H
#define PSG_DRIVER_H

#include <stdint.h>
#include "core/vdp_core.h"

/* PSG Bytecode Commands */
#define PSG_CMD_REST_BASE   0x60U /* 0x60..0x6F: rest */
#define PSG_CMD_LEN_BASE    0x80U /* 0x80..0x9F: duration (1..32 frames * 2) */
#define PSG_CMD_ENV_BASE    0xA0U /* 0xA0..0xAF: software envelope ID */
#define PSG_CMD_NOISE_MIX   0xB0U /* followed by mixer bits */
#define PSG_CMD_LOOP_MARK   0xFEU
#define PSG_CMD_LOOP_END    0xFFU

/* SFX IDs */
typedef enum {
    SFX_NONE = 0,
    SFX_JUMP,
    SFX_COIN,
    SFX_STOMP,
    SFX_BREAK,
    SFX_POWERUP,
    SFX_SHOT,
    SFX_EXPLODE,
    SFX_WARP,
    SFX_MENU_MOVE,
    SFX_MENU_OK
} SfxId;

typedef struct {
    const uint8_t *bgm_ptr[3];
    const uint8_t *bgm_loop[3];
    uint8_t ch_timer[3];
    uint8_t ch_len[3];
    uint8_t ch_env[3];
    uint8_t ch_env_pos[3];
    uint16_t ch_period[3];
    uint8_t sfx_ch_b_timer;
    uint8_t sfx_ch_c_timer;
    uint8_t sfx_b_id;
    uint8_t sfx_c_id;
    uint8_t mixer_shadow;
    uint8_t bgm_playing;
    uint8_t reserved[220]; /* 256 bytes total on Z80 (16-bit pointers) */
} PsgWork;

extern PsgWork AT_ADDR(0xC780) psg_work;

void psg_init(void);
void psg_write_reg(uint8_t reg, uint8_t val);
void psg_play_bgm(const uint8_t *ch_a, const uint8_t *ch_b, const uint8_t *ch_c);
void psg_stop_bgm(void);
void psg_play_sfx(SfxId sfx);
void psg_tick_60hz(void);

/* Built-in BGM Tracks */
extern const uint8_t BGM_LAUNCHER_A[];
extern const uint8_t BGM_G1_A[];
extern const uint8_t BGM_G1_B[];
extern const uint8_t BGM_G1_C[];
extern const uint8_t BGM_G2_A[];
extern const uint8_t BGM_G3_A[];
extern const uint8_t BGM_G4_A[];

#endif /* PSG_DRIVER_H */
