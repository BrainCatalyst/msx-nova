;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module game
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _input_trig_a
	.globl _input_stick
	.globl _vdp_draw_u8_2d
	.globl _vdp_draw_text
	.globl _vdp_draw_char
	.globl _vdp_rect_box
	.globl _vdp_line
	.globl _vdp_hmmm
	.globl _vdp_hmmv
	.globl _vdp_pset
	.globl _vdp_write_bytes
	.globl _vdp_set_vram_write
	.globl _vdp_wait_vsync
	.globl _game_init
	.globl _game_loop
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_g_map:
	.ds 4608
_g_vis:
	.ds 1152
_g_sx:
	.ds 512
_g_sy:
	.ds 512
_g_rowbuf0:
	.ds 96
_g_rowbuf1:
	.ds 96
_g_pt_x:
	.ds 4
_g_pt_y:
	.ds 4
_g_shot_idx:
	.ds 1
_g_state:
	.ds 1
_g_vs_cpu:
	.ds 1
_g_turn_player:
	.ds 1
_g_turn_num:
	.ds 1
_g_wind_dir:
	.ds 1
_g_wind_str:
	.ds 1
_g_p1_pct:
	.ds 1
_g_p2_pct:
	.ds 1
_g_mach_x:
	.ds 1
_g_mach_y:
	.ds 1
_g_aim_dir:
	.ds 1
_g_charge:
	.ds 1
_g_row48:
	.ds 192
_g_row12:
	.ds 192
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_g_rng:
	.ds 2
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
;src/game.c:50: static void init_row_tables(void) {
;	---------------------------------
; Function init_row_tables
; ---------------------------------
_init_row_tables:
	call	___sdcc_enter_ix
	push	af
	dec	sp
;src/game.c:52: uint16_t r48 = 0, r12 = 0;
	ld	bc, #0x0000
	ld	d, b
	ld	e, c
;src/game.c:53: for (y = 0; y < GRID_H; y++) {
	ld	-1 (ix), #0x00
00102$:
;src/game.c:54: g_row48[y] = r48;
	ld	l, -1 (ix)
	ld	h, #0x00
	add	hl, hl
	ld	a, #<(_g_row48)
	add	a, l
	ld	-3 (ix), a
	ld	a, #>(_g_row48)
	adc	a, h
	ld	-2 (ix), a
	push	hl
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
	pop	hl
;src/game.c:55: g_row12[y] = r12;
	ld	a, #<(_g_row12)
	add	a, l
	ld	l, a
	ld	a, #>(_g_row12)
	adc	a, h
	ld	h, a
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/game.c:56: r48 += 48;
	ld	hl, #0x0030
	add	hl, bc
	ld	c, l
	ld	b, h
;src/game.c:57: r12 += 12;
	ld	hl, #0x000c
	add	hl, de
	ex	de, hl
;src/game.c:53: for (y = 0; y < GRID_H; y++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x60
	jr	c, 00102$
;src/game.c:59: }
	ld	sp, ix
	pop	ix
	ret
_WIND_DX:
	.db #0x00	;  0
	.db #0x01	;  1
	.db #0x01	;  1
	.db #0x01	;  1
	.db #0x00	;  0
	.db #0xff	; -1
	.db #0xff	; -1
	.db #0xff	; -1
_WIND_DY:
	.db #0xff	; -1
	.db #0xff	; -1
	.db #0x00	;  0
	.db #0x01	;  1
	.db #0x01	;  1
	.db #0x01	;  1
	.db #0x00	;  0
	.db #0xff	; -1
_CHARGE_FAC:
	.dw #0x004b
	.dw #0x0083
	.dw #0x00bb
_BIT_MASK:
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x10	; 16
	.db #0x20	; 32
	.db #0x40	; 64
	.db #0x80	; 128
;src/game.c:61: static uint8_t rng_next(void) {
;	---------------------------------
; Function rng_next
; ---------------------------------
_rng_next:
;src/game.c:62: uint16_t lsb = g_rng & 1;
	ld	a, (_g_rng)
	and	a, #0x01
;src/game.c:63: g_rng >>= 1;
	ld	iy, #_g_rng
	srl	1 (iy)
	rr	0 (iy)
;src/game.c:64: if (lsb) g_rng ^= 0xB400;
	or	a, a
	jr	z, 00102$
	ld	hl, (_g_rng)
	ld	a, h
	xor	a, #0xb4
	ld	h, a
	ld	(_g_rng), hl
00102$:
;src/game.c:65: return (uint8_t)(g_rng & 0xFF);
	ld	a, (_g_rng)
;src/game.c:66: }
	ret
;src/game.c:68: static uint8_t get_cell(uint8_t x, uint8_t y) {
;	---------------------------------
; Function get_cell
; ---------------------------------
_get_cell:
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	ld	-1 (ix), a
	ld	-2 (ix), l
;src/game.c:70: if (x >= GRID_W || y >= GRID_H) return CELL_OOB;
	ld	a, -1 (ix)
	sub	a, #0x60
	jr	nc, 00101$
	ld	a, -2 (ix)
	sub	a, #0x60
	jr	c, 00102$
00101$:
	xor	a, a
	jr	00104$
00102$:
;src/game.c:71: b = g_map[g_row48[y] + (x >> 1)];
	ld	bc, #_g_map+0
	ld	de, #_g_row48+0
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	l, -1 (ix)
	srl	l
	ld	h, #0x00
	add	hl, de
	add	hl, bc
	ld	a, (hl)
;src/game.c:72: return (x & 1) ? (b & 0x0F) : ((b >> 4) & 0x0F);
	bit	0, -1 (ix)
	jr	z, 00106$
	and	a, #0x0f
	jr	00107$
00106$:
	rlca
	rlca
	rlca
	rlca
	and	a, #0xf
00107$:
00104$:
;src/game.c:73: }
	pop	bc
	pop	ix
	ret
;src/game.c:75: static void set_cell(uint8_t x, uint8_t y, uint8_t val) {
;	---------------------------------
; Function set_cell
; ---------------------------------
_set_cell:
	push	ix
	ld	ix,	#0
	add	ix, sp
;src/game.c:77: if (x >= GRID_W || y >= GRID_H) return;
	ld	c, a
	sub	a, #0x60
	jr	nc, 00107$
	ld	a, l
	sub	a, #0x60
	jr	nc, 00107$
;src/game.c:78: idx = g_row48[y] + (x >> 1);
	ld	de, #_g_row48+0
	ld	h, #0x00
	add	hl, hl
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	l, c
	srl	l
	ld	h, #0x00
	add	hl, de
;src/game.c:79: if (x & 1) {
	bit	0, c
	jr	z, 00105$
;src/game.c:80: g_map[idx] = (uint8_t)((g_map[idx] & 0xF0) | (val & 0x0F));
	ld	bc, #_g_map+0
	add	hl, bc
	ld	a, (hl)
	and	a, #0xf0
	ld	c, a
	ld	a, 4 (ix)
	and	a, #0x0f
	or	a, c
	ld	(hl), a
	jr	00107$
00105$:
;src/game.c:82: g_map[idx] = (uint8_t)((g_map[idx] & 0x0F) | ((val & 0x0F) << 4));
	ld	bc, #_g_map+0
	add	hl, bc
	ld	a, (hl)
	and	a, #0x0f
	ld	c, a
	ld	a, 4 (ix)
	and	a, #0x0f
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	or	a, c
	ld	(hl), a
00107$:
;src/game.c:84: }
	pop	ix
	pop	hl
	inc	sp
	jp	(hl)
;src/game.c:86: static uint8_t own_cell(uint8_t player) {
;	---------------------------------
; Function own_cell
; ---------------------------------
_own_cell:
;src/game.c:87: return (player == 0) ? CELL_P1 : CELL_P2;
	or	a, a
	ld	a, #0x04
	ret	z
	ld	a, #0x05
;src/game.c:88: }
	ret
;src/game.c:90: static uint8_t enemy_cell(uint8_t player) {
;	---------------------------------
; Function enemy_cell
; ---------------------------------
_enemy_cell:
;src/game.c:91: return (player == 0) ? CELL_P2 : CELL_P1;
	or	a, a
	ld	a, #0x05
	ret	z
	ld	a, #0x04
;src/game.c:92: }
	ret
;src/game.c:94: static uint8_t is_perimeter(uint8_t x, uint8_t y, uint8_t own) {
;	---------------------------------
; Function is_perimeter
; ---------------------------------
_is_perimeter:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	c, a
	ld	b, l
;src/game.c:95: if (get_cell(x, y) != own) return 0;
	push	bc
	ld	l, b
	ld	a, c
	call	_get_cell
	pop	bc
	sub	a, 4 (ix)
	jr	z, 00102$
	xor	a, a
	jr	00115$
00102$:
;src/game.c:96: if (x > 0 && get_cell(x - 1, y) == CELL_LAND) return 1;
	ld	a,c
	ld	e,a
	or	a,a
	jr	z, 00104$
	dec	a
	push	bc
	push	de
	ld	l, b
	call	_get_cell
	pop	de
	pop	bc
	cp	a, #0x01
	jr	nz, 00104$
	ld	a, #0x01
	jr	00115$
00104$:
;src/game.c:97: if (x + 1 < GRID_W && get_cell(x + 1, y) == CELL_LAND) return 1;
	ld	l, c
	ld	h, #0x00
	inc	hl
	ld	a, l
	sub	a, #0x60
	ld	a, h
	sbc	a, #0x00
	jr	nc, 00107$
	ld	a, e
	inc	a
	push	bc
	ld	l, b
	call	_get_cell
	pop	bc
	cp	a, #0x01
	jr	nz, 00107$
	ld	a, #0x01
	jr	00115$
00107$:
;src/game.c:98: if (y > 0 && get_cell(x, y - 1) == CELL_LAND) return 1;
	ld	a,b
	ld	e,a
	or	a, a
	jr	z, 00110$
	ld	l, e
	dec	l
	push	bc
	push	de
	ld	a, c
	call	_get_cell
	pop	de
	pop	bc
	cp	a, #0x01
	jr	nz, 00110$
	ld	a, #0x01
	jr	00115$
00110$:
;src/game.c:99: if (y + 1 < GRID_H && get_cell(x, y + 1) == CELL_LAND) return 1;
	ld	h, #0x00
	ld	l, b
	inc	hl
	ld	a, l
	sub	a, #0x60
	ld	a, h
	sbc	a, #0x00
	jr	nc, 00113$
	inc	e
	ld	l, e
	ld	a, c
	call	_get_cell
	cp	a, #0x01
;src/game.c:100: return 0;
	ld	a, #0x01
	jr	z, 00115$
00113$:
	xor	a, a
00115$:
;src/game.c:101: }
	pop	ix
	pop	hl
	inc	sp
	jp	(hl)
;src/game.c:103: static void find_start_perimeter(uint8_t player) {
;	---------------------------------
; Function find_start_perimeter
; ---------------------------------
_find_start_perimeter:
	call	___sdcc_enter_ix
	push	af
;src/game.c:104: uint8_t own = own_cell(player);
	call	_own_cell
	ld	-2 (ix), a
;src/game.c:106: for (y = 2; y < GRID_H - 2; y++) {
	ld	c, #0x02
	ld	l, c
00107$:
;src/game.c:107: for (x = 2; x < GRID_W - 2; x++) {
	ld	e, #0x02
	ld	-1 (ix), #0x02
00105$:
;src/game.c:108: if (is_perimeter(x, y, own)) {
	push	hl
	push	bc
	push	de
	ld	a, -2 (ix)
	push	af
	inc	sp
	ld	a, -1 (ix)
	call	_is_perimeter
	pop	de
	pop	bc
	pop	hl
	or	a, a
	jr	z, 00106$
;src/game.c:109: g_mach_x = x;
	ld	hl, #_g_mach_x
	ld	(hl), e
;src/game.c:110: g_mach_y = y;
	ld	hl, #_g_mach_y
	ld	(hl), c
;src/game.c:111: return;
	jr	00109$
00106$:
;src/game.c:107: for (x = 2; x < GRID_W - 2; x++) {
	inc	-1 (ix)
	ld	e, -1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x5e
	jr	c, 00105$
;src/game.c:106: for (y = 2; y < GRID_H - 2; y++) {
	inc	l
	ld	a,l
	ld	c,a
	sub	a, #0x5e
	jr	c, 00107$
00109$:
;src/game.c:115: }
	pop	af
	pop	ix
	ret
;src/game.c:117: static void recalc_percentages(void) {
;	---------------------------------
; Function recalc_percentages
; ---------------------------------
_recalc_percentages:
	call	___sdcc_enter_ix
	ld	hl, #-12
	add	hl, sp
	ld	sp, hl
;src/game.c:118: uint16_t total = 0, p1 = 0, p2 = 0;
	xor	a, a
	ld	-10 (ix), a
	ld	-9 (ix), a
	xor	a, a
	ld	-8 (ix), a
	ld	-7 (ix), a
	xor	a, a
	ld	-6 (ix), a
	ld	-5 (ix), a
;src/game.c:119: uint8_t *p = g_map;
	ld	-4 (ix), #<(_g_map)
	ld	-3 (ix), #>(_g_map)
;src/game.c:121: while (i--) {
	ld	-2 (ix), #0x00
	ld	-1 (ix), #0x12
00121$:
	ld	a, -2 (ix)
	ld	-12 (ix), a
	ld	a, -1 (ix)
	ld	-11 (ix), a
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	dec	hl
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	a, -11 (ix)
	or	a, -12 (ix)
	jp	z, 00123$
;src/game.c:122: uint8_t b = *p++;
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	a, (hl)
	inc	-4 (ix)
	jr	nz, 00233$
	inc	-3 (ix)
00233$:
;src/game.c:123: uint8_t c0 = b >> 4;
	push	af
	rlca
	rlca
	rlca
	rlca
	and	a, #0x0f
	ld	l, a
	pop	af
;src/game.c:124: uint8_t c1 = b & 0x0F;
	and	a, #0x0f
	ld	c, a
;src/game.c:125: if (c0 == CELL_LAND || c0 == CELL_P1 || c0 == CELL_P2 || c0 == CELL_ITEM) {
	ld	a, l
	sub	a, #0x04
	ld	a, #0x01
	jr	z, 00235$
	xor	a, a
00235$:
	ld	b, a
	ld	a, l
	sub	a, #0x05
	ld	a, #0x01
	jr	z, 00237$
	xor	a, a
00237$:
	ld	e, a
	ld	a, l
	dec	a
	jr	z, 00106$
	ld	a, b
	or	a, a
	jr	nz, 00106$
	or	a, e
	jr	nz, 00106$
	ld	a, l
	sub	a, #0x07
	jr	nz, 00107$
00106$:
;src/game.c:126: total++;
	inc	-10 (ix)
	jr	nz, 00241$
	inc	-9 (ix)
00241$:
;src/game.c:127: if (c0 == CELL_P1) p1++;
	ld	a, b
	or	a, a
	jr	z, 00104$
	inc	-8 (ix)
	jr	nz, 00107$
	inc	-7 (ix)
	jr	00107$
00104$:
;src/game.c:128: else if (c0 == CELL_P2) p2++;
	ld	a, e
	or	a, a
	jr	z, 00107$
	inc	-6 (ix)
	jr	nz, 00243$
	inc	-5 (ix)
00243$:
00107$:
;src/game.c:130: if (c1 == CELL_LAND || c1 == CELL_P1 || c1 == CELL_P2 || c1 == CELL_ITEM) {
	ld	a, c
	sub	a, #0x04
	ld	a, #0x01
	jr	z, 00245$
	xor	a, a
00245$:
	ld	-12 (ix), a
	ld	a, c
	sub	a, #0x05
	ld	a, #0x01
	jr	z, 00247$
	xor	a, a
00247$:
	ld	-11 (ix), a
	ld	a, c
	dec	a
	jr	z, 00116$
	ld	a, -12 (ix)
	or	a, a
	jr	nz, 00116$
	ld	a, -11 (ix)
	or	a, a
	jr	nz, 00116$
	ld	a, c
	sub	a, #0x07
	jp	nz, 00121$
00116$:
;src/game.c:131: total++;
	inc	-10 (ix)
	jr	nz, 00251$
	inc	-9 (ix)
00251$:
;src/game.c:132: if (c1 == CELL_P1) p1++;
	ld	a, -12 (ix)
	or	a, a
	jr	z, 00114$
	inc	-8 (ix)
	jp	nz, 00121$
	inc	-7 (ix)
	jp	00121$
00114$:
;src/game.c:133: else if (c1 == CELL_P2) p2++;
	ld	a, -11 (ix)
	or	a, a
	jp	z, 00121$
	inc	-6 (ix)
	jp	nz, 00121$
	inc	-5 (ix)
	jp	00121$
00123$:
;src/game.c:136: if (total == 0) total = 1;
	ld	a, -9 (ix)
	or	a, -10 (ix)
	jr	nz, 00125$
	ld	-10 (ix), #0x01
	ld	-9 (ix), #0
00125$:
;src/game.c:137: g_p1_pct = (uint8_t)(((uint32_t)p1 * 100UL) / total);
	ld	e, -8 (ix)
	ld	d, -7 (ix)
	ld	hl, #0x0064
	call	___muluint2ulong
	ld	a, -10 (ix)
	ld	-4 (ix), a
	ld	a, -9 (ix)
	ld	-3 (ix), a
	xor	a, a
	ld	-2 (ix), a
	ld	-1 (ix), a
	ld	bc, #0x0
	push	bc
	ld	c, -4 (ix)
	ld	b, -3 (ix)
	push	bc
	call	__divulong
	pop	af
	pop	af
	ld	a, e
	ld	(_g_p1_pct), a
;src/game.c:138: g_p2_pct = (uint8_t)(((uint32_t)p2 * 100UL) / total);
	ld	e, -6 (ix)
	ld	d, -5 (ix)
	ld	hl, #0x0064
	call	___muluint2ulong
	ld	bc, #0x0
	push	bc
	ld	c, -4 (ix)
	ld	b, -3 (ix)
	push	bc
	call	__divulong
	pop	af
	pop	af
	ld	a, e
	ld	(_g_p2_pct), a
;src/game.c:139: }
	ld	sp, ix
	pop	ix
	ret
;src/game.c:142: static void render_field_rows(uint8_t y_min, uint8_t y_max) {
;	---------------------------------
; Function render_field_rows
; ---------------------------------
_render_field_rows:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-22
	add	iy, sp
	ld	sp, iy
	ld	-4 (ix), a
;src/game.c:157: if (y_max >= GRID_H) y_max = GRID_H - 1;
	ld	-5 (ix), l
	ld	a, l
	sub	a, #0x60
	jr	c, 00102$
	ld	-5 (ix), #0x5f
00102$:
;src/game.c:158: map_off = g_row48[y_min];
	ld	a, -4 (ix)
	ld	-22 (ix), a
	ld	-21 (ix), #0x00
	pop	hl
	push	hl
	add	hl, hl
	ld	iy, #_g_row48
	ex	de, hl
	add	iy, de
	ld	a, 0 (iy)
	ld	-2 (ix), a
	ld	a, 1 (iy)
	ld	-1 (ix), a
;src/game.c:160: for (gy = y_min; gy <= y_max; gy++) {
	ld	a, -4 (ix)
	ld	-3 (ix), a
00137$:
	ld	a, -5 (ix)
	sub	a, -3 (ix)
	jp	c, 00133$
;src/game.c:161: uint8_t y_grid_dot = ((gy & 7) == 0);
	ld	a, -3 (ix)
	ld	-6 (ix), a
	and	a, #0x07
	ld	-6 (ix), a
	or	a, a
	ld	a, #0x01
	jr	z, 00304$
	xor	a, a
00304$:
	ld	-20 (ix), a
;src/game.c:162: uint16_t py = FIELD_OY + ((uint16_t)gy << 1);
	ld	a, -3 (ix)
	ld	-7 (ix), a
	ld	-6 (ix), #0x00
	sla	-7 (ix)
	rl	-6 (ix)
	ld	a, -7 (ix)
	ld	-9 (ix), a
	ld	a, -6 (ix)
	ld	-8 (ix), a
	ld	de, #0x000a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, -7 (ix)
	ld	-19 (ix), a
	ld	a, -6 (ix)
	ld	-18 (ix), a
;src/game.c:163: for (gx = 0; gx < GRID_W; gx += 2) {
	ld	-17 (ix), #0x00
00134$:
;src/game.c:164: uint8_t packed = g_map[map_off++];
	ld	a, #<(_g_map)
	add	a, -2 (ix)
	ld	l, a
	ld	a, #>(_g_map)
	adc	a, -1 (ix)
	ld	h, a
	inc	-2 (ix)
	jr	nz, 00306$
	inc	-1 (ix)
00306$:
	ld	c, (hl)
;src/game.c:165: uint8_t c0 = (packed >> 4) & 0x07;
	ld	a, c
	rlca
	rlca
	rlca
	rlca
	and	a, #0x7
	ld	e, a
;src/game.c:166: uint8_t c1 = packed & 0x07;
	ld	a, c
	and	a, #0x07
	ld	-16 (ix), a
;src/game.c:167: uint8_t p0 = CELL_PAIR[c0];
	ld	hl, #_render_field_rows_CELL_PAIR_10000_99
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	ld	-15 (ix), a
;src/game.c:168: uint8_t p1 = CELL_PAIR[c1];
	ld	a, #<(_render_field_rows_CELL_PAIR_10000_99)
	add	a, -16 (ix)
	ld	c, a
	ld	a, #>(_render_field_rows_CELL_PAIR_10000_99)
	adc	a, #0x00
	ld	b, a
	ld	a, (bc)
	ld	-14 (ix), a
;src/game.c:169: uint8_t q0 = p0;
	ld	a, -15 (ix)
	ld	-13 (ix), a
;src/game.c:170: uint8_t q1 = p1;
	ld	a, -14 (ix)
	ld	-12 (ix), a
;src/game.c:173: if ((gx + gy) & 1) { p0 = (uint8_t)((COL_INK << 4) | COL_INK); q0 = p0; }
	ld	c, -17 (ix)
	ld	b, #0x00
	ld	a, -3 (ix)
	ld	-11 (ix), a
	ld	-10 (ix), #0x00
;src/game.c:176: } else if (c0 == CELL_WATER && (((gx + (gy << 1)) & 7) == 0)) {
	ld	a, -11 (ix)
	ld	-9 (ix), a
	ld	-8 (ix), #0x00
	sla	-9 (ix)
	rl	-8 (ix)
;src/game.c:172: if (c0 == CELL_OOB) {
	ld	a, e
	or	a, a
	jr	nz, 00118$
;src/game.c:173: if ((gx + gy) & 1) { p0 = (uint8_t)((COL_INK << 4) | COL_INK); q0 = p0; }
	ld	l, -11 (ix)
	ld	h, #0x00
	add	hl, bc
	bit	0, l
	jr	z, 00119$
	ld	-15 (ix), #0x11
	ld	-13 (ix), #0x11
	jr	00119$
00118$:
;src/game.c:174: } else if (c0 == CELL_LAND && y_grid_dot && ((gx & 7) == 0)) {
	ld	a, e
	dec	a
	jr	nz, 00113$
	ld	a, -20 (ix)
	or	a, a
	jr	z, 00113$
	ld	a, -17 (ix)
	and	a, #0x07
	jr	nz, 00113$
;src/game.c:175: p0 = (uint8_t)((COL_LTGRAY << 4) | COL_PAPER);
	ld	-15 (ix), #0x45
	jr	00119$
00113$:
;src/game.c:176: } else if (c0 == CELL_WATER && (((gx + (gy << 1)) & 7) == 0)) {
	ld	a, e
	sub	a, #0x02
	jr	nz, 00109$
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, bc
	ld	a, l
	and	a, #0x07
	jr	nz, 00109$
;src/game.c:177: p0 = (uint8_t)((COL_FOAM << 4) | COL_WATER);
	ld	-15 (ix), #0xed
	jr	00119$
00109$:
;src/game.c:178: } else if (c0 == CELL_MOUNTAIN && (((gx ^ gy) & 3) == 0)) {
	ld	a, e
	sub	a, #0x03
	jr	nz, 00119$
	ld	a, -17 (ix)
	xor	a, -3 (ix)
	and	a, #0x03
	jr	nz, 00119$
;src/game.c:179: p0 = (uint8_t)((COL_INK << 4) | COL_MOUNTAIN);
	ld	-15 (ix), #0x1f
00119$:
;src/game.c:183: if (((gx + 1) + gy) & 1) { p1 = (uint8_t)((COL_INK << 4) | COL_INK); q1 = p1; }
	inc	bc
	ld	-7 (ix), c
	ld	-6 (ix), b
;src/game.c:182: if (c1 == CELL_OOB) {
	ld	a, -16 (ix)
	or	a, a
	jr	nz, 00130$
;src/game.c:183: if (((gx + 1) + gy) & 1) { p1 = (uint8_t)((COL_INK << 4) | COL_INK); q1 = p1; }
	ld	a, -7 (ix)
	add	a, -11 (ix)
	ld	c, a
	ld	a, -6 (ix)
	adc	a, -10 (ix)
	bit	0, c
	jr	z, 00131$
	ld	-14 (ix), #0x11
	ld	-12 (ix), #0x11
	jr	00131$
00130$:
;src/game.c:184: } else if (c1 == CELL_WATER && ((((gx + 1) + (gy << 1)) & 7) == 0)) {
	ld	a, -16 (ix)
	sub	a, #0x02
	jr	nz, 00126$
	ld	a, -7 (ix)
	add	a, -9 (ix)
	ld	c, a
	ld	a, -6 (ix)
	adc	a, -8 (ix)
	ld	a, c
	and	a, #0x07
	jr	nz, 00126$
;src/game.c:185: p1 = (uint8_t)((COL_FOAM << 4) | COL_WATER);
	ld	-14 (ix), #0xed
	jr	00131$
00126$:
;src/game.c:186: } else if (c1 == CELL_MOUNTAIN && ((((gx + 1) ^ gy) & 3) == 0)) {
	ld	a, -16 (ix)
	sub	a, #0x03
	jr	nz, 00131$
	ld	a, -7 (ix)
	xor	a, -11 (ix)
	and	a, #0x03
	jr	nz, 00131$
;src/game.c:187: p1 = (uint8_t)((COL_INK << 4) | COL_MOUNTAIN);
	ld	-14 (ix), #0x1f
00131$:
;src/game.c:190: g_rowbuf0[gx]     = p0;
	ld	a, #<(_g_rowbuf0)
	add	a, -17 (ix)
	ld	c, a
	ld	a, #>(_g_rowbuf0)
	adc	a, #0x00
	ld	b, a
	ld	a, -15 (ix)
	ld	(bc), a
;src/game.c:191: g_rowbuf0[gx + 1] = p1;
	ld	c, -17 (ix)
	ld	a, c
	inc	a
	ld	e, a
	rlca
	sbc	a, a
	ld	d, a
	ld	hl, #_g_rowbuf0
	add	hl, de
	ld	a, -14 (ix)
	ld	(hl), a
;src/game.c:192: g_rowbuf1[gx]     = q0;
	ld	a, #<(_g_rowbuf1)
	add	a, -17 (ix)
	ld	l, a
	ld	a, #>(_g_rowbuf1)
	adc	a, #0x00
	ld	h, a
	ld	a, -13 (ix)
	ld	(hl), a
;src/game.c:193: g_rowbuf1[gx + 1] = q1;
	ld	hl, #_g_rowbuf1
	add	hl, de
	ld	a, -12 (ix)
	ld	(hl), a
;src/game.c:163: for (gx = 0; gx < GRID_W; gx += 2) {
	ld	a, c
	add	a, #0x02
	ld	-17 (ix), a
	sub	a, #0x60
	jp	c, 00134$
;src/game.c:195: vdp_set_vram_write(FIELD_OX, py);
	ld	e, -19 (ix)
	ld	d, -18 (ix)
	ld	hl, #0x0004
	call	_vdp_set_vram_write
;src/game.c:196: vdp_write_bytes(g_rowbuf0, 96);
	ld	a, #0x60
	push	af
	inc	sp
	ld	hl, #_g_rowbuf0
	call	_vdp_write_bytes
;src/game.c:197: vdp_set_vram_write(FIELD_OX, py + 1);
	ld	e, -19 (ix)
	ld	d, -18 (ix)
	inc	de
	ld	hl, #0x0004
	call	_vdp_set_vram_write
;src/game.c:198: vdp_write_bytes(g_rowbuf1, 96);
	ld	a, #0x60
	push	af
	inc	sp
	ld	hl, #_g_rowbuf1
	call	_vdp_write_bytes
;src/game.c:160: for (gy = y_min; gy <= y_max; gy++) {
	inc	-3 (ix)
	jp	00137$
00133$:
;src/game.c:201: py_start = FIELD_OY + ((uint16_t)y_min << 1);
	ld	l, -4 (ix)
	ld	h, #0x00
	add	hl, hl
	ld	bc, #0x000a
	add	hl, bc
	ex	de, hl
;src/game.c:202: h_px = (uint16_t)(y_max - y_min + 1) << 1;
	ld	a, -5 (ix)
	sub	a, -22 (ix)
	ld	l, a
	sbc	a, a
	ld	h, a
	inc	hl
	add	hl, hl
;src/game.c:203: vdp_hmmm(FIELD_OX, py_start, FIELD_OX, py_start + 256, 192, h_px);
	ld	c, e
	ld	b, d
	inc	b
	push	hl
	ld	hl, #0x00c0
	push	hl
	push	bc
	ld	l, #0x04
	push	hl
	call	_vdp_hmmm
;src/game.c:204: }
	ld	sp, ix
	pop	ix
	ret
_render_field_rows_CELL_PAIR_10000_99:
	.db #0x22	; 34
	.db #0x55	; 85	'U'
	.db #0xdd	; 221
	.db #0xff	; 255
	.db #0x77	; 119	'w'
	.db #0x99	; 153
	.db #0xbb	; 187
	.db #0xcc	; 204
;src/game.c:206: static void render_full_field(void) {
;	---------------------------------
; Function render_full_field
; ---------------------------------
_render_full_field:
;src/game.c:207: render_field_rows(0, GRID_H - 1);
	ld	l, #0x5f
	xor	a, a
;src/game.c:208: }
	jp	_render_field_rows
;src/game.c:210: static void restore_field_snapshot(void) {
;	---------------------------------
; Function restore_field_snapshot
; ---------------------------------
_restore_field_snapshot:
;src/game.c:211: vdp_hmmm(FIELD_OX, FIELD_OY + 256, FIELD_OX, FIELD_OY, 192, 192);
	ld	hl, #0x00c0
	push	hl
	push	hl
	ld	l, #0x0a
	push	hl
	ld	l, #0x04
	push	hl
	ld	de, #0x010a
	call	_vdp_hmmm
;src/game.c:212: }
	ret
;src/game.c:214: static void set_status(const char *msg) {
;	---------------------------------
; Function set_status
; ---------------------------------
_set_status:
;src/game.c:215: vdp_hmmv(0, 204, 256, 8, COL_INK);
	push	hl
	ld	a, #0x01
	push	af
	inc	sp
	ld	de, #0x0008
	push	de
	ld	de, #0x0100
	push	de
	ld	de, #0x00cc
	ld	hl, #0x0000
	call	_vdp_hmmv
	pop	hl
;src/game.c:216: vdp_draw_text(4, 204, msg, COL_WHITE, COL_INK);
	ld	de, #0x106
	push	de
	push	hl
	ld	de, #0x00cc
	ld	hl, #0x0004
	call	_vdp_draw_text
;src/game.c:217: }
	ret
;src/game.c:219: static void draw_hud_charge(void) {
;	---------------------------------
; Function draw_hud_charge
; ---------------------------------
_draw_hud_charge:
	call	___sdcc_enter_ix
	dec	sp
;src/game.c:221: vdp_hmmv(206, 176, 42, 10, COL_PAPER);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #0x000a
	push	hl
	ld	l, #0x2a
	push	hl
	ld	de, #0x00b0
	ld	l, #0xce
	call	_vdp_hmmv
;src/game.c:222: for (i = 0; i < 3; i++) {
	ld	c, #0x00
00105$:
;src/game.c:223: uint16_t bx = 208 + i * 14;
	ld	a, c
	ld	e, a
	add	a, a
	add	a, a
	add	a, a
	sub	a, e
	add	a, a
	add	a, #0xd0
	ld	l, a
	ld	h, #0x00
;src/game.c:224: char lbl = (i == 0) ? 'S' : ((i == 1) ? 'M' : 'L');
	ld	a, c
	or	a, a
	jr	nz, 00109$
	ld	a, #0x53
	jr	00110$
00109$:
	ld	a, c
	dec	a
	ld	a, #0x4d
	jr	z, 00112$
	ld	a, #0x4c
00112$:
00110$:
	ld	-1 (ix), a
;src/game.c:225: if (i == g_charge) {
	ld	a, (_g_charge)
	sub	a, c
	jr	nz, 00102$
;src/game.c:226: vdp_hmmv(bx - 2, 176, 10, 10, COL_AMBER);
	ld	b, l
	dec	b
	dec	b
	xor	a, a
	push	hl
	push	bc
	ld	d, #0x0b
	push	de
	inc	sp
	ld	de, #0x000a
	push	de
	push	de
	ld	de, #0x00b0
	ld	l, b
	ld	h, a
	call	_vdp_hmmv
	pop	bc
	pop	hl
;src/game.c:227: vdp_draw_char(bx, 177, lbl, COL_INK, COL_AMBER);
	push	bc
	ld	de, #0xb01
	push	de
	ld	a, -1 (ix)
	push	af
	inc	sp
	ld	de, #0x00b1
	call	_vdp_draw_char
	pop	bc
	jr	00106$
00102$:
;src/game.c:229: vdp_draw_char(bx, 177, lbl, COL_MIDGRAY, COL_PAPER);
	push	bc
	ld	de, #0x503
	push	de
	ld	a, -1 (ix)
	push	af
	inc	sp
	ld	de, #0x00b1
	call	_vdp_draw_char
	pop	bc
00106$:
;src/game.c:222: for (i = 0; i < 3; i++) {
	inc	c
	ld	a, c
	sub	a, #0x03
	jr	c, 00105$
;src/game.c:232: }
	inc	sp
	pop	ix
	ret
;src/game.c:234: static void draw_hud(void) {
;	---------------------------------
; Function draw_hud
; ---------------------------------
_draw_hud:
;src/game.c:240: vdp_hmmv(0, 0, 256, 8, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x0008
	push	hl
	ld	hl, #0x0100
	push	hl
	ld	de, #0x0000
	ld	h, l
	call	_vdp_hmmv
;src/game.c:241: vdp_draw_text(4, 0, "ANCHORZ FIELD MSX2", COL_WHITE, COL_INK);
	ld	hl, #0x106
	push	hl
	ld	hl, #___str_0
	push	hl
	ld	de, #0x0000
	ld	hl, #0x0004
	call	_vdp_draw_text
;src/game.c:242: vdp_draw_text(132, 0, "STG 01", COL_AMBER, COL_INK);
	ld	hl, #0x10b
	push	hl
	ld	hl, #___str_1
	push	hl
	ld	de, #0x0000
	ld	hl, #0x0084
	call	_vdp_draw_text
;src/game.c:243: if (g_turn_player == 0) {
	ld	a, (_g_turn_player+0)
	or	a, a
	jr	nz, 00102$
;src/game.c:244: vdp_draw_text(198, 0, "P1 TURN", COL_P1, COL_INK);
	ld	hl, #0x107
	push	hl
	ld	hl, #___str_2
	push	hl
	ld	de, #0x0000
	ld	hl, #0x00c6
	call	_vdp_draw_text
	jr	00103$
00102$:
;src/game.c:246: vdp_draw_text(198, 0, g_vs_cpu ? "CPU TRN" : "P2 TURN", COL_P2, COL_INK);
	ld	a, (_g_vs_cpu+0)
	or	a, a
	jr	z, 00113$
	ld	bc, #___str_3+0
	jr	00114$
00113$:
	ld	bc, #___str_4+0
00114$:
	ld	hl, #0x109
	push	hl
	push	bc
	ld	de, #0x0000
	ld	hl, #0x00c6
	call	_vdp_draw_text
00103$:
;src/game.c:250: vdp_hmmv(200, 8, 54, 196, COL_LTGRAY);
	ld	a, #0x04
	push	af
	inc	sp
	ld	hl, #0x00c4
	push	hl
	ld	l, #0x36
	push	hl
	ld	de, #0x0008
	ld	l, #0xc8
	call	_vdp_hmmv
;src/game.c:251: vdp_rect_box(200, 8, 54, 196, COL_WHITE);
	ld	a, #0x06
	push	af
	inc	sp
	ld	hl, #0x00c4
	push	hl
	ld	l, #0x36
	push	hl
	ld	de, #0x0008
	ld	l, #0xc8
	call	_vdp_rect_box
;src/game.c:252: vdp_rect_box(201, 9, 52, 194, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x00c2
	push	hl
	ld	l, #0x34
	push	hl
	ld	de, #0x0009
	ld	l, #0xc9
	call	_vdp_rect_box
;src/game.c:255: vdp_draw_text(206, 12, "WIND", COL_INK, COL_LTGRAY);
	ld	hl, #0x401
	push	hl
	ld	hl, #___str_5
	push	hl
	ld	de, #0x000c
	ld	hl, #0x00ce
	call	_vdp_draw_text
;src/game.c:256: vdp_hmmv(207, 22, 40, 32, COL_PAPER);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #0x0020
	push	hl
	ld	l, #0x28
	push	hl
	ld	de, #0x0016
	ld	l, #0xcf
	call	_vdp_hmmv
;src/game.c:257: vdp_rect_box(207, 22, 40, 32, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x0020
	push	hl
	ld	l, #0x28
	push	hl
	ld	de, #0x0016
	ld	l, #0xcf
	call	_vdp_rect_box
;src/game.c:258: wx = WIND_DX[g_wind_dir] * 10;
	ld	bc, #_WIND_DX+0
	ld	a, (_g_wind_dir)
	ld	l, a
	ld	h, #0x00
	add	hl, bc
	ld	a, (hl)
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	ld	c, l
	ld	b, h
;src/game.c:259: wy = WIND_DY[g_wind_dir] * 10;
	ld	de, #_WIND_DY+0
	ld	a, (_g_wind_dir)
	ld	l, a
	ld	h, #0x00
	add	hl, de
	ld	a, (hl)
	ld	e, a
	rlca
	sbc	a, a
	ld	d, a
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	ex	de, hl
;src/game.c:260: vdp_line(cx - (wx >> 1), cy - (wy >> 1), cx + wx, cy + wy, COL_AMBER);
	ld	iy, #0x0026
	add	iy, de
	ld	hl, #0x00e3
	add	hl, bc
	sra	d
	rr	e
	ld	a, #0x26
	sub	a, e
	ld	e, a
	sbc	a, a
	sub	a, d
	ld	d, a
	sra	b
	rr	c
	ld	a, #0xe3
	sub	a, c
	ld	c, a
	sbc	a, a
	sub	a, b
	push	hl
	push	iy
	ld	b, #0x0b
	push	bc
	inc	sp
	push	iy
	push	hl
	ld	l, c
	ld	h, a
	call	_vdp_line
	pop	iy
	pop	hl
;src/game.c:261: vdp_hmmv((uint16_t)(cx + wx - 1), (uint16_t)(cy + wy - 1), 3, 3, COL_INK);
	dec	hl
	push	iy
	pop	de
	dec	de
	ld	a, #0x01
	push	af
	inc	sp
	ld	bc, #0x0003
	push	bc
	push	bc
	call	_vdp_hmmv
;src/game.c:264: vdp_draw_text(206, 56, "STR", COL_INK, COL_LTGRAY);
	ld	hl, #0x401
	push	hl
	ld	hl, #___str_6
	push	hl
	ld	de, #0x0038
	ld	hl, #0x00ce
	call	_vdp_draw_text
;src/game.c:265: for (i = 0; i < 3; i++) {
	ld	b, #0x00
00109$:
;src/game.c:266: vdp_hmmv(226 + i * 8, 57, 6, 5, (i < g_wind_str) ? COL_AMBER : COL_MIDGRAY);
	ld	a, b
	ld	hl, #_g_wind_str
	sub	a, (hl)
	jr	nc, 00115$
	ld	c, #0x0b
	jr	00116$
00115$:
	ld	c, #0x03
00116$:
	ld	l, b
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #0x00e2
	add	hl, de
	push	hl
	push	bc
	ld	a, c
	push	af
	inc	sp
	ld	de, #0x0005
	push	de
	ld	de, #0x0006
	push	de
	ld	de, #0x0039
	call	_vdp_hmmv
	pop	bc
	pop	hl
;src/game.c:267: vdp_rect_box(226 + i * 8, 57, 6, 5, COL_INK);
	push	bc
	ld	a, #0x01
	push	af
	inc	sp
	ld	de, #0x0005
	push	de
	ld	de, #0x0006
	push	de
	ld	de, #0x0039
	call	_vdp_rect_box
	pop	bc
;src/game.c:265: for (i = 0; i < 3; i++) {
	inc	b
	ld	a, b
	sub	a, #0x03
	jr	c, 00109$
;src/game.c:271: vdp_hmmv(204, 68, 46, 22, COL_PAPER);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #0x0016
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x0044
	ld	l, #0xcc
	call	_vdp_hmmv
;src/game.c:272: vdp_rect_box(204, 68, 46, 22, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x0016
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x0044
	ld	l, #0xcc
	call	_vdp_rect_box
;src/game.c:273: vdp_hmmv(205, 69, 44, 8, COL_P1);
	ld	a, #0x07
	push	af
	inc	sp
	ld	hl, #0x0008
	push	hl
	ld	l, #0x2c
	push	hl
	ld	de, #0x0045
	ld	l, #0xcd
	call	_vdp_hmmv
;src/game.c:274: vdp_draw_text(208, 69, "1P", COL_WHITE, COL_P1);
	ld	hl, #0x706
	push	hl
	ld	hl, #___str_7
	push	hl
	ld	de, #0x0045
	ld	hl, #0x00d0
	call	_vdp_draw_text
;src/game.c:275: vdp_draw_u8_2d(214, 80, g_p1_pct, COL_P1_DARK, COL_PAPER);
	ld	hl, #0x508
	push	hl
	ld	a, (_g_p1_pct)
	push	af
	inc	sp
	ld	de, #0x0050
	ld	hl, #0x00d6
	call	_vdp_draw_u8_2d
;src/game.c:276: vdp_draw_char(226, 80, '%', COL_P1_DARK, COL_PAPER);
	ld	hl, #0x508
	push	hl
	ld	a, #0x25
	push	af
	inc	sp
	ld	de, #0x0050
	ld	hl, #0x00e2
	call	_vdp_draw_char
;src/game.c:279: vdp_hmmv(204, 94, 46, 10, COL_PAPER);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #0x000a
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x005e
	ld	l, #0xcc
	call	_vdp_hmmv
;src/game.c:280: vdp_rect_box(204, 94, 46, 10, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x000a
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x005e
	ld	l, #0xcc
	call	_vdp_rect_box
;src/game.c:282: uint16_t w1 = (uint16_t)g_p1_pct * 44 / 100;
	ld	a, (_g_p1_pct)
	ld	c, a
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
	ld	de, #0x0064
	call	__divuint
	ld	c, e
	ld	b, d
;src/game.c:283: uint16_t w2 = (uint16_t)g_p2_pct * 44 / 100;
	ld	a, (_g_p2_pct)
	ld	e, a
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	push	bc
	ld	de, #0x0064
	call	__divuint
	pop	bc
;src/game.c:284: if (w1 > 0) vdp_hmmv(205, 95, w1, 8, COL_P1);
	ld	a, b
	or	a, c
	jr	z, 00106$
	push	de
	ld	a, #0x07
	push	af
	inc	sp
	ld	hl, #0x0008
	push	hl
	push	bc
	ld	de, #0x005f
	ld	l, #0xcd
	call	_vdp_hmmv
	pop	de
00106$:
;src/game.c:285: if (w2 > 0) vdp_hmmv((uint16_t)(249 - w2), 95, w2, 8, COL_P2);
	ld	a, d
	or	a, e
	jr	z, 00108$
	ld	hl, #0x00f9
	cp	a, a
	sbc	hl, de
	ld	a, #0x09
	push	af
	inc	sp
	ld	bc, #0x0008
	push	bc
	push	de
	ld	de, #0x005f
	call	_vdp_hmmv
00108$:
;src/game.c:289: vdp_hmmv(204, 108, 46, 22, COL_PAPER);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #0x0016
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x006c
	ld	l, #0xcc
	call	_vdp_hmmv
;src/game.c:290: vdp_rect_box(204, 108, 46, 22, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x0016
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x006c
	ld	l, #0xcc
	call	_vdp_rect_box
;src/game.c:291: vdp_hmmv(205, 109, 44, 8, COL_P2);
	ld	a, #0x09
	push	af
	inc	sp
	ld	hl, #0x0008
	push	hl
	ld	l, #0x2c
	push	hl
	ld	de, #0x006d
	ld	l, #0xcd
	call	_vdp_hmmv
;src/game.c:292: vdp_draw_text(208, 109, g_vs_cpu ? "CPU" : "2P", COL_WHITE, COL_P2);
	ld	a, (_g_vs_cpu+0)
	or	a, a
	jr	z, 00117$
	ld	bc, #___str_8+0
	jr	00118$
00117$:
	ld	bc, #___str_9+0
00118$:
	ld	hl, #0x906
	push	hl
	push	bc
	ld	de, #0x006d
	ld	hl, #0x00d0
	call	_vdp_draw_text
;src/game.c:293: vdp_draw_u8_2d(214, 120, g_p2_pct, COL_P2_DARK, COL_PAPER);
	ld	hl, #0x50a
	push	hl
	ld	a, (_g_p2_pct)
	push	af
	inc	sp
	ld	de, #0x0078
	ld	hl, #0x00d6
	call	_vdp_draw_u8_2d
;src/game.c:294: vdp_draw_char(226, 120, '%', COL_P2_DARK, COL_PAPER);
	ld	hl, #0x50a
	push	hl
	ld	a, #0x25
	push	af
	inc	sp
	ld	de, #0x0078
	ld	hl, #0x00e2
	call	_vdp_draw_char
;src/game.c:297: vdp_hmmv(204, 134, 46, 26, COL_PAPER);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #0x001a
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x0086
	ld	l, #0xcc
	call	_vdp_hmmv
;src/game.c:298: vdp_rect_box(204, 134, 46, 26, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x001a
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x0086
	ld	l, #0xcc
	call	_vdp_rect_box
;src/game.c:299: vdp_draw_text(206, 137, "TRN", COL_INK, COL_PAPER);
	ld	hl, #0x501
	push	hl
	ld	hl, #___str_10
	push	hl
	ld	de, #0x0089
	ld	hl, #0x00ce
	call	_vdp_draw_text
;src/game.c:300: vdp_draw_u8_2d(230, 137, g_turn_num, COL_INK, COL_PAPER);
	ld	hl, #0x501
	push	hl
	ld	a, (_g_turn_num)
	push	af
	inc	sp
	ld	de, #0x0089
	ld	hl, #0x00e6
	call	_vdp_draw_u8_2d
;src/game.c:301: vdp_draw_text(206, 148, "SHT", COL_AMBER, COL_PAPER);
	ld	hl, #0x50b
	push	hl
	ld	hl, #___str_11
	push	hl
	ld	de, #0x0094
	ld	hl, #0x00ce
	call	_vdp_draw_text
;src/game.c:302: vdp_draw_char(230, 148, (char)('1' + g_shot_idx), COL_AMBER, COL_PAPER);
	ld	a, (_g_shot_idx)
	add	a, #0x31
	ld	h, #0x05
	push	hl
	inc	sp
	ld	h, #0x0b
	push	hl
	inc	sp
	push	af
	inc	sp
	ld	de, #0x0094
	ld	hl, #0x00e6
	call	_vdp_draw_char
;src/game.c:303: vdp_draw_text(236, 148, "/3", COL_INK, COL_PAPER);
	ld	hl, #0x501
	push	hl
	ld	hl, #___str_12
	push	hl
	ld	de, #0x0094
	ld	hl, #0x00ec
	call	_vdp_draw_text
;src/game.c:306: vdp_hmmv(204, 164, 46, 36, COL_PAPER);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #0x0024
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x00a4
	ld	l, #0xcc
	call	_vdp_hmmv
;src/game.c:307: vdp_rect_box(204, 164, 46, 36, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x0024
	push	hl
	ld	l, #0x2e
	push	hl
	ld	de, #0x00a4
	ld	l, #0xcc
	call	_vdp_rect_box
;src/game.c:308: vdp_draw_text(208, 167, "CHARGE", COL_INK, COL_PAPER);
	ld	hl, #0x501
	push	hl
	ld	hl, #___str_13
	push	hl
	ld	de, #0x00a7
	ld	hl, #0x00d0
	call	_vdp_draw_text
;src/game.c:309: draw_hud_charge();
	call	_draw_hud_charge
;src/game.c:310: vdp_draw_text(208, 190, "NORMAL", COL_INK, COL_PAPER);
	ld	hl, #0x501
	push	hl
	ld	hl, #___str_14
	push	hl
	ld	de, #0x00be
	ld	hl, #0x00d0
	call	_vdp_draw_text
;src/game.c:311: }
	ret
___str_0:
	.ascii "ANCHORZ FIELD MSX2"
	.db 0x00
___str_1:
	.ascii "STG 01"
	.db 0x00
___str_2:
	.ascii "P1 TURN"
	.db 0x00
___str_3:
	.ascii "CPU TRN"
	.db 0x00
___str_4:
	.ascii "P2 TURN"
	.db 0x00
___str_5:
	.ascii "WIND"
	.db 0x00
___str_6:
	.ascii "STR"
	.db 0x00
___str_7:
	.ascii "1P"
	.db 0x00
___str_8:
	.ascii "CPU"
	.db 0x00
___str_9:
	.ascii "2P"
	.db 0x00
___str_10:
	.ascii "TRN"
	.db 0x00
___str_11:
	.ascii "SHT"
	.db 0x00
___str_12:
	.ascii "/3"
	.db 0x00
___str_13:
	.ascii "CHARGE"
	.db 0x00
___str_14:
	.ascii "NORMAL"
	.db 0x00
;src/game.c:313: static void draw_machine_and_chain(uint8_t draw_aim) {
;	---------------------------------
; Function draw_machine_and_chain
; ---------------------------------
_draw_machine_and_chain:
	call	___sdcc_enter_ix
	ld	hl, #-16
	add	hl, sp
	ld	sp, hl
	ld	-2 (ix), a
;src/game.c:317: restore_field_snapshot();
	call	_restore_field_snapshot
;src/game.c:320: for (i = 0; i < g_shot_idx; i++) {
	ld	-1 (ix), #0x00
00114$:
	ld	a, -1 (ix)
	ld	hl, #_g_shot_idx
	sub	a, (hl)
	jp	nc, 00101$
;src/game.c:325: (int16_t)(FIELD_OY + (g_pt_y[i + 1] << 1)),
	ld	a, -1 (ix)
	ld	-3 (ix), a
	inc	-3 (ix)
	ld	a, -3 (ix)
	ld	-6 (ix), a
	rlca
	sbc	a, a
	ld	-5 (ix), a
	ld	de, #_g_pt_y
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, (hl)
	ld	-3 (ix), a
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
	ld	a, -4 (ix)
	ld	-8 (ix), a
	ld	-7 (ix), #0x00
	sla	-8 (ix)
	rl	-7 (ix)
	ld	de, #0x000a
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -4 (ix)
	ld	-10 (ix), a
	ld	a, -3 (ix)
	ld	-9 (ix), a
;src/game.c:324: (int16_t)(FIELD_OX + (g_pt_x[i + 1] << 1)),
	ld	de, #_g_pt_x
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, (hl)
	ld	-3 (ix), a
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
	ld	a, -4 (ix)
	ld	-6 (ix), a
	ld	-5 (ix), #0x00
	sla	-6 (ix)
	rl	-5 (ix)
	ld	de, #0x0004
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -4 (ix)
	ld	-8 (ix), a
	ld	a, -3 (ix)
	ld	-7 (ix), a
;src/game.c:323: (int16_t)(FIELD_OY + (g_pt_y[i] << 1)),
	ld	de, #_g_pt_y
	ld	l, -1 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, (hl)
	ld	-3 (ix), a
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
	ld	a, -4 (ix)
	ld	-6 (ix), a
	ld	-5 (ix), #0x00
	sla	-6 (ix)
	rl	-5 (ix)
	ld	de, #0x000a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -4 (ix)
	ld	-6 (ix), a
	ld	a, -3 (ix)
	ld	-5 (ix), a
;src/game.c:322: (int16_t)(FIELD_OX + (g_pt_x[i] << 1)),
	ld	de, #_g_pt_x
	ld	l, -1 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, (hl)
	ld	-3 (ix), a
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
	ld	a, -4 (ix)
	ld	-12 (ix), a
	ld	-11 (ix), #0x00
	sla	-12 (ix)
	rl	-11 (ix)
	ld	de, #0x0004
	ld	l, -12 (ix)
	ld	h, -11 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, #0x0b
	push	af
	inc	sp
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	push	hl
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	push	hl
	ld	e, -6 (ix)
	ld	d, -5 (ix)
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	call	_vdp_line
;src/game.c:320: for (i = 0; i < g_shot_idx; i++) {
	inc	-1 (ix)
	jp	00114$
00101$:
;src/game.c:331: sx = FIELD_OX + ((uint16_t)g_mach_x << 1);
	ld	a, (_g_mach_x)
	ld	h, #0x00
	ld	l, a
	add	hl, hl
	ld	bc, #0x0004
	add	hl, bc
	ld	-14 (ix), l
	ld	-13 (ix), h
;src/game.c:332: sy = FIELD_OY + ((uint16_t)g_mach_y << 1);
	ld	a, (_g_mach_y)
	ld	l, a
	ld	h, #0x00
	add	hl, hl
	ld	bc, #0x000a
	add	hl, bc
	ld	-12 (ix), l
	ld	-11 (ix), h
;src/game.c:333: vdp_hmmv(sx - 3, sy - 3, 7, 7, COL_INK);
	ld	a, -12 (ix)
	ld	-10 (ix), a
	ld	a, -11 (ix)
	ld	-9 (ix), a
	ld	a, -10 (ix)
	add	a, #0xfd
	ld	-4 (ix), a
	ld	a, -9 (ix)
	adc	a, #0xff
	ld	-3 (ix), a
	ld	a, -4 (ix)
	ld	-8 (ix), a
	ld	a, -3 (ix)
	ld	-7 (ix), a
	ld	a, -14 (ix)
	ld	-6 (ix), a
	ld	a, -13 (ix)
	ld	-5 (ix), a
	ld	a, -6 (ix)
	add	a, #0xfd
	ld	-4 (ix), a
	ld	a, -5 (ix)
	adc	a, #0xff
	ld	-3 (ix), a
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x0007
	push	hl
	push	hl
	ld	e, -8 (ix)
	ld	d, -7 (ix)
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	call	_vdp_hmmv
;src/game.c:334: vdp_hmmv(sx - 2, sy - 2, 5, 5, (g_turn_player == 0) ? COL_P1_DARK : COL_P2_DARK);
	ld	a, (_g_turn_player+0)
	or	a, a
	ld	a, #0x08
	jr	z, 00121$
	ld	a, #0x0a
00121$:
	ld	e, -10 (ix)
	ld	d, -9 (ix)
	dec	de
	dec	de
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	dec	hl
	dec	hl
	push	af
	inc	sp
	ld	bc, #0x0005
	push	bc
	push	bc
	call	_vdp_hmmv
;src/game.c:335: vdp_pset(sx, sy, COL_WHITE);
	ld	a, #0x06
	push	af
	inc	sp
	ld	e, -12 (ix)
	ld	d, -11 (ix)
	ld	l, -14 (ix)
	ld	h, -13 (ix)
	call	_vdp_pset
;src/game.c:338: if (draw_aim) {
	ld	a, -2 (ix)
	or	a, a
	jp	z, 00118$
;src/game.c:339: uint8_t ox = g_pt_x[g_shot_idx];
	ld	hl, #_g_pt_x
	ld	a, (_g_shot_idx)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	ld	-16 (ix), a
;src/game.c:340: uint8_t oy = g_pt_y[g_shot_idx];
	ld	hl, #_g_pt_y
	ld	a, (_g_shot_idx)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	ld	-15 (ix), a
;src/game.c:341: int16_t cx = (int16_t)COS_LUT[g_aim_dir];
	ld	hl, #_COS_LUT
	ld	a, (_g_aim_dir)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	ld	-14 (ix), a
	rlca
	sbc	a, a
	ld	-13 (ix), a
;src/game.c:342: int16_t sy_v = (int16_t)SIN_LUT[g_aim_dir];
	ld	hl, #_SIN_LUT
	ld	a, (_g_aim_dir)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	ld	-12 (ix), a
	rlca
	sbc	a, a
	ld	-11 (ix), a
;src/game.c:345: for (i = 0; i < 3; i++) {
	ld	-1 (ix), #0x00
00116$:
;src/game.c:346: int16_t tx = (int16_t)ox + ((cx * DIST[i]) >> 7);
	ld	c, -16 (ix)
	ld	b, #0x00
	ld	a, #<(_draw_machine_and_chain_DIST_30000_151)
	add	a, -1 (ix)
	ld	l, a
	ld	a, #>(_draw_machine_and_chain_DIST_30000_151)
	adc	a, #0x00
	ld	h, a
	ld	e, (hl)
	ld	d, #0x00
	push	bc
	push	de
	ld	l, -14 (ix)
	ld	h, -13 (ix)
	call	__mulint
	ex	de, hl
	pop	de
	pop	bc
	add	hl, hl
	ld	l, h
	ld	h, #0x00
	jr	nc,00208$
	dec	h
00208$:
	add	hl, bc
	ld	-6 (ix), l
	ld	-5 (ix), h
;src/game.c:347: int16_t ty = (int16_t)oy + ((sy_v * DIST[i]) >> 7);
	ld	c, -15 (ix)
	ld	b, #0x00
	push	bc
	ld	l, -12 (ix)
	ld	h, -11 (ix)
	call	__mulint
	pop	bc
	ex	de, hl
	add	hl, hl
	ld	l, h
	ld	h, #0x00
	jr	nc,00209$
	dec	h
00209$:
	add	hl, bc
	ld	-4 (ix), l
	ld	-3 (ix), h
;src/game.c:348: if (tx >= 2 && tx < GRID_W - 2 && ty >= 2 && ty < GRID_H - 2) {
	ld	a, -6 (ix)
	ld	b, -5 (ix)
	sub	a, #0x02
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x80
	jp	c, 00117$
	ld	a, -6 (ix)
	sub	a, #0x5e
	ld	a, -5 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jp	nc, 00117$
	ld	a, -4 (ix)
	ld	b, -3 (ix)
	sub	a, #0x02
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x80
	jp	c, 00117$
	ld	a, -4 (ix)
	sub	a, #0x5e
	ld	a, -3 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jp	nc, 00117$
;src/game.c:349: uint16_t px = FIELD_OX + ((uint16_t)tx << 1);
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	add	hl, hl
	ld	bc, #0x0004
	add	hl, bc
	ld	c, l
	ld	b, h
;src/game.c:350: uint16_t py = FIELD_OY + ((uint16_t)ty << 1);
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	add	hl, hl
	ld	de, #0x000a
	add	hl, de
;src/game.c:352: vdp_rect_box(px - 3, py - 3, 7, 7, COL_AMBER);
	ld	-10 (ix), l
	ld	-9 (ix), h
	ex	de, hl
	ld	-8 (ix), c
	ld	-7 (ix), b
;src/game.c:353: vdp_hmmv(px - 1, py - 1, 3, 3, COL_GOLD);
	ld	l, e
	ld	h, d
	dec	hl
	ld	a, -8 (ix)
	add	a, #0xff
	ld	-4 (ix), a
	ld	a, -7 (ix)
	adc	a, #0xff
	ld	-3 (ix), a
	ld	-6 (ix), l
	ld	-5 (ix), h
;src/game.c:351: if (i == g_charge) {
	ld	a, -1 (ix)
	ld	hl, #_g_charge
	sub	a, (hl)
	jr	nz, 00103$
;src/game.c:352: vdp_rect_box(px - 3, py - 3, 7, 7, COL_AMBER);
	ld	a, e
	add	a, #0xfd
	ld	e, a
	ld	a, d
	adc	a, #0xff
	ld	d, a
	ld	a, -8 (ix)
	add	a, #0xfd
	ld	l, a
	ld	a, -7 (ix)
	adc	a, #0xff
	ld	h, a
	ld	a, #0x0b
	push	af
	inc	sp
	ld	bc, #0x0007
	push	bc
	push	bc
	call	_vdp_rect_box
;src/game.c:353: vdp_hmmv(px - 1, py - 1, 3, 3, COL_GOLD);
	ld	a, #0x0c
	push	af
	inc	sp
	ld	hl, #0x0003
	push	hl
	push	hl
	ld	e, -6 (ix)
	ld	d, -5 (ix)
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	call	_vdp_hmmv
	jr	00117$
00103$:
;src/game.c:355: vdp_hmmv(px - 1, py - 1, 3, 3, COL_INK);
	push	bc
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x0003
	push	hl
	push	hl
	ld	e, -6 (ix)
	ld	d, -5 (ix)
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	call	_vdp_hmmv
	pop	bc
;src/game.c:356: vdp_pset(px, py, COL_GOLD);
	ld	a, #0x0c
	push	af
	inc	sp
	ld	e, -10 (ix)
	ld	d, -9 (ix)
	ld	l, c
	ld	h, b
	call	_vdp_pset
00117$:
;src/game.c:345: for (i = 0; i < 3; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x03
	jp	c, 00116$
00118$:
;src/game.c:361: }
	ld	sp, ix
	pop	ix
	ret
_draw_machine_and_chain_DIST_30000_151:
	.db #0x10	; 16
	.db #0x1c	; 28
	.db #0x28	; 40
;src/game.c:364: static int16_t cross2(int16_t ax, int16_t ay, int16_t bx, int16_t by, int16_t cx, int16_t cy) {
;	---------------------------------
; Function cross2
; ---------------------------------
_cross2:
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	hl
	ld	c, e
	ld	b, d
;src/game.c:365: return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
	ld	a, 4 (ix)
	sub	a, -2 (ix)
	ld	l, a
	ld	a, 5 (ix)
	sbc	a, -1 (ix)
	ld	h, a
	ld	a, 10 (ix)
	sub	a, c
	ld	e, a
	ld	a, 11 (ix)
	sbc	a, b
	push	bc
	ld	d, a
	call	__mulint
	ex	de, hl
	pop	bc
	ld	a, 6 (ix)
	sub	a, c
	ld	c, a
	ld	a, 7 (ix)
	sbc	a, b
	ld	b, a
	ld	a, 8 (ix)
	sub	a, -2 (ix)
	ld	e, a
	ld	a, 9 (ix)
	sbc	a, -1 (ix)
	push	hl
	ld	d, a
	ld	l, c
	ld	h, b
	call	__mulint
	pop	hl
	cp	a, a
	sbc	hl, de
	ex	de, hl
;src/game.c:366: }
	pop	af
	pop	ix
	pop	hl
	pop	af
	pop	af
	pop	af
	pop	af
	jp	(hl)
;src/game.c:368: static uint8_t segs_cross(uint8_t x1, uint8_t y1, uint8_t x2, uint8_t y2,
;	---------------------------------
; Function segs_cross
; ---------------------------------
_segs_cross:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-14
	add	iy, sp
	ld	sp, iy
;src/game.c:370: int16_t d1 = cross2(x3, y3, x4, y4, x1, y1);
	ld	-14 (ix), l
	ld	-13 (ix), #0x00
	ld	-12 (ix), a
	ld	-11 (ix), #0x00
	ld	l, 9 (ix)
	ld	h, #0x00
	ld	c, 8 (ix)
	ld	b, #0x00
	ld	e, 7 (ix)
	ld	d, #0x00
	ld	a, 6 (ix)
	ld	-10 (ix), a
	ld	-9 (ix), #0x00
	push	hl
	push	bc
	push	de
	push	hl
	ld	l, -14 (ix)
	ld	h, #0x00
	ex	(sp), hl
	push	hl
	ld	l, -12 (ix)
	ld	h, #0x00
	ex	(sp), hl
	push	hl
	push	bc
	ld	l, -10 (ix)
	ld	h, #0x00
	call	_cross2
	ld	-8 (ix), e
	ld	-7 (ix), d
	pop	de
	pop	bc
	pop	hl
;src/game.c:371: int16_t d2 = cross2(x3, y3, x4, y4, x2, y2);
	ld	a, 5 (ix)
	ld	-6 (ix), a
	ld	-5 (ix), #0x00
	ld	a, 4 (ix)
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
	push	hl
	push	bc
	push	de
	push	hl
	ld	l, -6 (ix)
	ld	h, #0x00
	ex	(sp), hl
	push	hl
	ld	l, -4 (ix)
	ld	h, #0x00
	ex	(sp), hl
	push	hl
	push	bc
	ld	l, -10 (ix)
	ld	h, #0x00
	call	_cross2
	ld	-2 (ix), e
	ld	-1 (ix), d
;src/game.c:372: int16_t d3 = cross2(x1, y1, x2, y2, x3, y3);
	ld	e, -10 (ix)
	ld	d, #0x00
	push	de
	ld	e, -6 (ix)
	ld	d, #0x00
	push	de
	ld	e, -4 (ix)
	ld	d, #0x00
	push	de
	ld	e, -14 (ix)
	ld	d, #0x00
	ld	l, -12 (ix)
	ld	h, #0x00
	call	_cross2
	push	de
	pop	iy
	pop	bc
	pop	hl
;src/game.c:373: int16_t d4 = cross2(x1, y1, x2, y2, x4, y4);
	push	iy
	push	hl
	push	bc
	ld	l, -6 (ix)
	ld	h, #0x00
	push	hl
	ld	l, -4 (ix)
	ld	h, #0x00
	push	hl
	ld	e, -14 (ix)
	ld	d, #0x00
	ld	l, -12 (ix)
	ld	h, #0x00
	call	_cross2
	pop	iy
;src/game.c:374: if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) &&
	ld	c, -8 (ix)
	ld	b, -7 (ix)
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	xor	a, a
	cp	a, c
	sbc	a, b
	jp	po, 00144$
	xor	a, #0x80
00144$:
	jp	p, 00105$
	bit	7, h
	jr	nz, 00109$
00105$:
	bit	7, b
	jr	z, 00102$
	xor	a, a
	cp	a, l
	sbc	a, h
	jp	po, 00145$
	xor	a, #0x80
00145$:
	jp	p, 00102$
00109$:
;src/game.c:375: ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0))) {
	push	iy
	pop	bc
	xor	a, a
	cp	a, c
	sbc	a, b
	jp	po, 00146$
	xor	a, #0x80
00146$:
	jp	p, 00108$
	bit	7, d
	jr	nz, 00101$
00108$:
	bit	7, b
	jr	z, 00102$
	xor	a, a
	cp	a, e
	sbc	a, d
	jp	po, 00147$
	xor	a, #0x80
00147$:
	jp	p, 00102$
00101$:
;src/game.c:376: return 1;
	ld	a, #0x01
	jr	00110$
00102$:
;src/game.c:378: return 0;
	xor	a, a
00110$:
;src/game.c:379: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	bc
	pop	bc
	pop	bc
	jp	(hl)
;src/game.c:384: static uint8_t vis_get(uint8_t x, uint8_t y) {
;	---------------------------------
; Function vis_get
; ---------------------------------
_vis_get:
	ld	b, a
;src/game.c:385: return (g_vis[g_row12[y] + (x >> 3)] & BIT_MASK[x & 7]) ? 1 : 0;
	ld	h, #0x00
	add	hl, hl
	ld	de, #_g_row12
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	a, b
	rrca
	rrca
	rrca
	and	a, #0x1f
	ld	l, a
	ld	h, #0x00
	add	hl, de
	ld	de, #_g_vis
	add	hl, de
	ld	c, (hl)
	ld	de, #_BIT_MASK+0
	ld	a, b
	and	a, #0x07
	ld	l, a
	ld	h, #0x00
	add	hl, de
	ld	a, (hl)
	and	a, c
	ld	a, #0x01
	ret	nz
	xor	a, a
;src/game.c:386: }
	ret
;src/game.c:388: static void vis_set(uint8_t x, uint8_t y) {
;	---------------------------------
; Function vis_set
; ---------------------------------
_vis_set:
	ld	b, a
;src/game.c:389: g_vis[g_row12[y] + (x >> 3)] |= BIT_MASK[x & 7];
	ld	h, #0x00
	add	hl, hl
	ld	de, #_g_row12
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	a, b
	rrca
	rrca
	rrca
	and	a, #0x1f
	ld	l, a
	ld	h, #0x00
	add	hl, de
	ld	de, #_g_vis
	add	hl, de
	ld	c, (hl)
	ld	a, b
	and	a, #0x07
	add	a, #<(_BIT_MASK)
	ld	e, a
	ld	a, #0x00
	adc	a, #>(_BIT_MASK)
	ld	d, a
	ld	a, (de)
	or	a, c
	ld	(hl), a
;src/game.c:390: }
	ret
;src/game.c:392: static void raster_wall_seg(uint8_t x0, uint8_t y0, uint8_t x1, uint8_t y1) {
;	---------------------------------
; Function raster_wall_seg
; ---------------------------------
_raster_wall_seg:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-25
	add	iy, sp
	ld	sp, iy
	ld	-3 (ix), a
	ld	-4 (ix), l
;src/game.c:393: int16_t dx = (x1 > x0) ? (x1 - x0) : (x0 - x1);
	ld	c, 4 (ix)
	ld	e, -3 (ix)
	ld	a, -3 (ix)
	sub	a, 4 (ix)
	jr	nc, 00116$
	ld	a, c
	sub	a, e
	ld	-2 (ix), a
	sbc	a, a
	ld	-1 (ix), a
	jr	00117$
00116$:
	ld	a, e
	sub	a, c
	ld	-2 (ix), a
	sbc	a, a
	ld	-1 (ix), a
00117$:
	ld	a, -2 (ix)
	ld	-25 (ix), a
	ld	a, -1 (ix)
	ld	-24 (ix), a
;src/game.c:394: int16_t dy = -((y1 > y0) ? (y1 - y0) : (y0 - y1));
	ld	a, 5 (ix)
	ld	-8 (ix), a
	ld	-7 (ix), #0x00
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
	ld	a, -4 (ix)
	sub	a, 5 (ix)
	jr	nc, 00118$
	ld	a, -8 (ix)
	sub	a, -2 (ix)
	ld	-6 (ix), a
	sbc	a, a
	ld	-5 (ix), a
	jr	00119$
00118$:
	ld	a, -2 (ix)
	sub	a, -8 (ix)
	ld	-6 (ix), a
	sbc	a, a
	ld	-5 (ix), a
00119$:
	xor	a, a
	sub	a, -6 (ix)
	ld	-2 (ix), a
	sbc	a, a
	sub	a, -5 (ix)
	ld	-1 (ix), a
	ld	a, -2 (ix)
	ld	-23 (ix), a
	ld	a, -1 (ix)
	ld	-22 (ix), a
;src/game.c:395: int8_t sx = (x0 < x1) ? 1 : -1;
	ld	a, -3 (ix)
	sub	a, 4 (ix)
	jr	nc, 00120$
	ld	a, #0x01
	jr	00121$
00120$:
	ld	a, #0xff
00121$:
	ld	-21 (ix), a
;src/game.c:396: int8_t sy = (y0 < y1) ? 1 : -1;
	ld	a, -4 (ix)
	sub	a, 5 (ix)
	jr	nc, 00122$
	ld	-1 (ix), #0x01
	jr	00123$
00122$:
	ld	-1 (ix), #0xff
00123$:
	ld	a, -1 (ix)
	ld	-20 (ix), a
;src/game.c:397: int16_t err = dx + dy;
	pop	de
	push	de
	ld	l, -23 (ix)
	ld	h, -22 (ix)
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
;src/game.c:398: int16_t cx = x0, cy = y0;
	ld	a, -3 (ix)
	ld	-19 (ix), a
	ld	-18 (ix), #0x00
	ld	a, -4 (ix)
	ld	-17 (ix), a
	ld	-16 (ix), #0x00
00112$:
;src/game.c:401: vis_set((uint8_t)cx, (uint8_t)cy);
	ld	a, -17 (ix)
	ld	-15 (ix), a
	ld	a, -19 (ix)
	ld	l, -15 (ix)
	call	_vis_set
;src/game.c:402: if (cx == x1 && cy == y1) break;
	ld	a, 4 (ix)
	ld	-6 (ix), a
	ld	-5 (ix), #0x00
	ld	a, -19 (ix)
	sub	a, -6 (ix)
	jr	nz, 00102$
	ld	a, -18 (ix)
	or	a, a
	jr	nz, 00102$
	ld	a, 5 (ix)
	ld	-6 (ix), a
	ld	-5 (ix), #0x00
	ld	a, -17 (ix)
	sub	a, -6 (ix)
	jr	nz, 00206$
	ld	a, -16 (ix)
	or	a, a
	jp	z, 00114$
00206$:
00102$:
;src/game.c:404: int16_t e2 = err << 1;
	ld	a, -2 (ix)
	ld	-14 (ix), a
	ld	a, -1 (ix)
	ld	-13 (ix), a
	sla	-14 (ix)
	rl	-13 (ix)
;src/game.c:405: int16_t nx = cx, ny = cy;
	ld	a, -19 (ix)
	ld	-6 (ix), a
	ld	a, -18 (ix)
	ld	-5 (ix), a
	ld	a, -17 (ix)
	ld	-12 (ix), a
	ld	a, -16 (ix)
	ld	-11 (ix), a
;src/game.c:406: if (e2 >= dy) { err += dy; nx += sx; }
	ld	a, -14 (ix)
	sub	a, -23 (ix)
	ld	a, -13 (ix)
	sbc	a, -22 (ix)
	jp	po, 00208$
	xor	a, #0x80
00208$:
	jp	m, 00105$
	pop	hl
	pop	de
	push	de
	push	hl
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	a, -21 (ix)
	ld	-10 (ix), a
	rlca
	sbc	a, a
	ld	-9 (ix), a
	ld	a, -19 (ix)
	ld	-8 (ix), a
	ld	a, -18 (ix)
	ld	-7 (ix), a
	ld	e, -8 (ix)
	ld	d, -7 (ix)
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
00105$:
;src/game.c:407: if (e2 <= dx) { err += dx; ny += sy; }
	ld	a, -25 (ix)
	sub	a, -14 (ix)
	ld	a, -24 (ix)
	sbc	a, -13 (ix)
	jp	po, 00209$
	xor	a, #0x80
00209$:
	jp	m, 00107$
	pop	de
	push	de
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	a, -20 (ix)
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	l, -12 (ix)
	ld	h, -11 (ix)
	add	hl, bc
	ld	-12 (ix), l
	ld	-11 (ix), h
00107$:
;src/game.c:408: if (nx != cx && ny != cy) {
	ld	a, -19 (ix)
	sub	a, -6 (ix)
	jr	nz, 00210$
	ld	a, -18 (ix)
	sub	a, -5 (ix)
	jr	z, 00109$
00210$:
	ld	a, -12 (ix)
	sub	a, -17 (ix)
	jr	nz, 00211$
	ld	a, -11 (ix)
	sub	a, -16 (ix)
	jr	z, 00109$
00211$:
;src/game.c:409: vis_set((uint8_t)nx, (uint8_t)cy);
	ld	a, -6 (ix)
	ld	l, -15 (ix)
	call	_vis_set
00109$:
;src/game.c:411: cx = nx;
	ld	a, -6 (ix)
	ld	-19 (ix), a
	ld	a, -5 (ix)
	ld	-18 (ix), a
;src/game.c:412: cy = ny;
	ld	a, -12 (ix)
	ld	-17 (ix), a
	ld	a, -11 (ix)
	ld	-16 (ix), a
	jp	00112$
00114$:
;src/game.c:415: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	jp	(hl)
;src/game.c:420: static void flood_outside_from(uint8_t sx, uint8_t sy) {
;	---------------------------------
; Function flood_outside_from
; ---------------------------------
_flood_outside_from:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-14
	add	iy, sp
	ld	sp, iy
	ld	-4 (ix), a
;src/game.c:422: if (vis_get(sx, sy)) return;
	ld	-5 (ix), l
	ld	a, -4 (ix)
	call	_vis_get
	or	a, a
	jp	nz, 00136$
;src/game.c:423: g_sx[sp] = sx;
	ld	hl, #_g_sx
	ld	a, -4 (ix)
	ld	(hl), a
;src/game.c:424: g_sy[sp] = sy;
	ld	hl, #_g_sy
	ld	a, -5 (ix)
	ld	(hl), a
;src/game.c:425: sp++;
	ld	hl, #0x0001
	ex	(sp), hl
;src/game.c:427: while (sp > 0) {
00126$:
	ld	a, -13 (ix)
	or	a, -14 (ix)
	jp	z, 00136$
;src/game.c:431: sp--;
	pop	hl
	push	hl
	dec	hl
	ex	(sp), hl
;src/game.c:432: x = g_sx[sp];
	ld	a, #<(_g_sx)
	add	a, -14 (ix)
	ld	l, a
	ld	a, #>(_g_sx)
	adc	a, -13 (ix)
	ld	h, a
	ld	e, (hl)
;src/game.c:433: y = g_sy[sp];
	ld	a, #<(_g_sy)
	add	a, -14 (ix)
	ld	l, a
	ld	a, #>(_g_sy)
	adc	a, -13 (ix)
	ld	h, a
	ld	a, (hl)
;src/game.c:434: vrow = &g_vis[g_row12[y]];
	ld	-12 (ix), a
	ld	l, a
	ld	h, #0x00
	add	hl, hl
	ld	bc, #_g_row12
	add	hl, bc
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	hl, #_g_vis
	add	hl, bc
	ld	-9 (ix), l
	ld	-8 (ix), h
;src/game.c:435: if (vrow[x >> 3] & BIT_MASK[x & 7]) continue;
	ld	a, e
	rrca
	rrca
	rrca
	and	a, #0x1f
	add	a, -9 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -8 (ix)
	ld	h, a
	ld	c, (hl)
	ld	a, e
	and	a, #0x07
	add	a, #<(_BIT_MASK)
	ld	l, a
	ld	a, #0x00
	adc	a, #>(_BIT_MASK)
	ld	h, a
	ld	a, (hl)
	and	a, c
	jr	nz, 00126$
;src/game.c:438: while (lx > 0 && !(vrow[(lx - 1) >> 3] & BIT_MASK[(lx - 1) & 7])) lx--;
	ld	c, e
00106$:
	ld	a, c
	or	a, a
	jr	z, 00180$
	ld	l, c
	ld	h, #0x00
	dec	hl
	ld	a, l
	ld	b, #0x03
00311$:
	sra	h
	rr	a
	djnz	00311$
	add	a, -9 (ix)
	ld	l, a
	ld	a, h
	adc	a, -8 (ix)
	ld	h, a
	ld	b, (hl)
	ld	l, c
	dec	l
	ld	a, l
	and	a, #0x07
	ld	d, #0x00
	add	a, #<(_BIT_MASK)
	ld	l, a
	ld	a, d
	adc	a, #>(_BIT_MASK)
	ld	h, a
	ld	a, (hl)
	and	a, b
	jr	nz, 00180$
	dec	c
	jr	00106$
00180$:
	ld	-11 (ix), c
;src/game.c:440: while (rx + 1 < GRID_W && !(vrow[(rx + 1) >> 3] & BIT_MASK[(rx + 1) & 7])) rx++;
	ld	-1 (ix), e
00110$:
	ld	c, -1 (ix)
	ld	b, #0x00
	inc	bc
	ld	a, c
	sub	a, #0x60
	ld	a, b
	sbc	a, #0x00
	jr	nc, 00181$
	ld	-7 (ix), c
	ld	-6 (ix), b
	ld	b, #0x03
00312$:
	sra	-6 (ix)
	rr	-7 (ix)
	djnz	00312$
	ld	e, -7 (ix)
	ld	d, #0x00
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	c, (hl)
	ld	a, -1 (ix)
	inc	a
	and	a, #0x07
	ld	e, a
	ld	d, #0x00
	ld	hl, #_BIT_MASK
	add	hl, de
	ld	a, (hl)
	and	a, c
	jr	nz, 00181$
	inc	-1 (ix)
	jr	00110$
00181$:
	ld	c, -1 (ix)
;src/game.c:442: for (xi = lx; xi <= rx; xi++) {
	ld	b, -11 (ix)
00130$:
	ld	a, c
	sub	a, b
	jr	c, 00113$
;src/game.c:443: vrow[xi >> 3] |= BIT_MASK[xi & 7];
	ld	a, b
	rrca
	rrca
	rrca
	and	a, #0x1f
	add	a, -9 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -8 (ix)
	ld	h, a
	ld	e, (hl)
	ld	a, b
	and	a, #0x07
	ld	iy, #_BIT_MASK
	push	bc
	ld	c, a
	ld	b, #0x00
	add	iy, bc
	pop	bc
	ld	a, (iy)
	or	a, e
	ld	(hl), a
;src/game.c:442: for (xi = lx; xi <= rx; xi++) {
	inc	b
	jr	00130$
00113$:
;src/game.c:446: for (dir = -1; dir <= 1; dir += 2) {
	ld	b, #0xff
00135$:
;src/game.c:447: int16_t ny = (int16_t)y + dir;
	ld	l, -12 (ix)
	ld	a, b
	ld	e, a
	rlca
	sbc	a, a
	ld	d, a
	ld	h, #0x00
	add	hl, de
	ld	-10 (ix), l
	ld	-9 (ix), h
;src/game.c:449: uint8_t in_span = 0;
	ld	-8 (ix), #0x00
;src/game.c:450: if (ny < 0 || ny >= GRID_H) continue;
	ld	e, -10 (ix)
	ld	d, -9 (ix)
	bit	7, d
	jp	nz, 00124$
	ld	a, e
	sub	a, #0x60
	ld	a, d
	sbc	a, #0x00
	jp	nc, 00124$
;src/game.c:451: nvrow = &g_vis[g_row12[ny]];
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	add	hl, hl
	ld	de, #_g_row12
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	hl, #_g_vis
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
;src/game.c:452: for (xi = lx; xi <= rx; xi++) {
	ld	a, -14 (ix)
	ld	-3 (ix), a
	ld	a, -13 (ix)
	ld	-2 (ix), a
	ld	a, -11 (ix)
	ld	-1 (ix), a
00133$:
	ld	a, c
	sub	a, -1 (ix)
	jr	c, 00183$
;src/game.c:453: if (!(nvrow[xi >> 3] & BIT_MASK[xi & 7])) {
	ld	a, -1 (ix)
	rrca
	rrca
	rrca
	and	a, #0x1f
	add	a, -7 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -6 (ix)
	ld	h, a
	ld	e, (hl)
	ld	a, -1 (ix)
	and	a, #0x07
	add	a, #<(_BIT_MASK)
	ld	l, a
	ld	a, #0x00
	adc	a, #>(_BIT_MASK)
	ld	h, a
	ld	a, (hl)
	and	a, e
	jr	nz, 00121$
;src/game.c:454: if (!in_span && sp < 511) {
	ld	a, -8 (ix)
	or	a, a
	jr	nz, 00134$
	ld	a, -3 (ix)
	ld	d, -2 (ix)
	sub	a, #0xff
	ld	a, d
	sbc	a, #0x01
	jr	nc, 00134$
;src/game.c:455: g_sx[sp] = xi;
	ld	a, #<(_g_sx)
	add	a, -3 (ix)
	ld	e, a
	ld	a, #>(_g_sx)
	adc	a, -2 (ix)
	ld	d, a
	ld	a, -1 (ix)
	ld	(de), a
;src/game.c:456: g_sy[sp] = (uint8_t)ny;
	ld	a, #<(_g_sy)
	add	a, -3 (ix)
	ld	l, a
	ld	a, #>(_g_sy)
	adc	a, -2 (ix)
	ld	e, -10 (ix)
	ld	h, a
	ld	(hl), e
;src/game.c:457: sp++;
	inc	-3 (ix)
	jr	nz, 00313$
	inc	-2 (ix)
00313$:
;src/game.c:458: in_span = 1;
	ld	-8 (ix), #0x01
	jr	00134$
00121$:
;src/game.c:461: in_span = 0;
	ld	-8 (ix), #0x00
00134$:
;src/game.c:452: for (xi = lx; xi <= rx; xi++) {
	inc	-1 (ix)
	jr	00133$
00183$:
	ld	a, -3 (ix)
	ld	-14 (ix), a
	ld	a, -2 (ix)
	ld	-13 (ix), a
00124$:
;src/game.c:446: for (dir = -1; dir <= 1; dir += 2) {
	inc	b
	inc	b
	ld	a, #0x01
	sub	a, b
	jp	nc, 00135$
	jp	00126$
00136$:
;src/game.c:466: }
	ld	sp, ix
	pop	ix
	ret
;src/game.c:473: static void capture_territory(uint8_t player) {
;	---------------------------------
; Function capture_territory
; ---------------------------------
_capture_territory:
	call	___sdcc_enter_ix
	ld	hl, #-24
	add	hl, sp
	ld	sp, hl
	ld	c, a
;src/game.c:475: uint8_t own = own_cell(player);
	push	bc
	ld	a, c
	call	_own_cell
	ld	-24 (ix), a
	pop	bc
;src/game.c:476: uint8_t enm = enemy_cell(player);
	ld	a, c
	call	_enemy_cell
	ld	-11 (ix), a
;src/game.c:477: uint8_t enm_x = 0, enm_y = 0, has_enm = 0;
	ld	-10 (ix), #0x00
	ld	-9 (ix), #0x00
	ld	-8 (ix), #0x00
;src/game.c:478: uint8_t min_y = GRID_H - 1, max_y = 0;
	ld	-23 (ix), #0x5f
	ld	-22 (ix), #0x00
;src/game.c:480: memset(g_vis, 0, sizeof(g_vis));
	ld	hl, #_g_vis
	ld	(hl), #0x00
	ld	e, l
	ld	d, h
	inc	de
	ld	bc, #0x047f
	ldir
;src/game.c:483: for (y = 0; y < GRID_H; y++) {
	ld	-3 (ix), #0x00
00161$:
;src/game.c:484: uint8_t *mrow = &g_map[g_row48[y]];
	ld	l, -3 (ix)
	ld	h, #0x00
	add	hl, hl
	ld	c, l
	ld	b, h
	ld	hl, #_g_row48
	add	hl, bc
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	hl, #_g_map
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
;src/game.c:485: uint8_t *vrow = &g_vis[g_row12[y]];
	ld	hl, #_g_row12
	add	hl, bc
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	hl, #_g_vis
	add	hl, bc
	ld	-7 (ix), l
	ld	-6 (ix), h
;src/game.c:486: for (x = 0; x < GRID_W; x += 2) {
	ld	-5 (ix), #0x00
00159$:
;src/game.c:487: uint8_t b = *mrow++;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	c, (hl)
	inc	-2 (ix)
	jr	nz, 00509$
	inc	-1 (ix)
00509$:
;src/game.c:488: uint8_t c0 = b >> 4;
	ld	a, c
	rlca
	rlca
	rlca
	rlca
	and	a, #0x0f
	ld	-4 (ix), a
;src/game.c:489: uint8_t c1 = b & 0x0F;
	ld	a, c
	and	a, #0x0f
	ld	c, a
;src/game.c:490: if (c0 == own || c0 == CELL_OOB) {
	ld	a, -24 (ix)
	sub	a, -4 (ix)
	jr	z, 00104$
	ld	a, -4 (ix)
	or	a, a
	jr	nz, 00105$
00104$:
;src/game.c:491: vrow[x >> 3] |= BIT_MASK[x & 7];
	ld	a, -5 (ix)
	rrca
	rrca
	rrca
	and	a, #0x1f
	add	a, -7 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -6 (ix)
	ld	h, a
	ld	e, (hl)
	ld	a, -5 (ix)
	and	a, #0x07
	ld	iy, #_BIT_MASK
	push	bc
	ld	c, a
	ld	b, #0x00
	add	iy, bc
	pop	bc
	ld	a, (iy)
	or	a, e
	ld	(hl), a
	jr	00106$
00105$:
;src/game.c:492: } else if (!has_enm && c0 == enm) {
	ld	a, -8 (ix)
	or	a, a
	jr	nz, 00106$
	ld	a, -4 (ix)
	sub	a, -11 (ix)
	jr	nz, 00106$
;src/game.c:493: enm_x = x; enm_y = y; has_enm = 1;
	ld	a, -5 (ix)
	ld	-10 (ix), a
	ld	a, -3 (ix)
	ld	-9 (ix), a
	ld	-8 (ix), #0x01
00106$:
;src/game.c:496: vrow[(x + 1) >> 3] |= BIT_MASK[(x + 1) & 7];
	ld	b, -5 (ix)
	ld	e, b
	inc	e
;src/game.c:495: if (c1 == own || c1 == CELL_OOB) {
	ld	a, -24 (ix)
	sub	a, c
	jr	z, 00111$
	ld	a, c
	or	a, a
	jr	nz, 00112$
00111$:
;src/game.c:496: vrow[(x + 1) >> 3] |= BIT_MASK[(x + 1) & 7];
	ld	l, -5 (ix)
	ld	h, #0x00
	inc	hl
	ld	a, #0x03
00514$:
	sra	h
	rr	l
	dec	a
	jr	nz, 00514$
	ld	a, l
	add	a, -7 (ix)
	ld	l, a
	ld	a, h
	adc	a, -6 (ix)
	ld	h, a
	ld	c, (hl)
	ld	a, e
	and	a, #0x07
	ld	d, #0x00
	add	a, #<(_BIT_MASK)
	ld	e, a
	ld	a, d
	adc	a, #>(_BIT_MASK)
	ld	d, a
	ld	a, (de)
	or	a, c
	ld	(hl), a
	jr	00160$
00112$:
;src/game.c:497: } else if (!has_enm && c1 == enm) {
	ld	a, -8 (ix)
	or	a, a
	jr	nz, 00160$
	ld	a, -11 (ix)
	sub	a, c
	jr	nz, 00160$
;src/game.c:498: enm_x = (uint8_t)(x + 1); enm_y = y; has_enm = 1;
	ld	-10 (ix), e
	ld	a, -3 (ix)
	ld	-9 (ix), a
	ld	-8 (ix), #0x01
00160$:
;src/game.c:486: for (x = 0; x < GRID_W; x += 2) {
	ld	a, b
	add	a, #0x02
	ld	-5 (ix), a
	sub	a, #0x60
	jp	c, 00159$
;src/game.c:483: for (y = 0; y < GRID_H; y++) {
	inc	-3 (ix)
	ld	a, -3 (ix)
	sub	a, #0x60
	jp	c, 00161$
;src/game.c:504: for (i = 0; i <= g_shot_idx; i++) {
	ld	-1 (ix), #0x00
00163$:
;src/game.c:505: raster_wall_seg(g_pt_x[i], g_pt_y[i], g_pt_x[i + 1], g_pt_y[i + 1]);
	ld	a, -1 (ix)
	inc	a
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	hl, #_g_pt_y
	add	hl, bc
	ex	de, hl
	ld	a, (de)
	ld	-2 (ix), a
	ld	hl, #_g_pt_x
	add	hl, bc
	ld	l, (hl)
	ld	iy, #_g_pt_y
	ld	c, -1 (ix)
	ld	b, #0x00
	add	iy, bc
	ld	h, (iy)
	ld	a, #<(_g_pt_x)
	add	a, -1 (ix)
	ld	c, a
	ld	a, #>(_g_pt_x)
	adc	a, #0x00
	ld	b, a
	ld	a, (bc)
	push	de
	push	iy
	ld	b, -2 (ix)
	push	bc
	inc	sp
	ld	b, l
	push	bc
	inc	sp
	ld	l, h
	call	_raster_wall_seg
	pop	iy
	pop	de
	ld	c, (iy)
;src/game.c:506: if (g_pt_y[i] < min_y) min_y = g_pt_y[i];
	ld	a, c
	sub	a, -23 (ix)
	jr	nc, 00118$
	ld	-23 (ix), c
00118$:
;src/game.c:507: if (g_pt_y[i] > max_y) max_y = g_pt_y[i];
	ld	a, -22 (ix)
	sub	a, c
	jr	nc, 00120$
	ld	-22 (ix), c
00120$:
;src/game.c:505: raster_wall_seg(g_pt_x[i], g_pt_y[i], g_pt_x[i + 1], g_pt_y[i + 1]);
	ld	a, (de)
;src/game.c:508: if (g_pt_y[i + 1] < min_y) min_y = g_pt_y[i + 1];
	ld	c, a
	sub	a, -23 (ix)
	jr	nc, 00122$
	ld	-23 (ix), c
00122$:
;src/game.c:509: if (g_pt_y[i + 1] > max_y) max_y = g_pt_y[i + 1];
	ld	a, -22 (ix)
	sub	a, c
	jr	nc, 00164$
	ld	-22 (ix), c
00164$:
;src/game.c:504: for (i = 0; i <= g_shot_idx; i++) {
	inc	-1 (ix)
	ld	a, (_g_shot_idx+0)
	sub	a, -1 (ix)
	jr	nc, 00163$
;src/game.c:513: if (has_enm) {
	ld	a, -8 (ix)
	or	a, a
	jr	z, 00249$
;src/game.c:514: flood_outside_from(enm_x, enm_y);
	ld	l, -9 (ix)
	ld	a, -10 (ix)
	call	_flood_outside_from
;src/game.c:518: for (y = 2; y < GRID_H - 2; y++) {
00249$:
	ld	a, -24 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	ld	-10 (ix), a
	ld	c, #0x02
00167$:
;src/game.c:519: uint8_t *mrow = &g_map[g_row48[y]];
	ld	e, c
	ld	d, #0x00
	ex	de, hl
	add	hl, hl
	ex	de, hl
	ld	hl, #_g_row48
	add	hl, de
	ld	a, (hl)
	inc	hl
	ld	l, (hl)
	add	a, #<(_g_map)
	ld	b, a
	ld	a, l
	adc	a, #>(_g_map)
	ld	-2 (ix), b
	ld	-1 (ix), a
;src/game.c:520: uint8_t *vrow = &g_vis[g_row12[y]];
	ld	hl, #_g_row12
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	hl, #_g_vis
	add	hl, de
	ld	-9 (ix), l
	ld	-8 (ix), h
;src/game.c:521: uint8_t row_changed = 0;
	ld	-7 (ix), #0x00
;src/game.c:522: for (x = 0; x < GRID_W; x += 2) {
	ld	e, #0x00
00165$:
;src/game.c:523: uint8_t b = *mrow;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	a, (hl)
;src/game.c:524: uint8_t c0 = b >> 4;
	ld	-6 (ix), a
	rlca
	rlca
	rlca
	rlca
	and	a, #0x0f
	ld	-5 (ix), a
;src/game.c:525: uint8_t c1 = b & 0x0F;
	ld	a, -6 (ix)
	and	a, #0x0f
	ld	b, a
	ld	-4 (ix), b
;src/game.c:526: uint8_t vb = vrow[x >> 3];
	ld	a, e
	rrca
	rrca
	rrca
	and	a, #0x1f
	add	a, -9 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -8 (ix)
	ld	h, a
	ld	a, (hl)
	ld	-3 (ix), a
;src/game.c:527: if ((c0 == CELL_LAND || c0 == CELL_ITEM) && !(vb & BIT_MASK[x & 7])) {
	ld	a, -5 (ix)
	dec	a
	jr	z, 00131$
	ld	a, -5 (ix)
	sub	a, #0x07
	jr	nz, 00129$
00131$:
	ld	a, e
	and	a, #0x07
	add	a, #<(_BIT_MASK)
	ld	l, a
	ld	a, #0x00
	adc	a, #>(_BIT_MASK)
	ld	h, a
	ld	a, (hl)
	and	a, -3 (ix)
	jr	nz, 00129$
;src/game.c:528: b = (uint8_t)((b & 0x0F) | (own << 4));
	ld	a, b
	or	a, -10 (ix)
	ld	-6 (ix), a
;src/game.c:529: row_changed = 1;
	ld	-7 (ix), #0x01
00129$:
;src/game.c:496: vrow[(x + 1) >> 3] |= BIT_MASK[(x + 1) & 7];
;src/game.c:531: if ((c1 == CELL_LAND || c1 == CELL_ITEM) && !(vb & BIT_MASK[(x + 1) & 7])) {
	ld	a, -4 (ix)
	dec	a
	jr	z, 00135$
	ld	a, -4 (ix)
	sub	a, #0x07
	jr	nz, 00133$
00135$:
	ld	a, e
	inc	a
	and	a, #0x07
	ld	b, #0x00
	add	a, #<(_BIT_MASK)
	ld	l, a
	ld	a, b
	adc	a, #>(_BIT_MASK)
	ld	h, a
	ld	a, (hl)
	and	a, -3 (ix)
	jr	nz, 00133$
;src/game.c:532: b = (uint8_t)((b & 0xF0) | own);
	ld	a, -6 (ix)
	and	a, #0xf0
	or	a, -24 (ix)
	ld	-6 (ix), a
;src/game.c:533: row_changed = 1;
	ld	-7 (ix), #0x01
00133$:
;src/game.c:535: *mrow++ = b;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	a, -6 (ix)
	ld	(hl), a
	inc	-2 (ix)
	jr	nz, 00523$
	inc	-1 (ix)
00523$:
;src/game.c:522: for (x = 0; x < GRID_W; x += 2) {
	inc	e
	inc	e
	ld	a, e
	sub	a, #0x60
	jp	c, 00165$
;src/game.c:537: if (row_changed) {
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00168$
;src/game.c:538: if (y < min_y) min_y = y;
	ld	a, c
	sub	a, -23 (ix)
	jr	nc, 00138$
	ld	-23 (ix), c
00138$:
;src/game.c:539: if (y > max_y) max_y = y;
	ld	a, -22 (ix)
	sub	a, c
	jr	nc, 00168$
	ld	-22 (ix), c
00168$:
;src/game.c:518: for (y = 2; y < GRID_H - 2; y++) {
	inc	c
	ld	a, c
	sub	a, #0x5e
	jp	c, 00167$
;src/game.c:544: for (i = 0; i <= g_shot_idx; i++) {
	ld	-3 (ix), #0x00
00171$:
;src/game.c:545: int16_t dx = (g_pt_x[i + 1] > g_pt_x[i]) ? (g_pt_x[i + 1] - g_pt_x[i]) : (g_pt_x[i] - g_pt_x[i + 1]);
	ld	a, -3 (ix)
	inc	a
	ld	-5 (ix), a
	rlca
	sbc	a, a
	ld	-4 (ix), a
	ld	a, #<(_g_pt_x)
	add	a, -5 (ix)
	ld	-21 (ix), a
	ld	a, #>(_g_pt_x)
	adc	a, -4 (ix)
	ld	-20 (ix), a
	ld	l, -21 (ix)
	ld	h, -20 (ix)
	ld	a, (hl)
	ld	-2 (ix), a
	ld	a, #<(_g_pt_x)
	add	a, -3 (ix)
	ld	l, a
	ld	a, #>(_g_pt_x)
	adc	a, #0x00
	ld	h, a
	ld	c, (hl)
	ld	a, -2 (ix)
	ld	-9 (ix), a
	ld	-8 (ix), #0x00
	ld	-7 (ix), c
	ld	-6 (ix), #0x00
	ld	a, c
	sub	a, -2 (ix)
	jr	nc, 00175$
	ld	a, -9 (ix)
	sub	a, -7 (ix)
	ld	e, a
	sbc	a, a
	ld	d, a
	jr	00176$
00175$:
	ld	a, -7 (ix)
	sub	a, -9 (ix)
	ld	e, a
	sbc	a, a
	ld	d, a
00176$:
	ld	-19 (ix), e
	ld	-18 (ix), d
;src/game.c:546: int16_t dy = -((g_pt_y[i + 1] > g_pt_y[i]) ? (g_pt_y[i + 1] - g_pt_y[i]) : (g_pt_y[i] - g_pt_y[i + 1]));
	ld	de, #_g_pt_y
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	add	hl, de
	ld	-17 (ix), l
	ld	-16 (ix), h
	ld	a, (hl)
	ld	-1 (ix), a
	ld	a, #<(_g_pt_y)
	add	a, -3 (ix)
	ld	l, a
	ld	a, #>(_g_pt_y)
	adc	a, #0x00
	ld	h, a
	ld	e, (hl)
	ld	a, -1 (ix)
	ld	-7 (ix), a
	ld	-6 (ix), #0x00
	ld	-5 (ix), e
	ld	-4 (ix), #0x00
	ld	a, e
	sub	a, -1 (ix)
	jr	nc, 00177$
	ld	a, -7 (ix)
	sub	a, -5 (ix)
	ld	l, a
	sbc	a, a
	ld	h, a
	jr	00178$
00177$:
	ld	a, -5 (ix)
	sub	a, -7 (ix)
	ld	l, a
	sbc	a, a
	ld	h, a
00178$:
	xor	a, a
	sub	a, l
	ld	b, a
	sbc	a, a
	sub	a, h
	ld	-15 (ix), b
	ld	-14 (ix), a
;src/game.c:547: int8_t sx = (g_pt_x[i] < g_pt_x[i + 1]) ? 1 : -1;
	ld	a, c
	sub	a, -2 (ix)
	jr	nc, 00179$
	ld	a, #0x01
	jr	00180$
00179$:
	ld	a, #0xff
00180$:
	ld	-13 (ix), a
;src/game.c:548: int8_t sy = (g_pt_y[i] < g_pt_y[i + 1]) ? 1 : -1;
	ld	a, e
	sub	a, -1 (ix)
	jr	nc, 00181$
	ld	a, #0x01
	jr	00182$
00181$:
	ld	a, #0xff
00182$:
	ld	-12 (ix), a
;src/game.c:549: int16_t err = dx + dy;
	ld	a, -19 (ix)
	add	a, -15 (ix)
	ld	-2 (ix), a
	ld	a, -18 (ix)
	adc	a, -14 (ix)
	ld	-1 (ix), a
;src/game.c:550: int16_t cx = g_pt_x[i], cy = g_pt_y[i];
	ld	-11 (ix), c
	ld	-10 (ix), #0x00
	ld	-9 (ix), e
	ld	-8 (ix), #0x00
00169$:
;src/game.c:552: uint8_t c = get_cell((uint8_t)cx, (uint8_t)cy);
	ld	l, -9 (ix)
	ld	h, -11 (ix)
	push	hl
	ld	a, h
	call	_get_cell
	pop	hl
;src/game.c:553: if (c == CELL_LAND || c == CELL_ITEM) set_cell((uint8_t)cx, (uint8_t)cy, own);
	cp	a, #0x01
	jr	z, 00144$
	cp	a, #0x07
	jr	nz, 00145$
00144$:
	ld	a, -24 (ix)
	push	af
	inc	sp
	ld	a, h
	call	_set_cell
00145$:
;src/game.c:554: if (cx == g_pt_x[i + 1] && cy == g_pt_y[i + 1]) break;
	ld	l, -21 (ix)
	ld	h, -20 (ix)
	ld	c, (hl)
	ld	b, #0x00
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	xor	a, a
	sbc	hl, bc
	jr	nz, 00148$
	ld	l, -17 (ix)
	ld	h, -16 (ix)
	ld	c, (hl)
	ld	b, #0x00
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	xor	a, a
	sbc	hl, bc
	jp	z, 00172$
00148$:
;src/game.c:556: int16_t e2 = err << 1;
	ld	a, -2 (ix)
	ld	-7 (ix), a
	ld	a, -1 (ix)
	ld	-6 (ix), a
	sla	-7 (ix)
	rl	-6 (ix)
;src/game.c:557: if (e2 >= dy) { err += dy; cx += sx; }
	ld	a, -7 (ix)
	sub	a, -15 (ix)
	ld	a, -6 (ix)
	sbc	a, -14 (ix)
	jp	po, 00531$
	xor	a, #0x80
00531$:
	jp	m, 00151$
	ld	e, -15 (ix)
	ld	d, -14 (ix)
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	a, -13 (ix)
	ld	-5 (ix), a
	rlca
	sbc	a, a
	ld	-4 (ix), a
	ld	c, -11 (ix)
	ld	b, -10 (ix)
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	add	hl, bc
	ld	-11 (ix), l
	ld	-10 (ix), h
00151$:
;src/game.c:558: if (e2 <= dx) { err += dx; cy += sy; }
	ld	a, -19 (ix)
	sub	a, -7 (ix)
	ld	a, -18 (ix)
	sbc	a, -6 (ix)
	jp	po, 00532$
	xor	a, #0x80
00532$:
	jp	m, 00169$
	ld	e, -19 (ix)
	ld	d, -18 (ix)
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	a, -12 (ix)
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, bc
	ld	-9 (ix), l
	ld	-8 (ix), h
	jp	00169$
00172$:
;src/game.c:544: for (i = 0; i <= g_shot_idx; i++) {
	inc	-3 (ix)
	ld	a, (_g_shot_idx+0)
	sub	a, -3 (ix)
	jp	nc, 00171$
;src/game.c:563: recalc_percentages();
	call	_recalc_percentages
;src/game.c:564: if (min_y <= max_y) {
	ld	a, -22 (ix)
	sub	a, -23 (ix)
	jr	c, 00157$
;src/game.c:565: render_field_rows(min_y, max_y);
	ld	l, -22 (ix)
	ld	a, -23 (ix)
	call	_render_field_rows
	jr	00173$
00157$:
;src/game.c:567: restore_field_snapshot();
	call	_restore_field_snapshot
00173$:
;src/game.c:569: }
	ld	sp, ix
	pop	ix
	ret
;src/game.c:572: static uint8_t simulate_shot(uint8_t ox, uint8_t oy, uint8_t dir, uint8_t charge,
;	---------------------------------
; Function simulate_shot
; ---------------------------------
_simulate_shot:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-25
	add	iy, sp
	ld	sp, iy
	ld	-6 (ix), a
	ld	-7 (ix), l
;src/game.c:574: int16_t fx = (int16_t)ox << 8;
	ld	a, -6 (ix)
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	-5 (ix), #0x00
;src/game.c:575: int16_t fy = (int16_t)oy << 8;
	ld	a, -7 (ix)
	ld	-9 (ix), a
	ld	-8 (ix), #0x00
	ld	a, -9 (ix)
	ld	-2 (ix), a
	ld	-3 (ix), #0x00
;src/game.c:576: int16_t vx = ((int16_t)COS_LUT[dir] * CHARGE_FAC[charge]) >> 5;
	ld	de, #_COS_LUT
	ld	l, 4 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-9 (ix), l
	ld	-8 (ix), h
	ld	a, (hl)
	ld	-1 (ix), a
	ld	-11 (ix), a
	rlca
	sbc	a, a
	ld	-10 (ix), a
	ld	a, 5 (ix)
	ld	-9 (ix), a
	ld	-8 (ix), #0x00
	ld	a, -9 (ix)
	ld	-13 (ix), a
	ld	-12 (ix), #0x00
	sla	-13 (ix)
	rl	-12 (ix)
	ld	a, #<(_CHARGE_FAC)
	add	a, -13 (ix)
	ld	-9 (ix), a
	ld	a, #>(_CHARGE_FAC)
	adc	a, -12 (ix)
	ld	-8 (ix), a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, (hl)
	ld	-9 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-8 (ix), a
	ld	e, -9 (ix)
	ld	d, -8 (ix)
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	call	__mulint
	pop	hl
	push	de
	ld	b, #0x05
00329$:
	sra	-24 (ix)
	rr	-25 (ix)
	djnz	00329$
;src/game.c:577: int16_t vy = ((int16_t)SIN_LUT[dir] * CHARGE_FAC[charge]) >> 5;
	ld	bc, #_SIN_LUT+0
	ld	l, 4 (ix)
	ld	h, #0x00
	add	hl, bc
	ld	a, (hl)
	ld	l, a
	rlca
	sbc	a, a
	ld	e, -9 (ix)
	ld	d, -8 (ix)
	ld	h, a
	call	__mulint
	ld	-23 (ix), e
	ld	-22 (ix), d
	ld	b, #0x05
00330$:
	sra	-22 (ix)
	rr	-23 (ix)
	djnz	00330$
;src/game.c:578: int16_t wx = (int16_t)WIND_DX[g_wind_dir] * (int16_t)g_wind_str * 4;
	ld	bc, #_WIND_DX+0
	ld	a, (_g_wind_dir)
	ld	l, a
	ld	h, #0x00
	add	hl, bc
	ld	a, (hl)
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
	ld	a, (_g_wind_str+0)
	ld	e, a
	ld	d, #0x00
	push	de
	call	__mulint
	ex	de, hl
	pop	de
	add	hl, hl
	add	hl, hl
	ld	-11 (ix), l
	ld	-10 (ix), h
;src/game.c:579: int16_t wy = (int16_t)WIND_DY[g_wind_dir] * (int16_t)g_wind_str * 4;
	ld	bc, #_WIND_DY+0
	ld	a, (_g_wind_dir)
	ld	l, a
	ld	h, #0x00
	add	hl, bc
	ld	a, (hl)
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
	call	__mulint
	ex	de, hl
	add	hl, hl
	add	hl, hl
	ld	-9 (ix), l
	ld	-8 (ix), h
;src/game.c:580: uint8_t own = own_cell(player);
	ld	a, 6 (ix)
	call	_own_cell
	ld	-21 (ix), a
;src/game.c:581: uint8_t enm = enemy_cell(player);
	ld	a, 6 (ix)
	call	_enemy_cell
	ld	-20 (ix), a
;src/game.c:584: uint8_t left_own = (g_shot_idx > 0) ? 1 : 0;
	ld	a, (_g_shot_idx+0)
	or	a, a
	ld	a, #0x01
	jr	nz, 00143$
	xor	a, a
00143$:
	ld	-19 (ix), a
;src/game.c:586: for (step = 0; step < 30; step++) {
	ld	a, -11 (ix)
	ld	-18 (ix), a
	ld	a, -10 (ix)
	ld	-17 (ix), a
	sra	-17 (ix)
	rr	-18 (ix)
	sra	-17 (ix)
	rr	-18 (ix)
	ld	a, -9 (ix)
	ld	-16 (ix), a
	ld	a, -8 (ix)
	ld	-15 (ix), a
	sra	-15 (ix)
	rr	-16 (ix)
	sra	-15 (ix)
	rr	-16 (ix)
	ld	-1 (ix), #0x00
00138$:
;src/game.c:587: fx += vx;
	pop	de
	push	de
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
;src/game.c:588: fy += vy;
	pop	hl
	pop	de
	push	de
	push	hl
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/game.c:590: vx = vx - (vx >> 4) + (wx >> 2);
	ld	c, -25 (ix)
	ld	e, -24 (ix)
	ld	b, #0x04
00331$:
	sra	e
	rr	c
	djnz	00331$
	ld	a, -25 (ix)
	sub	a, c
	ld	c, a
	ld	a, -24 (ix)
	sbc	a, e
	ld	b, a
	ld	l, -18 (ix)
	ld	h, -17 (ix)
	add	hl, bc
	ex	(sp), hl
;src/game.c:591: vy = vy - (vy >> 4) + (wy >> 2);
	ld	c, -23 (ix)
	ld	e, -22 (ix)
	ld	b, #0x04
00332$:
	sra	e
	rr	c
	djnz	00332$
	ld	a, -23 (ix)
	sub	a, c
	ld	c, a
	ld	a, -22 (ix)
	sbc	a, e
	ld	b, a
	ld	l, -16 (ix)
	ld	h, -15 (ix)
	add	hl, bc
	ld	-23 (ix), l
	ld	-22 (ix), h
;src/game.c:593: if (fx < 0 || fy < 0 || (fx >> 8) >= GRID_W || (fy >> 8) >= GRID_H) {
	ld	b, -4 (ix)
	bit	7, b
	jr	nz, 00101$
	ld	a, -3 (ix)
	ld	-9 (ix), a
	ld	a, -2 (ix)
	ld	-8 (ix), a
	bit	7, -8 (ix)
	jr	nz, 00101$
	ld	a, -4 (ix)
	ld	-9 (ix), a
	rlca
	sbc	a, a
	ld	-8 (ix), a
	ld	a, -9 (ix)
	sub	a, #0x60
	ld	a, -8 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00101$
	ld	a, -2 (ix)
	ld	-9 (ix), a
	rlca
	sbc	a, a
	ld	-8 (ix), a
	ld	a, -9 (ix)
	sub	a, #0x60
	ld	a, -8 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00102$
00101$:
;src/game.c:594: return SHOT_LOST_OOB;
	ld	a, #0x02
	jp	00140$
00102$:
;src/game.c:596: gx = (uint8_t)(fx >> 8);
	ld	a, -4 (ix)
	ld	-14 (ix), a
;src/game.c:597: gy = (uint8_t)(fy >> 8);
	ld	a, -2 (ix)
;src/game.c:600: uint8_t c = get_cell(gx, gy);
	ld	-13 (ix), a
	ld	l, a
	ld	a, -14 (ix)
	call	_get_cell
;src/game.c:601: if (c == CELL_OOB) return SHOT_LOST_OOB;
	ld	-8 (ix), a
	or	a, a
	jr	nz, 00107$
	ld	a, #0x02
	jp	00140$
00107$:
;src/game.c:602: if (c == enm) return SHOT_LOST_ENM;
	ld	a, -20 (ix)
	sub	a, -8 (ix)
	jr	nz, 00109$
	ld	a, #0x03
	jp	00140$
00109$:
;src/game.c:603: if (c != own) left_own = 1;
	ld	a, -21 (ix)
	sub	a, -8 (ix)
	ld	a, #0x01
	jr	z, 00336$
	xor	a, a
00336$:
	ld	-12 (ix), a
	bit	0, -12 (ix)
	jr	nz, 00111$
	ld	-19 (ix), #0x01
00111$:
;src/game.c:605: *out_x = gx;
	ld	a, 8 (ix)
	ld	-11 (ix), a
	ld	a, 9 (ix)
	ld	-10 (ix), a
;src/game.c:606: *out_y = gy;
	ld	a, 10 (ix)
	ld	-9 (ix), a
	ld	a, 11 (ix)
	ld	-8 (ix), a
;src/game.c:604: if (left_own && c == own) {
	ld	a, -19 (ix)
	or	a, a
	jr	z, 00113$
	ld	a, -12 (ix)
	or	a, a
	jr	z, 00113$
;src/game.c:605: *out_x = gx;
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, -14 (ix)
	ld	(hl), a
;src/game.c:606: *out_y = gy;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, -13 (ix)
	ld	(hl), a
;src/game.c:607: return SHOT_CAPTURED;
	ld	a, #0x01
	jp	00140$
00113$:
;src/game.c:611: if (!dry_run && (step & 1) == 0) {
	ld	a, 7 (ix)
	or	a, a
	jr	nz, 00139$
	bit	0, -1 (ix)
	jr	nz, 00139$
;src/game.c:612: vdp_pset(FIELD_OX + ((uint16_t)gx << 1), FIELD_OY + ((uint16_t)gy << 1), COL_GOLD);
	ld	l, -13 (ix)
	ld	h, #0x00
	add	hl, hl
	ld	bc, #0x000a
	add	hl, bc
	ex	de, hl
	ld	l, -14 (ix)
	ld	h, #0x00
	add	hl, hl
	ld	bc, #0x0004
	add	hl, bc
	ld	a, #0x0c
	push	af
	inc	sp
	call	_vdp_pset
;src/game.c:613: vdp_wait_vsync();
	call	_vdp_wait_vsync
00139$:
;src/game.c:586: for (step = 0; step < 30; step++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x1e
	jp	c, 00138$
;src/game.c:617: *out_x = gx;
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, -14 (ix)
	ld	(hl), a
;src/game.c:618: *out_y = gy;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, -13 (ix)
	ld	(hl), a
;src/game.c:621: uint8_t land_c = get_cell(gx, gy);
	ld	l, -13 (ix)
	ld	a, -14 (ix)
	call	_get_cell
;src/game.c:622: if (land_c == CELL_WATER) return SHOT_LOST_WTR;
	ld	c, a
	sub	a, #0x02
	jr	nz, 00120$
	ld	a, #0x04
	jp	00140$
00120$:
;src/game.c:623: if (land_c == CELL_MOUNTAIN) return SHOT_LOST_MTN;
	ld	a, c
	sub	a, #0x03
	jr	nz, 00122$
	ld	a, #0x05
	jp	00140$
00122$:
;src/game.c:624: if (land_c == enm) return SHOT_LOST_ENM;
	ld	a, -20 (ix)
	sub	a, c
	jr	nz, 00124$
	ld	a, #0x03
	jr	00140$
00124$:
;src/game.c:625: if (land_c == CELL_OOB) return SHOT_LOST_OOB;
	ld	a, c
	or	a, a
	jr	nz, 00126$
	ld	a, #0x02
	jr	00140$
00126$:
;src/game.c:627: if (g_shot_idx >= 2) {
	ld	a, (_g_shot_idx+0)
	sub	a, #0x02
	ld	a, #0x00
	rla
	ld	-2 (ix), a
	bit	0, -2 (ix)
	jr	nz, 00130$
;src/game.c:628: if (segs_cross(g_pt_x[0], g_pt_y[0], g_pt_x[1], g_pt_y[1], ox, oy, gx, gy)) {
	ld	a, (#_g_pt_y + 1)
	ld	-1 (ix), a
	ld	de, #_g_pt_x+0
	ld	a, (#_g_pt_x + 1)
	ld	hl, #_g_pt_y
	ld	l, (hl)
	push	af
	ld	a, (de)
	ld	e, a
	pop	af
	push	bc
	ld	h, -13 (ix)
	push	hl
	inc	sp
	ld	h, -14 (ix)
	push	hl
	inc	sp
	ld	h, -7 (ix)
	push	hl
	inc	sp
	ld	h, -6 (ix)
	push	hl
	inc	sp
	ld	h, -1 (ix)
	push	hl
	inc	sp
	push	af
	inc	sp
	ld	a, e
	call	_segs_cross
	pop	bc
	or	a, a
	jr	z, 00130$
;src/game.c:629: return SHOT_CROSSED;
	ld	a, #0x06
	jr	00140$
00130$:
;src/game.c:633: if (land_c == own && left_own) return SHOT_CAPTURED;
	ld	a, -21 (ix)
	sub	a, c
	jr	nz, 00132$
	ld	a, -19 (ix)
	or	a, a
	jr	z, 00132$
	ld	a, #0x01
	jr	00140$
00132$:
;src/game.c:634: if (!left_own) return SHOT_MAXSHOTS;
	ld	a, -19 (ix)
	or	a, a
	jr	nz, 00135$
	ld	a, #0x07
	jr	00140$
00135$:
;src/game.c:635: if (g_shot_idx >= 2) return SHOT_MAXSHOTS;
	bit	0, -2 (ix)
;src/game.c:636: return SHOT_CONTINUE;
	ld	a, #0x07
	jr	z, 00140$
	xor	a, a
00140$:
;src/game.c:638: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	bc
	pop	bc
	pop	bc
	pop	bc
	jp	(hl)
;src/game.c:640: static void start_next_turn(void) {
;	---------------------------------
; Function start_next_turn
; ---------------------------------
_start_next_turn:
;src/game.c:641: g_turn_player ^= 1;
	ld	a, (_g_turn_player+0)
	xor	a, #0x01
;src/game.c:642: if (g_turn_player == 0) g_turn_num++;
	ld	(_g_turn_player+0), a
	or	a, a
	jr	nz, 00102$
	ld	hl, #_g_turn_num
	inc	(hl)
00102$:
;src/game.c:643: g_wind_dir = rng_next() & 7;
	call	_rng_next
	and	a, #0x07
	ld	(#_g_wind_dir), a
;src/game.c:644: g_wind_str = rng_next() & 3;
	call	_rng_next
	and	a, #0x03
	ld	(#_g_wind_str), a
;src/game.c:645: g_shot_idx = 0;
	xor	a, a
	ld	(#_g_shot_idx), a
;src/game.c:646: find_start_perimeter(g_turn_player);
	ld	a, (_g_turn_player)
	call	_find_start_perimeter
;src/game.c:647: g_pt_x[0] = g_mach_x;
	ld	hl, #_g_pt_x
	ld	a, (_g_mach_x)
	ld	(hl), a
;src/game.c:648: g_pt_y[0] = g_mach_y;
	ld	hl, #_g_pt_y
	ld	a, (_g_mach_y)
	ld	(hl), a
;src/game.c:649: g_aim_dir = (g_turn_player == 0) ? 56 : 24;
	ld	a, (_g_turn_player+0)
	or	a, a
	ld	a, #0x38
	jr	z, 00114$
	ld	a, #0x18
00114$:
	ld	(#_g_aim_dir), a
;src/game.c:650: g_charge = 1;
	ld	hl, #_g_charge
	ld	(hl), #0x01
;src/game.c:652: draw_hud();
	call	_draw_hud
;src/game.c:653: if (g_p1_pct >= 50 || g_p2_pct >= 50 || g_turn_num > 30) {
	ld	a, (_g_p1_pct+0)
	sub	a, #0x32
	jr	nc, 00103$
	ld	a, (_g_p2_pct+0)
	sub	a, #0x32
	jr	nc, 00103$
	ld	a, #0x1e
	ld	hl, #_g_turn_num
	sub	a, (hl)
	jr	nc, 00104$
00103$:
;src/game.c:654: g_state = ST_GAMEOVER;
	ld	hl, #_g_state
	ld	(hl), #0x04
;src/game.c:655: set_status((g_p1_pct >= g_p2_pct) ? "1P WINS! PRESS SPACE" : "CPU/2P WINS! SPACE");
	ld	a, (_g_p1_pct+0)
	ld	hl, #_g_p2_pct
	sub	a, (hl)
	jr	c, 00115$
	ld	hl, #___str_15+0
	jp	_set_status
00115$:
;src/game.c:656: return;
	ld	hl, #___str_16+0
	jp	_set_status
00104$:
;src/game.c:659: if (g_vs_cpu && g_turn_player == 1) {
	ld	a, (_g_vs_cpu+0)
	or	a, a
	jr	z, 00108$
	ld	a, (_g_turn_player)
	dec	a
	jr	nz, 00108$
;src/game.c:660: g_state = ST_CPU_THINK;
	ld	hl, #_g_state
	ld	(hl), #0x03
;src/game.c:661: set_status("CPU THINKING...");
	ld	hl, #___str_17
	jp	_set_status
00108$:
;src/game.c:663: g_state = ST_PLACE;
	ld	hl, #_g_state
	ld	(hl), #0x01
;src/game.c:664: draw_machine_and_chain(0);
	xor	a, a
	call	_draw_machine_and_chain
;src/game.c:665: set_status("MOVE MACHINE  SPACE:SET");
	ld	hl, #___str_18
;src/game.c:667: }
	jp	_set_status
___str_15:
	.ascii "1P WINS! PRESS SPACE"
	.db 0x00
___str_16:
	.ascii "CPU/2P WINS! SPACE"
	.db 0x00
___str_17:
	.ascii "CPU THINKING..."
	.db 0x00
___str_18:
	.ascii "MOVE MACHINE  SPACE:SET"
	.db 0x00
;src/game.c:669: static void run_cpu_turn(void) {
;	---------------------------------
; Function run_cpu_turn
; ---------------------------------
_run_cpu_turn:
	call	___sdcc_enter_ix
	ld	hl, #-7
	add	hl, sp
	ld	sp, hl
;src/game.c:670: uint8_t best_dir = 24, best_chg = 1, found = 0;
	ld	-5 (ix), #0x18
	ld	-4 (ix), #0x01
;src/game.c:672: uint8_t base_d = rng_next() & 7;
	call	_rng_next
	and	a, #0x07
	ld	-3 (ix), a
;src/game.c:674: g_pt_x[0] = g_mach_x;
	ld	hl, #_g_pt_x
	ld	a, (_g_mach_x)
	ld	(hl), a
;src/game.c:675: g_pt_y[0] = g_mach_y;
	ld	hl, #_g_pt_y
	ld	a, (_g_mach_y)
	ld	(hl), a
;src/game.c:677: for (g_shot_idx = 0; g_shot_idx < 3; g_shot_idx++) {
	xor	a, a
	ld	(#_g_shot_idx), a
00120$:
;src/game.c:678: found = 0;
;src/game.c:679: for (d = 0; d < 64; d += 8) {
	ld	c, #0x00
	ld	e, c
00118$:
;src/game.c:680: uint8_t td = (d + base_d) & 63;
	ld	a, -3 (ix)
	add	a, e
	and	a, #0x3f
	ld	b, a
;src/game.c:681: for (c = 0; c < 3; c++) {
	ld	-2 (ix), #0x00
	ld	-1 (ix), #0x00
00116$:
;src/game.c:682: res = simulate_shot(g_pt_x[g_shot_idx], g_pt_y[g_shot_idx], td, c, 1, 1, &ox, &oy);
	ld	a, #<(_g_pt_y)
	ld	hl, #_g_shot_idx
	add	a, (hl)
	ld	d, a
	ld	a, #>(_g_pt_y)
	adc	a, #0x00
	ld	h, a
	ld	l, d
	ld	d, (hl)
	ld	a, #<(_g_pt_x)
	ld	hl, #_g_shot_idx
	add	a, (hl)
	ld	h, a
	ld	a, #>(_g_pt_x)
	adc	a, #0x00
	ld	l, a
	ld	a, h
	ld	h, l
	ld	l, a
	ld	a, (hl)
	push	bc
	push	de
	ld	hl, #5
	add	hl, sp
	push	hl
	dec	hl
	push	hl
	ld	h, #0x01
	push	hl
	inc	sp
	ld	h, #0x01
	push	hl
	inc	sp
	ld	h, -1 (ix)
	ld	l, b
	push	hl
	ld	l, d
	call	_simulate_shot
	pop	de
	pop	bc
;src/game.c:683: if (res == SHOT_CAPTURED) {
	cp	a, #0x01
	jr	nz, 00102$
;src/game.c:684: best_dir = td; best_chg = c; found = 2;
	ld	-5 (ix), b
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	c, #0x02
;src/game.c:685: break;
	jr	00106$
00102$:
;src/game.c:687: if (res == SHOT_CONTINUE && found == 0) {
	or	a, a
	jr	nz, 00117$
	or	a, c
	jr	nz, 00117$
;src/game.c:688: best_dir = td; best_chg = c; found = 1;
	ld	-5 (ix), b
	ld	a, -1 (ix)
	ld	-4 (ix), a
	ld	c, #0x01
00117$:
;src/game.c:681: for (c = 0; c < 3; c++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	ld	-2 (ix), a
	sub	a, #0x03
	jr	c, 00116$
00106$:
;src/game.c:691: if (found == 2) break;
	ld	a, c
	sub	a, #0x02
	jr	z, 00109$
;src/game.c:679: for (d = 0; d < 64; d += 8) {
	ld	a, e
	add	a, #0x08
	ld	e, a
	sub	a, #0x40
	jp	c, 00118$
00109$:
;src/game.c:693: g_aim_dir = best_dir;
	ld	a, -5 (ix)
	ld	(#_g_aim_dir), a
;src/game.c:694: g_charge = best_chg;
	ld	a, -4 (ix)
	ld	(#_g_charge), a
;src/game.c:695: draw_hud_charge();
	call	_draw_hud_charge
;src/game.c:696: res = simulate_shot(g_pt_x[g_shot_idx], g_pt_y[g_shot_idx], g_aim_dir, g_charge, 1, 0, &ox, &oy);
	ld	hl, #_g_pt_y
	ld	a, (_g_shot_idx)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	c, (hl)
	ld	hl, #_g_pt_x
	ld	a, (_g_shot_idx)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	e, (hl)
	ld	hl, #1
	add	hl, sp
	push	hl
	dec	hl
	push	hl
	ld	hl, #0x01
	push	hl
	ld	a, (_g_charge)
	ld	h, a
	ld	a, (_g_aim_dir)
	ld	l, a
	push	hl
	ld	l, c
	ld	a, e
	call	_simulate_shot
	ld	-1 (ix), a
;src/game.c:697: g_pt_x[g_shot_idx + 1] = ox;
	ld	a, (_g_shot_idx)
	inc	a
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	hl, #_g_pt_x
	add	hl, bc
	ld	a, -7 (ix)
	ld	(hl), a
;src/game.c:698: g_pt_y[g_shot_idx + 1] = oy;
	ld	a, (_g_shot_idx)
	inc	a
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	hl, #_g_pt_y
	add	hl, bc
	ld	a, -6 (ix)
	ld	(hl), a
;src/game.c:699: if (res == SHOT_CAPTURED) {
	ld	a, -1 (ix)
	dec	a
	jr	nz, 00113$
;src/game.c:700: capture_territory(1);
	ld	a, #0x01
	call	_capture_territory
;src/game.c:701: set_status("CPU CAPTURED TERRITORY!");
	ld	hl, #___str_19
	call	_set_status
;src/game.c:702: break;
	jr	00115$
00113$:
;src/game.c:703: } else if (res != SHOT_CONTINUE) {
	ld	a, -1 (ix)
	or	a, a
	jr	z, 00121$
;src/game.c:704: set_status("CPU SHOT FAILED!");
	ld	hl, #___str_20
	call	_set_status
;src/game.c:705: break;
	jr	00115$
00121$:
;src/game.c:677: for (g_shot_idx = 0; g_shot_idx < 3; g_shot_idx++) {
	ld	hl, #_g_shot_idx
	inc	(hl)
	ld	a, (_g_shot_idx+0)
	sub	a, #0x03
	jp	c, 00120$
00115$:
;src/game.c:708: start_next_turn();
	call	_start_next_turn
;src/game.c:709: }
	ld	sp, ix
	pop	ix
	ret
___str_19:
	.ascii "CPU CAPTURED TERRITORY!"
	.db 0x00
___str_20:
	.ascii "CPU SHOT FAILED!"
	.db 0x00
;src/game.c:711: static void draw_title_screen(void) {
;	---------------------------------
; Function draw_title_screen
; ---------------------------------
_draw_title_screen:
;src/game.c:712: vdp_hmmv(0, 0, 256, 212, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x00d4
	push	hl
	ld	hl, #0x0100
	push	hl
	ld	de, #0x0000
	ld	h, l
	call	_vdp_hmmv
;src/game.c:713: vdp_rect_box(12, 12, 232, 188, COL_WHITE);
	ld	a, #0x06
	push	af
	inc	sp
	ld	hl, #0x00bc
	push	hl
	ld	l, #0xe8
	push	hl
	ld	de, #0x000c
	ld	l, #0x0c
	call	_vdp_rect_box
;src/game.c:714: vdp_rect_box(14, 14, 228, 184, COL_LTGRAY);
	ld	a, #0x04
	push	af
	inc	sp
	ld	hl, #0x00b8
	push	hl
	ld	l, #0xe4
	push	hl
	ld	de, #0x000e
	ld	l, #0x0e
	call	_vdp_rect_box
;src/game.c:716: vdp_draw_text(52, 42, "ANCHORZ FIELD", COL_AMBER, COL_INK);
	ld	hl, #0x10b
	push	hl
	ld	hl, #___str_21
	push	hl
	ld	de, #0x002a
	ld	hl, #0x0034
	call	_vdp_draw_text
;src/game.c:717: vdp_draw_text(64, 56, "MSX2 EDITION", COL_WHITE, COL_INK);
	ld	hl, #0x106
	push	hl
	ld	hl, #___str_22
	push	hl
	ld	de, #0x0038
	ld	hl, #0x0040
	call	_vdp_draw_text
;src/game.c:718: vdp_draw_text(44, 78, "MONOTONE + ACCENT POC", COL_LTGRAY, COL_INK);
	ld	hl, #0x104
	push	hl
	ld	hl, #___str_23
	push	hl
	ld	de, #0x004e
	ld	hl, #0x002c
	call	_vdp_draw_text
;src/game.c:720: vdp_draw_text(74, 114, g_vs_cpu ? "> 1P VS CPU" : "  1P VS CPU", g_vs_cpu ? COL_GOLD : COL_PAPER, COL_INK);
	ld	a, (_g_vs_cpu+0)
	or	a, a
	jr	z, 00103$
	ld	d, #0x0c
	jr	00104$
00103$:
	ld	d, #0x05
00104$:
	ld	a, (_g_vs_cpu+0)
	or	a, a
	jr	z, 00105$
	ld	bc, #___str_24+0
	jr	00106$
00105$:
	ld	bc, #___str_25+0
00106$:
	ld	a, #0x01
	push	af
	inc	sp
	push	de
	inc	sp
	push	bc
	ld	de, #0x0072
	ld	hl, #0x004a
	call	_vdp_draw_text
;src/game.c:721: vdp_draw_text(74, 130, g_vs_cpu ? "  1P VS 2P" : "> 1P VS 2P", g_vs_cpu ? COL_PAPER : COL_GOLD, COL_INK);
	ld	a, (_g_vs_cpu+0)
	or	a, a
	jr	z, 00107$
	ld	b, #0x05
	jr	00108$
00107$:
	ld	b, #0x0c
00108$:
	ld	a, (_g_vs_cpu+0)
	or	a, a
	jr	z, 00109$
	ld	de, #___str_26+0
	jr	00110$
00109$:
	ld	de, #___str_27+0
00110$:
	ld	a, #0x01
	push	af
	inc	sp
	push	bc
	inc	sp
	push	de
	ld	de, #0x0082
	ld	hl, #0x004a
	call	_vdp_draw_text
;src/game.c:723: vdp_draw_text(48, 166, "PRESS SPACE TO START", COL_P1, COL_INK);
	ld	hl, #0x107
	push	hl
	ld	hl, #___str_28
	push	hl
	ld	de, #0x00a6
	ld	hl, #0x0030
	call	_vdp_draw_text
;src/game.c:724: }
	ret
___str_21:
	.ascii "ANCHORZ FIELD"
	.db 0x00
___str_22:
	.ascii "MSX2 EDITION"
	.db 0x00
___str_23:
	.ascii "MONOTONE + ACCENT POC"
	.db 0x00
___str_24:
	.ascii "> 1P VS CPU"
	.db 0x00
___str_25:
	.ascii "  1P VS CPU"
	.db 0x00
___str_26:
	.ascii "  1P VS 2P"
	.db 0x00
___str_27:
	.ascii "> 1P VS 2P"
	.db 0x00
___str_28:
	.ascii "PRESS SPACE TO START"
	.db 0x00
;src/game.c:726: void game_init(uint8_t vs_cpu) {
;	---------------------------------
; Function game_init
; ---------------------------------
_game_init::
	ld	c, a
;src/game.c:727: init_row_tables();
	push	bc
	call	_init_row_tables
	pop	bc
;src/game.c:728: g_vs_cpu = vs_cpu;
	ld	hl, #_g_vs_cpu
	ld	(hl), c
;src/game.c:729: memcpy(g_map, STAGE1_MAP, sizeof(g_map));
	ld	de, #_g_map
	ld	hl, #_STAGE1_MAP
	ld	bc, #0x1200
	ldir
;src/game.c:730: g_turn_player = 1;
	ld	hl, #_g_turn_player
	ld	(hl), #0x01
;src/game.c:731: g_turn_num = 0;
	xor	a, a
	ld	(#_g_turn_num), a
;src/game.c:733: vdp_hmmv(0, 0, 256, 212, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x00d4
	push	hl
	ld	hl, #0x0100
	push	hl
	ld	de, #0x0000
	ld	h, l
	call	_vdp_hmmv
;src/game.c:734: vdp_rect_box(2, 8, 196, 196, COL_WHITE);
	ld	a, #0x06
	push	af
	inc	sp
	ld	hl, #0x00c4
	push	hl
	push	hl
	ld	de, #0x0008
	ld	l, #0x02
	call	_vdp_rect_box
;src/game.c:735: vdp_rect_box(3, 9, 194, 194, COL_INK);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #0x00c2
	push	hl
	push	hl
	ld	de, #0x0009
	ld	l, #0x03
	call	_vdp_rect_box
;src/game.c:737: recalc_percentages();
	call	_recalc_percentages
;src/game.c:738: render_full_field();
	call	_render_full_field
;src/game.c:739: start_next_turn();
;src/game.c:740: }
	jp	_start_next_turn
;src/game.c:742: void game_loop(void) {
;	---------------------------------
; Function game_loop
; ---------------------------------
_game_loop::
	call	___sdcc_enter_ix
	ld	hl, #-9
	add	hl, sp
	ld	sp, hl
;src/game.c:743: uint8_t prev_a = 0, prev_stick = 0;
	ld	bc, #0x0
;src/game.c:745: g_vs_cpu = 1;
	ld	hl, #_g_vs_cpu
	ld	(hl), #0x01
;src/game.c:746: g_state = ST_TITLE;
	xor	a, a
	ld	(#_g_state), a
;src/game.c:747: draw_title_screen();
	push	bc
	call	_draw_title_screen
	pop	bc
00185$:
;src/game.c:750: uint8_t st = input_stick();
	push	bc
	call	_input_stick
	ld	-7 (ix), a
;src/game.c:751: uint8_t ta = input_trig_a();
	call	_input_trig_a
	pop	bc
	ld	-6 (ix), a
;src/game.c:752: uint8_t a_edge = (ta && !prev_a);
	or	a, a
	jr	z, 00189$
	ld	a, c
	or	a, a
	jr	z, 00190$
00189$:
	xor	a, a
	jr	00191$
00190$:
	ld	a, #0x01
00191$:
	ld	-5 (ix), a
;src/game.c:754: vdp_wait_vsync();
	push	bc
	call	_vdp_wait_vsync
	pop	bc
;src/game.c:757: if ((st == 1 || st == 5) && st != prev_stick) {
	ld	a, -7 (ix)
	dec	a
	ld	a, #0x01
	jr	z, 00505$
	xor	a, a
00505$:
	ld	-4 (ix), a
	ld	a, -7 (ix)
	sub	a, #0x05
	ld	a, #0x01
	jr	z, 00507$
	xor	a, a
00507$:
	ld	c, a
	ld	a, -7 (ix)
	sub	a, b
	ld	a, #0x01
	jr	z, 00509$
	xor	a, a
00509$:
	ld	e, a
;src/game.c:756: if (g_state == ST_TITLE) {
	ld	a, (_g_state+0)
	or	a, a
	jr	nz, 00182$
;src/game.c:757: if ((st == 1 || st == 5) && st != prev_stick) {
	ld	a, -4 (ix)
	or	a, a
	jr	nz, 00104$
	or	a, c
	jr	z, 00102$
00104$:
	bit	0, e
	jr	nz, 00102$
;src/game.c:758: g_vs_cpu ^= 1;
	ld	a, (_g_vs_cpu+0)
	xor	a, #0x01
	ld	(_g_vs_cpu+0), a
;src/game.c:759: draw_title_screen();
	call	_draw_title_screen
00102$:
;src/game.c:761: if (a_edge) {
	ld	a, -5 (ix)
	or	a, a
	jp	z, 00183$
;src/game.c:762: game_init(g_vs_cpu);
	ld	a, (_g_vs_cpu)
	call	_game_init
	jp	00183$
00182$:
;src/game.c:769: else if (st == 7) nx -= 2;
	ld	a, -7 (ix)
	sub	a, #0x07
	ld	a, #0x01
	jr	z, 00511$
	xor	a, a
00511$:
	ld	d, a
;src/game.c:770: else if (st == 3) nx += 2;
	ld	a, -7 (ix)
	sub	a, #0x03
	ld	a, #0x01
	jr	z, 00513$
	xor	a, a
00513$:
	ld	-3 (ix), a
;src/game.c:764: } else if (g_state == ST_PLACE) {
	ld	a, (_g_state)
	dec	a
	jp	nz, 00179$
;src/game.c:765: int8_t nx = (int8_t)g_mach_x, ny = (int8_t)g_mach_y;
	ld	a, (_g_mach_x+0)
	ld	-1 (ix), a
	ld	a, (_g_mach_y)
	ld	e, a
;src/game.c:766: uint8_t own = own_cell(g_turn_player);
	push	bc
	push	de
	ld	a, (_g_turn_player)
	call	_own_cell
	ld	-2 (ix), a
	pop	de
	pop	bc
;src/game.c:767: if (st == 1) ny -= 2;
	ld	a, -4 (ix)
	or	a, a
	jr	z, 00116$
	dec	e
	dec	e
	jr	00117$
00116$:
;src/game.c:768: else if (st == 5) ny += 2;
	ld	a, c
	or	a, a
	jr	z, 00113$
	inc	e
	inc	e
	jr	00117$
00113$:
;src/game.c:769: else if (st == 7) nx -= 2;
	ld	a, d
	or	a, a
	jr	z, 00110$
	dec	-1 (ix)
	dec	-1 (ix)
	jr	00117$
00110$:
;src/game.c:770: else if (st == 3) nx += 2;
	ld	a, -3 (ix)
	or	a, a
	jr	z, 00117$
	inc	-1 (ix)
	inc	-1 (ix)
00117$:
;src/game.c:771: if (st != 0 && nx >= 2 && nx < GRID_W - 2 && ny >= 2 && ny < GRID_H - 2) {
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00121$
	ld	a, -1 (ix)
	xor	a, #0x80
	sub	a, #0x82
	jr	c, 00121$
	ld	a, -1 (ix)
	xor	a, #0x80
	sub	a, #0xde
	jr	nc, 00121$
	ld	a, e
	xor	a, #0x80
	sub	a, #0x82
	jr	c, 00121$
	ld	a, e
	xor	a, #0x80
	sub	a, #0xde
	jr	nc, 00121$
;src/game.c:772: if (get_cell((uint8_t)nx, (uint8_t)ny) == own) {
	ld	d, -1 (ix)
	push	de
	ld	l, e
	ld	a, d
	call	_get_cell
	pop	de
	sub	a, -2 (ix)
	jr	nz, 00121$
;src/game.c:773: g_mach_x = (uint8_t)nx;
	ld	hl, #_g_mach_x
	ld	(hl), d
;src/game.c:774: g_mach_y = (uint8_t)ny;
	ld	hl, #_g_mach_y
	ld	(hl), e
;src/game.c:775: g_pt_x[0] = g_mach_x;
	ld	hl, #_g_pt_x
	ld	a, (_g_mach_x)
	ld	(hl), a
;src/game.c:776: g_pt_y[0] = g_mach_y;
	ld	hl, #_g_pt_y
	ld	a, (_g_mach_y)
	ld	(hl), a
;src/game.c:777: draw_machine_and_chain(0);
	xor	a, a
	call	_draw_machine_and_chain
00121$:
;src/game.c:780: if (a_edge) {
	ld	a, -5 (ix)
	or	a, a
	jp	z, 00183$
;src/game.c:781: g_state = ST_AIM;
	ld	hl, #_g_state
	ld	(hl), #0x02
;src/game.c:782: draw_machine_and_chain(1);
	ld	a, #0x01
	call	_draw_machine_and_chain
;src/game.c:783: set_status("L/R:AIM  U/D:PWR  SPACE:FIRE");
	ld	hl, #___str_29
	call	_set_status
	jp	00183$
00179$:
;src/game.c:785: } else if (g_state == ST_AIM) {
	ld	a, (_g_state)
;src/game.c:786: uint8_t dirty = 0;
	sub	a, #0x02
	jp	nz, 00176$
	ld	b, a
;src/game.c:787: if (st == 7) { g_aim_dir = (g_aim_dir - 1) & 63; dirty = 1; }
	ld	a, (_g_aim_dir)
	ld	l, a
	ld	a, d
	or	a, a
	jr	z, 00141$
	ld	a, l
	dec	a
	and	a, #0x3f
	ld	(#_g_aim_dir), a
	ld	b, #0x01
	jr	00142$
00141$:
;src/game.c:788: else if (st == 3) { g_aim_dir = (g_aim_dir + 1) & 63; dirty = 1; }
	ld	a, -3 (ix)
	or	a, a
	jr	z, 00138$
	ld	a, l
	inc	a
	and	a, #0x3f
	ld	(#_g_aim_dir), a
	ld	b, #0x01
	jr	00142$
00138$:
;src/game.c:789: else if (st == 1 && st != prev_stick && g_charge < 2) { g_charge++; dirty = 1; draw_hud_charge(); }
	ld	a, -4 (ix)
	or	a, a
	jr	z, 00133$
	bit	0, e
	jr	nz, 00133$
	ld	a, (_g_charge+0)
	sub	a, #0x02
	jr	nc, 00133$
	ld	hl, #_g_charge
	inc	(hl)
	ld	b, #0x01
	push	bc
	call	_draw_hud_charge
	pop	bc
	jr	00142$
00133$:
;src/game.c:790: else if (st == 5 && st != prev_stick && g_charge > 0) { g_charge--; dirty = 1; draw_hud_charge(); }
	ld	a, c
	or	a, a
	jr	z, 00142$
	bit	0, e
	jr	nz, 00142$
	ld	a, (_g_charge+0)
	or	a, a
	jr	z, 00142$
	ld	hl, #_g_charge
	dec	(hl)
	ld	b, #0x01
	push	bc
	call	_draw_hud_charge
	pop	bc
00142$:
;src/game.c:792: if (dirty) draw_machine_and_chain(1);
	ld	a, b
	or	a, a
	jr	z, 00144$
	ld	a, #0x01
	call	_draw_machine_and_chain
00144$:
;src/game.c:794: if (a_edge) {
	ld	a, -5 (ix)
	or	a, a
	jp	z, 00183$
;src/game.c:797: g_aim_dir, g_charge, g_turn_player, 0, &ox, &oy);
;src/game.c:796: res = simulate_shot(g_pt_x[g_shot_idx], g_pt_y[g_shot_idx],
	ld	hl, #_g_pt_y
	ld	a, (_g_shot_idx)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	c, (hl)
	ld	hl, #_g_pt_x
	ld	a, (_g_shot_idx)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	e, (hl)
	ld	hl, #1
	add	hl, sp
	push	hl
	dec	hl
	push	hl
	xor	a, a
	push	af
	inc	sp
	ld	a, (_g_turn_player)
	ld	h, a
	ld	a, (_g_charge)
	ld	l, a
	push	hl
	ld	a, (_g_aim_dir)
	push	af
	inc	sp
	ld	l, c
	ld	a, e
	call	_simulate_shot
	ld	c, a
;src/game.c:798: g_pt_x[g_shot_idx + 1] = ox;
	ld	a, (_g_shot_idx)
	inc	a
	ld	e, a
	rlca
	sbc	a, a
	ld	d, a
	ld	hl, #_g_pt_x
	add	hl, de
	ld	a, -9 (ix)
	ld	(hl), a
;src/game.c:799: g_pt_y[g_shot_idx + 1] = oy;
	ld	a, (_g_shot_idx)
	inc	a
	ld	e, a
	rlca
	sbc	a, a
	ld	d, a
	ld	hl, #_g_pt_y
	add	hl, de
	ld	a, -8 (ix)
	ld	(hl), a
;src/game.c:801: if (res == SHOT_CAPTURED) {
	ld	a, c
	dec	a
	jr	nz, 00164$
;src/game.c:802: capture_territory(g_turn_player);
	ld	a, (_g_turn_player)
	call	_capture_territory
;src/game.c:803: set_status("TERRITORY CAPTURED!");
	ld	hl, #___str_30
	call	_set_status
;src/game.c:804: start_next_turn();
	call	_start_next_turn
	jp	00183$
00164$:
;src/game.c:805: } else if (res == SHOT_CONTINUE) {
	ld	a, c
	or	a, a
	jr	nz, 00161$
;src/game.c:806: g_shot_idx++;
	ld	hl, #_g_shot_idx
	inc	(hl)
;src/game.c:807: vdp_draw_char(230, 148, (char)('1' + g_shot_idx), COL_AMBER, COL_PAPER);
	ld	a, (_g_shot_idx)
	add	a, #0x31
	ld	h, #0x05
	push	hl
	inc	sp
	ld	h, #0x0b
	push	hl
	inc	sp
	push	af
	inc	sp
	ld	de, #0x0094
	ld	hl, #0x00e6
	call	_vdp_draw_char
;src/game.c:808: draw_machine_and_chain(1);
	ld	a, #0x01
	call	_draw_machine_and_chain
	jr	00183$
00161$:
;src/game.c:810: if (res == SHOT_LOST_WTR) set_status("SPLASH! ANCHOR LOST");
	ld	a, c
	sub	a, #0x04
	jr	nz, 00158$
	ld	hl, #___str_31
	call	_set_status
	jr	00159$
00158$:
;src/game.c:811: else if (res == SHOT_LOST_MTN) set_status("MOUNTAIN! ANCHOR LOST");
	ld	a, c
	sub	a, #0x05
	jr	nz, 00155$
	ld	hl, #___str_32
	call	_set_status
	jr	00159$
00155$:
;src/game.c:812: else if (res == SHOT_LOST_ENM) set_status("ENEMY LAND! LOST");
	ld	a, c
	sub	a, #0x03
	jr	nz, 00152$
	ld	hl, #___str_33
	call	_set_status
	jr	00159$
00152$:
;src/game.c:813: else if (res == SHOT_LOST_OOB) set_status("OUT OF BOUNDS! LOST");
	ld	a, c
	sub	a, #0x02
	jr	nz, 00149$
	ld	hl, #___str_34
	call	_set_status
	jr	00159$
00149$:
;src/game.c:814: else if (res == SHOT_CROSSED) set_status("LINE CROSSED! TURN END");
	ld	a, c
	sub	a, #0x06
	jr	nz, 00146$
	ld	hl, #___str_35
	call	_set_status
	jr	00159$
00146$:
;src/game.c:815: else set_status("3 SHOTS USED! TURN END");
	ld	hl, #___str_36
	call	_set_status
00159$:
;src/game.c:816: restore_field_snapshot();
	call	_restore_field_snapshot
;src/game.c:817: start_next_turn();
	call	_start_next_turn
	jr	00183$
00176$:
;src/game.c:820: } else if (g_state == ST_CPU_THINK) {
	ld	a, (_g_state)
	sub	a, #0x03
	jr	nz, 00173$
;src/game.c:821: run_cpu_turn();
	call	_run_cpu_turn
	jr	00183$
00173$:
;src/game.c:822: } else if (g_state == ST_GAMEOVER) {
	ld	a, (_g_state)
	sub	a, #0x04
	jr	nz, 00183$
;src/game.c:823: if (a_edge) {
	ld	a, -5 (ix)
	or	a, a
	jr	z, 00183$
;src/game.c:824: g_state = ST_TITLE;
	xor	a, a
	ld	(#_g_state), a
;src/game.c:825: draw_title_screen();
	call	_draw_title_screen
00183$:
;src/game.c:829: prev_a = ta;
	ld	c, -6 (ix)
;src/game.c:830: prev_stick = st;
	ld	b, -7 (ix)
;src/game.c:832: }
	jp	00185$
___str_29:
	.ascii "L/R:AIM  U/D:PWR  SPACE:FIRE"
	.db 0x00
___str_30:
	.ascii "TERRITORY CAPTURED!"
	.db 0x00
___str_31:
	.ascii "SPLASH! ANCHOR LOST"
	.db 0x00
___str_32:
	.ascii "MOUNTAIN! ANCHOR LOST"
	.db 0x00
___str_33:
	.ascii "ENEMY LAND! LOST"
	.db 0x00
___str_34:
	.ascii "OUT OF BOUNDS! LOST"
	.db 0x00
___str_35:
	.ascii "LINE CROSSED! TURN END"
	.db 0x00
___str_36:
	.ascii "3 SHOTS USED! TURN END"
	.db 0x00
	.area _CODE
	.area _INITIALIZER
__xinit__g_rng:
	.dw #0xace1
	.area _CABS (ABS)
