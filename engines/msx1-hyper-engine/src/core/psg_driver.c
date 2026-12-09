#include "core/psg_driver.h"

PsgWork AT_ADDR(0xC780) psg_work;

#ifdef __SDCC
__sfr __at(0xA0) PSG_SEL;
__sfr __at(0xA1) PSG_WR;
#endif

void psg_write_reg(uint8_t reg, uint8_t val) {
#ifdef __SDCC
    PSG_SEL = reg;
    PSG_WR = val;
#else
    (void)reg;
    (void)val;
#endif
}

/* PSG 12-bit Tone Periods for Notes 0..95 (C2..B9, 3.579545MHz / 32) */
static const uint16_t PSG_NOTE_PERIOD[60] = {
    1710, 1614, 1524, 1438, 1357, 1281, 1209, 1141, 1077, 1017,  960,  906, /* C2..B2 */
     855,  807,  762,  719,  679,  641,  605,  571,  539,  508,  480,  453, /* C3..B3 */
     428,  404,  381,  359,  339,  320,  302,  285,  269,  254,  240,  226, /* C4..B4 */
     214,  202,  190,  180,  170,  160,  151,  143,  135,  127,  120,  113, /* C5..B5 */
     107,  101,   95,   90,   85,   80,   76,   71,   67,   64,   60,   57  /* C6..B6 */
};

/* Software Volume Envelopes (8 steps) */
static const uint8_t PSG_ENV_TABLE[4][8] = {
    { 13, 12, 11, 10,  9,  8,  7,  6 }, /* 0: Lead sustain */
    { 14, 12, 10,  8,  6,  4,  2,  0 }, /* 1: Pluck decay */
    { 11, 11, 10, 10,  9,  9,  8,  8 }, /* 2: Bass steady */
    { 14, 10,  6,  3,  1,  0,  0,  0 }  /* 3: Snare/Hihat */
};

void psg_init(void) {
    uint8_t i;
    for (i = 0; i < 3; i++) {
        psg_work.bgm_ptr[i] = 0;
        psg_work.bgm_loop[i] = 0;
        psg_work.ch_timer[i] = 0;
        psg_work.ch_len[i] = 8;
        psg_work.ch_env[i] = 0;
        psg_work.ch_env_pos[i] = 0;
        psg_work.ch_period[i] = 0;
    }
    psg_work.sfx_ch_b_timer = 0;
    psg_work.sfx_ch_c_timer = 0;
    psg_work.sfx_b_id = SFX_NONE;
    psg_work.sfx_c_id = SFX_NONE;
    /* Reg 7: bits 0..2 tone A/B/C enable (0=on), bits 3..5 noise A/B/C (1=off), bits 6..7 I/O */
    psg_work.mixer_shadow = 0xB8; /* Tone A,B,C ON; Noise OFF; PortA in, PortB out */
    psg_work.bgm_playing = 0;

    psg_write_reg(7, psg_work.mixer_shadow);
    psg_write_reg(8, 0);
    psg_write_reg(9, 0);
    psg_write_reg(10, 0);
}

void psg_play_bgm(const uint8_t *ch_a, const uint8_t *ch_b, const uint8_t *ch_c) {
    uint8_t i;
    psg_work.bgm_ptr[0] = ch_a;
    psg_work.bgm_ptr[1] = ch_b;
    psg_work.bgm_ptr[2] = ch_c;
    for (i = 0; i < 3; i++) {
        psg_work.bgm_loop[i] = psg_work.bgm_ptr[i];
        psg_work.ch_timer[i] = 1;
        psg_work.ch_len[i] = 8;
        psg_work.ch_env[i] = (i == 1) ? 2 : 0;
        psg_work.ch_env_pos[i] = 0;
    }
    psg_work.bgm_playing = 1;
}

void psg_stop_bgm(void) {
    psg_work.bgm_playing = 0;
    psg_write_reg(8, 0);
    psg_write_reg(9, 0);
    psg_write_reg(10, 0);
}

void psg_play_sfx(SfxId sfx) {
    switch (sfx) {
        case SFX_JUMP:
        case SFX_COIN:
        case SFX_POWERUP:
        case SFX_SHOT:
        case SFX_MENU_MOVE:
        case SFX_MENU_OK:
            psg_work.sfx_b_id = (uint8_t)sfx;
            psg_work.sfx_ch_b_timer = (sfx == SFX_POWERUP) ? 24 : 12;
            break;
        case SFX_STOMP:
        case SFX_BREAK:
        case SFX_EXPLODE:
        case SFX_WARP:
            psg_work.sfx_c_id = (uint8_t)sfx;
            psg_work.sfx_ch_c_timer = (sfx == SFX_EXPLODE || sfx == SFX_WARP) ? 24 : 10;
            break;
        default:
            break;
    }
}

static void psg_step_bgm_channel(uint8_t ch) {
    const uint8_t *p = psg_work.bgm_ptr[ch];
    if (!p) return;

    if (psg_work.ch_timer[ch] > 1) {
        psg_work.ch_timer[ch]--;
        return;
    }

    while (1) {
        uint8_t cmd = *p++;
        if (cmd <= 0x5FU) {
            uint16_t per = (cmd < 60) ? PSG_NOTE_PERIOD[cmd] : 200;
            psg_work.ch_period[ch] = per;
            psg_work.ch_timer[ch] = psg_work.ch_len[ch];
            psg_work.ch_env_pos[ch] = 0;
            psg_work.bgm_ptr[ch] = p;
            if (ch == 0 || (ch == 1 && psg_work.sfx_ch_b_timer == 0)) {
                psg_write_reg((uint8_t)(ch * 2), (uint8_t)(per & 0xFFU));
                psg_write_reg((uint8_t)(ch * 2 + 1), (uint8_t)((per >> 8) & 0x0FU));
            }
            break;
        } else if (cmd >= 0x60U && cmd <= 0x6FU) {
            psg_work.ch_period[ch] = 0;
            psg_work.ch_timer[ch] = psg_work.ch_len[ch];
            psg_work.bgm_ptr[ch] = p;
            break;
        } else if (cmd >= 0x80U && cmd <= 0x9FU) {
            psg_work.ch_len[ch] = (uint8_t)(((cmd & 0x1FU) + 1) << 1);
        } else if (cmd >= 0xA0U && cmd <= 0xAFU) {
            psg_work.ch_env[ch] = (uint8_t)(cmd & 0x03U);
        } else if (cmd == PSG_CMD_NOISE_MIX) {
            uint8_t mix = *p++;
            psg_work.mixer_shadow = (uint8_t)((psg_work.mixer_shadow & 0xC0U) | (mix & 0x3FU));
            if (psg_work.sfx_ch_c_timer == 0) {
                psg_write_reg(7, psg_work.mixer_shadow);
            }
        } else if (cmd == PSG_CMD_LOOP_MARK) {
            psg_work.bgm_loop[ch] = p;
        } else if (cmd == PSG_CMD_LOOP_END) {
            if (psg_work.bgm_loop[ch] && psg_work.bgm_loop[ch] != p - 1) {
                p = psg_work.bgm_loop[ch];
            } else {
                psg_work.bgm_ptr[ch] = 0;
                break;
            }
        }
    }
}

void psg_tick_60hz(void) {
    uint8_t ch;

    if (psg_work.bgm_playing) {
        for (ch = 0; ch < 3; ch++) {
            psg_step_bgm_channel(ch);
            if (psg_work.ch_period[ch] == 0) {
                if (ch == 0) psg_write_reg(8, 0);
            } else {
                uint8_t ep = psg_work.ch_env_pos[ch];
                uint8_t vol = PSG_ENV_TABLE[psg_work.ch_env[ch] & 3][ep & 7];
                if (ep < 7) psg_work.ch_env_pos[ch]++;
                if (ch == 0) {
                    psg_write_reg(8, vol);
                } else if (ch == 1 && psg_work.sfx_ch_b_timer == 0) {
                    psg_write_reg(9, vol);
                } else if (ch == 2 && psg_work.sfx_ch_c_timer == 0) {
                    psg_write_reg(10, vol);
                }
            }
        }
    }

    /* Ch B SFX Priority Override + Auto-Restore to BGM */
    if (psg_work.sfx_ch_b_timer > 0) {
        uint8_t t = psg_work.sfx_ch_b_timer;
        uint16_t per = 180;
        if (psg_work.sfx_b_id == SFX_JUMP) {
            per = (uint16_t)(120 + t * 14);
        } else if (psg_work.sfx_b_id == SFX_COIN) {
            per = (t > 8) ? 113 : 85;
        } else if (psg_work.sfx_b_id == SFX_SHOT) {
            per = (uint16_t)(90 + (12 - t) * 18);
        } else if (psg_work.sfx_b_id == SFX_POWERUP) {
            per = (uint16_t)(240 - (24 - t) * 6);
        } else if (psg_work.sfx_b_id == SFX_MENU_OK) {
            per = (t > 6) ? 143 : 107;
        } else {
            per = 160;
        }
        psg_write_reg(2, (uint8_t)(per & 0xFFU));
        psg_write_reg(3, (uint8_t)((per >> 8) & 0x0FU));
        psg_write_reg(9, 14);
        psg_work.sfx_ch_b_timer--;
        if (psg_work.sfx_ch_b_timer == 0) {
            /* Restore Ch B BGM period immediately */
            uint16_t bp = psg_work.ch_period[1];
            psg_write_reg(2, (uint8_t)(bp & 0xFFU));
            psg_write_reg(3, (uint8_t)((bp >> 8) & 0x0FU));
            psg_write_reg(9, bp ? 9 : 0);
        }
    }

    /* Ch C Noise SFX Override */
    if (psg_work.sfx_ch_c_timer > 0) {
        psg_write_reg(6, (psg_work.sfx_c_id == SFX_EXPLODE) ? 0x1F : 0x0E);
        psg_write_reg(7, (uint8_t)((psg_work.mixer_shadow & 0xC0U) | 0x18U)); /* Noise C ON */
        psg_write_reg(10, (psg_work.sfx_ch_c_timer > 12) ? 15 : psg_work.sfx_ch_c_timer);
        psg_work.sfx_ch_c_timer--;
        if (psg_work.sfx_ch_c_timer == 0) {
            psg_write_reg(7, psg_work.mixer_shadow);
            psg_write_reg(10, 0);
        }
    }
}

/* Compact Built-in BGM Bytecode Tracks */
const uint8_t BGM_LAUNCHER_A[] = {
    0xA1, 0x85, 0xFE,
    24, 28, 31, 36, 31, 28, 24, 0x60,
    26, 29, 33, 38, 33, 29, 26, 0x60,
    0xFF
};

const uint8_t BGM_G1_A[] = {
    0xA1, 0x83, 0xFE,
    40, 40, 0x60, 40, 0x60, 36, 40, 0x60, 43, 0x60, 0x60, 0x60, 31, 0x60, 0x60, 0x60,
    36, 0x60, 0x60, 31, 0x60, 0x60, 28, 0x60, 0x60, 33, 0x60, 35, 0x60, 34, 33, 0x60,
    0xFF
};

const uint8_t BGM_G1_B[] = {
    0xA2, 0x83, 0xFE,
    14, 14, 0x60, 14, 0x60, 14, 14, 0x60, 19, 0x60, 0x60, 0x60, 7, 0x60, 0x60, 0x60,
    12, 0x60, 0x60, 7, 0x60, 0x60, 4, 0x60, 0x60, 9, 0x60, 11, 0x60, 10, 9, 0x60,
    0xFF
};

const uint8_t BGM_G1_C[] = {
    0xA3, 0x87, 0xFE, 0x60, 0x60, 0xFF
};

const uint8_t BGM_G2_A[] = {
    0xA0, 0x83, 0xFE,
    36, 38, 40, 43, 40, 38, 36, 33, 36, 40, 43, 48, 43, 40, 38, 0x60,
    0xFF
};

const uint8_t BGM_G3_A[] = {
    0xA0, 0x82, 0xFE,
    24, 24, 27, 29, 31, 29, 27, 24, 22, 24, 27, 29, 31, 34, 36, 31,
    0xFF
};

const uint8_t BGM_G4_A[] = {
    0xA1, 0x83, 0xFE,
    36, 40, 43, 40, 45, 43, 40, 38, 36, 38, 40, 43, 40, 38, 36, 0x60,
    0xFF
};
