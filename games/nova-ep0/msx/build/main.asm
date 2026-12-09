;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module main
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _main
	.globl _psg_toggle_bgm
	.globl _psg_set_bgm
	.globl _psg_play_sfx
	.globl _psg_update
	.globl _psg_init
	.globl _input_read_key_row
	.globl _input_read_trig
	.globl _input_read_stick
	.globl _vdp_hide_sprites_from
	.globl _vdp_set_sprite_attr
	.globl _vdp_set_sprite_pattern
	.globl _vdp_draw_box
	.globl _vdp_print
	.globl _vdp_put_char
	.globl _vdp_set_tile_colors_all_banks
	.globl _vdp_set_tile_all_banks
	.globl _vdp_write
	.globl _vdp_wait_vblank
	.globl _vdp_init_screen2
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_g_state:
	.ds 155
_g_reach:
	.ds 45
_g_atk:
	.ds 45
_g_swap:
	.ds 45
_g_menu_cmds:
	.ds 7
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_g_stage_idx:
	.ds 1
_g_cur_x:
	.ds 1
_g_cur_y:
	.ds 1
_g_sel_idx:
	.ds 1
_g_mode_swap:
	.ds 1
_g_tick:
	.ds 2
_g_msg1:
	.ds 2
_g_msg2:
	.ds 2
_g_msg3:
	.ds 2
_g_tw_prev1:
	.ds 2
_g_tw_prev2:
	.ds 2
_g_tw_prev3:
	.ds 2
_g_tw_line:
	.ds 1
_g_tw_pos:
	.ds 1
_g_enemy_phase:
	.ds 1
_g_enemy_idx:
	.ds 1
_g_enemy_timer:
	.ds 1
_g_combat_pause:
	.ds 1
_g_banner_timer:
	.ds 1
_g_banner_bgm:
	.ds 1
_g_banner_drawn:
	.ds 1
_g_banner_title:
	.ds 2
_g_on_title:
	.ds 1
_g_title_stage:
	.ds 1
_g_title_row:
	.ds 1
_g_hard_mode:
	.ds 1
_g_menu_open:
	.ds 1
_g_menu_idx:
	.ds 1
_g_menu_count:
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
;src/main.c:229: static void register_bg_3x3(uint8_t base_tile, const uint8_t *pat72, uint8_t fg_bg) {
;	---------------------------------
; Function register_bg_3x3
; ---------------------------------
_register_bg_3x3:
	call	___sdcc_enter_ix
	ld	hl, #-16
	add	hl, sp
	ld	sp, hl
	ld	-2 (ix), a
	ld	-4 (ix), e
	ld	-3 (ix), d
;src/main.c:231: for (i = 0; i < 9; i++) {
	ld	c, #0x00
;src/main.c:234: for (r = 0; r < 8; r++) pat[r] = pat72[i * 8 + r];
00138$:
	ld	hl, #2
	add	hl, sp
	ex	de, hl
	ld	b, #0x00
00117$:
	ld	a, e
	add	a, b
	ld	-16 (ix), a
	ld	a, d
	adc	a, #0x00
	ld	-15 (ix), a
	ld	l, c
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	-6 (ix), b
	ld	-5 (ix), #0x00
	ld	a, l
	add	a, -6 (ix)
	ld	l, a
	jr	nc, 00219$
	inc	h
00219$:
	ld	a, l
	add	a, -4 (ix)
	ld	l, a
	ld	a, h
	adc	a, -3 (ix)
	ld	h, a
	ld	a, (hl)
	pop	hl
	push	hl
	ld	(hl), a
	inc	b
	ld	a, b
	sub	a, #0x08
	jr	c, 00117$
;src/main.c:235: if (i < 3) pat[0] = 0xFF;
	ld	a, c
	sub	a, #0x03
	jr	nc, 00103$
	ld	a, #0xff
	ld	(de), a
00103$:
;src/main.c:236: if (i >= 6) pat[7] = 0xFF;
	ld	a, c
	sub	a, #0x06
	jr	c, 00105$
	ld	-7 (ix), #0xff
00105$:
;src/main.c:237: if (i == 0 || i == 3 || i == 6) {
	ld	a, c
	or	a, a
	jr	z, 00144$
	ld	a, c
	cp	a, #0x03
	jr	z, 00144$
	sub	a, #0x06
	jr	nz, 00108$
;src/main.c:238: for (r = 0; r < 8; r++) pat[r] |= 0x80;
00144$:
	ld	-1 (ix), #0x00
00119$:
	ld	a, e
	add	a, -1 (ix)
	ld	-6 (ix), a
	ld	a, d
	adc	a, #0x00
	ld	-5 (ix), a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, (hl)
	set	7, a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), a
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x08
	jr	c, 00119$
00108$:
;src/main.c:240: if (i == 2 || i == 5 || i == 8) {
	ld	a, c
	cp	a, #0x02
	jr	z, 00147$
	cp	a, #0x05
	jr	z, 00147$
	sub	a, #0x08
	jr	nz, 00113$
;src/main.c:241: for (r = 0; r < 8; r++) pat[r] |= 0x01;
00147$:
	ld	b, #0x00
00121$:
	ld	l, b
	ld	h, #0x00
	add	hl, de
	set	0, (hl)
	inc	b
	ld	a, b
	sub	a, #0x08
	jr	c, 00121$
00113$:
;src/main.c:243: vdp_set_tile_all_banks(base_tile + i, pat, fg_bg);
	ld	a, -2 (ix)
	add	a, c
	push	bc
	ld	h, 4 (ix)
	push	hl
	inc	sp
	call	_vdp_set_tile_all_banks
	pop	bc
;src/main.c:231: for (i = 0; i < 9; i++) {
	inc	c
	ld	a, c
	sub	a, #0x09
	jp	c, 00138$
;src/main.c:245: }
	ld	sp, ix
	pop	ix
	pop	hl
	inc	sp
	jp	(hl)
_SPR_NORA_F0_A:
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x1e	; 30
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3b	; 59
	.db #0x33	; 51	'3'
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0x78	; 120	'x'
	.db #0x38	; 56	'8'
	.db #0x18	; 24
	.db #0x38	; 56	'8'
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xe8	; 232
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0x70	; 112	'p'
	.db #0x38	; 56	'8'
	.db #0x00	; 0
	.db #0x00	; 0
_SPR_NORA_F0_B:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1c	; 28
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x44	; 68	'D'
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x1c	; 28
	.db #0x00	; 0
_SPR_NORA_F1_A:
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3c	; 60
	.db #0x38	; 56	'8'
	.db #0x30	; 48	'0'
	.db #0x38	; 56	'8'
	.db #0x1f	; 31
	.db #0x3f	; 63
	.db #0x33	; 51	'3'
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0x70	; 112	'p'
	.db #0x30	; 48	'0'
	.db #0x70	; 112	'p'
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0x60	; 96
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_SPR_NORA_F1_B:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x0c	; 12
	.db #0x08	; 8
	.db #0x88	; 136
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x0c	; 12
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x64	; 100	'd'
	.db #0x00	; 0
	.db #0x00	; 0
_SPR_NORA_F2_A:
	.db #0x03	; 3
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3e	; 62
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x0f	; 15
	.db #0x1f	; 31
	.db #0x3b	; 59
	.db #0x33	; 51	'3'
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xf0	; 240
	.db #0x78	; 120	'x'
	.db #0x38	; 56	'8'
	.db #0x18	; 24
	.db #0x38	; 56	'8'
	.db #0xf0	; 240
	.db #0xf8	; 248
	.db #0xe8	; 232
	.db #0xf0	; 240
	.db #0xe0	; 224
	.db #0x70	; 112	'p'
	.db #0x38	; 56	'8'
	.db #0x00	; 0
	.db #0x00	; 0
_SPR_NORA_F2_B:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x44	; 68	'D'
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x38	; 56	'8'
	.db #0x00	; 0
_SPR_GUARDIAN_A:
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x13	; 19
	.db #0x14	; 20
	.db #0x13	; 19
	.db #0x38	; 56	'8'
	.db #0x44	; 68	'D'
	.db #0x44	; 68	'D'
	.db #0x46	; 70	'F'
	.db #0x3f	; 63
	.db #0x10	; 16
	.db #0x10	; 16
	.db #0x10	; 16
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x4e	; 78	'N'
	.db #0x26	; 38
	.db #0xa4	; 164
	.db #0x24	; 36
	.db #0x74	; 116	't'
	.db #0x8c	; 140
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0xe4	; 228
	.db #0x44	; 68	'D'
	.db #0x44	; 68	'D'
	.db #0x44	; 68	'D'
	.db #0xe4	; 228
	.db #0x00	; 0
_SPR_GUARDIAN_B:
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
_SPR_CURSOR:
	.db #0xf0	; 240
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
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0xf0	; 240
	.db #0x0f	; 15
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x01	; 1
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
	.db #0x0f	; 15
_BG_WOLF:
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
	.db #0x50	; 80	'P'
	.db #0x78	; 120	'x'
	.db #0xfe	; 254
	.db #0xee	; 238
	.db #0xff	; 255
	.db #0x7c	; 124
	.db #0x78	; 120	'x'
	.db #0x78	; 120	'x'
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
_BG_WOLF_COL:
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
_BG_FENRIR:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xe0	; 224
	.db #0xff	; 255
	.db #0x9f	; 159
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xf0	; 240
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x0f	; 15
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0xef	; 239
	.db #0xff	; 255
	.db #0xf8	; 248
	.db #0xf8	; 248
	.db #0xfe	; 254
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xfc	; 252
	.db #0xf0	; 240
	.db #0x20	; 32
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x20	; 32
	.db #0xe0	; 224
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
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
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_BG_FENRIR_COL:
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
	.db #0x71	; 113	'q'
_BG_GRIFFON:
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
	.db #0x78	; 120	'x'
	.db #0xfe	; 254
	.db #0xef	; 239
	.db #0xff	; 255
	.db #0x7e	; 126
	.db #0x7c	; 124
	.db #0x78	; 120	'x'
	.db #0x38	; 56	'8'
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
_BG_GRIFFON_COL:
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
_BG_PEGASUS:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xd8	; 216
	.db #0xfc	; 252
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xf3	; 243
	.db #0xfb	; 251
	.db #0xff	; 255
	.db #0x7e	; 126
	.db #0xfc	; 252
	.db #0xf8	; 248
	.db #0x7c	; 124
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xd0	; 208
	.db #0x90	; 144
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
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_BG_PEGASUS_COL:
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
	.db #0x51	; 81	'Q'
_BG_BASILISK:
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
	.db #0x7f	; 127
	.db #0xef	; 239
	.db #0xfc	; 252
	.db #0x7f	; 127
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x00	; 0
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
_BG_BASILISK_COL:
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
_BG_HYDRA:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x9c	; 156
	.db #0xfe	; 254
	.db #0xe7	; 231
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xa0	; 160
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0xf3	; 243
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xe0	; 224
	.db #0xe3	; 227
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xbe	; 190
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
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
	.db #0x00	; 0
	.db #0x00	; 0
_BG_HYDRA_COL:
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
	.db #0xd1	; 209
_BG_IMP:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x42	; 66	'B'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0xff	; 255
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x3c	; 60
	.db #0xc0	; 192
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x81	; 129
	.db #0x00	; 0
	.db #0xc3	; 195
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x40	; 64
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_BG_GHOST:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0x81	; 129
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0x60	; 96
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x42	; 66	'B'
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x60	; 96
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0xc0	; 192
	.db #0x40	; 64
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x99	; 153
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x40	; 64
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_BG_GARGOYLE:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x81	; 129
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x81	; 129
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x90	; 144
	.db #0x70	; 112	'p'
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x04	; 4
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x3c	; 60
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0xbd	; 189
	.db #0x81	; 129
	.db #0xbd	; 189
	.db #0x42	; 66	'B'
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0xe0	; 224
	.db #0x10	; 16
	.db #0x10	; 16
	.db #0x90	; 144
	.db #0xe0	; 224
	.db #0x40	; 64
	.db #0x80	; 128
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x81	; 129
	.db #0x42	; 66	'B'
	.db #0x81	; 129
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x40	; 64
	.db #0x20	; 32
	.db #0xe0	; 224
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_BG_NORA:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x7e	; 126
	.db #0xff	; 255
	.db #0xe7	; 231
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0xc3	; 195
	.db #0x81	; 129
	.db #0xc3	; 195
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xbe	; 190
	.db #0x3f	; 63
	.db #0x3e	; 62
	.db #0x80	; 128
	.db #0x80	; 128
	.db #0x80	; 128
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
	.db #0x77	; 119	'w'
	.db #0xe3	; 227
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x80	; 128
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_BG_GUARDIAN:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x78	; 120	'x'
	.db #0x84	; 132
	.db #0x32	; 50	'2'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xe0	; 224
	.db #0x60	; 96
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x4a	; 74	'J'
	.db #0x32	; 50	'2'
	.db #0x87	; 135
	.db #0x48	; 72	'H'
	.db #0x40	; 64
	.db #0x60	; 96
	.db #0xfe	; 254
	.db #0x04	; 4
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_BG_GUARDIAN_COL:
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
	.db #0x81	; 129
_TITLE_TILE_IDS:
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x0b	; 11
	.db #0x0c	; 12
	.db #0x0d	; 13
	.db #0x0e	; 14
	.db #0x0f	; 15
	.db #0x10	; 16
	.db #0x11	; 17
	.db #0x12	; 18
	.db #0x13	; 19
	.db #0x14	; 20
	.db #0x15	; 21
	.db #0x16	; 22
	.db #0x17	; 23
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x25	; 37
	.db #0x26	; 38
	.db #0x27	; 39
	.db #0x28	; 40
	.db #0x29	; 41
	.db #0x2a	; 42
	.db #0x2b	; 43
	.db #0x2c	; 44
	.db #0x2d	; 45
	.db #0x2e	; 46
	.db #0x2f	; 47
	.db #0x30	; 48	'0'
	.db #0x31	; 49	'1'
	.db #0x32	; 50	'2'
	.db #0x33	; 51	'3'
	.db #0x34	; 52	'4'
	.db #0x35	; 53	'5'
	.db #0x36	; 54	'6'
	.db #0x37	; 55	'7'
	.db #0x38	; 56	'8'
	.db #0x39	; 57	'9'
	.db #0x3a	; 58
	.db #0x3b	; 59
	.db #0x3c	; 60
	.db #0x3d	; 61
	.db #0x3e	; 62
	.db #0x3f	; 63
	.db #0x40	; 64
	.db #0x41	; 65	'A'
	.db #0x42	; 66	'B'
	.db #0x43	; 67	'C'
	.db #0x44	; 68	'D'
	.db #0x45	; 69	'E'
	.db #0x46	; 70	'F'
	.db #0x47	; 71	'G'
	.db #0x48	; 72	'H'
	.db #0x49	; 73	'I'
	.db #0x4a	; 74	'J'
	.db #0x4b	; 75	'K'
	.db #0x4c	; 76	'L'
	.db #0x4d	; 77	'M'
	.db #0x4e	; 78	'N'
	.db #0x4f	; 79	'O'
	.db #0x50	; 80	'P'
	.db #0x51	; 81	'Q'
	.db #0x52	; 82	'R'
	.db #0x53	; 83	'S'
	.db #0x54	; 84	'T'
	.db #0x55	; 85	'U'
	.db #0x56	; 86	'V'
	.db #0x57	; 87	'W'
	.db #0x58	; 88	'X'
	.db #0x59	; 89	'Y'
	.db #0x5a	; 90	'Z'
	.db #0x5b	; 91
	.db #0x5c	; 92
	.db #0x5d	; 93
	.db #0x5e	; 94
	.db #0x5f	; 95
	.db #0x60	; 96
	.db #0x61	; 97	'a'
	.db #0x62	; 98	'b'
	.db #0x63	; 99	'c'
	.db #0x64	; 100	'd'
	.db #0x65	; 101	'e'
	.db #0x66	; 102	'f'
_TITLE_PATS:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x38	; 56	'8'
	.db #0x6c	; 108	'l'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x7c	; 124
	.db #0x36	; 54	'6'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3b	; 59
	.db #0x1b	; 27
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x9f	; 159
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xcc	; 204
	.db #0x4e	; 78	'N'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x67	; 103	'g'
	.db #0x64	; 100	'd'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xf3	; 243
	.db #0xd1	; 209
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xb9	; 185
	.db #0xb0	; 176
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xf8	; 248
	.db #0xcc	; 204
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xfe	; 254
	.db #0x62	; 98	'b'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3f	; 63
	.db #0x61	; 97	'a'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x7c	; 124
	.db #0xc6	; 198
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x7f	; 127
	.db #0x31	; 49	'1'
	.db #0x6c	; 108	'l'
	.db #0xfe	; 254
	.db #0xc6	; 198
	.db #0xc6	; 198
	.db #0xee	; 238
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x33	; 51	'3'
	.db #0x33	; 51	'3'
	.db #0x33	; 51	'3'
	.db #0x36	; 54	'6'
	.db #0x7c	; 124
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1b	; 27
	.db #0x1b	; 27
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x1f	; 31
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x0d	; 13
	.db #0x0c	; 12
	.db #0x4c	; 76	'L'
	.db #0xcc	; 204
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x60	; 96
	.db #0xe0	; 224
	.db #0xe0	; 224
	.db #0x60	; 96
	.db #0x61	; 97	'a'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc1	; 193
	.db #0xc1	; 193
	.db #0xc1	; 193
	.db #0xc1	; 193
	.db #0xe0	; 224
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xb0	; 176
	.db #0xb0	; 176
	.db #0xb0	; 176
	.db #0xb0	; 176
	.db #0xe1	; 225
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xcc	; 204
	.db #0xf8	; 248
	.db #0xd8	; 216
	.db #0xcc	; 204
	.db #0xcc	; 204
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x78	; 120	'x'
	.db #0x78	; 120	'x'
	.db #0x60	; 96
	.db #0x62	; 98	'b'
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x38	; 56	'8'
	.db #0x0e	; 14
	.db #0x03	; 3
	.db #0x43	; 67	'C'
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc6	; 198
	.db #0xc6	; 198
	.db #0xc6	; 198
	.db #0xc6	; 198
	.db #0x7c	; 124
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x3c	; 60
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
	.db #0x78	; 120	'x'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xcf	; 207
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xf0	; 240
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xf0	; 240
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x3f	; 63
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0xcf	; 207
	.db #0xcf	; 207
	.db #0xcf	; 207
	.db #0xc3	; 195
	.db #0xc3	; 195
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x3f	; 63
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x03	; 3
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xf3	; 243
	.db #0xf3	; 243
	.db #0xf3	; 243
	.db #0xf3	; 243
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xf0	; 240
	.db #0x0f	; 15
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0xf0	; 240
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0x3f	; 63
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0xc0	; 192
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0x3f	; 63
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x3f	; 63
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x3f	; 63
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0x3f	; 63
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc0	; 192
	.db #0xc0	; 192
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xf0	; 240
	.db #0xfc	; 252
	.db #0xfc	; 252
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x1b	; 27
	.db #0x1b	; 27
	.db #0x3f	; 63
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x8f	; 143
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x87	; 135
	.db #0xcc	; 204
	.db #0xcc	; 204
	.db #0x8c	; 140
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc1	; 193
	.db #0x63	; 99	'c'
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xc3	; 195
	.db #0x61	; 97	'a'
	.db #0x61	; 97	'a'
	.db #0xf1	; 241
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xe1	; 225
	.db #0xb0	; 176
	.db #0x98	; 152
	.db #0x98	; 152
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xf0	; 240
	.db #0x61	; 97	'a'
	.db #0x61	; 97	'a'
	.db #0x63	; 99	'c'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xe0	; 224
	.db #0xb0	; 176
	.db #0xb0	; 176
	.db #0xf8	; 248
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xe3	; 227
	.db #0x31	; 49	'1'
	.db #0x31	; 49	'1'
	.db #0xe1	; 225
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xb9	; 185
	.db #0xb0	; 176
	.db #0xb0	; 176
	.db #0xb0	; 176
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xf3	; 243
	.db #0x63	; 99	'c'
	.db #0x63	; 99	'c'
	.db #0x63	; 99	'c'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x99	; 153
	.db #0xd8	; 216
	.db #0x78	; 120	'x'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xfc	; 252
	.db #0x84	; 132
	.db #0xe0	; 224
	.db #0x38	; 56	'8'
	.db #0x31	; 49	'1'
	.db #0x31	; 49	'1'
	.db #0x3b	; 59
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x8d	; 141
	.db #0x8c	; 140
	.db #0x9c	; 156
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x8c	; 140
	.db #0xcc	; 204
	.db #0xc7	; 199
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x66	; 102	'f'
	.db #0xc7	; 199
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x31	; 49	'1'
	.db #0x31	; 49	'1'
	.db #0x73	; 115	's'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x98	; 152
	.db #0xb0	; 176
	.db #0xe1	; 225
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x63	; 99	'c'
	.db #0x63	; 99	'c'
	.db #0xf3	; 243
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0xb8	; 184
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x61	; 97	'a'
	.db #0x31	; 49	'1'
	.db #0x30	; 48	'0'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xb0	; 176
	.db #0xb0	; 176
	.db #0xe1	; 225
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x38	; 56	'8'
	.db #0x19	; 25
	.db #0x19	; 25
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0xf8	; 248
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_TITLE_COLS:
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
	.db #0x21	; 33
_TITLE_MAP:
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x20	; 32
	.db #0x0b	; 11
	.db #0x0c	; 12
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x0d	; 13
	.db #0x0e	; 14
	.db #0x0f	; 15
	.db #0x10	; 16
	.db #0x11	; 17
	.db #0x12	; 18
	.db #0x13	; 19
	.db #0x14	; 20
	.db #0x15	; 21
	.db #0x16	; 22
	.db #0x17	; 23
	.db #0x20	; 32
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x25	; 37
	.db #0x23	; 35
	.db #0x26	; 38
	.db #0x27	; 39
	.db #0x20	; 32
	.db #0x1e	; 30
	.db #0x28	; 40
	.db #0x29	; 41
	.db #0x23	; 35
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x2a	; 42
	.db #0x2b	; 43
	.db #0x2c	; 44
	.db #0x2d	; 45
	.db #0x20	; 32
	.db #0x2a	; 42
	.db #0x2e	; 46
	.db #0x20	; 32
	.db #0x2f	; 47
	.db #0x30	; 48	'0'
	.db #0x20	; 32
	.db #0x31	; 49	'1'
	.db #0x32	; 50	'2'
	.db #0x33	; 51	'3'
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x34	; 52	'4'
	.db #0x35	; 53	'5'
	.db #0x36	; 54	'6'
	.db #0x37	; 55	'7'
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x2a	; 42
	.db #0x30	; 48	'0'
	.db #0x38	; 56	'8'
	.db #0x2d	; 45
	.db #0x20	; 32
	.db #0x2a	; 42
	.db #0x2e	; 46
	.db #0x20	; 32
	.db #0x2f	; 47
	.db #0x30	; 48	'0'
	.db #0x20	; 32
	.db #0x39	; 57	'9'
	.db #0x3a	; 58
	.db #0x3b	; 59
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x2f	; 47
	.db #0x3c	; 60
	.db #0x3d	; 61
	.db #0x2e	; 46
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x3e	; 62
	.db #0x3f	; 63
	.db #0x40	; 64
	.db #0x41	; 65	'A'
	.db #0x20	; 32
	.db #0x42	; 66	'B'
	.db #0x43	; 67	'C'
	.db #0x44	; 68	'D'
	.db #0x45	; 69	'E'
	.db #0x46	; 70	'F'
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x47	; 71	'G'
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x48	; 72	'H'
	.db #0x49	; 73	'I'
	.db #0x4a	; 74	'J'
	.db #0x4b	; 75	'K'
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x4c	; 76	'L'
	.db #0x4d	; 77	'M'
	.db #0x4e	; 78	'N'
	.db #0x4f	; 79	'O'
	.db #0x50	; 80	'P'
	.db #0x51	; 81	'Q'
	.db #0x52	; 82	'R'
	.db #0x53	; 83	'S'
	.db #0x54	; 84	'T'
	.db #0x55	; 85	'U'
	.db #0x56	; 86	'V'
	.db #0x57	; 87	'W'
	.db #0x58	; 88	'X'
	.db #0x59	; 89	'Y'
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x5a	; 90	'Z'
	.db #0x5b	; 91
	.db #0x5c	; 92
	.db #0x5d	; 93
	.db #0x5e	; 94
	.db #0x5f	; 95
	.db #0x60	; 96
	.db #0x61	; 97	'a'
	.db #0x62	; 98	'b'
	.db #0x63	; 99	'c'
	.db #0x64	; 100	'd'
	.db #0x60	; 96
	.db #0x65	; 101	'e'
	.db #0x66	; 102	'f'
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
	.db #0x20	; 32
_PAT_BOX:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x7f	; 127
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x00	; 0
	.db #0xfe	; 254
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x7f	; 127
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
	.db #0x40	; 64
_PAT_FLOOR:
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x7e	; 126
	.db #0x7e	; 126
	.db #0x7e	; 126
	.db #0x7e	; 126
	.db #0x7e	; 126
	.db #0x00	; 0
_PAT_HL_SUBTLE:
	.db #0x22	; 34
	.db #0x00	; 0
	.db #0x88	; 136
	.db #0x00	; 0
	.db #0x22	; 34
	.db #0x00	; 0
	.db #0x88	; 136
	.db #0x00	; 0
_PAT_WALL:
	.db #0xff	; 255
	.db #0x81	; 129
	.db #0xbd	; 189
	.db #0xbd	; 189
	.db #0xbd	; 189
	.db #0xbd	; 189
	.db #0x81	; 129
	.db #0xff	; 255
_PAT_PIT:
	.db #0xff	; 255
	.db #0x81	; 129
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x81	; 129
	.db #0xff	; 255
_PAT_ORB:
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x7e	; 126
	.db #0x6e	; 110	'n'
	.db #0x7e	; 126
	.db #0x7e	; 126
	.db #0x3c	; 60
	.db #0x00	; 0
_PAT_BRICK:
	.db #0xfe	; 254
	.db #0xfe	; 254
	.db #0xfe	; 254
	.db #0x00	; 0
	.db #0xef	; 239
	.db #0xef	; 239
	.db #0xef	; 239
	.db #0x00	; 0
_PAT_PILLAR:
	.db #0xff	; 255
	.db #0x5a	; 90	'Z'
	.db #0x5a	; 90	'Z'
	.db #0x5a	; 90	'Z'
	.db #0x5a	; 90	'Z'
	.db #0x5a	; 90	'Z'
	.db #0x5a	; 90	'Z'
	.db #0xff	; 255
_PAT_TORCH0:
	.db #0x18	; 24
	.db #0x3c	; 60
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
_PAT_TORCH1:
	.db #0x08	; 8
	.db #0x3c	; 60
	.db #0x7e	; 126
	.db #0x3c	; 60
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
_PAT_VINE:
	.db #0x60	; 96
	.db #0x72	; 114	'r'
	.db #0x36	; 54	'6'
	.db #0x1c	; 28
	.db #0x08	; 8
	.db #0x14	; 20
	.db #0x00	; 0
	.db #0x00	; 0
_PAT_DOOR:
	.db #0xff	; 255
	.db #0x81	; 129
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_PAT_ACTED:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x20	; 32
	.db #0x38	; 56	'8'
	.db #0x20	; 32
	.db #0x3c	; 60
	.db #0x00	; 0
_PAT_EVOLVED:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x2a	; 42
	.db #0x3e	; 62
	.db #0x3e	; 62
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_STAGES:
	.db #0x00	; 0
	.db #0x04	; 4
	.dw __str_0
	.dw __str_1
	.dw __str_2
	.dw __str_3
	.dw __str_2
	.dw __str_1
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x04	; 4
	.dw __str_0
	.dw __str_4
	.dw __str_5
	.dw __str_1
	.dw __str_5
	.dw __str_4
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x04	; 4
	.dw __str_0
	.dw __str_6
	.dw __str_7
	.dw __str_3
	.dw __str_7
	.dw __str_6
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x06	; 6
	.dw __str_0
	.dw __str_8
	.dw __str_9
	.dw __str_10
	.dw __str_11
	.dw __str_12
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x03	; 3
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x04	; 4
	.dw __str_0
	.dw __str_13
	.dw __str_14
	.dw __str_3
	.dw __str_14
	.dw __str_13
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x05	; 5
	.dw __str_0
	.dw __str_15
	.dw __str_16
	.dw __str_3
	.dw __str_16
	.dw __str_15
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x06	; 6
	.dw __str_0
	.dw __str_17
	.dw __str_18
	.dw __str_10
	.dw __str_18
	.dw __str_17
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x05	; 5
	.dw __str_0
	.dw __str_19
	.dw __str_20
	.dw __str_10
	.dw __str_21
	.dw __str_22
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x05	; 5
	.dw __str_0
	.dw __str_23
	.dw __str_24
	.dw __str_3
	.dw __str_24
	.dw __str_23
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x05	; 5
	.dw __str_0
	.dw __str_25
	.dw __str_26
	.dw __str_27
	.dw __str_26
	.dw __str_28
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x01	; 1
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x07	; 7
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x06	; 6
	.dw __str_0
	.dw __str_1
	.dw __str_29
	.dw __str_3
	.dw __str_29
	.dw __str_1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x03	; 3
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x03	; 3
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x00	; 0
	.db #0x06	; 6
	.dw __str_0
	.dw __str_30
	.dw __str_27
	.dw __str_31
	.dw __str_27
	.dw __str_32
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x0b	; 11
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x02	; 2
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
	.db 0x00
__str_0:
	.ascii "DEFEAT BOSS"
	.db 0x00
__str_1:
	.ascii "....#...."
	.db 0x00
__str_2:
	.ascii "..O..O..."
	.db 0x00
__str_3:
	.ascii "........."
	.db 0x00
__str_4:
	.ascii ".O.....O."
	.db 0x00
__str_5:
	.ascii ".O..#..O."
	.db 0x00
__str_6:
	.ascii "..OOOOO.."
	.db 0x00
__str_7:
	.ascii "..O...O.."
	.db 0x00
__str_8:
	.ascii "...O.#..."
	.db 0x00
__str_9:
	.ascii "......O.."
	.db 0x00
__str_10:
	.ascii "......#.."
	.db 0x00
__str_11:
	.ascii ".O......."
	.db 0x00
__str_12:
	.ascii "...#.O..."
	.db 0x00
__str_13:
	.ascii "...#....."
	.db 0x00
__str_14:
	.ascii "...#...O."
	.db 0x00
__str_15:
	.ascii "..#...#.."
	.db 0x00
__str_16:
	.ascii "..#.O.#.."
	.db 0x00
__str_17:
	.ascii "...O....."
	.db 0x00
__str_18:
	.ascii "...O..#.."
	.db 0x00
__str_19:
	.ascii "..r--...."
	.db 0x00
__str_20:
	.ascii "..O...r-7"
	.db 0x00
__str_21:
	.ascii "..O...L-J"
	.db 0x00
__str_22:
	.ascii "..L--...."
	.db 0x00
__str_23:
	.ascii "..OO...O."
	.db 0x00
__str_24:
	.ascii "..O....O."
	.db 0x00
__str_25:
	.ascii ".....r--7"
	.db 0x00
__str_26:
	.ascii "..O..#..."
	.db 0x00
__str_27:
	.ascii ".....#..."
	.db 0x00
__str_28:
	.ascii ".....L--J"
	.db 0x00
__str_29:
	.ascii "..O.#.O.."
	.db 0x00
__str_30:
	.ascii "..O..r--7"
	.db 0x00
__str_31:
	.ascii "..O......"
	.db 0x00
__str_32:
	.ascii "..O..L--J"
	.db 0x00
;src/main.c:247: static void register_bg_3x3_colored(uint8_t base_tile, const uint8_t *pat72, const uint8_t *col72, uint8_t border_fg) {
;	---------------------------------
; Function register_bg_3x3_colored
; ---------------------------------
_register_bg_3x3_colored:
	call	___sdcc_enter_ix
	ld	hl, #-26
	add	hl, sp
	ld	sp, hl
	ld	-3 (ix), a
	ld	-5 (ix), e
	ld	-4 (ix), d
;src/main.c:249: for (i = 0; i < 9; i++) {
	ld	a, 6 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	or	a, #0x01
	ld	-10 (ix), a
	ld	-9 (ix), a
	ld	a, -10 (ix)
	ld	-8 (ix), a
	ld	-2 (ix), #0x00
;src/main.c:253: for (r = 0; r < 8; r++) {
00138$:
	ld	-1 (ix), #0x00
00117$:
;src/main.c:254: pat[r] = pat72[i * 8 + r];
	ld	e, -1 (ix)
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	ex	de, hl
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	c, -1 (ix)
	ld	b, #0x00
	add	hl, bc
	ld	c, l
	ld	b, h
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	add	hl, bc
	ld	a, (hl)
	ld	(de), a
;src/main.c:255: col[r] = col72[i * 8 + r];
	ld	e, -1 (ix)
	ld	d, #0x00
	ld	hl, #8
	add	hl, sp
	add	hl, de
	ex	de, hl
	ld	l, 4 (ix)
	ld	h, 5 (ix)
	add	hl, bc
	ld	a, (hl)
	ld	(de), a
;src/main.c:253: for (r = 0; r < 8; r++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x08
	jr	c, 00117$
;src/main.c:257: if (i < 3) { pat[0] = 0xFF; col[0] = (uint8_t)((border_fg << 4) | COL_BLACK); }
	ld	a, -2 (ix)
	sub	a, #0x03
	jr	nc, 00103$
	ld	-26 (ix), #0xff
	ld	a, -10 (ix)
	ld	-18 (ix), a
00103$:
;src/main.c:258: if (i >= 6) { pat[7] = 0xFF; col[7] = (uint8_t)((border_fg << 4) | COL_BLACK); }
	ld	a, -2 (ix)
	sub	a, #0x06
	jr	c, 00105$
	ld	-19 (ix), #0xff
	ld	a, -9 (ix)
	ld	-11 (ix), a
00105$:
;src/main.c:259: if (i == 0 || i == 3 || i == 6) {
	ld	a, -2 (ix)
	or	a, a
	jr	z, 00144$
	ld	a, -2 (ix)
	sub	a, #0x03
	jr	z, 00144$
	ld	a, -2 (ix)
	sub	a, #0x06
	jr	nz, 00108$
;src/main.c:260: for (r = 0; r < 8; r++) pat[r] |= 0x80;
00144$:
	ld	-1 (ix), #0x00
00119$:
	ld	e, -1 (ix)
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (hl)
	set	7, a
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), a
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x08
	jr	c, 00119$
00108$:
;src/main.c:262: if (i == 2 || i == 5 || i == 8) {
	ld	a, -2 (ix)
	sub	a, #0x02
	jr	z, 00147$
	ld	a, -2 (ix)
	sub	a, #0x05
	jr	z, 00147$
	ld	a, -2 (ix)
	sub	a, #0x08
	jr	nz, 00113$
;src/main.c:263: for (r = 0; r < 8; r++) pat[r] |= 0x01;
00147$:
	ld	c, #0x00
00121$:
	ld	e, c
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	set	0, (hl)
	inc	c
	ld	a, c
	sub	a, #0x08
	jr	c, 00121$
00113$:
;src/main.c:265: vdp_set_tile_all_banks(base_tile + i, pat, (uint8_t)((border_fg << 4) | COL_BLACK));
	ld	a, -3 (ix)
	add	a, -2 (ix)
	ld	c, a
	push	bc
	ld	a, -8 (ix)
	push	af
	inc	sp
	ld	hl, #3
	add	hl, sp
	ex	de, hl
	ld	a, c
	call	_vdp_set_tile_all_banks
	pop	bc
;src/main.c:266: vdp_set_tile_colors_all_banks(base_tile + i, col);
	ld	hl, #8
	add	hl, sp
	ex	de, hl
	ld	a, c
	call	_vdp_set_tile_colors_all_banks
;src/main.c:249: for (i = 0; i < 9; i++) {
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x09
	jp	c, 00138$
;src/main.c:268: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	inc	sp
	jp	(hl)
;src/main.c:270: static void init_orb_3x3_tiles(void) {
;	---------------------------------
; Function init_orb_3x3_tiles
; ---------------------------------
_init_orb_3x3_tiles:
	call	___sdcc_enter_ix
	ld	hl, #-599
	add	hl, sp
;src/main.c:280: for (py = 0; py < 24; py++)
	ld	sp, hl
	ld	c, l
	ld	b, h
	ld	e, #0x00
;src/main.c:281: for (px = 0; px < 24; px++)
00183$:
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
	add	hl, bc
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	d, #0x00
00138$:
;src/main.c:282: canvas[py][px] = 0;
	ld	a, -2 (ix)
	add	a, d
	ld	l, a
	ld	a, -1 (ix)
	adc	a, #0x00
	ld	h, a
	ld	(hl), #0x00
;src/main.c:281: for (px = 0; px < 24; px++)
	inc	d
	ld	a, d
	sub	a, #0x18
	jr	c, 00138$
;src/main.c:280: for (py = 0; py < 24; py++)
	inc	e
	ld	a, e
	sub	a, #0x18
	jr	c, 00183$
;src/main.c:283: for (py = 0; py < 16; py++) {
	ld	de, #_init_orb_3x3_tiles_ORB_16_10000_58+0
	ld	-2 (ix), #0x00
;src/main.c:284: for (px = 0; px < 16; px++) {
00188$:
	ld	-1 (ix), #0x00
00142$:
;src/main.c:285: if (ORB_16[py] & (1U << (15 - px))) canvas[py + 4][px + 4] = 1;
	ld	a, -2 (ix)
	ld	-6 (ix), a
	ld	-5 (ix), #0x00
	ld	l, -6 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, de
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	ld	a, #0x0f
	sub	a, -1 (ix)
	push	af
	ld	hl, #0x0001
	pop	af
	inc	a
	jr	00381$
00380$:
	add	hl, hl
00381$:
	dec	a
	jr	nz, 00380$
	ld	a, l
	and	a, -4 (ix)
	ld	l, a
	ld	a, h
	and	a, -3 (ix)
	or	a, l
	jr	z, 00143$
	ld	a, -6 (ix)
	add	a, #0x04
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
	add	hl, bc
	ld	a, -1 (ix)
	add	a, #0x04
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	(hl), #0x01
00143$:
;src/main.c:284: for (px = 0; px < 16; px++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x10
	jr	c, 00142$
;src/main.c:283: for (py = 0; py < 16; py++) {
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x10
	jr	c, 00188$
;src/main.c:288: for (ty = 0; ty < 3; ty++) {
	ld	-4 (ix), #0x00
;src/main.c:289: for (tx = 0; tx < 3; tx++) {
00207$:
	ld	a, -4 (ix)
	sub	a, #0x02
	ld	a, #0x01
	jr	z, 00383$
	xor	a, a
00383$:
	ld	-7 (ix), a
	ld	-3 (ix), #0x00
;src/main.c:291: for (r = 0; r < 8; r++) {
00205$:
	ld	a, -3 (ix)
	sub	a, #0x02
	ld	a, #0x01
	jr	z, 00385$
	xor	a, a
00385$:
	ld	-6 (ix), a
	ld	e, #0x00
00148$:
;src/main.c:292: uint8_t b = 0;
	ld	-2 (ix), #0x00
;src/main.c:293: uint8_t c = (COL_LYELLOW << 4) | COL_BLACK;
	ld	-5 (ix), #0xb1
;src/main.c:294: for (px = 0; px < 8; px++) {
	ld	-1 (ix), #0x00
00146$:
;src/main.c:295: if (canvas[ty * 8 + r][tx * 8 + px]) b |= (uint8_t)(1 << (7 - px));
	ld	a, -4 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	d, e
	add	a, d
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
	add	hl, bc
	ld	a, -3 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	d, -1 (ix)
	add	a, d
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	a, (hl)
	or	a, a
	jr	z, 00147$
	ld	a, #0x07
	sub	a, d
	ld	d, a
	ld	a, #0x01
	inc	d
	jr	00387$
00386$:
	add	a, a
00387$:
	dec	d
	jr	nz, 00386$
	or	a, -2 (ix)
	ld	-2 (ix), a
00147$:
;src/main.c:294: for (px = 0; px < 8; px++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x08
	jr	c, 00146$
;src/main.c:297: if (ty == 0 && r == 0) { b = 0xFF; c = (COL_GRAY << 4) | COL_BLACK; }
	ld	a, -4 (ix)
	or	a, a
	jr	nz, 00132$
	or	a, e
	jr	nz, 00132$
	ld	-2 (ix), #0xff
	ld	-5 (ix), #0xe1
	jr	00133$
00132$:
;src/main.c:298: else if (ty == 2 && r == 7) { b = 0xFF; c = (COL_GRAY << 4) | COL_BLACK; }
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00128$
	ld	a, e
	sub	a, #0x07
	jr	nz, 00128$
	ld	-2 (ix), #0xff
	ld	-5 (ix), #0xe1
	jr	00133$
00128$:
;src/main.c:301: if ((ty == 0 && r < 4) || (ty == 2 && r > 3) || b == 0x80) c = (COL_GRAY << 4) | COL_BLACK;
	ld	a, e
	sub	a, #0x04
	ld	a, #0x00
	rla
	ld	l, a
	ld	a, #0x03
	sub	a, e
	ld	a, #0x00
	rla
	ld	d, a
;src/main.c:299: else if (tx == 0) {
	ld	a, -3 (ix)
	or	a, a
	jr	nz, 00125$
;src/main.c:300: b |= 0x80;
	set	7, -2 (ix)
;src/main.c:301: if ((ty == 0 && r < 4) || (ty == 2 && r > 3) || b == 0x80) c = (COL_GRAY << 4) | COL_BLACK;
	ld	a, -4 (ix)
	or	a, a
	jr	nz, 00114$
	or	a, l
	jr	nz, 00110$
00114$:
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00115$
	ld	a, d
	or	a, a
	jr	nz, 00110$
00115$:
	ld	a, -2 (ix)
	sub	a, #0x80
	jr	nz, 00133$
00110$:
	ld	-5 (ix), #0xe1
	jr	00133$
00125$:
;src/main.c:302: } else if (tx == 2) {
	ld	a, -6 (ix)
	or	a, a
	jr	z, 00133$
;src/main.c:303: b |= 0x01;
	set	0, -2 (ix)
;src/main.c:304: if ((ty == 0 && r < 4) || (ty == 2 && r > 3) || b == 0x01) c = (COL_GRAY << 4) | COL_BLACK;
	ld	a, -4 (ix)
	or	a, a
	jr	nz, 00120$
	or	a, l
	jr	nz, 00116$
00120$:
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00121$
	ld	a, d
	or	a, a
	jr	nz, 00116$
00121$:
	ld	a, -2 (ix)
	dec	a
	jr	nz, 00133$
00116$:
	ld	-5 (ix), #0xe1
00133$:
;src/main.c:306: pat[r] = b;
	push	de
	ld	d, #0x00
	ld	hl, #578
	add	hl, sp
	add	hl, de
	pop	de
	ld	a, -2 (ix)
	ld	(hl), a
;src/main.c:307: col[r] = c;
	push	de
	ld	d, #0x00
	ld	hl, #586
	add	hl, sp
	add	hl, de
	pop	de
	ld	a, -5 (ix)
	ld	(hl), a
;src/main.c:291: for (r = 0; r < 8; r++) {
	inc	e
	ld	a, e
	sub	a, #0x08
	jp	c, 00148$
;src/main.c:309: vdp_set_tile_all_banks(TILE_ORB_BASE + ty * 3 + tx, pat, (COL_LYELLOW << 4) | COL_BLACK);
	ld	e, -4 (ix)
	ld	l, e
	add	hl, hl
	add	hl, de
	inc	l
	ld	e, -3 (ix)
	add	hl, de
	push	hl
	push	bc
	ld	a, #0xb1
	push	af
	inc	sp
	ex	de, hl
	ld	hl, #581
	add	hl, sp
	ex	de, hl
	ld	a, l
	call	_vdp_set_tile_all_banks
	pop	bc
	pop	hl
;src/main.c:310: vdp_set_tile_colors_all_banks(TILE_ORB_BASE + ty * 3 + tx, col);
	push	bc
	ex	de, hl
	ld	hl, #586
	add	hl, sp
	ex	de, hl
	ld	a, l
	call	_vdp_set_tile_colors_all_banks
	pop	bc
;src/main.c:289: for (tx = 0; tx < 3; tx++) {
	inc	-3 (ix)
	ld	a, -3 (ix)
	sub	a, #0x03
	jp	c, 00205$
;src/main.c:288: for (ty = 0; ty < 3; ty++) {
	inc	-4 (ix)
	ld	a, -4 (ix)
	sub	a, #0x03
	jp	c, 00207$
;src/main.c:313: }
	ld	sp, ix
	pop	ix
	ret
_init_orb_3x3_tiles_ORB_16_10000_58:
	.dw #0x0000
	.dw #0x0000
	.dw #0x0000
	.dw #0x03c0
	.dw #0x07e0
	.dw #0x0cf0
	.dw #0x0870
	.dw #0x0ff0
	.dw #0x0ff0
	.dw #0x0ff0
	.dw #0x07e0
	.dw #0x03c0
	.dw #0x0000
	.dw #0x0000
	.dw #0x0000
	.dw #0x0000
;src/main.c:315: static void init_floor_3x3_tiles(void) {
;	---------------------------------
; Function init_floor_3x3_tiles
; ---------------------------------
_init_floor_3x3_tiles:
	call	___sdcc_enter_ix
	ld	hl, #-13
	add	hl, sp
	ld	sp, hl
;src/main.c:318: for (ty = 0; ty < 3; ty++) {
	ld	-2 (ix), #0x00
;src/main.c:319: for (tx = 0; tx < 3; tx++) {
00141$:
	ld	a, -2 (ix)
	sub	a, #0x02
	ld	a, #0x01
	jr	z, 00214$
	xor	a, a
00214$:
	ld	-4 (ix), a
	ld	-1 (ix), #0x00
;src/main.c:321: for (r = 0; r < 8; r++) {
00139$:
	ld	a, -1 (ix)
	sub	a, #0x02
	ld	a, #0x01
	jr	z, 00216$
	xor	a, a
00216$:
	ld	-5 (ix), a
	ld	-3 (ix), #0x00
00114$:
;src/main.c:322: uint8_t b = 0x00;
	ld	d, #0x00
;src/main.c:323: if (ty == 0 && r == 0) b = 0xFF;
	ld	a, -2 (ix)
	or	a, a
	jr	nz, 00102$
	ld	a, -3 (ix)
	or	a, a
	jr	nz, 00102$
	ld	d, #0xff
00102$:
;src/main.c:324: if (ty == 2 && r == 7) b = 0xFF;
	ld	a, -4 (ix)
	or	a, a
	jr	z, 00105$
	ld	a, -3 (ix)
	sub	a, #0x07
	jr	nz, 00105$
	ld	d, #0xff
00105$:
;src/main.c:325: if (tx == 0) b |= 0x80;
	ld	a, -1 (ix)
	or	a, a
	jr	nz, 00108$
	set	7, d
00108$:
;src/main.c:326: if (tx == 2) b |= 0x01;
	ld	a, -5 (ix)
	or	a, a
	jr	z, 00110$
	set	0, d
00110$:
;src/main.c:327: pat[r] = b;
	push	de
	ld	e, -3 (ix)
	ld	d, #0x00
	ld	hl, #2
	add	hl, sp
	add	hl, de
	pop	de
	ld	(hl), d
;src/main.c:321: for (r = 0; r < 8; r++) {
	inc	-3 (ix)
	ld	a, -3 (ix)
	sub	a, #0x08
	jr	c, 00114$
;src/main.c:329: vdp_set_tile_all_banks(TILE_FLOOR_BASE + ty * 3 + tx, pat, (COL_GRAY << 4) | COL_BLACK);
	ld	a, -2 (ix)
	ld	c, a
	add	a, a
	add	a, c
	ld	-3 (ix), a
	add	a, #0x93
	ld	-5 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
	ld	a, -5 (ix)
	add	a, -3 (ix)
	ld	-3 (ix), a
	ld	a, #0xe1
	push	af
	inc	sp
	ld	hl, #1
	add	hl, sp
	ex	de, hl
	ld	a, -3 (ix)
	call	_vdp_set_tile_all_banks
;src/main.c:319: for (tx = 0; tx < 3; tx++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x03
	jp	c, 00139$
;src/main.c:318: for (ty = 0; ty < 3; ty++) {
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x03
	jp	c, 00141$
;src/main.c:332: }
	ld	sp, ix
	pop	ix
	ret
;src/main.c:334: static void init_pit_3x3_tiles(void) {
;	---------------------------------
; Function init_pit_3x3_tiles
; ---------------------------------
_init_pit_3x3_tiles:
	call	___sdcc_enter_ix
	ld	hl, #-599
	add	hl, sp
;src/main.c:344: for (py = 0; py < 24; py++)
	ld	sp, hl
	ld	c, l
	ld	b, h
	ld	e, #0x00
;src/main.c:345: for (px = 0; px < 24; px++)
00181$:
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
	add	hl, bc
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	d, #0x00
00136$:
;src/main.c:346: canvas[py][px] = 0;
	ld	a, -2 (ix)
	add	a, d
	ld	l, a
	ld	a, -1 (ix)
	adc	a, #0x00
	ld	h, a
	ld	(hl), #0x00
;src/main.c:345: for (px = 0; px < 24; px++)
	inc	d
	ld	a, d
	sub	a, #0x18
	jr	c, 00136$
;src/main.c:344: for (py = 0; py < 24; py++)
	inc	e
	ld	a, e
	sub	a, #0x18
	jr	c, 00181$
;src/main.c:347: for (py = 0; py < 16; py++) {
	ld	de, #_init_pit_3x3_tiles_PIT_16_10000_98+0
	ld	-2 (ix), #0x00
;src/main.c:348: for (px = 0; px < 16; px++) {
00186$:
	ld	-1 (ix), #0x00
00140$:
;src/main.c:349: if (PIT_16[py] & (1U << (15 - px))) canvas[py + 4][px + 4] = 1;
	ld	a, -2 (ix)
	ld	-6 (ix), a
	ld	-5 (ix), #0x00
	ld	l, -6 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, de
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	ld	a, #0x0f
	sub	a, -1 (ix)
	push	af
	ld	hl, #0x0001
	pop	af
	inc	a
	jr	00379$
00378$:
	add	hl, hl
00379$:
	dec	a
	jr	nz, 00378$
	ld	a, l
	and	a, -4 (ix)
	ld	l, a
	ld	a, h
	and	a, -3 (ix)
	or	a, l
	jr	z, 00141$
	ld	a, -6 (ix)
	add	a, #0x04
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
	add	hl, bc
	ld	a, -1 (ix)
	add	a, #0x04
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	(hl), #0x01
00141$:
;src/main.c:348: for (px = 0; px < 16; px++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x10
	jr	c, 00140$
;src/main.c:347: for (py = 0; py < 16; py++) {
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x10
	jr	c, 00186$
;src/main.c:352: for (ty = 0; ty < 3; ty++) {
	ld	-4 (ix), #0x00
;src/main.c:353: for (tx = 0; tx < 3; tx++) {
00205$:
	ld	a, -4 (ix)
	sub	a, #0x02
	ld	a, #0x01
	jr	z, 00381$
	xor	a, a
00381$:
	ld	-7 (ix), a
	ld	-3 (ix), #0x00
;src/main.c:355: for (r = 0; r < 8; r++) {
00203$:
	ld	a, -3 (ix)
	sub	a, #0x02
	ld	a, #0x01
	jr	z, 00383$
	xor	a, a
00383$:
	ld	-6 (ix), a
	ld	e, #0x00
00146$:
;src/main.c:356: uint8_t b = 0;
	ld	-2 (ix), #0x00
;src/main.c:357: uint8_t c = (COL_DBLUE << 4) | COL_BLACK;
	ld	-5 (ix), #0x41
;src/main.c:358: for (px = 0; px < 8; px++) {
	ld	-1 (ix), #0x00
00144$:
;src/main.c:359: if (canvas[ty * 8 + r][tx * 8 + px]) b |= (uint8_t)(1 << (7 - px));
	ld	a, -4 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	d, e
	add	a, d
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
	add	hl, bc
	ld	a, -3 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	d, -1 (ix)
	add	a, d
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	a, (hl)
	or	a, a
	jr	z, 00145$
	ld	a, #0x07
	sub	a, d
	ld	d, a
	ld	a, #0x01
	inc	d
	jr	00385$
00384$:
	add	a, a
00385$:
	dec	d
	jr	nz, 00384$
	or	a, -2 (ix)
	ld	-2 (ix), a
00145$:
;src/main.c:358: for (px = 0; px < 8; px++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x08
	jr	c, 00144$
;src/main.c:361: if (ty == 0 && r == 0) { b = 0xFF; c = (COL_GRAY << 4) | COL_BLACK; }
	ld	a, -4 (ix)
	or	a, a
	jr	nz, 00130$
	or	a, e
	jr	nz, 00130$
	ld	-2 (ix), #0xff
	ld	-5 (ix), #0xe1
	jr	00131$
00130$:
;src/main.c:362: else if (ty == 2 && r == 7) { b = 0xFF; c = (COL_GRAY << 4) | COL_BLACK; }
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00126$
	ld	a, e
	sub	a, #0x07
	jr	nz, 00126$
	ld	-2 (ix), #0xff
	ld	-5 (ix), #0xe1
	jr	00131$
00126$:
;src/main.c:365: if ((ty == 0 && r < 4) || (ty == 2 && r > 3)) c = (COL_GRAY << 4) | COL_BLACK;
	ld	a, e
	sub	a, #0x04
	ld	a, #0x00
	rla
	ld	l, a
	ld	a, #0x03
	sub	a, e
	ld	a, #0x00
	rla
	ld	d, a
;src/main.c:363: else if (tx == 0) {
	ld	a, -3 (ix)
	or	a, a
	jr	nz, 00123$
;src/main.c:364: b |= 0x80;
	set	7, -2 (ix)
;src/main.c:365: if ((ty == 0 && r < 4) || (ty == 2 && r > 3)) c = (COL_GRAY << 4) | COL_BLACK;
	ld	a, -4 (ix)
	or	a, a
	jr	nz, 00114$
	or	a, l
	jr	nz, 00110$
00114$:
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00131$
	ld	a, d
	or	a, a
	jr	z, 00131$
00110$:
	ld	-5 (ix), #0xe1
	jr	00131$
00123$:
;src/main.c:366: } else if (tx == 2) {
	ld	a, -6 (ix)
	or	a, a
	jr	z, 00131$
;src/main.c:367: b |= 0x01;
	set	0, -2 (ix)
;src/main.c:368: if ((ty == 0 && r < 4) || (ty == 2 && r > 3)) c = (COL_GRAY << 4) | COL_BLACK;
	ld	a, -4 (ix)
	or	a, a
	jr	nz, 00119$
	or	a, l
	jr	nz, 00115$
00119$:
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00131$
	ld	a, d
	or	a, a
	jr	z, 00131$
00115$:
	ld	-5 (ix), #0xe1
00131$:
;src/main.c:370: pat[r] = b;
	push	de
	ld	d, #0x00
	ld	hl, #578
	add	hl, sp
	add	hl, de
	pop	de
	ld	a, -2 (ix)
	ld	(hl), a
;src/main.c:371: col[r] = c;
	push	de
	ld	d, #0x00
	ld	hl, #586
	add	hl, sp
	add	hl, de
	pop	de
	ld	a, -5 (ix)
	ld	(hl), a
;src/main.c:355: for (r = 0; r < 8; r++) {
	inc	e
	ld	a, e
	sub	a, #0x08
	jp	c, 00146$
;src/main.c:373: vdp_set_tile_all_banks(TILE_PIT_BASE + ty * 3 + tx, pat, (COL_DBLUE << 4) | COL_BLACK);
	ld	a, -4 (ix)
	ld	e, a
	add	a, a
	add	a, e
	add	a, #0xf1
	ld	e, -3 (ix)
	add	a, e
	ld	l, a
	push	hl
	push	bc
	ld	a, #0x41
	push	af
	inc	sp
	ex	de, hl
	ld	hl, #581
	add	hl, sp
	ex	de, hl
	ld	a, l
	call	_vdp_set_tile_all_banks
	pop	bc
	pop	hl
;src/main.c:374: vdp_set_tile_colors_all_banks(TILE_PIT_BASE + ty * 3 + tx, col);
	push	bc
	ex	de, hl
	ld	hl, #586
	add	hl, sp
	ex	de, hl
	ld	a, l
	call	_vdp_set_tile_colors_all_banks
	pop	bc
;src/main.c:353: for (tx = 0; tx < 3; tx++) {
	inc	-3 (ix)
	ld	a, -3 (ix)
	sub	a, #0x03
	jp	c, 00203$
;src/main.c:352: for (ty = 0; ty < 3; ty++) {
	inc	-4 (ix)
	ld	a, -4 (ix)
	sub	a, #0x03
	jp	c, 00205$
;src/main.c:377: }
	ld	sp, ix
	pop	ix
	ret
_init_pit_3x3_tiles_PIT_16_10000_98:
	.dw #0xffff
	.dw #0x8001
	.dw #0xbffd
	.dw #0xa005
	.dw #0xaff5
	.dw #0xa815
	.dw #0xabd5
	.dw #0xaa55
	.dw #0xaa55
	.dw #0xabd5
	.dw #0xa815
	.dw #0xaff5
	.dw #0xa005
	.dw #0xbffd
	.dw #0x8001
	.dw #0xffff
;src/main.c:379: static void apply_enemy_region_colors(uint8_t stage_idx) {
;	---------------------------------
; Function apply_enemy_region_colors
; ---------------------------------
_apply_enemy_region_colors:
;src/main.c:384: if (stage_idx >= NUM_STAGES - 2) {
	cp	a, #0x0a
	jr	c, 00102$
;src/main.c:385: ec = COL_WHITE; /* FINAL STAGES (11-12): ARCADIA */
	ld	a, #0x0f
	jr	00103$
00102$:
;src/main.c:387: uint8_t r = (uint8_t)((stage_idx >> 1) % 5);
	srl	a
	ld	l, #0x05
	call	__moduchar
;src/main.c:388: ec = REGION_ENEMY_COLS[r];
	ld	hl, #_apply_enemy_region_colors_REGION_ENEMY_COLS_10000_126+0
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
00103$:
;src/main.c:390: uint8_t attr = (uint8_t)((ec << 4) | COL_BLACK);
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	or	a, #0x01
	ld	b, a
;src/main.c:391: register_bg_3x3(TILE_IMP,      BG_IMP,      attr);
	push	bc
	push	bc
	inc	sp
	ld	de, #_BG_IMP
	ld	a, #0xd6
	call	_register_bg_3x3
	pop	bc
;src/main.c:392: register_bg_3x3(TILE_GHOST,    BG_GHOST,    attr);
	push	bc
	push	bc
	inc	sp
	ld	de, #_BG_GHOST
	ld	a, #0x0a
	call	_register_bg_3x3
	pop	bc
;src/main.c:393: register_bg_3x3(TILE_GARGOYLE, BG_GARGOYLE, attr);
	push	bc
	push	bc
	inc	sp
	ld	de, #_BG_GARGOYLE
	ld	a, #0x13
	call	_register_bg_3x3
;src/main.c:394: register_bg_3x3(TILE_GUARDIAN, BG_GUARDIAN, attr);
	inc	sp
	ld	de, #_BG_GUARDIAN
	ld	a, #0xe8
	call	_register_bg_3x3
;src/main.c:395: }
	ret
_apply_enemy_region_colors_REGION_ENEMY_COLS_10000_126:
	.db #0x07	; 7
	.db #0x0a	; 10
	.db #0x0d	; 13
	.db #0x06	; 6
	.db #0x02	; 2
;src/main.c:397: static void init_gfx_assets(void) {
;	---------------------------------
; Function init_gfx_assets
; ---------------------------------
_init_gfx_assets:
;src/main.c:399: for (i = 0; i < 8; i++) {
	ld	c, #0x00
00102$:
;src/main.c:400: vdp_set_tile_all_banks(TILE_BOX_BOT_H + i, PAT_BOX[i], (COL_WHITE << 4) | COL_BLACK);
	ld	l, c
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #_PAT_BOX
	add	hl, de
	ex	de, hl
	ld	a, c
	add	a, #0x7e
	push	bc
	ld	h, #0xf1
	push	hl
	inc	sp
	call	_vdp_set_tile_all_banks
	pop	bc
;src/main.c:399: for (i = 0; i < 8; i++) {
	inc	c
	ld	a, c
	sub	a, #0x08
	jr	c, 00102$
;src/main.c:402: init_floor_3x3_tiles();
	call	_init_floor_3x3_tiles
;src/main.c:403: init_pit_3x3_tiles();
	call	_init_pit_3x3_tiles
;src/main.c:404: init_orb_3x3_tiles();
	call	_init_orb_3x3_tiles
;src/main.c:405: vdp_set_tile_all_banks(TILE_FLOOR,    PAT_FLOOR,     (COL_GRAY << 4) | COL_BLACK);
	ld	a, #0xe1
	push	af
	inc	sp
	ld	de, #_PAT_FLOOR
	ld	a, #0x86
	call	_vdp_set_tile_all_banks
;src/main.c:406: vdp_set_tile_all_banks(TILE_FLOOR_HL, PAT_HL_SUBTLE, (COL_DYELLOW << 4) | COL_BLACK);
	ld	de, #_PAT_HL_SUBTLE+0
	push	de
	ld	a, #0xa1
	push	af
	inc	sp
	ld	a, #0x87
	call	_vdp_set_tile_all_banks
	pop	de
;src/main.c:407: vdp_set_tile_all_banks(TILE_FLOOR_AK, PAT_HL_SUBTLE, (COL_MRED << 4) | COL_BLACK);
	ld	a, #0x81
	push	af
	inc	sp
	ld	a, #0x88
	call	_vdp_set_tile_all_banks
;src/main.c:408: vdp_set_tile_all_banks(TILE_WALL,     PAT_BRICK,  (COL_GRAY << 4) | COL_BLACK);
	ld	a, #0xe1
	push	af
	inc	sp
	ld	de, #_PAT_BRICK
	ld	a, #0x89
	call	_vdp_set_tile_all_banks
;src/main.c:409: vdp_set_tile_all_banks(TILE_PIT,      PAT_PIT,    (COL_DBLUE << 4) | COL_BLACK);
	ld	a, #0x41
	push	af
	inc	sp
	ld	de, #_PAT_PIT
	ld	a, #0x8a
	call	_vdp_set_tile_all_banks
;src/main.c:410: vdp_set_tile_all_banks(TILE_ORB,      PAT_ORB,    (COL_LGREEN << 4) | COL_BLACK);
	ld	a, #0x31
	push	af
	inc	sp
	ld	de, #_PAT_ORB
	ld	a, #0x8b
	call	_vdp_set_tile_all_banks
;src/main.c:411: vdp_set_tile_all_banks(TILE_BRICK,    PAT_BRICK,  (COL_GRAY << 4) | COL_BLACK);
	ld	a, #0xe1
	push	af
	inc	sp
	ld	de, #_PAT_BRICK
	ld	a, #0x8c
	call	_vdp_set_tile_all_banks
;src/main.c:412: vdp_set_tile_all_banks(TILE_PILLAR,   PAT_PILLAR, (COL_GRAY << 4) | COL_BLACK);
	ld	a, #0xe1
	push	af
	inc	sp
	ld	de, #_PAT_PILLAR
	ld	a, #0x8d
	call	_vdp_set_tile_all_banks
;src/main.c:413: vdp_set_tile_all_banks(TILE_TORCH0,   PAT_TORCH0, (COL_LYELLOW << 4) | COL_DRED);
	ld	a, #0xb6
	push	af
	inc	sp
	ld	de, #_PAT_TORCH0
	ld	a, #0x8e
	call	_vdp_set_tile_all_banks
;src/main.c:414: vdp_set_tile_all_banks(TILE_TORCH1,   PAT_TORCH1, (COL_MRED << 4) | COL_BLACK);
	ld	a, #0x81
	push	af
	inc	sp
	ld	de, #_PAT_TORCH1
	ld	a, #0x8f
	call	_vdp_set_tile_all_banks
;src/main.c:415: vdp_set_tile_all_banks(TILE_VINE,     PAT_VINE,   (COL_MGREEN << 4) | COL_DBLUE);
	ld	a, #0x24
	push	af
	inc	sp
	ld	de, #_PAT_VINE
	ld	a, #0x90
	call	_vdp_set_tile_all_banks
;src/main.c:416: vdp_set_tile_all_banks(TILE_ACTED,    PAT_ACTED,  (COL_GRAY << 4) | COL_BLACK);
	ld	a, #0xe1
	push	af
	inc	sp
	ld	de, #_PAT_ACTED
	ld	a, #0x91
	call	_vdp_set_tile_all_banks
;src/main.c:417: vdp_set_tile_all_banks(TILE_EVOLVED,  PAT_EVOLVED,(COL_LGREEN << 4) | COL_BLACK);
	ld	a, #0x31
	push	af
	inc	sp
	ld	de, #_PAT_EVOLVED
	ld	a, #0x92
	call	_vdp_set_tile_all_banks
;src/main.c:420: register_bg_3x3_colored(TILE_WOLF,     BG_WOLF,     BG_WOLF_COL,     COL_CYAN);
	ld	a, #0x07
	push	af
	inc	sp
	ld	hl, #_BG_WOLF_COL
	push	hl
	ld	de, #_BG_WOLF
	ld	a, #0xa0
	call	_register_bg_3x3_colored
;src/main.c:421: register_bg_3x3_colored(TILE_FENRIR,   BG_FENRIR,   BG_FENRIR_COL,   COL_CYAN);
	ld	a, #0x07
	push	af
	inc	sp
	ld	hl, #_BG_FENRIR_COL
	push	hl
	ld	de, #_BG_FENRIR
	ld	a, #0xa9
	call	_register_bg_3x3_colored
;src/main.c:422: register_bg_3x3_colored(TILE_GRIFFON,  BG_GRIFFON,  BG_GRIFFON_COL,  COL_LBLUE);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #_BG_GRIFFON_COL
	push	hl
	ld	de, #_BG_GRIFFON
	ld	a, #0xb2
	call	_register_bg_3x3_colored
;src/main.c:423: register_bg_3x3_colored(TILE_PEGASUS,  BG_PEGASUS,  BG_PEGASUS_COL,  COL_LBLUE);
	ld	a, #0x05
	push	af
	inc	sp
	ld	hl, #_BG_PEGASUS_COL
	push	hl
	ld	de, #_BG_PEGASUS
	ld	a, #0xbb
	call	_register_bg_3x3_colored
;src/main.c:424: register_bg_3x3_colored(TILE_BASILISK, BG_BASILISK, BG_BASILISK_COL, COL_MAGENTA);
	ld	a, #0x0d
	push	af
	inc	sp
	ld	hl, #_BG_BASILISK_COL
	push	hl
	ld	de, #_BG_BASILISK
	ld	a, #0xc4
	call	_register_bg_3x3_colored
;src/main.c:425: register_bg_3x3_colored(TILE_HYDRA,    BG_HYDRA,    BG_HYDRA_COL,    COL_MAGENTA);
	ld	a, #0x0d
	push	af
	inc	sp
	ld	hl, #_BG_HYDRA_COL
	push	hl
	ld	de, #_BG_HYDRA
	ld	a, #0xcd
	call	_register_bg_3x3_colored
;src/main.c:428: register_bg_3x3(TILE_NORA,     BG_NORA,     (COL_MGREEN << 4) | COL_BLACK);
	ld	a, #0x21
	push	af
	inc	sp
	ld	de, #_BG_NORA
	ld	a, #0xdf
	call	_register_bg_3x3
;src/main.c:429: apply_enemy_region_colors(0);
	xor	a, a
	call	_apply_enemy_region_colors
;src/main.c:432: vdp_set_sprite_pattern(SPAT_CURSOR,   SPR_CURSOR);
	ld	de, #_SPR_CURSOR
	xor	a, a
	call	_vdp_set_sprite_pattern
;src/main.c:433: vdp_set_sprite_pattern(SPAT_NORA_A,   SPR_NORA_F0_A);
	ld	de, #_SPR_NORA_F0_A
	ld	a, #0x01
	call	_vdp_set_sprite_pattern
;src/main.c:434: vdp_set_sprite_pattern(SPAT_NORA_B,   SPR_NORA_F0_B);
	ld	de, #_SPR_NORA_F0_B
	ld	a, #0x02
	call	_vdp_set_sprite_pattern
;src/main.c:435: vdp_set_sprite_pattern(SPAT_NORA_M_A, SPR_NORA_F1_A);
	ld	de, #_SPR_NORA_F1_A
	ld	a, #0x03
	call	_vdp_set_sprite_pattern
;src/main.c:436: vdp_set_sprite_pattern(SPAT_NORA_M_B, SPR_NORA_F1_B);
	ld	de, #_SPR_NORA_F1_B
	ld	a, #0x04
	call	_vdp_set_sprite_pattern
;src/main.c:437: vdp_set_sprite_pattern(SPAT_GUARD_A,  SPR_GUARDIAN_A);
	ld	de, #_SPR_GUARDIAN_A
	ld	a, #0x05
	call	_vdp_set_sprite_pattern
;src/main.c:438: vdp_set_sprite_pattern(SPAT_GUARD_B,  SPR_GUARDIAN_B);
	ld	de, #_SPR_GUARDIAN_B
	ld	a, #0x06
;src/main.c:439: }
	jp	_vdp_set_sprite_pattern
;src/main.c:444: static int8_t find_unit_at(uint8_t x, uint8_t y) {
;	---------------------------------
; Function find_unit_at
; ---------------------------------
_find_unit_at:
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	push	af
	push	af
	ld	-2 (ix), a
	ld	-3 (ix), l
;src/main.c:446: for (i = 0; i < MAX_UNITS; i++) {
	ld	-6 (ix), #0x00
	ld	-1 (ix), #0x00
00106$:
;src/main.c:447: if (g_state.units[i].type != U_NONE && g_state.units[i].x == x && g_state.units[i].y == y) {
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-4 (ix), a
	ld	a, #<((_g_state + 57))
	add	a, -4 (ix)
	ld	-5 (ix), a
	ld	a, #>((_g_state + 57))
	adc	a, #0x00
	ld	-4 (ix), a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a, (hl)
	or	a, a
	jr	z, 00107$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	sub	a, -2 (ix)
	jr	nz, 00107$
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	sub	a, -3 (ix)
	jr	nz, 00107$
;src/main.c:448: return (int8_t)i;
	ld	a, -6 (ix)
	jr	00108$
00107$:
;src/main.c:446: for (i = 0; i < MAX_UNITS; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	ld	-6 (ix), a
	sub	a, #0x0c
	jr	c, 00106$
;src/main.c:451: return -1;
	ld	a, #0xff
00108$:
;src/main.c:452: }
	ld	sp, ix
	pop	ix
	ret
;src/main.c:454: static int8_t find_orb_at(uint8_t x, uint8_t y) {
;	---------------------------------
; Function find_orb_at
; ---------------------------------
_find_orb_at:
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	ld	-1 (ix), a
	ld	-2 (ix), l
;src/main.c:456: for (i = 0; i < MAX_ORBS; i++) {
	ld	c, #0x00
	ld	e, c
00106$:
;src/main.c:457: if (g_state.orb_active[i] && g_state.orb_x[i] == x && g_state.orb_y[i] == y) {
	ld	hl, #(_g_state + 53)
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	or	a, a
	jr	z, 00107$
	ld	hl, #_g_state + 45
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	sub	a, -1 (ix)
	jr	nz, 00107$
	ld	hl, #(_g_state + 49)
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	sub	a, -2 (ix)
	jr	nz, 00107$
;src/main.c:458: return (int8_t)i;
	ld	a, c
	jr	00108$
00107$:
;src/main.c:456: for (i = 0; i < MAX_ORBS; i++) {
	inc	e
	ld	a,e
	ld	c,a
	sub	a, #0x04
	jr	c, 00106$
;src/main.c:461: return -1;
	ld	a, #0xff
00108$:
;src/main.c:462: }
	pop	bc
	pop	ix
	ret
;src/main.c:464: static void clear_highlights(void) {
;	---------------------------------
; Function clear_highlights
; ---------------------------------
_clear_highlights:
	call	___sdcc_enter_ix
	push	af
	push	af
;src/main.c:466: for (y = 0; y < GRID_H; y++) {
	ld	c, #0x00
;src/main.c:467: for (x = 0; x < GRID_W; x++) {
00112$:
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ex	de, hl
	ld	hl, #_g_reach
	add	hl, de
	ex	(sp), hl
	ld	hl, #_g_atk
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	iy, #_g_swap
	add	iy, de
	ld	e, #0x00
00103$:
;src/main.c:468: g_reach[y][x] = 0;
	pop	hl
	push	hl
	ld	d, #0x00
	add	hl, de
	ld	(hl), #0x00
;src/main.c:469: g_atk[y][x] = 0;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	d, #0x00
	add	hl, de
	ld	(hl), #0x00
;src/main.c:470: g_swap[y][x] = 0;
	push	iy
	pop	hl
	ld	d, #0x00
	add	hl, de
	ld	(hl), #0x00
;src/main.c:467: for (x = 0; x < GRID_W; x++) {
	inc	e
	ld	a, e
	sub	a, #0x09
	jr	c, 00103$
;src/main.c:466: for (y = 0; y < GRID_H; y++) {
	inc	c
	ld	a, c
	sub	a, #0x05
	jr	c, 00112$
;src/main.c:473: }
	ld	sp, ix
	pop	ix
	ret
;src/main.c:475: static uint8_t is_wall(uint8_t ch) {
;	---------------------------------
; Function is_wall
; ---------------------------------
_is_wall:
;src/main.c:476: return (ch == '#' || ch == '-' || ch == 'L' || ch == 'J' || ch == 'r' || ch == '7');
	cp	a, #0x23
	jr	z, 00104$
	cp	a, #0x2d
	jr	z, 00104$
	cp	a, #0x4c
	jr	z, 00104$
	cp	a, #0x4a
	jr	z, 00104$
	cp	a, #0x72
	jr	z, 00104$
	cp	a, #0x37
	jr	z, 00104$
	xor	a, a
	ret
00104$:
	ld	a, #0x01
;src/main.c:477: }
	ret
;src/main.c:479: static void compute_actions(int8_t idx) {
;	---------------------------------
; Function compute_actions
; ---------------------------------
_compute_actions:
	call	___sdcc_enter_ix
	ld	hl, #-81
	add	hl, sp
	ld	sp, hl
	ld	-5 (ix), a
;src/main.c:482: uint8_t x, y, step, move_max = 2, fly = 0, fly_wall = 0, leap = 0, ranged = 0, pierce = 0;
	ld	-36 (ix), #0x02
	ld	-35 (ix), #0x00
	ld	-34 (ix), #0x00
	ld	-33 (ix), #0x00
	ld	-32 (ix), #0x00
	ld	-31 (ix), #0x00
;src/main.c:485: clear_highlights();
	call	_clear_highlights
;src/main.c:486: if (idx < 0) return;
	bit	7, -5 (ix)
	jp	nz, 00217$
;src/main.c:487: u = &g_state.units[idx];
	ld	a, -5 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-1 (ix), a
	ld	a, #<((_g_state + 57))
	add	a, -1 (ix)
	ld	-2 (ix), a
	ld	a, #>((_g_state + 57))
	adc	a, #0x00
	ld	-1 (ix), a
	ld	a, -2 (ix)
	ld	-30 (ix), a
	ld	a, -1 (ix)
	ld	-29 (ix), a
;src/main.c:488: if (u->team != TEAM_ALLY || u->acted) return;
	ld	a, -30 (ix)
	ld	-2 (ix), a
	ld	a, -29 (ix)
	ld	-1 (ix), a
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	ld	a, (hl)
	ld	-1 (ix), a
	or	a, a
	jp	nz, 00217$
	ld	a, -30 (ix)
	ld	-2 (ix), a
	ld	a, -29 (ix)
	ld	-1 (ix), a
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	de, #0x0005
	add	hl, de
	ld	a, (hl)
	or	a, a
	jp	nz, 00217$
;src/main.c:490: if (u->type == U_SUMMONER) { move_max = 2; }
	ld	a, -30 (ix)
	ld	-28 (ix), a
	ld	a, -29 (ix)
	ld	-27 (ix), a
	ld	l, -28 (ix)
	ld	h, -27 (ix)
	ld	a, (hl)
	cp	a, #0x01
	jr	nz, 00124$
	ld	-36 (ix), #0x02
	jr	00295$
00124$:
;src/main.c:491: else if (u->type == U_WOLF) { move_max = 3; }
	cp	a, #0x02
	jr	nz, 00121$
	ld	-36 (ix), #0x03
	jr	00295$
00121$:
;src/main.c:492: else if (u->type == U_FENRIR) { move_max = 4; leap = 1; }
	cp	a, #0x05
	jr	nz, 00118$
	ld	-36 (ix), #0x04
	ld	-33 (ix), #0x01
	jr	00295$
00118$:
;src/main.c:493: else if (u->type == U_GRIFFON) { move_max = 3; fly = 1; }
	cp	a, #0x03
	jr	nz, 00115$
	ld	-36 (ix), #0x03
	ld	-35 (ix), #0x01
	jr	00295$
00115$:
;src/main.c:494: else if (u->type == U_PEGASUS) { move_max = 3; fly = 1; fly_wall = 1; }
	cp	a, #0x06
	jr	nz, 00112$
	ld	-36 (ix), #0x03
	ld	-35 (ix), #0x01
	ld	-34 (ix), #0x01
	jr	00295$
00112$:
;src/main.c:495: else if (u->type == U_BASILISK) { move_max = 2; ranged = 2; }
	cp	a, #0x04
	jr	nz, 00109$
	ld	-36 (ix), #0x02
	ld	-32 (ix), #0x02
	jr	00295$
00109$:
;src/main.c:496: else if (u->type == U_HYDRA) { move_max = 2; ranged = 3; pierce = 1; }
	cp	a, #0x07
	jr	nz, 00295$
	ld	-36 (ix), #0x02
	ld	-32 (ix), #0x03
	ld	-31 (ix), #0x01
;src/main.c:498: for (y = 0; y < GRID_H; y++)
00295$:
	ld	-2 (ix), #0x00
;src/main.c:499: for (x = 0; x < GRID_W; x++)
00293$:
	ld	c, -2 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	e, -4 (ix)
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	-1 (ix), #0x00
00202$:
;src/main.c:500: dist[y][x] = 255;
	ld	e, -1 (ix)
	ld	d, #0x00
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	(hl), #0xff
;src/main.c:499: for (x = 0; x < GRID_W; x++)
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x09
	jr	c, 00202$
;src/main.c:498: for (y = 0; y < GRID_H; y++)
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x05
	jr	c, 00293$
;src/main.c:502: dist[u->y][u->x] = 0;
	ld	de, #0x0003
	ld	l, -30 (ix)
	ld	h, -29 (ix)
	add	hl, de
	ld	-26 (ix), l
	ld	-25 (ix), h
	ld	a, (hl)
	ld	-1 (ix), a
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ld	-2 (ix), l
	ld	-1 (ix), h
	ex	de, hl
	ld	hl, #0
	add	hl, sp
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	l, -30 (ix)
	ld	h, -29 (ix)
	inc	hl
	inc	hl
	ld	-24 (ix), l
	ld	-23 (ix), h
	ld	a, (hl)
	ld	-1 (ix), a
	ld	e, -4 (ix)
	ld	d, -3 (ix)
	ld	l, -1 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	(hl), #0x00
;src/main.c:504: for (step = 0; step < move_max; step++) {
	ld	-4 (ix), #0x00
00211$:
	ld	a, -4 (ix)
	sub	a, -36 (ix)
	jp	nc, 00176$
;src/main.c:505: for (y = 0; y < GRID_H; y++) {
	ld	-3 (ix), #0x00
;src/main.c:506: for (x = 0; x < GRID_W; x++) {
00326$:
	ld	c, -3 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	e, -2 (ix)
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	ld	-22 (ix), l
	ld	-21 (ix), h
	ld	-2 (ix), #0x00
00207$:
;src/main.c:508: if (dist[y][x] != step) continue;
	ld	e, -22 (ix)
	ld	d, -21 (ix)
	ld	l, -2 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (hl)
	sub	a, -4 (ix)
	jp	nz, 00173$
;src/main.c:509: for (d = 0; d < 4; d++) {
	ld	-1 (ix), #0x00
00206$:
;src/main.c:510: int8_t nx = (int8_t)x + dirs[d][0];
	ld	a, -2 (ix)
	ld	-6 (ix), a
	ld	a, -1 (ix)
	ld	-8 (ix), a
	ld	-7 (ix), #0x00
	ld	a, -8 (ix)
	ld	-10 (ix), a
	ld	-9 (ix), #0x00
	sla	-10 (ix)
	rl	-9 (ix)
	ld	a, #<(_compute_actions_dirs_10000_156)
	add	a, -10 (ix)
	ld	-8 (ix), a
	ld	a, #>(_compute_actions_dirs_10000_156)
	adc	a, -9 (ix)
	ld	-7 (ix), a
	ld	a, -8 (ix)
	ld	-20 (ix), a
	ld	a, -7 (ix)
	ld	-19 (ix), a
	ld	l, -20 (ix)
	ld	h, -19 (ix)
	ld	a, (hl)
	add	a, -6 (ix)
	ld	-18 (ix), a
;src/main.c:511: int8_t ny = (int8_t)y + dirs[d][1];
	ld	a, -3 (ix)
	ld	-6 (ix), a
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	inc	hl
	ld	-17 (ix), l
	ld	-16 (ix), h
	ld	a, (hl)
	add	a, -6 (ix)
	ld	-15 (ix), a
;src/main.c:514: if (nx < 0 || nx >= GRID_W || ny < 0 || ny >= GRID_H) continue;
	bit	7, -18 (ix)
	jp	nz, 00171$
	ld	a, -18 (ix)
	xor	a, #0x80
	sub	a, #0x89
	jp	nc, 00171$
	bit	7, -15 (ix)
	jp	nz, 00171$
	ld	a, -15 (ix)
	xor	a, #0x80
	sub	a, #0x85
	jp	nc, 00171$
;src/main.c:515: tile = g_state.map[ny][nx];
	ld	l, -15 (ix)
	ld	c, l
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ld	h, #0x00
	ld	de, #_g_state
	add	hl, de
	ld	e, -18 (ix)
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	ld	-14 (ix), a
;src/main.c:516: occ = find_unit_at((uint8_t)nx, (uint8_t)ny);
	ld	l, -15 (ix)
	ld	a, -18 (ix)
	call	_find_unit_at
	ld	-13 (ix), a
;src/main.c:518: if (leap && (is_wall(tile) || tile == 'O' || occ >= 0) && step + 2 <= move_max) {
	ld	a, -14 (ix)
	sub	a, #0x4f
	ld	a, #0x01
	jr	z, 00751$
	xor	a, a
00751$:
	ld	-12 (ix), a
	ld	a, -13 (ix)
	rlca
	and	a, #0x01
	ld	-11 (ix), a
	ld	a, -4 (ix)
	ld	-10 (ix), a
	ld	-9 (ix), #0x00
;src/main.c:528: dist[ly][lx] = step + 2;
	ld	a, -4 (ix)
	ld	-8 (ix), a
;src/main.c:518: if (leap && (is_wall(tile) || tile == 'O' || occ >= 0) && step + 2 <= move_max) {
	ld	a, -33 (ix)
	or	a, a
	jp	z, 00151$
	ld	a, -14 (ix)
	call	_is_wall
	or	a, a
	jr	nz, 00155$
	ld	a, -12 (ix)
	or	a, a
	jr	nz, 00155$
	bit	0, -11 (ix)
	jp	nz, 00151$
00155$:
	ld	l, -10 (ix)
	ld	h, #0x00
	inc	hl
	inc	hl
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, -36 (ix)
	ld	b, #0x00
	sub	a, -7 (ix)
	ld	a, b
	sbc	a, -6 (ix)
	jp	po, 00752$
	xor	a, #0x80
00752$:
	jp	m, 00151$
;src/main.c:519: int8_t lx = nx + dirs[d][0];
	ld	l, -20 (ix)
	ld	h, -19 (ix)
	ld	a, (hl)
	add	a, -18 (ix)
	ld	-9 (ix), a
;src/main.c:520: int8_t ly = ny + dirs[d][1];
	ld	l, -17 (ix)
	ld	h, -16 (ix)
	ld	a, (hl)
	add	a, -15 (ix)
	ld	-10 (ix), a
;src/main.c:521: if (lx >= 0 && lx < GRID_W && ly >= 0 && ly < GRID_H) {
	bit	7, -9 (ix)
	jp	nz, 00171$
	ld	a, -9 (ix)
	xor	a, #0x80
	sub	a, #0x89
	jp	nc, 00171$
	bit	7, -10 (ix)
	jp	nz, 00171$
	ld	a, -10 (ix)
	xor	a, #0x80
	sub	a, #0x85
	jp	nc, 00171$
;src/main.c:522: uint8_t lt = g_state.map[ly][lx];
	ld	a, -10 (ix)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	add	a, #<(_g_state)
	ld	-14 (ix), a
	ld	a, #0x00
	adc	a, #>(_g_state)
	ld	-13 (ix), a
	ld	e, -9 (ix)
	ld	d, #0x00
	ld	l, -14 (ix)
	ld	h, -13 (ix)
	add	hl, de
	ld	-12 (ix), l
	ld	-11 (ix), h
	ld	a, (hl)
	ld	-13 (ix), a
;src/main.c:523: int8_t lo = find_unit_at((uint8_t)lx, (uint8_t)ly);
	ld	a, -10 (ix)
	ld	-12 (ix), a
	ld	a, -9 (ix)
	ld	-11 (ix), a
	ld	l, -12 (ix)
	ld	a, -11 (ix)
	call	_find_unit_at
	ld	c, a
;src/main.c:524: if (!is_wall(lt) && lt != 'O') {
	push	bc
	ld	a, -13 (ix)
	call	_is_wall
	pop	bc
	or	a, a
	jp	nz, 00171$
	ld	a, -13 (ix)
	sub	a, #0x4f
	jp	z, 00171$
;src/main.c:525: if (lo >= 0 && g_state.units[lo].team == TEAM_ENEMY) {
	ld	a, c
	rlca
	and	a, #0x01
	ld	-14 (ix), a
;src/main.c:526: g_atk[ly][lx] = 1;
	ld	e, -10 (ix)
	ld	a, e
	rlca
	sbc	a, a
	ld	d, a
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	ld	-13 (ix), l
	ld	-12 (ix), h
;src/main.c:525: if (lo >= 0 && g_state.units[lo].team == TEAM_ENEMY) {
	bit	0, -14 (ix)
	jr	nz, 00139$
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	ld	-10 (ix), a
	ld	de, #(_g_state + 57)
	ld	l, -10 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-11 (ix), l
	ld	-10 (ix), h
	inc	hl
	ld	a, (hl)
	ld	-10 (ix), a
	dec	a
	jr	nz, 00139$
;src/main.c:526: g_atk[ly][lx] = 1;
	ld	a, #<(_g_atk)
	add	a, -13 (ix)
	ld	-7 (ix), a
	ld	a, #>(_g_atk)
	adc	a, -12 (ix)
	ld	-6 (ix), a
	ld	e, -9 (ix)
	ld	d, #0x00
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-12 (ix), l
	ld	-11 (ix), h
	ld	(hl), #0x01
	jp	00171$
00139$:
;src/main.c:527: } else if (lo < 0 && dist[ly][lx] > step + 2) {
	ld	a, -14 (ix)
	or	a, a
	jp	z, 00171$
	ld	e, -13 (ix)
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	ld	-11 (ix), l
	ld	-10 (ix), h
	ld	e, -9 (ix)
	ld	d, #0x00
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	add	hl, de
	ld	-15 (ix), l
	ld	-14 (ix), h
	ld	a, (hl)
	ld	-10 (ix), a
	ld	c, a
	ld	b, #0x00
	ld	a, -7 (ix)
	sub	a, c
	ld	a, -6 (ix)
	sbc	a, b
	jp	po, 00756$
	xor	a, #0x80
00756$:
	jp	p, 00171$
;src/main.c:528: dist[ly][lx] = step + 2;
	ld	a, -8 (ix)
	inc	a
	inc	a
	ld	l, -15 (ix)
	ld	h, -14 (ix)
	ld	(hl), a
;src/main.c:529: g_reach[ly][lx] = 1;
	ld	de, #_g_reach
	ld	l, -13 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	e, -9 (ix)
	ld	d, #0x00
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	add	hl, de
	ld	-12 (ix), l
	ld	-11 (ix), h
	ld	(hl), #0x01
;src/main.c:533: continue;
	jp	00171$
00151$:
;src/main.c:536: if (is_wall(tile)) {
	ld	a, -14 (ix)
	call	_is_wall
	ld	-14 (ix), a
;src/main.c:537: if (fly_wall && dist[ny][nx] > step + 1) {
	ld	c, -15 (ix)
	ld	a, c
	rlca
	sbc	a, a
	ld	b, a
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	e, -7 (ix)
	ld	d, #0x00
	ld	hl, #0
	add	hl, sp
	add	hl, de
	ld	-20 (ix), l
	ld	-19 (ix), h
	ld	l, -10 (ix)
	ld	h, #0x00
	inc	hl
	ld	-16 (ix), l
	ld	-15 (ix), h
;src/main.c:538: dist[ny][nx] = step + 1; /* pass over wall without stopping */
	inc	-8 (ix)
;src/main.c:537: if (fly_wall && dist[ny][nx] > step + 1) {
	ld	e, -18 (ix)
	ld	d, #0x00
	ld	l, -20 (ix)
	ld	h, -19 (ix)
	add	hl, de
	ld	-10 (ix), l
	ld	-9 (ix), h
;src/main.c:536: if (is_wall(tile)) {
	ld	a, -14 (ix)
	or	a, a
	jr	z, 00160$
;src/main.c:537: if (fly_wall && dist[ny][nx] > step + 1) {
	ld	a, -34 (ix)
	or	a, a
	jp	z, 00171$
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	ld	a, (hl)
	ld	-7 (ix), a
	ld	-6 (ix), #0x00
	ld	a, -16 (ix)
	sub	a, -7 (ix)
	ld	a, -15 (ix)
	sbc	a, -6 (ix)
	jp	po, 00757$
	xor	a, #0x80
00757$:
	jp	p, 00171$
;src/main.c:538: dist[ny][nx] = step + 1; /* pass over wall without stopping */
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	ld	a, -8 (ix)
	ld	(hl), a
;src/main.c:540: continue;
	jp	00171$
00160$:
;src/main.c:542: if (tile == 'O' && !fly) continue;
	ld	a, -12 (ix)
	or	a, a
	jr	z, 00162$
	ld	a, -35 (ix)
	or	a, a
	jp	z, 00171$
00162$:
;src/main.c:543: if (occ >= 0) {
	bit	0, -11 (ix)
	jr	nz, 00168$
;src/main.c:544: if (g_state.units[occ].team == TEAM_ENEMY && u->type != U_SUMMONER) {
	ld	a, -13 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-8 (ix), a
	ld	de, #(_g_state + 57)
	ld	l, -8 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-9 (ix), l
	ld	-8 (ix), h
	inc	hl
	ld	a, (hl)
	ld	-8 (ix), a
	dec	a
	jp	nz, 00171$
	ld	l, -28 (ix)
	ld	h, -27 (ix)
	ld	c, (hl)
	dec	c
	jr	z, 00171$
;src/main.c:545: g_atk[ny][nx] = 1;
	ld	a, #<(_g_atk)
	add	a, -7 (ix)
	ld	-9 (ix), a
	ld	a, #>(_g_atk)
	adc	a, -6 (ix)
	ld	-8 (ix), a
	ld	e, -18 (ix)
	ld	d, #0x00
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	(hl), #0x01
;src/main.c:547: continue;
	jr	00171$
00168$:
;src/main.c:549: if (dist[ny][nx] > step + 1) {
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	ld	a, (hl)
	ld	-12 (ix), a
	ld	-11 (ix), #0x00
	ld	a, -16 (ix)
	sub	a, -12 (ix)
	ld	a, -15 (ix)
	sbc	a, -11 (ix)
	jp	po, 00761$
	xor	a, #0x80
00761$:
	jp	p, 00171$
;src/main.c:550: dist[ny][nx] = step + 1;
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	ld	a, -8 (ix)
	ld	(hl), a
;src/main.c:551: g_reach[ny][nx] = 1;
	ld	de, #_g_reach
	ld	l, -7 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-9 (ix), l
	ld	-8 (ix), h
	ld	e, -18 (ix)
	ld	d, #0x00
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	(hl), #0x01
00171$:
;src/main.c:509: for (d = 0; d < 4; d++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jp	c, 00206$
00173$:
;src/main.c:506: for (x = 0; x < GRID_W; x++) {
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x09
	jp	c, 00207$
;src/main.c:505: for (y = 0; y < GRID_H; y++) {
	inc	-3 (ix)
	ld	a, -3 (ix)
	sub	a, #0x05
	jp	c, 00326$
;src/main.c:504: for (step = 0; step < move_max; step++) {
	inc	-4 (ix)
	jp	00211$
00176$:
;src/main.c:558: if (ranged) {
	ld	a, -32 (ix)
	or	a, a
	jp	z, 00187$
;src/main.c:560: int8_t fwd = (u->dir >= 0) ? 1 : -1;
	ld	c, -30 (ix)
	ld	b, -29 (ix)
	ld	hl, #7
	add	hl, bc
	bit	7, (hl)
	ld	a, #0x01
	jr	z, 00220$
	ld	a, #0xff
00220$:
	ld	-1 (ix), a
;src/main.c:561: for (r = 1; r <= ranged; r++) {
	ld	c, #0x01
00214$:
	ld	a, -32 (ix)
	sub	a, c
	jr	c, 00187$
;src/main.c:562: int8_t tx = (int8_t)u->x + fwd * (int8_t)r;
	ld	l, -24 (ix)
	ld	h, -23 (ix)
	ld	e, (hl)
	ld	h, c
	push	de
	ld	e, -1 (ix)
	ld	l, #0x00
	ld	d, l
	ld	b, #0x08
00762$:
	add	hl, hl
	jr	nc, 00763$
	add	hl, de
00763$:
	djnz	00762$
	pop	de
	ld	a, e
	add	a, l
	ld	b, a
;src/main.c:563: int8_t ty = (int8_t)u->y;
	ld	l, -26 (ix)
	ld	h, -25 (ix)
	ld	e, (hl)
;src/main.c:565: if (tx < 0 || tx >= GRID_W) break;
	bit	7, b
	jr	nz, 00187$
	ld	a, b
	xor	a, #0x80
	sub	a, #0x89
	jr	nc, 00187$
;src/main.c:566: occ = find_unit_at((uint8_t)tx, (uint8_t)ty);
	ld	l, e
	ld	a, b
	push	bc
	push	de
	call	_find_unit_at
	ld	l, a
	pop	de
	pop	bc
;src/main.c:567: if (occ >= 0 && g_state.units[occ].team == TEAM_ENEMY) {
	bit	7, l
	jr	nz, 00215$
	ld	a, l
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	l, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	h, a
	inc	hl
	ld	d, (hl)
	dec	d
	jr	nz, 00215$
;src/main.c:568: g_atk[ty][tx] = 1;
	ld	a, e
	rlca
	sbc	a, a
	ld	d, a
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	ld	de, #_g_atk
	add	hl, de
	ld	e, b
	ld	d, #0x00
	add	hl, de
	ld	(hl), #0x01
;src/main.c:569: if (!pierce) break;
	ld	a, -31 (ix)
	or	a, a
	jr	z, 00187$
00215$:
;src/main.c:561: for (r = 1; r <= ranged; r++) {
	inc	c
	jr	00214$
00187$:
;src/main.c:574: if (u->type == U_SUMMONER && !u->swapped) {
	ld	l, -28 (ix)
	ld	h, -27 (ix)
	ld	c, (hl)
	dec	c
	jp	nz, 00217$
	ld	c, -30 (ix)
	ld	b, -29 (ix)
	ld	hl, #6
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jp	nz, 00217$
;src/main.c:576: for (d = 0; d < 4; d++) {
	ld	-1 (ix), #0x00
00216$:
;src/main.c:577: int8_t sx = (int8_t)u->x + dirs[d][0];
	ld	l, -24 (ix)
	ld	h, -23 (ix)
	ld	a, (hl)
	ld	-2 (ix), a
	ld	a, -1 (ix)
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
	ld	a, -4 (ix)
	ld	-7 (ix), a
	ld	-6 (ix), #0x00
	sla	-7 (ix)
	rl	-6 (ix)
	ld	a, #<(_compute_actions_dirs_10000_156)
	add	a, -7 (ix)
	ld	-4 (ix), a
	ld	a, #>(_compute_actions_dirs_10000_156)
	adc	a, -6 (ix)
	ld	-3 (ix), a
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	a, (hl)
	add	a, -2 (ix)
	ld	-2 (ix), a
;src/main.c:578: int8_t sy = (int8_t)u->y + dirs[d][1];
	ld	l, -26 (ix)
	ld	h, -25 (ix)
	ld	a, (hl)
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	inc	hl
	add	a, (hl)
	ld	c, a
;src/main.c:580: if (sx < 0 || sx >= GRID_W || sy < 0 || sy >= GRID_H) continue;
	bit	7, -2 (ix)
	jr	nz, 00197$
	ld	a, -2 (ix)
	xor	a, #0x80
	sub	a, #0x89
	jr	nc, 00197$
	bit	7, c
	jr	nz, 00197$
	ld	a, c
	xor	a, #0x80
	sub	a, #0x85
	jr	nc, 00197$
;src/main.c:581: tu = find_unit_at((uint8_t)sx, (uint8_t)sy);
	ld	e, c
	ld	a, -2 (ix)
	ld	-3 (ix), a
	push	bc
	push	de
	ld	l, e
	ld	a, -3 (ix)
	call	_find_unit_at
	ld	l, a
	pop	de
	pop	bc
;src/main.c:582: if ((tu >= 0 && g_state.units[tu].team == TEAM_ALLY) || find_orb_at((uint8_t)sx, (uint8_t)sy) >= 0) {
	bit	7, l
	jr	nz, 00196$
	ld	a, l
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	l, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	h, a
	inc	hl
	ld	a, (hl)
	or	a, a
	jr	z, 00193$
00196$:
	push	bc
	ld	l, e
	ld	a, -3 (ix)
	call	_find_orb_at
	ld	e, a
	pop	bc
	bit	7, e
	jr	nz, 00197$
00193$:
;src/main.c:583: g_swap[sy][sx] = 1;
	ld	a, c
	rlca
	sbc	a, a
	ld	b, a
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ld	de, #_g_swap
	add	hl, de
	ld	e, -2 (ix)
	ld	d, #0x00
	add	hl, de
	ld	(hl), #0x01
00197$:
;src/main.c:576: for (d = 0; d < 4; d++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jp	c, 00216$
00217$:
;src/main.c:587: }
	ld	sp, ix
	pop	ix
	ret
_compute_actions_dirs_10000_156:
	.db #0x01	;  1
	.db #0x00	;  0
	.db #0xff	; -1
	.db #0x00	;  0
	.db #0x00	;  0
	.db #0x01	;  1
	.db #0x00	;  0
	.db #0xff	; -1
;src/main.c:589: static void check_victory_defeat(void) {
;	---------------------------------
; Function check_victory_defeat
; ---------------------------------
_check_victory_defeat:
	call	___sdcc_enter_ix
	push	af
	dec	sp
;src/main.c:590: uint8_t i, has_summoner = 0, enemies = 0, guardians = 0;
	ld	c, #0x00
;src/main.c:591: for (i = 0; i < MAX_UNITS; i++) {
	ld	-1 (ix), #0x00
	ld	e, #0x00
	ld	b, e
00120$:
;src/main.c:592: if (g_state.units[i].type == U_NONE) continue;
	ld	a, b
	add	a, a
	add	a, a
	add	a, a
	ld	l, a
	ld	iy, #(_g_state + 57)
	push	bc
	ld	c, l
	ld	b, #0x00
	add	iy, bc
	pop	bc
	ld	a, (iy)
	or	a, a
	jr	z, 00109$
;src/main.c:593: if (g_state.units[i].type == U_SUMMONER) has_summoner = 1;
	cp	a, #0x01
	jr	nz, 00104$
	ld	c, #0x01
00104$:
;src/main.c:594: if (g_state.units[i].team == TEAM_ENEMY) {
	ld	a, #<((_g_state + 57))
	add	a, l
	ld	-3 (ix), a
	ld	a, #>((_g_state + 57))
	adc	a, #0x00
	ld	-2 (ix), a
	pop	hl
	push	hl
	inc	hl
	ld	d, (hl)
	dec	d
	jr	nz, 00109$
;src/main.c:595: enemies++;
	inc	e
;src/main.c:596: if (g_state.units[i].type == U_GUARDIAN) guardians++;
	pop	hl
	push	hl
	ld	a, (hl)
	cp	a, #0x09
	jr	nz, 00109$
	inc	-1 (ix)
00109$:
;src/main.c:591: for (i = 0; i < MAX_UNITS; i++) {
	inc	b
	ld	a, b
	sub	a, #0x0c
	jr	c, 00120$
;src/main.c:599: if (!has_summoner) { g_state.status = STATUS_DEFEAT; return; }
	ld	a, c
	or	a, a
	jr	nz, 00112$
	ld	hl, #(_g_state + 154)
	ld	(hl), #0x02
	jr	00121$
00112$:
;src/main.c:600: if (STAGES[g_stage_idx].goal_type == GOAL_GUARDIAN && guardians == 0) {
	ld	a, (#_g_stage_idx + 0)
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	bc, #_STAGES
	add	hl, bc
	ld	c, (hl)
	ld	a, c
	or	a, a
	jr	nz, 00117$
	ld	a, -1 (ix)
	or	a, a
	jr	nz, 00117$
;src/main.c:601: g_state.status = STATUS_VICTORY;
	ld	hl, #(_g_state + 154)
	ld	(hl), #0x01
	jr	00121$
00117$:
;src/main.c:602: } else if (STAGES[g_stage_idx].goal_type == GOAL_ALL && enemies == 0) {
	dec	c
	jr	nz, 00121$
	ld	a, e
	or	a, a
	jr	nz, 00121$
;src/main.c:603: g_state.status = STATUS_VICTORY;
	ld	hl, #(_g_state + 154)
	ld	(hl), #0x01
00121$:
;src/main.c:605: }
	ld	sp, ix
	pop	ix
	ret
;src/main.c:607: static void check_orb_evolve(Unit *u) {
;	---------------------------------
; Function check_orb_evolve
; ---------------------------------
_check_orb_evolve:
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	ex	de, hl
;src/main.c:609: if (u->type == U_SUMMONER || u->evolved) return;
	ld	c, e
	ld	b, d
	ld	a, (bc)
	cp	a, #0x01
	jr	z, 00114$
	ld	hl, #0x0004
	add	hl, de
	ex	(sp), hl
	pop	hl
	push	hl
	ld	a, (hl)
	or	a, a
	jr	nz, 00114$
;src/main.c:610: oi = find_orb_at(u->x, u->y);
	ld	l, e
	ld	h, d
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	l, e
	ld	h, d
	inc	hl
	inc	hl
	ld	h, (hl)
	push	bc
	push	de
	ld	l, a
	ld	a, h
	call	_find_orb_at
	ld	l, a
	pop	de
	pop	bc
;src/main.c:611: if (oi >= 0) {
	bit	7, l
	jr	nz, 00114$
;src/main.c:612: g_state.orb_active[oi] = 0;
	ld	a, #<((_g_state + 53))
	add	a, l
	ld	l, a
	ld	a, #>((_g_state + 53))
	adc	a, #0x00
	ld	h, a
	ld	(hl), #0x00
;src/main.c:613: if (u->type == U_WOLF) u->type = U_FENRIR;
	ld	a, (bc)
	cp	a, #0x02
	jr	nz, 00110$
	ld	a, #0x05
	ld	(bc), a
	jr	00111$
00110$:
;src/main.c:614: else if (u->type == U_GRIFFON) u->type = U_PEGASUS;
	cp	a, #0x03
	jr	nz, 00107$
	ld	a, #0x06
	ld	(bc), a
	jr	00111$
00107$:
;src/main.c:615: else if (u->type == U_BASILISK) u->type = U_HYDRA;
	cp	a, #0x04
	jr	nz, 00111$
	ld	a, #0x07
	ld	(bc), a
00111$:
;src/main.c:616: u->evolved = 1;
	pop	hl
	ld	(hl), #0x01
	push	hl
;src/main.c:617: u->acted = 0; /* Instant extra action! */
	ld	hl, #0x0005
	add	hl, de
	ld	(hl), #0x00
00114$:
;src/main.c:619: }
	pop	af
	pop	ix
	ret
;src/main.c:621: static void focus_leader(uint8_t team) {
;	---------------------------------
; Function focus_leader
; ---------------------------------
_focus_leader:
	call	___sdcc_enter_ix
	push	af
	push	af
	ld	c, a
;src/main.c:623: int8_t fallback = -1;
	ld	-4 (ix), #0xff
;src/main.c:624: uint8_t target_type = (team == TEAM_ALLY) ? U_SUMMONER : U_GUARDIAN;
	ld	a, c
	or	a, a
	ld	e, #0x01
	jr	z, 00116$
	ld	e, #0x09
00116$:
;src/main.c:625: for (i = 0; i < MAX_UNITS; i++) {
	ld	-1 (ix), #0x00
00111$:
;src/main.c:626: Unit *u = &g_state.units[i];
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	l, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	h, a
;src/main.c:627: if (u->type != U_NONE && u->team == team) {
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	b, (hl)
	ld	a, b
	or	a, a
	jr	z, 00112$
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	inc	hl
	ld	a, (hl)
	sub	a, c
	jr	nz, 00112$
;src/main.c:628: if (fallback < 0) fallback = (int8_t)i;
	bit	7, -4 (ix)
	jr	z, 00102$
	ld	a, -1 (ix)
	ld	-4 (ix), a
00102$:
;src/main.c:629: if (u->type == target_type) {
	ld	a, b
	sub	a, e
	jr	nz, 00112$
;src/main.c:630: g_cur_x = u->x;
	ld	c, -3 (ix)
	ld	b, -2 (ix)
	inc	bc
	inc	bc
	ld	a, (bc)
	ld	(#_g_cur_x), a
;src/main.c:631: g_cur_y = u->y;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	(#_g_cur_y), a
;src/main.c:632: return;
	jr	00113$
00112$:
;src/main.c:625: for (i = 0; i < MAX_UNITS; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x0c
	jr	c, 00111$
;src/main.c:636: if (fallback >= 0) {
	bit	7, -4 (ix)
	jr	nz, 00113$
;src/main.c:637: g_cur_x = g_state.units[fallback].x;
	ld	a, -4 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	b, a
	ld	e, c
	ld	d, b
	inc	de
	inc	de
	ld	a, (de)
	ld	(#_g_cur_x), a
;src/main.c:638: g_cur_y = g_state.units[fallback].y;
	ld	hl, #3
	add	hl, bc
	ld	a, (hl)
	ld	(#_g_cur_y), a
00113$:
;src/main.c:640: }
	ld	sp, ix
	pop	ix
	ret
;src/main.c:642: static uint8_t player_bgm_for_stage(void) {
;	---------------------------------
; Function player_bgm_for_stage
; ---------------------------------
_player_bgm_for_stage:
;src/main.c:647: if (g_stage_idx >= NUM_STAGES - 2) return BGM_PLAYER9; /* FINAL: ARCADIA */
	ld	a, (_g_stage_idx+0)
	sub	a, #0x0a
	jr	c, 00102$
	ld	a, #0x0a
	ret
00102$:
;src/main.c:648: region = (uint8_t)((g_stage_idx >> 1) % 5); /* 2 stages per region */
	ld	a, (_g_stage_idx+0)
	srl	a
	ld	l, #0x05
	call	__moduchar
;src/main.c:649: return BGMS[region];
	ld	hl, #_player_bgm_for_stage_BGMS_10000_256+0
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
;src/main.c:650: }
	ret
_player_bgm_for_stage_BGMS_10000_256:
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x0b	; 11
	.db #0x04	; 4
	.db #0x06	; 6
;src/main.c:652: static void show_turn_banner(const char *title, uint8_t next_bgm) {
;	---------------------------------
; Function show_turn_banner
; ---------------------------------
_show_turn_banner:
;src/main.c:653: psg_set_bgm(BGM_NONE);
	push	hl
	ld	a, #0x02
	call	_psg_set_bgm
;src/main.c:654: psg_play_sfx(SFX_SELECT);
	ld	a, #0x02
	call	_psg_play_sfx
	pop	hl
;src/main.c:655: g_banner_title = title;
	ld	(_g_banner_title), hl
;src/main.c:656: g_banner_bgm = next_bgm;
	ld	iy, #2
	add	iy, sp
	ld	a, 0 (iy)
	ld	(#_g_banner_bgm), a
;src/main.c:657: g_banner_timer = 50;
	ld	hl, #_g_banner_timer
	ld	(hl), #0x32
;src/main.c:658: g_banner_drawn = 0;
	xor	a, a
	ld	(#_g_banner_drawn), a
;src/main.c:659: }
	pop	hl
	inc	sp
	jp	(hl)
;src/main.c:661: static void begin_enemy_phase(void) {
;	---------------------------------
; Function begin_enemy_phase
; ---------------------------------
_begin_enemy_phase:
;src/main.c:662: g_enemy_phase = 1;
	ld	hl, #_g_enemy_phase
	ld	(hl), #0x01
;src/main.c:663: g_enemy_idx = 0;
	xor	a, a
	ld	(#_g_enemy_idx), a
;src/main.c:664: g_enemy_timer = 10;
	ld	hl, #_g_enemy_timer
	ld	(hl), #0x0a
;src/main.c:665: focus_leader(TEAM_ENEMY);
	ld	a, #0x01
	call	_focus_leader
;src/main.c:666: show_turn_banner(" ENEMY TURN START!  ", BGM_ENEMY);
	ld	a, #0x01
	push	af
	inc	sp
	ld	hl, #___str_33
	call	_show_turn_banner
;src/main.c:667: g_msg1 = "ENEMY TURN!";
	ld	hl, #___str_34
	ld	(_g_msg1), hl
;src/main.c:668: g_msg2 = "FOES ARE THINKING...";
	ld	hl, #___str_35
	ld	(_g_msg2), hl
;src/main.c:669: g_msg3 = "";
	ld	hl, #___str_36
	ld	(_g_msg3), hl
;src/main.c:670: }
	ret
___str_33:
	.ascii " ENEMY TURN START!  "
	.db 0x00
___str_34:
	.ascii "ENEMY TURN!"
	.db 0x00
___str_35:
	.ascii "FOES ARE THINKING..."
	.db 0x00
___str_36:
	.db 0x00
;src/main.c:672: static uint8_t step_enemy_phase(void) {
;	---------------------------------
; Function step_enemy_phase
; ---------------------------------
_step_enemy_phase:
	call	___sdcc_enter_ix
	ld	hl, #-15
	add	hl, sp
	ld	sp, hl
;src/main.c:673: if (!g_enemy_phase) return 0;
	ld	a, (_g_enemy_phase+0)
	or	a,a
	jp	z, 00198$
;src/main.c:675: if (g_enemy_timer > 0) {
	ld	a, (_g_enemy_timer+0)
	or	a, a
	jr	z, 00104$
;src/main.c:676: g_enemy_timer--;
	ld	hl, #_g_enemy_timer
	dec	(hl)
;src/main.c:677: return 0;
	xor	a, a
	jp	00198$
00104$:
;src/main.c:680: if (g_enemy_phase == 1 || g_enemy_phase == 3) {
	ld	a, (_g_enemy_phase)
	sub	a, #0x03
	ld	a, #0x01
	jr	z, 00691$
	xor	a, a
00691$:
	ld	c, a
	ld	a, (_g_enemy_phase)
	dec	a
	jr	z, 00129$
	ld	a, c
	or	a, a
	jp	z, 00130$
00129$:
;src/main.c:681: if (g_enemy_phase == 3) g_enemy_idx++;
	ld	a, c
	or	a, a
	jr	z, 00286$
	ld	hl, #_g_enemy_idx
	inc	(hl)
;src/main.c:682: while (g_enemy_idx < MAX_UNITS &&
00286$:
00109$:
	ld	a, (_g_enemy_idx+0)
	sub	a, #0x0c
	ld	a, #0x00
	rla
	ld	e, a
;src/main.c:683: (g_state.units[g_enemy_idx].type == U_NONE || g_state.units[g_enemy_idx].team != TEAM_ENEMY)) {
	ld	a, (_g_enemy_idx+0)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	-2 (ix), a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	-1 (ix), a
;src/main.c:682: while (g_enemy_idx < MAX_UNITS &&
	ld	a, e
	or	a, a
	jr	z, 00111$
;src/main.c:683: (g_state.units[g_enemy_idx].type == U_NONE || g_state.units[g_enemy_idx].team != TEAM_ENEMY)) {
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	a, (hl)
	or	a, a
	jr	z, 00110$
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	ld	d, (hl)
	dec	d
	jr	z, 00111$
00110$:
;src/main.c:684: g_enemy_idx++;
	ld	hl, #_g_enemy_idx
	inc	(hl)
	jr	00109$
00111$:
;src/main.c:686: if (g_enemy_idx >= MAX_UNITS) {
	bit	0, e
	jp	nz, 00119$
;src/main.c:688: g_enemy_phase = 0;
	xor	a, a
	ld	(#_g_enemy_phase), a
;src/main.c:689: if (g_state.turn < 99) g_state.turn++;
	ld	a, (#(_g_state + 153) + 0)
	cp	a, #0x63
	jr	nc, 00113$
	inc	a
	ld	(#(_g_state + 153)), a
00113$:
;src/main.c:690: if (g_hard_mode && g_state.turn > STAGES[g_stage_idx].max_turns) {
	ld	a, (_g_hard_mode+0)
	or	a, a
	jr	z, 00291$
	ld	hl, #(_g_state + 153)
	ld	c, (hl)
	ld	a, (#_g_stage_idx + 0)
	ld	e, a
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #_STAGES
	add	hl, de
	inc	hl
	ld	a, (hl)
	sub	a, c
	jr	nc, 00291$
;src/main.c:691: g_state.status = STATUS_DEFEAT;
	ld	hl, #_g_state + 154
;src/main.c:692: psg_set_bgm(BGM_NONE);
	ld	a,#0x02
	ld	(hl),a
	call	_psg_set_bgm
;src/main.c:693: psg_play_sfx(SFX_FAIL);
	ld	a, #0x09
	call	_psg_play_sfx
;src/main.c:694: g_msg1 = "TIME UP! (HARD MODE)";
	ld	hl, #___str_37
	ld	(_g_msg1), hl
;src/main.c:695: g_msg2 = "PRESS ESC -> RESET";
	ld	hl, #___str_38
	ld	(_g_msg2), hl
;src/main.c:696: g_msg3 = "";
	ld	hl, #___str_39
	ld	(_g_msg3), hl
;src/main.c:697: return 1;
	ld	a, #0x01
	jp	00198$
;src/main.c:699: for (i = 0; i < MAX_UNITS; i++) {
00291$:
	ld	c, #0x00
00193$:
;src/main.c:700: g_state.units[i].acted = 0;
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	d, a
	ld	hl, #0x0005
	add	hl, de
	ld	(hl), #0x00
;src/main.c:701: g_state.units[i].swapped = 0;
	ld	hl, #0x0006
	add	hl, de
	ld	(hl), #0x00
;src/main.c:699: for (i = 0; i < MAX_UNITS; i++) {
	inc	c
	ld	a, c
	sub	a, #0x0c
	jr	c, 00193$
;src/main.c:703: focus_leader(TEAM_ALLY);
	xor	a, a
	call	_focus_leader
;src/main.c:704: show_turn_banner(" PLAYER TURN START! ", player_bgm_for_stage());
	call	_player_bgm_for_stage
	ld	b, a
	push	bc
	inc	sp
	ld	hl, #___str_40
	call	_show_turn_banner
;src/main.c:705: g_msg1 = "PLAYER TURN!";
	ld	hl, #___str_41
	ld	(_g_msg1), hl
;src/main.c:706: g_msg2 = (g_state.turn <= STAGES[g_stage_idx].max_turns)
	ld	hl, #(_g_state + 153)
	ld	c, (hl)
	ld	a, (#_g_stage_idx + 0)
	ld	e, a
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #_STAGES
	add	hl, de
	inc	hl
	ld	a, (hl)
	sub	a, c
	jr	c, 00200$
;src/main.c:708: : "OVER PAR - KEEP GOING!";
	ld	hl, #___str_42+0
	jr	00201$
00200$:
	ld	hl, #___str_43+0
00201$:
	ld	(_g_msg2), hl
;src/main.c:709: g_msg3 = "";
	ld	hl, #___str_39
	ld	(_g_msg3), hl
;src/main.c:710: return 1;
	ld	a, #0x01
	jp	00198$
00119$:
;src/main.c:713: g_cur_x = g_state.units[g_enemy_idx].x;
	ld	c, -2 (ix)
	ld	b, -1 (ix)
	inc	bc
	inc	bc
	ld	a, (bc)
	ld	(#_g_cur_x), a
;src/main.c:714: g_cur_y = g_state.units[g_enemy_idx].y;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	(#_g_cur_y), a
;src/main.c:715: psg_play_sfx(SFX_CURSOR);
	ld	a, #0x01
	call	_psg_play_sfx
;src/main.c:717: uint8_t et = g_state.units[g_enemy_idx].type;
	ld	a, (_g_enemy_idx+0)
	add	a, a
	add	a, a
	add	a, a
	ld	e, a
	ld	hl, #(_g_state + 57)
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
;src/main.c:718: if (et == U_GUARDIAN) g_msg1 = "REAPER IS THINKING...";
	cp	a, #0x09
	jr	nz, 00127$
	ld	hl, #___str_44
	ld	(_g_msg1), hl
	jr	00128$
00127$:
;src/main.c:719: else if (et == U_GHOST) g_msg1 = "GHOST IS THINKING...";
	cp	a, #0x0a
	jr	nz, 00124$
	ld	hl, #___str_45
	ld	(_g_msg1), hl
	jr	00128$
00124$:
;src/main.c:720: else if (et == U_GARGOYLE) g_msg1 = "GARGOYLE IS THINKING...";
	cp	a, #0x0b
	jr	nz, 00121$
	ld	hl, #___str_46
	ld	(_g_msg1), hl
	jr	00128$
00121$:
;src/main.c:721: else g_msg1 = "GOBLIN IS THINKING...";
	ld	hl, #___str_47
	ld	(_g_msg1), hl
00128$:
;src/main.c:722: g_msg2 = "";
	ld	hl, #___str_39
	ld	(_g_msg2), hl
;src/main.c:724: g_enemy_phase = 2;
	ld	hl, #_g_enemy_phase
	ld	(hl), #0x02
;src/main.c:725: g_enemy_timer = 38;
	ld	hl, #_g_enemy_timer
	ld	(hl), #0x26
;src/main.c:726: return 1;
	ld	a, #0x01
	jp	00198$
00130$:
;src/main.c:731: Unit *e = &g_state.units[g_enemy_idx];
	ld	a, (_g_enemy_idx+0)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	-13 (ix), c
	ld	-12 (ix), a
;src/main.c:733: int8_t best_a = -1;
	ld	-11 (ix), #0xff
;src/main.c:734: uint8_t best_d = 255;
	ld	-1 (ix), #0xff
;src/main.c:736: for (j = 0; j < MAX_UNITS; j++) {
	ld	l, -13 (ix)
	ld	h, -12 (ix)
	inc	hl
	inc	hl
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (hl)
	ld	-5 (ix), a
	ld	de, #0x0003
	ld	l, -13 (ix)
	ld	h, -12 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	-4 (ix), #0x00
00195$:
;src/main.c:737: Unit *a = &g_state.units[j];
	ld	a, -4 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
;src/main.c:739: if (a->type == U_NONE || a->team != TEAM_ALLY) continue;
	ld	-9 (ix), c
	ld	-8 (ix), a
	ld	l, c
	ld	h, a
	ld	a, (hl)
	or	a, a
	jr	z, 00137$
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	ld	a, (hl)
	or	a, a
	jr	nz, 00137$
;src/main.c:740: d = (uint8_t)((a->x > e->x ? a->x - e->x : e->x - a->x) +
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	ld	c, (hl)
	ld	a, -5 (ix)
	sub	a, c
	jr	nc, 00202$
	ld	a, c
	sub	a, -5 (ix)
	ld	-10 (ix), a
	jr	00203$
00202$:
	ld	a, -5 (ix)
	sub	a, c
	ld	-10 (ix), a
00203$:
;src/main.c:741: (a->y > e->y ? a->y - e->y : e->y - a->y));
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	-9 (ix), a
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	a, (hl)
	ld	-8 (ix), a
	sub	a, -9 (ix)
	jr	nc, 00204$
	ld	a, -9 (ix)
	sub	a, -8 (ix)
	jr	00205$
00204$:
	ld	a, -8 (ix)
	sub	a, -9 (ix)
00205$:
	add	a, -10 (ix)
;src/main.c:742: if (d < best_d) { best_d = d; best_a = (int8_t)j; }
	ld	c, a
	sub	a, -1 (ix)
	jr	nc, 00137$
	ld	-1 (ix), c
	ld	a, -4 (ix)
	ld	-11 (ix), a
00137$:
;src/main.c:736: for (j = 0; j < MAX_UNITS; j++) {
	inc	-4 (ix)
	ld	a, -4 (ix)
	sub	a, #0x0c
	jp	c, 00195$
;src/main.c:745: if (best_a >= 0) {
	bit	7, -11 (ix)
	jp	nz, 00192$
;src/main.c:747: Unit *tgt = &g_state.units[best_a];
	ld	a, -11 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	iy, #(_g_state + 57)
	ld	e, a
	ld	d, #0x00
	add	iy, de
;src/main.c:746: if (best_d == 1) {
	ld	a, -1 (ix)
	dec	a
	jp	nz, 00189$
;src/main.c:747: Unit *tgt = &g_state.units[best_a];
	push	iy
	pop	bc
;src/main.c:748: g_cur_x = tgt->x;
	ld	e, c
	ld	d, b
	inc	de
	inc	de
	ld	a, (de)
	ld	(#_g_cur_x), a
;src/main.c:749: g_cur_y = tgt->y;
	ld	l, c
	ld	h, b
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	(#_g_cur_y), a
;src/main.c:750: if (tgt->evolved && !g_hard_mode) {
	ld	hl, #0x0004
	add	hl, bc
	ex	de, hl
	ld	a, (de)
;src/main.c:751: if (tgt->type == U_FENRIR) tgt->type = U_WOLF;
;src/main.c:750: if (tgt->evolved && !g_hard_mode) {
	or	a, a
	jr	z, 00150$
	ld	a, (_g_hard_mode+0)
	or	a, a
	jr	nz, 00150$
;src/main.c:751: if (tgt->type == U_FENRIR) tgt->type = U_WOLF;
	ld	a, (bc)
	cp	a, #0x05
	jr	nz, 00145$
	ld	a, #0x02
	ld	(bc), a
	jr	00146$
00145$:
;src/main.c:752: else if (tgt->type == U_PEGASUS) tgt->type = U_GRIFFON;
	cp	a, #0x06
	jr	nz, 00142$
	ld	a, #0x03
	ld	(bc), a
	jr	00146$
00142$:
;src/main.c:753: else if (tgt->type == U_HYDRA) tgt->type = U_BASILISK;
	cp	a, #0x07
	jr	nz, 00146$
	ld	a, #0x04
	ld	(bc), a
00146$:
;src/main.c:754: tgt->evolved = 0;
	xor	a, a
	ld	(de), a
;src/main.c:755: psg_play_sfx(SFX_GUARD);
	ld	a, #0x07
	call	_psg_play_sfx
;src/main.c:756: g_msg1 = "BEAST DEVOLVED!";
	ld	hl, #___str_48
	ld	(_g_msg1), hl
;src/main.c:757: g_msg2 = "RETURNED TO NORMAL FORM.";
	ld	hl, #___str_49
	ld	(_g_msg2), hl
	jp	00192$
00150$:
;src/main.c:759: tgt->type = U_NONE;
	xor	a, a
	ld	(bc), a
;src/main.c:760: psg_play_sfx(SFX_ALLY_DOWN);
	ld	a, #0x0a
	call	_psg_play_sfx
;src/main.c:761: check_victory_defeat();
	call	_check_victory_defeat
;src/main.c:762: if (g_state.status == STATUS_DEFEAT) {
	ld	a, (#_g_state + 154)
	cp	a, #0x02
	jr	nz, 00148$
;src/main.c:763: g_enemy_phase = 0;
	xor	a, a
	ld	(#_g_enemy_phase), a
;src/main.c:764: psg_set_bgm(BGM_NONE);
	ld	a, #0x02
	call	_psg_set_bgm
;src/main.c:765: g_msg1 = "NOVA FELL! TRY AGAIN.";
	ld	hl, #___str_50
	ld	(_g_msg1), hl
;src/main.c:766: g_msg2 = "PRESS ESC -> RESET";
	ld	hl, #___str_38
	ld	(_g_msg2), hl
;src/main.c:767: return 1;
	ld	a, #0x01
	jp	00198$
00148$:
;src/main.c:769: g_msg1 = "ALLY WAS DEFEATED!";
	ld	hl, #___str_51+0
	ld	(_g_msg1), hl
;src/main.c:770: g_msg2 = "WATCH OUT FOR FOES!";
	ld	hl, #___str_52+0
	ld	(_g_msg2), hl
	jp	00192$
00189$:
;src/main.c:772: } else if (e->type == U_GUARDIAN) {
	pop	hl
	pop	bc
	push	bc
	push	hl
	ld	a, (bc)
	cp	a, #0x09
	jr	nz, 00186$
;src/main.c:773: g_msg1 = "REAPER HOLDS POSITION.";
	ld	hl, #___str_53
	ld	(_g_msg1), hl
;src/main.c:774: g_msg2 = "";
	ld	hl, #___str_39
	ld	(_g_msg2), hl
	jp	00192$
00186$:
;src/main.c:777: int8_t bx = e->x, by = e->y;
	ld	l, -7 (ix)
	ld	-13 (ix), l
	ld	l, -6 (ix)
	ld	-12 (ix), l
	ld	e, -5 (ix)
	ld	-11 (ix), e
	ld	l, -3 (ix)
	ld	-10 (ix), l
	ld	l, -2 (ix)
	ld	-9 (ix), l
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	push	af
	ld	a, (hl)
	ld	-8 (ix), a
	pop	af
	ld	l, -8 (ix)
	ld	-7 (ix), l
;src/main.c:778: uint8_t tx = g_state.units[best_a].x;
	push	iy
	pop	hl
	inc	hl
	inc	hl
	push	af
	ld	a, (hl)
	ld	-6 (ix), a
;src/main.c:779: uint8_t ty = g_state.units[best_a].y;
	ld	a, 3 (iy)
	ld	-5 (ix), a
	pop	af
;src/main.c:780: uint8_t bd = best_d, d;
	ld	l, -1 (ix)
	ld	-2 (ix), l
;src/main.c:781: if (e->type == U_GARGOYLE) {
	cp	a, #0x0b
	jp	nz, 00163$
;src/main.c:782: int8_t best_g = -1;
	ld	-4 (ix), #0xff
;src/main.c:783: uint8_t best_gd = 255;
	ld	-3 (ix), #0xff
;src/main.c:784: for (j = 0; j < MAX_UNITS; j++) {
	ld	d, #0x00
00196$:
;src/main.c:785: Unit *gu = &g_state.units[j];
	ld	a, d
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	l, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	-15 (ix), l
	ld	-14 (ix), a
;src/main.c:787: if (gu->type != U_GUARDIAN) continue;
	pop	hl
	push	hl
	ld	a, (hl)
	cp	a, #0x09
	jr	nz, 00157$
;src/main.c:788: gd = (uint8_t)((gu->x > e->x ? gu->x - e->x : e->x - gu->x) +
	pop	hl
	push	hl
	inc	hl
	inc	hl
	ld	l, (hl)
	ld	a, e
	sub	a, l
	jr	nc, 00206$
	ld	a, l
	sub	a, e
	ld	-2 (ix), a
	jr	00207$
00206$:
	ld	a, e
	sub	a, l
	ld	-2 (ix), a
00207$:
;src/main.c:789: (gu->y > e->y ? gu->y - e->y : e->y - gu->y));
	pop	hl
	push	hl
	inc	hl
	inc	hl
	inc	hl
	ld	l, (hl)
	ld	a, -8 (ix)
	sub	a, l
	jr	nc, 00208$
	ld	a, l
	sub	a, -8 (ix)
	ld	-1 (ix), a
	jr	00209$
00208$:
	ld	a, -8 (ix)
	sub	a, l
	ld	-1 (ix), a
00209$:
	ld	a, -1 (ix)
	add	a, -2 (ix)
;src/main.c:790: if (gd < best_gd) { best_gd = gd; best_g = (int8_t)j; }
	ld	l, a
	sub	a, -3 (ix)
	jr	nc, 00157$
	ld	-3 (ix), l
	ld	-4 (ix), d
00157$:
;src/main.c:784: for (j = 0; j < MAX_UNITS; j++) {
	inc	d
	ld	a, d
	sub	a, #0x0c
	jr	c, 00196$
;src/main.c:792: if (best_g >= 0) {
	bit	7, -4 (ix)
	jr	nz, 00160$
;src/main.c:793: tx = (g_state.units[best_g].x > 0) ? (uint8_t)(g_state.units[best_g].x - 1) : g_state.units[best_g].x;
	ld	a, -4 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	-2 (ix), a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	-1 (ix), a
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	or	a, a
	jr	z, 00210$
	dec	a
	jr	00211$
00210$:
	xor	a, a
00211$:
	ld	-6 (ix), a
;src/main.c:794: ty = g_state.units[best_g].y;
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	-5 (ix), a
;src/main.c:795: bd = (uint8_t)((tx > e->x ? tx - e->x : e->x - tx) +
	ld	a, e
	sub	a, -6 (ix)
	jr	nc, 00212$
	ld	a, -6 (ix)
	sub	a, e
	ld	e, a
	jr	00213$
00212$:
	ld	a, e
	sub	a, -6 (ix)
	ld	e, a
00213$:
;src/main.c:796: (ty > e->y ? ty - e->y : e->y - ty));
	ld	a, -8 (ix)
	sub	a, -5 (ix)
	jr	nc, 00214$
	ld	a, -5 (ix)
	sub	a, -8 (ix)
	ld	d, a
	jr	00215$
00214$:
	ld	a, -8 (ix)
	sub	a, -5 (ix)
	ld	d, a
00215$:
	ld	a, d
	add	a, e
	ld	-2 (ix), a
	jr	00163$
00160$:
;src/main.c:798: bd = 0;
	ld	-2 (ix), #0x00
00163$:
;src/main.c:801: if (bd > 0) {
	ld	a, -2 (ix)
	or	a, a
	jp	z, 00180$
;src/main.c:802: for (d = 0; d < 4; d++) {
	ld	-1 (ix), #0x00
00197$:
;src/main.c:803: int8_t nx = (int8_t)e->x + dirs[d][0];
	pop	de
	pop	hl
	push	hl
	push	de
	ld	l, (hl)
	ld	e, -1 (ix)
	ld	d, #0x00
	ex	de, hl
	add	hl, hl
	ex	de, hl
	ld	iy, #_step_enemy_phase_dirs_70000_302
	add	iy, de
	ld	a, (iy)
	add	a, l
	ld	-4 (ix), a
;src/main.c:804: int8_t ny = (int8_t)e->y + dirs[d][1];
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	ld	a,1 (iy)
	add	a,(hl)
	ld	e, a
;src/main.c:806: if (nx < 0 || nx >= GRID_W || ny < 0 || ny >= GRID_H) continue;
	bit	7, -4 (ix)
	jp	nz, 00177$
	ld	a, -4 (ix)
	xor	a, #0x80
	sub	a, #0x89
	jp	nc, 00177$
	bit	7, e
	jp	nz, 00177$
	ld	a, e
	xor	a, #0x80
	sub	a, #0x85
	jp	nc, 00177$
;src/main.c:807: if (e->type != U_GHOST && (is_wall(g_state.map[ny][nx]) || g_state.map[ny][nx] == 'O')) continue;
	ld	a, (bc)
	cp	a, #0x0a
	jr	z, 00170$
	push	de
	ld	a, e
	add	a, a
	add	a, a
	add	a, a
	add	a, e
	pop	de
	ld	d, a
	add	a,#<(_g_state)
	ld	l, a
	ld	a, #>(_g_state)
	adc	a, #0x00
	ld	h, a
	ld	a, l
	add	a, -4 (ix)
	ld	l, a
	jr	nc, 00717$
	inc	h
00717$:
	ld	a, (hl)
	push	bc
	push	de
	call	_is_wall
	pop	de
	pop	bc
	or	a, a
	jr	nz, 00177$
	ld	a, #<(_g_state)
	add	a, d
	ld	d, a
	ld	a, #>(_g_state)
	adc	a, #0x00
	ld	h, a
	ld	a, d
	add	a, -4 (ix)
	ld	l, a
	jr	nc, 00718$
	inc	h
00718$:
	ld	a, (hl)
	cp	a, #0x4f
	jr	z, 00177$
00170$:
;src/main.c:808: if (find_unit_at((uint8_t)nx, (uint8_t)ny) >= 0) continue;
	ld	l, e
	ld	a, -4 (ix)
	push	bc
	push	de
	call	_find_unit_at
	ld	l, a
	pop	de
	pop	bc
	bit	7, l
	jr	z, 00177$
;src/main.c:809: nd = (uint8_t)((tx > nx ? tx - nx : nx - tx) +
	ld	l, -6 (ix)
	ld	a, -4 (ix)
	ld	d, -6 (ix)
	sub	a, l
	jr	nc, 00216$
	ld	a, d
	sub	a, -4 (ix)
	ld	-3 (ix), a
	jr	00217$
00216$:
	ld	a, -4 (ix)
	sub	a, d
	ld	-3 (ix), a
00217$:
;src/main.c:810: (ty > ny ? ty - ny : ny - ty));
	ld	d, -5 (ix)
	ld	h, e
	ld	l, -5 (ix)
	ld	a, h
	sub	a, d
	jr	nc, 00218$
	ld	a, l
	sub	a, e
	jr	00219$
00218$:
	ld	a, e
	sub	a, l
00219$:
	add	a, -3 (ix)
;src/main.c:811: if (nd < bd) { bd = nd; bx = nx; by = ny; }
	ld	d, a
	sub	a, -2 (ix)
	jr	nc, 00177$
	ld	-2 (ix), d
	ld	a, -4 (ix)
	ld	-11 (ix), a
	ld	-7 (ix), e
00177$:
;src/main.c:802: for (d = 0; d < 4; d++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jp	c, 00197$
00180$:
;src/main.c:814: if (bx != e->x || by != e->y) {
	ld	a, -11 (ix)
	ld	e, a
	rlca
	sbc	a, a
	ld	d, a
	ld	l, -13 (ix)
	ld	h, -12 (ix)
	ld	l, (hl)
	xor	a, a
	ld	h, a
	sbc	hl, de
	jr	nz, 00181$
	ld	a, -7 (ix)
	ld	e, a
	rlca
	sbc	a, a
	ld	d, a
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	ld	l, (hl)
	xor	a, a
	ld	h, a
	sbc	hl, de
	jr	z, 00182$
00181$:
;src/main.c:815: psg_play_sfx(SFX_MOVE);
	push	bc
	ld	a, #0x03
	call	_psg_play_sfx
	pop	bc
;src/main.c:816: e->x = (uint8_t)bx;
	ld	a, -11 (ix)
	pop	de
	pop	hl
	push	hl
	push	de
	ld	(hl), a
;src/main.c:817: e->y = (uint8_t)by;
	ld	a, -7 (ix)
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	ld	(hl), a
;src/main.c:818: g_cur_x = e->x;
	pop	de
	pop	hl
	push	hl
	push	de
	ld	a, (hl)
	ld	(#_g_cur_x), a
;src/main.c:819: g_cur_y = e->y;
	ld	l, -10 (ix)
	ld	h, -9 (ix)
	ld	a, (hl)
	ld	(#_g_cur_y), a
;src/main.c:820: g_msg1 = (e->type == U_GARGOYLE) ? "GARGOYLE GUARDS BOSS!" : "ENEMY ADVANCED!";
	ld	a, (bc)
	cp	a, #0x0b
	jr	nz, 00220$
	ld	hl, #___str_54+0
	jr	00221$
00220$:
	ld	hl, #___str_55+0
00221$:
	ld	(_g_msg1), hl
;src/main.c:821: g_msg2 = "";
	ld	hl, #___str_39+0
	ld	(_g_msg2), hl
	jr	00192$
00182$:
;src/main.c:823: g_msg1 = "ENEMY HELD POSITION.";
	ld	hl, #___str_56
	ld	(_g_msg1), hl
;src/main.c:824: g_msg2 = "";
	ld	hl, #___str_39
	ld	(_g_msg2), hl
00192$:
;src/main.c:830: g_enemy_phase = 3;
	ld	hl, #_g_enemy_phase
	ld	(hl), #0x03
;src/main.c:831: g_enemy_timer = 45;
	ld	hl, #_g_enemy_timer
	ld	(hl), #0x2d
;src/main.c:832: return 1;
	ld	a, #0x01
00198$:
;src/main.c:833: }
	ld	sp, ix
	pop	ix
	ret
_step_enemy_phase_dirs_70000_302:
	.db #0xff	; -1
	.db #0x00	;  0
	.db #0x00	;  0
	.db #0x01	;  1
	.db #0x00	;  0
	.db #0xff	; -1
	.db #0x01	;  1
	.db #0x00	;  0
___str_37:
	.ascii "TIME UP! (HARD MODE)"
	.db 0x00
___str_38:
	.ascii "PRESS ESC -> RESET"
	.db 0x00
___str_39:
	.db 0x00
___str_40:
	.ascii " PLAYER TURN START! "
	.db 0x00
___str_41:
	.ascii "PLAYER TURN!"
	.db 0x00
___str_42:
	.ascii "SELECT AN ALLY UNIT"
	.db 0x00
___str_43:
	.ascii "OVER PAR - KEEP GOING!"
	.db 0x00
___str_44:
	.ascii "REAPER IS THINKING..."
	.db 0x00
___str_45:
	.ascii "GHOST IS THINKING..."
	.db 0x00
___str_46:
	.ascii "GARGOYLE IS THINKING..."
	.db 0x00
___str_47:
	.ascii "GOBLIN IS THINKING..."
	.db 0x00
___str_48:
	.ascii "BEAST DEVOLVED!"
	.db 0x00
___str_49:
	.ascii "RETURNED TO NORMAL FORM."
	.db 0x00
___str_50:
	.ascii "NOVA FELL! TRY AGAIN."
	.db 0x00
___str_51:
	.ascii "ALLY WAS DEFEATED!"
	.db 0x00
___str_52:
	.ascii "WATCH OUT FOR FOES!"
	.db 0x00
___str_53:
	.ascii "REAPER HOLDS POSITION."
	.db 0x00
___str_54:
	.ascii "GARGOYLE GUARDS BOSS!"
	.db 0x00
___str_55:
	.ascii "ENEMY ADVANCED!"
	.db 0x00
___str_56:
	.ascii "ENEMY HELD POSITION."
	.db 0x00
;src/main.c:835: static void load_stage(uint8_t idx) {
;	---------------------------------
; Function load_stage
; ---------------------------------
_load_stage:
	call	___sdcc_enter_ix
	ld	hl, #-12
	add	hl, sp
	ld	sp, hl
	ld	c, a
;src/main.c:836: const StageDef *st = &STAGES[idx];
	ld	de, #_STAGES+0
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	ex	(sp), hl
;src/main.c:838: g_stage_idx = idx;
	ld	hl, #_g_stage_idx
;src/main.c:839: apply_enemy_region_colors(idx);
	ld	a,c
	ld	(hl),a
	call	_apply_enemy_region_colors
;src/main.c:840: g_enemy_phase = 0;
;src/main.c:841: g_combat_pause = 0;
	xor	a, a
	ld	(#_g_enemy_phase), a
	ld	(#_g_combat_pause), a
;src/main.c:842: show_turn_banner(" PLAYER TURN START! ", player_bgm_for_stage());
	call	_player_bgm_for_stage
	ld	b, a
	push	bc
	inc	sp
	ld	hl, #___str_57
	call	_show_turn_banner
;src/main.c:843: g_sel_idx = -1;
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
;src/main.c:844: g_mode_swap = 0;
	xor	a, a
	ld	(#_g_mode_swap), a
;src/main.c:845: clear_highlights();
	call	_clear_highlights
;src/main.c:847: for (y = 0; y < GRID_H; y++)
	ld	bc, #_g_state
	ld	de, #0x0004
	pop	hl
	push	hl
	add	hl, de
	ld	-10 (ix), l
	ld	-9 (ix), h
	ld	-2 (ix), #0x00
;src/main.c:848: for (x = 0; x < GRID_W; x++)
00142$:
	ld	a, -2 (ix)
	ld	e, a
	add	a, a
	add	a, a
	add	a, a
	add	a, e
	add	a, c
	ld	e, a
	ld	a, #0x00
	adc	a, b
	ld	d, a
	ld	a, -2 (ix)
	add	a, a
	add	a, -10 (ix)
	ld	-8 (ix), a
	ld	a, #0x00
	adc	a, -9 (ix)
	ld	-7 (ix), a
	ld	-1 (ix), #0x00
00110$:
;src/main.c:849: g_state.map[y][x] = (uint8_t)st->map_rows[y][x];
	ld	a, e
	add	a, -1 (ix)
	ld	-6 (ix), a
	ld	a, d
	adc	a, #0x00
	ld	-5 (ix), a
	ld	l, -8 (ix)
	ld	h, -7 (ix)
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
	ld	a, (hl)
	ld	-3 (ix), a
	ld	a, -4 (ix)
	add	a, -1 (ix)
	ld	l, a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	h, a
	ld	a, (hl)
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), a
;src/main.c:848: for (x = 0; x < GRID_W; x++)
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x09
	jr	c, 00110$
;src/main.c:847: for (y = 0; y < GRID_H; y++)
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x05
	jr	c, 00142$
;src/main.c:851: for (i = 0; i < MAX_ORBS; i++) {
	ld	de, #0x000f
	pop	hl
	push	hl
	add	hl, de
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	de, #0x000e
	pop	hl
	push	hl
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	-1 (ix), #0x00
00114$:
;src/main.c:852: g_state.orb_active[i] = (i < st->orb_count) ? 1 : 0;
	ld	a, #<((_g_state + 53))
	add	a, -1 (ix)
	ld	-3 (ix), a
	ld	a, #>((_g_state + 53))
	adc	a, #0x00
	ld	-2 (ix), a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a,-1 (ix)
	sub	a,(hl)
	jr	nc, 00120$
	ld	a, #0x01
	jr	00121$
00120$:
	xor	a, a
00121$:
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), a
;src/main.c:853: if (i < st->orb_count) {
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	ld	a,-1 (ix)
	sub	a,(hl)
	jr	nc, 00115$
;src/main.c:854: g_state.orb_x[i] = st->orb_xy[i][0];
	ld	a, #<((_g_state + 45))
	add	a, -1 (ix)
	ld	c, a
	ld	a, #>((_g_state + 45))
	adc	a, #0x00
	ld	b, a
	ld	a, -1 (ix)
	add	a, a
	add	a, -7 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -6 (ix)
	ld	h, a
	ld	a, (hl)
	ld	(bc), a
;src/main.c:855: g_state.orb_y[i] = st->orb_xy[i][1];
	ld	a, #<((_g_state + 49))
	add	a, -1 (ix)
	inc	hl
	ld	c, a
	ld	a, #>((_g_state + 49))
	adc	a, #0x00
	ld	b, a
	ld	a, (hl)
	ld	(bc), a
00115$:
;src/main.c:851: for (i = 0; i < MAX_ORBS; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x04
	jr	c, 00114$
;src/main.c:858: for (i = 0; i < MAX_UNITS; i++) {
	ld	de, #0x0018
	pop	hl
	push	hl
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, -12 (ix)
	ld	-3 (ix), a
	ld	a, -11 (ix)
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
00116$:
;src/main.c:859: if (i < st->unit_count) {
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	de, #0x0017
	add	hl, de
	ld	c, (hl)
;src/main.c:860: g_state.units[i].type = st->unit_init[i][0];
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-6 (ix), a
;src/main.c:859: if (i < st->unit_count) {
	ld	a, -1 (ix)
	sub	a, c
	jp	nc, 00107$
;src/main.c:860: g_state.units[i].type = st->unit_init[i][0];
	ld	a, -6 (ix)
	add	a, #<((_g_state + 57))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	b, a
	ld	e, c
	ld	d, b
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, -5 (ix)
	ld	-9 (ix), a
	ld	a, #0x00
	adc	a, -4 (ix)
	ld	-8 (ix), a
	push	iy
	ex	(sp), hl
	ld	l, -9 (ix)
	ex	(sp), hl
	ex	(sp), hl
	ld	h, -8 (ix)
	ex	(sp), hl
	pop	iy
	ld	a, (iy)
	ld	(de), a
;src/main.c:861: g_state.units[i].team = st->unit_init[i][1];
	ld	e, c
	ld	d, b
	inc	de
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	ld	a, (hl)
	ld	(de), a
;src/main.c:862: g_state.units[i].x    = st->unit_init[i][2];
	ld	hl, #0x0002
	add	hl, bc
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), a
;src/main.c:863: g_state.units[i].y    = st->unit_init[i][3];
	ld	hl, #0x0003
	add	hl, bc
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), a
;src/main.c:864: g_state.units[i].evolved = (st->unit_init[i][0] >= U_FENRIR && st->unit_init[i][0] <= U_HYDRA) ? 1 : 0;
	ld	hl, #0x0004
	add	hl, bc
	ld	a, (iy)
	cp	a, #0x05
	jr	c, 00122$
	cp	a, #0x08
	jr	nc, 00122$
	ld	a, #0x01
	jr	00123$
00122$:
	xor	a, a
00123$:
	ld	(hl), a
;src/main.c:865: g_state.units[i].acted   = 0;
	ld	hl, #0x0005
	add	hl, bc
	ld	(hl), #0x00
;src/main.c:866: g_state.units[i].swapped = 0;
	ld	hl, #0x0006
	add	hl, bc
	ld	(hl), #0x00
;src/main.c:867: g_state.units[i].dir     = (g_state.units[i].team == TEAM_ALLY) ? 1 : -1;
	ld	hl, #0x0007
	add	hl, bc
	ld	-7 (ix), l
	ld	-6 (ix), h
	ld	a, (de)
	or	a, a
	ld	a, #0x01
	jr	z, 00128$
	ld	a, #0xff
00128$:
	ld	l, -7 (ix)
	ld	h, -6 (ix)
	ld	(hl), a
	jr	00117$
00107$:
;src/main.c:869: g_state.units[i].type = U_NONE;
	ld	l, -6 (ix)
	ld	h, #0x00
	ld	de, #(_g_state + 57)
	add	hl, de
	ld	(hl), #0x00
00117$:
;src/main.c:858: for (i = 0; i < MAX_UNITS; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x0c
	jp	c, 00116$
;src/main.c:872: g_state.turn = 1;
	ld	hl, #_g_state + 153
	ld	(hl), #0x01
;src/main.c:873: g_state.status = STATUS_PLAYING;
	ld	hl, #_g_state + 154
	ld	(hl), #0x00
;src/main.c:874: g_cur_x = 0;
	xor	a, a
	ld	(#_g_cur_x), a
;src/main.c:875: g_cur_y = 2;
	ld	hl, #_g_cur_y
	ld	(hl), #0x02
;src/main.c:876: focus_leader(TEAM_ALLY);
	xor	a, a
	call	_focus_leader
;src/main.c:877: g_msg1 = "SELECT AN ALLY UNIT";
	ld	hl, #___str_58
	ld	(_g_msg1), hl
;src/main.c:878: g_msg2 = "TO MOVE OR ATTACK.";
	ld	hl, #___str_59
	ld	(_g_msg2), hl
;src/main.c:879: g_msg3 = "";
	ld	hl, #___str_60
	ld	(_g_msg3), hl
;src/main.c:880: }
	ld	sp, ix
	pop	ix
	ret
___str_57:
	.ascii " PLAYER TURN START! "
	.db 0x00
___str_58:
	.ascii "SELECT AN ALLY UNIT"
	.db 0x00
___str_59:
	.ascii "TO MOVE OR ATTACK."
	.db 0x00
___str_60:
	.db 0x00
;src/main.c:885: static void draw_temple_backdrop(void) {
;	---------------------------------
; Function draw_temple_backdrop
; ---------------------------------
_draw_temple_backdrop:
;src/main.c:889: for (y = 0; y < 24; y++) {
	ld	l, #0x00
;src/main.c:890: for (x = 0; x < 32; x++) {
00117$:
	ld	h, #0x00
00104$:
;src/main.c:891: vdp_put_char(x, y, ' ');
	push	hl
	ld	a, #0x20
	push	af
	inc	sp
	ld	a, h
	call	_vdp_put_char
	pop	hl
;src/main.c:890: for (x = 0; x < 32; x++) {
	inc	h
	ld	a, h
	sub	a, #0x20
	jr	c, 00104$
;src/main.c:889: for (y = 0; y < 24; y++) {
	inc	l
	ld	a, l
	sub	a, #0x18
	jr	c, 00117$
;src/main.c:896: for (y = BOARD_TY; y < BOARD_TY + 15; y++) {
	ld	l, #0x02
00108$:
;src/main.c:897: vdp_put_char(1, y, TILE_BRICK);
	push	hl
	ld	a, #0x8c
	push	af
	inc	sp
	ld	a, #0x01
	call	_vdp_put_char
	pop	hl
;src/main.c:898: vdp_put_char(29, y, TILE_BRICK);
	push	hl
	ld	a, #0x8c
	push	af
	inc	sp
	ld	a, #0x1d
	call	_vdp_put_char
	pop	hl
;src/main.c:896: for (y = BOARD_TY; y < BOARD_TY + 15; y++) {
	inc	l
	ld	a, l
	sub	a, #0x11
	jr	c, 00108$
;src/main.c:902: }
	ret
;src/main.c:904: static void render_board_and_hud(void) {
;	---------------------------------
; Function render_board_and_hud
; ---------------------------------
_render_board_and_hud:
	call	___sdcc_enter_ix
	ld	hl, #-70
	add	hl, sp
	ld	sp, hl
;src/main.c:909: vdp_print(1, 0, "NOVA: ARCADIA RUINS");
	ld	hl, #___str_90
	push	hl
	ld	l, #0x00
	ld	a, #0x01
	call	_vdp_print
;src/main.c:910: buf[0]='S'; buf[1]='T'; buf[2]='A'; buf[3]='G'; buf[4]='E'; buf[5]=' ';
	ld	-70 (ix), #0x53
	ld	-69 (ix), #0x54
	ld	-68 (ix), #0x41
	ld	-67 (ix), #0x47
	ld	-66 (ix), #0x45
	ld	-65 (ix), #0x20
;src/main.c:911: buf[6]=(char)('0' + ((g_stage_idx + 1) / 10));
	ld	a, (_g_stage_idx)
	ld	h, #0x00
	ld	l, a
	inc	hl
	ld	de, #0x000a
	call	__divsint
	ld	a, e
	add	a, #0x30
	ld	-64 (ix), a
;src/main.c:912: buf[7]=(char)('0' + ((g_stage_idx + 1) % 10));
	ld	a, (_g_stage_idx)
	ld	h, #0x00
	ld	l, a
	inc	hl
	ld	de, #0x000a
	call	__modsint
	ld	a, e
	add	a, #0x30
	ld	-63 (ix), a
;src/main.c:913: buf[8]=0;
	ld	-62 (ix), #0x00
;src/main.c:914: vdp_print(22, 0, buf);
	ld	hl, #0
	add	hl, sp
	push	hl
	ld	l, #0x00
	ld	a, #0x16
	call	_vdp_print
;src/main.c:917: if (g_state.status == STATUS_VICTORY) vdp_print(1, 1, "STAGE CLEAR!");
	ld	hl, #(_g_state + 154)
	ld	c, (hl)
	ld	a, c
	dec	a
	jr	nz, 00108$
	ld	hl, #___str_91
	push	hl
	ld	a,#0x01
	ld	l,a
	call	_vdp_print
	jr	00109$
00108$:
;src/main.c:918: else if (g_state.status == STATUS_DEFEAT) vdp_print(1, 1, "GAME OVER!  ");
	ld	a, c
	sub	a, #0x02
	jr	nz, 00105$
	ld	hl, #___str_92
	push	hl
	ld	a,#0x01
	ld	l,a
	call	_vdp_print
	jr	00109$
00105$:
;src/main.c:919: else if (g_enemy_phase) vdp_print(1, 1, "ENEMY TURN  ");
	ld	a, (_g_enemy_phase+0)
	or	a, a
	jr	z, 00102$
	ld	hl, #___str_93
	push	hl
	ld	a,#0x01
	ld	l,a
	call	_vdp_print
	jr	00109$
00102$:
;src/main.c:920: else vdp_print(1, 1, "PLAYER TURN ");
	ld	hl, #___str_94
	push	hl
	ld	a,#0x01
	ld	l,a
	call	_vdp_print
00109$:
;src/main.c:922: vdp_print(14, 1, g_hard_mode ? "[HARD]  " : "[EASY]  ");
	ld	a, (_g_hard_mode+0)
	or	a, a
	jr	z, 00325$
	ld	bc, #___str_95+0
	jr	00326$
00325$:
	ld	bc, #___str_96+0
00326$:
	push	bc
	ld	l, #0x01
	ld	a, #0x0e
	call	_vdp_print
;src/main.c:924: buf[0]='T'; buf[1]='U'; buf[2]='R'; buf[3]='N';
	ld	-70 (ix), #0x54
	ld	-69 (ix), #0x55
	ld	-68 (ix), #0x52
	ld	-67 (ix), #0x4e
;src/main.c:925: if (g_state.turn >= 10) {
	ld	a, (#(_g_state + 153) + 0)
	cp	a, #0x0a
	jr	c, 00111$
;src/main.c:926: buf[4]=(char)('0' + (g_state.turn / 10));
	ld	l, #0x0a
	call	__divuchar
	ld	a, e
	add	a, #0x30
	ld	-66 (ix), a
;src/main.c:927: buf[5]=(char)('0' + (g_state.turn % 10));
	ld	a, (#(_g_state + 153) + 0)
	ld	l, #0x0a
	call	__moduchar
	ld	a, e
	add	a, #0x30
	ld	-65 (ix), a
	jr	00112$
00111$:
;src/main.c:929: buf[4]=' ';
	ld	-66 (ix), #0x20
;src/main.c:930: buf[5]=(char)('0' + g_state.turn);
	ld	a, (#(_g_state + 153) + 0)
	add	a, #0x30
	ld	-65 (ix), a
00112$:
;src/main.c:932: buf[6]='/';
	ld	-64 (ix), #0x2f
;src/main.c:933: buf[7]=(char)('0' + STAGES[g_stage_idx].max_turns); buf[8]=0;
	ld	bc, #_STAGES+0
	ld	a, (#_g_stage_idx + 0)
	ld	e, a
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	inc	hl
	ld	a, (hl)
	add	a, #0x30
	ld	-63 (ix), a
	ld	-62 (ix), #0x00
;src/main.c:934: vdp_print(22, 1, buf);
	ld	hl, #0
	add	hl, sp
	push	hl
	ld	l, #0x01
	ld	a, #0x16
	call	_vdp_print
;src/main.c:937: for (gy = 0; gy < GRID_H; gy++) {
	ld	-4 (ix), #0x00
;src/main.c:938: for (gx = 0; gx < GRID_W; gx++) {
00531$:
	ld	c, -4 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ex	de, hl
	ld	hl, #_g_atk
	add	hl, de
	ld	-38 (ix), l
	ld	-37 (ix), h
	ld	hl, #_g_reach
	add	hl, de
	ld	-36 (ix), l
	ld	-35 (ix), h
	ld	hl, #_g_swap
	add	hl, de
	ld	-34 (ix), l
	ld	-33 (ix), h
	ld	a, -4 (ix)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	add	a, #<(_g_state)
	ld	-32 (ix), a
	ld	a, #0x00
	adc	a, #>(_g_state)
	ld	-31 (ix), a
	ld	-3 (ix), #0x00
00299$:
;src/main.c:939: uint8_t tx = BOARD_TX + gx * 3;
	ld	a, -3 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, #0x02
	ld	-30 (ix), a
;src/main.c:940: uint8_t ty = BOARD_TY + gy * 3;
	ld	a, -4 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, #0x02
	ld	-29 (ix), a
;src/main.c:941: uint8_t m = g_state.map[gy][gx];
	ld	a, -32 (ix)
	add	a, -3 (ix)
	ld	c, a
	ld	a, -31 (ix)
	adc	a, #0x00
	ld	b, a
	ld	a, (bc)
	ld	-1 (ix), a
;src/main.c:942: uint8_t base_ch = TILE_FLOOR;
	ld	-28 (ix), #0x86
;src/main.c:944: int8_t ui = find_unit_at(gx, gy);
	ld	l, -4 (ix)
	ld	a, -3 (ix)
	call	_find_unit_at
	ld	-2 (ix), a
;src/main.c:945: int8_t oi = find_orb_at(gx, gy);
	ld	l, -4 (ix)
	ld	a, -3 (ix)
	call	_find_orb_at
	ld	-27 (ix), a
;src/main.c:947: if (is_wall(m)) base_ch = TILE_WALL;
	ld	a, -1 (ix)
	call	_is_wall
	or	a, a
	jr	z, 00137$
	ld	-28 (ix), #0x89
	jp	00138$
00137$:
;src/main.c:948: else if (m == 'O') base_ch = TILE_PIT;
	ld	a, -1 (ix)
	sub	a, #0x4f
	jr	nz, 00134$
	ld	-28 (ix), #0x8a
	jp	00138$
00134$:
;src/main.c:949: else if (g_atk[gy][gx]) base_ch = TILE_FLOOR_AK;
	ld	a, -38 (ix)
	add	a, -3 (ix)
	ld	l, a
	ld	a, -37 (ix)
	adc	a, #0x00
	ld	h, a
	ld	a, (hl)
	or	a, a
	jr	z, 00131$
	ld	-28 (ix), #0x88
	jp	00138$
00131$:
;src/main.c:950: else if (g_reach[gy][gx] || (g_mode_swap && g_swap[gy][gx])) base_ch = TILE_FLOOR_HL;
	ld	a, -36 (ix)
	add	a, -3 (ix)
	ld	l, a
	ld	a, -35 (ix)
	adc	a, #0x00
	ld	h, a
	ld	a, (hl)
	or	a, a
	jr	nz, 00125$
	ld	a, (_g_mode_swap+0)
	or	a, a
	jr	z, 00126$
	ld	a, -34 (ix)
	add	a, -3 (ix)
	ld	l, a
	ld	a, -33 (ix)
	adc	a, #0x00
	ld	h, a
	ld	a, (hl)
	or	a, a
	jr	z, 00126$
00125$:
	ld	-28 (ix), #0x87
	jr	00138$
00126$:
;src/main.c:951: else if (!g_hard_mode && g_sel_idx < 0 && !g_enemy_phase && g_state.status == STATUS_PLAYING) {
	ld	a, (_g_hard_mode+0)
	or	a, a
	jr	nz, 00138$
	ld	a, (_g_sel_idx+0)
	bit	7, a
	jr	z, 00138$
	ld	a, (_g_enemy_phase+0)
	or	a, a
	jr	nz, 00138$
	ld	a, (#(_g_state + 154) + 0)
;src/main.c:953: for (k = 0; k < MAX_UNITS; k++) {
	or	a, a
	jr	nz, 00138$
	ld	c, a
00286$:
;src/main.c:954: Unit *eu = &g_state.units[k];
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	d, a
;src/main.c:956: if (eu->type == U_NONE || eu->team != TEAM_ENEMY) continue;
	ld	a, (de)
	or	a, a
	jr	z, 00118$
	ld	l, e
	ld	h, d
	inc	hl
	ld	b, (hl)
	djnz	00118$
;src/main.c:957: d = (uint8_t)((eu->x > gx ? eu->x - gx : gx - eu->x) +
	ld	l, e
	ld	h, d
	inc	hl
	inc	hl
	ld	b, (hl)
	ld	a, -3 (ix)
	sub	a, b
	jr	nc, 00327$
	ld	a, b
	sub	a, -3 (ix)
	ld	b, a
	jr	00328$
00327$:
	ld	a, -3 (ix)
	sub	a, b
	ld	b, a
00328$:
;src/main.c:958: (eu->y > gy ? eu->y - gy : gy - eu->y));
	ld	hl, #3
	add	hl, de
	ld	e, (hl)
	ld	a, -4 (ix)
	sub	a, e
	jr	nc, 00329$
	ld	a, e
	sub	a, -4 (ix)
	jr	00330$
00329$:
	ld	a, -4 (ix)
	sub	a, e
00330$:
	add	a, b
;src/main.c:959: if (d == 1) { base_ch = TILE_FLOOR_AK; break; }
	cp	a, #0x01
	jr	nz, 00118$
	ld	-28 (ix), #0x88
	jr	00138$
00118$:
;src/main.c:953: for (k = 0; k < MAX_UNITS; k++) {
	inc	c
	ld	a, c
	sub	a, #0x0c
	jr	c, 00286$
00138$:
;src/main.c:963: if (ui >= 0) {
	bit	7, -2 (ix)
	jp	nz, 00525$
;src/main.c:964: Unit *u = &g_state.units[ui];
	ld	a, -2 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	b, a
;src/main.c:965: uint8_t bt = 0;
	ld	-2 (ix), #0x00
;src/main.c:966: if (u->type == U_SUMMONER) bt = TILE_NORA;
	ld	a, (bc)
	cp	a, #0x01
	jr	nz, 00169$
	ld	-2 (ix), #0xdf
	jr	00170$
00169$:
;src/main.c:967: else if (u->type == U_GUARDIAN) bt = TILE_GUARDIAN;
	cp	a, #0x09
	jr	nz, 00166$
	ld	-2 (ix), #0xe8
	jr	00170$
00166$:
;src/main.c:968: else if (u->type == U_WOLF) bt = TILE_WOLF;
	cp	a, #0x02
	jr	nz, 00163$
	ld	-2 (ix), #0xa0
	jr	00170$
00163$:
;src/main.c:969: else if (u->type == U_FENRIR) bt = TILE_FENRIR;
	cp	a, #0x05
	jr	nz, 00160$
	ld	-2 (ix), #0xa9
	jr	00170$
00160$:
;src/main.c:970: else if (u->type == U_GRIFFON) bt = TILE_GRIFFON;
	cp	a, #0x03
	jr	nz, 00157$
	ld	-2 (ix), #0xb2
	jr	00170$
00157$:
;src/main.c:971: else if (u->type == U_PEGASUS) bt = TILE_PEGASUS;
	cp	a, #0x06
	jr	nz, 00154$
	ld	-2 (ix), #0xbb
	jr	00170$
00154$:
;src/main.c:972: else if (u->type == U_BASILISK) bt = TILE_BASILISK;
	cp	a, #0x04
	jr	nz, 00151$
	ld	-2 (ix), #0xc4
	jr	00170$
00151$:
;src/main.c:973: else if (u->type == U_HYDRA) bt = TILE_HYDRA;
	cp	a, #0x07
	jr	nz, 00148$
	ld	-2 (ix), #0xcd
	jr	00170$
00148$:
;src/main.c:974: else if (u->type == U_IMP) bt = TILE_IMP;
	cp	a, #0x08
	jr	nz, 00145$
	ld	-2 (ix), #0xd6
	jr	00170$
00145$:
;src/main.c:975: else if (u->type == U_GHOST) bt = TILE_GHOST;
	cp	a, #0x0a
	jr	nz, 00142$
	ld	-2 (ix), #0x0a
	jr	00170$
00142$:
;src/main.c:976: else if (u->type == U_GARGOYLE) bt = TILE_GARGOYLE;
	cp	a, #0x0b
	jr	nz, 00170$
	ld	-2 (ix), #0x13
00170$:
;src/main.c:978: if (bt != 0) {
	ld	a, -2 (ix)
	or	a, a
	jr	z, 00525$
;src/main.c:979: for (dy = 0; dy < 3; dy++) {
	ld	e, #0x00
;src/main.c:980: for (dx = 0; dx < 3; dx++) {
00497$:
	ld	a, e
	add	a, -29 (ix)
	ld	-6 (ix), a
	ld	-1 (ix), #0x00
00287$:
;src/main.c:981: vdp_put_char(tx + dx, ty + dy, (uint8_t)(bt + dy * 3 + dx));
	ld	-5 (ix), e
	push	de
	ld	a, -5 (ix)
	ld	e, a
	add	a, a
	add	a, e
	pop	de
	ld	l, -2 (ix)
	add	a, l
	ld	l, -1 (ix)
	add	a, l
	ld	l, a
	ld	a, -30 (ix)
	add	a, -1 (ix)
	push	bc
	push	de
	ld	h, l
	push	hl
	inc	sp
	ld	l, -6 (ix)
	call	_vdp_put_char
	pop	de
	pop	bc
;src/main.c:980: for (dx = 0; dx < 3; dx++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x03
	jr	c, 00287$
;src/main.c:979: for (dy = 0; dy < 3; dy++) {
	inc	e
	ld	a, e
	sub	a, #0x03
	jr	c, 00497$
;src/main.c:984: if (u->team == TEAM_ALLY && u->acted) {
	ld	l, c
	ld	h, b
	inc	hl
	ld	a, (hl)
	or	a, a
	jp	nz, 00230$
	ld	hl, #5
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jp	z, 00230$
;src/main.c:985: vdp_put_char(tx + 2, ty + 2, TILE_ACTED);
	ld	l, -29 (ix)
	inc	l
	inc	l
	ld	a, -30 (ix)
	add	a, #0x02
	ld	h, #0x91
	push	hl
	inc	sp
	call	_vdp_put_char
;src/main.c:987: continue;
	jp	00230$
;src/main.c:991: for (dy = 0; dy < 3; dy++) {
00525$:
	ld	a, -1 (ix)
	sub	a, #0x23
	ld	a, #0x01
	jr	z, 01310$
	xor	a, a
01310$:
	ld	-26 (ix), a
	ld	a, -1 (ix)
	sub	a, #0x2d
	ld	a, #0x01
	jr	z, 01312$
	xor	a, a
01312$:
	ld	-25 (ix), a
	ld	a, -1 (ix)
	sub	a, #0x4c
	ld	a, #0x01
	jr	z, 01314$
	xor	a, a
01314$:
	ld	-24 (ix), a
	ld	a, -1 (ix)
	sub	a, #0x4a
	ld	a, #0x01
	jr	z, 01316$
	xor	a, a
01316$:
	ld	-23 (ix), a
	ld	a, -1 (ix)
	sub	a, #0x72
	ld	a, #0x01
	jr	z, 01318$
	xor	a, a
01318$:
	ld	-22 (ix), a
	ld	a, -1 (ix)
	sub	a, #0x37
	ld	a, #0x01
	jr	z, 01320$
	xor	a, a
01320$:
	ld	-21 (ix), a
	ld	a, -28 (ix)
	sub	a, #0x8a
	ld	a, #0x01
	jr	z, 01322$
	xor	a, a
01322$:
	ld	-20 (ix), a
	ld	a, -28 (ix)
	sub	a, #0x89
	ld	a, #0x01
	jr	z, 01324$
	xor	a, a
01324$:
	ld	-19 (ix), a
	ld	a, -28 (ix)
	sub	a, #0x86
	ld	a, #0x01
	jr	z, 01326$
	xor	a, a
01326$:
	ld	-18 (ix), a
	ld	-2 (ix), #0x00
;src/main.c:992: for (dx = 0; dx < 3; dx++) {
00523$:
	ld	a, -2 (ix)
	dec	a
	ld	a, #0x01
	jr	z, 01328$
	xor	a, a
01328$:
	ld	-17 (ix), a
	ld	a, #0x01
	sub	a, -2 (ix)
	ld	a, #0x00
	rla
	ld	-16 (ix), a
	ld	a, -17 (ix)
	ld	-15 (ix), a
	ld	a, -16 (ix)
	ld	-14 (ix), a
	ld	a, -17 (ix)
	ld	-13 (ix), a
	ld	a, -2 (ix)
	sub	a, #0x01
	ld	a, #0x00
	rla
	ld	-12 (ix), a
	ld	a, -17 (ix)
	ld	-11 (ix), a
	ld	a, -12 (ix)
	ld	-10 (ix), a
	ld	a, -17 (ix)
	ld	-9 (ix), a
	ld	a, -29 (ix)
	add	a, -2 (ix)
	ld	-8 (ix), a
	ld	-1 (ix), #0x00
00291$:
;src/main.c:995: ch = (uint8_t)(TILE_FLOOR_BASE + dy * 3 + dx);
	ld	a, -2 (ix)
	ld	-5 (ix), a
	ld	a, -1 (ix)
	ld	-7 (ix), a
	ld	a, -5 (ix)
	ld	c, a
	add	a, a
	add	a, c
	ld	-6 (ix), a
	add	a, #0x93
	ld	-5 (ix), a
	add	a, -7 (ix)
	ld	-5 (ix), a
;src/main.c:994: if (base_ch == TILE_FLOOR) {
	ld	a, -18 (ix)
	or	a, a
;src/main.c:995: ch = (uint8_t)(TILE_FLOOR_BASE + dy * 3 + dx);
	jp	nz, 00223$
;src/main.c:996: } else if (base_ch == TILE_PIT) {
	ld	a, -20 (ix)
	or	a, a
	jr	z, 00219$
;src/main.c:997: ch = (uint8_t)(TILE_PIT_BASE + dy * 3 + dx);
	ld	a, -6 (ix)
	add	a, #0xf1
	ld	-5 (ix), a
	add	a, -7 (ix)
	ld	-5 (ix), a
	jp	00223$
00219$:
;src/main.c:998: } else if (base_ch == TILE_WALL) {
	ld	a, -19 (ix)
	or	a, a
	jp	z, 00216$
;src/main.c:999: uint8_t w = 0;
	ld	-6 (ix), #0x00
;src/main.c:1000: if (m == '#' && dx == 1) w = 1;
	ld	a, -1 (ix)
	dec	a
	ld	a, #0x01
	jr	z, 01330$
	xor	a, a
01330$:
	ld	c, a
	ld	a, -26 (ix)
	or	a, a
	jr	z, 00212$
	ld	a, c
	or	a, a
	jr	z, 00212$
	ld	-6 (ix), #0x01
	jp	00213$
00212$:
;src/main.c:1001: else if (m == '-' && dy == 1) w = 1;
	ld	a, -25 (ix)
	or	a, a
	jr	z, 00208$
	ld	a, -17 (ix)
	or	a, a
	jr	z, 00208$
	ld	-6 (ix), #0x01
	jp	00213$
00208$:
;src/main.c:1002: else if (m == 'L' && ((dx == 1 && dy <= 1) || (dy == 1 && dx >= 1))) w = 1;
	ld	a, -1 (ix)
	sub	a, #0x01
	ld	a, #0x00
	rla
	ld	b, a
	ld	a, -24 (ix)
	or	a, a
	jr	z, 00201$
	ld	a, c
	or	a, a
	jr	z, 00205$
	bit	0, -16 (ix)
	jr	z, 00200$
00205$:
	ld	a, -15 (ix)
	or	a, a
	jr	z, 00201$
	bit	0, b
	jr	nz, 00201$
00200$:
	ld	-6 (ix), #0x01
	jr	00213$
00201$:
;src/main.c:1003: else if (m == 'J' && ((dx == 1 && dy <= 1) || (dy == 1 && dx <= 1))) w = 1;
	ld	a, #0x01
	sub	a, -1 (ix)
	ld	a, #0x00
	rla
	ld	e, a
	ld	a, -23 (ix)
	or	a, a
	jr	z, 00194$
	ld	a, c
	or	a, a
	jr	z, 00198$
	bit	0, -14 (ix)
	jr	z, 00193$
00198$:
	ld	a, -13 (ix)
	or	a, a
	jr	z, 00194$
	bit	0, e
	jr	nz, 00194$
00193$:
	ld	-6 (ix), #0x01
	jr	00213$
00194$:
;src/main.c:1004: else if (m == 'r' && ((dx == 1 && dy >= 1) || (dy == 1 && dx >= 1))) w = 1;
	ld	a, -22 (ix)
	or	a, a
	jr	z, 00187$
	ld	a, c
	or	a, a
	jr	z, 00191$
	bit	0, -12 (ix)
	jr	z, 00186$
00191$:
	ld	a, -11 (ix)
	or	a, a
	jr	z, 00187$
	bit	0, b
	jr	nz, 00187$
00186$:
	ld	-6 (ix), #0x01
	jr	00213$
00187$:
;src/main.c:1005: else if (m == '7' && ((dx == 1 && dy >= 1) || (dy == 1 && dx <= 1))) w = 1;
	ld	a, -21 (ix)
	or	a, a
	jr	z, 00213$
	ld	a, c
	or	a, a
	jr	z, 00184$
	bit	0, -10 (ix)
	jr	z, 00180$
00184$:
	ld	a, -9 (ix)
	or	a, a
	jr	z, 00213$
	bit	0, e
	jr	nz, 00213$
00180$:
	ld	-6 (ix), #0x01
00213$:
;src/main.c:1006: ch = w ? TILE_WALL : (uint8_t)(TILE_FLOOR_BASE + dy * 3 + dx);
	ld	a, -6 (ix)
	or	a, a
	jr	z, 00223$
	ld	-5 (ix), #0x89
	jr	00223$
00216$:
;src/main.c:1008: ch = base_ch;
	ld	a, -28 (ix)
	ld	-5 (ix), a
00223$:
;src/main.c:1010: vdp_put_char(tx + dx, ty + dy, ch);
	ld	a, -30 (ix)
	add	a, -1 (ix)
	ld	h, -5 (ix)
	push	hl
	inc	sp
	ld	l, -8 (ix)
	call	_vdp_put_char
;src/main.c:992: for (dx = 0; dx < 3; dx++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x03
	jp	c, 00291$
;src/main.c:991: for (dy = 0; dy < 3; dy++) {
	inc	-2 (ix)
	ld	a, -2 (ix)
	sub	a, #0x03
	jp	c, 00523$
;src/main.c:1014: if (oi >= 0) {
	bit	7, -27 (ix)
	jr	nz, 00230$
;src/main.c:1015: for (dy = 0; dy < 3; dy++) {
	ld	-1 (ix), #0x00
;src/main.c:1016: for (dx = 0; dx < 3; dx++) {
00528$:
	ld	a, -1 (ix)
	add	a, -29 (ix)
	ld	c, a
	ld	b, #0x00
00295$:
;src/main.c:1017: vdp_put_char(tx + dx, ty + dy, (uint8_t)(TILE_ORB_BASE + dy * 3 + dx));
	ld	a, -1 (ix)
	ld	e, a
	add	a, a
	add	a, e
	inc	a
	ld	e, b
	add	a, e
	ld	d, a
	ld	a, -30 (ix)
	add	a, b
	push	bc
	push	de
	inc	sp
	ld	l, c
	call	_vdp_put_char
	pop	bc
;src/main.c:1016: for (dx = 0; dx < 3; dx++) {
	inc	b
	ld	a, b
	sub	a, #0x03
	jr	c, 00295$
;src/main.c:1015: for (dy = 0; dy < 3; dy++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x03
	jr	c, 00528$
00230$:
;src/main.c:938: for (gx = 0; gx < GRID_W; gx++) {
	inc	-3 (ix)
	ld	a, -3 (ix)
	sub	a, #0x09
	jp	c, 00299$
;src/main.c:937: for (gy = 0; gy < GRID_H; gy++) {
	inc	-4 (ix)
	ld	a, -4 (ix)
	sub	a, #0x05
	jp	c, 00531$
;src/main.c:1028: (int16_t)(BOARD_TY + g_cur_y * 3) * 8 + 4,
	ld	a, (_g_cur_y+0)
	ld	-1 (ix), a
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	inc	hl
	inc	hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	bc, #0x0004
	add	hl, bc
	ex	de, hl
;src/main.c:1027: (int16_t)(BOARD_TX + g_cur_x * 3) * 8 + 4,
	ld	a, (_g_cur_x)
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	inc	hl
	inc	hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	bc, #0x0004
	add	hl, bc
;src/main.c:1026: spr_idx++,
	ld	bc, #0xf00
	push	bc
	ex	de, hl
	push	hl
	xor	a, a
	call	_vdp_set_sprite_attr
;src/main.c:1033: for (i = 0; i < MAX_UNITS; i++) {
	ld	-2 (ix), #0x01
	ld	-1 (ix), #0x00
00302$:
;src/main.c:1034: Unit *u = &g_state.units[i];
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
;src/main.c:1036: if (u->type == U_NONE) continue;
	ld	-4 (ix), c
	ld	-3 (ix), a
	ld	l, c
	ld	h, a
	ld	a, (hl)
	ld	-7 (ix), a
	or	a, a
	jp	z, 00237$
;src/main.c:1037: sx = (int16_t)(BOARD_TX + u->x * 3) * 8 + 4;
	ld	a, -4 (ix)
	ld	-6 (ix), a
	ld	a, -3 (ix)
	ld	-5 (ix), a
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	inc	hl
	inc	hl
	ld	a, (hl)
	ld	-5 (ix), a
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	a, -6 (ix)
	ld	-9 (ix), a
	ld	a, -5 (ix)
	ld	-8 (ix), a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	ld	-6 (ix), l
	ld	-5 (ix), h
	ld	a, -6 (ix)
	ld	-9 (ix), a
	ld	a, -5 (ix)
	ld	-8 (ix), a
	ld	b, #0x03
01331$:
	sla	-9 (ix)
	rl	-8 (ix)
	djnz	01331$
	ld	de, #0x0004
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-6 (ix), l
	ld	-5 (ix), h
;src/main.c:1038: sy = (int16_t)(BOARD_TY + u->y * 3) * 8 + 4;
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	inc	hl
	inc	hl
	inc	hl
	ld	c, (hl)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -4 (ix)
	ld	-9 (ix), a
	ld	a, -3 (ix)
	ld	-8 (ix), a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	inc	hl
	inc	hl
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, -4 (ix)
	ld	-9 (ix), a
	ld	a, -3 (ix)
	ld	-8 (ix), a
	ld	b, #0x03
01332$:
	sla	-9 (ix)
	rl	-8 (ix)
	djnz	01332$
	ld	de, #0x0004
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
;src/main.c:1039: if (u->type == U_SUMMONER) {
	ld	a, -7 (ix)
	dec	a
	jr	nz, 00237$
;src/main.c:1040: uint8_t walk = (g_sel_idx == (int8_t)i && ((g_tick >> 3) & 1));
	ld	c, -1 (ix)
	ld	a, (_g_sel_idx)
	sub	a, c
	jr	nz, 00333$
	ld	a, (_g_tick+0)
	rrca
	rrca
	rrca
	and	a, #0x01
	jr	nz, 00334$
00333$:
	xor	a, a
	jr	00335$
00334$:
	ld	a, #0x01
00335$:
;src/main.c:1041: vdp_set_sprite_attr(spr_idx++, sx, sy, walk ? SPAT_NORA_M_B : SPAT_NORA_B, COL_DYELLOW);
	ld	-7 (ix), a
	or	a, a
	jr	z, 00336$
	ld	-7 (ix), #0x04
	jr	00337$
00336$:
	ld	-7 (ix), #0x02
00337$:
	ld	b, -7 (ix)
	ld	a, -2 (ix)
	inc	-2 (ix)
	ld	h, #0x0a
	ld	l, b
	push	hl
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	push	hl
	ld	e, -6 (ix)
	ld	d, -5 (ix)
	call	_vdp_set_sprite_attr
00237$:
;src/main.c:1033: for (i = 0; i < MAX_UNITS; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x0c
	jp	c, 00302$
;src/main.c:1044: vdp_hide_sprites_from(spr_idx);
	ld	a, -2 (ix)
	call	_vdp_hide_sprites_from
;src/main.c:1049: for (r = 17; r <= 23; r++) {
	ld	l, #0x11
00303$:
;src/main.c:1050: vdp_print(0, r, "                                ");
	push	hl
	ld	de, #___str_97
	push	de
	xor	a, a
	call	_vdp_print
	pop	hl
;src/main.c:1049: for (r = 17; r <= 23; r++) {
	inc	l
	ld	a, #0x17
	sub	a, l
	jr	nc, 00303$
;src/main.c:1074: int8_t inspect_idx = (g_sel_idx >= 0) ? g_sel_idx : find_unit_at(g_cur_x, g_cur_y);
	ld	a, (_g_sel_idx+0)
	bit	7, a
	jr	nz, 00338$
	ld	a, (_g_sel_idx)
	jr	00339$
00338$:
	ld	a, (_g_cur_y)
	ld	l, a
	ld	a, (_g_cur_x)
	call	_find_unit_at
00339$:
	ld	-1 (ix), a
;src/main.c:1075: if (inspect_idx >= 0) {
	bit	7, -1 (ix)
	jp	nz, 00259$
;src/main.c:1076: Unit *su = &g_state.units[inspect_idx];
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	b, a
;src/main.c:1077: vdp_print(1, 17, UNAMES[su->type]);
	ld	-2 (ix), c
	ld	-1 (ix), b
	ld	l, c
	ld	h, b
	ld	l, (hl)
	ld	h, #0x00
	add	hl, hl
	ld	de, #_render_board_and_hud_UNAMES_20000_421
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	push	bc
	push	de
	ld	l, #0x11
	ld	a, #0x01
	call	_vdp_print
	pop	bc
;src/main.c:1078: if (su->team == TEAM_ENEMY) {
	ld	l, c
	ld	h, b
	inc	hl
	ld	e, (hl)
	dec	e
	jr	nz, 00247$
;src/main.c:1079: vdp_print(10, 17, (su->type == U_GUARDIAN) ? "[BOSS]   " : "[ENEMY]  ");
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	a, (hl)
	cp	a, #0x09
	jr	nz, 00340$
	ld	de, #___str_98+0
	jr	00341$
00340$:
	ld	de, #___str_99+0
00341$:
	push	de
	ld	l, #0x11
	ld	a, #0x0a
	call	_vdp_print
	jr	00248$
00247$:
;src/main.c:1081: vdp_print(10, 17, su->evolved ? "[EVOLVED]" : "[NORMAL] ");
	push	bc
	pop	iy
	ld	a, 4 (iy)
	or	a, a
	jr	z, 00342$
	ld	de, #___str_100+0
	jr	00343$
00342$:
	ld	de, #___str_101+0
00343$:
	push	bc
	push	de
	ld	l, #0x11
	ld	a, #0x0a
	call	_vdp_print
	pop	bc
;src/main.c:1082: if (g_sel_idx >= 0 && g_mode_swap) vdp_print(21, 17, "[SWAP]");
	ld	a, (_g_sel_idx+0)
	bit	7, a
	jr	nz, 00243$
	ld	a, (_g_mode_swap+0)
	or	a, a
	jr	z, 00243$
	ld	hl, #___str_102
	push	hl
	ld	l, #0x11
	ld	a, #0x15
	call	_vdp_print
	jr	00248$
00243$:
;src/main.c:1083: else if (su->acted) vdp_print(21, 17, "[DONE]");
	ld	hl, #5
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jr	z, 00248$
	ld	hl, #___str_103
	push	hl
	ld	l, #0x11
	ld	a, #0x15
	call	_vdp_print
00248$:
;src/main.c:1085: vdp_print(1, 18, UDESCS[su->type]);
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	l, (hl)
	ld	h, #0x00
	add	hl, hl
	ld	de, #_render_board_and_hud_UDESCS_20000_421
	add	hl, de
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	push	bc
	ld	l, #0x12
	ld	a, #0x01
	call	_vdp_print
	jp	00260$
00259$:
;src/main.c:1086: } else if (find_orb_at(g_cur_x, g_cur_y) >= 0) {
	ld	a, (_g_cur_y)
	ld	l, a
	ld	a, (_g_cur_x)
	call	_find_orb_at
	bit	7,a
	jr	nz, 00256$
;src/main.c:1087: vdp_print(1, 17, "ORB      [POWER-UP]");
	ld	hl, #___str_104
	push	hl
	ld	l, #0x11
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1088: vdp_print(1, 18, "EVOLVES BEAST + ACT AGAIN");
	ld	hl, #___str_105
	push	hl
	ld	l, #0x12
	ld	a, #0x01
	call	_vdp_print
	jr	00260$
00256$:
;src/main.c:1089: } else if (g_state.map[g_cur_y][g_cur_x] == 'O') {
	ld	a, (_g_cur_y+0)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	ld	l, a
	ld	h, #0x00
	ld	de, #_g_state
	add	hl, de
	ld	a, (_g_cur_x+0)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	cp	a, #0x4f
	jr	nz, 00253$
;src/main.c:1090: vdp_print(1, 17, "PIT      [TERRAIN]");
	ld	hl, #___str_106
	push	hl
	ld	l, #0x11
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1091: vdp_print(1, 18, "FLYING UNITS ONLY");
	ld	hl, #___str_107
	push	hl
	ld	l, #0x12
	ld	a, #0x01
	call	_vdp_print
	jr	00260$
00253$:
;src/main.c:1092: } else if (is_wall(g_state.map[g_cur_y][g_cur_x])) {
	call	_is_wall
	or	a, a
	jr	z, 00250$
;src/main.c:1093: vdp_print(1, 17, "WALL     [TERRAIN]");
	ld	hl, #___str_108
	push	hl
	ld	l, #0x11
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1094: vdp_print(1, 18, "BLOCKS GROUND & BREATH");
	ld	hl, #___str_109
	push	hl
	ld	l, #0x12
	ld	a, #0x01
	call	_vdp_print
	jr	00260$
00250$:
;src/main.c:1096: vdp_print(1, 17, "FLOOR    [OPEN]");
	ld	hl, #___str_110
	push	hl
	ld	l, #0x11
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1097: vdp_print(1, 18, "WIN: DEFEAT ENEMY REAPER");
	ld	hl, #___str_111
	push	hl
	ld	l, #0x12
	ld	a, #0x01
	call	_vdp_print
00260$:
;src/main.c:1101: if (g_msg1 != g_tw_prev1 || g_msg2 != g_tw_prev2 || g_msg3 != g_tw_prev3) {
	ld	a, (_g_msg1)
	ld	iy, #_g_tw_prev1
	sub	a, 0 (iy)
	jr	nz, 00273$
	ld	a, (_g_msg1 + 1)
	sub	a, 1 (iy)
	jr	nz, 00273$
	ld	a, (_g_msg2)
	ld	iy, #_g_tw_prev2
	sub	a, 0 (iy)
	jr	nz, 00273$
	ld	a, (_g_msg2 + 1)
	sub	a, 1 (iy)
	jr	nz, 00273$
	ld	a, (_g_msg3)
	ld	iy, #_g_tw_prev3
	sub	a, 0 (iy)
	jr	nz, 01347$
	ld	a, (_g_msg3 + 1)
	sub	a, 1 (iy)
	jr	z, 00274$
01347$:
00273$:
;src/main.c:1102: g_tw_prev1 = g_msg1;
	ld	hl, (_g_msg1)
	ld	(_g_tw_prev1), hl
;src/main.c:1103: g_tw_prev2 = g_msg2;
	ld	hl, (_g_msg2)
	ld	(_g_tw_prev2), hl
;src/main.c:1104: g_tw_prev3 = g_msg3;
	ld	hl, (_g_msg3)
	ld	(_g_tw_prev3), hl
;src/main.c:1105: g_tw_line = 0;
;src/main.c:1106: g_tw_pos = 0;
	xor	a, a
	ld	(#_g_tw_line), a
	ld	(#_g_tw_pos), a
	jp	00275$
00274$:
;src/main.c:1107: } else if (g_tw_line == 0) {
	ld	a, (_g_tw_line+0)
;src/main.c:1109: for (k = 0; k < g_tw_pos && g_msg1[k]; k++) vdp_put_char((uint8_t)(1 + k), 20, (uint8_t)g_msg1[k]);
	or	a, a
	jr	nz, 00271$
	ld	c, a
00307$:
	ld	a, c
	ld	hl, #_g_tw_pos
	sub	a, (hl)
	jp	nc, 00275$
	ld	hl, (_g_msg1)
	ld	b, #0x00
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jp	z, 00275$
	ld	e, c
	inc	e
	push	bc
	push	af
	inc	sp
	ld	l, #0x14
	ld	a, e
	call	_vdp_put_char
	pop	bc
	inc	c
	jr	00307$
00271$:
;src/main.c:1110: } else if (g_tw_line == 1) {
	ld	a, (_g_tw_line)
	dec	a
	jr	nz, 00268$
;src/main.c:1112: vdp_print(1, 20, g_msg1);
	ld	hl, (_g_msg1)
	push	hl
	ld	l, #0x14
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1113: for (k = 0; k < g_tw_pos && g_msg2[k]; k++) vdp_put_char((uint8_t)(1 + k), 21, (uint8_t)g_msg2[k]);
	ld	c, #0x00
00311$:
	ld	a, c
	ld	hl, #_g_tw_pos
	sub	a, (hl)
	jr	nc, 00275$
	ld	hl, (_g_msg2)
	ld	b, #0x00
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jr	z, 00275$
	ld	e, c
	inc	e
	push	bc
	push	af
	inc	sp
	ld	l, #0x15
	ld	a, e
	call	_vdp_put_char
	pop	bc
	inc	c
	jr	00311$
00268$:
;src/main.c:1114: } else if (g_tw_line == 2) {
	ld	a, (_g_tw_line)
	sub	a, #0x02
	jr	nz, 00265$
;src/main.c:1116: vdp_print(1, 20, g_msg1);
	ld	hl, (_g_msg1)
	push	hl
	ld	l, #0x14
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1117: vdp_print(1, 21, g_msg2);
	ld	hl, (_g_msg2)
	push	hl
	ld	l, #0x15
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1118: for (k = 0; k < g_tw_pos && g_msg3[k]; k++) vdp_put_char((uint8_t)(1 + k), 22, (uint8_t)g_msg3[k]);
	ld	c, #0x00
00315$:
	ld	a, c
	ld	hl, #_g_tw_pos
	sub	a, (hl)
	jr	nc, 00275$
	ld	hl, (_g_msg3)
	ld	b, #0x00
	add	hl, bc
	ld	a, (hl)
	or	a, a
	jr	z, 00275$
	ld	e, c
	inc	e
	push	bc
	push	af
	inc	sp
	ld	l, #0x16
	ld	a, e
	call	_vdp_put_char
	pop	bc
	inc	c
	jr	00315$
00265$:
;src/main.c:1120: vdp_print(1, 20, g_msg1);
	ld	hl, (_g_msg1)
	push	hl
	ld	l, #0x14
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1121: vdp_print(1, 21, g_msg2);
	ld	hl, (_g_msg2)
	push	hl
	ld	l, #0x15
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1122: vdp_print(1, 22, g_msg3);
	ld	hl, (_g_msg3)
	push	hl
	ld	l, #0x16
	ld	a, #0x01
	call	_vdp_print
00275$:
;src/main.c:1126: if (g_menu_open) {
	ld	a, (_g_menu_open+0)
	or	a, a
	jp	z, 00323$
;src/main.c:1130: uint8_t mx = (g_cur_x >= 5) ? (uint8_t)(BOARD_TX + g_cur_x * 3 - 9) : (uint8_t)(BOARD_TX + g_cur_x * 3 + 3);
	ld	a, (_g_cur_x)
	ld	c, a
	add	a, a
	add	a, c
	ld	c, a
	ld	a, (_g_cur_x+0)
	sub	a, #0x05
	jr	c, 00344$
	ld	a, c
	add	a, #0xf9
	jr	00345$
00344$:
	ld	a, c
	add	a, #0x05
00345$:
	ld	c, a
;src/main.c:1131: uint8_t my = (g_cur_y >= 3) ? (uint8_t)(BOARD_TY + g_cur_y * 3 - (g_menu_count + 1)) : (uint8_t)(BOARD_TY + g_cur_y * 3);
	ld	a, (_g_cur_y)
	ld	e, a
	ld	a, (_g_menu_count)
	ld	b, a
	ld	a, e
	add	a, a
	add	a, e
	add	a, #0x02
	ld	e, a
	ld	a, (_g_cur_y+0)
	sub	a, #0x03
	jr	c, 00346$
	ld	d, b
	inc	d
	ld	a, e
	sub	a, d
	jr	00347$
00346$:
	ld	a, e
00347$:
;src/main.c:1133: if (my < 2) my = 2;
	ld	-3 (ix), a
	sub	a, #0x02
	jr	nc, 00279$
	ld	-3 (ix), #0x02
00279$:
;src/main.c:1134: if (my + g_menu_count + 2 > 18) my = (uint8_t)(18 - (g_menu_count + 2));
	ld	e, -3 (ix)
	ld	d, #0x00
	ld	a, (_g_menu_count)
	ld	h, #0x00
	ld	l, a
	add	hl, de
	inc	hl
	inc	hl
	ld	a, #0x12
	cp	a, l
	ld	a, #0x00
	sbc	a, h
	jr	nc, 00574$
	ld	e, b
	inc	e
	inc	e
	ld	a, #0x12
	sub	a, e
	ld	-3 (ix), a
;src/main.c:1137: for (r = 0; r < g_menu_count + 2; r++) {
00574$:
	ld	e, #0x00
00318$:
	ld	a, (_g_menu_count)
	ld	h, #0x00
	ld	l, a
	inc	hl
	inc	hl
	ld	b, e
	ld	d, #0x00
	ld	a, b
	sub	a, l
	ld	a, d
	sbc	a, h
	jr	nc, 00282$
;src/main.c:1138: vdp_print(mx, my + r, "          ");
	ld	a, -3 (ix)
	add	a, e
	push	bc
	push	de
	ld	hl, #___str_112
	push	hl
	ld	l, a
	ld	a, c
	call	_vdp_print
	pop	de
	pop	bc
;src/main.c:1137: for (r = 0; r < g_menu_count + 2; r++) {
	inc	e
	jr	00318$
00282$:
;src/main.c:1140: vdp_draw_box(mx, my, 10, (uint8_t)(g_menu_count + 2));
	ld	a, (_g_menu_count)
	add	a, #0x02
	push	bc
	ld	h, a
	ld	l, #0x0a
	push	hl
	ld	l, -3 (ix)
	ld	a, c
	call	_vdp_draw_box
	pop	bc
;src/main.c:1141: for (k = 0; k < g_menu_count; k++) {
	ld	de, #_render_board_and_hud_CMD_LABELS_30000_449+0
	ld	-1 (ix), #0x00
00321$:
	ld	a, -1 (ix)
	ld	iy, #_g_menu_count
	sub	a, 0 (iy)
	jr	nc, 00323$
;src/main.c:1142: vdp_put_char(mx + 1, my + 1 + k, (k == g_menu_idx) ? '>' : ' ');
	ld	a, -1 (ix)
	ld	iy, #_g_menu_idx
	sub	a, 0 (iy)
	jr	nz, 00348$
	ld	h, #0x3e
	jr	00349$
00348$:
	ld	h, #0x20
00349$:
	ld	a, -3 (ix)
	inc	a
	ld	b, -1 (ix)
	add	a, b
	ld	-2 (ix), a
	ld	b, c
	ld	a, b
	inc	a
	push	bc
	push	de
	push	hl
	inc	sp
	ld	l, -2 (ix)
	call	_vdp_put_char
	pop	de
	pop	bc
;src/main.c:1143: vdp_print(mx + 2, my + 1 + k, CMD_LABELS[g_menu_cmds[k]]);
	ld	a, #<(_g_menu_cmds)
	add	a, -1 (ix)
	ld	l, a
	ld	a, #>(_g_menu_cmds)
	adc	a, #0x00
	ld	h, a
	ld	l, (hl)
	ld	h, #0x00
	add	hl, hl
	add	hl, de
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	a, b
	inc	a
	inc	a
	push	bc
	push	de
	push	hl
	ld	l, -2 (ix)
	call	_vdp_print
	pop	de
	pop	bc
;src/main.c:1141: for (k = 0; k < g_menu_count; k++) {
	inc	-1 (ix)
	jr	00321$
00323$:
;src/main.c:1146: }
	ld	sp, ix
	pop	ix
	ret
_render_board_and_hud_UNAMES_20000_421:
	.dw ___str_61
	.dw ___str_62
	.dw ___str_63
	.dw ___str_64
	.dw ___str_65
	.dw ___str_66
	.dw ___str_67
	.dw ___str_68
	.dw ___str_69
	.dw ___str_70
	.dw ___str_71
	.dw ___str_72
_render_board_and_hud_UDESCS_20000_421:
	.dw ___str_73
	.dw ___str_74
	.dw ___str_75
	.dw ___str_76
	.dw ___str_77
	.dw ___str_78
	.dw ___str_79
	.dw ___str_80
	.dw ___str_81
	.dw ___str_82
	.dw ___str_83
	.dw ___str_84
___str_61:
	.ascii "NONE    "
	.db 0x00
___str_62:
	.ascii "NOVA    "
	.db 0x00
___str_63:
	.ascii "WOLF    "
	.db 0x00
___str_64:
	.ascii "HAWK    "
	.db 0x00
___str_65:
	.ascii "LIZARD  "
	.db 0x00
___str_66:
	.ascii "FENRIR  "
	.db 0x00
___str_67:
	.ascii "PHOENIX "
	.db 0x00
___str_68:
	.ascii "DRAGON  "
	.db 0x00
___str_69:
	.ascii "GOBLIN  "
	.db 0x00
___str_70:
	.ascii "REAPER  "
	.db 0x00
___str_71:
	.ascii "GHOST   "
	.db 0x00
___str_72:
	.ascii "GARGOYLE"
	.db 0x00
___str_73:
	.db 0x00
___str_74:
	.ascii "NON-COMBAT / SWAP ALLY OR ORB"
	.db 0x00
___str_75:
	.ascii "MOVE:3 / SWIFT STRIKE"
	.db 0x00
___str_76:
	.ascii "MOVE:3 / FLIES OVER WATER"
	.db 0x00
___str_77:
	.ascii "MOVE:2 / BREATH RANGE 2"
	.db 0x00
___str_78:
	.ascii "MOVE:4 / LEAPS OVER OBSTACLES"
	.db 0x00
___str_79:
	.ascii "MOVE:3 / FLY + OVER WALLS"
	.db 0x00
___str_80:
	.ascii "MOVE:2 / PIERCE BREATH 3"
	.db 0x00
___str_81:
	.ascii "ENEMY / ADVANCES TO NEAREST"
	.db 0x00
___str_82:
	.ascii "BOSS / HOLDS & GUARDS FRONT"
	.db 0x00
___str_83:
	.ascii "ENEMY / PHASES WALLS & PITS"
	.db 0x00
___str_84:
	.ascii "ENEMY / SHIELDS THE REAPER"
	.db 0x00
_render_board_and_hud_CMD_LABELS_30000_449:
	.dw ___str_85
	.dw ___str_86
	.dw ___str_87
	.dw ___str_88
	.dw ___str_89
___str_85:
	.ascii "SWAP   "
	.db 0x00
___str_86:
	.ascii "WAIT   "
	.db 0x00
___str_87:
	.ascii "END TRN"
	.db 0x00
___str_88:
	.ascii "CANCEL "
	.db 0x00
___str_89:
	.ascii "RESET  "
	.db 0x00
___str_90:
	.ascii "NOVA: ARCADIA RUINS"
	.db 0x00
___str_91:
	.ascii "STAGE CLEAR!"
	.db 0x00
___str_92:
	.ascii "GAME OVER!  "
	.db 0x00
___str_93:
	.ascii "ENEMY TURN  "
	.db 0x00
___str_94:
	.ascii "PLAYER TURN "
	.db 0x00
___str_95:
	.ascii "[HARD]  "
	.db 0x00
___str_96:
	.ascii "[EASY]  "
	.db 0x00
___str_97:
	.ascii "                                "
	.db 0x00
___str_98:
	.ascii "[BOSS]   "
	.db 0x00
___str_99:
	.ascii "[ENEMY]  "
	.db 0x00
___str_100:
	.ascii "[EVOLVED]"
	.db 0x00
___str_101:
	.ascii "[NORMAL] "
	.db 0x00
___str_102:
	.ascii "[SWAP]"
	.db 0x00
___str_103:
	.ascii "[DONE]"
	.db 0x00
___str_104:
	.ascii "ORB      [POWER-UP]"
	.db 0x00
___str_105:
	.ascii "EVOLVES BEAST + ACT AGAIN"
	.db 0x00
___str_106:
	.ascii "PIT      [TERRAIN]"
	.db 0x00
___str_107:
	.ascii "FLYING UNITS ONLY"
	.db 0x00
___str_108:
	.ascii "WALL     [TERRAIN]"
	.db 0x00
___str_109:
	.ascii "BLOCKS GROUND & BREATH"
	.db 0x00
___str_110:
	.ascii "FLOOR    [OPEN]"
	.db 0x00
___str_111:
	.ascii "WIN: DEFEAT ENEMY REAPER"
	.db 0x00
___str_112:
	.ascii "          "
	.db 0x00
;src/main.c:1148: static void open_context_menu(void) {
;	---------------------------------
; Function open_context_menu
; ---------------------------------
_open_context_menu:
;src/main.c:1149: g_menu_count = 0;
	xor	a, a
	ld	(#_g_menu_count), a
;src/main.c:1150: if (g_sel_idx >= 0) {
	ld	a, (_g_sel_idx+0)
	bit	7, a
	jr	nz, 00105$
;src/main.c:1151: Unit *sel = &g_state.units[g_sel_idx];
	ld	bc, #_g_state+57
	ld	a, (_g_sel_idx+0)
	add	a, a
	add	a, a
	add	a, a
	ld	l, a
	ld	h, #0x00
	add	hl, bc
;src/main.c:1152: if (sel->type == U_SUMMONER && !sel->swapped) {
	ld	c, (hl)
	dec	c
	jr	nz, 00102$
	ld	de, #0x0006
	add	hl, de
	ld	a, (hl)
	or	a, a
	jr	nz, 00102$
;src/main.c:1153: g_menu_cmds[g_menu_count++] = CMD_SWAP;
	ld	hl, #_g_menu_cmds+0
	ld	a, #0x01
	ld	(_g_menu_count+0), a
	ld	(hl), #0x00
00102$:
;src/main.c:1155: g_menu_cmds[g_menu_count++] = CMD_WAIT;
	ld	bc, #_g_menu_cmds+0
	ld	a, (_g_menu_count)
	ld	e, a
	ld	hl, #_g_menu_count
	inc	(hl)
	ld	l, e
	ld	h, #0x00
	add	hl, bc
	ld	(hl), #0x01
;src/main.c:1156: g_menu_cmds[g_menu_count++] = CMD_CANCEL;
	ld	a, (_g_menu_count)
	ld	e, a
	ld	hl, #_g_menu_count
	inc	(hl)
	ld	l, e
	ld	h, #0x00
	add	hl, bc
	ld	(hl), #0x03
00105$:
;src/main.c:1158: g_menu_cmds[g_menu_count++] = CMD_ENDTURN;
	ld	bc, #_g_menu_cmds+0
	ld	a, (_g_menu_count)
	ld	e, a
	ld	hl, #_g_menu_count
	inc	(hl)
	ld	l, e
	ld	h, #0x00
	add	hl, bc
	ld	(hl), #0x02
;src/main.c:1159: g_menu_cmds[g_menu_count++] = CMD_RESET;
	ld	a, (_g_menu_count)
	ld	e, a
	ld	hl, #_g_menu_count
	inc	(hl)
	ld	l, e
	ld	h, #0x00
	add	hl, bc
	ld	(hl), #0x04
;src/main.c:1160: g_menu_idx = 0;
	xor	a, a
	ld	(#_g_menu_idx), a
;src/main.c:1161: g_menu_open = 1;
	ld	hl, #_g_menu_open
	ld	(hl), #0x01
;src/main.c:1162: }
	ret
;src/main.c:1164: static void exec_menu_cmd(void) {
;	---------------------------------
; Function exec_menu_cmd
; ---------------------------------
_exec_menu_cmd:
;src/main.c:1165: uint8_t cmd = g_menu_cmds[g_menu_idx];
	ld	bc, #_g_menu_cmds+0
	ld	a, (_g_menu_idx)
	ld	l, a
	ld	h, #0x00
	add	hl, bc
	ld	c, (hl)
;src/main.c:1166: g_menu_open = 0;
	xor	a, a
	ld	(#_g_menu_open), a
;src/main.c:1167: if (cmd == CMD_SWAP && g_sel_idx >= 0) {
	ld	a, (_g_sel_idx+0)
	rlca
	and	a, #0x01
	ld	e, a
	ld	a, c
	or	a, a
	jr	nz, 00114$
	bit	0, e
	jr	nz, 00114$
;src/main.c:1168: g_mode_swap = !g_mode_swap;
	ld	a, (_g_mode_swap+0)
	sub	a, #0x01
	ld	a, #0x00
	rla
	ld	(#_g_mode_swap), a
;src/main.c:1169: g_msg1 = g_mode_swap ? "PICK ADJACENT ALLY" : "MOVE OR ATTACK.";
	ld	a, (_g_mode_swap+0)
	or	a, a
	jr	z, 00119$
	ld	hl, #___str_113+0
	jr	00120$
00119$:
	ld	hl, #___str_114+0
00120$:
	ld	(_g_msg1), hl
;src/main.c:1170: g_msg2 = g_mode_swap ? "OR ORB TO SWAP." : "OR ESC:MENU.";
	ld	a, (_g_mode_swap+0)
	or	a, a
	jr	z, 00121$
	ld	hl, #___str_115+0
	jr	00122$
00121$:
	ld	hl, #___str_116+0
00122$:
	ld	(_g_msg2), hl
	ret
00114$:
;src/main.c:1171: } else if (cmd == CMD_WAIT && g_sel_idx >= 0) {
	ld	a, c
	dec	a
	jr	nz, 00110$
	bit	0, e
	jr	nz, 00110$
;src/main.c:1172: g_state.units[g_sel_idx].acted = 1;
	ld	bc, #_g_state+57
	ld	a, (_g_sel_idx+0)
	add	a, a
	add	a, a
	add	a, a
	ld	l, a
	ld	h, #0x00
	add	hl, bc
	ld	bc, #0x0005
	add	hl, bc
	ld	(hl), #0x01
;src/main.c:1173: g_sel_idx = -1;
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
;src/main.c:1174: clear_highlights();
	call	_clear_highlights
;src/main.c:1175: g_msg1 = "UNIT WAITED.";
	ld	hl, #___str_117
	ld	(_g_msg1), hl
;src/main.c:1176: g_msg2 = "CHOOSE NEXT UNIT.";
	ld	hl, #___str_118
	ld	(_g_msg2), hl
	ret
00110$:
;src/main.c:1177: } else if (cmd == CMD_CANCEL) {
	ld	a, c
	sub	a, #0x03
	jr	nz, 00107$
;src/main.c:1178: g_sel_idx = -1;
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
;src/main.c:1179: g_mode_swap = 0;
	xor	a, a
	ld	(#_g_mode_swap), a
;src/main.c:1180: clear_highlights();
	call	_clear_highlights
;src/main.c:1181: g_msg1 = "SELECTION CANCELED.";
	ld	hl, #___str_119
	ld	(_g_msg1), hl
;src/main.c:1182: g_msg2 = "SELECT AN ALLY UNIT";
	ld	hl, #___str_120
	ld	(_g_msg2), hl
	ret
00107$:
;src/main.c:1183: } else if (cmd == CMD_ENDTURN) {
	ld	a, c
	sub	a, #0x02
	jr	nz, 00104$
;src/main.c:1184: g_sel_idx = -1;
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
;src/main.c:1185: g_mode_swap = 0;
	xor	a, a
	ld	(#_g_mode_swap), a
;src/main.c:1186: clear_highlights();
	call	_clear_highlights
;src/main.c:1187: begin_enemy_phase();
	jp	_begin_enemy_phase
00104$:
;src/main.c:1188: } else if (cmd == CMD_RESET) {
	ld	a, c
	sub	a, #0x04
	ret	nz
;src/main.c:1189: load_stage(g_stage_idx);
	ld	a, (_g_stage_idx)
;src/main.c:1191: }
	jp	_load_stage
___str_113:
	.ascii "PICK ADJACENT ALLY"
	.db 0x00
___str_114:
	.ascii "MOVE OR ATTACK."
	.db 0x00
___str_115:
	.ascii "OR ORB TO SWAP."
	.db 0x00
___str_116:
	.ascii "OR ESC:MENU."
	.db 0x00
___str_117:
	.ascii "UNIT WAITED."
	.db 0x00
___str_118:
	.ascii "CHOOSE NEXT UNIT."
	.db 0x00
___str_119:
	.ascii "SELECTION CANCELED."
	.db 0x00
___str_120:
	.ascii "SELECT AN ALLY UNIT"
	.db 0x00
;src/main.c:1193: static void handle_confirm(void) {
;	---------------------------------
; Function handle_confirm
; ---------------------------------
_handle_confirm:
	call	___sdcc_enter_ix
	ld	hl, #-15
	add	hl, sp
	ld	sp, hl
;src/main.c:1195: if (g_state.status != STATUS_PLAYING) {
	ld	a, (#(_g_state + 154) + 0)
	ld	-1 (ix), a
	or	a, a
	jr	z, 00102$
;src/main.c:1196: load_stage((uint8_t)((g_stage_idx + 1) % NUM_STAGES));
	ld	a, (_g_stage_idx+0)
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
	ld	l, -4 (ix)
	ld	h, #0x00
	inc	hl
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	de, #0x000c
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	call	__modsint
	ld	-2 (ix), e
	ld	-1 (ix), d
	ld	a, -2 (ix)
	call	_load_stage
;src/main.c:1197: return;
	jp	00146$
00102$:
;src/main.c:1201: Unit *sel = &g_state.units[g_sel_idx];
;src/main.c:1200: if (g_sel_idx >= 0) {
	ld	a, (_g_sel_idx+0)
	bit	7, a
	jp	nz, 00140$
;src/main.c:1201: Unit *sel = &g_state.units[g_sel_idx];
	ld	a, (_g_sel_idx+0)
	add	a, a
	add	a, a
	add	a, a
	ld	-1 (ix), a
	ld	a, #<((_g_state + 57))
	add	a, -1 (ix)
	ld	-2 (ix), a
	ld	a, #>((_g_state + 57))
	adc	a, #0x00
	ld	-1 (ix), a
	ld	a, -2 (ix)
	ld	-13 (ix), a
	ld	a, -1 (ix)
	ld	-12 (ix), a
;src/main.c:1202: if (g_mode_swap && g_swap[g_cur_y][g_cur_x]) {
	ld	a, (#_g_cur_y + 0)
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	ex	(sp), hl
	ld	a, (_g_cur_x+0)
	ld	-1 (ix), a
;src/main.c:1206: uint8_t ox = sel->x, oy = sel->y;
	ld	l, -13 (ix)
	ld	h, -12 (ix)
	inc	hl
	inc	hl
	ld	-11 (ix), l
	ld	-10 (ix), h
	ld	de, #0x0003
	ld	l, -13 (ix)
	ld	h, -12 (ix)
	add	hl, de
	ld	-9 (ix), l
	ld	-8 (ix), h
;src/main.c:1202: if (g_mode_swap && g_swap[g_cur_y][g_cur_x]) {
	ld	a, (_g_mode_swap+0)
	or	a, a
	jp	z, 00109$
	ld	de, #_g_swap
	pop	hl
	push	hl
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	e, -1 (ix)
	ld	d, #0x00
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	add	hl, de
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	a, (hl)
	or	a, a
	jp	z, 00109$
;src/main.c:1203: int8_t tu = find_unit_at(g_cur_x, g_cur_y);
	ld	a, (_g_cur_y+0)
	ld	l, a
	ld	a, (_g_cur_x)
	call	_find_unit_at
	ld	-1 (ix), a
;src/main.c:1204: int8_t to = find_orb_at(g_cur_x, g_cur_y);
	ld	a, (_g_cur_y)
	ld	l, a
	ld	a, (_g_cur_x)
	call	_find_orb_at
	ld	-2 (ix), a
;src/main.c:1205: if (tu >= 0) {
	bit	7, -1 (ix)
	jr	nz, 00106$
;src/main.c:1206: uint8_t ox = sel->x, oy = sel->y;
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, (hl)
	ld	-7 (ix), a
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, (hl)
	ld	-6 (ix), a
;src/main.c:1207: sel->x = g_state.units[tu].x; sel->y = g_state.units[tu].y;
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-1 (ix), a
	ld	a, #<((_g_state + 57))
	add	a, -1 (ix)
	ld	-5 (ix), a
	ld	a, #>((_g_state + 57))
	adc	a, #0x00
	ld	-4 (ix), a
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	inc	hl
	inc	hl
	ld	-3 (ix), l
	ld	-2 (ix), h
	ld	a, (hl)
	ld	-1 (ix), a
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, -1 (ix)
	ld	(hl), a
	ld	de, #0x0003
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	add	hl, de
	ld	-11 (ix), l
	ld	-10 (ix), h
	ld	a, (hl)
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), a
;src/main.c:1208: g_state.units[tu].x = ox; g_state.units[tu].y = oy;
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	a, -7 (ix)
	ld	(hl), a
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, -6 (ix)
	ld	(hl), a
	jr	00107$
00106$:
;src/main.c:1209: } else if (to >= 0) {
	bit	7, -2 (ix)
	jr	nz, 00107$
;src/main.c:1210: uint8_t ox = sel->x, oy = sel->y;
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	b, (hl)
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	c, (hl)
;src/main.c:1211: sel->x = g_state.orb_x[to]; sel->y = g_state.orb_y[to];
	ld	a, -2 (ix)
	add	a, #<((_g_state + 45))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_g_state + 45))
	ld	d, a
	ld	a, (de)
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	(hl), a
	ld	a, -2 (ix)
	add	a, #<((_g_state + 49))
	ld	l, a
	ld	a, #0x00
	adc	a, #>((_g_state + 49))
	ld	h, a
	ld	a, (hl)
	push	hl
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	(hl), a
	pop	hl
;src/main.c:1212: g_state.orb_x[to] = ox; g_state.orb_y[to] = oy;
	ld	a, b
	ld	(de), a
	ld	(hl), c
00107$:
;src/main.c:1214: sel->swapped = 1;
	pop	de
	pop	hl
	push	hl
	push	de
	ld	de, #0x0006
	add	hl, de
	ld	(hl), #0x01
;src/main.c:1215: g_mode_swap = 0;
	xor	a, a
	ld	(#_g_mode_swap), a
;src/main.c:1216: psg_play_sfx(SFX_SWAP);
	ld	a, #0x04
	call	_psg_play_sfx
;src/main.c:1217: g_msg1 = "SWAPPED POSITIONS!";
	ld	hl, #___str_121
	ld	(_g_msg1), hl
;src/main.c:1218: g_msg2 = "MOVE OR WAIT.";
	ld	hl, #___str_122
	ld	(_g_msg2), hl
;src/main.c:1219: compute_actions(g_sel_idx);
	ld	a, (_g_sel_idx)
	call	_compute_actions
;src/main.c:1220: return;
	jp	00146$
00109$:
;src/main.c:1223: if (g_atk[g_cur_y][g_cur_x]) {
	ld	bc, #_g_atk+0
	pop	hl
	push	hl
	add	hl, bc
	ld	e, -1 (ix)
	ld	d, #0x00
	add	hl, de
	ld	l, (hl)
;src/main.c:1246: sel->acted = 1;
	ld	a, -13 (ix)
	add	a, #0x05
	ld	-6 (ix), a
	ld	a, -12 (ix)
	adc	a, #0x00
	ld	-5 (ix), a
;src/main.c:1223: if (g_atk[g_cur_y][g_cur_x]) {
	ld	a, l
	or	a, a
	jp	z, 00131$
;src/main.c:1224: int8_t ti = find_unit_at(g_cur_x, g_cur_y);
	ld	a, (_g_cur_y)
	ld	l, a
	ld	a, (_g_cur_x)
	call	_find_unit_at
	ld	c, a
;src/main.c:1225: if (ti >= 0) {
	bit	7, c
	jp	nz, 00122$
;src/main.c:1226: Unit *tgt = &g_state.units[ti];
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	b, a
;src/main.c:1227: uint8_t is_frontal = (g_cur_x < sel->x && tgt->dir < 0) || (sel->x < g_cur_x && tgt->dir < 0);
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, (hl)
	ld	-1 (ix), a
	ld	hl, #0x0007
	add	hl, bc
	ex	de, hl
	ld	a, (_g_cur_x+0)
	sub	a, -1 (ix)
	jr	nc, 00153$
	ld	a, (de)
	bit	7,a
	jr	nz, 00149$
00153$:
	ld	a, -1 (ix)
	ld	hl, #_g_cur_x
	sub	a, (hl)
	jr	nc, 00148$
	ld	a, (de)
	bit	7,a
	jr	nz, 00149$
00148$:
	ld	e, #0x00
	jr	00150$
00149$:
	ld	e, #0x01
00150$:
;src/main.c:1228: if ((tgt->type == U_GUARDIAN || tgt->type == U_GARGOYLE) && !sel->evolved && is_frontal) {
	ld	a, (bc)
	cp	a, #0x09
	jr	z, 00119$
	cp	a, #0x0b
	jr	nz, 00116$
00119$:
	ld	l, -13 (ix)
	ld	h, -12 (ix)
	inc	hl
	inc	hl
	inc	hl
	inc	hl
	ld	a, (hl)
	or	a, a
	jr	nz, 00116$
	or	a, e
	jr	z, 00116$
;src/main.c:1230: psg_play_sfx(SFX_GUARD);
	ld	a, #0x07
	call	_psg_play_sfx
;src/main.c:1231: g_combat_pause = 20;
	ld	hl, #_g_combat_pause
	ld	(hl), #0x14
;src/main.c:1232: g_msg1 = "BLOCKED BY GUARDIAN!";
	ld	hl, #___str_123
	ld	(_g_msg1), hl
;src/main.c:1233: g_msg2 = "EVOLVE OR FLANK IT.";
	ld	hl, #___str_124
	ld	(_g_msg2), hl
	jr	00122$
00116$:
;src/main.c:1235: tgt->type = U_NONE;
	xor	a, a
	ld	(bc), a
;src/main.c:1236: psg_play_sfx(SFX_HIT);
	ld	a, #0x06
	call	_psg_play_sfx
;src/main.c:1237: g_combat_pause = 24;
	ld	hl, #_g_combat_pause
	ld	(hl), #0x18
;src/main.c:1238: g_msg1 = "ENEMY DEFEATED!";
	ld	hl, #___str_125
	ld	(_g_msg1), hl
;src/main.c:1239: g_msg2 = "CHOOSE NEXT UNIT.";
	ld	hl, #___str_126
	ld	(_g_msg2), hl
;src/main.c:1240: if (sel->type != U_BASILISK && sel->type != U_HYDRA && g_state.map[g_cur_y][g_cur_x] != 'O') {
	pop	bc
	pop	hl
	push	hl
	push	bc
	ld	a, (hl)
	cp	a, #0x04
	jr	z, 00122$
	cp	a, #0x07
	jr	z, 00122$
	ld	a, (_g_cur_y+0)
	ld	c, a
	add	a, a
	add	a, a
	add	a, a
	add	a, c
	ld	l, a
	ld	h, #0x00
	ld	de, #_g_state
	add	hl, de
	ld	a, (_g_cur_x+0)
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	a, (hl)
	cp	a, #0x4f
	jr	z, 00122$
;src/main.c:1241: sel->x = g_cur_x;
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, (_g_cur_x)
	ld	(hl), a
;src/main.c:1242: sel->y = g_cur_y;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, (_g_cur_y)
	ld	(hl), a
00122$:
;src/main.c:1246: sel->acted = 1;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), #0x01
;src/main.c:1247: check_orb_evolve(sel);
	pop	de
	pop	hl
	push	hl
	push	de
	call	_check_orb_evolve
;src/main.c:1248: if (!sel->acted) {
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, (hl)
	or	a, a
	jr	nz, 00124$
;src/main.c:1249: psg_play_sfx(SFX_EVOLVE);
	ld	a, #0x05
	call	_psg_play_sfx
;src/main.c:1250: g_msg1 = "ORB EVOLVED!";
	ld	hl, #___str_127
	ld	(_g_msg1), hl
;src/main.c:1251: g_msg2 = "EXTRA ACTION READY!";
	ld	hl, #___str_128
	ld	(_g_msg2), hl
00124$:
;src/main.c:1253: check_victory_defeat();
	call	_check_victory_defeat
;src/main.c:1254: if (g_state.status == STATUS_VICTORY) {
	ld	a, (#(_g_state + 154) + 0)
	cp	a, #0x01
	jr	nz, 00126$
;src/main.c:1255: psg_set_bgm(BGM_NONE);
	ld	a, #0x02
	call	_psg_set_bgm
;src/main.c:1256: psg_play_sfx(SFX_CLEAR);
	ld	a, #0x08
	call	_psg_play_sfx
;src/main.c:1257: g_msg1 = (g_state.turn <= STAGES[g_stage_idx].max_turns)
	ld	a, (#_g_state + 153)
	ld	-7 (ix), a
	ld	a, (#_g_stage_idx + 0)
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	a, #<(_STAGES)
	add	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, #>(_STAGES)
	adc	a, -3 (ix)
	ld	-1 (ix), a
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	ld	a, (hl)
	sub	a, -7 (ix)
	jr	c, 00157$
;src/main.c:1259: : "STAGE CLEAR! (OVER PAR)";
	ld	hl, #___str_129+0
	jr	00158$
00157$:
	ld	hl, #___str_130+0
00158$:
	ld	(_g_msg1), hl
;src/main.c:1260: g_msg2 = "PRESS SPACE FOR NEXT";
	ld	hl, #___str_131
	ld	(_g_msg2), hl
00126$:
;src/main.c:1262: if (sel->acted) { g_sel_idx = -1; clear_highlights(); }
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, (hl)
	ld	-1 (ix), a
	or	a, a
	jr	z, 00128$
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
	call	_clear_highlights
	jp	00146$
00128$:
;src/main.c:1263: else compute_actions(g_sel_idx);
	ld	a, (_g_sel_idx)
	call	_compute_actions
;src/main.c:1264: return;
	jp	00146$
00131$:
;src/main.c:1267: if (g_reach[g_cur_y][g_cur_x]) {
	ld	a, #<(_g_reach)
	add	a, -15 (ix)
	ld	-4 (ix), a
	ld	a, #>(_g_reach)
	adc	a, -14 (ix)
	ld	-3 (ix), a
	ld	e, -1 (ix)
	ld	d, #0x00
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	a, (hl)
	ld	-1 (ix), a
	or	a, a
	jr	z, 00140$
;src/main.c:1268: sel->x = g_cur_x;
	ld	l, -11 (ix)
	ld	h, -10 (ix)
	ld	a, (_g_cur_x)
	ld	(hl), a
;src/main.c:1269: sel->y = g_cur_y;
	ld	l, -9 (ix)
	ld	h, -8 (ix)
	ld	a, (_g_cur_y)
	ld	(hl), a
;src/main.c:1270: sel->acted = 1;
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	(hl), #0x01
;src/main.c:1271: psg_play_sfx(SFX_MOVE);
	ld	a, #0x03
	call	_psg_play_sfx
;src/main.c:1272: g_msg1 = "UNIT MOVED.";
	ld	hl, #___str_132
	ld	(_g_msg1), hl
;src/main.c:1273: g_msg2 = "CHOOSE NEXT UNIT.";
	ld	hl, #___str_126
	ld	(_g_msg2), hl
;src/main.c:1274: check_orb_evolve(sel);
	pop	de
	pop	hl
	push	hl
	push	de
	call	_check_orb_evolve
;src/main.c:1275: if (!sel->acted) {
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, (hl)
	ld	-1 (ix), a
	or	a, a
	jr	nz, 00133$
;src/main.c:1276: psg_play_sfx(SFX_EVOLVE);
	ld	a, #0x05
	call	_psg_play_sfx
;src/main.c:1277: g_msg1 = "ORB EVOLVED!";
	ld	hl, #___str_127
	ld	(_g_msg1), hl
;src/main.c:1278: g_msg2 = "EXTRA ACTION READY!";
	ld	hl, #___str_128
	ld	(_g_msg2), hl
00133$:
;src/main.c:1280: check_victory_defeat();
	call	_check_victory_defeat
;src/main.c:1281: if (sel->acted) { g_sel_idx = -1; clear_highlights(); }
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	ld	a, (hl)
	or	a, a
	jr	z, 00135$
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
	call	_clear_highlights
	jp	00146$
00135$:
;src/main.c:1282: else compute_actions(g_sel_idx);
	ld	a, (_g_sel_idx)
	call	_compute_actions
;src/main.c:1283: return;
	jp	00146$
00140$:
;src/main.c:1287: clicked = find_unit_at(g_cur_x, g_cur_y);
	ld	a, (_g_cur_y)
	ld	l, a
	ld	a, (_g_cur_x)
	call	_find_unit_at
	ld	-5 (ix), a
;src/main.c:1288: if (clicked >= 0 && g_state.units[clicked].team == TEAM_ALLY && !g_state.units[clicked].acted) {
	bit	7, -5 (ix)
	jp	nz, 00142$
	ld	a, -5 (ix)
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	-4 (ix), a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	-3 (ix), a
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-1 (ix), a
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	inc	hl
	ld	a, (hl)
	ld	-1 (ix), a
	or	a, a
	jr	nz, 00142$
	ld	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	ld	-1 (ix), a
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	de, #0x0005
	add	hl, de
	ld	a, (hl)
	ld	-1 (ix), a
	or	a, a
	jr	nz, 00142$
;src/main.c:1289: g_sel_idx = clicked;
	ld	a, -5 (ix)
	ld	(#_g_sel_idx), a
;src/main.c:1290: g_mode_swap = 0;
	xor	a, a
	ld	(#_g_mode_swap), a
;src/main.c:1291: psg_play_sfx(SFX_SELECT);
	ld	a, #0x02
	call	_psg_play_sfx
;src/main.c:1292: g_msg1 = "PICK CYAN/RED TILE";
	ld	hl, #___str_133
	ld	(_g_msg1), hl
;src/main.c:1293: g_msg2 = (g_state.units[clicked].type == U_SUMMONER) ? "OR S:SWAP / W:WAIT." : "TO MOVE OR ATTACK.";
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	ld	a, (hl)
	ld	-1 (ix), a
	dec	a
	jr	nz, 00159$
	ld	hl, #___str_134+0
	jr	00160$
00159$:
	ld	hl, #___str_135+0
00160$:
	ld	(_g_msg2), hl
;src/main.c:1294: compute_actions(g_sel_idx);
	ld	a, (_g_sel_idx)
	call	_compute_actions
	jr	00146$
00142$:
;src/main.c:1296: g_sel_idx = -1;
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
;src/main.c:1297: g_mode_swap = 0;
	xor	a, a
	ld	(#_g_mode_swap), a
;src/main.c:1298: g_msg1 = "SELECT AN ALLY UNIT";
	ld	hl, #___str_136
	ld	(_g_msg1), hl
;src/main.c:1299: g_msg2 = "TO MOVE OR ATTACK.";
	ld	hl, #___str_135
	ld	(_g_msg2), hl
;src/main.c:1300: clear_highlights();
	call	_clear_highlights
00146$:
;src/main.c:1302: }
	ld	sp, ix
	pop	ix
	ret
___str_121:
	.ascii "SWAPPED POSITIONS!"
	.db 0x00
___str_122:
	.ascii "MOVE OR WAIT."
	.db 0x00
___str_123:
	.ascii "BLOCKED BY GUARDIAN!"
	.db 0x00
___str_124:
	.ascii "EVOLVE OR FLANK IT."
	.db 0x00
___str_125:
	.ascii "ENEMY DEFEATED!"
	.db 0x00
___str_126:
	.ascii "CHOOSE NEXT UNIT."
	.db 0x00
___str_127:
	.ascii "ORB EVOLVED!"
	.db 0x00
___str_128:
	.ascii "EXTRA ACTION READY!"
	.db 0x00
___str_129:
	.ascii "PAR CLEAR! WELL DONE!"
	.db 0x00
___str_130:
	.ascii "STAGE CLEAR! (OVER PAR)"
	.db 0x00
___str_131:
	.ascii "PRESS SPACE FOR NEXT"
	.db 0x00
___str_132:
	.ascii "UNIT MOVED."
	.db 0x00
___str_133:
	.ascii "PICK CYAN/RED TILE"
	.db 0x00
___str_134:
	.ascii "OR S:SWAP / W:WAIT."
	.db 0x00
___str_135:
	.ascii "TO MOVE OR ATTACK."
	.db 0x00
___str_136:
	.ascii "SELECT AN ALLY UNIT"
	.db 0x00
;src/main.c:1304: static void step_typewriter(void) {
;	---------------------------------
; Function step_typewriter
; ---------------------------------
_step_typewriter:
;src/main.c:1305: if (g_msg1 != g_tw_prev1 || g_msg2 != g_tw_prev2 || g_msg3 != g_tw_prev3) {
	ld	a, (_g_msg1)
	ld	iy, #_g_tw_prev1
	sub	a, 0 (iy)
	jr	nz, 00101$
	ld	a, (_g_msg1 + 1)
	sub	a, 1 (iy)
	jr	nz, 00101$
	ld	a, (_g_msg2)
	ld	iy, #_g_tw_prev2
	sub	a, 0 (iy)
	jr	nz, 00101$
	ld	a, (_g_msg2 + 1)
	sub	a, 1 (iy)
	jr	nz, 00101$
	ld	a, (_g_msg3)
	ld	iy, #_g_tw_prev3
	sub	a, 0 (iy)
	jr	nz, 00222$
	ld	a, (_g_msg3 + 1)
	sub	a, 1 (iy)
	jr	z, 00102$
00222$:
00101$:
;src/main.c:1306: g_tw_prev1 = g_msg1;
	ld	hl, (_g_msg1)
	ld	(_g_tw_prev1), hl
;src/main.c:1307: g_tw_prev2 = g_msg2;
	ld	hl, (_g_msg2)
	ld	(_g_tw_prev2), hl
;src/main.c:1308: g_tw_prev3 = g_msg3;
	ld	hl, (_g_msg3)
	ld	(_g_tw_prev3), hl
;src/main.c:1309: g_tw_line = 0;
;src/main.c:1310: g_tw_pos = 0;
	xor	a, a
	ld	(#_g_tw_line), a
	ld	(#_g_tw_pos), a
;src/main.c:1311: vdp_print(1, 20, "                              ");
	ld	bc, #___str_137
	push	bc
	push	bc
	ld	l, #0x14
	ld	a, #0x01
	call	_vdp_print
	pop	bc
;src/main.c:1312: vdp_print(1, 21, "                              ");
	push	bc
	push	bc
	ld	l, #0x15
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1313: vdp_print(1, 22, "                              ");
	ld	l, #0x16
	ld	a, #0x01
	call	_vdp_print
00102$:
;src/main.c:1318: vdp_put_char((uint8_t)(1 + g_tw_pos), 20, ' ');
	ld	a, (_g_tw_pos)
	inc	a
	ld	c, a
;src/main.c:1315: if (g_tw_line == 0) {
	ld	a, (_g_tw_line+0)
	or	a, a
	jr	nz, 00126$
;src/main.c:1316: char ch = g_msg1[g_tw_pos];
	ld	hl, #_g_tw_pos
	ld	a, (_g_msg1+0)
	add	a, (hl)
	ld	e, a
	ld	a, (_g_msg1+1)
	adc	a, #0x00
	ld	d, a
	ld	a, (de)
	ld	b, a
;src/main.c:1317: if (ch == 0) {
	or	a, a
	jr	nz, 00108$
;src/main.c:1318: vdp_put_char((uint8_t)(1 + g_tw_pos), 20, ' ');
	ld	a, #0x20
	push	af
	inc	sp
	ld	l, #0x14
	ld	a, c
	call	_vdp_put_char
;src/main.c:1319: g_tw_line = 1;
	ld	hl, #_g_tw_line
	ld	(hl), #0x01
;src/main.c:1320: g_tw_pos = 0;
	xor	a, a
	ld	(#_g_tw_pos), a
	ret
00108$:
;src/main.c:1322: vdp_put_char((uint8_t)(1 + g_tw_pos), 20, (uint8_t)ch);
	push	bc
	inc	sp
	ld	l, #0x14
	ld	a, c
	call	_vdp_put_char
;src/main.c:1323: g_tw_pos++;
	ld	hl, #_g_tw_pos
	inc	(hl)
;src/main.c:1324: if (g_msg1[g_tw_pos] != 0) vdp_put_char((uint8_t)(1 + g_tw_pos), 20, '_');
	ld	hl, #_g_tw_pos
	ld	a, (_g_msg1+0)
	add	a, (hl)
	ld	c, a
	ld	a, (_g_msg1+1)
	adc	a, #0x00
	ld	b, a
	ld	a, (bc)
	or	a, a
	ret	z
	ld	a, (_g_tw_pos)
	inc	a
	ld	h, #0x5f
	push	hl
	inc	sp
	ld	l, #0x14
	call	_vdp_put_char
	ret
00126$:
;src/main.c:1326: } else if (g_tw_line == 1) {
	ld	a, (_g_tw_line)
	dec	a
	jr	nz, 00123$
;src/main.c:1327: char ch = g_msg2[g_tw_pos];
	ld	hl, #_g_tw_pos
	ld	a, (_g_msg2+0)
	add	a, (hl)
	ld	e, a
	ld	a, (_g_msg2+1)
	adc	a, #0x00
	ld	d, a
	ld	a, (de)
	ld	b, a
;src/main.c:1328: if (ch == 0) {
	or	a, a
	jr	nz, 00113$
;src/main.c:1329: vdp_put_char((uint8_t)(1 + g_tw_pos), 21, ' ');
	ld	a, #0x20
	push	af
	inc	sp
	ld	l, #0x15
	ld	a, c
	call	_vdp_put_char
;src/main.c:1330: g_tw_line = 2;
	ld	hl, #_g_tw_line
	ld	(hl), #0x02
;src/main.c:1331: g_tw_pos = 0;
	xor	a, a
	ld	(#_g_tw_pos), a
	ret
00113$:
;src/main.c:1333: vdp_put_char((uint8_t)(1 + g_tw_pos), 21, (uint8_t)ch);
	push	bc
	inc	sp
	ld	l, #0x15
	ld	a, c
	call	_vdp_put_char
;src/main.c:1334: g_tw_pos++;
	ld	hl, #_g_tw_pos
	inc	(hl)
;src/main.c:1335: if (g_msg2[g_tw_pos] != 0) vdp_put_char((uint8_t)(1 + g_tw_pos), 21, '_');
	ld	hl, #_g_tw_pos
	ld	a, (_g_msg2+0)
	add	a, (hl)
	ld	c, a
	ld	a, (_g_msg2+1)
	adc	a, #0x00
	ld	b, a
	ld	a, (bc)
	or	a, a
	ret	z
	ld	a, (_g_tw_pos)
	inc	a
	ld	h, #0x5f
	push	hl
	inc	sp
	ld	l, #0x15
	call	_vdp_put_char
	ret
00123$:
;src/main.c:1337: } else if (g_tw_line == 2) {
	ld	a, (_g_tw_line)
	sub	a, #0x02
	ret	nz
;src/main.c:1338: char ch = g_msg3[g_tw_pos];
	ld	hl, #_g_tw_pos
	ld	a, (_g_msg3+0)
	add	a, (hl)
	ld	e, a
	ld	a, (_g_msg3+1)
	adc	a, #0x00
	ld	d, a
	ld	a, (de)
	ld	b, a
;src/main.c:1339: if (ch == 0) {
	or	a, a
	jr	nz, 00118$
;src/main.c:1340: vdp_put_char((uint8_t)(1 + g_tw_pos), 22, ' ');
	ld	a, #0x20
	push	af
	inc	sp
	ld	l, #0x16
	ld	a, c
	call	_vdp_put_char
;src/main.c:1341: g_tw_line = 3;
	ld	hl, #_g_tw_line
	ld	(hl), #0x03
	ret
00118$:
;src/main.c:1343: vdp_put_char((uint8_t)(1 + g_tw_pos), 22, (uint8_t)ch);
	push	bc
	inc	sp
	ld	l, #0x16
	ld	a, c
	call	_vdp_put_char
;src/main.c:1344: g_tw_pos++;
	ld	hl, #_g_tw_pos
	inc	(hl)
;src/main.c:1345: if (g_msg3[g_tw_pos] != 0) vdp_put_char((uint8_t)(1 + g_tw_pos), 22, '_');
	ld	hl, #_g_tw_pos
	ld	a, (_g_msg3+0)
	add	a, (hl)
	ld	c, a
	ld	a, (_g_msg3+1)
	adc	a, #0x00
	ld	b, a
	ld	a, (bc)
	or	a, a
	ret	z
	ld	a, (_g_tw_pos)
	inc	a
	ld	h, #0x5f
	push	hl
	inc	sp
	ld	l, #0x16
	call	_vdp_put_char
;src/main.c:1348: }
	ret
___str_137:
	.ascii "                              "
	.db 0x00
;src/main.c:1350: static void render_anim_only(void) {
;	---------------------------------
; Function render_anim_only
; ---------------------------------
_render_anim_only:
	call	___sdcc_enter_ix
	ld	hl, #-6
	add	hl, sp
	ld	sp, hl
;src/main.c:1352: for (i = 0; i < MAX_UNITS; i++) {
	ld	bc, #_g_state+57
	ld	-2 (ix), #0x01
	ld	-1 (ix), #0x00
00104$:
;src/main.c:1353: Unit *u = &g_state.units[i];
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	l, a
	ld	h, #0x00
	add	hl, bc
;src/main.c:1354: if (u->type == U_SUMMONER) {
	ld	-4 (ix), l
	ld	-3 (ix), h
	ld	e, (hl)
	dec	e
	jr	nz, 00105$
;src/main.c:1355: int16_t sx = (int16_t)(BOARD_TX + u->x * 3) * 8 + 4;
	pop	de
	pop	hl
	push	hl
	inc	hl
	inc	hl
	push	de
	ld	e, (hl)
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, de
	inc	hl
	inc	hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #0x0004
	add	hl, de
	ex	(sp), hl
;src/main.c:1356: int16_t sy = (int16_t)(BOARD_TY + u->y * 3) * 8 + 4;
	pop	de
	pop	hl
	push	hl
	inc	hl
	inc	hl
	inc	hl
	push	de
	ld	e, (hl)
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, de
	inc	hl
	inc	hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #0x0004
	add	hl, de
	ld	-4 (ix), l
	ld	-3 (ix), h
;src/main.c:1357: uint8_t walk = (g_sel_idx == (int8_t)i && ((g_tick >> 3) & 1));
	ld	e, -1 (ix)
	ld	a, (_g_sel_idx)
	sub	a, e
	jr	nz, 00108$
	ld	a, (_g_tick+0)
	rrca
	rrca
	rrca
	and	a, #0x01
	jr	nz, 00109$
00108$:
	xor	a, a
	jr	00110$
00109$:
	ld	a, #0x01
00110$:
;src/main.c:1358: vdp_set_sprite_attr(spr_idx++, sx, sy, walk ? SPAT_NORA_M_B : SPAT_NORA_B, COL_DYELLOW);
	or	a, a
	jr	z, 00111$
	ld	d, #0x04
	jr	00112$
00111$:
	ld	d, #0x02
00112$:
	ld	a, -2 (ix)
	inc	-2 (ix)
	push	bc
	ld	h, #0x0a
	ld	l, d
	push	hl
	ld	l, -4 (ix)
	ld	h, -3 (ix)
	push	hl
	ld	e, -6 (ix)
	ld	d, -5 (ix)
	call	_vdp_set_sprite_attr
	pop	bc
00105$:
;src/main.c:1352: for (i = 0; i < MAX_UNITS; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x0c
	jp	c, 00104$
;src/main.c:1361: }
	ld	sp, ix
	pop	ix
	ret
;src/main.c:1363: static void render_title_options(void) {
;	---------------------------------
; Function render_title_options
; ---------------------------------
_render_title_options:
	call	___sdcc_enter_ix
	push	af
	push	af
;src/main.c:1365: buf[0] = (char)('0' + ((g_title_stage + 1) / 10));
	ld	hl, #0
	add	hl, sp
	ld	c, l
	ld	b, h
	ld	a, (_g_title_stage)
	ld	h, #0x00
	ld	l, a
	inc	hl
	push	bc
	ld	de, #0x000a
	call	__divsint
	pop	bc
	ld	a, e
	add	a, #0x30
	ld	(bc), a
;src/main.c:1366: buf[1] = (char)('0' + ((g_title_stage + 1) % 10));
	ld	a, (_g_title_stage)
	ld	h, #0x00
	ld	l, a
	inc	hl
	push	bc
	ld	de, #0x000a
	call	__modsint
	pop	bc
	ld	a, e
	add	a, #0x30
	ld	-3 (ix), a
;src/main.c:1367: buf[2] = 0;
	ld	-2 (ix), #0x00
;src/main.c:1368: vdp_put_char(8, 17, (g_title_row == 0) ? '>' : ' ');
	ld	a, (_g_title_row+0)
	or	a, a
	ld	a, #0x3e
	jr	z, 00104$
	ld	a, #0x20
00104$:
	push	bc
	push	af
	inc	sp
	ld	l, #0x11
	ld	a, #0x08
	call	_vdp_put_char
;src/main.c:1369: vdp_print(18, 17, buf);
	ld	l, #0x11
	ld	a, #0x12
	call	_vdp_print
;src/main.c:1370: vdp_put_char(8, 18, (g_title_row == 1) ? '>' : ' ');
	ld	a, (_g_title_row)
	dec	a
	ld	a, #0x3e
	jr	z, 00106$
	ld	a, #0x20
00106$:
	push	af
	inc	sp
	ld	l, #0x12
	ld	a, #0x08
	call	_vdp_put_char
;src/main.c:1371: vdp_print(17, 18, g_hard_mode ? "HARD" : "EASY");
	ld	a, (_g_hard_mode+0)
	or	a, a
	jr	z, 00107$
	ld	bc, #___str_138+0
	jr	00108$
00107$:
	ld	bc, #___str_139+0
00108$:
	push	bc
	ld	l, #0x12
	ld	a, #0x11
	call	_vdp_print
;src/main.c:1372: }
	ld	sp, ix
	pop	ix
	ret
___str_138:
	.ascii "HARD"
	.db 0x00
___str_139:
	.ascii "EASY"
	.db 0x00
;src/main.c:1374: static void draw_title_screen(void) {
;	---------------------------------
; Function draw_title_screen
; ---------------------------------
_draw_title_screen:
	call	___sdcc_enter_ix
	dec	sp
;src/main.c:1376: psg_set_bgm(BGM_NONE);
	ld	a, #0x02
	call	_psg_set_bgm
;src/main.c:1377: for (y = 0; y < 24; y++) {
	ld	l, #0x00
;src/main.c:1378: for (x = 0; x < 32; x++) {
00118$:
	ld	h, #0x00
00104$:
;src/main.c:1379: vdp_put_char(x, y, ' ');
	push	hl
	ld	a, #0x20
	push	af
	inc	sp
	ld	a, h
	call	_vdp_put_char
	pop	hl
;src/main.c:1378: for (x = 0; x < 32; x++) {
	inc	h
	ld	a, h
	sub	a, #0x20
	jr	c, 00104$
;src/main.c:1377: for (y = 0; y < 24; y++) {
	inc	l
	ld	a, l
	sub	a, #0x18
	jr	c, 00118$
;src/main.c:1384: for (i = 0; i < TITLE_TILE_COUNT; i++) {
	ld	-1 (ix), #0x00
00108$:
;src/main.c:1385: uint16_t off = (uint16_t)TITLE_TILE_IDS[i] * 8;
	ld	l, -1 (ix)
	ld	h, #0x00
	ld	de, #_TITLE_TILE_IDS
	add	hl, de
	ld	l, (hl)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	c, l
	ld	b, h
;src/main.c:1386: vdp_write((uint16_t)(VRAM_PGT + off), &TITLE_PATS[(uint16_t)i * 8], 8);
	ld	l, -1 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	a, #<(_TITLE_PATS)
	add	a, l
	ld	e, a
	ld	a, #>(_TITLE_PATS)
	adc	a, h
	ld	d, a
	push	hl
	push	bc
	ld	hl, #0x0008
	push	hl
	ld	l, c
	ld	h, b
	call	_vdp_write
	pop	bc
	pop	hl
;src/main.c:1387: vdp_write((uint16_t)(VRAM_PCT + off), &TITLE_COLS[(uint16_t)i * 8], 8);
	ld	de, #_TITLE_COLS
	add	hl, de
	ex	de, hl
	ld	hl, #0x2000
	add	hl, bc
	ld	bc, #0x0008
	push	bc
	call	_vdp_write
;src/main.c:1384: for (i = 0; i < TITLE_TILE_COUNT; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	sub	a, #0x66
	jr	c, 00108$
;src/main.c:1389: vdp_write(VRAM_PNT, TITLE_MAP, 32 * 8);
	ld	hl, #0x0100
	push	hl
	ld	de, #_TITLE_MAP
	ld	h, #0x18
	call	_vdp_write
;src/main.c:1391: vdp_print(6, 14, "PUSH SPACE TO START");
	ld	hl, #___str_140
	push	hl
	ld	l, #0x0e
	ld	a, #0x06
	call	_vdp_print
;src/main.c:1392: vdp_print(8, 17, " STAGE: < 01 >");
	ld	hl, #___str_141
	push	hl
	ld	l, #0x11
	ld	a, #0x08
	call	_vdp_print
;src/main.c:1393: vdp_print(8, 18, " MODE : <EASY>");
	ld	hl, #___str_142
	push	hl
	ld	l, #0x12
	ld	a, #0x08
	call	_vdp_print
;src/main.c:1394: render_title_options();
	call	_render_title_options
;src/main.c:1395: vdp_print(1, 21, "(C) 2022,2026 MSX-MAGAZINE.COM");
	ld	hl, #___str_143
	push	hl
	ld	l, #0x15
	ld	a, #0x01
	call	_vdp_print
;src/main.c:1396: vdp_print(2, 22, "TAK.H / ALL RIGHTS RESERVED.");
	ld	hl, #___str_144
	push	hl
	ld	l, #0x16
	ld	a, #0x02
	call	_vdp_print
;src/main.c:1398: vdp_hide_sprites_from(0);
	xor	a, a
	call	_vdp_hide_sprites_from
;src/main.c:1399: }
	inc	sp
	pop	ix
	ret
___str_140:
	.ascii "PUSH SPACE TO START"
	.db 0x00
___str_141:
	.ascii " STAGE: < 01 >"
	.db 0x00
___str_142:
	.ascii " MODE : <EASY>"
	.db 0x00
___str_143:
	.ascii "(C) 2022,2026 MSX-MAGAZINE.COM"
	.db 0x00
___str_144:
	.ascii "TAK.H / ALL RIGHTS RESERVED."
	.db 0x00
;src/main.c:1401: void main(void) {
;	---------------------------------
; Function main
; ---------------------------------
_main::
	call	___sdcc_enter_ix
	ld	hl, #-14
	add	hl, sp
	ld	sp, hl
;src/main.c:1402: uint8_t prev_stick = 0, prev_trig = 0;
	ld	-1 (ix), #0x00
	ld	-14 (ix), #0x00
;src/main.c:1403: uint8_t prev_k4 = 0xFF, prev_k5 = 0xFF, prev_k3 = 0xFF, prev_k0 = 0xFF, prev_k7 = 0xFF;
	ld	-13 (ix), #0xff
	ld	-12 (ix), #0xff
	ld	-11 (ix), #0xff
	ld	-10 (ix), #0xff
;src/main.c:1405: vdp_init_screen2();
	call	_vdp_init_screen2
;src/main.c:1406: psg_init();
	call	_psg_init
;src/main.c:1407: init_gfx_assets();
	call	_init_gfx_assets
;src/main.c:1408: g_on_title = 1;
	ld	hl, #_g_on_title
	ld	(hl), #0x01
;src/main.c:1409: draw_title_screen();
	call	_draw_title_screen
;src/main.c:1411: while (1) {
00228$:
;src/main.c:1412: uint8_t st, tr, k0, k3, k4, k5, k7, esc_pressed, dirty = 0;
	ld	c, #0x00
;src/main.c:1413: vdp_wait_vblank();
	push	bc
	call	_vdp_wait_vblank
;src/main.c:1414: psg_update();
	call	_psg_update
	pop	bc
;src/main.c:1415: g_tick++;
	ld	hl, (_g_tick)
	inc	hl
;src/main.c:1418: if ((g_tick & 15) == 0) {
	ld	(_g_tick), hl
	ld	-3 (ix), l
	ld	-2 (ix), h
;src/main.c:1417: if (g_on_title) {
	ld	a, (_g_on_title+0)
	or	a, a
	jp	z, 00125$
;src/main.c:1418: if ((g_tick & 15) == 0) {
	ld	a, -3 (ix)
	and	a, #0x0f
	jr	nz, 00102$
;src/main.c:1419: vdp_print(6, 14, ((g_tick & 32) == 0) ? "PUSH SPACE TO START" : "                   ");
	ld	a, (_g_tick+0)
	rlca
	rlca
	rlca
	jr	c, 00238$
	ld	de, #___str_145+0
	jr	00239$
00238$:
	ld	de, #___str_146+0
00239$:
	push	de
	ld	l, #0x0e
	ld	a, #0x06
	call	_vdp_print
00102$:
;src/main.c:1421: st = input_read_stick();
	call	_input_read_stick
	ld	c, a
;src/main.c:1422: tr = input_read_trig();
	push	bc
	call	_input_read_trig
	pop	bc
	ld	b, a
;src/main.c:1423: k7 = input_read_key_row(7);
	push	bc
	ld	a, #0x07
	call	_input_read_key_row
	pop	bc
	ld	-2 (ix), a
;src/main.c:1424: if (st != 0 && st != prev_stick) {
	ld	a, c
	or	a, a
	jr	z, 00117$
	ld	a, c
	sub	a, -1 (ix)
	jr	z, 00117$
;src/main.c:1425: if (st == 1 || st == 5) {
	ld	a, c
	dec	a
	jr	z, 00112$
	ld	a, c
	sub	a, #0x05
	jr	nz, 00113$
00112$:
;src/main.c:1426: g_title_row = (uint8_t)(1 - g_title_row);
	ld	a, (_g_title_row)
	ld	e, a
	ld	a, #0x01
	sub	a, e
	ld	(#_g_title_row), a
;src/main.c:1427: render_title_options();
	push	bc
	call	_render_title_options
;src/main.c:1428: psg_play_sfx(SFX_CURSOR);
	ld	a, #0x01
	call	_psg_play_sfx
	pop	bc
	jr	00117$
00113$:
;src/main.c:1429: } else if (st == 7 || st == 3) {
	ld	a, c
	sub	a, #0x07
	ld	a, #0x01
	jr	z, 00865$
	xor	a, a
00865$:
	ld	e, a
	or	a, a
	jr	nz, 00109$
	ld	a, c
	sub	a, #0x03
	jr	nz, 00117$
00109$:
;src/main.c:1430: if (g_title_row == 0) {
	ld	a, (_g_title_row+0)
;src/main.c:1431: if (st == 7) {
	or	a, a
	jr	nz, 00107$
	or	a, e
	jr	z, 00104$
;src/main.c:1432: g_title_stage = (g_title_stage > 0) ? (uint8_t)(g_title_stage - 1) : (uint8_t)(NUM_STAGES - 1);
	ld	a, (_g_title_stage+0)
	or	a, a
	jr	z, 00240$
	ld	a, (_g_title_stage)
	dec	a
	jr	00241$
00240$:
	ld	a, #0x0b
00241$:
	ld	(#_g_title_stage), a
	jr	00108$
00104$:
;src/main.c:1434: g_title_stage = (uint8_t)((g_title_stage + 1) % NUM_STAGES);
	ld	a, (_g_title_stage)
	ld	l, a
	ld	h, #0x00
	inc	hl
	push	bc
	ld	de, #0x000c
	call	__modsint
	pop	bc
	ld	hl, #_g_title_stage
	ld	(hl), e
	jr	00108$
00107$:
;src/main.c:1437: g_hard_mode = (uint8_t)(1 - g_hard_mode);
	ld	a, (_g_hard_mode)
	ld	e, a
	ld	a, #0x01
	sub	a, e
	ld	(#_g_hard_mode), a
00108$:
;src/main.c:1439: render_title_options();
	push	bc
	call	_render_title_options
;src/main.c:1440: psg_play_sfx(SFX_CURSOR);
	ld	a, #0x01
	call	_psg_play_sfx
	pop	bc
00117$:
;src/main.c:1443: if ((tr && !prev_trig) || (((k7 & 0x80) == 0) && ((prev_k7 & 0x80) != 0))) {
	ld	a, b
	or	a, a
	jr	z, 00123$
	ld	a, -14 (ix)
	or	a, a
	jr	z, 00119$
00123$:
	bit	7, -2 (ix)
	jr	nz, 00120$
	bit	7, -10 (ix)
	jr	z, 00120$
00119$:
;src/main.c:1444: psg_play_sfx(SFX_SELECT);
	push	bc
	ld	a, #0x02
	call	_psg_play_sfx
	pop	bc
;src/main.c:1445: g_on_title = 0;
	xor	a, a
	ld	(#_g_on_title), a
;src/main.c:1446: vdp_init_screen2();
	push	bc
	call	_vdp_init_screen2
;src/main.c:1447: init_gfx_assets();
	call	_init_gfx_assets
;src/main.c:1448: draw_temple_backdrop();
	call	_draw_temple_backdrop
;src/main.c:1449: load_stage(g_title_stage);
	ld	a, (_g_title_stage)
	call	_load_stage
;src/main.c:1450: render_board_and_hud();
	call	_render_board_and_hud
	pop	bc
00120$:
;src/main.c:1452: prev_stick = st;
	ld	-1 (ix), c
;src/main.c:1453: prev_trig = tr;
	ld	-14 (ix), b
;src/main.c:1454: prev_k7 = k7;
	ld	a, -2 (ix)
	ld	-10 (ix), a
;src/main.c:1455: continue;
	jp	00228$
00125$:
;src/main.c:1458: if ((g_tick & 1) == 0 && !g_menu_open) step_typewriter();
	bit	0, -3 (ix)
	jr	nz, 00127$
	ld	a, (_g_menu_open+0)
	or	a, a
	jr	nz, 00127$
	push	bc
	call	_step_typewriter
	pop	bc
00127$:
;src/main.c:1459: if ((g_tick & 7) == 0 && !g_menu_open && g_banner_timer == 0) render_anim_only();
	ld	hl, (_g_tick)
	ld	a, l
	and	a, #0x07
	jr	nz, 00130$
	ld	a, (_g_menu_open+0)
	or	a, a
	jr	nz, 00130$
	ld	a, (_g_banner_timer+0)
	or	a, a
	jr	nz, 00130$
	push	bc
	call	_render_anim_only
	pop	bc
00130$:
;src/main.c:1461: if (g_combat_pause > 0) {
	ld	a, (_g_combat_pause+0)
	or	a, a
	jr	z, 00134$
;src/main.c:1462: g_combat_pause--;
	ld	hl, #_g_combat_pause
	dec	(hl)
;src/main.c:1463: continue;
	jp	00228$
00134$:
;src/main.c:1465: if (g_banner_timer > 0) {
	ld	a, (_g_banner_timer+0)
	or	a, a
	jr	z, 00142$
;src/main.c:1466: if (!g_banner_drawn) {
	ld	a, (_g_banner_drawn+0)
	or	a, a
	jr	nz, 00138$
;src/main.c:1468: for (by = 8; by <= 10; by++) {
	ld	l, #0x08
;src/main.c:1469: for (bx = 5; bx < 27; bx++) {
00344$:
	ld	h, #0x05
00230$:
;src/main.c:1470: vdp_put_char(bx, by, ' ');
	push	hl
	ld	a, #0x20
	push	af
	inc	sp
	ld	a, h
	call	_vdp_put_char
	pop	hl
;src/main.c:1469: for (bx = 5; bx < 27; bx++) {
	inc	h
	ld	a, h
	sub	a, #0x1b
	jr	c, 00230$
;src/main.c:1468: for (by = 8; by <= 10; by++) {
	inc	l
	ld	a, #0x0a
	sub	a, l
	jr	nc, 00344$
;src/main.c:1473: vdp_draw_box(5, 8, 22, 3);
	ld	hl, #0x316
	push	hl
	ld	l, #0x08
	ld	a, #0x05
	call	_vdp_draw_box
;src/main.c:1474: vdp_print(6, 9, g_banner_title);
	ld	hl, (_g_banner_title)
	push	hl
	ld	l, #0x09
	ld	a, #0x06
	call	_vdp_print
;src/main.c:1475: g_banner_drawn = 1;
	ld	hl, #_g_banner_drawn
	ld	(hl), #0x01
00138$:
;src/main.c:1477: g_banner_timer--;
	ld	hl, #_g_banner_timer
	dec	(hl)
;src/main.c:1478: if (g_banner_timer == 0) {
	ld	a, (_g_banner_timer+0)
	or	a, a
	jp	nz, 00228$
;src/main.c:1479: psg_set_bgm(g_banner_bgm);
	ld	a, (_g_banner_bgm)
	call	_psg_set_bgm
;src/main.c:1480: render_board_and_hud();
	call	_render_board_and_hud
;src/main.c:1482: continue;
	jp	00228$
00142$:
;src/main.c:1484: if (g_enemy_phase) {
	ld	a, (_g_enemy_phase+0)
	or	a, a
	jr	z, 00146$
;src/main.c:1485: if (step_enemy_phase()) render_board_and_hud();
	call	_step_enemy_phase
	or	a, a
	jp	z, 00228$
	call	_render_board_and_hud
;src/main.c:1486: continue;
	jp	00228$
00146$:
;src/main.c:1489: st = input_read_stick();
	push	bc
	call	_input_read_stick
	ld	-9 (ix), a
;src/main.c:1490: tr = input_read_trig();
	call	_input_read_trig
	ld	-8 (ix), a
;src/main.c:1491: k0 = input_read_key_row(0);
	xor	a, a
	call	_input_read_key_row
;src/main.c:1492: k3 = input_read_key_row(3);
	ld	a, #0x03
	call	_input_read_key_row
	ld	-7 (ix), a
;src/main.c:1493: k4 = input_read_key_row(4);
	ld	a, #0x04
	call	_input_read_key_row
;src/main.c:1494: k5 = input_read_key_row(5);
	ld	-6 (ix), a
	ld	a, #0x05
	call	_input_read_key_row
;src/main.c:1495: k7 = input_read_key_row(7); /* Row 7 bit 2 = ESC */
	ld	-5 (ix), a
	ld	a, #0x07
	call	_input_read_key_row
	pop	bc
	ld	-4 (ix), a
;src/main.c:1497: esc_pressed = ((k7 & 0x04) == 0) && ((prev_k7 & 0x04) != 0);
	bit	2, -4 (ix)
	jr	nz, 00242$
	bit	2, -10 (ix)
	jr	nz, 00243$
00242$:
	ld	b, #0x00
	jr	00244$
00243$:
	ld	b, #0x01
00244$:
;src/main.c:1499: if (esc_pressed) {
	ld	a, b
	or	a, a
	jr	z, 00223$
;src/main.c:1500: if (g_menu_open) g_menu_open = 0;
	ld	a, (_g_menu_open+0)
	or	a, a
	jr	z, 00148$
	xor	a, a
	ld	(#_g_menu_open), a
	jr	00149$
00148$:
;src/main.c:1501: else open_context_menu();
	call	_open_context_menu
00149$:
;src/main.c:1502: psg_play_sfx(SFX_SELECT);
	ld	a, #0x02
	call	_psg_play_sfx
;src/main.c:1503: dirty = 1;
	ld	c, #0x01
	jp	00224$
00223$:
;src/main.c:1424: if (st != 0 && st != prev_stick) {
	ld	a, -1 (ix)
	sub	a, -9 (ix)
	ld	a, #0x01
	jr	z, 00880$
	xor	a, a
00880$:
	ld	-3 (ix), a
;src/main.c:1425: if (st == 1 || st == 5) {
	ld	a, -9 (ix)
	dec	a
	ld	a, #0x01
	jr	z, 00882$
	xor	a, a
00882$:
	ld	-2 (ix), a
	ld	a, -9 (ix)
	sub	a, #0x05
	ld	a, #0x01
	jr	z, 00884$
	xor	a, a
00884$:
	ld	-1 (ix), a
;src/main.c:1504: } else if (g_menu_open) {
	ld	a, (_g_menu_open+0)
	or	a, a
	jr	z, 00220$
;src/main.c:1505: if (st != 0 && st != prev_stick) {
	ld	a, -9 (ix)
	or	a, a
	jr	z, 00156$
	bit	0, -3 (ix)
	jr	nz, 00156$
;src/main.c:1506: if (st == 1) {
	ld	a, -2 (ix)
	or	a, a
	jr	z, 00153$
;src/main.c:1507: g_menu_idx = (g_menu_idx == 0) ? (uint8_t)(g_menu_count - 1) : (uint8_t)(g_menu_idx - 1);
	ld	a, (_g_menu_idx+0)
	or	a, a
	jr	nz, 00245$
	ld	a, (_g_menu_count)
	dec	a
	jr	00246$
00245$:
	ld	a, (_g_menu_idx)
	dec	a
00246$:
	ld	(#_g_menu_idx), a
;src/main.c:1508: psg_play_sfx(SFX_CURSOR);
	ld	a, #0x01
	call	_psg_play_sfx
;src/main.c:1509: dirty = 1;
	ld	c, #0x01
	jr	00156$
00153$:
;src/main.c:1510: } else if (st == 5) {
	ld	a, -1 (ix)
	or	a, a
	jr	z, 00156$
;src/main.c:1511: g_menu_idx = (uint8_t)((g_menu_idx + 1) % g_menu_count);
	ld	a, (_g_menu_idx)
	ld	l, a
	ld	h, #0x00
	inc	hl
	ld	a, (_g_menu_count+0)
	ld	d, #0x00
	ld	e, a
	call	__modsint
	ld	hl, #_g_menu_idx
	ld	(hl), e
;src/main.c:1512: psg_play_sfx(SFX_CURSOR);
	ld	a, #0x01
	call	_psg_play_sfx
;src/main.c:1513: dirty = 1;
	ld	c, #0x01
00156$:
;src/main.c:1516: if (tr != 0 && prev_trig == 0) {
	ld	a, -8 (ix)
	or	a, a
	jp	z, 00224$
	ld	a, -14 (ix)
	or	a, a
	jp	nz, 00224$
;src/main.c:1517: exec_menu_cmd();
	call	_exec_menu_cmd
;src/main.c:1518: dirty = 1;
	ld	c, #0x01
	jp	00224$
00220$:
;src/main.c:1521: if (st != 0 && st != prev_stick) {
	ld	a, -9 (ix)
	or	a, a
	jr	z, 00177$
	bit	0, -3 (ix)
	jr	nz, 00177$
;src/main.c:1522: if (st == 1 && g_cur_y > 0) { g_cur_y--; psg_play_sfx(SFX_CURSOR); dirty = 1; }
	ld	a, -2 (ix)
	or	a, a
	jr	z, 00173$
	ld	a, (_g_cur_y+0)
	or	a, a
	jr	z, 00173$
	ld	hl, #_g_cur_y
	dec	(hl)
	ld	a, #0x01
	call	_psg_play_sfx
	ld	c, #0x01
	jr	00177$
00173$:
;src/main.c:1523: else if (st == 5 && g_cur_y < GRID_H - 1) { g_cur_y++; psg_play_sfx(SFX_CURSOR); dirty = 1; }
	ld	a, -1 (ix)
	or	a, a
	jr	z, 00169$
	ld	a, (_g_cur_y+0)
	sub	a, #0x04
	jr	nc, 00169$
	ld	hl, #_g_cur_y
	inc	(hl)
	ld	a, #0x01
	call	_psg_play_sfx
	ld	c, #0x01
	jr	00177$
00169$:
;src/main.c:1524: else if (st == 7 && g_cur_x > 0) { g_cur_x--; psg_play_sfx(SFX_CURSOR); dirty = 1; }
	ld	a, -9 (ix)
	sub	a, #0x07
	jr	nz, 00165$
	ld	a, (_g_cur_x+0)
	or	a, a
	jr	z, 00165$
	ld	hl, #_g_cur_x
	dec	(hl)
	ld	a, #0x01
	call	_psg_play_sfx
	ld	c, #0x01
	jr	00177$
00165$:
;src/main.c:1525: else if (st == 3 && g_cur_x < GRID_W - 1) { g_cur_x++; psg_play_sfx(SFX_CURSOR); dirty = 1; }
	ld	a, -9 (ix)
	sub	a, #0x03
	jr	nz, 00177$
	ld	a, (_g_cur_x+0)
	sub	a, #0x08
	jr	nc, 00177$
	ld	hl, #_g_cur_x
	inc	(hl)
	ld	a, #0x01
	call	_psg_play_sfx
	ld	c, #0x01
00177$:
;src/main.c:1527: if (((k4 & 0x04) == 0) && ((prev_k4 & 0x04) != 0)) { /* M: Mute BGM */
	bit	2, -6 (ix)
	jr	nz, 00180$
	bit	2, -13 (ix)
	jr	z, 00180$
;src/main.c:1528: psg_toggle_bgm();
	push	bc
	call	_psg_toggle_bgm
	pop	bc
00180$:
;src/main.c:1530: if (tr != 0 && prev_trig == 0) {
	ld	a, -8 (ix)
	or	a, a
	jr	z, 00183$
	ld	a, -14 (ix)
	or	a, a
	jr	nz, 00183$
;src/main.c:1531: handle_confirm();
	call	_handle_confirm
;src/main.c:1532: dirty = 1;
	ld	c, #0x01
00183$:
;src/main.c:1534: if (((k5 & 0x01) == 0) && ((prev_k5 & 0x01) != 0) && g_sel_idx >= 0) {
	ld	a, (_g_sel_idx+0)
	rlca
	and	a, #0x01
	ld	b, a
;src/main.c:1535: if (g_state.units[g_sel_idx].type == U_SUMMONER && !g_state.units[g_sel_idx].swapped) {
	ld	a, (_g_sel_idx+0)
	add	a, a
	add	a, a
	add	a, a
	ld	e, a
;src/main.c:1534: if (((k5 & 0x01) == 0) && ((prev_k5 & 0x01) != 0) && g_sel_idx >= 0) {
	bit	0, -5 (ix)
	jr	nz, 00189$
	bit	0, -12 (ix)
	jr	z, 00189$
	bit	0, b
	jr	nz, 00189$
;src/main.c:1535: if (g_state.units[g_sel_idx].type == U_SUMMONER && !g_state.units[g_sel_idx].swapped) {
	ld	hl, #_g_state+57
	ld	d, #0x00
	add	hl, de
	ld	d, (hl)
	dec	d
	jr	nz, 00189$
	push	hl
	pop	iy
	ld	a, 6 (iy)
	or	a, a
	jr	nz, 00189$
;src/main.c:1536: g_mode_swap = !g_mode_swap;
	ld	a, (_g_mode_swap+0)
	sub	a, #0x01
	ld	a, #0x00
	rla
	ld	(#_g_mode_swap), a
;src/main.c:1537: dirty = 1;
	ld	c, #0x01
00189$:
;src/main.c:1540: if (((k5 & 0x10) == 0) && ((prev_k5 & 0x10) != 0) && g_sel_idx >= 0) { /* W: Wait */
	bit	4, -5 (ix)
	jr	nz, 00193$
	bit	4, -12 (ix)
	jr	z, 00193$
	bit	0, b
	jr	nz, 00193$
;src/main.c:1541: g_state.units[g_sel_idx].acted = 1;
	ld	hl, #_g_state+57
	ld	d, #0x00
	add	hl, de
	ld	bc, #0x0005
	add	hl, bc
	ld	(hl), #0x01
;src/main.c:1542: g_sel_idx = -1;
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
;src/main.c:1543: clear_highlights();
	call	_clear_highlights
;src/main.c:1544: dirty = 1;
	ld	c, #0x01
00193$:
;src/main.c:1546: if (((k3 & 0x02) == 0) && ((prev_k3 & 0x02) != 0)) { /* E: End Turn */
	bit	1, -7 (ix)
	jr	nz, 00197$
	bit	1, -11 (ix)
	jr	z, 00197$
;src/main.c:1547: g_sel_idx = -1;
	ld	hl, #_g_sel_idx
	ld	(hl), #0xff
;src/main.c:1548: clear_highlights();
	call	_clear_highlights
;src/main.c:1549: begin_enemy_phase();
	call	_begin_enemy_phase
;src/main.c:1550: dirty = 1;
	ld	c, #0x01
00197$:
;src/main.c:1552: if (((k4 & 0x80) == 0) && ((prev_k4 & 0x80) != 0)) { /* R: Reset */
	bit	7, -6 (ix)
	jr	nz, 00200$
	bit	7, -13 (ix)
	jr	z, 00200$
;src/main.c:1553: load_stage(g_stage_idx);
	ld	a, (_g_stage_idx)
	call	_load_stage
;src/main.c:1554: dirty = 1;
	ld	c, #0x01
00200$:
;src/main.c:1556: if (((k7 & 0x01) == 0) && ((prev_k7 & 0x01) != 0)) { /* F4: Stage Select (Next Stage) */
	bit	0, -4 (ix)
	jr	nz, 00203$
	bit	0, -10 (ix)
	jr	z, 00203$
;src/main.c:1557: psg_play_sfx(SFX_SELECT);
	ld	a, #0x02
	call	_psg_play_sfx
;src/main.c:1558: load_stage((uint8_t)((g_stage_idx + 1) % NUM_STAGES));
	ld	a, (_g_stage_idx)
	ld	h, #0x00
	ld	l, a
	inc	hl
	ld	de, #0x000c
	call	__modsint
	ld	a, e
	call	_load_stage
;src/main.c:1559: dirty = 1;
	ld	c, #0x01
00203$:
;src/main.c:1561: if (((k7 & 0x02) == 0) && ((prev_k7 & 0x02) != 0)) { /* F5: Evolve all allies cheat */
	bit	1, -4 (ix)
	jp	nz, 00224$
	bit	1, -10 (ix)
	jr	z, 00224$
;src/main.c:1563: for (ui = 0; ui < MAX_UNITS; ui++) {
	ld	c, #0x00
00234$:
;src/main.c:1564: Unit *eu = &g_state.units[ui];
	ld	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, #<((_g_state + 57))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_g_state + 57))
	ld	d, a
;src/main.c:1565: if (eu->type == U_WOLF) { eu->type = U_FENRIR; eu->evolved = 1; }
	ld	-3 (ix), e
	ld	-2 (ix), d
	ld	l, e
	ld	h, d
	ld	a, (hl)
	ld	-1 (ix), a
	inc	de
	inc	de
	inc	de
	inc	de
	ld	a, -1 (ix)
	sub	a, #0x02
	jr	nz, 00211$
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), #0x05
	ld	a, #0x01
	ld	(de), a
	jr	00235$
00211$:
;src/main.c:1566: else if (eu->type == U_GRIFFON) { eu->type = U_PEGASUS; eu->evolved = 1; }
	ld	a, -1 (ix)
	sub	a, #0x03
	jr	nz, 00208$
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), #0x06
	ld	a, #0x01
	ld	(de), a
	jr	00235$
00208$:
;src/main.c:1567: else if (eu->type == U_BASILISK) { eu->type = U_HYDRA; eu->evolved = 1; }
	ld	a, -1 (ix)
	sub	a, #0x04
	jr	nz, 00235$
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	(hl), #0x07
	ld	a, #0x01
	ld	(de), a
00235$:
;src/main.c:1563: for (ui = 0; ui < MAX_UNITS; ui++) {
	inc	c
	ld	a, c
	sub	a, #0x0c
	jr	c, 00234$
;src/main.c:1569: g_msg1 = "CHEAT: ALL EVOLVED!";
	ld	hl, #___str_147
	ld	(_g_msg1), hl
;src/main.c:1570: g_msg2 = "F5 TEST MODE";
	ld	hl, #___str_148
	ld	(_g_msg2), hl
;src/main.c:1571: if (g_sel_idx >= 0) compute_actions(g_sel_idx);
	ld	a, (_g_sel_idx+0)
	bit	7, a
	jr	nz, 00215$
	ld	a, (_g_sel_idx)
	call	_compute_actions
00215$:
;src/main.c:1572: dirty = 1;
	ld	c, #0x01
00224$:
;src/main.c:1576: if (dirty) render_board_and_hud();
	ld	a, c
	or	a, a
	jr	z, 00226$
	call	_render_board_and_hud
00226$:
;src/main.c:1578: prev_stick = st;
	ld	a, -9 (ix)
	ld	-1 (ix), a
;src/main.c:1579: prev_trig = tr;
	ld	a, -8 (ix)
	ld	-14 (ix), a
;src/main.c:1581: prev_k3 = k3;
	ld	a, -7 (ix)
	ld	-11 (ix), a
;src/main.c:1582: prev_k4 = k4;
	ld	a, -6 (ix)
	ld	-13 (ix), a
;src/main.c:1583: prev_k5 = k5;
	ld	a, -5 (ix)
	ld	-12 (ix), a
;src/main.c:1584: prev_k7 = k7;
	ld	a, -4 (ix)
	ld	-10 (ix), a
;src/main.c:1586: }
	jp	00228$
___str_145:
	.ascii "PUSH SPACE TO START"
	.db 0x00
___str_146:
	.ascii "                   "
	.db 0x00
___str_147:
	.ascii "CHEAT: ALL EVOLVED!"
	.db 0x00
___str_148:
	.ascii "F5 TEST MODE"
	.db 0x00
	.area _CODE
___str_149:
	.ascii "SELECT AN ALLY UNIT"
	.db 0x00
___str_150:
	.ascii "TO MOVE OR ATTACK."
	.db 0x00
___str_151:
	.db 0x00
	.area _INITIALIZER
__xinit__g_stage_idx:
	.db #0x00	; 0
__xinit__g_cur_x:
	.db #0x00	; 0
__xinit__g_cur_y:
	.db #0x02	; 2
__xinit__g_sel_idx:
	.db #0xff	; -1
__xinit__g_mode_swap:
	.db #0x00	; 0
__xinit__g_tick:
	.dw #0x0000
__xinit__g_msg1:
	.dw ___str_149
__xinit__g_msg2:
	.dw ___str_150
__xinit__g_msg3:
	.dw ___str_151
__xinit__g_tw_prev1:
	.dw #0x0000
__xinit__g_tw_prev2:
	.dw #0x0000
__xinit__g_tw_prev3:
	.dw #0x0000
__xinit__g_tw_line:
	.db #0x00	; 0
__xinit__g_tw_pos:
	.db #0x00	; 0
__xinit__g_enemy_phase:
	.db #0x00	; 0
__xinit__g_enemy_idx:
	.db #0x00	; 0
__xinit__g_enemy_timer:
	.db #0x00	; 0
__xinit__g_combat_pause:
	.db #0x00	; 0
__xinit__g_banner_timer:
	.db #0x00	; 0
__xinit__g_banner_bgm:
	.db #0x00	; 0
__xinit__g_banner_drawn:
	.db #0x00	; 0
__xinit__g_banner_title:
	.dw ___str_151
__xinit__g_on_title:
	.db #0x01	; 1
__xinit__g_title_stage:
	.db #0x00	; 0
__xinit__g_title_row:
	.db #0x00	; 0
__xinit__g_hard_mode:
	.db #0x00	; 0
__xinit__g_menu_open:
	.db #0x00	; 0
__xinit__g_menu_idx:
	.db #0x00	; 0
__xinit__g_menu_count:
	.db #0x00	; 0
	.area _CABS (ABS)
