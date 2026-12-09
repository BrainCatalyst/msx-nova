;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module psg
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _psg_init
	.globl _psg_set_bgm
	.globl _psg_toggle_bgm
	.globl _psg_play_sfx
	.globl _psg_update
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
_PSG_REG	=	0x00a0
_PSG_DATA	=	0x00a1
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _INITIALIZED
_g_bgm_on:
	.ds 1
_g_bgm_id:
	.ds 1
_g_bgm_step:
	.ds 1
_g_bgm_tick:
	.ds 1
_g_sfx_id:
	.ds 1
_g_sfx_tick:
	.ds 1
_g_mel_note:
	.ds 1
_g_harm_note:
	.ds 1
_g_bas_note:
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
;src/psg.c:9: static void psg_write(uint8_t reg, uint8_t val) {
;	---------------------------------
; Function psg_write
; ---------------------------------
_psg_write:
;src/psg.c:10: __asm__("di");
	di
;src/psg.c:11: PSG_REG = reg;
	out	(_PSG_REG), a
;src/psg.c:12: PSG_DATA = val;
	ld	a, l
	out	(_PSG_DATA), a
;src/psg.c:13: __asm__("ei");
	ei
;src/psg.c:14: }
	ret
;src/psg.c:463: void psg_init(void) {
;	---------------------------------
; Function psg_init
; ---------------------------------
_psg_init::
;src/psg.c:465: for (r = 0; r < 14; r++) {
	ld	c, #0x00
00105$:
;src/psg.c:466: if (r == 7) psg_write(7, PSG_MIXER_BASE | 0x3F);
	ld	a, c
	sub	a, #0x07
	jr	nz, 00102$
	push	bc
	ld	l, #0xbf
	ld	a, #0x07
	call	_psg_write
	pop	bc
	jr	00106$
00102$:
;src/psg.c:467: else psg_write(r, 0);
	push	bc
	ld	l, #0x00
	ld	a, c
	call	_psg_write
	pop	bc
00106$:
;src/psg.c:465: for (r = 0; r < 14; r++) {
	inc	c
	ld	a, c
	sub	a, #0x0e
	jr	c, 00105$
;src/psg.c:469: g_bgm_on = 1;
	ld	hl, #_g_bgm_on
	ld	(hl), #0x01
;src/psg.c:470: g_bgm_id = BGM_PLAYER;
;src/psg.c:471: g_bgm_step = 0;
	xor	a, a
	ld	(#_g_bgm_id), a
	ld	(#_g_bgm_step), a
;src/psg.c:472: g_bgm_tick = 0;
;src/psg.c:473: g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_bgm_tick), a
	ld	(#_g_sfx_id), a
;src/psg.c:474: g_sfx_tick = 0;
;src/psg.c:475: g_mel_note = R_;
	xor	a, a
	ld	(#_g_sfx_tick), a
	ld	(#_g_mel_note), a
;src/psg.c:476: g_harm_note = R_;
;src/psg.c:477: g_bas_note = R_;
	xor	a, a
	ld	(#_g_harm_note), a
	ld	(#_g_bas_note), a
;src/psg.c:478: }
	ret
_NOTE_P:
	.dw #0x0000
	.dw #0x0000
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
	.dw #0x02f9
	.dw #0x02cf
	.dw #0x02a6
	.dw #0x0280
	.dw #0x025c
	.dw #0x023a
	.dw #0x021a
	.dw #0x01fc
	.dw #0x01e0
	.dw #0x01c5
	.dw #0x01ab
	.dw #0x0193
	.dw #0x017c
	.dw #0x0167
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
	.dw #0x00b3
	.dw #0x00a9
	.dw #0x00a0
	.dw #0x0097
	.dw #0x008e
	.dw #0x0086
	.dw #0x007f
	.dw #0x0078
	.dw #0x0071
	.dw #0x006b
	.dw #0x005f
_PL1_MEL:
	.db #0x18	; 24
	.db #0x1f	; 31
	.db #0x1b	; 27
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x1b	; 27
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x1b	; 27
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x1a	; 26
	.db #0x16	; 22
	.db #0x18	; 24
	.db #0x1b	; 27
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x01	; 1
_PL1_HARM:
	.db #0x1b	; 27
	.db #0x24	; 36
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x26	; 38
	.db #0x22	; 34
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x1f	; 31
	.db #0x01	; 1
_PL1_BAS:
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x16	; 22
	.db #0x16	; 22
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x01	; 1
_PL2_MEL:
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x19	; 25
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x23	; 35
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x23	; 35
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x23	; 35
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL2_HARM:
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x13	; 19
	.db #0x01	; 1
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x01	; 1
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL2_BAS:
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x07	; 7
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x07	; 7
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x11	; 17
	.db #0x10	; 16
	.db #0x0d	; 13
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_PL3_MEL:
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x25	; 37
	.db #0x24	; 36
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x29	; 41
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0x24	; 36
	.db #0x25	; 37
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL3_HARM:
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x1d	; 29
	.db #0x19	; 25
	.db #0x18	; 24
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x19	; 25
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x13	; 19
	.db #0x13	; 19
	.db #0x18	; 24
	.db #0x19	; 25
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL3_BAS:
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0d	; 13
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_PL4_MEL:
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x17	; 23
	.db #0x16	; 22
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x23	; 35
	.db #0x26	; 38
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x23	; 35
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x23	; 35
	.db #0x01	; 1
	.db #0x22	; 34
	.db #0x1e	; 30
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x17	; 23
	.db #0x16	; 22
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL4_HARM:
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x17	; 23
	.db #0x16	; 22
	.db #0x17	; 23
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x17	; 23
	.db #0x16	; 22
	.db #0x12	; 18
	.db #0x11	; 17
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x1e	; 30
	.db #0x22	; 34
	.db #0x23	; 35
	.db #0x22	; 34
	.db #0x1e	; 30
	.db #0x1d	; 29
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x17	; 23
	.db #0x16	; 22
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1d	; 29
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x17	; 23
	.db #0x16	; 22
	.db #0x17	; 23
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1d	; 29
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x17	; 23
	.db #0x16	; 22
	.db #0x12	; 18
	.db #0x11	; 17
	.db #0x16	; 22
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x1d	; 29
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL4_BAS:
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x0b	; 11
	.db #0x0a	; 10
	.db #0x0f	; 15
	.db #0x16	; 22
	.db #0x0f	; 15
	.db #0x16	; 22
	.db #0x0b	; 11
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x0e	; 14
	.db #0x11	; 17
	.db #0x0f	; 15
	.db #0x0e	; 14
	.db #0x0b	; 11
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x11	; 17
	.db #0x0a	; 10
	.db #0x0f	; 15
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x0f	; 15
	.db #0x11	; 17
	.db #0x0a	; 10
	.db #0x0b	; 11
	.db #0x12	; 18
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x0f	; 15
	.db #0x0a	; 10
	.db #0x0f	; 15
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x05	; 5
	.db #0x00	; 0
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x0f	; 15
	.db #0x0e	; 14
	.db #0x0b	; 11
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_PL5_MEL:
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1d	; 29
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x27	; 39
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x01	; 1
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL5_HARM:
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x16	; 22
	.db #0x15	; 21
	.db #0x16	; 22
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x18	; 24
	.db #0x1d	; 29
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x1d	; 29
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x16	; 22
	.db #0x15	; 21
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL5_BAS:
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x05	; 5
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x16	; 22
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x05	; 5
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_PL6_MEL:
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x1e	; 30
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x22	; 34
	.db #0x26	; 38
	.db #0x2b	; 43
	.db #0x29	; 41
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x27	; 39
	.db #0x01	; 1
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x2b	; 43
	.db #0x29	; 41
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x22	; 34
	.db #0x26	; 38
	.db #0x2a	; 42
	.db #0x2b	; 43
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL6_HARM:
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x1f	; 31
	.db #0x22	; 34
	.db #0x26	; 38
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1b	; 27
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1a	; 26
	.db #0x1e	; 30
	.db #0x1a	; 26
	.db #0x15	; 21
	.db #0x00	; 0
	.db #0x26	; 38
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x1f	; 31
	.db #0x22	; 34
	.db #0x26	; 38
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL6_BAS:
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x15	; 21
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x16	; 22
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x05	; 5
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x0f	; 15
	.db #0x16	; 22
	.db #0x0f	; 15
	.db #0x16	; 22
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x05	; 5
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x02	; 2
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x07	; 7
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_PL7_MEL:
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x23	; 35
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x01	; 1
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x28	; 40
	.db #0x29	; 41
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL7_HARM:
	.db #0x15	; 21
	.db #0x01	; 1
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x01	; 1
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x13	; 19
	.db #0x15	; 21
	.db #0x13	; 19
	.db #0x15	; 21
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x15	; 21
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL7_BAS:
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x18	; 24
	.db #0x11	; 17
	.db #0x18	; 24
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x11	; 17
	.db #0x18	; 24
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x13	; 19
	.db #0x15	; 21
	.db #0x0e	; 14
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_PL8_MEL:
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1e	; 30
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x01	; 1
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x1e	; 30
	.db #0x21	; 33
	.db #0x26	; 38
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL8_HARM:
	.db #0x15	; 21
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x1e	; 30
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x15	; 21
	.db #0x00	; 0
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x16	; 22
	.db #0x15	; 21
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x13	; 19
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x13	; 19
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x00	; 0
	.db #0x15	; 21
	.db #0x1a	; 26
	.db #0x1e	; 30
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x15	; 21
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL8_BAS:
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x0c	; 12
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x05	; 5
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x03	; 3
	.db #0x02	; 2
	.db #0x0c	; 12
	.db #0x0e	; 14
	.db #0x03	; 3
	.db #0x0c	; 12
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x0e	; 14
	.db #0x03	; 3
	.db #0x0c	; 12
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x12	; 18
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x11	; 17
	.db #0x0a	; 10
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x0c	; 12
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_PL9_MEL:
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x23	; 35
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x27	; 39
	.db #0x29	; 41
	.db #0x2b	; 43
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x2c	; 44
	.db #0x2b	; 43
	.db #0x29	; 41
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x23	; 35
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x20	; 32
	.db #0x27	; 39
	.db #0x01	; 1
	.db #0x22	; 34
	.db #0x1f	; 31
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x23	; 35
	.db #0x1f	; 31
	.db #0x2b	; 43
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x27	; 39
	.db #0x29	; 41
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL9_HARM:
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x1b	; 27
	.db #0x18	; 24
	.db #0x17	; 23
	.db #0x1a	; 26
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x23	; 35
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x27	; 39
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x29	; 41
	.db #0x27	; 39
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x23	; 35
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x20	; 32
	.db #0x1d	; 29
	.db #0x22	; 34
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1b	; 27
	.db #0x23	; 35
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1a	; 26
	.db #0x27	; 39
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x24	; 36
	.db #0x24	; 36
	.db #0x23	; 35
	.db #0x1f	; 31
	.db #0x1b	; 27
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x23	; 35
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL9_BAS:
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x18	; 24
	.db #0x0a	; 10
	.db #0x11	; 17
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x03	; 3
	.db #0x0a	; 10
	.db #0x0f	; 15
	.db #0x0a	; 10
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0f	; 15
	.db #0x0c	; 12
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x0f	; 15
	.db #0x11	; 17
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_PL_CHINA_MEL:
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x28	; 40
	.db #0x01	; 1
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x28	; 40
	.db #0x2b	; 43
	.db #0x01	; 1
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x28	; 40
	.db #0x2b	; 43
	.db #0x01	; 1
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x28	; 40
	.db #0x2b	; 43
	.db #0x2d	; 45
	.db #0x2b	; 43
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL_CHINA_HARM:
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x01	; 1
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x24	; 36
	.db #0x01	; 1
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x01	; 1
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x13	; 19
	.db #0x01	; 1
	.db #0x01	; 1
	.db #0x00	; 0
_PL_CHINA_BAS:
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x09	; 9
	.db #0x10	; 16
	.db #0x09	; 9
	.db #0x10	; 16
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x09	; 9
	.db #0x10	; 16
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x0c	; 12
	.db #0x04	; 4
	.db #0x0b	; 11
	.db #0x10	; 16
	.db #0x0b	; 11
	.db #0x09	; 9
	.db #0x10	; 16
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x15	; 21
	.db #0x07	; 7
	.db #0x00	; 0
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x0c	; 12
	.db #0x13	; 19
	.db #0x05	; 5
	.db #0x0c	; 12
	.db #0x07	; 7
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x11	; 17
	.db #0x13	; 19
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
_EN_MEL:
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x1f	; 31
	.db #0x20	; 32
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x1e	; 30
	.db #0x21	; 33
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x1e	; 30
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x18	; 24
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x00	; 0
	.db #0x15	; 21
	.db #0x00	; 0
_EN_HARM:
	.db #0x0e	; 14
	.db #0x0f	; 15
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x00	; 0
	.db #0x1a	; 26
	.db #0x1b	; 27
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x15	; 21
	.db #0x1a	; 26
	.db #0x1a	; 26
	.db #0x1e	; 30
	.db #0x1f	; 31
	.db #0x1e	; 30
	.db #0x1a	; 26
	.db #0x18	; 24
	.db #0x15	; 21
	.db #0x18	; 24
	.db #0x13	; 19
	.db #0x15	; 21
	.db #0x15	; 21
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x00	; 0
_EN_BAS:
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x0f	; 15
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x13	; 19
	.db #0x00	; 0
	.db #0x11	; 17
	.db #0x11	; 17
	.db #0x0f	; 15
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x09	; 9
	.db #0x09	; 9
	.db #0x0a	; 10
	.db #0x09	; 9
	.db #0x0f	; 15
	.db #0x0f	; 15
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x09	; 9
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x00	; 0
	.db #0x0e	; 14
	.db #0x00	; 0
_TRACKS:
	.db #0x0c	; 12
	.db #0x20	; 32
	.dw _PL1_MEL
	.dw _PL1_HARM
	.dw _PL1_BAS
	.db #0x09	; 9
	.db #0x20	; 32
	.dw _EN_MEL
	.dw _EN_HARM
	.dw _EN_BAS
	.db #0x0c	; 12
	.db #0x20	; 32
	.dw _PL1_MEL
	.dw _PL1_HARM
	.dw _PL1_BAS
	.db #0x0a	; 10
	.db #0x40	; 64
	.dw _PL2_MEL
	.dw _PL2_HARM
	.dw _PL2_BAS
	.db #0x0a	; 10
	.db #0x40	; 64
	.dw _PL3_MEL
	.dw _PL3_HARM
	.dw _PL3_BAS
	.db #0x09	; 9
	.db #0x40	; 64
	.dw _PL4_MEL
	.dw _PL4_HARM
	.dw _PL4_BAS
	.db #0x0a	; 10
	.db #0x40	; 64
	.dw _PL5_MEL
	.dw _PL5_HARM
	.dw _PL5_BAS
	.db #0x09	; 9
	.db #0x40	; 64
	.dw _PL6_MEL
	.dw _PL6_HARM
	.dw _PL6_BAS
	.db #0x0a	; 10
	.db #0x40	; 64
	.dw _PL7_MEL
	.dw _PL7_HARM
	.dw _PL7_BAS
	.db #0x09	; 9
	.db #0x40	; 64
	.dw _PL8_MEL
	.dw _PL8_HARM
	.dw _PL8_BAS
	.db #0x08	; 8
	.db #0x40	; 64
	.dw _PL9_MEL
	.dw _PL9_HARM
	.dw _PL9_BAS
	.db #0x09	; 9
	.db #0x40	; 64
	.dw _PL_CHINA_MEL
	.dw _PL_CHINA_HARM
	.dw _PL_CHINA_BAS
;src/psg.c:480: void psg_set_bgm(uint8_t bgm_id) {
;	---------------------------------
; Function psg_set_bgm
; ---------------------------------
_psg_set_bgm::
	ld	l, a
;src/psg.c:481: if (g_bgm_id == bgm_id) return;
	ld	a, (_g_bgm_id)
	sub	a, l
	ret	z
;src/psg.c:482: g_bgm_id = bgm_id;
	ld	a, l
	ld	(_g_bgm_id+0), a
;src/psg.c:483: g_bgm_step = 0;
;src/psg.c:484: g_bgm_tick = 0;
	xor	a, a
	ld	(_g_bgm_step+0), a
	ld	(_g_bgm_tick+0), a
;src/psg.c:485: g_mel_note = R_;
;src/psg.c:486: g_harm_note = R_;
	xor	a, a
	ld	(_g_mel_note+0), a
	ld	(_g_harm_note+0), a
;src/psg.c:487: g_bas_note = R_;
	xor	a, a
	ld	(_g_bas_note+0), a
;src/psg.c:488: if (bgm_id == BGM_NONE) {
	ld	a, l
;src/psg.c:489: psg_write(8, 0);
	sub	a, #0x02
	ret	nz
	ld	l, a
	ld	a, #0x08
	call	_psg_write
;src/psg.c:490: psg_write(9, 0);
	ld	l, #0x00
	ld	a, #0x09
	call	_psg_write
;src/psg.c:491: if (g_sfx_id == SFX_NONE) psg_write(10, 0);
	ld	a, (_g_sfx_id+0)
	or	a, a
	ret	nz
	ld	l, a
	ld	a, #0x0a
;src/psg.c:493: }
	jp	_psg_write
;src/psg.c:495: void psg_toggle_bgm(void) {
;	---------------------------------
; Function psg_toggle_bgm
; ---------------------------------
_psg_toggle_bgm::
;src/psg.c:496: g_bgm_on = !g_bgm_on;
	ld	a, (_g_bgm_on+0)
	sub	a, #0x01
	ld	a, #0x00
	rla
	ld	(#_g_bgm_on), a
;src/psg.c:497: if (!g_bgm_on) {
	ld	a, (_g_bgm_on+0)
;src/psg.c:498: psg_write(8, 0);
	or	a, a
	ret	nz
	ld	l, a
	ld	a, #0x08
	call	_psg_write
;src/psg.c:499: psg_write(9, 0);
	ld	l, #0x00
	ld	a, #0x09
	call	_psg_write
;src/psg.c:500: if (g_sfx_id == SFX_NONE) psg_write(10, 0);
	ld	a, (_g_sfx_id+0)
	or	a, a
	ret	nz
	ld	l, a
	ld	a, #0x0a
;src/psg.c:502: }
	jp	_psg_write
;src/psg.c:504: void psg_play_sfx(uint8_t sfx_id) {
;	---------------------------------
; Function psg_play_sfx
; ---------------------------------
_psg_play_sfx::
	ld	(#_g_sfx_id), a
;src/psg.c:506: g_sfx_tick = 0;
	xor	a, a
	ld	(#_g_sfx_tick), a
;src/psg.c:507: }
	ret
;src/psg.c:509: static void update_sfx(uint8_t *ch_c_noise) {
;	---------------------------------
; Function update_sfx
; ---------------------------------
_update_sfx:
	push	ix
	ld	ix,	#0
	add	ix, sp
	ld	iy, #-12
	add	iy, sp
	ld	sp, iy
	ld	c, l
	ld	b, h
;src/psg.c:510: uint16_t p = 0;
	ld	hl, #0x0000
	ex	(sp), hl
;src/psg.c:511: uint8_t v = 0;
;src/psg.c:512: *ch_c_noise = 0;
	xor	a, a
	ld	-10 (ix), a
	ld	(bc), a
;src/psg.c:514: if (g_sfx_id == SFX_NONE) return;
	ld	a, (_g_sfx_id+0)
	or	a, a
	jp	z, 00219$
;src/psg.c:516: if (g_sfx_id == SFX_CURSOR) {
	ld	a, (_g_sfx_id)
	dec	a
	jr	nz, 00212$
;src/psg.c:517: if (g_sfx_tick < 2) { p = 140; v = 9; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x02
	jr	nc, 00104$
	ld	hl, #0x008c
	ex	(sp), hl
	ld	-10 (ix), #0x09
	jp	00213$
00104$:
;src/psg.c:518: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jp	00213$
00212$:
;src/psg.c:519: } else if (g_sfx_id == SFX_SELECT) {
	ld	a, (_g_sfx_id)
	sub	a, #0x02
	jr	nz, 00209$
;src/psg.c:520: if (g_sfx_tick < 3) { p = P_C5; v = 11; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x03
	jr	nc, 00110$
	ld	hl, #0x00d6
	ex	(sp), hl
	ld	-10 (ix), #0x0b
	jp	00213$
00110$:
;src/psg.c:521: else if (g_sfx_tick < 7) { p = P_E5; v = 10; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x07
	jr	nc, 00107$
	ld	hl, #0x00a9
	ex	(sp), hl
	ld	-10 (ix), #0x0a
	jp	00213$
00107$:
;src/psg.c:522: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jp	00213$
00209$:
;src/psg.c:524: if (g_sfx_tick < 6) { p = (uint16_t)(380 - g_sfx_tick * 30); v = 10; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x06
	ld	a, #0x00
	rla
	ld	-9 (ix), a
	ld	a, (_g_sfx_tick)
	ld	e, a
;src/psg.c:523: } else if (g_sfx_id == SFX_MOVE) {
	ld	a, (_g_sfx_id)
	sub	a, #0x03
	jr	nz, 00206$
;src/psg.c:524: if (g_sfx_tick < 6) { p = (uint16_t)(380 - g_sfx_tick * 30); v = 10; }
	ld	a, -9 (ix)
	or	a, a
	jr	z, 00113$
	ld	d, #0x00
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, de
	add	hl, hl
	ld	a, #0x7c
	sub	a, l
	ld	e, a
	ld	a, #0x01
	sbc	a, h
	ld	-12 (ix), e
	ld	-11 (ix), a
	ld	-10 (ix), #0x0a
	jp	00213$
00113$:
;src/psg.c:525: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jp	00213$
00206$:
;src/psg.c:527: if (g_sfx_tick < 4) { p = P_G4; v = 11; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x04
	ld	a, #0x00
	rla
	ld	d, a
;src/psg.c:528: else if (g_sfx_tick < 8) { p = 190; v = 11; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x08
	ld	a, #0x00
	rla
	ld	-8 (ix), a
;src/psg.c:529: else if (g_sfx_tick < 12) { p = P_G4; v = 9; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x0c
	ld	a, #0x00
	rla
	ld	-7 (ix), a
;src/psg.c:526: } else if (g_sfx_id == SFX_SWAP) {
	ld	a, (_g_sfx_id)
;src/psg.c:527: if (g_sfx_tick < 4) { p = P_G4; v = 11; }
	sub	a, #0x04
	jr	nz, 00203$
	or	a, d
	jr	z, 00122$
	ld	hl, #0x011d
	ex	(sp), hl
	ld	-10 (ix), #0x0b
	jp	00213$
00122$:
;src/psg.c:528: else if (g_sfx_tick < 8) { p = 190; v = 11; }
	ld	a, -8 (ix)
	or	a, a
	jr	z, 00119$
	ld	hl, #0x00be
	ex	(sp), hl
	ld	-10 (ix), #0x0b
	jp	00213$
00119$:
;src/psg.c:529: else if (g_sfx_tick < 12) { p = P_G4; v = 9; }
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00116$
	ld	hl, #0x011d
	ex	(sp), hl
	ld	-10 (ix), #0x09
	jp	00213$
00116$:
;src/psg.c:530: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jp	00213$
00203$:
;src/psg.c:534: else if (g_sfx_tick < 15) { p = P_G5; v = 13; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x0f
	ld	a, #0x00
	rla
	ld	-6 (ix), a
;src/psg.c:535: else if (g_sfx_tick < 26) { p = P_C6; v = (uint8_t)(13 - ((g_sfx_tick - 15) >> 1)); }
	ld	a, (_g_sfx_tick+0)
	ld	-5 (ix), a
	ld	-4 (ix), #0x00
;src/psg.c:531: } else if (g_sfx_id == SFX_EVOLVE) {
	ld	a, (_g_sfx_id)
	sub	a, #0x05
	jr	nz, 00200$
;src/psg.c:532: if (g_sfx_tick < 5) { p = P_C5; v = 12; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x05
	jr	nc, 00134$
	ld	hl, #0x00d6
	ex	(sp), hl
	ld	-10 (ix), #0x0c
	jp	00213$
00134$:
;src/psg.c:533: else if (g_sfx_tick < 10) { p = P_E5; v = 12; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x0a
	jr	nc, 00131$
	ld	hl, #0x00a9
	ex	(sp), hl
	ld	-10 (ix), #0x0c
	jp	00213$
00131$:
;src/psg.c:534: else if (g_sfx_tick < 15) { p = P_G5; v = 13; }
	ld	a, -6 (ix)
	or	a, a
	jr	z, 00128$
	ld	hl, #0x008e
	ex	(sp), hl
	ld	-10 (ix), #0x0d
	jp	00213$
00128$:
;src/psg.c:535: else if (g_sfx_tick < 26) { p = P_C6; v = (uint8_t)(13 - ((g_sfx_tick - 15) >> 1)); }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x1a
	jr	nc, 00125$
	ld	hl, #0x006b
	ex	(sp), hl
	ld	a, -5 (ix)
	add	a, #0xf1
	ld	e, a
	ld	a, #0x00
	adc	a, #0xff
	ld	d, a
	sra	d
	rr	e
	ld	a, #0x0d
	sub	a, e
	ld	-10 (ix), a
	jp	00213$
00125$:
;src/psg.c:536: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jp	00213$
00200$:
;src/psg.c:542: v = (uint8_t)(15 - (g_sfx_tick - 4));
	ld	a, (_g_sfx_tick+0)
	ld	-3 (ix), a
;src/psg.c:543: } else if (g_sfx_tick < 22) {
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x16
	ld	a, #0x00
	rla
	ld	-2 (ix), a
;src/psg.c:537: } else if (g_sfx_id == SFX_HIT) {
	ld	a, (_g_sfx_id)
;src/psg.c:538: if (g_sfx_tick < 4) { p = 130; v = 14; }
	sub	a, #0x06
	jr	nz, 00197$
	or	a, d
	jr	z, 00143$
	ld	hl, #0x0082
	ex	(sp), hl
	ld	-10 (ix), #0x0e
	jp	00213$
00143$:
;src/psg.c:539: else if (g_sfx_tick < 14) {
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x0e
	jr	nc, 00140$
;src/psg.c:540: *ch_c_noise = 1;
	ld	a, #0x01
	ld	(bc), a
;src/psg.c:541: p = (uint16_t)(160 + (g_sfx_tick - 4) * 35);
	ld	a, (_g_sfx_tick)
	ld	d, #0x00
	add	a, #0xfc
	ld	e, a
	ld	a, d
	adc	a, #0xff
	ld	d, a
	ld	l, e
	ld	h, d
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, de
	add	hl, hl
	add	hl, de
	ld	de, #0x00a0
	add	hl, de
	ex	(sp), hl
;src/psg.c:542: v = (uint8_t)(15 - (g_sfx_tick - 4));
	ld	a, (_g_sfx_tick)
	add	a, #0xfc
	ld	e, a
	ld	a, #0x0f
	sub	a, e
	ld	-10 (ix), a
	jp	00213$
00140$:
;src/psg.c:543: } else if (g_sfx_tick < 22) {
	ld	a, -2 (ix)
	or	a, a
	jr	z, 00137$
;src/psg.c:544: p = 142;
	ld	hl, #0x008e
	ex	(sp), hl
;src/psg.c:545: v = (uint8_t)(10 - (g_sfx_tick - 14));
	ld	a, -3 (ix)
	add	a, #0xf2
	ld	e, a
	ld	a, #0x0a
	sub	a, e
	ld	-10 (ix), a
	jp	00213$
00137$:
;src/psg.c:546: } else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jp	00213$
00197$:
;src/psg.c:554: else if (g_sfx_tick < 30) { p = P_B3; v = (uint8_t)(11 - (g_sfx_tick - 22)); }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x1e
	ld	a, #0x00
	rla
	ld	-1 (ix), a
;src/psg.c:547: } else if (g_sfx_id == SFX_ALLY_DOWN) {
	ld	a, (_g_sfx_id)
	sub	a, #0x0a
	jr	nz, 00194$
;src/psg.c:548: if (g_sfx_tick < 8) {
	ld	a, -8 (ix)
	or	a, a
	jr	z, 00155$
;src/psg.c:549: *ch_c_noise = 1;
	ld	a, #0x01
	ld	(bc), a
;src/psg.c:550: p = (uint16_t)(240 + g_sfx_tick * 40);
	ld	a, (_g_sfx_tick)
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
	ld	de, #0x00f0
	add	hl, de
	ex	(sp), hl
;src/psg.c:551: v = 14;
	ld	-10 (ix), #0x0e
	jp	00213$
00155$:
;src/psg.c:552: } else if (g_sfx_tick < 15) { p = P_F4; v = 12; }
	ld	a, -6 (ix)
	or	a, a
	jr	z, 00152$
	ld	hl, #0x0140
	ex	(sp), hl
	ld	-10 (ix), #0x0c
	jp	00213$
00152$:
;src/psg.c:553: else if (g_sfx_tick < 22) { p = P_D4; v = 11; }
	ld	a, -2 (ix)
	or	a, a
	jr	z, 00149$
	ld	hl, #0x017c
	ex	(sp), hl
	ld	-10 (ix), #0x0b
	jp	00213$
00149$:
;src/psg.c:554: else if (g_sfx_tick < 30) { p = P_B3; v = (uint8_t)(11 - (g_sfx_tick - 22)); }
	ld	a, -1 (ix)
	or	a, a
	jr	z, 00146$
	ld	hl, #0x01c5
	ex	(sp), hl
	ld	a, -3 (ix)
	add	a, #0xea
	ld	e, a
	ld	a, #0x0b
	sub	a, e
	ld	-10 (ix), a
	jp	00213$
00146$:
;src/psg.c:555: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jp	00213$
00194$:
;src/psg.c:556: } else if (g_sfx_id == SFX_GUARD) {
	ld	a, (_g_sfx_id)
	sub	a, #0x07
	jr	nz, 00191$
;src/psg.c:557: if (g_sfx_tick < 8) { p = (g_sfx_tick & 1) ? 150 : 142; v = (uint8_t)(12 - g_sfx_tick); }
	ld	a, -8 (ix)
	or	a, a
	jr	z, 00158$
	bit	0, e
	ld	a, #0x96
	jr	nz, 00222$
	ld	a, #0x8e
00222$:
	ld	-12 (ix), a
	ld	-11 (ix), #0x00
	ld	a, #0x0c
	sub	a, -3 (ix)
	ld	-10 (ix), a
	jp	00213$
00158$:
;src/psg.c:558: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jp	00213$
00191$:
;src/psg.c:559: } else if (g_sfx_id == SFX_CLEAR) {
	ld	a, (_g_sfx_id)
	sub	a, #0x08
	jr	nz, 00188$
;src/psg.c:560: if (g_sfx_tick < 6) { p = P_C5; v = 13; }
	ld	a, -9 (ix)
	or	a, a
	jr	z, 00173$
	ld	hl, #0x00d6
	ex	(sp), hl
	ld	-10 (ix), #0x0d
	jp	00213$
00173$:
;src/psg.c:561: else if (g_sfx_tick < 12) { p = P_E5; v = 13; }
	ld	a, -7 (ix)
	or	a, a
	jr	z, 00170$
	ld	hl, #0x00a9
	ex	(sp), hl
	ld	-10 (ix), #0x0d
	jp	00213$
00170$:
;src/psg.c:562: else if (g_sfx_tick < 18) { p = P_G5; v = 13; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x12
	jr	nc, 00167$
	ld	hl, #0x008e
	ex	(sp), hl
	ld	-10 (ix), #0x0d
	jp	00213$
00167$:
;src/psg.c:563: else if (g_sfx_tick < 24) { p = P_B4; v = 12; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x18
	jr	nc, 00164$
	ld	hl, #0x00e2
	ex	(sp), hl
	ld	-10 (ix), #0x0c
	jp	00213$
00164$:
;src/psg.c:564: else if (g_sfx_tick < 48) { p = P_C6; v = (uint8_t)(14 - ((g_sfx_tick - 24) >> 2)); }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x30
	jr	nc, 00161$
	ld	hl, #0x006b
	ex	(sp), hl
	ld	a, -5 (ix)
	add	a, #0xe8
	ld	e, a
	ld	a, #0x00
	adc	a, #0xff
	sra	a
	rr	e
	sra	a
	rr	e
	ld	a, #0x0e
	sub	a, e
	ld	-10 (ix), a
	jr	00213$
00161$:
;src/psg.c:565: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jr	00213$
00188$:
;src/psg.c:566: } else if (g_sfx_id == SFX_FAIL) {
	ld	a, (_g_sfx_id)
	sub	a, #0x09
	jr	nz, 00185$
;src/psg.c:567: if (g_sfx_tick < 8) { p = P_A4; v = 11; }
	ld	a, -8 (ix)
	or	a, a
	jr	z, 00182$
	ld	hl, #0x00fe
	ex	(sp), hl
	ld	-10 (ix), #0x0b
	jr	00213$
00182$:
;src/psg.c:568: else if (g_sfx_tick < 16) { p = P_G4; v = 10; }
	ld	a, (_g_sfx_tick+0)
	sub	a, #0x10
	jr	nc, 00179$
	ld	hl, #0x011d
	ex	(sp), hl
	ld	-10 (ix), #0x0a
	jr	00213$
00179$:
;src/psg.c:569: else if (g_sfx_tick < 30) { p = P_D4; v = (uint8_t)(10 - ((g_sfx_tick - 16) >> 1)); }
	ld	a, -1 (ix)
	or	a, a
	jr	z, 00176$
	ld	hl, #0x017c
	ex	(sp), hl
	ld	a, -5 (ix)
	add	a, #0xf0
	ld	e, a
	ld	a, #0x00
	adc	a, #0xff
	sra	a
	rr	e
	ld	a, #0x0a
	sub	a, e
	ld	-10 (ix), a
	jr	00213$
00176$:
;src/psg.c:570: else g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
	jr	00213$
00185$:
;src/psg.c:572: g_sfx_id = SFX_NONE;
	xor	a, a
	ld	(#_g_sfx_id), a
00213$:
;src/psg.c:575: if (g_sfx_id != SFX_NONE) {
	ld	a, (_g_sfx_id+0)
	or	a, a
	jr	z, 00217$
;src/psg.c:576: psg_write(4, (uint8_t)(p & 0xFF));
	ld	l, -12 (ix)
	push	bc
	ld	a, #0x04
	call	_psg_write
	pop	bc
;src/psg.c:577: psg_write(5, (uint8_t)((p >> 8) & 0x0F));
	ld	a, -11 (ix)
	and	a, #0x0f
	push	bc
	ld	l, a
	ld	a, #0x05
	call	_psg_write
;src/psg.c:578: psg_write(10, v);
	ld	l, -10 (ix)
	ld	a, #0x0a
	call	_psg_write
	pop	bc
;src/psg.c:579: if (*ch_c_noise) psg_write(6, 14);
	ld	a, (bc)
	or	a, a
	jr	z, 00215$
	ld	l, #0x0e
	ld	a, #0x06
	call	_psg_write
00215$:
;src/psg.c:580: g_sfx_tick++;
	ld	hl, #_g_sfx_tick
	inc	(hl)
	jr	00219$
00217$:
;src/psg.c:582: psg_write(10, 0);
	ld	l, #0x00
	ld	a, #0x0a
	call	_psg_write
00219$:
;src/psg.c:584: }
	ld	sp, ix
	pop	ix
	ret
;src/psg.c:586: void psg_update(void) {
;	---------------------------------
; Function psg_update
; ---------------------------------
_psg_update::
	call	___sdcc_enter_ix
	ld	hl, #-6
	add	hl, sp
	ld	sp, hl
;src/psg.c:587: uint8_t ch_c_noise = 0;
	ld	-6 (ix), #0x00
;src/psg.c:590: update_sfx(&ch_c_noise);
	ld	hl, #0
	add	hl, sp
	call	_update_sfx
;src/psg.c:592: if (g_bgm_on && g_bgm_id != BGM_NONE && g_sfx_id != SFX_CLEAR) {
	ld	a, (_g_bgm_on+0)
	or	a, a
	jp	z, 00144$
	ld	a, (_g_bgm_id)
	sub	a, #0x02
	jp	z, 00144$
	ld	a, (_g_sfx_id)
	sub	a, #0x08
	jp	z, 00144$
;src/psg.c:593: const BgmTrack *tr = &TRACKS[g_bgm_id];
	ld	bc, #_TRACKS+0
	ld	a, (_g_bgm_id)
	ld	l, a
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
;src/psg.c:594: uint8_t m = tr->mel[g_bgm_step];
	ld	c,l
	ld	b,h
	inc	hl
	inc	hl
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	ld	a, (_g_bgm_step)
	ld	l, a
	ld	h, #0x00
	add	hl, de
	ld	d, (hl)
;src/psg.c:595: uint8_t h = tr->harm[g_bgm_step];
	push	bc
	pop	iy
	ld	a, 4 (iy)
	ld	-2 (ix), a
	ld	a, 5 (iy)
	ld	-1 (ix), a
	ld	a, -2 (ix)
	ld	hl, #_g_bgm_step
	add	a, (hl)
	ld	e, a
	ld	a, -1 (ix)
	adc	a, #0x00
	ld	h, a
	ld	l, e
	ld	a, (hl)
	ld	-5 (ix), a
;src/psg.c:596: uint8_t b = tr->bas[g_bgm_step];
	push	bc
	pop	iy
	ld	a, 6 (iy)
	ld	-2 (ix), a
	ld	a, 7 (iy)
	ld	-1 (ix), a
	ld	a, -2 (ix)
	ld	hl, #_g_bgm_step
	add	a, (hl)
	ld	e, a
	ld	a, -1 (ix)
	adc	a, #0x00
	ld	h, a
	ld	l, e
	ld	a, (hl)
	ld	-4 (ix), a
;src/psg.c:602: } else if (m != H_) {
	ld	a, d
	dec	a
	ld	a, #0x01
	jr	z, 00363$
	xor	a, a
00363$:
	ld	e, a
;src/psg.c:613: } else if (b != H_) {
	ld	a, -4 (ix)
	dec	a
	ld	a, #0x01
	jr	z, 00365$
	xor	a, a
00365$:
	ld	-3 (ix), a
;src/psg.c:639: if (b != H_ && g_bas_note != R_ && g_bgm_tick == (tr->step_len >> 1)) {
	ld	-2 (ix), c
	ld	-1 (ix), b
;src/psg.c:598: if (g_bgm_tick == 0) {
	ld	a, (_g_bgm_tick+0)
;src/psg.c:599: if (m == R_) {
	or	a, a
	jp	nz, 00135$
;src/psg.c:600: g_mel_note = R_;
	or	a,d
	jr	nz, 00104$
	ld	(#_g_mel_note), a
;src/psg.c:601: psg_write(8, 0);
	push	bc
	ld	l, #0x00
	ld	a, #0x08
	call	_psg_write
	pop	bc
	jr	00105$
00104$:
;src/psg.c:602: } else if (m != H_) {
	bit	0, e
	jr	nz, 00105$
;src/psg.c:603: uint16_t p = NOTE_P[m];
	ld	l, d
	ld	h, #0x00
	add	hl, hl
	ld	a, #<(_NOTE_P)
	add	a, l
	ld	l, a
	ld	a, #>(_NOTE_P)
	adc	a, h
	ld	h, a
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
;src/psg.c:604: g_mel_note = m;
	ld	a, d
	ld	(_g_mel_note+0), a
;src/psg.c:605: psg_write(0, (uint8_t)(p & 0xFF));
	ld	a, l
	push	hl
	push	bc
	ld	l, a
	xor	a, a
	call	_psg_write
	pop	bc
	pop	hl
;src/psg.c:606: psg_write(1, (uint8_t)((p >> 8) & 0x0F));
	ld	a, h
	and	a, #0x0f
	ld	l, a
	push	bc
	ld	a, #0x01
	call	_psg_write
;src/psg.c:607: psg_write(8, 13);
	ld	l, #0x0d
	ld	a, #0x08
	call	_psg_write
	pop	bc
00105$:
;src/psg.c:610: if (b == R_) {
	ld	a, -4 (ix)
;src/psg.c:611: g_bas_note = R_;
	or	a,a
	jr	nz, 00109$
	ld	(#_g_bas_note), a
;src/psg.c:612: psg_write(9, 0);
	push	bc
	ld	l, #0x00
	ld	a, #0x09
	call	_psg_write
	pop	bc
	jr	00110$
00109$:
;src/psg.c:613: } else if (b != H_) {
	bit	0, -3 (ix)
	jr	nz, 00110$
;src/psg.c:614: uint16_t p = NOTE_P[b];
	ld	l, -4 (ix)
	ld	h, #0x00
	add	hl, hl
	ld	de, #_NOTE_P
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
;src/psg.c:615: g_bas_note = b;
	ld	a, -4 (ix)
	ld	(#_g_bas_note), a
;src/psg.c:616: psg_write(2, (uint8_t)(p & 0xFF));
	ld	l, e
	push	bc
	push	de
	ld	a, #0x02
	call	_psg_write
	pop	de
	pop	bc
;src/psg.c:617: psg_write(3, (uint8_t)((p >> 8) & 0x0F));
	ld	a, d
	and	a, #0x0f
	push	bc
	ld	l, a
	ld	a, #0x03
	call	_psg_write
;src/psg.c:618: psg_write(9, 10);
	ld	l, #0x0a
	ld	a, #0x09
	call	_psg_write
	pop	bc
00110$:
;src/psg.c:621: if (h == R_) {
	ld	a, -5 (ix)
;src/psg.c:622: g_harm_note = R_;
	or	a,a
	jr	nz, 00118$
	ld	(#_g_harm_note), a
;src/psg.c:623: if (g_sfx_id == SFX_NONE) psg_write(10, 0);
	ld	a, (_g_sfx_id+0)
	or	a, a
	jp	nz, 00136$
	push	bc
	ld	l, #0x00
	ld	a, #0x0a
	call	_psg_write
	pop	bc
	jp	00136$
00118$:
;src/psg.c:624: } else if (h != H_) {
	ld	a, -5 (ix)
	dec	a
	jp	z, 00136$
;src/psg.c:625: g_harm_note = h;
	ld	a, -5 (ix)
	ld	(#_g_harm_note), a
;src/psg.c:626: if (g_sfx_id == SFX_NONE) {
	ld	a, (_g_sfx_id+0)
	or	a, a
	jp	nz, 00136$
;src/psg.c:627: uint16_t p = NOTE_P[h];
	ld	de, #_NOTE_P+0
	ld	l, -5 (ix)
	ld	h, #0x00
	add	hl, hl
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
;src/psg.c:628: psg_write(4, (uint8_t)(p & 0xFF));
	ld	l, e
	push	bc
	push	de
	ld	a, #0x04
	call	_psg_write
	pop	de
	pop	bc
;src/psg.c:629: psg_write(5, (uint8_t)((p >> 8) & 0x0F));
	ld	a, d
	and	a, #0x0f
	push	bc
	ld	l, a
	ld	a, #0x05
	call	_psg_write
;src/psg.c:630: psg_write(10, 9);
	ld	l, #0x09
	ld	a, #0x0a
	call	_psg_write
	pop	bc
	jr	00136$
00135$:
;src/psg.c:634: if (m != H_ && g_mel_note != R_ && g_bgm_tick > 3 && (g_bgm_tick & 1) == 0) {
	bit	0, e
	jr	nz, 00123$
	ld	a, (_g_mel_note+0)
	or	a, a
	jr	z, 00123$
	ld	a, #0x03
	ld	hl, #_g_bgm_tick
	sub	a, (hl)
	jr	nc, 00123$
	ld	a, (_g_bgm_tick+0)
	rrca
	jr	c, 00123$
;src/psg.c:635: uint8_t v = (uint8_t)(13 - ((g_bgm_tick - 3) >> 1));
	ld	a, (_g_bgm_tick)
	ld	d, #0x00
	add	a, #0xfd
	ld	e, a
	ld	a, d
	adc	a, #0xff
	sra	a
	rr	e
	ld	a, #0x0d
	sub	a, e
;src/psg.c:636: if (v < 9) v = 9;
	cp	a, #0x09
	jr	nc, 00121$
	ld	a, #0x09
00121$:
;src/psg.c:637: psg_write(8, v);
	push	bc
	ld	l, a
	ld	a, #0x08
	call	_psg_write
	pop	bc
00123$:
;src/psg.c:639: if (b != H_ && g_bas_note != R_ && g_bgm_tick == (tr->step_len >> 1)) {
	bit	0, -3 (ix)
	jr	nz, 00128$
	ld	a, (_g_bas_note+0)
	or	a, a
	jr	z, 00128$
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	e, (hl)
	srl	e
	ld	a, (_g_bgm_tick)
	sub	a, e
	jr	nz, 00128$
;src/psg.c:640: psg_write(9, 7);
	push	bc
	ld	l, #0x07
	ld	a, #0x09
	call	_psg_write
	pop	bc
00128$:
;src/psg.c:642: if (g_sfx_id == SFX_NONE && g_harm_note == R_) {
	ld	a, (_g_sfx_id+0)
	or	a, a
	jr	nz, 00136$
	ld	a, (_g_harm_note+0)
	or	a, a
	jr	nz, 00136$
;src/psg.c:643: psg_write(10, 0);
	push	bc
	ld	l, #0x00
	ld	a, #0x0a
	call	_psg_write
	pop	bc
00136$:
;src/psg.c:647: g_bgm_tick++;
	ld	hl, #_g_bgm_tick
	inc	(hl)
;src/psg.c:648: if (g_bgm_tick >= tr->step_len) {
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	a, (_g_bgm_tick+0)
	sub	a, (hl)
	jr	c, 00145$
;src/psg.c:649: g_bgm_tick = 0;
	xor	a, a
	ld	(#_g_bgm_tick), a
;src/psg.c:650: g_bgm_step++;
	ld	hl, #_g_bgm_step
	inc	(hl)
;src/psg.c:651: if (g_bgm_step >= tr->len) g_bgm_step = 0;
	inc	bc
	ld	a, (bc)
	ld	c, a
	ld	a, (_g_bgm_step+0)
	sub	a, c
	jr	c, 00145$
	ld	(hl), #0x00
	jr	00145$
00144$:
;src/psg.c:654: psg_write(8, 0);
	ld	l, #0x00
	ld	a, #0x08
	call	_psg_write
;src/psg.c:655: psg_write(9, 0);
	ld	l, #0x00
	ld	a, #0x09
	call	_psg_write
;src/psg.c:656: if (g_sfx_id == SFX_NONE) psg_write(10, 0);
	ld	a, (_g_sfx_id+0)
	or	a, a
	jr	nz, 00145$
	ld	l, a
	ld	a, #0x0a
	call	_psg_write
00145$:
;src/psg.c:659: mixer = PSG_MIXER_BASE | 0x38;
	ld	l, #0xb8
;src/psg.c:660: if (ch_c_noise) {
	ld	a, -6 (ix)
	or	a, a
	jr	z, 00149$
;src/psg.c:661: mixer &= (uint8_t)~0x20;
	ld	l, #0x98
00149$:
;src/psg.c:663: psg_write(7, mixer);
	ld	a, #0x07
	call	_psg_write
;src/psg.c:664: }
	ld	sp, ix
	pop	ix
	ret
	.area _CODE
	.area _INITIALIZER
__xinit__g_bgm_on:
	.db #0x01	; 1
__xinit__g_bgm_id:
	.db #0x00	; 0
__xinit__g_bgm_step:
	.db #0x00	; 0
__xinit__g_bgm_tick:
	.db #0x00	; 0
__xinit__g_sfx_id:
	.db #0x00	; 0
__xinit__g_sfx_tick:
	.db #0x00	; 0
__xinit__g_mel_note:
	.db #0x00	; 0
__xinit__g_harm_note:
	.db #0x00	; 0
__xinit__g_bas_note:
	.db #0x00	; 0
	.area _CABS (ABS)
