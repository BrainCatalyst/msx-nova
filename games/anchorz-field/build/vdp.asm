;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module vdp
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _vdp_wait_cmd
	.globl _vdp_wait_vsync
	.globl _vdp_init_screen5
	.globl _vdp_set_palette
	.globl _vdp_set_vram_write
	.globl _vdp_write_bytes
	.globl _vdp_pset
	.globl _vdp_hmmv
	.globl _vdp_hmmm
	.globl _vdp_line
	.globl _vdp_rect_box
	.globl _vdp_draw_char
	.globl _vdp_draw_text
	.globl _vdp_draw_u8_2d
	.globl _input_stick
	.globl _input_trig_a
	.globl _input_trig_b
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
_VDP_DATA	=	0x0098
_VDP_CTRL	=	0x0099
_VDP_PAL	=	0x009a
_VDP_IND	=	0x009b
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_vdp_otir_src:
	.ds 2
_vdp_otir_cnt:
	.ds 1
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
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
;src/vdp.c:10: static inline void vdp_write_reg(uint8_t reg, uint8_t val) {
;	---------------------------------
; Function vdp_write_reg
; ---------------------------------
_vdp_write_reg:
	ld	c, a
	ld	a, l
;src/vdp.c:11: __asm__("di");
	di
;src/vdp.c:12: VDP_CTRL = val;
	out	(_VDP_CTRL), a
;src/vdp.c:13: VDP_CTRL = (uint8_t)(0x80 | reg);
	ld	a, c
	or	a, #0x80
	out	(_VDP_CTRL), a
;src/vdp.c:14: __asm__("ei");
	ei
;src/vdp.c:15: }
	ret
;src/vdp.c:17: static uint8_t vdp_read_status(uint8_t sreg) {
;	---------------------------------
; Function vdp_read_status
; ---------------------------------
_vdp_read_status:
;src/vdp.c:19: __asm__("di");
	di
;src/vdp.c:20: VDP_CTRL = sreg;
	out	(_VDP_CTRL), a
;src/vdp.c:21: VDP_CTRL = 0x8F; /* R#15 = status register select */
	ld	a, #0x8f
	out	(_VDP_CTRL), a
;src/vdp.c:22: st = VDP_CTRL;
	in	a, (_VDP_CTRL)
	ld	c, a
;src/vdp.c:23: VDP_CTRL = 0;
	ld	a, #0x00
	out	(_VDP_CTRL), a
;src/vdp.c:24: VDP_CTRL = 0x8F; /* Restore S#0 for BIOS interrupt handler */
	ld	a, #0x8f
	out	(_VDP_CTRL), a
;src/vdp.c:25: __asm__("ei");
	ei
;src/vdp.c:26: return st;
	ld	a, c
;src/vdp.c:27: }
	ret
;src/vdp.c:29: void vdp_wait_cmd(void) {
;	---------------------------------
; Function vdp_wait_cmd
; ---------------------------------
_vdp_wait_cmd::
;src/vdp.c:30: while (vdp_read_status(2) & 0x01) {
00101$:
	ld	a, #0x02
	call	_vdp_read_status
	rrca
	jr	c, 00101$
;src/vdp.c:33: }
	ret
;src/vdp.c:35: void vdp_wait_vsync(void) {
;	---------------------------------
; Function vdp_wait_vsync
; ---------------------------------
_vdp_wait_vsync::
;src/vdp.c:37: uint8_t cur = *jiffy;
	ld	hl, #0xfc9e
	ld	c, (hl)
;src/vdp.c:38: while (*jiffy == cur) {
00101$:
	ld	a, (#0xfc9e)
	sub	a, c
	ret	nz
;src/vdp.c:39: __asm__("halt");
	halt
;src/vdp.c:41: }
	jr	00101$
;src/vdp.c:43: void vdp_init_screen5(void) {
;	---------------------------------
; Function vdp_init_screen5
; ---------------------------------
_vdp_init_screen5::
;src/vdp.c:48: __endasm;
	ld a, #5
	call 0x005F
;src/vdp.c:11: __asm__("di");
	di
;src/vdp.c:12: VDP_CTRL = val;
	ld	a, #0x1f
	out	(_VDP_CTRL), a
;src/vdp.c:13: VDP_CTRL = (uint8_t)(0x80 | reg);
	ld	a, #0x82
	out	(_VDP_CTRL), a
;src/vdp.c:14: __asm__("ei");
	ei
;src/vdp.c:11: __asm__("di");
	di
;src/vdp.c:12: VDP_CTRL = val;
	ld	a, #0x01
	out	(_VDP_CTRL), a
;src/vdp.c:13: VDP_CTRL = (uint8_t)(0x80 | reg);
	ld	a, #0x87
	out	(_VDP_CTRL), a
;src/vdp.c:14: __asm__("ei");
	ei
;src/vdp.c:11: __asm__("di");
	di
;src/vdp.c:12: VDP_CTRL = val;
	ld	a, #0x2a
	out	(_VDP_CTRL), a
;src/vdp.c:13: VDP_CTRL = (uint8_t)(0x80 | reg);
	ld	a, #0x88
	out	(_VDP_CTRL), a
;src/vdp.c:14: __asm__("ei");
	ei
;src/vdp.c:11: __asm__("di");
	di
;src/vdp.c:12: VDP_CTRL = val;
	ld	a, #0x80
	out	(_VDP_CTRL), a
;src/vdp.c:13: VDP_CTRL = (uint8_t)(0x80 | reg);
	ld	a, #0x89
	out	(_VDP_CTRL), a
;src/vdp.c:14: __asm__("ei");
	ei
;src/vdp.c:53: vdp_write_reg(9, 0x80); /* 212 lines, NTSC 60Hz */
;src/vdp.c:54: }
	ret
;src/vdp.c:56: void vdp_set_palette(const uint8_t *pal32) {
;	---------------------------------
; Function vdp_set_palette
; ---------------------------------
_vdp_set_palette::
	ex	de, hl
;src/vdp.c:58: __asm__("di");
	di
;src/vdp.c:59: VDP_CTRL = 0;
	xor	a, a
	out	(_VDP_CTRL), a
;src/vdp.c:60: VDP_CTRL = 0x90; /* R#16 = palette index 0 */
	ld	a, #0x90
	out	(_VDP_CTRL), a
;src/vdp.c:61: for (i = 0; i < 32; i++) {
	ld	c, #0x00
00102$:
;src/vdp.c:62: VDP_PAL = pal32[i];
	ld	l, c
	ld	h, #0x00
	add	hl, de
	ld	a, (hl)
	out	(_VDP_PAL), a
;src/vdp.c:61: for (i = 0; i < 32; i++) {
	inc	c
	ld	a, c
	sub	a, #0x20
	jr	c, 00102$
;src/vdp.c:64: __asm__("ei");
	ei
;src/vdp.c:65: }
	ret
;src/vdp.c:68: void vdp_set_vram_write(uint16_t x_even, uint16_t y) {
;	---------------------------------
; Function vdp_set_vram_write
; ---------------------------------
_vdp_set_vram_write::
	ld	b, e
;src/vdp.c:69: uint16_t addr = (y << 7) + (x_even >> 1);
	xor	a, a
	rr	d
	rr	b
	rra
	ld	c, a
	srl	h
	rr	l
	add	hl, bc
;src/vdp.c:70: uint8_t hi3 = (uint8_t)((addr >> 14) & 0x03);
	ld	a, h
	rlca
	rlca
	and	a, #0x3
	ld	c, a
;src/vdp.c:71: uint8_t lo  = (uint8_t)(addr & 0xFF);
	ld	e, l
;src/vdp.c:72: uint8_t mid = (uint8_t)(((addr >> 8) & 0x3F) | 0x40); /* Write bit */
	ld	a, h
	and	a, #0x3f
	or	a, #0x40
	ld	b, a
;src/vdp.c:73: vdp_wait_cmd();
	push	bc
	push	de
	call	_vdp_wait_cmd
	pop	de
	pop	bc
;src/vdp.c:74: __asm__("di");
	di
;src/vdp.c:75: VDP_CTRL = hi3;
	ld	a, c
	out	(_VDP_CTRL), a
;src/vdp.c:76: VDP_CTRL = 0x8E; /* R#14 = A16..A14 */
	ld	a, #0x8e
	out	(_VDP_CTRL), a
;src/vdp.c:77: VDP_CTRL = lo;
	ld	a, e
	out	(_VDP_CTRL), a
;src/vdp.c:78: VDP_CTRL = mid;
	ld	a, b
	out	(_VDP_CTRL), a
;src/vdp.c:79: __asm__("ei");
	ei
;src/vdp.c:80: }
	ret
;src/vdp.c:90: void vdp_write_bytes(const uint8_t *src, uint8_t count) {
;	---------------------------------
; Function vdp_write_bytes
; ---------------------------------
_vdp_write_bytes::
;src/vdp.c:91: if (count == 0) return;
	ld	iy, #2
	add	iy, sp
	ld	a, 0 (iy)
	or	a, a
	jr	z, 00103$
;src/vdp.c:92: vdp_otir_src = src;
	ld	(_vdp_otir_src), hl
;src/vdp.c:93: vdp_otir_cnt = count;
	ld	iy, #2
	add	iy, sp
	ld	a, 0 (iy)
	ld	hl, #_vdp_otir_cnt
	ld	(hl), a
;src/vdp.c:102: __endasm;
	di
	ld hl, (_vdp_otir_src)
	ld a, (_vdp_otir_cnt)
	ld b, a
	ld c, #0x98
	otir
	ei
00103$:
;src/vdp.c:103: }
	pop	hl
	inc	sp
	jp	(hl)
;src/vdp.c:105: void vdp_pset(uint16_t x, uint16_t y, uint8_t color) {
;	---------------------------------
; Function vdp_pset
; ---------------------------------
_vdp_pset::
	push	ix
	ld	ix,	#0
	add	ix, sp
;src/vdp.c:106: if (x >= 256 || y >= 512) return;
	ld	c, l
	ld	b, h
	ld	a, b
	sub	a, #0x01
	jr	nc, 00104$
	ld	c, e
	ld	b, d
	ld	a, b
	sub	a, #0x02
	jr	nc, 00104$
;src/vdp.c:107: vdp_wait_cmd();
	push	hl
	push	de
	call	_vdp_wait_cmd
	pop	de
	pop	hl
;src/vdp.c:108: __asm__("di");
	di
;src/vdp.c:109: VDP_CTRL = 36;
	ld	a, #0x24
	out	(_VDP_CTRL), a
;src/vdp.c:110: VDP_CTRL = 0x91;
	ld	a, #0x91
	out	(_VDP_CTRL), a
;src/vdp.c:111: VDP_IND = (uint8_t)(x & 0xFF);
	ld	a, l
	out	(_VDP_IND), a
;src/vdp.c:112: VDP_IND = (uint8_t)(x >> 8);
	ld	a, h
	out	(_VDP_IND), a
;src/vdp.c:113: VDP_IND = (uint8_t)(y & 0xFF);
	ld	a, e
	out	(_VDP_IND), a
;src/vdp.c:114: VDP_IND = (uint8_t)(y >> 8);
	ld	a, d
	out	(_VDP_IND), a
;src/vdp.c:115: VDP_CTRL = 44;
	ld	a, #0x2c
	out	(_VDP_CTRL), a
;src/vdp.c:116: VDP_CTRL = 0x91;
	ld	a, #0x91
	out	(_VDP_CTRL), a
;src/vdp.c:117: VDP_IND = color & 0x0F;
	ld	a, 4 (ix)
	and	a, #0x0f
	out	(_VDP_IND), a
;src/vdp.c:118: VDP_IND = 0x00;
	ld	a, #0x00
	out	(_VDP_IND), a
;src/vdp.c:119: VDP_IND = 0x50; /* PSET (IMP) */
	ld	a, #0x50
	out	(_VDP_IND), a
;src/vdp.c:120: __asm__("ei");
	ei
00104$:
;src/vdp.c:121: }
	pop	ix
	pop	hl
	inc	sp
	jp	(hl)
;src/vdp.c:123: void vdp_hmmv(uint16_t x, uint16_t y, uint16_t w, uint16_t h, uint8_t color) {
;	---------------------------------
; Function vdp_hmmv
; ---------------------------------
_vdp_hmmv::
	push	ix
	ld	ix,	#0
	add	ix, sp
;src/vdp.c:124: if (w == 0 || h == 0) return;
	ld	a, 5 (ix)
	or	a, 4 (ix)
	jr	z, 00104$
	ld	a, 7 (ix)
	or	a, 6 (ix)
	jr	z, 00104$
;src/vdp.c:125: vdp_wait_cmd();
	push	hl
	push	de
	call	_vdp_wait_cmd
	pop	de
	pop	hl
;src/vdp.c:126: __asm__("di");
	di
;src/vdp.c:127: VDP_CTRL = 36;
	ld	a, #0x24
	out	(_VDP_CTRL), a
;src/vdp.c:128: VDP_CTRL = 0x91;
	ld	a, #0x91
	out	(_VDP_CTRL), a
;src/vdp.c:129: VDP_IND = (uint8_t)(x & 0xFF);
	ld	a, l
	out	(_VDP_IND), a
;src/vdp.c:130: VDP_IND = (uint8_t)(x >> 8);
	ld	a, h
	out	(_VDP_IND), a
;src/vdp.c:131: VDP_IND = (uint8_t)(y & 0xFF);
	ld	a, e
	out	(_VDP_IND), a
;src/vdp.c:132: VDP_IND = (uint8_t)(y >> 8);
	ld	a, d
	out	(_VDP_IND), a
;src/vdp.c:133: VDP_IND = (uint8_t)(w & 0xFF);
	ld	a, 4 (ix)
	out	(_VDP_IND), a
;src/vdp.c:134: VDP_IND = (uint8_t)(w >> 8);
	ld	a, 5 (ix)
	out	(_VDP_IND), a
;src/vdp.c:135: VDP_IND = (uint8_t)(h & 0xFF);
	ld	a, 6 (ix)
	out	(_VDP_IND), a
;src/vdp.c:136: VDP_IND = (uint8_t)(h >> 8);
	ld	a, 7 (ix)
	out	(_VDP_IND), a
;src/vdp.c:137: VDP_IND = color & 0x0F;
	ld	a, 8 (ix)
	and	a, #0x0f
	out	(_VDP_IND), a
;src/vdp.c:138: VDP_IND = 0x00;
	ld	a, #0x00
	out	(_VDP_IND), a
;src/vdp.c:139: VDP_IND = 0x80; /* LMMV (IMP): exact 1px precision */
	ld	a, #0x80
	out	(_VDP_IND), a
;src/vdp.c:140: __asm__("ei");
	ei
00104$:
;src/vdp.c:141: }
	pop	ix
	pop	hl
	pop	af
	pop	af
	inc	sp
	jp	(hl)
;src/vdp.c:143: void vdp_hmmm(uint16_t sx, uint16_t sy, uint16_t dx, uint16_t dy, uint16_t w, uint16_t h) {
;	---------------------------------
; Function vdp_hmmm
; ---------------------------------
_vdp_hmmm::
	push	ix
	ld	ix,	#0
	add	ix, sp
;src/vdp.c:144: if (w == 0 || h == 0) return;
	ld	a, 9 (ix)
	or	a, 8 (ix)
	jr	z, 00104$
	ld	a, 11 (ix)
	or	a, 10 (ix)
	jr	z, 00104$
;src/vdp.c:145: vdp_wait_cmd();
	push	hl
	push	de
	call	_vdp_wait_cmd
	pop	de
	pop	hl
;src/vdp.c:146: __asm__("di");
	di
;src/vdp.c:147: VDP_CTRL = 32;
	ld	a, #0x20
	out	(_VDP_CTRL), a
;src/vdp.c:148: VDP_CTRL = 0x91;
	ld	a, #0x91
	out	(_VDP_CTRL), a
;src/vdp.c:149: VDP_IND = (uint8_t)(sx & 0xFF);
	ld	a, l
	out	(_VDP_IND), a
;src/vdp.c:150: VDP_IND = (uint8_t)(sx >> 8);
	ld	a, h
	out	(_VDP_IND), a
;src/vdp.c:151: VDP_IND = (uint8_t)(sy & 0xFF);
	ld	a, e
	out	(_VDP_IND), a
;src/vdp.c:152: VDP_IND = (uint8_t)(sy >> 8);
	ld	a, d
	out	(_VDP_IND), a
;src/vdp.c:153: VDP_IND = (uint8_t)(dx & 0xFF);
	ld	a, 4 (ix)
	out	(_VDP_IND), a
;src/vdp.c:154: VDP_IND = (uint8_t)(dx >> 8);
	ld	a, 5 (ix)
	out	(_VDP_IND), a
;src/vdp.c:155: VDP_IND = (uint8_t)(dy & 0xFF);
	ld	a, 6 (ix)
	out	(_VDP_IND), a
;src/vdp.c:156: VDP_IND = (uint8_t)(dy >> 8);
	ld	a, 7 (ix)
	out	(_VDP_IND), a
;src/vdp.c:157: VDP_IND = (uint8_t)(w & 0xFF);
	ld	a, 8 (ix)
	out	(_VDP_IND), a
;src/vdp.c:158: VDP_IND = (uint8_t)(w >> 8);
	ld	a, 9 (ix)
	out	(_VDP_IND), a
;src/vdp.c:159: VDP_IND = (uint8_t)(h & 0xFF);
	ld	a, 10 (ix)
	out	(_VDP_IND), a
;src/vdp.c:160: VDP_IND = (uint8_t)(h >> 8);
	ld	a, 11 (ix)
	out	(_VDP_IND), a
;src/vdp.c:161: VDP_IND = 0x00;
	ld	a, #0x00
	out	(_VDP_IND), a
;src/vdp.c:162: VDP_IND = 0x00;
	ld	a, #0x00
	out	(_VDP_IND), a
;src/vdp.c:163: VDP_IND = 0xD0; /* HMMM */
	ld	a, #0xd0
	out	(_VDP_IND), a
;src/vdp.c:164: __asm__("ei");
	ei
00104$:
;src/vdp.c:165: }
	pop	ix
	pop	hl
	pop	af
	pop	af
	pop	af
	pop	af
	jp	(hl)
;src/vdp.c:167: void vdp_line(int16_t x0, int16_t y0, int16_t x1, int16_t y1, uint8_t color) {
;	---------------------------------
; Function vdp_line
; ---------------------------------
_vdp_line::
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	push	af
	push	af
	dec	sp
	ld	c, l
	ld	b, h
	ld	-3 (ix), e
	ld	-2 (ix), d
;src/vdp.c:168: int16_t dx = x1 - x0;
	ld	a, 4 (ix)
	sub	a, c
	ld	e, a
	ld	a, 5 (ix)
	sbc	a, b
	ld	d, a
;src/vdp.c:169: int16_t dy = y1 - y0;
	ld	a, 6 (ix)
	sub	a, -3 (ix)
	ld	-7 (ix), a
	ld	a, 7 (ix)
	sbc	a, -2 (ix)
	ld	-6 (ix), a
;src/vdp.c:170: uint8_t arg = 0;
	ld	-1 (ix), #0x00
;src/vdp.c:173: if (dx < 0) {
	ld	l, e
	ld	h, d
	bit	7, h
	jr	z, 00102$
;src/vdp.c:174: adx = (uint16_t)(-dx);
	xor	a, a
	sub	a, e
	ld	e, a
	sbc	a, a
	sub	a, d
	ld	-5 (ix), e
	ld	-4 (ix), a
;src/vdp.c:175: arg |= 0x04;
	ld	-1 (ix), #0x04
	jr	00103$
00102$:
;src/vdp.c:177: adx = (uint16_t)dx;
	ld	-5 (ix), e
	ld	-4 (ix), d
00103$:
;src/vdp.c:179: if (dy < 0) {
	pop	de
	push	de
	bit	7, d
	jr	z, 00105$
;src/vdp.c:180: ady = (uint16_t)(-dy);
	xor	a, a
	sub	a, -7 (ix)
	ld	e, a
	sbc	a, a
	sub	a, -6 (ix)
	ld	d, a
;src/vdp.c:181: arg |= 0x08;
	set	3, -1 (ix)
	jr	00106$
00105$:
;src/vdp.c:183: ady = (uint16_t)dy;
	pop	de
	push	de
00106$:
;src/vdp.c:186: if (adx >= ady) {
	ld	a, -5 (ix)
	sub	a, e
	ld	a, -4 (ix)
	sbc	a, d
	jr	c, 00108$
;src/vdp.c:187: maj = adx;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;src/vdp.c:188: min = ady;
	jr	00109$
00108$:
;src/vdp.c:190: maj = ady;
	ex	de, hl
;src/vdp.c:191: min = adx;
	ld	e, -5 (ix)
	ld	d, -4 (ix)
;src/vdp.c:192: arg |= 0x01;
	set	0, -1 (ix)
00109$:
;src/vdp.c:195: vdp_wait_cmd();
	push	hl
	push	bc
	push	de
	call	_vdp_wait_cmd
	pop	de
	pop	bc
	pop	hl
;src/vdp.c:196: __asm__("di");
	di
;src/vdp.c:197: VDP_CTRL = 36;
	ld	a, #0x24
	out	(_VDP_CTRL), a
;src/vdp.c:198: VDP_CTRL = 0x91;
	ld	a, #0x91
	out	(_VDP_CTRL), a
;src/vdp.c:199: VDP_IND = (uint8_t)(x0 & 0xFF);
	ld	a, c
	out	(_VDP_IND), a
;src/vdp.c:200: VDP_IND = (uint8_t)(x0 >> 8);
	ld	a, b
	out	(_VDP_IND), a
;src/vdp.c:201: VDP_IND = (uint8_t)(y0 & 0xFF);
	ld	a, -3 (ix)
	out	(_VDP_IND), a
;src/vdp.c:202: VDP_IND = (uint8_t)(y0 >> 8);
	ld	a, -2 (ix)
	out	(_VDP_IND), a
;src/vdp.c:203: VDP_IND = (uint8_t)(maj & 0xFF);
	ld	a, l
	out	(_VDP_IND), a
;src/vdp.c:204: VDP_IND = (uint8_t)(maj >> 8);
	ld	a, h
	out	(_VDP_IND), a
;src/vdp.c:205: VDP_IND = (uint8_t)(min & 0xFF);
	ld	a, e
	out	(_VDP_IND), a
;src/vdp.c:206: VDP_IND = (uint8_t)(min >> 8);
	ld	a, d
	out	(_VDP_IND), a
;src/vdp.c:207: VDP_IND = color & 0x0F;
	ld	a, 8 (ix)
	and	a, #0x0f
	out	(_VDP_IND), a
;src/vdp.c:208: VDP_IND = arg;
	ld	a, -1 (ix)
	out	(_VDP_IND), a
;src/vdp.c:209: VDP_IND = 0x70; /* LINE (IMP) */
	ld	a, #0x70
	out	(_VDP_IND), a
;src/vdp.c:210: __asm__("ei");
	ei
;src/vdp.c:211: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	pop	af
	inc	sp
	jp	(hl)
;src/vdp.c:213: void vdp_rect_box(uint16_t x, uint16_t y, uint16_t w, uint16_t h, uint8_t color) {
;	---------------------------------
; Function vdp_rect_box
; ---------------------------------
_vdp_rect_box::
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	push	af
	ld	c, l
	ld	b, h
	ld	-2 (ix), e
	ld	-1 (ix), d
;src/vdp.c:214: if (w < 2 || h < 2) return;
	ld	e, 4 (ix)
	ld	d, 5 (ix)
	ld	a, e
	sub	a, #0x02
	ld	a, d
	sbc	a, #0x00
	jp	c, 00104$
	ld	e, 6 (ix)
	ld	d, 7 (ix)
	ld	a, e
	sub	a, #0x02
	ld	a, d
	sbc	a, #0x00
	jp	c, 00104$
;src/vdp.c:215: vdp_line((int16_t)x, (int16_t)y, (int16_t)(x + w - 1), (int16_t)y, color);
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
	ld	l, 4 (ix)
	ld	h, 5 (ix)
	add	hl, bc
	dec	hl
	push	hl
	push	bc
	ld	a, 8 (ix)
	push	af
	inc	sp
	ld	e, -4 (ix)
	ld	d, -3 (ix)
	push	de
	push	hl
	ld	e, -4 (ix)
	ld	d, -3 (ix)
	ld	l, c
	ld	h, b
	call	_vdp_line
	pop	bc
	pop	hl
;src/vdp.c:216: vdp_line((int16_t)x, (int16_t)(y + h - 1), (int16_t)(x + w - 1), (int16_t)(y + h - 1), color);
	ld	a, 6 (ix)
	add	a, -2 (ix)
	ld	e, a
	ld	a, 7 (ix)
	adc	a, -1 (ix)
	ld	d, a
	dec	de
	push	de
	pop	iy
	push	hl
	push	bc
	push	iy
	ld	a, 8 (ix)
	push	af
	inc	sp
	push	iy
	push	hl
	push	iy
	pop	de
	ld	l, c
	ld	h, b
	call	_vdp_line
	pop	iy
	pop	bc
;src/vdp.c:217: vdp_line((int16_t)x, (int16_t)y, (int16_t)x, (int16_t)(y + h - 1), color);
	push	iy
	ld	a, 8 (ix)
	push	af
	inc	sp
	push	iy
	push	bc
	ld	e, -4 (ix)
	ld	d, -3 (ix)
	ld	l, c
	ld	h, b
	call	_vdp_line
	pop	iy
	pop	hl
;src/vdp.c:218: vdp_line((int16_t)(x + w - 1), (int16_t)y, (int16_t)(x + w - 1), (int16_t)(y + h - 1), color);
	ld	a, 8 (ix)
	push	af
	inc	sp
	push	iy
	push	hl
	ld	e, -4 (ix)
	ld	d, -3 (ix)
	call	_vdp_line
00104$:
;src/vdp.c:219: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	pop	af
	inc	sp
	jp	(hl)
;src/vdp.c:223: void vdp_draw_char(uint16_t x, uint16_t y, char ch, uint8_t fg, uint8_t bg) {
;	---------------------------------
; Function vdp_draw_char
; ---------------------------------
_vdp_draw_char::
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-15
	add	iy, sp
	ld	sp, iy
	ld	c, l
	ld	b, h
;src/vdp.c:226: if (ch >= 'a' && ch <= 'z') ch = (char)(ch - 32);
	ld	a, 4 (ix)
	sub	a, #0x61
	jr	c, 00102$
	ld	a, #0x7a
	sub	a, 4 (ix)
	jr	c, 00102$
	ld	a, 4 (ix)
	add	a, #0xe0
	ld	4 (ix), a
00102$:
;src/vdp.c:227: if (ch < 32 || ch > 95) ch = ' ';
	ld	a, 4 (ix)
	sub	a, #0x20
	jr	c, 00104$
	ld	a, #0x5f
	sub	a, 4 (ix)
	jr	nc, 00105$
00104$:
	ld	4 (ix), #0x20
00105$:
;src/vdp.c:228: off = (uint16_t)(ch - 32) * 8;
	ld	a, 4 (ix)
	ld	h, #0x00
	add	a, #0xe0
	ld	l, a
	ld	a, h
	adc	a, #0xff
	ld	h, a
	add	hl, hl
	add	hl, hl
	add	hl, hl
;src/vdp.c:232: uint16_t xe = x & 0xFFFE;
	ld	-7 (ix), c
	ld	-6 (ix), b
;src/vdp.c:234: bits = FONT_8X8[off + row];
	ld	-14 (ix), l
	ld	-13 (ix), h
;src/vdp.c:238: vdp_set_vram_write(xe, y + row);
	ld	-12 (ix), e
	ld	-11 (ix), d
;src/vdp.c:230: if (bg != 0xFF) {
	ld	a, 6 (ix)
	inc	a
	jp	z, 00168$
;src/vdp.c:232: uint16_t xe = x & 0xFFFE;
	ld	a, -7 (ix)
	and	a, #0xfe
	ld	c, -6 (ix)
	ld	-10 (ix), a
	ld	-9 (ix), c
;src/vdp.c:233: for (row = 0; row < 8; row++) {
	ld	-1 (ix), #0x00
00118$:
;src/vdp.c:234: bits = FONT_8X8[off + row];
	ld	a, -1 (ix)
	ld	-8 (ix), a
	ld	-7 (ix), #0x00
	ld	a, -14 (ix)
	add	a, -8 (ix)
	ld	c, a
	ld	a, -13 (ix)
	adc	a, -7 (ix)
	ld	b, a
	ld	hl, #_FONT_8X8
	add	hl, bc
	ld	a, (hl)
	ld	-15 (ix), a
;src/vdp.c:235: b0 = (uint8_t)((((bits & 0x80) ? fg : bg) << 4) | ((bits & 0x40) ? fg : bg));
	ld	a, 5 (ix)
	ld	-6 (ix), a
	ld	a, 6 (ix)
	ld	-2 (ix), a
	bit	7, -15 (ix)
	jr	z, 00125$
	ld	a, -6 (ix)
	jr	00126$
00125$:
	ld	a, -2 (ix)
00126$:
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	ld	-3 (ix), a
	bit	6, -15 (ix)
	jr	z, 00127$
	ld	a, -6 (ix)
	jr	00128$
00127$:
	ld	a, -2 (ix)
00128$:
	or	a, -3 (ix)
	ld	-5 (ix), a
;src/vdp.c:236: b1 = (uint8_t)((((bits & 0x20) ? fg : bg) << 4) | ((bits & 0x10) ? fg : bg));
	bit	5, -15 (ix)
	jr	z, 00129$
	ld	a, -6 (ix)
	jr	00130$
00129$:
	ld	a, -2 (ix)
00130$:
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	ld	-3 (ix), a
	bit	4, -15 (ix)
	jr	z, 00131$
	ld	a, -6 (ix)
	jr	00132$
00131$:
	ld	a, -2 (ix)
00132$:
	or	a, -3 (ix)
	ld	-4 (ix), a
;src/vdp.c:237: b2 = (uint8_t)((((bits & 0x08) ? fg : bg) << 4) | ((bits & 0x04) ? fg : bg));
	bit	3, -15 (ix)
	jr	z, 00133$
	ld	a, -6 (ix)
	jr	00134$
00133$:
	ld	a, -2 (ix)
00134$:
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	ld	-3 (ix), a
	bit	2, -15 (ix)
	jr	z, 00135$
	ld	a, -6 (ix)
	ld	-2 (ix), a
00135$:
	ld	a, -3 (ix)
	or	a, -2 (ix)
	ld	c, a
;src/vdp.c:238: vdp_set_vram_write(xe, y + row);
	ld	a, -12 (ix)
	add	a, -8 (ix)
	ld	e, a
	ld	a, -11 (ix)
	adc	a, -7 (ix)
	push	bc
	ld	d, a
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	call	_vdp_set_vram_write
	pop	bc
;src/vdp.c:239: __asm__("di");
	di
;src/vdp.c:240: VDP_DATA = b0;
	ld	a, -5 (ix)
	out	(_VDP_DATA), a
;src/vdp.c:241: VDP_DATA = b1;
	ld	a, -4 (ix)
	out	(_VDP_DATA), a
;src/vdp.c:242: VDP_DATA = b2;
	ld	a, c
	out	(_VDP_DATA), a
;src/vdp.c:243: __asm__("ei");
	ei
;src/vdp.c:233: for (row = 0; row < 8; row++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x08
	jp	c, 00118$
	jr	00123$
;src/vdp.c:247: for (row = 0; row < 8; row++) {
00168$:
	ld	c, #0x00
00122$:
;src/vdp.c:248: bits = FONT_8X8[off + row];
	ld	-5 (ix), c
	ld	-4 (ix), #0x00
	ld	a, -14 (ix)
	add	a, -5 (ix)
	ld	e, a
	ld	a, -13 (ix)
	adc	a, -4 (ix)
	ld	d, a
	ld	hl, #_FONT_8X8
	add	hl, de
	ld	b, (hl)
;src/vdp.c:249: if (!bits) continue;
	ld	a, b
	or	a, a
	jr	z, 00113$
;src/vdp.c:250: for (col = 0; col < 6; col++) {
	ld	-1 (ix), #0x00
00120$:
;src/vdp.c:251: if (bits & (0x80 >> col)) {
	ld	a, -1 (ix)
	ld	de, #0x0080
	inc	a
	jr	00276$
00275$:
	sra	d
	rr	e
00276$:
	dec	a
	jr	nz, 00275$
	ld	a, b
	and	a, e
	ld	-3 (ix), a
	xor	a, a
	ld	-2 (ix), a
	or	a, -3 (ix)
	jr	z, 00121$
;src/vdp.c:252: vdp_pset(x + col, y + row, fg);
	ld	a, -12 (ix)
	add	a, -5 (ix)
	ld	e, a
	ld	a, -11 (ix)
	adc	a, -4 (ix)
	ld	d, a
	ld	a, -1 (ix)
	ld	h, #0x00
	add	a, -7 (ix)
	ld	l, a
	ld	a, h
	adc	a, -6 (ix)
	ld	h, a
	push	bc
	ld	a, 5 (ix)
	push	af
	inc	sp
	call	_vdp_pset
	pop	bc
00121$:
;src/vdp.c:250: for (col = 0; col < 6; col++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x06
	jr	c, 00120$
00113$:
;src/vdp.c:247: for (row = 0; row < 8; row++) {
	inc	c
	ld	a, c
	sub	a, #0x08
	jr	c, 00122$
00123$:
;src/vdp.c:257: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	inc	sp
	jp	(hl)
;src/vdp.c:259: void vdp_draw_text(uint16_t x, uint16_t y, const char *s, uint8_t fg, uint8_t bg) {
;	---------------------------------
; Function vdp_draw_text
; ---------------------------------
_vdp_draw_text::
	push	ix
	ld	ix,	#0
	add	ix, sp
;src/vdp.c:260: while (*s) {
	ld	c, 4 (ix)
	ld	b, 5 (ix)
00101$:
	ld	a, (bc)
	or	a, a
	jr	z, 00104$
;src/vdp.c:261: vdp_draw_char(x, y, *s++, fg, bg);
	inc	bc
	push	hl
	push	bc
	push	de
	push	hl
	ld	h, 7 (ix)
	ex	(sp), hl
	inc	sp
	push	hl
	ld	h, 6 (ix)
	ex	(sp), hl
	inc	sp
	push	af
	inc	sp
	call	_vdp_draw_char
	pop	de
	pop	bc
	pop	hl
;src/vdp.c:262: x += 6;
	push	de
	ld	de, #0x0006
	add	hl, de
	pop	de
	jr	00101$
00104$:
;src/vdp.c:264: }
	pop	ix
	pop	hl
	pop	af
	pop	af
	jp	(hl)
;src/vdp.c:266: void vdp_draw_u8_2d(uint16_t x, uint16_t y, uint8_t val, uint8_t fg, uint8_t bg) {
;	---------------------------------
; Function vdp_draw_u8_2d
; ---------------------------------
_vdp_draw_u8_2d::
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	dec	sp
	ld	c, l
	ld	b, h
;src/vdp.c:268: if (val > 99) val = 99;
	ld	a, #0x63
	sub	a, 4 (ix)
	jr	nc, 00102$
	ld	4 (ix), #0x63
00102$:
;src/vdp.c:269: buf[0] = (char)('0' + (val / 10));
	ld	h, 4 (ix)
	push	hl
	push	bc
	push	de
	ld	l, #0x0a
	ld	a, h
	call	__divuchar
	ld	a, e
	pop	de
	pop	bc
	pop	hl
	add	a, #0x30
	ld	-3 (ix), a
;src/vdp.c:270: buf[1] = (char)('0' + (val % 10));
	push	bc
	push	de
	ld	l, #0x0a
	ld	a, h
	call	__moduchar
	ld	a, e
	pop	de
	pop	bc
	add	a, #0x30
	ld	-2 (ix), a
;src/vdp.c:271: buf[2] = '\0';
	ld	-1 (ix), #0x00
;src/vdp.c:272: vdp_draw_text(x, y, buf, fg, bg);
	ld	h, 6 (ix)
	ld	l, 5 (ix)
	push	hl
	ld	hl, #2
	add	hl, sp
	push	hl
	ld	l, c
	ld	h, b
	call	_vdp_draw_text
;src/vdp.c:273: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	inc	sp
	jp	(hl)
;src/vdp.c:275: static uint8_t bios_gtstck(uint8_t port) __naked {
;	---------------------------------
; Function bios_gtstck
; ---------------------------------
_bios_gtstck:
;src/vdp.c:280: __endasm;
	call 0x00D5
	ret
;src/vdp.c:281: }
;src/vdp.c:283: static uint8_t bios_gttrig(uint8_t port) __naked {
;	---------------------------------
; Function bios_gttrig
; ---------------------------------
_bios_gttrig:
;src/vdp.c:288: __endasm;
	call 0x00D8
	ret
;src/vdp.c:289: }
;src/vdp.c:291: static uint8_t bios_snsmat(uint8_t row) __naked {
;	---------------------------------
; Function bios_snsmat
; ---------------------------------
_bios_snsmat:
;src/vdp.c:296: __endasm;
	call 0x0141
	ret
;src/vdp.c:297: }
;src/vdp.c:299: uint8_t input_stick(void) {
;	---------------------------------
; Function input_stick
; ---------------------------------
_input_stick::
;src/vdp.c:300: uint8_t s = bios_gtstck(0);
	xor	a, a
	call	_bios_gtstck
	ld	c, a
;src/vdp.c:301: if (s == 0) s = bios_gtstck(1);
	or	a, a
	jr	nz, 00102$
	ld	a, #0x01
	jp	_bios_gtstck
	ld	c, a
00102$:
;src/vdp.c:302: return s;
	ld	a, c
;src/vdp.c:303: }
	ret
;src/vdp.c:305: uint8_t input_trig_a(void) {
;	---------------------------------
; Function input_trig_a
; ---------------------------------
_input_trig_a::
;src/vdp.c:306: if (bios_gttrig(0)) return 1;
	xor	a, a
	call	_bios_gttrig
	or	a, a
	jr	z, 00102$
	ld	a, #0x01
	ret
00102$:
;src/vdp.c:307: if (bios_gttrig(1)) return 1;
	ld	a, #0x01
	call	_bios_gttrig
	or	a, a
;src/vdp.c:308: return 0;
	ld	a, #0x01
	ret	nz
	xor	a, a
;src/vdp.c:309: }
	ret
;src/vdp.c:311: uint8_t input_trig_b(void) {
;	---------------------------------
; Function input_trig_b
; ---------------------------------
_input_trig_b::
;src/vdp.c:312: if (bios_gttrig(3)) return 1;
	ld	a, #0x03
	call	_bios_gttrig
	or	a, a
	jr	z, 00102$
	ld	a, #0x01
	ret
00102$:
;src/vdp.c:313: if ((bios_snsmat(7) & 0x04) == 0) return 1;
	ld	a, #0x07
	call	_bios_snsmat
	bit	2, a
;src/vdp.c:314: return 0;
	ld	a, #0x01
	ret	z
	xor	a, a
;src/vdp.c:315: }
	ret
	.area _CODE
	.area _INITIALIZER
	.area _CABS (ABS)
