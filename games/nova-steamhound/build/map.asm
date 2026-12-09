;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module map
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _vdp_put_char
	.globl _map_is_solid
	.globl _map_is_wall
	.globl _map_is_enemy_at
	.globl _map_update_animations
	.globl _map_redraw_cell
	.globl _map_clear_breath
	.globl _map_load_stage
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
_s_anim_tick:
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
;src/map.c:11: bool map_is_solid(uint8_t bx, uint8_t by)
;	genLabel
;	genFunction
;	---------------------------------
; Function map_is_solid
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_map_is_solid::
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/map.c:13: if (bx >= PUZZLE_BLOCKS_X || by >= PUZZLE_BLOCKS_Y) return true;
;	genCmpLt
	ld	e, a
; common peephole 98 removed redundant load from e into a.
	sub	a, #0x10
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00101$
;	skipping generated iCode
;	genCmpLt
	ld	a, l
	sub	a, #0x0c
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00102$
;	skipping generated iCode
;	genLabel
00101$:
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	ret
; common peephole 160 replaced jump by return.
;	genLabel
00102$:
;src/map.c:14: return (g_ctx.grid[by][bx] == MAP_GIRDER);
;	genAddrOf
	ld	bc, #_g_ctx+24
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	h, #0x00
	add	hl, bc
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	d, #0x00
	add	hl, de
;	genPointerGet
	ld	a, (hl)
;	genCmpEq
	cp	a, #0x0a
	ld	a, #0x01
	ret	z
; common peephole 161 replaced jump by return.
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00114$.
	xor	a, a
; common peephole 159 removed unused label 00115$.
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
; common peephole 159 removed unused label 00104$.
;src/map.c:15: }
;	genEndFunction
	ret
;	Total map_is_solid function size at codegen: 1 bytes.
;src/map.c:17: bool map_is_wall(uint8_t bx, uint8_t by)
;	genLabel
;	genFunction
;	---------------------------------
; Function map_is_wall
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_map_is_wall::
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:19: return (bx >= PUZZLE_BLOCKS_X || by >= PUZZLE_BLOCKS_Y);
;	genCmpLt
	sub	a, #0x10
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00104$
;	skipping generated iCode
;	genCmpLt
	ld	a, l
	sub	a, #0x0c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00104$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genGoto
	ret
; common peephole 160 replaced jump by return.
;	genLabel
00104$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
; common peephole 159 removed unused label 00105$.
;	genRet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/map.c:20: }
;	genEndFunction
	ret
;	Total map_is_wall function size at codegen: 1 bytes.
;src/map.c:22: bool map_is_enemy_at(uint8_t bx, uint8_t by)
;	genLabel
;	genFunction
;	---------------------------------
; Function map_is_enemy_at
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 1 bytes.
_map_is_enemy_at::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -1
	dec	sp
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:24: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genLabel
00107$:
;	genPointerGet
	ld	hl, #_g_ctx + 530
;	_moveFrom_tpair_()
;	genCmpLt
;	skipping generated iCode
;src/map.c:25: if (g_ctx.enemies[i].active && g_ctx.enemies[i].x == bx && g_ctx.enemies[i].y == by) {
;	skipping iCode since result will be rematerialized
;	genMult
	ld	a, b
; common peephole 115a used (hl) in cp instead of going through e.
	cp	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00105$
; common peephole 107 removed load from b into a by replacing sub with cp
	ld	e, a
	add	a, a
	add	a, e
	add	a, a
	add	a, a
	sub	a, e
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #<((_g_ctx + 442))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 442))
	ld	d, a
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, e
	ld	h, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	push	bc
	ld	bc, #0x000a
	add	hl, bc
	pop	bc
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through l.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00108$
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, e
	ld	h, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	sub	a, -1 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00151$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00108$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00152$.
;	skipping generated iCode
;	genAssign
;	(locations are the same)
;	genPointerGet
;fetchPairLong
	inc	de
	inc	de
	ld	a, (de)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, c
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00153$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00108$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00154$.
;	skipping generated iCode
;src/map.c:26: return true;
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00109$
;	genLabel
00108$:
;src/map.c:24: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	genPlus
	inc	b
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00107$
;	genLabel
00105$:
;src/map.c:29: return false;
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genLabel
00109$:
;src/map.c:30: }
;	genEndFunction
;	adjustStack by 1
	inc	sp
	pop	ix
	ret
;	Total map_is_enemy_at function size at codegen: 7 bytes.
;src/map.c:32: void map_update_animations(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function map_update_animations
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_map_update_animations::
;src/map.c:34: s_anim_tick++;
;	genPlus
	ld	hl, #_s_anim_tick
	inc	(hl)
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/map.c:35: }
;	genEndFunction
	ret
;	Total map_update_animations function size at codegen: 1 bytes.
;src/map.c:37: static void put_sweep_2x2(uint8_t bx, uint8_t by, uint8_t base_tile_id)
;	genLabel
;	genFunction
;	---------------------------------
; Function put_sweep_2x2
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_put_sweep_2x2:
	push	ix
	ld	ix,	#0
	add	ix, sp
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:39: uint8_t cx = bx * 2;
;	genLeftShift
	add	a, a
	ld	e, a
;src/map.c:40: uint8_t cy = by * 2;
;	genLeftShift
	ld	a, l
	add	a, a
	ld	d, a
;src/map.c:41: if (g_ctx.is_sweep_stage && by >= 2 && by <= 8 && !(by & 1)) {
;	genAddrOf
	ld	bc, #_g_ctx+628
;	genPointerGet
	ld	a, (bc)
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
;	genCmpLt
	ld	a, l
	sub	a, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00102$
;	skipping generated iCode
;	genCmpGt
	ld	a, #0x08
	sub	a, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00102$
;	skipping generated iCode
;	genAnd
	bit	0, l
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00140$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00102$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00141$.
;	skipping generated iCode
;src/map.c:42: cy++;
;	genPlus
	inc	d
;	genLabel
00102$:
;src/map.c:44: vdp_put_char(cx,     cy,     base_tile_id);
;	genIpush
	push	de
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, 4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
	pop	de
;src/map.c:45: vdp_put_char(cx + 1, cy,     base_tile_id + 1);
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, 4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	ld	a, c
	inc	a
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
; common peephole 9 loaded b from e directly instead of going through l.
	ld	b, e
	inc	b
;	genIpush
	push	bc
	push	de
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
	pop	de
	pop	bc
;src/map.c:46: vdp_put_char(cx,     cy + 1, base_tile_id + 2);
;	genPlus
	ld	a, c
	inc	a
	inc	a
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, d
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	inc	l
;	genIpush
	push	hl
	push	bc
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
	pop	bc
	pop	hl
;src/map.c:47: vdp_put_char(cx + 1, cy + 1, base_tile_id + 3);
;	genPlus
	ld	a, c
	inc	a
	inc	a
	inc	a
;	genIpush
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;	genLabel
; common peephole 159 removed unused label 00106$.
;src/map.c:48: }
;	genEndFunction
	pop	ix
	pop	hl
;	adjustStack by 1
	inc	sp
	jp	(hl)
;	Total put_sweep_2x2 function size at codegen: 8 bytes.
;src/map.c:50: static bool is_breath_cell(uint8_t bx, uint8_t by)
;	genLabel
;	genFunction
;	---------------------------------
; Function is_breath_cell
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 2 bytes.
_is_breath_cell:
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -2
	push	af
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:52: if (g_ctx.breath_timer == 0 || g_ctx.breath_bx == 0xFF || g_ctx.breath_by != by) return false;
;	genAddrOf
; common peephole 1 removed dead load from #_g_ctx+0 into bc.
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 633)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00101$
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 629
;	_moveFrom_tpair_()
	ld	e, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	inc	a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00101$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00144$.
;	skipping generated iCode
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 631)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	sub	a, -2 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00145$.
;	skipping generated iCode
;	genLabel
00101$:
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00107$
;	genLabel
00102$:
;src/map.c:53: int8_t diff = (int8_t)bx - (int8_t)g_ctx.breath_bx;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genMinus
	sub	a, e
	ld	e, a
;src/map.c:54: if (g_ctx.breath_dir != DIR_RIGHT) diff = -diff;
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 632)
;	genCmpEq
	cp	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00106$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00146$.
;	skipping generated iCode
;	genUminus
	xor	a, a
	sub	a, e
	ld	e, a
;	genLabel
00106$:
;src/map.c:55: return (diff >= 0 && (uint8_t)diff < g_ctx.breath_len);
;	genCmpLt
	bit	7, e
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00109$
;	skipping generated iCode
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 630
;	_moveFrom_tpair_()
;	genCmpLt
; common peephole 22a used (hl) in sub directly instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00110$
;	skipping generated iCode
;	genLabel
00109$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00111$
;	genLabel
00110$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00111$:
;	genRet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00107$:
;src/map.c:56: }
;	genEndFunction
;	adjustStack by 2
	pop	bc
	pop	ix
	ret
;	Total is_breath_cell function size at codegen: 10 bytes.
;src/map.c:58: static bool cell_has_fg_obj(uint8_t bx, uint8_t by)
;	genLabel
;	genFunction
;	---------------------------------
; Function cell_has_fg_obj
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 1 bytes.
_cell_has_fg_obj:
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -1
	dec	sp
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:60: if (is_breath_cell(bx, by)) {
;	genSend
	push	de
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_is_breath_cell
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
;	genIfx
	bit	0, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00139$
;src/map.c:61: return true;
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00120$
;src/map.c:63: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genLabel
00139$:
;	genAddrOf
	ld	bc, #_g_ctx+0
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genLabel
00115$:
;	genPointerGet
	ld	hl, #_g_ctx + 627
;	_moveFrom_tpair_()
;	genCmpLt
;	skipping generated iCode
;src/map.c:64: if (g_ctx.bg_enemies[i].state != BGE_NONE &&
;	skipping iCode since result will be rematerialized
;	genLeftShift
	ld	a, d
; common peephole 115a used (hl) in cp instead of going through l.
	cp	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00145$
; common peephole 107 removed load from d into a by replacing sub with cp
	add	a, a
	add	a, a
	add	a, a
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	iy, #(_g_ctx + 531)
	push	bc
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	b, #0x00
	add	iy, bc
	pop	bc
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	push	iy
	pop	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00116$
;src/map.c:65: g_ctx.bg_enemies[i].x == bx && g_ctx.bg_enemies[i].y == by) {
;	genPointerGet
	ld	a, (iy)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, -1 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00218$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00116$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00219$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	push	iy
	pop	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	sub	a, e
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00220$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00116$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00221$.
;	skipping generated iCode
;src/map.c:66: return true;
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00120$
;	genLabel
00116$:
;src/map.c:63: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genPlus
	inc	d
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00115$
;src/map.c:69: for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
;	genLabel
00145$:
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genLabel
00118$:
;	genPointerGet
	ld	hl, #_g_ctx + 441
;	_moveFrom_tpair_()
;	genCmpLt
;	skipping generated iCode
;src/map.c:70: if (g_ctx.items[i].active && !g_ctx.items[i].collected &&
;	genMult
	ld	a, d
; common peephole 115a used (hl) in cp instead of going through c.
	cp	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00113$
; common peephole 107 removed load from d into a by replacing sub with cp
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	add	a, #<((_g_ctx + 297))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 297))
	ld	b, a
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, c
	ld	h, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through l.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00119$
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, c
	ld	h, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through l.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00119$
;src/map.c:71: g_ctx.items[i].x == bx && g_ctx.items[i].y == by) {
;	genPointerGet
	ld	a, (bc)
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	sub	a, -1 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00222$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00119$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00223$.
;	skipping generated iCode
;	genAssign
;	(locations are the same)
;	genPointerGet
;fetchPairLong
	inc	bc
	ld	a, (bc)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	sub	a, e
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00224$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00119$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00225$.
;	skipping generated iCode
;src/map.c:72: return true;
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00120$
;	genLabel
00119$:
;src/map.c:69: for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
;	genPlus
	inc	d
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00118$
;	genLabel
00113$:
;src/map.c:75: return false;
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genLabel
00120$:
;src/map.c:76: }
;	genEndFunction
;	adjustStack by 1
	inc	sp
	pop	ix
	ret
;	Total cell_has_fg_obj function size at codegen: 10 bytes.
;src/map.c:78: void map_redraw_cell(uint8_t bx, uint8_t by)
;	genLabel
;	genFunction
;	---------------------------------
; Function map_redraw_cell
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 7 bytes.
_map_redraw_cell::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -7
	push	af
	push	af
	push	af
	dec	sp
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:80: if (bx >= PUZZLE_BLOCKS_X || by >= PUZZLE_BLOCKS_Y) return;
;	genCmpLt
	ld	a, -1 (ix)
	sub	a, #0x10
	jp	nc, 00137$
; common peephole 84 jumped to 00137$ directly instead of via 00101$.
;	skipping generated iCode
;	genCmpLt
	ld	a, -2 (ix)
	sub	a, #0x0c
;	skipping generated iCode
;	genLabel
; common peephole 159 removed unused label 00101$.
;	genRet
;	genLabel
	jp	nc, 00137$
; common peephole 80 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00102$.
;src/map.c:83: if (is_breath_cell(bx, by)) {
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_is_breath_cell
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00182$
;src/map.c:84: put_sweep_2x2(bx, by, (g_ctx.breath_dir == DIR_RIGHT) ? TILE_JET_R_ON : TILE_JET_L_ON);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 632) + 0)
;	genCmpEq
	cp	a, #0x01
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00355$.
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00356$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x78
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00140$
; common peephole 159 removed unused label 00139$.
	ld	a, #0xc0
; common peephole 168nz used double assignment in case of nz condition.
00140$:
;	genCast
;	(locations are the same)
;	genIpush
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_put_sweep_2x2
;src/map.c:85: return;
;	genRet
	jp	00137$
;src/map.c:89: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genLabel
00182$:
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genLabel
00132$:
;	genPointerGet
	ld	hl, #_g_ctx + 627
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a,-3 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
	jp	nc, 00189$
;	skipping generated iCode
;src/map.c:90: BgEnemy *be = &g_ctx.bg_enemies[i];
;	skipping iCode since result will be rematerialized
;	genLeftShift
	ld	a, -3 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-4 (ix), a
;	genPlus
	ld	a, #<((_g_ctx + 531))
	add	a, -4 (ix)
	ld	-5 (ix), a
	ld	a, #>((_g_ctx + 531))
	adc	a, #0x00
	ld	-4 (ix), a
;	genCast
;	(locations are the same)
;src/map.c:91: if (be->state != BGE_NONE && be->x == bx && be->y == by) {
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
; common peephole 96d move inc hl before push de
	inc	hl
; common peephole 96d move inc hl before push de
	inc	hl
	push	de
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genIfx
	ld	a, c
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00133$
;	genPointerGet
;fetchPairLong
	pop	de
	pop	hl
	push	hl
	push	de
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -1 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00357$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00133$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00358$.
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
	sub	a, -2 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00359$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00133$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00360$.
;	skipping generated iCode
;src/map.c:97: uint8_t btile = (be->state == BGE_WALK)
;	genCmpEq
	dec	c
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00361$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00141$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00362$.
;	skipping generated iCode
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	pop	bc
	push	bc
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	hl, #4
	add	hl, bc
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCast
;	(locations are the same)
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x03
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	__moduchar
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genLeftShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
	add	hl, hl
	ex	de, hl
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #_map_redraw_cell_s_bge_tiles_50000_78
	add	hl, de
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, (_s_anim_tick)
;	genAnd
	bit	3, a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00363$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00144$
; common peephole 169xz used double assignment in case of z condition.
; common peephole 159 removed unused label 00143$.
	xor	a, a
00144$:
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	h, #0x00
	add	hl, de
;	genPointerGet
	ld	a, (hl)
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00142$
;	genLabel
00141$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0xd8
;	genLabel
00142$:
;	genCast
;	(locations are the same)
;src/map.c:100: put_sweep_2x2(bx, by, btile);
;	genIpush
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_put_sweep_2x2
;src/map.c:101: return;
;	genRet
	jp	00137$
;	genLabel
00133$:
;src/map.c:89: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genPlus
	inc	-3 (ix)
;	genGoto
	jp	00132$
;src/map.c:106: for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
;	genLabel
00189$:
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genLabel
00135$:
;	genPointerGet
	ld	hl, #_g_ctx + 441
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a,-3 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
	jp	nc, 00116$
;	skipping generated iCode
;src/map.c:107: if (g_ctx.items[i].active && !g_ctx.items[i].collected &&
;	genMult
	ld	a, -3 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #<((_g_ctx + 297))
	ld	-7 (ix), a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 297))
	ld	-6 (ix), a
;	genAssign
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
	ld	de, #0x0005
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
;	genIfx
	bit	0, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00136$
;	genAssign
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
	ld	de, #0x0004
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
;	genIfx
	bit	0, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00136$
;src/map.c:108: g_ctx.items[i].x == bx && g_ctx.items[i].y == by) {
;	genPointerGet
;fetchPairLong
	pop	hl
	push	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -1 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00364$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00136$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00365$.
;	skipping generated iCode
;	genAssign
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
; common peephole 96d move inc hl before push bc
	inc	hl
	push	bc
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -4 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00366$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00136$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00367$.
;	skipping generated iCode
;src/map.c:109: uint8_t itile = (g_ctx.items[i].type == OBJ_STEAM_UP_ITEM) ? TILE_STEAM_UP_ITEM : TILE_TARGET_ITEM;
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
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00368$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00145$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00369$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x04
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00146$
;	genLabel
00145$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x2c
;	genLabel
00146$:
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:110: put_sweep_2x2(bx, by, itile);
;	genIpush
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_put_sweep_2x2
;src/map.c:111: return;
;	genRet
	jp	00137$
;	genLabel
00136$:
;src/map.c:106: for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
;	genPlus
	inc	-3 (ix)
;	genGoto
	jp	00135$
;	genLabel
00116$:
;src/map.c:115: uint8_t tile = g_ctx.grid[by][bx];
;	skipping iCode since result will be rematerialized
;	genLeftShift
	ld	a, -2 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, a
;	genPlus
	add	a, #<((_g_ctx + 24))
	ld	-6 (ix), a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 24))
	ld	-5 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -1 (ix)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	d, #0x00
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-4 (ix), l
	ld	-3 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -4 (ix) -3 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;src/map.c:118: if (by == 0 && bx <= 12 && tile == MAP_EMPTY) {
;	genIfx
	ld	a, -2 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00118$
;	genCmpGt
	ld	a, #0x0c
	sub	a, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00118$
;	skipping generated iCode
;	genIfx
	ld	a, -3 (ix)
	or	a, a
;src/map.c:119: return;
;	genRet
;	genLabel
	jp	z, 00137$
; common peephole 81 removed jp by using inverse jump logic
00118$:
;src/map.c:122: if (tile == MAP_GIRDER) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x0a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00370$.
	jp	nz, 00130$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00371$.
;	skipping generated iCode
;src/map.c:123: uint8_t cx = bx * 2;
;	genLeftShift
	ld	a, -1 (ix)
	add	a, a
	ld	-7 (ix), a
;src/map.c:124: uint8_t cy = by * 2;
;	genLeftShift
	ld	a, -2 (ix)
	add	a, a
	ld	-6 (ix), a
;src/map.c:125: if (g_ctx.is_sweep_stage && by >= 3 && by <= 9 && (by & 1)) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 628 into a directly instead of using hl.
	ld	a, (#_g_ctx + 628)
	ld	-5 (ix), a
;src/map.c:128: vdp_put_char(cx + 1, cy,     TILE_EMPTY);
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:132: vdp_put_char(cx,     cy + 1, TILE_GIRDER);
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:128: vdp_put_char(cx + 1, cy,     TILE_EMPTY);
;	genPlus
	inc	-4 (ix)
;src/map.c:132: vdp_put_char(cx,     cy + 1, TILE_GIRDER);
;	genPlus
	inc	-3 (ix)
;src/map.c:125: if (g_ctx.is_sweep_stage && by >= 3 && by <= 9 && (by & 1)) {
;	genIfx
	bit	0, -5 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00125$
;	genCmpLt
	ld	a, -2 (ix)
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00125$
;	skipping generated iCode
;	genCmpGt
	ld	a, #0x09
	sub	a, -2 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00125$
;	skipping generated iCode
;	genAnd
	bit	0, -2 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00125$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00372$.
;	skipping generated iCode
;src/map.c:126: if (!cell_has_fg_obj(bx, by - 1)) {
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMinus
; common peephole 155c turned add into dec.
	dec	a
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded l from a instead of going through -5 (ix).
	ld	-5 (ix), a
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_cell_has_fg_obj
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00122$
;src/map.c:127: vdp_put_char(cx,     cy,     TILE_EMPTY);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;src/map.c:128: vdp_put_char(cx + 1, cy,     TILE_EMPTY);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00123$
;	genLabel
00122$:
;src/map.c:130: map_redraw_cell(bx, by - 1);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;	genLabel
00123$:
;src/map.c:132: vdp_put_char(cx,     cy + 1, TILE_GIRDER);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x30
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;src/map.c:133: vdp_put_char(cx + 1, cy + 1, TILE_GIRDER);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x30
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;src/map.c:134: return;
;	genRet
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00137$
;	genLabel
00125$:
;src/map.c:136: vdp_put_char(cx,     cy,     TILE_GIRDER);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x30
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;src/map.c:137: vdp_put_char(cx + 1, cy,     TILE_GIRDER);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x30
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;src/map.c:138: vdp_put_char(cx,     cy + 1, TILE_EMPTY);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;src/map.c:139: vdp_put_char(cx + 1, cy + 1, TILE_EMPTY);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
;src/map.c:140: return;
;	genRet
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00137$
;	genLabel
00130$:
;src/map.c:143: put_sweep_2x2(bx, by, TILE_EMPTY);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_put_sweep_2x2
;	genLabel
00137$:
;src/map.c:144: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total map_redraw_cell function size at codegen: 20 bytes.
_map_redraw_cell_s_bge_tiles_50000_78:
	.db #0xcc	; 204
	.db #0xd0	; 208
	.db #0xec	; 236
	.db #0xf0	; 240
	.db #0xd4	; 212
	.db #0xe4	; 228
;src/map.c:146: void map_clear_breath(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function map_clear_breath
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 3 bytes.
_map_clear_breath::
	call	___sdcc_enter_ix
;	adjustStack by -3
	push	af
	dec	sp
;src/map.c:148: uint8_t bx = g_ctx.breath_bx;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 629)
;	_moveFrom_tpair_()
	ld	c, (hl)
;src/map.c:149: uint8_t len = g_ctx.breath_len;
;	genPlus
	ld	de, #_g_ctx + 630
;	genPointerGet
	ld	a, (de)
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/map.c:150: uint8_t by = g_ctx.breath_by;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 631 into a directly instead of using hl.
	ld	a, (#_g_ctx + 631)
	ld	-2 (ix), a
;src/map.c:151: uint8_t dir = g_ctx.breath_dir;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 632 into a directly instead of using hl.
	ld	a, (#_g_ctx + 632)
	ld	-1 (ix), a
;src/map.c:152: g_ctx.breath_timer = 0;
;	genPlus
	ld	hl, #_g_ctx + 633
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:153: g_ctx.breath_bx = 0xFF;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 629)
	ld	(hl), #0xff
;src/map.c:154: g_ctx.breath_len = 0;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
	ld	(de), a
;src/map.c:155: if (bx != 0xFF) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	inc	a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00107$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00144$.
;	skipping generated iCode
;src/map.c:156: int8_t d = (dir == DIR_RIGHT) ? 1 : -1;
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	dec	a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00145$.
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00146$.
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
	jr	z, 00110$
; common peephole 159 removed unused label 00109$.
	ld	e, #0xff
; common peephole 171nz used double assignment in case of nz condition.
00110$:
;	genCast
;	(locations are the same)
;src/map.c:157: for (uint8_t i = 0; i < len; ++i) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genLabel
00105$:
;	genCmpLt
	ld	a, d
	sub	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00107$
;	skipping generated iCode
;src/map.c:158: map_redraw_cell((uint8_t)((int8_t)bx + d * (int8_t)i), by);
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-1 (ix), c
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMult
	push	de
	ld	h, a
	ld	l, #0x00
	ld	d, l
	ld	b, #0x08
00147$:
	add	hl, hl
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00148$
	add	hl, de
00148$:
	djnz	00147$
	pop	de
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	ld	a, -1 (ix)
	add	a, l
;	genCast
;	(locations are the same)
;	genSend
	push	bc
	push	de
;	genMove_o size 1 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
	pop	de
	pop	bc
;src/map.c:157: for (uint8_t i = 0; i < len; ++i) {
;	genPlus
	inc	d
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00105$
;	genLabel
00107$:
;src/map.c:161: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total map_clear_breath function size at codegen: 14 bytes.
;src/map.c:163: void map_load_stage(const StageData *stage)
;	genLabel
;	genFunction
;	---------------------------------
; Function map_load_stage
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 10 bytes.
_map_load_stage::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -10
	ld	iy, #-10
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:165: g_ctx.block_count = 0;
;	skipping iCode since result will be rematerialized
;	genPlus
	ld	hl, #_g_ctx + 296
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:166: g_ctx.item_count = 0;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 441)
	ld	(hl), #0x00
;src/map.c:167: g_ctx.enemy_count = 0;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 530)
	ld	(hl), #0x00
;src/map.c:168: g_ctx.bg_enemy_count = 0;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 627)
	ld	(hl), #0x00
;src/map.c:169: g_ctx.is_sweep_stage = false;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
	ld	(hl), #0x00
;src/map.c:170: g_ctx.breath_timer = 0;
;	genPlus
	ld	hl, #_g_ctx + 633
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:171: g_ctx.breath_bx = 0xFF;
;	genPlus
	ld	hl, #_g_ctx + 629
;	genPointerSet
	ld	(hl), #0xff
;src/map.c:172: g_ctx.breath_len = 0;
;	genPlus
	ld	hl, #_g_ctx + 630
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:173: g_ctx.breath_range = 2;
;	genPlus
	ld	hl, #_g_ctx + 634
;	genPointerSet
	ld	(hl), #0x02
;src/map.c:174: g_ctx.targets_collected = 0;
;	genPlus
	ld	hl, #_g_ctx + 8
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:175: g_ctx.targets_total = 0;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 9)
	ld	(hl), #0x00
;src/map.c:176: g_ctx.time_left = stage->time_limit ? stage->time_limit : STAGE_TIME_LIMIT;
;	genPlus
	ld	bc, #_g_ctx + 21
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -2 (ix)
	ld	d, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	hl, #4
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
;	genAssign
;	(locations are the same)
;	genCast
;	(locations are the same)
;	genGoto
;	genLabel
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00147$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00146$.
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x2d
;	genLabel
00147$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(bc), a
;src/map.c:177: g_ctx.time_tick = 0;
;	genPlus
	ld	hl, #_g_ctx + 22
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:178: g_ctx.hurry_up  = false;
;	genPlus
	ld	hl, #_g_ctx + 23
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:179: g_ctx.door_open = false;
;	genPlus
	ld	hl, #_g_ctx + 20
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:180: g_ctx.potion_timer = 0;
;	genPlus
	ld	hl, #_g_ctx + 635
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:183: for (uint8_t y = 0; y < PUZZLE_BLOCKS_Y; ++y) {
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), #0x00
;	genLabel
00136$:
;	genCmpLt
	ld	a, -4 (ix)
	sub	a, #0x0c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00102$
;	skipping generated iCode
;src/map.c:184: for (uint8_t x = 0; x < PUZZLE_BLOCKS_X; ++x) {
;	genLeftShift
	ld	a, -4 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, a
;	genPlus
	add	a, #<((_g_ctx + 24))
	ld	-10 (ix), a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 24))
	ld	-9 (ix), a
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genLabel
00133$:
;	genCmpLt
	ld	a, -3 (ix)
	sub	a, #0x10
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00137$
;	skipping generated iCode
;src/map.c:185: g_ctx.grid[y][x] = stage->bg_map[(y * PUZZLE_BLOCKS_X) + x];
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -3 (ix)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	d, #0x00
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-8 (ix), l
	ld	-7 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-5 (ix), a
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genPlus
	add	hl, bc
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -6 (ix)
	ld	d, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 1 iy_dead 0 f_dead 1
	add	hl, de
;	genPointerGet
	ld	a, (hl)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:184: for (uint8_t x = 0; x < PUZZLE_BLOCKS_X; ++x) {
;	genPlus
	inc	-3 (ix)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00133$
;	genLabel
00137$:
;src/map.c:183: for (uint8_t y = 0; y < PUZZLE_BLOCKS_Y; ++y) {
;	genPlus
	inc	-4 (ix)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00136$
;	genLabel
00102$:
;src/map.c:190: const uint8_t *p = stage->spawn_data;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-10 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-9 (ix), a
;src/map.c:191: while (*p != 0xFF) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genLabel
00127$:
;	genPointerGet
;fetchPairLong
	pop	hl
	push	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	inc	a
	jp	z, 00205$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00360$.
;	skipping generated iCode
;src/map.c:192: uint8_t type = *p++;
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-8 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/map.c:193: uint8_t x = *p++;
;	genPointerGet
;fetchPairLong
	ld	-4 (ix), l
	ld	-3 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -4 (ix) -3 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-7 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ex	(sp), hl
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/map.c:194: uint8_t y = *p++;
;	genPointerGet
;fetchPairLong
	pop	hl
	push	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-6 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/map.c:195: uint8_t param = *p++;
;	genPointerGet
;fetchPairLong
	ld	-4 (ix), l
	ld	-3 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -4 (ix) -3 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-5 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ex	(sp), hl
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/map.c:197: if (type == OBJ_PLAYER) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	dec	a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00361$.
	jp	nz, 00125$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00362$.
;	skipping generated iCode
;src/map.c:198: g_ctx.player.bx = x;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 636)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:199: g_ctx.player.by = y;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:200: g_ctx.player.px = (int16_t)x * BLOCK_PIXEL_SIZE;
;	skipping iCode since result will be rematerialized
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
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
	ld	b, #0x04
00363$:
	sla	-4 (ix)
	rl	-3 (ix)
	djnz	00363$
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:201: g_ctx.player.py = (int16_t)y * BLOCK_PIXEL_SIZE;
;	skipping iCode since result will be rematerialized
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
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
	ld	b, #0x04
00364$:
	sla	-4 (ix)
	rl	-3 (ix)
	djnz	00364$
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:202: g_ctx.player.dir = (param == 0) ? DIR_LEFT : DIR_RIGHT;
;	skipping iCode since result will be rematerialized
;	genIfx
	ld	a, -5 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00148$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00148$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x01
;	genLabel
00149$:
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 644)), a
; common peephole 19 loaded (#(_g_ctx + 644)) from a directly instead of using hl.
;src/map.c:203: g_ctx.player.vx = 0;
;	genPlus
	ld	hl, #_g_ctx + 642
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:204: g_ctx.player.vy = 0;
;	genPlus
	ld	hl, #_g_ctx + 643
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:205: g_ctx.player.state = PSTATE_NORMAL;
;	genPlus
	ld	hl, #_g_ctx + 645
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:206: g_ctx.player.is_grounded = true;
;	genPlus
	ld	hl, #_g_ctx + 646
;	genPointerSet
	ld	(hl), #0x01
;	genGoto
	jp	00127$
;	genLabel
00125$:
;src/map.c:207: } else if (type == OBJ_TARGET_ITEM || type == OBJ_STEAM_UP_ITEM) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x02
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00366$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00365$.
	xor	a, a
00366$:
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	ld	c, a
; common peephole 98 removed redundant load from c into a.
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00120$
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00367$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00121$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00368$.
;	skipping generated iCode
;	genLabel
00120$:
;src/map.c:208: if (g_ctx.item_count < MAX_ITEMS) {
;	genPointerGet
	ld	a, (#(_g_ctx + 441) + 0)
;	genCmpLt
	cp	a, #0x18
	jp	nc, 00127$
;	skipping generated iCode
;src/map.c:209: GameItem *it = &g_ctx.items[g_ctx.item_count++];
;	genPlus
	ld	b, a
	inc	b
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 441)
	ld	(hl), b
;	genMult
	ld	e, a
	add	a, a
	add	a, e
	add	a, a
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #<((_g_ctx + 297))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 297))
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	d, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/map.c:210: it->x = x;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(de), a
;src/map.c:211: it->y = y;
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, e
	ld	h, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	inc	hl
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:212: it->type = type;
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, e
	ld	h, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	inc	hl
	inc	hl
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:213: it->amount = param ? param : 1;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #0x0003
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genIfx
	ld	a, -5 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00150$
;	genAssign
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00151$
;	genLabel
00150$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00151$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:214: it->collected = false;
;	genPlus
;fetchPairLong
	ld	hl, #0x0004
	add	hl, de
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:215: it->active = true;
;	genPlus
;fetchPairLong
	ld	hl, #0x0005
	add	hl, de
;	genPointerSet
	ld	(hl), #0x01
;src/map.c:216: if (type == OBJ_TARGET_ITEM) {
;	genIfx
	ld	a, c
	or	a, a
	jp	z, 00127$
;src/map.c:217: g_ctx.targets_total++;
;	genPointerGet
	ld	a, (#(_g_ctx + 9) + 0)
;	genPlus
	inc	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 9)), a
; common peephole 19 loaded (#(_g_ctx + 9)) from a directly instead of using hl.
;	genGoto
	jp	00127$
;	genLabel
00121$:
;src/map.c:226: be->dir = (param & 1) ? DIR_RIGHT : DIR_LEFT;
;	genAnd
	ld	a, -5 (ix)
	and	a, #0x01
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;src/map.c:228: be->kind = (param >> 1) & 3;
;	genRightShift
	ld	a, -5 (ix)
	srl	a
;	genAnd
	and	a, #0x03
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/map.c:220: } else if (type == OBJ_BG_ENEMY) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x09
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00369$.
	jp	nz, 00118$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00370$.
;	skipping generated iCode
;src/map.c:221: g_ctx.is_sweep_stage = true;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 628)
	ld	(hl), #0x01
;src/map.c:222: if (g_ctx.bg_enemy_count < MAX_BG_ENEMIES) {
;	genPointerGet
	ld	a, (#(_g_ctx + 627) + 0)
;	genCmpLt
	cp	a, #0x0c
	jp	nc, 00127$
;	skipping generated iCode
;src/map.c:223: BgEnemy *be = &g_ctx.bg_enemies[g_ctx.bg_enemy_count++];
;	genPlus
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
; common peephole 96c move dec hl before inc d
; common peephole 96b move dec hl before ld d, a
	dec	hl
	ld	d, a
	inc	d
	ld	(hl), d
;	genLeftShift
	add	a, a
	add	a, a
	add	a, a
;	genPlus
	add	a, #<((_g_ctx + 531))
	ld	d, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 531))
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/map.c:224: be->x = x;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-4 (ix), d
	ld	-3 (ix), a
; common peephole 11 loaded lh from da directly instead of going through -4 (ix) -3 (ix).
	ld	l, d
	ld	h, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:225: be->y = y;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	inc	hl
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:226: be->dir = (param & 1) ? DIR_RIGHT : DIR_LEFT;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-6 (ix), l
	ld	-5 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genIfx
	ld	a, b
	or	a, c
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00153$
; common peephole 169xz used double assignment in case of z condition.
; common peephole 159 removed unused label 00152$.
	xor	a, a
00153$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:227: be->state = BGE_WALK;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	inc	hl
	inc	hl
	inc	hl
;	genPointerSet
	ld	(hl), #0x01
;src/map.c:228: be->kind = (param >> 1) & 3;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	bc, #0x0004
	add	hl, bc
;	genPointerSet
	ld	(hl), e
;src/map.c:229: be->timer = (uint8_t)(g_ctx.bg_enemy_count * 3);
;	genPlus
	ld	a, -4 (ix)
	add	a, #0x05
	ld	c, a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	b, a
;	genPointerGet
	ld	a, (#(_g_ctx + 627) + 0)
;	genMult
	ld	e, a
	add	a, a
	add	a, e
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(bc), a
;src/map.c:230: be->combo = 0;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0006
	add	hl, de
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:231: be->fast = false;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0007
	add	hl, de
;	genPointerSet
	ld	(hl), #0x00
;	genGoto
	jp	00127$
;	genLabel
00118$:
;src/map.c:233: } else if (type == OBJ_ENEMY_CRAWL || type == OBJ_ENEMY_HELI || type == OBJ_ENEMY_HOPPER) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x0a
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00372$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00371$.
	xor	a, a
00372$:
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	d, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x06
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00113$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00373$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00113$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00374$.
;	skipping generated iCode
;	genIfx
	ld	a, d
	or	a, a
	jp	z, 00127$
;	genLabel
00113$:
;src/map.c:234: if (type == OBJ_ENEMY_HOPPER) g_ctx.is_sweep_stage = true;
;	genIfx
	ld	a, d
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00110$
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 628)
	ld	(hl), #0x01
;	genLabel
00110$:
;src/map.c:235: if (g_ctx.enemy_count < MAX_ENEMIES) {
;	genPointerGet
	ld	a, (#(_g_ctx + 530) + 0)
;	genCmpLt
	cp	a, #0x08
	jp	nc, 00127$
;	skipping generated iCode
;src/map.c:236: Enemy *e = &g_ctx.enemies[g_ctx.enemy_count++];
;	genPlus
	ld	d, a
	inc	d
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 530)
	ld	(hl), d
;	genMult
	push	de
	ld	e, a
	add	a, a
	add	a, e
	add	a, a
	add	a, a
	sub	a, e
	pop	de
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	add	a, #<((_g_ctx + 442))
	ld	d, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 442))
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/map.c:237: e->type = type;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-4 (ix), d
	ld	-3 (ix), a
; common peephole 11 loaded lh from da directly instead of going through -4 (ix) -3 (ix).
	ld	l, d
	ld	h, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:238: e->x = x;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	inc	hl
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:239: e->y = y;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	inc	hl
	inc	hl
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:240: e->px = 0;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	inc	hl
	inc	hl
	inc	hl
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:241: e->py = 0;
;	genPlus
	ld	a, -4 (ix)
	add	a, #0x04
	ld	l, a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	h, a
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:242: e->vy = 0;
;	genPlus
	ld	a, -4 (ix)
	add	a, #0x05
	ld	l, a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	h, a
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:243: e->dir = (param & 1) ? DIR_RIGHT : DIR_LEFT;
;	genPlus
	ld	a, -4 (ix)
	add	a, #0x06
	ld	-7 (ix), a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	-6 (ix), a
;	genIfx
	ld	a, b
	or	a, c
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00155$
; common peephole 169xz used double assignment in case of z condition.
; common peephole 159 removed unused label 00154$.
	xor	a, a
00155$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/map.c:244: e->crawl_face = (Direction)((param >> 1) & 3);
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	bc, #0x0007
	add	hl, bc
;	genPointerSet
	ld	(hl), e
;src/map.c:245: e->speed = (param >> 3) & 3;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0008
	add	hl, de
;	genRightShift
	ld	a, -5 (ix)
	rrca
	rrca
	rrca
;	genAnd
; common peephole 40a combined redundant ANDs #0x1f and #0x03.
	and	a, #0x3
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
	ld	(hl), a
;src/map.c:246: e->stun_timer = 0;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0009
	add	hl, de
;	genPointerSet
	ld	(hl), #0x00
;src/map.c:247: e->active = true;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x000a
	add	hl, de
;	genPointerSet
	ld	(hl), #0x01
;	genGoto
	jp	00127$
;src/map.c:252: for (uint8_t y = 0; y < PUZZLE_BLOCKS_Y; ++y) {
;	genLabel
00205$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genLabel
00142$:
;	genCmpLt
	ld	a, l
	sub	a, #0x0c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00144$
;	skipping generated iCode
;src/map.c:253: for (uint8_t x = 0; x < PUZZLE_BLOCKS_X; ++x) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLabel
00139$:
;	genCmpLt
	ld	a, h
	sub	a, #0x10
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00143$
;	skipping generated iCode
;src/map.c:254: map_redraw_cell(x, y);
;	genSend
	push	hl
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
	pop	hl
;src/map.c:253: for (uint8_t x = 0; x < PUZZLE_BLOCKS_X; ++x) {
;	genPlus
	inc	h
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00139$
;	genLabel
00143$:
;src/map.c:252: for (uint8_t y = 0; y < PUZZLE_BLOCKS_Y; ++y) {
;	genPlus
	inc	l
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00142$
;	genLabel
00144$:
;src/map.c:257: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total map_load_stage function size at codegen: 5 bytes.
	.area _CODE
	.area _INITIALIZER
__xinit__s_anim_tick:
	.db #0x00	; 0
	.area _CABS (ABS)
