;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module player
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _sound_play_se
	.globl _ui_update_status
	.globl _map_clear_breath
	.globl _map_redraw_cell
	.globl _map_is_wall
	.globl _map_is_solid
	.globl _msx_snsmat
	.globl _msx_get_trigger
	.globl _msx_get_stick
	.globl _player_update_input_wire
	.globl _player_update_vertical_gravity
	.globl _player_update_horizontal_push
	.globl _player_render_sprites
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_player_update_input_wire_s_prev_jump_10002_68:
	.ds 1
_player_update_input_wire_s_prev_breath_10003_69:
	.ds 1
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_s_prev_down:
	.ds 1
_s_prev_trig_a:
	.ds 1
_s_prev_trig_b:
	.ds 1
_s_anim_tick:
	.ds 1
_s_brake_timer:
	.ds 1
_s_is_moving:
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
;src/player.c:61: static bool s_prev_jump = false;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 19 loaded (#_player_update_input_wire_s_prev_jump_10002_68) from a directly instead of using hl.
;src/player.c:67: static bool s_prev_breath = false;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_player_update_input_wire_s_prev_jump_10002_68), a
; common peephole 94a' reused constant #0 in a.
	ld	hl, #_player_update_input_wire_s_prev_breath_10003_69
	ld	(hl), a
;--------------------------------------------------------
; Home
;--------------------------------------------------------
	.area _HOME
	.area _HOME
;--------------------------------------------------------
; code
;--------------------------------------------------------
	.area _CODE
;src/player.c:22: static uint8_t read_stick(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function read_stick
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_read_stick:
;src/player.c:24: uint8_t res = msx_get_stick(0); /* 0 = Cursor keys */
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genCall
	call	_msx_get_stick
;	adjustStack by 1
	inc	sp
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:25: if (res == STICK_IDLE) {
;	genIfx
	inc	l
	dec	l
	ret	nz
; common peephole 161 replaced jump by return.
;src/player.c:26: res = msx_get_stick(1);     /* 1 = Joystick 1 */
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genCall
	call	_msx_get_stick
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
; common peephole 159 removed unused label 00102$.
;src/player.c:28: return res;
;	genRet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
; common peephole 159 removed unused label 00103$.
;src/player.c:29: }
;	genEndFunction
	ret
;	Total read_stick function size at codegen: 1 bytes.
;src/player.c:31: static bool read_trigger_a(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function read_trigger_a
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_read_trigger_a:
;src/player.c:34: if (msx_get_trigger(0) != 0) return true;
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	ret
; common peephole 160 replaced jump by return.
;	genLabel
00102$:
;src/player.c:35: if (msx_get_trigger(1) != 0) return true;
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
;src/player.c:36: return false;
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x01
	ret	nz
; common peephole 161 replaced jump by return.
; common peephole 169xz used double assignment in case of z condition.
; common peephole 159 removed unused label 00104$.
	xor	a, a
; common peephole 159 removed unused label 00105$.
;src/player.c:37: }
;	genEndFunction
	ret
;	Total read_trigger_a function size at codegen: 1 bytes.
;src/player.c:39: static bool read_trigger_b(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function read_trigger_b
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_read_trigger_b:
;src/player.c:42: if (msx_get_trigger(3) != 0) return true;
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	ret
; common peephole 160 replaced jump by return.
;	genLabel
00102$:
;src/player.c:44: if ((msx_snsmat(4) & 0x04) == 0) return true;
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
	inc	sp
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
	bit	2, l
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00123$.
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00124$.
;	skipping generated iCode
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
;src/player.c:45: return false;
;	genRet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x01
	ret	z
; common peephole 161 replaced jump by return.
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00104$.
	xor	a, a
; common peephole 159 removed unused label 00105$.
;src/player.c:46: }
;	genEndFunction
	ret
;	Total read_trigger_b function size at codegen: 4 bytes.
;src/player.c:49: void player_update_input_wire(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function player_update_input_wire
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 20 bytes.
_player_update_input_wire::
	call	___sdcc_enter_ix
;	adjustStack by -20
	ld	hl, #-20
	add	hl, sp
	ld	sp, hl
;src/player.c:51: uint8_t stick = read_stick();
;	genCall
	call	_read_stick
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:52: bool raw_trig_a = read_trigger_a(); /* Space / Button A */
;	genCall
	call	_read_trigger_a
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:54: s_prev_trig_a = raw_trig_a;
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_trig_a
	ld	(hl), b
;src/player.c:56: bool raw_trig_b = read_trigger_b(); /* Button B / M key */
;	genCall
	push	bc
	call	_read_trigger_b
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	af
	ld	b, a
;src/player.c:58: s_prev_trig_b = raw_trig_b;
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_trig_b
	ld	(hl), c
;src/player.c:60: bool is_z = ((msx_snsmat(5) & 0x80) == 0); /* 'Z' key (Row 5, Bit 7) */
;	genIpush
	push	bc
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x05
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
;	genCast
;	(locations are the same)
;	genAnd
	and	a, #0x80
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genNot
	sub	a, #0x01
	ld	a, #0x00
	rla
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/player.c:62: bool raw_jump = raw_trig_a; /* Space / Button A */
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-18 (ix), b
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/player.c:63: bool jump_pressed = (raw_jump && !s_prev_jump);
;	genIfx
	bit	0, b
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00159$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_player_update_input_wire_s_prev_jump_10002_68
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00160$
;	genLabel
00159$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00161$
;	genLabel
00160$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00161$:
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-17 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/player.c:64: s_prev_jump = raw_jump;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -18 (ix)
	ld	(#_player_update_input_wire_s_prev_jump_10002_68), a
; common peephole 19 loaded (#_player_update_input_wire_s_prev_jump_10002_68) from a directly instead of using hl.
;src/player.c:66: bool raw_breath = (is_z || raw_trig_b); /* Z / Button B / M */
;	genIfx
	bit	0, e
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00163$
;	genIfx
	bit	0, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00163$
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00164$
;	genLabel
00163$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x01
;	genLabel
00164$:
;	genAssign
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:68: bool breath_pressed = (raw_breath && !s_prev_breath);
;	genIfx
	bit	0, b
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00165$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_player_update_input_wire_s_prev_breath_10003_69
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00166$
;	genLabel
00165$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00167$
;	genLabel
00166$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00167$:
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:69: s_prev_breath = raw_breath;
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_player_update_input_wire_s_prev_breath_10003_69
	ld	(hl), c
;src/player.c:71: bool is_down = (stick == STICK_DOWN);
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x05
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00532$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00531$.
	xor	a, a
00532$:
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#_s_prev_down), a
; common peephole 19 loaded (#_s_prev_down) from a directly instead of using hl.
;src/player.c:78: if (breath_pressed && g_ctx.player.state == PSTATE_NORMAL) {
;	genIfx
	bit	0, -1 (ix)
	jp	z, 00131$
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 645)
;	genIfx
	or	a, a
	jp	nz, 00131$
;src/player.c:79: if (g_ctx.breath_timer > 0) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#(_g_ctx + 633) + 0)
;	genIfx
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
;src/player.c:80: map_clear_breath();
;	genCall
	call	_map_clear_breath
;	genLabel
00102$:
;src/player.c:82: int8_t d = (g_ctx.player.dir == DIR_RIGHT) ? 1 : -1;
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 644) + 0)
;	genCmpEq
	cp	a, #0x01
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00533$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00171$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00534$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00172$
;	genLabel
00171$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0xff
;	genLabel
00172$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-16 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:83: uint8_t origin_bx = (uint8_t)((g_ctx.player.px + ((d > 0) ? 12 : 3)) / BLOCK_PIXEL_SIZE);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 638
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-1 (ix), a
;	genCmpGt
	xor	a, a
	sub	a, -16 (ix)
	jp	po, 00535$
	xor	a, #0x80
00535$:
	jp	p, 00173$
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0x0c
	ld	-5 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00174$
;	genLabel
00173$:
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0x03
	ld	-5 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genLabel
00174$:
;	genCast
;	(locations are the same)
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -2 (ix)
	ld	d, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -6 (ix)
	ld	h, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00175$
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x000f
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genLabel
00175$:
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00536$:
	sra	-1 (ix)
	rr	-2 (ix)
	djnz	00536$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-15 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:84: uint8_t ty = g_ctx.player.by;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 637 into a directly instead of using hl.
	ld	a, (#_g_ctx + 637)
	ld	-14 (ix), a
;src/player.c:85: g_ctx.breath_bx = 0xFF;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 629)
	ld	(hl), #0xff
;src/player.c:86: g_ctx.breath_len = 0;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
	ld	(hl), #0x00
;src/player.c:87: g_ctx.breath_by = ty;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:88: g_ctx.breath_dir = g_ctx.player.dir;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#(_g_ctx + 644) + 0)
	ld	-1 (ix), a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 632)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:90: for (uint8_t step = 0; step <= g_ctx.breath_range; ++step) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x00
;	genLabel
00149$:
;	genPointerGet
;	_moveFrom_tpair_()
;	genCmpGt
; common peephole 9 loaded a from (hl) directly instead of going through c.
; common peephole 18 loaded 634 into a directly instead of using hl.
	ld	a, (#_g_ctx + 634)
	sub	a, -2 (ix)
	jp	c, 00127$
;	skipping generated iCode
;src/player.c:91: int8_t tx = (int8_t)origin_bx + (int8_t)(d * step);
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -15 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMult
	ld	e, -2 (ix)
	ld	h, -16 (ix)
	ld	l, #0x00
	ld	d, l
	ld	b, #0x08
00537$:
	add	hl, hl
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00538$
	add	hl, de
00538$:
	djnz	00537$
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	ld	a, -3 (ix)
	add	a, -1 (ix)
	ld	-1 (ix), a
;src/player.c:92: bool hit_self_or_origin = (step == 0);
;	genNot
	ld	a, -2 (ix)
	sub	a, #0x01
	ld	a, #0x00
	rla
	ld	-13 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/player.c:94: if (tx < 0 || tx >= PUZZLE_BLOCKS_X || map_is_wall((uint8_t)tx, ty)) {
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-12 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:93: if (!hit_self_or_origin) {
;	genIfx
	bit	0, -13 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00257$
;src/player.c:94: if (tx < 0 || tx >= PUZZLE_BLOCKS_X || map_is_wall((uint8_t)tx, ty)) {
;	genCmpLt
	bit	7, -1 (ix)
	jp	nz, 00127$
;	skipping generated iCode
;	genCmpLt
	ld	a, -1 (ix)
	xor	a, #0x80
	sub	a, #0x90
	jp	nc, 00127$
;	skipping generated iCode
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
	jp	nz, 00127$
;src/player.c:97: if (step == 1) g_ctx.breath_bx = (uint8_t)tx;
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	dec	a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00539$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00108$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00540$.
;	skipping generated iCode
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 629)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00108$:
;src/player.c:98: g_ctx.breath_len = step;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 630)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:99: g_ctx.breath_timer = 8;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 633)
	ld	(hl), #0x08
;src/player.c:100: map_redraw_cell((uint8_t)tx, ty);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/player.c:104: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genLabel
00257$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00143$:
;	genPointerGet
	ld	hl, #_g_ctx + 627
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a,-1 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
	jp	nc, 00120$
;	skipping generated iCode
;src/player.c:105: BgEnemy *be = &g_ctx.bg_enemies[i];
;	genLeftShift
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-3 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #(_g_ctx + 531)
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-11 (ix), a
	ld	a, -3 (ix)
	ld	-10 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:106: if (be->state == BGE_WALK && be->y == ty &&
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0003
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -11 (ix)
	ld	h, -10 (ix)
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
	ld	c, (hl)
;	genCmpEq
	dec	c
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00541$.
	jp	nz, 00144$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00542$.
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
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
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -14 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00543$.
	jp	nz, 00144$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00544$.
;	skipping generated iCode
;src/player.c:107: (hit_self_or_origin ? (be->x == origin_bx || be->x == g_ctx.player.bx) : (be->x == (uint8_t)tx))) {
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -11 (ix)
	ld	-7 (ix), a
	ld	a, -10 (ix)
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genIfx
	bit	0, -13 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00176$
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -15 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00179$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00545$.
;	skipping generated iCode
;	genPointerGet
	ld	a, (#(_g_ctx + 636) + 0)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00179$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00546$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00177$
; common peephole 83 jumped to 00177$ directly instead of via 00180$.
;	genLabel
00179$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
; common peephole 159 removed unused label 00180$.
;	genCast
;	(locations are the same)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00177$
;	genLabel
00176$:
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -12 (ix)
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00548$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00547$.
	xor	a, a
00548$:
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genLabel
00177$:
;	genIfx
	or	a, a
	jp	z, 00144$
;src/player.c:108: if (be->kind == 2) {
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0004
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-5 (ix), l
	ld	-4 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -5 (ix) -4 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
	cp	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00549$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00114$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00550$.
;	skipping generated iCode
;src/player.c:110: if (!g_ctx.hard_mode) {
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 2 into a directly instead of using hl.
	ld	a, (#_g_ctx + 2)
	ld	-3 (ix), a
;	genIfx
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00112$
;src/player.c:111: be->kind = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/player.c:112: be->dir = g_ctx.player.dir;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#(_g_ctx + 644) + 0)
	ld	-5 (ix), a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:113: g_ctx.score += 100;
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 3)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-11 (ix), a
	ld	a, -3 (ix)
	ld	-10 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0064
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
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 3)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:114: ui_update_status();
;	genCall
	call	_ui_update_status
;	genLabel
00112$:
;src/player.c:116: sound_play_se(SE_PUSH_BLOCK);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_sound_play_se
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00115$
;	genLabel
00114$:
;src/player.c:118: be->state = BGE_TRAPPED;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x02
; common peephole 177b bubbled down push
	push	hl
;src/player.c:119: be->timer = 240;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0005
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), l
	ld	-3 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -4 (ix) -3 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0xf0
;src/player.c:120: be->fast = false;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0007
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -11 (ix)
	ld	h, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), l
	ld	-3 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -4 (ix) -3 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;	genLabel
00115$:
;src/player.c:122: map_redraw_cell(be->x, be->y);
;	genPointerGet
;fetchPairLong
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;	genLabel
00144$:
;src/player.c:104: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genPlus
	inc	-1 (ix)
;	genGoto
	jp	00143$
;	genLabel
00120$:
;src/player.c:126: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00146$:
;	genPointerGet
	ld	hl, #_g_ctx + 530
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a,-1 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
	jp	nc, 00150$
;	skipping generated iCode
;src/player.c:127: Enemy *e = &g_ctx.enemies[i];
;	genMult
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	sub	a, c
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #(_g_ctx + 442)
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -3 (ix)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-8 (ix), l
	ld	-7 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -8 (ix)
	ld	-5 (ix), a
	ld	a, -7 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:128: if (e->active && e->y == ty &&
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
	ld	-7 (ix), a
	ld	a, -4 (ix)
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	de, #0x000a
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genIfx
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00147$
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
	ld	-7 (ix), a
	ld	a, -4 (ix)
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -14 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00551$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00147$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00552$.
;	skipping generated iCode
;src/player.c:129: (hit_self_or_origin ? (e->x == origin_bx || e->x == g_ctx.player.bx) : (e->x == (uint8_t)tx))) {
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
	ld	-7 (ix), a
	ld	a, -4 (ix)
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genIfx
	bit	0, -13 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00181$
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -15 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00184$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00553$.
;	skipping generated iCode
;	genPointerGet
	ld	a, (#(_g_ctx + 636) + 0)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00184$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00554$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00185$
;	genLabel
00184$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00185$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00182$
;	genLabel
00181$:
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -12 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -3 (ix)
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00556$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00555$.
	xor	a, a
00556$:
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genLabel
00182$:
;	genIfx
	ld	a, -3 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00147$
;src/player.c:130: e->stun_timer = 150;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0009
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-7 (ix), l
	ld	-6 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -7 (ix) -6 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x96
;	genLabel
00147$:
;src/player.c:126: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	genPlus
	inc	-1 (ix)
;	genGoto
	jp	00146$
;	genLabel
00150$:
;src/player.c:90: for (uint8_t step = 0; step <= g_ctx.breath_range; ++step) {
;	genPlus
	inc	-2 (ix)
;	genGoto
	jp	00149$
;src/player.c:134: if (g_ctx.breath_timer > 0 || breath_pressed) {
;	genLabel
00127$:
;src/player.c:135: sound_play_se(SE_SWITCH);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genCall
	call	_sound_play_se
;	genLabel
00131$:
;src/player.c:140: if (jump_pressed && g_ctx.player.is_grounded && g_ctx.player.state == PSTATE_NORMAL) {
;	genIfx
	bit	0, -17 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00134$
;	skipping iCode since result will be rematerialized
;	genPlus
	ld	bc, #_g_ctx + 646
;	genPointerGet
	ld	a, (bc)
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through e.
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00134$
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 645)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00134$
;src/player.c:141: g_ctx.player.vy = JUMP_IMPULSE;
;	genPlus
	ld	hl, #_g_ctx + 643
;	genPointerSet
	ld	(hl), #0xf5
;src/player.c:142: g_ctx.player.is_grounded = false;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
	ld	(bc), a
;src/player.c:143: sound_play_se(SE_JUMP);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genCall
	call	_sound_play_se
;	genLabel
00134$:
;src/player.c:147: if (!raw_jump && !g_ctx.player.is_grounded && g_ctx.player.vy < -3 && g_ctx.player.state == PSTATE_NORMAL) {
;	genIfx
	bit	0, -18 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00151$
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 646
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00151$
;	genPlus
	ld	bc, #_g_ctx + 643
;	genPointerGet
	ld	a, (bc)
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
; common peephole 9 loaded a from a directly instead of going through e.
; common peephole 0a removed redundant load from a into a.
	xor	a, #0x80
	sub	a, #0x7d
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00151$
;	skipping generated iCode
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 645)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00151$
;src/player.c:148: g_ctx.player.vy = -3;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0xfd
	ld	(bc), a
;	genLabel
00151$:
;src/player.c:150: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total player_update_input_wire function size at codegen: 38 bytes.
;src/player.c:153: void player_update_vertical_gravity(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function player_update_vertical_gravity
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 7 bytes.
_player_update_vertical_gravity::
	call	___sdcc_enter_ix
;	adjustStack by -7
	ld	hl, #-7
	add	hl, sp
	ld	sp, hl
;src/player.c:155: if (g_ctx.player.state != PSTATE_NORMAL) return;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 645 into a directly instead of using hl.
	ld	a, (#_g_ctx + 645)
;	genIfx
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
;	genRet
;	genLabel
	jp	nz, 00135$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00102$.
;src/player.c:158: if (!g_ctx.player.is_grounded) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 646)
;	_moveFrom_tpair_()
;src/player.c:159: g_ctx.player.vy += GRAVITY_ACCEL;
;	skipping iCode since result will be rematerialized
;src/player.c:158: if (!g_ctx.player.is_grounded) {
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00106$
;src/player.c:159: g_ctx.player.vy += GRAVITY_ACCEL;
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#(_g_ctx + 643) + 0)
	ld	-1 (ix), a
;	genPlus
	inc	-1 (ix)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 643)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:160: if (g_ctx.player.vy > MAX_FALL_SPEED) g_ctx.player.vy = MAX_FALL_SPEED;
;	genCmpGt
	ld	a, #0x06
	sub	a, -1 (ix)
	jp	po, 00301$
	xor	a, #0x80
00301$:
	jp	p, 00106$
;	skipping generated iCode
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 643)
	ld	(hl), #0x06
;	genLabel
00106$:
;src/player.c:163: int16_t next_py = g_ctx.player.py + g_ctx.player.vy;
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 640)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-1 (ix), a
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#(_g_ctx + 643) + 0)
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -7 (ix).
	ld	-7 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), a
	rlca
	sbc	a, a
	ld	-3 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-6 (ix), a
	ld	a, -1 (ix)
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -4 (ix)
	ld	d, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:167: uint8_t check_by = (uint8_t)((uint16_t)(next_py + 15) >> 4);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:168: uint8_t check_bx_l = (uint8_t)((uint16_t)(g_ctx.player.px + 2) >> 4);
;	skipping iCode since result will be rematerialized
;src/player.c:165: if (g_ctx.player.vy > 0) {
;	genCmpGt
	xor	a, a
	sub	a, -7 (ix)
	jp	po, 00302$
	xor	a, #0x80
00302$:
	jp	p, 00133$
;	skipping generated iCode
;src/player.c:167: uint8_t check_by = (uint8_t)((uint16_t)(next_py + 15) >> 4);
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x000f
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), l
	ld	-5 (ix), h
; common peephole 11 loaded ca from lh directly instead of going through -6 (ix) -5 (ix).
	ld	c, l
	ld	a, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00303$:
	srl	a
	rr	c
	djnz	00303$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:168: uint8_t check_bx_l = (uint8_t)((uint16_t)(g_ctx.player.px + 2) >> 4);
;	genPointerGet
	ld	hl, (#(_g_ctx + 638) + 0)
;	genCast
;	(locations are the same)
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	e, l
	ld	d, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	inc	de
	inc	de
;	genCast
;	(locations are the same)
;	genRightShift
;fetchPairLong
	ld	b, #0x04
00304$:
	srl	d
	rr	e
	djnz	00304$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:169: uint8_t check_bx_r = (uint8_t)((uint16_t)(g_ctx.player.px + 13) >> 4);
;	genPlus
	push	de
;fetchPairLong
	ld	de, #0x000d
	add	hl, de
	pop	de
;	genCast
;	(locations are the same)
;	genRightShift
;fetchPairLong
	ld	b, #0x04
00305$:
	srl	h
	rr	l
	djnz	00305$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	b, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/player.c:171: if (check_by >= PUZZLE_BLOCKS_Y) {
;	genCmpLt
	ld	a, c
	sub	a, #0x0c
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00120$
;	skipping generated iCode
;src/player.c:173: g_ctx.player.py = (int16_t)(PUZZLE_BLOCKS_Y - 1) * BLOCK_PIXEL_SIZE;
;	genPointerSet
;fetchPairLong
	ld	hl, #0x00b0
	ld	((_g_ctx + 640)), hl
;src/player.c:174: g_ctx.player.vy = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 643)
	ld	(hl), #0x00
;src/player.c:175: g_ctx.player.is_grounded = true;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 646)
	ld	(hl), #0x01
;	genGoto
	jp	00134$
;	genLabel
00120$:
;src/player.c:176: } else if (map_is_solid(check_bx_l, check_by) || map_is_solid(check_bx_r, check_by)) {
;	genSend
	push	bc
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
;	genIfx
	bit	0, e
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00115$
;	genSend
	push	bc
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
;	genIfx
	bit	0, e
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00116$
;	genLabel
00115$:
;src/player.c:177: int16_t surf_py = (int16_t)check_by * BLOCK_PIXEL_SIZE;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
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
;src/player.c:178: if (check_by >= 3 && check_by <= 9 && (check_by & 1)) {
;	genCmpLt
	ld	a, c
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00108$
;	skipping generated iCode
;	genCmpGt
	ld	a, #0x09
	sub	a, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00108$
;	skipping generated iCode
;	genAnd
	bit	0, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00108$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00306$.
;	skipping generated iCode
;src/player.c:179: surf_py += 8;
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
00108$:
;src/player.c:182: if ((g_ctx.player.py + 15) < surf_py && (next_py + 15) >= surf_py) {
;	genPointerGet
	ld	hl, (#(_g_ctx + 640) + 0)
;	genCast
;	(locations are the same)
;	genPlus
;fetchPairLong
	ld	bc, #0x000f
	add	hl, bc
;	genCast
;	(locations are the same)
;	genCmpLt
	ld	a, l
	sub	a, e
	ld	a, h
	sbc	a, d
	jp	po, 00307$
	xor	a, #0x80
00307$:
	jp	p, 00112$
;	skipping generated iCode
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCmpLt
	ld	a, -6 (ix)
; common peephole 14 loaded -6 (ix) into a directly instead of going through c.
	ld	b, -5 (ix)
	sub	a, e
	ld	a, b
	sbc	a, d
	jp	po, 00308$
	xor	a, #0x80
00308$:
	jp	m, 00112$
;	skipping generated iCode
;src/player.c:183: g_ctx.player.py = surf_py - 16;
;	genCast
;	(locations are the same)
;	genMinus
	ld	a, e
	add	a, #0xf0
	ld	l, a
	ld	a, d
	adc	a, #0xff
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	h, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
	ld	((_g_ctx + 640)), hl
;src/player.c:184: g_ctx.player.vy = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 643)
	ld	(hl), #0x00
;src/player.c:185: g_ctx.player.is_grounded = true;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 646)
	ld	(hl), #0x01
;	genGoto
	jp	00134$
;	genLabel
00112$:
;src/player.c:187: g_ctx.player.py = next_py;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 640)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:188: g_ctx.player.is_grounded = false;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 646)
	ld	(hl), #0x00
;	genGoto
	jp	00134$
;	genLabel
00116$:
;src/player.c:191: g_ctx.player.py = next_py;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 640)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:192: g_ctx.player.is_grounded = false;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 646)
	ld	(hl), #0x00
;	genGoto
	jp	00134$
;	genLabel
00133$:
;src/player.c:194: } else if (g_ctx.player.vy < 0) {
;	genCmpLt
	bit	7, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00130$
;	skipping generated iCode
;src/player.c:196: if (next_py < 8) {
;	genCmpLt
	ld	a, -2 (ix)
	sub	a, #0x08
	ld	a, -1 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00123$
;	skipping generated iCode
;src/player.c:197: g_ctx.player.py = 8;
;	genPointerSet
;fetchPairLong
	ld	hl, #0x0008
	ld	((_g_ctx + 640)), hl
;src/player.c:198: g_ctx.player.vy = 0;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 643)
	ld	(hl), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00124$
;	genLabel
00123$:
;src/player.c:200: g_ctx.player.py = next_py;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 640)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00124$:
;src/player.c:202: g_ctx.player.is_grounded = false;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 646)
	ld	(hl), #0x00
;	genGoto
	jp	00134$
;	genLabel
00130$:
;src/player.c:205: uint8_t check_by = (g_ctx.player.py + 16) / BLOCK_PIXEL_SIZE;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0010
	add	hl, de
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	c, l
	ld	e, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, h
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00137$
;	skipping generated iCode
;	genPlus
	ld	a, -6 (ix)
	add	a, #0x1f
	ld	c, a
	ld	a, -5 (ix)
	adc	a, #0x00
	ld	e, a
;	genLabel
00137$:
;	genRightShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00309$:
	sra	e
	rr	c
	djnz	00309$
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), c
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:206: uint8_t check_bx_l = (g_ctx.player.px + 2) / BLOCK_PIXEL_SIZE;
;	genPointerGet
	ld	hl, (#(_g_ctx + 638) + 0)
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), l
	ld	-5 (ix), h
; common peephole 11 loaded cb from lh directly instead of going through -6 (ix) -5 (ix).
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 69 incremented in hl instead of bc.
	inc	hl
; common peephole 69 incremented in hl instead of bc.
	inc	hl
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 1 removed dead load from l into c.
	ld	b,h
; common peephole 104 removed redundant load from bc into hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, b
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00138$
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0011
	add	hl, de
;	genLabel
00138$:
;	genRightShift
;fetchPairLong
	ld	b, #0x04
00310$:
	sra	h
	rr	l
	djnz	00310$
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:207: uint8_t check_bx_r = (g_ctx.player.px + 13) / BLOCK_PIXEL_SIZE;
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x000d
	add	hl, de
;	genAssign
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, h
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00139$
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x001c
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genLabel
00139$:
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00311$:
	sra	-1 (ix)
	rr	-2 (ix)
	djnz	00311$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:209: if (check_by < PUZZLE_BLOCKS_Y && !map_is_solid(check_bx_l, check_by) && !map_is_solid(check_bx_r, check_by)) {
;	genCmpLt
	ld	a, -4 (ix)
	sub	a, #0x0c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00134$
;	skipping generated iCode
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0, -2 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00134$
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_solid
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00134$
;src/player.c:210: g_ctx.player.is_grounded = false;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 646)
	ld	(hl), #0x00
;src/player.c:211: g_ctx.player.vy = 1;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 643)
	ld	(hl), #0x01
;	genLabel
00134$:
;src/player.c:215: g_ctx.player.by = (g_ctx.player.py + 4) / BLOCK_PIXEL_SIZE;
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 640)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-1 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-6 (ix), a
	ld	a, -1 (ix)
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0004
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00140$
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0013
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genLabel
00140$:
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00312$:
	sra	-1 (ix)
	rr	-2 (ix)
	djnz	00312$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 637)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00135$:
;src/player.c:216: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total player_update_vertical_gravity function size at codegen: 26 bytes.
;src/player.c:224: void player_update_horizontal_push(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function player_update_horizontal_push
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 7 bytes.
_player_update_horizontal_push::
	call	___sdcc_enter_ix
;	adjustStack by -7
	ld	hl, #-7
	add	hl, sp
	ld	sp, hl
;src/player.c:226: if (g_ctx.player.state != PSTATE_NORMAL) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 645 into a directly instead of using hl.
	ld	a, (#_g_ctx + 645)
;	genIfx
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
;src/player.c:227: s_is_moving = false;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_is_moving), a
; common peephole 19 loaded (#_s_is_moving) from a directly instead of using hl.
;src/player.c:228: return;
;	genRet
	jp	00129$
;	genLabel
00102$:
;src/player.c:231: uint8_t stick = read_stick();
;	genCall
	call	_read_stick
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:232: int8_t move_dir = 0;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x00
;src/player.c:236: if (g_ctx.player.dir == DIR_RIGHT && g_ctx.player.is_grounded && s_is_moving) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;src/player.c:234: if (stick == STICK_LEFT || stick == STICK_UP_LEFT || stick == STICK_DN_LEFT) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00115$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00269$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x08
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00115$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00270$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x06
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00271$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00116$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00272$.
;	skipping generated iCode
;	genLabel
00115$:
;src/player.c:235: move_dir = -1;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0xff
;src/player.c:236: if (g_ctx.player.dir == DIR_RIGHT && g_ctx.player.is_grounded && s_is_moving) {
;	genPointerGet
	ld	a, (#(_g_ctx + 644) + 0)
;	genCmpEq
	cp	a, #0x01
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00273$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00104$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00274$.
;	skipping generated iCode
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 646)
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00104$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_is_moving
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00104$
;src/player.c:237: s_brake_timer = 6;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_brake_timer
	ld	(hl), #0x06
;	genLabel
00104$:
;src/player.c:239: g_ctx.player.dir = DIR_LEFT;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 644)
	ld	(hl), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00117$
;	genLabel
00116$:
;src/player.c:240: } else if (stick == STICK_RIGHT || stick == STICK_UP_RIGHT || stick == STICK_DN_RIGHT) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00111$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00275$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00111$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00276$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x04
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00277$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00117$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00278$.
;	skipping generated iCode
;	genLabel
00111$:
;src/player.c:241: move_dir = 1;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), #0x01
;src/player.c:242: if (g_ctx.player.dir == DIR_LEFT && g_ctx.player.is_grounded && s_is_moving) {
;	genPointerGet
	ld	a, (#(_g_ctx + 644) + 0)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00108$
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 646)
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00108$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_is_moving
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00108$
;src/player.c:243: s_brake_timer = 6;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_brake_timer
	ld	(hl), #0x06
;	genLabel
00108$:
;src/player.c:245: g_ctx.player.dir = DIR_RIGHT;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 644)
	ld	(hl), #0x01
;	genLabel
00117$:
;src/player.c:248: s_is_moving = (move_dir != 0);
;	genNot
	ld	a, -3 (ix)
	sub	a, #0x01
	ld	a, #0x00
	rla
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genNot
	xor	a, #0x01
	ld	(#_s_is_moving), a
; common peephole 19 loaded (#_s_is_moving) from a directly instead of using hl.
;src/player.c:250: if (move_dir == 0) return;
;	genIfx
	ld	a, -3 (ix)
	or	a, a
;	genRet
;	genLabel
	jp	z, 00129$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00121$.
;src/player.c:252: int16_t next_px = g_ctx.player.px + (move_dir * WALK_SPEED);
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 638)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-1 (ix), a
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), a
	rlca
	sbc	a, a
	ld	-4 (ix), a
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
	ld	-7 (ix), a
	ld	a, -4 (ix)
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sla	-7 (ix)
	rl	-6 (ix)
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-5 (ix), a
	ld	a, -1 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	pop	de
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-5 (ix), a
	ld	a, -1 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:253: if (next_px < 0) next_px = 0;
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
	ld	-2 (ix), a
	ld	a, -4 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	bit	7, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00123$
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	-5 (ix), a
	ld	-4 (ix), a
;	genLabel
00123$:
;src/player.c:254: if (next_px > (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE) next_px = (PUZZLE_BLOCKS_X - 1) * BLOCK_PIXEL_SIZE;
;	genCmpGt
	ld	a, #0xf0
	cp	a, -5 (ix)
	ld	a, #0x00
	sbc	a, -4 (ix)
	jp	po, 00280$
	xor	a, #0x80
00280$:
	jp	p, 00125$
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0xf0
	ld	-4 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genLabel
00125$:
;src/player.c:256: uint8_t check_bx = (move_dir > 0) ? (uint8_t)((uint16_t)(next_px + 15) >> 4) : (uint8_t)((uint16_t)next_px >> 4);
;	genCmpGt
	xor	a, a
	sub	a, -3 (ix)
	jp	po, 00281$
	xor	a, #0x80
00281$:
	jp	p, 00131$
;	skipping generated iCode
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	pop	bc
	push	bc
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;fetchPairLong
	ld	hl, #0x000f
	add	hl, bc
;	genCast
;	(locations are the same)
;	genRightShift
;fetchPairLong
	ld	b, #0x04
00282$:
	srl	h
	rr	l
	djnz	00282$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00132$
;	genLabel
00131$:
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -5 (ix)
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genRightShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00283$:
	srl	a
	rr	c
	djnz	00283$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00132$:
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:257: uint8_t check_by_top = (uint8_t)((uint16_t)(g_ctx.player.py + 2) >> 4);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, (#_g_ctx + 640)
;	genCast
;	(locations are the same)
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	e, l
	ld	d, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	inc	de
	inc	de
;	genCast
;	(locations are the same)
;	genRightShift
;fetchPairLong
	ld	b, #0x04
00284$:
	srl	d
	rr	e
	djnz	00284$
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:258: uint8_t check_by_bot = (uint8_t)((uint16_t)(g_ctx.player.py + 14) >> 4);
;	genPlus
;fetchPairLong
	ld	bc, #0x000e
	add	hl, bc
;	genCast
;	(locations are the same)
;	genRightShift
;fetchPairLong
	ld	b, #0x04
00285$:
	srl	h
	rr	l
	djnz	00285$
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-2 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/player.c:260: if (!map_is_wall(check_bx, check_by_top) && !map_is_wall(check_bx, check_by_bot)) {
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00127$
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_is_wall
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00127$
;src/player.c:261: g_ctx.player.px = next_px;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 638)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00127$:
;src/player.c:264: g_ctx.player.bx = (uint8_t)((uint16_t)(g_ctx.player.px + 8) >> 4);
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 638)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-1 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0008
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	(locations are the same)
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00286$:
	srl	-1 (ix)
	rr	-2 (ix)
	djnz	00286$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 636)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;	genLabel
00129$:
;src/player.c:265: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total player_update_horizontal_push function size at codegen: 20 bytes.
;src/player.c:267: void player_render_sprites(SpriteAttr *out_sprites, uint8_t *inout_count)
;	genLabel
;	genFunction
;	---------------------------------
; Function player_render_sprites
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 10 bytes.
_player_render_sprites::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -10
	ld	iy, #-10
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:269: uint8_t idx = *inout_count;
;	genPointerGet
;fetchPairLong
	ld	-4 (ix), e
	ld	-3 (ix), d
; common peephole 11 loaded lh from ed directly instead of going through -4 (ix) -3 (ix).
; common peephole 157 used ex to load de into hl.
	ex	de, hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;src/player.c:270: if (idx >= 30) return;
;	genCmpLt
; common peephole 33 loaded a from a instead of going through -10 (ix).
	ld	-10 (ix), a
; common peephole 0a removed redundant load from a into a.
	sub	a, #0x1e
;	skipping generated iCode
;	genRet
;	genLabel
	jp	nc, 00122$
; common peephole 80 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00102$.
;src/player.c:272: s_anim_tick++;
;	genPlus
	ld	hl, #_s_anim_tick
	inc	(hl)
;src/player.c:273: if (s_brake_timer > 0) {
;	genIfx
	ld	a, (_s_brake_timer+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00104$
;src/player.c:274: s_brake_timer--;
;	genMinus
;	Shift into pair
	ld	hl, #_s_brake_timer
	dec	(hl)
;	genLabel
00104$:
;src/player.c:277: uint8_t sx = (uint8_t)g_ctx.player.px;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 638 into a directly instead of using hl.
	ld	a, (#_g_ctx + 638)
	ld	-9 (ix), a
;src/player.c:278: uint8_t sy = (uint8_t)g_ctx.player.py - 1; /* TMS9918 Y offset is -1 */
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 640 into a directly instead of using hl.
	ld	a, (#_g_ctx + 640)
;	genCast
;	(locations are the same)
;	genMinus
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
; common peephole 155c turned add into dec.
	dec	a
	ld	-8 (ix), a
;src/player.c:280: bool right = (g_ctx.player.dir == DIR_RIGHT);
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 644 into a directly instead of using hl.
	ld	a, (#_g_ctx + 644)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	dec	a
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00372$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00371$.
	xor	a, a
00372$:
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-7 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:285: if (!g_ctx.player.is_grounded) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 646 into a directly instead of using hl.
	ld	a, (#_g_ctx + 646)
	ld	-5 (ix), a
;	genIfx
	bit	0, -5 (ix)
	jp	nz, 00118$
;src/player.c:286: if (g_ctx.player.vy < -3) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 643 into a directly instead of using hl.
	ld	a, (#_g_ctx + 643)
;	genCmpLt
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	xor	a, #0x80
	sub	a, #0x7d
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00109$
;	skipping generated iCode
;src/player.c:287: pattern = right ? SPRITE_PAT_DOG_JUMP_R(1) : SPRITE_PAT_DOG_JUMP_L(1);
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00124$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x44
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00125$
;	genLabel
00124$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x54
;	genLabel
00125$:
;	genAssign
;	(locations are the same)
;src/player.c:288: acc_pat = right ? SPRITE_PAT_ACC_JUMP_R_1  : SPRITE_PAT_ACC_JUMP_L_1;
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00126$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0xac
;	genGoto
	jp	00119$
; common peephole 83 jumped to 00119$ directly instead of via 00127$.
;	genLabel
00126$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0xb0
;	genLabel
; common peephole 159 removed unused label 00127$.
;	genCast
;	(locations are the same)
;	genGoto
	jp	00119$
;	genLabel
00109$:
;src/player.c:289: } else if (g_ctx.player.vy > 3) {
;	genCmpGt
	ld	a, #0x03
	sub	a, -5 (ix)
	jp	po, 00373$
	xor	a, #0x80
00373$:
	jp	p, 00106$
;	skipping generated iCode
;src/player.c:290: pattern = right ? SPRITE_PAT_DOG_JUMP_R(3) : SPRITE_PAT_DOG_JUMP_L(3);
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00128$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x4c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00129$
;	genLabel
00128$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x5c
;	genLabel
00129$:
;	genAssign
;	(locations are the same)
;src/player.c:291: acc_pat = right ? SPRITE_PAT_DOG_ACCENT_R  : SPRITE_PAT_DOG_ACCENT_L;
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00130$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0x94
;	genGoto
	jp	00119$
; common peephole 83 jumped to 00119$ directly instead of via 00131$.
;	genLabel
00130$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0x98
;	genLabel
; common peephole 159 removed unused label 00131$.
;	genCast
;	(locations are the same)
;	genGoto
	jp	00119$
;	genLabel
00106$:
;src/player.c:293: pattern = right ? SPRITE_PAT_DOG_JUMP_R(2) : SPRITE_PAT_DOG_JUMP_L(2);
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00132$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x48
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00133$
;	genLabel
00132$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x58
;	genLabel
00133$:
;	genAssign
;	(locations are the same)
;src/player.c:294: acc_pat = right ? SPRITE_PAT_ACC_JUMP_R_1  : SPRITE_PAT_ACC_JUMP_L_1;
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00134$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0xac
;	genGoto
	jp	00119$
; common peephole 83 jumped to 00119$ directly instead of via 00135$.
;	genLabel
00134$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0xb0
;	genLabel
; common peephole 159 removed unused label 00135$.
;	genCast
;	(locations are the same)
;	genGoto
	jp	00119$
;	genLabel
00118$:
;src/player.c:296: } else if (s_brake_timer > 0) {
;	genIfx
	ld	a, (_s_brake_timer+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00115$
;src/player.c:297: uint8_t bf = (s_brake_timer > 3) ? 1 : 2;
;	genCmpGt
	ld	a, #0x03
; common peephole 54 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_brake_timer
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00136$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x01
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00137$
;	genLabel
00136$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x02
;	genLabel
00137$:
;	genCast
;	(locations are the same)
;src/player.c:298: pattern = right ? SPRITE_PAT_DOG_BRAKE_R(bf) : SPRITE_PAT_DOG_BRAKE_L(bf);
;	genCast
;	(locations are the same)
;	genAnd
	ld	a, -5 (ix)
	and	a, #0x03
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLeftShift
	sla	-5 (ix)
	sla	-5 (ix)
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00138$
;	genPlus
	ld	a, -5 (ix)
	add	a, #0x60
	ld	-5 (ix), a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00139$
;	genLabel
00138$:
;	genPlus
	ld	a, -5 (ix)
	add	a, #0x70
	ld	-5 (ix), a
;	genLabel
00139$:
;	genAssign
;	(locations are the same)
;src/player.c:299: acc_pat = right ? SPRITE_PAT_ACC_BRAKE_R     : SPRITE_PAT_ACC_BRAKE_L;
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00140$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0xb4
;	genGoto
	jp	00119$
; common peephole 83 jumped to 00119$ directly instead of via 00141$.
;	genLabel
00140$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0xb8
;	genLabel
; common peephole 159 removed unused label 00141$.
;	genCast
;	(locations are the same)
;	genGoto
	jp	00119$
;	genLabel
00115$:
;src/player.c:301: uint8_t df = (s_anim_tick / 4) & 3;
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_anim_tick+0)
	ld	-6 (ix), a
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x00
;src/player.c:300: } else if (s_is_moving) {
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_is_moving
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00112$
;src/player.c:301: uint8_t df = (s_anim_tick / 4) & 3;
;	genAssign
;	(locations are the same)
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sra	-5 (ix)
	rr	-6 (ix)
	sra	-5 (ix)
	rr	-6 (ix)
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	and	a, #0x03
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:302: pattern = right ? SPRITE_PAT_DOG_DRIVE_R(df) : SPRITE_PAT_DOG_DRIVE_L(df);
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -6 (ix).
	ld	-6 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	and	a, #0x03
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLeftShift
	sla	-5 (ix)
	sla	-5 (ix)
;	genIfx
	bit	0, -7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00143$
;	genPlus
	ld	a, -5 (ix)
	add	a, #0x20
	ld	-5 (ix), a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00144$
;	genLabel
00143$:
;	genPlus
	ld	a, -5 (ix)
	add	a, #0x30
	ld	-5 (ix), a
;	genLabel
00144$:
;	genAssign
;	(locations are the same)
;src/player.c:303: acc_pat = (df == 1)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	dec	a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00374$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00145$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00375$.
;	skipping generated iCode
;src/player.c:304: ? (right ? SPRITE_PAT_ACC_RUN_R_1 : SPRITE_PAT_ACC_RUN_L_1)
;	genIfx
	bit	0, -7 (ix)
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	e, #0xa4
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00148$
; common peephole 159 removed unused label 00147$.
	ld	e, #0xa8
; common peephole 171z used double assignment in case of z condition.
00148$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), e
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00119$
; common peephole 83 jumped to 00119$ directly instead of via 00146$.
;	genLabel
00145$:
;src/player.c:305: : (right ? SPRITE_PAT_DOG_ACCENT_R : SPRITE_PAT_DOG_ACCENT_L);
;	genIfx
	bit	0, -7 (ix)
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x94
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00150$
; common peephole 159 removed unused label 00149$.
	ld	a, #0x98
; common peephole 168z used double assignment in case of z condition.
00150$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
; common peephole 159 removed unused label 00146$.
;	genCast
;	(locations are the same)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00119$
;	genLabel
00112$:
;src/player.c:307: uint8_t idf = (s_anim_tick / 16) & 3;
;	genAssign
;	(locations are the same)
;	genRightShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x04
00376$:
	sra	-5 (ix)
	rr	-6 (ix)
	djnz	00376$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	and	a, #0x03
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:308: pattern = right ? SPRITE_PAT_DOG_IDLE_R(idf) : SPRITE_PAT_DOG_IDLE_L(idf);
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -6 (ix).
	ld	-6 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	and	a, #0x03
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLeftShift
; common peephole 33 loaded a from a instead of going through -5 (ix).
	ld	-5 (ix), a
; common peephole 0a removed redundant load from a into a.
	add	a, a
	add	a, a
;	genIfx
	bit	0, -7 (ix)
;	genAssign
;	(locations are the same)
;	genGoto
;	genLabel
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00153$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00152$.
;	genPlus
	add	a, #0x10
;	genLabel
00153$:
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/player.c:309: acc_pat = (idf == 3)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00377$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00154$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00378$.
;	skipping generated iCode
;src/player.c:310: ? (right ? SPRITE_PAT_ACC_IDLE_R_3 : SPRITE_PAT_ACC_IDLE_L_3)
;	genIfx
	bit	0, -7 (ix)
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	e, #0xbc
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00157$
; common peephole 159 removed unused label 00156$.
	ld	e, #0xc0
; common peephole 171z used double assignment in case of z condition.
00157$:
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00155$
;	genLabel
00154$:
;src/player.c:311: : (right ? SPRITE_PAT_DOG_ACCENT_R : SPRITE_PAT_DOG_ACCENT_L);
;	genIfx
	bit	0, -7 (ix)
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	c, #0x94
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00159$
; common peephole 159 removed unused label 00158$.
	ld	c, #0x98
; common peephole 170z used double assignment in case of Z condition.
00159$:
;	genCast
;	(locations are the same)
;	genLabel
00155$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), c
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00119$:
;src/player.c:317: out_sprites[idx].x = sx;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -2 (ix)
	ld	d, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 1 iy_dead 0 f_dead 1
	add	hl, de
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	c, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	inc	bc
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -9 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(bc), a
;src/player.c:318: out_sprites[idx].y = sy;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:319: out_sprites[idx].pattern = acc_pat;
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	c, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	inc	bc
	inc	bc
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/player.c:320: out_sprites[idx].color = COLOR_WHITE;
;	genPlus
; common peephole 96b move inc hl before ld (bc), a
	inc	hl
; common peephole 96b move inc hl before ld (bc), a
	inc	hl
; common peephole 96b move inc hl before ld (bc), a
	inc	hl
	ld	(bc), a
;	genPointerSet
	ld	(hl), #0x0f
;src/player.c:321: idx++;
;	genPlus
	ld	c, -10 (ix)
	inc	c
;src/player.c:324: out_sprites[idx].x = sx;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -2 (ix)
	ld	d, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 1 iy_dead 0 f_dead 1
	add	hl, de
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	e, l
	ld	d, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	inc	de
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -9 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(de), a
;src/player.c:325: out_sprites[idx].y = sy;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/player.c:326: out_sprites[idx].pattern = pattern;
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	e, l
	ld	d, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	inc	de
	inc	de
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(de), a
;src/player.c:327: out_sprites[idx].color = g_ctx.hard_mode ? COLOR_LIGHT_RED : COLOR_LIGHT_GREEN;
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	inc	de
	inc	de
	inc	de
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 2
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through l.
	bit	0, (hl)
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x09
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00161$
; common peephole 159 removed unused label 00160$.
	ld	a, #0x03
; common peephole 168z used double assignment in case of z condition.
00161$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(de), a
;src/player.c:328: idx++;
;	genPlus
	inc	c
;src/player.c:331: *inout_count = idx;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), c
;	genLabel
00122$:
;src/player.c:332: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total player_render_sprites function size at codegen: 23 bytes.
	.area _CODE
	.area _INITIALIZER
__xinit__s_prev_down:
	.db #0x00	;  0
__xinit__s_prev_trig_a:
	.db #0x00	;  0
__xinit__s_prev_trig_b:
	.db #0x00	;  0
__xinit__s_anim_tick:
	.db #0x00	; 0
__xinit__s_brake_timer:
	.db #0x00	; 0
__xinit__s_is_moving:
	.db #0x00	;  0
	.area _CABS (ABS)
