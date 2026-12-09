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
	.globl _game_update_frame
	.globl _game_init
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
;src/main.c:8: void main(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function main
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_main::
;src/main.c:11: game_init();
;	genCall
	call	_game_init
;src/main.c:14: while (1) {
;	genLabel
00102$:
;src/main.c:15: game_update_frame();
;	genCall
	call	_game_update_frame
;	genGoto
;	genLabel
; common peephole 159 removed unused label 00104$.
;src/main.c:17: }
;	genEndFunction
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00102$
; common peephole 152 removed unused ret.
;	Total main function size at codegen: 1 bytes.
	.area _CODE
	.area _INITIALIZER
	.area _CABS (ABS)
