#include "psg.h"

__sfr __at 0xA0 PSG_REG;
__sfr __at 0xA1 PSG_DATA;

/* MSX PSG R#7 rule: bit7=1 (Port B out), bit6=0 (Port A in) -> base 0x80 */
#define PSG_MIXER_BASE 0x80

static void psg_write(uint8_t reg, uint8_t val) {
    __asm__("di");
    PSG_REG = reg;
    PSG_DATA = val;
    __asm__("ei");
}

/* ============================================================
 * Note Index Table (1 byte per step, Period = 111861 / freq_hz)
 * ============================================================ */
enum {
    R_ = 0,  /* Rest */
    H_,      /* Hold previous note (tie/sustain) */
    E2, F2, FS2, G2, GS2, A2, AS2, B2,
    C3, CS3, D3, DS3, E3, F3, FS3, G3, GS3, A3, AS3, B3,
    C4, CS4, D4, DS4, E4, F4, FS4, G4, GS4, A4, AS4, B4,
    C5, CS5, D5, DS5, E5, F5, FS5, G5, GS5, A5, AS5, B5,
    C6, D6
};

static const uint16_t NOTE_P[] = {
    0, 0,
    1357, 1281, 1209, 1141, 1077, 1017, 960, 906,
    855, 807, 761, 719, 678, 640, 604, 570, 538, 508, 480, 453,
    427, 403, 380, 359, 339, 320, 302, 285, 269, 254, 240, 226,
    214, 202, 190, 179, 169, 160, 151, 142, 134, 127, 120, 113,
    107, 95
};

/* Keep raw periods for SFX */
#define P_B3  453
#define P_D4  380
#define P_F4  320
#define P_G4  285
#define P_A4  254
#define P_B4  226
#define P_C5  214
#define P_E5  169
#define P_G5  142
#define P_C6  107

typedef struct {
    uint8_t step_len;
    uint8_t len;
    const uint8_t *mel;  /* Ch.A: Main Melody */
    const uint8_t *harm; /* Ch.C: Harmony / Unison (yields to SFX) */
    const uint8_t *bas;  /* Ch.B: Bass / Drone */
} BgmTrack;

/* ------------------------------------------------------------
 * 0. Stage 01-04: Arcadia D Dorian (Original kept + Ch.C 3rd/5th harmony)
 * ------------------------------------------------------------ */
static const uint8_t PL1_MEL[32] = {
    D4, A4, F4, A4,  G4, E4, D4, R_,
    F4, C5, A4, C5,  B4, G4, A4, H_,
    D5, C5, A4, F4,  G4, A4, E4, C4,
    D4, F4, A4, G4,  E4, D4, D4, H_
};
static const uint8_t PL1_HARM[32] = {
    F4, D5, A4, D5,  B4, G4, F4, R_,
    A4, E5, C5, E5,  D5, B4, C5, H_,
    F5, E5, C5, A4,  B4, C5, G4, E4,
    F4, A4, D5, B4,  G4, F4, A4, H_
};
static const uint8_t PL1_BAS[32] = {
    D3, D3, R_, D3,  A3, A3, R_, A3,
    F3, F3, R_, F3,  G3, G3, A3, R_,
    D3, D3, F3, F3,  G3, G3, C4, C4,
    D3, D3, A3, A3,  D3, D3, D3, H_
};

/* ------------------------------------------------------------
 * 1. Stage 05-08: Egypt - Double Harmonic (D Eb F# G A Bb C#)
 *    Unison octave + 5th drone + long held exotic notes
 * ------------------------------------------------------------ */
static const uint8_t PL2_MEL[64] = {
    D4, H_, FS4, G4,   A4, H_, H_, R_,
    AS4, A4, G4, FS4,  DS4, H_, D4, R_,
    D5, H_, CS5, AS4,  A4, H_, G4, FS4,
    G4, A4, FS4, DS4,  D4, H_, H_, R_,

    A4, H_, AS4, CS5,  D5, H_, H_, R_,
    CS5, AS4, A4, G4,  FS4, H_, H_, R_,
    D5, CS5, AS4, A4,  G4, FS4, DS4, D4,
    FS4, G4, A4, CS5,  D5, H_, H_, R_
};
static const uint8_t PL2_HARM[64] = {
    D5, H_, R_, R_,    D5, H_, H_, R_,   /* Unison octave punch */
    G4, FS4, DS4, D4,  A3, H_, A3, R_,
    A4, H_, A4, G4,    FS4, H_, DS4, D4,
    DS4, FS4, D4, A3,  A3, H_, H_, R_,

    D4, H_, FS4, A4,   A4, H_, H_, R_,
    A4, G4, FS4, DS4,  D4, H_, H_, R_,
    A4, G4, FS4, DS4,  D4, D4, A3, A3,
    D4, DS4, FS4, A4,  A4, H_, H_, R_
};
static const uint8_t PL2_BAS[64] = {
    D3, R_, D3, A3,    D3, R_, A3, D3,
    G3, R_, D3, R_,    DS3, R_, D3, A2,
    D3, R_, A3, R_,    D3, R_, G3, D3,
    DS3, R_, D3, A2,   D3, R_, A2, R_,

    D3, A3, D3, A3,    D3, R_, A3, D3,
    A3, G3, FS3, DS3,  D3, R_, A2, R_,
    D3, R_, G3, R_,    DS3, R_, D3, R_,
    D3, R_, A3, R_,    D3, H_, R_, R_
};

/* ------------------------------------------------------------
 * 2. Stage 09-12: Japan - In-sen / Hirajoshi (D Eb G A Bb)
 *    Koto/Shakuhachi phrasing with 4th/5th & octave unison
 * ------------------------------------------------------------ */
static const uint8_t PL3_MEL[64] = {
    D5, H_, DS5, D5,   A4, H_, H_, R_,
    G4, A4, AS4, A4,   G4, DS4, D4, R_,
    D5, H_, G5, H_,    D5, AS4, A4, H_,
    G4, H_, DS4, D4,   D4, H_, H_, R_,

    A4, H_, AS4, D5,   DS5, D5, AS4, A4,
    G4, H_, A4, H_,    D5, H_, H_, R_,
    G5, H_, D5, AS4,   A4, G4, DS4, D4,
    G4, A4, D5, H_,    D5, H_, H_, R_
};
static const uint8_t PL3_HARM[64] = {
    A4, H_, R_, R_,    D4, H_, H_, R_,
    D4, DS4, G4, DS4,  D4, A3, A3, R_,
    A4, H_, D5, H_,    A4, G4, D4, H_,
    D4, H_, A3, A3,    A3, H_, H_, R_,

    D4, H_, G4, A4,    AS4, A4, G4, D4,
    D4, H_, DS4, H_,   A4, H_, H_, R_,
    D5, H_, A4, G4,    D4, D4, A3, A3,
    D4, DS4, A4, H_,   A4, H_, H_, R_
};
static const uint8_t PL3_BAS[64] = {
    D3, R_, R_, A3,    D3, R_, A3, R_,
    G3, R_, D3, R_,    DS3, R_, D3, R_,
    D3, R_, G3, R_,    D3, R_, A3, R_,
    G3, R_, DS3, R_,   D3, R_, A2, R_,

    D3, R_, G3, R_,    D3, R_, A3, R_,
    G3, R_, D3, R_,    D3, A3, D4, R_,
    G3, R_, D3, R_,    DS3, R_, D3, R_,
    G3, R_, A3, R_,    D3, H_, R_, R_
};

/* ------------------------------------------------------------
 * 3. Stage 13-16: Persia - Hijaz Kar / Desert Citadel (C Db E F G Ab B)
 *    Rich 3-voice chordal arpeggio + lyrical ornamentals
 * ------------------------------------------------------------ */
static const uint8_t PL4_MEL[64] = {
    C5, H_, B4, GS4,   G4, H_, F4, E4,
    F4, G4, GS4, G4,   F4, E4, CS4, C4,
    C5, H_, CS5, E5,   F5, E5, CS5, C5,
    B4, GS4, G4, F4,   E4, H_, H_, R_,

    G4, GS4, B4, C5,   CS5, H_, C5, GS4,
    G4, F4, E4, F4,    G4, H_, H_, R_,
    C5, B4, GS4, G4,   F4, E4, CS4, C4,
    E4, G4, B4, C5,    C5, H_, H_, R_
};
static const uint8_t PL4_HARM[64] = {
    G4, H_, G4, E4,    E4, H_, CS4, C4,
    CS4, E4, F4, E4,   CS4, C4, GS3, G3,
    G4, H_, GS4, C5,   CS5, C5, GS4, G4,
    G4, E4, E4, CS4,   C4, H_, H_, R_,

    E4, F4, G4, G4,    GS4, H_, G4, E4,
    E4, CS4, C4, CS4,  E4, H_, H_, R_,
    G4, G4, E4, E4,    CS4, C4, GS3, G3,
    C4, E4, G4, G4,    G4, H_, H_, R_
};
static const uint8_t PL4_BAS[64] = {
    C3, G3, C3, G3,    C3, G3, CS3, C3,
    F3, C4, F3, C4,    CS3, C3, G2, C3,
    C3, G3, E3, G3,    F3, E3, CS3, C3,
    G2, G3, C3, F3,    C3, G2, C3, R_,

    C3, F3, G3, C3,    CS3, GS3, C3, E3,
    C3, F3, C3, F3,    G3, D3, G2, R_,
    C3, G3, F3, E3,    CS3, C3, G2, C3,
    C3, G3, G2, C3,    C3, H_, R_, R_
};

/* ------------------------------------------------------------
 * 4. Stage 17-20: Celtic Highlands (G Dorian/Mixolydian 5th drone)
 * ------------------------------------------------------------ */
static const uint8_t PL5_MEL[64] = {
    G4, H_, A4, B4,    D5, H_, B4, A4,
    G4, E4, D4, E4,    G4, H_, H_, R_,
    G4, B4, D5, E5,    D5, H_, B4, G4,
    A4, H_, B4, A4,    G4, H_, H_, R_,

    F5, H_, D5, C5,    D5, H_, B4, G4,
    C5, B4, A4, G4,    A4, H_, D5, R_,
    G5, H_, E5, D5,    B4, A4, G4, E4,
    D4, G4, A4, B4,    G4, H_, H_, R_
};
static const uint8_t PL5_HARM[64] = {
    D4, H_, FS4, G4,   B4, H_, G4, FS4,
    D4, C4, B3, C4,    D4, H_, H_, R_,
    D4, G4, B4, C5,    B4, H_, G4, D4,
    FS4, H_, G4, FS4,  D4, H_, H_, R_,

    C5, H_, B4, A4,    B4, H_, G4, D4,
    G4, G4, FS4, D4,   FS4, H_, B4, R_,
    D5, H_, C5, B4,    G4, FS4, D4, C4,
    B3, D4, FS4, G4,   D4, H_, H_, R_
};
static const uint8_t PL5_BAS[64] = {
    G2, D3, G3, D3,    G2, D3, G3, D3,
    C3, G3, G2, C3,    G2, D3, G3, R_,
    G2, D3, G3, C3,    G2, D3, G3, D3,
    D3, A3, D3, A3,    G2, D3, G3, R_,

    F3, C4, G2, D3,    G2, D3, G3, D3,
    C3, G3, D3, A3,    D3, A3, D3, R_,
    G2, D3, C3, G3,    G2, D3, C3, G3,
    D3, G2, D3, A3,    G2, H_, R_, R_
};

/* ------------------------------------------------------------
 * 5. Stage 21-24: Final Citadel - Dramatic A Harmonic Minor 3-voice
 * ------------------------------------------------------------ */
static const uint8_t PL6_MEL[64] = {
    A4, H_, E5, H_,    F5, E5, D5, C5,
    B4, C5, D5, E5,    GS4, H_, H_, R_,
    A4, C5, E5, A5,    G5, F5, E5, D5,
    C5, B4, A4, GS4,   A4, H_, H_, R_,

    F5, H_, C5, A4,    D5, H_, B4, G4,
    E5, H_, C5, A4,    B4, GS4, E4, R_,
    A5, G5, F5, E5,    D5, C5, B4, GS4,
    A4, C5, E5, GS5,   A5, H_, H_, R_
};
static const uint8_t PL6_HARM[64] = {
    E4, H_, C5, H_,    D5, C5, B4, A4,
    GS4, A4, B4, C5,   E4, H_, H_, R_,
    E4, A4, C5, E5,    E5, D5, C5, B4,
    A4, GS4, E4, E4,   E4, H_, H_, R_,

    C5, H_, A4, F4,    B4, H_, G4, D4,
    C5, H_, A4, E4,    GS4, E4, B3, R_,
    E5, E5, D5, C5,    B4, A4, GS4, E4,
    E4, A4, C5, E5,    E5, H_, H_, R_
};
static const uint8_t PL6_BAS[64] = {
    A2, E3, A3, E3,    D3, A3, D3, A3,
    E3, A3, B3, E3,    E2, B2, E3, R_,
    A2, E3, A3, C4,    G3, D3, C3, G2,
    A2, E3, A3, E3,    A2, E3, A3, R_,

    F3, C4, F3, C4,    G3, D3, G3, D3,
    C3, G3, A2, E3,    E3, E2, E3, R_,
    A2, G2, F2, E2,    D3, A3, E3, E2,
    A2, E3, A3, E3,    A2, H_, R_, R_
};

/* ------------------------------------------------------------
 * 6. Stage 25-28: Nordic Fjord (E Dorian/Minor Heroic 5ths)
 * ------------------------------------------------------------ */
static const uint8_t PL7_MEL[64] = {
    E4, H_, B4, H_,    D5, CS5, B4, A4,
    G4, A4, B4, D5,    E5, H_, H_, R_,
    G5, H_, FS5, E5,   D5, H_, B4, A4,
    G4, FS4, E4, D4,   E4, H_, H_, R_,

    B4, H_, E5, H_,    FS5, E5, D5, B4,
    A4, H_, D5, H_,    E5, D5, B4, A4,
    G4, A4, B4, D5,    E5, FS5, G5, E5,
    D5, B4, A4, FS4,   E4, H_, H_, R_
};
static const uint8_t PL7_HARM[64] = {
    B3, H_, E4, H_,    G4, FS4, E4, D4,
    B3, D4, E4, G4,    B4, H_, H_, R_,
    B4, H_, B4, G4,    FS4, H_, E4, D4,
    B3, A3, B3, A3,    B3, H_, H_, R_,

    E4, H_, B4, H_,    D5, B4, G4, E4,
    D4, H_, A4, H_,    B4, A4, G4, D4,
    B3, D4, E4, G4,    B4, D5, B4, G4,
    FS4, E4, D4, B3,   B3, H_, H_, R_
};
static const uint8_t PL7_BAS[64] = {
    E3, B3, E3, B3,    D3, A3, D3, A3,
    G2, D3, G3, D3,    E3, B3, E3, R_,
    G3, D4, G3, D4,    D3, A3, D3, A3,
    G2, D3, E3, B2,    E3, B3, E3, R_,

    E3, B3, E3, B3,    G2, D3, G3, D3,
    D3, A3, D3, A3,    E3, B3, D3, A3,
    G2, D3, E3, B3,    G3, D4, E3, B3,
    D3, G3, A3, B3,    E3, H_, R_, R_
};

/* ------------------------------------------------------------
 * 7. Stage 29-32: Andalusia Fortress (E Phrygian Dominant)
 * ------------------------------------------------------------ */
static const uint8_t PL8_MEL[64] = {
    E4, F4, GS4, B4,   C5, H_, B4, GS4,
    A4, G4, F4, E4,    F4, G4, E4, R_,
    E5, D5, C5, B4,    C5, B4, A4, GS4,
    F4, E4, D4, F4,    E4, H_, H_, R_,

    A4, H_, C5, B4,    GS4, H_, B4, A4,
    G4, H_, F4, E4,    D4, F4, E4, R_,
    E4, GS4, B4, E5,   F5, E5, D5, C5,
    B4, GS4, F4, D4,   E4, H_, H_, R_
};
static const uint8_t PL8_HARM[64] = {
    B3, D4, E4, GS4,   A4, H_, GS4, E4,
    F4, E4, D4, B3,    D4, E4, B3, R_,
    GS4, F4, E4, D4,   E4, D4, C4, B3,
    D4, B3, A3, D4,    B3, H_, H_, R_,

    E4, H_, A4, GS4,   E4, H_, GS4, F4,
    E4, H_, D4, B3,    A3, D4, B3, R_,
    B3, E4, GS4, B4,   D5, C5, B4, A4,
    GS4, E4, D4, B3,   B3, H_, H_, R_
};
static const uint8_t PL8_BAS[64] = {
    E3, R_, E3, B2,    A2, E3, E3, B2,
    F2, C3, D3, E3,    D3, G2, E3, R_,
    E3, B2, A2, E3,    A2, E3, F2, E2,
    D3, E3, F2, D3,    E3, B2, E3, R_,

    A2, E3, A2, E3,    E3, B2, E3, B2,
    C3, G3, D3, E3,    F2, D3, E3, R_,
    E3, B2, E3, GS3,   D3, A3, G3, C3,
    E3, B2, D3, B2,    E3, H_, R_, R_
};

/* ------------------------------------------------------------
 * 8. Stage 33-36: True Final Abyss (D Harmonic Minor Finale)
 * ------------------------------------------------------------ */
static const uint8_t PL9_MEL[64] = {
    D5, H_, A4, F4,    E4, G4, CS5, H_,
    D5, E5, F5, G5,    A5, H_, H_, R_,
    AS5, A5, G5, F5,   E5, D5, CS5, A4,
    D5, F5, E5, CS5,   D5, H_, H_, R_,

    G5, H_, D5, AS4,   F5, H_, C5, A4,
    E5, H_, CS5, A4,   A5, H_, H_, R_,
    D5, CS5, D5, F5,   G5, F5, E5, D5,
    A4, D5, F5, E5,    D5, H_, H_, R_
};
static const uint8_t PL9_HARM[64] = {
    A4, H_, F4, D4,    CS4, E4, A4, H_,
    A4, CS5, D5, E5,   F5, H_, H_, R_,
    G5, F5, E5, D5,    CS5, A4, A4, E4,
    F4, A4, G4, E4,    F4, H_, H_, R_,

    D5, H_, AS4, G4,   C5, H_, A4, F4,
    CS5, H_, A4, E4,   F5, H_, H_, R_,
    A4, A4, A4, D5,    D5, D5, CS5, A4,
    F4, A4, D5, CS5,   A4, H_, H_, R_
};
static const uint8_t PL9_BAS[64] = {
    D3, A3, D3, A3,    A2, E3, A3, E3,
    D3, A3, D3, G3,    D3, A3, D4, R_,
    G3, D4, C3, G3,    A2, E3, A3, E3,
    D3, A3, A2, E3,    D3, A3, D3, R_,

    G2, D3, G3, D3,    F2, C3, F3, C3,
    A2, E3, A3, E3,    D3, A3, F3, D3,
    D3, A3, D3, A3,    G2, D3, A2, E3,
    D3, F3, G3, A3,    D3, H_, R_, R_
};

/* ------------------------------------------------------------
 * 9. Area 3 (Stage 13-18): China - Gong/Yo Pentatonic (D E F# A B)
 * ------------------------------------------------------------ */
static const uint8_t PL_CHINA_MEL[64] = {
    D5, H_, B4, A4,    FS4, A4, B4, D5,
    E5, H_, D5, B4,    A4, H_, H_, R_,
    FS5, H_, E5, D5,   B4, D5, E5, FS5,
    A5, H_, FS5, E5,   D5, H_, H_, R_,

    B4, D5, E5, FS5,   A5, H_, FS5, E5,
    D5, B4, A4, FS4,   E4, FS4, A4, R_,
    D5, E5, FS5, A5,   B5, A5, FS5, E5,
    D5, B4, A4, FS4,   D4, H_, H_, R_
};
static const uint8_t PL_CHINA_HARM[64] = {
    A4, H_, FS4, E4,   D4, E4, FS4, A4,
    B4, H_, A4, FS4,   E4, H_, H_, R_,
    D5, H_, B4, A4,    FS4, A4, B4, D5,
    E5, H_, D5, B4,    A4, H_, H_, R_,

    FS4, A4, B4, D5,   E5, H_, D5, B4,
    A4, FS4, E4, D4,   B3, D4, E4, R_,
    A4, B4, D5, E5,    FS5, E5, D5, B4,
    A4, FS4, E4, D4,   A3, H_, H_, R_
};
static const uint8_t PL_CHINA_BAS[64] = {
    D3, A3, D3, A3,    B2, FS3, B2, FS3,
    E3, B3, E3, B3,    A2, E3, A3, R_,
    D3, A3, D3, A3,    B2, FS3, G3, D3,
    A2, E3, A3, E3,    D3, A3, D3, R_,

    G2, D3, G3, D3,    FS2, CS3, FS3, CS3,
    B2, FS3, D3, A3,   E3, B3, A2, R_,
    D3, A3, D3, A3,    G2, D3, A2, E3,
    D3, G3, A3, E3,    D3, H_, R_, R_
};

/* ------------------------------------------------------------
 * Enemy Turn: Tense E Phrygian March (32 steps, Ch.A + Ch.B + Ch.C octave)
 * ------------------------------------------------------------ */
static const uint8_t EN_MEL[32] = {
    E4, F4, E4, R_,    GS4, F4, E4, R_,
    A4, AS4, A4, G4,   F4, E4, D4, R_,
    E4, G4, GS4, B4,   C5, B4, GS4, F4,
    E4, F4, D4, E4,    E4, R_, B3, R_
};
static const uint8_t EN_HARM[32] = {
    E3, F3, E3, R_,    E4, D4, B3, R_,
    E4, F4, E4, D4,    D4, B3, A3, R_,
    B3, E4, E4, GS4,   A4, GS4, E4, D4,
    B3, D4, A3, B3,    B3, R_, E3, R_
};
static const uint8_t EN_BAS[32] = {
    E3, R_, E3, E3,    F3, R_, E3, E3,
    A3, R_, G3, G3,    F3, E3, D3, R_,
    E3, E3, B2, B2,    C3, B2, F3, F3,
    E3, D3, B2, E3,    E3, R_, E3, R_
};

static const BgmTrack TRACKS[12] = {
    { 12, 32, PL1_MEL, PL1_HARM, PL1_BAS }, /* 0: BGM_PLAYER  (Arcadia D Dorian) */
    {  9, 32, EN_MEL,  EN_HARM,  EN_BAS  }, /* 1: BGM_ENEMY   (E Phrygian) */
    { 12, 32, PL1_MEL, PL1_HARM, PL1_BAS }, /* 2: BGM_NONE    (unused) */
    { 10, 64, PL2_MEL, PL2_HARM, PL2_BAS }, /* 3: BGM_PLAYER2 (Egypt) */
    { 10, 64, PL3_MEL, PL3_HARM, PL3_BAS }, /* 4: BGM_PLAYER3 (Japan) */
    {  9, 64, PL4_MEL, PL4_HARM, PL4_BAS }, /* 5: BGM_PLAYER4 (Persia) */
    { 10, 64, PL5_MEL, PL5_HARM, PL5_BAS }, /* 6: BGM_PLAYER5 (Celtic) */
    {  9, 64, PL6_MEL, PL6_HARM, PL6_BAS }, /* 7: BGM_PLAYER6 (Citadel) */
    { 10, 64, PL7_MEL, PL7_HARM, PL7_BAS }, /* 8: BGM_PLAYER7 (Nordic) */
    {  9, 64, PL8_MEL, PL8_HARM, PL8_BAS }, /* 9: BGM_PLAYER8 (Andalusia) */
    {  8, 64, PL9_MEL, PL9_HARM, PL9_BAS }, /* 10: BGM_PLAYER9 (Final Arcadia) */
    {  9, 64, PL_CHINA_MEL, PL_CHINA_HARM, PL_CHINA_BAS }, /* 11: BGM_CHINA (China) */
};

static uint8_t g_bgm_on = 1;
static uint8_t g_bgm_id = BGM_PLAYER;
static uint8_t g_bgm_step = 0;
static uint8_t g_bgm_tick = 0;
static uint8_t g_sfx_id = SFX_NONE;
static uint8_t g_sfx_tick = 0;
static uint8_t g_mel_note = R_;
static uint8_t g_harm_note = R_;
static uint8_t g_bas_note = R_;

void psg_init(void) {
    uint8_t r;
    for (r = 0; r < 14; r++) {
        if (r == 7) psg_write(7, PSG_MIXER_BASE | 0x3F);
        else psg_write(r, 0);
    }
    g_bgm_on = 1;
    g_bgm_id = BGM_PLAYER;
    g_bgm_step = 0;
    g_bgm_tick = 0;
    g_sfx_id = SFX_NONE;
    g_sfx_tick = 0;
    g_mel_note = R_;
    g_harm_note = R_;
    g_bas_note = R_;
}

void psg_set_bgm(uint8_t bgm_id) {
    if (g_bgm_id == bgm_id) return;
    g_bgm_id = bgm_id;
    g_bgm_step = 0;
    g_bgm_tick = 0;
    g_mel_note = R_;
    g_harm_note = R_;
    g_bas_note = R_;
    if (bgm_id == BGM_NONE) {
        psg_write(8, 0);
        psg_write(9, 0);
        if (g_sfx_id == SFX_NONE) psg_write(10, 0);
    }
}

void psg_toggle_bgm(void) {
    g_bgm_on = !g_bgm_on;
    if (!g_bgm_on) {
        psg_write(8, 0);
        psg_write(9, 0);
        if (g_sfx_id == SFX_NONE) psg_write(10, 0);
    }
}

void psg_play_sfx(uint8_t sfx_id) {
    g_sfx_id = sfx_id;
    g_sfx_tick = 0;
}

static void update_sfx(uint8_t *ch_c_noise) {
    uint16_t p = 0;
    uint8_t v = 0;
    *ch_c_noise = 0;

    if (g_sfx_id == SFX_NONE) return;

    if (g_sfx_id == SFX_CURSOR) {
        if (g_sfx_tick < 2) { p = 140; v = 9; }
        else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_SELECT) {
        if (g_sfx_tick < 3) { p = P_C5; v = 11; }
        else if (g_sfx_tick < 7) { p = P_E5; v = 10; }
        else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_MOVE) {
        if (g_sfx_tick < 6) { p = (uint16_t)(380 - g_sfx_tick * 30); v = 10; }
        else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_SWAP) {
        if (g_sfx_tick < 4) { p = P_G4; v = 11; }
        else if (g_sfx_tick < 8) { p = 190; v = 11; }
        else if (g_sfx_tick < 12) { p = P_G4; v = 9; }
        else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_EVOLVE) {
        if (g_sfx_tick < 5) { p = P_C5; v = 12; }
        else if (g_sfx_tick < 10) { p = P_E5; v = 12; }
        else if (g_sfx_tick < 15) { p = P_G5; v = 13; }
        else if (g_sfx_tick < 26) { p = P_C6; v = (uint8_t)(13 - ((g_sfx_tick - 15) >> 1)); }
        else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_HIT) {
        if (g_sfx_tick < 4) { p = 130; v = 14; }
        else if (g_sfx_tick < 14) {
            *ch_c_noise = 1;
            p = (uint16_t)(160 + (g_sfx_tick - 4) * 35);
            v = (uint8_t)(15 - (g_sfx_tick - 4));
        } else if (g_sfx_tick < 22) {
            p = 142;
            v = (uint8_t)(10 - (g_sfx_tick - 14));
        } else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_ALLY_DOWN) {
        if (g_sfx_tick < 8) {
            *ch_c_noise = 1;
            p = (uint16_t)(240 + g_sfx_tick * 40);
            v = 14;
        } else if (g_sfx_tick < 15) { p = P_F4; v = 12; }
        else if (g_sfx_tick < 22) { p = P_D4; v = 11; }
        else if (g_sfx_tick < 30) { p = P_B3; v = (uint8_t)(11 - (g_sfx_tick - 22)); }
        else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_GUARD) {
        if (g_sfx_tick < 8) { p = (g_sfx_tick & 1) ? 150 : 142; v = (uint8_t)(12 - g_sfx_tick); }
        else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_CLEAR) {
        if (g_sfx_tick < 6) { p = P_C5; v = 13; }
        else if (g_sfx_tick < 12) { p = P_E5; v = 13; }
        else if (g_sfx_tick < 18) { p = P_G5; v = 13; }
        else if (g_sfx_tick < 24) { p = P_B4; v = 12; }
        else if (g_sfx_tick < 48) { p = P_C6; v = (uint8_t)(14 - ((g_sfx_tick - 24) >> 2)); }
        else g_sfx_id = SFX_NONE;
    } else if (g_sfx_id == SFX_FAIL) {
        if (g_sfx_tick < 8) { p = P_A4; v = 11; }
        else if (g_sfx_tick < 16) { p = P_G4; v = 10; }
        else if (g_sfx_tick < 30) { p = P_D4; v = (uint8_t)(10 - ((g_sfx_tick - 16) >> 1)); }
        else g_sfx_id = SFX_NONE;
    } else {
        g_sfx_id = SFX_NONE;
    }

    if (g_sfx_id != SFX_NONE) {
        psg_write(4, (uint8_t)(p & 0xFF));
        psg_write(5, (uint8_t)((p >> 8) & 0x0F));
        psg_write(10, v);
        if (*ch_c_noise) psg_write(6, 14);
        g_sfx_tick++;
    } else {
        psg_write(10, 0);
    }
}

void psg_update(void) {
    uint8_t ch_c_noise = 0;
    uint8_t mixer;

    update_sfx(&ch_c_noise);

    if (g_bgm_on && g_bgm_id != BGM_NONE && g_sfx_id != SFX_CLEAR) {
        const BgmTrack *tr = &TRACKS[g_bgm_id];
        uint8_t m = tr->mel[g_bgm_step];
        uint8_t h = tr->harm[g_bgm_step];
        uint8_t b = tr->bas[g_bgm_step];

        if (g_bgm_tick == 0) {
            if (m == R_) {
                g_mel_note = R_;
                psg_write(8, 0);
            } else if (m != H_) {
                uint16_t p = NOTE_P[m];
                g_mel_note = m;
                psg_write(0, (uint8_t)(p & 0xFF));
                psg_write(1, (uint8_t)((p >> 8) & 0x0F));
                psg_write(8, 13);
            }

            if (b == R_) {
                g_bas_note = R_;
                psg_write(9, 0);
            } else if (b != H_) {
                uint16_t p = NOTE_P[b];
                g_bas_note = b;
                psg_write(2, (uint8_t)(p & 0xFF));
                psg_write(3, (uint8_t)((p >> 8) & 0x0F));
                psg_write(9, 10);
            }

            if (h == R_) {
                g_harm_note = R_;
                if (g_sfx_id == SFX_NONE) psg_write(10, 0);
            } else if (h != H_) {
                g_harm_note = h;
                if (g_sfx_id == SFX_NONE) {
                    uint16_t p = NOTE_P[h];
                    psg_write(4, (uint8_t)(p & 0xFF));
                    psg_write(5, (uint8_t)((p >> 8) & 0x0F));
                    psg_write(10, 9);
                }
            }
        } else {
            if (m != H_ && g_mel_note != R_ && g_bgm_tick > 3 && (g_bgm_tick & 1) == 0) {
                uint8_t v = (uint8_t)(13 - ((g_bgm_tick - 3) >> 1));
                if (v < 9) v = 9;
                psg_write(8, v);
            }
            if (b != H_ && g_bas_note != R_ && g_bgm_tick == (tr->step_len >> 1)) {
                psg_write(9, 7);
            }
            if (g_sfx_id == SFX_NONE && g_harm_note == R_) {
                psg_write(10, 0);
            }
        }

        g_bgm_tick++;
        if (g_bgm_tick >= tr->step_len) {
            g_bgm_tick = 0;
            g_bgm_step++;
            if (g_bgm_step >= tr->len) g_bgm_step = 0;
        }
    } else {
        psg_write(8, 0);
        psg_write(9, 0);
        if (g_sfx_id == SFX_NONE) psg_write(10, 0);
    }

    mixer = PSG_MIXER_BASE | 0x38;
    if (ch_c_noise) {
        mixer &= (uint8_t)~0x20;
    }
    psg_write(7, mixer);
}
