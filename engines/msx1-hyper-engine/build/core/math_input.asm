;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module math_input
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _input
	.globl _SCALE_LUT256
	.globl _SIN_LUT64
	.globl _input_init
	.globl _input_update
	.globl _input_consume_buffer
	.globl _fast_rand8
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
_PSG_REG_SEL	=	0x00a0
_PSG_REG_WR	=	0x00a1
_PSG_REG_RD	=	0x00a2
_PPI_PORT_B	=	0x00a9
_PPI_PORT_C	=	0x00aa
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_input	=	0xc880
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_rng_state:
	.ds 1
;--------------------------------------------------------
; absolute ram data
;--------------------------------------------------------
	.area _DABS (ABS)
	.area _DABS (ABS)
;--------------------------------------------------------
; global & static initialisations
;--------------------------------------------------------
	.area _HOME
	.area _GSINIT
	.area _GSFINAL
	.area _GSINIT
;--------------------------------------------------------
; Home
;--------------------------------------------------------
	.area _HOME
	.area _HOME
;--------------------------------------------------------
; code
;--------------------------------------------------------
	.area _CODE
;src/core/math_input.c:46: static uint8_t read_kbd_row(uint8_t row) {
;	---------------------------------
; Function read_kbd_row
; ---------------------------------
_read_kbd_row:
	ld	b, a
;src/core/math_input.c:48: PPI_PORT_C = (uint8_t)((c & 0xF0U) | (row & 0x0FU));
	in	a, (_PPI_PORT_C)
	and	a, #0xf0
	ld	c, a
	ld	a, b
	and	a, #0x0f
	or	a, c
	out	(_PPI_PORT_C), a
;src/core/math_input.c:49: return (uint8_t)(~PPI_PORT_B);
	in	a, (_PPI_PORT_B)
	cpl
;src/core/math_input.c:50: }
	ret
_SIN_LUT64:
	.db #0x00	;  0
	.db #0x0c	;  12
	.db #0x19	;  25
	.db #0x25	;  37
	.db #0x31	;  49	'1'
	.db #0x3c	;  60
	.db #0x47	;  71	'G'
	.db #0x51	;  81	'Q'
	.db #0x5a	;  90	'Z'
	.db #0x62	;  98	'b'
	.db #0x6a	;  106	'j'
	.db #0x70	;  112	'p'
	.db #0x75	;  117	'u'
	.db #0x7a	;  122	'z'
	.db #0x7d	;  125
	.db #0x7e	;  126
	.db #0x7f	;  127
	.db #0x7e	;  126
	.db #0x7d	;  125
	.db #0x7a	;  122	'z'
	.db #0x75	;  117	'u'
	.db #0x70	;  112	'p'
	.db #0x6a	;  106	'j'
	.db #0x62	;  98	'b'
	.db #0x5a	;  90	'Z'
	.db #0x51	;  81	'Q'
	.db #0x47	;  71	'G'
	.db #0x3c	;  60
	.db #0x31	;  49	'1'
	.db #0x25	;  37
	.db #0x19	;  25
	.db #0x0c	;  12
	.db #0x00	;  0
	.db #0xf4	; -12
	.db #0xe7	; -25
	.db #0xdb	; -37
	.db #0xcf	; -49
	.db #0xc4	; -60
	.db #0xb9	; -71
	.db #0xaf	; -81
	.db #0xa6	; -90
	.db #0x9e	; -98
	.db #0x96	; -106
	.db #0x90	; -112
	.db #0x8b	; -117
	.db #0x86	; -122
	.db #0x83	; -125
	.db #0x82	; -126
	.db #0x81	; -127
	.db #0x82	; -126
	.db #0x83	; -125
	.db #0x86	; -122
	.db #0x8b	; -117
	.db #0x90	; -112
	.db #0x96	; -106
	.db #0x9e	; -98
	.db #0xa6	; -90
	.db #0xaf	; -81
	.db #0xb9	; -71
	.db #0xc4	; -60
	.db #0xcf	; -49
	.db #0xdb	; -37
	.db #0xe7	; -25
	.db #0xf4	; -12
_SCALE_LUT256:
	.db #0x10	; 16
	.db #0x11	; 17
	.db #0x12	; 18
	.db #0x13	; 19
	.db #0x14	; 20
	.db #0x15	; 21
	.db #0x16	; 22
	.db #0x17	; 23
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x20	; 32
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x25	; 37
	.db #0x26	; 38
	.db #0x27	; 39
	.db #0x28	; 40
	.db #0x29	; 41
	.db #0x2a	; 42
	.db #0x2b	; 43
	.db #0x2c	; 44
	.db #0x2d	; 45
	.db #0x2e	; 46
	.db #0x2f	; 47
	.db #0x30	; 48	'0'
	.db #0x31	; 49	'1'
	.db #0x32	; 50	'2'
	.db #0x33	; 51	'3'
	.db #0x34	; 52	'4'
	.db #0x35	; 53	'5'
	.db #0x36	; 54	'6'
	.db #0x37	; 55	'7'
	.db #0x38	; 56	'8'
	.db #0x39	; 57	'9'
	.db #0x3a	; 58
	.db #0x3b	; 59
	.db #0x3c	; 60
	.db #0x3d	; 61
	.db #0x3e	; 62
	.db #0x3f	; 63
	.db #0x40	; 64
	.db #0x41	; 65	'A'
	.db #0x42	; 66	'B'
	.db #0x43	; 67	'C'
	.db #0x44	; 68	'D'
	.db #0x45	; 69	'E'
	.db #0x46	; 70	'F'
	.db #0x47	; 71	'G'
	.db #0x48	; 72	'H'
	.db #0x49	; 73	'I'
	.db #0x4a	; 74	'J'
	.db #0x4b	; 75	'K'
	.db #0x4c	; 76	'L'
	.db #0x4d	; 77	'M'
	.db #0x4e	; 78	'N'
	.db #0x4f	; 79	'O'
	.db #0x50	; 80	'P'
	.db #0x51	; 81	'Q'
	.db #0x52	; 82	'R'
	.db #0x53	; 83	'S'
	.db #0x54	; 84	'T'
	.db #0x55	; 85	'U'
	.db #0x56	; 86	'V'
	.db #0x57	; 87	'W'
	.db #0x58	; 88	'X'
	.db #0x59	; 89	'Y'
	.db #0x5a	; 90	'Z'
	.db #0x5b	; 91
	.db #0x5c	; 92
	.db #0x5d	; 93
	.db #0x5e	; 94
	.db #0x5f	; 95
	.db #0x60	; 96
	.db #0x61	; 97	'a'
	.db #0x62	; 98	'b'
	.db #0x63	; 99	'c'
	.db #0x64	; 100	'd'
	.db #0x65	; 101	'e'
	.db #0x66	; 102	'f'
	.db #0x67	; 103	'g'
	.db #0x68	; 104	'h'
	.db #0x69	; 105	'i'
	.db #0x6a	; 106	'j'
	.db #0x6b	; 107	'k'
	.db #0x6c	; 108	'l'
	.db #0x6d	; 109	'm'
	.db #0x6e	; 110	'n'
	.db #0x6f	; 111	'o'
	.db #0x70	; 112	'p'
	.db #0x71	; 113	'q'
	.db #0x72	; 114	'r'
	.db #0x73	; 115	's'
	.db #0x74	; 116	't'
	.db #0x75	; 117	'u'
	.db #0x76	; 118	'v'
	.db #0x77	; 119	'w'
	.db #0x78	; 120	'x'
	.db #0x79	; 121	'y'
	.db #0x7a	; 122	'z'
	.db #0x7b	; 123
	.db #0x7c	; 124
	.db #0x7d	; 125
	.db #0x7e	; 126
	.db #0x7f	; 127
	.db #0x80	; 128
	.db #0x81	; 129
	.db #0x82	; 130
	.db #0x83	; 131
	.db #0x84	; 132
	.db #0x85	; 133
	.db #0x86	; 134
	.db #0x87	; 135
	.db #0x88	; 136
	.db #0x89	; 137
	.db #0x8a	; 138
	.db #0x8b	; 139
	.db #0x8c	; 140
	.db #0x8d	; 141
	.db #0x8e	; 142
	.db #0x8f	; 143
	.db #0x90	; 144
	.db #0x91	; 145
	.db #0x92	; 146
	.db #0x93	; 147
	.db #0x94	; 148
	.db #0x95	; 149
	.db #0x96	; 150
	.db #0x97	; 151
	.db #0x98	; 152
	.db #0x99	; 153
	.db #0x9a	; 154
	.db #0x9b	; 155
	.db #0x9c	; 156
	.db #0x9d	; 157
	.db #0x9e	; 158
	.db #0x9f	; 159
	.db #0xa0	; 160
	.db #0xa1	; 161
	.db #0xa2	; 162
	.db #0xa3	; 163
	.db #0xa4	; 164
	.db #0xa5	; 165
	.db #0xa6	; 166
	.db #0xa7	; 167
	.db #0xa8	; 168
	.db #0xa9	; 169
	.db #0xaa	; 170
	.db #0xab	; 171
	.db #0xac	; 172
	.db #0xad	; 173
	.db #0xae	; 174
	.db #0xaf	; 175
	.db #0xb0	; 176
	.db #0xb1	; 177
	.db #0xb2	; 178
	.db #0xb3	; 179
	.db #0xb4	; 180
	.db #0xb5	; 181
	.db #0xb6	; 182
	.db #0xb7	; 183
	.db #0xb8	; 184
	.db #0xb9	; 185
	.db #0xba	; 186
	.db #0xbb	; 187
	.db #0xbc	; 188
	.db #0xbd	; 189
	.db #0xbe	; 190
	.db #0xbf	; 191
	.db #0xc0	; 192
	.db #0xc1	; 193
	.db #0xc2	; 194
	.db #0xc3	; 195
	.db #0xc4	; 196
	.db #0xc5	; 197
	.db #0xc6	; 198
	.db #0xc7	; 199
	.db #0xc8	; 200
	.db #0xc9	; 201
	.db #0xca	; 202
	.db #0xcb	; 203
	.db #0xcc	; 204
	.db #0xcd	; 205
	.db #0xce	; 206
	.db #0xcf	; 207
	.db #0xd0	; 208
	.db #0xd1	; 209
	.db #0xd2	; 210
	.db #0xd3	; 211
	.db #0xd4	; 212
	.db #0xd5	; 213
	.db #0xd6	; 214
	.db #0xd7	; 215
	.db #0xd8	; 216
	.db #0xd9	; 217
	.db #0xda	; 218
	.db #0xdb	; 219
	.db #0xdc	; 220
	.db #0xdd	; 221
	.db #0xde	; 222
	.db #0xdf	; 223
	.db #0xe0	; 224
	.db #0xe1	; 225
	.db #0xe2	; 226
	.db #0xe3	; 227
	.db #0xe4	; 228
	.db #0xe5	; 229
	.db #0xe6	; 230
	.db #0xe7	; 231
	.db #0xe8	; 232
	.db #0xe9	; 233
	.db #0xea	; 234
	.db #0xeb	; 235
	.db #0xec	; 236
	.db #0xed	; 237
	.db #0xee	; 238
	.db #0xef	; 239
	.db #0xf0	; 240
	.db #0xf1	; 241
	.db #0xf2	; 242
	.db #0xf3	; 243
	.db #0xf4	; 244
	.db #0xf5	; 245
	.db #0xf6	; 246
	.db #0xf7	; 247
	.db #0xf8	; 248
	.db #0xf9	; 249
	.db #0xfa	; 250
	.db #0xfb	; 251
	.db #0xfc	; 252
	.db #0xfd	; 253
	.db #0xfe	; 254
	.db #0xff	; 255
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
;src/core/math_input.c:52: static uint8_t read_joy1(void) {
;	---------------------------------
; Function read_joy1
; ---------------------------------
_read_joy1:
;src/core/math_input.c:53: PSG_REG_SEL = 15;
	ld	a, #0x0f
	out	(_PSG_REG_SEL), a
;src/core/math_input.c:54: PSG_REG_WR = 0x8F; /* Select Port 1 */
	ld	a, #0x8f
	out	(_PSG_REG_WR), a
;src/core/math_input.c:55: PSG_REG_SEL = 14;
	ld	a, #0x0e
	out	(_PSG_REG_SEL), a
;src/core/math_input.c:56: return (uint8_t)(~PSG_REG_RD);
	in	a, (_PSG_REG_RD)
	cpl
;src/core/math_input.c:57: }
	ret
;src/core/math_input.c:63: void input_init(void) {
;	---------------------------------
; Function input_init
; ---------------------------------
_input_init::
;src/core/math_input.c:65: input.held = 0;
	ld	hl, #_input+0
	ld	(hl), #0x00
;src/core/math_input.c:66: input.prev = 0;
	ld	hl, #_input+1
	ld	(hl), #0x00
;src/core/math_input.c:67: input.pressed = 0;
	ld	hl, #_input+2
	ld	(hl), #0x00
;src/core/math_input.c:68: input.released = 0;
	ld	hl, #_input+3
	ld	(hl), #0x00
;src/core/math_input.c:69: input.sys_held = 0;
	ld	hl, #_input+4
	ld	(hl), #0x00
;src/core/math_input.c:70: input.sys_prev = 0;
	ld	hl, #_input+5
	ld	(hl), #0x00
;src/core/math_input.c:71: input.sys_pressed = 0;
	ld	hl, #_input+6
	ld	(hl), #0x00
;src/core/math_input.c:72: for (i = 0; i < 8; i++) {
	ld	c, #0x00
00102$:
;src/core/math_input.c:73: input.buffer_timer[i] = 0;
	ld	hl, #(_input + 7)
	ld	b, #0x00
	add	hl, bc
	ld	(hl), #0x00
;src/core/math_input.c:72: for (i = 0; i < 8; i++) {
	inc	c
	ld	a, c
	sub	a, #0x08
	jr	c, 00102$
;src/core/math_input.c:75: }
	ret
;src/core/math_input.c:77: void input_update(void) {
;	---------------------------------
; Function input_update
; ---------------------------------
_input_update::
	call	___sdcc_enter_ix
	push	af
;src/core/math_input.c:78: uint8_t r8 = read_kbd_row(8); /* Space, Home, Ins, Del, Left, Up, Down, Right */
	ld	a, #0x08
	call	_read_kbd_row
	ld	l, a
;src/core/math_input.c:79: uint8_t r5 = read_kbd_row(5); /* X, Y, Z, ... */
	push	hl
	ld	a, #0x05
	call	_read_kbd_row
;src/core/math_input.c:80: uint8_t r6 = read_kbd_row(6); /* Shift, Ctrl, Graph, Caps, Code, F1, F2, F3 */
	ld	-2 (ix), a
	ld	a, #0x06
	call	_read_kbd_row
;src/core/math_input.c:81: uint8_t r7 = read_kbd_row(7); /* F4, F5, Esc, Tab, Stop, BS, Select, Return */
	ld	c, a
	push	bc
	ld	a, #0x07
	call	_read_kbd_row
	ld	-1 (ix), a
;src/core/math_input.c:82: uint8_t joy = read_joy1();
	call	_read_joy1
	pop	bc
	pop	hl
;src/core/math_input.c:83: uint8_t cur = 0;
;src/core/math_input.c:84: uint8_t sys = 0;
	ld	e, #0x00
	ld	b, e
;src/core/math_input.c:88: if ((r8 & 0x20U) || (joy & 0x01U)) cur |= BTN_UP;
	bit	5, l
	jr	nz, 00101$
	bit	0, a
	jr	z, 00102$
00101$:
	ld	e, #0x01
00102$:
;src/core/math_input.c:89: if ((r8 & 0x40U) || (joy & 0x02U)) cur |= BTN_DOWN;
	bit	6, l
	jr	nz, 00104$
	bit	1, a
	jr	z, 00105$
00104$:
	set	1, e
00105$:
;src/core/math_input.c:90: if ((r8 & 0x10U) || (joy & 0x04U)) cur |= BTN_LEFT;
	bit	4, l
	jr	nz, 00107$
	bit	2, a
	jr	z, 00108$
00107$:
	set	2, e
00108$:
;src/core/math_input.c:91: if ((r8 & 0x80U) || (joy & 0x08U)) cur |= BTN_RIGHT;
	bit	7, l
	jr	nz, 00110$
	bit	3, a
	jr	z, 00111$
00110$:
	set	3, e
00111$:
;src/core/math_input.c:92: if ((r8 & 0x01U) || (r5 & 0x80U) || (joy & 0x10U)) cur |= BTN_A; /* Space / Z / JoyA */
	bit	0, l
	jr	nz, 00113$
	bit	7, -2 (ix)
	jr	nz, 00113$
	bit	4, a
	jr	z, 00114$
00113$:
	set	4, e
00114$:
;src/core/math_input.c:93: if ((r6 & 0x01U) || (r5 & 0x20U) || (joy & 0x20U)) cur |= BTN_B; /* Shift / X / JoyB */
	bit	0, c
	jr	nz, 00117$
	bit	5, -2 (ix)
	jr	nz, 00117$
	bit	5, a
	jr	z, 00118$
00117$:
	set	5, e
00118$:
;src/core/math_input.c:94: if (r6 & 0x20U) cur |= BTN_F1;
	bit	5, c
	jr	z, 00122$
	set	6, e
00122$:
;src/core/math_input.c:95: if (r6 & 0x40U) cur |= BTN_F2;
	bit	6, c
	jr	z, 00124$
	set	7, e
00124$:
;src/core/math_input.c:96: if (r6 & 0x80U) sys |= SYS_F3;
	bit	7, c
	jr	z, 00126$
	ld	b, #0x01
00126$:
;src/core/math_input.c:97: if (r7 & 0x01U) sys |= SYS_F4;
	bit	0, -1 (ix)
	jr	z, 00128$
	set	1, b
00128$:
;src/core/math_input.c:99: input.prev = input.held;
	ld	a, (#_input + 0)
	ld	hl, #(_input + 1)
	ld	(hl), a
;src/core/math_input.c:100: input.held = cur;
	dec	hl
	ld	(hl), e
;src/core/math_input.c:101: input.pressed = (uint8_t)(cur & (uint8_t)(~input.prev));
	inc	hl
	inc	hl
	ld	a, (#(_input + 1) + 0)
	cpl
	and	a, e
	ld	(hl), a
;src/core/math_input.c:102: input.released = (uint8_t)(input.prev & (uint8_t)(~cur));
	ld	hl, #_input+1
	ld	c, (hl)
	ld	a, e
	cpl
	and	a, c
	ld	hl, #(_input + 3)
	ld	(hl), a
;src/core/math_input.c:104: input.sys_prev = input.sys_held;
	inc	hl
	inc	hl
	ld	a, (#(_input + 4) + 0)
	ld	(hl), a
;src/core/math_input.c:105: input.sys_held = sys;
	dec	hl
	ld	(hl), b
;src/core/math_input.c:106: input.sys_pressed = (uint8_t)(sys & (uint8_t)(~input.sys_prev));
	inc	hl
	inc	hl
	ld	a, (#(_input + 5) + 0)
	cpl
	and	a, b
	ld	(hl), a
;src/core/math_input.c:109: for (i = 0; i < 8; i++) {
	ld	c, #0x00
00135$:
;src/core/math_input.c:110: uint8_t mask = (uint8_t)(1U << i);
	ld	b, c
	ld	e, #0x01
	inc	b
	jr	00287$
00286$:
	sla	e
00287$:
	djnz	00286$
;src/core/math_input.c:111: if (input.pressed & mask) {
	ld	a, (#(_input + 2) + 0)
	and	a, e
	jr	z, 00132$
;src/core/math_input.c:112: input.buffer_timer[i] = INPUT_BUFFER_FRAMES;
	ld	hl, #(_input + 7)
	ld	b, #0x00
	add	hl, bc
	ld	(hl), #0x04
	jr	00136$
00132$:
;src/core/math_input.c:113: } else if (input.buffer_timer[i] > 0) {
	ld	l, c
	ld	h, #0x00
	ld	de, #(_input + 7)
	add	hl, de
	ld	a, (hl)
	or	a, a
	jr	z, 00136$
;src/core/math_input.c:114: input.buffer_timer[i]--;
	ld	hl, #(_input + 7)
	ld	b, #0x00
	add	hl, bc
	dec	(hl)
	ld	e, (hl)
00136$:
;src/core/math_input.c:109: for (i = 0; i < 8; i++) {
	inc	c
	ld	a, c
	sub	a, #0x08
	jr	c, 00135$
;src/core/math_input.c:117: }
	pop	af
	pop	ix
	ret
;src/core/math_input.c:119: uint8_t input_consume_buffer(uint8_t btn_bit) {
;	---------------------------------
; Function input_consume_buffer
; ---------------------------------
_input_consume_buffer::
	ld	e, a
;src/core/math_input.c:121: for (i = 0; i < 8; i++) {
	ld	c, #0x00
	ld	d, c
00106$:
;src/core/math_input.c:122: if (btn_bit == (uint8_t)(1U << i)) {
	ld	b, d
	ld	a, #0x01
	inc	b
	jr	00143$
00142$:
	add	a, a
00143$:
	djnz	00142$
	sub	a, e
	jr	nz, 00107$
;src/core/math_input.c:123: if (input.buffer_timer[i] > 0) {
	ld	hl, #(_input + 7)
	ld	b, #0x00
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jr	z, 00102$
;src/core/math_input.c:124: input.buffer_timer[i] = 0;
	ld	hl, #(_input + 7)
	ld	b, #0x00
	add	hl, bc
	ld	(hl), #0x00
;src/core/math_input.c:125: return 1;
	ld	a, #0x01
	ret
00102$:
;src/core/math_input.c:127: return 0;
	xor	a, a
	ret
00107$:
;src/core/math_input.c:121: for (i = 0; i < 8; i++) {
	inc	d
	ld	a,d
	ld	c,a
	sub	a, #0x08
	jr	c, 00106$
;src/core/math_input.c:130: return 0;
	xor	a, a
;src/core/math_input.c:131: }
	ret
;src/core/math_input.c:133: uint8_t fast_rand8(void) {
;	---------------------------------
; Function fast_rand8
; ---------------------------------
_fast_rand8::
;src/core/math_input.c:134: rng_state ^= (uint8_t)(rng_state << 3);
	ld	a, (_rng_state+0)
	add	a, a
	add	a, a
	add	a, a
	ld	c, a
	ld	a, (_rng_state+0)
	xor	a, c
;src/core/math_input.c:135: rng_state ^= (uint8_t)(rng_state >> 5);
	ld	(_rng_state+0), a
	rlca
	rlca
	rlca
	and	a, #0x07
	ld	hl, #_rng_state
	xor	a, (hl)
;src/core/math_input.c:136: rng_state ^= (uint8_t)(rng_state << 1);
	ld	(_rng_state+0), a
	add	a, a
	ld	c, a
	ld	a, (_rng_state+0)
	xor	a, c
;src/core/math_input.c:137: return rng_state;
	ld	(_rng_state+0), a
;src/core/math_input.c:138: }
	ret
	.area _CODE
	.area _INITIALIZER
__xinit__rng_state:
	.db #0x5a	; 90	'Z'
	.area _CABS (ABS)
