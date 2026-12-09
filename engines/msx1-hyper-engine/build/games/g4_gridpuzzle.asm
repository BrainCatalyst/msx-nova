;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module g4_gridpuzzle
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _g4_module
	.globl _psg_play_sfx
	.globl _psg_play_bgm
	.globl _vdp_load_hud_font
	.globl _vdp_print_hud
	.globl _vdp_set_sprite
	.globl _vdp_clear_sprites
	.globl _vdp_clear_pnt
	.globl _vdp_write_reg
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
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
;src/games/g4_gridpuzzle.c:13: static void g4_update_hud(void) {
;	---------------------------------
; Function g4_update_hud
; ---------------------------------
_g4_update_hud:
	call	___sdcc_enter_ix
	ld	hl, #-37
	add	hl, sp
	ld	sp, hl
;src/games/g4_gridpuzzle.c:15: uint32_t s = g4.score;
	ld	de, #_ws + 18
	ld	hl, #33
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
;src/games/g4_gridpuzzle.c:17: for (i = 0; i < 32; i++) buf[i] = ' ';
	ld	c, #0x00
00103$:
	ld	e, c
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	ld	(hl), #0x20
	inc	c
	ld	a, c
	sub	a, #0x20
	jr	c, 00103$
;src/games/g4_gridpuzzle.c:18: buf[32] = '\0';
	ld	-5 (ix), #0x00
;src/games/g4_gridpuzzle.c:19: buf[0] = 'S'; buf[1] = 'T'; buf[2] = 'G'; buf[3] = ':';
	ld	-37 (ix), #0x53
	ld	-36 (ix), #0x54
	ld	-35 (ix), #0x47
	ld	-34 (ix), #0x3a
;src/games/g4_gridpuzzle.c:20: buf[4] = (char)('1' + g4.stage_idx);
	ld	a, (#_ws + 11)
	add	a, #0x31
	ld	-33 (ix), a
;src/games/g4_gridpuzzle.c:21: buf[7] = 'L'; buf[8] = 'E'; buf[9] = 'F'; buf[10] = 'T'; buf[11] = ':';
	ld	-30 (ix), #0x4c
	ld	-29 (ix), #0x45
	ld	-28 (ix), #0x46
	ld	-27 (ix), #0x54
	ld	-26 (ix), #0x3a
;src/games/g4_gridpuzzle.c:22: buf[12] = (char)('0' + (g4.ingots_left / 10));
	ld	a, (#(_ws + 13) + 0)
	ld	l, #0x0a
	call	__divuchar
	ld	a, e
	add	a, #0x30
	ld	-25 (ix), a
;src/games/g4_gridpuzzle.c:23: buf[13] = (char)('0' + (g4.ingots_left % 10));
	ld	a, (#(_ws + 13) + 0)
	ld	l, #0x0a
	call	__moduchar
	ld	a, e
	add	a, #0x30
	ld	-24 (ix), a
;src/games/g4_gridpuzzle.c:24: buf[16] = 'S'; buf[17] = 'C'; buf[18] = ':';
	ld	-21 (ix), #0x53
	ld	-20 (ix), #0x43
	ld	-19 (ix), #0x3a
;src/games/g4_gridpuzzle.c:25: for (i = 0; i < 6; i++) {
	ld	c, #0x00
00105$:
;src/games/g4_gridpuzzle.c:26: buf[25 - i] = (char)('0' + (s % 10));
	ld	b, c
	ld	a, #0x19
	sub	a, b
	ld	e, a
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	push	hl
	push	bc
	ld	de, #0x0000
	push	de
	ld	e, #0x0a
	push	de
	ld	e, -4 (ix)
	ld	d, -3 (ix)
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	call	__modulong
	pop	af
	ex	(sp),hl
	pop	iy
	pop	bc
	pop	hl
	ld	a, e
	add	a, #0x30
	ld	(hl), a
;src/games/g4_gridpuzzle.c:27: s /= 10;
	push	bc
	ld	hl, #0x0000
	push	hl
	ld	l, #0x0a
	push	hl
	ld	e, -4 (ix)
	ld	d, -3 (ix)
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;src/games/g4_gridpuzzle.c:25: for (i = 0; i < 6; i++) {
	call	__divulong
	pop	af
	pop	af
	ld	-4 (ix), e
	ld	-3 (ix), d
	ld	-2 (ix), l
	ld	-1 (ix), h
	pop	bc
	inc	c
	ld	a, c
	sub	a, #0x06
	jr	c, 00105$
;src/games/g4_gridpuzzle.c:29: buf[27] = 'L'; buf[28] = ':'; buf[29] = (char)('0' + g4.lives);
	ld	-10 (ix), #0x4c
	ld	-9 (ix), #0x3a
	ld	a, (#_ws + 22)
	add	a, #0x30
	ld	-8 (ix), a
;src/games/g4_gridpuzzle.c:30: vdp_print_hud(0, 0, buf);
	ld	hl, #0
	add	hl, sp
	push	hl
	xor	a, a
	ld	l, a
	call	_vdp_print_hud
;src/games/g4_gridpuzzle.c:31: }
	ld	sp, ix
	pop	ix
	ret
;src/games/g4_gridpuzzle.c:33: static void g4_load_stage(uint8_t st) {
;	---------------------------------
; Function g4_load_stage
; ---------------------------------
_g4_load_stage:
	call	___sdcc_enter_ix
	ld	hl, #-20
	add	hl, sp
	ld	sp, hl
	ld	-4 (ix), a
;src/games/g4_gridpuzzle.c:36: uint8_t placed = 0;
	ld	-1 (ix), #0x00
;src/games/g4_gridpuzzle.c:38: g4.stage_idx = st;
	ld	hl, #(_ws + 11)
	ld	a, -4 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:39: g4.reversible = (st == 2 || st == 3) ? 1 : 0;
	ld	a, -4 (ix)
	sub	a, #0x02
	ld	a, #0x01
	jr	z, 00351$
	xor	a, a
00351$:
	ld	-20 (ix), a
	ld	a, -4 (ix)
	sub	a, #0x03
	ld	a, #0x01
	jr	z, 00353$
	xor	a, a
00353$:
	ld	-19 (ix), a
	bit	0, -20 (ix)
	jr	nz, 00141$
	bit	0, -19 (ix)
	jr	z, 00138$
00141$:
	ld	a, #0x01
	jr	00139$
00138$:
	xor	a, a
00139$:
	ld	(#(_ws + 14)), a
;src/games/g4_gridpuzzle.c:40: g4.bonus_timer = (st == 4) ? (30U * 60U) : 0;
	ld	a, -4 (ix)
	sub	a, #0x04
	ld	a, #0x01
	jr	z, 00355$
	xor	a, a
00355$:
	ld	-18 (ix), a
	or	a, a
	jr	z, 00143$
	ld	hl, #0x0708
	jr	00144$
00143$:
	ld	hl, #0x0000
00144$:
	ld	((_ws + 15)), hl
;src/games/g4_gridpuzzle.c:41: g4.stage_clear_timer = 0;
	ld	hl, #_ws + 17
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:42: g4.ingots_left = target_ingots[st];
	ld	a, #<(_g4_load_stage_target_ingots_10000_37)
	add	a, -4 (ix)
	ld	-17 (ix), a
	ld	a, #>(_g4_load_stage_target_ingots_10000_37)
	adc	a, #0x00
	ld	-16 (ix), a
	ld	l, -17 (ix)
	ld	h, -16 (ix)
	ld	a, (hl)
	ld	(#(_ws + 13)), a
;src/games/g4_gridpuzzle.c:44: g4.px = INT_TO_FX(G4_ORIGIN_X + 5 * 16 + 8);
	ld	hl, #0x0680
	ld	(_ws), hl
;src/games/g4_gridpuzzle.c:45: g4.py = INT_TO_FX(G4_ORIGIN_Y + 4 * 16 + 8);
	ld	l, #0x00
	ld	((_ws + 2)), hl
;src/games/g4_gridpuzzle.c:46: g4.dir_x = 1;
	ld	hl, #_ws + 4
	ld	(hl), #0x01
;src/games/g4_gridpuzzle.c:47: g4.dir_y = 0;
	ld	hl, #_ws + 5
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:48: g4.orbiting = 0;
	ld	hl, #_ws + 6
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:50: for (r = 0; r < G4_ROWS; r++) {
	ld	-3 (ix), #0x00
;src/games/g4_gridpuzzle.c:51: for (c = 0; c < G4_COLS; c++) {
00186$:
	ld	a, -3 (ix)
	sub	a, #0x04
	ld	a, #0x01
	jr	z, 00357$
	xor	a, a
00357$:
	ld	-15 (ix), a
	ld	c, -3 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	ld	de, #(_ws + 23)
	add	hl, de
	ld	-14 (ix), l
	ld	-13 (ix), h
	ld	a, -3 (ix)
	and	a, #0x01
	ld	-12 (ix), a
	ld	-11 (ix), #0x00
	ld	a, -1 (ix)
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
00128$:
;src/games/g4_gridpuzzle.c:52: G4Cell *cell = &g4.grid[r][c];
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	ld	-5 (ix), a
	ld	e, -14 (ix)
	ld	d, -13 (ix)
	ld	l, -5 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	a, -6 (ix)
	ld	-10 (ix), a
	ld	a, -5 (ix)
	ld	-9 (ix), a
;src/games/g4_gridpuzzle.c:53: cell->state = INGOT_NONE;
	ld	a, -10 (ix)
	ld	-8 (ix), a
	ld	a, -9 (ix)
	ld	-7 (ix), a
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:54: cell->spin_timer = 0;
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	inc	hl
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:55: cell->target_state = INGOT_NONE;
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	inc	hl
	inc	hl
	ld	-6 (ix), l
	ld	-5 (ix), h
;src/games/g4_gridpuzzle.c:56: cell->tile_prop = 0;
	ld	de, #0x0003
	ld	(hl), d
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
;src/games/g4_gridpuzzle.c:59: if ((r & 1) && (c & 1)) {
	xor	a, a
	ld	(hl),a
	or	a, -12 (ix)
	jr	z, 00109$
	bit	0, -1 (ix)
	jr	z, 00109$
;src/games/g4_gridpuzzle.c:60: cell->tile_prop = 1; /* Post */
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), #0x01
	jr	00129$
00109$:
;src/games/g4_gridpuzzle.c:61: } else if (placed < target_ingots[st] && !((r == 4) && (c == 5))) {
	ld	l, -17 (ix)
	ld	h, -16 (ix)
	ld	a,-2 (ix)
	sub	a,(hl)
	jr	nc, 00129$
	ld	a, -15 (ix)
	or	a, a
	jr	z, 00104$
	ld	a, -1 (ix)
	sub	a, #0x05
	jr	z, 00129$
00104$:
;src/games/g4_gridpuzzle.c:62: if (st == 4) {
	ld	a, -18 (ix)
	or	a, a
	jr	z, 00102$
;src/games/g4_gridpuzzle.c:63: cell->state = ((r + c) & 1) ? INGOT_BONUS_RED : INGOT_BONUS_GREEN;
	ld	a, -3 (ix)
	ld	c, -1 (ix)
	add	a, c
	rrca
	jr	nc, 00145$
	ld	a, #0x06
	jr	00146$
00145$:
	ld	a, #0x05
00146$:
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	(hl), a
	jr	00103$
00102$:
;src/games/g4_gridpuzzle.c:65: cell->state = INGOT_HIDDEN;
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	(hl), #0x01
00103$:
;src/games/g4_gridpuzzle.c:67: placed++;
	inc	-2 (ix)
00129$:
;src/games/g4_gridpuzzle.c:51: for (c = 0; c < G4_COLS; c++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x0b
	jp	c, 00128$
;src/games/g4_gridpuzzle.c:50: for (r = 0; r < G4_ROWS; r++) {
	ld	a, -2 (ix)
	ld	-1 (ix), a
	inc	-3 (ix)
	ld	a, -3 (ix)
	sub	a, #0x09
	jp	c, 00186$
;src/games/g4_gridpuzzle.c:73: if (st == 0 || st == 3) {
	ld	a, -4 (ix)
	or	a, a
	jr	z, 00116$
	ld	a, -19 (ix)
	or	a, a
	jr	z, 00117$
00116$:
;src/games/g4_gridpuzzle.c:74: g4.grid[2][2].tile_prop = 2; /* Hole */
	ld	hl, #(_ws + 122)
	ld	(hl), #0x02
;src/games/g4_gridpuzzle.c:75: g4.grid[6][8].tile_prop = 2;
	ld	hl, #(_ws + 322)
	ld	(hl), #0x02
;src/games/g4_gridpuzzle.c:76: if (st == 3) {
	ld	a, -19 (ix)
	ld	-1 (ix), a
	or	a, a
	jr	z, 00117$
;src/games/g4_gridpuzzle.c:77: g4.grid[2][8].tile_prop = 2;
	ld	hl, #(_ws + 146)
	ld	(hl), #0x02
;src/games/g4_gridpuzzle.c:78: g4.grid[6][2].tile_prop = 2;
	ld	hl, #(_ws + 298)
	ld	(hl), #0x02
00117$:
;src/games/g4_gridpuzzle.c:81: if (st == 1 || st == 2 || st == 3) {
	ld	a, -4 (ix)
	dec	a
	jr	z, 00119$
	ld	a, -20 (ix)
	or	a, a
	jr	nz, 00119$
	ld	a, -19 (ix)
	or	a, a
	jr	z, 00198$
00119$:
;src/games/g4_gridpuzzle.c:82: g4.grid[0][5].tile_prop = 3; /* Rubber wall */
	ld	hl, #(_ws + 46)
	ld	(hl), #0x03
;src/games/g4_gridpuzzle.c:83: g4.grid[8][5].tile_prop = 3;
	ld	hl, #(_ws + 398)
	ld	(hl), #0x03
;src/games/g4_gridpuzzle.c:87: for (i = 0; i < G4_MAX_UNIRA; i++) {
00198$:
	ld	a, -4 (ix)
	sub	a, #0x03
	ld	a, #0x00
	rla
	ld	-9 (ix), a
	ld	-1 (ix), #0x00
00132$:
;src/games/g4_gridpuzzle.c:88: uint8_t u_cnt = (st == 4) ? 0 : (uint8_t)(2 + st);
	ld	a, -18 (ix)
	or	a, a
	jr	z, 00147$
	ld	-2 (ix), #0x00
	jr	00148$
00147$:
	ld	a, -4 (ix)
	ld	-2 (ix), a
	inc	-2 (ix)
	inc	-2 (ix)
00148$:
	ld	c, -2 (ix)
;src/games/g4_gridpuzzle.c:90: g4.uniras[i].active = 1;
	ld	a, -1 (ix)
	ld	e, a
	add	a, a
	add	a, e
	add	a, a
	add	a, a
	ld	-2 (ix), a
;src/games/g4_gridpuzzle.c:89: if (i < u_cnt) {
	ld	a, -1 (ix)
	sub	a, c
	jp	nc, 00124$
;src/games/g4_gridpuzzle.c:90: g4.uniras[i].active = 1;
	ld	de, #(_ws + 419)
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-8 (ix), l
	ld	-7 (ix), h
	ld	de, #0x0008
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	(hl), #0x01
;src/games/g4_gridpuzzle.c:91: g4.uniras[i].x = INT_TO_FX(G4_ORIGIN_X + ((i & 1) ? 144 : 16));
	ld	a, -8 (ix)
	ld	-6 (ix), a
	ld	a, -7 (ix)
	ld	-5 (ix), a
	bit	0, -1 (ix)
	jr	z, 00149$
	ld	-11 (ix), #0x90
	ld	-10 (ix), #0
	jr	00150$
00149$:
	ld	-11 (ix), #0x10
	ld	-10 (ix), #0
00150$:
	ld	de, #0x0010
	ld	l, -11 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	b, #0x04
00363$:
	sla	-3 (ix)
	rl	-2 (ix)
	djnz	00363$
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:92: g4.uniras[i].y = INT_TO_FX(G4_ORIGIN_Y + (i * 32 + 16));
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	inc	hl
	inc	hl
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	a, -1 (ix)
	ld	-3 (ix), a
	ld	-2 (ix), #0x00
	ld	a, -3 (ix)
	ld	-11 (ix), a
	ld	-10 (ix), #0x00
	ld	b, #0x05
00364$:
	sla	-11 (ix)
	rl	-10 (ix)
	djnz	00364$
	ld	de, #0x0028
	ld	l, -11 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	b, #0x04
00365$:
	sla	-3 (ix)
	rl	-2 (ix)
	djnz	00365$
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:93: g4.uniras[i].vx = 0;
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	de, #0x0004
	add	hl, de
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/games/g4_gridpuzzle.c:94: g4.uniras[i].vy = 0;
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	de, #0x0006
	add	hl, de
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/games/g4_gridpuzzle.c:95: g4.uniras[i].color_type = (st >= 3) ? 1 : 0;
	ld	de, #0x0009
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	bit	0, -9 (ix)
	ld	a, #0x01
	jr	z, 00152$
	xor	a, a
00152$:
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:96: g4.uniras[i].state = 0;
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	de, #0x000a
	add	hl, de
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:97: g4.uniras[i].stun_timer = 0;
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	de, #0x000b
	add	hl, de
	ld	(hl), #0x00
	jr	00133$
00124$:
;src/games/g4_gridpuzzle.c:99: g4.uniras[i].active = 0;
	ld	de, #(_ws + 419)
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	de, #0x0008
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	(hl), #0x00
00133$:
;src/games/g4_gridpuzzle.c:87: for (i = 0; i < G4_MAX_UNIRA; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x06
	jp	c, 00132$
;src/games/g4_gridpuzzle.c:103: for (i = 0; i < G4_MAX_WAVES; i++) g4.waves[i].active = 0;
	ld	c, #0x00
00134$:
	ld	l, c
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ld	h, #0x00
	ld	de, #(_ws + 491)
	add	hl, de
	ld	de, #0x0008
	add	hl, de
	ld	(hl), #0x00
	inc	c
	ld	a, c
	sub	a, #0x02
	jr	c, 00134$
;src/games/g4_gridpuzzle.c:104: g4_update_hud();
	call	_g4_update_hud
;src/games/g4_gridpuzzle.c:105: }
	ld	sp, ix
	pop	ix
	ret
_g4_load_stage_target_ingots_10000_37:
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x1e	; 30
	.db #0x20	; 32
	.db #0x24	; 36
;src/games/g4_gridpuzzle.c:107: static void g4_init(void) {
;	---------------------------------
; Function g4_init
; ---------------------------------
_g4_init:
;src/games/g4_gridpuzzle.c:108: backdrop_color = COL_BLACK;
	ld	hl, #_backdrop_color
	ld	(hl), #0x01
;src/games/g4_gridpuzzle.c:109: vdp_write_reg(7, COL_BLACK);
	ld	l, #0x01
	ld	a, #0x07
	call	_vdp_write_reg
;src/games/g4_gridpuzzle.c:110: vdp_load_hud_font(COL_WHITE, COL_BLACK);
	ld	l, #0x01
	ld	a, #0x0f
	call	_vdp_load_hud_font
;src/games/g4_gridpuzzle.c:111: vdp_clear_pnt(0);
	xor	a, a
	call	_vdp_clear_pnt
;src/games/g4_gridpuzzle.c:112: vdp_clear_sprites();
	call	_vdp_clear_sprites
;src/games/g4_gridpuzzle.c:114: g4.score = 0;
	ld	hl, #0x0000
	ld	((_ws + 18)), hl
	ld	((_ws + 18)+2), hl
;src/games/g4_gridpuzzle.c:115: g4.lives = 3;
	ld	hl, #_ws + 22
	ld	(hl), #0x03
;src/games/g4_gridpuzzle.c:116: g4.loop_count = 0;
	ld	hl, #_ws + 12
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:117: g4_load_stage(0);
	xor	a, a
	call	_g4_load_stage
;src/games/g4_gridpuzzle.c:118: psg_play_bgm(BGM_G4_A, 0, 0);
	ld	hl, #0x0000
	push	hl
	ld	de, #0x0000
	ld	hl, #_BGM_G4_A
	call	_psg_play_bgm
;src/games/g4_gridpuzzle.c:119: }
	ret
;src/games/g4_gridpuzzle.c:121: static void g4_try_grab_post(void) {
;	---------------------------------
; Function g4_try_grab_post
; ---------------------------------
_g4_try_grab_post:
	call	___sdcc_enter_ix
	ld	hl, #-10
	add	hl, sp
	ld	sp, hl
;src/games/g4_gridpuzzle.c:123: int16_t px_i = FX_TO_INT(g4.px);
	ld	hl, (#_ws + 0)
	ex	(sp), hl
	ld	b, #0x04
00213$:
	sra	-9 (ix)
	rr	-10 (ix)
	djnz	00213$
;src/games/g4_gridpuzzle.c:124: int16_t py_i = FX_TO_INT(g4.py);
	ld	hl, (#_ws + 2)
	ld	-8 (ix), l
	ld	-7 (ix), h
	ld	b, #0x04
00214$:
	sra	-7 (ix)
	rr	-8 (ix)
	djnz	00214$
;src/games/g4_gridpuzzle.c:126: for (r = 1; r < G4_ROWS; r += 2) {
	ld	-6 (ix), #0x01
00119$:
;src/games/g4_gridpuzzle.c:127: for (c = 1; c < G4_COLS; c += 2) {
	ld	-5 (ix), #0x01
00117$:
;src/games/g4_gridpuzzle.c:128: int16_t cx = G4_ORIGIN_X + c * 16 + 8;
	ld	l, -5 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	bc, #0x0018
	add	hl, bc
	ex	de, hl
;src/games/g4_gridpuzzle.c:129: int16_t cy = G4_ORIGIN_Y + r * 16 + 8;
	ld	l, -6 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	bc, #0x0020
	add	hl, bc
;src/games/g4_gridpuzzle.c:130: int16_t dx = px_i - cx;
	ld	a, -10 (ix)
	sub	a, e
	ld	-4 (ix), a
	ld	a, -9 (ix)
	sbc	a, d
	ld	-3 (ix), a
;src/games/g4_gridpuzzle.c:131: int16_t dy = py_i - cy;
	ld	a, -8 (ix)
	sub	a, l
	ld	-2 (ix), a
	ld	a, -7 (ix)
	sbc	a, h
	ld	-1 (ix), a
;src/games/g4_gridpuzzle.c:132: if (dx >= -20 && dx <= 20 && dy >= -20 && dy <= 20) {
	ld	a, -4 (ix)
	sub	a, #0xec
	ld	a, -3 (ix)
	rla
	ccf
	rra
	sbc	a, #0x7f
	jp	c, 00118$
	ld	c, -4 (ix)
	ld	b, -3 (ix)
	ld	a, #0x14
	cp	a, c
	ld	a, #0x00
	sbc	a, b
	jp	po, 00215$
	xor	a, #0x80
00215$:
	jp	m, 00118$
	ld	a, -2 (ix)
	sub	a, #0xec
	ld	a, -1 (ix)
	rla
	ccf
	rra
	sbc	a, #0x7f
	jp	c, 00118$
	ld	a, #0x14
	cp	a, -2 (ix)
	ld	a, #0x00
	sbc	a, -1 (ix)
	jp	po, 00216$
	xor	a, #0x80
00216$:
	jp	m, 00118$
;src/games/g4_gridpuzzle.c:133: g4.orbiting = 1;
	ld	hl, #_ws + 6
	ld	(hl), #0x01
;src/games/g4_gridpuzzle.c:134: g4.post_col = c;
	ld	hl, #(_ws + 7)
	ld	a, -5 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:135: g4.post_row = r;
	inc	hl
	ld	a, -6 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:137: if (dx > 8) g4.orbit_angle = 16;
	ld	a, #0x08
	cp	a, c
	ld	a, #0x00
	sbc	a, b
	jp	po, 00217$
	xor	a, #0x80
00217$:
	jp	p, 00108$
	ld	hl, #(_ws + 9)
	ld	(hl), #0x10
	jr	00109$
00108$:
;src/games/g4_gridpuzzle.c:138: else if (dx < -8) g4.orbit_angle = 48;
	ld	a, -4 (ix)
	sub	a, #0xf8
	ld	a, -3 (ix)
	rla
	ccf
	rra
	sbc	a, #0x7f
	jr	nc, 00105$
	ld	hl, #(_ws + 9)
	ld	(hl), #0x30
	jr	00109$
00105$:
;src/games/g4_gridpuzzle.c:139: else if (dy > 8) g4.orbit_angle = 0;
	ld	a, #0x08
	cp	a, -2 (ix)
	ld	a, #0x00
	sbc	a, -1 (ix)
	jp	po, 00218$
	xor	a, #0x80
00218$:
	jp	p, 00102$
	ld	hl, #(_ws + 9)
	ld	(hl), #0x00
	jr	00109$
00102$:
;src/games/g4_gridpuzzle.c:140: else g4.orbit_angle = 32;
	ld	hl, #(_ws + 9)
	ld	(hl), #0x20
00109$:
;src/games/g4_gridpuzzle.c:141: g4.orbit_dir = (input.held & (BTN_LEFT | BTN_UP)) ? -2 : 2;
	ld	a, (#_input + 0)
	and	a, #0x05
	jr	z, 00123$
	ld	-1 (ix), #0xfe
	jr	00124$
00123$:
	ld	-1 (ix), #0x02
00124$:
	ld	a, -1 (ix)
	ld	(#(_ws + 10)), a
;src/games/g4_gridpuzzle.c:142: psg_play_sfx(SFX_MENU_MOVE);
	ld	a, #0x09
	call	_psg_play_sfx
;src/games/g4_gridpuzzle.c:143: return;
	jr	00121$
00118$:
;src/games/g4_gridpuzzle.c:127: for (c = 1; c < G4_COLS; c += 2) {
	ld	a, -5 (ix)
	add	a, #0x02
	ld	-5 (ix), a
	sub	a, #0x0b
	jp	c, 00117$
;src/games/g4_gridpuzzle.c:126: for (r = 1; r < G4_ROWS; r += 2) {
	ld	a, -6 (ix)
	add	a, #0x02
	ld	-6 (ix), a
	sub	a, #0x09
	jp	c, 00119$
00121$:
;src/games/g4_gridpuzzle.c:147: }
	ld	sp, ix
	pop	ix
	ret
;src/games/g4_gridpuzzle.c:149: static void g4_update(void) {
;	---------------------------------
; Function g4_update
; ---------------------------------
_g4_update:
	call	___sdcc_enter_ix
	ld	hl, #-15
	add	hl, sp
	ld	sp, hl
;src/games/g4_gridpuzzle.c:153: if (g4.stage_clear_timer > 0) {
	ld	a, (#(_ws + 17) + 0)
;src/games/g4_gridpuzzle.c:156: uint8_t next = (uint8_t)((g4.stage_idx + 1) % 5);
;src/games/g4_gridpuzzle.c:153: if (g4.stage_clear_timer > 0) {
	ld	-1 (ix), a
	or	a, a
	jr	z, 00106$
;src/games/g4_gridpuzzle.c:154: g4.stage_clear_timer--;
	ld	c, -1 (ix)
	dec	c
	ld	hl, #(_ws + 17)
	ld	(hl), c
;src/games/g4_gridpuzzle.c:155: if (g4.stage_clear_timer == 0) {
	ld	a, c
	or	a, a
	jp	nz, 00250$
;src/games/g4_gridpuzzle.c:156: uint8_t next = (uint8_t)((g4.stage_idx + 1) % 5);
	ld	hl, #(_ws + 11)
	ld	l, (hl)
	ld	h, #0x00
	inc	hl
	ld	de, #0x0005
	call	__modsint
	ld	a, e
	ld	c, a
;src/games/g4_gridpuzzle.c:157: if (next == 0) g4.loop_count++;
	or	a, a
	jr	nz, 00102$
	ld	hl, #_ws + 12
	inc	(hl)
	ld	a, (hl)
00102$:
;src/games/g4_gridpuzzle.c:158: g4_load_stage(next);
	ld	a, c
	call	_g4_load_stage
;src/games/g4_gridpuzzle.c:160: return;
	jp	00250$
00106$:
;src/games/g4_gridpuzzle.c:163: if (g4.stage_idx == 4 && g4.bonus_timer > 0) {
	ld	a, (#(_ws + 11) + 0)
	cp	a, #0x04
	jr	nz, 00110$
	ld	hl, #(_ws + 15)
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	or	a, -4 (ix)
	jr	z, 00110$
;src/games/g4_gridpuzzle.c:164: g4.bonus_timer--;
	ld	c, -4 (ix)
	ld	b, -3 (ix)
	dec	bc
	ld	-2 (ix), c
	ld	-1 (ix), b
	ld	hl, #(_ws + 15)
	ld	a, -2 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -1 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:165: if (g4.bonus_timer == 0) {
	ld	a, -1 (ix)
	or	a, -2 (ix)
	jr	nz, 00110$
;src/games/g4_gridpuzzle.c:166: g4.stage_clear_timer = 30;
	inc	hl
	ld	(hl), #0x1e
;src/games/g4_gridpuzzle.c:167: return;
	jp	00250$
00110$:
;src/games/g4_gridpuzzle.c:172: if (g4.orbiting) {
	ld	a, (#(_ws + 6) + 0)
	or	a, a
	jp	z, 00150$
;src/games/g4_gridpuzzle.c:173: int16_t cx = G4_ORIGIN_X + g4.post_col * 16 + 8;
	ld	hl, #_ws + 7
	ld	l, (hl)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	bc, #0x0018
	add	hl, bc
	ex	de, hl
;src/games/g4_gridpuzzle.c:174: int16_t cy = G4_ORIGIN_Y + g4.post_row * 16 + 8;
	ld	hl, #_ws + 8
	ld	l, (hl)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	bc, #0x0020
	add	hl, bc
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/games/g4_gridpuzzle.c:175: g4.orbit_angle = (uint8_t)((g4.orbit_angle + g4.orbit_dir) & 63);
	ld	hl, #(_ws + 9)
	ld	l, (hl)
	ld	bc, #_ws + 10
	ld	a, (bc)
	add	a, l
	and	a, #0x3f
	ld	-1 (ix), a
	ld	hl, #(_ws + 9)
	ld	a, -1 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:177: g4.px = INT_TO_FX(cx + ((SIN_LUT64[g4.orbit_angle] * 16) >> 7));
	ld	a, -1 (ix)
	add	a, #<(_SIN_LUT64)
	ld	l, a
	ld	a, #0x00
	adc	a, #>(_SIN_LUT64)
	ld	h, a
	ld	a, (hl)
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	l, h
	ld	h, #0x00
	jr	nc,00920$
	dec	h
00920$:
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	(_ws), hl
;src/games/g4_gridpuzzle.c:178: g4.py = INT_TO_FX(cy + ((COS_LUT64(g4.orbit_angle) * 16) >> 7));
	ld	a, (#(_ws + 9) + 0)
	add	a, #0x10
	and	a, #0x3f
	ld	h, #0x00
	ld	l, a
	ld	de, #_SIN_LUT64
	add	hl, de
	ld	a, (hl)
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	l, h
	ld	h, #0x00
	jr	nc,00921$
	dec	h
00921$:
	ld	e, -3 (ix)
	ld	d, -2 (ix)
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	((_ws + 2)), hl
;src/games/g4_gridpuzzle.c:180: if (!(input.held & (BTN_B | BTN_UP | BTN_DOWN | BTN_LEFT | BTN_RIGHT))) {
	ld	a, (#_input + 0)
	and	a, #0x2f
	jp	nz, 00151$
;src/games/g4_gridpuzzle.c:182: g4.orbiting = 0;
	ld	hl, #(_ws + 6)
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:183: if (g4.orbit_angle < 8 || g4.orbit_angle >= 56) {
	ld	hl, #(_ws + 9)
	ld	e, (hl)
;src/games/g4_gridpuzzle.c:184: g4.dir_x = (g4.orbit_dir > 0) ? 1 : -1; g4.dir_y = 0;
;src/games/g4_gridpuzzle.c:183: if (g4.orbit_angle < 8 || g4.orbit_angle >= 56) {
	ld	a, e
	cp	a, #0x08
	jr	c, 00118$
	sub	a, #0x38
	jr	c, 00119$
00118$:
;src/games/g4_gridpuzzle.c:184: g4.dir_x = (g4.orbit_dir > 0) ? 1 : -1; g4.dir_y = 0;
	ld	a, (bc)
	ld	c, a
	xor	a, a
	sub	a, c
	jp	po, 00924$
	xor	a, #0x80
00924$:
	jp	p, 00252$
	ld	a, #0x01
	jr	00253$
00252$:
	ld	a, #0xff
00253$:
	ld	hl, #(_ws + 4)
	ld	(hl), a
	inc	hl
	ld	(hl), #0x00
	jp	00151$
00119$:
;src/games/g4_gridpuzzle.c:185: } else if (g4.orbit_angle < 24) {
	ld	a, e
	sub	a, #0x18
	jr	nc, 00116$
;src/games/g4_gridpuzzle.c:186: g4.dir_x = 0; g4.dir_y = (g4.orbit_dir > 0) ? -1 : 1;
	ld	hl, #(_ws + 4)
	ld	(hl), #0x00
	ld	a, (bc)
	ld	c, a
	xor	a, a
	sub	a, c
	jp	po, 00925$
	xor	a, #0x80
00925$:
	jp	p, 00254$
	ld	a, #0xff
	jr	00255$
00254$:
	ld	a, #0x01
00255$:
	ld	(#(_ws + 5)), a
	jp	00151$
00116$:
;src/games/g4_gridpuzzle.c:187: } else if (g4.orbit_angle < 40) {
	ld	a, e
	sub	a, #0x28
	jr	nc, 00113$
;src/games/g4_gridpuzzle.c:188: g4.dir_x = (g4.orbit_dir > 0) ? -1 : 1; g4.dir_y = 0;
	ld	a, (bc)
	ld	c, a
	xor	a, a
	sub	a, c
	jp	po, 00926$
	xor	a, #0x80
00926$:
	jp	p, 00256$
	ld	a, #0xff
	jr	00257$
00256$:
	ld	a, #0x01
00257$:
	ld	hl, #(_ws + 4)
	ld	(hl), a
	inc	hl
	ld	(hl), #0x00
	jp	00151$
00113$:
;src/games/g4_gridpuzzle.c:190: g4.dir_x = 0; g4.dir_y = (g4.orbit_dir > 0) ? 1 : -1;
	ld	hl, #(_ws + 4)
	ld	(hl), #0x00
	ld	a, (bc)
	ld	c, a
	xor	a, a
	sub	a, c
	jp	po, 00927$
	xor	a, #0x80
00927$:
	jp	p, 00258$
	ld	a, #0x01
	jr	00259$
00258$:
	ld	a, #0xff
00259$:
	ld	(#(_ws + 5)), a
	jp	00151$
00150$:
;src/games/g4_gridpuzzle.c:195: fx16_t spd = 24;
	ld	de, #0x0018
;src/games/g4_gridpuzzle.c:196: if ((g4.dir_x > 0 && (input.held & BTN_RIGHT)) ||
	ld	hl, #(_ws + 4)
	ld	c, (hl)
	xor	a, a
	sub	a, c
	jp	po, 00928$
	xor	a, #0x80
00928$:
	jp	p, 00128$
	ld	a, (#_input + 0)
	bit	3, a
	jr	nz, 00124$
00128$:
;src/games/g4_gridpuzzle.c:197: (g4.dir_x < 0 && (input.held & BTN_LEFT)) ||
	bit	7, c
	jr	z, 00130$
	ld	a, (#_input + 0)
	bit	2, a
	jr	nz, 00124$
00130$:
;src/games/g4_gridpuzzle.c:198: (g4.dir_y > 0 && (input.held & BTN_DOWN)) ||
	ld	hl, #_ws + 5
	ld	b, (hl)
	xor	a, a
	sub	a, b
	jp	po, 00933$
	xor	a, #0x80
00933$:
	jp	p, 00132$
	ld	a, (#_input + 0)
	bit	1, a
	jr	nz, 00124$
00132$:
;src/games/g4_gridpuzzle.c:199: (g4.dir_y < 0 && (input.held & BTN_UP))) {
	bit	7, b
	jr	z, 00125$
	ld	a, (#_input + 0)
	rrca
	jr	nc, 00125$
00124$:
;src/games/g4_gridpuzzle.c:200: spd = 36;
	ld	de, #0x0024
00125$:
;src/games/g4_gridpuzzle.c:202: g4.px += (g4.dir_x * spd);
	ld	hl, (#_ws + 0)
	ld	a, c
	rlca
	sbc	a, a
	push	hl
	push	de
	ld	l, c
	ld	h, a
	call	__mulint
	ld	c, e
	ld	b, d
	pop	de
	pop	hl
	add	hl, bc
	ld	(_ws), hl
;src/games/g4_gridpuzzle.c:203: g4.py += (g4.dir_y * spd);
	ld	bc, (#(_ws + 2) + 0)
	ld	a, (#(_ws + 5) + 0)
	ld	l, a
	rlca
	sbc	a, a
	push	bc
	ld	h, a
	call	__mulint
	pop	bc
	ex	de, hl
	add	hl, bc
	ld	((_ws + 2)), hl
;src/games/g4_gridpuzzle.c:205: if (FX_TO_INT(g4.px) < G4_ORIGIN_X + 8) {
	ld	hl, (#_ws + 0)
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	b, #0x04
00937$:
	sra	-1 (ix)
	rr	-2 (ix)
	djnz	00937$
	ld	a, -2 (ix)
	sub	a, #0x18
	ld	a, -1 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00136$
;src/games/g4_gridpuzzle.c:206: g4.px = INT_TO_FX(G4_ORIGIN_X + 8);
	ld	hl, #0x0180
	ld	(_ws), hl
;src/games/g4_gridpuzzle.c:207: g4.dir_x = 1;
	ld	hl, #(_ws + 4)
	ld	(hl), #0x01
	jr	00137$
00136$:
;src/games/g4_gridpuzzle.c:208: } else if (FX_TO_INT(g4.px) > G4_ORIGIN_X + (G4_COLS - 1) * 16 + 8) {
	ld	a, #0xb8
	cp	a, -2 (ix)
	ld	a, #0x00
	sbc	a, -1 (ix)
	jr	nc, 00137$
;src/games/g4_gridpuzzle.c:209: g4.px = INT_TO_FX(G4_ORIGIN_X + (G4_COLS - 1) * 16 + 8);
	ld	hl, #0x0b80
	ld	(_ws), hl
;src/games/g4_gridpuzzle.c:210: g4.dir_x = -1;
	ld	hl, #(_ws + 4)
	ld	(hl), #0xff
00137$:
;src/games/g4_gridpuzzle.c:203: g4.py += (g4.dir_y * spd);
	ld	hl, (#(_ws + 2) + 0)
;src/games/g4_gridpuzzle.c:212: if (FX_TO_INT(g4.py) < G4_ORIGIN_Y + 8) {
	ld	b, #0x04
00938$:
	sra	h
	rr	l
	djnz	00938$
	ld	a, l
	sub	a, #0x20
	ld	a, h
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00141$
;src/games/g4_gridpuzzle.c:213: g4.py = INT_TO_FX(G4_ORIGIN_Y + 8);
	ld	hl, #0x0200
	ld	((_ws + 2)), hl
;src/games/g4_gridpuzzle.c:214: g4.dir_y = 1;
	ld	hl, #(_ws + 5)
	ld	(hl), #0x01
	jr	00142$
00141$:
;src/games/g4_gridpuzzle.c:215: } else if (FX_TO_INT(g4.py) > G4_ORIGIN_Y + (G4_ROWS - 1) * 16 + 8) {
	ld	a, #0xa0
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jr	nc, 00142$
;src/games/g4_gridpuzzle.c:216: g4.py = INT_TO_FX(G4_ORIGIN_Y + (G4_ROWS - 1) * 16 + 8);
	ld	hl, #0x0a00
	ld	((_ws + 2)), hl
;src/games/g4_gridpuzzle.c:217: g4.dir_y = -1;
	ld	hl, #(_ws + 5)
	ld	(hl), #0xff
00142$:
;src/games/g4_gridpuzzle.c:221: if ((input.pressed & BTN_B) ||
	ld	a, (#(_input + 2) + 0)
	bit	5, a
	jr	nz, 00143$
;src/games/g4_gridpuzzle.c:222: (g4.dir_x != 0 && (input.held & (BTN_UP | BTN_DOWN))) ||
	ld	a, (#(_ws + 4) + 0)
	or	a, a
	jr	z, 00148$
	ld	a, (#_input + 0)
	and	a, #0x03
	jr	nz, 00143$
00148$:
;src/games/g4_gridpuzzle.c:223: (g4.dir_y != 0 && (input.held & (BTN_LEFT | BTN_RIGHT)))) {
	ld	a, (#(_ws + 5) + 0)
	or	a, a
	jr	z, 00151$
	ld	a, (#_input + 0)
	and	a, #0x0c
	jr	z, 00151$
00143$:
;src/games/g4_gridpuzzle.c:224: g4_try_grab_post();
	call	_g4_try_grab_post
00151$:
;src/games/g4_gridpuzzle.c:229: if (input.pressed & BTN_A) {
	ld	hl, #_input+2
;src/games/g4_gridpuzzle.c:177: g4.px = INT_TO_FX(cx + ((SIN_LUT64[g4.orbit_angle] * 16) >> 7));
;src/games/g4_gridpuzzle.c:178: g4.py = INT_TO_FX(cy + ((COS_LUT64(g4.orbit_angle) * 16) >> 7));
;src/games/g4_gridpuzzle.c:184: g4.dir_x = (g4.orbit_dir > 0) ? 1 : -1; g4.dir_y = 0;
;src/games/g4_gridpuzzle.c:230: for (i = 0; i < G4_MAX_WAVES; i++) {
;src/games/g4_gridpuzzle.c:229: if (input.pressed & BTN_A) {
	bit	4, (hl)
	jr	z, 00156$
;src/games/g4_gridpuzzle.c:230: for (i = 0; i < G4_MAX_WAVES; i++) {
	ld	c, #0x00
00240$:
;src/games/g4_gridpuzzle.c:231: if (!g4.waves[i].active) {
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	add	a, #<((_ws + 491))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_ws + 491))
	ld	d, a
	ld	hl, #0x0008
	add	hl, de
	ld	a, (hl)
	or	a, a
	jr	nz, 00241$
;src/games/g4_gridpuzzle.c:232: g4.waves[i].active = 1;
	ld	(hl), #0x01
;src/games/g4_gridpuzzle.c:233: g4.waves[i].x = g4.px;
	ld	bc, (#_ws + 0)
	ld	l, e
	ld	h, d
	ld	(hl), c
	inc	hl
	ld	(hl), b
;src/games/g4_gridpuzzle.c:234: g4.waves[i].y = g4.py;
	ld	c, e
	ld	b, d
	inc	bc
	inc	bc
	ld	hl, (#(_ws + 2) + 0)
	ld	a, l
	ld	(bc), a
	inc	bc
	ld	a, h
	ld	(bc), a
;src/games/g4_gridpuzzle.c:235: g4.waves[i].vx = (g4.dir_x * 56);
	ld	hl, #0x0004
	add	hl, de
	ld	c, l
	ld	b, h
	ld	a, (#(_ws + 4) + 0)
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
	push	de
	ld	e, l
	ld	d, h
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	pop	de
	ld	a, l
	ld	(bc), a
	inc	bc
	ld	a, h
	ld	(bc), a
;src/games/g4_gridpuzzle.c:236: g4.waves[i].vy = (g4.dir_y * 56);
	ld	hl, #0x0006
	add	hl, de
	ex	de, hl
	ld	a, (#(_ws + 5) + 0)
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	a, l
	ld	(de), a
	inc	de
	ld	a, h
	ld	(de), a
;src/games/g4_gridpuzzle.c:237: psg_play_sfx(SFX_SHOT);
	ld	a, #0x06
	call	_psg_play_sfx
;src/games/g4_gridpuzzle.c:238: break;
	jr	00156$
00241$:
;src/games/g4_gridpuzzle.c:230: for (i = 0; i < G4_MAX_WAVES; i++) {
	inc	c
	ld	a, c
	sub	a, #0x02
	jr	c, 00240$
00156$:
;src/games/g4_gridpuzzle.c:244: px_i = FX_TO_INT(g4.px);
	ld	de, (#_ws + 0)
	ld	b, #0x04
00945$:
	sra	d
	rr	e
	djnz	00945$
;src/games/g4_gridpuzzle.c:245: py_i = FX_TO_INT(g4.py);
	ld	hl, (#(_ws + 2) + 0)
	ld	b, #0x04
00946$:
	sra	h
	rr	l
	djnz	00946$
;src/games/g4_gridpuzzle.c:246: c = (uint8_t)((px_i - G4_ORIGIN_X) >> 4);
	ld	a, e
	add	a, #0xf0
	ld	e, a
	ld	a, d
	adc	a, #0xff
	ld	d, a
	ld	b, #0x04
00947$:
	sra	d
	rr	e
	djnz	00947$
	ld	-2 (ix), e
;src/games/g4_gridpuzzle.c:247: r = (uint8_t)((py_i - G4_ORIGIN_Y) >> 4);
	ld	de, #0xffe8
	add	hl, de
	ex	de, hl
	ld	b, #0x04
00948$:
	sra	d
	rr	e
	djnz	00948$
;src/games/g4_gridpuzzle.c:249: G4Cell *cell = &g4.grid[r][c];
;src/games/g4_gridpuzzle.c:254: if (g4.ingots_left > 0) g4.ingots_left--;
;src/games/g4_gridpuzzle.c:255: g4.score += 100;
;src/games/g4_gridpuzzle.c:248: if (r < G4_ROWS && c < G4_COLS) {
	ld	-1 (ix), e
	ld	a, e
	sub	a, #0x09
	jp	nc, 00393$
	ld	a, -2 (ix)
	sub	a, #0x0b
	jp	nc, 00393$
;src/games/g4_gridpuzzle.c:249: G4Cell *cell = &g4.grid[r][c];
	ld	c, -1 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	ld	de, #(_ws + 23)
	add	hl, de
	ld	a, -2 (ix)
	add	a, a
	add	a, a
	ld	e, a
	ld	d, #0x00
	add	hl, de
;src/games/g4_gridpuzzle.c:250: if (cell->spin_timer == 0) {
	ld	-9 (ix), l
	ld	-8 (ix), h
	inc	hl
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (hl)
	ld	-1 (ix), a
	or	a, a
	jp	nz, 00172$
;src/games/g4_gridpuzzle.c:251: if (cell->state == INGOT_HIDDEN) {
	ld	a, -9 (ix)
	ld	-5 (ix), a
	ld	a, -8 (ix)
	ld	-4 (ix), a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	ld	-3 (ix), a
;src/games/g4_gridpuzzle.c:253: cell->target_state = INGOT_VISIBLE;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	ld	-2 (ix), l
	ld	-1 (ix), h
;src/games/g4_gridpuzzle.c:251: if (cell->state == INGOT_HIDDEN) {
	ld	a, -3 (ix)
	dec	a
	jr	nz, 00169$
;src/games/g4_gridpuzzle.c:252: cell->spin_timer = 12;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), #0x0c
;src/games/g4_gridpuzzle.c:253: cell->target_state = INGOT_VISIBLE;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	(hl), #0x04
;src/games/g4_gridpuzzle.c:254: if (g4.ingots_left > 0) g4.ingots_left--;
	ld	a, (#(_ws + 13) + 0)
	ld	-1 (ix), a
	or	a, a
	jr	z, 00158$
	ld	a, -1 (ix)
	dec	a
	ld	(#(_ws + 13)), a
00158$:
;src/games/g4_gridpuzzle.c:255: g4.score += 100;
	ld	hl, (#(_ws + 18) + 0)
	ld	bc, (#(_ws + 18) + 2)
	push	de
	ld	de, #0x0064
	add	hl, de
	pop	de
	jr	nc, 00951$
	inc	bc
00951$:
	ld	((_ws + 18)), hl
	ld	((_ws + 18)+2), bc
;src/games/g4_gridpuzzle.c:256: psg_play_sfx(SFX_COIN);
	ld	a, #0x02
	call	_psg_play_sfx
	jp	00172$
00169$:
;src/games/g4_gridpuzzle.c:257: } else if (g4.reversible && cell->state == INGOT_VISIBLE) {
	ld	a, (#_ws + 14)
	or	a, a
	jr	z, 00165$
	ld	a, -3 (ix)
	sub	a, #0x04
	jr	nz, 00165$
;src/games/g4_gridpuzzle.c:258: cell->spin_timer = 12;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), #0x0c
;src/games/g4_gridpuzzle.c:259: cell->target_state = INGOT_HIDDEN;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	(hl), #0x01
;src/games/g4_gridpuzzle.c:260: g4.ingots_left++;
	ld	a, (#(_ws + 13) + 0)
	inc	a
	ld	(#(_ws + 13)), a
	jr	00172$
00165$:
;src/games/g4_gridpuzzle.c:261: } else if (cell->state == INGOT_BONUS_GREEN || cell->state == INGOT_BONUS_RED) {
	ld	a, -3 (ix)
	sub	a, #0x06
	ld	a, #0x01
	jr	z, 00955$
	xor	a, a
00955$:
	ld	c, a
	ld	a, -3 (ix)
	sub	a, #0x05
	jr	z, 00161$
	ld	a, c
	or	a, a
	jr	z, 00172$
00161$:
;src/games/g4_gridpuzzle.c:262: g4.score += (cell->state == INGOT_BONUS_RED) ? 500 : 300;
	push	bc
	ld	de, #(_ws + 18)
	ld	hl, #4
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
	pop	bc
	ld	a, c
	or	a, a
	jr	z, 00260$
	ld	-2 (ix), #0xf4
	ld	-1 (ix), #0x01
	jr	00261$
00260$:
	ld	-2 (ix), #0x2c
	ld	-1 (ix), #0x01
00261$:
	ld	c, -2 (ix)
	ld	a, -1 (ix)
	ld	b, a
	rlca
	sbc	hl, hl
	ld	a, c
	add	a, -13 (ix)
	ld	c, a
	ld	a, b
	adc	a, -12 (ix)
	ld	b, a
	ld	a, l
	adc	a, -11 (ix)
	ld	l, a
	ld	a, h
	adc	a, -10 (ix)
	ld	h, a
	ld	((_ws + 18)), bc
	ld	((_ws + 18)+2), hl
;src/games/g4_gridpuzzle.c:263: cell->state = INGOT_NONE;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:264: if (g4.ingots_left > 0) g4.ingots_left--;
	ld	a, (#(_ws + 13) + 0)
	or	a, a
	jr	z, 00160$
	dec	a
	ld	(#(_ws + 13)), a
00160$:
;src/games/g4_gridpuzzle.c:265: psg_play_sfx(SFX_COIN);
	ld	a, #0x02
	call	_psg_play_sfx
00172$:
;src/games/g4_gridpuzzle.c:268: if (cell->tile_prop == 3) {
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	cp	a, #0x03
	jr	nz, 00393$
;src/games/g4_gridpuzzle.c:269: g4.dir_x = -g4.dir_x;
	ld	a, (#(_ws + 4) + 0)
	neg
	ld	hl, #(_ws + 4)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:270: g4.dir_y = -g4.dir_y;
	ld	a, (#(_ws + 5) + 0)
	neg
	inc	hl
	ld	(hl), a
;src/games/g4_gridpuzzle.c:274: for (r = 0; r < G4_ROWS; r++) {
00393$:
	ld	-2 (ix), #0x00
;src/games/g4_gridpuzzle.c:275: for (c = 0; c < G4_COLS; c++) {
00391$:
	ld	c, -2 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	ex	de, hl
	ld	hl, #(_ws + 23)
	add	hl, de
	ld	-11 (ix), l
	ld	-10 (ix), h
	ld	-1 (ix), #0x00
00242$:
;src/games/g4_gridpuzzle.c:276: G4Cell *cell = &g4.grid[r][c];
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, -11 (ix)
	ld	c, a
	ld	a, #0x00
	adc	a, -10 (ix)
;src/games/g4_gridpuzzle.c:277: if (cell->spin_timer > 0) {
	ld	-9 (ix), c
	ld	-8 (ix), a
	ld	l, c
	ld	h, a
	inc	hl
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (hl)
	ld	-3 (ix), a
	or	a, a
	jr	z, 00243$
;src/games/g4_gridpuzzle.c:278: cell->spin_timer--;
	dec	-3 (ix)
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:279: if (cell->spin_timer == 9) cell->state = INGOT_SPIN_1;
	ld	a, -9 (ix)
	ld	-5 (ix), a
	ld	a, -8 (ix)
	ld	-4 (ix), a
	ld	a, -3 (ix)
	sub	a, #0x09
	jr	nz, 00184$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x02
	jr	00243$
00184$:
;src/games/g4_gridpuzzle.c:280: else if (cell->spin_timer == 6) cell->state = INGOT_SPIN_2;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, (hl)
	ld	-3 (ix), a
	sub	a, #0x06
	jr	nz, 00181$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x03
	jr	00243$
00181$:
;src/games/g4_gridpuzzle.c:281: else if (cell->spin_timer == 0) cell->state = cell->target_state;
	ld	a, -3 (ix)
	or	a, a
	jr	nz, 00243$
	ld	a, -9 (ix)
	ld	-7 (ix), a
	ld	a, -8 (ix)
	ld	-6 (ix), a
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), a
00243$:
;src/games/g4_gridpuzzle.c:275: for (c = 0; c < G4_COLS; c++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x0b
	jp	c, 00242$
;src/games/g4_gridpuzzle.c:274: for (r = 0; r < G4_ROWS; r++) {
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x09
	jp	c, 00391$
;src/games/g4_gridpuzzle.c:287: for (i = 0; i < G4_MAX_WAVES; i++) {
	ld	c, #0x00
00248$:
;src/games/g4_gridpuzzle.c:289: if (!g4.waves[i].active) continue;
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	ld	-1 (ix), a
	ld	a, #<((_ws + 491))
	add	a, -1 (ix)
	ld	-9 (ix), a
	ld	a, #>((_ws + 491))
	adc	a, #0x00
	ld	-8 (ix), a
	ld	de, #0x0008
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (hl)
	or	a, a
	jp	z, 00206$
;src/games/g4_gridpuzzle.c:290: g4.waves[i].x += g4.waves[i].vx;
	ld	e, -9 (ix)
	ld	d, -8 (ix)
	ld	a, (de)
	ld	-5 (ix), a
	inc	de
	ld	a, (de)
	ld	-4 (ix), a
	dec	de
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	inc	hl
	ld	b, (hl)
	add	a, -5 (ix)
	ld	-3 (ix), a
	ld	a, b
	adc	a, -4 (ix)
	ld	-2 (ix), a
	ld	l, e
	ld	h, d
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:291: g4.waves[i].y += g4.waves[i].vy;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	a, (hl)
	inc	hl
	ld	b, (hl)
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	push	af
	push	bc
	ld	bc, #0x0006
	add	hl, bc
	pop	bc
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	pop	af
	add	a, l
	ld	-5 (ix), a
	ld	a, b
	adc	a, h
	ld	-4 (ix), a
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	a, -5 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -4 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:292: if (FX_TO_INT(g4.waves[i].x) < 16 || FX_TO_INT(g4.waves[i].x) > 240 ||
	ex	de, hl
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	b, #0x04
00963$:
	sra	d
	rr	e
	djnz	00963$
	ld	a, e
	sub	a, #0x10
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00192$
	ld	a, #0xf0
	cp	a, e
	ld	a, #0x00
	sbc	a, d
	jr	c, 00192$
;src/games/g4_gridpuzzle.c:293: FX_TO_INT(g4.waves[i].y) < 16 || FX_TO_INT(g4.waves[i].y) > 184) {
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	b, #0x04
00964$:
	sra	d
	rr	e
	djnz	00964$
	ld	a, e
	sub	a, #0x10
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00192$
	ld	a, #0xb8
	cp	a, e
	ld	a, #0x00
	sbc	a, d
	jr	nc, 00405$
00192$:
;src/games/g4_gridpuzzle.c:294: g4.waves[i].active = 0;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:295: continue;
	jp	00206$
;src/games/g4_gridpuzzle.c:297: for (u = 0; u < G4_MAX_UNIRA; u++) {
00405$:
	ld	a, -1 (ix)
	ld	-8 (ix), a
	ld	-1 (ix), #0x00
00246$:
;src/games/g4_gridpuzzle.c:298: if (g4.uniras[u].active && g4.uniras[u].state == 0) {
	ld	a, -1 (ix)
	ld	e, a
	add	a, a
	add	a, e
	add	a, a
	add	a, a
	add	a, #<((_ws + 419))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_ws + 419))
	ld	d, a
	push	de
	pop	iy
	ld	a, 8 (iy)
	or	a, a
	jp	z, 00247$
	ld	hl, #0x000a
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (hl)
	or	a, a
	jp	nz, 00247$
;src/games/g4_gridpuzzle.c:299: int16_t dx = FX_TO_INT(g4.waves[i].x) - FX_TO_INT(g4.uniras[u].x);
	ld	a, #<((_ws + 491))
	add	a, -8 (ix)
	ld	-5 (ix), a
	ld	a, #>((_ws + 491))
	adc	a, #0x00
	ld	-4 (ix), a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	-10 (ix), a
	ld	-9 (ix), h
	ld	b, #0x04
00965$:
	sra	-9 (ix)
	rr	-10 (ix)
	djnz	00965$
	ld	l, e
	ld	h, d
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	b, #0x04
00966$:
	sra	h
	rr	l
	djnz	00966$
	ld	a, -10 (ix)
	sub	a, l
	ld	-3 (ix), a
	ld	a, -9 (ix)
	sbc	a, h
	ld	-2 (ix), a
;src/games/g4_gridpuzzle.c:300: int16_t dy = FX_TO_INT(g4.waves[i].y) - FX_TO_INT(g4.uniras[u].y);
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	-10 (ix), a
	ld	-9 (ix), h
	ld	b, #0x04
00967$:
	sra	-9 (ix)
	rr	-10 (ix)
	djnz	00967$
	ld	l, e
	ld	h, d
	inc	hl
	inc	hl
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	b, #0x04
00968$:
	sra	h
	rr	l
	djnz	00968$
	ld	a, -10 (ix)
	sub	a, l
	ld	b, a
	ld	a, -9 (ix)
	sbc	a, h
	ld	l, a
;src/games/g4_gridpuzzle.c:301: if (dx > -12 && dx < 12 && dy > -12 && dy < 12) {
	ld	a, #0xf4
	cp	a, -3 (ix)
	ld	a, #0xff
	sbc	a, -2 (ix)
	jp	po, 00969$
	xor	a, #0x80
00969$:
	jp	p, 00247$
	ld	a, -3 (ix)
	sub	a, #0x0c
	ld	a, -2 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00247$
	ld	a, #0xf4
	cp	a, b
	ld	a, #0xff
	sbc	a, l
	jp	po, 00970$
	xor	a, #0x80
00970$:
	jp	p, 00247$
	ld	a, b
	sub	a, #0x0c
	ld	a, l
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00247$
;src/games/g4_gridpuzzle.c:302: g4.uniras[u].state = 1;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), #0x01
;src/games/g4_gridpuzzle.c:303: g4.uniras[u].stun_timer = 180;
	ld	hl, #0x000b
	add	hl, de
	ld	(hl), #0xb4
;src/games/g4_gridpuzzle.c:304: g4.waves[i].active = 0;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	de, #0x0008
	add	hl, de
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:305: psg_play_sfx(SFX_STOMP);
	push	bc
	ld	a, #0x03
	call	_psg_play_sfx
	pop	bc
;src/games/g4_gridpuzzle.c:306: break;
	jr	00206$
00247$:
;src/games/g4_gridpuzzle.c:297: for (u = 0; u < G4_MAX_UNIRA; u++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x06
	jp	c, 00246$
00206$:
;src/games/g4_gridpuzzle.c:287: for (i = 0; i < G4_MAX_WAVES; i++) {
	inc	c
	ld	a, c
	sub	a, #0x02
	jp	c, 00248$
;src/games/g4_gridpuzzle.c:312: for (i = 0; i < G4_MAX_UNIRA; i++) {
	ld	-1 (ix), #0x00
00249$:
;src/games/g4_gridpuzzle.c:313: G4Unira *u = &g4.uniras[i];
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	ld	-2 (ix), a
	ld	de, #(_ws + 419)
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	a, -3 (ix)
	ld	-9 (ix), a
	ld	a, -2 (ix)
	ld	-8 (ix), a
;src/games/g4_gridpuzzle.c:315: if (!u->active) continue;
	ld	de, #0x0008
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (hl)
	ld	-2 (ix), a
	or	a, a
	jp	z, 00232$
;src/games/g4_gridpuzzle.c:316: if (u->state == 0) {
	ld	de, #0x000a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ex	(sp), hl
	pop	hl
	push	hl
	ld	c, (hl)
;src/games/g4_gridpuzzle.c:318: u->x += (FX_TO_INT(g4.px) > FX_TO_INT(u->x)) ? 8 : -8;
	ld	a, -9 (ix)
	ld	-5 (ix), a
	ld	a, -8 (ix)
	ld	-4 (ix), a
;src/games/g4_gridpuzzle.c:319: u->y += (FX_TO_INT(g4.py) > FX_TO_INT(u->y)) ? 8 : -8;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/games/g4_gridpuzzle.c:325: u->x += u->vx;
	ld	de, #0x0004
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-13 (ix), l
	ld	-12 (ix), h
;src/games/g4_gridpuzzle.c:326: u->y += u->vy;
	ld	de, #0x0006
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-11 (ix), l
	ld	-10 (ix), h
;src/games/g4_gridpuzzle.c:316: if (u->state == 0) {
	ld	a, c
	or	a, a
	jp	nz, 00223$
;src/games/g4_gridpuzzle.c:318: u->x += (FX_TO_INT(g4.px) > FX_TO_INT(u->x)) ? 8 : -8;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	hl, (#_ws + 0)
	ld	a, #0x04
00971$:
	sra	h
	rr	l
	dec	a
	jr	nz, 00971$
	ld	e, c
	ld	d, b
	ld	a, #0x04
00972$:
	sra	d
	rr	e
	dec	a
	jr	nz, 00972$
	ld	a, e
	sub	a, l
	ld	a, d
	sbc	a, h
	jp	po, 00973$
	xor	a, #0x80
00973$:
	jp	p, 00262$
	ld	hl, #0x0008
	jr	00263$
00262$:
	ld	hl, #0xfff8
00263$:
	add	hl, bc
	ex	de, hl
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/games/g4_gridpuzzle.c:319: u->y += (FX_TO_INT(g4.py) > FX_TO_INT(u->y)) ? 8 : -8;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	hl, (#(_ws + 2) + 0)
	ld	a, #0x04
00974$:
	sra	h
	rr	l
	dec	a
	jr	nz, 00974$
	ld	e, c
	ld	d, b
	ld	a, #0x04
00975$:
	sra	d
	rr	e
	dec	a
	jr	nz, 00975$
	ld	a, e
	sub	a, l
	ld	a, d
	sbc	a, h
	jp	po, 00976$
	xor	a, #0x80
00976$:
	jp	p, 00264$
	ld	hl, #0x0008
	jr	00265$
00264$:
	ld	hl, #0xfff8
00265$:
	add	hl, bc
	ex	de, hl
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), e
	inc	hl
	ld	(hl), d
	jp	00224$
00223$:
;src/games/g4_gridpuzzle.c:320: } else if (u->state == 1) {
	ld	a, c
	dec	a
	jr	nz, 00220$
;src/games/g4_gridpuzzle.c:321: u->stun_timer--;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	de, #0x000b
	add	hl, de
;src/games/g4_gridpuzzle.c:322: if (u->stun_timer == 0) u->state = 0;
	dec	(hl)
	ld	a, (hl)
	jp	nz, 00224$
	pop	hl
	ld	(hl), #0x00
	push	hl
	jp	00224$
00220$:
;src/games/g4_gridpuzzle.c:323: } else if (u->state == 2) {
	ld	a, c
	sub	a, #0x02
	jp	nz, 00224$
;src/games/g4_gridpuzzle.c:325: u->x += u->vx;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	pop	de
	pop	hl
	push	hl
	push	de
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	add	hl, bc
	ex	de, hl
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/games/g4_gridpuzzle.c:326: u->y += u->vy;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	add	hl, bc
	ex	de, hl
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/games/g4_gridpuzzle.c:327: if (FX_TO_INT(u->x) <= G4_ORIGIN_X + 8 || FX_TO_INT(u->x) >= 224 ||
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	c, (hl)
	inc	hl
	ld	e, (hl)
	ld	b, #0x04
00981$:
	sra	e
	rr	c
	djnz	00981$
	ld	a, #0x18
	cp	a, c
	ld	a, #0x00
	sbc	a, e
	jp	po, 00982$
	xor	a, #0x80
00982$:
	jp	p, 00212$
	ld	a, c
	sub	a, #0xe0
	ld	a, e
	sbc	a, #0x00
	jr	nc, 00212$
;src/games/g4_gridpuzzle.c:328: FX_TO_INT(u->y) <= G4_ORIGIN_Y + 8 || FX_TO_INT(u->y) >= 176) {
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	c, (hl)
	inc	hl
	ld	l, (hl)
	ld	b, #0x04
00983$:
	sra	l
	rr	c
	djnz	00983$
	ld	a, #0x20
	cp	a, c
	ld	a, #0x00
	sbc	a, l
	jp	po, 00984$
	xor	a, #0x80
00984$:
	jp	p, 00212$
	ld	a, c
	sub	a, #0xb0
	ld	a, l
	sbc	a, #0x00
	jr	c, 00224$
00212$:
;src/games/g4_gridpuzzle.c:329: u->active = 0;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), #0x00
;src/games/g4_gridpuzzle.c:330: g4.score += 500;
	ld	hl, (#(_ws + 18) + 0)
	ld	bc, (#(_ws + 18) + 2)
	push	de
	ld	de, #0x01f4
	add	hl, de
	pop	de
	jr	nc, 00985$
	inc	bc
00985$:
	ld	((_ws + 18)), hl
	ld	((_ws + 18)+2), bc
;src/games/g4_gridpuzzle.c:331: psg_play_sfx(SFX_EXPLODE);
	ld	a, #0x07
	call	_psg_play_sfx
00224$:
;src/games/g4_gridpuzzle.c:335: dx = FX_TO_INT(g4.px) - FX_TO_INT(u->x);
	ld	hl, #_ws
	ld	a, (hl)
	ld	-7 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-6 (ix), a
	ld	b, #0x04
00986$:
	sra	-6 (ix)
	rr	-7 (ix)
	djnz	00986$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	ld	-5 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-4 (ix), a
	ld	b, #0x04
00987$:
	sra	-4 (ix)
	rr	-5 (ix)
	djnz	00987$
	ld	a, -7 (ix)
	sub	a, -5 (ix)
	ld	-9 (ix), a
	ld	a, -6 (ix)
	sbc	a, -4 (ix)
	ld	-8 (ix), a
;src/games/g4_gridpuzzle.c:336: dy = FX_TO_INT(g4.py) - FX_TO_INT(u->y);
	ld	hl, #(_ws + 2)
	ld	a, (hl)
	ld	-5 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-4 (ix), a
	ld	a, -5 (ix)
	ld	-7 (ix), a
	ld	a, -4 (ix)
	ld	-6 (ix), a
	ld	b, #0x04
00988$:
	sra	-6 (ix)
	rr	-7 (ix)
	djnz	00988$
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	a, (hl)
	ld	-3 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-5 (ix), a
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	b, #0x04
00989$:
	sra	-4 (ix)
	rr	-5 (ix)
	djnz	00989$
	ld	a, -7 (ix)
	sub	a, -5 (ix)
	ld	-3 (ix), a
	ld	a, -6 (ix)
	sbc	a, -4 (ix)
	ld	-2 (ix), a
;src/games/g4_gridpuzzle.c:337: if (dx > -12 && dx < 12 && dy > -12 && dy < 12) {
	ld	a, #0xf4
	cp	a, -9 (ix)
	ld	a, #0xff
	sbc	a, -8 (ix)
	jp	po, 00990$
	xor	a, #0x80
00990$:
	jp	p, 00232$
	ld	a, -9 (ix)
	ld	-5 (ix), a
	ld	a, -8 (ix)
	ld	-4 (ix), a
	ld	a, -5 (ix)
	sub	a, #0x0c
	ld	a, -4 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jp	nc, 00232$
	ld	a, #0xf4
	cp	a, -3 (ix)
	ld	a, #0xff
	sbc	a, -2 (ix)
	jp	po, 00991$
	xor	a, #0x80
00991$:
	jp	p, 00232$
	ld	a, -3 (ix)
	sub	a, #0x0c
	ld	a, -2 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00232$
;src/games/g4_gridpuzzle.c:338: if (u->state == 1) {
	pop	hl
	push	hl
	ld	c, (hl)
	dec	c
	jr	nz, 00232$
;src/games/g4_gridpuzzle.c:339: u->state = 2;
	pop	hl
	ld	(hl), #0x02
	push	hl
;src/games/g4_gridpuzzle.c:340: u->vx = (g4.dir_x * 64);
	ld	a, (#(_ws + 4) + 0)
	ld	-2 (ix), a
	ld	-3 (ix), a
	rlca
	sbc	a, a
	ld	-2 (ix), a
	ld	b, #0x06
00994$:
	sla	-3 (ix)
	rl	-2 (ix)
	djnz	00994$
	pop	de
	pop	hl
	push	hl
	push	de
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:341: u->vy = (g4.dir_y * 64);
	ld	a, (#(_ws + 5) + 0)
	ld	-2 (ix), a
	ld	-3 (ix), a
	rlca
	sbc	a, a
	ld	-2 (ix), a
	ld	b, #0x06
00995$:
	sla	-3 (ix)
	rl	-2 (ix)
	djnz	00995$
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g4_gridpuzzle.c:342: psg_play_sfx(SFX_STOMP);
	ld	a, #0x03
	call	_psg_play_sfx
00232$:
;src/games/g4_gridpuzzle.c:312: for (i = 0; i < G4_MAX_UNIRA; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x06
	jp	c, 00249$
;src/games/g4_gridpuzzle.c:347: if (g4.ingots_left == 0) {
	ld	a, (#(_ws + 13) + 0)
	or	a, a
	jr	nz, 00237$
;src/games/g4_gridpuzzle.c:348: if (g4.stage_idx == 4) g4.score += 10000;
	ld	a, (#(_ws + 11) + 0)
	cp	a, #0x04
	jr	nz, 00235$
	ld	hl, (#(_ws + 18) + 0)
	ld	bc, (#(_ws + 18) + 2)
	push	de
	ld	de, #0x2710
	add	hl, de
	pop	de
	jr	nc, 00998$
	inc	bc
00998$:
	ld	((_ws + 18)), hl
	ld	((_ws + 18)+2), bc
00235$:
;src/games/g4_gridpuzzle.c:349: g4.stage_clear_timer = 60;
	ld	hl, #(_ws + 17)
	ld	(hl), #0x3c
;src/games/g4_gridpuzzle.c:350: psg_play_sfx(SFX_POWERUP);
	ld	a, #0x05
	call	_psg_play_sfx
00237$:
;src/games/g4_gridpuzzle.c:353: if ((frame_cnt & 15) == 0) g4_update_hud();
	ld	a, (_frame_cnt)
	and	a, #0x0f
	jr	nz, 00250$
	call	_g4_update_hud
00250$:
;src/games/g4_gridpuzzle.c:354: }
	ld	sp, ix
	pop	ix
	ret
;src/games/g4_gridpuzzle.c:356: static void g4_draw(void) {
;	---------------------------------
; Function g4_draw
; ---------------------------------
_g4_draw:
	call	___sdcc_enter_ix
	ld	hl, #-7
	add	hl, sp
	ld	sp, hl
;src/games/g4_gridpuzzle.c:362: uint8_t *row_ptr = &ram_pnt[3U * 32U + 2];
	ld	de, #_ram_pnt+98
;src/games/g4_gridpuzzle.c:363: for (r = 0; r < G4_ROWS; r++) {
	ld	c, #0x00
;src/games/g4_gridpuzzle.c:365: for (c = 0; c < G4_COLS; c++) {
00174$:
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	ld	a, l
	add	a, #<((_ws + 23))
	ld	-7 (ix), a
	ld	a, h
	adc	a, #>((_ws + 23))
	ld	-6 (ix), a
	ld	-3 (ix), e
	ld	-2 (ix), d
	ld	-1 (ix), #0x00
00127$:
;src/games/g4_gridpuzzle.c:366: G4Cell *cell = &g4.grid[r][c];
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, -7 (ix)
	ld	b, a
	ld	a, #0x00
	adc	a, -6 (ix)
	ld	-5 (ix), b
	ld	-4 (ix), a
;src/games/g4_gridpuzzle.c:367: uint8_t tile = 0;
	ld	b, #0x00
;src/games/g4_gridpuzzle.c:368: if (cell->tile_prop == 1) tile = 0x10;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	cp	a, #0x01
	jr	nz, 00117$
	ld	b, #0x10
	jr	00118$
00117$:
;src/games/g4_gridpuzzle.c:369: else if (cell->tile_prop == 2) tile = 0x11;
	cp	a, #0x02
	jr	nz, 00114$
	ld	b, #0x11
	jr	00118$
00114$:
;src/games/g4_gridpuzzle.c:370: else if (cell->tile_prop == 3) tile = 0x12;
	cp	a, #0x03
	jr	nz, 00111$
	ld	b, #0x12
	jr	00118$
00111$:
;src/games/g4_gridpuzzle.c:371: else if (cell->state == INGOT_SPIN_1) tile = 0x13;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	cp	a, #0x02
	jr	nz, 00108$
	ld	b, #0x13
	jr	00118$
00108$:
;src/games/g4_gridpuzzle.c:372: else if (cell->state == INGOT_SPIN_2) tile = 0x14;
	cp	a, #0x03
	jr	nz, 00105$
	ld	b, #0x14
	jr	00118$
00105$:
;src/games/g4_gridpuzzle.c:373: else if (cell->state == INGOT_VISIBLE || cell->state >= INGOT_BONUS_GREEN) tile = 0x15;
	cp	a, #0x04
	jr	z, 00101$
	sub	a, #0x05
	jr	c, 00118$
00101$:
	ld	b, #0x15
00118$:
;src/games/g4_gridpuzzle.c:375: p[0] = tile;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), b
;src/games/g4_gridpuzzle.c:376: p[1] = tile;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	inc	hl
	ld	(hl), b
;src/games/g4_gridpuzzle.c:377: p[32] = tile;
	ld	a, -3 (ix)
	add	a, #0x20
	ld	l, a
	ld	a, -2 (ix)
	adc	a, #0x00
	ld	h, a
	ld	(hl), b
;src/games/g4_gridpuzzle.c:378: p[33] = tile;
	ld	a, -3 (ix)
	add	a, #0x21
	ld	l, a
	ld	a, -2 (ix)
	adc	a, #0x00
	ld	h, a
	ld	(hl), b
;src/games/g4_gridpuzzle.c:379: p += 2;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	inc	hl
	inc	hl
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/games/g4_gridpuzzle.c:365: for (c = 0; c < G4_COLS; c++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x0b
	jp	c, 00127$
;src/games/g4_gridpuzzle.c:381: row_ptr += 64;
	ld	hl, #0x0040
	add	hl, de
	ex	de, hl
;src/games/g4_gridpuzzle.c:363: for (r = 0; r < G4_ROWS; r++) {
	inc	c
	ld	a, c
	sub	a, #0x09
	jp	c, 00174$
;src/games/g4_gridpuzzle.c:386: vdp_clear_sprites();
	call	_vdp_clear_sprites
;src/games/g4_gridpuzzle.c:388: g4.orbiting ? 4 : 0, COL_MED_RED);
	ld	a, (#_ws + 6)
	or	a, a
	ld	c, #0x04
	jr	nz, 00142$
	ld	c, #0x00
00142$:
;src/games/g4_gridpuzzle.c:387: vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g4.px), (uint8_t)FX_TO_INT(g4.py),
	ld	hl, (#(_ws + 2) + 0)
	ld	a, l
	ld	b, #0x04
00330$:
	sra	h
	rr	a
	djnz	00330$
	ld	hl, (#_ws + 0)
	ld	b, #0x04
00331$:
	sra	h
	rr	l
	djnz	00331$
	ld	h, #0x08
	push	hl
	inc	sp
	ld	h, c
	push	hl
	inc	sp
	push	af
	inc	sp
	xor	a, a
	call	_vdp_set_sprite
;src/games/g4_gridpuzzle.c:389: vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g4.px), (uint8_t)FX_TO_INT(g4.py),
	ld	hl, (#(_ws + 2) + 0)
	ld	b, #0x04
00332$:
	sra	h
	rr	l
	djnz	00332$
	ld	a, l
	ld	hl, (#_ws + 0)
	ld	b, #0x04
00333$:
	sra	h
	rr	l
	djnz	00333$
	ld	h, #0x0f
	push	hl
	inc	sp
	ld	h, #0x08
	push	hl
	inc	sp
	push	af
	inc	sp
	ld	a, #0x01
	call	_vdp_set_sprite
;src/games/g4_gridpuzzle.c:392: for (i = 0; i < G4_MAX_UNIRA && sp_idx < 28; i++) {
	ld	-1 (ix), #0x02
	ld	-2 (ix), #0x00
00133$:
	ld	a, -2 (ix)
	sub	a, #0x06
	jp	nc, 00123$
	ld	a, -1 (ix)
	sub	a, #0x1c
	jp	nc, 00123$
;src/games/g4_gridpuzzle.c:393: if (g4.uniras[i].active) {
	ld	a, -2 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, #<((_ws + 419))
	ld	-5 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 419))
	ld	-4 (ix), a
	pop	hl
	pop	bc
	push	bc
	push	hl
	ld	hl, #8
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jr	z, 00134$
;src/games/g4_gridpuzzle.c:394: uint8_t ucol = (g4.uniras[i].state == 1) ? COL_CYAN
	pop	hl
	pop	bc
	push	bc
	push	hl
	ld	hl, #10
	add	hl, bc
	ld	c, (hl)
	dec	c
	jr	nz, 00143$
	ld	c, #0x07
	jr	00144$
00143$:
	pop	hl
	pop	bc
	push	bc
	push	hl
	ld	hl, #9
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jr	z, 00145$
	ld	-3 (ix), #0x09
	jr	00146$
00145$:
	ld	-3 (ix), #0x02
00146$:
	ld	c, -3 (ix)
00144$:
;src/games/g4_gridpuzzle.c:397: (uint8_t)FX_TO_INT(g4.uniras[i].y), 12, ucol);
	pop	de
	pop	hl
	push	hl
	inc	hl
	inc	hl
	push	de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	b, #0x04
00336$:
	sra	d
	rr	e
	djnz	00336$
;src/games/g4_gridpuzzle.c:396: vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g4.uniras[i].x),
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	b, #0x04
00337$:
	sra	h
	rr	l
	djnz	00337$
	ld	a, -1 (ix)
	inc	-1 (ix)
	ld	h, c
	push	hl
	inc	sp
	ld	h, #0x0c
	push	hl
	inc	sp
	ld	h, e
	push	hl
	inc	sp
	call	_vdp_set_sprite
00134$:
;src/games/g4_gridpuzzle.c:392: for (i = 0; i < G4_MAX_UNIRA && sp_idx < 28; i++) {
	inc	-2 (ix)
	jp	00133$
00123$:
;src/games/g4_gridpuzzle.c:400: for (i = 0; i < G4_MAX_WAVES && sp_idx < 32; i++) {
	ld	de, #_ws + 491
	ld	a, -1 (ix)
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
00137$:
	ld	a, -1 (ix)
	sub	a, #0x02
	jr	nc, 00139$
	ld	a, -2 (ix)
	sub	a, #0x20
	jr	nc, 00139$
;src/games/g4_gridpuzzle.c:401: if (g4.waves[i].active) {
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	add	a, e
	ld	c, a
	ld	a, #0x00
	adc	a, d
	ld	b, a
	push	bc
	pop	iy
	ld	a, 8 (iy)
	or	a, a
	jr	z, 00138$
;src/games/g4_gridpuzzle.c:403: (uint8_t)FX_TO_INT(g4.waves[i].y), 16, COL_LT_YELLOW);
	ld	-4 (ix), c
	ld	-3 (ix), b
	ld	l, c
	ld	h, b
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	a, #0x04
00338$:
	sra	h
	rr	l
	dec	a
	jr	nz, 00338$
	ld	a, l
;src/games/g4_gridpuzzle.c:402: vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g4.waves[i].x),
	ld	l, c
	ld	h, b
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	l, c
	ld	h, b
	ld	b, #0x04
00339$:
	sra	h
	rr	l
	djnz	00339$
	ld	c, -2 (ix)
	inc	-2 (ix)
	push	de
	ld	h, #0x0b
	push	hl
	inc	sp
	ld	h, #0x10
	push	hl
	inc	sp
	push	af
	inc	sp
	ld	a, c
	call	_vdp_set_sprite
	pop	de
00138$:
;src/games/g4_gridpuzzle.c:400: for (i = 0; i < G4_MAX_WAVES && sp_idx < 32; i++) {
	inc	-1 (ix)
	jr	00137$
00139$:
;src/games/g4_gridpuzzle.c:406: }
	ld	sp, ix
	pop	ix
	ret
	.area _CODE
_g4_module:
	.dw _g4_init
	.dw _g4_update
	.dw _g4_draw
	.area _INITIALIZER
	.area _CABS (ABS)
