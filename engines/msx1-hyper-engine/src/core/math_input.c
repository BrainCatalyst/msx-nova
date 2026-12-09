#include "core/math_input.h"
#include "core/psg_driver.h"

InputState AT_ADDR(0xC880) input;

/* 64-step Sine LUT (amplitude +-127) */
const int8_t SIN_LUT64[64] = {
       0,   12,   25,   37,   49,   60,   71,   81,
      90,   98,  106,  112,  117,  122,  125,  126,
     127,  126,  125,  122,  117,  112,  106,   98,
      90,   81,   71,   60,   49,   37,   25,   12,
       0,  -12,  -25,  -37,  -49,  -60,  -71,  -81,
     -90,  -98, -106, -112, -117, -122, -125, -126,
    -127, -126, -125, -122, -117, -112, -106,  -98,
     -90,  -81,  -71,  -60,  -49,  -37,  -25,  -12
};

/* 256-step Perspective Scale LUT (z=0 far -> 16, z=255 near -> 255) */
const uint8_t SCALE_LUT256[256] = {
     16,  17,  18,  19,  20,  21,  22,  23,  24,  25,  26,  27,  28,  29,  30,  31,
     32,  33,  34,  35,  36,  37,  38,  39,  40,  41,  42,  43,  44,  45,  46,  47,
     48,  49,  50,  51,  52,  53,  54,  55,  56,  57,  58,  59,  60,  61,  62,  63,
     64,  65,  66,  67,  68,  69,  70,  71,  72,  73,  74,  75,  76,  77,  78,  79,
     80,  81,  82,  83,  84,  85,  86,  87,  88,  89,  90,  91,  92,  93,  94,  95,
     96,  97,  98,  99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111,
    112, 113, 114, 115, 116, 117, 118, 119, 120, 121, 122, 123, 124, 125, 126, 127,
    128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143,
    144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159,
    160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173, 174, 175,
    176, 177, 178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 188, 189, 190, 191,
    192, 193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207,
    208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223,
    224, 225, 226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239,
    240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 251, 252, 253, 254, 255
};

static uint8_t rng_state = 0x5A;

#ifdef __SDCC
__sfr __at(0xA0) PSG_REG_SEL;
__sfr __at(0xA1) PSG_REG_WR;
__sfr __at(0xA2) PSG_REG_RD;
__sfr __at(0xA9) PPI_PORT_B;
__sfr __at(0xAA) PPI_PORT_C;

static uint8_t read_kbd_row(uint8_t row) {
    uint8_t c = PPI_PORT_C;
    PPI_PORT_C = (uint8_t)((c & 0xF0U) | (row & 0x0FU));
    return (uint8_t)(~PPI_PORT_B);
}

static uint8_t read_joy1(void) {
    PSG_REG_SEL = 15;
    PSG_REG_WR = 0x8F; /* Select Port 1 */
    PSG_REG_SEL = 14;
    return (uint8_t)(~PSG_REG_RD);
}
#else
static uint8_t read_kbd_row(uint8_t row) { (void)row; return 0; }
static uint8_t read_joy1(void) { return 0; }
#endif

void input_init(void) {
    uint8_t i;
    input.held = 0;
    input.prev = 0;
    input.pressed = 0;
    input.released = 0;
    input.sys_held = 0;
    input.sys_prev = 0;
    input.sys_pressed = 0;
    for (i = 0; i < 8; i++) {
        input.buffer_timer[i] = 0;
    }
}

void input_update(void) {
    uint8_t r8 = read_kbd_row(8); /* Space, Home, Ins, Del, Left, Up, Down, Right */
    uint8_t r5 = read_kbd_row(5); /* X, Y, Z, ... */
    uint8_t r6 = read_kbd_row(6); /* Shift, Ctrl, Graph, Caps, Code, F1, F2, F3 */
    uint8_t r7 = read_kbd_row(7); /* F4, F5, Esc, Tab, Stop, BS, Select, Return */
    uint8_t joy = read_joy1();
    uint8_t cur = 0;
    uint8_t sys = 0;
    uint8_t i;

    /* Row 8: bit0=SPC, bit4=LEFT, bit5=UP, bit6=DOWN, bit7=RIGHT */
    if ((r8 & 0x20U) || (joy & 0x01U)) cur |= BTN_UP;
    if ((r8 & 0x40U) || (joy & 0x02U)) cur |= BTN_DOWN;
    if ((r8 & 0x10U) || (joy & 0x04U)) cur |= BTN_LEFT;
    if ((r8 & 0x80U) || (joy & 0x08U)) cur |= BTN_RIGHT;
    if ((r8 & 0x01U) || (r5 & 0x80U) || (joy & 0x10U)) cur |= BTN_A; /* Space / Z / JoyA */
    if ((r6 & 0x01U) || (r5 & 0x20U) || (joy & 0x20U)) cur |= BTN_B; /* Shift / X / JoyB */
    if (r6 & 0x20U) cur |= BTN_F1;
    if (r6 & 0x40U) cur |= BTN_F2;
    if (r6 & 0x80U) sys |= SYS_F3;
    if (r7 & 0x01U) sys |= SYS_F4;

    input.prev = input.held;
    input.held = cur;
    input.pressed = (uint8_t)(cur & (uint8_t)(~input.prev));
    input.released = (uint8_t)(input.prev & (uint8_t)(~cur));

    input.sys_prev = input.sys_held;
    input.sys_held = sys;
    input.sys_pressed = (uint8_t)(sys & (uint8_t)(~input.sys_prev));

    /* Update 4-frame pre-input buffer timers */
    for (i = 0; i < 8; i++) {
        uint8_t mask = (uint8_t)(1U << i);
        if (input.pressed & mask) {
            input.buffer_timer[i] = INPUT_BUFFER_FRAMES;
        } else if (input.buffer_timer[i] > 0) {
            input.buffer_timer[i]--;
        }
    }
}

uint8_t input_consume_buffer(uint8_t btn_bit) {
    uint8_t i;
    for (i = 0; i < 8; i++) {
        if (btn_bit == (uint8_t)(1U << i)) {
            if (input.buffer_timer[i] > 0) {
                input.buffer_timer[i] = 0;
                return 1;
            }
            return 0;
        }
    }
    return 0;
}

uint8_t fast_rand8(void) {
    rng_state ^= (uint8_t)(rng_state << 3);
    rng_state ^= (uint8_t)(rng_state >> 5);
    rng_state ^= (uint8_t)(rng_state << 1);
    return rng_state;
}
