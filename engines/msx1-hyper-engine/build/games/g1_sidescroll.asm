;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module g1_sidescroll
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _g1_module
	.globl _psg_play_sfx
	.globl _psg_play_bgm
	.globl _tile_pool_blit_preshifted
	.globl _input_consume_buffer
	.globl _vdp_load_hud_font
	.globl _vdp_print_hud
	.globl _vdp_set_sprite
	.globl _vdp_clear_sprites
	.globl _vdp_clear_pnt
	.globl _vdp_write_reg
	.globl _G1_KOOPA_CT
	.globl _G1_KOOPA_PGT_S7
	.globl _G1_KOOPA_PGT_S6
	.globl _G1_KOOPA_PGT_S5
	.globl _G1_KOOPA_PGT_S4
	.globl _G1_KOOPA_PGT_S3
	.globl _G1_KOOPA_PGT_S2
	.globl _G1_KOOPA_PGT_S1
	.globl _G1_KOOPA_PGT_S0
	.globl _G1_GOOMBA_CT
	.globl _G1_GOOMBA_PGT_S7
	.globl _G1_GOOMBA_PGT_S6
	.globl _G1_GOOMBA_PGT_S5
	.globl _G1_GOOMBA_PGT_S4
	.globl _G1_GOOMBA_PGT_S3
	.globl _G1_GOOMBA_PGT_S2
	.globl _G1_GOOMBA_PGT_S1
	.globl _G1_GOOMBA_PGT_S0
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
;src/games/g1_sidescroll.c:46: static uint8_t is_gap_col(uint16_t tx) {
;	---------------------------------
; Function is_gap_col
; ---------------------------------
_is_gap_col:
;src/games/g1_sidescroll.c:47: if (tx >= 69 && tx <= 70) return 1;
	ld	a, l
	sub	a, #0x45
	ld	a, h
	sbc	a, #0x00
	jr	c, 00102$
	ld	a, #0x46
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jr	c, 00102$
	ld	a, #0x01
	ret
00102$:
;src/games/g1_sidescroll.c:48: if (tx >= 86 && tx <= 88) return 1;
	ld	a, l
	sub	a, #0x56
	ld	a, h
	sbc	a, #0x00
	jr	c, 00105$
	ld	a, #0x58
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jr	c, 00105$
	ld	a, #0x01
	ret
00105$:
;src/games/g1_sidescroll.c:49: if (tx >= 153 && tx <= 154) return 1;
	ld	a, l
	sub	a, #0x99
	ld	a, h
	sbc	a, #0x00
	jr	c, 00108$
	ld	a, #0x9a
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jr	c, 00108$
	ld	a, #0x01
	ret
00108$:
;src/games/g1_sidescroll.c:50: return 0;
	xor	a, a
;src/games/g1_sidescroll.c:51: }
	ret
_G1_GOOMBA_PGT_S0:
	.db #0x03	; 3
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3b	; 59
	.db #0x79	; 121	'y'
	.db #0x7f	; 127
	.db #0x7f	; 127
	.db #0x3f	; 63
	.db #0xc0	; 192
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xdc	; 220
	.db #0x9e	; 158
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
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xf8	; 248
	.db #0x70	; 112	'p'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G1_GOOMBA_PGT_S1:
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x1d	; 29
	.db #0x3c	; 60
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x1f	; 31
	.db #0xe0	; 224
	.db #0xf8	; 248
	.db #0xfc	; 252
	.db #0xee	; 238
	.db #0xcf	; 207
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0xf8	; 248
	.db #0xf8	; 248
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0x38	; 56	'8'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G1_GOOMBA_PGT_S2:
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x0f	; 15
	.db #0xf0	; 240
	.db #0xfc	; 252
	.db #0xfe	; 254
	.db #0xf7	; 247
	.db #0x67	; 103	'g'
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xf8	; 248
	.db #0xfc	; 252
	.db #0xfe	; 254
	.db #0xfe	; 254
	.db #0x9c	; 156
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G1_GOOMBA_PGT_S3:
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x78	; 120	'x'
	.db #0xfe	; 254
	.db #0xff	; 255
	.db #0x7b	; 123
	.db #0x33	; 51	'3'
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0xfe	; 254
	.db #0xfe	; 254
	.db #0xfc	; 252
	.db #0xfe	; 254
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xce	; 206
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G1_GOOMBA_PGT_S4:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x3c	; 60
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xbd	; 189
	.db #0x99	; 153
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x7e	; 126
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xe7	; 231
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
_G1_GOOMBA_PGT_S5:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x1e	; 30
	.db #0x7f	; 127
	.db #0xff	; 255
	.db #0xde	; 222
	.db #0xcc	; 204
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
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
	.db #0x7f	; 127
	.db #0x7f	; 127
	.db #0x3f	; 63
	.db #0x7f	; 127
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x73	; 115	's'
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x00	; 0
_G1_GOOMBA_PGT_S6:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x3f	; 63
	.db #0x7f	; 127
	.db #0xef	; 239
	.db #0xe6	; 230
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0x70	; 112	'p'
	.db #0x78	; 120	'x'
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
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x7f	; 127
	.db #0x7f	; 127
	.db #0x39	; 57	'9'
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0xc0	; 192
	.db #0x00	; 0
_G1_GOOMBA_PGT_S7:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x77	; 119	'w'
	.db #0xf3	; 243
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x7f	; 127
	.db #0x80	; 128
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xb8	; 184
	.db #0x3c	; 60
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
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x1c	; 28
	.db #0x00	; 0
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0x00	; 0
_G1_GOOMBA_CT:
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x55	; 85	'U'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x55	; 85	'U'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x65	; 101	'e'
	.db #0x55	; 85	'U'
_G1_KOOPA_PGT_S0:
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x0d	; 13
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x7f	; 127
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xfc	; 252
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x7f	; 127
	.db #0x3f	; 63
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1c	; 28
	.db #0x3c	; 60
	.db #0x38	; 56	'8'
	.db #0x00	; 0
	.db #0xfc	; 252
	.db #0xf8	; 248
	.db #0xf0	; 240
	.db #0x70	; 112	'p'
	.db #0x38	; 56	'8'
	.db #0x3c	; 60
	.db #0x1c	; 28
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G1_KOOPA_PGT_S1:
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xfc	; 252
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3f	; 63
	.db #0x1f	; 31
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0e	; 14
	.db #0x1e	; 30
	.db #0x1c	; 28
	.db #0x00	; 0
	.db #0xfe	; 254
	.db #0xfc	; 252
	.db #0xf8	; 248
	.db #0x38	; 56	'8'
	.db #0x1c	; 28
	.db #0x1e	; 30
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G1_KOOPA_PGT_S2:
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0x70	; 112	'p'
	.db #0xf8	; 248
	.db #0xfc	; 252
	.db #0xfe	; 254
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xfe	; 254
	.db #0xfc	; 252
	.db #0x9c	; 156
	.db #0x0e	; 14
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_G1_KOOPA_PGT_S3:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xb8	; 184
	.db #0xfc	; 252
	.db #0xfe	; 254
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xfe	; 254
	.db #0xce	; 206
	.db #0x87	; 135
	.db #0x87	; 135
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x00	; 0
_G1_KOOPA_PGT_S4:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x70	; 112	'p'
	.db #0xf8	; 248
	.db #0xdc	; 220
	.db #0xfe	; 254
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xe7	; 231
	.db #0xc3	; 195
	.db #0xc3	; 195
	.db #0x81	; 129
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x00	; 0
_G1_KOOPA_PGT_S5:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x38	; 56	'8'
	.db #0x7c	; 124
	.db #0x6e	; 110	'n'
	.db #0x7f	; 127
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xf3	; 243
	.db #0xe1	; 225
	.db #0xe1	; 225
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0xe0	; 224
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0x00	; 0
_G1_KOOPA_PGT_S6:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1c	; 28
	.db #0x3e	; 62
	.db #0x37	; 55	'7'
	.db #0x3f	; 63
	.db #0x7f	; 127
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x7f	; 127
	.db #0x79	; 121	'y'
	.db #0x70	; 112	'p'
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0x70	; 112	'p'
	.db #0x00	; 0
_G1_KOOPA_PGT_S7:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x1f	; 31
	.db #0x1b	; 27
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x7f	; 127
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0x7f	; 127
	.db #0x3f	; 63
	.db #0x3c	; 60
	.db #0x38	; 56	'8'
	.db #0x78	; 120	'x'
	.db #0x70	; 112	'p'
	.db #0x00	; 0
	.db #0xf8	; 248
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0x70	; 112	'p'
	.db #0x78	; 120	'x'
	.db #0x38	; 56	'8'
	.db #0x00	; 0
_G1_KOOPA_CT:
	.db #0x55	; 85	'U'
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x55	; 85	'U'
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x55	; 85	'U'
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x55	; 85	'U'
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x55	; 85	'U'
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x25	; 37
	.db #0x55	; 85	'U'
_GOOMBA_BG_SPR:
	.db #0x03	; 3
	.db #0x02	; 2
	.dw _G1_GOOMBA_PGT_S0
	.dw _G1_GOOMBA_PGT_S1
	.dw _G1_GOOMBA_PGT_S2
	.dw _G1_GOOMBA_PGT_S3
	.dw _G1_GOOMBA_PGT_S4
	.dw _G1_GOOMBA_PGT_S5
	.dw _G1_GOOMBA_PGT_S6
	.dw _G1_GOOMBA_PGT_S7
	.dw _G1_GOOMBA_CT
	.dw _G1_GOOMBA_CT
	.dw _G1_GOOMBA_CT
	.dw _G1_GOOMBA_CT
	.dw _G1_GOOMBA_CT
	.dw _G1_GOOMBA_CT
	.dw _G1_GOOMBA_CT
	.dw _G1_GOOMBA_CT
_KOOPA_BG_SPR:
	.db #0x03	; 3
	.db #0x02	; 2
	.dw _G1_KOOPA_PGT_S0
	.dw _G1_KOOPA_PGT_S1
	.dw _G1_KOOPA_PGT_S2
	.dw _G1_KOOPA_PGT_S3
	.dw _G1_KOOPA_PGT_S4
	.dw _G1_KOOPA_PGT_S5
	.dw _G1_KOOPA_PGT_S6
	.dw _G1_KOOPA_PGT_S7
	.dw _G1_KOOPA_CT
	.dw _G1_KOOPA_CT
	.dw _G1_KOOPA_CT
	.dw _G1_KOOPA_CT
	.dw _G1_KOOPA_CT
	.dw _G1_KOOPA_CT
	.dw _G1_KOOPA_CT
	.dw _G1_KOOPA_CT
_PIPE_DATA:
	.db #0x1c	; 28
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x26	; 38
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x2e	; 46
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x39	; 57	'9'
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0xa3	; 163
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0xb3	; 179
	.db #0x02	; 2
	.db #0x00	; 0
;src/games/g1_sidescroll.c:53: static void g1_init_blocks(void) {
;	---------------------------------
; Function g1_init_blocks
; ---------------------------------
_g1_init_blocks:
	call	___sdcc_enter_ix
	push	af
;src/games/g1_sidescroll.c:64: for (i = 0; i < G1_MAX_BLOCKS; i++) {
	ld	c, #0x00
00105$:
;src/games/g1_sidescroll.c:66: g1.blocks[i].x_tile = blk_def[i][0];
	ld	a, c
	add	a, a
	add	a, c
	add	a, a
	ld	b, a
;src/games/g1_sidescroll.c:65: if (i < 26) {
	ld	a, c
	sub	a, #0x1a
	jr	nc, 00102$
;src/games/g1_sidescroll.c:66: g1.blocks[i].x_tile = blk_def[i][0];
	ld	a, b
	add	a, #<((_ws + 302))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_ws + 302))
	ld	d, a
	pop	hl
	push	de
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	ld	b, h
	ld	iy, #_g1_init_blocks_blk_def_10000_43
	push	bc
	ld	c, l
	add	iy, bc
	pop	bc
	ld	a, (iy)
	pop	hl
	push	hl
	ld	(hl), a
;src/games/g1_sidescroll.c:67: g1.blocks[i].y_tile = blk_def[i][1];
	ld	l, e
	ld	h, d
	inc	hl
	ex	(sp), hl
	push	iy
	pop	hl
	inc	hl
	ld	a, (hl)
	pop	hl
	push	hl
	ld	(hl), a
;src/games/g1_sidescroll.c:68: g1.blocks[i].kind = blk_def[i][2];
	ld	l, e
	ld	h, d
	inc	hl
	inc	hl
	inc	iy
	inc	iy
	ld	a, (iy)
	ld	(hl), a
;src/games/g1_sidescroll.c:69: g1.blocks[i].hits_left = (blk_def[i][2] == 5) ? 10 : 1;
	ld	l, e
	ld	h, d
	inc	hl
	inc	hl
	inc	hl
	ld	a, (iy)
	cp	a, #0x05
	ld	a, #0x0a
	jr	z, 00110$
	ld	a, #0x01
00110$:
	ld	(hl), a
;src/games/g1_sidescroll.c:70: g1.blocks[i].timer = 0;
	ld	hl, #0x0004
	add	hl, de
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
	jr	00106$
00102$:
;src/games/g1_sidescroll.c:72: g1.blocks[i].kind = 6;
	ld	a, b
	add	a, #<((_ws + 302))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_ws + 302))
	ld	l, e
	ld	h, a
	inc	hl
	inc	hl
	ld	(hl), #0x06
;src/games/g1_sidescroll.c:73: g1.blocks[i].x_tile = 255;
	ld	l, e
	ld	h, a
	ld	(hl), #0xff
00106$:
;src/games/g1_sidescroll.c:64: for (i = 0; i < G1_MAX_BLOCKS; i++) {
	inc	c
	ld	a, c
	sub	a, #0x20
	jr	c, 00105$
;src/games/g1_sidescroll.c:76: }
	pop	af
	pop	ix
	ret
_g1_init_blocks_blk_def_10000_43:
	.db #0x10	; 16
	.db #0x09	; 9
	.db #0x00	; 0
	.db #0x14	; 20
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x15	; 21
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x16	; 22
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x17	; 23
	.db #0x09	; 9
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x16	; 22
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x40	; 64
	.db #0x08	; 8
	.db #0x02	; 2
	.db #0x4d	; 77	'M'
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x4e	; 78	'N'
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x4f	; 79	'O'
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x50	; 80	'P'
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x5b	; 91
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x5e	; 94
	.db #0x09	; 9
	.db #0x05	; 5
	.db #0x64	; 100	'd'
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x65	; 101	'e'
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x6a	; 106	'j'
	.db #0x09	; 9
	.db #0x00	; 0
	.db #0x6d	; 109	'm'
	.db #0x09	; 9
	.db #0x00	; 0
	.db #0x6d	; 109	'm'
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x70	; 112	'p'
	.db #0x09	; 9
	.db #0x00	; 0
	.db #0x81	; 129
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x82	; 130
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0xa8	; 168
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0xa9	; 169
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0xaa	; 170
	.db #0x09	; 9
	.db #0x00	; 0
	.db #0xab	; 171
	.db #0x09	; 9
	.db #0x03	; 3
;src/games/g1_sidescroll.c:78: static void g1_init_enemies(void) {
;	---------------------------------
; Function g1_init_enemies
; ---------------------------------
_g1_init_enemies:
	call	___sdcc_enter_ix
	dec	sp
;src/games/g1_sidescroll.c:87: for (i = 0; i < G1_MAX_ENEMIES; i++) {
	ld	-1 (ix), #0x00
00105$:
;src/games/g1_sidescroll.c:88: if (i < 17) {
	ld	a, -1 (ix)
	sub	a, #0x11
	jp	nc, 00102$
;src/games/g1_sidescroll.c:89: g1.entities[i].x = INT_TO_FX((int16_t)en_def[i][0] * 8);
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, #<((_ws + 32))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_ws + 32))
	ld	b, a
	push	bc
	ld	e, -1 (ix)
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, de
	pop	de
	ld	iy, #_g1_init_enemies_en_def_10000_50
	push	bc
	ld	c, l
	ld	b, h
	add	iy, bc
	pop	bc
	ld	l, (iy)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	a, l
	ld	(de), a
	inc	de
	ld	a, h
	ld	(de), a
;src/games/g1_sidescroll.c:90: g1.entities[i].y = INT_TO_FX((int16_t)en_def[i][1] * 8);
	ld	e, c
	ld	d, b
	inc	de
	inc	de
	push	iy
	pop	hl
	inc	hl
	ld	l, (hl)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	a, l
	ld	(de), a
	inc	de
	ld	a, h
	ld	(de), a
;src/games/g1_sidescroll.c:91: g1.entities[i].vx = -8; /* -0.5 px/f */
	ld	hl, #0x0004
	add	hl, bc
	ld	(hl), #0xf8
	inc	hl
	ld	(hl), #0xff
;src/games/g1_sidescroll.c:92: g1.entities[i].vy = 0;
	ld	hl, #0x0006
	add	hl, bc
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/games/g1_sidescroll.c:93: g1.entities[i].type = en_def[i][2];
	ld	hl, #0x0009
	add	hl, bc
	push	iy
	ex	de, hl
	pop	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	(de), a
;src/games/g1_sidescroll.c:94: g1.entities[i].active = 1;
	ld	hl, #0x0008
	add	hl, bc
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:95: g1.entities[i].state = 0;
	ld	hl, #0x000a
	add	hl, bc
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:96: g1.entities[i].dir = -1;
	ld	hl, #0x000b
	add	hl, bc
	ld	(hl), #0xff
	jr	00106$
00102$:
;src/games/g1_sidescroll.c:98: g1.entities[i].active = 0;
	ld	hl, #(_ws + 32) + 212
	ld	(hl), #0x00
00106$:
;src/games/g1_sidescroll.c:87: for (i = 0; i < G1_MAX_ENEMIES; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x12
	jp	c, 00105$
;src/games/g1_sidescroll.c:101: }
	inc	sp
	pop	ix
	ret
_g1_init_enemies_en_def_10000_50:
	.db #0x16	; 22
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x28	; 40
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x33	; 51	'3'
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x34	; 52	'4'
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x50	; 80	'P'
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x52	; 82	'R'
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x61	; 97	'a'
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x62	; 98	'b'
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x6b	; 107	'k'
	.db #0x0d	; 13
	.db #0x01	; 1
	.db #0x72	; 114	'r'
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x73	; 115	's'
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x7c	; 124
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x7d	; 125
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x81	; 129
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0xae	; 174
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0xaf	; 175
	.db #0x0d	; 13
	.db #0x00	; 0
;src/games/g1_sidescroll.c:103: static uint8_t g1_tile_at(uint16_t tx, uint8_t ty) {
;	---------------------------------
; Function g1_tile_at
; ---------------------------------
_g1_tile_at:
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	push	af
	push	af
	dec	sp
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/games/g1_sidescroll.c:105: if (g1.in_underground) {
	ld	hl, #_ws + 18
	ld	c, (hl)
;src/games/g1_sidescroll.c:106: if (ty >= 21 || ty == 2 || tx == 0 || tx == 31) return T_UG_BRICK;
	ld	a, -3 (ix)
	ld	-7 (ix), a
	ld	a, -2 (ix)
	ld	-6 (ix), a
;src/games/g1_sidescroll.c:105: if (g1.in_underground) {
	ld	a, c
	or	a, a
	jr	z, 00112$
;src/games/g1_sidescroll.c:106: if (ty >= 21 || ty == 2 || tx == 0 || tx == 31) return T_UG_BRICK;
	ld	a, 4 (ix)
	sub	a, #0x15
	jr	nc, 00101$
	ld	a, 4 (ix)
	sub	a, #0x02
	jr	z, 00101$
	ld	a, -2 (ix)
	or	a, -3 (ix)
	jr	z, 00101$
	ld	a, -7 (ix)
	sub	a, #0x1f
	or	a, -6 (ix)
	jr	nz, 00102$
00101$:
	ld	a, #0x46
	jp	00141$
00102$:
;src/games/g1_sidescroll.c:107: if (ty >= 12 && ty <= 14 && tx >= 8 && tx <= 18) return T_COIN_BG;
	ld	a, 4 (ix)
	sub	a, #0x0c
	jr	c, 00107$
	ld	a, #0x0e
	sub	a, 4 (ix)
	jr	c, 00107$
	ld	a, -7 (ix)
	sub	a, #0x08
	ld	a, -6 (ix)
	sbc	a, #0x00
	jr	c, 00107$
	ld	a, #0x12
	cp	a, -7 (ix)
	ld	a, #0x00
	sbc	a, -6 (ix)
	jr	c, 00107$
	ld	a, #0x48
	jp	00141$
00107$:
;src/games/g1_sidescroll.c:108: return T_SKY;
	xor	a, a
	jp	00141$
00112$:
;src/games/g1_sidescroll.c:110: if (ty >= 20 && !is_gap_col(tx)) return T_GROUND;
	ld	a, 4 (ix)
	sub	a, #0x14
	ld	a, #0x00
	rla
	ld	c, a
	bit	0, c
	jr	nz, 00185$
	push	bc
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	call	_is_gap_col
	pop	bc
	or	a, a
	jr	nz, 00185$
	ld	a, #0x40
	jp	00141$
;src/games/g1_sidescroll.c:111: for (i = 0; i < 6; i++) {
00185$:
	ld	-5 (ix), c
	ld	-1 (ix), #0x00
00137$:
;src/games/g1_sidescroll.c:112: uint8_t px = PIPE_DATA[i][0];
	ld	c, -1 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	ld	de, #_PIPE_DATA
	add	hl, de
	ld	e, (hl)
;src/games/g1_sidescroll.c:113: uint8_t ph = PIPE_DATA[i][1];
	inc	hl
	ld	c, (hl)
;src/games/g1_sidescroll.c:114: if (tx == px || tx == (uint16_t)(px + 1)) {
	ld	a, e
	ld	b, #0x00
	sub	a, -3 (ix)
	jr	nz, 00356$
	xor	a, a
	sub	a, -2 (ix)
	ld	a, #0x01
	jr	z, 00357$
00356$:
	xor	a, a
00357$:
	ld	-4 (ix), a
	or	a, a
	jr	nz, 00119$
	ld	d, a
	inc	de
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	xor	a, a
	sbc	hl, de
	jr	nz, 00138$
00119$:
;src/games/g1_sidescroll.c:115: if (ty >= (uint8_t)(20 - ph * 2) && ty < 20) {
	sla	c
	ld	a, #0x14
	sub	a, c
	ld	c, a
	ld	a, 4 (ix)
	sub	a, c
	jr	c, 00138$
	ld	a, -5 (ix)
	or	a, a
	jr	z, 00138$
;src/games/g1_sidescroll.c:116: return (tx == px) ? T_PIPE_L : T_PIPE_R;
	ld	a, -4 (ix)
	or	a, a
	jr	z, 00143$
	ld	-1 (ix), #0x44
	jr	00144$
00143$:
	ld	-1 (ix), #0x45
00144$:
	ld	a, -1 (ix)
	jr	00141$
00138$:
;src/games/g1_sidescroll.c:111: for (i = 0; i < 6; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x06
	jr	c, 00137$
;src/games/g1_sidescroll.c:120: if (tx == G1_GOAL_X_TILES && ty >= 10 && ty < 20) return T_POLE;
	ld	a, -7 (ix)
	sub	a, #0xc6
	or	a, -6 (ix)
	jr	nz, 00195$
	ld	a, 4 (ix)
	sub	a, #0x0a
	jr	c, 00195$
	ld	a, -5 (ix)
	or	a, a
	jr	z, 00195$
	ld	a, #0x47
	jr	00141$
;src/games/g1_sidescroll.c:121: for (i = 0; i < G1_MAX_BLOCKS; i++) {
00195$:
	ld	c, #0x00
00139$:
;src/games/g1_sidescroll.c:122: if (g1.blocks[i].x_tile == tx && g1.blocks[i].y_tile == ty) {
	ld	a, c
	add	a, a
	add	a, c
	add	a, a
	add	a, #<((_ws + 302))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_ws + 302))
	ld	d, a
	ld	a, (de)
	ld	b, #0x00
	sub	a, -3 (ix)
	jr	nz, 00140$
	xor	a, a
	sub	a, -2 (ix)
	jr	nz, 00140$
	ld	l, e
	ld	h, d
	inc	hl
	ld	a, (hl)
	sub	a, 4 (ix)
	jr	nz, 00140$
;src/games/g1_sidescroll.c:123: if (g1.blocks[i].kind == 2) return T_SKY; /* Hidden 1UP until hit */
	inc	de
	inc	de
	ld	a, (de)
	cp	a, #0x02
	jr	nz, 00128$
	xor	a, a
	jr	00141$
00128$:
;src/games/g1_sidescroll.c:124: if (g1.blocks[i].kind == 6) return T_EMPTY;
	cp	a, #0x06
	jr	nz, 00130$
	ld	a, #0x43
	jr	00141$
00130$:
;src/games/g1_sidescroll.c:125: if (g1.blocks[i].kind <= 1) return T_QBLOCK;
	cp	a, #0x02
	jr	nc, 00132$
	ld	a, #0x42
	jr	00141$
00132$:
;src/games/g1_sidescroll.c:126: return T_BRICK;
	ld	a, #0x41
	jr	00141$
00140$:
;src/games/g1_sidescroll.c:121: for (i = 0; i < G1_MAX_BLOCKS; i++) {
	inc	c
	ld	a, c
	sub	a, #0x20
	jr	c, 00139$
;src/games/g1_sidescroll.c:129: return T_SKY;
	xor	a, a
00141$:
;src/games/g1_sidescroll.c:130: }
	ld	sp, ix
	pop	ix
	pop	hl
	inc	sp
	jp	(hl)
;src/games/g1_sidescroll.c:132: static uint8_t g1_is_solid(uint8_t tile) {
;	---------------------------------
; Function g1_is_solid
; ---------------------------------
_g1_is_solid:
;src/games/g1_sidescroll.c:133: return (tile == T_GROUND || tile == T_BRICK || tile == T_QBLOCK ||
	cp	a, #0x40
	jr	z, 00104$
	cp	a, #0x41
	jr	z, 00104$
	cp	a, #0x42
	jr	z, 00104$
;src/games/g1_sidescroll.c:134: tile == T_EMPTY || tile == T_PIPE_L || tile == T_PIPE_R || tile == T_UG_BRICK);
	cp	a, #0x43
	jr	z, 00104$
	cp	a, #0x44
	jr	z, 00104$
	cp	a, #0x45
	jr	z, 00104$
	cp	a, #0x46
	jr	z, 00104$
	xor	a, a
	ret
00104$:
	ld	a, #0x01
;src/games/g1_sidescroll.c:135: }
	ret
;src/games/g1_sidescroll.c:137: static void g1_spawn_item(uint8_t tx, uint8_t ty, uint8_t item_type) {
;	---------------------------------
; Function g1_spawn_item
; ---------------------------------
_g1_spawn_item:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-8
	add	iy, sp
	ld	sp, iy
	ld	-2 (ix), a
	ld	-3 (ix), l
;src/games/g1_sidescroll.c:139: for (i = 0; i < G1_MAX_ENEMIES; i++) {
	ld	-8 (ix), #0x00
	ld	-1 (ix), #0x00
00104$:
;src/games/g1_sidescroll.c:140: if (!g1.entities[i].active) {
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, #<((_ws + 32))
	ld	-7 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 32))
	ld	-6 (ix), a
	ld	de, #0x0008
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, (hl)
	or	a, a
	jp	nz, 00105$
;src/games/g1_sidescroll.c:141: g1.entities[i].active = 1;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:142: g1.entities[i].type = item_type; /* 4:mushroom, 5:flower, 6:star, 7:1up */
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	de, #0x0009
	add	hl, de
	ld	a, 4 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:143: g1.entities[i].x = INT_TO_FX((int16_t)tx * 8);
	ld	c, -7 (ix)
	ld	b, -6 (ix)
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	a, l
	ld	(bc), a
	inc	bc
	ld	a, h
	ld	(bc), a
;src/games/g1_sidescroll.c:144: g1.entities[i].y = INT_TO_FX((int16_t)(ty - 2) * 8);
	ld	c, -7 (ix)
	ld	b, -6 (ix)
	inc	bc
	inc	bc
	ld	l, -3 (ix)
	ld	h, #0x00
	dec	hl
	dec	hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	a, l
	ld	(bc), a
	inc	bc
	ld	a, h
	ld	(bc), a
;src/games/g1_sidescroll.c:145: g1.entities[i].vx = (item_type == 5) ? 0 : 12; /* 0.75 px/f */
	ld	a, -7 (ix)
	add	a, #0x04
	ld	c, a
	ld	a, -6 (ix)
	adc	a, #0x00
	ld	b, a
	ld	a, 4 (ix)
	sub	a, #0x05
	jr	nz, 00108$
	ld	e, a
	jr	00109$
00108$:
	ld	e, #0x0c
00109$:
	ld	a, e
	ld	(bc), a
	inc	bc
	xor	a, a
	ld	(bc), a
;src/games/g1_sidescroll.c:146: g1.entities[i].vy = (item_type == 6) ? -32 : 0;
	ld	a, -8 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, #<((_ws + 32))
	ld	-7 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 32))
	ld	-6 (ix), a
	ld	de, #0x0006
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, 4 (ix)
	sub	a, #0x06
	jr	nz, 00110$
	ld	-1 (ix), #0xe0
	jr	00111$
00110$:
	ld	-1 (ix), #0x00
00111$:
	ld	a, -1 (ix)
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
;src/games/g1_sidescroll.c:147: g1.entities[i].state = 0;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	de, #0x000a
	add	hl, de
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:148: break;
	jr	00106$
00105$:
;src/games/g1_sidescroll.c:139: for (i = 0; i < G1_MAX_ENEMIES; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	ld	-8 (ix), a
	sub	a, #0x12
	jp	c, 00104$
00106$:
;src/games/g1_sidescroll.c:151: }
	ld	sp, ix
	pop	ix
	pop	hl
	inc	sp
	jp	(hl)
;src/games/g1_sidescroll.c:153: static void g1_hit_block(uint8_t tx, uint8_t ty) {
;	---------------------------------
; Function g1_hit_block
; ---------------------------------
_g1_hit_block:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-9
	add	iy, sp
	ld	sp, iy
	ld	-1 (ix), a
	ld	-2 (ix), l
;src/games/g1_sidescroll.c:155: for (i = 0; i < G1_MAX_BLOCKS; i++) {
	ld	-3 (ix), #0x00
00129$:
;src/games/g1_sidescroll.c:156: G1BlockState *b = &g1.blocks[i];
	ld	a, -3 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, #<((_ws + 302))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_ws + 302))
	ld	-9 (ix), c
	ld	-8 (ix), a
;src/games/g1_sidescroll.c:157: if (b->x_tile == tx && b->y_tile == ty) {
	ld	a, -9 (ix)
	ld	-7 (ix), a
	ld	a, -8 (ix)
	ld	-6 (ix), a
	pop	bc
	pop	hl
	push	hl
	push	bc
	ld	a, (hl)
	sub	a, -1 (ix)
	jp	nz, 00130$
	pop	hl
	push	hl
	inc	hl
	ld	a, (hl)
	sub	a, -2 (ix)
	jp	nz, 00130$
;src/games/g1_sidescroll.c:158: if (b->kind == 0) {
	pop	hl
	push	hl
	inc	hl
	inc	hl
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, (hl)
;src/games/g1_sidescroll.c:159: g1.coins++;
;src/games/g1_sidescroll.c:160: g1.score += 200;
;src/games/g1_sidescroll.c:158: if (b->kind == 0) {
	ld	-3 (ix), a
	or	a, a
	jr	nz, 00123$
;src/games/g1_sidescroll.c:159: g1.coins++;
	ld	a, (#(_ws + 28) + 0)
	inc	a
	ld	(#(_ws + 28)), a
;src/games/g1_sidescroll.c:160: g1.score += 200;
	ld	hl, (#(_ws + 24) + 0)
	ld	bc, (#(_ws + 24) + 2)
	push	de
	ld	de, #0x00c8
	add	hl, de
	pop	de
	jr	nc, 00243$
	inc	bc
00243$:
	ld	((_ws + 24)), hl
	ld	((_ws + 24)+2), bc
;src/games/g1_sidescroll.c:161: b->kind = 6;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x06
;src/games/g1_sidescroll.c:162: g1.coin_pop_x = tx;
	ld	hl, #(_ws + 494)
	ld	a, -1 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:163: g1.coin_pop_y = (uint8_t)(ty - 2);
	ld	a, -2 (ix)
	inc	hl
	add	a, #0xfe
	ld	(hl), a
;src/games/g1_sidescroll.c:164: g1.coin_pop_timer = 16;
	ld	hl, #_ws + 496
	ld	(hl), #0x10
;src/games/g1_sidescroll.c:165: psg_play_sfx(SFX_COIN);
	ld	a, #0x02
	call	_psg_play_sfx
	jp	00131$
00123$:
;src/games/g1_sidescroll.c:167: g1_spawn_item(tx, ty, (g1.form == G1_STATE_SMALL) ? 4 : 5);
;src/games/g1_sidescroll.c:166: } else if (b->kind == 1) {
	ld	a, -3 (ix)
	dec	a
	jr	nz, 00120$
;src/games/g1_sidescroll.c:167: g1_spawn_item(tx, ty, (g1.form == G1_STATE_SMALL) ? 4 : 5);
	ld	a, (#(_ws + 8) + 0)
	ld	-3 (ix), a
	or	a, a
	jr	nz, 00133$
	ld	-3 (ix), #0x04
	jr	00134$
00133$:
	ld	-3 (ix), #0x05
00134$:
	ld	a, -3 (ix)
	push	af
	inc	sp
	ld	l, -2 (ix)
	ld	a, -1 (ix)
	call	_g1_spawn_item
;src/games/g1_sidescroll.c:168: b->kind = 6;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x06
;src/games/g1_sidescroll.c:169: psg_play_sfx(SFX_POWERUP);
	ld	a, #0x05
	call	_psg_play_sfx
	jp	00131$
00120$:
;src/games/g1_sidescroll.c:170: } else if (b->kind == 2) {
	ld	a, -3 (ix)
	sub	a, #0x02
	jr	nz, 00117$
;src/games/g1_sidescroll.c:171: g1_spawn_item(tx, ty, 7); /* 1UP */
	ld	a, #0x07
	push	af
	inc	sp
	ld	l, -2 (ix)
	ld	a, -1 (ix)
	call	_g1_spawn_item
;src/games/g1_sidescroll.c:172: b->kind = 6;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x06
;src/games/g1_sidescroll.c:173: psg_play_sfx(SFX_POWERUP);
	ld	a, #0x05
	call	_psg_play_sfx
	jp	00131$
00117$:
;src/games/g1_sidescroll.c:174: } else if (b->kind == 4) {
	ld	a, -3 (ix)
	sub	a, #0x04
	jr	nz, 00114$
;src/games/g1_sidescroll.c:175: g1_spawn_item(tx, ty, 6); /* Star */
	ld	a, #0x06
	push	af
	inc	sp
	ld	l, -2 (ix)
	ld	a, -1 (ix)
	call	_g1_spawn_item
;src/games/g1_sidescroll.c:176: b->kind = 6;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x06
;src/games/g1_sidescroll.c:177: psg_play_sfx(SFX_POWERUP);
	ld	a, #0x05
	call	_psg_play_sfx
	jp	00131$
00114$:
;src/games/g1_sidescroll.c:178: } else if (b->kind == 5) {
	ld	a, -3 (ix)
	sub	a, #0x05
	jr	nz, 00111$
;src/games/g1_sidescroll.c:179: if (b->timer == 0) b->timer = 240;
	pop	hl
	push	hl
	ld	de, #0x0004
	add	hl, de
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	dec	hl
	ld	a, b
	or	a, c
	jr	nz, 00102$
	ld	(hl), #0xf0
	inc	hl
	ld	(hl), #0x00
00102$:
;src/games/g1_sidescroll.c:180: g1.coins++;
	ld	a, (#(_ws + 28) + 0)
	inc	a
	ld	(#(_ws + 28)), a
;src/games/g1_sidescroll.c:181: g1.score += 200;
	ld	hl, (#(_ws + 24) + 0)
	ld	bc, (#(_ws + 24) + 2)
	push	de
	ld	de, #0x00c8
	add	hl, de
	pop	de
	jr	nc, 00252$
	inc	bc
00252$:
	ld	((_ws + 24)), hl
	ld	((_ws + 24)+2), bc
;src/games/g1_sidescroll.c:182: b->hits_left--;
	pop	hl
	push	hl
	inc	hl
	inc	hl
	inc	hl
	dec	(hl)
;src/games/g1_sidescroll.c:183: psg_play_sfx(SFX_COIN);
	push	hl
	ld	a, #0x02
	call	_psg_play_sfx
	pop	hl
;src/games/g1_sidescroll.c:184: if (b->hits_left == 0) b->kind = 6;
	ld	a, (hl)
	or	a, a
	jr	nz, 00131$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x06
	jr	00131$
00111$:
;src/games/g1_sidescroll.c:185: } else if (b->kind == 3) {
	ld	a, -3 (ix)
	sub	a, #0x03
	jr	nz, 00131$
;src/games/g1_sidescroll.c:186: if (g1.form >= G1_STATE_SUPER) {
	ld	a, (#(_ws + 8) + 0)
	sub	a, #0x01
	jr	c, 00106$
;src/games/g1_sidescroll.c:187: b->x_tile = 255;
	pop	de
	pop	hl
	push	hl
	push	de
	ld	(hl), #0xff
;src/games/g1_sidescroll.c:188: g1.score += 50;
	ld	hl, (#(_ws + 24) + 0)
	ld	bc, (#(_ws + 24) + 2)
	push	de
	ld	de, #0x0032
	add	hl, de
	pop	de
	jr	nc, 00255$
	inc	bc
00255$:
	ld	((_ws + 24)), hl
	ld	((_ws + 24)+2), bc
;src/games/g1_sidescroll.c:189: psg_play_sfx(SFX_BREAK);
	ld	a, #0x04
	call	_psg_play_sfx
	jr	00131$
00106$:
;src/games/g1_sidescroll.c:191: psg_play_sfx(SFX_STOMP);
	ld	a, #0x03
	call	_psg_play_sfx
;src/games/g1_sidescroll.c:194: break;
	jr	00131$
00130$:
;src/games/g1_sidescroll.c:155: for (i = 0; i < G1_MAX_BLOCKS; i++) {
	inc	-3 (ix)
	ld	a, -3 (ix)
	sub	a, #0x20
	jp	c, 00129$
00131$:
;src/games/g1_sidescroll.c:197: }
	ld	sp, ix
	pop	ix
	ret
;src/games/g1_sidescroll.c:199: static void g1_update_hud(void) {
;	---------------------------------
; Function g1_update_hud
; ---------------------------------
_g1_update_hud:
	call	___sdcc_enter_ix
	ld	hl, #-39
	add	hl, sp
	ld	sp, hl
;src/games/g1_sidescroll.c:201: uint16_t sec = g1.time_frames / 60;
	ld	hl, (#_ws + 30)
	ld	de, #0x003c
	call	__divuint
	ld	-6 (ix), e
	ld	-5 (ix), d
;src/games/g1_sidescroll.c:202: uint32_t s = g1.score;
	ld	de, #_ws + 24
	ld	hl, #35
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
;src/games/g1_sidescroll.c:204: for (i = 0; i < 32; i++) buf[i] = ' ';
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
;src/games/g1_sidescroll.c:205: buf[32] = '\0';
	ld	-7 (ix), #0x00
;src/games/g1_sidescroll.c:206: buf[0] = 'M'; buf[1] = 'A'; buf[2] = 'R'; buf[3] = 'I'; buf[4] = 'O';
	ld	-39 (ix), #0x4d
	ld	-38 (ix), #0x41
	ld	-37 (ix), #0x52
	ld	-36 (ix), #0x49
	ld	-35 (ix), #0x4f
;src/games/g1_sidescroll.c:207: for (i = 0; i < 6; i++) {
	ld	c, #0x00
00105$:
;src/games/g1_sidescroll.c:208: buf[11 - i] = (char)('0' + (s % 10));
	ld	b, c
	ld	a, #0x0b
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
;src/games/g1_sidescroll.c:209: s /= 10;
	push	bc
	ld	hl, #0x0000
	push	hl
	ld	l, #0x0a
	push	hl
	ld	e, -4 (ix)
	ld	d, -3 (ix)
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;src/games/g1_sidescroll.c:207: for (i = 0; i < 6; i++) {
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
;src/games/g1_sidescroll.c:211: buf[14] = 'C';
	ld	-25 (ix), #0x43
;src/games/g1_sidescroll.c:212: buf[15] = (char)('0' + (g1.coins / 10));
	ld	a, (#(_ws + 28) + 0)
	ld	l, #0x0a
	call	__divuchar
	ld	a, e
	add	a, #0x30
	ld	-24 (ix), a
;src/games/g1_sidescroll.c:213: buf[16] = (char)('0' + (g1.coins % 10));
	ld	a, (#(_ws + 28) + 0)
	ld	l, #0x0a
	call	__moduchar
	ld	a, e
	add	a, #0x30
	ld	-23 (ix), a
;src/games/g1_sidescroll.c:214: buf[19] = 'W'; buf[20] = '1'; buf[21] = '-'; buf[22] = '1';
	ld	-20 (ix), #0x57
	ld	-19 (ix), #0x31
	ld	-18 (ix), #0x2d
	ld	-17 (ix), #0x31
;src/games/g1_sidescroll.c:215: buf[25] = 'T';
	ld	-14 (ix), #0x54
;src/games/g1_sidescroll.c:216: buf[27] = (char)('0' + ((sec / 100) % 10));
	ld	c, -6 (ix)
	ld	b, -5 (ix)
	push	bc
	ld	de, #0x0064
	ld	l, c
	ld	h, b
	call	__divuint
	ld	a, e
	ld	l, #0x0a
	call	__moduchar
	ld	a, e
	pop	bc
	add	a, #0x30
	ld	-12 (ix), a
;src/games/g1_sidescroll.c:217: buf[28] = (char)('0' + ((sec / 10) % 10));
	push	bc
	ld	de, #0x000a
	ld	l, c
	ld	h, b
	call	__divuint
	ld	a, e
	ld	l, #0x0a
	call	__moduchar
	ld	a, e
	pop	bc
	add	a, #0x30
	ld	-11 (ix), a
;src/games/g1_sidescroll.c:218: buf[29] = (char)('0' + (sec % 10));
	ld	de, #0x000a
	ld	l, c
	ld	h, b
	call	__moduint
	ld	a, e
	add	a, #0x30
	ld	-10 (ix), a
;src/games/g1_sidescroll.c:219: vdp_print_hud(0, 0, buf);
	ld	hl, #0
	add	hl, sp
	push	hl
	xor	a, a
	ld	l, a
	call	_vdp_print_hud
;src/games/g1_sidescroll.c:220: }
	ld	sp, ix
	pop	ix
	ret
;src/games/g1_sidescroll.c:222: static void g1_init(void) {
;	---------------------------------
; Function g1_init
; ---------------------------------
_g1_init:
;src/games/g1_sidescroll.c:224: backdrop_color = COL_LT_BLUE;
	ld	hl, #_backdrop_color
	ld	(hl), #0x05
;src/games/g1_sidescroll.c:225: vdp_write_reg(7, COL_LT_BLUE);
	ld	l, #0x05
	ld	a, #0x07
	call	_vdp_write_reg
;src/games/g1_sidescroll.c:226: vdp_load_hud_font(COL_WHITE, COL_LT_BLUE);
	ld	l, #0x05
	ld	a, #0x0f
	call	_vdp_load_hud_font
;src/games/g1_sidescroll.c:227: vdp_clear_pnt(T_SKY);
	xor	a, a
	call	_vdp_clear_pnt
;src/games/g1_sidescroll.c:228: vdp_clear_sprites();
	call	_vdp_clear_sprites
;src/games/g1_sidescroll.c:230: g1.px = INT_TO_FX(32);
	ld	hl, #0x0200
	ld	(_ws), hl
;src/games/g1_sidescroll.c:231: g1.py = INT_TO_FX(144);
	ld	h, #0x09
	ld	((_ws + 2)), hl
;src/games/g1_sidescroll.c:232: g1.pvx = 0;
	ld	h, l
	ld	((_ws + 4)), hl
;src/games/g1_sidescroll.c:233: g1.pvy = 0;
	ld	((_ws + 6)), hl
;src/games/g1_sidescroll.c:234: g1.form = G1_STATE_SMALL;
	ld	hl, #_ws + 8
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:235: g1.grounded = 1;
	ld	hl, #_ws + 9
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:236: g1.coyote_timer = 0;
	ld	hl, #_ws + 10
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:237: g1.facing = 1;
	ld	hl, #_ws + 11
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:238: g1.ducking = 0;
	ld	hl, #_ws + 12
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:239: g1.star_timer = 0;
	ld	hl, #0x0000
	ld	((_ws + 13)), hl
;src/games/g1_sidescroll.c:240: g1.invuln_timer = 0;
	ld	((_ws + 15)), hl
;src/games/g1_sidescroll.c:241: g1.warp_hold_timer = 0;
	ld	hl, #_ws + 17
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:242: g1.in_underground = 0;
	ld	hl, #_ws + 18
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:243: g1.goal_sequence = 0;
	ld	hl, #_ws + 19
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:244: g1.goal_timer = 0;
	ld	hl, #_ws + 20
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:245: g1.shell_combo = 0;
	ld	hl, #_ws + 21
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:246: g1.cam_x_px = 0;
	ld	hl, #0x0000
	ld	((_ws + 22)), hl
;src/games/g1_sidescroll.c:247: g1.score = 0;
	ld	((_ws + 24)), hl
	ld	((_ws + 24)+2), hl
;src/games/g1_sidescroll.c:248: g1.coins = 0;
	ld	hl, #_ws + 28
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:249: g1.lives = 3;
	ld	hl, #_ws + 29
	ld	(hl), #0x03
;src/games/g1_sidescroll.c:250: g1.time_frames = 400U * 60U;
	ld	hl, #0x5dc0
	ld	((_ws + 30)), hl
;src/games/g1_sidescroll.c:251: g1.coin_pop_timer = 0;
	ld	hl, #_ws + 496
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:253: for (i = 0; i < G1_MAX_FIREBALLS; i++) g1.fireballs[i].active = 0;
	ld	c, #0x00
00103$:
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	ld	l, a
	ld	h, #0x00
	ld	de, #(_ws + 248)
	add	hl, de
	ld	de, #0x0008
	add	hl, de
	ld	(hl), #0x00
	inc	c
	ld	a, c
	sub	a, #0x02
	jr	c, 00103$
;src/games/g1_sidescroll.c:254: for (i = 0; i < G1_MAX_DEBRIS; i++) g1.debris[i].active = 0;
	ld	c, #0x00
00105$:
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	ld	l, a
	ld	h, #0x00
	ld	de, #(_ws + 266)
	add	hl, de
	ld	de, #0x0008
	add	hl, de
	ld	(hl), #0x00
	inc	c
	ld	a, c
	sub	a, #0x04
	jr	c, 00105$
;src/games/g1_sidescroll.c:256: g1_init_blocks();
	call	_g1_init_blocks
;src/games/g1_sidescroll.c:257: g1_init_enemies();
	call	_g1_init_enemies
;src/games/g1_sidescroll.c:258: g1_update_hud();
	call	_g1_update_hud
;src/games/g1_sidescroll.c:259: psg_play_bgm(BGM_G1_A, BGM_G1_B, BGM_G1_C);
	ld	hl, #_BGM_G1_C
	push	hl
	ld	de, #_BGM_G1_B
	ld	hl, #_BGM_G1_A
	call	_psg_play_bgm
;src/games/g1_sidescroll.c:260: }
	ret
;src/games/g1_sidescroll.c:262: static void g1_update(void) {
;	---------------------------------
; Function g1_update
; ---------------------------------
_g1_update:
	call	___sdcc_enter_ix
	ld	hl, #-13
	add	hl, sp
	ld	sp, hl
;src/games/g1_sidescroll.c:267: if (g1.time_frames > 0 && !g1.goal_sequence) g1.time_frames--;
	ld	hl, (#(_ws + 30) + 0)
	ld	bc, #_ws + 19
	ld	a, h
	or	a, l
	jr	z, 00102$
	ld	a, (bc)
	or	a, a
	jr	nz, 00102$
	dec	hl
	ld	((_ws + 30)), hl
00102$:
;src/games/g1_sidescroll.c:268: if (g1.star_timer > 0) g1.star_timer--;
	ld	hl, (#(_ws + 13) + 0)
	ld	a, h
	or	a, l
	jr	z, 00105$
	dec	hl
	ld	((_ws + 13)), hl
00105$:
;src/games/g1_sidescroll.c:269: if (g1.invuln_timer > 0) g1.invuln_timer--;
	ld	hl, (#(_ws + 15) + 0)
	ld	a, h
	or	a, l
	jr	z, 00107$
	dec	hl
	ld	((_ws + 15)), hl
00107$:
;src/games/g1_sidescroll.c:270: if (g1.coin_pop_timer > 0) g1.coin_pop_timer--;
	ld	hl, #_ws + 496
	ld	a, (hl)
	or	a, a
	jr	z, 00109$
	dec	a
	ld	(hl), a
00109$:
;src/games/g1_sidescroll.c:273: if (g1.goal_sequence) {
	ld	a, (bc)
	ld	-1 (ix), a
	or	a, a
	jp	z, 00118$
;src/games/g1_sidescroll.c:274: g1.goal_timer++;
	ld	hl, #_ws + 20
	inc	(hl)
	ld	a, (hl)
;src/games/g1_sidescroll.c:275: if (FX_TO_INT(g1.py) < 144) {
	ld	bc, #_ws + 2
	ld	l, c
	ld	h, b
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	l, e
	ld	h, d
	ld	a, #0x04
01093$:
	sra	h
	rr	l
	dec	a
	jr	nz, 01093$
	ld	a, l
	sub	a, #0x90
	ld	a, h
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00111$
;src/games/g1_sidescroll.c:276: g1.py += 32; /* slide down pole */
	ld	hl, #0x0020
	add	hl, de
	ld	a, l
	ld	(bc), a
	inc	bc
	ld	a, h
	ld	(bc), a
	jr	00112$
00111$:
;src/games/g1_sidescroll.c:278: g1.px += 16; /* walk to castle */
	ld	hl, (#_ws + 0)
	ld	bc, #0x0010
	add	hl, bc
	ld	(_ws), hl
00112$:
;src/games/g1_sidescroll.c:267: if (g1.time_frames > 0 && !g1.goal_sequence) g1.time_frames--;
	ld	hl, #(_ws + 30)
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-1 (ix), a
;src/games/g1_sidescroll.c:280: if (g1.time_frames >= 60) {
	ld	a, -2 (ix)
	sub	a, #0x3c
	ld	a, -1 (ix)
	sbc	a, #0x00
	jr	c, 00114$
;src/games/g1_sidescroll.c:281: g1.time_frames -= 60;
	ld	a, -2 (ix)
	add	a, #0xc4
	ld	c, a
	ld	a, -1 (ix)
	adc	a, #0xff
	ld	b, a
	ld	-2 (ix), c
	ld	-1 (ix), b
	ld	hl, #(_ws + 30)
	ld	a, -2 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -1 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:282: g1.score += 50;
	ld	de, #(_ws + 24)
	ld	hl, #5
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
	ld	de, #0x0032
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -6 (ix)
	adc	a, #0x00
	ld	-2 (ix), a
	ld	a, -5 (ix)
	adc	a, #0x00
	ld	-1 (ix), a
	ld	de, #(_ws + 24)
	ld	hl, #9
	add	hl, sp
	ld	bc, #0x0004
	ldir
00114$:
;src/games/g1_sidescroll.c:284: if ((frame_cnt & 7) == 0) g1_update_hud();
	ld	a, (_frame_cnt)
	and	a, #0x07
	jp	nz, 00267$
	call	_g1_update_hud
;src/games/g1_sidescroll.c:285: return;
	jp	00267$
00118$:
;src/games/g1_sidescroll.c:289: max_spd = (input.held & BTN_B) ? 40 : 24; /* 2.5 px/f dash vs 1.5 px/f walk */
	ld	a, (#_input + 0)
	bit	5, a
	jr	z, 00269$
	ld	-1 (ix), #0x28
	jr	00270$
00269$:
	ld	-1 (ix), #0x18
00270$:
	ld	a, -1 (ix)
	ld	-8 (ix), a
	ld	-7 (ix), #0x00
;src/games/g1_sidescroll.c:290: accel = (input.held & BTN_B) ? 2 : 1;
	ld	a, (#_input + 0)
	bit	5, a
	ld	a, #0x02
	jr	nz, 00272$
	ld	a, #0x01
00272$:
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
;src/games/g1_sidescroll.c:291: g1.ducking = (g1.form >= G1_STATE_SUPER && (input.held & BTN_DOWN) && g1.grounded) ? 1 : 0;
	ld	a, (#(_ws + 8) + 0)
	sub	a, #0x01
	jr	c, 00273$
	ld	a, (#_input + 0)
	rrca
	and	a, #0x01
	ld	-3 (ix), a
	or	a, a
	jr	z, 00273$
	ld	a, (#_ws + 9)
	or	a, a
	ld	a, #0x01
	jr	nz, 00274$
00273$:
	xor	a, a
00274$:
	ld	(#(_ws + 12)), a
;src/games/g1_sidescroll.c:293: if (!g1.ducking && (input.held & BTN_LEFT)) {
	or	a, a
	jr	nz, 00133$
	ld	a, (#_input + 0)
	bit	2, a
	jr	z, 00133$
;src/games/g1_sidescroll.c:294: g1.facing = 0;
	ld	hl, #_ws + 11
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:295: g1.pvx -= (g1.pvx > 0) ? 3 : accel; /* 3 = brake decel */
	ld	hl, #_ws + 4
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	e, c
	ld	d, b
	xor	a, a
	cp	a, e
	sbc	a, d
	jp	po, 01099$
	xor	a, #0x80
01099$:
	jp	p, 00281$
	ld	de, #0x0003
	jr	00282$
00281$:
	ld	e, -2 (ix)
	ld	d, #0x00
00282$:
	ld	a, c
	sub	a, e
	ld	e, a
	ld	a, b
	sbc	a, d
	ld	d, a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/games/g1_sidescroll.c:296: if (g1.pvx < -max_spd) g1.pvx = -max_spd;
	xor	a, a
	sub	a, -8 (ix)
	ld	c, a
	sbc	a, a
	ld	b, a
	ld	a, e
	sub	a, c
	ld	a, d
	sbc	a, b
	jp	po, 01100$
	xor	a, #0x80
01100$:
	jp	p, 00134$
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
	jp	00134$
00133$:
;src/games/g1_sidescroll.c:297: } else if (!g1.ducking && (input.held & BTN_RIGHT)) {
	ld	a, (#(_ws + 12) + 0)
	or	a, a
	jr	nz, 00129$
	ld	a, (#_input + 0)
	bit	3, a
	jr	z, 00129$
;src/games/g1_sidescroll.c:298: g1.facing = 1;
	ld	hl, #_ws + 11
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:295: g1.pvx -= (g1.pvx > 0) ? 3 : accel; /* 3 = brake decel */
	ld	hl, #_ws + 4
;src/games/g1_sidescroll.c:299: g1.pvx += (g1.pvx < 0) ? 3 : accel;
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	bit	7,a
	jr	z, 00283$
	ld	-2 (ix), #0x03
	ld	-1 (ix), #0
00283$:
	ld	a, -4 (ix)
	add	a, -2 (ix)
	ld	c, a
	ld	a, -3 (ix)
	adc	a, -1 (ix)
	ld	b, a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
;src/games/g1_sidescroll.c:300: if (g1.pvx > max_spd) g1.pvx = max_spd;
	ld	a, -8 (ix)
	sub	a, c
	ld	a, #0x00
	sbc	a, b
	jp	po, 01102$
	xor	a, #0x80
01102$:
	jp	p, 00134$
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, -8 (ix)
	ld	(hl), a
	inc	hl
	xor	a, a
	ld	(hl), a
	jr	00134$
00129$:
;src/games/g1_sidescroll.c:295: g1.pvx -= (g1.pvx > 0) ? 3 : accel; /* 3 = brake decel */
	ld	hl, #_ws + 4
;src/games/g1_sidescroll.c:302: if (g1.pvx > 0) g1.pvx -= 1;
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	xor	a, a
	cp	a, c
	sbc	a, b
	jp	po, 01103$
	xor	a, #0x80
01103$:
	jp	p, 00126$
	dec	bc
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
	jr	00134$
00126$:
;src/games/g1_sidescroll.c:303: else if (g1.pvx < 0) g1.pvx += 1;
	bit	7, b
	jr	z, 00134$
	inc	bc
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
00134$:
;src/games/g1_sidescroll.c:307: if (g1.grounded) {
;src/games/g1_sidescroll.c:308: g1.coyote_timer = 4;
;src/games/g1_sidescroll.c:307: if (g1.grounded) {
	ld	a, (#(_ws + 9) + 0)
	or	a, a
	jr	z, 00139$
;src/games/g1_sidescroll.c:308: g1.coyote_timer = 4;
	ld	hl, #(_ws + 10)
	ld	(hl), #0x04
	jr	00140$
00139$:
;src/games/g1_sidescroll.c:309: } else if (g1.coyote_timer > 0) {
	ld	a, (#(_ws + 10) + 0)
	or	a, a
	jr	z, 00140$
;src/games/g1_sidescroll.c:310: g1.coyote_timer--;
	dec	a
	ld	(#(_ws + 10)), a
00140$:
;src/games/g1_sidescroll.c:313: if (g1.coyote_timer > 0 && input_consume_buffer(BTN_A)) {
	ld	a, (#(_ws + 10) + 0)
	ld	-1 (ix), a
	or	a, a
	jp	z, 00142$
	ld	a, #0x10
	call	_input_consume_buffer
	ld	-1 (ix), a
	or	a, a
	jr	z, 00142$
;src/games/g1_sidescroll.c:314: fx16_t abs_vx = (g1.pvx < 0) ? -g1.pvx : g1.pvx;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-1 (ix), a
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
	bit	7, -3 (ix)
	jr	z, 00285$
	xor	a, a
	sub	a, -2 (ix)
	ld	-4 (ix), a
	sbc	a, a
	sub	a, -1 (ix)
	ld	-3 (ix), a
	jr	00286$
00285$:
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
00286$:
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-1 (ix), a
;src/games/g1_sidescroll.c:315: g1.pvy = (abs_vx > 24) ? -76 : -64; /* -4.75 px/f dash jump vs -4.0 px/f */
	ld	c, -2 (ix)
	ld	b, -1 (ix)
	ld	a, #0x18
	cp	a, c
	ld	a, #0x00
	sbc	a, b
	jp	po, 01104$
	xor	a, #0x80
01104$:
	jp	p, 00287$
	ld	a, #0xb4
	jr	00288$
00287$:
	ld	a, #0xc0
00288$:
	ld	l, a
	rlca
	sbc	a, a
	ld	h, a
	ld	((_ws + 6)), hl
;src/games/g1_sidescroll.c:316: g1.grounded = 0;
	ld	hl, #(_ws + 9)
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:317: g1.coyote_timer = 0;
	inc	hl
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:318: psg_play_sfx(SFX_JUMP);
	ld	a, #0x01
	call	_psg_play_sfx
00142$:
;src/games/g1_sidescroll.c:322: if (g1.form == G1_STATE_FIRE && (input.pressed & BTN_B)) {
	ld	a, (#(_ws + 8) + 0)
	cp	a, #0x02
	jp	nz, 00148$
	ld	a, (#(_input + 2) + 0)
	bit	5, a
	jp	z, 00148$
;src/games/g1_sidescroll.c:323: for (i = 0; i < G1_MAX_FIREBALLS; i++) {
	ld	c, #0x00
	ld	-1 (ix), #0x00
00263$:
;src/games/g1_sidescroll.c:324: if (!g1.fireballs[i].active) {
	ld	a, -1 (ix)
	ld	e, a
	add	a, a
	add	a, a
	add	a, a
	add	a, e
	add	a, #<((_ws + 248))
	ld	-3 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 248))
	ld	-2 (ix), a
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	de, #0x0008
	add	hl, de
	ld	a, (hl)
	or	a, a
	jr	nz, 00264$
;src/games/g1_sidescroll.c:325: g1.fireballs[i].active = 1;
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:326: g1.fireballs[i].x = g1.px;
	ld	e, -3 (ix)
	ld	d, -2 (ix)
	ld	hl, (#_ws + 0)
	ld	a, l
	ld	(de), a
	inc	de
	ld	a, h
	ld	(de), a
;src/games/g1_sidescroll.c:327: g1.fireballs[i].y = g1.py;
	ld	e, -3 (ix)
	ld	d, -2 (ix)
	inc	de
	inc	de
	ld	hl, (#_ws + 2)
	ld	a, l
	ld	(de), a
	inc	de
	ld	a, h
	ld	(de), a
;src/games/g1_sidescroll.c:328: g1.fireballs[i].vx = g1.facing ? 48 : -48; /* 3.0 px/f */
	ld	de, #0x0004
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, (#_ws + 11)
	or	a, a
	ld	a, #0x30
	jr	nz, 00290$
	ld	a, #0xd0
00290$:
	ld	b, a
	rlca
	sbc	a, a
	ld	e, a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), b
	inc	hl
	ld	(hl), e
;src/games/g1_sidescroll.c:329: g1.fireballs[i].vy = 16;
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	ld	l, a
	ld	h, #0x00
	ld	de, #(_ws + 248)
	add	hl, de
	ld	bc, #0x0006
	add	hl, bc
	ld	(hl), #0x10
	inc	hl
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:330: psg_play_sfx(SFX_SHOT);
	ld	a, #0x06
	call	_psg_play_sfx
;src/games/g1_sidescroll.c:331: break;
	jr	00148$
00264$:
;src/games/g1_sidescroll.c:323: for (i = 0; i < G1_MAX_FIREBALLS; i++) {
	inc	-1 (ix)
	ld	c, -1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x02
	jp	c, 00263$
00148$:
;src/games/g1_sidescroll.c:337: g1.pvy += ((input.held & BTN_A) && g1.pvy < 0) ? 3 : 7;
	ld	de, (#(_ws + 6) + 0)
	ld	a, (#_input + 0)
	rrca
	rrca
	rrca
	rrca
	and	a, #0x01
	jr	z, 00291$
	bit	7, d
	jr	z, 00291$
	ld	hl, #0x0003
	jr	00292$
00291$:
	ld	hl, #0x0007
00292$:
	add	hl, de
	ld	((_ws + 6)), hl
;src/games/g1_sidescroll.c:338: if (g1.pvy > 64) g1.pvy = 64;
	ld	a, #0x40
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jp	po, 01108$
	xor	a, #0x80
01108$:
	jp	p, 00151$
	ld	hl, #0x0040
	ld	((_ws + 6)), hl
00151$:
;src/games/g1_sidescroll.c:341: g1.px += g1.pvx;
	ld	bc, (#_ws + 0)
	ld	hl, (#(_ws + 4) + 0)
	add	hl, bc
	ex	de, hl
	ld	(_ws), de
;src/games/g1_sidescroll.c:342: if (FX_TO_INT(g1.px) < (int16_t)g1.cam_x_px) {
	ld	b, #0x04
01109$:
	sra	d
	rr	e
	djnz	01109$
	ld	hl, (#(_ws + 22) + 0)
	ld	a, e
	sub	a, l
	ld	a, d
	sbc	a, h
	jp	po, 01110$
	xor	a, #0x80
01110$:
	jp	p, 00153$
;src/games/g1_sidescroll.c:343: g1.px = INT_TO_FX((int16_t)g1.cam_x_px);
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	(_ws), hl
;src/games/g1_sidescroll.c:344: g1.pvx = 0;
	ld	hl, #0x0000
	ld	((_ws + 4)), hl
00153$:
;src/games/g1_sidescroll.c:346: g1.py += g1.pvy;
	ld	bc, (#(_ws + 2) + 0)
	ld	hl, (#(_ws + 6) + 0)
	add	hl, bc
	ex	de, hl
	ld	((_ws + 2)), de
;src/games/g1_sidescroll.c:348: ptx = (uint16_t)(FX_TO_INT(g1.px) + 6) / 8;
	ld	hl, (#_ws + 0)
	ld	b, #0x04
01111$:
	sra	h
	rr	l
	djnz	01111$
	ld	bc, #0x0006
	add	hl, bc
	ld	b, #0x03
01112$:
	srl	h
	rr	l
	djnz	01112$
	ld	-12 (ix), l
	ld	-11 (ix), h
;src/games/g1_sidescroll.c:349: pty = (uint16_t)(FX_TO_INT(g1.py) + 14) / 8;
	ld	b, #0x04
01113$:
	sra	d
	rr	e
	djnz	01113$
	ld	hl, #0x000e
	add	hl, de
	ld	b, #0x03
01114$:
	srl	h
	rr	l
	djnz	01114$
	ld	-10 (ix), l
	ld	-9 (ix), h
;src/games/g1_sidescroll.c:352: if (g1.pvy < 0) {
	ld	hl, (#(_ws + 6) + 0)
;src/games/g1_sidescroll.c:356: if (rem <= 3 && !g1_is_solid(g1_tile_at((uint16_t)(ptx - 1), head_ty))) {
	ld	a, -12 (ix)
	ld	-8 (ix), a
	ld	a, -11 (ix)
	ld	-7 (ix), a
;src/games/g1_sidescroll.c:352: if (g1.pvy < 0) {
	bit	7, h
	jp	z, 00165$
;src/games/g1_sidescroll.c:353: uint8_t head_ty = (uint8_t)(FX_TO_INT(g1.py) / 8);
	ld	hl, #(_ws + 2)
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-1 (ix), a
	ld	b, #0x04
01115$:
	sra	-1 (ix)
	rr	-2 (ix)
	djnz	01115$
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-1 (ix), a
	bit	7, -3 (ix)
	jr	z, 00296$
	ld	de, #0x0007
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
00296$:
	ld	a, -2 (ix)
	ld	c, -1 (ix)
	ld	b, #0x03
01116$:
	sra	c
	rr	a
	djnz	01116$
;src/games/g1_sidescroll.c:354: if (g1_is_solid(g1_tile_at(ptx, head_ty))) {
	ld	-5 (ix), a
	push	af
	inc	sp
	pop	de
	pop	hl
	push	hl
	push	de
	call	_g1_tile_at
	call	_g1_is_solid
	or	a, a
	jp	z, 00165$
;src/games/g1_sidescroll.c:355: int16_t rem = (FX_TO_INT(g1.px) + 6) & 7;
	ld	hl, #_ws
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-1 (ix), a
	ld	b, #0x04
01117$:
	sra	-1 (ix)
	rr	-2 (ix)
	djnz	01117$
	ld	de, #0x0006
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -4 (ix)
	and	a, #0x07
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
;src/games/g1_sidescroll.c:356: if (rem <= 3 && !g1_is_solid(g1_tile_at((uint16_t)(ptx - 1), head_ty))) {
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
	ld	a, #0x03
	cp	a, -2 (ix)
	jr	c, 00159$
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	dec	hl
	ld	a, -5 (ix)
	push	af
	inc	sp
	call	_g1_tile_at
	call	_g1_is_solid
	or	a, a
	jr	nz, 00159$
;src/games/g1_sidescroll.c:357: g1.px -= INT_TO_FX(rem + 1);
	ld	hl, #_ws
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-5 (ix), a
	ld	l, -2 (ix)
	ld	h, #0x00
	inc	hl
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
	ld	b, #0x04
01118$:
	sla	-2 (ix)
	rl	-1 (ix)
	djnz	01118$
	ld	a, -6 (ix)
	sub	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -5 (ix)
	sbc	a, -1 (ix)
	ld	-3 (ix), a
	ld	hl, #_ws
	ld	a, -4 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -3 (ix)
	ld	(hl), a
	jr	00165$
00159$:
;src/games/g1_sidescroll.c:358: } else if (rem >= 5 && !g1_is_solid(g1_tile_at((uint16_t)(ptx + 1), head_ty))) {
	ld	a, -2 (ix)
	sub	a, #0x05
	jr	c, 00155$
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	inc	hl
	ld	a, -5 (ix)
	push	af
	inc	sp
	call	_g1_tile_at
	call	_g1_is_solid
	or	a, a
	jr	nz, 00155$
;src/games/g1_sidescroll.c:359: g1.px += INT_TO_FX(8 - rem);
	ld	hl, #_ws
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-5 (ix), a
	ld	a, #0x08
	sub	a, -4 (ix)
	ld	-2 (ix), a
	sbc	a, a
	ld	-1 (ix), a
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
	ld	b, #0x04
01119$:
	sla	-4 (ix)
	rl	-3 (ix)
	djnz	01119$
	ld	e, -6 (ix)
	ld	d, -5 (ix)
	ld	l, -4 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	hl, #_ws
	ld	a, -2 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -1 (ix)
	ld	(hl), a
	jr	00165$
00155$:
;src/games/g1_sidescroll.c:361: g1.pvy = 0;
	ld	hl, #0x0000
	ld	((_ws + 6)), hl
;src/games/g1_sidescroll.c:362: g1_hit_block((uint8_t)ptx, head_ty);
	ld	a, -12 (ix)
	ld	l, -5 (ix)
	call	_g1_hit_block
00165$:
;src/games/g1_sidescroll.c:368: if (g1.pvy >= 0 && g1_is_solid(g1_tile_at(ptx, (uint8_t)pty))) {
	ld	hl, (#(_ws + 6) + 0)
	bit	7, h
	jr	nz, 00167$
	ld	a, -10 (ix)
	push	af
	inc	sp
	pop	de
	pop	hl
	push	hl
	push	de
	call	_g1_tile_at
	ld	-1 (ix), a
	call	_g1_is_solid
	ld	-1 (ix), a
	or	a, a
	jr	z, 00167$
;src/games/g1_sidescroll.c:369: g1.py = INT_TO_FX((int16_t)(pty * 8 - 14));
	ld	a, -10 (ix)
	ld	-2 (ix), a
	ld	a, -9 (ix)
	ld	-1 (ix), a
	ld	b, #0x03
01120$:
	sla	-2 (ix)
	rl	-1 (ix)
	djnz	01120$
	ld	a, -2 (ix)
	add	a, #0xf2
	ld	-4 (ix), a
	ld	a, -1 (ix)
	adc	a, #0xff
	ld	-3 (ix), a
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-1 (ix), a
	ld	b, #0x04
01121$:
	sla	-2 (ix)
	rl	-1 (ix)
	djnz	01121$
	ld	hl, #(_ws + 2)
	ld	a, -2 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -1 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:370: g1.pvy = 0;
	ld	hl, #0x0000
	ld	((_ws + 6)), hl
;src/games/g1_sidescroll.c:371: g1.grounded = 1;
	ld	hl, #(_ws + 9)
	ld	(hl), #0x01
	jr	00168$
00167$:
;src/games/g1_sidescroll.c:373: g1.grounded = 0;
	ld	hl, #(_ws + 9)
	ld	(hl), #0x00
00168$:
;src/games/g1_sidescroll.c:377: if (!g1.in_underground && ptx >= 57 && ptx <= 58 && g1.grounded && (input.held & BTN_DOWN)) {
	ld	a, (#(_ws + 18) + 0)
	ld	-1 (ix), a
	or	a, a
	jr	nz, 00178$
	ld	a, -8 (ix)
	sub	a, #0x39
	ld	a, -7 (ix)
	sbc	a, #0x00
	jr	c, 00178$
	ld	a, #0x3a
	cp	a, -8 (ix)
	ld	a, #0x00
	sbc	a, -7 (ix)
	jr	c, 00178$
	ld	a, (#(_ws + 9) + 0)
	ld	-2 (ix), a
	or	a, a
	jr	z, 00178$
	ld	a, (#_input + 0)
	bit	1, a
	jr	z, 00178$
;src/games/g1_sidescroll.c:378: g1.warp_hold_timer++;
	ld	a, (#(_ws + 17) + 0)
	inc	a
	ld	hl, #(_ws + 17)
	ld	(hl), a
;src/games/g1_sidescroll.c:379: if (g1.warp_hold_timer >= 15) {
	sub	a, #0x0f
	jr	c, 00179$
;src/games/g1_sidescroll.c:380: g1.in_underground = 1;
	inc	hl
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:381: g1.warp_hold_timer = 0;
	dec	hl
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:382: g1.cam_x_px = 0;
	ld	hl, #0x0000
	ld	((_ws + 22)), hl
;src/games/g1_sidescroll.c:383: g1.px = INT_TO_FX(24);
	ld	hl, #0x0180
	ld	(_ws), hl
;src/games/g1_sidescroll.c:384: g1.py = INT_TO_FX(32);
	ld	hl, #0x0200
	ld	((_ws + 2)), hl
;src/games/g1_sidescroll.c:385: backdrop_color = COL_BLACK;
	ld	hl, #_backdrop_color
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:386: vdp_write_reg(7, COL_BLACK);
	ld	l, #0x01
	ld	a, #0x07
	call	_vdp_write_reg
;src/games/g1_sidescroll.c:387: psg_play_sfx(SFX_WARP);
	ld	a, #0x08
	call	_psg_play_sfx
	jr	00179$
00178$:
;src/games/g1_sidescroll.c:389: } else if (g1.in_underground && ptx >= 28 && (input.held & BTN_RIGHT)) {
	ld	a, -1 (ix)
	or	a, a
	jr	z, 00173$
	ld	a, -12 (ix)
	ld	b, -11 (ix)
	sub	a, #0x1c
	ld	a, b
	sbc	a, #0x00
	jr	c, 00173$
	ld	a, (#_input + 0)
	bit	3, a
	jr	z, 00173$
;src/games/g1_sidescroll.c:390: g1.in_underground = 0;
	ld	hl, #(_ws + 18)
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:391: g1.cam_x_px = 160 * 8;
	ld	hl, #0x0500
	ld	((_ws + 22)), hl
;src/games/g1_sidescroll.c:392: g1.px = INT_TO_FX(163 * 8);
	ld	hl, #0x5180
	ld	(_ws), hl
;src/games/g1_sidescroll.c:393: g1.py = INT_TO_FX(128);
	ld	hl, #0x0800
	ld	((_ws + 2)), hl
;src/games/g1_sidescroll.c:394: backdrop_color = COL_LT_BLUE;
	ld	hl, #_backdrop_color
	ld	(hl), #0x05
;src/games/g1_sidescroll.c:395: vdp_write_reg(7, COL_LT_BLUE);
	ld	l, #0x05
	ld	a, #0x07
	call	_vdp_write_reg
;src/games/g1_sidescroll.c:396: psg_play_sfx(SFX_WARP);
	ld	a, #0x08
	call	_psg_play_sfx
	jr	00179$
00173$:
;src/games/g1_sidescroll.c:398: g1.warp_hold_timer = 0;
	ld	hl, #_ws + 17
	ld	(hl), #0x00
00179$:
;src/games/g1_sidescroll.c:402: if (!g1.in_underground) {
;src/games/g1_sidescroll.c:282: g1.score += 50;
;src/games/g1_sidescroll.c:402: if (!g1.in_underground) {
	ld	a, (#(_ws + 18) + 0)
	or	a, a
	jp	nz, 00464$
;src/games/g1_sidescroll.c:403: int16_t px_i = FX_TO_INT(g1.px);
	ld	de, (#_ws + 0)
	ld	b, #0x04
01124$:
	sra	d
	rr	e
	djnz	01124$
;src/games/g1_sidescroll.c:404: if (px_i > (int16_t)g1.cam_x_px + 112) {
	ld	hl, (#(_ws + 22) + 0)
	ld	bc, #0x0070
	add	hl, bc
	ld	a, l
	sub	a, e
	ld	a, h
	sbc	a, d
	jp	po, 01125$
	xor	a, #0x80
01125$:
	jp	p, 00187$
;src/games/g1_sidescroll.c:405: g1.cam_x_px = (uint16_t)(px_i - 112);
	ld	a, e
	add	a, #0x90
	ld	l, a
	ld	a, d
	adc	a, #0xff
	ld	h, a
	ld	((_ws + 22)), hl
;src/games/g1_sidescroll.c:406: if (g1.cam_x_px > (G1_WORLD_LEN_TILES - 32) * 8) {
	ld	a, #0xa0
	cp	a, l
	ld	a, #0x05
	sbc	a, h
	jr	nc, 00187$
;src/games/g1_sidescroll.c:407: g1.cam_x_px = (G1_WORLD_LEN_TILES - 32) * 8;
	ld	hl, #0x05a0
	ld	((_ws + 22)), hl
00187$:
;src/games/g1_sidescroll.c:410: if (ptx >= G1_GOAL_X_TILES) {
	ld	a, -12 (ix)
	ld	b, -11 (ix)
	sub	a, #0xc6
	ld	a, b
	sbc	a, #0x00
	jr	c, 00464$
;src/games/g1_sidescroll.c:411: g1.goal_sequence = 1;
	ld	hl, #(_ws + 19)
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:412: g1.score += (FX_TO_INT(g1.py) < 96) ? 5000 : 800;
	ld	de, #(_ws + 24)
	ld	hl, #9
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
	ld	hl, (#(_ws + 2) + 0)
	ld	b, #0x04
01126$:
	sra	h
	rr	l
	djnz	01126$
	ld	a, l
	sub	a, #0x60
	ld	a, h
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00297$
	ld	de, #0x1388
	jr	00298$
00297$:
	ld	de, #0x0320
00298$:
	ld	a, d
	rlca
	sbc	hl, hl
	ld	a, e
	add	a, -4 (ix)
	ld	c, a
	ld	a, d
	adc	a, -3 (ix)
	ld	b, a
	ld	a, l
	adc	a, -2 (ix)
	ld	l, a
	ld	a, h
	adc	a, -1 (ix)
	ld	h, a
	ld	((_ws + 24)), bc
	ld	((_ws + 24)+2), hl
;src/games/g1_sidescroll.c:413: psg_play_sfx(SFX_POWERUP);
	ld	a, #0x05
	call	_psg_play_sfx
;src/games/g1_sidescroll.c:418: for (i = 0; i < G1_MAX_FIREBALLS; i++) {
00464$:
	ld	c, #0x00
00265$:
;src/games/g1_sidescroll.c:419: if (!g1.fireballs[i].active) continue;
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	add	a, #<((_ws + 248))
	ld	-2 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 248))
	ld	-1 (ix), a
	ld	de, #0x0008
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	a, (hl)
	or	a, a
	jp	z, 00199$
;src/games/g1_sidescroll.c:420: g1.fireballs[i].x += g1.fireballs[i].vx;
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	add	hl, de
	ex	de, hl
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/games/g1_sidescroll.c:421: g1.fireballs[i].vy += 4;
	ld	a, -2 (ix)
	add	a, #0x06
	ld	e, a
	ld	a, -1 (ix)
	adc	a, #0x00
	ld	d, a
	ld	l, e
	ld	h, d
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	inc	hl
	inc	hl
	inc	hl
	inc	hl
	ld	-8 (ix), l
	ld	-7 (ix), h
	ld	l, e
	ld	h, d
	ld	a, -8 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -7 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:422: g1.fireballs[i].y += g1.fireballs[i].vy;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-1 (ix), a
	dec	hl
	ld	a, -8 (ix)
	add	a, -2 (ix)
	ld	b, a
	ld	a, -7 (ix)
	adc	a, -1 (ix)
	ld	(hl), b
	inc	hl
	ld	(hl), a
	dec	hl
;src/games/g1_sidescroll.c:423: if (FX_TO_INT(g1.fireballs[i].y) >= 152) {
	ld	-2 (ix), b
	ld	-1 (ix), a
	ld	b, #0x04
01127$:
	sra	-1 (ix)
	rr	-2 (ix)
	djnz	01127$
	ld	a, -2 (ix)
	sub	a, #0x98
	ld	a, -1 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00195$
;src/games/g1_sidescroll.c:424: g1.fireballs[i].y = INT_TO_FX(152);
	ld	(hl), #0x80
	inc	hl
	ld	(hl), #0x09
;src/games/g1_sidescroll.c:425: g1.fireballs[i].vy = -36;
	ld	a, #0xdc
	ld	(de), a
	inc	de
	ld	a, #0xff
	ld	(de), a
00195$:
;src/games/g1_sidescroll.c:427: if (FX_TO_INT(g1.fireballs[i].x) > (int16_t)g1.cam_x_px + 256 ||
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	b, #0x04
01128$:
	sra	d
	rr	e
	djnz	01128$
;src/games/g1_sidescroll.c:342: if (FX_TO_INT(g1.px) < (int16_t)g1.cam_x_px) {
	ld	hl, (#(_ws + 22) + 0)
;src/games/g1_sidescroll.c:427: if (FX_TO_INT(g1.fireballs[i].x) > (int16_t)g1.cam_x_px + 256 ||
	ld	a, l
	ld	b, h
	ld	-4 (ix), a
	ld	a, b
	inc	a
	ld	-3 (ix), a
	ld	-2 (ix), e
	ld	-1 (ix), d
	ld	a, -4 (ix)
	sub	a, -2 (ix)
	ld	a, -3 (ix)
	sbc	a, -1 (ix)
	jp	po, 01129$
	xor	a, #0x80
01129$:
	jp	m, 00196$
;src/games/g1_sidescroll.c:428: FX_TO_INT(g1.fireballs[i].x) < (int16_t)g1.cam_x_px) {
	ld	a, e
	sub	a, l
	ld	a, d
	sbc	a, h
	jp	po, 01130$
	xor	a, #0x80
01130$:
	jp	p, 00199$
00196$:
;src/games/g1_sidescroll.c:429: g1.fireballs[i].active = 0;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), #0x00
00199$:
;src/games/g1_sidescroll.c:418: for (i = 0; i < G1_MAX_FIREBALLS; i++) {
	inc	c
	ld	a, c
	sub	a, #0x02
	jp	c, 00265$
;src/games/g1_sidescroll.c:434: for (i = 0; i < G1_MAX_ENEMIES; i++) {
	ld	-1 (ix), #0x00
00266$:
;src/games/g1_sidescroll.c:435: G1Entity *e = &g1.entities[i];
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, #<((_ws + 32))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_ws + 32))
	ld	b, a
;src/games/g1_sidescroll.c:437: if (!e->active) continue;
	ld	hl, #0x0008
	add	hl, bc
	ex	de, hl
	ld	a, (de)
	or	a, a
	jp	z, 00259$
;src/games/g1_sidescroll.c:439: if (e->type == 0 && e->state > 0) {
	ld	hl, #0x0009
	add	hl, bc
	ld	-11 (ix), l
	ld	-10 (ix), h
	ld	a, (hl)
	ld	-2 (ix), a
	ld	hl, #0x000a
	add	hl, bc
	ld	-9 (ix), l
	ld	-8 (ix), h
	ld	a, -2 (ix)
	or	a, a
	jr	nz, 00206$
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, (hl)
	or	a, a
	jr	z, 00206$
;src/games/g1_sidescroll.c:441: e->state--;
	dec	a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:442: if (e->state == 0) e->active = 0;
	or	a,a
	jp	nz,00259$
	ld	(de), a
;src/games/g1_sidescroll.c:443: continue;
	jp	00259$
00206$:
;src/games/g1_sidescroll.c:450: e->vx = -8;
	ld	hl, #0x0004
	add	hl, bc
	ld	-7 (ix), l
	ld	-6 (ix), h
;src/games/g1_sidescroll.c:445: if (e->type == 2) {
	ld	a, -2 (ix)
	sub	a, #0x02
	jr	nz, 00211$
;src/games/g1_sidescroll.c:447: e->state++;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, (hl)
	inc	a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:448: if (e->state >= 250) { /* 420F scaled or 250 ticks */
	sub	a, #0xfa
	jr	c, 00211$
;src/games/g1_sidescroll.c:449: e->type = 1;
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	(hl), #0x01
;src/games/g1_sidescroll.c:450: e->vx = -8;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), #0xf8
	inc	hl
	ld	(hl), #0xff
;src/games/g1_sidescroll.c:451: e->state = 0;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), #0x00
00211$:
;src/games/g1_sidescroll.c:455: e->x += e->vx;
	pop	hl
	push	bc
	pop	hl
	push	hl
	ld	a, (hl)
	ld	-5 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-4 (ix), a
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	a, (hl)
	inc	hl
	ld	l, (hl)
	add	a, -5 (ix)
	ld	-3 (ix), a
	ld	a, l
	adc	a, -4 (ix)
	ld	-2 (ix), a
	pop	hl
	push	hl
	ld	a, -3 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -2 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:456: if (e->type == 6) { /* Bouncing Star */
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	l, (hl)
;src/games/g1_sidescroll.c:458: e->y += e->vy;
	ld	a, c
	add	a, #0x02
	ld	-5 (ix), a
	ld	a, b
	adc	a, #0x00
	ld	-4 (ix), a
;src/games/g1_sidescroll.c:456: if (e->type == 6) { /* Bouncing Star */
	ld	a, l
	sub	a, #0x06
	jr	nz, 00215$
;src/games/g1_sidescroll.c:457: e->vy += 3;
	ld	hl, #0x0006
	add	hl, bc
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	inc	bc
	inc	bc
	inc	bc
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
;src/games/g1_sidescroll.c:458: e->y += e->vy;
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	add	hl, bc
	ld	c, l
	ld	b, h
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), c
	inc	hl
	ld	(hl), b
;src/games/g1_sidescroll.c:459: if (FX_TO_INT(e->y) >= 144) {
	ld	a, #0x04
01135$:
	sra	b
	rr	c
	dec	a
	jr	nz, 01135$
	ld	a, c
	sub	a, #0x90
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	c, 00215$
;src/games/g1_sidescroll.c:460: e->y = INT_TO_FX(144);
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	(hl), #0x00
	inc	hl
	ld	(hl), #0x09
;src/games/g1_sidescroll.c:461: e->vy = -40;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), #0xd8
	inc	hl
	ld	(hl), #0xff
00215$:
;src/games/g1_sidescroll.c:465: dx = FX_TO_INT(g1.px) - FX_TO_INT(e->x);
	ld	hl, (#_ws + 0)
	ld	a, l
	ld	c, h
	ld	b, #0x04
01136$:
	sra	c
	rr	a
	djnz	01136$
	pop	hl
	push	hl
	ld	b, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, b
	ld	b, #0x04
01137$:
	sra	h
	rr	l
	djnz	01137$
	sub	a, l
	ld	-3 (ix), a
	ld	a, c
	sbc	a, h
	ld	-2 (ix), a
;src/games/g1_sidescroll.c:466: dy = FX_TO_INT(g1.py) - FX_TO_INT(e->y);
	ld	bc, (#(_ws + 2) + 0)
	ld	a, #0x04
01138$:
	sra	b
	rr	c
	dec	a
	jr	nz, 01138$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	a, #0x04
01139$:
	sra	h
	rr	l
	dec	a
	jr	nz, 01139$
	ld	a, c
	sub	a, l
	ld	c, a
	ld	a, b
	sbc	a, h
	ld	b, a
;src/games/g1_sidescroll.c:467: if (dx > -12 && dx < 12 && dy > -14 && dy < 14) {
	ld	a, #0xf4
	cp	a, -3 (ix)
	ld	a, #0xff
	sbc	a, -2 (ix)
	jp	po, 01140$
	xor	a, #0x80
01140$:
	jp	p, 00259$
	ld	a, -3 (ix)
	ld	-5 (ix), a
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -5 (ix)
	sub	a, #0x0c
	ld	a, -4 (ix)
	rla
	ccf
	rra
	sbc	a, #0x80
	jp	nc, 00259$
	ld	a, #0xf2
	cp	a, c
	ld	a, #0xff
	sbc	a, b
	jp	po, 01141$
	xor	a, #0x80
01141$:
	jp	p, 00259$
	ld	l, c
	ld	h, b
	ld	a, l
	sub	a, #0x0e
	ld	a, h
	rla
	ccf
	rra
	sbc	a, #0x80
	jp	nc, 00259$
;src/games/g1_sidescroll.c:439: if (e->type == 0 && e->state > 0) {
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, (hl)
;src/games/g1_sidescroll.c:468: if (e->type >= 4) {
	ld	-3 (ix), a
	sub	a, #0x04
	jr	c, 00252$
;src/games/g1_sidescroll.c:470: if (e->type == 4 && g1.form == G1_STATE_SMALL) g1.form = G1_STATE_SUPER;
	ld	a, -3 (ix)
	sub	a, #0x04
	jr	nz, 00225$
	ld	a, (#(_ws + 8) + 0)
	or	a, a
	jr	nz, 00225$
	ld	hl, #(_ws + 8)
	ld	(hl), #0x01
	jr	00226$
00225$:
;src/games/g1_sidescroll.c:471: else if (e->type == 5) g1.form = G1_STATE_FIRE;
	ld	a, -3 (ix)
	sub	a, #0x05
	jr	nz, 00222$
	ld	hl, #(_ws + 8)
	ld	(hl), #0x02
	jr	00226$
00222$:
;src/games/g1_sidescroll.c:472: else if (e->type == 6) g1.star_timer = 600;
	ld	a, -3 (ix)
	sub	a, #0x06
	jr	nz, 00219$
	ld	hl, #0x0258
	ld	((_ws + 13)), hl
	jr	00226$
00219$:
;src/games/g1_sidescroll.c:473: else if (e->type == 7) g1.lives++;
	ld	a, -3 (ix)
	sub	a, #0x07
	jr	nz, 00226$
	ld	hl, #_ws + 29
	inc	(hl)
	ld	a, (hl)
00226$:
;src/games/g1_sidescroll.c:474: g1.score += 1000;
	ld	hl, (#(_ws + 24) + 0)
	ld	bc, (#(_ws + 24) + 2)
	push	de
	ld	de, #0x03e8
	add	hl, de
	pop	de
	jr	nc, 01150$
	inc	bc
01150$:
	ld	((_ws + 24)), hl
	ld	((_ws + 24)+2), bc
;src/games/g1_sidescroll.c:475: e->active = 0;
	xor	a, a
	ld	(de), a
;src/games/g1_sidescroll.c:476: psg_play_sfx(SFX_POWERUP);
	ld	a, #0x05
	call	_psg_play_sfx
	jp	00259$
00252$:
;src/games/g1_sidescroll.c:477: } else if (g1.star_timer > 0) {
	ld	hl, (#(_ws + 13) + 0)
	ld	a, h
	or	a, l
	jr	z, 00249$
;src/games/g1_sidescroll.c:478: e->active = 0;
	xor	a, a
	ld	(de), a
;src/games/g1_sidescroll.c:479: g1.score += 200;
	ld	de, (#(_ws + 24) + 0)
	ld	hl, (#(_ws + 24) + 2)
	ld	a, e
	add	a, #0xc8
	ld	c, a
	ld	a, d
	adc	a, #0x00
	ld	b, a
	jr	nc, 01151$
	inc	hl
01151$:
	ld	((_ws + 24)), bc
	ld	((_ws + 24)+2), hl
;src/games/g1_sidescroll.c:480: psg_play_sfx(SFX_STOMP);
	ld	a, #0x03
	call	_psg_play_sfx
	jp	00259$
00249$:
;src/games/g1_sidescroll.c:481: } else if (g1.pvy > 0 && dy < -4) {
	ld	hl, (#(_ws + 6) + 0)
;src/games/g1_sidescroll.c:495: e->vx = (dx < 0) ? 72 : -72;
	ld	a, -4 (ix)
	rlca
	and	a, #0x01
	ld	-2 (ix), a
;src/games/g1_sidescroll.c:481: } else if (g1.pvy > 0 && dy < -4) {
	xor	a, a
	cp	a, l
	sbc	a, h
	jp	po, 01152$
	xor	a, #0x80
01152$:
	jp	p, 00245$
	ld	a, c
	sub	a, #0xfc
	ld	a, b
	rla
	ccf
	rra
	sbc	a, #0x7f
	jp	nc, 00245$
;src/games/g1_sidescroll.c:483: g1.pvy = -56; /* -3.5 px/f bounce */
	ld	hl, #0xffc8
	ld	((_ws + 6)), hl
;src/games/g1_sidescroll.c:484: psg_play_sfx(SFX_STOMP);
	ld	a, #0x03
	call	_psg_play_sfx
;src/games/g1_sidescroll.c:439: if (e->type == 0 && e->state > 0) {
	pop	bc
	pop	hl
	push	hl
	push	bc
	ld	a, (hl)
;src/games/g1_sidescroll.c:485: if (e->type == 0) {
	ld	-3 (ix), a
	or	a, a
	jr	nz, 00234$
;src/games/g1_sidescroll.c:486: e->state = 30;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), #0x1e
;src/games/g1_sidescroll.c:487: e->vx = 0;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/games/g1_sidescroll.c:488: g1.score += 100;
	ld	de, #(_ws + 24)
	ld	hl, #4
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
	ld	de, #0x0064
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -7 (ix)
	adc	a, #0x00
	ld	-3 (ix), a
	ld	a, -6 (ix)
	adc	a, #0x00
	ld	-2 (ix), a
	ld	de, #(_ws + 24)
	ld	hl, #8
	add	hl, sp
	ld	bc, #0x0004
	ldir
	jp	00259$
00234$:
;src/games/g1_sidescroll.c:489: } else if (e->type == 1) {
	ld	a, -3 (ix)
	dec	a
	jr	nz, 00231$
;src/games/g1_sidescroll.c:490: e->type = 2; /* Idle shell */
	pop	de
	pop	hl
	push	hl
	push	de
	ld	(hl), #0x02
;src/games/g1_sidescroll.c:491: e->vx = 0;
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/games/g1_sidescroll.c:492: e->state = 0;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), #0x00
	jp	00259$
00231$:
;src/games/g1_sidescroll.c:493: } else if (e->type == 2) {
	ld	a, -3 (ix)
	sub	a, #0x02
	jp	nz, 00259$
;src/games/g1_sidescroll.c:494: e->type = 3; /* Sliding shell 4.5 px/f */
	pop	de
	pop	hl
	push	hl
	push	de
	ld	(hl), #0x03
;src/games/g1_sidescroll.c:495: e->vx = (dx < 0) ? 72 : -72;
	ld	a, -7 (ix)
	ld	-4 (ix), a
	ld	a, -6 (ix)
	ld	-3 (ix), a
	ld	a, -2 (ix)
	or	a, a
	jr	z, 00299$
	ld	-2 (ix), #0x48
	jr	00300$
00299$:
	ld	-2 (ix), #0xb8
00300$:
	ld	a, -2 (ix)
	ld	-6 (ix), a
	rlca
	sbc	a, a
	ld	-5 (ix), a
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	a, -6 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -5 (ix)
	ld	(hl), a
;src/games/g1_sidescroll.c:496: g1.score += 500;
	ld	de, #(_ws + 24)
	ld	hl, #4
	add	hl, sp
	ex	de, hl
	ld	bc, #0x0004
	ldir
	ld	de, #0x01f4
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -7 (ix)
	adc	a, #0x00
	ld	-3 (ix), a
	ld	a, -6 (ix)
	adc	a, #0x00
	ld	-2 (ix), a
	ld	de, #(_ws + 24)
	ld	hl, #8
	add	hl, sp
	ld	bc, #0x0004
	ldir
	jr	00259$
00245$:
;src/games/g1_sidescroll.c:498: } else if (e->type == 2) {
	ld	a, -3 (ix)
	sub	a, #0x02
	jr	nz, 00242$
;src/games/g1_sidescroll.c:499: e->type = 3;
	pop	de
	pop	hl
	push	hl
	push	de
	ld	(hl), #0x03
;src/games/g1_sidescroll.c:500: e->vx = (dx < 0) ? 72 : -72;
	ld	e, -7 (ix)
	ld	d, -6 (ix)
	ld	a, -2 (ix)
	or	a, a
	ld	a, #0x48
	jr	nz, 00302$
	ld	a, #0xb8
00302$:
	ld	c, a
	rlca
	sbc	a, a
	ld	b, a
	ld	a, c
	ld	(de), a
	inc	de
	ld	a, b
	ld	(de), a
;src/games/g1_sidescroll.c:501: psg_play_sfx(SFX_STOMP);
	ld	a, #0x03
	call	_psg_play_sfx
	jr	00259$
00242$:
;src/games/g1_sidescroll.c:502: } else if (g1.invuln_timer == 0) {
	ld	hl, (#(_ws + 15) + 0)
	ld	a, h
	or	a, l
	jr	nz, 00259$
;src/games/g1_sidescroll.c:503: if (g1.form > G1_STATE_SMALL) {
	ld	a, (#(_ws + 8) + 0)
	or	a, a
	jr	z, 00237$
;src/games/g1_sidescroll.c:504: g1.form = G1_STATE_SMALL;
	ld	hl, #(_ws + 8)
	ld	(hl), #0x00
;src/games/g1_sidescroll.c:505: g1.invuln_timer = 90;
	ld	hl, #0x005a
	ld	((_ws + 15)), hl
	jr	00259$
00237$:
;src/games/g1_sidescroll.c:507: g1_init();
	call	_g1_init
;src/games/g1_sidescroll.c:508: return;
	jr	00267$
00259$:
;src/games/g1_sidescroll.c:434: for (i = 0; i < G1_MAX_ENEMIES; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x12
	jp	c, 00266$
;src/games/g1_sidescroll.c:514: if ((frame_cnt & 15) == 0) g1_update_hud();
	ld	a, (_frame_cnt)
	and	a, #0x0f
	jr	nz, 00267$
	call	_g1_update_hud
00267$:
;src/games/g1_sidescroll.c:515: }
	ld	sp, ix
	pop	ix
	ret
;src/games/g1_sidescroll.c:517: static void g1_draw(void) {
;	---------------------------------
; Function g1_draw
; ---------------------------------
_g1_draw:
	call	___sdcc_enter_ix
	ld	hl, #-11
	add	hl, sp
	ld	sp, hl
;src/games/g1_sidescroll.c:519: uint16_t cam_tx = g1.cam_x_px >> 3;
	ld	hl, (#(_ws + 22) + 0)
	ex	(sp), hl
	ld	b, #0x03
00778$:
	srl	-10 (ix)
	rr	-11 (ix)
	djnz	00778$
;src/games/g1_sidescroll.c:520: uint8_t sp_idx = 0;
	ld	-9 (ix), #0x00
;src/games/g1_sidescroll.c:525: dst = &ram_pnt[64]; /* row 2 */
;src/games/g1_sidescroll.c:526: if (g1.in_underground) {
	ld	a, (#_ws + 18)
	or	a, a
	jr	z, 00302$
;src/games/g1_sidescroll.c:527: for (col = 0; col < 32; col++) dst[col] = T_UG_BRICK;
	ld	c, #0x00
00165$:
	ld	l, c
	ld	h, #0x00
	ld	de, #(_ram_pnt + 64)
	add	hl, de
	ld	(hl), #0x46
	inc	c
	ld	a, c
	sub	a, #0x20
	jr	c, 00165$
;src/games/g1_sidescroll.c:528: dst += 32;
	ld	de, #(_ram_pnt + 64) + 32
;src/games/g1_sidescroll.c:529: for (row = 3; row < 21; row++) {
	ld	-1 (ix), #0x12
00171$:
;src/games/g1_sidescroll.c:530: dst[0] = T_UG_BRICK;
	ld	a, #0x46
	ld	(de), a
;src/games/g1_sidescroll.c:531: for (col = 1; col < 31; col++) dst[col] = T_SKY;
	ld	c, #0x01
00167$:
	ld	l, c
	ld	h, #0x00
	add	hl, de
	ld	(hl), #0x00
	inc	c
	ld	a, c
	sub	a, #0x1f
	jr	c, 00167$
;src/games/g1_sidescroll.c:532: dst[31] = T_UG_BRICK;
	ld	hl, #0x001f
	add	hl, de
	ld	(hl), #0x46
;src/games/g1_sidescroll.c:533: dst += 32;
	ld	hl, #0x0020
	add	hl, de
	ex	de, hl
	dec	-1 (ix)
	jr	nz, 00171$
;src/games/g1_sidescroll.c:529: for (row = 3; row < 21; row++) {
;src/games/g1_sidescroll.c:535: for (row = 21; row < 24; row++) {
	ld	b, #0x03
;src/games/g1_sidescroll.c:536: for (col = 0; col < 32; col++) dst[col] = T_UG_BRICK;
00293$:
	ld	c, #0x00
00172$:
	ld	l, c
	ld	h, #0x00
	add	hl, de
	ld	(hl), #0x46
	inc	c
	ld	a, c
	sub	a, #0x20
	jr	c, 00172$
;src/games/g1_sidescroll.c:537: dst += 32;
	ld	hl, #0x0020
	add	hl, de
	ex	de, hl
	djnz	00293$
;src/games/g1_sidescroll.c:535: for (row = 21; row < 24; row++) {
;src/games/g1_sidescroll.c:539: for (row = 12; row <= 14; row++) {
	ld	c, #0x0c
00179$:
;src/games/g1_sidescroll.c:540: uint8_t *cr = &ram_pnt[((uint16_t)row << 5) + 8];
	ld	l, c
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #0x0008
	add	hl, de
	ld	de, #_ram_pnt
	add	hl, de
	ex	de, hl
;src/games/g1_sidescroll.c:541: for (col = 0; col < 11; col++) cr[col] = T_COIN_BG;
	ld	b, #0x00
00177$:
	ld	l, b
	ld	h, #0x00
	add	hl, de
	ld	(hl), #0x48
	inc	b
	ld	a, b
	sub	a, #0x0b
	jr	c, 00177$
;src/games/g1_sidescroll.c:539: for (row = 12; row <= 14; row++) {
	inc	c
	ld	a, #0x0e
	sub	a, c
	jr	nc, 00179$
	jp	00331$
;src/games/g1_sidescroll.c:545: while (n--) *dst++ = T_SKY;
00302$:
	ld	bc, #(_ram_pnt + 64)
	ld	hl, #0x0240
00108$:
	ld	e, l
	ld	a, h
	dec	hl
	or	a, e
	jr	z, 00110$
	xor	a, a
	ld	(bc), a
	inc	bc
	jr	00108$
00110$:
;src/games/g1_sidescroll.c:547: for (col = 0; col < 32; col++) {
	ld	-1 (ix), #0x00
00181$:
;src/games/g1_sidescroll.c:548: uint8_t t = is_gap_col((uint16_t)(cam_tx + col)) ? T_SKY : T_GROUND;
	ld	a, -1 (ix)
	ld	-7 (ix), a
	ld	-6 (ix), #0x00
	ld	a, -11 (ix)
	ld	-5 (ix), a
	ld	a, -10 (ix)
	ld	-4 (ix), a
	ld	e, -7 (ix)
	ld	d, #0x00
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	call	_is_gap_col
	or	a, a
	ld	e, #0x00
	jr	nz, 00203$
	ld	e, #0x40
00203$:
;src/games/g1_sidescroll.c:549: ram_pnt[20U * 32U + col] = t;
	ld	c, -1 (ix)
	ld	b, #0x00
	ld	hl, #0x0280
	add	hl, bc
	ld	a, l
	add	a, #<(_ram_pnt)
	ld	l, a
	ld	a, h
	adc	a, #>(_ram_pnt)
	ld	h, a
	ld	(hl), e
;src/games/g1_sidescroll.c:550: ram_pnt[21U * 32U + col] = t;
	ld	hl, #0x02a0
	add	hl, bc
	ld	a, #<(_ram_pnt)
	add	a, l
	ld	l, a
	ld	a, #>(_ram_pnt)
	adc	a, h
	ld	h, a
	ld	(hl), e
;src/games/g1_sidescroll.c:551: ram_pnt[22U * 32U + col] = t;
	ld	hl, #0x02c0
	add	hl, bc
	push	de
	ld	de, #_ram_pnt
	add	hl, de
	pop	de
	ld	(hl), e
;src/games/g1_sidescroll.c:552: ram_pnt[23U * 32U + col] = t;
	ld	hl, #0x02e0 + _ram_pnt
	add	hl, bc
	ld	(hl), e
;src/games/g1_sidescroll.c:547: for (col = 0; col < 32; col++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x20
	jr	c, 00181$
;src/games/g1_sidescroll.c:555: for (i = 0; i < 6; i++) {
	ld	-1 (ix), #0x00
00186$:
;src/games/g1_sidescroll.c:556: int16_t px = (int16_t)PIPE_DATA[i][0] - (int16_t)cam_tx;
	ld	c, -1 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	ld	de, #_PIPE_DATA
	add	hl, de
	ld	a, (hl)
	pop	bc
	push	bc
	sub	a, c
	ld	-7 (ix), a
	sbc	a, a
	sub	a, b
	ld	-6 (ix), a
;src/games/g1_sidescroll.c:557: uint8_t top_r = (uint8_t)(20 - (PIPE_DATA[i][1] << 1));
	inc	hl
	ld	l, (hl)
	add	hl, hl
	ld	a, #0x14
	sub	a, l
	ld	-2 (ix), a
;src/games/g1_sidescroll.c:558: if (px >= -1 && px < 32) {
	ld	a, -7 (ix)
	sub	a, #0xff
	ld	a, -6 (ix)
	rla
	ccf
	rra
	sbc	a, #0x7f
	jp	c, 00187$
	ld	e, -7 (ix)
	ld	d, -6 (ix)
	ld	a, e
	sub	a, #0x20
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	jr	nc, 00187$
;src/games/g1_sidescroll.c:559: for (row = top_r; row < 20; row++) {
	ld	a, d
	rlca
	and	a, #0x01
	ld	-5 (ix), a
	inc	de
	ld	a, e
	sub	a, #0x20
	ld	a, d
	rla
	ccf
	rra
	sbc	a, #0x80
	ld	a, #0x00
	rla
	ld	-4 (ix), a
	ld	e, -2 (ix)
00184$:
	ld	a, e
	sub	a, #0x14
	jr	nc, 00187$
;src/games/g1_sidescroll.c:560: uint16_t r_off = (uint16_t)row << 5;
	ld	l, e
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/games/g1_sidescroll.c:561: if (px >= 0) ram_pnt[r_off + (uint8_t)px] = T_PIPE_L;
	bit	0, -5 (ix)
	jr	nz, 00113$
	ld	a, -7 (ix)
	ld	d, #0x00
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	add	a, l
	ld	l, a
	ld	a, d
	adc	a, h
	ld	h, a
	ld	a, #<(_ram_pnt)
	add	a, l
	ld	l, a
	ld	a, #>(_ram_pnt)
	adc	a, h
	ld	h, a
	ld	(hl), #0x44
00113$:
;src/games/g1_sidescroll.c:562: if (px + 1 < 32) ram_pnt[r_off + (uint8_t)(px + 1)] = T_PIPE_R;
	ld	a, -4 (ix)
	or	a, a
	jr	z, 00185$
	ld	a, -7 (ix)
	inc	a
	ld	d, #0x00
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	add	a, l
	ld	l, a
	ld	a, d
	adc	a, h
	ld	h, a
	ld	a, #<(_ram_pnt)
	add	a, l
	ld	l, a
	ld	a, #>(_ram_pnt)
	adc	a, h
	ld	h, a
	ld	(hl), #0x45
00185$:
;src/games/g1_sidescroll.c:559: for (row = top_r; row < 20; row++) {
	inc	e
	jr	00184$
00187$:
;src/games/g1_sidescroll.c:555: for (i = 0; i < 6; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x06
	jp	c, 00186$
;src/games/g1_sidescroll.c:567: for (i = 0; i < 26; i++) {
	ld	-1 (ix), #0x00
00188$:
;src/games/g1_sidescroll.c:568: G1BlockState *b = &g1.blocks[i];
	ld	a, -1 (ix)
	ld	e, a
	add	a, a
	add	a, e
	add	a, a
	add	a, #<((_ws + 302))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_ws + 302))
;src/games/g1_sidescroll.c:570: if (b->x_tile == 255 || b->kind == 2) continue;
	ld	-6 (ix), e
	ld	-5 (ix), a
	ld	l, e
	ld	h, a
	ld	d, (hl)
	ld	a, d
	inc	a
	jr	z, 00127$
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	inc	hl
	inc	hl
	ld	e, (hl)
	ld	a, e
	sub	a, #0x02
	jr	z, 00127$
;src/games/g1_sidescroll.c:571: bx = (int16_t)b->x_tile - (int16_t)cam_tx;
	ld	a, d
	sub	a, c
	ld	-4 (ix), a
	sbc	a, a
	sub	a, b
	ld	-3 (ix), a
;src/games/g1_sidescroll.c:572: if (bx >= 0 && bx < 32) {
	ld	l, -4 (ix)
	ld	d, -3 (ix)
	bit	7, d
	jr	nz, 00127$
	ld	a, l
	sub	a, #0x20
	jr	nc, 00127$
;src/games/g1_sidescroll.c:573: uint8_t bt = (b->kind == 6) ? T_EMPTY : ((b->kind <= 1) ? T_QBLOCK : T_BRICK);
	ld	a, e
	sub	a, #0x06
	jr	nz, 00204$
	ld	a, #0x43
	jr	00205$
00204$:
	ld	a, #0x01
	sub	a, e
	jr	c, 00206$
	ld	a, #0x42
	jr	00207$
00206$:
	ld	a, #0x41
00207$:
00205$:
	ld	-2 (ix), a
;src/games/g1_sidescroll.c:574: ram_pnt[((uint16_t)b->y_tile << 5) + (uint8_t)bx] = bt;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	inc	hl
	ld	l, (hl)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	e, -4 (ix)
	ld	d, #0x00
	add	hl, de
	ld	de, #_ram_pnt
	add	hl, de
	ld	a, -2 (ix)
	ld	(hl), a
00127$:
;src/games/g1_sidescroll.c:567: for (i = 0; i < 26; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x1a
	jp	c, 00188$
;src/games/g1_sidescroll.c:579: int16_t gx = (int16_t)G1_GOAL_X_TILES - (int16_t)cam_tx;
	ld	hl, #0x00c6
	cp	a, a
	sbc	hl, bc
	ex	de, hl
;src/games/g1_sidescroll.c:580: if (gx >= 0 && gx < 32) {
	ld	c, e
	ld	b, d
	bit	7, b
	jr	nz, 00331$
	ld	a, c
	sub	a, #0x20
	jr	nc, 00331$
;src/games/g1_sidescroll.c:581: for (row = 10; row < 20; row++) {
	ld	-1 (ix), #0x0a
00189$:
;src/games/g1_sidescroll.c:582: ram_pnt[((uint16_t)row << 5) + (uint8_t)gx] = T_POLE;
	ld	l, -1 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	c, e
	ld	b, #0x00
	add	hl, bc
	ld	bc, #_ram_pnt
	add	hl, bc
	ld	(hl), #0x47
;src/games/g1_sidescroll.c:581: for (row = 10; row < 20; row++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x14
	jr	c, 00189$
;src/games/g1_sidescroll.c:589: for (i = 0; i < G1_MAX_ENEMIES; i++) {
00331$:
	ld	-1 (ix), #0x00
00191$:
;src/games/g1_sidescroll.c:590: G1Entity *e = &g1.entities[i];
	ld	l, -1 (ix)
	ld	c, l
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	ld	h, #0x00
	ld	de, #(_ws + 32)
	add	hl, de
;src/games/g1_sidescroll.c:592: if (!e->active || e->type > 1) continue;
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	c, l
	ld	b, h
	ld	hl, #8
	add	hl, bc
	ld	a, (hl)
	ld	-2 (ix), a
	or	a, a
	jp	z, 00142$
	ld	a, -4 (ix)
	ld	-6 (ix), a
	ld	a, -3 (ix)
	ld	-5 (ix), a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	de, #0x0009
	add	hl, de
	ld	a, (hl)
	ld	-2 (ix), a
	ld	a, #0x01
	sub	a, -2 (ix)
	jp	c, 00142$
;src/games/g1_sidescroll.c:593: ex = FX_TO_INT(e->x) - (int16_t)g1.cam_x_px;
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-5 (ix), a
	ld	a, -6 (ix)
	ld	-11 (ix), a
	ld	a, -5 (ix)
	ld	-10 (ix), a
	ld	b, #0x04
00783$:
	sra	-10 (ix)
	rr	-11 (ix)
	djnz	00783$
	ld	hl, #(_ws + 22)
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-5 (ix), a
	ld	a, -11 (ix)
	sub	a, -6 (ix)
	ld	-8 (ix), a
	ld	a, -10 (ix)
	sbc	a, -5 (ix)
	ld	-7 (ix), a
;src/games/g1_sidescroll.c:594: if (ex >= 0 && ex < 232) {
	ld	c, -8 (ix)
	ld	b, -7 (ix)
	bit	7, b
	jp	nz, 00142$
	ld	a, c
	sub	a, #0xe8
	ld	a, b
	sbc	a, #0x00
	jp	nc, 00142$
;src/games/g1_sidescroll.c:595: uint8_t etx = (uint8_t)(ex >> 3);
	ld	a, -8 (ix)
	ld	-11 (ix), a
	ld	a, -7 (ix)
	ld	-10 (ix), a
	ld	b, #0x03
00784$:
	sra	-10 (ix)
	rr	-11 (ix)
	djnz	00784$
	ld	a, -11 (ix)
	ld	-6 (ix), a
;src/games/g1_sidescroll.c:596: uint8_t ety = (uint8_t)(FX_TO_INT(e->y) >> 3);
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	ld	b, #0x04
00785$:
	sra	-3 (ix)
	rr	-4 (ix)
	djnz	00785$
	ld	b, #0x03
00786$:
	sra	-3 (ix)
	rr	-4 (ix)
	djnz	00786$
	ld	a, -4 (ix)
;src/games/g1_sidescroll.c:597: uint8_t bank = (ety < 16) ? 1 : 2;
	ld	-5 (ix), a
	sub	a, #0x10
	jr	nc, 00208$
	ld	a, #0x01
	jr	00209$
00208$:
	ld	a, #0x02
00209$:
	ld	-4 (ix), a
;src/games/g1_sidescroll.c:598: const PreshiftedBgSprite *spr = (e->type == 0) ? &GOOMBA_BG_SPR : &KOOPA_BG_SPR;
	ld	a, -2 (ix)
	or	a, a
	jr	nz, 00210$
	ld	-3 (ix), #<(_GOOMBA_BG_SPR)
	ld	-2 (ix), #>(_GOOMBA_BG_SPR)
	jr	00211$
00210$:
	ld	-3 (ix), #<(_KOOPA_BG_SPR)
	ld	-2 (ix), #>(_KOOPA_BG_SPR)
00211$:
	ld	c, -3 (ix)
	ld	b, -2 (ix)
;src/games/g1_sidescroll.c:599: tile_pool_blit_preshifted(bank, etx, ety, (uint8_t)ex, spr);
	ld	a, -8 (ix)
	push	bc
	push	af
	inc	sp
	ld	a, -5 (ix)
	push	af
	inc	sp
	ld	l, -6 (ix)
	ld	a, -4 (ix)
	call	_tile_pool_blit_preshifted
00142$:
;src/games/g1_sidescroll.c:589: for (i = 0; i < G1_MAX_ENEMIES; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x12
	jp	c, 00191$
;src/games/g1_sidescroll.c:604: vdp_clear_sprites();
	call	_vdp_clear_sprites
;src/games/g1_sidescroll.c:605: sx = FX_TO_INT(g1.px) - (int16_t)g1.cam_x_px;
	ld	de, (#_ws + 0)
	ld	a, e
	ld	b, #0x04
00787$:
	sra	d
	rr	a
	djnz	00787$
	ld	hl, (#(_ws + 22) + 0)
	sub	a, l
	ld	-7 (ix), a
	ld	a, d
	sbc	a, h
	ld	-6 (ix), a
;src/games/g1_sidescroll.c:606: sy = FX_TO_INT(g1.py);
	ld	hl, (#_ws + 2)
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	b, #0x04
00788$:
	sra	-4 (ix)
	rr	-5 (ix)
	djnz	00788$
;src/games/g1_sidescroll.c:607: if (sx >= 0 && sx < 248 && (g1.invuln_timer == 0 || (frame_cnt & 2))) {
	ld	a, -7 (ix)
	ld	-2 (ix), a
	ld	a, -6 (ix)
	ld	-1 (ix), a
	bit	7, -1 (ix)
	jp	nz, 00345$
	ld	a, -2 (ix)
	sub	a, #0xf8
	ld	a, -1 (ix)
	sbc	a, #0x00
	jp	nc, 00345$
	ld	hl, (#_ws + 15)
	ld	a, h
	or	a, l
	jr	z, 00147$
	ld	a, (_frame_cnt)
	bit	1, a
	jp	z, 00345$
00147$:
;src/games/g1_sidescroll.c:608: uint8_t pcol = (g1.star_timer > 0) ? (uint8_t)((frame_cnt & 7) + 2)
	ld	hl, #_ws + 13
	ld	a, (hl)
	ld	-2 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-1 (ix), a
	or	a, -2 (ix)
	jr	z, 00212$
	ld	a, (_frame_cnt+0)
	ld	-1 (ix), a
	and	a, #0x07
	ld	-1 (ix), a
	inc	-1 (ix)
	inc	-1 (ix)
	ld	a, -1 (ix)
	jr	00213$
00212$:
	ld	a, (#_ws + 8)
	cp	a, #0x02
	ld	a, #0x0f
	jr	z, 00215$
	ld	a, #0x08
00215$:
00213$:
	ld	-3 (ix), a
;src/games/g1_sidescroll.c:610: vdp_set_sprite(sp_idx++, (uint8_t)sx, (uint8_t)sy, 0, pcol);
	ld	b, -5 (ix)
	ld	a, -7 (ix)
	ld	-2 (ix), a
	push	bc
	ld	h, -3 (ix)
	ld	l, #0x00
	push	hl
	push	bc
	inc	sp
	ld	l, -2 (ix)
	xor	a, a
	call	_vdp_set_sprite
	pop	bc
;src/games/g1_sidescroll.c:611: vdp_set_sprite(sp_idx++, (uint8_t)sx, (uint8_t)sy, 4, COL_LT_YELLOW);
	ld	-9 (ix), #0x02
	ld	hl, #0xb04
	push	hl
	push	bc
	inc	sp
	ld	l, -2 (ix)
	ld	a, #0x01
	call	_vdp_set_sprite
;src/games/g1_sidescroll.c:612: if (g1.form >= G1_STATE_SUPER && !g1.ducking) {
	ld	a, (#_ws + 8)
	sub	a, #0x01
	jr	c, 00345$
	ld	a, (#_ws + 12)
	ld	-1 (ix), a
	or	a, a
	jr	nz, 00345$
;src/games/g1_sidescroll.c:613: vdp_set_sprite(sp_idx++, (uint8_t)sx, (uint8_t)(sy - 16), 0, pcol);
	ld	a, -5 (ix)
	add	a, #0xf0
	ld	-1 (ix), a
	ld	-9 (ix), #0x03
	ld	a, -3 (ix)
	push	af
	inc	sp
	xor	a, a
	push	af
	inc	sp
	ld	a, -1 (ix)
	push	af
	inc	sp
	ld	l, -2 (ix)
	ld	a, #0x02
	call	_vdp_set_sprite
;src/games/g1_sidescroll.c:616: for (i = 0; i < G1_MAX_FIREBALLS && sp_idx < 30; i++) {
00345$:
	ld	a, -9 (ix)
	ld	-1 (ix), a
	ld	-2 (ix), #0x00
00194$:
	ld	a, -2 (ix)
	sub	a, #0x02
	jp	nc, 00157$
	ld	a, -1 (ix)
	sub	a, #0x1e
	jp	nc, 00157$
;src/games/g1_sidescroll.c:617: if (g1.fireballs[i].active) {
	ld	a, -2 (ix)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	add	a, #<((_ws + 248))
	ld	-6 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 248))
	ld	-5 (ix), a
	ld	c, -6 (ix)
	ld	b, -5 (ix)
	ld	hl, #8
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jr	z, 00195$
;src/games/g1_sidescroll.c:618: int16_t fx = FX_TO_INT(g1.fireballs[i].x) - (int16_t)g1.cam_x_px;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	ld	b, #0x04
00792$:
	sra	-3 (ix)
	rr	-4 (ix)
	djnz	00792$
	ld	hl, (#(_ws + 22) + 0)
	ld	a, -4 (ix)
	sub	a, l
	ld	e, a
	ld	a, -3 (ix)
	sbc	a, h
	ld	d, a
;src/games/g1_sidescroll.c:619: if (fx >= 0 && fx < 252) {
	ld	c, e
	ld	b, d
	bit	7, b
	jr	nz, 00195$
	ld	a, c
	sub	a, #0xfc
	ld	a, b
	sbc	a, #0x00
	jr	nc, 00195$
;src/games/g1_sidescroll.c:620: vdp_set_sprite(sp_idx++, (uint8_t)fx, (uint8_t)FX_TO_INT(g1.fireballs[i].y), 8, COL_LT_RED);
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	b, #0x04
00793$:
	sra	h
	rr	l
	djnz	00793$
	ld	b, l
	ld	a, -1 (ix)
	inc	-1 (ix)
	ld	h, #0x09
	push	hl
	inc	sp
	ld	h, #0x08
	ld	l, b
	push	hl
	ld	l, e
	call	_vdp_set_sprite
00195$:
;src/games/g1_sidescroll.c:616: for (i = 0; i < G1_MAX_FIREBALLS && sp_idx < 30; i++) {
	inc	-2 (ix)
	jp	00194$
00157$:
;src/games/g1_sidescroll.c:624: for (i = 0; i < G1_MAX_ENEMIES && sp_idx < 31; i++) {
	ld	c, -1 (ix)
	ld	e, #0x00
00198$:
	ld	a, e
	sub	a, #0x12
	jp	nc, 00200$
	ld	a, c
	sub	a, #0x1f
	jp	nc, 00200$
;src/games/g1_sidescroll.c:625: if (g1.entities[i].active && g1.entities[i].type >= 2) {
	push	de
	ld	a, e
	add	a, a
	add	a, e
	add	a, a
	add	a, a
	pop	de
	add	a, #<((_ws + 32))
	ld	-4 (ix), a
	ld	a, #0x00
	adc	a, #>((_ws + 32))
	ld	-3 (ix), a
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	push	bc
	ld	bc, #0x0008
	add	hl, bc
	pop	bc
	ld	b, (hl)
	ld	a, b
	or	a, a
	jr	z, 00199$
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	push	bc
	ld	bc, #0x0009
	add	hl, bc
	pop	bc
	ld	b, (hl)
	ld	a, b
	sub	a, #0x02
	jr	c, 00199$
;src/games/g1_sidescroll.c:626: int16_t ex = FX_TO_INT(g1.entities[i].x) - (int16_t)g1.cam_x_px;
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	a, (hl)
	inc	hl
	ld	d, (hl)
	ld	l, #0x04
00794$:
	sra	d
	rr	a
	dec	l
	jr	nz, 00794$
	ld	hl, (#(_ws + 22) + 0)
	sub	a, l
	ld	-2 (ix), a
	ld	a, d
	sbc	a, h
	ld	-1 (ix), a
;src/games/g1_sidescroll.c:627: if (ex >= 0 && ex < 248) {
	ld	d, -2 (ix)
	ld	l, -1 (ix)
	bit	7, l
	jr	nz, 00199$
	ld	a, d
	sub	a, #0xf8
	ld	a, l
	sbc	a, #0x00
	jr	nc, 00199$
;src/games/g1_sidescroll.c:629: (g1.entities[i].type == 6) ? COL_LT_YELLOW : COL_MED_GREEN);
	ld	a, b
	sub	a, #0x06
	jr	nz, 00216$
	ld	d, #0x0b
	jr	00217$
00216$:
	ld	d, #0x02
00217$:
;src/games/g1_sidescroll.c:628: vdp_set_sprite(sp_idx++, (uint8_t)ex, (uint8_t)FX_TO_INT(g1.entities[i].y), 12,
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	inc	hl
	ld	l, (hl)
	ld	b, #0x04
00797$:
	sra	l
	rr	a
	djnz	00797$
	ld	b, a
	ld	l, -2 (ix)
	ld	a, c
	inc	c
	push	bc
	push	de
	push	de
	inc	sp
	ld	h, #0x0c
	push	hl
	inc	sp
	push	bc
	inc	sp
	call	_vdp_set_sprite
	pop	de
	pop	bc
00199$:
;src/games/g1_sidescroll.c:624: for (i = 0; i < G1_MAX_ENEMIES && sp_idx < 31; i++) {
	inc	e
	jp	00198$
00200$:
;src/games/g1_sidescroll.c:633: }
	ld	sp, ix
	pop	ix
	ret
	.area _CODE
_g1_module:
	.dw _g1_init
	.dw _g1_update
	.dw _g1_draw
	.area _INITIALIZER
	.area _CABS (ABS)
