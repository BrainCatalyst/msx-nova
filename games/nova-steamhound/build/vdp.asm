;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module vdp
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _vdp_fill
	.globl _vdp_write_data
	.globl _g_screen_buf
	.globl _vdp_set_register
	.globl _vdp_init_screen2
	.globl _vdp_wait_vsync
	.globl _vdp_put_char
	.globl _vdp_put_block
	.globl _vdp_flush_screen
	.globl _vdp_update_sprites
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
_vdp_port_addr	=	0x0099
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_g_screen_buf::
	.ds 768
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_s_dirty_min_y:
	.ds 1
_s_dirty_max_y:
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
;src/vdp.c:18: void vdp_set_register(uint8_t reg, uint8_t val)
;	genLabel
;	genFunction
;	---------------------------------
; Function vdp_set_register
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_vdp_set_register::
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/vdp.c:20: if (reg < 8) {
;	genCmpLt
	ld	a, e
	sub	a, #0x08
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00102$
;	skipping generated iCode
;src/vdp.c:21: VDP_REGS_MIRROR[reg] = val;
;	genPlus
;fetchPairLong
	ld	hl, #0xf3df
	ld	d, #0x00
	add	hl, de
;	genPointerSet
	ld	(hl), c
;	genLabel
00102$:
;src/vdp.c:23: __asm di __endasm;
;	genInline
;	genInline
	di	
;src/vdp.c:24: vdp_port_addr = val;
;	genAssign
	ld	a, c
	out	(_vdp_port_addr), a
;src/vdp.c:28: __endasm;
;	genInline
;	genInline
	nop
	nop
;src/vdp.c:29: vdp_port_addr = (uint8_t)(reg | 0x80);
;	genOr
	ld	a, e
	or	a, #0x80
;	genMove_o size 1 result type 5 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	out	(_vdp_port_addr), a
;src/vdp.c:30: __asm ei __endasm;
;	genInline
;	genInline
	ei	
;	genLabel
; common peephole 159 removed unused label 00103$.
;src/vdp.c:31: }
;	genEndFunction
	ret
;	Total vdp_set_register function size at codegen: 1 bytes.
;src/vdp.c:33: void vdp_init_screen2(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function vdp_init_screen2
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_vdp_init_screen2::
;src/vdp.c:36: vdp_set_register(0, 0x02); /* Mode Bit 3 = 1 */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x02
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genCall
	call	_vdp_set_register
;src/vdp.c:37: vdp_set_register(1, 0xA2); /* 16K VRAM, Display OFF, VSYNC Int, 16x16 Sprites */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0xa2
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genCall
	call	_vdp_set_register
;src/vdp.c:38: vdp_set_register(2, 0x06); /* Name Table: 0x1800 */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x06
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genCall
	call	_vdp_set_register
;src/vdp.c:39: vdp_set_register(3, 0xFF); /* Color Table: 0x2000 (3 banks) */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0xff
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x03
;	genCall
	call	_vdp_set_register
;src/vdp.c:40: vdp_set_register(4, 0x03); /* Pattern Generator: 0x0000 (3 banks) */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x03
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
;	genCall
	call	_vdp_set_register
;src/vdp.c:41: vdp_set_register(5, 0x36); /* Sprite Attribute Table: 0x1B00 */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x36
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x05
;	genCall
	call	_vdp_set_register
;src/vdp.c:42: vdp_set_register(6, 0x07); /* Sprite Generator Table: 0x3800 */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x07
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_vdp_set_register
;src/vdp.c:43: vdp_set_register(7, 0x01); /* Backdrop: Color 1 (Black) */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x01
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_vdp_set_register
;src/vdp.c:46: for (uint16_t i = 0; i < 768; ++i) {
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	bc, #0x0000
;	genLabel
00103$:
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 1 removed dead load from c into e.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
; common peephole 9 loaded a from b directly instead of going through d.
	ld	a, b
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00101$
;	skipping generated iCode
;src/vdp.c:47: g_screen_buf[i] = 0x00;
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_screen_buf
	add	hl, bc
;	genPointerSet
	ld	(hl), #0x00
;src/vdp.c:46: for (uint16_t i = 0; i < 768; ++i) {
;	genPlus
	inc	bc
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00103$
;	genLabel
00101$:
;src/vdp.c:49: s_dirty_min_y = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_dirty_min_y), a
; common peephole 19 loaded (#_s_dirty_min_y) from a directly instead of using hl.
;src/vdp.c:50: s_dirty_max_y = SCREEN_CHARS_Y - 1;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_dirty_max_y
	ld	(hl), #0x17
;src/vdp.c:51: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/vdp.c:54: vdp_fill(VRAM_SPRITE_ATTR_TABLE, 208, 128);
;	genIpush
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x0080
	push	hl
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0xd0
	push	af
	inc	sp
;	genIpush
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x1b00
	push	hl
;	genCall
	call	_vdp_fill
;	adjustStack by 5
	pop	af
	pop	af
	inc	sp
;	genLabel
; common peephole 159 removed unused label 00105$.
;src/vdp.c:55: }
;	genEndFunction
	ret
;	Total vdp_init_screen2 function size at codegen: 1 bytes.
;src/vdp.c:57: void vdp_wait_vsync(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function vdp_wait_vsync
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_vdp_wait_vsync::
;src/vdp.c:59: uint16_t current = SYS_JIFFY;
;	genPointerGet
	ld	bc, (#0xfc9e)
;src/vdp.c:60: while (SYS_JIFFY == current) {
;	genLabel
00101$:
;	genPointerGet
	ld	hl, (#0xfc9e)
;	genCmpEq
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
	sbc	hl, bc
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00122$.
	ret	nz
; common peephole 161 replaced jump by return.
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00123$.
;	skipping generated iCode
;src/vdp.c:64: __endasm;
;	genInline
;	genInline
	ei
	halt
;	genGoto
;	genLabel
; common peephole 159 removed unused label 00104$.
;src/vdp.c:66: }
;	genEndFunction
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00101$
; common peephole 152 removed unused ret.
;	Total vdp_wait_vsync function size at codegen: 4 bytes.
;src/vdp.c:68: void vdp_put_char(uint8_t char_x, uint8_t char_y, uint8_t tile_id)
;	genLabel
;	genFunction
;	---------------------------------
; Function vdp_put_char
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 1 bytes.
_vdp_put_char::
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
;src/vdp.c:70: if (char_x >= SCREEN_CHARS_X || char_y >= SCREEN_CHARS_Y) return;
;	genCmpLt
	ld	a, -1 (ix)
	sub	a, #0x20
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00110$
; common peephole 84 jumped to 00110$ directly instead of via 00101$.
;	skipping generated iCode
;	genCmpLt
	ld	a, c
	sub	a, #0x18
;	skipping generated iCode
;	genLabel
; common peephole 159 removed unused label 00101$.
;	genRet
;	genLabel
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00110$
; common peephole 80 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00102$.
;src/vdp.c:71: uint16_t idx = ((uint16_t)char_y * SCREEN_CHARS_X) + char_x;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genAssign
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genPlus
	add	hl, de
;	genCast
;	(locations are the same)
;src/vdp.c:72: if (g_screen_buf[idx] != tile_id) {
;	genAddrOf
	ld	de, #_g_screen_buf+0
;	genPlus
	add	hl, de
;	genPointerGet
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	sub	a, 4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00110$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00144$.
;	skipping generated iCode
;src/vdp.c:73: g_screen_buf[idx] = tile_id;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, 4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/vdp.c:74: if (char_y < s_dirty_min_y) s_dirty_min_y = char_y;
;	genCmpLt
	ld	a, c
	ld	iy, #_s_dirty_min_y
	sub	a, 0 (iy)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00105$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_dirty_min_y
	ld	(hl), c
;	genLabel
00105$:
;src/vdp.c:75: if (char_y > s_dirty_max_y) s_dirty_max_y = char_y;
;	genCmpGt
	ld	a, (_s_dirty_max_y+0)
	sub	a, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00110$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_dirty_max_y
	ld	(hl), c
;	genLabel
00110$:
;src/vdp.c:77: }
;	genEndFunction
;	adjustStack by 1
	inc	sp
	pop	ix
	pop	hl
;	adjustStack by 1
	inc	sp
	jp	(hl)
;	Total vdp_put_char function size at codegen: 6 bytes.
;src/vdp.c:79: void vdp_put_block(uint8_t block_x, uint8_t block_y, uint8_t base_tile_id)
;	genLabel
;	genFunction
;	---------------------------------
; Function vdp_put_block
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_vdp_put_block::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/vdp.c:81: uint8_t cx = block_x * 2;
;	genLeftShift
	add	a, a
	ld	h, a
;src/vdp.c:82: uint8_t cy = block_y * 2;
;	genLeftShift
	sla	l
;src/vdp.c:84: vdp_put_char(cx,     cy,     base_tile_id);
;	genIpush
	push	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, 4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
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
;src/vdp.c:85: vdp_put_char(cx + 1, cy,     base_tile_id + 1);
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	c, 4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	ld	a, c
	inc	a
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
; common peephole 9 loaded b from h directly instead of going through e.
	ld	b, h
	inc	b
;	genIpush
	push	hl
	push	bc
	push	af
	inc	sp
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_put_char
	pop	bc
	pop	hl
;src/vdp.c:86: vdp_put_char(cx,     cy + 1, base_tile_id + 2);
;	genPlus
	ld	a, c
	inc	a
	inc	a
;	genCast
;	(locations are the same)
;	genPlus
	inc	l
;	genIpush
	push	hl
	push	bc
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
	pop	bc
	pop	hl
;src/vdp.c:87: vdp_put_char(cx + 1, cy + 1, base_tile_id + 3);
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
; common peephole 159 removed unused label 00101$.
;src/vdp.c:88: }
;	genEndFunction
	pop	ix
	pop	hl
;	adjustStack by 1
	inc	sp
	jp	(hl)
;	Total vdp_put_block function size at codegen: 5 bytes.
;src/vdp.c:90: void vdp_flush_screen(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function vdp_flush_screen
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_vdp_flush_screen::
;src/vdp.c:92: if (s_dirty_min_y <= s_dirty_max_y) {
;	genCmpGt
	ld	a, (_s_dirty_max_y+0)
; common peephole 54 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_dirty_min_y
	sub	a, (hl)
	ret	c
; common peephole 161 replaced jump by return.
;	skipping generated iCode
;src/vdp.c:93: uint16_t start_off = (uint16_t)s_dirty_min_y * SCREEN_CHARS_X;
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_dirty_min_y+0)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/vdp.c:94: uint16_t len = (uint16_t)(s_dirty_max_y - s_dirty_min_y + 1) * SCREEN_CHARS_X;
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_dirty_max_y)
	ld	l, a
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genCast
;	genMove_o size 1 result type 2 source type 3 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_dirty_min_y+0)
	ld	e, a
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genMinus
	cp	a, a
	sbc	hl, de
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	inc	hl
;	genCast
;	(locations are the same)
;	genCast
;	(locations are the same)
;	genLeftShift
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/vdp.c:95: vdp_write_data(VRAM_NAME_TABLE + start_off, &g_screen_buf[start_off], len);
;	skipping iCode since result will be rematerialized
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #_g_screen_buf
	add	hl, bc
;	genCast
;	(locations are the same)
;	genCast
;	(locations are the same)
;	genPlus
	ld	a, b
	add	a, #0x18
	ld	b, a
;	genCast
;	(locations are the same)
;	genIpush
	push	de
;	genIpush
	push	hl
;	genIpush
	push	bc
;	genCall
	call	_vdp_write_data
;	adjustStack by 6
	pop	af
	pop	af
	pop	af
;src/vdp.c:96: s_dirty_min_y = SCREEN_CHARS_Y;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_dirty_min_y
	ld	(hl), #0x18
;src/vdp.c:97: s_dirty_max_y = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_dirty_max_y), a
; common peephole 19 loaded (#_s_dirty_max_y) from a directly instead of using hl.
;	genLabel
; common peephole 159 removed unused label 00103$.
;src/vdp.c:99: }
;	genEndFunction
	ret
;	Total vdp_flush_screen function size at codegen: 1 bytes.
;src/vdp.c:101: void vdp_update_sprites(const SpriteAttr *attrs, uint8_t count)
;	genLabel
;	genFunction
;	---------------------------------
; Function vdp_update_sprites
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 1 bytes.
_vdp_update_sprites::
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -1
	dec	sp
;	genReceive
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/vdp.c:103: if (count > 32) count = 32;
;	genCmpGt
	ld	a, #0x20
	sub	a, 4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00102$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	4 (ix), #0x20
;	genLabel
00102$:
;src/vdp.c:104: vdp_write_data(VRAM_SPRITE_ATTR_TABLE, (const uint8_t *)attrs, count * sizeof(SpriteAttr));
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, 4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
;	genLeftShift
	add	hl, hl
	add	hl, hl
;fetchPairLong
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	c, l
	ld	b, h
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genIpush
	push	hl
	push	bc
;	genIpush
	push	de
;	genIpush
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x1b00
	push	de
;	genCall
	call	_vdp_write_data
;	adjustStack by 6
	pop	af
	pop	af
	pop	af
	pop	hl
;src/vdp.c:105: if (count < 32) {
;	genCmpLt
	ld	a, 4 (ix)
	sub	a, #0x20
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00105$
;	skipping generated iCode
;src/vdp.c:106: uint8_t terminator = 208;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0xd0
;src/vdp.c:107: vdp_write_data(VRAM_SPRITE_ATTR_TABLE + (count * sizeof(SpriteAttr)), &terminator, 1);
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPlus
	ld	c, l
	ld	a, h
	add	a, #0x1b
;	genCast
;	(locations are the same)
;	genIpush
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x0001
	push	hl
;	genIpush
;	genMove_o size 2 result type 2 source type 8 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #2
	add	hl, sp
;	genMove_o size 2 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	hl
;	genIpush
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	bc
;	genCall
	call	_vdp_write_data
;	adjustStack by 6
	pop	af
	pop	af
	pop	af
;	genLabel
00105$:
;src/vdp.c:109: }
;	genEndFunction
;	adjustStack by 1
	inc	sp
	pop	ix
	pop	hl
;	adjustStack by 1
	inc	sp
	jp	(hl)
;	Total vdp_update_sprites function size at codegen: 6 bytes.
	.area _CODE
	.area _INITIALIZER
__xinit__s_dirty_min_y:
	.db #0x00	; 0
__xinit__s_dirty_max_y:
	.db #0x17	; 23
	.area _CABS (ABS)
