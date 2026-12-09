;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module vdp
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _vdp_wait_vblank
	.globl _vdp_poke
	.globl _vdp_fill
	.globl _vdp_write
	.globl _vdp_init_screen2
	.globl _vdp_set_tile_all_banks
	.globl _vdp_set_tile_colors_all_banks
	.globl _vdp_put_char
	.globl _vdp_print
	.globl _vdp_draw_box
	.globl _vdp_set_sprite_pattern
	.globl _vdp_set_sprite_attr
	.globl _vdp_hide_sprites_from
	.globl _input_read_stick
	.globl _input_read_trig
	.globl _input_read_trig_b
	.globl _input_read_key_row
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
_VDP_DATA	=	0x0098
_VDP_CTRL	=	0x0099
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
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
;src/vdp.c:13: static void vdp_set_write_addr(uint16_t addr) {
;	---------------------------------
; Function vdp_set_write_addr
; ---------------------------------
_vdp_set_write_addr:
	ld	a, l
;src/vdp.c:14: __asm__("di");
	di
;src/vdp.c:15: VDP_CTRL = (uint8_t)(addr & 0xFF);
	out	(_VDP_CTRL), a
;src/vdp.c:16: VDP_CTRL = (uint8_t)(((addr >> 8) & 0x3F) | 0x40);
	ld	a, h
	and	a, #0x3f
	or	a, #0x40
	out	(_VDP_CTRL), a
;src/vdp.c:17: }
	ret
_BIOS_CGTABL:
	.dw #0x0004
;src/vdp.c:19: static void vdp_end_io(void) {
;	---------------------------------
; Function vdp_end_io
; ---------------------------------
_vdp_end_io:
;src/vdp.c:20: __asm__("ei");
	ei
;src/vdp.c:21: }
	ret
;src/vdp.c:23: void vdp_wait_vblank(void) __naked {
;	---------------------------------
; Function vdp_wait_vblank
; ---------------------------------
_vdp_wait_vblank::
;src/vdp.c:27: __endasm;
	halt
	ret
;src/vdp.c:28: }
;src/vdp.c:30: void vdp_poke(uint16_t addr, uint8_t val) {
;	---------------------------------
; Function vdp_poke
; ---------------------------------
_vdp_poke::
;src/vdp.c:31: vdp_set_write_addr(addr);
	call	_vdp_set_write_addr
;src/vdp.c:32: VDP_DATA = val;
	ld	hl, #2
	add	hl, sp
	ld	a, (hl)
	out	(_VDP_DATA), a
;src/vdp.c:33: vdp_end_io();
	call	_vdp_end_io
;src/vdp.c:34: }
	pop	hl
	inc	sp
	jp	(hl)
;src/vdp.c:36: void vdp_fill(uint16_t addr, uint8_t val, uint16_t len) {
;	---------------------------------
; Function vdp_fill
; ---------------------------------
_vdp_fill::
;src/vdp.c:37: vdp_set_write_addr(addr);
	call	_vdp_set_write_addr
;src/vdp.c:38: while (len--) {
	ld	hl, #3
	add	hl, sp
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
00101$:
	ld	a, c
	ld	e, b
	dec	bc
	or	a, e
	jr	z, 00103$
;src/vdp.c:39: VDP_DATA = val;
	ld	hl, #2
	add	hl, sp
	ld	a, (hl)
	out	(_VDP_DATA), a
	jr	00101$
00103$:
;src/vdp.c:41: vdp_end_io();
	call	_vdp_end_io
;src/vdp.c:42: }
	pop	hl
	pop	af
	inc	sp
	jp	(hl)
;src/vdp.c:44: void vdp_write(uint16_t addr, const uint8_t *src, uint16_t len) {
;	---------------------------------
; Function vdp_write
; ---------------------------------
_vdp_write::
	push	ix
	ld	ix,	#0
	add	ix, sp
;src/vdp.c:45: vdp_set_write_addr(addr);
	push	de
	call	_vdp_set_write_addr
	pop	bc
;src/vdp.c:46: while (len--) {
	ld	e, 4 (ix)
	ld	d, 5 (ix)
00101$:
	ld	a, e
	ld	l, d
	dec	de
	or	a, l
	jr	z, 00103$
;src/vdp.c:47: VDP_DATA = *src++;
	ld	a, (bc)
	out	(_VDP_DATA), a
	inc	bc
	jr	00101$
00103$:
;src/vdp.c:49: vdp_end_io();
	call	_vdp_end_io
;src/vdp.c:50: }
	pop	ix
	pop	hl
	pop	af
	jp	(hl)
;src/vdp.c:52: static void bios_chgmod_2(void) __naked {
;	---------------------------------
; Function bios_chgmod_2
; ---------------------------------
_bios_chgmod_2:
;src/vdp.c:57: __endasm;
	ld a, #2
	call 0x005F ; CHGMOD
	ret
;src/vdp.c:58: }
;src/vdp.c:60: static void bios_set_reg1_16x16(void) __naked {
;	---------------------------------
; Function bios_set_reg1_16x16
; ---------------------------------
_bios_set_reg1_16x16:
;src/vdp.c:68: __endasm;
	ld a, (0xF3E0) ; (*(volatile uint8_t *)0xF3E0)
	or #0x02 ; SI = 1 (16x16 sprites)
	ld b, a
	ld c, #1
	call 0x0047 ; WRTVDP
	ret
;src/vdp.c:69: }
;src/vdp.c:71: void vdp_init_screen2(void) {
;	---------------------------------
; Function vdp_init_screen2
; ---------------------------------
_vdp_init_screen2::
	call	___sdcc_enter_ix
	push	af
	push	af
;src/vdp.c:73: const uint8_t *font = *BIOS_CGTABL;
	ld	hl, (_BIOS_CGTABL)
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
;src/vdp.c:75: FORCLR = COL_WHITE;
	ld	hl, #0xf3e9
	ld	(hl), #0x0f
;src/vdp.c:76: BAKCLR = COL_BLACK;
	ld	l, #0xea
	ld	(hl), #0x01
;src/vdp.c:77: BDRCLR = COL_BLACK;
	ld	l, #0xeb
	ld	(hl), #0x01
;src/vdp.c:78: bios_chgmod_2();
	call	_bios_chgmod_2
;src/vdp.c:79: bios_set_reg1_16x16();
	call	_bios_set_reg1_16x16
;src/vdp.c:82: vdp_fill(VRAM_PNT, 0x20, 768);
	ld	hl, #0x0300
	push	hl
	ld	a, #0x20
	push	af
	inc	sp
	ld	h, #0x18
	call	_vdp_fill
;src/vdp.c:85: for (bank = 0; bank < 3; bank++) {
	ld	-1 (ix), #0x00
00108$:
;src/vdp.c:86: uint16_t base = VRAM_PGT + ((uint16_t)bank * 0x0800);
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	b, a
	ld	c, #0x00
	ld	l, c
	ld	h, b
;src/vdp.c:88: vdp_set_write_addr(base);
	push	bc
	call	_vdp_set_write_addr
	pop	bc
;src/vdp.c:89: for (i = 0; i < 2048; i++) {
	ld	de, #0x0000
00106$:
;src/vdp.c:90: uint8_t ch = (uint8_t)(i >> 3);
	ld	l, e
	ld	h, d
	ld	a, #0x03
00162$:
	srl	h
	rr	l
	dec	a
	jr	nz, 00162$
	ld	-2 (ix), l
;src/vdp.c:91: uint8_t b = font[i];
	pop	hl
	push	hl
	add	hl, de
	ld	l, (hl)
;src/vdp.c:92: if (ch >= 0x21 && ch <= 0x7E) {
	ld	a, -2 (ix)
	sub	a, #0x21
	jr	c, 00102$
	ld	a, #0x7e
	sub	a, -2 (ix)
	jr	c, 00102$
;src/vdp.c:93: b = (uint8_t)(b | (b >> 1));
	ld	a, l
	srl	a
	or	a, l
	ld	l, a
00102$:
;src/vdp.c:95: VDP_DATA = b;
	ld	a, l
	out	(_VDP_DATA), a
;src/vdp.c:89: for (i = 0; i < 2048; i++) {
	inc	de
	ld	a, d
	sub	a, #0x08
	jr	c, 00106$
;src/vdp.c:97: vdp_end_io();
	push	bc
	call	_vdp_end_io
	pop	bc
;src/vdp.c:98: vdp_fill(VRAM_PCT + ((uint16_t)bank * 0x0800), (COL_WHITE << 4) | COL_BLACK, 2048);
	ld	hl, #0x2000
	add	hl, bc
	ld	de, #0x0800
	push	de
	ld	a, #0xf1
	push	af
	inc	sp
	call	_vdp_fill
;src/vdp.c:85: for (bank = 0; bank < 3; bank++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x03
	jr	c, 00108$
;src/vdp.c:102: vdp_hide_sprites_from(0);
	xor	a, a
	call	_vdp_hide_sprites_from
;src/vdp.c:103: }
	ld	sp, ix
	pop	ix
	ret
;src/vdp.c:105: void vdp_set_tile_all_banks(uint8_t ch, const uint8_t *pat8, uint8_t fg_bg_color) {
;	---------------------------------
; Function vdp_set_tile_all_banks
; ---------------------------------
_vdp_set_tile_all_banks::
	call	___sdcc_enter_ix
	push	af
	ld	-2 (ix), a
;src/vdp.c:107: for (bank = 0; bank < 3; bank++) {
	ld	-1 (ix), #0x00
00102$:
;src/vdp.c:108: uint16_t off = ((uint16_t)bank * 0x0800) + ((uint16_t)ch * 8);
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	b, a
	ld	c, #0x00
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
;src/vdp.c:109: vdp_write(VRAM_PGT + off, pat8, 8);
	push	hl
	push	de
	ld	bc, #0x0008
	push	bc
	call	_vdp_write
	pop	de
	pop	hl
;src/vdp.c:110: vdp_fill(VRAM_PCT + off, fg_bg_color, 8);
	ld	a, h
	add	a, #0x20
	push	de
	ld	bc, #0x0008
	push	bc
	ld	h, 4 (ix)
	push	hl
	inc	sp
	ld	h, a
	call	_vdp_fill
	pop	de
;src/vdp.c:107: for (bank = 0; bank < 3; bank++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x03
	jr	c, 00102$
;src/vdp.c:112: }
	pop	af
	pop	ix
	pop	hl
	inc	sp
	jp	(hl)
;src/vdp.c:114: void vdp_set_tile_colors_all_banks(uint8_t ch, const uint8_t *col8) {
;	---------------------------------
; Function vdp_set_tile_colors_all_banks
; ---------------------------------
_vdp_set_tile_colors_all_banks::
	call	___sdcc_enter_ix
	push	af
	ld	-2 (ix), a
;src/vdp.c:116: for (bank = 0; bank < 3; bank++) {
	ld	-1 (ix), #0x00
00102$:
;src/vdp.c:117: uint16_t off = ((uint16_t)bank * 0x0800) + ((uint16_t)ch * 8);
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	b, a
	ld	c, #0x00
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
;src/vdp.c:118: vdp_write(VRAM_PCT + off, col8, 8);
	ld	a, h
	add	a, #0x20
	push	de
	ld	bc, #0x0008
	push	bc
	ld	h, a
	call	_vdp_write
	pop	de
;src/vdp.c:116: for (bank = 0; bank < 3; bank++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x03
	jr	c, 00102$
;src/vdp.c:120: }
	pop	af
	pop	ix
	ret
;src/vdp.c:122: void vdp_put_char(uint8_t tx, uint8_t ty, uint8_t ch) {
;	---------------------------------
; Function vdp_put_char
; ---------------------------------
_vdp_put_char::
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	c, a
;src/vdp.c:123: vdp_poke(VRAM_PNT + ((uint16_t)ty * 32) + tx, ch);
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #0x1800
	add	hl, de
	ld	b, #0x00
	add	hl, bc
	ld	a, 4 (ix)
	push	af
	inc	sp
	call	_vdp_poke
;src/vdp.c:124: }
	pop	ix
	pop	hl
	inc	sp
	jp	(hl)
;src/vdp.c:126: void vdp_print(uint8_t tx, uint8_t ty, const char *str) {
;	---------------------------------
; Function vdp_print
; ---------------------------------
_vdp_print::
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	c, a
;src/vdp.c:127: uint16_t addr = VRAM_PNT + ((uint16_t)ty * 32) + tx;
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #0x1800
	add	hl, de
	ld	b, #0x00
	add	hl, bc
;src/vdp.c:128: vdp_set_write_addr(addr);
	call	_vdp_set_write_addr
;src/vdp.c:129: while (*str) {
	ld	l, 4 (ix)
	ld	h, 5 (ix)
00101$:
	ld	a, (hl)
	or	a, a
	jr	z, 00103$
;src/vdp.c:130: VDP_DATA = (uint8_t)(*str++);
	inc	hl
	out	(_VDP_DATA), a
	jr	00101$
00103$:
;src/vdp.c:132: vdp_end_io();
	call	_vdp_end_io
;src/vdp.c:133: }
	pop	ix
	pop	hl
	pop	af
	jp	(hl)
;src/vdp.c:135: void vdp_draw_box(uint8_t tx, uint8_t ty, uint8_t w, uint8_t h) {
;	---------------------------------
; Function vdp_draw_box
; ---------------------------------
_vdp_draw_box::
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	push	af
	dec	sp
	ld	-2 (ix), a
	ld	-3 (ix), l
;src/vdp.c:140: vdp_put_char(tx, ty, 128);
	ld	a, #0x80
	push	af
	inc	sp
	ld	l, -3 (ix)
	ld	a, -2 (ix)
	call	_vdp_put_char
;src/vdp.c:141: vdp_put_char(tx + w - 1, ty, 129);
	ld	a, -2 (ix)
	add	a, 4 (ix)
	add	a, #0xff
	ld	-5 (ix), a
	ld	a, #0x81
	push	af
	inc	sp
	ld	l, -3 (ix)
	ld	a, -5 (ix)
	call	_vdp_put_char
;src/vdp.c:142: vdp_put_char(tx, ty + h - 1, 130);
	ld	a, -3 (ix)
	add	a, 5 (ix)
	add	a, #0xff
	ld	-4 (ix), a
	ld	a, #0x82
	push	af
	inc	sp
	ld	l, -4 (ix)
	ld	a, -2 (ix)
	call	_vdp_put_char
;src/vdp.c:143: vdp_put_char(tx + w - 1, ty + h - 1, 131);
	ld	a, #0x83
	push	af
	inc	sp
	ld	l, -4 (ix)
	ld	a, -5 (ix)
	call	_vdp_put_char
;src/vdp.c:144: for (x = 1; x < w - 1; x++) {
	ld	-1 (ix), #0x01
00104$:
	ld	c, 4 (ix)
	ld	b, #0x00
	dec	bc
	ld	a, -1 (ix)
	ld	d, #0x00
	sub	a, c
	ld	a, d
	sbc	a, b
	jp	po, 00145$
	xor	a, #0x80
00145$:
	jp	p, 00101$
;src/vdp.c:145: vdp_put_char(tx + x, ty, 132);
	ld	a, -2 (ix)
	add	a, -1 (ix)
	ld	c, a
	push	bc
	ld	a, #0x84
	push	af
	inc	sp
	ld	l, -3 (ix)
	ld	a, c
	call	_vdp_put_char
	pop	bc
;src/vdp.c:146: vdp_put_char(tx + x, ty + h - 1, 126);
	ld	a, #0x7e
	push	af
	inc	sp
	ld	l, -4 (ix)
	ld	a, c
	call	_vdp_put_char
;src/vdp.c:144: for (x = 1; x < w - 1; x++) {
	inc	-1 (ix)
	jr	00104$
00101$:
;src/vdp.c:148: for (y = 1; y < h - 1; y++) {
	ld	c, #0x01
00107$:
	ld	e, 5 (ix)
	ld	d, #0x00
	dec	de
	ld	l, c
	ld	h, #0x00
	ld	a, l
	sub	a, e
	ld	a, h
	sbc	a, d
	jp	po, 00146$
	xor	a, #0x80
00146$:
	jp	p, 00109$
;src/vdp.c:149: vdp_put_char(tx, ty + y, 133);
	ld	a, -3 (ix)
	add	a, c
	ld	b, a
	push	bc
	ld	a, #0x85
	push	af
	inc	sp
	ld	l, b
	ld	a, -2 (ix)
	call	_vdp_put_char
	pop	bc
;src/vdp.c:150: vdp_put_char(tx + w - 1, ty + y, 127);
	push	bc
	ld	a, #0x7f
	push	af
	inc	sp
	ld	l, b
	ld	a, -5 (ix)
	call	_vdp_put_char
	pop	bc
;src/vdp.c:148: for (y = 1; y < h - 1; y++) {
	inc	c
	jr	00107$
00109$:
;src/vdp.c:152: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	jp	(hl)
;src/vdp.c:154: void vdp_set_sprite_pattern(uint8_t pat_id, const uint8_t *pat32) {
;	---------------------------------
; Function vdp_set_sprite_pattern
; ---------------------------------
_vdp_set_sprite_pattern::
;src/vdp.c:155: vdp_write(VRAM_SPGT + ((uint16_t)pat_id * 32), pat32, 32);
	ld	h, #0x00
	ld	l, a
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	a, h
	add	a, #0x38
	ld	bc, #0x0020
	push	bc
	ld	h, a
	call	_vdp_write
;src/vdp.c:156: }
	ret
;src/vdp.c:158: void vdp_set_sprite_attr(uint8_t idx, int16_t x, int16_t y, uint8_t pat_id, uint8_t color) {
;	---------------------------------
; Function vdp_set_sprite_attr
; ---------------------------------
_vdp_set_sprite_attr::
	call	___sdcc_enter_ix
	push	af
	push	af
	ld	c, a
;src/vdp.c:160: uint8_t ec = 0;
	ld	b, #0x00
;src/vdp.c:161: if (x < 0) {
	ld	l, e
	ld	h, d
	bit	7, h
	jr	z, 00102$
;src/vdp.c:162: x += 32;
	ld	de, #0x0020
	add	hl, de
	ex	de, hl
;src/vdp.c:163: ec = 0x80;
	ld	b, #0x80
00102$:
;src/vdp.c:165: attr[0] = (uint8_t)(y - 1); /* TMS9918A Y is +1 */
	ld	hl, #0
	add	hl, sp
	ld	a, 4 (ix)
	dec	a
	ld	(hl), a
;src/vdp.c:166: attr[1] = (uint8_t)x;
	ld	-3 (ix), e
;src/vdp.c:167: attr[2] = (uint8_t)(pat_id * 4); /* 16x16 mode uses 4x pattern IDs */
	ld	a, 6 (ix)
	add	a, a
	add	a, a
	ld	-2 (ix), a
;src/vdp.c:168: attr[3] = (uint8_t)((color & 0x0F) | ec);
	ld	a, 7 (ix)
	and	a, #0x0f
	or	a, b
	ld	-1 (ix), a
;src/vdp.c:169: vdp_write(VRAM_SAT + ((uint16_t)idx * 4), attr, 4);
	ex	de, hl
	ld	l, c
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	ld	bc, #0x1b00
	add	hl, bc
	ld	bc, #0x0004
	push	bc
	call	_vdp_write
;src/vdp.c:170: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	pop	af
	jp	(hl)
;src/vdp.c:172: void vdp_hide_sprites_from(uint8_t start_idx) {
;	---------------------------------
; Function vdp_hide_sprites_from
; ---------------------------------
_vdp_hide_sprites_from::
	ld	c, a
;src/vdp.c:174: for (i = start_idx; i < 32; i++) {
00103$:
	ld	a, c
	sub	a, #0x20
	ret	nc
;src/vdp.c:175: vdp_poke(VRAM_SAT + ((uint16_t)i * 4), 208); /* Y=208 hides sprites in SCREEN 2 */
	ld	l, c
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	ld	h, #0x1b
	push	bc
	ld	a, #0xd0
	push	af
	inc	sp
	call	_vdp_poke
	pop	bc
;src/vdp.c:174: for (i = start_idx; i < 32; i++) {
	inc	c
;src/vdp.c:177: }
	jr	00103$
;src/vdp.c:179: uint8_t input_read_stick(void) __naked {
;	---------------------------------
; Function input_read_stick
; ---------------------------------
_input_read_stick::
;src/vdp.c:189: __endasm;
	xor a ; 0 = cursor keys
	call 0x00D5 ; GTSTCK
	or a
	jr nz, stick_done
	ld a, #1 ; 1 = joystick port 1
	call 0x00D5
stick_done:
	ret ; return value in A (__sdcccall(1))
;src/vdp.c:190: }
;src/vdp.c:192: uint8_t input_read_trig(void) __naked {
;	---------------------------------
; Function input_read_trig
; ---------------------------------
_input_read_trig::
;src/vdp.c:202: __endasm;
	xor a ; 0 = space key
	call 0x00D8 ; GTTRIG
	or a
	jr nz, trig_done
	ld a, #1 ; 1 = joystick 1 button A
	call 0x00D8
trig_done:
	ret
;src/vdp.c:203: }
;src/vdp.c:205: uint8_t input_read_trig_b(void) __naked {
;	---------------------------------
; Function input_read_trig_b
; ---------------------------------
_input_read_trig_b::
;src/vdp.c:210: __endasm;
	ld a, #3 ; 3 = joystick 1 button B
	call 0x00D8
	ret
;src/vdp.c:211: }
;src/vdp.c:213: uint8_t input_read_key_row(uint8_t row) __naked {
;	---------------------------------
; Function input_read_key_row
; ---------------------------------
_input_read_key_row::
;src/vdp.c:219: __endasm;
; __sdcccall(1): 1st uint8_t arg is in A
	call 0x0141 ; SNSMAT
	ret ; return value in A
;src/vdp.c:220: }
	.area _CODE
	.area _INITIALIZER
	.area _CABS (ABS)
