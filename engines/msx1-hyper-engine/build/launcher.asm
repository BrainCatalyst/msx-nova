;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module launcher
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _launcher_module
	.globl _switch_engine_mode
	.globl _psg_play_sfx
	.globl _psg_play_bgm
	.globl _vdp_load_hud_font
	.globl _vdp_print_hud
	.globl _vdp_set_sprite
	.globl _vdp_clear_sprites
	.globl _vdp_clear_pnt
	.globl _vdp_write_reg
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
_menu_cursor:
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
;src/launcher.c:10: static void launcher_draw_menu(void) {
;	---------------------------------
; Function launcher_draw_menu
; ---------------------------------
_launcher_draw_menu:
	call	___sdcc_enter_ix
	dec	sp
;src/launcher.c:25: for (i = 0; i < 4; i++) {
	ld	c, #0x00
00102$:
;src/launcher.c:26: uint8_t row = (uint8_t)(5 + i * 3);
	ld	a, c
	ld	e, a
	add	a, a
	add	a, e
	add	a, #0x05
	ld	-1 (ix), a
;src/launcher.c:27: vdp_print_hud(1, row, (i == menu_cursor) ? ">" : " ");
	ld	a, (_menu_cursor)
	sub	a, c
	jr	nz, 00106$
	ld	de, #___str_8
	jr	00107$
00106$:
	ld	de, #___str_9
00107$:
	push	bc
	push	de
	ld	l, -1 (ix)
	ld	a, #0x01
	call	_vdp_print_hud
	pop	bc
;src/launcher.c:28: vdp_print_hud(2, row, titles[i]);
	ld	e, c
	ld	d, #0x00
	ex	de, hl
	add	hl, hl
	ex	de, hl
	ld	hl, #_launcher_draw_menu_titles_10000_33
	add	hl, de
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	push	bc
	push	de
	push	hl
	ld	l, -1 (ix)
	ld	a, #0x02
	call	_vdp_print_hud
	pop	de
	pop	bc
;src/launcher.c:29: vdp_print_hud(2, (uint8_t)(row + 1), tags[i]);
	ld	hl, #_launcher_draw_menu_tags_10000_33
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	l, -1 (ix)
	inc	l
	push	bc
	push	de
	ld	a, #0x02
	call	_vdp_print_hud
	pop	bc
;src/launcher.c:25: for (i = 0; i < 4; i++) {
	inc	c
	ld	a, c
	sub	a, #0x04
	jr	c, 00102$
;src/launcher.c:32: vdp_print_hud(1, 18, scroll_step_shift ? "F2:SCROLL [2-DOT 4-STEP] " : "F2:SCROLL [1-DOT 8-STEP] ");
	ld	a, (_scroll_step_shift+0)
	or	a, a
	jr	z, 00108$
	ld	bc, #___str_10+0
	jr	00109$
00108$:
	ld	bc, #___str_11+0
00109$:
	push	bc
	ld	l, #0x12
	ld	a, #0x01
	call	_vdp_print_hud
;src/launcher.c:33: vdp_print_hud(1, 19, debug_cpu_meter   ? "F3:CPU METER [ON ]       " : "F3:CPU METER [OFF]       ");
	ld	a, (_debug_cpu_meter+0)
	or	a, a
	jr	z, 00110$
	ld	bc, #___str_12+0
	jr	00111$
00110$:
	ld	bc, #___str_13+0
00111$:
	push	bc
	ld	l, #0x13
	ld	a, #0x01
	call	_vdp_print_hud
;src/launcher.c:34: vdp_print_hud(1, 20, air_control_mode  ? "F4:M2 AIR [MODERN-AIR ]  " : "F4:M2 AIR [FC-ORIGINAL]  ");
	ld	a, (_air_control_mode+0)
	or	a, a
	jr	z, 00112$
	ld	bc, #___str_14+0
	jr	00113$
00112$:
	ld	bc, #___str_15+0
00113$:
	push	bc
	ld	l, #0x14
	ld	a, #0x01
	call	_vdp_print_hud
;src/launcher.c:35: vdp_print_hud(1, 22, "SPACE/Z:START   F1:MENU RETURN");
	ld	hl, #___str_16
	push	hl
	ld	l, #0x16
	ld	a, #0x01
	call	_vdp_print_hud
;src/launcher.c:36: }
	inc	sp
	pop	ix
	ret
_launcher_draw_menu_titles_10000_33:
	.dw ___str_0
	.dw ___str_1
	.dw ___str_2
	.dw ___str_3
_launcher_draw_menu_tags_10000_33:
	.dw ___str_4
	.dw ___str_5
	.dw ___str_6
	.dw ___str_7
___str_0:
	.ascii "MODE 1: SIDE-SCROLL (MSX-BROS)"
	.db 0x00
___str_1:
	.ascii "MODE 2: V-SCROLL (ICE CLIMBER)"
	.db 0x00
___str_2:
	.ascii "MODE 3: PSEUDO-3D (CONTRA BASE)"
	.db 0x00
___str_3:
	.ascii "MODE 4: GRID PUZZLE (CLU CLU)"
	.db 0x00
___str_4:
	.ascii "  [X-1PX PRESHIFT + BG POOL]"
	.db 0x00
___str_5:
	.ascii "  [Y-1PX ADDR + HYBRID BG]"
	.db 0x00
___str_6:
	.ascii "  [8-STEP PERSP + Z-LUT]"
	.db 0x00
___str_7:
	.ascii "  [36-BG ROTATE + 64-ORBIT]"
	.db 0x00
___str_8:
	.ascii ">"
	.db 0x00
___str_9:
	.ascii " "
	.db 0x00
___str_10:
	.ascii "F2:SCROLL [2-DOT 4-STEP] "
	.db 0x00
___str_11:
	.ascii "F2:SCROLL [1-DOT 8-STEP] "
	.db 0x00
___str_12:
	.ascii "F3:CPU METER [ON ]       "
	.db 0x00
___str_13:
	.ascii "F3:CPU METER [OFF]       "
	.db 0x00
___str_14:
	.ascii "F4:M2 AIR [MODERN-AIR ]  "
	.db 0x00
___str_15:
	.ascii "F4:M2 AIR [FC-ORIGINAL]  "
	.db 0x00
___str_16:
	.ascii "SPACE/Z:START   F1:MENU RETURN"
	.db 0x00
;src/launcher.c:38: static void launcher_init(void) {
;	---------------------------------
; Function launcher_init
; ---------------------------------
_launcher_init:
;src/launcher.c:39: backdrop_color = COL_DK_BLUE;
	ld	hl, #_backdrop_color
	ld	(hl), #0x04
;src/launcher.c:40: vdp_write_reg(7, COL_DK_BLUE);
	ld	l, #0x04
	ld	a, #0x07
	call	_vdp_write_reg
;src/launcher.c:41: vdp_load_hud_font(COL_WHITE, COL_DK_BLUE);
	ld	l, #0x04
	ld	a, #0x0f
	call	_vdp_load_hud_font
;src/launcher.c:42: vdp_clear_pnt(0);
	xor	a, a
	call	_vdp_clear_pnt
;src/launcher.c:43: vdp_clear_sprites();
	call	_vdp_clear_sprites
;src/launcher.c:45: vdp_print_hud(1, 1, "MSX1 HYPER-ENGINE TECH SHOWCASE");
	ld	hl, #___str_17
	push	hl
	ld	a,#0x01
	ld	l,a
	call	_vdp_print_hud
;src/launcher.c:46: vdp_print_hud(1, 2, "TMS9918A SCREEN 2 BENCHMARK");
	ld	hl, #___str_18
	push	hl
	ld	l, #0x02
	ld	a, #0x01
	call	_vdp_print_hud
;src/launcher.c:47: launcher_draw_menu();
	call	_launcher_draw_menu
;src/launcher.c:48: psg_play_bgm(BGM_LAUNCHER_A, 0, 0);
	ld	hl, #0x0000
	push	hl
	ld	de, #0x0000
	ld	hl, #_BGM_LAUNCHER_A
	call	_psg_play_bgm
;src/launcher.c:49: }
	ret
___str_17:
	.ascii "MSX1 HYPER-ENGINE TECH SHOWCASE"
	.db 0x00
___str_18:
	.ascii "TMS9918A SCREEN 2 BENCHMARK"
	.db 0x00
;src/launcher.c:51: static void launcher_update(void) {
;	---------------------------------
; Function launcher_update
; ---------------------------------
_launcher_update:
	dec	sp
;src/launcher.c:52: uint8_t dirty = 0;
	ld	iy, #0
	add	iy, sp
	ld	0 (iy), #0x00
;src/launcher.c:54: if (input.pressed & BTN_UP) {
	ld	a, (#(_input + 2) + 0)
	rrca
	jr	nc, 00104$
;src/launcher.c:55: menu_cursor = (menu_cursor == 0) ? 3 : (uint8_t)(menu_cursor - 1);
	ld	a, (_menu_cursor+0)
	or	a, a
	jr	nz, 00123$
	ld	a, #0x03
	jr	00124$
00123$:
	ld	a, (_menu_cursor)
	dec	a
00124$:
	ld	(#_menu_cursor), a
;src/launcher.c:56: psg_play_sfx(SFX_MENU_MOVE);
	ld	a, #0x09
	call	_psg_play_sfx
;src/launcher.c:57: dirty = 1;
	ld	iy, #0
	add	iy, sp
	ld	0 (iy), #0x01
	jr	00105$
00104$:
;src/launcher.c:58: } else if (input.pressed & BTN_DOWN) {
	ld	a, (#(_input + 2) + 0)
	bit	1, a
	jr	z, 00105$
;src/launcher.c:59: menu_cursor = (uint8_t)((menu_cursor + 1) & 3);
	ld	a, (_menu_cursor)
	inc	a
	and	a, #0x03
	ld	(#_menu_cursor), a
;src/launcher.c:60: psg_play_sfx(SFX_MENU_MOVE);
	ld	a, #0x09
	call	_psg_play_sfx
;src/launcher.c:61: dirty = 1;
	ld	iy, #0
	add	iy, sp
	ld	0 (iy), #0x01
00105$:
;src/launcher.c:64: if (input.pressed & BTN_F2) {
	ld	a, (#(_input + 2) + 0)
	rlca
	jr	nc, 00107$
;src/launcher.c:65: scroll_step_shift ^= 1;
	ld	a, (_scroll_step_shift+0)
	xor	a, #0x01
	ld	(_scroll_step_shift+0), a
;src/launcher.c:66: psg_play_sfx(SFX_MENU_MOVE);
	ld	a, #0x09
	call	_psg_play_sfx
;src/launcher.c:67: dirty = 1;
	ld	iy, #0
	add	iy, sp
	ld	0 (iy), #0x01
00107$:
;src/launcher.c:69: if (input.sys_pressed & SYS_F3) {
	ld	a, (#(_input + 6) + 0)
	rrca
	jr	nc, 00109$
;src/launcher.c:70: debug_cpu_meter ^= 1;
	ld	a, (_debug_cpu_meter+0)
	xor	a, #0x01
	ld	(_debug_cpu_meter+0), a
;src/launcher.c:71: psg_play_sfx(SFX_MENU_MOVE);
	ld	a, #0x09
	call	_psg_play_sfx
;src/launcher.c:72: dirty = 1;
	ld	iy, #0
	add	iy, sp
	ld	0 (iy), #0x01
00109$:
;src/launcher.c:74: if (input.sys_pressed & SYS_F4) {
	ld	a, (#(_input + 6) + 0)
	bit	1, a
	jr	z, 00111$
;src/launcher.c:75: air_control_mode ^= 1;
	ld	a, (_air_control_mode+0)
	xor	a, #0x01
	ld	(_air_control_mode+0), a
;src/launcher.c:76: psg_play_sfx(SFX_MENU_MOVE);
	ld	a, #0x09
	call	_psg_play_sfx
;src/launcher.c:77: dirty = 1;
	ld	iy, #0
	add	iy, sp
	ld	0 (iy), #0x01
00111$:
;src/launcher.c:80: if (dirty) {
	ld	hl, #0
	add	hl, sp
	ld	a, (hl)
	or	a, a
	jr	z, 00113$
;src/launcher.c:81: launcher_draw_menu();
	call	_launcher_draw_menu
00113$:
;src/launcher.c:84: if (input.pressed & BTN_A) {
	ld	a, (#(_input + 2) + 0)
	bit	4, a
	jr	z, 00121$
;src/launcher.c:85: psg_play_sfx(SFX_MENU_OK);
	ld	a, #0x0a
	call	_psg_play_sfx
;src/launcher.c:86: switch (menu_cursor) {
	ld	a, (_menu_cursor+0)
	or	a, a
	jr	z, 00114$
	ld	a, (_menu_cursor)
	dec	a
	jr	z, 00115$
	ld	a, (_menu_cursor)
	sub	a, #0x02
	jr	z, 00116$
	ld	a, (_menu_cursor)
	sub	a, #0x03
	jr	z, 00117$
	jr	00121$
;src/launcher.c:87: case 0: switch_engine_mode(MODE_G1_SIDESCROLL); break;
00114$:
	ld	a, #0x01
	inc	sp
	jp	_switch_engine_mode
	jr	00121$
;src/launcher.c:88: case 1: switch_engine_mode(MODE_G2_VSCROLL); break;
00115$:
	ld	a, #0x02
	inc	sp
	jp	_switch_engine_mode
	jr	00121$
;src/launcher.c:89: case 2: switch_engine_mode(MODE_G3_PSEUDO3D); break;
00116$:
	ld	a, #0x03
	inc	sp
	jp	_switch_engine_mode
	jr	00121$
;src/launcher.c:90: case 3: switch_engine_mode(MODE_G4_GRIDPUZZLE); break;
00117$:
	ld	a, #0x04
	inc	sp
	jp	_switch_engine_mode
;src/launcher.c:91: }
00121$:
;src/launcher.c:93: }
	inc	sp
	ret
;src/launcher.c:95: static void launcher_draw(void) {
;	---------------------------------
; Function launcher_draw
; ---------------------------------
_launcher_draw:
;src/launcher.c:97: uint8_t cy = (uint8_t)(40 + menu_cursor * 24);
	ld	a, (_menu_cursor)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	add	a, a
	add	a, #0x28
	ld	b, a
;src/launcher.c:98: vdp_set_sprite(0, 4, cy, 0, (frame_cnt & 16) ? COL_LT_YELLOW : COL_WHITE);
	ld	a, (_frame_cnt)
	bit	4, a
	ld	a, #0x0b
	jr	nz, 00104$
	ld	a, #0x0f
00104$:
	ld	h, a
	ld	l, #0x00
	push	hl
	push	bc
	inc	sp
	ld	l, #0x04
	xor	a, a
	call	_vdp_set_sprite
;src/launcher.c:99: }
	ret
	.area _CODE
_launcher_module:
	.dw _launcher_init
	.dw _launcher_update
	.dw _launcher_draw
	.area _INITIALIZER
__xinit__menu_cursor:
	.db #0x00	; 0
	.area _CABS (ABS)
