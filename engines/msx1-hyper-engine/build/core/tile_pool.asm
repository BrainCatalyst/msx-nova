;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module tile_pool
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _vdp_fill_vram
	.globl _vdp_write_vram
	.globl _backdrop_color
	.globl _air_control_mode
	.globl _debug_cpu_meter
	.globl _scroll_step_shift
	.globl _dtq_count
	.globl _vblank_flag
	.globl _frame_cnt
	.globl _pool_state
	.globl _dtq
	.globl _logical_sprites
	.globl _ram_sat
	.globl _ram_pnt
	.globl _ASSET_FONT_HUD_PGT
	.globl _vdp_clear_pnt
	.globl _vdp_clear_sprites
	.globl _vdp_set_sprite
	.globl _vdp_load_hud_font
	.globl _vdp_print_hud
	.globl _tile_pool_init
	.globl _tile_pool_reset_frame
	.globl _tile_pool_alloc
	.globl _dtq_enqueue
	.globl _tile_pool_blit_preshifted
	.globl _vdp_blit_vshifted
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_ram_pnt	=	0xc000
_ram_sat	=	0xc300
_logical_sprites	=	0xc380
_dtq	=	0xc480
_pool_state	=	0xc680
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_frame_cnt::
	.ds 1
_vblank_flag::
	.ds 1
_dtq_count::
	.ds 1
_scroll_step_shift::
	.ds 1
_debug_cpu_meter::
	.ds 1
_air_control_mode::
	.ds 1
_backdrop_color::
	.ds 1
_dtq_frame_bytes:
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
;src/core/tile_pool.c:22: void vdp_clear_pnt(uint8_t tile_id) {
;	---------------------------------
; Function vdp_clear_pnt
; ---------------------------------
_vdp_clear_pnt::
	ld	c, a
;src/core/tile_pool.c:24: for (i = 0; i < 768; i++) {
	ld	de, #0x0000
00102$:
;src/core/tile_pool.c:25: ram_pnt[i] = tile_id;
	ld	hl, #_ram_pnt+0
	add	hl, de
	ld	(hl), c
;src/core/tile_pool.c:24: for (i = 0; i < 768; i++) {
	inc	de
	ld	a, d
	sub	a, #0x03
	jr	c, 00102$
;src/core/tile_pool.c:27: }
	ret
_ASSET_FONT_HUD_PGT:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x18	; 24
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
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
	.db #0x18	; 24
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x30	; 48	'0'
	.db #0x18	; 24
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x30	; 48	'0'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0xff	; 255
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x7e	; 126
	.db #0x18	; 24
	.db #0x18	; 24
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
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x30	; 48	'0'
	.db #0x60	; 96
	.db #0x40	; 64
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x6e	; 110	'n'
	.db #0x76	; 118	'v'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x38	; 56	'8'
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x06	; 6
	.db #0x1c	; 28
	.db #0x30	; 48	'0'
	.db #0x60	; 96
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x06	; 6
	.db #0x1c	; 28
	.db #0x06	; 6
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x1c	; 28
	.db #0x3c	; 60
	.db #0x6c	; 108	'l'
	.db #0x7e	; 126
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x60	; 96
	.db #0x7c	; 124
	.db #0x06	; 6
	.db #0x06	; 6
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x60	; 96
	.db #0x7c	; 124
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x06	; 6
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3e	; 62
	.db #0x06	; 6
	.db #0x0c	; 12
	.db #0x38	; 56	'8'
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x18	; 24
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
	.db #0x60	; 96
	.db #0x30	; 48	'0'
	.db #0x18	; 24
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x30	; 48	'0'
	.db #0x60	; 96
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
	.db #0x18	; 24
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x7e	; 126
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x00	; 0
	.db #0x7c	; 124
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x7c	; 124
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x7c	; 124
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x78	; 120	'x'
	.db #0x6c	; 108	'l'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x6c	; 108	'l'
	.db #0x78	; 120	'x'
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x7c	; 124
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x7c	; 124
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x60	; 96
	.db #0x6e	; 110	'n'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3e	; 62
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x7e	; 126
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x1e	; 30
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x6c	; 108	'l'
	.db #0x6c	; 108	'l'
	.db #0x38	; 56	'8'
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x6c	; 108	'l'
	.db #0x78	; 120	'x'
	.db #0x70	; 112	'p'
	.db #0x78	; 120	'x'
	.db #0x6c	; 108	'l'
	.db #0x66	; 102	'f'
	.db #0x00	; 0
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x63	; 99	'c'
	.db #0x77	; 119	'w'
	.db #0x7f	; 127
	.db #0x6b	; 107	'k'
	.db #0x63	; 99	'c'
	.db #0x63	; 99	'c'
	.db #0x63	; 99	'c'
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x76	; 118	'v'
	.db #0x7e	; 126
	.db #0x7e	; 126
	.db #0x6e	; 110	'n'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x7c	; 124
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x7c	; 124
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x6a	; 106	'j'
	.db #0x6c	; 108	'l'
	.db #0x36	; 54	'6'
	.db #0x00	; 0
	.db #0x7c	; 124
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x7c	; 124
	.db #0x6c	; 108	'l'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x60	; 96
	.db #0x3c	; 60
	.db #0x06	; 6
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x63	; 99	'c'
	.db #0x63	; 99	'c'
	.db #0x63	; 99	'c'
	.db #0x6b	; 107	'k'
	.db #0x7f	; 127
	.db #0x77	; 119	'w'
	.db #0x63	; 99	'c'
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x3c	; 60
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x00	; 0
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x66	; 102	'f'
	.db #0x3c	; 60
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x7e	; 126
	.db #0x06	; 6
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x30	; 48	'0'
	.db #0x60	; 96
	.db #0x7e	; 126
	.db #0x00	; 0
	.db #0x3c	; 60
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
	.db #0x30	; 48	'0'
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
	.db #0x3c	; 60
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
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
;src/core/tile_pool.c:29: void vdp_clear_sprites(void) {
;	---------------------------------
; Function vdp_clear_sprites
; ---------------------------------
_vdp_clear_sprites::
;src/core/tile_pool.c:31: for (i = 0; i < 32; i++) {
	ld	c, #0x00
00102$:
;src/core/tile_pool.c:32: logical_sprites[i].active = 0;
	ld	de, #_logical_sprites+0
	ld	l, c
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	ld	de, #0x0004
	add	hl, de
	ld	(hl), #0x00
;src/core/tile_pool.c:31: for (i = 0; i < 32; i++) {
	inc	c
	ld	a, c
	sub	a, #0x20
	jr	c, 00102$
;src/core/tile_pool.c:34: }
	ret
;src/core/tile_pool.c:36: void vdp_set_sprite(uint8_t idx, uint8_t x, uint8_t y, uint8_t pat, uint8_t col) {
;	---------------------------------
; Function vdp_set_sprite
; ---------------------------------
_vdp_set_sprite::
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	e, a
	ld	c, l
;src/core/tile_pool.c:37: if (idx >= 32) return;
	ld	a, e
	sub	a, #0x20
	jr	nc, 00103$
;src/core/tile_pool.c:38: logical_sprites[idx].x = x;
	ld	d, #0x00
	ex	de, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ex	de, hl
	ld	hl,#_logical_sprites + 1
	add	hl,de
	ld	(hl), c
;src/core/tile_pool.c:39: logical_sprites[idx].y = y;
	ld	hl, #_logical_sprites
	add	hl, de
	ld	a, 4 (ix)
	ld	(hl), a
;src/core/tile_pool.c:40: logical_sprites[idx].pattern = pat;
	ld	hl,#_logical_sprites + 1
	add	hl,de
	inc	hl
	ld	a, 5 (ix)
	ld	(hl), a
;src/core/tile_pool.c:41: logical_sprites[idx].color = col;
	ld	hl,#_logical_sprites + 1
	add	hl,de
	inc	hl
	inc	hl
	ld	a, 6 (ix)
	ld	(hl), a
;src/core/tile_pool.c:42: logical_sprites[idx].active = 1;
	ld	hl, #_logical_sprites
	add	hl, de
	ld	bc, #0x0004
	add	hl, bc
	ld	(hl), #0x01
00103$:
;src/core/tile_pool.c:43: }
	pop	ix
	pop	hl
	pop	af
	inc	sp
	jp	(hl)
;src/core/tile_pool.c:45: void vdp_load_hud_font(uint8_t fg_col, uint8_t bg_col) {
;	---------------------------------
; Function vdp_load_hud_font
; ---------------------------------
_vdp_load_hud_font::
;src/core/tile_pool.c:46: uint8_t col_byte = (uint8_t)((fg_col << 4) | (bg_col & 0x0F));
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	ld	c, a
	ld	a, l
	and	a, #0x0f
	or	a, c
	ld	b, a
;src/core/tile_pool.c:48: vdp_write_vram(VRAM_PGT_BANK0, ASSET_FONT_HUD_PGT, 64U * 8U);
	ld	de, #_ASSET_FONT_HUD_PGT+0
	push	bc
	push	de
	ld	hl, #0x0200
	push	hl
	ld	h, l
	call	_vdp_write_vram
	pop	de
;src/core/tile_pool.c:49: vdp_write_vram(VRAM_PGT_BANK1, ASSET_FONT_HUD_PGT, 64U * 8U);
	push	de
	ld	hl, #0x0200
	push	hl
	ld	h, #0x08
	call	_vdp_write_vram
	pop	de
;src/core/tile_pool.c:50: vdp_write_vram(VRAM_PGT_BANK2, ASSET_FONT_HUD_PGT, 64U * 8U);
	ld	hl, #0x0200
	push	hl
	ld	h, #0x10
	call	_vdp_write_vram
	pop	bc
;src/core/tile_pool.c:51: vdp_fill_vram(VRAM_CT_BANK0, col_byte, 64U * 8U);
	push	bc
	ld	hl, #0x0200
	push	hl
	push	bc
	inc	sp
	ld	h, #0x20
	call	_vdp_fill_vram
	pop	bc
;src/core/tile_pool.c:52: vdp_fill_vram(VRAM_CT_BANK1, col_byte, 64U * 8U);
	push	bc
	ld	hl, #0x0200
	push	hl
	push	bc
	inc	sp
	ld	h, #0x28
	call	_vdp_fill_vram
	pop	bc
;src/core/tile_pool.c:53: vdp_fill_vram(VRAM_CT_BANK2, col_byte, 64U * 8U);
	ld	hl, #0x0200
	push	hl
	push	bc
	inc	sp
	ld	h, #0x30
	call	_vdp_fill_vram
;src/core/tile_pool.c:54: }
	ret
;src/core/tile_pool.c:56: void vdp_print_hud(uint8_t tx, uint8_t ty, const char *str) {
;	---------------------------------
; Function vdp_print_hud
; ---------------------------------
_vdp_print_hud::
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-36
	add	iy, sp
	ld	sp, iy
	ld	e, a
	ld	c, l
;src/core/tile_pool.c:60: if (ty >= 24 || tx >= 32) return;
	ld	a, c
	sub	a, #0x18
	jp	nc, 00110$
	ld	a, e
	sub	a, #0x20
	jp	nc, 00110$
;src/core/tile_pool.c:61: addr = VRAM_PNT_BASE + ((uint16_t)ty << 5) + tx;
	ld	l, c
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	c, l
	ld	a, h
	add	a, #0x18
	ld	b, a
	ld	-4 (ix), e
	ld	-3 (ix), #0x00
	ld	e, -4 (ix)
	ld	d, #0x00
	ld	a, e
	add	a, c
	ld	c, a
	ld	a, d
	adc	a, b
	ld	b, a
;src/core/tile_pool.c:62: while (str[len] != '\0' && (tx + len) < 32) {
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	d, #0x00
00105$:
	ld	a, d
	add	a, 4 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, 5 (ix)
	ld	h, a
	ld	e, (hl)
	ld	a, e
	or	a, a
	jr	z, 00107$
	ld	a, d
	ld	l, #0x00
	add	a, -4 (ix)
	ld	h, a
	jr	nc, 00173$
	inc	l
00173$:
	ld	a, h
	sub	a, #0x20
	ld	a, l
	sbc	a, #0x00
	jr	nc, 00107$
;src/core/tile_pool.c:63: uint8_t ch = (uint8_t)str[len];
	ld	a, e
;src/core/tile_pool.c:64: uint8_t tile = (ch >= 32 && ch < 96) ? (uint8_t)(ch - 32) : 0;
	cp	a, #0x20
	jr	c, 00112$
	cp	a, #0x60
	jr	nc, 00112$
	add	a, #0xe0
	jr	00113$
00112$:
	xor	a, a
00113$:
	ld	e, a
;src/core/tile_pool.c:65: buf[len] = tile;
	push	de
	ld	e, d
	ld	d, #0x00
	ld	hl, #2
	add	hl, sp
	add	hl, de
	pop	de
	ld	(hl), e
;src/core/tile_pool.c:66: ram_pnt[((uint16_t)ty << 5) + tx + len] = tile;
	ld	a, d
	ld	h, #0x00
	add	a, -2 (ix)
	ld	l, a
	ld	a, h
	adc	a, -1 (ix)
	ld	h, a
	push	de
	ld	de, #_ram_pnt
	add	hl, de
	pop	de
	ld	(hl), e
;src/core/tile_pool.c:67: len++;
	inc	d
	jr	00105$
00107$:
;src/core/tile_pool.c:69: if (len > 0) {
	ld	a, d
	or	a, a
	jr	z, 00110$
;src/core/tile_pool.c:70: vdp_write_vram(addr, buf, len);
	ld	e, d
	ld	d, #0x00
	push	de
	ld	hl, #2
	add	hl, sp
	ex	de, hl
	ld	l, c
	ld	h, b
	call	_vdp_write_vram
00110$:
;src/core/tile_pool.c:72: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	jp	(hl)
;src/core/tile_pool.c:74: void tile_pool_init(void) {
;	---------------------------------
; Function tile_pool_init
; ---------------------------------
_tile_pool_init::
;src/core/tile_pool.c:76: for (i = 0; i < 12; i++) {
	ld	c, #0x00
00103$:
;src/core/tile_pool.c:77: pool_state.bank1_bitmap[i] = 0;
	ld	l, c
	ld	h, #0x00
	ld	de, #_pool_state
	add	hl, de
	ld	(hl), #0x00
;src/core/tile_pool.c:78: pool_state.bank2_bitmap[i] = 0;
	ld	l, c
	ld	h, #0x00
	ld	de, #(_pool_state + 12)
	add	hl, de
	ld	(hl), #0x00
;src/core/tile_pool.c:76: for (i = 0; i < 12; i++) {
	inc	c
	ld	a, c
	sub	a, #0x0c
	jr	c, 00103$
;src/core/tile_pool.c:80: pool_state.bank1_next_cursor = 0;
	ld	hl, #_pool_state+24
	ld	(hl), #0x00
;src/core/tile_pool.c:81: pool_state.bank2_next_cursor = 0;
	ld	hl, #_pool_state+25
	ld	(hl), #0x00
;src/core/tile_pool.c:82: for (i = 0; i < 16; i++) {
	ld	c, #0x00
00105$:
;src/core/tile_pool.c:83: dtq[i].active = 0;
	ld	de, #_dtq+0
	ld	l, c
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	ld	de, #0x000a
	add	hl, de
	ld	(hl), #0x00
;src/core/tile_pool.c:82: for (i = 0; i < 16; i++) {
	inc	c
	ld	a, c
	sub	a, #0x10
	jr	c, 00105$
;src/core/tile_pool.c:85: dtq_count = 0;
	xor	a, a
	ld	(#_dtq_count), a
;src/core/tile_pool.c:86: dtq_frame_bytes = 0;
	ld	hl, #0x0000
	ld	(_dtq_frame_bytes), hl
;src/core/tile_pool.c:87: }
	ret
;src/core/tile_pool.c:89: void tile_pool_reset_frame(void) {
;	---------------------------------
; Function tile_pool_reset_frame
; ---------------------------------
_tile_pool_reset_frame::
;src/core/tile_pool.c:91: for (i = 0; i < 12; i++) {
	ld	c, #0x00
00102$:
;src/core/tile_pool.c:92: pool_state.bank1_bitmap[i] = 0;
	ld	hl, #_pool_state
	ld	b, #0x00
	add	hl, bc
	ld	(hl), #0x00
;src/core/tile_pool.c:93: pool_state.bank2_bitmap[i] = 0;
	ld	hl, #(_pool_state + 12)
	ld	b, #0x00
	add	hl, bc
	ld	(hl), #0x00
;src/core/tile_pool.c:91: for (i = 0; i < 12; i++) {
	inc	c
	ld	a, c
	sub	a, #0x0c
	jr	c, 00102$
;src/core/tile_pool.c:95: pool_state.bank1_next_cursor = 0;
	ld	hl, #_pool_state+24
	ld	(hl), #0x00
;src/core/tile_pool.c:96: pool_state.bank2_next_cursor = 0;
	ld	hl, #_pool_state+25
	ld	(hl), #0x00
;src/core/tile_pool.c:97: dtq_frame_bytes = 0;
	ld	hl, #0x0000
	ld	(_dtq_frame_bytes), hl
;src/core/tile_pool.c:98: }
	ret
;src/core/tile_pool.c:100: uint8_t tile_pool_alloc(uint8_t bank, uint8_t count) {
;	---------------------------------
; Function tile_pool_alloc
; ---------------------------------
_tile_pool_alloc::
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-14
	add	iy, sp
	ld	sp, iy
	ld	-3 (ix), l
;src/core/tile_pool.c:101: uint8_t *bm = (bank == 1) ? pool_state.bank1_bitmap : pool_state.bank2_bitmap;
	cp	a, #0x01
	ld	a, #0x01
	jr	z, 00197$
	xor	a, a
00197$:
	ld	c, a
	or	a, a
	jr	z, 00119$
	ld	de, #_pool_state+0
	jr	00120$
00119$:
	ld	de, #_pool_state+12
00120$:
	pop	hl
	push	de
;src/core/tile_pool.c:102: uint8_t *cursor = (bank == 1) ? &pool_state.bank1_next_cursor : &pool_state.bank2_next_cursor;
	ld	a, c
	or	a, a
	jr	z, 00121$
	ld	bc, #_pool_state+24
	jr	00122$
00121$:
	ld	bc, #_pool_state+25
00122$:
	ld	-12 (ix), c
	ld	-11 (ix), b
;src/core/tile_pool.c:103: uint8_t start = *cursor;
	pop	bc
	pop	hl
	push	hl
	push	bc
	ld	a, (hl)
	ld	-1 (ix), a
;src/core/tile_pool.c:104: uint8_t run = 0;
	ld	-2 (ix), #0x00
;src/core/tile_pool.c:107: if (count == 0 || count > 16) return 0xFF;
	ld	a, -3 (ix)
	or	a, a
	jr	z, 00101$
	ld	a, #0x10
	sub	a, -3 (ix)
	jr	nc, 00102$
00101$:
	ld	a, #0xff
	jp	00117$
00102$:
;src/core/tile_pool.c:109: for (i = start; i < POOL_SLOTS_COUNT; i++) {
	ld	a, -1 (ix)
	ld	-10 (ix), a
00115$:
	ld	a, -1 (ix)
	sub	a, #0x60
	jp	nc, 00110$
;src/core/tile_pool.c:110: if ((bm[i >> 3] & (1U << (i & 7))) == 0) {
	ld	a, -1 (ix)
	rrca
	rrca
	rrca
	and	a, #0x1f
	ld	-4 (ix), a
	pop	de
	push	de
	ld	l, -4 (ix)
	ld	h, #0x00
	add	hl, de
	ld	-5 (ix), l
	ld	-4 (ix), h
	ld	a, (hl)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	and	a, #0x07
	ld	-5 (ix), a
	ld	b, a
	ld	-9 (ix), #0x01
	ld	-8 (ix), #0
	inc	b
	jr	00199$
00198$:
	sla	-9 (ix)
	rl	-8 (ix)
00199$:
	djnz	00198$
	ld	a, -4 (ix)
	ld	-7 (ix), a
	ld	-6 (ix), #0x00
	ld	a, -7 (ix)
	and	a, -9 (ix)
	ld	-5 (ix), a
	xor	a, a
	ld	-4 (ix), a
	or	a, -5 (ix)
	jr	nz, 00108$
;src/core/tile_pool.c:111: run++;
	inc	-2 (ix)
;src/core/tile_pool.c:112: if (run == count) {
	ld	a, -2 (ix)
	sub	a, -3 (ix)
	jr	nz, 00116$
;src/core/tile_pool.c:113: uint8_t base = (uint8_t)(i - count + 1);
	ld	a, -10 (ix)
	sub	a, -3 (ix)
	inc	a
	ld	c, a
;src/core/tile_pool.c:115: for (k = base; k < base + count; k++) {
	ld	b, c
00112$:
	ld	e, c
	ld	d, #0x00
	ld	l, -3 (ix)
	ld	h, #0x00
	add	hl, de
	ld	e, b
	ld	d, #0x00
	ld	a, e
	sub	a, l
	ld	a, d
	sbc	a, h
	jr	nc, 00104$
;src/core/tile_pool.c:116: bm[k >> 3] |= (uint8_t)(1U << (k & 7));
	ld	a, b
	rrca
	rrca
	rrca
	and	a, #0x1f
	add	a, -14 (ix)
	ld	l, a
	ld	a, #0x00
	adc	a, -13 (ix)
	ld	h, a
	ld	e, (hl)
	ld	a, b
	and	a, #0x07
	ld	d, a
	ld	a, #0x01
	inc	d
	jr	00203$
00202$:
	add	a, a
00203$:
	dec	d
	jr	nz, 00202$
	or	a, e
	ld	(hl), a
;src/core/tile_pool.c:115: for (k = base; k < base + count; k++) {
	inc	b
	jr	00112$
00104$:
;src/core/tile_pool.c:118: *cursor = (uint8_t)(base + count);
	ld	a, c
	add	a, -3 (ix)
	pop	de
	pop	hl
	push	hl
	push	de
	ld	(hl), a
;src/core/tile_pool.c:119: return (uint8_t)(POOL_BASE_TILE + base);
	ld	a, c
	add	a, #0xa0
	jr	00117$
00108$:
;src/core/tile_pool.c:122: run = 0;
	ld	-2 (ix), #0x00
00116$:
;src/core/tile_pool.c:109: for (i = start; i < POOL_SLOTS_COUNT; i++) {
	inc	-1 (ix)
	ld	a, -1 (ix)
	ld	-10 (ix), a
	jp	00115$
00110$:
;src/core/tile_pool.c:125: return 0xFF;
	ld	a, #0xff
00117$:
;src/core/tile_pool.c:126: }
	ld	sp, ix
	pop	ix
	ret
;src/core/tile_pool.c:128: uint8_t dtq_enqueue(uint16_t vram_pgt, uint16_t vram_ct,
;	---------------------------------
; Function dtq_enqueue
; ---------------------------------
_dtq_enqueue::
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	dec	sp
	ld	c, l
	ld	b, h
;src/core/tile_pool.c:132: if (dtq_count >= 16) return 0;
	ld	a, (_dtq_count+0)
	sub	a, #0x10
	jr	c, 00102$
	xor	a, a
	jp	00105$
00102$:
;src/core/tile_pool.c:134: if ((uint16_t)(dtq_frame_bytes + byte_len) > DTQ_MAX_BYTES_PER_FRAME) {
	ld	a, 8 (ix)
	ld	-3 (ix), a
	ld	-2 (ix), #0x00
	ld	hl, (_dtq_frame_bytes)
	ld	a, l
	add	a, -3 (ix)
	ld	l, a
	jr	nc, 00123$
	inc	h
00123$:
	xor	a, a
	cp	a, l
	ld	a, #0x01
	sbc	a, h
	jr	nc, 00104$
;src/core/tile_pool.c:135: return 0;
	xor	a, a
	jr	00105$
00104$:
;src/core/tile_pool.c:137: idx = dtq_count;
	ld	a, (_dtq_count+0)
;src/core/tile_pool.c:138: dtq[idx].vram_pgt_addr = vram_pgt;
	ld	-1 (ix), a
	ld	l, a
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	a, #<(_dtq)
	add	a, l
	ld	l, a
	ld	a, #>(_dtq)
	adc	a, h
	ld	h, a
	ld	(hl), c
	inc	hl
	ld	(hl), b
;src/core/tile_pool.c:139: dtq[idx].vram_ct_addr = vram_ct;
	ld	l, -1 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	c, l
	ld	b, h
	ld	hl,#_dtq + 1
	add	hl,bc
	inc	hl
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/core/tile_pool.c:140: dtq[idx].src_pgt = src_pgt;
	ld	hl, #_dtq
	add	hl, bc
	ld	de, #0x0004
	add	hl, de
	ld	a, 4 (ix)
	ld	(hl), a
	inc	hl
	ld	a, 5 (ix)
	ld	(hl), a
;src/core/tile_pool.c:141: dtq[idx].src_ct = src_ct;
	ld	hl, #_dtq
	add	hl, bc
	ld	de, #0x0006
	add	hl, de
	ld	a, 6 (ix)
	ld	(hl), a
	inc	hl
	ld	a, 7 (ix)
	ld	(hl), a
;src/core/tile_pool.c:142: dtq[idx].byte_len = byte_len;
	ld	hl, #_dtq
	add	hl, bc
	ld	de, #0x0008
	add	hl, de
	ld	a, 8 (ix)
	ld	(hl), a
;src/core/tile_pool.c:143: dtq[idx].priority = priority;
	ld	hl, #_dtq
	add	hl, bc
	ld	de, #0x0009
	add	hl, de
	ld	a, 9 (ix)
	ld	(hl), a
;src/core/tile_pool.c:144: dtq[idx].active = 1;
	ld	hl, #_dtq + 0x000a
	add	hl, bc
	ld	(hl), #0x01
;src/core/tile_pool.c:145: dtq_count++;
	ld	hl, #_dtq_count
	inc	(hl)
;src/core/tile_pool.c:146: dtq_frame_bytes = (uint16_t)(dtq_frame_bytes + byte_len);
	ld	hl, (_dtq_frame_bytes)
	pop	de
	push	de
	add	hl, de
	ld	(_dtq_frame_bytes), hl
;src/core/tile_pool.c:147: return 1;
	ld	a, #0x01
00105$:
;src/core/tile_pool.c:148: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	bc
	pop	bc
	pop	bc
	jp	(hl)
;src/core/tile_pool.c:150: void tile_pool_blit_preshifted(uint8_t bank, uint8_t tx, uint8_t ty,
;	---------------------------------
; Function tile_pool_blit_preshifted
; ---------------------------------
_tile_pool_blit_preshifted::
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-12
	add	iy, sp
	ld	sp, iy
	ld	c, a
	ld	-3 (ix), l
;src/core/tile_pool.c:152: uint8_t count = (uint8_t)(spr->width_tiles * spr->height_tiles);
	ld	a, 6 (ix)
	ld	-12 (ix), a
	ld	a, 7 (ix)
	ld	-11 (ix), a
	pop	hl
	push	hl
	ld	e, (hl)
	ld	l, 6 (ix)
	ld	h, 7 (ix)
	inc	hl
	ld	-10 (ix), l
	ld	-9 (ix), h
	ld	h, (hl)
	ld	l, #0x00
	ld	d, l
	ld	b, #0x08
00216$:
	add	hl, hl
	jr	nc, 00217$
	add	hl, de
00217$:
	djnz	00216$
	ld	-4 (ix), l
;src/core/tile_pool.c:153: uint8_t base_tile = tile_pool_alloc(bank, count);
	push	bc
	ld	l, -4 (ix)
	ld	a, c
	call	_tile_pool_alloc
	ld	-8 (ix), a
	pop	bc
;src/core/tile_pool.c:156: uint8_t r, c, t_off = 0;
	ld	-1 (ix), #0x00
;src/core/tile_pool.c:158: if (base_tile == 0xFF) return;
	ld	a, -8 (ix)
	inc	a
	jp	z, 00120$
;src/core/tile_pool.c:162: x_sub = (uint8_t)((x_px & 0x06U));
	ld	e, 5 (ix)
;src/core/tile_pool.c:161: if (scroll_step_shift) {
	ld	a, (_scroll_step_shift+0)
	or	a, a
	jr	z, 00104$
;src/core/tile_pool.c:162: x_sub = (uint8_t)((x_px & 0x06U));
	ld	a, e
	and	a, #0x06
	ld	-2 (ix), a
	jr	00105$
00104$:
;src/core/tile_pool.c:164: x_sub = (uint8_t)(x_px & 0x07U);
	ld	a, e
	and	a, #0x07
	ld	-2 (ix), a
00105$:
;src/core/tile_pool.c:167: pgt_base = (bank == 1 ? VRAM_PGT_BANK1 : VRAM_PGT_BANK2) + ((uint16_t)base_tile << 3);
	dec	c
	ld	a, #0x01
	jr	z, 00221$
	xor	a, a
00221$:
	ld	-7 (ix), a
	or	a, a
	jr	z, 00122$
	ld	-6 (ix), #0x00
	ld	-5 (ix), #0x08
	jr	00123$
00122$:
	ld	-6 (ix), #0x00
	ld	-5 (ix), #0x10
00123$:
	ld	l, -8 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	c, l
	ld	b, h
	ld	l, #0x00
	ld	h, -5 (ix)
	add	hl, bc
	ld	-6 (ix), l
	ld	-5 (ix), h
;src/core/tile_pool.c:168: ct_base  = (bank == 1 ? VRAM_CT_BANK1  : VRAM_CT_BANK2)  + ((uint16_t)base_tile << 3);
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00124$
	ld	hl, #0x2800
	jr	00125$
00124$:
	ld	hl, #0x3000
00125$:
	add	hl, bc
	ex	de, hl
;src/core/tile_pool.c:171: (uint8_t)(count << 3), 1)) {
	ld	a, -4 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-4 (ix), a
;src/core/tile_pool.c:170: if (dtq_enqueue(pgt_base, ct_base, spr->pgt_shifts[x_sub], spr->ct_shifts[x_sub],
	ld	l, 6 (ix)
	ld	h, 7 (ix)
	ld	bc, #0x0012
	add	hl, bc
	sla	-2 (ix)
	ld	c, -2 (ix)
	ld	b, #0x00
	add	hl, bc
	ld	c, (hl)
	inc	hl
	ld	b, (hl)
	ld	l, 6 (ix)
	ld	h, 7 (ix)
	inc	hl
	inc	hl
	ld	a, l
	add	a, -2 (ix)
	ld	l, a
	jr	nc, 00222$
	inc	h
00222$:
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	ld	a, #0x01
	push	af
	inc	sp
	ld	a, -4 (ix)
	push	af
	inc	sp
	push	bc
	push	hl
	ld	l, -6 (ix)
	ld	h, -5 (ix)
	call	_dtq_enqueue
	or	a, a
	jr	z, 00120$
;src/core/tile_pool.c:172: for (r = 0; r < spr->height_tiles; r++) {
	ld	-2 (ix), #0x00
00119$:
	pop	de
	pop	hl
	push	hl
	push	de
	ld	c, (hl)
	ld	a, -2 (ix)
	sub	a, c
	jr	nc, 00120$
;src/core/tile_pool.c:173: uint8_t py = (uint8_t)(ty + r);
	ld	a, 4 (ix)
	add	a, -2 (ix)
;src/core/tile_pool.c:174: if (py >= 24) continue;
	ld	-7 (ix), a
	sub	a, #0x18
	jr	nc, 00111$
;src/core/tile_pool.c:175: for (c = 0; c < spr->width_tiles; c++) {
	ld	c, -1 (ix)
	ld	-1 (ix), #0x00
00116$:
	pop	hl
	push	hl
	ld	b, (hl)
	ld	a, -1 (ix)
	sub	a, b
	jr	nc, 00148$
;src/core/tile_pool.c:176: uint8_t px = (uint8_t)(tx + c);
	ld	a, -1 (ix)
	add	a, -3 (ix)
;src/core/tile_pool.c:177: if (px < 32) {
	ld	-6 (ix), a
	sub	a, #0x20
	jr	nc, 00109$
;src/core/tile_pool.c:178: ram_pnt[((uint16_t)py << 5) + px] = (uint8_t)(base_tile + t_off);
	ld	a, -7 (ix)
	ld	-5 (ix), a
	ld	-4 (ix), #0x00
	ld	l, -5 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	e, -6 (ix)
	ld	d, #0x00
	add	hl, de
	ld	de, #_ram_pnt
	add	hl, de
	ld	a, -8 (ix)
	add	a, c
	ld	(hl), a
00109$:
;src/core/tile_pool.c:180: t_off++;
	inc	c
;src/core/tile_pool.c:175: for (c = 0; c < spr->width_tiles; c++) {
	inc	-1 (ix)
	jr	00116$
00148$:
	ld	-1 (ix), c
00111$:
;src/core/tile_pool.c:172: for (r = 0; r < spr->height_tiles; r++) {
	inc	-2 (ix)
	jr	00119$
00120$:
;src/core/tile_pool.c:184: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	pop	af
	jp	(hl)
;src/core/tile_pool.c:186: void vdp_blit_vshifted(uint8_t bank, uint8_t tile_id, uint8_t y_sub,
;	---------------------------------
; Function vdp_blit_vshifted
; ---------------------------------
_vdp_blit_vshifted::
	push	ix
	ld	ix,	#0
	add	ix, sp
	push	af
	push	af
	ld	c, a
	ld	-1 (ix), l
;src/core/tile_pool.c:189: uint16_t pgt_base = (bank == 0 ? VRAM_PGT_BANK0 : (bank == 1 ? VRAM_PGT_BANK1 : VRAM_PGT_BANK2));
	ld	a, c
	dec	a
	ld	a, #0x01
	jr	z, 00144$
	xor	a, a
00144$:
	inc	c
	dec	c
	jr	nz, 00103$
	ld	de, #0x0000
	jr	00104$
00103$:
	or	a, a
	jr	z, 00105$
	ld	de, #0x0800
	jr	00106$
00105$:
	ld	de, #0x1000
00106$:
00104$:
;src/core/tile_pool.c:190: uint16_t ct_base  = (bank == 0 ? VRAM_CT_BANK0  : (bank == 1 ? VRAM_CT_BANK1  : VRAM_CT_BANK2));
	inc	c
	dec	c
	jr	nz, 00107$
	ld	bc, #0x2000
	jr	00108$
00107$:
	or	a, a
	jr	z, 00109$
	ld	bc, #0x2800
	jr	00110$
00109$:
	ld	bc, #0x3000
00110$:
00108$:
	push	bc
	pop	iy
;src/core/tile_pool.c:191: uint16_t off = (uint16_t)tile_id << 3;
	ld	l, -1 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
;src/core/tile_pool.c:192: uint8_t sub = (uint8_t)(y_sub & 7U);
	ld	a, 4 (ix)
	and	a, #0x07
	ld	c, a
;src/core/tile_pool.c:196: (uint8_t)(height_tiles << 3), 2);
	ld	a, 9 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-4 (ix), a
;src/core/tile_pool.c:195: src_pgt + sub, src_ct + sub,
	ld	a, c
	add	a, 7 (ix)
	ld	-3 (ix), a
	ld	a, #0x00
	adc	a, 8 (ix)
	ld	-2 (ix), a
	ld	a, c
	add	a, 5 (ix)
	ld	c, a
	ld	a, #0x00
	adc	a, 6 (ix)
	ld	b, a
;src/core/tile_pool.c:194: dtq_enqueue((uint16_t)(pgt_base + off), (uint16_t)(ct_base + off),
	push	bc
	ld	c, l
	ld	b, h
	add	iy, bc
	pop	bc
	add	hl, de
	ld	d, #0x02
	ld	e, -4 (ix)
	push	de
	ld	e, -3 (ix)
	ld	d, -2 (ix)
	push	de
	push	bc
	push	iy
	pop	de
	call	_dtq_enqueue
;src/core/tile_pool.c:197: }
	ld	sp, ix
	pop	ix
	pop	hl
	pop	af
	pop	af
	pop	af
	jp	(hl)
	.area _CODE
	.area _INITIALIZER
__xinit__frame_cnt:
	.db #0x00	; 0
__xinit__vblank_flag:
	.db #0x00	; 0
__xinit__dtq_count:
	.db #0x00	; 0
__xinit__scroll_step_shift:
	.db #0x00	; 0
__xinit__debug_cpu_meter:
	.db #0x00	; 0
__xinit__air_control_mode:
	.db #0x00	; 0
__xinit__backdrop_color:
	.db #0x01	; 1
__xinit__dtq_frame_bytes:
	.dw #0x0000
	.area _CABS (ABS)
