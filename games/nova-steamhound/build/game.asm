;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module game
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _sound_update
	.globl _sound_play_se
	.globl _sound_set_bgm
	.globl _sound_stop
	.globl _sound_init
	.globl _title_update
	.globl _title_show
	.globl _title_draw_mode
	.globl _graphics_load_all
	.globl _ui_erase_debug_menu
	.globl _ui_draw_debug_menu
	.globl _ui_print_num
	.globl _ui_print_text
	.globl _ui_update_status
	.globl _ui_init_panel
	.globl _enemies_render_sprites
	.globl _bg_enemies_update
	.globl _enemies_update_ai
	.globl _player_render_sprites
	.globl _player_update_horizontal_push
	.globl _player_update_vertical_gravity
	.globl _player_update_input_wire
	.globl _map_update_animations
	.globl _map_clear_breath
	.globl _map_redraw_cell
	.globl _map_load_stage
	.globl _vdp_update_sprites
	.globl _vdp_flush_screen
	.globl _vdp_wait_vsync
	.globl _vdp_write_data
	.globl _vdp_set_register
	.globl _vdp_init_screen2
	.globl _msx_snsmat
	.globl _msx_get_trigger
	.globl _msx_get_stick
	.globl _g_ctx
	.globl _game_init
	.globl _game_start_stage
	.globl _game_update_frame
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_g_ctx::
	.ds 647
_game_update_frame_s_prev_lr_30001_134:
	.ds 1
_game_update_frame_s_prev_left_key_30003_173:
	.ds 1
_game_update_frame_s_prev_right_key_30003_173:
	.ds 1
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_s_prev_retry_key:
	.ds 1
_s_prev_esc_key:
	.ds 1
_s_prev_l_key:
	.ds 1
_s_prev_c_key:
	.ds 1
_s_prev_s_key:
	.ds 1
_s_sound_track:
	.ds 1
_s_state_timer:
	.ds 1
_s_debug_stage:
	.ds 1
_s_prev_space_key:
	.ds 1
_s_prev_jiffy:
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
;src/game.c:249: static bool s_prev_lr = false;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 19 loaded (#_game_update_frame_s_prev_lr_30001_134) from a directly instead of using hl.
;src/game.c:372: static bool s_prev_left_key = false;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_game_update_frame_s_prev_lr_30001_134), a
; common peephole 94a' reused constant #0 in a.
	ld	(#_game_update_frame_s_prev_left_key_30003_173), a
; common peephole 19 loaded (#_game_update_frame_s_prev_left_key_30003_173) from a directly instead of using hl.
;src/game.c:373: static bool s_prev_right_key = false;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	hl, #_game_update_frame_s_prev_right_key_30003_173
	ld	(hl), a
;--------------------------------------------------------
; Home
;--------------------------------------------------------
	.area _HOME
	.area _HOME
;--------------------------------------------------------
; code
;--------------------------------------------------------
	.area _CODE
;src/game.c:30: static void render_all_sprites(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function render_all_sprites
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 129 bytes.
_render_all_sprites:
	call	___sdcc_enter_ix
;	adjustStack by -129
	ld	hl, #-129
	add	hl, sp
	ld	sp, hl
;src/game.c:33: uint8_t sprite_count = 0;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;src/game.c:34: player_render_sprites(sprites, &sprite_count);
;	genAddrOf
	ld	hl, #128
	add	hl, sp
	ex	de, hl
;	genCast
;	(locations are the same)
;	genAddrOf
	ld	hl, #0
	add	hl, sp
;	genCast
;	(locations are the same)
;	genSend
	push	hl
	push	de
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_player_render_sprites
	pop	de
	pop	hl
;src/game.c:35: enemies_render_sprites(sprites, &sprite_count);
;	genSend
	push	hl
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_enemies_render_sprites
	pop	hl
;src/game.c:36: vdp_update_sprites(sprites, sprite_count);
;	genIpush
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_update_sprites
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/game.c:37: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total render_all_sprites function size at codegen: 5 bytes.
_stage1_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage1_spawn:
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0b	; 11
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage2_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage2_spawn:
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x0c	; 12
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0d	; 13
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage3_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage3_spawn:
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0b	; 11
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x0c	; 12
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0c	; 12
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage4_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage4_spawn:
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0b	; 11
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0d	; 13
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage5_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage5_spawn:
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0c	; 12
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0b	; 11
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage6_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage6_spawn:
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x06	; 6
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x0b	; 11
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x0b	; 11
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0d	; 13
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage7_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage7_spawn:
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0c	; 12
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x0d	; 13
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage8_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage8_spawn:
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0d	; 13
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage9_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage9_spawn:
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x0a	; 10
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x0b	; 11
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage10_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage10_spawn:
	.db #0x01	; 1
	.db #0x07	; 7
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x05	; 5
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0b	; 11
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x0d	; 13
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x0c	; 12
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0c	; 12
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage11_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage11_spawn:
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x0a	; 10
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x0a	; 10
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0d	; 13
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage12_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage12_spawn:
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x06	; 6
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x06	; 6
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x0a	; 10
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage13_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage13_spawn:
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0b	; 11
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x0a	; 10
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x0a	; 10
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0d	; 13
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0b	; 11
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage14_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage14_spawn:
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x06	; 6
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x04	; 4
	.db #0x06	; 6
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x04	; 4
	.db #0x0a	; 10
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x06	; 6
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage15_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage15_spawn:
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x05	; 5
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x06	; 6
	.db #0x02	; 2
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x04	; 4
	.db #0x04	; 4
	.db #0x0a	; 10
	.db #0x07	; 7
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0c	; 12
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_stage16_bg:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x0a	; 10
_stage16_spawn:
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0c	; 12
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x01	; 1
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x09	; 9
	.db #0x0d	; 13
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x0a	; 10
	.db #0x07	; 7
	.db #0x0a	; 10
	.db #0x06	; 6
	.db #0x0b	; 11
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x0b	; 11
	.db #0x05	; 5
	.db #0x09	; 9
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0f	; 15
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x0d	; 13
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0xff	; 255
_g_stages:
	.dw _stage1_bg
	.dw _stage1_spawn
	.db #0x3c	; 60
	.dw _stage2_bg
	.dw _stage2_spawn
	.db #0x3c	; 60
	.dw _stage3_bg
	.dw _stage3_spawn
	.db #0x3c	; 60
	.dw _stage4_bg
	.dw _stage4_spawn
	.db #0x3c	; 60
	.dw _stage5_bg
	.dw _stage5_spawn
	.db #0x3c	; 60
	.dw _stage6_bg
	.dw _stage6_spawn
	.db #0x3c	; 60
	.dw _stage7_bg
	.dw _stage7_spawn
	.db #0x3c	; 60
	.dw _stage8_bg
	.dw _stage8_spawn
	.db #0x3c	; 60
	.dw _stage9_bg
	.dw _stage9_spawn
	.db #0x41	; 65	'A'
	.dw _stage10_bg
	.dw _stage10_spawn
	.db #0x41	; 65	'A'
	.dw _stage11_bg
	.dw _stage11_spawn
	.db #0x37	; 55	'7'
	.dw _stage12_bg
	.dw _stage12_spawn
	.db #0x37	; 55	'7'
	.dw _stage13_bg
	.dw _stage13_spawn
	.db #0x37	; 55	'7'
	.dw _stage14_bg
	.dw _stage14_spawn
	.db #0x37	; 55	'7'
	.dw _stage15_bg
	.dw _stage15_spawn
	.db #0x32	; 50	'2'
	.dw _stage16_bg
	.dw _stage16_spawn
	.db #0x32	; 50	'2'
_s_stage_bgms:
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x03	; 3
;src/game.c:39: static void draw_popup_box(const char *l1, const char *l2)
;	genLabel
;	genFunction
;	---------------------------------
; Function draw_popup_box
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_draw_popup_box:
;	genReceive
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:42: ui_print_text(7, 10, s_border);
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
	push	hl
	push	de
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	bc, #_draw_popup_box_s_border_10000_62
	push	bc
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	l, #0x0a
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_ui_print_text
	pop	de
	pop	hl
;src/game.c:43: ui_print_text(7, 11, l1);
;	genIpush
	push	de
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, #0x0b
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_ui_print_text
;src/game.c:44: ui_print_text(7, 12, l2);
;	genIpush
; common peephole 50a eliminated dead pop/push de pair.
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0c
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_ui_print_text
;src/game.c:45: ui_print_text(7, 13, s_border);
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_draw_popup_box_s_border_10000_62
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0d
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_ui_print_text
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/game.c:46: }
;	genEndFunction
	ret
;	Total draw_popup_box function size at codegen: 1 bytes.
_draw_popup_box_s_border_10000_62:
	.ascii "#----------------#"
	.db 0x00
;src/game.c:48: void game_init(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function game_init
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_game_init::
;src/game.c:50: g_ctx.state = GAME_STATE_TITLE;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x00
;src/game.c:51: g_ctx.current_stage = 1;
;	genPlus
	ld	hl, #_g_ctx + 1
;	genPointerSet
	ld	(hl), #0x01
;src/game.c:52: g_ctx.hard_mode = false;
;	genPlus
	ld	hl, #_g_ctx + 2
;	genPointerSet
	ld	(hl), #0x00
;src/game.c:53: g_ctx.score = 0;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;fetchPairLong
	ld	hl, #0x0000
	ld	((_g_ctx + 3)), hl
;src/game.c:54: g_ctx.lives = 5;
;	genPlus
	ld	hl, #_g_ctx + 7
;	genPointerSet
	ld	(hl), #0x05
;src/game.c:56: sound_init();
;	genCall
	call	_sound_init
;src/game.c:57: title_show();
;	genCall
	call	_title_show
;src/game.c:58: sound_set_bgm(BGM_TITLE_PROPOSAL_1);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genCall
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/game.c:59: }
;	genEndFunction
	jp	_sound_set_bgm
; common peephole 152 removed unused ret.
;	Total game_init function size at codegen: 1 bytes.
;src/game.c:64: void game_start_stage(uint8_t stage_num)
;	genLabel
;	genFunction
;	---------------------------------
; Function game_start_stage
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_game_start_stage::
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:66: g_ctx.current_stage = stage_num;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 1)
	ld	(hl), c
;src/game.c:67: g_ctx.stage_start_score = g_ctx.score;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, (#_g_ctx + 3)
;	genPointerSet
	ld	((_g_ctx + 5)), hl
;src/game.c:69: uint8_t st_idx = (stage_num - 1) % NUM_STAGES;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genMinus
	dec	hl
;	genSend
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x0010
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	__modsint
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:70: map_load_stage(&g_stages[st_idx]);
;	genAddrOf
	ld	bc, #_g_stages+0
;	genMult
;fetchPairLong
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, de
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	hl, bc
;	genCast
;	(locations are the same)
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_load_stage
;src/game.c:71: ui_init_panel();
;	genCall
	call	_ui_init_panel
;src/game.c:72: ui_update_status();
;	genCall
	call	_ui_update_status
;src/game.c:75: draw_popup_box("| STAGE    START |", g_ctx.hard_mode ? "|   NORA  HARD   |" : "|  NOVA  NORMAL  |");
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 2
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00103$
;	genAddrOf
	ld	de, #___str_2+0
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00104$
;	genLabel
00103$:
;	genAddrOf
	ld	de, #___str_3+0
;	genLabel
00104$:
;	genCast
;	(locations are the same)
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genSend
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #___str_1
;	genCall
	call	_draw_popup_box
;src/game.c:76: ui_print_num(15, 11, g_ctx.current_stage, 2);
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 1)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x00
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
	push	af
	inc	sp
;	genIpush
	push	bc
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0b
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0f
;	genCall
	call	_ui_print_num
;src/game.c:77: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:78: vdp_write_data(VRAM_NAME_TABLE, g_screen_buf, 768);
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genIpush
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x0300
	push	hl
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_screen_buf
	push	hl
;	genIpush
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x1800
	push	hl
;	genCall
	call	_vdp_write_data
;	adjustStack by 6
	pop	af
	pop	af
	pop	af
;src/game.c:79: render_all_sprites();
;	genCall
	call	_render_all_sprites
;src/game.c:81: g_ctx.state = GAME_STATE_STAGE_START;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x01
;src/game.c:82: s_state_timer = 75;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_state_timer
	ld	(hl), #0x4b
;src/game.c:83: s_prev_jiffy = SYS_JIFFY;
;	genPointerGet
;fetchPairLong
	ld	hl, #0xfc9e
;	_moveFrom_tpair_()
	ld	a, (hl)
; common peephole 96b move inc hl before ld (_s_prev_jiffy+0), a
	inc	hl
	ld	(_s_prev_jiffy+0), a
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	(_s_prev_jiffy+1), a
;src/game.c:84: sound_set_bgm(BGM_STAGE_START);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/game.c:85: }
;	genEndFunction
	jp	_sound_set_bgm
; common peephole 152 removed unused ret.
;	Total game_start_stage function size at codegen: 7 bytes.
___str_1:
	.ascii "| STAGE    START |"
	.db 0x00
___str_2:
	.ascii "|   NORA  HARD   |"
	.db 0x00
___str_3:
	.ascii "|  NOVA  NORMAL  |"
	.db 0x00
;src/game.c:89: static void update_stage_timer(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function update_stage_timer
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_update_stage_timer:
;src/game.c:91: uint16_t now = SYS_JIFFY;
;	genPointerGet
	ld	de, (#0xfc9e)
;src/game.c:92: uint16_t dt = now - s_prev_jiffy;
;	genMinus
;	Shift into pair
	ld	hl, #_s_prev_jiffy
	ld	a, e
	sub	a, (hl)
; common peephole 96b move inc hl before ld a, d
; common peephole 96b move inc hl before ld c, a
	inc	hl
	ld	c, a
	ld	a, d
	sbc	a, (hl)
	ld	b, a
;src/game.c:93: s_prev_jiffy = now;
;	genAssign
;	genMove_o size 2 result type 10 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(_s_prev_jiffy), de
;src/game.c:94: if (dt == 0) dt = 1;
;	genIfx
	ld	a, b
	or	a, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00102$
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	bc, #0x0001
;	genLabel
00102$:
;src/game.c:95: if (dt > 10) dt = 10;
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, c
	ld	d, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpGt
	ld	a, #0x0a
	cp	a, e
	ld	a, #0x00
	sbc	a, d
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00104$
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	bc, #0x000a
;	genLabel
00104$:
;src/game.c:97: g_ctx.time_tick += (uint8_t)dt;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 22) + 0)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, c
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 22)
	ld	(hl), a
;src/game.c:98: if (g_ctx.time_tick >= 60) {
;	genCmpLt
	sub	a, #0x3c
	ret	c
; common peephole 161 replaced jump by return.
;	skipping generated iCode
;src/game.c:99: g_ctx.time_tick -= 60;
;	genPointerGet
	ld	a, (#(_g_ctx + 22) + 0)
;	genCast
;	(locations are the same)
;	genMinus
	add	a, #0xc4
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/game.c:100: if (g_ctx.hard_mode && g_ctx.potion_timer > 0) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 2
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00108$
;	genPlus
	ld	hl, #_g_ctx + 635
;	genPointerGet
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00108$
;src/game.c:101: g_ctx.potion_timer--;
;	genMinus
; common peephole 155c turned add into dec.
	dec	a
;	genPointerSet
	ld	(hl), a
;src/game.c:102: if (g_ctx.potion_timer == 0) {
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00108$
;src/game.c:103: g_ctx.breath_range = 2;
;	genPlus
	ld	hl, #_g_ctx + 634
;	genPointerSet
	ld	(hl), #0x02
;	genLabel
00108$:
;src/game.c:106: if (g_ctx.time_left > 0) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 21) + 0)
;	genIfx
	or	a, a
	ret	z
; common peephole 161 replaced jump by return.
;src/game.c:107: g_ctx.time_left--;
;	genMinus
; common peephole 155c turned add into dec.
	dec	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 21)), a
; common peephole 19 loaded (#(_g_ctx + 21)) from a directly instead of using hl.
;src/game.c:110: if (g_ctx.time_left == 10 && !g_ctx.hurry_up) {
;	genCmpEq
	cp	a, #0x0a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00201$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00111$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00202$.
;	skipping generated iCode
;	genPlus
	ld	hl, #_g_ctx + 23
;	genPointerGet
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00111$
;src/game.c:111: g_ctx.hurry_up = true;
;	genPointerSet
	ld	(hl), #0x01
;src/game.c:112: sound_set_bgm(BGM_HURRY_OVERHEAT);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
;	genCall
	call	_sound_set_bgm
;	genLabel
00111$:
;src/game.c:114: ui_update_status();
;	genCall
	call	_ui_update_status
;src/game.c:115: if (g_ctx.time_left == 0) {
;	genPointerGet
	ld	a, (#(_g_ctx + 21) + 0)
;	genIfx
	or	a, a
;src/game.c:116: trigger_player_hit();
;	genCall
;src/game.c:117: return;
;	genRet
;	genLabel
	jp	z, _trigger_player_hit
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00119$.
;src/game.c:121: }
;	genEndFunction
	ret
;	Total update_stage_timer function size at codegen: 4 bytes.
;src/game.c:123: static void check_item_pickup(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function check_item_pickup
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 11 bytes.
_check_item_pickup:
	call	___sdcc_enter_ix
;	adjustStack by -11
	ld	hl, #-11
	add	hl, sp
	ld	sp, hl
;src/game.c:125: uint8_t pbx = g_ctx.player.bx;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 636 into a directly instead of using hl.
	ld	a, (#_g_ctx + 636)
	ld	-11 (ix), a
;src/game.c:126: uint8_t pby = g_ctx.player.by;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 637 into a directly instead of using hl.
	ld	a, (#_g_ctx + 637)
	ld	-10 (ix), a
;src/game.c:128: for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00122$:
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 441)
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a,-1 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
	jp	nc, 00124$
;	skipping generated iCode
;src/game.c:129: GameItem *it = &g_ctx.items[i];
;	genMult
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #(_g_ctx + 297)
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-3 (ix), l
	ld	-2 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-9 (ix), a
	ld	a, -2 (ix)
	ld	-8 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:130: if (it->active && !it->collected && it->x == pbx && it->y == pby) {
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -9 (ix)
	ld	-3 (ix), a
	ld	a, -8 (ix)
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -3 (ix)
	ld	h, -2 (ix)
	ld	de, #0x0005
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
;	genIfx
	bit	0, -2 (ix)
	jp	z, 00123$
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x0004
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-7 (ix), l
	ld	-6 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -7 (ix) -6 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
;	genIfx
	bit	0, -2 (ix)
	jp	nz, 00123$
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -9 (ix)
	ld	-5 (ix), a
	ld	a, -8 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -11 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00242$.
	jp	nz, 00123$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00243$.
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -9 (ix)
	ld	h, -8 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-3 (ix), l
	ld	-2 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -3 (ix) -2 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sub	a, -10 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00244$.
	jp	nz, 00123$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00245$.
;	skipping generated iCode
;src/game.c:131: it->collected = true;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -7 (ix)
	ld	h, -6 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), #0x01
;src/game.c:132: map_redraw_cell(it->x, it->y);
;	genPointerGet
;fetchPairLong
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genPointerGet
;fetchPairLong
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, c
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
;src/game.c:134: g_ctx.score += 500;
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 3)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-5 (ix), a
	ld	a, -2 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x01f4
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -5 (ix)
	ld	h, -4 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-3 (ix), l
	ld	-2 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 3)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/game.c:135: if (it->type == OBJ_STEAM_UP_ITEM) {
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	pop	bc
	push	bc
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	bc
	inc	bc
;	_moveFrom_tpair_()
	ld	a, (bc)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
; common peephole 33 loaded a from a instead of going through -2 (ix).
	ld	-2 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00246$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00110$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00247$.
;	skipping generated iCode
;src/game.c:136: g_ctx.breath_range = 4;
;	skipping iCode since result will be rematerialized
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 634)
	ld	(hl), #0x04
;src/game.c:137: g_ctx.potion_timer = g_ctx.hard_mode ? 15 : 0;
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 2
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	e, #0x0f
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00127$
; common peephole 159 removed unused label 00126$.
	ld	e, #0x00
; common peephole 171z used double assignment in case of z condition.
00127$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 635)
	ld	(hl), e
;src/game.c:138: sound_play_se(SE_POTION);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_sound_play_se
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00111$
;	genLabel
00110$:
;src/game.c:139: } else if (it->type == OBJ_TARGET_ITEM) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00248$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00111$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00249$.
;	skipping generated iCode
;src/game.c:140: g_ctx.targets_collected++;
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 8) + 0)
;	genPlus
	inc	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 8)), a
; common peephole 19 loaded (#(_g_ctx + 8)) from a directly instead of using hl.
;src/game.c:141: sound_play_se(SE_ITEM_COIN);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_sound_play_se
;src/game.c:145: for (uint8_t k = 0; k < g_ctx.item_count; ++k) {
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
; common peephole 92a combined constant loads into register pair.
	ld	de, #0x0
;	genLabel
00119$:
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 441)
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a, d
; common peephole 115a used (hl) in sub instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00103$
;	skipping generated iCode
;src/game.c:146: if (g_ctx.items[k].type == OBJ_TARGET_ITEM) total_targets++;
;	genMult
	ld	l, d
	ld	c, l
	add	hl, hl
	add	hl, bc
	add	hl, hl
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	bc, #(_g_ctx + 297)
	add	hl, bc
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
	cp	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00250$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00120$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00251$.
;	skipping generated iCode
;	genPlus
	inc	e
;	genLabel
00120$:
;src/game.c:145: for (uint8_t k = 0; k < g_ctx.item_count; ++k) {
;	genPlus
	inc	d
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00119$
;	genLabel
00103$:
;src/game.c:150: if (total_targets > 0 && g_ctx.targets_collected >= total_targets) {
;	genIfx
	ld	a, e
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00111$
;	genPointerGet
	ld	a, (#(_g_ctx + 8) + 0)
;	genCmpLt
	sub	a, e
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00111$
;	skipping generated iCode
;src/game.c:151: g_ctx.door_open = true;
;	genPlus
	ld	hl, #_g_ctx + 20
;	genPointerSet
	ld	(hl), #0x01
;	genLabel
00111$:
;src/game.c:154: ui_update_status();
;	genCall
	call	_ui_update_status
;	genLabel
00123$:
;src/game.c:128: for (uint8_t i = 0; i < g_ctx.item_count; ++i) {
;	genPlus
	inc	-1 (ix)
;	genGoto
	jp	00122$
;	genLabel
00124$:
;src/game.c:157: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total check_item_pickup function size at codegen: 23 bytes.
;src/game.c:159: static void trigger_player_hit(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function trigger_player_hit
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_trigger_player_hit:
;src/game.c:161: if (g_ctx.lives > 0) g_ctx.lives--;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 7) + 0)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
;	genMinus
; common peephole 155c turned add into dec.
	dec	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 7)), a
; common peephole 19 loaded (#(_g_ctx + 7)) from a directly instead of using hl.
;	genLabel
00102$:
;src/game.c:162: ui_update_status();
;	genCall
	call	_ui_update_status
;src/game.c:163: sound_stop();
;	genCall
	call	_sound_stop
;src/game.c:165: if (g_ctx.lives == 0) {
;	genPointerGet
	ld	a, (#(_g_ctx + 7) + 0)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00104$
;src/game.c:166: g_ctx.state = GAME_STATE_GAME_OVER;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x05
;src/game.c:167: s_state_timer = 150;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_state_timer
	ld	(hl), #0x96
;src/game.c:168: draw_popup_box("|   GAME  OVER   |", "| SCORE    00000 |");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #___str_5
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #___str_4
;	genCall
	call	_draw_popup_box
;src/game.c:169: ui_print_num(18, 12, g_ctx.score, 5);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, (#_g_ctx + 3)
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x05
	push	af
	inc	sp
;	genIpush
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0c
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x12
;	genCall
	call	_ui_print_num
;src/game.c:170: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:171: vdp_update_sprites(0, 0);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x0000
;	genCall
	call	_vdp_update_sprites
;src/game.c:172: sound_set_bgm(BGM_GAME_OVER);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_sound_set_bgm
;src/game.c:173: sound_play_se(SE_DAMAGE);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
;src/game.c:174: return;
;	genRet
	ld	a, #0x05
	jp	_sound_play_se
; common peephole 87a removed unreachable jump to 00105$
;	genLabel
00104$:
;src/game.c:177: game_start_stage(g_ctx.current_stage);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 1)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_game_start_stage
;src/game.c:178: sound_play_se(SE_DAMAGE);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x05
;	genCall
;	genLabel
; common peephole 159 removed unused label 00105$.
;src/game.c:179: }
;	genEndFunction
	jp	_sound_play_se
; common peephole 152 removed unused ret.
;	Total trigger_player_hit function size at codegen: 1 bytes.
___str_4:
	.ascii "|   GAME  OVER   |"
	.db 0x00
___str_5:
	.ascii "| SCORE    00000 |"
	.db 0x00
;src/game.c:181: static bool player_hits_box(uint8_t ex, uint8_t ey)
;	genLabel
;	genFunction
;	---------------------------------
; Function player_hits_box
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_player_hits_box:
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, l
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:183: int16_t dx = (int16_t)g_ctx.player.px - (int16_t)ex;
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, (#_g_ctx + 638)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	b, #0x00
;	genMinus
	ld	a, l
	sub	a, c
	ld	c, a
	ld	a, h
	sbc	a, b
	ld	b, a
;src/game.c:184: int16_t dy = (int16_t)g_ctx.player.py - (int16_t)ey;
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, (#_g_ctx + 640)
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	d, #0x00
;	genMinus
	cp	a, a
	sbc	hl, de
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:185: return ((uint16_t)(dx + 7) < 15) && ((uint16_t)(dy + 7) < 15);
;	genCast
;	(locations are the same)
;	genPlus
;fetchPairLong
	ld	hl, #0x0007
	add	hl, bc
;	genCast
;	(locations are the same)
;	genCast
;	(locations are the same)
;	genCmpLt
	ld	a, l
	sub	a, #0x0f
	ld	a, h
	sbc	a, #0x00
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00103$
;	skipping generated iCode
;	genCast
;	(locations are the same)
;	genPlus
;fetchPairLong
	ld	hl, #0x0007
	add	hl, de
;	genCast
;	(locations are the same)
;	genCast
;	(locations are the same)
;	genCmpLt
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #0x000f
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	cp	a, a
	sbc	hl, de
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00104$
;	skipping generated iCode
;	genLabel
00103$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genGoto
	ret
; common peephole 160 replaced jump by return.
;	genLabel
00104$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
; common peephole 159 removed unused label 00105$.
;	genRet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/game.c:186: }
;	genEndFunction
	ret
;	Total player_hits_box function size at codegen: 1 bytes.
;src/game.c:188: static void check_enemy_collision(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function check_enemy_collision
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 6 bytes.
_check_enemy_collision:
	call	___sdcc_enter_ix
;	adjustStack by -6
	ld	hl, #-6
	add	hl, sp
	ld	sp, hl
;src/game.c:190: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00128$:
;	genPointerGet
	ld	hl, #_g_ctx + 530
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a,-1 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00108$
;	skipping generated iCode
;src/game.c:191: Enemy *e = &g_ctx.enemies[i];
;	skipping iCode since result will be rematerialized
;	genMult
	ld	a, -1 (ix)
	ld	c, a
	add	a, a
	add	a, c
	add	a, a
	add	a, a
	sub	a, c
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #<((_g_ctx + 442))
	ld	c, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 442))
	ld	b, a
;	genCast
;	(locations are the same)
;src/game.c:192: if (!e->active) continue;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x000a
	add	hl, bc
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ex	de, hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
	ld	a, (de)
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through l.
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00107$
;src/game.c:194: uint8_t ex = (uint8_t)((e->x << 4) + e->px);
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, c
	ld	h, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genLeftShift
	add	a, a
	add	a, a
	add	a, a
	add	a, a
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, c
	ld	h, b
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
;	genCast
;	(locations are the same)
;	genPlus
; common peephole 22a used (hl) in add directly instead of going through l.
	add	a, (hl)
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;src/game.c:195: uint8_t ey = (uint8_t)((e->y << 4) + e->py);
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, c
	ld	h, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genLeftShift
	add	a, a
	add	a, a
	add	a, a
	add	a, a
;	genAssign
;	genMove_o size 2 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, c
	ld	h, b
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
;	genCast
;	(locations are the same)
;	genPlus
; common peephole 22a used (hl) in add directly instead of going through l.
	add	a, (hl)
;	genCast
;	(locations are the same)
;src/game.c:198: if (player_hits_box(ex, ey)) {
;	genSend
	push	bc
	push	de
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_player_hits_box
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	bc
;	genIfx
	bit	0, l
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00107$
;src/game.c:199: if (e->stun_timer > 0) {
;	genAssign
;	(locations are the same)
;	genPointerGet
	ld	hl, #9
	add	hl, bc
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00104$
;src/game.c:201: e->active = false;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
	ld	(de), a
;src/game.c:202: g_ctx.score += 500;
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, (#(_g_ctx + 3) + 0)
;	genCast
;	(locations are the same)
;	genPlus
;fetchPairLong
	ld	bc, #0x01f4
	add	hl, bc
;	genCast
;	(locations are the same)
;	genPointerSet
	ld	((_g_ctx + 3)), hl
;src/game.c:203: sound_play_se(SE_ENGINE_START);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
;	genCall
	call	_sound_play_se
;src/game.c:204: ui_update_status();
;	genCall
	call	_ui_update_status
;src/game.c:205: continue;
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00107$
;	genLabel
00104$:
;src/game.c:207: trigger_player_hit();
;	genCall
	call	_trigger_player_hit
;src/game.c:208: return;
;	genRet
	jp	00131$
;	genLabel
00107$:
;src/game.c:190: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	genPlus
	inc	-1 (ix)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00128$
;	genLabel
00108$:
;src/game.c:213: uint8_t pbx = g_ctx.player.bx;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 636 into a directly instead of using hl.
	ld	a, (#_g_ctx + 636)
	ld	-6 (ix), a
;src/game.c:214: uint8_t pby = g_ctx.player.by;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 637 into a directly instead of using hl.
	ld	a, (#_g_ctx + 637)
	ld	-5 (ix), a
;src/game.c:215: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, #0x00
;	genLabel
00130$:
;	genPointerGet
	ld	hl, #_g_ctx + 627
;	_moveFrom_tpair_()
;	genCmpLt
;	skipping generated iCode
;src/game.c:216: BgEnemy *be = &g_ctx.bg_enemies[i];
;	genLeftShift
	ld	a, c
; common peephole 115a used (hl) in cp instead of going through b.
	cp	a, (hl)
	jp	nc, 00131$
; common peephole 107 removed load from c into a by replacing sub with cp
	add	a, a
	add	a, a
	add	a, a
;	genPlus
	add	a, #<((_g_ctx + 531))
	ld	e, a
	ld	a, #0x00
	adc	a, #>((_g_ctx + 531))
;	genCast
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	d, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:217: if (be->state == BGE_NONE) continue;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #0x0003
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	-2 (ix), l
	ld	-1 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -2 (ix) -1 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genIfx
	ld	a, b
	or	a, a
	jp	z, 00125$
;src/game.c:218: if (be->state == BGE_TRAPPED && be->x == pbx && be->y == pby) {
;	genCast
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-4 (ix), e
	ld	-3 (ix), d
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	push	de
	pop	iy
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	inc	iy
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, b
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00269$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00121$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00270$.
;	skipping generated iCode
;	genPointerGet
;fetchPairLong
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, -6 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00271$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00121$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00272$.
;	skipping generated iCode
;	genPointerGet
	ld	a, (iy)
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, -5 (ix)
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00273$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00121$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00274$.
;	skipping generated iCode
;src/game.c:220: be->state = BGE_ROLLING;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	(hl), #0x03
;src/game.c:221: be->dir = g_ctx.player.dir;
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #0x0002
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genPointerGet
	ld	a, (#_g_ctx + 644)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	(hl), a
;src/game.c:222: be->fast = false;
;	genPlus
;fetchPairLong
	ld	hl, #0x0007
	add	hl, de
;	genPointerSet
	ld	(hl), #0x00
;src/game.c:223: be->timer = 0;
;	genPlus
;fetchPairLong
	ld	hl, #0x0005
	add	hl, de
;	genPointerSet
	ld	(hl), #0x00
;src/game.c:224: be->combo = 0;
;	genPlus
;fetchPairLong
	ld	hl, #0x0006
	add	hl, de
;	genPointerSet
	ld	(hl), #0x00
;src/game.c:225: sound_play_se(SE_JUMP);
;	genSend
	push	bc
	push	iy
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genCall
	call	_sound_play_se
	pop	iy
	pop	bc
;src/game.c:226: map_redraw_cell(be->x, be->y);
;	genPointerGet
	ld	b, (iy)
;	genPointerGet
;fetchPairLong
	pop	de
	pop	hl
	push	hl
	push	de
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genSend
	push	bc
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, b
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_map_redraw_cell
	pop	bc
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00125$
;	genLabel
00121$:
;src/game.c:227: } else if (be->state == BGE_WALK) {
;	genCmpEq
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00275$.
; common peephole 163 changed absolute to relative conditional jump.
; common peephole 167 used djnz
	djnz	00125$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00276$.
;	skipping generated iCode
;src/game.c:228: uint8_t ex = (uint8_t)(be->x << 4);
;	genPointerGet
;fetchPairLong
	pop	de
	pop	hl
	push	hl
	push	de
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genLeftShift
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	ld	-1 (ix), a
;src/game.c:229: uint8_t ey = (uint8_t)(be->y << 4);
;	genPointerGet
	ld	a, (iy)
;	genLeftShift
	push	af
	add	a, a
	add	a, a
	add	a, a
	add	a, a
	ld	e, a
	pop	af
;src/game.c:230: if (g_ctx.is_sweep_stage && be->y >= 2 && be->y <= 8 && !(be->y & 1)) {
;	genPointerGet
	ld	hl, #_g_ctx + 628
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genIfx
	bit	0, b
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00112$
;	genCmpLt
	cp	a, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00112$
;	skipping generated iCode
;	genCmpGt
	cp	a, #0x09
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00112$
;	skipping generated iCode
;	genAnd
	rrca
; common peephole 80 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00277$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00112$
; common peephole 79 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00278$.
;	skipping generated iCode
;src/game.c:231: ey += 8;
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	add	a, #0x08
	ld	e, a
;	genLabel
00112$:
;src/game.c:233: if (player_hits_box(ex, ey)) {
;	genSend
	push	bc
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_player_hits_box
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
;	genIfx
	bit	0, e
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00125$
;src/game.c:234: trigger_player_hit();
;	genCall
	call	_trigger_player_hit
;src/game.c:235: return;
;	genRet
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00131$
;	genLabel
00125$:
;src/game.c:215: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genPlus
	inc	c
;	genGoto
	jp	00130$
;	genLabel
00131$:
;src/game.c:239: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total check_enemy_collision function size at codegen: 23 bytes.
;src/game.c:242: void game_update_frame(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function game_update_frame
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 138 bytes.
_game_update_frame::
	call	___sdcc_enter_ix
;	adjustStack by -138
	ld	hl, #-138
	add	hl, sp
	ld	sp, hl
;src/game.c:244: if (g_ctx.state == GAME_STATE_TITLE) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#_g_ctx + 0)
;src/game.c:257: g_ctx.hard_mode = !g_ctx.hard_mode;
;	skipping iCode since result will be rematerialized
;src/game.c:244: if (g_ctx.state == GAME_STATE_TITLE) {
;	genIfx
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
	jp	nz, 00110$
;src/game.c:245: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:246: title_update();
;	genCall
	call	_title_update
;src/game.c:247: sound_update();
;	genCall
	call	_sound_update
;src/game.c:250: uint8_t row8_t = msx_snsmat(8);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x08
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191a: move register store before stack restore
	ld	-1 (ix), l
	inc	sp
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:251: uint8_t stick_t = msx_get_stick(0);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genCall
	call	_msx_get_stick
;	adjustStack by 1
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:252: if (stick_t == 0) stick_t = msx_get_stick(1);
;	genIfx
; common peephole 33 loaded a from l instead of going through -2 (ix).
; common peephole 191a: move register store before stack restore
	ld	-2 (ix), l
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00102$
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genCall
	call	_msx_get_stick
;	adjustStack by 1
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191a: move register store before stack restore
	ld	-2 (ix), l
	inc	sp
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00102$:
;src/game.c:253: bool lr_pressed = ((row8_t & 0xF0) != 0xF0) ||
;	genCast
;	(locations are the same)
;	genAnd
	ld	a, -1 (ix)
	and	a, #0xf0
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpEq
	cp	a, #0xf0
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00892$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00220$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00893$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00220$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00894$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00220$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00895$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	dec	a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00220$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00896$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x05
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00220$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00897$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00221$
;	genLabel
00220$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x01
;	genLabel
00221$:
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:256: if (lr_pressed && !s_prev_lr) {
;	genIfx
	bit	0, -2 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00104$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_game_update_frame_s_prev_lr_30001_134
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00104$
;src/game.c:257: g_ctx.hard_mode = !g_ctx.hard_mode;
;	genPointerGet
	ld	a, (#(_g_ctx + 2) + 0)
;	genNot
	xor	a, #0x01
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 2)), a
; common peephole 19 loaded (#(_g_ctx + 2)) from a directly instead of using hl.
;src/game.c:258: sound_play_se(SE_SWITCH);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genCall
	call	_sound_play_se
;src/game.c:259: title_draw_mode(g_ctx.hard_mode);
;	genPointerGet
	ld	a, (#(_g_ctx + 2) + 0)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_title_draw_mode
;	genLabel
00104$:
;src/game.c:261: s_prev_lr = lr_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	(#_game_update_frame_s_prev_lr_30001_134), a
; common peephole 19 loaded (#_game_update_frame_s_prev_lr_30001_134) from a directly instead of using hl.
;src/game.c:264: if (msx_get_trigger(0) || msx_get_trigger(1)) {
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
; common peephole 33 loaded a from l instead of going through -1 (ix).
; common peephole 191a: move register store before stack restore
	ld	-1 (ix), l
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00106$
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
	jp	z, 00217$
; common peephole 84 jumped to 00217$ directly instead of via 00107$.
;	genLabel
00106$:
;src/game.c:265: vdp_init_screen2();
;	genCall
	call	_vdp_init_screen2
;src/game.c:266: graphics_load_all();
;	genCall
	call	_graphics_load_all
;src/game.c:267: game_start_stage(1);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genCall
	call	_game_start_stage
;src/game.c:268: vdp_display_on();
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0xe2
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genCall
	call	_vdp_set_register
;	genLabel
; common peephole 159 removed unused label 00107$.
;src/game.c:270: return;
;	genRet
	jp	00217$
;	genLabel
00110$:
;src/game.c:283: sound_set_bgm(s_stage_bgms[g_ctx.current_stage % 3]);
;	skipping iCode since result will be rematerialized
;src/game.c:273: if (g_ctx.state == GAME_STATE_STAGE_START) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	dec	a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00898$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00115$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00899$.
;	skipping generated iCode
;src/game.c:274: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:275: sound_update();
;	genCall
	call	_sound_update
;src/game.c:276: if (s_state_timer > 0) {
;	genIfx
	ld	a, (_s_state_timer+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00112$
;src/game.c:277: s_state_timer--;
;	genMinus
;	Shift into pair
	ld	hl, #_s_state_timer
	dec	(hl)
;	genGoto
	jp	00217$
; common peephole 83 jumped to 00217$ directly instead of via 00113$.
;	genLabel
00112$:
;src/game.c:279: ui_erase_debug_menu();
;	genCall
	call	_ui_erase_debug_menu
;src/game.c:280: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:281: g_ctx.state = GAME_STATE_PLAYING;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x02
;src/game.c:282: s_prev_jiffy = SYS_JIFFY;
;	genPointerGet
;fetchPairLong
	ld	hl, #0xfc9e
;	_moveFrom_tpair_()
	ld	a, (hl)
; common peephole 96b move inc hl before ld (_s_prev_jiffy+0), a
	inc	hl
	ld	(_s_prev_jiffy+0), a
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	(_s_prev_jiffy+1), a
;src/game.c:283: sound_set_bgm(s_stage_bgms[g_ctx.current_stage % 3]);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 1) + 0)
;	genCast
;	(locations are the same)
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x03
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	__moduchar
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, e
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #_s_stage_bgms
	add	hl, de
;	genPointerGet
	ld	a, (hl)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_sound_set_bgm
;	genLabel
; common peephole 159 removed unused label 00113$.
;src/game.c:285: return;
;	genRet
	jp	00217$
;	genLabel
00115$:
;src/game.c:288: if (g_ctx.state == GAME_STATE_STAGE_CLEAR) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00900$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00123$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00901$.
;	skipping generated iCode
;src/game.c:289: map_update_animations();
;	genCall
	call	_map_update_animations
;src/game.c:290: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:291: sound_update();
;	genCall
	call	_sound_update
;src/game.c:292: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:294: if (s_state_timer > 0) {
;	genIfx
	ld	a, (_s_state_timer+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00120$
;src/game.c:295: s_state_timer--;
;	genMinus
;	Shift into pair
	ld	hl, #_s_state_timer
	dec	(hl)
;	genGoto
	jp	00217$
; common peephole 83 jumped to 00217$ directly instead of via 00121$.
;	genLabel
00120$:
;src/game.c:296: } else if (g_ctx.current_stage >= NUM_STAGES) {
;	genPointerGet
	ld	a, (#(_g_ctx + 1) + 0)
;	genCmpLt
	cp	a, #0x10
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00117$
;	skipping generated iCode
;src/game.c:297: vdp_update_sprites(0, 0);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x0000
;	genCall
	call	_vdp_update_sprites
;src/game.c:298: draw_popup_box("|CONGRATULATIONS!|", "| ALL 16 STAGES! |");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #___str_7
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #___str_6
;	genCall
	call	_draw_popup_box
;src/game.c:299: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:300: g_ctx.state = GAME_STATE_ALL_CLEAR;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x04
;src/game.c:301: s_state_timer = 240;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_state_timer
	ld	(hl), #0xf0
;	genGoto
	jp	00217$
; common peephole 83 jumped to 00217$ directly instead of via 00121$.
;	genLabel
00117$:
;src/game.c:303: game_start_stage(g_ctx.current_stage + 1);
;	genCast
;	(locations are the same)
;	genPlus
	inc	a
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_game_start_stage
;	genLabel
; common peephole 159 removed unused label 00121$.
;src/game.c:305: return;
;	genRet
	jp	00217$
;	genLabel
00123$:
;src/game.c:318: g_ctx.lives = 5;
;	skipping iCode since result will be rematerialized
;src/game.c:319: g_ctx.score = 0;
;	skipping iCode since result will be rematerialized
;src/game.c:308: if (g_ctx.state == GAME_STATE_ALL_CLEAR) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x04
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00902$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00132$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00903$.
;	skipping generated iCode
;src/game.c:309: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:310: sound_update();
;	genCall
	call	_sound_update
;src/game.c:311: if (s_state_timer > 0) {
;	genIfx
	ld	a, (_s_state_timer+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00129$
;src/game.c:312: s_state_timer--;
;	genMinus
;	Shift into pair
	ld	hl, #_s_state_timer
	dec	(hl)
;src/game.c:313: if (s_state_timer < 210 && (msx_get_trigger(0) || msx_get_trigger(1))) {
;	genCmpLt
	ld	a, (_s_state_timer+0)
	sub	a, #0xd2
	jp	nc, 00217$
; common peephole 84 jumped to 00217$ directly instead of via 00130$.
;	skipping generated iCode
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00124$
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
	jp	z, 00217$
; common peephole 84 jumped to 00217$ directly instead of via 00130$.
;	genLabel
00124$:
;src/game.c:314: s_state_timer = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_state_timer), a
; common peephole 19 loaded (#_s_state_timer) from a directly instead of using hl.
;	genGoto
	jp	00217$
; common peephole 83 jumped to 00217$ directly instead of via 00130$.
;	genLabel
00129$:
;src/game.c:317: g_ctx.state = GAME_STATE_TITLE;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x00
;src/game.c:318: g_ctx.lives = 5;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 7)
	ld	(hl), #0x05
;src/game.c:319: g_ctx.score = 0;
;	genPointerSet
;fetchPairLong
	ld	hl, #0x0000
	ld	((_g_ctx + 3)), hl
;src/game.c:320: title_show();
;	genCall
	call	_title_show
;src/game.c:321: sound_set_bgm(BGM_TITLE_MAIN);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genCall
	call	_sound_set_bgm
;	genLabel
; common peephole 159 removed unused label 00130$.
;src/game.c:323: return;
;	genRet
	jp	00217$
;	genLabel
00132$:
;src/game.c:326: if (g_ctx.state == GAME_STATE_GAME_OVER) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x05
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00904$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00137$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00905$.
;	skipping generated iCode
;src/game.c:327: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:328: sound_update();
;	genCall
	call	_sound_update
;src/game.c:329: if (s_state_timer > 0) {
;	genIfx
	ld	a, (_s_state_timer+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00134$
;src/game.c:330: s_state_timer--;
;	genMinus
;	Shift into pair
	ld	hl, #_s_state_timer
	dec	(hl)
;	genGoto
	jp	00217$
; common peephole 83 jumped to 00217$ directly instead of via 00135$.
;	genLabel
00134$:
;src/game.c:332: g_ctx.state = GAME_STATE_TITLE;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x00
;src/game.c:333: g_ctx.lives = 5;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 7)
	ld	(hl), #0x05
;src/game.c:334: g_ctx.score = 0;
;	genPointerSet
;fetchPairLong
	ld	hl, #0x0000
	ld	((_g_ctx + 3)), hl
;src/game.c:335: title_show();
;	genCall
	call	_title_show
;src/game.c:336: sound_set_bgm(BGM_TITLE_MAIN);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genCall
	call	_sound_set_bgm
;	genLabel
; common peephole 159 removed unused label 00135$.
;src/game.c:338: return;
;	genRet
	jp	00217$
;	genLabel
00137$:
;src/game.c:342: bool esc_pressed = ((msx_snsmat(7) & 0x04) == 0);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genAnd
	and	a, #0x04
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genNot
	sub	a, #0x01
	ld	a, #0x00
	rla
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/game.c:343: if (g_ctx.state == GAME_STATE_DEBUG) {
;	genPointerGet
	ld	a, (#_g_ctx + 0)
;	genCmpEq
	cp	a, #0x06
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00906$.
	jp	nz, 00162$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00907$.
;	skipping generated iCode
;src/game.c:344: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:345: sound_update();
;	genCall
	call	_sound_update
;src/game.c:348: if (esc_pressed && !s_prev_esc_key) {
;	genIfx
	bit	0, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00139$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_prev_esc_key
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00139$
;src/game.c:349: s_prev_esc_key = true;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_esc_key
	ld	(hl), #0x01
;src/game.c:350: ui_erase_debug_menu();
;	genCall
	call	_ui_erase_debug_menu
;src/game.c:351: g_ctx.state = GAME_STATE_PLAYING;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x02
;src/game.c:352: sound_set_bgm(g_ctx.hurry_up ? BGM_HURRY_OVERHEAT : s_stage_bgms[g_ctx.current_stage % 3]);
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 23
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through c.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00231$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x04
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00232$
;	genLabel
00231$:
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#(_g_ctx + 1) + 0)
;	genCast
;	(locations are the same)
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x03
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	__moduchar
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, e
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #_s_stage_bgms
	add	hl, de
;	genPointerGet
	ld	a, (hl)
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00232$:
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_sound_set_bgm
;src/game.c:353: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:354: return;
;	genRet
	jp	00217$
;	genLabel
00139$:
;src/game.c:356: s_prev_esc_key = esc_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	(#_s_prev_esc_key), a
; common peephole 19 loaded (#_s_prev_esc_key) from a directly instead of using hl.
;src/game.c:359: uint8_t row8_dbg = msx_snsmat(8);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x08
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191a: move register store before stack restore
	ld	-3 (ix), l
	inc	sp
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:360: uint8_t row7_dbg = msx_snsmat(7);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191a: move register store before stack restore
	ld	-1 (ix), l
	inc	sp
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:361: bool space_pressed = ((row8_dbg & 0x01) == 0) || ((row7_dbg & 0x80) == 0) || msx_get_trigger(0) || msx_get_trigger(1);
;	genAnd
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00234$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00908$.
;	skipping generated iCode
;	genAnd
	bit	7, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00234$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00909$.
;	skipping generated iCode
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00234$
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genCall
	call	_msx_get_trigger
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00234$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00235$
;	genLabel
00234$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x01
;	genLabel
00235$:
;	genAssign
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:362: if (space_pressed && !s_prev_space_key) {
;	genIfx
	bit	0, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00142$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_prev_space_key
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00142$
;src/game.c:363: s_prev_space_key = true;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_space_key
	ld	(hl), #0x01
;src/game.c:364: ui_erase_debug_menu();
;	genCall
	call	_ui_erase_debug_menu
;src/game.c:365: g_ctx.state = GAME_STATE_PLAYING;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x02
;src/game.c:366: game_start_stage(s_debug_stage);
;	genSend
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_debug_stage)
;	genCall
	call	_game_start_stage
;src/game.c:367: return;
;	genRet
	jp	00217$
;	genLabel
00142$:
;src/game.c:369: s_prev_space_key = space_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#_s_prev_space_key), a
; common peephole 19 loaded (#_s_prev_space_key) from a directly instead of using hl.
;src/game.c:374: bool dbg_redraw = false;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x00
;src/game.c:375: bool left_pressed = ((row8_dbg & (1 << 4)) == 0) || (msx_get_stick(0) == STICK_LEFT) || (msx_get_stick(1) == STICK_LEFT);
;	genAnd
	bit	4, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00243$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00910$.
;	skipping generated iCode
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genCall
	call	_msx_get_stick
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpEq
	cp	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00243$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00911$.
;	skipping generated iCode
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genCall
	call	_msx_get_stick
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpEq
	cp	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00243$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00912$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00244$
;	genLabel
00243$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x01
;	genLabel
00244$:
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:376: bool right_pressed = ((row8_dbg & (1 << 7)) == 0) || (msx_get_stick(0) == STICK_RIGHT) || (msx_get_stick(1) == STICK_RIGHT);
;	genAnd
	bit	7, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00249$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00913$.
;	skipping generated iCode
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genCall
	call	_msx_get_stick
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpEq
	cp	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00249$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00914$.
;	skipping generated iCode
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
	push	af
	inc	sp
;	genCall
	call	_msx_get_stick
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpEq
	cp	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00249$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00915$.
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00250$
;	genLabel
00249$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x01
;	genLabel
00250$:
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:378: if (left_pressed && !s_prev_left_key) {
;	genIfx
	bit	0, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00145$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_game_update_frame_s_prev_left_key_30003_173
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00145$
;src/game.c:379: s_debug_stage = (s_debug_stage > 1) ? (s_debug_stage - 1) : NUM_STAGES;
;	genCmpGt
	ld	a, #0x01
; common peephole 54 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_debug_stage
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00254$
;	skipping generated iCode
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_debug_stage+0)
	ld	-1 (ix), a
;	genMinus
	dec	-1 (ix)
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), a
	rlca
	sbc	a, a
	ld	-1 (ix), a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00255$
;	genLabel
00254$:
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x10
	ld	-1 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genLabel
00255$:
;	genCast
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	(#_s_debug_stage), a
; common peephole 19 loaded (#_s_debug_stage) from a directly instead of using hl.
;src/game.c:380: dbg_redraw = true;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x01
;	genLabel
00145$:
;src/game.c:382: s_prev_left_key = left_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	(#_game_update_frame_s_prev_left_key_30003_173), a
; common peephole 19 loaded (#_game_update_frame_s_prev_left_key_30003_173) from a directly instead of using hl.
;src/game.c:384: if (right_pressed && !s_prev_right_key) {
;	genIfx
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00148$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_game_update_frame_s_prev_right_key_30003_173
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00148$
;src/game.c:385: s_debug_stage = (s_debug_stage < NUM_STAGES) ? (s_debug_stage + 1) : 1;
;	genCmpLt
	ld	a, (_s_debug_stage+0)
	sub	a, #0x10
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00256$
;	skipping generated iCode
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_debug_stage+0)
	ld	-1 (ix), a
;	genPlus
	inc	-1 (ix)
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), a
	rlca
	sbc	a, a
	ld	-1 (ix), a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00257$
;	genLabel
00256$:
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x01
	ld	-1 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genLabel
00257$:
;	genCast
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	(#_s_debug_stage), a
; common peephole 19 loaded (#_s_debug_stage) from a directly instead of using hl.
;src/game.c:386: dbg_redraw = true;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x01
;	genLabel
00148$:
;src/game.c:388: s_prev_right_key = right_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	(#_game_update_frame_s_prev_right_key_30003_173), a
; common peephole 19 loaded (#_game_update_frame_s_prev_right_key_30003_173) from a directly instead of using hl.
;src/game.c:391: bool l_pressed = ((msx_snsmat(4) & (1 << 1)) == 0);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
; common peephole 33 loaded a from l instead of going through -1 (ix).
; common peephole 191a: move register store before stack restore
	ld	-1 (ix), l
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
	and	a, #0x02
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genNot
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
	sub	a, #0x01
	ld	a, #0x00
	rla
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:392: if (l_pressed && !s_prev_l_key) {
;	genIfx
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00151$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_prev_l_key
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00151$
;src/game.c:393: s_prev_l_key = true;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_l_key
	ld	(hl), #0x01
;src/game.c:394: g_ctx.lives = (g_ctx.lives < 7) ? (g_ctx.lives + 1) : 1;
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#(_g_ctx + 7) + 0)
;	genCmpLt
; common peephole 33 loaded a from a instead of going through -2 (ix).
	ld	-2 (ix), a
; common peephole 0a removed redundant load from a into a.
	sub	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00258$
;	skipping generated iCode
;	genCast
;	(locations are the same)
;	genPlus
	inc	-2 (ix)
;	genCast
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00259$
;	genLabel
00258$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x01
;	genLabel
00259$:
;	genCast
;	(locations are the same)
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 7)), a
; common peephole 19 loaded (#(_g_ctx + 7)) from a directly instead of using hl.
;src/game.c:395: ui_update_status();
;	genCall
	call	_ui_update_status
;src/game.c:396: dbg_redraw = true;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x01
;	genLabel
00151$:
;src/game.c:398: s_prev_l_key = l_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	(#_s_prev_l_key), a
; common peephole 19 loaded (#_s_prev_l_key) from a directly instead of using hl.
;src/game.c:401: bool s_pressed = ((msx_snsmat(5) & (1 << 0)) == 0);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x05
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x01
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genNot
	sub	a, #0x01
	ld	a, #0x00
	rla
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:402: if (s_pressed && !s_prev_s_key) {
;	genIfx
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00154$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_prev_s_key
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00154$
;src/game.c:403: s_prev_s_key = true;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_s_key
	ld	(hl), #0x01
;src/game.c:404: s_sound_track = (s_sound_track & 7) + 1;
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_sound_track)
;	genAnd
	and	a, #0x07
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	inc	a
	ld	(#_s_sound_track), a
; common peephole 19 loaded (#_s_sound_track) from a directly instead of using hl.
;src/game.c:405: sound_set_bgm(s_sound_track - 1);
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_sound_track)
;	genMinus
; common peephole 155c turned add into dec.
	dec	a
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_sound_set_bgm
;src/game.c:406: dbg_redraw = true;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x01
;	genLabel
00154$:
;src/game.c:408: s_prev_s_key = s_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	(#_s_prev_s_key), a
; common peephole 19 loaded (#_s_prev_s_key) from a directly instead of using hl.
;src/game.c:411: bool m_pressed = ((msx_snsmat(4) & (1 << 2)) == 0);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x04
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genNot
	sub	a, #0x01
	ld	a, #0x00
	rla
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -3 (ix).
	ld	-3 (ix), a
; common peephole 0a removed redundant load from a into a.
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:412: if (m_pressed && !s_prev_c_key) {
;	genIfx
	bit	0, -3 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00157$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_prev_c_key
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00157$
;src/game.c:413: s_prev_c_key = true;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_c_key
	ld	(hl), #0x01
;src/game.c:414: g_ctx.hard_mode = !g_ctx.hard_mode;
;	genPointerGet
	ld	a, (#(_g_ctx + 2) + 0)
;	genNot
	xor	a, #0x01
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 2)), a
; common peephole 19 loaded (#(_g_ctx + 2)) from a directly instead of using hl.
;src/game.c:415: sound_play_se(SE_SWITCH);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genCall
	call	_sound_play_se
;src/game.c:416: dbg_redraw = true;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x01
;	genLabel
00157$:
;src/game.c:418: s_prev_c_key = m_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	(#_s_prev_c_key), a
; common peephole 19 loaded (#_s_prev_c_key) from a directly instead of using hl.
;src/game.c:420: if (dbg_redraw) {
;	genIfx
	bit	0, -2 (ix)
	jp	z, 00217$
; common peephole 84 jumped to 00217$ directly instead of via 00160$.
;src/game.c:421: ui_draw_debug_menu(s_debug_stage, s_sound_track);
;	genSend
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_sound_track)
	ld	l, a
;	genSend
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_debug_stage)
;	genCall
	call	_ui_draw_debug_menu
;src/game.c:422: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;	genLabel
; common peephole 159 removed unused label 00160$.
;src/game.c:424: return;
;	genRet
	jp	00217$
;	genLabel
00162$:
;src/game.c:427: if (esc_pressed && !s_prev_esc_key) {
;	genIfx
	bit	0, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00164$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_prev_esc_key
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00164$
;src/game.c:428: s_prev_esc_key = true;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_esc_key
	ld	(hl), #0x01
;src/game.c:429: g_ctx.state = GAME_STATE_DEBUG;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x06
;src/game.c:430: s_debug_stage = g_ctx.current_stage;
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 0 into a directly instead of using hl.
	ld	a, (#(_g_ctx + 1) + 0)
	ld	(#_s_debug_stage), a
; common peephole 19 loaded (#_s_debug_stage) from a directly instead of using hl.
;src/game.c:431: sound_stop();
;	genCall
	call	_sound_stop
;src/game.c:432: vdp_update_sprites(0, 0); /* Hide sprites under debug window */
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #0x0000
;	genCall
	call	_vdp_update_sprites
;src/game.c:433: ui_draw_debug_menu(s_debug_stage, s_sound_track);
;	genSend
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_sound_track)
	ld	l, a
;	genSend
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_debug_stage)
;	genCall
	call	_ui_draw_debug_menu
;src/game.c:434: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:435: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:436: return;
;	genRet
	jp	00217$
;	genLabel
00164$:
;src/game.c:438: s_prev_esc_key = esc_pressed;
;	genAssign
;	genMove_o size 1 result type 11 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	(#_s_prev_esc_key), a
; common peephole 19 loaded (#_s_prev_esc_key) from a directly instead of using hl.
;src/game.c:441: bool retry_key = ((msx_snsmat(4) & 0x80) == 0);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
	push	af
	inc	sp
;	genCall
	call	_msx_snsmat
;	adjustStack by 1
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 191c: move register store before stack restore
	ld	a, l
	inc	sp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	(locations are the same)
;	genAnd
	and	a, #0x80
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genNot
	sub	a, #0x01
	ld	a, #0x00
	rla
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genAssign
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 98 removed redundant load from c into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:442: if (retry_key && !s_prev_retry_key) {
;	genIfx
	bit	0,a
; common peephole 149 tested bit 0 of a directly instead of going through c.
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00167$
;	genIfx
; common peephole 61 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_prev_retry_key
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00167$
;src/game.c:443: s_prev_retry_key = true;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_prev_retry_key
	ld	(hl), #0x01
;src/game.c:444: game_start_stage(g_ctx.current_stage);
;	genPointerGet
	ld	a, (#(_g_ctx + 1) + 0)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_game_start_stage
;src/game.c:445: return;
;	genRet
	jp	00217$
;	genLabel
00167$:
;src/game.c:448: s_prev_retry_key = retry_key;
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#_s_prev_retry_key), a
; common peephole 19 loaded (#_s_prev_retry_key) from a directly instead of using hl.
;src/game.c:451: player_update_input_wire();
;	genCall
	call	_player_update_input_wire
;src/game.c:454: player_update_vertical_gravity();
;	genCall
	call	_player_update_vertical_gravity
;src/game.c:457: player_update_horizontal_push();
;	genCall
	call	_player_update_horizontal_push
;src/game.c:460: update_stage_timer();
;	genCall
	call	_update_stage_timer
;src/game.c:461: if (g_ctx.state != GAME_STATE_PLAYING) {
;	genPointerGet
	ld	a, (#_g_ctx + 0)
;	genCmpEq
	cp	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00916$.
;	skipping generated iCode
;src/game.c:462: return;
;	genRet
;	genLabel
	jp	nz, 00217$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00170$.
;src/game.c:464: if (g_ctx.breath_timer > 0) {
;	skipping iCode since result will be rematerialized
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 633)
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genIfx
	ld	a, c
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00174$
;src/game.c:465: g_ctx.breath_timer--;
;	genMinus
	ld	a, c
	dec	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 633)), a
; common peephole 19 loaded (#(_g_ctx + 633)) from a directly instead of using hl.
;src/game.c:466: if (g_ctx.breath_timer == 0) {
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00174$
;src/game.c:467: map_clear_breath();
;	genCall
	call	_map_clear_breath
;	genLabel
00174$:
;src/game.c:470: enemies_update_ai();
;	genCall
	call	_enemies_update_ai
;src/game.c:471: bg_enemies_update();
;	genCall
	call	_bg_enemies_update
;src/game.c:474: check_item_pickup();
;	genCall
	call	_check_item_pickup
;src/game.c:475: check_enemy_collision();
;	genCall
	call	_check_enemy_collision
;src/game.c:476: if (g_ctx.state != GAME_STATE_PLAYING) {
;	genPointerGet
	ld	a, (#_g_ctx + 0)
;	genCmpEq
	cp	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00917$.
;	skipping generated iCode
;src/game.c:477: return;
;	genRet
;	genLabel
	jp	nz, 00217$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00176$.
;src/game.c:481: bool sweep_cleared = g_ctx.door_open;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 20 into a directly instead of using hl.
	ld	a, (#_g_ctx + 20)
	ld	-1 (ix), a
;src/game.c:484: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;src/game.c:491: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;src/game.c:482: if (!sweep_cleared && g_ctx.targets_total == 0) {
;	genIfx
	bit	0, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00186$
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	a, (#_g_ctx + 9)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00186$
;src/game.c:483: sweep_cleared = true;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x01
;src/game.c:484: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, #0x00
;	genLabel
00206$:
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 627)
;	_moveFrom_tpair_()
;	genCmpLt
;	skipping generated iCode
;src/game.c:485: if (g_ctx.bg_enemies[i].state != BGE_NONE) {
;	genLeftShift
	ld	a, c
; common peephole 115a used (hl) in cp instead of going through b.
	cp	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00179$
; common peephole 107 removed load from c into a by replacing sub with cp
	add	a, a
	add	a, a
	add	a, a
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #(_g_ctx + 531)
	add	hl, de
;	genPointerGet
;fetchPairLong
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00207$
;src/game.c:486: sweep_cleared = false;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;src/game.c:487: break;
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00179$
;	genLabel
00207$:
;src/game.c:484: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genPlus
	inc	c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00206$
;	genLabel
00179$:
;src/game.c:490: if (sweep_cleared) {
;	genIfx
	bit	0, -1 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00186$
;src/game.c:491: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, #0x00
;	genLabel
00209$:
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 530)
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genCmpLt
	ld	a, c
	sub	a, b
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00186$
;	skipping generated iCode
;src/game.c:492: if (g_ctx.enemies[i].active) {
;	genMult
	ld	l, c
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #(_g_ctx + 442)
	add	hl, de
;	genPointerGet
;fetchPairLong
	ld	de, #0x000a
	add	hl, de
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through e.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00210$
;src/game.c:493: sweep_cleared = false;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;src/game.c:494: break;
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00186$
;	genLabel
00210$:
;src/game.c:491: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	genPlus
	inc	c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00209$
;	genLabel
00186$:
;src/game.c:500: if (sweep_cleared) {
;	genIfx
	bit	0, -1 (ix)
	jp	z, 00204$
;src/game.c:501: bool pacifist = true;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-9 (ix), #0x01
;src/game.c:502: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLabel
00212$:
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 627)
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a,-1 (ix)
; common peephole 22 used (hl) in sub directly instead of going through c.
	sub	a,(hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00190$
;	skipping generated iCode
;src/game.c:503: if (g_ctx.bg_enemies[i].state != BGE_WALK) {
;	genLeftShift
	ld	a, -1 (ix)
	add	a, a
	add	a, a
	add	a, a
	ld	-2 (ix), a
;	genPlus
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #(_g_ctx + 531)
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 0 de_dead 0 iy_dead 0 f_dead 1
	ld	h, #0x00
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerGet
;fetchPairLong
	ld	-3 (ix), l
	ld	-2 (ix), h
; common peephole 11 loaded lh from lh directly instead of going through -3 (ix) -2 (ix).
; common peephole 0a removed redundant load from l into l.
; common peephole 0a removed redundant load from h into h.
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	c, (hl)
;	genCmpEq
	dec	c
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00213$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00918$.
;	skipping generated iCode
;src/game.c:504: pacifist = false;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-9 (ix), #0x00
;src/game.c:505: break;
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00190$
;	genLabel
00213$:
;src/game.c:502: for (uint8_t i = 0; i < g_ctx.bg_enemy_count; ++i) {
;	genPlus
	inc	-1 (ix)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00212$
;	genLabel
00190$:
;src/game.c:508: if (pacifist) {
;	genIfx
	bit	0, -9 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00195$
;src/game.c:509: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, #0x00
;	genLabel
00215$:
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 530)
;	_moveFrom_tpair_()
	ld	b, (hl)
;	genCmpLt
	ld	a, c
	sub	a, b
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00195$
;	skipping generated iCode
;src/game.c:510: if (!g_ctx.enemies[i].active) {
;	genMult
	ld	l, c
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #(_g_ctx + 442)
	add	hl, de
;	genPointerGet
;fetchPairLong
	ld	de, #0x000a
	add	hl, de
;	_moveFrom_tpair_()
;	genIfx
; common peephole 73 tested bit 0 of (hl) directly instead of going through b.
	bit	0, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00216$
;src/game.c:511: pacifist = false;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-9 (ix), #0x00
;src/game.c:512: break;
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00195$
;	genLabel
00216$:
;src/game.c:509: for (uint8_t i = 0; i < g_ctx.enemy_count; ++i) {
;	genPlus
	inc	c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00215$
;	genLabel
00195$:
;src/game.c:517: uint16_t item_bonus = (uint16_t)g_ctx.targets_collected * 500;
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 8 into a directly instead of using hl.
	ld	a, (#_g_ctx + 8)
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMult
;fetchPairLong
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
; common peephole 11 loaded cb from a#0x00 directly instead of going through -2 (ix) -1 (ix).
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-8 (ix), a
	ld	a, -1 (ix)
	ld	-7 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/game.c:518: g_ctx.score += 1000 + (g_ctx.time_left * 10) + item_bonus;
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 3)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-5 (ix), a
;	skipping iCode since result will be rematerialized
;	genPointerGet
;	_moveFrom_tpair_()
; common peephole 18 loaded 21 into a directly instead of using hl.
	ld	a, (#_g_ctx + 21)
;	genCast
;	(locations are the same)
;	genMult
;fetchPairLong
; common peephole 33 loaded c from a instead of going through -1 (ix).
	ld	-1 (ix), a
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x03e8
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	(locations are the same)
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -8 (ix)
	ld	d, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	e, -6 (ix)
	ld	d, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	l, -4 (ix)
	ld	h, -3 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	add	hl, de
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-2 (ix), l
	ld	-1 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #(_g_ctx + 3)
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
	inc	hl
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	(hl), a
;src/game.c:519: if ((pacifist || (uint16_t)(g_ctx.score - g_ctx.stage_start_score) >= 8000) && g_ctx.lives < 7) {
;	genIfx
	bit	0, -9 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00199$
;	genPointerGet
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #(_g_ctx + 3)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-5 (ix), a
;	skipping iCode since result will be rematerialized
;	genPointerGet
	ld	hl, #_g_ctx + 5
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genMinus
	ld	a, -6 (ix)
	sub	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, -5 (ix)
	sbc	a, -3 (ix)
	ld	-1 (ix), a
;	genCast
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCmpLt
	ld	a, -2 (ix)
; common peephole 14 loaded -2 (ix) into a directly instead of going through c.
	ld	b, -1 (ix)
	sub	a, #0x40
	ld	a, b
	sbc	a, #0x1f
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00197$
;	skipping generated iCode
;	genLabel
00199$:
;	genPointerGet
	ld	a, (#(_g_ctx + 7) + 0)
;	genCmpLt
	cp	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00197$
;	skipping generated iCode
;src/game.c:520: g_ctx.lives++;
;	genPlus
	inc	a
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#(_g_ctx + 7)), a
; common peephole 19 loaded (#(_g_ctx + 7)) from a directly instead of using hl.
;	genLabel
00197$:
;src/game.c:522: ui_update_status();
;	genCall
	call	_ui_update_status
;src/game.c:523: if (pacifist) {
;	genIfx
	bit	0, -9 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00201$
;src/game.c:524: draw_popup_box("|  STAGE CLEAR!  |", "| PACIFIST 1UP!  |");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #___str_9
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #___str_8
;	genCall
	call	_draw_popup_box
;src/game.c:525: sound_play_se(SE_POTION);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_sound_play_se
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00202$
;	genLabel
00201$:
;src/game.c:527: draw_popup_box("|  STAGE CLEAR!  |", "| ITEM BONUS     |");
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #___str_10
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #___str_8
;	genCall
	call	_draw_popup_box
;src/game.c:528: ui_print_num(19, 12, item_bonus, 4);
;	genIpush
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x04
	push	af
	inc	sp
;	genIpush
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -8 (ix)
	ld	h, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	hl
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0c
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x13
;	genCall
	call	_ui_print_num
;	genLabel
00202$:
;src/game.c:531: g_ctx.state = GAME_STATE_STAGE_CLEAR;
;	genPointerSet
;	genMove_o size 2 result type 2 source type 7 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_g_ctx
	ld	(hl), #0x03
;src/game.c:532: s_state_timer = 130; /* ~2.17 seconds for the 96-frame Stage Clear Fanfare */
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_state_timer
	ld	(hl), #0x82
;src/game.c:533: sound_set_bgm(BGM_STAGE_CLEAR);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x05
;	genCall
	call	_sound_set_bgm
;src/game.c:535: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:536: sound_update();
;	genCall
	call	_sound_update
;src/game.c:537: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:541: uint8_t clear_count = 0;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-10 (ix), #0x00
;src/game.c:542: player_render_sprites(clear_sprites, &clear_count);
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genSend
;	genMove_o size 2 result type 2 source type 8 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #128
	add	hl, sp
	ex	de, hl
;	genSend
;	genMove_o size 2 result type 2 source type 8 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	hl, #0
	add	hl, sp
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_player_render_sprites
;src/game.c:543: vdp_update_sprites(clear_sprites, clear_count);
;	genIpush
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -10 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	push	af
	inc	sp
;	genSend
;	genMove_o size 2 result type 2 source type 8 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #1
	add	hl, sp
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCall
	call	_vdp_update_sprites
;src/game.c:544: return;
;	genRet
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00217$
;	genLabel
00204$:
;src/game.c:548: map_update_animations();
;	genCall
	call	_map_update_animations
;src/game.c:551: vdp_wait_vsync();
;	genCall
	call	_vdp_wait_vsync
;src/game.c:552: sound_update();
;	genCall
	call	_sound_update
;src/game.c:555: vdp_flush_screen();
;	genCall
	call	_vdp_flush_screen
;src/game.c:558: render_all_sprites();
;	genCall
	call	_render_all_sprites
;	genLabel
00217$:
;src/game.c:559: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total game_update_frame function size at codegen: 62 bytes.
___str_6:
	.ascii "|CONGRATULATIONS!|"
	.db 0x00
___str_7:
	.ascii "| ALL 16 STAGES! |"
	.db 0x00
___str_8:
	.ascii "|  STAGE CLEAR!  |"
	.db 0x00
___str_9:
	.ascii "| PACIFIST 1UP!  |"
	.db 0x00
___str_10:
	.ascii "| ITEM BONUS     |"
	.db 0x00
	.area _CODE
	.area _INITIALIZER
__xinit__s_prev_retry_key:
	.db #0x00	;  0
__xinit__s_prev_esc_key:
	.db #0x00	;  0
__xinit__s_prev_l_key:
	.db #0x00	;  0
__xinit__s_prev_c_key:
	.db #0x00	;  0
__xinit__s_prev_s_key:
	.db #0x00	;  0
__xinit__s_sound_track:
	.db #0x01	; 1
__xinit__s_state_timer:
	.db #0x00	; 0
__xinit__s_debug_stage:
	.db #0x01	; 1
__xinit__s_prev_space_key:
	.db #0x00	;  0
__xinit__s_prev_jiffy:
	.dw #0x0000
	.area _CABS (ABS)
