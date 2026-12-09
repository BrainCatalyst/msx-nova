;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module enemy
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _sound_play_se
	.globl _ui_update_status
	.globl _map_redraw_cell
	.globl _map_is_wall
	.globl _map_is_solid
	.globl _enemies_init
	.globl _bg_enemies_update
	.globl _enemies_update_ai
	.globl _enemies_render_sprites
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
_s_enemy_tick:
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
;src/enemy.c:13: void enemies_init(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function enemies_init
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_enemies_init::
;src/enemy.c:15: s_enemy_tick = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_enemy_tick), a
; common peephole 19 loaded (#_s_enemy_tick) from a directly instead of using hl.
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/enemy.c:16: }
;	genEndFunction
	ret
;	Total enemies_init function size at codegen: 1 bytes.
;src/enemy.c:18: static void update_helicopter(Enemy *e)
;	genLabel
;	genFunction
;	---------------------------------
; Function update_helicopter
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 14 bytes.
_update_helicopter:
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -14
	ld	iy, #-14
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:24: uint8_t wave = (s_enemy_tick >> 3) & 3;
;	genRightShift
	ld	a, (_s_enemy_tick+0)
	rrca
	rrca
	rrca
;	genAnd
; common peephole 40a combined redundant ANDs #0x1f and #0x03.
	and	a, #0x3
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:25: int8_t offset = (wave == 1) ? -2 : ((wave == 3) ? 2 : 0);
;	genCmpEq
	cp	a, #0x01
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00250$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00126$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00251$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0xfe
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00127$
;	genLabel
00126$:
;	genCmpEq
	cp	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00252$.
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00253$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00129$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00128$.
	xor	a, a
00129$:
;	genCast
;	(locations are the same)
;	genLabel
00127$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-14 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:27: if (e->crawl_face != 0) {
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -2 (ix)
	ld	b, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	hl, #7
	add	hl, bc
;	_moveFrom_tpair_()
	ld	c, (hl)
;src/enemy.c:29: int8_t dy = (int8_t)e->y - (int8_t)g_ctx.player.by;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:32: if (dx >= 2) e->dir = DIR_RIGHT;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0006
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-13 (ix), l
	ld	-12 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:36: int16_t abs_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px + ((e->dir == DIR_RIGHT) ? 1 : -1);
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0003
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-11 (ix), l
	ld	-10 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:46: e->py = offset;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0004
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-9 (ix), l
	ld	-8 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:27: if (e->crawl_face != 0) {
;	genIfx
	ld	a, c
	or	a, a
	jp	z, 00122$
;src/enemy.c:28: if ((s_enemy_tick & 0x1F) == 0) {
;	genAssign
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_enemy_tick)
	ld	c, a
;src/enemy.c:30: int8_t dx = (int8_t)g_ctx.player.bx - (int8_t)e->x;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-7 (ix), l
	ld	-6 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:28: if ((s_enemy_tick & 0x1F) == 0) {
;	genAnd
	ld	a, c
	and	a, #0x1f
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00254$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00110$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00255$.
;	skipping generated iCode
;src/enemy.c:29: int8_t dy = (int8_t)e->y - (int8_t)g_ctx.player.by;
;	genPointerGet
;fetchPairLong
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 637 into a directly instead of using hl.
	ld	a, (#_g_ctx + 637)
	ld	-3 (ix), a
;	genCast
;	(locations are the same)
;	genMinus
	ld	a, -4 (ix)
	sub	a, -3 (ix)
	ld	-5 (ix), a
;src/enemy.c:30: int8_t dx = (int8_t)g_ctx.player.bx - (int8_t)e->x;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 636 into a directly instead of using hl.
	ld	a, (#_g_ctx + 636)
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genCast
;	(locations are the same)
;	genMinus
	ld	a, -4 (ix)
	sub	a, -3 (ix)
	ld	c, a
;src/enemy.c:31: if (dy >= -1 && dy <= 1) {
;	genCmpLt
	ld	a, -5 (ix)
	xor	a, #0x80
	sub	a, #0x7f
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00110$
;	skipping generated iCode
;	genCmpGt
	ld	a, #0x01
	sub	a, -5 (ix)
	jp	po, 00256$
	xor	a, #0x80
00256$:
	jp	m, 00110$
;	skipping generated iCode
;src/enemy.c:32: if (dx >= 2) e->dir = DIR_RIGHT;
;	genCmpLt
	ld	a, c
	xor	a, #0x80
	sub	a, #0x82
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00104$
;	skipping generated iCode
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00110$
;	genLabel
00104$:
;src/enemy.c:33: else if (dx <= -2) e->dir = DIR_LEFT;
;	genCmpGt
	ld	a, #0xfe
	sub	a, c
	jp	po, 00257$
	xor	a, #0x80
00257$:
	jp	m, 00110$
;	skipping generated iCode
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;	genLabel
00110$:
;src/enemy.c:36: int16_t abs_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px + ((e->dir == DIR_RIGHT) ? 1 : -1);
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
	ld	c, l
	ld	b, h
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 0 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
;	genPlus
	add	hl, bc
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	_moveFrom_tpair_()
	ld	e, (hl)
;	genCmpEq
	dec	e
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00258$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00130$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00259$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x0001
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00131$
;	genLabel
00130$:
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0xffff
;	genLabel
00131$:
;	genPlus
	add	hl, bc
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;src/enemy.c:37: if (abs_px <= 0) {
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, e
	ld	b, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpGt
	xor	a, a
	cp	a, c
	sbc	a, b
	jp	po, 00260$
	xor	a, #0x80
00260$:
	jp	m, 00114$
;	skipping generated iCode
;src/enemy.c:38: abs_px = 0;
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0000
;src/enemy.c:39: e->dir = DIR_RIGHT;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00115$
;	genLabel
00114$:
;src/enemy.c:40: } else if (abs_px >= (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE) {
;	genCmpLt
	ld	a, e
	sub	a, #0xf0
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00115$
;	skipping generated iCode
;src/enemy.c:41: abs_px = (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE;
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x00f0
;src/enemy.c:42: e->dir = DIR_LEFT;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;	genLabel
00115$:
;src/enemy.c:44: e->x = (uint8_t)((uint16_t)abs_px >> 4);
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, e
	ld	h, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genRightShift
;fetchPairLong
	ld	b, #0x04
00261$:
	srl	h
	rr	l
	djnz	00261$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:45: e->px = (int8_t)(abs_px & 15);
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x0f
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:46: e->py = offset;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genGoto
	jp	00124$
;	genLabel
00122$:
;src/enemy.c:48: int16_t abs_py = (int16_t)e->y * BLOCK_PIXEL_SIZE + e->py + ((e->dir == DIR_DOWN || e->dir == DIR_RIGHT) ? 1 : -1);
;	genPointerGet
;fetchPairLong
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
	ld	c, l
	ld	b, h
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 0 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
;	genPlus
	add	hl, bc
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
	cp	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00135$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00262$.
;	skipping generated iCode
;	genCmpEq
	cp	a, #0x01
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00263$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00132$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00264$.
;	skipping generated iCode
;	genLabel
00135$:
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x0001
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00133$
;	genLabel
00132$:
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0xffff
;	genLabel
00133$:
;	genPlus
	add	hl, bc
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), l
	ld	-5 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:49: if (abs_py <= 2 * BLOCK_PIXEL_SIZE) {
;	genCmpGt
	ld	a, #0x20
	cp	a, -6 (ix)
	ld	a, #0x00
	sbc	a, -5 (ix)
	jp	po, 00265$
	xor	a, #0x80
00265$:
	jp	m, 00119$
;	skipping generated iCode
;src/enemy.c:50: abs_py = 2 * BLOCK_PIXEL_SIZE;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0x20
	ld	-5 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;src/enemy.c:51: e->dir = DIR_DOWN;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x03
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00120$
;	genLabel
00119$:
;src/enemy.c:52: } else if (abs_py >= 10 * BLOCK_PIXEL_SIZE) {
;	genCmpLt
	ld	a, -6 (ix)
	sub	a, #0xa0
	ld	a, -5 (ix)
	sbc	a, #0x00
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00120$
;	skipping generated iCode
;src/enemy.c:53: abs_py = 10 * BLOCK_PIXEL_SIZE;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0xa0
	ld	-5 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;src/enemy.c:54: e->dir = DIR_UP;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x02
;	genLabel
00120$:
;src/enemy.c:56: e->y = (uint8_t)((uint16_t)abs_py >> 4);
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 92a combined constant loads into register pair.
	ld	bc, #0x400
00266$:
	srl	c
	rr	a
	djnz	00266$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:57: e->py = (int8_t)(abs_py & 15);
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x0f
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:58: e->px = offset;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00124$:
;src/enemy.c:60: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total update_helicopter function size at codegen: 14 bytes.
;src/enemy.c:62: static void update_wall_crawler(Enemy *e)
;	genLabel
;	genFunction
;	---------------------------------
; Function update_wall_crawler
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 23 bytes.
_update_wall_crawler:
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -23
	ld	iy, #-23
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:65: if (e->dir != DIR_UP && e->dir != DIR_DOWN) {
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0006
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ex	(sp), hl
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	pop	hl
	push	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
	cp	a, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00384$.
;	skipping generated iCode
;	genCmpEq
	cp	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00385$.
;	skipping generated iCode
;src/enemy.c:66: e->dir = DIR_DOWN;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x03
; common peephole 177b bubbled down push
	push	hl
;	genLabel
00102$:
;src/enemy.c:70: if (e->crawl_face > 0) {
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0007
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-21 (ix), l
	ld	-20 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	pop	bc
	pop	hl
	push	hl
	push	bc
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;src/enemy.c:72: int8_t hdir = (e->speed == 0) ? 1 : -1;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0008
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-19 (ix), l
	ld	-18 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:73: int16_t next_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px + hdir;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-17 (ix), l
	ld	-16 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:83: if (map_is_solid(check_bx, e->y)) {
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-15 (ix), l
	ld	-14 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:70: if (e->crawl_face > 0) {
;	genIfx
	ld	a, -3 (ix)
	or	a, a
	jp	z, 00113$
;src/enemy.c:71: e->crawl_face--;
;	genMinus
	ld	a, -3 (ix)
	dec	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:72: int8_t hdir = (e->speed == 0) ? 1 : -1;
;	genPointerGet
;fetchPairLong
	ld	l, -19 (ix)
	ld	h, -18 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00141$
; common peephole 159 removed unused label 00140$.
	ld	a, #0xff
; common peephole 168nz used double assignment in case of nz condition.
00141$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:73: int16_t next_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px + hdir;
;	genPointerGet
;fetchPairLong
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-7 (ix), a
	ld	-6 (ix), #0x00
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00386$:
	sla	-7 (ix)
	rl	-6 (ix)
	djnz	00386$
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0003
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-9 (ix), l
	ld	-8 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -9 (ix) -8 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), a
	rlca
	sbc	a, a
	ld	-3 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -4 (ix)
	ld	d, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-11 (ix), l
	ld	-10 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-7 (ix), a
	rlca
	sbc	a, a
	ld	-6 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -7 (ix)
	ld	d, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-7 (ix), a
	ld	a, -3 (ix)
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:74: if (next_px < 0) {
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
	ld	-4 (ix), a
	ld	a, -6 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00110$
;	skipping generated iCode
;src/enemy.c:75: next_px = 0;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	-7 (ix), a
	ld	-6 (ix), a
;src/enemy.c:76: e->speed = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -19 (ix)
	ld	h, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;	genGoto
	jp	00111$
;	genLabel
00110$:
;src/enemy.c:77: } else if (next_px > (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE) {
;	genCmpGt
	ld	a, #0xf0
	cp	a, -7 (ix)
	ld	a, #0x00
	sbc	a, -6 (ix)
	jp	po, 00387$
	xor	a, #0x80
00387$:
	jp	p, 00107$
;	skipping generated iCode
;src/enemy.c:78: next_px = (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-7 (ix), #0xf0
	ld	-6 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;src/enemy.c:79: e->speed = 1;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -19 (ix)
	ld	h, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x01
;	genGoto
	jp	00111$
;	genLabel
00107$:
;src/enemy.c:81: uint8_t check_bx = (hdir > 0) ? (uint8_t)((uint16_t)(next_px + 15) >> 4)
;	genCmpGt
	xor	a, a
	sub	a, -5 (ix)
	jp	po, 00388$
	xor	a, #0x80
00388$:
	rlca
	and	a, #0x01
; common peephole 109 replaced zero load, rla by and since rlca writes the same value to carry bit and least significant bit.
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genIfx
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00142$
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x000f
	add	hl, de
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00389$:
	srl	h
	rr	a
	djnz	00389$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00143$
;	genLabel
00142$:
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
	ld	-4 (ix), a
	ld	a, -6 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00390$:
	srl	-3 (ix)
	rr	-4 (ix)
	djnz	00390$
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00143$:
;	genAssign
;	(locations are the same)
;src/enemy.c:83: if (map_is_solid(check_bx, e->y)) {
;	genPointerGet
;fetchPairLong
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00111$
;src/enemy.c:84: next_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px;
;	genPointerGet
;fetchPairLong
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
	ld	c, l
	ld	b, h
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 0 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
;	genPlus
	add	hl, bc
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-7 (ix), l
	ld	-6 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:85: e->speed = (hdir > 0) ? 1 : 0;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -19 (ix)
	ld	b, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	ld	a, -5 (ix)
	or	a, a
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00145$
; common peephole 169xz used double assignment in case of z condition.
; common peephole 159 removed unused label 00144$.
	xor	a, a
00145$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(bc), a
;	genLabel
00111$:
;src/enemy.c:88: e->x = (uint8_t)((uint16_t)next_px >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
	ld	-4 (ix), a
	ld	a, -6 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00391$:
	srl	-3 (ix)
	rr	-4 (ix)
	djnz	00391$
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:89: e->px = (int8_t)(next_px & 15);
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x0f
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:90: return;
;	genRet
	jp	00138$
;	genLabel
00113$:
;src/enemy.c:93: int8_t dx = (int8_t)e->x - (int8_t)g_ctx.player.bx;
;	genPointerGet
;fetchPairLong
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -13 (ix).
	ld	-13 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#(_g_ctx + 636) + 0)
	ld	-3 (ix), a
;	genCast
;	(locations are the same)
;	genMinus
	ld	a, -4 (ix)
	sub	a, -3 (ix)
	ld	-4 (ix), a
;src/enemy.c:94: if (dx < 0) dx = -dx;
;	genCmpLt
	bit	7, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00115$
;	skipping generated iCode
;	genUminus
	xor	a, a
	sub	a, -4 (ix)
	ld	-4 (ix), a
;	genLabel
00115$:
;src/enemy.c:65: if (e->dir != DIR_UP && e->dir != DIR_DOWN) {
;	genPointerGet
;fetchPairLong
	pop	hl
	push	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-5 (ix), a
;src/enemy.c:83: if (map_is_solid(check_bx, e->y)) {
;	genPointerGet
;fetchPairLong
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;src/enemy.c:95: bool ambush = (e->dir == DIR_DOWN && dx <= 2 && g_ctx.player.by >= e->y);
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00393$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00392$.
	xor	a, a
00393$:
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-12 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0, -12 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00152$
;	genCmpGt
	ld	a, #0x02
	sub	a, -4 (ix)
	jp	po, 00394$
	xor	a, #0x80
00394$:
	jp	m, 00152$
;	skipping generated iCode
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
;	genCmpLt
; common peephole 9 loaded a from (hl) directly instead of going through c.
; common peephole 18 loaded 637 into a directly instead of using hl.
	ld	a, (#_g_ctx + 637)
	sub	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00152$
;	skipping generated iCode
;src/enemy.c:96: int8_t vstep = ambush ? 2 : 1;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00153$
;	genLabel
00152$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00153$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-11 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:98: int16_t next_py = (int16_t)e->y * BLOCK_PIXEL_SIZE + e->py;
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-10 (ix), a
	ld	-9 (ix), #0x00
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00395$:
	sla	-10 (ix)
	rl	-9 (ix)
	djnz	00395$
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0004
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-8 (ix), l
	ld	-7 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -8 (ix) -7 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), a
	rlca
	sbc	a, a
	ld	-5 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -6 (ix)
	ld	d, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -10 (ix)
	ld	h, -9 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	(locations are the same)
;src/enemy.c:100: next_py += vstep;
;	genCast
;	(locations are the same)
;src/enemy.c:99: if (e->dir == DIR_DOWN) {
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -12 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
	jp	z, 00136$
;src/enemy.c:100: next_py += vstep;
;	genCast
;	genMove_o size 0 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -11 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	add	hl, bc
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:101: uint8_t foot_by = (uint8_t)((uint16_t)(next_py + 15) >> 4);
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), l
	ld	-5 (ix), h
; common peephole 11 loaded ab from lh directly instead of going through -6 (ix) -5 (ix).
	ld	a, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #0x0f
	ld	c, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00396$
	inc	b
00396$:
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
	ld	h, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
; common peephole 6b removed dead xor a, a
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:102: if (foot_by >= PUZZLE_BLOCKS_Y - 1) {
;	genCmpLt
; common peephole 33 loaded a from h instead of going through -3 (ix).
	ld	-3 (ix), h
	ld	a, h
	sub	a, #0x0b
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00126$
;	skipping generated iCode
;src/enemy.c:103: next_py = (int16_t)(PUZZLE_BLOCKS_Y - 2) * BLOCK_PIXEL_SIZE;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0xa0
	ld	-5 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;src/enemy.c:104: e->dir = DIR_UP;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x02
; common peephole 177b bubbled down push
	push	hl
;src/enemy.c:105: e->speed = (g_ctx.player.bx < e->x) ? 1 : 0; /* Scuttle toward player! */
;	genPointerGet
	ld	a, (#(_g_ctx + 636) + 0)
;	genPointerGet
;fetchPairLong
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	_moveFrom_tpair_()
;	genCmpLt
; common peephole 22a used (hl) in sub directly instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00154$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00155$
;	genLabel
00154$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genLabel
00155$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -19 (ix)
	ld	h, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:106: e->crawl_face = 24;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x18
;	genGoto
	jp	00137$
;	genLabel
00126$:
;src/enemy.c:107: } else if (map_is_solid(e->x, foot_by)) {
;	genSend
	push	bc
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -13 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
;	genIfx
	bit	0, e
	jp	z, 00137$
;src/enemy.c:108: int16_t surf_py = (int16_t)foot_by * BLOCK_PIXEL_SIZE;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:109: if (g_ctx.is_sweep_stage && foot_by >= 3 && foot_by <= 9 && (foot_by & 1)) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 628
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through l.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00117$
;	genCmpLt
	ld	a, -3 (ix)
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00117$
;	skipping generated iCode
;	genCmpGt
	ld	a, #0x09
	sub	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00117$
;	skipping generated iCode
;	genAnd
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00117$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00397$.
;	skipping generated iCode
;src/enemy.c:110: surf_py += 8;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #0x08
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genLabel
00117$:
;src/enemy.c:112: if (next_py + 15 >= surf_py) {
;	genCast
;	(locations are the same)
;	genCmpLt
	ld	a, c
	sub	a, e
	ld	a, b
	sbc	a, d
	jp	po, 00398$
	xor	a, #0x80
00398$:
	jp	m, 00137$
;	skipping generated iCode
;src/enemy.c:113: next_py = surf_py - 16;
;	genCast
;	(locations are the same)
;	genMinus
	ld	a, e
	add	a, #0xf0
	ld	c, a
	ld	a, d
	adc	a, #0xff
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), c
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:114: e->dir = DIR_UP;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x02
; common peephole 177b bubbled down push
	push	hl
;src/enemy.c:115: e->speed = (g_ctx.player.bx < e->x) ? 1 : 0;
;	genPointerGet
	ld	a, (#(_g_ctx + 636) + 0)
;	genPointerGet
;fetchPairLong
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	_moveFrom_tpair_()
;	genCmpLt
; common peephole 22a used (hl) in sub directly instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00156$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00157$
;	genLabel
00156$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genLabel
00157$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -19 (ix)
	ld	h, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:116: e->crawl_face = 24;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x18
;	genGoto
	jp	00137$
;	genLabel
00136$:
;src/enemy.c:120: next_py -= 1;
;	genMinus
;fetchPairLong
	ld	c, -4 (ix)
	ld	b, -3 (ix)
	dec	bc
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), c
	ld	-5 (ix), b
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:121: if (next_py <= 2 * BLOCK_PIXEL_SIZE) {
;	genCmpGt
	ld	a, #0x20
	cp	a, -6 (ix)
	ld	a, #0x00
	sbc	a, -5 (ix)
	jp	po, 00399$
	xor	a, #0x80
00399$:
	jp	m, 00133$
;	skipping generated iCode
;src/enemy.c:122: next_py = 2 * BLOCK_PIXEL_SIZE;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0x20
	ld	-5 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;src/enemy.c:123: e->dir = DIR_DOWN;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x03
; common peephole 177b bubbled down push
	push	hl
;src/enemy.c:124: e->speed = (g_ctx.player.bx < e->x) ? 1 : 0;
;	genPointerGet
	ld	a, (#(_g_ctx + 636) + 0)
;	genPointerGet
;fetchPairLong
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	_moveFrom_tpair_()
;	genCmpLt
; common peephole 22a used (hl) in sub directly instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00158$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00159$
;	genLabel
00158$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genLabel
00159$:
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -19 (ix)
	ld	h, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:125: e->crawl_face = 24;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x18
;	genGoto
	jp	00137$
;	genLabel
00133$:
;src/enemy.c:127: uint8_t head_by = (uint8_t)((uint16_t)next_py >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
	ld	-4 (ix), a
	ld	a, -5 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00400$:
	srl	-3 (ix)
	rr	-4 (ix)
	djnz	00400$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:128: if (map_is_solid(e->x, head_by)) {
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded l from a instead of going through -3 (ix).
	ld	-3 (ix), a
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -13 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00137$
;src/enemy.c:129: int16_t bot_py = (int16_t)(head_by + 1) * BLOCK_PIXEL_SIZE;
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -4 (ix)
	ld	h, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-10 (ix), l
	ld	-9 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -10 (ix)
	ld	-4 (ix), a
	ld	a, -9 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00401$:
	sla	-4 (ix)
	rl	-3 (ix)
	djnz	00401$
;	genCast
;	(locations are the same)
;src/enemy.c:130: if (next_py < bot_py) {
;	genCmpLt
	ld	a, -6 (ix)
	sub	a, -4 (ix)
	ld	a, -5 (ix)
	sbc	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00137$
;	skipping generated iCode
;src/enemy.c:131: next_py = bot_py;
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-6 (ix), a
	ld	a, -3 (ix)
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:132: e->dir = DIR_DOWN;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x03
; common peephole 177b bubbled down push
	push	hl
;src/enemy.c:133: e->speed = (g_ctx.player.bx < e->x) ? 1 : 0;
;	genPointerGet
	ld	a, (#(_g_ctx + 636) + 0)
;	genPointerGet
;fetchPairLong
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	_moveFrom_tpair_()
;	genCmpLt
; common peephole 22a used (hl) in sub directly instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00160$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00161$
;	genLabel
00160$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genLabel
00161$:
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -19 (ix)
	ld	h, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:134: e->crawl_face = 24;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x18
;	genLabel
00137$:
;src/enemy.c:140: e->y = (uint8_t)((uint16_t)next_py >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
	ld	-4 (ix), a
	ld	a, -5 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00402$:
	srl	-3 (ix)
	rr	-4 (ix)
	djnz	00402$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:141: e->py = (int8_t)(next_py & 15);
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	and	a, #0x0f
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00138$:
;src/enemy.c:142: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total update_wall_crawler function size at codegen: 17 bytes.
;src/enemy.c:181: static void update_hopper(Enemy *e)
;	genLabel
;	genFunction
;	---------------------------------
; Function update_hopper
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 29 bytes.
_update_hopper:
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -29
	ld	iy, #-29
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:184: int16_t abs_px = (int16_t)e->x * BLOCK_PIXEL_SIZE + e->px;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -2 (ix) -1 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-27 (ix), l
	ld	-26 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	pop	bc
	pop	hl
	push	hl
	push	bc
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
	ld	c, l
	ld	b, h
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0003
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-25 (ix), l
	ld	-24 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -25 (ix) -24 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 0 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
;	genPlus
	add	hl, bc
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-23 (ix), l
	ld	-22 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:185: int16_t abs_py = (int16_t)e->y * BLOCK_PIXEL_SIZE + e->py;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-21 (ix), l
	ld	-20 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -21 (ix) -20 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-8 (ix), l
	ld	-7 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0004
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-19 (ix), l
	ld	-18 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -19 (ix) -18 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), a
	rlca
	sbc	a, a
	ld	-5 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -6 (ix)
	ld	d, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-9 (ix), a
	ld	a, -3 (ix)
	ld	-8 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:188: int8_t h_step = (e->dir == DIR_RIGHT) ? 1 : -1;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0006
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-7 (ix), l
	ld	-6 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -7 (ix) -6 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCmpEq
	dec	c
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00353$.
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00354$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	e, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00144$
; common peephole 159 removed unused label 00143$.
	ld	e, #0xff
; common peephole 171nz used double assignment in case of nz condition.
00144$:
;	genCast
;	(locations are the same)
;src/enemy.c:189: int16_t next_px = abs_px + h_step;
;	genCast
;	genMove_o size 0 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -23 (ix)
	ld	h, -22 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	add	hl, bc
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;src/enemy.c:190: uint8_t check_bx = (h_step > 0) ? (uint8_t)((uint16_t)(next_px + 14) >> 4) : (uint8_t)((uint16_t)(next_px + 1) >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-5 (ix), c
	ld	-4 (ix), b
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpGt
	xor	a, a
	sub	a, e
	jp	po, 00355$
	xor	a, #0x80
00355$:
	jp	p, 00145$
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x000e
	add	hl, de
;	genCast
;	(locations are the same)
;	genRightShift
; common peephole 6b removed dead xor a, a
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00146$
;	genLabel
00145$:
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
;	genCast
;	(locations are the same)
;	genRightShift
; common peephole 6b removed dead xor a, a
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
	add	hl, hl
; common peephole 2d removed rla due to unused result.
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00146$:
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:191: uint8_t cur_by = (uint8_t)((uint16_t)(abs_py + 8) >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -9 (ix)
	ld	-17 (ix), a
	ld	a, -8 (ix)
	ld	-16 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0008
	add	hl, de
;	genCast
;	(locations are the same)
;	genRightShift
;fetchPairLong
	ld	a, #0x04
00356$:
	srl	h
	rr	l
	dec	a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00356$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:193: if (next_px < 0 || next_px > (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE || map_is_wall(check_bx, cur_by)) {
;	genCmpLt
	bit	7, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00101$
;	skipping generated iCode
;	genCmpGt
	ld	a, #0xf0
	cp	a, c
	ld	a, #0x00
	sbc	a, b
	jp	po, 00357$
	xor	a, #0x80
00357$:
	jp	m, 00101$
;	skipping generated iCode
;	genSend
	push	bc
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
;	genIfx
	bit	0, e
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
;	genLabel
00101$:
;src/enemy.c:194: e->dir = (e->dir == DIR_RIGHT) ? DIR_LEFT : DIR_RIGHT;
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
	ld	-4 (ix), a
	ld	a, -6 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCmpEq
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00358$.
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00359$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	dec	c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00147$
; common peephole 154c reuseded zero of register (which has just been tested to be #0x00).
	ld	a, c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00148$
;	genLabel
00147$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00148$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00103$
;	genLabel
00102$:
;src/enemy.c:196: abs_px = next_px;
;	genAssign
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-23 (ix), c
	ld	-22 (ix), b
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00103$:
;src/enemy.c:200: if (e->crawl_face > 0) {
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0007
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-15 (ix), l
	ld	-14 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -15 (ix) -14 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;src/enemy.c:204: e->vy = (e->speed > 0 && g_ctx.player.by < e->y) ? -11 : -9;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0005
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-13 (ix), l
	ld	-12 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:200: if (e->crawl_face > 0) {
;	genIfx
	ld	a, -3 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00113$
;src/enemy.c:201: e->crawl_face--;
;	genMinus
	ld	c, -3 (ix)
	dec	c
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:202: if (e->crawl_face == 0) {
;	genIfx
	ld	a,c
	ld	(hl),a
; common peephole 103 loaded value in a first and used it next
	or	a, a
	jp	nz, 00141$
; common peephole 84 jumped to 00141$ directly instead of via 00111$.
;src/enemy.c:203: if (((s_enemy_tick + e->x) & 3) != 0 || g_ctx.player.by < e->y) {
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_enemy_tick)
	ld	c, a
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genPointerGet
;fetchPairLong
	pop	de
	pop	hl
	push	hl
	push	de
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genPlus
	add	hl, bc
;	genAnd
	ld	a, l
	and	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00360$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00106$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00361$.
;	skipping generated iCode
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 637) + 0)
;	genPointerGet
;fetchPairLong
	ld	l, -21 (ix)
	ld	h, -20 (ix)
;	_moveFrom_tpair_()
;	genCmpLt
; common peephole 22a used (hl) in sub directly instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00107$
;	skipping generated iCode
;	genLabel
00106$:
;src/enemy.c:204: e->vy = (e->speed > 0 && g_ctx.player.by < e->y) ? -11 : -9;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -2 (ix)
	ld	b, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	hl, #8
	add	hl, bc
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00149$
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 637) + 0)
;	genPointerGet
;fetchPairLong
	ld	l, -21 (ix)
	ld	h, -20 (ix)
;	_moveFrom_tpair_()
;	genCmpLt
; common peephole 22a used (hl) in sub directly instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00149$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0xf5
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00150$
;	genLabel
00149$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0xf7
;	genLabel
00150$:
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genGoto
	jp	00141$
; common peephole 83 jumped to 00141$ directly instead of via 00111$.
;	genLabel
00107$:
;src/enemy.c:206: e->vy = -6;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0xfa
;	genLabel
; common peephole 159 removed unused label 00111$.
;src/enemy.c:209: return;
;	genRet
	jp	00141$
;	genLabel
00113$:
;src/enemy.c:213: e->vy += 1;
;	genPointerGet
;fetchPairLong
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genPlus
; common peephole 33 loaded c from a instead of going through -3 (ix).
	ld	-3 (ix), a
	ld	c, a
	inc	c
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), c
;src/enemy.c:214: if (e->vy > 5) e->vy = 5;
;	genCmpGt
	ld	a, #0x05
	sub	a, c
	jp	po, 00362$
	xor	a, #0x80
00362$:
	jp	p, 00115$
;	skipping generated iCode
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x05
;	genLabel
00115$:
;src/enemy.c:213: e->vy += 1;
;	genPointerGet
;fetchPairLong
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;src/enemy.c:215: int16_t next_py = abs_py + e->vy;
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -11 (ix).
	ld	-11 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), a
	rlca
	sbc	a, a
	ld	-5 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -17 (ix)
	ld	d, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-10 (ix), a
	ld	a, -3 (ix)
	ld	-9 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:189: int16_t next_px = abs_px + h_step;
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -23 (ix)
	ld	-29 (ix), a
	ld	a, -22 (ix)
	ld	-28 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:218: uint8_t foot_by = (uint8_t)((uint16_t)(next_py + 15) >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -10 (ix)
	ld	-8 (ix), a
	ld	a, -9 (ix)
	ld	-7 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:219: uint8_t bx_l = (uint8_t)((uint16_t)(abs_px + 2) >> 4);
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:220: uint8_t bx_r = (uint8_t)((uint16_t)(abs_px + 13) >> 4);
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x000d
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-6 (ix), l
	ld	-5 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:219: uint8_t bx_l = (uint8_t)((uint16_t)(abs_px + 2) >> 4);
;	genCast
;	(locations are the same)
;src/enemy.c:220: uint8_t bx_r = (uint8_t)((uint16_t)(abs_px + 13) >> 4);
;	genCast
;	(locations are the same)
;src/enemy.c:219: uint8_t bx_l = (uint8_t)((uint16_t)(abs_px + 2) >> 4);
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00363$:
	srl	-3 (ix)
	rr	-4 (ix)
	djnz	00363$
;src/enemy.c:220: uint8_t bx_r = (uint8_t)((uint16_t)(abs_px + 13) >> 4);
;	genRightShift
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -6 (ix)
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00364$:
	srl	a
	rr	c
	djnz	00364$
;src/enemy.c:219: uint8_t bx_l = (uint8_t)((uint16_t)(abs_px + 2) >> 4);
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	-3 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:220: uint8_t bx_r = (uint8_t)((uint16_t)(abs_px + 13) >> 4);
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:217: if (e->vy > 0) {
;	genCmpGt
	xor	a, a
	sub	a, -11 (ix)
	jp	po, 00365$
	xor	a, #0x80
00365$:
	jp	p, 00137$
;	skipping generated iCode
;src/enemy.c:218: uint8_t foot_by = (uint8_t)((uint16_t)(next_py + 15) >> 4);
;	genPlus
	ld	a, -8 (ix)
	add	a, #0x0f
	ld	e, a
	ld	a, -7 (ix)
	adc	a, #0x00
	ld	d, a
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, e
	ld	l, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	b, #0x04
00366$:
	srl	l
	rr	a
	djnz	00366$
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/enemy.c:219: uint8_t bx_l = (uint8_t)((uint16_t)(abs_px + 2) >> 4);
;	genAssign
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	b, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/enemy.c:220: uint8_t bx_r = (uint8_t)((uint16_t)(abs_px + 13) >> 4);
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-3 (ix), c
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/enemy.c:221: if (foot_by < PUZZLE_BLOCKS_Y &&
;	genCmpLt
	ld	a, -4 (ix)
	sub	a, #0x0c
	jp	nc, 00138$
;	skipping generated iCode
;src/enemy.c:222: (foot_by == PUZZLE_BLOCKS_Y - 1 || g_ctx.player.by <= e->y) &&
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x0b
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00129$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00367$.
;	skipping generated iCode
;	genAddrOf
	ld	hl, #_g_ctx+637
;	genPointerGet
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -21 (ix)
	ld	h, -20 (ix)
;	_moveFrom_tpair_()
;	genCmpGt
; common peephole 9 loaded a from (hl) directly instead of going through l.
	ld	a, (hl)
	sub	a, c
	jp	c, 00138$
;	skipping generated iCode
;	genLabel
00129$:
;src/enemy.c:223: (map_is_solid(bx_l, foot_by) || map_is_solid(bx_r, foot_by))) {
;	genSend
	push	de
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
;	genIfx
	bit	0, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00124$
;	genSend
	push	de
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
;	genIfx
	bit	0, c
	jp	z, 00138$
;	genLabel
00124$:
;src/enemy.c:224: int16_t surf_py = (int16_t)foot_by * BLOCK_PIXEL_SIZE;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
	ld	c, l
	ld	b, h
;	genCast
;	(locations are the same)
;src/enemy.c:225: if (g_ctx.is_sweep_stage && foot_by >= 3 && foot_by <= 9 && (foot_by & 1)) {
;	genAddrOf
	ld	hl, #_g_ctx+628
;	genPointerGet
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through l.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00117$
;	genCmpLt
	ld	a, -4 (ix)
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00117$
;	skipping generated iCode
;	genCmpGt
	ld	a, #0x09
	sub	a, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00117$
;	skipping generated iCode
;	genAnd
	bit	0, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00117$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00368$.
;	skipping generated iCode
;src/enemy.c:226: surf_py += 8;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	add	a, #0x08
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	b, #0x00
;	genLabel
00117$:
;src/enemy.c:228: if ((abs_py + 15) < surf_py && (next_py + 15) >= surf_py) {
;	genPlus
	ld	a, -17 (ix)
	add	a, #0x0f
	ld	l, a
	ld	a, -16 (ix)
	adc	a, #0x00
	ld	h, a
;	genCast
;	(locations are the same)
;	genCmpLt
	ld	a, l
	sub	a, c
	ld	a, h
	sbc	a, b
	jp	po, 00369$
	xor	a, #0x80
00369$:
	jp	p, 00138$
;	skipping generated iCode
;	genCast
;	(locations are the same)
;	genCmpLt
	ld	a, e
	sub	a, c
	ld	a, d
	sbc	a, b
	jp	po, 00370$
	xor	a, #0x80
00370$:
	jp	m, 00138$
;	skipping generated iCode
;src/enemy.c:229: next_py = surf_py - 16;
;	genCast
;	(locations are the same)
;	genMinus
	ld	a, c
	add	a, #0xf0
	ld	c, a
	ld	a, b
	adc	a, #0xff
	ld	b, a
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-10 (ix), c
	ld	-9 (ix), b
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:230: e->vy = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:231: e->crawl_face = 10; /* Pause 10 ticks on landing before jumping! */
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x0a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00138$
;	genLabel
00137$:
;src/enemy.c:234: } else if (e->vy < 0) {
;	genCmpLt
	bit	7, -11 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00138$
;	skipping generated iCode
;src/enemy.c:235: uint8_t head_by = (uint8_t)((uint16_t)next_py >> 4);
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -10 (ix)
	ld	h, -9 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;fetchPairLong
	ld	b, #0x04
00371$:
	srl	h
	rr	l
	djnz	00371$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:236: uint8_t bx_l = (uint8_t)((uint16_t)(abs_px + 2) >> 4);
;	genAssign
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	b, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:237: uint8_t bx_r = (uint8_t)((uint16_t)(abs_px + 13) >> 4);
;	genAssign
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:238: if (next_py < 16 || map_is_wall(bx_l, head_by) || map_is_wall(bx_r, head_by)) {
;	genCmpLt
	ld	a, -8 (ix)
	sub	a, #0x10
	ld	a, -7 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00130$
;	skipping generated iCode
;	genSend
	push	hl
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genIfx
	bit	0, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00130$
;	genSend
	push	hl
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genIfx
	bit	0, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00138$
;	genLabel
00130$:
;src/enemy.c:239: next_py = (int16_t)(head_by + 1) * BLOCK_PIXEL_SIZE;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genPlus
	inc	hl
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-10 (ix), l
	ld	-9 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:240: e->vy = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;	genLabel
00138$:
;src/enemy.c:244: if (next_py > 10 * 16) {
;	genCmpGt
	ld	a, #0xa0
	cp	a, -10 (ix)
	ld	a, #0x00
	sbc	a, -9 (ix)
	jp	po, 00372$
	xor	a, #0x80
00372$:
	jp	p, 00140$
;	skipping generated iCode
;src/enemy.c:245: next_py = 10 * 16;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-10 (ix), #0xa0
	xor	a, a
	ld	-9 (ix), a
;src/enemy.c:246: e->vy = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:247: e->crawl_face = 10;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x0a
;	genLabel
00140$:
;src/enemy.c:250: e->x = (uint8_t)((uint16_t)abs_px >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -23 (ix)
	ld	-4 (ix), a
	ld	a, -22 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00373$:
	srl	-3 (ix)
	rr	-4 (ix)
	djnz	00373$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:251: e->px = (int8_t)(abs_px & 15);
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -23 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x0f
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -25 (ix)
	ld	h, -24 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:252: e->y = (uint8_t)((uint16_t)next_py >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -10 (ix)
	ld	-4 (ix), a
	ld	a, -9 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00374$:
	srl	-3 (ix)
	rr	-4 (ix)
	djnz	00374$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -21 (ix)
	ld	h, -20 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:253: e->py = (int8_t)(next_py & 15);
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -10 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	and	a, #0x0f
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -19 (ix)
	ld	h, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00141$:
;src/enemy.c:254: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total update_hopper function size at codegen: 11 bytes.
;src/enemy.c:256: static uint16_t calc_chain_score(BgEnemy *be)
;	genLabel
;	genFunction
;	---------------------------------
; Function calc_chain_score
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_calc_chain_score:
;	genReceive
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:258: be->combo++;
;	genPlus
;fetchPairLong
	ld	bc, #0x0006
	add	hl, bc
;	genPointerGet
;	genPlus
;	genPointerSet
	inc	(hl)
	ld	a, (hl)
; common peephole 104b inc (hl) directly to remove redundant load from a into (hl)
;src/enemy.c:259: uint8_t shift = (be->combo > 4) ? 4 : be->combo;
;	genCmpGt
	cp	a, #0x05
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00103$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00104$
;	genLabel
00103$:
;	genPointerGet
	ld	b, (hl)
;	genCast
;	(locations are the same)
;	genLabel
00104$:
;	genCast
;	(locations are the same)
;src/enemy.c:260: return (uint16_t)250 << shift; /* 500 (2x), 1000 (4x), 2000 (8x), 4000 (16x) */
;	genLeftShift
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x00fa
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	inc	b
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00114$
00113$:
	add	hl, hl
00114$:
	djnz	00113$
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRet
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/enemy.c:261: }
;	genEndFunction
	ret
;	Total calc_chain_score function size at codegen: 1 bytes.
;src/enemy.c:263: static void check_rolling_hits(BgEnemy *be, uint8_t self_idx, uint8_t check_x, uint8_t check_y)
;	genLabel
;	genFunction
;	---------------------------------
; Function check_rolling_hits
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 10 bytes.
_check_rolling_hits:
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -10
	ld	iy, #-10
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), l
	ld	-5 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:266: for (uint8_t j = 0; j < g_ctx.bg_enemy_count; ++j) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00121$:
;	genPointerGet
	ld	hl, #_g_ctx + 627
;	_moveFrom_tpair_()
;src/enemy.c:271: g_ctx.score += calc_chain_score(be);
;	skipping iCode since result will be rematerialized
;src/enemy.c:266: for (uint8_t j = 0; j < g_ctx.bg_enemy_count; ++j) {
;	genCmpLt
	ld	a,-1 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
	jp	nc, 00108$
;	skipping generated iCode
;src/enemy.c:267: if (self_idx == j) continue;
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, 4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00107$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00232$.
;	skipping generated iCode
;src/enemy.c:268: BgEnemy *other = &g_ctx.bg_enemies[j];
;	skipping iCode since result will be rematerialized
;	genLeftShift
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-2 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #(_g_ctx + 531)
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-3 (ix), l
	ld	-2 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-8 (ix), a
	ld	a, -2 (ix)
	ld	-7 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:269: if (other->state != BGE_NONE && other->x == check_x && other->y == check_y) {
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0003
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-3 (ix), l
	ld	-2 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -3 (ix) -2 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00107$
;	genPointerGet
;fetchPairLong
	pop	bc
	pop	hl
	push	hl
	push	bc
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, 5 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00233$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00107$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00234$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
; common peephole 96d move inc hl before push de
	inc	hl
	push	de
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, 6 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00235$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00107$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00236$.
;	skipping generated iCode
;src/enemy.c:270: other->state = BGE_NONE;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:271: g_ctx.score += calc_chain_score(be);
;	genPointerGet
	ld	hl, (#(_g_ctx + 3) + 0)
;	genSend
	push	hl
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_calc_chain_score
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genPlus
	add	hl, de
;	genPointerSet
	ld	((_g_ctx + 3)), hl
;src/enemy.c:272: sound_play_se(SE_ENGINE_START);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
;	genCall
	call	_sound_play_se
;src/enemy.c:273: ui_update_status();
;	genCall
	call	_ui_update_status
;	genLabel
00107$:
;src/enemy.c:266: for (uint8_t j = 0; j < g_ctx.bg_enemy_count; ++j) {
;	genPlus
	inc	-1 (ix)
;	genGoto
	jp	00121$
;	genLabel
00108$:
;src/enemy.c:278: int16_t bx_px = (int16_t)check_x * BLOCK_PIXEL_SIZE + 8;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, 5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genPlus
;fetchPairLong
	ld	bc, #0x0008
	add	hl, bc
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:279: int16_t by_px = (int16_t)check_y * BLOCK_PIXEL_SIZE + 8;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, 6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genPlus
;fetchPairLong
	ld	bc, #0x0008
	add	hl, bc
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ex	(sp), hl
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/enemy.c:280: for (uint8_t k = 0; k < g_ctx.enemy_count; ++k) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, #0x00
;	genLabel
00123$:
;	genPointerGet
	ld	hl, #_g_ctx + 530
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genCmpLt
;	skipping generated iCode
;src/enemy.c:281: Enemy *se = &g_ctx.enemies[k];
;	genMult
	ld	a, c
	cp	a, b
	jp	nc, 00124$
; common peephole 107 removed load from c into a by replacing sub with cp
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	sub	a, c
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	add	a, #<((_g_ctx + 442))
	ld	b, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 442))
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-4 (ix), b
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/enemy.c:282: if (!se->active) continue;
;	genPlus
	ld	a, -4 (ix)
	add	a, #0x0a
	ld	-8 (ix), a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	-7 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through l.
	bit	0, (hl)
	jp	z, 00118$
;src/enemy.c:283: int16_t ex_px = (int16_t)se->x * BLOCK_PIXEL_SIZE + se->px + 8;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	genMove_o size 0 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	push	af
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	a, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	rlca
	sbc	a, a
	ld	h, a
	pop	af
;	genPlus
	add	a, l
	ld	l, a
	ld	a, b
	adc	a, h
	ld	h, a
;	genPlus
	push	de
;fetchPairLong
	ld	de, #0x0008
	add	hl, de
	pop	de
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/enemy.c:284: int16_t ey_px = (int16_t)se->y * BLOCK_PIXEL_SIZE + se->py + 8;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genCast
;	genMove_o size 0 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	push	af
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	a, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	rlca
	sbc	a, a
	ld	h, a
	pop	af
;	genPlus
	add	a, l
	ld	l, a
	ld	a, b
	adc	a, h
	ld	h, a
;	genPlus
	push	de
;fetchPairLong
	ld	de, #0x0008
	add	hl, de
	pop	de
;	genCast
;	(locations are the same)
;src/enemy.c:285: int16_t dx = bx_px - ex_px;
;	genMinus
	ld	a, e
	sub	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, d
	sbc	a, -1 (ix)
	ld	-3 (ix), a
;src/enemy.c:286: int16_t dy = by_px - ey_px;
;	genMinus
	ld	a, -10 (ix)
	sub	a, l
	ld	-2 (ix), a
	ld	a, -9 (ix)
	sbc	a, h
	ld	-1 (ix), a
;src/enemy.c:287: if (dx < 0) dx = -dx;
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
; common peephole 7 removed dead load from -4 (ix) into b.
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00112$
;	skipping generated iCode
;	genUminus
	xor	a, a
	sub	a, -4 (ix)
	ld	-4 (ix), a
	sbc	a, a
	sub	a, -3 (ix)
	ld	-3 (ix), a
;	genLabel
00112$:
;src/enemy.c:288: if (dy < 0) dy = -dy;
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
; common peephole 7 removed dead load from -2 (ix) into b.
	ld	l, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00114$
;	skipping generated iCode
;	genUminus
	xor	a, a
	sub	a, -2 (ix)
	ld	-2 (ix), a
	sbc	a, a
	sub	a, -1 (ix)
	ld	-1 (ix), a
;	genLabel
00114$:
;src/enemy.c:289: if (dx < 14 && dy < 14) {
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpLt
	ld	a, -4 (ix)
; common peephole 14 loaded -4 (ix) into a directly instead of going through b.
	ld	l, -3 (ix)
	sub	a, #0x0e
	ld	a, l
	rla
	ccf
	rra
	sbc	a, #0x80
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00118$
;	skipping generated iCode
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	b, -2 (ix)
	ld	l, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpLt
	ld	a, b
	sub	a, #0x0e
	ld	a, l
	rla
	ccf
	rra
	sbc	a, #0x80
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00118$
;	skipping generated iCode
;src/enemy.c:290: se->active = false;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:291: g_ctx.score += calc_chain_score(be);
;	genPointerGet
	ld	hl, (#(_g_ctx + 3) + 0)
;	genSend
	push	hl
	push	bc
	push	de
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_calc_chain_score
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), e
	ld	-1 (ix), d
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	bc
	pop	hl
;	genPlus
	ld	a, -2 (ix)
	add	a, l
	ld	l, a
	ld	a, -1 (ix)
	adc	a, h
	ld	h, a
;	genPointerSet
	ld	((_g_ctx + 3)), hl
;src/enemy.c:292: sound_play_se(SE_ENGINE_START);
;	genSend
	push	bc
	push	de
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x04
;	genCall
	call	_sound_play_se
;src/enemy.c:293: ui_update_status();
;	genCall
; common peephole 50a eliminated dead pop/push bc pair.
; common peephole 50a eliminated dead pop/push de pair.
	call	_ui_update_status
	pop	de
	pop	bc
;	genLabel
00118$:
;src/enemy.c:280: for (uint8_t k = 0; k < g_ctx.enemy_count; ++k) {
;	genPlus
	inc	c
;	genGoto
	jp	00123$
;	genLabel
00124$:
;src/enemy.c:296: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	pop	hl
;	adjustStack by 3
	pop	af
	inc	sp
	jp	(hl)
;	Total check_rolling_hits function size at codegen: 14 bytes.
;src/enemy.c:298: void bg_enemies_update(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function bg_enemies_update
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 18 bytes.
_bg_enemies_update::
	call	___sdcc_enter_ix
;	adjustStack by -18
	ld	hl, #-18
	add	hl, sp
	ld	sp, hl
;src/enemy.c:300: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00160$:
;	genPointerGet
	ld	hl, #_g_ctx + 627
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCmpLt
	ld	a, -1 (ix)
	sub	a, c
	jp	nc, 00161$
;	skipping generated iCode
;src/enemy.c:301: BgEnemy *be = &g_ctx.bg_enemies[i];
;	skipping iCode since result will be rematerialized
;	genLeftShift
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-2 (ix), a
;	genPlus
	ld	a, #<((_g_ctx + 531))
	add	a, -2 (ix)
	ld	-3 (ix), a
	ld	a, #>((_g_ctx + 531))
	adc	a, #0x00
	ld	-2 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-17 (ix), a
	ld	a, -2 (ix)
	ld	-16 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:302: if (be->state == BGE_NONE) continue;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0003
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-15 (ix), l
	ld	-14 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -15 (ix) -14 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
; common peephole 33 loaded a from a instead of going through -18 (ix).
	ld	-18 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
	jp	z, 00157$
;src/enemy.c:306: if (be->timer > 0) {
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0005
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-3 (ix), l
	ld	-2 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:311: be->kind = 2;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0004
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-5 (ix), l
	ld	-4 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:312: be->fast = true;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0007
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-13 (ix), l
	ld	-12 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:314: map_redraw_cell(be->x, be->y);
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-11 (ix), l
	ld	-10 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -17 (ix)
	ld	-9 (ix), a
	ld	a, -16 (ix)
	ld	-8 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:304: if (be->state == BGE_TRAPPED) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00441$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00109$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00442$.
;	skipping generated iCode
;src/enemy.c:305: if (g_ctx.hard_mode) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 2
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
	jp	z, 00157$
;src/enemy.c:306: if (be->timer > 0) {
;	genPointerGet
;fetchPairLong
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00104$
;src/enemy.c:307: be->timer--;
;	genMinus
; common peephole 155c turned add into dec.
	dec	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genGoto
	jp	00157$
;	genLabel
00104$:
;src/enemy.c:310: be->state = BGE_WALK;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x01
;src/enemy.c:311: be->kind = 2;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x02
;src/enemy.c:312: be->fast = true;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x01
;src/enemy.c:313: be->timer = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:314: map_redraw_cell(be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/enemy.c:317: continue;
;	genGoto
	jp	00157$
;	genLabel
00109$:
;src/enemy.c:333: int8_t nx = (be->dir == DIR_RIGHT) ? (int8_t)be->x + 1 : (int8_t)be->x - 1;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-7 (ix), l
	ld	-6 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/enemy.c:320: if (be->state == BGE_ROLLING) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00443$.
	jp	nz, 00127$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00444$.
;	skipping generated iCode
;src/enemy.c:322: check_rolling_hits(be, i, be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIpush
	push	bc
	inc	sp
;	genIpush
	push	af
	inc	sp
;	genIpush
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_check_rolling_hits
;src/enemy.c:324: be->timer++;
;	genPointerGet
;fetchPairLong
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genPlus
	inc	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:325: if (be->timer < 3) continue;
;	genCmpLt
	sub	a, #0x03
	jp	c, 00157$
;	skipping generated iCode
;src/enemy.c:326: be->timer = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:322: check_rolling_hits(be, i, be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;src/enemy.c:328: uint8_t old_x = be->x;
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:329: uint8_t old_y = be->y;
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:331: if (!be->fast) {
;	genPointerGet
;fetchPairLong
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
	jp	nz, 00124$
;src/enemy.c:333: int8_t nx = (be->dir == DIR_RIGHT) ? (int8_t)be->x + 1 : (int8_t)be->x - 1;
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpEq
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00445$.
; common peephole 163 changed absolute to relative conditional jump.
; common peephole 167 used djnz
	djnz	00163$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00446$.
;	skipping generated iCode
;	genPlus
	inc	c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00164$
;	genLabel
00163$:
;	genMinus
	dec	c
;	genLabel
00164$:
;	genAssign
;	(locations are the same)
;src/enemy.c:334: if (nx < 0 || nx >= PUZZLE_BLOCKS_X || map_is_wall((uint8_t)nx, be->y)) {
;	genCmpLt
	bit	7, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00115$
;	skipping generated iCode
;	genCmpLt
	ld	a, c
	sub	a, #0x10
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00115$
;	skipping generated iCode
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), c
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
	jp	z, 00116$
;	genLabel
00115$:
;src/enemy.c:336: if (be->y >= 10 || map_is_wall(be->x, be->y + 1)) {
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpLt
	cp	a, #0x0a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00112$
;	skipping generated iCode
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	inc	a
	ld	-5 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00113$
;	genLabel
00112$:
;src/enemy.c:337: be->state = BGE_NONE;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:338: sound_play_se(SE_SWITCH);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genCall
	call	_sound_play_se
;src/enemy.c:339: map_redraw_cell(old_x, old_y);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/enemy.c:340: continue;
;	genGoto
	jp	00157$
;	genLabel
00113$:
;src/enemy.c:342: be->fast = true; /* Edge-drop mode */
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x01
;src/enemy.c:343: be->y++;
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genPlus
	inc	a
	ld	-3 (ix), a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:344: map_redraw_cell(old_x, old_y);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/enemy.c:345: map_redraw_cell(be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;	genGoto
	jp	00125$
;	genLabel
00116$:
;src/enemy.c:347: be->x = (uint8_t)nx;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:348: map_redraw_cell(old_x, old_y);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/enemy.c:349: map_redraw_cell(be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00125$
;	genLabel
00124$:
;src/enemy.c:353: if (be->y >= 10 || map_is_wall(be->x, be->y + 1)) {
;	genCmpLt
	ld	a, -3 (ix)
	sub	a, #0x0a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00120$
;	skipping generated iCode
;	genCast
;	(locations are the same)
;	genPlus
	inc	-3 (ix)
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00121$
;	genLabel
00120$:
;src/enemy.c:354: be->state = BGE_NONE;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -15 (ix)
	ld	h, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:355: sound_play_se(SE_SWITCH);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genCall
	call	_sound_play_se
;src/enemy.c:356: map_redraw_cell(old_x, old_y);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/enemy.c:357: continue;
;	genGoto
	jp	00157$
;	genLabel
00121$:
;src/enemy.c:359: be->y++;
;	genPointerGet
;fetchPairLong
;	_moveFrom_tpair_()
;	genPlus
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l,-11 (ix)
	ld	h,-10 (ix)
	inc	(hl)
; common peephole 114 incremented in (hl) instead of going through a.
;src/enemy.c:360: map_redraw_cell(old_x, old_y);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/enemy.c:361: map_redraw_cell(be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;	genLabel
00125$:
;src/enemy.c:365: check_rolling_hits(be, i, old_x, old_y);
;	genIpush
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIpush
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 47a pushed -2 (ix), -4 (ix) through hl instead of af.
	ld	h, -2 (ix)
	ld	l, -4 (ix)
	push	hl
;	genIpush
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_check_rolling_hits
;src/enemy.c:366: check_rolling_hits(be, i, be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genIpush
	push	af
	inc	sp
;	genIpush
	push	bc
	inc	sp
;	genIpush
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -17 (ix)
	ld	h, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_check_rolling_hits
;src/enemy.c:367: continue;
;	genGoto
	jp	00157$
;	genLabel
00127$:
;src/enemy.c:371: uint8_t interval = (be->kind == 2) ? 12 : 18;
;	genPointerGet
;fetchPairLong
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
; common peephole 33 loaded a from a instead of going through -15 (ix).
	ld	-15 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x02
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00448$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00447$.
	xor	a, a
00448$:
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
; common peephole 33 loaded a from a instead of going through -14 (ix).
	ld	-14 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00165$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x0c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00166$
;	genLabel
00165$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x12
;	genLabel
00166$:
;	genCast
;	(locations are the same)
;src/enemy.c:372: if (be->fast) {
;	genPointerGet
;fetchPairLong
	ld	l, -13 (ix)
	ld	h, -12 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-5 (ix), a
;	genIfx
	bit	0, -5 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00129$
;src/enemy.c:373: interval = 8;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x08
;	genLabel
00129$:
;src/enemy.c:375: if (be->kind >= 1 && be->y == g_ctx.player.by) {
;	genCmpLt
	ld	a, -15 (ix)
	sub	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00136$
;	skipping generated iCode
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-5 (ix), a
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 637)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -5 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00449$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00136$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00450$.
;	skipping generated iCode
;src/enemy.c:377: interval = (be->kind == 2) ? 7 : 8;
;	genIfx
	ld	a, -14 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00167$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x07
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00168$
;	genLabel
00167$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x08
;	genLabel
00168$:
;	genCast
;	(locations are the same)
;src/enemy.c:378: if (g_ctx.player.bx > be->x) be->dir = DIR_RIGHT;
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 636
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genCmpGt
	ld	a, b
	sub	a, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00133$
;	skipping generated iCode
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00136$
;	genLabel
00133$:
;src/enemy.c:379: else if (g_ctx.player.bx < be->x) be->dir = DIR_LEFT;
;	genCmpLt
	ld	a, c
	sub	a, b
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00136$
;	skipping generated iCode
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;	genLabel
00136$:
;src/enemy.c:381: if (g_ctx.current_stage >= 11) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 1)
;	genCmpLt
	sub	a, #0x0b
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00139$
;	skipping generated iCode
;src/enemy.c:382: interval -= (interval >> 2);
;	genRightShift
	ld	c, -4 (ix)
	srl	c
	srl	c
;	genMinus
	ld	a, -4 (ix)
	sub	a, c
	ld	-4 (ix), a
;	genLabel
00139$:
;src/enemy.c:384: if (g_ctx.time_left <= 5) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 21)
;	genCmpGt
	cp	a, #0x06
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00143$
;	skipping generated iCode
;src/enemy.c:385: interval >>= 2;
;	genRightShift
	ld	a, -4 (ix)
	rrca
	rrca
	and	a, #0x3f
	ld	-4 (ix), a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00144$
;	genLabel
00143$:
;src/enemy.c:386: } else if (g_ctx.hurry_up) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 23
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00144$
;src/enemy.c:387: interval >>= 1;
;	genRightShift
	srl	-4 (ix)
; common peephole 7 removed dead load from -4 (ix) into a.
; common peephole 21 shifted in (ix) instead of a.
;	genLabel
00144$:
;src/enemy.c:389: if (interval < 3) interval = 3;
;	genCmpLt
	ld	a, -4 (ix)
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00146$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x03
;	genLabel
00146$:
;src/enemy.c:391: be->timer++;
;	genPointerGet
;fetchPairLong
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPlus
	inc	c
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:392: if (be->timer < interval) {
;	genCmpLt
	ld	a,c
	ld	(hl),a
; common peephole 103 loaded value in a first and used it next
	sub	a, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00150$
;	skipping generated iCode
;src/enemy.c:393: if (((s_enemy_tick + i) & 7) == 0) {
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_enemy_tick+0)
	ld	-7 (ix), a
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0x00
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x00
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -5 (ix)
	ld	d, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -7 (ix)
	ld	h, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-3 (ix), l
	ld	-2 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genAnd
	ld	a, -3 (ix)
	and	a, #0x07
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00451$.
	jp	nz, 00157$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00452$.
;	skipping generated iCode
;src/enemy.c:394: map_redraw_cell(be->x, be->y); /* Staggered walk frame animation */
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/enemy.c:396: continue;
;	genGoto
	jp	00157$
;	genLabel
00150$:
;src/enemy.c:398: be->timer = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/enemy.c:400: uint8_t old_x = be->x;
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:401: int8_t nx = (be->dir == DIR_RIGHT) ? (int8_t)be->x + 1 : (int8_t)be->x - 1;
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpEq
	dec	c
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00453$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00169$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00454$.
;	skipping generated iCode
;	genPlus
	ld	e, -2 (ix)
	inc	e
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00170$
;	genLabel
00169$:
;	genMinus
	ld	e, -2 (ix)
	dec	e
;	genLabel
00170$:
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), e
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:402: bool has_floor = (be->y + 1 < PUZZLE_BLOCKS_Y) && map_is_solid((uint8_t)nx, be->y + 1);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -2 (ix).
	ld	-2 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-15 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-14 (ix), #0x00
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -15 (ix)
	ld	h, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-13 (ix), l
	ld	-12 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	ld	a, -13 (ix)
	sub	a, #0x0c
	ld	a, -12 (ix)
	sbc	a, #0x00
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00171$
;	skipping generated iCode
;	genCast
;	(locations are the same)
;	genPlus
	inc	-2 (ix)
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00172$
;	genLabel
00171$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00173$
;	genLabel
00172$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x01
;	genLabel
00173$:
;	genAssign
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:403: if (nx < 0 || nx >= PUZZLE_BLOCKS_X || map_is_wall((uint8_t)nx, be->y) || !has_floor) {
;	genCmpLt
	bit	7, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00151$
;	skipping generated iCode
;	genCmpLt
	ld	a, -4 (ix)
	sub	a, #0x10
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00151$
;	skipping generated iCode
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genSend
	push	bc
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
;	genIfx
	bit	0, e
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00151$
;	genIfx
	bit	0, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00152$
;	genLabel
00151$:
;src/enemy.c:404: be->dir = (be->dir == DIR_RIGHT) ? DIR_LEFT : DIR_RIGHT;
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
	ld	-3 (ix), a
	ld	a, -6 (ix)
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCmpEq
	dec	c
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00455$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00174$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00456$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00175$
;	genLabel
00174$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x01
;	genLabel
00175$:
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:405: map_redraw_cell(be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00157$
;	genLabel
00152$:
;src/enemy.c:407: be->x = (uint8_t)nx;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:408: map_redraw_cell(old_x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	l, (hl)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/enemy.c:409: map_redraw_cell(be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;	genLabel
00157$:
;src/enemy.c:300: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genPlus
	inc	-1 (ix)
;	genGoto
	jp	00160$
;	genLabel
00161$:
;src/enemy.c:412: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total bg_enemies_update function size at codegen: 20 bytes.
;src/enemy.c:414: void enemies_update_ai(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function enemies_update_ai
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 7 bytes.
_enemies_update_ai::
	call	___sdcc_enter_ix
;	adjustStack by -7
	ld	hl, #-7
	add	hl, sp
	ld	sp, hl
;src/enemy.c:416: s_enemy_tick++;
;	genPlus
	ld	hl, #_s_enemy_tick
	inc	(hl)
;src/enemy.c:418: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x00
;	genLabel
00135$:
;	genPointerGet
	ld	hl, #_g_ctx + 530
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a,-2 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
	jp	nc, 00136$
;	skipping generated iCode
;src/enemy.c:419: Enemy *e = &g_ctx.enemies[i];
;	skipping iCode since result will be rematerialized
;	genMult
	ld	a, -2 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	sub	a, c
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	ld	a, #<((_g_ctx + 442))
	add	a, -1 (ix)
	ld	-4 (ix), a
	ld	a, #>((_g_ctx + 442))
	adc	a, #0x00
	ld	-3 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-7 (ix), a
	ld	a, -3 (ix)
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:420: if (!e->active) continue;
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
	ld	-4 (ix), a
	ld	a, -6 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	de, #0x000a
	add	hl, de
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
	jp	z, 00129$
;src/enemy.c:422: if (e->stun_timer > 0) {
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0009
	add	hl, de
;	genPointerGet
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00104$
;src/enemy.c:423: e->stun_timer--;
;	genMinus
; common peephole 155c turned add into dec.
	dec	a
;	genPointerSet
	ld	(hl), a
;src/enemy.c:424: continue;
;	genGoto
	jp	00129$
;	genLabel
00104$:
;src/enemy.c:427: if (e->type == OBJ_ENEMY_HOPPER) {
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
	ld	-5 (ix), a
	ld	a, -6 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	pop	bc
	pop	hl
	push	hl
	push	bc
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-1 (ix), a
;src/enemy.c:428: if (g_ctx.time_left <= 5) {
;	skipping iCode since result will be rematerialized
;src/enemy.c:431: } else if (((s_enemy_tick + i) & 1) == 0 || e->speed > 0 || g_ctx.hurry_up) {
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_enemy_tick)
	ld	c, a
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
; common peephole 1 removed dead load from #0x00 into d.
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	iy, #0x0008
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, c
	ld	h, b
; common peephole 52a replaced push/pop pair by loads.
	pop	bc
	push	bc
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	add	iy, bc
	pop	bc
;	skipping iCode since result will be rematerialized
;src/enemy.c:428: if (g_ctx.time_left <= 5) {
;	genPointerGet
	ld	hl, #_g_ctx + 21
;	_moveFrom_tpair_()
	ld	l, (hl)
;src/enemy.c:431: } else if (((s_enemy_tick + i) & 1) == 0 || e->speed > 0 || g_ctx.hurry_up) {
;	genPlus
	ld	a, c
	add	a, e
	ld	c, a
; common peephole 163 changed absolute to relative conditional jump.
; common peephole 6a removed dead inc b
; common peephole 159 removed unused label 00278$.
; common peephole 164 eliminated relative conditional jump.
;src/enemy.c:428: if (g_ctx.time_left <= 5) {
;	genCmpGt
	ld	a, #0x05
	sub	a, l
	ld	a, #0x00
	rla
	ld	d, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/enemy.c:431: } else if (((s_enemy_tick + i) & 1) == 0 || e->speed > 0 || g_ctx.hurry_up) {
;	genAnd
	ld	a, c
	and	a, #0x01
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	b, #0x00
;src/enemy.c:427: if (e->type == OBJ_ENEMY_HOPPER) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x0a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00279$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00113$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00280$.
;	skipping generated iCode
;src/enemy.c:428: if (g_ctx.time_left <= 5) {
;	genIfx
	bit	0, d
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00110$
;src/enemy.c:429: update_hopper(e);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_update_hopper
;src/enemy.c:430: update_hopper(e);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_update_hopper
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00129$
;	genLabel
00110$:
;src/enemy.c:431: } else if (((s_enemy_tick + i) & 1) == 0 || e->speed > 0 || g_ctx.hurry_up) {
;	genIfx
	ld	a, b
	or	a, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00105$
;	genPointerGet
	ld	a, (iy)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00105$
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 23)
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00129$
;	genLabel
00105$:
;src/enemy.c:432: update_hopper(e);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_update_hopper
;src/enemy.c:434: continue;
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00129$
;	genLabel
00113$:
;src/enemy.c:440: uint8_t spd = e->speed;
;	genPointerGet
	ld	e, (iy)
;src/enemy.c:441: if (g_ctx.time_left <= 5) {
;	genIfx
	bit	0, d
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00118$
;src/enemy.c:442: spd = 2;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, #0x02
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00119$
;	genLabel
00118$:
;src/enemy.c:443: } else if (g_ctx.hurry_up && spd == 0) {
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 23)
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through d.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00119$
;	genIfx
	ld	a, e
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00119$
;src/enemy.c:444: spd = 1;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, #0x01
;	genLabel
00119$:
;src/enemy.c:447: if (spd == 0 && ((s_enemy_tick + i) & 1) != 0) {
;	genIfx
	ld	a, e
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00121$
;	genIfx
	ld	a, b
	or	a, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00129$
;src/enemy.c:448: continue;
;	genLabel
00121$:
;src/enemy.c:451: uint8_t steps = (spd >= 2) ? 2 : 1;
;	genCmpLt
	ld	a, e
	sub	a, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00138$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00139$
;	genLabel
00138$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00139$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:452: for (uint8_t s = 0; s < steps; ++s) {
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00132$:
;	genCmpLt
	ld	a, -1 (ix)
	sub	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00129$
;	skipping generated iCode
;src/enemy.c:453: if (e->type == OBJ_ENEMY_CRAWL) {
;	genPointerGet
;fetchPairLong
	pop	bc
	pop	hl
	push	hl
	push	bc
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
	cp	a, #0x06
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00281$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00126$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00282$.
;	skipping generated iCode
;src/enemy.c:454: update_wall_crawler(e);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_update_wall_crawler
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00133$
;	genLabel
00126$:
;src/enemy.c:455: } else if (e->type == OBJ_ENEMY_HELI) {
;	genCmpEq
	cp	a, #0x07
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00283$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00133$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00284$.
;	skipping generated iCode
;src/enemy.c:456: update_helicopter(e);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_update_helicopter
;	genLabel
00133$:
;src/enemy.c:452: for (uint8_t s = 0; s < steps; ++s) {
;	genPlus
	inc	-1 (ix)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00132$
;	genLabel
00129$:
;src/enemy.c:418: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	genPlus
	inc	-2 (ix)
;	genGoto
	jp	00135$
;	genLabel
00136$:
;src/enemy.c:460: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total enemies_update_ai function size at codegen: 20 bytes.
;src/enemy.c:462: void enemies_render_sprites(SpriteAttr *out_sprites, uint8_t *inout_count)
;	genLabel
;	genFunction
;	---------------------------------
; Function enemies_render_sprites
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 17 bytes.
_enemies_render_sprites::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -17
	ld	iy, #-17
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:464: uint8_t idx = *inout_count;
;	genPointerGet
;fetchPairLong
	ld	-6 (ix), e
	ld	-5 (ix), d
; common peephole 11 loaded lh from ed directly instead of going through -6 (ix) -5 (ix).
; common peephole 157 used ex to load de into hl.
	ex	de, hl
;	_moveFrom_tpair_()
	ld	c, (hl)
;src/enemy.c:465: uint8_t n = g_ctx.enemy_count;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 530 into a directly instead of using hl.
	ld	a, (#_g_ctx + 530)
;src/enemy.c:466: if (n == 0) return;
;	genIfx
; common peephole 33 loaded a from a instead of going through -17 (ix).
	ld	-17 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
;	genRet
;src/enemy.c:470: for (uint8_t k = 0; k < n; ++k) {
;	genLabel
	jp	z, 00118$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00159$.
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), c
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00117$:
;	genCmpLt
	ld	a, -1 (ix)
	sub	a, -17 (ix)
	jp	nc, 00115$
;	skipping generated iCode
;src/enemy.c:471: uint8_t i = (k + s_enemy_tick) % n;
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-12 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-11 (ix), #0x00
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_enemy_tick+0)
	ld	-10 (ix), a
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-9 (ix), #0x00
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -12 (ix)
	ld	d, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -10 (ix)
	ld	h, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-8 (ix), l
	ld	-7 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -17 (ix)
	ld	-10 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-9 (ix), #0x00
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -10 (ix)
	ld	d, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	__modsint
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:472: Enemy *e = &g_ctx.enemies[i];
;	genMult
	ld	a, e
	add	a, a
	add	a, e
	add	a, a
	add	a, a
	sub	a, e
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #<((_g_ctx + 442))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 442))
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:473: if (!e->active || idx >= 31) continue;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), c
	ld	-15 (ix), a
; common peephole 11 loaded cb from ca directly instead of going through -16 (ix) -15 (ix).
; common peephole 0a removed redundant load from c into c.
	ld	b, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	hl, #10
	add	hl, bc
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
	jp	z, 00114$
;	genCmpLt
	ld	a, -2 (ix)
	sub	a, #0x1f
	jp	nc, 00114$
;	skipping generated iCode
;src/enemy.c:475: uint8_t sx = (uint8_t)(e->x * BLOCK_PIXEL_SIZE + e->px);
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -16 (ix)
	ld	h, -15 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	(locations are the same)
;	genLeftShift
	add	a, a
	add	a, a
	add	a, a
	add	a, a
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -16 (ix)
	ld	h, -15 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
;	genPlus
; common peephole 22a used (hl) in add directly instead of going through c.
	add	a, (hl)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/enemy.c:476: uint8_t sy = (uint8_t)(e->y * BLOCK_PIXEL_SIZE + e->py) - 1;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -16 (ix)
	ld	h, -15 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	(locations are the same)
;	genLeftShift
	add	a, a
	add	a, a
	add	a, a
	add	a, a
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -16 (ix)
	ld	d, -15 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	hl, #4
	add	hl, de
;	_moveFrom_tpair_()
;	genPlus
; common peephole 22a used (hl) in add directly instead of going through c.
	add	a, (hl)
;	genCast
;	(locations are the same)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMinus
	dec	c
;src/enemy.c:478: out_sprites[idx].x = sx;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genPlus
	ld	a, l
	add	a, -4 (ix)
	ld	-14 (ix), a
	ld	a, h
	adc	a, -3 (ix)
	ld	-13 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -14 (ix)
	ld	h, -13 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
;	genPointerSet
	ld	(hl), b
;src/enemy.c:479: out_sprites[idx].y = sy;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -14 (ix)
	ld	h, -13 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), c
;src/enemy.c:481: uint8_t fast_f = (s_enemy_tick >> 1) & 1;
;	genGetAbit
	ld	a, (_s_enemy_tick+0)
	rrca
	and	a, #0x01
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/enemy.c:484: if (e->type == OBJ_ENEMY_HOPPER) {
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -16 (ix)
	ld	-12 (ix), a
	ld	a, -15 (ix)
	ld	-11 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -12 (ix)
	ld	h, -11 (ix)
;	_moveFrom_tpair_()
	ld	b, (hl)
;src/enemy.c:485: out_sprites[idx].pattern = (e->dir == DIR_RIGHT) ? SPRITE_PAT_RAT_R(fast_f) : SPRITE_PAT_RAT_L(fast_f);
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -14 (ix)
	ld	h, -13 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-10 (ix), l
	ld	-9 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	(locations are the same)
;src/enemy.c:486: col = (e->speed > 0 || g_ctx.hurry_up) ? COLOR_LIGHT_RED : COLOR_LIGHT_YELLOW;
;	genPlus
	ld	a, -16 (ix)
	add	a, #0x08
	ld	-8 (ix), a
	ld	a, -15 (ix)
	adc	a, #0x00
	ld	-7 (ix), a
;src/enemy.c:485: out_sprites[idx].pattern = (e->dir == DIR_RIGHT) ? SPRITE_PAT_RAT_R(fast_f) : SPRITE_PAT_RAT_L(fast_f);
;	genAnd
	ld	a, e
	and	a, #0x01
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genLeftShift
	add	a, a
	add	a, a
	ld	c, a
;src/enemy.c:484: if (e->type == OBJ_ENEMY_HOPPER) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x0a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00233$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00110$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00234$.
;	skipping generated iCode
;src/enemy.c:485: out_sprites[idx].pattern = (e->dir == DIR_RIGHT) ? SPRITE_PAT_RAT_R(fast_f) : SPRITE_PAT_RAT_L(fast_f);
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -16 (ix)
	ld	d, -15 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	hl, #6
	add	hl, de
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genCmpEq
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00235$.
; common peephole 163 changed absolute to relative conditional jump.
; common peephole 167 used djnz
	djnz	00120$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00236$.
;	skipping generated iCode
;	genPlus
	ld	a, c
	add	a, #0x88
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00121$
;	genLabel
00120$:
;	genPlus
	ld	a, c
	add	a, #0x80
;	genLabel
00121$:
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -10 (ix)
	ld	h, -9 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:486: col = (e->speed > 0 || g_ctx.hurry_up) ? COLOR_LIGHT_RED : COLOR_LIGHT_YELLOW;
;	genPointerGet
;fetchPairLong
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
; common peephole 33 loaded a from a instead of going through -7 (ix).
	ld	-7 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00125$
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 23)
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00122$
;	genLabel
00125$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-7 (ix), #0x09
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00123$
;	genLabel
00122$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-7 (ix), #0x0b
;	genLabel
00123$:
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00111$
;	genLabel
00110$:
;src/enemy.c:488: out_sprites[idx].pattern = SPRITE_PAT_HELI(fast_f);
;	genPlus
	ld	a, c
	add	a, #0x9c
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -10 (ix)
	ld	h, -9 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/enemy.c:489: if (e->type == OBJ_ENEMY_HELI) {
;	genPointerGet
;fetchPairLong
	ld	l, -12 (ix)
	ld	h, -11 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
	cp	a, #0x07
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00237$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00107$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00238$.
;	skipping generated iCode
;src/enemy.c:490: col = (e->speed > 0 || g_ctx.hurry_up) ? COLOR_LIGHT_YELLOW : COLOR_CYAN;
;	genPointerGet
;fetchPairLong
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00130$
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 23)
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00127$
;	genLabel
00130$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, #0x0b
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00111$
; common peephole 83 jumped to 00111$ directly instead of via 00128$.
;	genLabel
00127$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, #0x07
;	genLabel
; common peephole 159 removed unused label 00128$.
;	genCast
;	(locations are the same)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00111$
;	genLabel
00107$:
;src/enemy.c:492: col = COLOR_MAGENTA; /* Ambush/Crawler Drone */
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, #0x0d
;	genLabel
00111$:
;src/enemy.c:496: if (e->stun_timer > 0) {
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -16 (ix)
	ld	d, -15 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	hl, #9
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00113$
;src/enemy.c:497: col = (s_enemy_tick & 4) ? COLOR_CYAN : COLOR_WHITE;
;	genAssign
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_enemy_tick)
;	genAnd
	bit	2, a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00239$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	c, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00133$
; common peephole 159 removed unused label 00132$.
	ld	c, #0x0f
; common peephole 170z used double assignment in case of Z condition.
00133$:
;	genCast
;	(locations are the same)
;	genLabel
00113$:
;src/enemy.c:499: out_sprites[idx].color = col;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -14 (ix)
	ld	h, -13 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
	inc	hl
	inc	hl
;	genPointerSet
	ld	(hl), c
;src/enemy.c:500: idx++;
;	genPlus
	inc	-2 (ix)
;	genLabel
00114$:
;src/enemy.c:470: for (uint8_t k = 0; k < n; ++k) {
;	genPlus
	inc	-1 (ix)
;	genGoto
	jp	00117$
;	genLabel
00115$:
;src/enemy.c:503: *inout_count = idx;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00118$:
;src/enemy.c:504: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total enemies_render_sprites function size at codegen: 17 bytes.
	.area _CODE
	.area _INITIALIZER
__xinit__s_enemy_tick:
	.db #0x00	; 0
	.area _CABS (ABS)
