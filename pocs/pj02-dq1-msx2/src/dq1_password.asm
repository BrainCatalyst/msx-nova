; =============================================================================
; dq1_password.asm - FC / MSX Compatible 120-bit "Fukkatsu no Jumon" (Bank 5)
;   - Real-time 20-char encoder (King dialogue)
;   - Interactive 64-kana 20-char entry UI (16x4 grid, SPACE=type, X=backspace,
;     ESC=cancel, F1=auto-fill famous FC password "ふるいけや...")
;   - Exact CRC-16-CCITT (poly 0x1021) verification & Hero state restoration
; =============================================================================

PwCalcCrc8:
    ld hl, 0
    ld de, RamPwBytes + 1
    ld b, 14
.byte_lp:
    ld a, (de)
    inc de
    xor h
    ld h, a
    push bc
    ld b, 8
.bit_lp:
    add hl, hl
    jr nc, .no_xor
    ld a, h
    xor 0x10
    ld h, a
    ld a, l
    xor 0x21
    ld l, a
.no_xor:
    djnz .bit_lp
    pop bc
    djnz .byte_lp
    ld a, l
    ret

PwEncodeCurrentState:
    ld hl, RamPwBytes
    ld b, 15
.clr:
    ld (hl), 0
    inc hl
    djnz .clr

    ld hl, (VarExp)
    ld a, l
    ld (RamPwBytes + 1), a
    ld a, h
    ld (RamPwBytes + 12), a

    ld hl, (VarGold)
    ld a, l
    ld (RamPwBytes + 4), a
    ld a, h
    ld (RamPwBytes + 9), a

    ; Name "ろと  "
    ld a, 0x3F
    ld (RamPwBytes + 2), a
    ld a, 0xD0
    ld (RamPwBytes + 5), a
    ld a, 0x3F
    ld (RamPwBytes + 7), a
    ld a, 0x3A
    ld (RamPwBytes + 13), a

    ld a, (VarWpnId)
    and 0x07
    rlca
    rlca
    rlca
    rlca
    rlca
    ld b, a
    ld a, (VarArmId)
    and 0x07
    rlca
    rlca
    or b
    ld b, a
    ld a, (VarShdId)
    and 0x03
    or b
    ld (RamPwBytes + 8), a

    ld a, (VarKeys)
    cp 7
    jr c, .k_ok
    ld a, 6
.k_ok:
    rlca
    rlca
    rlca
    rlca
    and 0xF0
    ld b, a
    ld a, (VarHerbs)
    cp 7
    jr c, .h_ok
    ld a, 6
.h_ok:
    or b
    ld (RamPwBytes + 10), a

    ld a, (VarTorches)
    or a
    jr z, .no_t
    ld a, 1
    ld (RamPwBytes + 14), a
.no_t:

    call PwCalcCrc8
    ld (RamPwBytes + 0), a

    ld ix, RamPwBytes
    ld iy, RamPwCodes
    ld b, 5
.blk_lp:
    ld a, (ix + 0)
    and 0x3F
    ld (iy + 0), a

    ld a, (ix + 0)
    rlca
    rlca
    and 0x03
    ld c, a
    ld a, (ix + 1)
    and 0x0F
    rlca
    rlca
    or c
    ld (iy + 1), a

    ld a, (ix + 1)
    rrca
    rrca
    rrca
    rrca
    and 0x0F
    ld c, a
    ld a, (ix + 2)
    and 0x03
    rlca
    rlca
    rlca
    rlca
    or c
    ld (iy + 2), a

    ld a, (ix + 2)
    rrca
    rrca
    and 0x3F
    ld (iy + 3), a

    inc ix
    inc ix
    inc ix
    inc iy
    inc iy
    inc iy
    inc iy
    djnz .blk_lp

    ld hl, RamPwCodes
    ld b, 20
    ld c, 0
.scr_lp:
    ld a, (hl)
    add a, 4
    add a, c
    and 0x3F
    ld (hl), a
    ld c, a
    inc hl
    djnz .scr_lp

    ld a, 1
    ld (VarHasLastPw), a
    ret

PwDecodeBuffer:
    ld de, RamPwTmp
    ld b, 20
    ld c, 0
.unscr:
    ld a, (hl)
    push af
    sub 4
    sub c
    and 0x3F
    ld (de), a
    pop af
    ld c, a
    inc hl
    inc de
    djnz .unscr

    ld ix, RamPwTmp
    ld iy, RamPwBytes
    ld b, 5
.rec_lp:
    ld a, (ix + 1)
    and 0x03
    rrca
    rrca
    or (ix + 0)
    ld (iy + 0), a

    ld a, (ix + 1)
    rrca
    rrca
    and 0x0F
    ld c, a
    ld a, (ix + 2)
    and 0x0F
    rlca
    rlca
    rlca
    rlca
    or c
    ld (iy + 1), a

    ld a, (ix + 2)
    rrca
    rrca
    rrca
    rrca
    and 0x03
    ld c, a
    ld a, (ix + 3)
    rlca
    rlca
    and 0xFC
    or c
    ld (iy + 2), a

    inc ix
    inc ix
    inc ix
    inc ix
    inc iy
    inc iy
    inc iy
    djnz .rec_lp

    call PwCalcCrc8
    ld b, a
    ld a, (RamPwBytes + 0)
    cp b
    jr z, .crc_ok
    xor a
    ret

.crc_ok:
    ld a, (RamPwBytes + 1)
    ld l, a
    ld a, (RamPwBytes + 12)
    ld h, a
    ld (VarExp), hl

    ld a, (RamPwBytes + 4)
    ld l, a
    ld a, (RamPwBytes + 9)
    ld h, a
    ld (VarGold), hl

    ld a, (RamPwBytes + 8)
    ld c, a
    and 0x03
    ld (VarShdId), a
    ld a, c
    rrca
    rrca
    and 0x07
    ld (VarArmId), a
    ld a, c
    rlca
    rlca
    rlca
    and 0x07
    ld (VarWpnId), a

    ld a, (RamPwBytes + 10)
    ld c, a
    and 0x0F
    ld (VarHerbs), a
    ld a, c
    rrca
    rrca
    rrca
    rrca
    and 0x0F
    ld (VarKeys), a

    ld a, 1
    ld (VarLv), a
    ld hl, PwExpCurve
    ld b, 14
.lv_lp:
    ld e, (hl)
    inc hl
    ld d, (hl)
    inc hl
    push hl
    ld hl, (VarExp)
    or a
    sbc hl, de
    pop hl
    jr c, .lv_dn
    ld a, (VarLv)
    inc a
    ld (VarLv), a
    djnz .lv_lp
.lv_dn:
    ld a, (VarLv)
    dec a
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    push hl
    add hl, hl
    ld de, 15
    add hl, de
    ld (VarMaxHp), hl
    ld (VarHp), hl
    pop hl
    ld de, 6
    add hl, de
    ld (VarMaxMp), hl
    ld (VarMp), hl
    call RecalcHeroStats
    ld a, 1
    ret

PwExpCurve:
    dw 7, 23, 47, 110, 220, 450, 800, 1300, 2000, 2900, 4000, 5500, 7500, 10000

; -----------------------------------------------------------------------------
; PwShowKingPassword: Format & display 20-char password in 10x10 font!
; -----------------------------------------------------------------------------
PwShowKingPassword:
    call PwEncodeCurrentState
    ld hl, RamPwCodes
    ld de, RamPwDispStr
    ld b, 5
    call .copy_kana
    ld a, ' '
    ld (de), a
    inc de
    ld b, 7
    call .copy_kana
    ld a, ' '
    ld (de), a
    inc de
    ld b, 5
    call .copy_kana
    ld a, ' '
    ld (de), a
    inc de
    ld b, 3
    call .copy_kana
    xor a
    ld (de), a

    call UiClearMsgBoth
    ld hl, StrKingPw1
    ld b, 6
    ld c, 160
    xor a
    call UiPrintStr10Both
    ld hl, StrKingPw2
    ld b, 6
    ld c, 172
    xor a
    call UiPrintStr10Both
    ld hl, RamPwDispStr
    ld b, 6
    ld c, 185
    ld a, 1
    call UiPrintStr10Both
    ld hl, StrKingPw3
    ld b, 6
    ld c, 198
    xor a
    call UiPrintStr10Both
    ld a, 5
    call SoundPlaySfx
    ret

.copy_kana:
    push bc
    ld a, (hl)
    inc hl
    push hl
    ld hl, PwCharToFont
    ld c, a
    ld b, 0
    add hl, bc
    ld a, (hl)
    ld (de), a
    inc de
    pop hl
    pop bc
    djnz .copy_kana
    ret

; -----------------------------------------------------------------------------
; PwLoadScreen: Interactive 64-Kana 20-Character Fukkatsu no Jumon Entry UI!
;   - Arrow keys: move cursor in 16x4 kana grid (64 chars)
;   - SPACE: enter selected kana (auto-decodes on 20th char!)
;   - X: backspace 1 char
;   - ESC: cancel back to Title
;   - F1: auto-fill & decode famous FC password ("ふるいけや...")
; -----------------------------------------------------------------------------
PwLoadScreen:
    xor a
    ld (VarPwLen), a
    ld (VarPwCursor), a

.full_redraw:
    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld (RamVdpCmd + 2), hl
    ld hl, 256
    ld (RamVdpCmd + 4), hl
    ld hl, 512
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV

    ld hl, StrPwInHdr
    ld b, 16
    ld c, 10
    ld a, 1
    call UiPrintStr10Both

    ld hl, StrPwHelp1
    ld b, 6
    ld c, 172
    xor a
    call UiPrintStrBoth
    ld hl, StrPwHelp2
    ld b, 6
    ld c, 186
    xor a
    call UiPrintStrBoth

.ui_lp:
    call .draw_input_box
    call .draw_kana_grid
    call .wait_rel

.key_wait:
    call WaitVSync
    call SoundUpdate

    ; ESC -> cancel
    in a, (0xAA)
    and 0xF0
    or 7
    out (0xAA), a
    in a, (0xA9)
    bit 2, a
    jp z, .cancel

    ; X -> backspace
    in a, (0xAA)
    and 0xF0
    or 5
    out (0xAA), a
    in a, (0xA9)
    bit 5, a
    jr z, .do_bs

    ; F1 -> load famous FC password preset immediately!
    call ReadInputRow6
    bit 5, a
    jr nz, .do_preset

    call ReadInputRow8
    or a
    jr z, .key_wait
    bit 0, a
    jr nz, .do_type
    bit 4, a
    jr nz, .mv_l
    bit 7, a
    jr nz, .mv_r
    bit 5, a
    jr nz, .mv_u
    bit 6, a
    jr nz, .mv_d
    jr .key_wait

.mv_l:
    ld a, (VarPwCursor)
    dec a
    and 0x3F
    jr .upd_cur
.mv_r:
    ld a, (VarPwCursor)
    inc a
    and 0x3F
    jr .upd_cur
.mv_u:
    ld a, (VarPwCursor)
    sub 16
    and 0x3F
    jr .upd_cur
.mv_d:
    ld a, (VarPwCursor)
    add a, 16
    and 0x3F
.upd_cur:
    ld (VarPwCursor), a
    ld a, 1
    call SoundPlaySfx
    jp .ui_lp

.do_bs:
    ld a, (VarPwLen)
    or a
    jp z, .key_wait
    dec a
    ld (VarPwLen), a
    ld a, 2
    call SoundPlaySfx
    jp .ui_lp

.do_type:
    ld a, (VarPwLen)
    ld e, a
    ld d, 0
    ld hl, RamPwCodes
    add hl, de
    ld a, (VarPwCursor)
    ld (hl), a
    ld a, (VarPwLen)
    inc a
    ld (VarPwLen), a
    ld a, 3
    call SoundPlaySfx
    cp 20
    jp c, .ui_lp
    ; 20 chars entered -> verify CRC!
    ld hl, RamPwCodes
    jr .verify_hl

.do_preset:
    ld hl, PwFamousPreset
    ld de, RamPwCodes
    ld bc, 20
    ldir
    ld a, 20
    ld (VarPwLen), a
    call .draw_input_box
    ld hl, RamPwCodes

.verify_hl:
    call .wait_rel
    call PwDecodeBuffer
    or a
    jr z, .pw_err
    ld a, 5
    call SoundPlaySfx
    ld hl, StrPwOk1
    ld b, 12
    ld c, 146
    ld a, 1
    call UiPrintStr10Both
    ld b, 45
.w_ok:
    push bc
    call WaitVSync
    call SoundUpdate
    pop bc
    djnz .w_ok
    ld a, 1
    ret

.pw_err:
    ld a, 2
    call SoundPlaySfx
    ld hl, StrPwErr1
    ld b, 12
    ld c, 146
    ld a, 1
    call UiPrintStr10Both
    ld b, 45
.w_er:
    push bc
    call WaitVSync
    call SoundUpdate
    pop bc
    djnz .w_er
    ; Backspace 1 char so player can fix typo cleanly
    ld a, 19
    ld (VarPwLen), a
    jp .full_redraw

.cancel:
    call .wait_rel
    xor a
    ret

; Draw current 20-char password slots (2 lines of 10 chars at Y=30, Y=44)
.draw_input_box:
    ld d, 0
.in_lp:
    push de
    ld a, d
    cp 10
    jr c, .in_r0
    sub 10
    ld c, 44
    jr .in_x
.in_r0:
    ld c, 30
.in_x:
    ; X = 20 + col * 18
    ld e, a
    add a, a
    add a, a
    add a, a
    add a, a                ; *16
    add a, e
    add a, e                ; *18
    add a, 20
    ld b, a

    pop de
    push de
    ld a, (VarPwLen)
    cp d
    jr z, .in_blank
    jr c, .in_blank
    ; Show entered kana in Gold
    ld l, d
    ld h, 0
    ld de, RamPwCodes
    add hl, de
    ld a, (hl)
    ld l, a
    ld h, 0
    ld de, PwCharToFont
    add hl, de
    ld a, (hl)
    push af
    ld a, 1
    ld (VarCurTextColor), a
    pop af
    call UiDrawChar10Both
    jr .in_nx
.in_blank:
    xor a
    ld (VarCurTextColor), a
    ld a, '-'
    call UiDrawChar10Both
.in_nx:
    pop de
    inc d
    ld a, d
    cp 20
    jr nz, .in_lp
    ret

; Draw 64-kana grid (16 cols x 4 rows at Y=68, 84, 100, 116; X=16 + col*14)
.draw_kana_grid:
    ld d, 0
.kg_lp:
    push de
    ld a, d
    and 0x0F                ; col 0..15
    ld e, a
    add a, a                ; *2
    ld c, a
    add a, a                ; *4
    add a, a                ; *8
    add a, a                ; *16
    sub c                   ; *14
    add a, 16
    ld b, a

    ld a, d
    rrca
    rrca
    rrca
    rrca
    and 0x03                ; row 0..3
    add a, a
    add a, a
    add a, a
    add a, a                ; *16
    add a, 68
    ld c, a

    ; Selected char in Gold, others in White
    ld a, (VarPwCursor)
    cp d
    ld a, 1
    jr z, .kg_c
    xor a
.kg_c:
    ld (VarCurTextColor), a
    ld l, d
    ld h, 0
    ld de, PwCharToFont
    add hl, de
    ld a, (hl)
    call UiDrawChar10Both
    pop de
    inc d
    ld a, d
    cp 64
    jr nz, .kg_lp
    ret

.wait_rel:
    call WaitVSync
    call SoundUpdate
    call ReadInputRow8
    and 0xF1
    jr nz, .wait_rel
    in a, (0xAA)
    and 0xF0
    or 5
    out (0xAA), a
    in a, (0xA9)
    bit 5, a
    jr z, .wait_rel
    ret

    INCLUDE "assets/dq1_pw_tables.inc"
    INCLUDE "assets/dq1_pw_strings.inc"
