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
	.globl _switch_engine_mode
	.globl _psg_play_sfx
	.globl _psg_stop_bgm
	.globl _psg_init
	.globl _input_update
	.globl _input_init
	.globl _tile_pool_reset_frame
	.globl _tile_pool_init
	.globl _vdp_clear_sprites
	.globl _vdp_set_border_color
	.globl _vdp_wait_vblank
	.globl _vdp_install_htimi
	.globl _vdp_init_screen2
	.globl _current_mode
	.globl _ws
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_ws	=	0xc900
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_current_mode::
	.ds 1
_active_mod:
	.ds 2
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
;src/main.c:26: void switch_engine_mode(EngineMode next_mode) {
;	---------------------------------
; Function switch_engine_mode
; ---------------------------------
_switch_engine_mode::
	ld	c, a
;src/main.c:27: current_mode = next_mode;
	ld	hl, #_current_mode
	ld	(hl), c
;src/main.c:28: vdp_clear_sprites();
	push	bc
	call	_vdp_clear_sprites
;src/main.c:29: tile_pool_init();
	call	_tile_pool_init
;src/main.c:30: psg_stop_bgm();
	call	_psg_stop_bgm
	pop	bc
;src/main.c:32: switch (next_mode) {
	ld	a, c
	dec	a
	jr	z, 00101$
	ld	a, c
	cp	a, #0x02
	jr	z, 00102$
	cp	a, #0x03
	jr	z, 00103$
	sub	a, #0x04
	jr	z, 00104$
	jr	00105$
;src/main.c:33: case MODE_G1_SIDESCROLL: active_mod = &g1_module; break;
00101$:
	ld	hl, #_g1_module
	ld	(_active_mod), hl
	jr	00106$
;src/main.c:34: case MODE_G2_VSCROLL:    active_mod = &g2_module; break;
00102$:
	ld	hl, #_g2_module
	ld	(_active_mod), hl
	jr	00106$
;src/main.c:35: case MODE_G3_PSEUDO3D:   active_mod = &g3_module; break;
00103$:
	ld	hl, #_g3_module
	ld	(_active_mod), hl
	jr	00106$
;src/main.c:36: case MODE_G4_GRIDPUZZLE: active_mod = &g4_module; break;
00104$:
	ld	hl, #_g4_module
	ld	(_active_mod), hl
	jr	00106$
;src/main.c:37: default:                 active_mod = &launcher_module; break;
00105$:
	ld	hl, #_launcher_module
	ld	(_active_mod), hl
;src/main.c:38: }
00106$:
;src/main.c:39: active_mod->init();
	ld	hl, (_active_mod)
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
;src/main.c:40: }
	jp	(hl)
;src/main.c:42: int main(void) {
;	---------------------------------
; Function main
; ---------------------------------
_main::
;src/main.c:43: backdrop_color = COL_BLACK;
	ld	hl, #_backdrop_color
	ld	(hl), #0x01
;src/main.c:44: vdp_init_screen2();
	call	_vdp_init_screen2
;src/main.c:45: tile_pool_init();
	call	_tile_pool_init
;src/main.c:46: input_init();
	call	_input_init
;src/main.c:47: psg_init();
	call	_psg_init
;src/main.c:48: vdp_install_htimi();
	call	_vdp_install_htimi
;src/main.c:50: switch_engine_mode(MODE_LAUNCHER);
	xor	a, a
	call	_switch_engine_mode
;src/main.c:52: while (1) {
00110$:
;src/main.c:53: vdp_wait_vblank();
	call	_vdp_wait_vblank
;src/main.c:54: tile_pool_reset_frame();
	call	_tile_pool_reset_frame
;src/main.c:55: input_update();
	call	_input_update
;src/main.c:58: if (current_mode != MODE_LAUNCHER && (input.pressed & BTN_F1)) {
	ld	a, (_current_mode+0)
	or	a, a
	jr	z, 00102$
	ld	a, (#(_input + 2) + 0)
	bit	6, a
	jr	z, 00102$
;src/main.c:59: psg_play_sfx(SFX_MENU_OK);
	ld	a, #0x0a
	call	_psg_play_sfx
;src/main.c:60: switch_engine_mode(MODE_LAUNCHER);
	xor	a, a
	call	_switch_engine_mode
;src/main.c:61: continue;
	jr	00110$
00102$:
;src/main.c:64: active_mod->update();
	ld	hl, (_active_mod)
	inc	hl
	inc	hl
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	call	___sdcc_call_hl
;src/main.c:65: active_mod->draw();
	ld	hl, (_active_mod)
	ld	de, #0x0004
	add	hl, de
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	call	___sdcc_call_hl
;src/main.c:66: CPU_METER_LOGIC_END();
	ld	a, (_debug_cpu_meter+0)
	or	a, a
	jr	z, 00110$
	ld	a, #0x06
	call	_vdp_set_border_color
;src/main.c:68: }
	jr	00110$
	.area _CODE
	.area _INITIALIZER
__xinit__current_mode:
	.db #0x00	; 0
__xinit__active_mod:
	.dw _launcher_module
	.area _CABS (ABS)
