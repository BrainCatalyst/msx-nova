;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module sound
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _msx_gicini
	.globl _sound_play_se
	.globl _sound_init
	.globl _sound_stop
	.globl _sound_set_bgm
	.globl _sound_get_bgm
	.globl _sound_update
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
_psg_reg_select	=	0x00a0
_psg_data_write	=	0x00a1
_psg_data_read	=	0x00a2
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_s_cur_track:
	.ds 1
_s_playing:
	.ds 1
_s_step_idx:
	.ds 1
_s_sub_tick:
	.ds 1
_s_note_a:
	.ds 1
_s_env_a:
	.ds 1
_s_note_b:
	.ds 1
_s_env_b:
	.ds 1
_s_note_c:
	.ds 1
_s_env_c:
	.ds 1
_s_drm_type:
	.ds 1
_s_drm_env:
	.ds 1
_s_se_id:
	.ds 1
_s_se_tick:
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
;src/sound.c:18: static void psg_write(uint8_t reg, uint8_t val)
;	genLabel
;	genFunction
;	---------------------------------
; Function psg_write
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_psg_write:
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:20: __asm di __endasm;
;	genInline
;	genInline
	di	
;src/sound.c:21: psg_reg_select = reg;
;	genAssign
	out	(_psg_reg_select), a
;src/sound.c:22: psg_data_write = val;
;	genAssign
	ld	a, l
	out	(_psg_data_write), a
;src/sound.c:23: __asm ei __endasm;
;	genInline
;	genInline
	ei	
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/sound.c:24: }
;	genEndFunction
	ret
;	Total psg_write function size at codegen: 1 bytes.
;src/sound.c:26: static void psg_write_per(uint8_t reg, uint16_t per)
;	genLabel
;	genFunction
;	---------------------------------
; Function psg_write_per
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_psg_write_per:
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:28: psg_write(reg, (uint8_t)(per & 0xFF));
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	l, e
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
	push	bc
	push	de
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
	ld	a, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_psg_write
	pop	de
	pop	bc
;src/sound.c:29: psg_write(reg + 1, (uint8_t)((per >> 8) & 0x0F));
;	genGetByte
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, d
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genAnd
	and	a, #0x0f
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genCast
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, c
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	inc	a
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
;	genCall
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/sound.c:30: }
;	genEndFunction
	jp	_psg_write
; common peephole 152 removed unused ret.
;	Total psg_write_per function size at codegen: 1 bytes.
;src/sound.c:399: void sound_play_se(uint8_t se_id)
;	genLabel
;	genFunction
;	---------------------------------
; Function sound_play_se
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_sound_play_se::
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:402: if (s_se_id == SE_ENGINE_START && se_id != SE_ENGINE_START && se_id != SE_DAMAGE) return;
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	sub	a, #0x04
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00131$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00102$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00132$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00133$.
;	skipping generated iCode
;	genCmpEq
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, c
	cp	a, #0x04
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00102$
; common peephole 107 removed load from c into a by replacing sub with cp
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x05
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00134$.
;	skipping generated iCode
;	genRet
;	genLabel
	ret	nz
; common peephole 161 replaced jump by return.
; common peephole 82 removed jp by using inverse jump logic
00102$:
;src/sound.c:403: s_se_id = se_id;
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_se_id
	ld	(hl), c
;src/sound.c:404: s_se_tick = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_se_tick), a
; common peephole 19 loaded (#_s_se_tick) from a directly instead of using hl.
;	genLabel
; common peephole 159 removed unused label 00105$.
;src/sound.c:405: }
;	genEndFunction
	ret
;	Total sound_play_se function size at codegen: 1 bytes.
_g_psg_periods:
	.dw #0x0000
	.dw #0x06ae
	.dw #0x064e
	.dw #0x05f4
	.dw #0x059e
	.dw #0x054d
	.dw #0x0501
	.dw #0x04b9
	.dw #0x0475
	.dw #0x0435
	.dw #0x03f9
	.dw #0x03c0
	.dw #0x038a
	.dw #0x0357
	.dw #0x0327
	.dw #0x02fa
	.dw #0x02cf
	.dw #0x02a7
	.dw #0x0281
	.dw #0x025d
	.dw #0x023b
	.dw #0x021b
	.dw #0x01fc
	.dw #0x01e0
	.dw #0x01c5
	.dw #0x01ac
	.dw #0x0194
	.dw #0x017d
	.dw #0x0168
	.dw #0x0153
	.dw #0x0140
	.dw #0x012e
	.dw #0x011d
	.dw #0x010d
	.dw #0x00fe
	.dw #0x00f0
	.dw #0x00e2
	.dw #0x00d6
	.dw #0x00ca
	.dw #0x00be
	.dw #0x00b4
	.dw #0x00aa
	.dw #0x00a0
	.dw #0x0097
	.dw #0x008f
	.dw #0x0087
	.dw #0x007f
	.dw #0x0078
	.dw #0x0071
	.dw #0x006b
	.dw #0x0065
	.dw #0x005f
	.dw #0x005a
	.dw #0x0055
	.dw #0x0050
	.dw #0x004c
	.dw #0x0047
	.dw #0x0043
	.dw #0x0040
	.dw #0x003c
	.dw #0x0039
_p1_lead:
	.db #0x1b	; 27
	.db #0xff	; 255
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0x20	; 32
	.db #0x1e	; 30
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x20	; 32
	.db #0xff	; 255
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0x1e	; 30
	.db #0xff	; 255
	.db #0x1b	; 27
	.db #0x00	; 0
	.db #0x23	; 35
	.db #0xff	; 255
	.db #0x22	; 34
	.db #0x20	; 32
	.db #0x1e	; 30
	.db #0xff	; 255
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0xff	; 255
	.db #0x1d	; 29
	.db #0xff	; 255
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x27	; 39
	.db #0xff	; 255
	.db #0x25	; 37
	.db #0x23	; 35
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0x20	; 32
	.db #0x1e	; 30
	.db #0x20	; 32
	.db #0x22	; 34
	.db #0x23	; 35
	.db #0x20	; 32
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0x1e	; 30
	.db #0xff	; 255
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x20	; 32
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0xff	; 255
	.db #0x27	; 39
	.db #0xff	; 255
	.db #0x1b	; 27
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p1_harm:
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1e	; 30
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x19	; 25
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1d	; 29
	.db #0x00	; 0
	.db #0x16	; 22
	.db #0x1b	; 27
	.db #0x12	; 18
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1b	; 27
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x15	; 21
	.db #0x00	; 0
	.db #0x16	; 22
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x16	; 22
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x1b	; 27
	.db #0x00	; 0
	.db #0x1b	; 27
	.db #0x00	; 0
	.db #0x20	; 32
	.db #0x00	; 0
	.db #0x1e	; 30
	.db #0x00	; 0
	.db #0x1b	; 27
	.db #0x00	; 0
	.db #0x17	; 23
	.db #0x00	; 0
	.db #0x1d	; 29
	.db #0x00	; 0
	.db #0x16	; 22
	.db #0x00	; 0
	.db #0x14	; 20
	.db #0x00	; 0
	.db #0x12	; 18
	.db #0x16	; 22
	.db #0x1e	; 30
	.db #0x00	; 0
	.db #0x12	; 18
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p1_bass:
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x05	; 5
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x0b	; 11
	.db #0xff	; 255
	.db #0x06	; 6
	.db #0x00	; 0
	.db #0x09	; 9
	.db #0xff	; 255
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0xff	; 255
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x0b	; 11
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0xff	; 255
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0x0a	; 10
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p1_drums:
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_p2_lead:
	.db #0x25	; 37
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x2c	; 44
	.db #0xff	; 255
	.db #0x29	; 41
	.db #0x2c	; 44
	.db #0x2e	; 46
	.db #0x2c	; 44
	.db #0xff	; 255
	.db #0x29	; 41
	.db #0x00	; 0
	.db #0x27	; 39
	.db #0x29	; 41
	.db #0x25	; 37
	.db #0x00	; 0
	.db #0x2a	; 42
	.db #0x00	; 0
	.db #0x2e	; 46
	.db #0x2c	; 44
	.db #0xff	; 255
	.db #0x2a	; 42
	.db #0x29	; 41
	.db #0x27	; 39
	.db #0x29	; 41
	.db #0xff	; 255
	.db #0x2c	; 44
	.db #0x00	; 0
	.db #0x27	; 39
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x25	; 37
	.db #0x27	; 39
	.db #0x29	; 41
	.db #0x2c	; 44
	.db #0x2e	; 46
	.db #0xff	; 255
	.db #0x2c	; 44
	.db #0x29	; 41
	.db #0x2a	; 42
	.db #0xff	; 255
	.db #0x2e	; 46
	.db #0x31	; 49	'1'
	.db #0xff	; 255
	.db #0x2e	; 46
	.db #0x2c	; 44
	.db #0x00	; 0
	.db #0x2c	; 44
	.db #0x2a	; 42
	.db #0x29	; 41
	.db #0x27	; 39
	.db #0x29	; 41
	.db #0x2a	; 42
	.db #0x2c	; 44
	.db #0x30	; 48	'0'
	.db #0x31	; 49	'1'
	.db #0xff	; 255
	.db #0x2c	; 44
	.db #0x29	; 41
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p2_harm:
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0x20	; 32
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0x20	; 32
	.db #0x1b	; 27
	.db #0x20	; 32
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0x20	; 32
	.db #0x1e	; 30
	.db #0x22	; 34
	.db #0x25	; 37
	.db #0x22	; 34
	.db #0x1e	; 30
	.db #0x22	; 34
	.db #0x25	; 37
	.db #0x22	; 34
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0x20	; 32
	.db #0x1b	; 27
	.db #0x20	; 32
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x19	; 25
	.db #0x1d	; 29
	.db #0x22	; 34
	.db #0x1d	; 29
	.db #0x19	; 25
	.db #0x1d	; 29
	.db #0x22	; 34
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x22	; 34
	.db #0x25	; 37
	.db #0x22	; 34
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0x20	; 32
	.db #0x1b	; 27
	.db #0x20	; 32
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x1b	; 27
	.db #0x20	; 32
	.db #0x24	; 36
	.db #0x27	; 39
	.db #0x29	; 41
	.db #0xff	; 255
	.db #0x25	; 37
	.db #0x20	; 32
	.db #0x1d	; 29
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p2_bass:
	.db #0x0d	; 13
	.db #0x19	; 25
	.db #0x0d	; 13
	.db #0x19	; 25
	.db #0x0d	; 13
	.db #0x19	; 25
	.db #0x11	; 17
	.db #0x14	; 20
	.db #0x08	; 8
	.db #0x14	; 20
	.db #0x08	; 8
	.db #0x14	; 20
	.db #0x0d	; 13
	.db #0x11	; 17
	.db #0x14	; 20
	.db #0x19	; 25
	.db #0x06	; 6
	.db #0x12	; 18
	.db #0x06	; 6
	.db #0x12	; 18
	.db #0x06	; 6
	.db #0x12	; 18
	.db #0x0a	; 10
	.db #0x0d	; 13
	.db #0x0d	; 13
	.db #0x19	; 25
	.db #0x11	; 17
	.db #0x0d	; 13
	.db #0x08	; 8
	.db #0x14	; 20
	.db #0x0c	; 12
	.db #0x0f	; 15
	.db #0x0a	; 10
	.db #0x16	; 22
	.db #0x0a	; 10
	.db #0x16	; 22
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x16	; 22
	.db #0x11	; 17
	.db #0x06	; 6
	.db #0x12	; 18
	.db #0x0a	; 10
	.db #0x0d	; 13
	.db #0x0d	; 13
	.db #0x14	; 20
	.db #0x11	; 17
	.db #0x0d	; 13
	.db #0x08	; 8
	.db #0x14	; 20
	.db #0x0c	; 12
	.db #0x0f	; 15
	.db #0x08	; 8
	.db #0x0c	; 12
	.db #0x0f	; 15
	.db #0x14	; 20
	.db #0x0d	; 13
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p2_drums:
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_p3_lead:
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x24	; 36
	.db #0x29	; 41
	.db #0xff	; 255
	.db #0x27	; 39
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x24	; 36
	.db #0x29	; 41
	.db #0xff	; 255
	.db #0x2b	; 43
	.db #0x2c	; 44
	.db #0x29	; 41
	.db #0x2b	; 43
	.db #0xff	; 255
	.db #0x28	; 40
	.db #0xff	; 255
	.db #0x24	; 36
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x2c	; 44
	.db #0xff	; 255
	.db #0x2b	; 43
	.db #0x29	; 41
	.db #0x27	; 39
	.db #0xff	; 255
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x24	; 36
	.db #0xff	; 255
	.db #0x1d	; 29
	.db #0xff	; 255
	.db #0x22	; 34
	.db #0x24	; 36
	.db #0x25	; 37
	.db #0x27	; 39
	.db #0x28	; 40
	.db #0x24	; 36
	.db #0x2b	; 43
	.db #0x28	; 40
	.db #0x29	; 41
	.db #0xff	; 255
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x1d	; 29
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p3_harm:
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x19	; 25
	.db #0x16	; 22
	.db #0x19	; 25
	.db #0x16	; 22
	.db #0x18	; 24
	.db #0x12	; 18
	.db #0x11	; 17
	.db #0x10	; 16
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x18	; 24
	.db #0x16	; 22
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x18	; 24
	.db #0x13	; 19
	.db #0x16	; 22
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x10	; 16
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x1b	; 27
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x14	; 20
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x0f	; 15
	.db #0x1d	; 29
	.db #0x19	; 25
	.db #0x1d	; 29
	.db #0x19	; 25
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x1d	; 29
	.db #0x1d	; 29
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x20	; 32
	.db #0xff	; 255
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x14	; 20
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p3_bass:
	.db #0x05	; 5
	.db #0x11	; 17
	.db #0x05	; 5
	.db #0x11	; 17
	.db #0x05	; 5
	.db #0x11	; 17
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0x0a	; 10
	.db #0x16	; 22
	.db #0x0a	; 10
	.db #0x16	; 22
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x11	; 17
	.db #0x05	; 5
	.db #0x11	; 17
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0d	; 13
	.db #0x01	; 1
	.db #0x0d	; 13
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x14	; 20
	.db #0x08	; 8
	.db #0x14	; 20
	.db #0x0a	; 10
	.db #0x16	; 22
	.db #0x0a	; 10
	.db #0x16	; 22
	.db #0x05	; 5
	.db #0x11	; 17
	.db #0x08	; 8
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x0c	; 12
	.db #0x18	; 24
	.db #0x05	; 5
	.db #0xff	; 255
	.db #0x0c	; 12
	.db #0x08	; 8
	.db #0x05	; 5
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p3_drums:
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_p4_lead:
	.db #0x25	; 37
	.db #0x20	; 32
	.db #0x28	; 40
	.db #0x25	; 37
	.db #0x2c	; 44
	.db #0xff	; 255
	.db #0x2b	; 43
	.db #0x2c	; 44
	.db #0x2d	; 45
	.db #0x2c	; 44
	.db #0x2a	; 42
	.db #0x28	; 40
	.db #0x27	; 39
	.db #0xff	; 255
	.db #0x20	; 32
	.db #0x00	; 0
	.db #0x27	; 39
	.db #0x20	; 32
	.db #0x2a	; 42
	.db #0x27	; 39
	.db #0x2d	; 45
	.db #0xff	; 255
	.db #0x2c	; 44
	.db #0x2a	; 42
	.db #0x2c	; 44
	.db #0x2a	; 42
	.db #0x28	; 40
	.db #0x27	; 39
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x28	; 40
	.db #0x23	; 35
	.db #0x2c	; 44
	.db #0x28	; 40
	.db #0x25	; 37
	.db #0x21	; 33
	.db #0x2a	; 42
	.db #0x25	; 37
	.db #0x27	; 39
	.db #0x22	; 34
	.db #0x2b	; 43
	.db #0x27	; 39
	.db #0x2c	; 44
	.db #0xff	; 255
	.db #0x20	; 32
	.db #0xff	; 255
	.db #0x2d	; 45
	.db #0x2a	; 42
	.db #0x27	; 39
	.db #0x24	; 36
	.db #0x2c	; 44
	.db #0x28	; 40
	.db #0x25	; 37
	.db #0x27	; 39
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0x31	; 49	'1'
	.db #0xff	; 255
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p4_harm:
	.db #0x1c	; 28
	.db #0xff	; 255
	.db #0x20	; 32
	.db #0xff	; 255
	.db #0x19	; 25
	.db #0xff	; 255
	.db #0x1b	; 27
	.db #0x1c	; 28
	.db #0x1e	; 30
	.db #0xff	; 255
	.db #0x21	; 33
	.db #0xff	; 255
	.db #0x18	; 24
	.db #0xff	; 255
	.db #0x1b	; 27
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0xff	; 255
	.db #0x1b	; 27
	.db #0xff	; 255
	.db #0x1e	; 30
	.db #0xff	; 255
	.db #0x1b	; 27
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x1b	; 27
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0xff	; 255
	.db #0x14	; 20
	.db #0x00	; 0
	.db #0x20	; 32
	.db #0xff	; 255
	.db #0x23	; 35
	.db #0xff	; 255
	.db #0x21	; 33
	.db #0xff	; 255
	.db #0x1e	; 30
	.db #0xff	; 255
	.db #0x1f	; 31
	.db #0xff	; 255
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0x24	; 36
	.db #0xff	; 255
	.db #0x1b	; 27
	.db #0xff	; 255
	.db #0x1e	; 30
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x1c	; 28
	.db #0x20	; 32
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0xff	; 255
	.db #0x28	; 40
	.db #0xff	; 255
	.db #0x1c	; 28
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p4_bass:
	.db #0x01	; 1
	.db #0xff	; 255
	.db #0x0d	; 13
	.db #0xff	; 255
	.db #0x0b	; 11
	.db #0xff	; 255
	.db #0x0a	; 10
	.db #0xff	; 255
	.db #0x09	; 9
	.db #0xff	; 255
	.db #0x06	; 6
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x0c	; 12
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x01	; 1
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x0d	; 13
	.db #0x0b	; 11
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x04	; 4
	.db #0xff	; 255
	.db #0x10	; 16
	.db #0xff	; 255
	.db #0x06	; 6
	.db #0xff	; 255
	.db #0x12	; 18
	.db #0xff	; 255
	.db #0x03	; 3
	.db #0xff	; 255
	.db #0x0f	; 15
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x09	; 9
	.db #0xff	; 255
	.db #0x06	; 6
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x01	; 1
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p4_drums:
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x03	; 3
	.db #0x00	; 0
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x02	; 2
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x05	; 5
	.db #0x02	; 2
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_p5_lead:
	.db #0x19	; 25
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0x20	; 32
	.db #0x22	; 34
	.db #0x24	; 36
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p5_harm:
	.db #0x11	; 17
	.db #0x14	; 20
	.db #0x19	; 25
	.db #0x1d	; 29
	.db #0xff	; 255
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x1d	; 29
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p5_bass:
	.db #0x01	; 1
	.db #0x0d	; 13
	.db #0x05	; 5
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x05	; 5
	.db #0x06	; 6
	.db #0x08	; 8
	.db #0x01	; 1
	.db #0x08	; 8
	.db #0x0d	; 13
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p5_drums:
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x01	; 1
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_p6_lead:
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0x29	; 41
	.db #0x2c	; 44
	.db #0xff	; 255
	.db #0x2c	; 44
	.db #0x00	; 0
	.db #0x00	; 0
_p6_harm:
	.db #0x1d	; 29
	.db #0x20	; 32
	.db #0x25	; 37
	.db #0x29	; 41
	.db #0xff	; 255
	.db #0x29	; 41
	.db #0x00	; 0
	.db #0x00	; 0
_p6_bass:
	.db #0x0d	; 13
	.db #0x11	; 17
	.db #0x14	; 20
	.db #0x0d	; 13
	.db #0xff	; 255
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x00	; 0
_p6_drums:
	.db #0x01	; 1
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_p7_lead:
	.db #0x29	; 41
	.db #0xff	; 255
	.db #0x28	; 40
	.db #0xff	; 255
	.db #0x27	; 39
	.db #0xff	; 255
	.db #0x26	; 38
	.db #0xff	; 255
	.db #0x25	; 37
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p7_harm:
	.db #0x25	; 37
	.db #0xff	; 255
	.db #0x24	; 36
	.db #0xff	; 255
	.db #0x23	; 35
	.db #0xff	; 255
	.db #0x22	; 34
	.db #0xff	; 255
	.db #0x21	; 33
	.db #0x20	; 32
	.db #0x1d	; 29
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p7_bass:
	.db #0x0a	; 10
	.db #0xff	; 255
	.db #0x09	; 9
	.db #0xff	; 255
	.db #0x08	; 8
	.db #0xff	; 255
	.db #0x07	; 7
	.db #0xff	; 255
	.db #0x06	; 6
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0xff	; 255
	.db #0x00	; 0
	.db #0x00	; 0
_p7_drums:
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x01	; 1
	.db #0x04	; 4
	.db #0x05	; 5
	.db #0x04	; 4
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
_g_tracks:
	.db #0x06	; 6
	.db #0x40	; 64
	.db #0x00	; 0
	.db #0x00	; 0
	.dw _p1_lead
	.dw _p1_harm
	.dw _p1_bass
	.dw _p1_drums
	.db #0x05	; 5
	.db #0x40	; 64
	.db #0x02	; 2
	.db #0x02	; 2
	.dw _p2_lead
	.dw _p2_harm
	.dw _p2_bass
	.dw _p2_drums
	.db #0x05	; 5
	.db #0x40	; 64
	.db #0x02	; 2
	.db #0x02	; 2
	.dw _p3_lead
	.dw _p3_harm
	.dw _p3_bass
	.dw _p3_drums
	.db #0x04	; 4
	.db #0x40	; 64
	.db #0x03	; 3
	.db #0x03	; 3
	.dw _p4_lead
	.dw _p4_harm
	.dw _p4_bass
	.dw _p4_drums
	.db #0x03	; 3
	.db #0x40	; 64
	.db #0x02	; 2
	.db #0x02	; 2
	.dw _p2_lead
	.dw _p2_harm
	.dw _p2_bass
	.dw _p2_drums
	.db #0x06	; 6
	.db #0x10	; 16
	.db #0x00	; 0
	.db #0x00	; 0
	.dw _p5_lead
	.dw _p5_harm
	.dw _p5_bass
	.dw _p5_drums
	.db #0x07	; 7
	.db #0x08	; 8
	.db #0x00	; 0
	.db #0x00	; 0
	.dw _p6_lead
	.dw _p6_harm
	.dw _p6_bass
	.dw _p6_drums
	.db #0x07	; 7
	.db #0x10	; 16
	.db #0x00	; 0
	.db #0x00	; 0
	.dw _p7_lead
	.dw _p7_harm
	.dw _p7_bass
	.dw _p7_drums
;src/sound.c:407: void sound_init(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function sound_init
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_sound_init::
;src/sound.c:409: msx_gicini();
;	genCall
	call	_msx_gicini
;src/sound.c:411: psg_write(7, 0xB8);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0xb8
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_psg_write
;src/sound.c:412: psg_write(8, 0);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x08
;	genCall
	call	_psg_write
;src/sound.c:413: psg_write(9, 0);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x09
;	genCall
	call	_psg_write
;src/sound.c:414: psg_write(10, 0);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0a
;	genCall
	call	_psg_write
;src/sound.c:415: s_cur_track = BGM_TITLE_PROPOSAL_1;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 19 loaded (#_s_cur_track) from a directly instead of using hl.
;src/sound.c:416: s_playing = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_cur_track), a
; common peephole 94a' reused constant #0 in a.
	ld	(#_s_playing), a
; common peephole 19 loaded (#_s_playing) from a directly instead of using hl.
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/sound.c:417: }
;	genEndFunction
	ret
;	Total sound_init function size at codegen: 1 bytes.
;src/sound.c:419: void sound_stop(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function sound_stop
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_sound_stop::
;src/sound.c:421: s_playing = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_playing), a
; common peephole 19 loaded (#_s_playing) from a directly instead of using hl.
;src/sound.c:422: psg_write(7, 0xB8);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0xb8
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_psg_write
;src/sound.c:423: psg_write(8, 0);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x08
;	genCall
	call	_psg_write
;src/sound.c:424: psg_write(9, 0);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x09
;	genCall
	call	_psg_write
;src/sound.c:425: psg_write(10, 0);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x00
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0a
;	genCall
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/sound.c:426: }
;	genEndFunction
	jp	_psg_write
; common peephole 152 removed unused ret.
;	Total sound_stop function size at codegen: 1 bytes.
;src/sound.c:428: void sound_set_bgm(uint8_t track_id)
;	genLabel
;	genFunction
;	---------------------------------
; Function sound_set_bgm
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_sound_set_bgm::
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:430: if (track_id >= BGM_TITLE_COUNT) track_id = 0;
;	genCmpLt
	cp	a, #0x08
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00102$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
;	genLabel
00102$:
;src/sound.c:431: s_cur_track = track_id;
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	(#_s_cur_track), a
; common peephole 19 loaded (#_s_cur_track) from a directly instead of using hl.
;src/sound.c:432: s_step_idx = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 19 loaded (#_s_step_idx) from a directly instead of using hl.
;src/sound.c:433: s_sub_tick = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_step_idx), a
; common peephole 94a' reused constant #0 in a.
	ld	(#_s_sub_tick), a
; common peephole 19 loaded (#_s_sub_tick) from a directly instead of using hl.
;src/sound.c:434: s_note_a = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 19 loaded (#_s_note_a) from a directly instead of using hl.
;src/sound.c:435: s_note_b = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_note_a), a
; common peephole 94a' reused constant #0 in a.
	ld	(#_s_note_b), a
; common peephole 19 loaded (#_s_note_b) from a directly instead of using hl.
;src/sound.c:436: s_note_c = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 19 loaded (#_s_note_c) from a directly instead of using hl.
;src/sound.c:437: s_drm_type = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_note_c), a
; common peephole 94a' reused constant #0 in a.
	ld	(#_s_drm_type), a
; common peephole 19 loaded (#_s_drm_type) from a directly instead of using hl.
;src/sound.c:438: s_drm_env = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 19 loaded (#_s_drm_env) from a directly instead of using hl.
;src/sound.c:439: s_se_id = SE_NONE;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_drm_env), a
; common peephole 94a' reused constant #0 in a.
	ld	(#_s_se_id), a
; common peephole 19 loaded (#_s_se_id) from a directly instead of using hl.
;src/sound.c:440: s_playing = 1;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_playing
	ld	(hl), #0x01
;	genLabel
; common peephole 159 removed unused label 00103$.
;src/sound.c:441: }
;	genEndFunction
	ret
;	Total sound_set_bgm function size at codegen: 1 bytes.
;src/sound.c:443: uint8_t sound_get_bgm(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function sound_get_bgm
; ---------------------------------
;	Register assignment is optimal.
; Stack space usage: 0 bytes.
_sound_get_bgm::
;src/sound.c:445: return s_cur_track;
;	genRet
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_cur_track)
;	genLabel
; common peephole 159 removed unused label 00101$.
;src/sound.c:446: }
;	genEndFunction
	ret
;	Total sound_get_bgm function size at codegen: 1 bytes.
;src/sound.c:448: static void step_note(uint8_t val, uint8_t *note, uint8_t *env)
;	genLabel
;	genFunction
;	---------------------------------
; Function step_note
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 0 bytes.
_step_note:
;	genReceive
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genReceive
;	genMove_o size 2 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:450: if (val != HOLD) {
;	genCmpEq
	cp	a, #0xff
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00103$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00113$.
;	skipping generated iCode
;src/sound.c:451: *note = val;
;	genPointerSet
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	(de), a
;src/sound.c:452: *env = 0;
;	genAssign
;	genMove_o size 2 result type 2 source type 12 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	de
	pop	hl
	push	hl
	push	de
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerSet
	ld	(hl), #0x00
;	genLabel
00103$:
;src/sound.c:454: }
;	genEndFunction
	pop	hl
;	adjustStack by 2
	pop	af
	jp	(hl)
;	Total step_note function size at codegen: 3 bytes.
;src/sound.c:456: void sound_update(void)
;	genLabel
;	genFunction
;	---------------------------------
; Function sound_update
; ---------------------------------
;	Register assignment might be sub-optimal.
; Stack space usage: 21 bytes.
_sound_update::
	call	___sdcc_enter_ix
;	adjustStack by -21
	ld	hl, #-21
	add	hl, sp
	ld	sp, hl
;src/sound.c:458: if (!s_playing) return;
;	genIfx
	ld	a, (_s_playing+0)
	or	a, a
;	genRet
;	genLabel
	jp	z, 00218$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00102$.
;src/sound.c:460: const BgmTrack *tr = &g_tracks[s_cur_track];
;	skipping iCode since result will be rematerialized
;	genMult
;fetchPairLong
; common peephole 53 used direct memory load instead of indirect.
	ld	a, (#_s_cur_track + 0)
	ld	c, a
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, hl
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), l
	ld	-3 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
	ld	a, #<(_g_tracks)
	add	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, #>(_g_tracks)
	adc	a, -3 (ix)
	ld	-1 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-21 (ix), a
	ld	a, -1 (ix)
	ld	-20 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:462: if (s_sub_tick == 0) {
;	genIfx
	ld	a, (_s_sub_tick+0)
	or	a, a
	jp	nz, 00106$
;src/sound.c:464: step_note(tr->ch_a[s_step_idx], &s_note_a, &s_env_a);
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -21 (ix)
	ld	-2 (ix), a
	ld	a, -20 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	de, #0x0004
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genPlus
	ld	a, -4 (ix)
;	Shift into pair
	ld	hl, #_s_step_idx
	add	a, (hl)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	-1 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_env_a
	push	hl
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #_s_note_a
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_step_note
;src/sound.c:465: step_note(tr->ch_b[s_step_idx], &s_note_b, &s_env_b);
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -21 (ix)
	ld	-2 (ix), a
	ld	a, -20 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	de, #0x0006
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genPlus
	ld	a, -4 (ix)
;	Shift into pair
	ld	hl, #_s_step_idx
	add	a, (hl)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	-1 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_env_b
	push	hl
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #_s_note_b
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_step_note
;src/sound.c:466: step_note(tr->ch_c[s_step_idx], &s_note_c, &s_env_c);
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	skipping iCode since result will be rematerialized
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -21 (ix)
	ld	-2 (ix), a
	ld	a, -20 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	de, #0x0008
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genPlus
	ld	a, -4 (ix)
;	Shift into pair
	ld	hl, #_s_step_idx
	add	a, (hl)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	-1 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIpush
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_env_c
	push	hl
;	genSend
;	genMove_o size 2 result type 2 source type 7 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	de, #_s_note_c
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
;	genCall
	call	_step_note
;src/sound.c:467: uint8_t nd = tr->drums[s_step_idx];
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -21 (ix)
	ld	-2 (ix), a
	ld	a, -20 (ix)
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	de, #0x000a
	add	hl, de
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-4 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
;	genPlus
	ld	a, -4 (ix)
;	Shift into pair
	ld	hl, #_s_step_idx
	add	a, (hl)
	ld	-2 (ix), a
	ld	a, -3 (ix)
	adc	a, #0x00
	ld	-1 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genAssign
;	genMove_o size 1 result type 2 source type 2 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	c, a
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:468: if (nd != DRM_NONE) {
;	genIfx
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00106$
;src/sound.c:469: s_drm_type = nd;
;	genAssign
;	genMove_o size 1 result type 11 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	hl, #_s_drm_type
	ld	(hl), c
;src/sound.c:470: s_drm_env = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_drm_env), a
; common peephole 19 loaded (#_s_drm_env) from a directly instead of using hl.
;	genLabel
00106$:
;src/sound.c:475: uint8_t vol_a = 0;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-19 (ix), #0x00
;src/sound.c:476: if (s_note_a > 0 && s_note_a <= 60) {
;	genIfx
	ld	a, (_s_note_a+0)
	or	a, a
	jp	z, 00119$
;	genCmpGt
	ld	a, #0x3c
; common peephole 54 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_note_a
	sub	a, (hl)
	jp	c, 00119$
;	skipping generated iCode
;src/sound.c:477: uint16_t per_a = g_psg_periods[s_note_a];
;	skipping iCode since result will be rematerialized
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_note_a+0)
	ld	-2 (ix), a
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sla	-4 (ix)
	rl	-3 (ix)
;	genPlus
	ld	a, #<(_g_psg_periods)
	add	a, -4 (ix)
	ld	-2 (ix), a
	ld	a, #>(_g_psg_periods)
	adc	a, -3 (ix)
	ld	-1 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -2 (ix)
	ld	h, -1 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-6 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-5 (ix), a
;src/sound.c:478: if (tr->lead_inst == 0) {
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	bc
	push	bc
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	bc
	inc	bc
;	_moveFrom_tpair_()
	ld	a, (bc)
	ld	-7 (ix), a
;src/sound.c:481: if (s_env_a >= 4 && (s_env_a & 2)) per_a += 2;
;	genAssign
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_env_a+0)
	ld	-4 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -6 (ix)
	ld	-3 (ix), a
	ld	a, -5 (ix)
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:478: if (tr->lead_inst == 0) {
;	genIfx
	ld	a, -7 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00116$
;src/sound.c:480: vol_a = (s_env_a == 0) ? 11 : ((s_env_a < 10) ? 13 : 11);
;	genIfx
	ld	a, (_s_env_a+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00220$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x0b
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00221$
;	genLabel
00220$:
;	genCmpLt
	ld	a, (_s_env_a+0)
	sub	a, #0x0a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00222$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0d
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00223$
;	genLabel
00222$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0b
;	genLabel
00223$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00221$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-19 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:481: if (s_env_a >= 4 && (s_env_a & 2)) per_a += 2;
;	genCmpLt
	ld	a, (_s_env_a+0)
	sub	a, #0x04
	jp	c, 00117$
;	skipping generated iCode
;	genAnd
	bit	1, -4 (ix)
	jp	z, 00117$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00831$.
;	skipping generated iCode
;	genPlus
;	genMove_o size 2 result type 2 source type 6 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	l, -3 (ix)
	ld	h, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	inc	hl
	inc	hl
;	genMove_o size 2 result type 6 source type 2 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
	ld	-9 (ix), l
	ld	-8 (ix), h
;	genMove_o size 0 result type 6 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 0
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -9 (ix)
	ld	-6 (ix), a
	ld	a, -8 (ix)
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00117$
;	genLabel
00116$:
;src/sound.c:484: vol_a = (s_env_a < 6) ? 13 : 10;
;	genCmpLt
	ld	a, (_s_env_a+0)
	sub	a, #0x06
	ld	a, #0x00
	rla
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/sound.c:482: } else if (tr->lead_inst == 2) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -7 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00832$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00113$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00833$.
;	skipping generated iCode
;src/sound.c:484: vol_a = (s_env_a < 6) ? 13 : 10;
;	genIfx
	ld	a, -1 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00224$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x0d
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00225$
;	genLabel
00224$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x0a
;	genLabel
00225$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-19 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:485: if (s_env_a & 1) per_a -= 1;
;	genAnd
	bit	0, -4 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00117$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00834$.
;	skipping generated iCode
;	genMinus
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
	ld	c, -3 (ix)
	ld	b, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
	dec	bc
;	genMove_o size 2 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
	ld	-9 (ix), c
	ld	-8 (ix), b
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 0 f_dead 1
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -9 (ix)
	ld	-6 (ix), a
	ld	a, -8 (ix)
	ld	-5 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00117$
;	genLabel
00113$:
;src/sound.c:488: vol_a = (s_env_a == 0) ? 14 : ((s_env_a < 6) ? 12 : 9);
;	genIfx
	ld	a, (_s_env_a+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00226$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x0e
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00227$
;	genLabel
00226$:
;	genIfx
	ld	a, -1 (ix)
	or	a, a
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	a, #0x0c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00229$
; common peephole 159 removed unused label 00228$.
	ld	a, #0x09
; common peephole 168z used double assignment in case of z condition.
00229$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00227$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-19 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00117$:
;src/sound.c:490: psg_write_per(0, per_a);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -6 (ix)
	ld	d, -5 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	xor	a, a
;	genCall
	call	_psg_write_per
;	genLabel
00119$:
;src/sound.c:494: uint8_t vol_b = 0;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-18 (ix), #0x00
;src/sound.c:495: if (s_note_b > 0 && s_note_b <= 60) {
;	genIfx
	ld	a, (_s_note_b+0)
	or	a, a
	jp	z, 00128$
;	genCmpGt
	ld	a, #0x3c
; common peephole 54 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_note_b
	sub	a, (hl)
	jp	c, 00128$
;	skipping generated iCode
;src/sound.c:496: uint16_t per_b = g_psg_periods[s_note_b];
;	skipping iCode since result will be rematerialized
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_note_b+0)
	ld	-2 (ix), a
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sla	-2 (ix)
	rl	-1 (ix)
;	genPlus
	ld	a, #<(_g_psg_periods)
	add	a, -2 (ix)
	ld	-6 (ix), a
	ld	a, #>(_g_psg_periods)
	adc	a, -1 (ix)
	ld	-5 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
;src/sound.c:497: if (tr->harm_inst == 0) {
;	genAssign
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -21 (ix)
	ld	-5 (ix), a
	ld	a, -20 (ix)
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	ld	l, -5 (ix)
	ld	h, -4 (ix)
	inc	hl
	inc	hl
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
;	genIfx
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00125$
;src/sound.c:498: vol_b = (s_env_b < 4) ? 10 : 7;
;	genCmpLt
	ld	a, (_s_env_b+0)
	sub	a, #0x04
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00230$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x0a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00231$
;	genLabel
00230$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x07
;	genLabel
00231$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-18 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00126$
;	genLabel
00125$:
;src/sound.c:499: } else if (tr->harm_inst == 2) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	sub	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00836$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00122$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00837$.
;	skipping generated iCode
;src/sound.c:500: vol_b = (s_env_b < 3) ? 9 : 6;
;	genCmpLt
	ld	a, (_s_env_b+0)
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00232$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x09
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00233$
;	genLabel
00232$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genLabel
00233$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-18 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00126$
;	genLabel
00122$:
;src/sound.c:502: vol_b = (s_env_b < 8) ? 10 : 8;
;	genCmpLt
	ld	a, (_s_env_b+0)
	sub	a, #0x08
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00234$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x0a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00235$
;	genLabel
00234$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x08
;	genLabel
00235$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-18 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00126$:
;src/sound.c:504: psg_write_per(2, per_b);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -3 (ix)
	ld	d, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x02
;	genCall
	call	_psg_write_per
;	genLabel
00128$:
;src/sound.c:508: uint8_t vol_c = 0;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-17 (ix), #0x00
;src/sound.c:509: if (s_drm_type == DRM_KICK && s_drm_env < 2) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_drm_type)
	dec	a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00838$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00134$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00839$.
;	skipping generated iCode
;	genCmpLt
;	skipping generated iCode
;src/sound.c:511: uint16_t kick_per = (s_drm_env == 0) ? 1300 : 1900;
;	genIfx
	ld	a, (_s_drm_env+0)
	cp	a, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00134$
; common peephole 107 removed load from (_s_drm_env+0) into a by replacing sub with cp
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00236$
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x14
	ld	-1 (ix), #0x05
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00237$
;	genLabel
00236$:
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x6c
	ld	-1 (ix), #0x07
;	genLabel
00237$:
;	genCast
;	(locations are the same)
;src/sound.c:512: psg_write_per(4, kick_per);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -2 (ix)
	ld	d, -1 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x04
;	genCall
	call	_psg_write_per
;src/sound.c:513: vol_c = 14;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-17 (ix), #0x0e
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00135$
;	genLabel
00134$:
;src/sound.c:514: } else if (s_note_c > 0 && s_note_c <= 60) {
;	genIfx
	ld	a, (_s_note_c+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00135$
;	genCmpGt
	ld	a, #0x3c
; common peephole 54 used hl instead of iy.
; common peephole 130a removed unnecessary +0 from constant
	ld	hl, #_s_note_c
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00135$
;	skipping generated iCode
;src/sound.c:515: uint16_t per_c = g_psg_periods[s_note_c];
;	skipping iCode since result will be rematerialized
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_note_c+0)
	ld	-2 (ix), a
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sla	-2 (ix)
	rl	-1 (ix)
;	genPlus
	ld	a, #<(_g_psg_periods)
	add	a, -2 (ix)
	ld	-6 (ix), a
	ld	a, #>(_g_psg_periods)
	adc	a, -1 (ix)
	ld	-5 (ix), a
;	genPointerGet
;fetchPairLong
	ld	l, -6 (ix)
	ld	h, -5 (ix)
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-3 (ix), a
	inc	hl
;	_moveFrom_tpair_()
	ld	a, (hl)
	ld	-2 (ix), a
;src/sound.c:516: vol_c = (s_env_c < 3) ? 12 : ((s_env_c < 7) ? 10 : 8);
;	genCmpLt
	ld	a, (_s_env_c+0)
	sub	a, #0x03
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00238$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x0c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00239$
;	genLabel
00238$:
;	genCmpLt
	ld	a, (_s_env_c+0)
	sub	a, #0x07
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00240$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0a
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00241$
;	genLabel
00240$:
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x08
;	genLabel
00241$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00239$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-17 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:517: psg_write_per(4, per_c);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -3 (ix)
	ld	d, -2 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x04
;	genCall
	call	_psg_write_per
;	genLabel
00135$:
;src/sound.c:521: uint8_t mixer = 0xB8; /* Default: Tone A/B/C enabled (bits 0..2=0), Noise disabled (bits 3..5=1), bit7=1, bit6=0 */
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), #0xb8
;src/sound.c:522: if (s_drm_type != DRM_NONE && s_se_id != SE_DAMAGE) {
;	genIfx
	ld	a, (_s_drm_type+0)
	or	a, a
	jp	z, 00166$
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	sub	a, #0x05
	jp	z, 00166$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00841$.
;	skipping generated iCode
;src/sound.c:523: if (s_drm_type == DRM_KICK && s_drm_env < 2 && s_se_id == SE_NONE) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_drm_type)
	dec	a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00842$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00161$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00843$.
;	skipping generated iCode
;	genCmpLt
	ld	a, (_s_drm_env+0)
	sub	a, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00161$
;	skipping generated iCode
;	genIfx
	ld	a, (_s_se_id+0)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00161$
;src/sound.c:524: psg_write(6, 28);       /* Deep boiler thud noise */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x1c
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:525: mixer &= ~(1 << 5);     /* Enable Noise on Channel C */
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), #0x98
;	genGoto
	jp	00166$
;	genLabel
00161$:
;src/sound.c:526: } else if (s_drm_type == DRM_SNARE && s_drm_env < 4) {
;	genCmpLt
	ld	a, (_s_drm_env+0)
	sub	a, #0x04
	ld	a, #0x00
	rla
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/sound.c:529: if (vol_b < 11 - s_drm_env * 2) vol_b = 11 - s_drm_env * 2;
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -18 (ix)
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-5 (ix), #0x00
;src/sound.c:526: } else if (s_drm_type == DRM_SNARE && s_drm_env < 4) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_drm_type)
	sub	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00844$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00157$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00845$.
;	skipping generated iCode
;	genIfx
	ld	a, -1 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00157$
;src/sound.c:527: psg_write(6, 14);       /* Crisp piston snare */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x0e
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:528: mixer &= ~(1 << 4);     /* Enable Noise on Channel B */
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), #0xa8
;src/sound.c:529: if (vol_b < 11 - s_drm_env * 2) vol_b = 11 - s_drm_env * 2;
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_drm_env+0)
	ld	-2 (ix), a
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x00
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	-3 (ix), #0x00
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	sla	-4 (ix)
	rl	-3 (ix)
;	genMinus
	ld	a, #0x0b
	sub	a, -4 (ix)
	ld	-2 (ix), a
	sbc	a, a
	sub	a, -3 (ix)
	ld	-1 (ix), a
;	genCmpLt
	ld	a, -6 (ix)
	sub	a, -2 (ix)
	ld	a, #0x00
	sbc	a, -1 (ix)
	jp	po, 00847$
	xor	a, #0x80
00847$:
	jp	p, 00166$
;	skipping generated iCode
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_drm_env)
;	genLeftShift
	add	a, a
	ld	c, a
;	genMinus
	ld	a, #0x0b
	sub	a, c
	ld	-18 (ix), a
;	genGoto
	jp	00166$
;	genLabel
00157$:
;src/sound.c:530: } else if (s_drm_type == DRM_HAT && s_drm_env < 1) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_drm_type)
	sub	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00848$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00153$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00849$.
;	skipping generated iCode
;	genCmpLt
	ld	a, (_s_drm_env+0)
	sub	a, #0x01
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00153$
;	skipping generated iCode
;src/sound.c:531: psg_write(6, 4);        /* Metallic clockwork tick */
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x04
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:532: mixer &= ~(1 << 4);
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), #0xa8
;src/sound.c:533: if (vol_b < 8) vol_b = 8;
;	genCmpLt
	ld	a, -18 (ix)
	sub	a, #0x08
	jp	nc, 00166$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-18 (ix), #0x08
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00166$
;	genLabel
00153$:
;src/sound.c:534: } else if (s_drm_type == DRM_STEAM && s_drm_env < 6) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_drm_type)
	sub	a, #0x04
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00850$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00149$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00851$.
;	skipping generated iCode
;	genCmpLt
	ld	a, (_s_drm_env+0)
	sub	a, #0x06
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00149$
;	skipping generated iCode
;src/sound.c:535: psg_write(6, 8 + s_drm_env * 2); /* Escaping steam valve hiss */
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_drm_env)
;	genLeftShift
	add	a, a
;	genPlus
	add	a, #0x08
	ld	l, a
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:536: mixer &= ~(1 << 4);
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), #0xa8
;src/sound.c:537: uint8_t sv = 10 - s_drm_env;
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_drm_env)
	ld	c, a
;	genMinus
	ld	a, #0x0a
	sub	a, c
	ld	c, a
;src/sound.c:538: if (vol_b < sv) vol_b = sv;
;	genCmpLt
	ld	a, -18 (ix)
	sub	a, c
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00166$
;	skipping generated iCode
;	genAssign
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-18 (ix), c
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00166$
;	genLabel
00149$:
;src/sound.c:539: } else if (s_drm_type == DRM_CLANG && s_drm_env < 4) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_drm_type)
	sub	a, #0x05
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00852$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00166$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00853$.
;	skipping generated iCode
;	genIfx
	ld	a, -1 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00166$
;src/sound.c:540: psg_write(6, (s_drm_env == 0) ? 2 : 18); /* Metallic rivet/anvil clang */
;	genIfx
	ld	a, (_s_drm_env+0)
	or	a, a
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	l, #0x02
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00243$
; common peephole 159 removed unused label 00242$.
	ld	l, #0x12
; common peephole 172nz used double assignment in case of nz condition.
00243$:
;	genCast
;	(locations are the same)
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:541: mixer &= ~(1 << 4);
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), #0xa8
;src/sound.c:542: if (vol_b < 12 - s_drm_env * 2) vol_b = 12 - s_drm_env * 2;
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_drm_env)
;	genMove_o size 1 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	h, #0x00
;	genLeftShift
;	genMove_o size 2 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	add	hl, hl
;	genMinus
	ld	a, #0x0c
	sub	a, l
	ld	c, a
	sbc	a, a
	sub	a, h
	ld	b, a
;	genCmpLt
	ld	a, -6 (ix)
	sub	a, c
	ld	a, #0x00
	sbc	a, b
	jp	po, 00854$
	xor	a, #0x80
00854$:
	jp	p, 00166$
;	skipping generated iCode
;	genCast
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_drm_env)
;	genLeftShift
	add	a, a
	ld	c, a
;	genMinus
	ld	a, #0x0c
	sub	a, c
	ld	-18 (ix), a
;	genLabel
00166$:
;src/sound.c:547: if (s_se_id != SE_NONE) {
;	genIfx
	ld	a, (_s_se_id+0)
	or	a, a
	jp	z, 00210$
;src/sound.c:548: uint16_t se_per = 0;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	-15 (ix), a
	ld	-14 (ix), a
;src/sound.c:549: uint8_t se_dur = 8;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-13 (ix), #0x08
;src/sound.c:552: se_per = 320 - ((uint16_t)s_se_tick << 5);
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_se_tick+0)
	ld	-12 (ix), a
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-11 (ix), #0x00
;src/sound.c:553: vol_c = 15 - (s_se_tick >> 1);
;	genRightShift
	ld	a, (_s_se_tick+0)
	srl	a
	ld	-1 (ix), a
;src/sound.c:552: se_per = 320 - ((uint16_t)s_se_tick << 5);
;	genLeftShift
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -12 (ix)
	ld	-10 (ix), a
	ld	-9 (ix), #0x00
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	b, #0x05
00855$:
	sla	-10 (ix)
	rl	-9 (ix)
	djnz	00855$
;src/sound.c:553: vol_c = 15 - (s_se_tick >> 1);
;	genCast
;	(locations are the same)
;	genMinus
	ld	a, #0x0f
	sub	a, -1 (ix)
	ld	-8 (ix), a
;src/sound.c:550: if (s_se_id == SE_JUMP) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	dec	a
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00856$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00204$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00857$.
;	skipping generated iCode
;src/sound.c:552: se_per = 320 - ((uint16_t)s_se_tick << 5);
;	genMinus
	ld	a, #0x40
	sub	a, -10 (ix)
	ld	-15 (ix), a
	ld	a, #0x01
	sbc	a, -9 (ix)
	ld	-14 (ix), a
;src/sound.c:553: vol_c = 15 - (s_se_tick >> 1);
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -8 (ix)
	ld	-17 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
	jp	00205$
;	genLabel
00204$:
;src/sound.c:557: se_per = (s_se_tick < 3) ? 140 : ((s_se_tick < 6) ? 95 : 190);
;	genCmpLt
	ld	a, (_s_se_tick+0)
	sub	a, #0x03
	ld	a, #0x00
	rla
	ld	-7 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;	genCmpLt
	ld	a, (_s_se_tick+0)
	sub	a, #0x06
	ld	a, #0x00
	rla
	ld	-6 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/sound.c:558: vol_c = 15 - s_se_tick;
;	genCast
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_se_tick+0)
	ld	-5 (ix), a
;src/sound.c:561: mixer &= ~(1 << 5);
;	genAnd
	ld	a, -16 (ix)
	and	a, #0xdf
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-4 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:558: vol_c = 15 - s_se_tick;
;	genMinus
	ld	a, #0x0f
	sub	a, -5 (ix)
	ld	-3 (ix), a
;src/sound.c:554: } else if (s_se_id == SE_SWITCH) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	sub	a, #0x02
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00858$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00201$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00859$.
;	skipping generated iCode
;src/sound.c:556: se_dur = 10;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-13 (ix), #0x0a
;src/sound.c:557: se_per = (s_se_tick < 3) ? 140 : ((s_se_tick < 6) ? 95 : 190);
;	genIfx
	ld	a, -7 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00244$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x8c
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00245$
;	genLabel
00244$:
;	genIfx
	ld	a, -6 (ix)
	or	a, a
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
;	genLabel
;	genAssign
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
	ld	e, #0x5f
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00247$
; common peephole 159 removed unused label 00246$.
	ld	e, #0xbe
; common peephole 171z used double assignment in case of z condition.
00247$:
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), e
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00245$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-15 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-14 (ix), #0x00
;src/sound.c:558: vol_c = 15 - s_se_tick;
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-17 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:559: if (s_se_tick >= 2) {
;	genCmpLt
	ld	a, (_s_se_tick+0)
	sub	a, #0x02
	jp	c, 00205$
;	skipping generated iCode
;src/sound.c:560: psg_write(6, 6 + s_se_tick);
;	genPlus
	ld	a, -5 (ix)
	add	a, #0x06
;	genSend
;	genMove_o size 1 result type 2 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:561: mixer &= ~(1 << 5);
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-16 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
	jp	00205$
;	genLabel
00201$:
;src/sound.c:566: se_per = (s_se_tick & 1) ? 930 : 750;
;	genAssign
;	genMove_o size 1 result type 6 source type 10 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, (_s_se_tick+0)
;	genAnd
; common peephole 33 loaded a from a instead of going through -2 (ix).
	ld	-2 (ix), a
; common peephole 0a removed redundant load from a into a.
	and	a, #0x01
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:563: } else if (s_se_id == SE_PUSH_BLOCK) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	sub	a, #0x03
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00860$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00198$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00861$.
;	skipping generated iCode
;src/sound.c:565: se_dur = 7;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-13 (ix), #0x07
;src/sound.c:566: se_per = (s_se_tick & 1) ? 930 : 750;
;	genIfx
	ld	a, -1 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00248$
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0xa2
	ld	-1 (ix), #0x03
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00249$
;	genLabel
00248$:
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0xee
	ld	-1 (ix), #0x02
;	genLabel
00249$:
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-15 (ix), a
	ld	a, -1 (ix)
	ld	-14 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:567: vol_c = 14 - s_se_tick;
;	genMinus
	ld	a, #0x0e
	sub	a, -5 (ix)
	ld	-17 (ix), a
;src/sound.c:568: psg_write(6, 26);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x1a
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:569: mixer &= ~(1 << 5);
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-16 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
	jp	00205$
;	genLabel
00198$:
;src/sound.c:570: } else if (s_se_id == SE_ENGINE_START) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	sub	a, #0x04
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00862$.
	jp	nz, 00195$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00863$.
;	skipping generated iCode
;src/sound.c:572: se_dur = 24;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-13 (ix), #0x18
;src/sound.c:575: else if (s_se_tick < 15) se_per = 142;
;	genCmpLt
	ld	a, (_s_se_tick+0)
	sub	a, #0x0f
	ld	a, #0x00
	rla
	ld	-2 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 0 de_dead 0 iy_dead 1 f_dead 1
;src/sound.c:573: if (s_se_tick < 5)       se_per = 214;
;	genCmpLt
	ld	a, (_s_se_tick+0)
	sub	a, #0x05
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00177$
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-15 (ix), #0xd6
	ld	-14 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00178$
;	genLabel
00177$:
;src/sound.c:574: else if (s_se_tick < 10) se_per = 170;
;	genCmpLt
	ld	a, (_s_se_tick+0)
	sub	a, #0x0a
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00174$
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-15 (ix), #0xaa
	ld	-14 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00178$
;	genLabel
00174$:
;src/sound.c:575: else if (s_se_tick < 15) se_per = 142;
;	genIfx
	ld	a, -2 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00171$
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-15 (ix), #0x8e
	ld	-14 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00178$
;	genLabel
00171$:
;src/sound.c:576: else                     se_per = 107;
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-15 (ix), #0x6b
	ld	-14 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genLabel
00178$:
;src/sound.c:577: if (s_se_tick >= 15 && (s_se_tick & 1)) se_per -= 2;
;	genAssign
;	(locations are the same)
;	genIfx
	bit	0, -2 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00180$
;	genIfx
	ld	a, -1 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00180$
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -15 (ix)
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMinus
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
	dec	a
	dec	a
;	genCast
;	genMove_o size 1 result type 6 source type 2 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-15 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-14 (ix), #0x00
;	genLabel
00180$:
;src/sound.c:578: vol_c = (s_se_tick < 18) ? 15 : (15 - (s_se_tick - 18) * 2);
;	genCmpLt
	ld	a, (_s_se_tick+0)
	sub	a, #0x12
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00250$
;	skipping generated iCode
;	genAssign
;	genMove_o size 2 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), #0x0f
	ld	-1 (ix), #0
; peephole 178 direct load zero constant to memory addressed by index register
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00251$
;	genLabel
00250$:
;	genMinus
	ld	a, -5 (ix)
	add	a, #0xee
	ld	-1 (ix), a
;	genLeftShift
	sla	-1 (ix)
;	genMinus
	ld	a, #0x0f
	sub	a, -1 (ix)
;	genCast
;	genMove_o size 0 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded a from a instead of going through -1 (ix).
	ld	-1 (ix), a
; common peephole 0a removed redundant load from a into a.
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-2 (ix), a
	rlca
	sbc	a, a
	ld	-1 (ix), a
;	genLabel
00251$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-17 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:579: if (s_se_tick < 6) {
;	genIfx
	ld	a, -6 (ix)
	or	a, a
	jp	z, 00205$
;src/sound.c:580: psg_write(6, 10 + s_se_tick);
;	genPlus
	ld	a, -5 (ix)
	add	a, #0x0a
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
; common peephole 33 loaded l from a instead of going through -1 (ix).
	ld	-1 (ix), a
	ld	l, a
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:581: mixer &= ~(1 << 5);
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -4 (ix)
	ld	-16 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
	jp	00205$
;	genLabel
00195$:
;src/sound.c:583: } else if (s_se_id == SE_DAMAGE) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	sub	a, #0x05
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00864$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00192$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00865$.
;	skipping generated iCode
;src/sound.c:585: se_dur = 16;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-13 (ix), #0x10
;src/sound.c:586: se_per = 220 + ((uint16_t)s_se_tick << 5);
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -10 (ix)
	ld	-4 (ix), a
	ld	a, -9 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPlus
;	genMove_o size 2 result type 2 source type 1 a_dead 0 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	de, #0x00dc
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
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-15 (ix), a
	ld	a, -1 (ix)
	ld	-14 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:587: vol_a = 0;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-19 (ix), #0x00
;src/sound.c:588: vol_b = 0;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-18 (ix), #0x00
;src/sound.c:589: vol_c = 15 - (s_se_tick >> 1);
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -8 (ix)
	ld	-17 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;src/sound.c:590: psg_write(6, 20);
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, #0x14
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x06
;	genCall
	call	_psg_write
;src/sound.c:591: mixer = 0x9B; /* Tone C ON + Noise C ON, Tone/Noise A & B OFF */
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-16 (ix), #0x9b
;	genGoto
	jp	00205$
;	genLabel
00192$:
;src/sound.c:592: } else if (s_se_id == SE_ITEM_COIN) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	sub	a, #0x06
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00866$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00189$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00867$.
;	skipping generated iCode
;src/sound.c:594: se_dur = 10;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-13 (ix), #0x0a
;src/sound.c:595: se_per = (s_se_tick < 3) ? 113 : 80;
;	genIfx
	ld	a, -7 (ix)
	or	a, a
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00252$
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x71
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00253$
;	genLabel
00252$:
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-1 (ix), #0x50
;	genLabel
00253$:
;	genCast
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -1 (ix)
	ld	-15 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-14 (ix), #0x00
;src/sound.c:596: vol_c = 15 - s_se_tick;
;	genAssign
;	genMove_o size 1 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -3 (ix)
	ld	-17 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00205$
;	genLabel
00189$:
;src/sound.c:597: } else if (s_se_id == SE_POTION) {
;	genCmpEq
;	genMove_o size 1 result type 2 source type 10 a_dead 1 hl_dead 1 de_dead 0 iy_dead 0 f_dead 1
	ld	a, (_s_se_id)
	sub	a, #0x07
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00868$.
; common peephole 163 changed absolute to relative conditional jump.
	jr	nz, 00205$
; common peephole 82 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00869$.
;	skipping generated iCode
;src/sound.c:599: se_dur = 16;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-13 (ix), #0x10
;src/sound.c:600: se_per = 250 - ((uint16_t)s_se_tick << 3);
;	genLeftShift
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -12 (ix)
	ld	h, #0x00
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	add	hl, hl
	add	hl, hl
	add	hl, hl
;	genMinus
	ld	a, #0xfa
	sub	a, l
	ld	-15 (ix), a
	sbc	a, a
	sub	a, h
	ld	-14 (ix), a
;src/sound.c:601: if (s_se_tick & 2) se_per -= 30;
;	genAnd
	bit	1, -2 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	z, 00185$
; common peephole 81 removed jp by using inverse jump logic
; common peephole 159 removed unused label 00870$.
;	skipping generated iCode
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -15 (ix)
	ld	-4 (ix), a
	ld	a, -14 (ix)
	ld	-3 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genMinus
	ld	a, -4 (ix)
	add	a, #0xe2
	ld	-2 (ix), a
	ld	a, -3 (ix)
	adc	a, #0xff
	ld	-1 (ix), a
;	genCast
;	genMove_o size 2 result type 6 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	a, -2 (ix)
	ld	-15 (ix), a
	ld	a, -1 (ix)
	ld	-14 (ix), a
;	genMove_o size 0 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genLabel
00185$:
;src/sound.c:602: vol_c = 14;
;	genAssign
;	genMove_o size 1 result type 6 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	-17 (ix), #0x0e
;	genLabel
00205$:
;src/sound.c:605: if (s_se_tick < se_dur) {
;	genCmpLt
	ld	a, (_s_se_tick+0)
	sub	a, -13 (ix)
; common peephole 163 changed absolute to relative conditional jump.
	jr	nc, 00207$
;	skipping generated iCode
;src/sound.c:606: psg_write_per(4, se_per);
;	genSend
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	e, -15 (ix)
	ld	d, -14 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 0 iy_dead 1 f_dead 1
	ld	a, #0x04
;	genCall
	call	_psg_write_per
;src/sound.c:607: s_se_tick++;
;	genPlus
	ld	hl, #_s_se_tick
	inc	(hl)
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00210$
;	genLabel
00207$:
;src/sound.c:609: s_se_id = SE_NONE;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_se_id), a
; common peephole 19 loaded (#_s_se_id) from a directly instead of using hl.
;	genLabel
00210$:
;src/sound.c:613: psg_write(7, mixer);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -16 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x07
;	genCall
	call	_psg_write
;src/sound.c:614: psg_write(8, vol_a);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -19 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x08
;	genCall
	call	_psg_write
;src/sound.c:615: psg_write(9, vol_b);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -18 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x09
;	genCall
	call	_psg_write
;src/sound.c:616: psg_write(10, vol_c);
;	genSend
;	genMove_o size 1 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	ld	l, -17 (ix)
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genSend
;	genMove_o size 1 result type 2 source type 1 a_dead 1 hl_dead 0 de_dead 1 iy_dead 1 f_dead 1
	ld	a, #0x0a
;	genCall
	call	_psg_write
;src/sound.c:618: s_env_a++;
;	genPlus
	ld	hl, #_s_env_a
	inc	(hl)
;src/sound.c:619: s_env_b++;
;	genPlus
	ld	hl, #_s_env_b
	inc	(hl)
;src/sound.c:620: s_env_c++;
;	genPlus
	ld	hl, #_s_env_c
	inc	(hl)
;src/sound.c:621: s_drm_env++;
;	genPlus
	ld	hl, #_s_drm_env
	inc	(hl)
;src/sound.c:623: s_sub_tick++;
;	genPlus
	ld	hl, #_s_sub_tick
	inc	(hl)
;src/sound.c:624: if (s_sub_tick >= tr->step_frames) {
;	genPointerGet
;fetchPairLong
	pop	hl
	push	hl
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a, (_s_sub_tick+0)
; common peephole 115a used (hl) in sub instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00218$
;	skipping generated iCode
;src/sound.c:625: s_sub_tick = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_sub_tick), a
; common peephole 19 loaded (#_s_sub_tick) from a directly instead of using hl.
;src/sound.c:626: s_step_idx++;
;	genPlus
	ld	hl, #_s_step_idx
	inc	(hl)
;src/sound.c:627: if (s_step_idx >= tr->length) {
;	genAssign
;	genMove_o size 2 result type 2 source type 6 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	pop	hl
	push	hl
;	genMove_o size 0 result type 2 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
;	genPointerGet
;fetchPairLong
	inc	hl
;	_moveFrom_tpair_()
;	genCmpLt
	ld	a, (_s_step_idx+0)
; common peephole 115a used (hl) in sub instead of going through c.
	sub	a, (hl)
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00218$
;	skipping generated iCode
;src/sound.c:628: if (s_cur_track >= BGM_STAGE_CLEAR) {
;	genCmpLt
	ld	a, (_s_cur_track+0)
	sub	a, #0x05
; common peephole 163 changed absolute to relative conditional jump.
	jr	c, 00212$
;	skipping generated iCode
;src/sound.c:629: sound_stop();
;	genCall
	call	_sound_stop
;	genGoto
; common peephole 162 changed absolute to relative unconditional jump.
	jr	00218$
;	genLabel
00212$:
;src/sound.c:631: s_step_idx = 0;
;	genAssign
;	genMove_o size 1 result type 11 source type 1 a_dead 1 hl_dead 1 de_dead 1 iy_dead 1 f_dead 1
	xor	a, a
	ld	(#_s_step_idx), a
; common peephole 19 loaded (#_s_step_idx) from a directly instead of using hl.
;	genLabel
00218$:
;src/sound.c:635: }
;	genEndFunction
	ld	sp, ix
	pop	ix
	ret
;	Total sound_update function size at codegen: 14 bytes.
	.area _CODE
	.area _INITIALIZER
__xinit__s_cur_track:
	.db #0x00	; 0
__xinit__s_playing:
	.db #0x00	; 0
__xinit__s_step_idx:
	.db #0x00	; 0
__xinit__s_sub_tick:
	.db #0x00	; 0
__xinit__s_note_a:
	.db #0x00	; 0
__xinit__s_env_a:
	.db #0x00	; 0
__xinit__s_note_b:
	.db #0x00	; 0
__xinit__s_env_b:
	.db #0x00	; 0
__xinit__s_note_c:
	.db #0x00	; 0
__xinit__s_env_c:
	.db #0x00	; 0
__xinit__s_drm_type:
	.db #0x00	; 0
__xinit__s_drm_env:
	.db #0x00	; 0
__xinit__s_se_id:
	.db #0x00	; 0
__xinit__s_se_tick:
	.db #0x00	; 0
	.area _CABS (ABS)
