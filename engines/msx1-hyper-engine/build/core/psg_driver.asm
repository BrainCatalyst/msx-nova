;--------------------------------------------------------
; File Created by SDCC : free open source ISO C Compiler
; Version 4.6.0 #16555 (Mac OS X ppc)
;--------------------------------------------------------
	.module psg_driver
	
	.optsdcc -mz80 sdcccall(1)
;--------------------------------------------------------
; Public variables in this module
;--------------------------------------------------------
	.globl _BGM_G4_A
	.globl _BGM_G3_A
	.globl _BGM_G2_A
	.globl _BGM_G1_C
	.globl _BGM_G1_B
	.globl _BGM_G1_A
	.globl _BGM_LAUNCHER_A
	.globl _psg_work
	.globl _psg_write_reg
	.globl _psg_init
	.globl _psg_play_bgm
	.globl _psg_stop_bgm
	.globl _psg_play_sfx
	.globl _psg_tick_60hz
;--------------------------------------------------------
; special function registers
;--------------------------------------------------------
_PSG_SEL	=	0x00a0
_PSG_WR	=	0x00a1
;--------------------------------------------------------
; ram data
;--------------------------------------------------------
	.area _DATA
_psg_work	=	0xc780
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
;src/core/psg_driver.c:10: void psg_write_reg(uint8_t reg, uint8_t val) {
;	---------------------------------
; Function psg_write_reg
; ---------------------------------
_psg_write_reg::
	out	(_PSG_SEL), a
	ld	a, l
	out	(_PSG_WR), a
;src/core/psg_driver.c:13: PSG_WR = val;
;src/core/psg_driver.c:18: }
	ret
;src/core/psg_driver.c:37: void psg_init(void) {
;	---------------------------------
; Function psg_init
; ---------------------------------
_psg_init::
;src/core/psg_driver.c:39: for (i = 0; i < 3; i++) {
	ld	c, #0x00
00102$:
;src/core/psg_driver.c:40: psg_work.bgm_ptr[i] = 0;
	ld	hl, #_psg_work+0
	ld	a, c
	add	a, a
	ld	e, a
	ld	d, #0x00
	add	hl, de
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/core/psg_driver.c:41: psg_work.bgm_loop[i] = 0;
	ld	hl, #_psg_work+6
	ld	d, #0x00
	add	hl, de
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/core/psg_driver.c:42: psg_work.ch_timer[i] = 0;
	ld	hl, #_psg_work+12
	ld	a, c
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	(hl), #0x00
;src/core/psg_driver.c:43: psg_work.ch_len[i] = 8;
	ld	hl, #_psg_work+15
	ld	b, #0x00
	add	hl, bc
	ld	(hl), #0x08
;src/core/psg_driver.c:44: psg_work.ch_env[i] = 0;
	ld	hl, #_psg_work+18
	ld	a, c
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	(hl), #0x00
;src/core/psg_driver.c:45: psg_work.ch_env_pos[i] = 0;
	ld	hl, #_psg_work+21
	ld	a, c
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	(hl), #0x00
;src/core/psg_driver.c:46: psg_work.ch_period[i] = 0;
	ld	hl, #_psg_work+24
	ld	d, #0x00
	add	hl, de
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/core/psg_driver.c:39: for (i = 0; i < 3; i++) {
	inc	c
	ld	a, c
	sub	a, #0x03
	jr	c, 00102$
;src/core/psg_driver.c:48: psg_work.sfx_ch_b_timer = 0;
	ld	hl, #_psg_work+30
	ld	(hl), #0x00
;src/core/psg_driver.c:49: psg_work.sfx_ch_c_timer = 0;
	ld	hl, #_psg_work+31
	ld	(hl), #0x00
;src/core/psg_driver.c:50: psg_work.sfx_b_id = SFX_NONE;
	ld	hl, #_psg_work+32
	ld	(hl), #0x00
;src/core/psg_driver.c:51: psg_work.sfx_c_id = SFX_NONE;
	ld	hl, #_psg_work+33
	ld	(hl), #0x00
;src/core/psg_driver.c:53: psg_work.mixer_shadow = 0xB8; /* Tone A,B,C ON; Noise OFF; PortA in, PortB out */
	ld	hl, #_psg_work+34
	ld	(hl), #0xb8
;src/core/psg_driver.c:54: psg_work.bgm_playing = 0;
	ld	hl, #_psg_work+35
	ld	(hl), #0x00
;src/core/psg_driver.c:56: psg_write_reg(7, psg_work.mixer_shadow);
	ld	hl, #_psg_work+34
	ld	l, (hl)
	ld	a, #0x07
	call	_psg_write_reg
;src/core/psg_driver.c:57: psg_write_reg(8, 0);
	ld	l, #0x00
	ld	a, #0x08
	call	_psg_write_reg
;src/core/psg_driver.c:58: psg_write_reg(9, 0);
	ld	l, #0x00
	ld	a, #0x09
	call	_psg_write_reg
;src/core/psg_driver.c:59: psg_write_reg(10, 0);
	ld	l, #0x00
	ld	a, #0x0a
;src/core/psg_driver.c:60: }
	jp	_psg_write_reg
_PSG_NOTE_PERIOD:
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
_PSG_ENV_TABLE:
	.db #0x0d	; 13
	.db #0x0c	; 12
	.db #0x0b	; 11
	.db #0x0a	; 10
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x07	; 7
	.db #0x06	; 6
	.db #0x0e	; 14
	.db #0x0c	; 12
	.db #0x0a	; 10
	.db #0x08	; 8
	.db #0x06	; 6
	.db #0x04	; 4
	.db #0x02	; 2
	.db #0x00	; 0
	.db #0x0b	; 11
	.db #0x0b	; 11
	.db #0x0a	; 10
	.db #0x0a	; 10
	.db #0x09	; 9
	.db #0x09	; 9
	.db #0x08	; 8
	.db #0x08	; 8
	.db #0x0e	; 14
	.db #0x0a	; 10
	.db #0x06	; 6
	.db #0x03	; 3
	.db #0x01	; 1
	.db #0x00	; 0
	.db #0x00	; 0
	.db #0x00	; 0
;src/core/psg_driver.c:62: void psg_play_bgm(const uint8_t *ch_a, const uint8_t *ch_b, const uint8_t *ch_c) {
;	---------------------------------
; Function psg_play_bgm
; ---------------------------------
_psg_play_bgm::
	push	ix
	ld	ix,	#0
	add	ix, sp
;src/core/psg_driver.c:64: psg_work.bgm_ptr[0] = ch_a;
	ld	(_psg_work), hl
;src/core/psg_driver.c:65: psg_work.bgm_ptr[1] = ch_b;
	ld	((_psg_work + 2)), de
;src/core/psg_driver.c:66: psg_work.bgm_ptr[2] = ch_c;
	ld	hl, #(_psg_work + 4)
	ld	a, 4 (ix)
	ld	(hl), a
	inc	hl
	ld	a, 5 (ix)
	ld	(hl), a
;src/core/psg_driver.c:67: for (i = 0; i < 3; i++) {
	ld	c, #0x00
00102$:
;src/core/psg_driver.c:68: psg_work.bgm_loop[i] = psg_work.bgm_ptr[i];
	ld	a, c
	add	a, a
	ld	b, a
	add	a,#<((_psg_work + 6))
	ld	e, a
	ld	a, #>((_psg_work + 6))
	adc	a, #0x00
	ld	d, a
	ld	a, #<(_psg_work)
	add	a, b
	ld	l, a
	ld	a, #>(_psg_work)
	adc	a, #0x00
	ld	h, a
	ld	a, (hl)
	inc	hl
	ld	b, (hl)
	ld	(de), a
	inc	de
	ld	a, b
	ld	(de), a
;src/core/psg_driver.c:69: psg_work.ch_timer[i] = 1;
	ld	l, c
	ld	h, #0x00
	ld	de, #(_psg_work + 12)
	add	hl, de
	ld	(hl), #0x01
;src/core/psg_driver.c:70: psg_work.ch_len[i] = 8;
	ld	l, c
	ld	h, #0x00
	ld	de, #(_psg_work + 15)
	add	hl, de
	ld	(hl), #0x08
;src/core/psg_driver.c:71: psg_work.ch_env[i] = (i == 1) ? 2 : 0;
	ld	l, c
	ld	h, #0x00
	ld	de, #(_psg_work + 18)
	add	hl, de
	ld	a, c
	dec	a
	ld	a, #0x02
	jr	z, 00107$
	xor	a, a
00107$:
	ld	(hl), a
;src/core/psg_driver.c:72: psg_work.ch_env_pos[i] = 0;
	ld	hl, #(_psg_work + 21)
	ld	b, #0x00
	add	hl, bc
	ld	(hl), #0x00
;src/core/psg_driver.c:67: for (i = 0; i < 3; i++) {
	inc	c
	ld	a, c
	sub	a, #0x03
	jr	c, 00102$
;src/core/psg_driver.c:74: psg_work.bgm_playing = 1;
	ld	hl, #_psg_work+35
	ld	(hl), #0x01
;src/core/psg_driver.c:75: }
	pop	ix
	pop	hl
	pop	af
	jp	(hl)
;src/core/psg_driver.c:77: void psg_stop_bgm(void) {
;	---------------------------------
; Function psg_stop_bgm
; ---------------------------------
_psg_stop_bgm::
;src/core/psg_driver.c:78: psg_work.bgm_playing = 0;
	ld	hl, #_psg_work+35
	ld	(hl), #0x00
;src/core/psg_driver.c:79: psg_write_reg(8, 0);
	ld	l, #0x00
	ld	a, #0x08
	call	_psg_write_reg
;src/core/psg_driver.c:80: psg_write_reg(9, 0);
	ld	l, #0x00
	ld	a, #0x09
	call	_psg_write_reg
;src/core/psg_driver.c:81: psg_write_reg(10, 0);
	ld	l, #0x00
	ld	a, #0x0a
;src/core/psg_driver.c:82: }
	jp	_psg_write_reg
;src/core/psg_driver.c:84: void psg_play_sfx(SfxId sfx) {
;	---------------------------------
; Function psg_play_sfx
; ---------------------------------
_psg_play_sfx::
	ld	c, a
;src/core/psg_driver.c:85: switch (sfx) {
	ld	a, #0x0a
	sub	a, c
	ret	c
	ld	e, c
	ld	d, #0x00
	ld	hl, #00147$
	add	hl, de
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, e
	jp	(hl)
00147$:
	.dw	00113$
	.dw	00106$
	.dw	00106$
	.dw	00110$
	.dw	00110$
	.dw	00106$
	.dw	00106$
	.dw	00110$
	.dw	00110$
	.dw	00106$
	.dw	00106$
;src/core/psg_driver.c:91: case SFX_MENU_OK:
00106$:
;src/core/psg_driver.c:92: psg_work.sfx_b_id = (uint8_t)sfx;
	ld	hl, #(_psg_work + 32)
	ld	(hl), c
;src/core/psg_driver.c:93: psg_work.sfx_ch_b_timer = (sfx == SFX_POWERUP) ? 24 : 12;
	ld	a, c
	sub	a, #0x05
	ld	a, #0x18
	jr	z, 00116$
	ld	a, #0x0c
00116$:
	ld	(#(_psg_work + 30)), a
;src/core/psg_driver.c:94: break;
	ret
;src/core/psg_driver.c:98: case SFX_WARP:
00110$:
;src/core/psg_driver.c:99: psg_work.sfx_c_id = (uint8_t)sfx;
	ld	hl, #(_psg_work + 33)
	ld	(hl), c
;src/core/psg_driver.c:100: psg_work.sfx_ch_c_timer = (sfx == SFX_EXPLODE || sfx == SFX_WARP) ? 24 : 10;
	ld	a, c
	cp	a, #0x07
	jr	z, 00120$
	sub	a, #0x08
	jr	nz, 00117$
00120$:
	ld	a, #0x18
	jr	00118$
00117$:
	ld	a, #0x0a
00118$:
	ld	(#(_psg_work + 31)), a
;src/core/psg_driver.c:104: }
00113$:
;src/core/psg_driver.c:105: }
	ret
;src/core/psg_driver.c:107: static void psg_step_bgm_channel(uint8_t ch) {
;	---------------------------------
; Function psg_step_bgm_channel
; ---------------------------------
_psg_step_bgm_channel:
	call	___sdcc_enter_ix
	ld	hl, #-5
	add	hl, sp
	ld	sp, hl
	ld	c, a
;src/core/psg_driver.c:108: const uint8_t *p = psg_work.bgm_ptr[ch];
	ld	de, #_psg_work+0
	ld	a, c
	add	a, a
	ld	-5 (ix), a
	ld	l, a
	ld	h, #0x00
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
;src/core/psg_driver.c:109: if (!p) return;
	ld	a, d
	or	a, e
	jp	z, 00141$
;src/core/psg_driver.c:111: if (psg_work.ch_timer[ch] > 1) {
	ld	hl, #_psg_work+12
	ld	a, c
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	a, (hl)
	cp	a, #0x02
	jr	c, 00139$
;src/core/psg_driver.c:112: psg_work.ch_timer[ch]--;
	ld	hl, #(_psg_work + 12)
	ld	b, #0x00
	add	hl, bc
	dec	(hl)
	ld	c, (hl)
;src/core/psg_driver.c:113: return;
	jp	00141$
;src/core/psg_driver.c:116: while (1) {
00139$:
;src/core/psg_driver.c:117: uint8_t cmd = *p++;
	ld	a, (de)
	ld	b, a
	inc	de
;src/core/psg_driver.c:118: if (cmd <= 0x5FU) {
	ld	a, #0x5f
	sub	a, b
	jp	c, 00136$
;src/core/psg_driver.c:119: uint16_t per = (cmd < 60) ? PSG_NOTE_PERIOD[cmd] : 200;
	ld	a, b
	sub	a, #0x3c
	jr	nc, 00143$
	ld	l, b
	ld	h, #0x00
	add	hl, hl
	ld	a, #<(_PSG_NOTE_PERIOD)
	add	a, l
	ld	l, a
	ld	a, #>(_PSG_NOTE_PERIOD)
	adc	a, h
	ld	h, a
	ld	a, (hl)
	inc	hl
	ld	b, (hl)
	jr	00144$
00143$:
	ld	a, #0xc8
	ld	b, #0x00
00144$:
	ld	-4 (ix), a
	ld	-3 (ix), b
;src/core/psg_driver.c:120: psg_work.ch_period[ch] = per;
	ld	a, #<((_psg_work + 24))
	add	a, -5 (ix)
	ld	l, a
	ld	a, #>((_psg_work + 24))
	adc	a, #0x00
	ld	h, a
	ld	a, -4 (ix)
	ld	(hl), a
	inc	hl
	ld	a, -3 (ix)
	ld	(hl), a
;src/core/psg_driver.c:121: psg_work.ch_timer[ch] = psg_work.ch_len[ch];
	ld	a, #<((_psg_work + 12))
	add	a, c
	ld	-2 (ix), a
	ld	a, #>((_psg_work + 12))
	adc	a, #0x00
	ld	-1 (ix), a
	ld	hl, #(_psg_work + 15)
	ld	b, #0x00
	add	hl, bc
	ld	a, (hl)
	ld	l, -2 (ix)
	ld	h, -1 (ix)
	ld	(hl), a
;src/core/psg_driver.c:122: psg_work.ch_env_pos[ch] = 0;
	ld	hl, #(_psg_work + 21)
	ld	b, #0x00
	add	hl, bc
	ld	(hl), #0x00
;src/core/psg_driver.c:123: psg_work.bgm_ptr[ch] = p;
	ld	a, #<(_psg_work)
	add	a, -5 (ix)
	ld	l, a
	ld	a, #>(_psg_work)
	adc	a, #0x00
	ld	h, a
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/core/psg_driver.c:124: if (ch == 0 || (ch == 1 && psg_work.sfx_ch_b_timer == 0)) {
	ld	a, c
	or	a, a
	jr	z, 00105$
	ld	a, c
	dec	a
	jp	nz, 00141$
	ld	a, (#(_psg_work + 30) + 0)
	or	a, a
	jp	nz, 00141$
00105$:
;src/core/psg_driver.c:125: psg_write_reg((uint8_t)(ch * 2), (uint8_t)(per & 0xFFU));
	ld	l, -4 (ix)
	push	bc
	ld	a, -5 (ix)
	call	_psg_write_reg
	pop	bc
;src/core/psg_driver.c:126: psg_write_reg((uint8_t)(ch * 2 + 1), (uint8_t)((per >> 8) & 0x0FU));
	ld	a, -3 (ix)
	and	a, #0x0f
	ld	l, a
	ld	a, c
	add	a, a
	inc	a
	call	_psg_write_reg
;src/core/psg_driver.c:128: break;
	jp	00141$
00136$:
;src/core/psg_driver.c:129: } else if (cmd >= 0x60U && cmd <= 0x6FU) {
	ld	a, #0x6f
	sub	a, b
	jr	c, 00132$
;src/core/psg_driver.c:130: psg_work.ch_period[ch] = 0;
	ld	a, #<((_psg_work + 24))
	add	a, -5 (ix)
	ld	l, a
	ld	a, #>((_psg_work + 24))
	adc	a, #0x00
	ld	h, a
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/core/psg_driver.c:131: psg_work.ch_timer[ch] = psg_work.ch_len[ch];
	ld	hl, #_psg_work+12
	ld	b, #0x00
	add	hl, bc
	ld	a, #<((_psg_work + 15))
	add	a, c
	ld	c, a
	ld	a, #>((_psg_work + 15))
	adc	a, #0x00
	ld	b, a
	ld	a, (bc)
	ld	(hl), a
;src/core/psg_driver.c:132: psg_work.bgm_ptr[ch] = p;
	ld	bc, #_psg_work+0
	ld	l, -5 (ix)
	ld	h, #0x00
	add	hl, bc
	ld	(hl), e
	inc	hl
	ld	(hl), d
;src/core/psg_driver.c:133: break;
	jp	00141$
00132$:
;src/core/psg_driver.c:134: } else if (cmd >= 0x80U && cmd <= 0x9FU) {
	ld	a, b
	sub	a, #0x80
	jr	c, 00128$
	ld	a, #0x9f
	sub	a, b
	jr	c, 00128$
;src/core/psg_driver.c:135: psg_work.ch_len[ch] = (uint8_t)(((cmd & 0x1FU) + 1) << 1);
	ld	a, #<((_psg_work + 15))
	add	a, c
	ld	l, a
	ld	a, #>((_psg_work + 15))
	adc	a, #0x00
	ld	h, a
	ld	a, b
	and	a, #0x1f
	inc	a
	add	a, a
	ld	(hl), a
	jp	00139$
00128$:
;src/core/psg_driver.c:136: } else if (cmd >= 0xA0U && cmd <= 0xAFU) {
	ld	a, b
	sub	a, #0xa0
	jr	c, 00124$
	ld	a, #0xaf
	sub	a, b
	jr	c, 00124$
;src/core/psg_driver.c:137: psg_work.ch_env[ch] = (uint8_t)(cmd & 0x03U);
	ld	a, #<((_psg_work + 18))
	add	a, c
	ld	l, a
	ld	a, #>((_psg_work + 18))
	adc	a, #0x00
	ld	h, a
	ld	a, b
	and	a, #0x03
	ld	(hl), a
	jp	00139$
00124$:
;src/core/psg_driver.c:138: } else if (cmd == PSG_CMD_NOISE_MIX) {
	ld	a, b
	sub	a, #0xb0
	jr	nz, 00121$
;src/core/psg_driver.c:139: uint8_t mix = *p++;
	ld	a, (de)
	ld	b, a
	inc	de
;src/core/psg_driver.c:140: psg_work.mixer_shadow = (uint8_t)((psg_work.mixer_shadow & 0xC0U) | (mix & 0x3FU));
	ld	a, (#(_psg_work + 34) + 0)
	and	a, #0xc0
	ld	l, a
	ld	a, b
	and	a, #0x3f
	or	a, l
	ld	(#(_psg_work + 34)), a
;src/core/psg_driver.c:141: if (psg_work.sfx_ch_c_timer == 0) {
	ld	hl, #_psg_work+31
	ld	b, (hl)
	ld	a, b
	or	a, a
	jp	nz, 00139$
;src/core/psg_driver.c:142: psg_write_reg(7, psg_work.mixer_shadow);
	ld	a, (#(_psg_work + 34) + 0)
	push	bc
	push	de
	ld	l, a
	ld	a, #0x07
	call	_psg_write_reg
	pop	de
	pop	bc
	jp	00139$
00121$:
;src/core/psg_driver.c:144: } else if (cmd == PSG_CMD_LOOP_MARK) {
	ld	a, b
	sub	a, #0xfe
	jr	nz, 00118$
;src/core/psg_driver.c:145: psg_work.bgm_loop[ch] = p;
	ld	hl, #_psg_work+6
	ld	a, -5 (ix)
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	ld	(hl), e
	inc	hl
	ld	(hl), d
	jp	00139$
00118$:
;src/core/psg_driver.c:146: } else if (cmd == PSG_CMD_LOOP_END) {
	inc	b
	jp	nz, 00139$
;src/core/psg_driver.c:147: if (psg_work.bgm_loop[ch] && psg_work.bgm_loop[ch] != p - 1) {
	ld	a, #<((_psg_work + 6))
	add	a, -5 (ix)
	ld	l, a
	ld	a, #>((_psg_work + 6))
	adc	a, #0x00
	ld	h, a
	ld	a, (hl)
	inc	hl
	or	a, (hl)
	jr	z, 00112$
	ld	hl, #_psg_work+6
	ld	a, -5 (ix)
	add	a, l
	ld	l, a
	ld	a, #0x00
	adc	a, h
	ld	h, a
	dec	de
	ld	a, (hl)
	inc	hl
	ld	h, (hl)
	ld	l, a
	xor	a, a
	sbc	hl, de
	jr	z, 00112$
;src/core/psg_driver.c:148: p = psg_work.bgm_loop[ch];
	ld	de, #_psg_work+6
	ld	l, -5 (ix)
	ld	h, #0x00
	add	hl, de
	ld	e, (hl)
	inc	hl
	ld	d, (hl)
	jp	00139$
00112$:
;src/core/psg_driver.c:150: psg_work.bgm_ptr[ch] = 0;
	ld	bc, #_psg_work+0
	ld	l, -5 (ix)
	ld	h, #0x00
	add	hl, bc
	xor	a, a
	ld	(hl), a
	inc	hl
	ld	(hl), a
;src/core/psg_driver.c:151: break;
00141$:
;src/core/psg_driver.c:155: }
	ld	sp, ix
	pop	ix
	ret
;src/core/psg_driver.c:157: void psg_tick_60hz(void) {
;	---------------------------------
; Function psg_tick_60hz
; ---------------------------------
_psg_tick_60hz::
	call	___sdcc_enter_ix
	push	af
	push	af
;src/core/psg_driver.c:160: if (psg_work.bgm_playing) {
	ld	a, (#(_psg_work + 35) + 0)
	or	a, a
	jp	z, 00120$
;src/core/psg_driver.c:161: for (ch = 0; ch < 3; ch++) {
	ld	c, #0x00
00144$:
;src/core/psg_driver.c:162: psg_step_bgm_channel(ch);
	push	bc
	ld	a, c
	call	_psg_step_bgm_channel
	pop	bc
;src/core/psg_driver.c:163: if (psg_work.ch_period[ch] == 0) {
	ld	de, #_psg_work+24
	ld	a, c
	add	a, a
	ld	l, a
	ld	h, #0x00
	add	hl, de
	ld	a, (hl)
	inc	hl
;src/core/psg_driver.c:164: if (ch == 0) psg_write_reg(8, 0);
	or	a, (hl)
	jr	nz, 00116$
	or	a, c
	jr	nz, 00145$
	push	bc
	ld	l, #0x00
	ld	a, #0x08
	call	_psg_write_reg
	pop	bc
	jr	00145$
00116$:
;src/core/psg_driver.c:166: uint8_t ep = psg_work.ch_env_pos[ch];
	ld	de, #_psg_work+21
	ld	l, c
	ld	h, #0x00
	add	hl, de
	ld	b, (hl)
;src/core/psg_driver.c:167: uint8_t vol = PSG_ENV_TABLE[psg_work.ch_env[ch] & 3][ep & 7];
	ld	de, #_psg_work+18
	ld	l, c
	ld	h, #0x00
	add	hl, de
	ld	a, (hl)
	and	a, #0x03
	ld	l, a
	ld	h, #0x00
	add	hl, hl
	add	hl, hl
	add	hl, hl
	ld	de, #_PSG_ENV_TABLE
	add	hl, de
	ld	a, b
	and	a, #0x07
	ld	e, a
	ld	d, #0x00
	add	hl, de
	ld	e, (hl)
;src/core/psg_driver.c:168: if (ep < 7) psg_work.ch_env_pos[ch]++;
	ld	a, b
	sub	a, #0x07
	jr	nc, 00104$
	ld	hl, #_psg_work+21
	ld	b, #0x00
	add	hl, bc
	inc	(hl)
	ld	a, (hl)
00104$:
;src/core/psg_driver.c:169: if (ch == 0) {
	ld	a, c
	or	a, a
	jr	nz, 00113$
;src/core/psg_driver.c:170: psg_write_reg(8, vol);
	push	bc
	ld	l, e
	ld	a, #0x08
	call	_psg_write_reg
	pop	bc
	jr	00145$
00113$:
;src/core/psg_driver.c:171: } else if (ch == 1 && psg_work.sfx_ch_b_timer == 0) {
	ld	a, c
	dec	a
	jr	nz, 00109$
	ld	a, (#(_psg_work + 30) + 0)
	or	a, a
	jr	nz, 00109$
;src/core/psg_driver.c:172: psg_write_reg(9, vol);
	push	bc
	ld	l, e
	ld	a, #0x09
	call	_psg_write_reg
	pop	bc
	jr	00145$
00109$:
;src/core/psg_driver.c:173: } else if (ch == 2 && psg_work.sfx_ch_c_timer == 0) {
	ld	a, c
	sub	a, #0x02
	jr	nz, 00145$
	ld	a, (#(_psg_work + 31) + 0)
	or	a, a
	jr	nz, 00145$
;src/core/psg_driver.c:174: psg_write_reg(10, vol);
	push	bc
	ld	l, e
	ld	a, #0x0a
	call	_psg_write_reg
	pop	bc
00145$:
;src/core/psg_driver.c:161: for (ch = 0; ch < 3; ch++) {
	inc	c
	ld	a, c
	sub	a, #0x03
	jp	c, 00144$
00120$:
;src/core/psg_driver.c:181: if (psg_work.sfx_ch_b_timer > 0) {
	ld	a, (#_psg_work+30)
	or	a, a
	jp	z, 00139$
;src/core/psg_driver.c:182: uint8_t t = psg_work.sfx_ch_b_timer;
	ld	bc, #_psg_work+30
	ld	a, (bc)
	ld	-1 (ix), a
;src/core/psg_driver.c:184: if (psg_work.sfx_b_id == SFX_JUMP) {
	ld	hl, #_psg_work+32
	ld	c, (hl)
	dec	c
	jr	nz, 00134$
;src/core/psg_driver.c:185: per = (uint16_t)(120 + t * 14);
	ld	c, -1 (ix)
	ld	b, #0x00
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	add	hl, hl
	add	hl, bc
	add	hl, hl
	ld	-2 (ix), l
	ld	-1 (ix), h
	ld	a, -2 (ix)
	ld	-4 (ix), a
	ld	a, -1 (ix)
	ld	-3 (ix), a
	ld	de, #0x0078
	pop	hl
	push	hl
	add	hl, de
	ld	-2 (ix), l
	ld	-1 (ix), h
	jp	00135$
00134$:
;src/core/psg_driver.c:186: } else if (psg_work.sfx_b_id == SFX_COIN) {
	ld	a, (#(_psg_work + 32) + 0)
	cp	a, #0x02
	jr	nz, 00131$
;src/core/psg_driver.c:187: per = (t > 8) ? 113 : 85;
	ld	a, #0x08
	sub	a, -1 (ix)
	jr	nc, 00148$
	ld	a, #0x71
	jr	00149$
00148$:
	ld	a, #0x55
00149$:
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
	jr	00135$
00131$:
;src/core/psg_driver.c:188: } else if (psg_work.sfx_b_id == SFX_SHOT) {
	ld	a, (#(_psg_work + 32) + 0)
	cp	a, #0x06
	jr	nz, 00128$
;src/core/psg_driver.c:189: per = (uint16_t)(90 + (12 - t) * 18);
	ld	c, -1 (ix)
	ld	a, #0x0c
	sub	a, c
	ld	c, a
	sbc	a, a
	ld	b, a
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, hl
	add	hl, hl
	add	hl, bc
	add	hl, hl
	ld	bc, #0x005a
	add	hl, bc
	ld	-2 (ix), l
	ld	-1 (ix), h
	jr	00135$
00128$:
;src/core/psg_driver.c:190: } else if (psg_work.sfx_b_id == SFX_POWERUP) {
	ld	a, (#(_psg_work + 32) + 0)
	cp	a, #0x05
	jr	nz, 00125$
;src/core/psg_driver.c:191: per = (uint16_t)(240 - (24 - t) * 6);
	ld	c, -1 (ix)
	ld	a, #0x18
	sub	a, c
	ld	c, a
	sbc	a, a
	ld	b, a
	ld	l, c
	ld	h, b
	add	hl, hl
	add	hl, bc
	add	hl, hl
	ld	a, #0xf0
	sub	a, l
	ld	c, a
	sbc	a, a
	sub	a, h
	ld	-2 (ix), c
	ld	-1 (ix), a
	jr	00135$
00125$:
;src/core/psg_driver.c:192: } else if (psg_work.sfx_b_id == SFX_MENU_OK) {
	ld	a, (#(_psg_work + 32) + 0)
	cp	a, #0x0a
	jr	nz, 00122$
;src/core/psg_driver.c:193: per = (t > 6) ? 143 : 107;
	ld	a, #0x06
	sub	a, -1 (ix)
	jr	nc, 00150$
	ld	a, #0x8f
	jr	00151$
00150$:
	ld	a, #0x6b
00151$:
	ld	-2 (ix), a
	ld	-1 (ix), #0x00
	jr	00135$
00122$:
;src/core/psg_driver.c:195: per = 160;
	ld	-2 (ix), #0xa0
	ld	-1 (ix), #0
00135$:
;src/core/psg_driver.c:197: psg_write_reg(2, (uint8_t)(per & 0xFFU));
	ld	l, -2 (ix)
	ld	a, #0x02
	call	_psg_write_reg
;src/core/psg_driver.c:198: psg_write_reg(3, (uint8_t)((per >> 8) & 0x0FU));
	ld	a, -1 (ix)
	and	a, #0x0f
	ld	l, a
	ld	a, #0x03
	call	_psg_write_reg
;src/core/psg_driver.c:199: psg_write_reg(9, 14);
	ld	l, #0x0e
	ld	a, #0x09
	call	_psg_write_reg
;src/core/psg_driver.c:200: psg_work.sfx_ch_b_timer--;
	ld	hl, #_psg_work+30
	dec	(hl)
	ld	c, (hl)
;src/core/psg_driver.c:201: if (psg_work.sfx_ch_b_timer == 0) {
	ld	a, (#(_psg_work + 30) + 0)
	or	a, a
	jr	nz, 00139$
;src/core/psg_driver.c:203: uint16_t bp = psg_work.ch_period[1];
	ld	bc, (#(_psg_work + 26) + 0)
;src/core/psg_driver.c:204: psg_write_reg(2, (uint8_t)(bp & 0xFFU));
	ld	l, c
	push	bc
	ld	a, #0x02
	call	_psg_write_reg
	pop	bc
;src/core/psg_driver.c:205: psg_write_reg(3, (uint8_t)((bp >> 8) & 0x0FU));
	ld	a, b
	and	a, #0x0f
	push	bc
	ld	l, a
	ld	a, #0x03
	call	_psg_write_reg
	pop	bc
;src/core/psg_driver.c:206: psg_write_reg(9, bp ? 9 : 0);
	ld	a, b
	or	a, c
	ld	l, #0x09
	jr	nz, 00153$
	ld	l, #0x00
00153$:
	ld	a, #0x09
	call	_psg_write_reg
00139$:
;src/core/psg_driver.c:211: if (psg_work.sfx_ch_c_timer > 0) {
	ld	a, (#_psg_work+31)
	or	a, a
	jr	z, 00146$
;src/core/psg_driver.c:212: psg_write_reg(6, (psg_work.sfx_c_id == SFX_EXPLODE) ? 0x1F : 0x0E);
	ld	a, (#(_psg_work + 33) + 0)
	cp	a, #0x07
	ld	l, #0x1f
	jr	z, 00155$
	ld	l, #0x0e
00155$:
	ld	a, #0x06
	call	_psg_write_reg
;src/core/psg_driver.c:213: psg_write_reg(7, (uint8_t)((psg_work.mixer_shadow & 0xC0U) | 0x18U)); /* Noise C ON */
	ld	a, (#(_psg_work + 34) + 0)
	and	a, #0xc0
	or	a, #0x18
	ld	l, a
	ld	a, #0x07
	call	_psg_write_reg
;src/core/psg_driver.c:214: psg_write_reg(10, (psg_work.sfx_ch_c_timer > 12) ? 15 : psg_work.sfx_ch_c_timer);
	ld	a, (#(_psg_work + 31) + 0)
	cp	a, #0x0d
	jr	c, 00156$
	ld	l, #0x0f
	jr	00157$
00156$:
	ld	hl, #_psg_work+31
	ld	l, (hl)
00157$:
	ld	a, #0x0a
	call	_psg_write_reg
;src/core/psg_driver.c:215: psg_work.sfx_ch_c_timer--;
	ld	hl, #_psg_work+31
	dec	(hl)
	ld	c, (hl)
;src/core/psg_driver.c:216: if (psg_work.sfx_ch_c_timer == 0) {
	ld	a, (#(_psg_work + 31) + 0)
	or	a, a
	jr	nz, 00146$
;src/core/psg_driver.c:217: psg_write_reg(7, psg_work.mixer_shadow);
	ld	hl, #_psg_work+34
	ld	l, (hl)
	ld	a, #0x07
	call	_psg_write_reg
;src/core/psg_driver.c:218: psg_write_reg(10, 0);
	ld	l, #0x00
	ld	a, #0x0a
	call	_psg_write_reg
00146$:
;src/core/psg_driver.c:221: }
	ld	sp, ix
	pop	ix
	ret
	.area _CODE
_BGM_LAUNCHER_A:
	.db #0xa1	; 161
	.db #0x85	; 133
	.db #0xfe	; 254
	.db #0x18	; 24
	.db #0x1c	; 28
	.db #0x1f	; 31
	.db #0x24	; 36
	.db #0x1f	; 31
	.db #0x1c	; 28
	.db #0x18	; 24
	.db #0x60	; 96
	.db #0x1a	; 26
	.db #0x1d	; 29
	.db #0x21	; 33
	.db #0x26	; 38
	.db #0x21	; 33
	.db #0x1d	; 29
	.db #0x1a	; 26
	.db #0x60	; 96
	.db #0xff	; 255
_BGM_G1_A:
	.db #0xa1	; 161
	.db #0x83	; 131
	.db #0xfe	; 254
	.db #0x28	; 40
	.db #0x28	; 40
	.db #0x60	; 96
	.db #0x28	; 40
	.db #0x60	; 96
	.db #0x24	; 36
	.db #0x28	; 40
	.db #0x60	; 96
	.db #0x2b	; 43
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x1f	; 31
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x24	; 36
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x1f	; 31
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x1c	; 28
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x21	; 33
	.db #0x60	; 96
	.db #0x23	; 35
	.db #0x60	; 96
	.db #0x22	; 34
	.db #0x21	; 33
	.db #0x60	; 96
	.db #0xff	; 255
_BGM_G1_B:
	.db #0xa2	; 162
	.db #0x83	; 131
	.db #0xfe	; 254
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x60	; 96
	.db #0x0e	; 14
	.db #0x60	; 96
	.db #0x0e	; 14
	.db #0x0e	; 14
	.db #0x60	; 96
	.db #0x13	; 19
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x07	; 7
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x0c	; 12
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x07	; 7
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x04	; 4
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0x09	; 9
	.db #0x60	; 96
	.db #0x0b	; 11
	.db #0x60	; 96
	.db #0x0a	; 10
	.db #0x09	; 9
	.db #0x60	; 96
	.db #0xff	; 255
_BGM_G1_C:
	.db #0xa3	; 163
	.db #0x87	; 135
	.db #0xfe	; 254
	.db #0x60	; 96
	.db #0x60	; 96
	.db #0xff	; 255
_BGM_G2_A:
	.db #0xa0	; 160
	.db #0x83	; 131
	.db #0xfe	; 254
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x28	; 40
	.db #0x2b	; 43
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x21	; 33
	.db #0x24	; 36
	.db #0x28	; 40
	.db #0x2b	; 43
	.db #0x30	; 48	'0'
	.db #0x2b	; 43
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x60	; 96
	.db #0xff	; 255
_BGM_G3_A:
	.db #0xa0	; 160
	.db #0x82	; 130
	.db #0xfe	; 254
	.db #0x18	; 24
	.db #0x18	; 24
	.db #0x1b	; 27
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x1d	; 29
	.db #0x1b	; 27
	.db #0x18	; 24
	.db #0x16	; 22
	.db #0x18	; 24
	.db #0x1b	; 27
	.db #0x1d	; 29
	.db #0x1f	; 31
	.db #0x22	; 34
	.db #0x24	; 36
	.db #0x1f	; 31
	.db #0xff	; 255
_BGM_G4_A:
	.db #0xa1	; 161
	.db #0x83	; 131
	.db #0xfe	; 254
	.db #0x24	; 36
	.db #0x28	; 40
	.db #0x2b	; 43
	.db #0x28	; 40
	.db #0x2d	; 45
	.db #0x2b	; 43
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x26	; 38
	.db #0x28	; 40
	.db #0x2b	; 43
	.db #0x28	; 40
	.db #0x26	; 38
	.db #0x24	; 36
	.db #0x60	; 96
	.db #0xff	; 255
	.area _INITIALIZER
	.area _CABS (ABS)
