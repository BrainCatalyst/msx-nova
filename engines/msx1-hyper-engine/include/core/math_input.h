#ifndef MATH_INPUT_H
#define MATH_INPUT_H

#include <stdint.h>
#include "core/vdp_core.h"

/* 12.4 Fixed-Point Type */
typedef int16_t fx16_t;
#define INT_TO_FX(x)   ((fx16_t)((x) << 4))
#define FX_TO_INT(x)   ((int16_t)((x) >> 4))
#define FX_SUBPIXEL(x) ((uint8_t)((x) & 0x0F))

/* Input Button Bitmasks */
#define BTN_UP     0x01U
#define BTN_DOWN   0x02U
#define BTN_LEFT   0x04U
#define BTN_RIGHT  0x08U
#define BTN_A      0x10U /* Space / Z / Joy Fire A */
#define BTN_B      0x20U /* Shift / X / Joy Fire B */
#define BTN_F1     0x40U /* Return to Launcher */
#define BTN_F2     0x80U /* Toggle Scroll Step */

#define SYS_F3     0x01U /* Toggle CPU Meter */
#define SYS_F4     0x02U /* Toggle Air Control */

#define INPUT_BUFFER_FRAMES 4U

typedef struct {
    uint8_t held;
    uint8_t prev;
    uint8_t pressed;
    uint8_t released;
    uint8_t sys_held;
    uint8_t sys_prev;
    uint8_t sys_pressed;
    uint8_t buffer_timer[8]; /* 4F pre-input buffer per button */
    uint8_t reserved[113];
} InputState;

extern InputState AT_ADDR(0xC880) input;

extern const int8_t SIN_LUT64[64];
extern const uint8_t SCALE_LUT256[256];
#define COS_LUT64(idx) (SIN_LUT64[((idx) + 16) & 63])

void input_init(void);
void input_update(void);
uint8_t input_consume_buffer(uint8_t btn_bit);
uint8_t fast_rand8(void);

#endif /* MATH_INPUT_H */
