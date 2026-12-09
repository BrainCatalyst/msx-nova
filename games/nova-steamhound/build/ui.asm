;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module ui
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _map_redraw_cell
	.globl _vdp_put_char
	.globl _vdp_write_data
	.globl _ui_print_text
	.globl _ui_print_num
	.globl _ui_init_panel
	.globl _ui_update_status
	.globl _ui_draw_debug_menu
	.globl _ui_erase_debug_menu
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
;src/ui.c:21: void ui_print_text(uint8_t cx, uint8_t cy, const char *str)
;	genLabel
;	genFunction
;	---------------------------------
; Function ui_print_text
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 1 bytes.
_ui_print_text::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -1
	dec	sp
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/ui.c:23: while (*str) {
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, 4 (ix)
	ld	d, 5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00151$:
;	genPointerGet
	ld	a, (de)
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
	jp	z, 00154$
;src/ui.c:24: char ch = *str++;
;	genAssign
;	(locations are the same)
;	genPlus
	inc	de
;src/ui.c:26: if (ch >= 'a' && ch <= 'z') ch -= 32;
;	genCmpLt
	cp	a, #0x61
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00102$
;	skipping generated iCode
;	genCmpGt
	cp	a, #0x7b
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00102$
;	skipping generated iCode
;	genCast
;	(locations are the same)
;	genMinus
	add	a, #0xe0
;	genLabel
00102$:
;src/ui.c:27: if (ch >= 'A' && ch <= 'Z') {
;	genCmpLt
	cp	a, #0x41
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00148$
;	skipping generated iCode
;	genCmpGt
	cp	a, #0x5b
;	skipping generated iCode
;src/ui.c:28: tile = TILE_FONT_BASE + (ch - '@');
;	genAssign
;	(locations are the same)
;	genGoto
;	genLabel
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00149$
; common peephole 79 removed jp by using inverse jump logic
00148$:
;src/ui.c:29: } else if (ch >= '0' && ch <= '9') {
;	genCmpLt
	cp	a, #0x30
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00144$
;	skipping generated iCode
;	genCmpGt
	cp	a, #0x3a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00144$
;	skipping generated iCode
;src/ui.c:30: tile = 0x60 + (ch - '0');
;	genCast
;	(locations are the same)
;	genPlus
	add	a, #0x30
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00144$:
;src/ui.c:31: } else if (ch == ':') {
;	genCmpEq
	cp	a, #0x3a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00325$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00141$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00326$.
;	skipping generated iCode
;src/ui.c:32: tile = 0x5B;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x5b
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00141$:
;src/ui.c:33: } else if (ch == '/') {
;	genCmpEq
	cp	a, #0x2f
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00327$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00138$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00328$.
;	skipping generated iCode
;src/ui.c:34: tile = 0x5C;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x5c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00138$:
;src/ui.c:35: } else if (ch == '-') {
;	genCmpEq
	cp	a, #0x2d
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00329$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00135$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00330$.
;	skipping generated iCode
;src/ui.c:36: tile = 0x5D;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x5d
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00135$:
;src/ui.c:37: } else if (ch == '!') {
;	genCmpEq
	cp	a, #0x21
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00331$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00132$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00332$.
;	skipping generated iCode
;src/ui.c:38: tile = 0x5E;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x5e
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00132$:
;src/ui.c:39: } else if (ch == '.') {
;	genCmpEq
	cp	a, #0x2e
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00333$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00129$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00334$.
;	skipping generated iCode
;src/ui.c:40: tile = TILE_MAP_DOT;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x6b
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00129$:
;src/ui.c:41: } else if (ch == '*') {
;	genCmpEq
	cp	a, #0x2a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00335$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00126$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00336$.
;	skipping generated iCode
;src/ui.c:42: tile = TILE_MAP_TREASURE;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x6a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00126$:
;src/ui.c:43: } else if (ch == '>') {
;	genCmpEq
	cp	a, #0x3e
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00337$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00123$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00338$.
;	skipping generated iCode
;src/ui.c:44: tile = TILE_MAP_CURSOR;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x6c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00123$:
;src/ui.c:45: } else if (ch == '@') {
;	genCmpEq
	cp	a, #0x40
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00339$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00120$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00340$.
;	skipping generated iCode
;src/ui.c:46: tile = TILE_LIFE_ICON;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x3e
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00120$:
;src/ui.c:47: } else if (ch == '_') {
;	genCmpEq
	cp	a, #0x5f
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00341$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00117$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00342$.
;	skipping generated iCode
;src/ui.c:48: tile = TILE_SLOT_DASH;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x3f
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00117$:
;src/ui.c:49: } else if (ch == '#') {
;	genCmpEq
	cp	a, #0x23
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00343$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00114$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00344$.
;	skipping generated iCode
;src/ui.c:50: tile = TILE_BRICK_H;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x3a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00114$:
;src/ui.c:51: } else if (ch == '|') {
;	genCmpEq
	cp	a, #0x7c
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00345$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00111$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00346$.
;	skipping generated iCode
;src/ui.c:52: tile = TILE_BRICK_V;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x3b
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00111$:
;src/ui.c:53: } else if (ch == '[') {
;	genCmpEq
	cp	a, #0x5b
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00347$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00108$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00348$.
;	skipping generated iCode
;src/ui.c:54: tile = TILE_BRICK_L;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x3c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00149$
;	genLabel
00108$:
;src/ui.c:55: } else if (ch == ']') {
;	genCmpEq
	cp	a, #0x5d
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00349$.
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00350$.
;	skipping generated iCode
;src/ui.c:56: tile = TILE_BRICK_R;
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;src/ui.c:58: tile = TILE_EMPTY; /* Space */
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x3d
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00149$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00105$.
	xor	a, a
00149$:
;src/ui.c:60: vdp_put_char(cx++, cy, tile);
;	genAssign
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	b, c
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	inc	c
;	genIpush
	push	bc
	push	de
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
	pop	de
	pop	bc
;	genGoto
	jp	00151$
;	genLabel
00154$:
;src/ui.c:62: }
;	genEndFunction
;	adjustStack by 1
	inc	sp
	pop	ix
	pop	hl
;	adjustStack by 2
	pop	af
	jp	(hl)
;	Total ui_print_text function size at codegen: 6 bytes.
;src/ui.c:64: void ui_print_num(uint8_t cx, uint8_t cy, uint16_t num, uint8_t digits)
;	genLabel
;	genFunction
;	---------------------------------
; Function ui_print_num
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 12 bytes.
_ui_print_num::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -12
	ld	iy, #-12
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/ui.c:67: for (int8_t i = digits - 1; i >= 0; --i) {
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, 6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMinus
	dec	c
;	skipping iCode since result will be rematerialized
;	genLabel
00103$:
;	genCmpLt
	bit	7, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00101$
;	skipping generated iCode
;src/ui.c:68: buf[i] = '0' + (num % 10);
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	d, #0x00
;	genMove_o size 2 result type 2 source type 8 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	hl, #0
	add	hl, sp
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, 4 (ix)
	ld	h, 5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
	push	hl
	push	bc
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x000a
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	__moduint
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
	pop	hl
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genPlus
	add	a, #0x30
;	genPointerSet
	push	hl
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	pop	hl
;src/ui.c:69: num /= 10;
;	genSend
	push	bc
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x000a
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	__divuint
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	4 (ix), e
	ld	5 (ix), d
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/ui.c:67: for (int8_t i = digits - 1; i >= 0; --i) {
;	genMinus
	dec	c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00103$
;	genLabel
00101$:
;src/ui.c:71: buf[digits] = '\0';
;	skipping iCode since result will be rematerialized
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
	ld	e, 6 (ix)
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	d, #0x00
;	genMove_o size 2 result type 2 source type 8 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	hl, #0
	add	hl, sp
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), l
	ld	-3 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -4 (ix) -3 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x00
;src/ui.c:72: ui_print_text(cx, cy, buf);
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 8 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0
	add	hl, sp
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_ui_print_text
;	genLabel
; common peephole 159 removed unused label 00105$.
;src/ui.c:73: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	pop	hl
;	adjustStack by 3
	pop	af
	inc	sp
	jp	(hl)
;	Total ui_print_num function size at codegen: 8 bytes.
;src/ui.c:75: static void ui_draw_lives(uint8_t lives)
;	genLabel
;	genFunction
;	---------------------------------
; Function ui_draw_lives
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_ui_draw_lives:
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/ui.c:78: for (uint8_t i = 0; i < 7; ++i) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genLabel
00103$:
;	genCmpLt
;	skipping generated iCode
;src/ui.c:79: uint8_t cx = 7 + i;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, b
	cp	a, #0x07
	ret	nc
; common peephole 161 replaced jump by return.
; common peephole 107 removed load from b into a by replacing sub with cp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #0x07
	ld	e, a
;src/ui.c:80: vdp_put_char(cx, 1, (i < lives) ? TILE_LIFE_ICON : TILE_EMPTY);
;	genCmpLt
	ld	a, b
	sub	a, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00107$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x3e
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00108$
;	genLabel
00107$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
;	genLabel
00108$:
;	genCast
;	(locations are the same)
;	genIpush
	push	bc
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, #0x01
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
	pop	bc
;src/ui.c:78: for (uint8_t i = 0; i < 7; ++i) {
;	genPlus
	inc	b
;	genGoto
;	genLabel
; common peephole 159 removed unused label 00105$.
;src/ui.c:82: }
;	genEndFunction
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00103$
; common peephole 152 removed unused ret.
;	Total ui_draw_lives function size at codegen: 1 bytes.
;src/ui.c:84: static void ui_sync_life_icon_color(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function ui_sync_life_icon_color
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 8 bytes.
_ui_sync_life_icon_color:
	call	___sdcc_enter_ix
;	adjustStack by -8
	ld	hl, #-8
	add	hl, sp
	ld	sp, hl
;src/ui.c:87: uint8_t c = g_ctx.hard_mode ? 0x91 : 0x31; /* NORA: Light Red, NOVA: Light Green */
;	genAddrOf
	ld	hl, #_g_ctx+2
;	genPointerGet
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	c, #0x91
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00108$
; common peephole 159 removed unused label 00107$.
	ld	c, #0x31
; common peephole 170z used double assignment in case of Z condition.
00108$:
;	genCast
;	(locations are the same)
;src/ui.c:88: for (uint8_t r = 0; r < 8; ++r) col_buf[r] = c;
;	genAddrOf
	ld	hl, #0
	add	hl, sp
	ex	de, hl
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genLabel
00103$:
;	genCmpLt
	ld	a, b
	sub	a, #0x08
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00101$
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, b
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	h, #0x00
	add	hl, de
;	genPointerSet
	ld	(hl), c
;	genPlus
	inc	b
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00103$
;	genLabel
00101$:
;src/ui.c:89: vdp_write_data(VRAM_COLOR_TABLE + ((uint16_t)TILE_LIFE_ICON * 8), col_buf, 8);
;	genCast
;	(locations are the same)
;	genIpush
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #0x0008
	push	hl
;	genIpush
	push	de
;	genIpush
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x21f0
	push	hl
;	genCall
	call	_vdp_write_data
;	adjustStack by 6
;	genLabel
; common peephole 159 removed unused label 00105$.
;src/ui.c:90: }
;	genEndFunction
; common peephole 133 removed redundant pop af.
; common peephole 133 removed redundant pop af.
; common peephole 133 removed redundant pop af.
	ld	sp,ix
	pop	ix
	ret
;	Total ui_sync_life_icon_color function size at codegen: 5 bytes.
;src/ui.c:92: void ui_init_panel(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function ui_init_panel
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_ui_init_panel::
;src/ui.c:95: ui_sync_life_icon_color();
;	genCall
	call	_ui_sync_life_icon_color
;src/ui.c:96: ui_print_text(1,  0, "STAGE 01");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_0
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genCall
	call	_ui_print_text
;src/ui.c:97: ui_print_text(15, 0, "SCORE 00000");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_1
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0f
;	genCall
	call	_ui_print_text
;src/ui.c:98: ui_print_text(1,  1, "REST  ");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_2
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a,#0x01
	ld	l,a
; common peephole 103 loaded value in a first and used it next
;	genCall
	call	_ui_print_text
;src/ui.c:99: ui_draw_lives(g_ctx.lives);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 7) + 0)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_ui_draw_lives
;src/ui.c:100: ui_print_text(15, 1, "TIME  045");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_3
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x01
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0f
;	genCall
	call	_ui_print_text
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/ui.c:101: }
;	genEndFunction
	ret
;	Total ui_init_panel function size at codegen: 1 bytes.
___str_0:
	.ascii "STAGE 01"
	.db 0x00
___str_1:
	.ascii "SCORE 00000"
	.db 0x00
___str_2:
	.ascii "REST  "
	.db 0x00
___str_3:
	.ascii "TIME  045"
	.db 0x00
;src/ui.c:103: void ui_update_status(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function ui_update_status
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_ui_update_status::
;src/ui.c:106: ui_sync_life_icon_color();
;	genCall
	call	_ui_sync_life_icon_color
;src/ui.c:107: ui_print_num(7, 0, g_ctx.current_stage, 2);
;	genAddrOf
	ld	bc, #_g_ctx+0
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 1
;	_moveFrom_tpair_()
	ld	e, (hl)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genIpush
	push	bc
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x02
	push	af
	inc	sp
;	genIpush
	push	de
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_ui_print_num
	pop	bc
;src/ui.c:108: ui_print_text(10, 0, g_ctx.hard_mode ? "NORA" : "NOVA");
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 2
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through e.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00106$
;	genAddrOf
	ld	de, #___str_4+0
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00107$
;	genLabel
00106$:
;	genAddrOf
	ld	de, #___str_5+0
;	genLabel
00107$:
;	genCast
;	(locations are the same)
;	genIpush
	push	bc
	push	de
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0a
;	genCall
	call	_ui_print_text
;src/ui.c:111: ui_print_num(21, 0, g_ctx.score, 5);
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	genIpush
; common peephole 51a eliminated dead pop/push bc pair.
	ld	hl, (#_g_ctx + 3)
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x05
	push	af
	inc	sp
;	genIpush
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x15
;	genCall
	call	_ui_print_num
;src/ui.c:114: ui_draw_lives(g_ctx.lives);
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	genSend
; common peephole 51a eliminated dead pop/push bc pair.
	ld	a, (#_g_ctx + 7)
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_ui_draw_lives
	pop	bc
;src/ui.c:117: if (g_ctx.hurry_up) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 23
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through e.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
;src/ui.c:118: ui_print_text(15, 1, "HURRY!");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
	push	bc
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_6
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x01
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0f
;	genCall
	call	_ui_print_text
	pop	bc
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00103$
;	genLabel
00102$:
;src/ui.c:120: ui_print_text(15, 1, "TIME  ");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
	push	bc
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_7
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x01
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0f
;	genCall
	call	_ui_print_text
	pop	bc
;	genLabel
00103$:
;src/ui.c:122: ui_print_num(21, 1, g_ctx.time_left, 3);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 21
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
	push	af
	inc	sp
;	genIpush
	push	bc
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x01
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x15
;	genCall
	call	_ui_print_num
;	genLabel
; common peephole 159 removed unused label 00104$.
;src/ui.c:123: }
;	genEndFunction
	ret
;	Total ui_update_status function size at codegen: 13 bytes.
___str_4:
	.ascii "NORA"
	.db 0x00
___str_5:
	.ascii "NOVA"
	.db 0x00
___str_6:
	.ascii "HURRY!"
	.db 0x00
___str_7:
	.ascii "TIME  "
	.db 0x00
;src/ui.c:125: void ui_draw_debug_menu(uint8_t stage_sel, uint8_t sound_track)
;	genLabel
;	genFunction
;	---------------------------------
; Function ui_draw_debug_menu
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 2 bytes.
_ui_draw_debug_menu::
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
;src/ui.c:128: ui_print_text(3,  9, "--------------------------");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_8
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x09
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_ui_print_text
;src/ui.c:129: ui_print_text(3, 10, " DEBUG MODE  " __DATE__ "  ");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_9
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0a
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_ui_print_text
;src/ui.c:130: ui_print_text(3, 11, " L/R  : STAGE 01-16  :    ");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_10
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0b
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_ui_print_text
;src/ui.c:131: ui_print_text(3, 12, " M    : CHARA        :    ");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_11
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0c
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_ui_print_text
;src/ui.c:132: ui_print_text(3, 13, " L    : ADD LIVES    :    ");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_12
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0d
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_ui_print_text
;src/ui.c:133: ui_print_text(3, 14, " S    : SOUND TEST   :    ");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_13
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0e
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_ui_print_text
;src/ui.c:134: ui_print_text(3, 15, " SPACE: GO / ESC: RESUME  ");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_14
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0f
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_ui_print_text
;src/ui.c:135: ui_print_text(3, 16, "--------------------------");
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #___str_8
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x10
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_ui_print_text
;src/ui.c:138: ui_print_num(26, 11, stage_sel, 2);
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
	push	af
	inc	sp
;	genIpush
	push	bc
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0b
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x1a
;	genCall
	call	_ui_print_num
;src/ui.c:139: ui_print_text(25, 12, g_ctx.hard_mode ? "NORA" : "NOVA");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 2
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00103$
;	genAddrOf
	ld	bc, #___str_15+0
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00104$
;	genLabel
00103$:
;	genAddrOf
	ld	bc, #___str_16+0
;	genLabel
00104$:
;	genCast
;	(locations are the same)
;	genIpush
	push	bc
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0c
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x19
;	genCall
	call	_ui_print_text
;src/ui.c:140: ui_print_num(27, 13, g_ctx.lives, 1);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 7
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genIpush
	push	bc
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0d
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x1b
;	genCall
	call	_ui_print_num
;src/ui.c:141: ui_print_num(27, 14, sound_track, 1);
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genIpush
	push	bc
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0e
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x1b
;	genCall
	call	_ui_print_num
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/ui.c:142: }
;	genEndFunction
;	adjustStack by 2
	pop	af
	pop	ix
	ret
;	Total ui_draw_debug_menu function size at codegen: 10 bytes.
___str_8:
	.ascii "--------------------------"
	.db 0x00
___str_9:
	.ascii " DEBUG MODE  Dec  9 2026  "
	.db 0x00
___str_10:
	.ascii " L/R  : STAGE 01-16  :    "
	.db 0x00
___str_11:
	.ascii " M    : CHARA        :    "
	.db 0x00
___str_12:
	.ascii " L    : ADD LIVES    :    "
	.db 0x00
___str_13:
	.ascii " S    : SOUND TEST   :    "
	.db 0x00
___str_14:
	.ascii " SPACE: GO / ESC: RESUME  "
	.db 0x00
___str_15:
	.ascii "NORA"
	.db 0x00
___str_16:
	.ascii "NOVA"
	.db 0x00
;src/ui.c:144: void ui_erase_debug_menu(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function ui_erase_debug_menu
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_ui_erase_debug_menu::
;src/ui.c:146: for (uint8_t cy = 9; cy <= 16; ++cy) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x09
;	genLabel
00109$:
;	genCmpGt
	ld	a, #0x10
	sub	a, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00102$
;	skipping generated iCode
;src/ui.c:147: for (uint8_t cx = 3; cx <= 28; ++cx) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x03
;	genLabel
00106$:
;	genCmpGt
	ld	a, #0x1c
	sub	a, h
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00110$
;	skipping generated iCode
;src/ui.c:148: vdp_put_char(cx, cy, TILE_EMPTY);
;	genIpush
	push	hl
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
	pop	hl
;src/ui.c:147: for (uint8_t cx = 3; cx <= 28; ++cx) {
;	genPlus
	inc	h
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00106$
;	genLabel
00110$:
;src/ui.c:146: for (uint8_t cy = 9; cy <= 16; ++cy) {
;	genPlus
	inc	l
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00109$
;	genLabel
00102$:
;src/ui.c:151: for (uint8_t y = 4; y <= 9; ++y) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x04
;	genLabel
00115$:
;	genCmpGt
	ld	a, #0x09
	sub	a, l
	ret	c
; common peephole 161 replaced jump by return.
;	skipping generated iCode
;src/ui.c:152: for (uint8_t x = 1; x <= 14; ++x) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x01
;	genLabel
00112$:
;	genCmpGt
	ld	a, #0x0e
	sub	a, h
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00116$
;	skipping generated iCode
;src/ui.c:153: map_redraw_cell(x, y);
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
;src/ui.c:152: for (uint8_t x = 1; x <= 14; ++x) {
;	genPlus
	inc	h
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00112$
;	genLabel
00116$:
;src/ui.c:151: for (uint8_t y = 4; y <= 9; ++y) {
;	genPlus
	inc	l
;	genGoto
;	genLabel
; common peephole 159 removed unused label 00117$.
;src/ui.c:156: }
;	genEndFunction
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00115$
; common peephole 152 removed unused ret.
;	Total ui_erase_debug_menu function size at codegen: 1 bytes.
	.area _CODE
	.area _INITIALIZER
	.area _CABS (ABS)
