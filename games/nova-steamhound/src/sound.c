/**
 * sound.c - MSX1 AY-3-8910 PSG Music & Steampunk BGM Sequencer
 *
 * Implements a 3-channel Tone + 1-channel Steam/Valve Percussion PSG engine
 * with 4 distinct Steampunk Title BGM Proposals selectable via keys [1]-[4].
 *
 * MSX1 PSG Clock = 1,789,772.5 Hz (12-bit divider TP = 111860.78 / freq_Hz)
 */

#include "sound.h"
#include "msx.h"

/* Direct MSX1 PSG I/O Ports */
__sfr __at (0xA0) psg_reg_select;
__sfr __at (0xA1) psg_data_write;
__sfr __at (0xA2) psg_data_read;

static void psg_write(uint8_t reg, uint8_t val)
{
    __asm di __endasm;
    psg_reg_select = reg;
    psg_data_write = val;
    __asm ei __endasm;
}

static void psg_write_per(uint8_t reg, uint16_t per)
{
    psg_write(reg, (uint8_t)(per & 0xFF));
    psg_write(reg + 1, (uint8_t)((per >> 8) & 0x0F));
}

/* Note Indices (1..60 = C2..B6, 0 = Rest, 0xFF = Sustain/Hold) */
#define REST 0
#define HOLD 0xFF

enum {
    N_C2 = 1, N_Cs2, N_D2, N_Ds2, N_E2, N_F2, N_Fs2, N_G2, N_Gs2, N_A2, N_As2, N_B2,
    N_C3,     N_Cs3, N_D3, N_Ds3, N_E3, N_F3, N_Fs3, N_G3, N_Gs3, N_A3, N_As3, N_B3,
    N_C4,     N_Cs4, N_D4, N_Ds4, N_E4, N_F4, N_Fs4, N_G4, N_Gs4, N_A4, N_As4, N_B4,
    N_C5,     N_Cs5, N_D5, N_Ds5, N_E5, N_F5, N_Fs5, N_G5, N_Gs5, N_A5, N_As5, N_B5,
    N_C6,     N_Cs6, N_D6, N_Ds6, N_E6, N_F6, N_Fs6, N_G6, N_Gs6, N_A6, N_As6, N_B6
};

/* AY-3-8910 12-bit Tone Period Table (1.7897725 MHz / (16 * freq)) */
static const uint16_t g_psg_periods[61] = {
    0,
    /* Octave 2 (C2..B2) */
    1710, 1614, 1524, 1438, 1357, 1281, 1209, 1141, 1077, 1017,  960,  906,
    /* Octave 3 (C3..B3) */
     855,  807,  762,  719,  679,  641,  605,  571,  539,  508,  480,  453,
    /* Octave 4 (C4..B4) */
     428,  404,  381,  360,  339,  320,  302,  285,  269,  254,  240,  226,
    /* Octave 5 (C5..B5) */
     214,  202,  190,  180,  170,  160,  151,  143,  135,  127,  120,  113,
    /* Octave 6 (C6..B6) */
     107,  101,   95,   90,   85,   80,   76,   71,   67,   64,   60,   57
};

/* Drum / Steam Percussion Types */
#define DRM_NONE    0
#define DRM_KICK    1   /* Heavy Boiler Thump (low noise + fast pitch drop) */
#define DRM_SNARE   2   /* Piston Valve Snare (crisp mid-noise burst) */
#define DRM_HAT     3   /* Clockwork Escapement Tick (short high metallic click) */
#define DRM_STEAM   4   /* Long Steam Release Hiss (escaping white noise) */
#define DRM_CLANG   5   /* Anvil / Rivet Hammer Clang */

typedef struct {
    uint8_t step_frames;    /* VSYNC frames per 16th-note step */
    uint8_t length;         /* Total steps in loop */
    uint8_t lead_inst;      /* 0=Brass/Vibrato, 1=MusicBox Staccato, 2=Bright Synth, 3=Harpsichord */
    uint8_t harm_inst;      /* 0=Accordion/Chug, 1=Pizzicato Waltz, 2=Fast Arpeggio, 3=Pipe Organ */
    const uint8_t *ch_a;    /* Channel A: Lead Melody */
    const uint8_t *ch_b;    /* Channel B: Harmony / Counter-melody / Steam Chords */
    const uint8_t *ch_c;    /* Channel C: Tuba / Boiler Bassline */
    const uint8_t *drums;   /* Noise Channel: Steam & Clockwork Percussion */
} BgmTrack;

/* =========================================================================
 * PROPOSAL 1: "BRASS & BOILERS" (蒸気機関の行進曲)
 * Key: D Harmonic Minor | Tempo: 125 BPM (6 frames/step) | 64 steps (4 bars)
 * Style: Heavy tuba bass ("oom-pah"), brass horn melody, rhythmic steam hisses
 * ========================================================================= */
static const uint8_t p1_lead[64] = {
    /* Bar 1: Bold brass fanfare in D harmonic minor */
    N_D4, HOLD, N_A4, HOLD, N_G4, N_F4, N_E4, N_F4,
    N_G4, HOLD, N_A4, HOLD, N_F4, HOLD, N_D4, REST,
    /* Bar 2: Rising steam valve motif */
    N_As4, HOLD, N_A4, N_G4, N_F4, HOLD, N_E4, N_D4,
    N_Cs4, HOLD, N_E4, HOLD, N_A4, HOLD, REST, REST,
    /* Bar 3: Heroic Robo-Dog march phrase */
    N_D5, HOLD, N_C5, N_As4, N_A4, HOLD, N_G4, N_F4,
    N_G4, N_A4, N_As4, N_G4, N_A4, HOLD, N_F4, HOLD,
    /* Bar 4: Dramatic cadence with riveted turnaround */
    N_E4, N_F4, N_G4, N_E4, N_F4, N_D4, N_Cs4, N_E4,
    N_D4, HOLD, N_D5, HOLD, N_D4, HOLD, REST, REST
};

static const uint8_t p1_harm[64] = {
    /* Bar 1: Off-beat accordion/brass stabs */
    REST, REST, N_F4, REST, REST, REST, N_C4, REST,
    REST, REST, N_E4, REST, N_A3, N_D4, N_F3, REST,
    /* Bar 2 */
    REST, REST, N_D4, REST, REST, REST, N_Gs3, REST,
    N_A3, REST, N_Cs4, REST, N_E4, N_Cs4, N_A3, REST,
    /* Bar 3 */
    REST, REST, N_Fs4, REST, REST, REST, N_D4, REST,
    N_D4, REST, N_G4, REST, N_F4, REST, N_D4, REST,
    /* Bar 4 */
    N_As3, REST, N_E4, REST, N_A3, REST, N_G3, REST,
    N_F3, N_A3, N_F4, REST, N_F3, HOLD, REST, REST
};

static const uint8_t p1_bass[64] = {
    /* Bar 1: Heavy Tuba Oom-pah */
    N_D2, HOLD, N_A2, REST, N_D2, HOLD, N_A2, REST,
    N_G2, HOLD, N_A2, REST, N_D2, N_E2, N_F2, N_G2,
    /* Bar 2 */
    N_As2, HOLD, N_F2, REST, N_Gs2, HOLD, N_E2, REST,
    N_A2, HOLD, N_E2, REST, N_A2, N_G2, N_F2, N_E2,
    /* Bar 3 */
    N_D2, HOLD, N_Fs2, REST, N_G2, HOLD, N_D2, REST,
    N_G2, HOLD, N_D2, REST, N_D2, HOLD, N_A2, REST,
    /* Bar 4 */
    N_G2, HOLD, N_As2, REST, N_A2, HOLD, N_A2, REST,
    N_D2, HOLD, N_A2, N_F2, N_D2, HOLD, REST, REST
};

static const uint8_t p1_drums[64] = {
    DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,  DRM_KICK, DRM_KICK, DRM_SNARE, DRM_STEAM,
    DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,  DRM_KICK, DRM_SNARE,DRM_CLANG, DRM_STEAM,
    DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,  DRM_KICK, DRM_KICK, DRM_SNARE, DRM_STEAM,
    DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_CLANG,DRM_KICK, DRM_SNARE,DRM_STEAM, DRM_HAT,
    DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,  DRM_KICK, DRM_KICK, DRM_SNARE, DRM_STEAM,
    DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,  DRM_KICK, DRM_SNARE,DRM_CLANG, DRM_HAT,
    DRM_KICK, DRM_SNARE,DRM_KICK,  DRM_SNARE,DRM_KICK, DRM_SNARE,DRM_CLANG, DRM_STEAM,
    DRM_KICK, DRM_CLANG,DRM_STEAM, DRM_HAT,  DRM_KICK, DRM_NONE, DRM_NONE,  DRM_NONE
};

/* =========================================================================
 * STAGE 1 BGM: "SKY-HIGH STEAM DASH" (爽快・スチームアクション)
 * Key: C Major | Meter: 4/4 (64 steps = 4 bars)
 * Tempo: 150 BPM (5 frames/step) | Style: Bright, energetic arcade action
 * ========================================================================= */
static const uint8_t p2_lead[64] = {
    /* Bar 1 (C -> G): Catchy jumping arcade hook */
    N_C5, REST, N_E5, N_G5, HOLD, N_E5, N_G5, N_A5,
    N_G5, HOLD, N_E5, REST, N_D5, N_E5, N_C5, REST,
    /* Bar 2 (F -> G): Uplifting climb */
    N_F5, REST, N_A5, N_G5, HOLD, N_F5, N_E5, N_D5,
    N_E5, HOLD, N_G5, REST, N_D5, HOLD, REST, REST,
    /* Bar 3 (Am -> F -> C): Soaring heroic phrase */
    N_C5, N_D5, N_E5, N_G5, N_A5, HOLD, N_G5, N_E5,
    N_F5, HOLD, N_A5, N_C6, HOLD, N_A5, N_G5, REST,
    /* Bar 4 (G7 -> C): Crisp turnaround */
    N_G5, N_F5, N_E5, N_D5, N_E5, N_F5, N_G5, N_B5,
    N_C6, HOLD, N_G5, N_E5, N_C5, HOLD, REST, REST
};

static const uint8_t p2_harm[64] = {
    /* Sparkling 16th-note arcade chord arpeggios */
    N_E4, N_G4, N_C5, N_G4, N_E4, N_G4, N_C5, N_G4,
    N_D4, N_G4, N_B4, N_G4, N_E4, N_G4, N_C5, N_G4,
    N_F4, N_A4, N_C5, N_A4, N_F4, N_A4, N_C5, N_A4,
    N_E4, N_G4, N_C5, N_G4, N_D4, N_G4, N_B4, N_G4,
    N_C4, N_E4, N_A4, N_E4, N_C4, N_E4, N_A4, N_E4,
    N_F4, N_A4, N_C5, N_A4, N_E4, N_G4, N_C5, N_G4,
    N_D4, N_G4, N_B4, N_G4, N_D4, N_G4, N_B4, N_D5,
    N_E5, HOLD, N_C5, N_G4, N_E4, HOLD, REST, REST
};

static const uint8_t p2_bass[64] = {
    /* Bouncy octave arcade bassline */
    N_C3, N_C4, N_C3, N_C4, N_C3, N_C4, N_E3, N_G3,
    N_G2, N_G3, N_G2, N_G3, N_C3, N_E3, N_G3, N_C4,
    N_F2, N_F3, N_F2, N_F3, N_F2, N_F3, N_A2, N_C3,
    N_C3, N_C4, N_E3, N_C3, N_G2, N_G3, N_B2, N_D3,
    N_A2, N_A3, N_A2, N_A3, N_A2, N_E3, N_A3, N_E3,
    N_F2, N_F3, N_A2, N_C3, N_C3, N_G3, N_E3, N_C3,
    N_G2, N_G3, N_B2, N_D3, N_G2, N_B2, N_D3, N_G3,
    N_C3, HOLD, N_G2, N_E2, N_C2, HOLD, REST, REST
};

static const uint8_t p2_drums[64] = {
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_HAT, DRM_KICK, DRM_KICK, DRM_SNARE, DRM_HAT,
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_HAT, DRM_KICK, DRM_SNARE,DRM_HAT,   DRM_STEAM,
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_HAT, DRM_KICK, DRM_KICK, DRM_SNARE, DRM_HAT,
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_HAT, DRM_KICK, DRM_SNARE,DRM_CLANG, DRM_HAT,
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_HAT, DRM_KICK, DRM_KICK, DRM_SNARE, DRM_HAT,
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_HAT, DRM_KICK, DRM_SNARE,DRM_HAT,   DRM_STEAM,
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_HAT, DRM_KICK, DRM_SNARE,DRM_KICK,  DRM_SNARE,
    DRM_KICK, DRM_CLANG,DRM_STEAM,DRM_HAT, DRM_KICK, DRM_NONE, DRM_NONE,  DRM_NONE
};

/* =========================================================================
 * PROPOSAL 3: "STEAM LOCOMOTIVE DASH" (暴走蒸気機関・疾走チューン)
 * Key: E Minor | Tempo: 150 BPM (5 frames/step) | 64 steps
 * Style: Fast chugging locomotive noise rhythm, driving bass, energetic game lead
 * ========================================================================= */
static const uint8_t p3_lead[64] = {
    /* Bar 1: Driving MSX action theme */
    N_E4, N_G4, N_B4, N_E5, HOLD, N_D5, N_B4, N_G4,
    N_A4, HOLD, N_C5, HOLD, N_B4, N_A4, N_G4, N_Fs4,
    /* Bar 2 */
    N_E4, N_G4, N_B4, N_E5, HOLD, N_Fs5, N_G5, N_E5,
    N_Fs5, HOLD, N_Ds5, HOLD, N_B4, HOLD, REST, REST,
    /* Bar 3: Soaring whistle & piston bridge */
    N_G5, HOLD, N_Fs5, N_E5, N_D5, HOLD, N_B4, N_G4,
    N_C5, HOLD, N_B4, N_A4, N_B4, HOLD, N_E4, HOLD,
    /* Bar 4: High-energy turnaround */
    N_A4, N_B4, N_C5, N_D5, N_Ds5, N_B4, N_Fs5, N_Ds5,
    N_E5, HOLD, N_B4, N_G4, N_E4, HOLD, REST, REST
};

static const uint8_t p3_harm[64] = {
    /* Fast chugging piston arpeggios */
    N_B3, N_G3, N_B3, N_G3, N_B3, N_G3, N_B3, N_G3,
    N_C4, N_A3, N_C4, N_A3, N_B3, N_F3, N_E3, N_Ds3,
    N_B3, N_G3, N_B3, N_G3, N_B3, N_A3, N_B3, N_G3,
    N_B3, N_Fs3, N_A3, N_Fs3, N_Fs3, N_Ds3, N_B3, REST,
    N_B3, N_D4, N_B3, N_G3, N_G3, N_B3, N_G3, N_D3,
    N_E4, N_C4, N_E4, N_C4, N_Ds4, N_B3, N_G3, N_B3,
    N_C4, N_E4, N_E4, N_A4, N_Fs4, N_Ds4, N_A4, N_Fs4,
    N_G4, HOLD, N_E4, N_B3, N_G3, HOLD, REST, REST
};

static const uint8_t p3_bass[64] = {
    /* Galloping locomotive bassline */
    N_E2, N_E3, N_E2, N_E3, N_E2, N_E3, N_E2, N_G2,
    N_A2, N_A3, N_A2, N_A3, N_B2, N_A2, N_G2, N_Fs2,
    N_E2, N_E3, N_E2, N_E3, N_E2, N_D2, N_C2, N_B2,
    N_B2, N_B3, N_B2, N_A2, N_G2, N_Fs2, N_B2, REST,
    N_C3, N_C2, N_C3, N_C2, N_G2, N_G3, N_G2, N_G3,
    N_A2, N_A3, N_A2, N_A3, N_E2, N_E3, N_G2, N_B2,
    N_A2, N_G2, N_Fs2, N_E2, N_B2, N_B3, N_B2, N_B3,
    N_E2, HOLD, N_B2, N_G2, N_E2, HOLD, REST, REST
};

static const uint8_t p3_drums[64] = {
    /* Chugga-chugga steam train beat */
    DRM_KICK, DRM_HAT,  DRM_STEAM, DRM_HAT,  DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,
    DRM_KICK, DRM_HAT,  DRM_STEAM, DRM_HAT,  DRM_KICK, DRM_SNARE,DRM_CLANG, DRM_STEAM,
    DRM_KICK, DRM_HAT,  DRM_STEAM, DRM_HAT,  DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,
    DRM_KICK, DRM_CLANG,DRM_SNARE, DRM_HAT,  DRM_KICK, DRM_SNARE,DRM_STEAM, DRM_HAT,
    DRM_KICK, DRM_HAT,  DRM_STEAM, DRM_HAT,  DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,
    DRM_KICK, DRM_HAT,  DRM_STEAM, DRM_HAT,  DRM_KICK, DRM_SNARE,DRM_CLANG, DRM_HAT,
    DRM_KICK, DRM_SNARE,DRM_KICK,  DRM_SNARE,DRM_KICK, DRM_SNARE,DRM_CLANG, DRM_STEAM,
    DRM_KICK, DRM_CLANG,DRM_STEAM, DRM_HAT,  DRM_KICK, DRM_NONE, DRM_NONE,  DRM_NONE
};

/* =========================================================================
 * PROPOSAL 4: "NOCTURNE IN IRON" (黒鉄のノクターン・重厚バロック機関)
 * Key: C Harmonic Minor | Tempo: 112 BPM (7 frames/step) | 64 steps
 * Style: Neo-Victorian harpsichord & pipe-organ fugue with heavy boiler percussion
 * ========================================================================= */
static const uint8_t p4_lead[64] = {
    /* Bar 1: Baroque C-minor motif */
    N_C5, N_G4, N_Ds5, N_C5, N_G5, HOLD, N_Fs5, N_G5,
    N_Gs5, N_G5, N_F5, N_Ds5, N_D5, HOLD, N_G4, REST,
    /* Bar 2 */
    N_D5, N_G4, N_F5, N_D5, N_Gs5, HOLD, N_G5, N_F5,
    N_G5, N_F5, N_Ds5, N_D5, N_C5, HOLD, REST, REST,
    /* Bar 3: Mysterious dark brass & organ progression */
    N_Ds5, N_As4, N_G5, N_Ds5, N_C5, N_Gs4, N_F5, N_C5,
    N_D5, N_A4, N_Fs5, N_D5, N_G5, HOLD, N_G4, HOLD,
    /* Bar 4: Grand cathedral-boiler finale */
    N_Gs5, N_F5, N_D5, N_B4, N_G5, N_Ds5, N_C5, N_D5,
    N_C5, HOLD, N_C6, HOLD, N_C5, HOLD, REST, REST
};

static const uint8_t p4_harm[64] = {
    /* Counterpoint inner voice */
    N_Ds4, HOLD, N_G4, HOLD, N_C4, HOLD, N_D4, N_Ds4,
    N_F4, HOLD, N_Gs4, HOLD, N_B3, HOLD, N_D4, REST,
    N_B3, HOLD, N_D4, HOLD, N_F4, HOLD, N_D4, N_B3,
    N_Ds4, N_D4, N_C4, N_B3, N_Ds4, HOLD, N_G3, REST,
    N_G4, HOLD, N_As4, HOLD, N_Gs4, HOLD, N_F4, HOLD,
    N_Fs4, HOLD, N_A4, HOLD, N_B4, HOLD, N_D4, HOLD,
    N_F4, N_Gs4, N_F4, N_D4, N_Ds4, N_G4, N_Ds4, N_B3,
    N_Ds4, HOLD, N_Ds5, HOLD, N_Ds4, HOLD, REST, REST
};

static const uint8_t p4_bass[64] = {
    N_C2, HOLD, N_C3, HOLD, N_As2, HOLD, N_A2, HOLD,
    N_Gs2, HOLD, N_F2, HOLD, N_G2, HOLD, N_G2, N_F2,
    N_B2, HOLD, N_G2, HOLD, N_D2, HOLD, N_G2, HOLD,
    N_C2, HOLD, N_G2, HOLD, N_C3, N_As2, N_Gs2, N_G2,
    N_Ds2, HOLD, N_Ds3, HOLD, N_F2, HOLD, N_F3, HOLD,
    N_D2, HOLD, N_D3, HOLD, N_G2, N_F2, N_Ds2, N_D2,
    N_Gs2, HOLD, N_F2, HOLD, N_G2, HOLD, N_G2, HOLD,
    N_C2, HOLD, N_G2, N_Ds2, N_C2, HOLD, REST, REST
};

static const uint8_t p4_drums[64] = {
    DRM_KICK, DRM_NONE, DRM_HAT,   DRM_NONE, DRM_CLANG, DRM_NONE, DRM_STEAM, DRM_HAT,
    DRM_KICK, DRM_NONE, DRM_SNARE, DRM_HAT,  DRM_KICK,  DRM_NONE, DRM_STEAM, DRM_NONE,
    DRM_KICK, DRM_NONE, DRM_HAT,   DRM_NONE, DRM_CLANG, DRM_NONE, DRM_STEAM, DRM_HAT,
    DRM_KICK, DRM_SNARE,DRM_KICK,  DRM_SNARE,DRM_CLANG, DRM_NONE, DRM_STEAM, DRM_NONE,
    DRM_KICK, DRM_HAT,  DRM_CLANG, DRM_HAT,  DRM_KICK,  DRM_HAT,  DRM_CLANG, DRM_STEAM,
    DRM_KICK, DRM_HAT,  DRM_SNARE, DRM_HAT,  DRM_KICK,  DRM_SNARE,DRM_CLANG, DRM_STEAM,
    DRM_KICK, DRM_CLANG,DRM_SNARE, DRM_HAT,  DRM_KICK,  DRM_CLANG,DRM_SNARE, DRM_STEAM,
    DRM_KICK, DRM_NONE, DRM_CLANG, DRM_STEAM,DRM_KICK,  DRM_NONE, DRM_NONE,  DRM_NONE
};

/* =========================================================================
 * STAGE CLEAR FANFARE: "VICTORY STEAM FANFARE" (16 steps @ 6 frames/step = 96 frames)
 * Triumphant 3-Channel Brass & Steam Whistle Fanfare!
 * ========================================================================= */
static const uint8_t p5_lead[16] = {
    N_C4, N_E4, N_G4, N_C5, HOLD, N_G4, N_A4, N_B4,
    N_C5, HOLD, HOLD, HOLD, HOLD, HOLD, REST, REST
};
static const uint8_t p5_harm[16] = {
    N_E3, N_G3, N_C4, N_E4, HOLD, N_E4, N_F4, N_D4,
    N_E4, HOLD, HOLD, HOLD, HOLD, HOLD, REST, REST
};
static const uint8_t p5_bass[16] = {
    N_C2, N_C3, N_E2, N_G2, HOLD, N_E2, N_F2, N_G2,
    N_C2, N_G2, N_C3, HOLD, HOLD, HOLD, REST, REST
};
static const uint8_t p5_drums[16] = {
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_CLANG, DRM_STEAM, DRM_SNARE, DRM_KICK, DRM_SNARE,
    DRM_CLANG, DRM_STEAM, DRM_KICK, DRM_STEAM, DRM_NONE, DRM_NONE, DRM_NONE, DRM_NONE
};

/* =========================================================================
 * STAGE START JINGLE (8 steps @ 7 frames/step = 56 frames = ~0.93 sec)
 * ========================================================================= */
static const uint8_t p6_lead[8] = {
    N_G4, N_C5, N_E5, N_G5, HOLD, N_G5, REST, REST
};
static const uint8_t p6_harm[8] = {
    N_E4, N_G4, N_C5, N_E5, HOLD, N_E5, REST, REST
};
static const uint8_t p6_bass[8] = {
    N_C3, N_E3, N_G3, N_C3, HOLD, N_C3, REST, REST
};
static const uint8_t p6_drums[8] = {
    DRM_KICK, DRM_HAT, DRM_SNARE, DRM_CLANG, DRM_STEAM, DRM_KICK, DRM_NONE, DRM_NONE
};

/* =========================================================================
 * GAME OVER JINGLE (16 steps @ 7 frames/step = 112 frames = ~1.87 sec)
 * ========================================================================= */
static const uint8_t p7_lead[16] = {
    N_E5, HOLD, N_Ds5, HOLD, N_D5, HOLD, N_Cs5, HOLD,
    N_C5, N_B4, N_A4, HOLD, HOLD, HOLD, REST, REST
};
static const uint8_t p7_harm[16] = {
    N_C5, HOLD, N_B4, HOLD, N_As4, HOLD, N_A4, HOLD,
    N_Gs4, N_G4, N_E4, HOLD, HOLD, HOLD, REST, REST
};
static const uint8_t p7_bass[16] = {
    N_A2, HOLD, N_Gs2, HOLD, N_G2, HOLD, N_Fs2, HOLD,
    N_F2, N_E2, N_A2, HOLD, HOLD, HOLD, REST, REST
};
static const uint8_t p7_drums[16] = {
    DRM_KICK, DRM_NONE, DRM_SNARE, DRM_NONE, DRM_KICK, DRM_NONE, DRM_SNARE, DRM_NONE,
    DRM_KICK, DRM_STEAM, DRM_CLANG, DRM_STEAM, DRM_NONE, DRM_NONE, DRM_NONE, DRM_NONE
};

static const BgmTrack g_tracks[BGM_TITLE_COUNT] = {
    /* 0: Title BGM (Proposal 1: "BRASS & BOILERS" - 125 BPM, 6 frames/step) */
    { 6, 64, 0, 0, p1_lead, p1_harm, p1_bass, p1_drums },
    /* 1: Stage BGM A ("SKY-HIGH STEAM DASH" - bright upbeat 150 BPM, 5 frames/step) */
    { 5, 64, 2, 2, p2_lead, p2_harm, p2_bass, p2_drums },
    /* 2: Stage BGM B ("STEAM LOCOMOTIVE" - driving 150 BPM, 5 frames/step) */
    { 5, 64, 2, 2, p3_lead, p3_harm, p3_bass, p3_drums },
    /* 3: Stage BGM C (Proposal 4: "NOCTURNE IN IRON" - fast upbeat tempo, 4 frames/step) */
    { 4, 64, 3, 3, p4_lead, p4_harm, p4_bass, p4_drums },
    /* 4: Hurry-Up BGM ("BOILER OVERHEAT!" - frantic 250 BPM double-time rush, 3 frames/step!) */
    { 3, 64, 2, 2, p2_lead, p2_harm, p2_bass, p2_drums },
    /* 5: Stage Clear Fanfare ("VICTORY STEAM FANFARE" - 6 frames/step, 16 steps = 96 frames) */
    { 6, 16, 0, 0, p5_lead, p5_harm, p5_bass, p5_drums },
    /* 6: Stage Start Jingle (7 frames/step, 8 steps = 56 frames) */
    { 7, 8, 0, 0, p6_lead, p6_harm, p6_bass, p6_drums },
    /* 7: Game Over Jingle (7 frames/step, 16 steps = 112 frames) */
    { 7, 16, 0, 0, p7_lead, p7_harm, p7_bass, p7_drums }
};

/* Sequencer Runtime State */
static uint8_t s_cur_track = 0;
static uint8_t s_playing = 0;
static uint8_t s_step_idx = 0;
static uint8_t s_sub_tick = 0;

static uint8_t s_note_a = 0;
static uint8_t s_env_a  = 0;
static uint8_t s_note_b = 0;
static uint8_t s_env_b  = 0;
static uint8_t s_note_c = 0;
static uint8_t s_env_c  = 0;
static uint8_t s_drm_type = 0;
static uint8_t s_drm_env  = 0;

/* Sound Effect (SE) Runtime State on Channel C */
static uint8_t s_se_id   = 0;
static uint8_t s_se_tick = 0;

void sound_play_se(uint8_t se_id)
{
    /* Allow higher-priority SE (SE_ENGINE_START) not to be interrupted by push/jump, but always allow SE_DAMAGE */
    if (s_se_id == SE_ENGINE_START && se_id != SE_ENGINE_START && se_id != SE_DAMAGE) return;
    s_se_id = se_id;
    s_se_tick = 0;
}

void sound_init(void)
{
    msx_gicini();
    /* Ensure Mixer R7 preserves bits 6 & 7 Correctly (bit 7=1, bit 6=0 -> 0xB8 = Tone A/B/C ON, Noise OFF) */
    psg_write(7, 0xB8);
    psg_write(8, 0);
    psg_write(9, 0);
    psg_write(10, 0);
    s_cur_track = BGM_TITLE_PROPOSAL_1;
    s_playing = 0;
}

void sound_stop(void)
{
    s_playing = 0;
    psg_write(7, 0xB8);
    psg_write(8, 0);
    psg_write(9, 0);
    psg_write(10, 0);
}

void sound_set_bgm(uint8_t track_id)
{
    if (track_id >= BGM_TITLE_COUNT) track_id = 0;
    s_cur_track = track_id;
    s_step_idx = 0;
    s_sub_tick = 0;
    s_note_a = 0;
    s_note_b = 0;
    s_note_c = 0;
    s_drm_type = 0;
    s_drm_env = 0;
    s_se_id = SE_NONE;
    s_playing = 1;
}

uint8_t sound_get_bgm(void)
{
    return s_cur_track;
}

static void step_note(uint8_t val, uint8_t *note, uint8_t *env)
{
    if (val != HOLD) {
        *note = val;
        *env = 0;
    }
}

void sound_update(void)
{
    if (!s_playing) return;

    const BgmTrack *tr = &g_tracks[s_cur_track];

    if (s_sub_tick == 0) {
        /* Fetch new step notes */
        step_note(tr->ch_a[s_step_idx], &s_note_a, &s_env_a);
        step_note(tr->ch_b[s_step_idx], &s_note_b, &s_env_b);
        step_note(tr->ch_c[s_step_idx], &s_note_c, &s_env_c);
        uint8_t nd = tr->drums[s_step_idx];
        if (nd != DRM_NONE) {
            s_drm_type = nd;
            s_drm_env = 0;
        }
    }

    /* 1. Channel A (Lead Melody with Instrument Envelope & Vibrato) */
    uint8_t vol_a = 0;
    if (s_note_a > 0 && s_note_a <= 60) {
        uint16_t per_a = g_psg_periods[s_note_a];
        if (tr->lead_inst == 0) {
            /* Brass Horn: slight attack swell + warm vibrato */
            vol_a = (s_env_a == 0) ? 11 : ((s_env_a < 10) ? 13 : 11);
            if (s_env_a >= 4 && (s_env_a & 2)) per_a += 2;
        } else if (tr->lead_inst == 2) {
            /* Steam Calliope / Whistle Lead: bright & punchy */
            vol_a = (s_env_a < 6) ? 13 : 10;
            if (s_env_a & 1) per_a -= 1;
        } else {
            /* Baroque Harpsichord / Organ: crisp attack + octave shimmer */
            vol_a = (s_env_a == 0) ? 14 : ((s_env_a < 6) ? 12 : 9);
        }
        psg_write_per(0, per_a);
    }

    /* 2. Channel B (Harmony / Accordion / Clockwork Gears) */
    uint8_t vol_b = 0;
    if (s_note_b > 0 && s_note_b <= 60) {
        uint16_t per_b = g_psg_periods[s_note_b];
        if (tr->harm_inst == 0) {
            vol_b = (s_env_b < 4) ? 10 : 7;
        } else if (tr->harm_inst == 2) {
            vol_b = (s_env_b < 3) ? 9 : 6;
        } else {
            vol_b = (s_env_b < 8) ? 10 : 8;
        }
        psg_write_per(2, per_b);
    }

    /* 3. Channel C (Tuba / Boiler Bassline + Kick Thump) */
    uint8_t vol_c = 0;
    if (s_drm_type == DRM_KICK && s_drm_env < 2) {
        /* Brief low-frequency boiler kick thump on Channel C */
        uint16_t kick_per = (s_drm_env == 0) ? 1300 : 1900;
        psg_write_per(4, kick_per);
        vol_c = 14;
    } else if (s_note_c > 0 && s_note_c <= 60) {
        uint16_t per_c = g_psg_periods[s_note_c];
        vol_c = (s_env_c < 3) ? 12 : ((s_env_c < 7) ? 10 : 8);
        psg_write_per(4, per_c);
    }

    /* 4. Steam / Valve Percussion on Noise Generator + Mixer R7 */
    uint8_t mixer = 0xB8; /* Default: Tone A/B/C enabled (bits 0..2=0), Noise disabled (bits 3..5=1), bit7=1, bit6=0 */
    if (s_drm_type != DRM_NONE && s_se_id != SE_DAMAGE) {
        if (s_drm_type == DRM_KICK && s_drm_env < 2 && s_se_id == SE_NONE) {
            psg_write(6, 28);       /* Deep boiler thud noise */
            mixer &= ~(1 << 5);     /* Enable Noise on Channel C */
        } else if (s_drm_type == DRM_SNARE && s_drm_env < 4) {
            psg_write(6, 14);       /* Crisp piston snare */
            mixer &= ~(1 << 4);     /* Enable Noise on Channel B */
            if (vol_b < 11 - s_drm_env * 2) vol_b = 11 - s_drm_env * 2;
        } else if (s_drm_type == DRM_HAT && s_drm_env < 1) {
            psg_write(6, 4);        /* Metallic clockwork tick */
            mixer &= ~(1 << 4);
            if (vol_b < 8) vol_b = 8;
        } else if (s_drm_type == DRM_STEAM && s_drm_env < 6) {
            psg_write(6, 8 + s_drm_env * 2); /* Escaping steam valve hiss */
            mixer &= ~(1 << 4);
            uint8_t sv = 10 - s_drm_env;
            if (vol_b < sv) vol_b = sv;
        } else if (s_drm_type == DRM_CLANG && s_drm_env < 4) {
            psg_write(6, (s_drm_env == 0) ? 2 : 18); /* Metallic rivet/anvil clang */
            mixer &= ~(1 << 4);
            if (vol_b < 12 - s_drm_env * 2) vol_b = 12 - s_drm_env * 2;
        }
    }

    /* 5. Sound Effects (SE) Overlay on Channel C (+ Noise when needed) */
    if (s_se_id != SE_NONE) {
        uint16_t se_per = 0;
        uint8_t se_dur = 8;
        if (s_se_id == SE_JUMP) {
            /* Springy upward pitch sweep (8 frames: 320 -> 96) */
            se_per = 320 - ((uint16_t)s_se_tick << 5);
            vol_c = 15 - (s_se_tick >> 1);
        } else if (s_se_id == SE_SWITCH) {
            /* Mechanical valve clack + steam release (10 frames) */
            se_dur = 10;
            se_per = (s_se_tick < 3) ? 140 : ((s_se_tick < 6) ? 95 : 190);
            vol_c = 15 - s_se_tick;
            if (s_se_tick >= 2) {
                psg_write(6, 6 + s_se_tick);
                mixer &= ~(1 << 5);
            }
        } else if (s_se_id == SE_PUSH_BLOCK) {
            /* Heavy iron block slide / scrape (7 frames) */
            se_dur = 7;
            se_per = (s_se_tick & 1) ? 930 : 750;
            vol_c = 14 - s_se_tick;
            psg_write(6, 26);
            mixer &= ~(1 << 5);
        } else if (s_se_id == SE_ENGINE_START) {
            /* Steam Engine Ignition & Whistle Chord! (24 frames) */
            se_dur = 24;
            if (s_se_tick < 5)       se_per = 214;
            else if (s_se_tick < 10) se_per = 170;
            else if (s_se_tick < 15) se_per = 142;
            else                     se_per = 107;
            if (s_se_tick >= 15 && (s_se_tick & 1)) se_per -= 2;
            vol_c = (s_se_tick < 18) ? 15 : (15 - (s_se_tick - 18) * 2);
            if (s_se_tick < 6) {
                psg_write(6, 10 + s_se_tick);
                mixer &= ~(1 << 5);
            }
        } else if (s_se_id == SE_DAMAGE) {
            /* Crunchy descending impact + heavy noise (16 frames, isolated from BGM/drums) */
            se_dur = 16;
            se_per = 220 + ((uint16_t)s_se_tick << 5);
            vol_a = 0;
            vol_b = 0;
            vol_c = 15 - (s_se_tick >> 1);
            psg_write(6, 20);
            mixer = 0x9B; /* Tone C ON + Noise C ON, Tone/Noise A & B OFF */
        } else if (s_se_id == SE_ITEM_COIN) {
            /* Crisp metallic chime: B5 -> E6 ("チャリーン！") (10 frames) */
            se_dur = 10;
            se_per = (s_se_tick < 3) ? 113 : 80;
            vol_c = 15 - s_se_tick;
        } else if (s_se_id == SE_POTION) {
            /* Bubbly rising arpeggio for 2x Steam Potion (16 frames) */
            se_dur = 16;
            se_per = 250 - ((uint16_t)s_se_tick << 3);
            if (s_se_tick & 2) se_per -= 30;
            vol_c = 14;
        }

        if (s_se_tick < se_dur) {
            psg_write_per(4, se_per);
            s_se_tick++;
        } else {
            s_se_id = SE_NONE;
        }
    }

    psg_write(7, mixer);
    psg_write(8, vol_a);
    psg_write(9, vol_b);
    psg_write(10, vol_c);

    s_env_a++;
    s_env_b++;
    s_env_c++;
    s_drm_env++;

    s_sub_tick++;
    if (s_sub_tick >= tr->step_frames) {
        s_sub_tick = 0;
        s_step_idx++;
        if (s_step_idx >= tr->length) {
            if (s_cur_track >= BGM_STAGE_CLEAR) {
                sound_stop();
            } else {
                s_step_idx = 0;
            }
        }
    }
}
