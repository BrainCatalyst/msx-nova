;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module title_data
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _title_draw_mode
	.globl _graphics_load_sprites
	.globl _vdp_update_sprites
	.globl _vdp_write_data
	.globl _vdp_set_register
	.globl _vdp_init_screen2
	.globl _title_show
	.globl _title_update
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
_s_title_tick:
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
;src/data/title_data.c:161: static void decompress_to_vram(uint16_t vram_addr, const uint8_t *src)
;	genLabel
;	genFunction
;	---------------------------------
; Function decompress_to_vram
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 12 bytes.
_decompress_to_vram:
	push	ix
	ld	ix,	#0
	add	ix, sp
;	adjustStack by -12
	ld	iy, #-12
	add	iy, sp
	ld	sp, iy
;	genReceive
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-5 (ix), l
	ld	-4 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/data/title_data.c:163: uint16_t out = 0;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
	ld	-7 (ix), a
	ld	-6 (ix), a
;src/data/title_data.c:164: uint16_t total_len = src[0] | ((uint16_t)src[1] << 8);
;	genPointerGet
	ld	a, (de)
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, e
	ld	h, d
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
;	_moveFrom_tpair_()
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
; common peephole 1 removed dead load from #0x00 into b.
;	genLeftShift
; common peephole 9 loaded b from (hl) directly instead of going through c.
	ld	b, (hl)
; common peephole 1 removed dead load from #0x00 into c.
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
; common peephole 1 removed dead load from #0x00 into h.
;	genOr
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
; common peephole 9 loaded c from a directly instead of going through l.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/data/title_data.c:165: if (total_len == 0) return;
;	genIfx
	ld	c, a
	or	a, b
; common peephole 99 removed load by reordering or arguments.
;	genRet
;	genLabel
	jp	z, 00118$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00102$.
;src/data/title_data.c:166: src += 2;
;	genPlus
	inc	de
	inc	de
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-3 (ix), e
	ld	-2 (ix), d
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/data/title_data.c:167: while (out < total_len) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genLabel
00108$:
;	genCmpLt
	ld	a, -7 (ix)
	sub	a, c
	ld	a, -6 (ix)
	sbc	a, b
	jp	nc, 00110$
;	skipping generated iCode
;src/data/title_data.c:168: uint8_t flags = *src++;
;	genPointerGet
;fetchPairLong
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	_moveFrom_tpair_()
	ld	e, (hl)
;	genPlus
	inc	-3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00193$
	inc	-2 (ix)
00193$:
;src/data/title_data.c:169: for (uint8_t bit = 0; bit < 8 && out < total_len; ++bit) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genLabel
00116$:
;	genCmpLt
	ld	a, d
	sub	a, #0x08
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00108$
;	skipping generated iCode
;	genCmpLt
	ld	a, -7 (ix)
	sub	a, c
	ld	a, -6 (ix)
	sbc	a, b
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00108$
;	skipping generated iCode
;src/data/title_data.c:164: uint16_t total_len = src[0] | ((uint16_t)src[1] << 8);
;	genPointerGet
;fetchPairLong
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-1 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-9 (ix), l
	ld	-8 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;src/data/title_data.c:170: if (flags & 1) {
;	genAnd
	bit	0, e
	jp	z, 00105$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00194$.
;	skipping generated iCode
;src/data/title_data.c:171: uint8_t b1 = *src++;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	(locations are the same)
;src/data/title_data.c:172: uint8_t b2 = *src++;
;	genPointerGet
	ld	a, (hl)
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-8 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-3 (ix), l
	ld	-2 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/data/title_data.c:173: uint16_t offset = ((uint16_t)(b1 & 0xF0) << 4) | b2;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0xf0
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
;	genLeftShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	push	iy
	ex	(sp), hl
	ld	l, #0x00
	ex	(sp), hl
	pop	iy
;	genOr
	or	a, l
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-12 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-11 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/data/title_data.c:174: uint8_t length = (b1 & 0x0F) + 3;
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x0f
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	add	a, #0x03
	ld	-10 (ix), a
;src/data/title_data.c:175: for (uint8_t k = 0; k < length; ++k) {
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00112$:
;	genCmpLt
	ld	a, -1 (ix)
	sub	a, -10 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00138$
;	skipping generated iCode
;src/data/title_data.c:176: g_screen_buf[out] = g_screen_buf[out - offset];
;	genPlus
	ld	a, #<(_g_screen_buf)
	add	a, l
	ld	-9 (ix), a
	ld	a, #>(_g_screen_buf)
	adc	a, h
	ld	-8 (ix), a
;	genMinus
	ld	a, l
	sub	a, -12 (ix)
	ld	-7 (ix), a
	ld	a, h
	sbc	a, -11 (ix)
	ld	-6 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	iy, #_g_screen_buf
	push	bc
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	c, -7 (ix)
	ld	b, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	add	iy, bc
	pop	bc
;	genPointerGet
	ld	a, (iy)
;	genPointerSet
	push	hl
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
	pop	hl
;src/data/title_data.c:177: out++;
;	genPlus
	inc	hl
;src/data/title_data.c:175: for (uint8_t k = 0; k < length; ++k) {
;	genPlus
	inc	-1 (ix)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00112$
;	genLabel
00105$:
;src/data/title_data.c:180: g_screen_buf[out++] = *src++;
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
	inc	-7 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00195$
	inc	-6 (ix)
00195$:
;	genPlus
	push	de
;fetchPairLong
	ld	de, #_g_screen_buf
	add	hl, de
	pop	de
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -9 (ix)
	ld	-3 (ix), a
	ld	a, -8 (ix)
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;src/data/title_data.c:185: vdp_write_data(vram_addr, g_screen_buf, total_len);
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00106$
;src/data/title_data.c:180: g_screen_buf[out++] = *src++;
;	genLabel
00138$:
;	genAssign
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-7 (ix), l
	ld	-6 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genLabel
00106$:
;src/data/title_data.c:182: flags >>= 1;
;	genRightShift
	srl	e
;src/data/title_data.c:169: for (uint8_t bit = 0; bit < 8 && out < total_len; ++bit) {
;	genPlus
	inc	d
;	genGoto
	jp	00116$
;	genLabel
00110$:
;src/data/title_data.c:185: vdp_write_data(vram_addr, g_screen_buf, total_len);
;	genCast
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #_g_screen_buf
;	genIpush
	push	bc
;	genIpush
	push	de
;	genIpush
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	hl
;	genCall
	call	_vdp_write_data
;	adjustStack by 6
	pop	af
	pop	af
	pop	af
;	genLabel
00118$:
;src/data/title_data.c:186: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total decompress_to_vram function size at codegen: 8 bytes.
_g_title_z0_pat_a:
	.db #0xa0	; 160
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0f	; 15
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xcf	; 207
	.db #0x6c	; 108	'l'
	.db #0x6c	; 108	'l'
	.db #0xee	; 238
	.db #0x6c	; 108	'l'
	.db #0x6c	; 108	'l'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x8c	; 140
	.db #0xcc	; 204
	.db #0x64	; 100	'd'
	.db #0x66	; 102	'f'
	.db #0x62	; 98	'b'
	.db #0xc3	; 195
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x6f	; 111	'o'
	.db #0x6c	; 108	'l'
	.db #0x4c	; 76	'L'
	.db #0xcf	; 207
	.db #0x8c	; 140
	.db #0x8c	; 140
	.db #0x40	; 64
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xec	; 236
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x8f	; 143
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0x67	; 103	'g'
	.db #0x20	; 32
	.db #0x65	; 101	'e'
	.db #0x61	; 97	'a'
	.db #0xe1	; 225
	.db #0xe1	; 225
	.db #0xe1	; 225
	.db #0x00	; 0
	.db #0x10	; 16
	.db #0xac	; 172
	.db #0x8c	; 140
	.db #0x9b	; 155
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0x6c	; 108	'l'
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x38	; 56	'8'
	.db #0xcf	; 207
	.db #0xcc	; 204
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0x20	; 32
	.db #0xe7	; 231
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x87	; 135
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x28	; 40
	.db #0xc0	; 192
	.db #0x60	; 96
	.db #0xbd	; 189
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x60	; 96
	.db #0x02	; 2
	.db #0x58	; 88	'X'
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x20	; 32
	.db #0x02	; 2
	.db #0x28	; 40
	.db #0xe0	; 224
	.db #0x00	; 0
	.db #0x73	; 115	's'
	.db #0xbf	; 191
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x04	; 4
	.db #0x86	; 134
	.db #0x00	; 0
	.db #0x0b	; 11
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x21	; 33
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x6f	; 111	'o'
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0xaa	; 170
	.db #0x81	; 129
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0xec	; 236
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x63	; 99	'c'
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0xaa	; 170
	.db #0xc7	; 199
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0xcc	; 204
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0xe7	; 231
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0xc0	; 192
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0xe7	; 231
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x1c	; 28
	.db #0x7f	; 127
	.db #0x1c	; 28
	.db #0x08	; 8
	.db #0xf4	; 244
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0xf0	; 240
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x17	; 23
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x64	; 100	'd'
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0xff	; 255
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x09	; 9
	.db #0x1c	; 28
	.db #0x01	; 1
	.db #0x0c	; 12
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x38	; 56	'8'
	.db #0x0d	; 13
	.db #0x34	; 52	'4'
	.db #0x05	; 5
	.db #0x20	; 32
	.db #0x09	; 9
	.db #0x34	; 52	'4'
	.db #0x3f	; 63
	.db #0x05	; 5
	.db #0x2c	; 44
	.db #0x05	; 5
	.db #0x68	; 104	'h'
	.db #0x0d	; 13
	.db #0x1c	; 28
	.db #0x0d	; 13
	.db #0x90	; 144
	.db #0x0d	; 13
	.db #0x74	; 116	't'
	.db #0x01	; 1
	.db #0x01	; 1
_g_title_z0_pat_b:
	.db #0x00	; 0
	.db #0x00	; 0
_g_title_z0_col_a:
	.db #0xa0	; 160
	.db #0x01	; 1
	.db #0xfa	; 250
	.db #0x11	; 17
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0xb1	; 177
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0xfd	; 253
	.db #0x0b	; 11
	.db #0x08	; 8
	.db #0x11	; 17
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x0b	; 11
	.db #0x0f	; 15
	.db #0x20	; 32
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x86	; 134
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x9f	; 159
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x09	; 9
	.db #0xe7	; 231
	.db #0xb1	; 177
	.db #0xf1	; 241
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x31	; 49	'1'
	.db #0x31	; 49	'1'
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x33	; 51	'3'
	.db #0x33	; 51	'3'
	.db #0xff	; 255
	.db #0xf9	; 249
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x33	; 51	'3'
	.db #0x33	; 51	'3'
	.db #0x01	; 1
	.db #0x23	; 35
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x0e	; 14
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0x03	; 3
	.db #0x14	; 20
	.db #0xfb	; 251
	.db #0x03	; 3
	.db #0x30	; 48	'0'
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x33	; 51	'3'
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x1c	; 28
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x1a	; 26
	.db #0x03	; 3
	.db #0x1c	; 28
	.db #0x5b	; 91
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0x08	; 8
	.db #0x13	; 19
	.db #0x21	; 33
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0x04	; 4
	.db #0x37	; 55	'7'
	.db #0x22	; 34
	.db #0x04	; 4
	.db #0x28	; 40
	.db #0x22	; 34
	.db #0x74	; 116	't'
	.db #0x11	; 17
	.db #0x71	; 113	'q'
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x34	; 52	'4'
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0x22	; 34
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x08	; 8
_g_title_z0_col_b:
	.db #0x00	; 0
	.db #0x00	; 0
_g_title_z1_pat_a:
	.db #0x58	; 88	'X'
	.db #0x01	; 1
	.db #0x42	; 66	'B'
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xfc	; 252
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x3c	; 60
	.db #0xc4	; 196
	.db #0x3c	; 60
	.db #0x3c	; 60
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x3c	; 60
	.db #0x3c	; 60
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0xec	; 236
	.db #0x0f	; 15
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x10	; 16
	.db #0xc0	; 192
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x25	; 37
	.db #0x03	; 3
	.db #0x43	; 67	'C'
	.db #0x1f	; 31
	.db #0x02	; 2
	.db #0x15	; 21
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x43	; 67	'C'
	.db #0x02	; 2
	.db #0x58	; 88	'X'
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0xf3	; 243
	.db #0xf3	; 243
	.db #0xf3	; 243
	.db #0xff	; 255
	.db #0x02	; 2
	.db #0x5d	; 93
	.db #0x02	; 2
	.db #0x48	; 72	'H'
	.db #0x04	; 4
	.db #0x29	; 41
	.db #0x01	; 1
	.db #0x66	; 102	'f'
	.db #0x04	; 4
	.db #0x58	; 88	'X'
	.db #0x03	; 3
	.db #0x40	; 64
	.db #0x04	; 4
	.db #0x10	; 16
	.db #0x02	; 2
	.db #0x5d	; 93
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x5d	; 93
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x44	; 68	'D'
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0x04	; 4
	.db #0xa7	; 167
	.db #0x02	; 2
	.db #0x30	; 48	'0'
	.db #0x02	; 2
	.db #0x10	; 16
	.db #0x7f	; 127
	.db #0x04	; 4
	.db #0x1c	; 28
	.db #0x05	; 5
	.db #0x7d	; 125
	.db #0x02	; 2
	.db #0xa5	; 165
	.db #0x02	; 2
	.db #0x10	; 16
	.db #0x00	; 0
	.db #0xba	; 186
	.db #0x02	; 2
	.db #0x10	; 16
	.db #0x03	; 3
	.db #0x18	; 24
	.db #0x03	; 3
	.db #0xfe	; 254
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0xb2	; 178
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0x02	; 2
	.db #0x97	; 151
	.db #0x02	; 2
	.db #0x20	; 32
	.db #0x04	; 4
	.db #0x49	; 73	'I'
	.db #0x01	; 1
	.db #0x81	; 129
	.db #0x03	; 3
	.db #0xa2	; 162
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x1c	; 28
	.db #0x7f	; 127
	.db #0x1c	; 28
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x7c	; 124
	.db #0xc6	; 198
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc6	; 198
	.db #0xc6	; 198
	.db #0x7c	; 124
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x7c	; 124
	.db #0x00	; 0
	.db #0xc6	; 198
	.db #0xee	; 238
	.db #0xee	; 238
	.db #0xfe	; 254
	.db #0x40	; 64
	.db #0xd6	; 214
	.db #0xc6	; 198
	.db #0xc6	; 198
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x3c	; 60
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0x19	; 25
	.db #0x01	; 1
	.db #0x87	; 135
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x02	; 2
	.db #0x5a	; 90	'Z'
	.db #0x03	; 3
	.db #0x18	; 24
	.db #0xc6	; 198
	.db #0xe6	; 230
	.db #0xe6	; 230
	.db #0xfe	; 254
	.db #0xce	; 206
	.db #0xce	; 206
	.db #0x00	; 0
	.db #0xc6	; 198
	.db #0x00	; 0
_g_title_z1_pat_b:
	.db #0x00	; 0
	.db #0x00	; 0
_g_title_z1_col_a:
	.db #0x58	; 88	'X'
	.db #0x01	; 1
	.db #0xda	; 218
	.db #0x11	; 17
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0xb1	; 177
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0xb1	; 177
	.db #0x0f	; 15
	.db #0x28	; 40
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0xbb	; 187
	.db #0xbb	; 187
	.db #0xbb	; 187
	.db #0x0f	; 15
	.db #0x2d	; 45
	.db #0x01	; 1
	.db #0x58	; 88	'X'
	.db #0x99	; 153
	.db #0x99	; 153
	.db #0x99	; 153
	.db #0x7a	; 122	'z'
	.db #0x91	; 145
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0xb1	; 177
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0d	; 13
	.db #0x10	; 16
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x11	; 17
	.db #0x7f	; 127
	.db #0x0c	; 12
	.db #0x10	; 16
	.db #0x06	; 6
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x0b	; 11
	.db #0x09	; 9
	.db #0x30	; 48	'0'
	.db #0x02	; 2
	.db #0x11	; 17
	.db #0xd1	; 209
	.db #0x8f	; 143
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0xdd	; 221
	.db #0xdd	; 221
	.db #0xdd	; 221
	.db #0x08	; 8
	.db #0x10	; 16
	.db #0x14	; 20
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0xf1	; 241
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x11	; 17
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0xfc	; 252
	.db #0x71	; 113	'q'
	.db #0x77	; 119	'w'
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x08	; 8
_g_title_z1_col_b:
	.db #0x00	; 0
	.db #0x00	; 0
_g_title_z2_pat_a:
	.db #0xd0	; 208
	.db #0x01	; 1
	.db #0x22	; 34
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xcc	; 204
	.db #0x6c	; 108	'l'
	.db #0x6c	; 108	'l'
	.db #0xcc	; 204
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x67	; 103	'g'
	.db #0x6c	; 108	'l'
	.db #0x6c	; 108	'l'
	.db #0x67	; 103	'g'
	.db #0x60	; 96
	.db #0x6c	; 108	'l'
	.db #0xc7	; 199
	.db #0x00	; 0
	.db #0x10	; 16
	.db #0x04	; 4
	.db #0x0c	; 12
	.db #0xcf	; 207
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0xe0	; 224
	.db #0x59	; 89	'Y'
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0xcf	; 207
	.db #0x02	; 2
	.db #0x18	; 24
	.db #0xce	; 206
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc7	; 199
	.db #0x6c	; 108	'l'
	.db #0x6c	; 108	'l'
	.db #0xcf	; 207
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x2d	; 45
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0xec	; 236
	.db #0x00	; 0
	.db #0x33	; 51	'3'
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0xe0	; 224
	.db #0x10	; 16
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x41	; 65	'A'
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0xe7	; 231
	.db #0xac	; 172
	.db #0x8c	; 140
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0xc7	; 199
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x45	; 69	'E'
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0xc7	; 199
	.db #0x40	; 64
	.db #0x65	; 101	'e'
	.db #0x01	; 1
	.db #0xc1	; 193
	.db #0x61	; 97	'a'
	.db #0x61	; 97	'a'
	.db #0xc3	; 195
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0x8f	; 143
	.db #0x08	; 8
	.db #0x8c	; 140
	.db #0x8c	; 140
	.db #0xcc	; 204
	.db #0x00	; 0
	.db #0x38	; 56	'8'
	.db #0x6c	; 108	'l'
	.db #0xef	; 239
	.db #0x6c	; 108	'l'
	.db #0x6c	; 108	'l'
	.db #0x02	; 2
	.db #0x6c	; 108	'l'
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x61	; 97	'a'
	.db #0xc1	; 193
	.db #0xc1	; 193
	.db #0x61	; 97	'a'
	.db #0x63	; 99	'c'
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0xe0	; 224
	.db #0xa0	; 160
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x1c	; 28
	.db #0x38	; 56	'8'
	.db #0x00	; 0
	.db #0x70	; 112	'p'
	.db #0x70	; 112	'p'
	.db #0x70	; 112	'p'
	.db #0x38	; 56	'8'
	.db #0x1c	; 28
	.db #0x00	; 0
	.db #0x7c	; 124
	.db #0xc6	; 198
	.db #0x40	; 64
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc6	; 198
	.db #0xc6	; 198
	.db #0x7c	; 124
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x1c	; 28
	.db #0x83	; 131
	.db #0x00	; 0
	.db #0x14	; 20
	.db #0x00	; 0
	.db #0x10	; 16
	.db #0x06	; 6
	.db #0x1c	; 28
	.db #0x70	; 112	'p'
	.db #0xc0	; 192
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0x58	; 88	'X'
	.db #0xce	; 206
	.db #0xd6	; 214
	.db #0xe6	; 230
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x20	; 32
	.db #0xfc	; 252
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0xf8	; 248
	.db #0x24	; 36
	.db #0xcc	; 204
	.db #0xcc	; 204
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0xfc	; 252
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0xcc	; 204
	.db #0xc6	; 198
	.db #0x22	; 34
	.db #0xc6	; 198
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0xc6	; 198
	.db #0xfe	; 254
	.db #0xc6	; 198
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0xc6	; 198
	.db #0xe6	; 230
	.db #0xe6	; 230
	.db #0xfe	; 254
	.db #0xce	; 206
	.db #0xa0	; 160
	.db #0xce	; 206
	.db #0xc6	; 198
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x5a	; 90	'Z'
	.db #0x03	; 3
	.db #0x10	; 16
	.db #0xc0	; 192
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x80	; 128
	.db #0xc6	; 198
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0xc6	; 198
	.db #0xc6	; 198
	.db #0x6c	; 108	'l'
	.db #0x38	; 56	'8'
	.db #0x01	; 1
	.db #0x10	; 16
	.db #0x09	; 9
	.db #0x00	; 0
	.db #0x48	; 72	'H'
	.db #0x7c	; 124
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x48	; 72	'H'
	.db #0x06	; 6
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x30	; 48	'0'
	.db #0x00	; 0
	.db #0x60	; 96
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0xcc	; 204
	.db #0xd8	; 216
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0xc8	; 200
	.db #0xf0	; 240
	.db #0xd8	; 216
	.db #0xce	; 206
	.db #0x13	; 19
	.db #0x25	; 37
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x28	; 40
	.db #0x03	; 3
	.db #0x50	; 80	'P'
	.db #0xaa	; 170
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x5a	; 90	'Z'
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x42	; 66	'B'
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x72	; 114	'r'
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x6a	; 106	'j'
	.db #0xd9	; 217
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0xc0	; 192
	.db #0xce	; 206
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0x03	; 3
	.db #0x32	; 50	'2'
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x72	; 114	'r'
	.db #0x02	; 2
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x62	; 98	'b'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xfe	; 254
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xf8	; 248
	.db #0xc0	; 192
	.db #0x82	; 130
	.db #0xc0	; 192
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0x44	; 68	'D'
	.db #0x6c	; 108	'l'
	.db #0x28	; 40
	.db #0x38	; 56	'8'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xba	; 186
	.db #0xd0	; 208
	.db #0xc6	; 198
	.db #0xe6	; 230
	.db #0xc6	; 198
	.db #0xcc	; 204
	.db #0x14	; 20
	.db #0x8f	; 143
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x62	; 98	'b'
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0xaa	; 170
	.db #0xfe	; 254
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x3c	; 60
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x7c	; 124
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x10	; 16
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0xf8	; 248
	.db #0x05	; 5
	.db #0x31	; 49	'1'
	.db #0x04	; 4
	.db #0x08	; 8
_g_title_z2_pat_b:
	.db #0x00	; 0
	.db #0x00	; 0
_g_title_z2_col_a:
	.db #0xd0	; 208
	.db #0x01	; 1
	.db #0xfa	; 250
	.db #0x11	; 17
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0xf1	; 241
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x0f	; 15
	.db #0x18	; 24
	.db #0x7f	; 127
	.db #0x0d	; 13
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x53	; 83	'S'
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x0f	; 15
	.db #0x20	; 32
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0xe1	; 225
	.db #0xff	; 255
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x10	; 16
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x3f	; 63
	.db #0x09	; 9
	.db #0x69	; 105	'i'
	.db #0x01	; 1
	.db #0x6a	; 106	'j'
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x08	; 8
_g_title_z2_col_b:
	.db #0x00	; 0
	.db #0x00	; 0
_g_title_nt_lz:
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x0b	; 11
	.db #0x80	; 128
	.db #0x0c	; 12
	.db #0x0d	; 13
	.db #0x0e	; 14
	.db #0x0f	; 15
	.db #0x10	; 16
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x0b	; 11
	.db #0x20	; 32
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x12	; 18
	.db #0x13	; 19
	.db #0x14	; 20
	.db #0x15	; 21
	.db #0x16	; 22
	.db #0x17	; 23
	.db #0x18	; 24
	.db #0x80	; 128
	.db #0x19	; 25
	.db #0x1a	; 26
	.db #0x14	; 20
	.db #0x1b	; 27
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x10	; 16
	.db #0x05	; 5
	.db #0x06	; 6
	.db #0x1b	; 27
	.db #0x1e	; 30
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x1f	; 31
	.db #0x20	; 32
	.db #0x00	; 0
	.db #0x21	; 33
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x22	; 34
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x25	; 37
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x1b	; 27
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x26	; 38
	.db #0x27	; 39
	.db #0x28	; 40
	.db #0x27	; 39
	.db #0x00	; 0
	.db #0x26	; 38
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x00	; 0
	.db #0x27	; 39
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x2a	; 42
	.db #0x2b	; 43
	.db #0x29	; 41
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x26	; 38
	.db #0x2a	; 42
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x2c	; 44
	.db #0x2d	; 45
	.db #0x2c	; 44
	.db #0xd2	; 210
	.db #0x2e	; 46
	.db #0x00	; 0
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x2e	; 46
	.db #0x00	; 0
	.db #0x0b	; 11
	.db #0x2f	; 47
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x30	; 48	'0'
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x31	; 49	'1'
	.db #0x32	; 50	'2'
	.db #0x00	; 0
	.db #0x33	; 51	'3'
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0x00	; 0
	.db #0x33	; 51	'3'
	.db #0x33	; 51	'3'
	.db #0x32	; 50	'2'
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x0f	; 15
	.db #0x03	; 3
	.db #0x1b	; 27
	.db #0x2f	; 47
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0e	; 14
	.db #0xfd	; 253
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0xfe	; 254
	.db #0x03	; 3
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x10	; 16
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x09	; 9
	.db #0x0b	; 11
	.db #0x9c	; 156
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x17	; 23
	.db #0x03	; 3
	.db #0x12	; 18
	.db #0x12	; 18
	.db #0x10	; 16
	.db #0x02	; 2
	.db #0x10	; 16
	.db #0x14	; 20
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x15	; 21
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x16	; 22
	.db #0x0e	; 14
	.db #0x17	; 23
	.db #0x0e	; 14
	.db #0xc8	; 200
	.db #0x0f	; 15
	.db #0x0c	; 12
	.db #0x0d	; 13
	.db #0x05	; 5
	.db #0x20	; 32
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x10	; 16
	.db #0x18	; 24
	.db #0x11	; 17
	.db #0x17	; 23
	.db #0x20	; 32
	.db #0x1b	; 27
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x00	; 0
	.db #0xf7	; 247
	.db #0x1b	; 27
	.db #0x1e	; 30
	.db #0x5e	; 94
	.db #0x20	; 32
	.db #0x01	; 1
	.db #0x14	; 20
	.db #0x0f	; 15
	.db #0x6a	; 106	'j'
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x22	; 34
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x25	; 37
	.db #0x26	; 38
	.db #0x23	; 35
	.db #0x27	; 39
	.db #0x28	; 40
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x27	; 39
	.db #0x23	; 35
	.db #0x29	; 41
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x2a	; 42
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0xff	; 255
	.db #0x03	; 3
	.db #0x19	; 25
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0xf7	; 247
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x2f	; 47
	.db #0x3f	; 63
	.db #0x06	; 6
	.db #0x12	; 18
	.db #0x2e	; 46
	.db #0x0f	; 15
	.db #0x26	; 38
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x11	; 17
	.db #0x22	; 34
	.db #0x57	; 87	'W'
	.db #0x17	; 23
	.db #0x19	; 25
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x41	; 65	'A'
	.db #0x1e	; 30
	.db #0x00	; 0
	.db #0x15	; 21
	.db #0x00	; 0
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x20	; 32
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x00	; 0
	.db #0x30	; 48	'0'
	.db #0x23	; 35
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x10	; 16
	.db #0x12	; 18
	.db #0x04	; 4
	.db #0x25	; 37
	.db #0x27	; 39
	.db #0x28	; 40
	.db #0x00	; 0
	.db #0x28	; 40
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x2a	; 42
	.db #0x2b	; 43
	.db #0x2c	; 44
	.db #0x2d	; 45
	.db #0x2e	; 46
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x2f	; 47
	.db #0x2e	; 46
	.db #0x2f	; 47
	.db #0x29	; 41
	.db #0x30	; 48	'0'
	.db #0x2f	; 47
	.db #0x03	; 3
	.db #0x20	; 32
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x33	; 51	'3'
	.db #0x34	; 52	'4'
	.db #0x34	; 52	'4'
	.db #0x00	; 0
	.db #0x33	; 51	'3'
	.db #0x35	; 53	'5'
	.db #0x06	; 6
	.db #0x36	; 54	'6'
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x0b	; 11
	.db #0x36	; 54	'6'
	.db #0x34	; 52	'4'
	.db #0x33	; 51	'3'
	.db #0x37	; 55	'7'
	.db #0x34	; 52	'4'
	.db #0x04	; 4
	.db #0x38	; 56	'8'
	.db #0x39	; 57	'9'
	.db #0x03	; 3
	.db #0x1a	; 26
_s_title_chunks:
	.dw #0x0000
	.dw _g_title_z0_pat_a
	.dw #0x2000
	.dw _g_title_z0_col_a
	.dw #0x0800
	.dw _g_title_z1_pat_a
	.dw #0x2800
	.dw _g_title_z1_col_a
	.dw #0x1000
	.dw _g_title_z2_pat_a
	.dw #0x3000
	.dw _g_title_z2_col_a
	.dw #0x1800
	.dw _g_title_nt_lz
;src/data/title_data.c:188: static void title_render_mascot_sprites(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function title_render_mascot_sprites
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 21 bytes.
_title_render_mascot_sprites:
	call	___sdcc_enter_ix
;	adjustStack by -21
	ld	hl, #-21
	add	hl, sp
	ld	sp, hl
;src/data/title_data.c:191: uint8_t hop = ((s_title_tick >> 3) & 1) ? 3 : 0;
;	genGetAbit
	ld	a, (_s_title_tick+0)
	rrca
	rrca
	rrca
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genIfx
	and	a, #0x01
; common peephole 100 removed redundant or after and.
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	c, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00104$
; common peephole 159 removed unused label 00103$.
	ld	c, #0x00
; common peephole 170z used double assignment in case of Z condition.
00104$:
;	genCast
;	(locations are the same)
;src/data/title_data.c:192: uint8_t idf = (s_title_tick >> 4) & 3;
;	genRightShift
	ld	a, (_s_title_tick+0)
	rlca
	rlca
	rlca
	rlca
;	genAnd
; common peephole 40a combined redundant ANDs #0x0f and #0x03.
	and	a, #0x3
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/data/title_data.c:193: uint8_t nova_y = (uint8_t)(127 - (!g_ctx.hard_mode ? hop : 0));
;	genAddrOf
	ld	hl, #_g_ctx+2
;	genPointerGet
	ld	l, (hl)
;	genIfx
	bit	0, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00105$
;	genAssign
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00106$
;	genLabel
00105$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
;	genLabel
00106$:
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	b, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genMinus
	ld	a, #0x7f
	sub	a, b
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/data/title_data.c:194: uint8_t nora_y = (uint8_t)(127 - (g_ctx.hard_mode ? hop : 0));
;	genIfx
	bit	0, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00107$
;	genAssign
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00108$
;	genLabel
00107$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
;	genLabel
00108$:
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	b, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genMinus
	ld	a, #0x7f
	sub	a, b
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/data/title_data.c:195: uint8_t nova_pat = (!g_ctx.hard_mode && hop) ? SPRITE_PAT_DOG_JUMP_R(2) : SPRITE_PAT_DOG_IDLE_R(idf);
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x03
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genLeftShift
	add	a, a
	add	a, a
	ld	-1 (ix), a
;	genIfx
	bit	0, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00109$
;	genIfx
	ld	a, c
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00109$
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x48
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00110$
;	genLabel
00109$:
;	genAssign
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genLabel
00110$:
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/data/title_data.c:196: uint8_t nova_acc = (!g_ctx.hard_mode && hop) ? SPRITE_PAT_ACC_JUMP_R_1 : ((idf == 3) ? SPRITE_PAT_ACC_IDLE_R_3 : SPRITE_PAT_DOG_ACCENT_R);
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
	ld	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00234$
; common peephole 169xnz used double assignment in case of nz condition.
; common peephole 159 removed unused label 00233$.
	xor	a, a
00234$:
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	bit	0, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00114$
;	genIfx
	ld	a, c
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00114$
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	e, #0xac
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00115$
;	genLabel
00114$:
;	genIfx
	ld	a, -2 (ix)
	or	a, a
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	e, #0xbc
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00120$
; common peephole 159 removed unused label 00119$.
	ld	e, #0x94
; common peephole 171z used double assignment in case of z condition.
00120$:
;	genCast
;	(locations are the same)
;	genLabel
00115$:
;	genCast
;	(locations are the same)
;src/data/title_data.c:197: uint8_t nora_pat = (g_ctx.hard_mode && hop) ? SPRITE_PAT_DOG_JUMP_L(2) : SPRITE_PAT_DOG_IDLE_L(idf);
;	genIfx
	bit	0, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00121$
;	genIfx
	ld	a, c
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00121$
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x58
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00122$
;	genLabel
00121$:
;	genPlus
	ld	a, -1 (ix)
	add	a, #0x10
;	genLabel
00122$:
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/data/title_data.c:198: uint8_t nora_acc = (g_ctx.hard_mode && hop) ? SPRITE_PAT_ACC_JUMP_L_1 : ((idf == 3) ? SPRITE_PAT_ACC_IDLE_L_3 : SPRITE_PAT_DOG_ACCENT_L);
;	genIfx
	bit	0, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00126$
;	genIfx
	ld	a, c
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00126$
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, #0xb0
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00127$
;	genLabel
00126$:
;	genIfx
	ld	a, -2 (ix)
	or	a, a
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genLabel
	ld	c, #0xc0
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00132$
; common peephole 159 removed unused label 00131$.
	ld	c, #0x98
; common peephole 170z used double assignment in case of Z condition.
00132$:
;	genCast
;	(locations are the same)
;	genLabel
00127$:
;	genCast
;	(locations are the same)
;src/data/title_data.c:201: sp[0].x = 34; sp[0].y = nova_y; sp[0].pattern = nova_acc; sp[0].color = COLOR_WHITE;
;	genAddrOf
	ld	hl, #0
	add	hl, sp
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	-20 (ix), #0x22
;	genPointerSet
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	(hl), a
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-19 (ix), e
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-18 (ix), #0x0f
;src/data/title_data.c:202: sp[1].x = 34; sp[1].y = nova_y; sp[1].pattern = nova_pat; sp[1].color = COLOR_LIGHT_GREEN;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), #0x22
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -5 (ix)
	ld	-17 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-15 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-14 (ix), #0x03
;src/data/title_data.c:204: sp[2].x = 206; sp[2].y = nora_y; sp[2].pattern = nora_acc; sp[2].color = COLOR_WHITE;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-12 (ix), #0xce
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-13 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-11 (ix), c
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-10 (ix), #0x0f
;src/data/title_data.c:205: sp[3].x = 206; sp[3].y = nora_y; sp[3].pattern = nora_pat; sp[3].color = COLOR_LIGHT_RED;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-8 (ix), #0xce
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-9 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-7 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	-6 (ix), #0x09
;src/data/title_data.c:206: vdp_update_sprites(sp, 4);
;	genCast
;	(locations are the same)
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_update_sprites
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/data/title_data.c:207: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total title_render_mascot_sprites function size at codegen: 5 bytes.
;src/data/title_data.c:209: void title_show(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function title_show
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_title_show::
;src/data/title_data.c:211: s_title_tick = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_title_tick), a
; common peephole 19 loaded (#_s_title_tick) from a directly instead of using hl.
;src/data/title_data.c:212: vdp_init_screen2();
;	genCall
	call	_vdp_init_screen2
;src/data/title_data.c:213: for (uint8_t i = 0; i < sizeof(s_title_chunks)/sizeof(s_title_chunks[0]); ++i) {
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, #0x00
;	genLabel
00103$:
;	genCmpLt
	ld	a, c
	sub	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00101$
;	skipping generated iCode
;src/data/title_data.c:214: decompress_to_vram(s_title_chunks[i].vram_addr, s_title_chunks[i].data);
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
	ld	a, l
	add	a, #<(_s_title_chunks)
	ld	b, a
	ld	a, h
	adc	a, #>(_s_title_chunks)
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, b
	ld	h, a
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	e, (hl)
	inc	hl
;	_moveFrom_tpair_()
	ld	d, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, b
	ld	h, a
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
;	genSend
	push	bc
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_decompress_to_vram
	pop	bc
;src/data/title_data.c:213: for (uint8_t i = 0; i < sizeof(s_title_chunks)/sizeof(s_title_chunks[0]); ++i) {
;	genPlus
	inc	c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00103$
;	genLabel
00101$:
;src/data/title_data.c:216: graphics_load_sprites();
;	genCall
	call	_graphics_load_sprites
;src/data/title_data.c:217: title_draw_mode(g_ctx.hard_mode);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 2) + 0)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_title_draw_mode
;src/data/title_data.c:218: title_render_mascot_sprites();
;	genCall
	call	_title_render_mascot_sprites
;src/data/title_data.c:219: vdp_display_on();
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0xe2
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genCall
;	genLabel
; common peephole 159 removed unused label 00105$.
;src/data/title_data.c:220: }
;	genEndFunction
	jp	_vdp_set_register
; common peephole 152 removed unused ret.
;	Total title_show function size at codegen: 4 bytes.
;src/data/title_data.c:222: void title_update(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function title_update
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_title_update::
;src/data/title_data.c:224: s_title_tick++;
;	genPlus
	ld	hl, #_s_title_tick
	inc	(hl)
;src/data/title_data.c:225: title_render_mascot_sprites();
;	genCall
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/data/title_data.c:226: }
;	genEndFunction
	jp	_title_render_mascot_sprites
; common peephole 152 removed unused ret.
;	Total title_update function size at codegen: 1 bytes.
	.area _CODE
	.area _INITIALIZER
__xinit__s_title_tick:
	.db #0x00	; 0
	.area _CABS (ABS)
