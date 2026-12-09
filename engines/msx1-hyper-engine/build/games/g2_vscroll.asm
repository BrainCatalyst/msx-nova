;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module g2_vscroll
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _g2_module
	.globl _psg_play_sfx
	.globl _psg_play_bgm
	.globl _vdp_blit_vshifted
	.globl _tile_pool_blit_preshifted
	.globl _input_consume_buffer
	.globl _vdp_load_hud_font
	.globl _vdp_print_hud
	.globl _vdp_set_sprite
	.globl _vdp_clear_sprites
	.globl _vdp_clear_pnt
	.globl _vdp_write_reg
	.globl _G2_TOPI_CT
	.globl _G2_TOPI_PGT_S7
	.globl _G2_TOPI_PGT_S6
	.globl _G2_TOPI_PGT_S5
	.globl _G2_TOPI_PGT_S4
	.globl _G2_TOPI_PGT_S3
	.globl _G2_TOPI_PGT_S2
	.globl _G2_TOPI_PGT_S1
	.globl _G2_TOPI_PGT_S0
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
;src/games/g2_vscroll.c:29: static void g2_draw_side_hud(void) {
;	---------------------------------
; Function g2_draw_side_hud
; ---------------------------------
_g2_draw_side_hud:
	call	___sdcc_enter_ix
	ld	hl, #-8
	add	hl, sp
	ld	sp, hl
;src/games/g2_vscroll.c:31: uint32_t s = g2.score;
	ld	de, (#_ws + 23)
	ld	bc, (#_ws + 25)
;src/games/g2_vscroll.c:33: vdp_print_hud(0, 2, "SCOR");
	push	bc
	push	de
	ld	hl, #___str_0
	push	hl
	ld	l, #0x02
	xor	a, a
	call	_vdp_print_hud
	pop	de
	pop	bc
;src/games/g2_vscroll.c:34: for (i = 0; i < 4; i++) { buf[3 - i] = (char)('0' + (s % 10)); s /= 10; }
	ld	-1 (ix), #0x00
00102$:
	ld	l, -1 (ix)
	ld	a, #0x03
	sub	a, l
	ld	l, a
	push	de
	ld	e, l
	ld	d, #0x00
	ld	hl, #2
	add	hl, sp
	add	hl, de
	pop	de
	ld	-3 (ix), l
	ld	-2 (ix), h
	push	bc
	push	de
	ld	hl, #0x0000
	push	hl
	ld	l, #0x0a
	push	hl
	ld	l, c
	ld	h, b
	call	__modulong
	pop	af
	pop	af
	push	hl
	pop	iy
	ex	de, hl
	pop	de
	pop	bc
	ld	a, l
	add	a, #0x30
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), a
	ld	hl, #0x0000
	push	hl
	ld	l, #0x0a
	push	hl
	ld	l, c
	ld	h, b
	call	__divulong
	pop	af
	pop	af
	ld	c, l
	ld	b, h
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jr	c, 00102$
;src/games/g2_vscroll.c:35: buf[4] = '\0';
	ld	-4 (ix), #0x00
;src/games/g2_vscroll.c:36: vdp_print_hud(0, 3, buf);
	ld	hl, #0
	add	hl, sp
	push	hl
	ld	l, #0x03
	xor	a, a
	call	_vdp_print_hud
;src/games/g2_vscroll.c:38: vdp_print_hud(28, 2, "FLR ");
	ld	hl, #___str_1
	push	hl
	ld	l, #0x02
	ld	a, #0x1c
	call	_vdp_print_hud
;src/games/g2_vscroll.c:39: buf[0] = 'F';
	ld	-8 (ix), #0x46
;src/games/g2_vscroll.c:40: buf[1] = (char)('0' + ((g2.current_floor + 1) / 10));
	ld	hl, #(_ws + 11)
	ld	l, (hl)
	ld	h, #0x00
	inc	hl
	ld	de, #0x000a
	call	__divsint
	ld	a, e
	add	a, #0x30
	ld	-7 (ix), a
;src/games/g2_vscroll.c:41: buf[2] = (char)('0' + ((g2.current_floor + 1) % 10));
	ld	hl, #(_ws + 11)
	ld	l, (hl)
	ld	h, #0x00
	inc	hl
	ld	de, #0x000a
	call	__modsint
	ld	a, e
	add	a, #0x30
	ld	-6 (ix), a
;src/games/g2_vscroll.c:42: buf[3] = ' ';
	ld	-5 (ix), #0x20
;src/games/g2_vscroll.c:43: vdp_print_hud(28, 3, buf);
	ld	hl, #0
	add	hl, sp
	push	hl
	ld	l, #0x03
	ld	a, #0x1c
	call	_vdp_print_hud
;src/games/g2_vscroll.c:45: vdp_print_hud(28, 5, "LIVE");
	ld	hl, #___str_2
	push	hl
	ld	l, #0x05
	ld	a, #0x1c
	call	_vdp_print_hud
;src/games/g2_vscroll.c:46: buf[0] = 'x';
	ld	-8 (ix), #0x78
;src/games/g2_vscroll.c:47: buf[1] = (char)('0' + g2.lives);
	ld	a, (#_ws + 31)
	add	a, #0x30
	ld	-7 (ix), a
;src/games/g2_vscroll.c:48: buf[2] = ' ';
	ld	-6 (ix), #0x20
;src/games/g2_vscroll.c:49: buf[3] = ' ';
	ld	-5 (ix), #0x20
;src/games/g2_vscroll.c:50: vdp_print_hud(28, 6, buf);
	ld	hl, #0
	add	hl, sp
	push	hl
	ld	l, #0x06
	ld	a, #0x1c
	call	_vdp_print_hud
;src/games/g2_vscroll.c:51: }
	ld	sp, ix
	pop	ix
	ret
_G2_TOPI_PGT_S0:
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x7e	; 126
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x7e	; 126
	.db #0xff	; 255
	.db #0xdf	; 223
	.db #0xff	; 255
	.db #0x7e	; 126
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_TOPI_PGT_S1:
	.db #0x00	; 0
	.db #0x1e	; 30
	.db #0x3f	; 63
	.db #0x7f	; 127
	.db #0x7f	; 127
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1e	; 30
	.db #0x3f	; 63
	.db #0x7f	; 127
	.db #0x6f	; 111	'o'
	.db #0x7f	; 127
	.db #0x3f	; 63
	.db #0x1e	; 30
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_TOPI_PGT_S2:
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x1f	; 31
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x37	; 55	'7'
	.db #0x3f	; 63
	.db #0x1f	; 31
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_TOPI_PGT_S3:
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x1b	; 27
	.db #0x1f	; 31
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_TOPI_PGT_S4:
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x0d	; 13
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_TOPI_PGT_S5:
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xf8	; 248
	.db #0xf0	; 240
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xf8	; 248
	.db #0xf8	; 248
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_TOPI_PGT_S6:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xf8	; 248
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xfc	; 252
	.db #0x7c	; 124
	.db #0xfc	; 252
	.db #0xf8	; 248
	.db #0xf0	; 240
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_TOPI_PGT_S7:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x78	; 120	'x'
	.db #0xfc	; 252
	.db #0xfe	; 254
	.db #0xfe	; 254
	.db #0xfc	; 252
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x78	; 120	'x'
	.db #0xfc	; 252
	.db #0xfe	; 254
	.db #0xbe	; 190
	.db #0xfe	; 254
	.db #0xfc	; 252
	.db #0x78	; 120	'x'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_TOPI_CT:
	.db #0x11	; 17
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0xf1	; 241
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x11	; 17
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x11	; 17
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x11	; 17
_G2_FLOOR_PGT:
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xbd	; 189
	.db #0xff	; 255
	.db #0xdb	; 219
	.db #0xff	; 255
	.db #0x7e	; 126
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G2_FLOOR_CT:
	.db #0x31	; 49	'1'
	.db #0x21	; 33
	.db #0xc1	; 193
	.db #0x21	; 33
	.db #0x31	; 49	'1'
	.db #0x21	; 33
	.db #0xc1	; 193
	.db #0x21	; 33
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x11	; 17
_TOPI_BG_SPR:
	.db #0x03	; 3
	.db #0x02	; 2
	.dw _G2_TOPI_PGT_S0
	.dw _G2_TOPI_PGT_S1
	.dw _G2_TOPI_PGT_S2
	.dw _G2_TOPI_PGT_S3
	.dw _G2_TOPI_PGT_S4
	.dw _G2_TOPI_PGT_S5
	.dw _G2_TOPI_PGT_S6
	.dw _G2_TOPI_PGT_S7
	.dw _G2_TOPI_CT
	.dw _G2_TOPI_CT
	.dw _G2_TOPI_CT
	.dw _G2_TOPI_CT
	.dw _G2_TOPI_CT
	.dw _G2_TOPI_CT
	.dw _G2_TOPI_CT
	.dw _G2_TOPI_CT
___str_0:
	.ascii "SCOR"
	.db 0x00
___str_1:
	.ascii "FLR "
	.db 0x00
___str_2:
	.ascii "LIVE"
	.db 0x00
;src/games/g2_vscroll.c:53: static void g2_init(void) {
;	---------------------------------
; Function g2_init
; ---------------------------------
_g2_init:
	call	___sdcc_enter_ix
	ld	hl, #-16
	add	hl, sp
	ld	sp, hl
;src/games/g2_vscroll.c:57: backdrop_color = COL_BLACK;
	ld	hl, #_backdrop_color
	ld	(hl), #0x01
;src/games/g2_vscroll.c:58: vdp_write_reg(7, COL_BLACK);
	ld	l, #0x01
	ld	a, #0x07
	call	_vdp_write_reg
;src/games/g2_vscroll.c:59: vdp_load_hud_font(COL_WHITE, COL_BLACK);
	ld	l, #0x01
	ld	a, #0x0f
	call	_vdp_load_hud_font
;src/games/g2_vscroll.c:60: vdp_clear_pnt(0);
	xor	a, a
	call	_vdp_clear_pnt
;src/games/g2_vscroll.c:61: vdp_clear_sprites();
	call	_vdp_clear_sprites
;src/games/g2_vscroll.c:63: g2.px = INT_TO_FX(120);
	ld	hl, #0x0780
	ld	(_ws), hl
;src/games/g2_vscroll.c:64: g2.py = INT_TO_FX(16);
	ld	hl, #0x0100
	ld	((_ws + 2)), hl
;src/games/g2_vscroll.c:65: g2.pvx = 0;
	ld	h, l
	ld	((_ws + 4)), hl
;src/games/g2_vscroll.c:66: g2.pvy = 0;
	ld	((_ws + 6)), hl
;src/games/g2_vscroll.c:67: g2.grounded = 1;
	ld	hl, #_ws + 8
	ld	(hl), #0x01
;src/games/g2_vscroll.c:68: g2.facing = 1;
	ld	hl, #_ws + 9
	ld	(hl), #0x01
;src/games/g2_vscroll.c:69: g2.hammer_timer = 0;
	ld	hl, #_ws + 10
	ld	(hl), #0x00
;src/games/g2_vscroll.c:70: g2.current_floor = 0;
	ld	hl, #_ws + 11
	ld	(hl), #0x00
;src/games/g2_vscroll.c:71: g2.stall_timer = 0;
	ld	hl, #0x0000
	ld	((_ws + 12)), hl
;src/games/g2_vscroll.c:72: g2.bear_active = 0;
	ld	hl, #_ws + 14
	ld	(hl), #0x00
;src/games/g2_vscroll.c:73: g2.camera_y = 0;
	ld	hl, #0x0000
	ld	((_ws + 15)), hl
;src/games/g2_vscroll.c:74: g2.target_camera_y = 0;
	ld	((_ws + 17)), hl
;src/games/g2_vscroll.c:75: g2.in_bonus = 0;
	ld	hl, #_ws + 19
	ld	(hl), #0x00
;src/games/g2_vscroll.c:76: g2.bonus_timer = 40U * 60U;
	ld	hl, #0x0960
	ld	((_ws + 20)), hl
;src/games/g2_vscroll.c:77: g2.cleared = 0;
	ld	hl, #_ws + 22
	ld	(hl), #0x00
;src/games/g2_vscroll.c:78: g2.score = 0;
	ld	hl, #0x0000
	ld	((_ws + 23)), hl
	ld	((_ws + 23)+2), hl
;src/games/g2_vscroll.c:79: g2.lives = 3;
	ld	hl, #_ws + 31
	ld	(hl), #0x03
;src/games/g2_vscroll.c:82: for (fl = 0; fl < G2_NUM_FLOORS; fl++) {
	ld	-1 (ix), #0x00
;src/games/g2_vscroll.c:83: for (c = 0; c < G2_FLOOR_COLS; c++) {
00194$:
	ld	c, -1 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ex	de, hl
	ld	hl, #(_ws + 32)
	add	hl, de
	ex	(sp), hl
	ld	a, -1 (ix)
	sub	a, #0x04
	ld	a, #0x01
	jr	z, 00382$
	xor	a, a
00382$:
	ld	-14 (ix), a
	ld	hl, #(_ws + 32)
	add	hl, de
	ld	-13 (ix), l
	ld	-12 (ix), h
	ld	a, -1 (ix)
	sub	a, #0x04
	ld	a, #0x00
	rla
	ld	-11 (ix), a
	ld	a, -1 (ix)
	sub	a, #0x06
	ld	a, #0x00
	rla
	ld	-10 (ix), a
	ld	a, -1 (ix)
	sub	a, #0x08
	ld	a, #0x00
	rla
	ld	-9 (ix), a
	ld	hl, #(_ws + 32)
	add	hl, de
	ld	-8 (ix), l
	ld	-7 (ix), h
	ld	hl, #(_ws + 32)
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	hl, #(_ws + 32)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -1 (ix)
	sub	a, #0x02
	ld	a, #0x00
	rla
	ld	-2 (ix), a
	ld	c, #0x00
00119$:
;src/games/g2_vscroll.c:84: if (fl < 2) {
	ld	a, -2 (ix)
	or	a, a
	jr	z, 00111$
;src/games/g2_vscroll.c:85: g2.cells[fl][c] = 1; /* Normal Ice */
	ld	a, c
	add	a, -4 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -3 (ix)
	ld	h, a
	ld	(hl), #0x01
	jr	00120$
00111$:
;src/games/g2_vscroll.c:86: } else if (fl < 4) {
	ld	a, -11 (ix)
	or	a, a
	jr	z, 00108$
;src/games/g2_vscroll.c:87: g2.cells[fl][c] = 2; /* Hard Ice (2 hits) */
	ld	a, c
	add	a, -6 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -5 (ix)
	ld	h, a
	ld	(hl), #0x02
	jr	00120$
00108$:
;src/games/g2_vscroll.c:88: } else if (fl < 6) {
	ld	a, -10 (ix)
	or	a, a
	jr	z, 00105$
;src/games/g2_vscroll.c:89: g2.cells[fl][c] = (fl == 4) ? 4 : 5; /* Conveyor L / R */
	pop	hl
	push	hl
	ld	b, #0x00
	add	hl, bc
	ld	a, -14 (ix)
	or	a, a
	ld	a, #0x04
	jr	nz, 00134$
	ld	a, #0x05
00134$:
	ld	(hl), a
	jr	00120$
00105$:
;src/games/g2_vscroll.c:90: } else if (fl < 8) {
	ld	a, -9 (ix)
	or	a, a
	jr	z, 00102$
;src/games/g2_vscroll.c:91: g2.cells[fl][c] = (c < 4 || c >= 20) ? 6 : 1; /* Unbreakable rock + narrow ice */
	ld	l, -13 (ix)
	ld	h, -12 (ix)
	ld	b, #0x00
	add	hl, bc
	ld	a, c
	cp	a, #0x04
	jr	c, 00138$
	sub	a, #0x14
	jr	c, 00135$
00138$:
	ld	a, #0x06
	jr	00136$
00135$:
	ld	a, #0x01
00136$:
	ld	(hl), a
	jr	00120$
00102$:
;src/games/g2_vscroll.c:93: g2.cells[fl][c] = (c >= 6 && c < 18) ? 1 : 0;
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	b, #0x00
	add	hl, bc
	ld	a, c
	cp	a, #0x06
	jr	c, 00140$
	sub	a, #0x12
	jr	nc, 00140$
	ld	a, #0x01
	jr	00141$
00140$:
	xor	a, a
00141$:
	ld	(hl), a
00120$:
;src/games/g2_vscroll.c:83: for (c = 0; c < G2_FLOOR_COLS; c++) {
	inc	c
	ld	a, c
	sub	a, #0x18
	jp	c, 00119$
;src/games/g2_vscroll.c:82: for (fl = 0; fl < G2_NUM_FLOORS; fl++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x0e
	jp	c, 00194$
;src/games/g2_vscroll.c:99: for (i = 0; i < 4; i++) {
	ld	-1 (ix), #0x00
00123$:
;src/games/g2_vscroll.c:100: g2.topis[i].active = (i < 2) ? 1 : 0;
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	sub	a, c
	ld	-2 (ix), a
	ld	de, #(_ws + 368)
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	de, #0x0006
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -1 (ix)
	sub	a, #0x02
	jr	nc, 00145$
	ld	a, #0x01
	jr	00146$
00145$:
	xor	a, a
00146$:
	ld	-3 (ix), a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:101: g2.topis[i].x = INT_TO_FX((i == 0) ? 64 : 176);
	ld	de, #(_ws + 368)
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -1 (ix)
	or	a, a
	jr	nz, 00147$
	ld	-3 (ix), #0x40
	ld	-2 (ix), #0
	jr	00148$
00147$:
	ld	-3 (ix), #0xb0
	ld	-2 (ix), #0
00148$:
	ld	b, #0x04
00383$:
	sla	-3 (ix)
	rl	-2 (ix)
	djnz	00383$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:102: g2.topis[i].y = INT_TO_FX((i == 0) ? 96 : 136);
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	inc	hl
	inc	hl
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -1 (ix)
	or	a, a
	jr	nz, 00149$
	ld	-3 (ix), #0x60
	ld	-2 (ix), #0
	jr	00150$
00149$:
	ld	-3 (ix), #0x88
	ld	-2 (ix), #0
00150$:
	ld	b, #0x04
00384$:
	sla	-3 (ix)
	rl	-2 (ix)
	djnz	00384$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:103: g2.topis[i].vx = (i == 0) ? 10 : -10; /* 0.6 px/f */
	ld	de, #0x0004
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -1 (ix)
	or	a, a
	ld	a, #0x0a
	jr	z, 00152$
	ld	a, #0xf6
00152$:
	ld	-3 (ix), a
	rlca
	sbc	a, a
	ld	-2 (ix), a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:104: g2.topis[i].state = 0;
	ld	de, #0x0007
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/games/g2_vscroll.c:105: g2.topis[i].dir = (i == 0) ? 1 : -1;
	ld	de, #0x000a
	ld	(hl), d
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	a, -1 (ix)
	or	a, a
	ld	a, #0x01
	jr	z, 00154$
	ld	a, #0xff
00154$:
	ld	-4 (ix), a
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	a, -4 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:99: for (i = 0; i < 4; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jp	c, 00123$
;src/games/g2_vscroll.c:109: for (i = 0; i < G2_MAX_ICICLES; i++) {
	ld	-1 (ix), #0x00
00125$:
;src/games/g2_vscroll.c:110: g2.icicles[i].x_px = (uint8_t)(56 + i * 40);
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	sub	a, c
	add	a, #<((_ws + 412))
	ld	-7 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 412))
	ld	-6 (ix), a
	ld	a, -7 (ix)
	ld	-5 (ix), a
	ld	a, -6 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
	ld	c, a
	add	a, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, #0x38
	ld	-2 (ix), a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:111: g2.icicles[i].floor_idx = (uint8_t)(4 + (i & 1));
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	inc	hl
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -3 (ix)
	and	a, #0x01
	ld	-2 (ix), a
	inc	-2 (ix)
	inc	-2 (ix)
	inc	-2 (ix)
	inc	-2 (ix)
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:112: g2.icicles[i].phase = 0;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	inc	hl
	inc	hl
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/games/g2_vscroll.c:113: g2.icicles[i].timer = (uint16_t)(i * 45);
	ld	de, #0x0003
	ld	(hl), d
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	sub	a, c
	add	a, a
	add	a, a
	add	a, c
	ld	-4 (ix), a
	ld	-5 (ix), a
	ld	-4 (ix), #0x00
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	a, -5 (ix)
	ld	(hl), a
	inc	hl
	xor	a, a
	ld	(hl), a
;src/games/g2_vscroll.c:109: for (i = 0; i < G2_MAX_ICICLES; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jp	c, 00125$
;src/games/g2_vscroll.c:117: for (i = 0; i < G2_MAX_CLOUDS; i++) {
	ld	-1 (ix), #0x00
00127$:
;src/games/g2_vscroll.c:118: g2.clouds[i].x = INT_TO_FX(48 + (i & 1) * 80);
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	sub	a, c
	add	a, #<((_ws + 440))
	ld	-9 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 440))
	ld	-8 (ix), a
	ld	a, -9 (ix)
	ld	-7 (ix), a
	ld	a, -8 (ix)
	ld	-6 (ix), a
	ld	a, -1 (ix)
	ld	-5 (ix), a
	ld	-4 (ix), #0x00
	ld	a, -5 (ix)
	and	a, #0x01
	ld	c, a
	add	a, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	ld	-2 (ix), a
	ld	-11 (ix), a
	ld	-10 (ix), #0x00
	ld	de, #0x0030
	ld	l, -11 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	b, #0x04
00385$:
	sla	-3 (ix)
	rl	-2 (ix)
	djnz	00385$
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:119: g2.clouds[i].y_px = (uint16_t)(352 + i * 32);
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, -5 (ix)
	ld	-3 (ix), a
	ld	-2 (ix), #0x00
	ld	b, #0x05
00386$:
	sla	-3 (ix)
	rl	-2 (ix)
	djnz	00386$
	ld	de, #0x0160
	ld	l, -3 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -5 (ix)
	ld	-3 (ix), a
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:120: g2.clouds[i].width_px = (i & 1) ? 32 : 48;
	ld	de, #0x0004
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	a, -1 (ix)
	and	a, #0x01
	ld	-4 (ix), a
	xor	a, a
	ld	-3 (ix), a
	or	a, -4 (ix)
	ld	a, #0x20
	jr	nz, 00156$
	ld	a, #0x30
00156$:
	ld	-2 (ix), a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:121: g2.clouds[i].vx = (i & 1) ? -12 : 16; /* 0.75..1.0 px/f */
	ld	de, #0x0005
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
	xor	a, a
	or	a, -4 (ix)
	jr	z, 00157$
	ld	-2 (ix), #0xf4
	jr	00158$
00157$:
	ld	-2 (ix), #0x10
00158$:
	ld	a, -2 (ix)
	ld	-3 (ix), a
	rlca
	sbc	a, a
	ld	-2 (ix), a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:117: for (i = 0; i < G2_MAX_CLOUDS; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x06
	jp	c, 00127$
;src/games/g2_vscroll.c:125: for (i = 0; i < G2_MAX_VEGGIES; i++) {
	ld	-1 (ix), #0x00
00129$:
;src/games/g2_vscroll.c:126: g2.veggies[i].x_px = (uint8_t)(64 + ((i * 29) % 120));
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, #<((_ws + 482))
	ld	-9 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 482))
	ld	-8 (ix), a
	ld	a, -9 (ix)
	ld	-7 (ix), a
	ld	a, -8 (ix)
	ld	-6 (ix), a
	ld	a, -1 (ix)
	ld	-5 (ix), a
	ld	-4 (ix), #0x00
	ld	a, -5 (ix)
	ld	-3 (ix), a
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	sub	a, c
	add	a, a
	add	a, a
	add	a, c
	ld	l, #0x78
	call	__moduchar
	ld	-2 (ix), e
	ld	a, e
	add	a, #0x40
	ld	-2 (ix), a
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:127: g2.veggies[i].y_px = (uint16_t)(360 + i * 24);
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, -3 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, a
	ld	-2 (ix), a
	ld	-3 (ix), a
	ld	-2 (ix), #0x00
	ld	de, #0x0168
	ld	l, -3 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-11 (ix), l
	ld	-10 (ix), h
	ld	a, -11 (ix)
	ld	-3 (ix), a
	ld	a, -10 (ix)
	ld	-2 (ix), a
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:128: g2.veggies[i].points = veg_pts[i];
	ld	de, #0x0003
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, -5 (ix)
	ld	-3 (ix), a
	ld	-2 (ix), #0x00
	sla	-3 (ix)
	rl	-2 (ix)
	ld	de, #_g2_init_veg_pts_10000_42
	ld	l, -3 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, (hl)
	ld	-3 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-2 (ix), a
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:129: g2.veggies[i].collected = 0;
	ld	de, #0x0005
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	(hl), #0x00
;src/games/g2_vscroll.c:125: for (i = 0; i < G2_MAX_VEGGIES; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x08
	jp	c, 00129$
;src/games/g2_vscroll.c:132: g2.nitpicker_active = 1;
	ld	hl, #(_ws + 538)
	ld	(hl), #0x01
;src/games/g2_vscroll.c:133: g2.nitpicker_x = INT_TO_FX(48);
	ld	hl, #0x0300
	ld	((_ws + 530)), hl
;src/games/g2_vscroll.c:134: g2.nitpicker_y = INT_TO_FX(260);
	ld	hl, #0x1040
	ld	((_ws + 532)), hl
;src/games/g2_vscroll.c:135: g2.nitpicker_vx = 18;
	ld	hl, #0x0012
	ld	((_ws + 534)), hl
;src/games/g2_vscroll.c:136: g2.nitpicker_vy = 6;
	ld	l, #0x06
	ld	((_ws + 536)), hl
;src/games/g2_vscroll.c:137: g2.condor_x = INT_TO_FX(128);
	ld	hl, #0x0800
	ld	((_ws + 539)), hl
;src/games/g2_vscroll.c:138: g2.condor_dir = 1;
	ld	hl, #(_ws + 541)
	ld	(hl), #0x01
;src/games/g2_vscroll.c:140: g2_draw_side_hud();
	call	_g2_draw_side_hud
;src/games/g2_vscroll.c:141: psg_play_bgm(BGM_G2_A, 0, 0);
	ld	hl, #_BGM_G2_A
	ld	de, #0x0000
	push	de
	call	_psg_play_bgm
;src/games/g2_vscroll.c:142: }
	ld	sp, ix
	pop	ix
	ret
_g2_init_veg_pts_10000_42:
	.dw #0x012c
	.dw #0x01f4
	.dw #0x0320
	.dw #0x04b0
	.dw #0x05dc
	.dw #0x07d0
	.dw #0x09c4
	.dw #0x0bb8
;src/games/g2_vscroll.c:144: static void g2_update(void) {
;	---------------------------------
; Function g2_update
; ---------------------------------
_g2_update:
	call	___sdcc_enter_ix
	ld	hl, #-13
	add	hl, sp
	ld	sp, hl
;src/games/g2_vscroll.c:148: if (g2.cleared) return;
	ld	a, (#(_ws + 22) + 0)
	or	a, a
	jp	nz, 00255$
;src/games/g2_vscroll.c:149: if (g2.hammer_timer > 0) g2.hammer_timer--;
	ld	a, (#(_ws + 10) + 0)
	or	a, a
	jr	z, 00104$
	dec	a
	ld	(#(_ws + 10)), a
00104$:
;src/games/g2_vscroll.c:152: if (g2.camera_y < g2.target_camera_y) g2.camera_y += 2;
	ld	hl, #(_ws + 15)
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-5 (ix), a
	ld	hl, #(_ws + 17)
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	ld	a, -6 (ix)
	ld	-2 (ix), a
	ld	a, -5 (ix)
	ld	-1 (ix), a
	ld	a, -6 (ix)
	sub	a, -4 (ix)
	ld	a, -5 (ix)
	sbc	a, -3 (ix)
	jr	nc, 00108$
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	inc	hl
	ld	((_ws + 15)), hl
	jr	00109$
00108$:
;src/games/g2_vscroll.c:153: else if (g2.camera_y > g2.target_camera_y) g2.camera_y -= 2;
	ld	a, -4 (ix)
	sub	a, -6 (ix)
	ld	a, -3 (ix)
	sbc	a, -5 (ix)
	jr	nc, 00109$
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	dec	hl
	dec	hl
	ld	((_ws + 15)), hl
00109$:
;src/games/g2_vscroll.c:154: if (g2.camera_y > 560) g2.camera_y = 560;
	ld	hl, (#(_ws + 15) + 0)
	ld	a, #0x30
	cp	a, l
	ld	a, #0x02
	sbc	a, h
	jr	nc, 00111$
	ld	hl, #0x0230
	ld	((_ws + 15)), hl
00111$:
;src/games/g2_vscroll.c:157: if (g2.in_bonus && g2.bonus_timer > 0) {
	ld	a, (#(_ws + 19) + 0)
	or	a, a
	jr	z, 00115$
	ld	hl, (#(_ws + 20) + 0)
	ld	a, h
	or	a, l
	jr	z, 00115$
;src/games/g2_vscroll.c:158: g2.bonus_timer--;
	dec	hl
	ld	((_ws + 20)), hl
;src/games/g2_vscroll.c:159: if (g2.bonus_timer == 0) {
	ld	a, h
	or	a, l
	jr	nz, 00115$
;src/games/g2_vscroll.c:160: g2.in_bonus = 0;
	ld	hl, #(_ws + 19)
	ld	(hl), #0x00
;src/games/g2_vscroll.c:161: g2.py = INT_TO_FX(296);
	ld	hl, #0x1280
	ld	((_ws + 2)), hl
;src/games/g2_vscroll.c:162: g2.target_camera_y = 240;
	ld	hl, #0x00f0
	ld	((_ws + 17)), hl
00115$:
;src/games/g2_vscroll.c:167: if (g2.grounded) {
	ld	hl, #(_ws + 8)
	ld	c, (hl)
	ld	a, c
	or	a, a
	jp	z, 00146$
;src/games/g2_vscroll.c:168: fx16_t accel = (g2.current_floor < 2) ? 1 : 2;
	ld	hl, #_ws + 11
	ld	c, (hl)
	ld	a, c
	sub	a, #0x02
	jr	nc, 00257$
	ld	e, #0x01
	jr	00258$
00257$:
	ld	e, #0x02
00258$:
	ld	d, #0x00
;src/games/g2_vscroll.c:169: if (input.held & BTN_LEFT) {
	ld	a, (#_input + 0)
	bit	2, a
	jr	z, 00132$
;src/games/g2_vscroll.c:170: g2.facing = 0;
	ld	hl, #_ws + 9
	ld	(hl), #0x00
;src/games/g2_vscroll.c:171: g2.pvx -= accel;
	ld	hl, (#(_ws + 4) + 0)
	cp	a, a
	sbc	hl, de
	ex	de, hl
	ld	((_ws + 4)), de
;src/games/g2_vscroll.c:172: if (g2.pvx < -28) g2.pvx = -28;
	ld	a, e
	sub	a, #0xe4
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x7f
	jp	nc, 00147$
	ld	hl, #0xffe4
	ld	((_ws + 4)), hl
	jp	00147$
00132$:
;src/games/g2_vscroll.c:173: } else if (input.held & BTN_RIGHT) {
	ld	hl, #_input+0
;src/games/g2_vscroll.c:171: g2.pvx -= accel;
;src/games/g2_vscroll.c:173: } else if (input.held & BTN_RIGHT) {
	bit	3, (hl)
	jr	z, 00129$
;src/games/g2_vscroll.c:174: g2.facing = 1;
	ld	hl, #_ws + 9
	ld	(hl), #0x01
;src/games/g2_vscroll.c:175: g2.pvx += accel;
	ld	hl, (#(_ws + 4) + 0)
	add	hl, de
	ld	((_ws + 4)), hl
;src/games/g2_vscroll.c:176: if (g2.pvx > 28) g2.pvx = 28;
	ld	a, #0x1c
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jp	po, 00913$
	xor	a, #0x80
00913$:
	jp	p, 00147$
	ld	hl, #0x001c
	ld	((_ws + 4)), hl
	jr	00147$
00129$:
;src/games/g2_vscroll.c:177: } else if (g2.current_floor >= 2) {
	ld	a, c
	sub	a, #0x02
	jr	c, 00147$
;src/games/g2_vscroll.c:178: if (g2.pvx > 0) g2.pvx -= 2;
	ld	hl, (#(_ws + 4) + 0)
	xor	a, a
	cp	a, l
	sbc	a, h
	jp	po, 00914$
	xor	a, #0x80
00914$:
	jp	p, 00124$
	dec	hl
	dec	hl
	ld	((_ws + 4)), hl
	jr	00147$
00124$:
;src/games/g2_vscroll.c:179: else if (g2.pvx < 0) g2.pvx += 2;
	bit	7, h
	jr	z, 00147$
	inc	hl
	inc	hl
	ld	((_ws + 4)), hl
	jr	00147$
00146$:
;src/games/g2_vscroll.c:181: } else if (air_control_mode == 1) {
	ld	a, (_air_control_mode)
	dec	a
	jr	nz, 00147$
;src/games/g2_vscroll.c:183: if (input.held & BTN_LEFT) {
	ld	a, (#_input + 0)
	bit	2, a
	jr	z, 00141$
;src/games/g2_vscroll.c:184: g2.facing = 0;
	ld	hl, #_ws + 9
	ld	(hl), #0x00
;src/games/g2_vscroll.c:185: g2.pvx -= 2;
	ld	bc, (#(_ws + 4) + 0)
	dec	bc
	dec	bc
	ld	((_ws + 4)), bc
;src/games/g2_vscroll.c:186: if (g2.pvx < -16) g2.pvx = -16;
	ld	a, c
	sub	a, #0xf0
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x7f
	jr	nc, 00147$
	ld	hl, #0xfff0
	ld	((_ws + 4)), hl
	jr	00147$
00141$:
;src/games/g2_vscroll.c:187: } else if (input.held & BTN_RIGHT) {
	ld	a, (#_input + 0)
	bit	3, a
	jr	z, 00147$
;src/games/g2_vscroll.c:188: g2.facing = 1;
	ld	hl, #_ws + 9
	ld	(hl), #0x01
;src/games/g2_vscroll.c:189: g2.pvx += 2;
	ld	hl, (#(_ws + 4) + 0)
	inc	hl
	inc	hl
	ld	((_ws + 4)), hl
;src/games/g2_vscroll.c:190: if (g2.pvx > 16) g2.pvx = 16;
	ld	a, #0x10
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jp	po, 00919$
	xor	a, #0x80
00919$:
	jp	p, 00147$
	ld	hl, #0x0010
	ld	((_ws + 4)), hl
00147$:
;src/games/g2_vscroll.c:195: if (input.pressed & BTN_B) {
	ld	a, (#(_input + 2) + 0)
	bit	5, a
	jr	z, 00149$
;src/games/g2_vscroll.c:196: g2.hammer_timer = 12;
	ld	hl, #(_ws + 10)
	ld	(hl), #0x0c
;src/games/g2_vscroll.c:197: psg_play_sfx(SFX_SHOT);
	ld	a, #0x06
	call	_psg_play_sfx
00149$:
;src/games/g2_vscroll.c:201: if (g2.grounded && input_consume_buffer(BTN_A)) {
;src/games/g2_vscroll.c:202: g2.pvy = 76; /* upward in world Y (Y=0 at bottom, Y=560 at peak) */
;src/games/g2_vscroll.c:201: if (g2.grounded && input_consume_buffer(BTN_A)) {
	ld	a, (#(_ws + 8) + 0)
	or	a, a
	jr	z, 00151$
	ld	a, #0x10
	call	_input_consume_buffer
	or	a, a
	jr	z, 00151$
;src/games/g2_vscroll.c:202: g2.pvy = 76; /* upward in world Y (Y=0 at bottom, Y=560 at peak) */
	ld	hl, #0x004c
	ld	((_ws + 6)), hl
;src/games/g2_vscroll.c:203: g2.grounded = 0;
	ld	hl, #(_ws + 8)
	ld	(hl), #0x00
;src/games/g2_vscroll.c:204: psg_play_sfx(SFX_JUMP);
	ld	a, #0x01
	call	_psg_play_sfx
00151$:
;src/games/g2_vscroll.c:208: g2.pvy -= 4;
	ld	hl, (#(_ws + 6) + 0)
	ld	bc, #0xfffc
	add	hl,bc
	ld	c, l
	ld	b, h
	ld	((_ws + 6)), bc
;src/games/g2_vscroll.c:209: if (g2.pvy < -64) g2.pvy = -64;
	ld	a, c
	sub	a, #0xc0
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x7f
	jr	nc, 00154$
	ld	hl, #0xffc0
	ld	((_ws + 6)), hl
00154$:
;src/games/g2_vscroll.c:211: g2.px += g2.pvx;
	ld	bc, (#_ws + 0)
	ld	hl, (#_ws + 4)
	add	hl, bc
	ld	(_ws), hl
;src/games/g2_vscroll.c:212: if (FX_TO_INT(g2.px) < 32) g2.px = INT_TO_FX(212);
	ld	b, #0x04
00921$:
	sra	h
	rr	l
	djnz	00921$
	ld	a, l
	sub	a, #0x20
	ld	a, h
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00156$
	ld	hl, #0x0d40
	ld	(_ws), hl
00156$:
;src/games/g2_vscroll.c:213: if (FX_TO_INT(g2.px) > 212) g2.px = INT_TO_FX(32);
	ld	hl, (#_ws + 0)
	ld	b, #0x04
00922$:
	sra	h
	rr	l
	djnz	00922$
	ld	a, #0xd4
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jp	po, 00923$
	xor	a, #0x80
00923$:
	jp	p, 00158$
	ld	hl, #0x0200
	ld	(_ws), hl
00158$:
;src/games/g2_vscroll.c:215: g2.py += g2.pvy;
	ld	bc, (#(_ws + 2) + 0)
	ld	hl, (#(_ws + 6) + 0)
	add	hl, bc
	ld	((_ws + 2)), hl
;src/games/g2_vscroll.c:216: if (FX_TO_INT(g2.py) < 8) {
	ld	b, #0x04
00924$:
	sra	h
	rr	l
	djnz	00924$
	ld	a, l
	sub	a, #0x08
	ld	a, h
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00160$
;src/games/g2_vscroll.c:217: g2.py = INT_TO_FX(8);
	ld	hl, #0x0080
	ld	((_ws + 2)), hl
;src/games/g2_vscroll.c:218: g2.pvy = 0;
	ld	l, h
	ld	((_ws + 6)), hl
;src/games/g2_vscroll.c:219: g2.grounded = 1;
	ld	hl, #(_ws + 8)
	ld	(hl), #0x01
00160$:
;src/games/g2_vscroll.c:222: py_i = FX_TO_INT(g2.py);
	ld	bc, (#(_ws + 2) + 0)
	ld	a, #0x04
00925$:
	sra	b
	rr	c
	dec	a
	jr	nz, 00925$
;src/games/g2_vscroll.c:223: fl = (uint8_t)(py_i / 40);
	ld	l, c
	ld	h, b
	push	bc
	ld	de, #0x0028
	call	__divsint
	pop	bc
;src/games/g2_vscroll.c:235: g2.score += 10;
;src/games/g2_vscroll.c:224: if (fl < G2_NUM_FLOORS) {
	ld	a, e
	sub	a, #0x0e
	jp	nc, 00185$
;src/games/g2_vscroll.c:225: int16_t local_y = py_i - (int16_t)(fl * 40);
	ld	-1 (ix), e
	ld	a, e
	push	de
	ld	e, a
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	pop	de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	d, l
	ld	l, h
	ld	a, c
	sub	a, d
	ld	c, a
	ld	a, b
	sbc	a, l
	ld	b, a
;src/games/g2_vscroll.c:226: c = (uint8_t)((FX_TO_INT(g2.px) - 32) >> 3);
	ld	hl, (#_ws + 0)
	ld	a, #0x04
00926$:
	sra	h
	rr	l
	dec	a
	jr	nz, 00926$
	ld	a, l
	add	a, #0xe0
	ld	d, a
	ld	a, h
	adc	a, #0xff
	ld	l, #0x03
00927$:
	sra	a
	rr	d
	dec	l
	jr	nz, 00927$
;src/games/g2_vscroll.c:227: if (c < G2_FLOOR_COLS) {
	ld	-5 (ix), d
	ld	a, d
	sub	a, #0x18
	jp	nc, 00185$
;src/games/g2_vscroll.c:229: if (g2.pvy > 0 && local_y >= 32 && fl + 1 < G2_NUM_FLOORS) {
	ld	hl, (#(_ws + 6) + 0)
;src/games/g2_vscroll.c:230: uint8_t cell = g2.cells[fl + 1][c];
;src/games/g2_vscroll.c:229: if (g2.pvy > 0 && local_y >= 32 && fl + 1 < G2_NUM_FLOORS) {
	xor	a, a
	cp	a, l
	sbc	a, h
	jp	po, 00928$
	xor	a, #0x80
00928$:
	jp	p, 00171$
	ld	a, c
	sub	a, #0x20
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x80
	jp	c, 00171$
	ld	a, -1 (ix)
	inc	a
	cp	a, #0x0e
	jp	nc, 00171$
;src/games/g2_vscroll.c:230: uint8_t cell = g2.cells[fl + 1][c];
	push	de
	ld	e, a
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	pop	de
	ld	a, l
	add	a, #<((_ws + 32))
	ld	d, a
	ld	a, h
	adc	a, #>((_ws + 32))
	ld	l, a
	ld	a, d
	add	a, -5 (ix)
	ld	-2 (ix), a
	ld	a, l
	adc	a, #0x00
	ld	-1 (ix), a
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	a, (hl)
;src/games/g2_vscroll.c:231: if (cell > 0 && cell < 6) {
	or	a, a
	jr	z, 00167$
	cp	a, #0x06
	jr	nc, 00167$
;src/games/g2_vscroll.c:232: if (cell == 2) g2.cells[fl + 1][c] = 3;
	cp	a, #0x02
	jr	nz, 00162$
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	(hl), #0x03
	jr	00163$
00162$:
;src/games/g2_vscroll.c:234: g2.cells[fl + 1][c] = 0;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	(hl), #0x00
;src/games/g2_vscroll.c:235: g2.score += 10;
	ld	hl, #(_ws + 23)
	ld	a, (hl)
	inc	hl
	ld	d, (hl)
	inc	hl
	inc	hl
	push	af
	ld	a, (hl)
	dec	hl
	ld	l, (hl)
	ld	h, a
	pop	af
	add	a, #0x0a
	ld	-4 (ix), a
	ld	a, d
	adc	a, #0x00
	ld	-3 (ix), a
	ld	a, l
	adc	a, #0x00
	ld	-2 (ix), a
	ld	a, h
	adc	a, #0x00
	ld	-1 (ix), a
	push	de
	push	bc
	ld	de, #(_ws + 23)
	ld	hl, #13
	add	hl, sp
	ld	bc, #0x0004
	ldir
	pop	bc
	pop	de
;src/games/g2_vscroll.c:236: psg_play_sfx(SFX_BREAK);
	push	bc
	push	de
	ld	a, #0x04
	call	_psg_play_sfx
	pop	de
	pop	bc
00163$:
;src/games/g2_vscroll.c:238: g2.pvy = -8;
	ld	hl, #0xfff8
	ld	((_ws + 6)), hl
	jr	00171$
00167$:
;src/games/g2_vscroll.c:239: } else if (cell == 6) {
	cp	a, #0x06
	jr	nz, 00171$
;src/games/g2_vscroll.c:240: g2.pvy = -8;
	ld	hl, #0xfff8
	ld	((_ws + 6)), hl
00171$:
;src/games/g2_vscroll.c:244: if (g2.pvy <= 0 && local_y <= 8 && g2.cells[fl][c] > 0) {
	ld	hl, (#(_ws + 6) + 0)
	xor	a, a
	cp	a, l
	sbc	a, h
	jp	po, 00933$
	xor	a, #0x80
00933$:
	jp	m, 00185$
	ld	a, #0x08
	cp	a, c
	ld	a, #0x00
	sbc	a, b
	jp	po, 00934$
	xor	a, #0x80
00934$:
	jp	m, 00185$
	push	de
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	pop	de
	ld	bc, #(_ws + 32)
	add	hl, bc
	ld	a, l
	add	a, -5 (ix)
	ld	c, a
	ld	a, h
	adc	a, #0x00
	ld	b, a
	ld	a, (bc)
	or	a, a
	jr	z, 00185$
;src/games/g2_vscroll.c:245: g2.py = INT_TO_FX((int16_t)(fl * 40 + 8));
	ld	a, -7 (ix)
	add	a, #0x08
	ld	l, a
	ld	a, -6 (ix)
	adc	a, #0x00
	ld	h, a
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	((_ws + 2)), hl
;src/games/g2_vscroll.c:246: g2.pvy = 0;
	ld	hl, #0x0000
	ld	((_ws + 6)), hl
;src/games/g2_vscroll.c:247: g2.grounded = 1;
	ld	hl, #(_ws + 8)
	ld	(hl), #0x01
;src/games/g2_vscroll.c:248: if (g2.cells[fl][c] == 4) g2.px -= 12; /* Conveyor L */
	ld	a, (bc)
	cp	a, #0x04
	jr	nz, 00175$
	ld	hl, (#_ws + 0)
	ld	a, l
	add	a, #0xf4
	ld	l, a
	ld	a, h
	adc	a, #0xff
	ld	h, a
	ld	(_ws), hl
00175$:
;src/games/g2_vscroll.c:249: if (g2.cells[fl][c] == 5) g2.px += 12; /* Conveyor R */
	ld	a, (bc)
	cp	a, #0x05
	jr	nz, 00185$
	ld	hl, (#_ws + 0)
	ld	bc, #0x000c
	add	hl, bc
	ld	(_ws), hl
00185$:
;src/games/g2_vscroll.c:255: if (fl != g2.current_floor) {
	ld	hl, #(_ws + 11)
;src/games/g2_vscroll.c:257: g2.stall_timer = 0;
;src/games/g2_vscroll.c:255: if (fl != g2.current_floor) {
	ld	a, e
	sub	a, (hl)
	jr	z, 00193$
;src/games/g2_vscroll.c:256: g2.current_floor = fl;
	ld	hl, #(_ws + 11)
	ld	(hl), e
;src/games/g2_vscroll.c:257: g2.stall_timer = 0;
	ld	hl, #0x0000
	ld	((_ws + 12)), hl
;src/games/g2_vscroll.c:258: if (fl >= 8) g2.in_bonus = 1;
	ld	a, e
	sub	a, #0x08
	jr	c, 00187$
	ld	hl, #(_ws + 19)
	ld	(hl), #0x01
00187$:
;src/games/g2_vscroll.c:259: if (fl * 40 > (int16_t)g2.target_camera_y + 80) {
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ex	de, hl
	ld	hl, (#(_ws + 17) + 0)
	ld	bc, #0x0050
	add	hl, bc
	ld	a, l
	sub	a, e
	ld	a, h
	sbc	a, d
	jp	po, 00940$
	xor	a, #0x80
00940$:
	jp	p, 00396$
;src/games/g2_vscroll.c:260: g2.target_camera_y = (uint16_t)(fl * 40 - 40);
	ld	a, e
	add	a, #0xd8
	ld	l, a
	ld	a, d
	adc	a, #0xff
	ld	h, a
	ld	((_ws + 17)), hl
	jr	00396$
00193$:
;src/games/g2_vscroll.c:263: g2.stall_timer++;
	ld	hl, (#(_ws + 12) + 0)
	inc	hl
	ld	((_ws + 12)), hl
;src/games/g2_vscroll.c:264: if (g2.stall_timer >= 600) {
	ld	de, #0x0258
	cp	a, a
	sbc	hl, de
	jr	c, 00396$
;src/games/g2_vscroll.c:265: g2.stall_timer = 0;
	ld	hl, #0x0000
	ld	((_ws + 12)), hl
;src/games/g2_vscroll.c:266: g2.bear_active = 1;
	ld	hl, #_ws + 14
	ld	(hl), #0x01
;src/games/g2_vscroll.c:267: g2.target_camera_y += 40; /* Force scroll up 1 floor */
	ld	hl, (#(_ws + 17) + 0)
	ld	bc, #0x0028
	add	hl, bc
	ld	((_ws + 17)), hl
;src/games/g2_vscroll.c:268: psg_play_sfx(SFX_WARP);
	ld	a, #0x08
	call	_psg_play_sfx
;src/games/g2_vscroll.c:273: for (i = 0; i < 4; i++) {
00396$:
	ld	-1 (ix), #0x00
00248$:
;src/games/g2_vscroll.c:274: G2Topi *t = &g2.topis[i];
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	sub	a, c
	add	a, #<((_ws + 368))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_ws + 368))
	ld	-13 (ix), c
	ld	-12 (ix), a
;src/games/g2_vscroll.c:275: if (!t->active) continue;
	pop	bc
	push	bc
	ld	hl, #6
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jp	z, 00211$
;src/games/g2_vscroll.c:276: if (t->state == 1) {
	ld	de, #0x0007
	pop	hl
	push	hl
	add	hl, de
	ld	-11 (ix), l
	ld	-10 (ix), h
	pop	bc
	pop	hl
	push	hl
	push	bc
	ld	l, (hl)
;src/games/g2_vscroll.c:277: t->stun_timer--;
	ld	a, -13 (ix)
	add	a, #0x09
	ld	-9 (ix), a
	ld	a, -12 (ix)
	adc	a, #0x00
	ld	-8 (ix), a
;src/games/g2_vscroll.c:276: if (t->state == 1) {
	dec	l
	jr	nz, 00200$
;src/games/g2_vscroll.c:277: t->stun_timer--;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, (hl)
	dec	a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:278: if (t->stun_timer == 0) t->state = 0;
	or	a, a
	jp	nz, 00211$
	pop	de
	pop	hl
	push	hl
	push	de
	ld	(hl), #0x00
;src/games/g2_vscroll.c:279: continue;
	jp	00211$
00200$:
;src/games/g2_vscroll.c:281: t->x += t->vx;
	ld	a, -13 (ix)
	ld	-7 (ix), a
	ld	a, -12 (ix)
	ld	-6 (ix), a
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	de, #0x0004
	pop	hl
	push	hl
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	add	hl, bc
	ex	de, hl
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/games/g2_vscroll.c:282: if (FX_TO_INT(t->x) < 36 || FX_TO_INT(t->x) > 204) {
	ld	b, #0x04
00943$:
	sra	d
	rr	e
	djnz	00943$
	ld	a, e
	sub	a, #0x24
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00201$
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, (hl)
	ld	-3 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-2 (ix), a
	ld	b, #0x04
00944$:
	sra	-2 (ix)
	rr	-3 (ix)
	djnz	00944$
	ld	c, -3 (ix)
	ld	b, -2 (ix)
	ld	a, #0xcc
	cp	a, c
	ld	a, #0x00
	sbc	a, b
	jp	po, 00945$
	xor	a, #0x80
00945$:
	jp	p, 00202$
00201$:
;src/games/g2_vscroll.c:283: t->vx = -t->vx;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	inc	hl
	ld	b, (hl)
	neg
	ld	c, a
	sbc	a, a
	sub	a, b
	ld	b, a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
;src/games/g2_vscroll.c:284: t->dir = -t->dir;
	pop	hl
	push	hl
	ld	de, #0x000a
	add	hl, de
	ld	a, (hl)
	neg
	ld	(hl), a
00202$:
;src/games/g2_vscroll.c:286: if (g2.hammer_timer > 0) {
	ld	a, (#(_ws + 10) + 0)
	or	a, a
	jp	z, 00211$
;src/games/g2_vscroll.c:287: int16_t dx = FX_TO_INT(g2.px) - FX_TO_INT(t->x);
	ld	hl, (#_ws + 0)
	ld	a, l
	ld	c, h
	ld	b, #0x04
00946$:
	sra	c
	rr	a
	djnz	00946$
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	b, #0x04
00947$:
	sra	d
	rr	e
	djnz	00947$
	sub	a, e
	ld	e, a
	ld	a, c
	sbc	a, d
	ld	d, a
;src/games/g2_vscroll.c:288: int16_t dy = FX_TO_INT(g2.py) - FX_TO_INT(t->y);
	ld	hl, (#(_ws + 2) + 0)
	ld	a, l
	ld	c, h
	ld	b, #0x04
00948$:
	sra	c
	rr	a
	djnz	00948$
	pop	hl
	push	hl
	inc	hl
	inc	hl
	push	af
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	pop	af
	ld	b, #0x04
00949$:
	sra	h
	rr	l
	djnz	00949$
	sub	a, l
	ld	l, a
	ld	a, c
	sbc	a, h
	ld	c, a
;src/games/g2_vscroll.c:289: if (dx > -18 && dx < 18 && dy > -14 && dy < 14) {
	ld	a, #0xee
	cp	a, e
	ld	a, #0xff
	sbc	a, d
	jp	po, 00950$
	xor	a, #0x80
00950$:
	jp	p, 00211$
	ld	a, e
	sub	a, #0x12
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00211$
	ld	a, #0xf2
	cp	a, l
	ld	a, #0xff
	sbc	a, c
	jp	po, 00951$
	xor	a, #0x80
00951$:
	jp	p, 00211$
	ld	a, l
	sub	a, #0x0e
	ld	a, c
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00211$
;src/games/g2_vscroll.c:290: t->state = 1;
	pop	de
	pop	hl
	push	hl
	push	de
	ld	(hl), #0x01
;src/games/g2_vscroll.c:291: t->stun_timer = 120;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), #0x78
;src/games/g2_vscroll.c:292: g2.score += 400;
	ld	hl, (#(_ws + 23) + 0)
	ld	bc, (#(_ws + 23) + 2)
	push	de
	ld	de, #0x0190
	add	hl, de
	pop	de
	jr	nc, 00952$
	inc	bc
00952$:
	ld	((_ws + 23)), hl
	ld	((_ws + 23)+2), bc
;src/games/g2_vscroll.c:293: psg_play_sfx(SFX_STOMP);
	ld	a, #0x03
	call	_psg_play_sfx
00211$:
;src/games/g2_vscroll.c:273: for (i = 0; i < 4; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jp	c, 00248$
;src/games/g2_vscroll.c:299: for (i = 0; i < G2_MAX_ICICLES; i++) {
	ld	-1 (ix), #0x00
00249$:
;src/games/g2_vscroll.c:300: G2Icicle *ic = &g2.icicles[i];
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	sub	a, c
	add	a, #<((_ws + 412))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_ws + 412))
	ld	b, a
;src/games/g2_vscroll.c:301: ic->timer++;
	ld	e, c
	ld	d, b
	inc	de
	inc	de
	inc	de
	ld	l, e
	ld	h, d
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	inc	hl
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	l, e
	ld	h, d
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:302: if (ic->phase == 0 && ic->timer >= 180) {
	ld	hl, #0x0002
	add	hl, bc
;src/games/g2_vscroll.c:305: } else if (ic->phase == 1 && ic->timer >= 30) {
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	a, (hl)
;src/games/g2_vscroll.c:302: if (ic->phase == 0 && ic->timer >= 180) {
	ld	-4 (ix), a
	or	a, a
	jr	nz, 00222$
	ld	l, e
	ld	h, d
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	-3 (ix), a
	ld	-2 (ix), h
	ld	a, -3 (ix)
	sub	a, #0xb4
	ld	a, -2 (ix)
	sbc	a, #0x00
	jr	c, 00222$
;src/games/g2_vscroll.c:303: ic->phase = 1;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), #0x01
;src/games/g2_vscroll.c:304: ic->timer = 0;
	xor	a, a
	ld	(de), a
	inc	de
	ld	(de), a
	jp	00250$
00222$:
;src/games/g2_vscroll.c:307: ic->y_px = INT_TO_FX((int16_t)(ic->floor_idx * 40 + 32));
	ld	hl, #0x0005
	add	hl, bc
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/games/g2_vscroll.c:305: } else if (ic->phase == 1 && ic->timer >= 30) {
	ld	a, -4 (ix)
	dec	a
	jr	nz, 00218$
	ld	l, e
	ld	h, d
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	sub	a, #0x1e
	ld	a, h
	sbc	a, #0x00
	jr	c, 00218$
;src/games/g2_vscroll.c:306: ic->phase = 2;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), #0x02
;src/games/g2_vscroll.c:307: ic->y_px = INT_TO_FX((int16_t)(ic->floor_idx * 40 + 32));
	inc	bc
	ld	a, (bc)
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	bc, #0x0020
	add	hl, bc
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	c, l
	ld	b, h
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
	jr	00250$
00218$:
;src/games/g2_vscroll.c:308: } else if (ic->phase == 2) {
	ld	a, -4 (ix)
	sub	a, #0x02
	jr	nz, 00250$
;src/games/g2_vscroll.c:309: ic->y_px -= 48; /* 3.0 px/f downward */
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	a, c
	add	a, #0xd0
	ld	c, a
	ld	a, b
	adc	a, #0xff
	ld	b, a
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
;src/games/g2_vscroll.c:310: if (FX_TO_INT(ic->y_px) < (int16_t)g2.camera_y) {
	ld	a, #0x04
00957$:
	sra	b
	rr	c
	dec	a
	jr	nz, 00957$
	ld	hl, (#(_ws + 15) + 0)
	ld	a, c
	sub	a, l
	ld	a, b
	sbc	a, h
	jp	po, 00958$
	xor	a, #0x80
00958$:
	jp	p, 00250$
;src/games/g2_vscroll.c:311: ic->phase = 0;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), #0x00
;src/games/g2_vscroll.c:312: ic->timer = 0;
	xor	a, a
	ld	(de), a
	inc	de
	ld	(de), a
00250$:
;src/games/g2_vscroll.c:299: for (i = 0; i < G2_MAX_ICICLES; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jp	c, 00249$
;src/games/g2_vscroll.c:318: for (i = 0; i < G2_MAX_CLOUDS; i++) {
	ld	-1 (ix), #0x00
00251$:
;src/games/g2_vscroll.c:319: g2.clouds[i].x += g2.clouds[i].vx;
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	sub	a, c
	add	a, #<((_ws + 440))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_ws + 440))
	ld	d, a
	ld	c, e
	ld	b, d
	ld	a, (bc)
	ld	-5 (ix), a
	inc	bc
	ld	a, (bc)
	ld	-4 (ix), a
	dec	bc
	ld	hl, #0x0005
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	a, (hl)
	inc	hl
	ld	d, (hl)
	add	a, -5 (ix)
	ld	e, a
	ld	a, d
	adc	a, -4 (ix)
	ld	d, a
	ld	l, c
	ld	h, b
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/games/g2_vscroll.c:320: if (FX_TO_INT(g2.clouds[i].x) < 32 || FX_TO_INT(g2.clouds[i].x) > 192) {
	ld	a, #0x04
00959$:
	sra	d
	rr	e
	dec	a
	jr	nz, 00959$
	ld	a, e
	sub	a, #0x20
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00226$
	ld	l, c
	ld	h, b
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	b, #0x04
00960$:
	sra	d
	rr	e
	djnz	00960$
	ld	a, #0xc0
	cp	a, e
	ld	a, #0x00
	sbc	a, d
	jp	po, 00961$
	xor	a, #0x80
00961$:
	jp	p, 00252$
00226$:
;src/games/g2_vscroll.c:321: g2.clouds[i].vx = -g2.clouds[i].vx;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	xor	a, a
	sub	a, c
	ld	c, a
	sbc	a, a
	sub	a, b
	ld	b, a
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
00252$:
;src/games/g2_vscroll.c:318: for (i = 0; i < G2_MAX_CLOUDS; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x06
	jp	c, 00251$
;src/games/g2_vscroll.c:324: for (i = 0; i < G2_MAX_VEGGIES; i++) {
	ld	-1 (ix), #0x00
00253$:
;src/games/g2_vscroll.c:325: if (!g2.veggies[i].collected) {
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, #<((_ws + 482))
	ld	-7 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 482))
	ld	-6 (ix), a
	ld	de, #0x0005
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, (hl)
	or	a, a
	jp	nz, 00254$
;src/games/g2_vscroll.c:326: int16_t dx = FX_TO_INT(g2.px) - (int16_t)g2.veggies[i].x_px;
	ld	hl, #_ws
	ld	a, (hl)
	ld	-3 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-2 (ix), a
	ld	b, #0x04
00962$:
	sra	-2 (ix)
	rr	-3 (ix)
	djnz	00962$
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	c, (hl)
	ld	b, #0x00
	ld	a, -3 (ix)
	sub	a, c
	ld	e, a
	ld	a, -2 (ix)
	sbc	a, b
	ld	d, a
;src/games/g2_vscroll.c:327: int16_t dy = FX_TO_INT(g2.py) - (int16_t)g2.veggies[i].y_px;
	ld	bc, (#(_ws + 2) + 0)
	ld	a, #0x04
00963$:
	sra	b
	rr	c
	dec	a
	jr	nz, 00963$
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	inc	hl
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	a, c
	sub	a, l
	ld	c, a
	ld	a, b
	sbc	a, h
	ld	b, a
;src/games/g2_vscroll.c:328: if (dx > -12 && dx < 12 && dy > -12 && dy < 12) {
	ld	a, #0xf4
	cp	a, e
	ld	a, #0xff
	sbc	a, d
	jp	po, 00964$
	xor	a, #0x80
00964$:
	jp	p, 00254$
	ld	a, e
	sub	a, #0x0c
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00254$
	ld	a, #0xf4
	cp	a, c
	ld	a, #0xff
	sbc	a, b
	jp	po, 00965$
	xor	a, #0x80
00965$:
	jp	p, 00254$
	ld	a, c
	sub	a, #0x0c
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00254$
;src/games/g2_vscroll.c:329: g2.veggies[i].collected = 1;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x01
;src/games/g2_vscroll.c:330: g2.score += g2.veggies[i].points;
	ld	de, #(_ws + 23)
	ld	hl, #8
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	de, #0x0000
	ld	a, c
	add	a, -5 (ix)
	ld	c, a
	ld	a, b
	adc	a, -4 (ix)
	ld	b, a
	ld	a, e
	adc	a, -3 (ix)
	ld	l, a
	ld	a, d
	adc	a, -2 (ix)
	ld	h, a
	ld	((_ws + 23)), bc
	ld	((_ws + 23)+2), hl
;src/games/g2_vscroll.c:331: psg_play_sfx(SFX_COIN);
	ld	a, #0x02
	call	_psg_play_sfx
00254$:
;src/games/g2_vscroll.c:324: for (i = 0; i < G2_MAX_VEGGIES; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x08
	jp	c, 00253$
;src/games/g2_vscroll.c:335: g2.condor_x += (g2.condor_dir * 16);
	ld	bc, (#(_ws + 539) + 0)
	ld	a, (#(_ws + 541) + 0)
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ld	((_ws + 539)), hl
;src/games/g2_vscroll.c:336: if (FX_TO_INT(g2.condor_x) < 48 || FX_TO_INT(g2.condor_x) > 200) g2.condor_dir = -g2.condor_dir;
	ld	b, #0x04
00966$:
	sra	h
	rr	l
	djnz	00966$
	ex	de, hl
	ld	a, e
	sub	a, #0x30
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00238$
	ld	hl, (#(_ws + 539) + 0)
	ld	b, #0x04
00967$:
	sra	h
	rr	l
	djnz	00967$
	ld	a, #0xc8
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jp	po, 00968$
	xor	a, #0x80
00968$:
	jp	p, 00239$
00238$:
	ld	a, (#(_ws + 541) + 0)
	neg
	ld	(#(_ws + 541)), a
00239$:
;src/games/g2_vscroll.c:337: if (FX_TO_INT(g2.py) >= 540) {
	ld	de, (#(_ws + 2) + 0)
	ld	b, #0x04
00969$:
	sra	d
	rr	e
	djnz	00969$
	ld	a, e
	sub	a, #0x1c
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x82
	jp	c, 00245$
;src/games/g2_vscroll.c:338: int16_t dx = FX_TO_INT(g2.px) - FX_TO_INT(g2.condor_x);
	ld	de, (#_ws + 0)
	ld	a, e
	ld	b, #0x04
00970$:
	sra	d
	rr	a
	djnz	00970$
	ld	hl, (#(_ws + 539) + 0)
	ld	b, #0x04
00971$:
	sra	h
	rr	l
	djnz	00971$
	sub	a, l
	ld	c, a
	ld	a, d
	sbc	a, h
	ld	b, a
;src/games/g2_vscroll.c:339: if (dx > -16 && dx < 16) {
	ld	a, #0xf0
	cp	a, c
	ld	a, #0xff
	sbc	a, b
	jp	po, 00972$
	xor	a, #0x80
00972$:
	jp	p, 00245$
	ld	a, c
	sub	a, #0x10
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00245$
;src/games/g2_vscroll.c:340: g2.cleared = 1;
	ld	hl, #(_ws + 22)
	ld	(hl), #0x01
;src/games/g2_vscroll.c:341: g2.score += 3000 + (g2.bonus_timer / 60) * 100;
	ld	de, #(_ws + 23)
	ld	hl, #9
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
	ld	hl, (#_ws + 20)
	ld	de, #0x003c
	call	__divuint
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	ld	bc, #0x0bb8
	add	hl, bc
	ld	de, #0x0000
	ld	a, -4 (ix)
	add	a, l
	ld	c, a
	ld	a, -3 (ix)
	adc	a, h
	ld	b, a
	ld	a, -2 (ix)
	adc	a, e
	ld	l, a
	ld	a, -1 (ix)
	adc	a, d
	ld	h, a
	ld	((_ws + 23)), bc
	ld	((_ws + 23)+2), hl
;src/games/g2_vscroll.c:342: psg_play_sfx(SFX_POWERUP);
	ld	a, #0x05
	call	_psg_play_sfx
00245$:
;src/games/g2_vscroll.c:346: if ((frame_cnt & 15) == 0) g2_draw_side_hud();
	ld	a, (_frame_cnt)
	and	a, #0x0f
	jr	nz, 00255$
	call	_g2_draw_side_hud
00255$:
;src/games/g2_vscroll.c:347: }
	ld	sp, ix
	pop	ix
	ret
;src/games/g2_vscroll.c:349: static void g2_draw(void) {
;	---------------------------------
; Function g2_draw
; ---------------------------------
_g2_draw:
	call	___sdcc_enter_ix
	ld	hl, #-7
	add	hl, sp
	ld	sp, hl
;src/games/g2_vscroll.c:351: uint8_t y_sub = (uint8_t)(g2.camera_y & 7);
	ld	a, (#(_ws + 15) + 0)
	and	a, #0x07
	ld	b, a
;src/games/g2_vscroll.c:352: uint8_t sp_idx = 0;
	ld	-2 (ix), #0x00
;src/games/g2_vscroll.c:360: vdp_blit_vshifted(1, 0x40, y_sub, G2_FLOOR_PGT, G2_FLOOR_CT, 1);
	ld	hl, #_G2_FLOOR_CT+0
	ld	de, #_G2_FLOOR_PGT+0
	push	hl
	push	bc
	push	de
	ld	a, #0x01
	push	af
	inc	sp
	push	hl
	push	de
	push	bc
	inc	sp
	ld	l, #0x40
	ld	a, #0x01
	call	_vdp_blit_vshifted
	pop	de
	pop	bc
	pop	hl
;src/games/g2_vscroll.c:361: vdp_blit_vshifted(2, 0x40, y_sub, G2_FLOOR_PGT, G2_FLOOR_CT, 1);
	ld	a, #0x01
	push	af
	inc	sp
	push	hl
	push	de
	push	bc
	inc	sp
	ld	l, #0x40
	ld	a, #0x02
	call	_vdp_blit_vshifted
;src/games/g2_vscroll.c:364: wy = g2.camera_y;
	ld	bc, (#(_ws + 15) + 0)
;src/games/g2_vscroll.c:365: while (wy >= 40) { wy -= 40; fl++; }
	ld	l, #0x00
00101$:
	ld	e, c
	ld	d, b
	ld	a, e
	sub	a, #0x28
	ld	a, d
	sbc	a, #0x00
	jr	c, 00103$
	ld	a, e
	add	a, #0xd8
	ld	c, a
	ld	a, d
	adc	a, #0xff
	ld	b, a
	inc	l
	jr	00101$
00103$:
;src/games/g2_vscroll.c:366: in_fl = (uint8_t)wy;
;src/games/g2_vscroll.c:369: dst = &ram_pnt[23U * 32U + 4];
	ld	de, #_ram_pnt+740
;src/games/g2_vscroll.c:370: for (row = 0; row < 22; row++) {
	ld	-3 (ix), l
	ld	b, #0x00
00138$:
;src/games/g2_vscroll.c:371: if (fl < G2_NUM_FLOORS && in_fl < 8) {
	ld	a, -3 (ix)
	sub	a, #0x0e
	jr	nc, 00186$
	ld	a, c
	sub	a, #0x08
	jr	nc, 00186$
;src/games/g2_vscroll.c:372: const uint8_t *crow = g2.cells[fl];
	push	de
	ld	e, -3 (ix)
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	pop	de
	ld	a, #<((_ws + 32))
	add	a, l
	ld	l, a
	ld	a, #>((_ws + 32))
	adc	a, h
	ld	-7 (ix), l
	ld	-6 (ix), a
;src/games/g2_vscroll.c:373: for (col = 0; col < 24; col++) {
	ld	-1 (ix), #0x00
00134$:
;src/games/g2_vscroll.c:374: dst[col] = crow[col] ? 0x40 : 0;
	ld	a, e
	add	a, -1 (ix)
	ld	-5 (ix), a
	ld	a, d
	adc	a, #0x00
	ld	-4 (ix), a
	ld	a, -7 (ix)
	add	a, -1 (ix)
	ld	l, a
	ld	a, -6 (ix)
	adc	a, #0x00
	ld	h, a
	ld	a, (hl)
	or	a, a
	ld	a, #0x40
	jr	nz, 00148$
	xor	a, a
00148$:
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), a
;src/games/g2_vscroll.c:373: for (col = 0; col < 24; col++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x18
	jr	c, 00134$
	jr	00108$
;src/games/g2_vscroll.c:377: for (col = 0; col < 24; col++) {
00186$:
	ld	h, #0x00
00136$:
;src/games/g2_vscroll.c:378: dst[col] = 0;
	ld	a, h
	add	a, e
	ld	l, a
	ld	a, #0x00
	adc	a, d
	push	hl
	ld	h, a
	ld	(hl), #0x00
	pop	hl
;src/games/g2_vscroll.c:377: for (col = 0; col < 24; col++) {
	inc	h
	ld	a, h
	sub	a, #0x18
	jr	c, 00136$
00108$:
;src/games/g2_vscroll.c:381: dst -= 32;
	ld	a, e
	add	a, #0xe0
	ld	e, a
	ld	a, d
	adc	a, #0xff
	ld	d, a
;src/games/g2_vscroll.c:382: in_fl += 8;
	ld	a, c
	add	a, #0x08
;src/games/g2_vscroll.c:383: if (in_fl >= 40) {
	ld	c, a
	sub	a, #0x28
	jr	c, 00139$
;src/games/g2_vscroll.c:384: in_fl -= 40;
	ld	a, c
	add	a, #0xd8
	ld	c, a
;src/games/g2_vscroll.c:385: fl++;
	inc	-3 (ix)
00139$:
;src/games/g2_vscroll.c:370: for (row = 0; row < 22; row++) {
	inc	b
	ld	a, b
	sub	a, #0x16
	jp	c, 00138$
;src/games/g2_vscroll.c:390: for (i = 0; i < 4; i++) {
	ld	-1 (ix), #0x00
00140$:
;src/games/g2_vscroll.c:391: if (!g2.topis[i].active) continue;
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	sub	a, c
	add	a, #<((_ws + 368))
	ld	-4 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 368))
	ld	-3 (ix), a
	ld	c, -4 (ix)
	ld	b, -3 (ix)
	ld	hl, #6
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jp	z, 00118$
;src/games/g2_vscroll.c:392: sy = 184 - (FX_TO_INT(g2.topis[i].y) - (int16_t)g2.camera_y);
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	inc	hl
	inc	hl
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	a, e
	ld	b, #0x04
00381$:
	sra	d
	rr	a
	djnz	00381$
	ld	hl, (#(_ws + 15) + 0)
	sub	a, l
	ld	l, a
	ld	a, d
	sbc	a, h
	ld	h, a
	ld	a, #0xb8
	sub	a, l
	ld	e, a
	sbc	a, a
	sub	a, h
	ld	d, a
;src/games/g2_vscroll.c:393: if (sy >= 16 && sy < 176) {
	ld	c, e
	ld	b, d
	ld	a, c
	sub	a, #0x10
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00118$
	ld	a, c
	sub	a, #0xb0
	ld	a, b
	sbc	a, #0x00
	jr	nc, 00118$
;src/games/g2_vscroll.c:394: uint8_t tx = (uint8_t)(FX_TO_INT(g2.topis[i].x) >> 3);
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	b, #0x04
00382$:
	sra	h
	rr	l
	djnz	00382$
	ld	a, l
	ld	c, h
	ld	b, #0x03
00383$:
	sra	c
	rr	a
	djnz	00383$
	ld	-5 (ix), a
;src/games/g2_vscroll.c:395: uint8_t ty = (uint8_t)(sy >> 3);
	ld	b, #0x03
00384$:
	sra	d
	rr	e
	djnz	00384$
	ld	-4 (ix), e
;src/games/g2_vscroll.c:397: (uint8_t)FX_TO_INT(g2.topis[i].x), &TOPI_BG_SPR);
	ld	-3 (ix), l
;src/games/g2_vscroll.c:396: tile_pool_blit_preshifted((ty < 16) ? 1 : 2, tx, ty,
	ld	a, -4 (ix)
	sub	a, #0x10
	jr	nc, 00149$
	ld	a, #0x01
	jr	00150$
00149$:
	ld	a, #0x02
00150$:
	ld	hl, #_TOPI_BG_SPR
	push	hl
	ld	h, -3 (ix)
	push	hl
	inc	sp
	ld	h, -4 (ix)
	push	hl
	inc	sp
	ld	l, -5 (ix)
	call	_tile_pool_blit_preshifted
00118$:
;src/games/g2_vscroll.c:390: for (i = 0; i < 4; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jp	c, 00140$
;src/games/g2_vscroll.c:402: vdp_clear_sprites();
	call	_vdp_clear_sprites
;src/games/g2_vscroll.c:403: sy = 184 - (FX_TO_INT(g2.py) - (int16_t)g2.camera_y);
	ld	de, (#_ws + 2)
	ld	a, e
	ld	b, #0x04
00385$:
	sra	d
	rr	a
	djnz	00385$
	ld	hl, (#(_ws + 15) + 0)
	sub	a, l
	ld	e, a
	ld	a, d
	sbc	a, h
	ld	d, a
	ld	a, #0xb8
	sub	a, e
	ld	c, a
	sbc	a, a
	sub	a, d
	ld	b, a
;src/games/g2_vscroll.c:404: if (sy >= 0 && sy < 192) {
	ld	e, c
	ld	d, b
	bit	7, d
	jr	nz, 00203$
	ld	a, e
	sub	a, #0xc0
	ld	a, d
	sbc	a, #0x00
	jr	nc, 00203$
;src/games/g2_vscroll.c:405: vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g2.px), (uint8_t)sy, 0, COL_LT_BLUE);
	ld	hl, (#_ws + 0)
	ld	b, #0x04
00386$:
	sra	h
	rr	l
	djnz	00386$
	push	bc
	ld	a, #0x05
	push	af
	inc	sp
	xor	a, a
	ld	b, a
	push	bc
	xor	a, a
	call	_vdp_set_sprite
	pop	bc
;src/games/g2_vscroll.c:406: vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g2.px), (uint8_t)sy, 4, COL_WHITE);
	ld	hl, (#_ws + 0)
	ld	b, #0x04
00387$:
	sra	h
	rr	l
	djnz	00387$
	ld	-2 (ix), #0x02
	ld	de, #0xf04
	push	de
	ld	a, c
	push	af
	inc	sp
	ld	a, #0x01
	call	_vdp_set_sprite
;src/games/g2_vscroll.c:408: for (i = 0; i < G2_MAX_VEGGIES && sp_idx < 28; i++) {
00203$:
	ld	-1 (ix), #0x00
00143$:
	ld	a, -1 (ix)
	sub	a, #0x08
	jp	nc, 00128$
	ld	a, -2 (ix)
	sub	a, #0x1c
	jp	nc, 00128$
;src/games/g2_vscroll.c:409: if (!g2.veggies[i].collected) {
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, #<((_ws + 482))
	ld	-6 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 482))
	ld	-5 (ix), a
	ld	c, -6 (ix)
	ld	b, -5 (ix)
	ld	hl, #5
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jr	nz, 00144$
;src/games/g2_vscroll.c:410: int16_t vy = 184 - ((int16_t)g2.veggies[i].y_px - (int16_t)g2.camera_y);
	ld	a, -6 (ix)
	ld	-4 (ix), a
	ld	a, -5 (ix)
	ld	-3 (ix), a
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	inc	hl
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	ld	c, -4 (ix)
	ld	b, -3 (ix)
	ld	hl, (#(_ws + 15) + 0)
	ld	a, c
	sub	a, l
	ld	c, a
	ld	a, b
	sbc	a, h
	ld	b, a
	ld	hl, #0x00b8
	cp	a, a
	sbc	hl, bc
;src/games/g2_vscroll.c:411: if (vy >= 0 && vy < 192) {
	ld	c, l
	ld	b, h
	bit	7, b
	jr	nz, 00144$
	ld	a, c
	sub	a, #0xc0
	ld	a, b
	sbc	a, #0x00
	jr	nc, 00144$
;src/games/g2_vscroll.c:412: vdp_set_sprite(sp_idx++, g2.veggies[i].x_px, (uint8_t)vy, 8, COL_LT_GREEN);
	ld	b, l
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	l, (hl)
	ld	a, -2 (ix)
	inc	-2 (ix)
	ld	h, #0x03
	push	hl
	inc	sp
	ld	h, #0x08
	push	hl
	inc	sp
	push	bc
	inc	sp
	call	_vdp_set_sprite
00144$:
;src/games/g2_vscroll.c:408: for (i = 0; i < G2_MAX_VEGGIES && sp_idx < 28; i++) {
	inc	-1 (ix)
	jp	00143$
00128$:
;src/games/g2_vscroll.c:416: if (g2.camera_y > 400) {
	ld	hl, (#(_ws + 15) + 0)
	ld	c, l
	ld	b, h
	ld	a, #0x90
	cp	a, c
	ld	a, #0x01
	sbc	a, b
	jr	nc, 00145$
;src/games/g2_vscroll.c:417: int16_t cy = 184 - (550 - (int16_t)g2.camera_y);
	ld	a, #0x26
	sub	a, l
	ld	c, a
	ld	a, #0x02
	sbc	a, h
	ld	b, a
	ld	hl, #0x00b8
	cp	a, a
	sbc	hl, bc
;src/games/g2_vscroll.c:418: if (cy >= 0 && cy < 192) {
	ld	c, l
	ld	b, h
	bit	7, b
	jr	nz, 00145$
	ld	a, c
	sub	a, #0xc0
	ld	a, b
	sbc	a, #0x00
	jr	nc, 00145$
;src/games/g2_vscroll.c:419: vdp_set_sprite(sp_idx++, (uint8_t)FX_TO_INT(g2.condor_x), (uint8_t)cy, 12, COL_DK_YELLOW);
	ld	a, l
	ld	hl, (#_ws + 539)
	ld	b, #0x04
00388$:
	sra	h
	rr	l
	djnz	00388$
	ld	h, #0x0a
	push	hl
	inc	sp
	ld	h, #0x0c
	push	hl
	inc	sp
	push	af
	inc	sp
	ld	a, -2 (ix)
	call	_vdp_set_sprite
00145$:
;src/games/g2_vscroll.c:422: }
	ld	sp, ix
	pop	ix
	ret
	.area _CODE
_g2_module:
	.dw _g2_init
	.dw _g2_update
	.dw _g2_draw
	.area _INITIALIZER
	.area _CABS (ABS)
