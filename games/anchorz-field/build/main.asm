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
	.globl _game_loop
	.globl _vdp_set_palette
	.globl _vdp_init_screen5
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
;src/main.c:5: void main(void) {
;	---------------------------------
; Function main
; ---------------------------------
_main::
;src/main.c:6: vdp_init_screen5();
	call	_vdp_init_screen5
;src/main.c:7: vdp_set_palette(PALETTE_DATA);
	ld	hl, #_PALETTE_DATA
	call	_vdp_set_palette
;src/main.c:8: game_loop();
;src/main.c:9: }
	jp	_game_loop
	.area _CODE
	.area _INITIALIZER
	.area _CABS (ABS)
