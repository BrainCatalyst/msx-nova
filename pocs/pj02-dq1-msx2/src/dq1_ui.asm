; =============================================================================
; dq1_ui.asm - Hybrid 10x10 (Messages/Menus/Title) + 8x8 (Right Status Panel)
;   MSX2 SCREEN 5 Drop-Shadow Japanese Font Renderer
;   VRAM Allocation (zero overlap):
;     Page 2 Y=692..755 : 8x8 White Font (256 glyphs, 32/row x 8 rows)
;     Page 3 Y=768..857 : 10x10 White Font (225 glyphs, 25/row x 9 rows)
;     Page 3 Y=858..947 : 10x10 Gold Font  (225 glyphs, 25/row x 9 rows)
;     Page 3 Y=948..1011: 8x8 Gold Font  (256 glyphs, 32/row x 8 rows)
; =============================================================================

; -----------------------------------------------------------------------------
; UiUploadFontJp: Upload BOTH 8x8 (Status) and 10x10 (Messages/Menus) fonts!
; -----------------------------------------------------------------------------
UiUploadFontJp:
    ; 1) 8x8 Font (from Bank 2)
    ld a, 2
    ld (0x7000), a
    ld c, 3                 ; White -> Page 2 Y=692
    ld de, 692
    call .upload_8x8
    ld c, 4                 ; Gold  -> Page 3 Y=948
    ld de, 948
    call .upload_8x8

    ; 2) 10x10 Font (from Bank 12)
    ld a, 12
    ld (0x7800), a
    ld c, 3                 ; White -> Page 3 Y=768
    ld de, 768
    call .upload_10x10
    ld c, 4                 ; Gold  -> Page 3 Y=858
    ld de, 858
    jp .upload_10x10

; --- 8x8 1bpp -> 4bpp with 1px drop shadow (Color 2) ---
.upload_8x8:
    ld a, c
    ld (VarFontColor), a
    ld (VarFontBaseY), de
    xor a
.ch8_lp:
    push af
    ld c, a
    and 0x1F
    add a, a
    add a, a
    ld (VarFontXByte), a
    ld a, c
    rlca
    rlca
    rlca
    and 0x07
    add a, a
    add a, a
    add a, a
    ld e, a
    ld d, 0
    ld hl, (VarFontBaseY)
    add hl, de
    ex de, hl               ; DE = start Y
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    ld bc, FontData
    add hl, bc
    ex de, hl               ; HL = start Y, DE = src

    xor a
    ld (VarPrevFontRow), a
    ld b, 8
.ln8_lp:
    push bc
    push de
    push hl
    ld bc, 512
    or a
    sbc hl, bc
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld a, (VarFontXByte)
    ld c, a
    ld b, 0
    add hl, bc
    ld a, 1
    call VdpSetWriteAddr
    pop hl
    pop de

    ld a, (de)
    inc de
    ld c, a
    ld a, (VarPrevFontRow)
    srl a
    ld b, a
    ld a, c
    ld (VarPrevFontRow), a
    srl a
    or b
    ld (VarFontShadow), a

    push de
    call .two_pix_sh
    out (VDP_DATA), a
    call .two_pix_sh
    out (VDP_DATA), a
    call .two_pix_sh
    out (VDP_DATA), a
    call .two_pix_sh
    out (VDP_DATA), a
    pop de

    inc hl
    pop bc
    djnz .ln8_lp
    pop af
    inc a
    jr nz, .ch8_lp
    ret

; --- 10x10 1bpp (225 glyphs x 20B) -> 4bpp with 1px drop shadow (Color 2) ---
.upload_10x10:
    ld a, c
    ld (VarFontColor), a
    ld (VarFontBaseY), de
    ld hl, Font10Data
    ld (VarFont10Src), hl

    xor a                   ; glyph idx 0..224
.ch10_lp:
    push af
    ; row = idx / 25, col = idx % 25
    ld c, 0
.div25:
    cp 25
    jr c, .got_rc10
    sub 25
    inc c
    jr .div25
.got_rc10:
    ; A = col (0..24) -> X_byte = col * 5 (10px = 5 bytes)
    ld e, a
    add a, a
    add a, a
    add a, e
    ld (VarFontXByte), a
    ; Y = VarFontBaseY + row * 10
    ld a, c
    add a, a                ; *2
    ld e, a
    add a, a                ; *4
    add a, a                ; *8
    add a, e                ; *10
    ld e, a
    ld d, 0
    ld hl, (VarFontBaseY)
    add hl, de              ; HL = start Y in Page 3

    xor a
    ld (VarPrev10Hi), a
    ld (VarPrev10Lo), a

    ld b, 10                ; 10 rows per glyph
.ln10_lp:
    push bc
    push hl
    ld bc, 512
    or a
    sbc hl, bc
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld a, (VarFontXByte)
    ld c, a
    ld b, 0
    add hl, bc
    ld a, 1
    call VdpSetWriteAddr
    pop hl

    ; Read 16-bit row (bits 15..6 = 10 pixels) from VarFont10Src
    push hl
    ld hl, (VarFont10Src)
    ld d, (hl)              ; D = curHi (pixels 0..7)
    inc hl
    ld e, (hl)              ; E = curLo (pixels 8..9 in bits 7..6)
    inc hl
    ld (VarFont10Src), hl

    ; Compute 10-bit shadow = (prev >> 1) | (cur >> 1)
    ; High byte shadow (pixels 0..7)
    ld a, (VarPrev10Hi)
    srl a
    ld b, a
    ld a, d
    srl a
    or b
    ld (VarFontShadow), a   ; shadowHi

    ; Low byte shadow (pixels 8..9): bit7 = (prevHi.bit0 | curHi.bit0), bit6 = (prevLo.bit7 | curLo.bit7)
    ld a, (VarPrev10Hi)
    rrca                    ; old bit0 -> carry
    ld a, (VarPrev10Lo)
    rra                     ; bit7 = prevHi.b0, bit6 = prevLo.b7
    ld b, a
    ld a, d
    rrca
    ld a, e
    rra
    or b
    ld (VarFontShadowLo), a

    ; Save current row as prev
    ld a, d
    ld (VarPrev10Hi), a
    ld a, e
    ld (VarPrev10Lo), a

    ; Output 8 pixels (4 bytes) from D & VarFontShadow
    ld c, d
    push de
    call .two_pix_sh
    out (VDP_DATA), a
    call .two_pix_sh
    out (VDP_DATA), a
    call .two_pix_sh
    out (VDP_DATA), a
    call .two_pix_sh
    out (VDP_DATA), a
    pop de
    ; Output last 2 pixels (1 byte) from E & VarFontShadowLo
    ld c, e
    ld a, (VarFontShadowLo)
    ld (VarFontShadow), a
    call .two_pix_sh
    out (VDP_DATA), a

    pop hl
    inc hl
    pop bc
    djnz .ln10_lp

    pop af
    inc a
    cp 225
    jp nz, .ch10_lp
    ret

; Pack 2 pixels cleanly without drop shadow (FG = VarFontColor, BG = Color 1)
.two_pix_sh:
    ld a, (VarFontColor)
    ld b, a
    rlc c
    jr c, .p0_fg
    ld a, 0x10
    jr .p1
.p0_fg:
    ld a, b
    rlca
    rlca
    rlca
    rlca
    and 0xF0
.p1:
    rlc c
    jr c, .p1_fg
    or 0x01
    ret
.p1_fg:
    or b
    ret

; -----------------------------------------------------------------------------
; 8x8 Draw Routines (Right Status Panel: White Y=692 Page 2, Gold Y=948 Page 3)
; -----------------------------------------------------------------------------
UiDrawCharBoth:
    push de
    push af
    push bc
    ld l, c
    ld h, 0
    call .draw8
    pop bc
    pop af
    push bc
    ld l, c
    ld h, 1
    call .draw8
    pop bc
    pop de
    ret

.draw8:
    push hl
    push bc
    ld c, a
    and 0x1F
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    ld (RamVdpCmd + 0), hl

    ld a, c
    rlca
    rlca
    rlca
    and 0x07
    add a, a
    add a, a
    add a, a
    ld l, a
    ld h, 0
    ld a, (VarCurTextColor)
    or a
    ld de, 692              ; White 8x8 on Page 2
    jr z, .y8_ok
    ld de, 948              ; Gold 8x8 on Page 3
.y8_ok:
    add hl, de
    ld (RamVdpCmd + 2), hl
    pop bc
    pop de
    ld l, b
    ld h, 0
    ld (RamVdpCmd + 4), hl
    ld (RamVdpCmd + 6), de
    ld hl, 8
    ld (RamVdpCmd + 8), hl
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

UiPrintStrBoth:
    ld (VarCurTextColor), a
    ld a, 2
    ld (0x7000), a
.lp:
    ld a, (hl)
    or a
    ret z
    push hl
    push bc
    call UiDrawCharBoth
    pop bc
    pop hl
    inc hl
    ld a, b
    add a, 8
    ld b, a
    jr .lp

; -----------------------------------------------------------------------------
; 10x10 Draw Routines (Messages/Menus/Title/Ending: White Y=768, Gold Y=858)
; -----------------------------------------------------------------------------
UiDrawChar10Both:
    push de
    push af
    push bc
    ld l, c
    ld h, 0
    call .draw10
    pop bc
    pop af
    push bc
    ld l, c
    ld h, 1
    call .draw10
    pop bc
    pop de
    ret

.draw10:
    push hl                 ; DY
    push bc                 ; B=DX
    ; Lookup glyph index 0..224 from Font10MapTbl in Bank 12
    ld c, a
    ld a, 12
    ld (0x7800), a
    ld hl, Font10MapTbl
    ld e, c
    ld d, 0
    add hl, de
    ld a, (hl)              ; A = idx (0..224)

    ; row = idx / 25, col = idx % 25
    ld c, 0
.d25:
    cp 25
    jr c, .g25
    sub 25
    inc c
    jr .d25
.g25:
    ; SX = col * 10
    ld l, a
    ld h, 0
    add hl, hl              ; *2
    ld d, h
    ld e, l
    add hl, hl              ; *4
    add hl, hl              ; *8
    add hl, de              ; *10
    ld (RamVdpCmd + 0), hl

    ; SY = (768 or 858) + row * 10
    ld a, c
    add a, a
    ld e, a
    add a, a
    add a, a
    add a, e                ; row * 10
    ld l, a
    ld h, 0
    ld a, (VarCurTextColor)
    or a
    ld de, 768
    jr z, .y10_ok
    ld de, 858
.y10_ok:
    add hl, de
    ld (RamVdpCmd + 2), hl
    pop bc
    pop de
    ld l, b
    ld h, 0
    ld (RamVdpCmd + 4), hl
    ld (RamVdpCmd + 6), de
    ld hl, 10
    ld (RamVdpCmd + 8), hl
    ld (RamVdpCmd + 10), hl
    jp VdpHMMM_Buf

UiPrintStr10Both:
    ld (VarCurTextColor), a
    ld a, 2
    ld (0x7000), a
.lp10:
    ld a, (hl)
    or a
    ret z
    ; Safety clip at right window edge (X <= 242)
    ld a, b
    cp 243
    ret nc
    ld a, (hl)
    push hl
    push bc
    call UiDrawChar10Both
    pop bc
    pop hl
    inc hl
    ld a, b
    add a, 10
    ld b, a
    jr .lp10

; Print 10x10 message line with speed delay (Bottom Message Box!)
UiPrintMsgLine:
    xor a
    ld (VarCurTextColor), a
    ld a, 2
    ld (0x7000), a
.ml_lp:
    ld a, (hl)
    or a
    ret z
    ld a, b
    cp 243
    ret nc
    ld a, (hl)
    push hl
    push bc
    call UiDrawChar10Both
    ld a, (VarMsgSpeed)
    cp 3
    jr nc, .ml_nd
    ld b, 4
    or a
    jr z, .ml_w
    ld b, 2
    dec a
    jr z, .ml_w
    ld b, 1
.ml_w:
    push bc
    call WaitVSync
    call SoundUpdate
    pop bc
    djnz .ml_w
.ml_nd:
    pop bc
    pop hl
    inc hl
    ld a, b
    add a, 10
    ld b, a
    jr .ml_lp

; -----------------------------------------------------------------------------
; Frames, Clear & 4-Line 10x10 Message Box
; -----------------------------------------------------------------------------
UiDrawFramesBoth:
    ld bc, 0
    call .draw_page
    ld bc, 256
    jp .draw_page

.draw_page:
    ld hl, 168
    ld (RamVdpCmd + 0), hl
    ld h, b
    ld l, c
    ld (RamVdpCmd + 2), hl
    ld hl, 88
    ld (RamVdpCmd + 4), hl
    ld hl, 156
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV

    ld a, 0x33
    ld (RamVdpCmd + 8), a
    ld hl, 168
    ld (RamVdpCmd + 0), hl
    ld h, b
    ld l, c
    ld (RamVdpCmd + 2), hl
    ld hl, 88
    ld (RamVdpCmd + 4), hl
    ld hl, 1
    ld (RamVdpCmd + 6), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 155
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld h, b
    ld l, c
    ld (RamVdpCmd + 2), hl
    ld hl, 2
    ld (RamVdpCmd + 4), hl
    ld hl, 156
    ld (RamVdpCmd + 6), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 254
    ld (RamVdpCmd + 0), hl
    ld hl, RamVdpCmd
    call VdpHMMV

    ld a, 0x22
    ld (RamVdpCmd + 8), a
    ld hl, 172
    ld (RamVdpCmd + 0), hl
    ld hl, 80
    ld (RamVdpCmd + 4), hl
    ld hl, 1
    ld (RamVdpCmd + 6), hl
    ld hl, 24
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 92
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 128
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV

    ld hl, 0
    ld (RamVdpCmd + 0), hl
    ld hl, 156
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, 256
    ld (RamVdpCmd + 4), hl
    ld hl, 56
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV

    ld a, 0x33
    ld (RamVdpCmd + 8), a
    ld hl, 1
    ld (RamVdpCmd + 6), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 211
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 156
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, 2
    ld (RamVdpCmd + 4), hl
    ld hl, 56
    ld (RamVdpCmd + 6), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 254
    ld (RamVdpCmd + 0), hl
    ld hl, RamVdpCmd
    jp VdpHMMV

UiClearMsgBoth:
    ld bc, 0
    call .clr
    ld bc, 256
.clr:
    ld hl, 4
    ld (RamVdpCmd + 0), hl
    ld hl, 159
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, 248
    ld (RamVdpCmd + 4), hl
    ld hl, 50
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    jp VdpHMMV

UiShowMessage4:
    push hl
    call UiClearMsgBoth
    pop hl
    ld c, 160               ; 4 lines at Y=160, 172, 184, 196 (10px tall + 2px gap!)
    ld b, 4
.m_lp:
    push bc
    ld e, (hl)
    inc hl
    ld d, (hl)
    inc hl
    push hl
    ld a, d
    or e
    jr z, .m_sk
    ex de, hl
    ld b, 6
    call UiPrintMsgLine
.m_sk:
    pop hl
    pop bc
    ld a, c
    add a, 12
    ld c, a
    djnz .m_lp
    ret

; -----------------------------------------------------------------------------
; Right Status Panel (stays crisp 8x8 for high information density!)
; -----------------------------------------------------------------------------
UiDrawStatusAll:
    call UiUpdateAreaHeader

    ld hl, StrHeroName
    ld b, 172
    ld c, 28
    ld a, 1
    call UiPrintStrBoth

    ld hl, StrLblHp
    ld b, 172
    ld c, 40
    ld a, 1
    call UiPrintStrBoth

    ld hl, StrLblMp
    ld b, 172
    ld c, 52
    ld a, 1
    call UiPrintStrBoth

    ld hl, StrLblGold
    ld b, 172
    ld c, 64
    ld a, 1
    call UiPrintStrBoth

    ld hl, StrLblExp
    ld b, 172
    ld c, 76
    ld a, 1
    call UiPrintStrBoth

    ld hl, StrLblKey
    ld b, 172
    ld c, 96
    ld a, 1
    call UiPrintStrBoth

    ld hl, StrLblHerb
    ld b, 172
    ld c, 106
    ld a, 1
    call UiPrintStrBoth

    ld hl, StrLblTorch
    ld b, 172
    ld c, 116
    ld a, 1
    call UiPrintStrBoth

    jp UiUpdateDynamicStats

UiUpdateAreaHeader:
    ld bc, 0
    call .clr_h
    ld bc, 256
    call .clr_h

    ld a, (VarCurrentMap)
    add a, a
    add a, a
    ld e, a
    ld d, 0
    ld hl, AreaHeaderTbl
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    inc hl
    push hl
    ex de, hl
    ld b, 172
    ld c, 4
    ld a, 1
    call UiPrintStrBoth
    pop hl
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    ld b, 172
    ld c, 14
    xor a
    jp UiPrintStrBoth

.clr_h:
    ld hl, 172
    ld (RamVdpCmd + 0), hl
    ld hl, 3
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, 80
    ld (RamVdpCmd + 4), hl
    ld hl, 20
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    jp VdpHMMV

AreaHeaderTbl:
    dw StrArea0A, StrArea0B_2F
    dw StrArea1A, StrArea1B
    dw StrArea2A, StrArea2B
    dw StrArea3A, StrArea3B
    dw StrArea4A, StrArea4B
    dw StrArea5A, StrArea5B
    dw StrArea6A, StrArea6B
    dw StrArea7A, StrArea7B
    dw StrArea8A, StrArea8B
    dw StrArea9A, StrArea9B
    dw StrArea10A, StrArea10B
    dw StrArea11A, StrArea11B
    dw StrArea0A, StrArea0B
    dw StrArea0A, StrArea0B_B1

UiUpdateDynamicStats:
    ld a, (VarLv)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 236
    ld c, 28
    xor a
    call UiPrintStrBoth

    ld hl, (VarHp)
    ld de, BufHpStr
    call UiFmt3
    ld a, '/'
    ld (de), a
    inc de
    ld hl, (VarMaxHp)
    call UiFmt3
    xor a
    ld (de), a
    ld hl, BufHpStr
    ld b, 196
    ld c, 40
    xor a
    call UiPrintStrBoth

    ld hl, (VarMp)
    ld de, BufMpStr
    call UiFmt3
    ld a, '/'
    ld (de), a
    inc de
    ld hl, (VarMaxMp)
    call UiFmt3
    xor a
    ld (de), a
    ld hl, BufMpStr
    ld b, 196
    ld c, 52
    xor a
    call UiPrintStrBoth

    ld hl, (VarGold)
    ld de, Buf6Str
    call UiFmt5
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 204
    ld c, 64
    xor a
    call UiPrintStrBoth

    ld hl, (VarExp)
    ld de, Buf6Str
    call UiFmt5
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 204
    ld c, 76
    xor a
    call UiPrintStrBoth

    ld a, (VarKeys)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 220
    ld c, 96
    xor a
    call UiPrintStrBoth

    ld a, (VarHerbs)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 220
    ld c, 106
    xor a
    call UiPrintStrBoth

    ld a, (VarTorches)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 220
    ld c, 116
    xor a
    call UiPrintStrBoth

    jp UiUpdateFooterRow

UiUpdateFooterRow:
    ld a, (VarCarryPrincess)
    or a
    jr z, .chk_toh
    ld hl, StrModeCarry
    ld a, 1
    jr .pr_st
.chk_toh:
    ld a, (VarToherosSteps)
    or a
    jr z, .chk_dk
    ld hl, StrModeTohero
    ld a, 1
    jr .pr_st
.chk_dk:
    call MapIsDark
    jr nc, .chk_ch
    ld a, (VarCheatNoDark)
    or a
    jr nz, .dk_br
    ld a, (VarTorchSteps)
    or a
    jr nz, .dk_br
    ld hl, StrModeDark
    ld a, 1
    jr .pr_st
.dk_br:
    ld hl, StrModeBright
    xor a
    jr .pr_st
.chk_ch:
    ld a, (VarCheatMode)
    or a
    jr z, .st_nm
    ld hl, StrModeCheat
    ld a, 1
    jr .pr_st
.st_nm:
    ld hl, StrModeNorm
    xor a
.pr_st:
    ld b, 172
    ld c, 132
    call UiPrintStrBoth

    ld de, BufPosStr
    ld a, 'X'
    ld (de), a
    inc de
    ld a, (VarPlayerX)
    call UiFmt2Z
    ld a, ' '
    ld (de), a
    inc de
    ld a, 'Y'
    ld (de), a
    inc de
    ld a, (VarPlayerY)
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, BufPosStr
    ld b, 180
    ld c, 143
    xor a
    jp UiPrintStrBoth

; -----------------------------------------------------------------------------
; Number Formatters
; -----------------------------------------------------------------------------
UiFmt2Z:
    push hl
    push bc
    ld l, a
    ld h, 0
    ld bc, 10
    call UiDivDigit
    add a, '0'
    ld (de), a
    inc de
    ld a, l
    add a, '0'
    ld (de), a
    inc de
    pop bc
    pop hl
    ret

UiFmt3:
    push bc
    ld bc, 100
    call UiDivDigit
    ld (VarFmtNZ), a
    or a
    jr nz, .d100
    ld a, ' '
    jr .w100
.d100:
    add a, '0'
.w100:
    ld (de), a
    inc de
    ld bc, 10
    call UiDivDigit
    ld c, a
    ld a, (VarFmtNZ)
    or c
    jr nz, .d10
    ld a, ' '
    jr .w10
.d10:
    ld a, c
    add a, '0'
.w10:
    ld (de), a
    inc de
    ld a, l
    add a, '0'
    ld (de), a
    inc de
    pop bc
    ret

UiFmt5:
    push bc
    xor a
    ld (VarFmtNZ), a
    ld bc, 10000
    call .dig
    ld bc, 1000
    call .dig
    ld bc, 100
    call .dig
    ld bc, 10
    call .dig
    ld a, l
    add a, '0'
    ld (de), a
    inc de
    pop bc
    ret
.dig:
    call UiDivDigit
    ld c, a
    ld a, (VarFmtNZ)
    or c
    jr nz, .nz
    ld a, ' '
    ld (de), a
    inc de
    ret
.nz:
    ld a, 1
    ld (VarFmtNZ), a
    ld a, c
    add a, '0'
    ld (de), a
    inc de
    ret

UiDivDigit:
    xor a
.lp:
    or a
    sbc hl, bc
    jr c, .dn
    inc a
    jr .lp
.dn:
    add hl, bc
    ret
