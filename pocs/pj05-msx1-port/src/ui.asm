; =============================================================================
; ui.asm - MSX1 SCREEN 2 Hybrid Proportional UI, Status & Message Frame
;   Right Status Panel : cols 21..31, rows 0..16 (11x17 unique cells)
;   Bottom Message Box : cols 0..31,  rows 17..23 (32x7 unique cells)
;   Proportional 3..6px font rendered into RAM 1-row buffer & flushed to VRAM
; =============================================================================

; -----------------------------------------------------------------------------
; UiInitPnt: Configure PNT (0x1800) for Right Status & Bottom Message regions
; -----------------------------------------------------------------------------
UiInitPnt:
    ld c, 0
.r_row:
    ld a, c
    cp 8
    jr c, .r_b0
    cp 16
    jr c, .r_b1
    xor a                   ; row 16 -> Bank 2 pat 0..10
    jr .r_set
.r_b0:
    ld b, a
    add a, a
    add a, a
    add a, a
    add a, b
    add a, b
    add a, b                ; row * 11
    jr .r_set
.r_b1:
    sub 8
    ld b, a
    add a, a
    add a, a
    add a, a
    add a, b
    add a, b
    add a, b                ; (row - 8) * 11
.r_set:
    push af
    ld l, c
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld de, 0x1800 + 21
    add hl, de
    call VdpSetWriteAddr
    pop af
    ld b, 11
.r_col:
    out (VDP_DATA), a
    inc a
    djnz .r_col
    inc c
    ld a, c
    cp 17
    jr nz, .r_row

    ; Bottom Message Box: cols 0..31, rows 17..23 (Bank 2: patterns 11..234)
    ld hl, 0x1800 + 17 * 32
    call VdpSetWriteAddr
    ld a, 11
    ld b, 224
.m_lp:
    out (VDP_DATA), a
    inc a
    djnz .m_lp
    ret

; -----------------------------------------------------------------------------
; UiClearLineBuf: Clear 256B PGT buffer and fill 32B PCT buffer with A
; -----------------------------------------------------------------------------
UiClearLineBuf:
    push af
    ld hl, RamLinePgt
    ld de, RamLinePgt + 1
    ld bc, 255
    ld (hl), 0
    ldir
    pop af
    ld hl, RamLinePct
    ld de, RamLinePct + 1
    ld bc, 31
    ld (hl), a
    ldir
    ret

UiBorderRightBuf:
    ld hl, RamLinePgt
    ld b, 8
.rb_l:
    set 7, (hl)
    inc hl
    djnz .rb_l
    ld hl, RamLinePgt + 10 * 8
    ld b, 8
.rb_r:
    set 0, (hl)
    inc hl
    djnz .rb_r
    ret

UiBorderMsgBuf:
    ld hl, RamLinePgt
    ld b, 8
.mb_l:
    set 7, (hl)
    inc hl
    djnz .mb_l
    ld hl, RamLinePgt + 31 * 8
    ld b, 8
.mb_r:
    set 0, (hl)
    inc hl
    djnz .mb_r
    ret

; -----------------------------------------------------------------------------
; UiGetRowVramAddr: A = row (0..23). Returns HL = PGT VRAM addr, DE = pat base
;   For row 0..16 (Right UI), returns PGT addr of col 21
;   For row 17..23 (Msg), returns PGT addr of col 0
; -----------------------------------------------------------------------------
UiGetRowVramAddr:
    cp 8
    jr c, .b0
    cp 16
    jr c, .b1
    jr z, .r16
    ; row 17..23 -> Bank 2 (0x1000), pat = 11 + (row - 17) * 32
    sub 17
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl              ; * 32
    ld de, 11
    add hl, de
    add hl, hl
    add hl, hl
    add hl, hl              ; * 8
    ld de, 0x1000
    add hl, de
    ret
.r16:
    ld hl, 0x1000
    ret
.b0:
    ld b, a
    add a, a
    add a, a
    add a, a
    add a, b
    add a, b
    add a, b                ; row * 11
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl              ; * 8
    ret
.b1:
    sub 8
    ld b, a
    add a, a
    add a, a
    add a, a
    add a, b
    add a, b
    add a, b                ; (row - 8) * 11
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl              ; * 8
    ld de, 0x0800
    add hl, de
    ret

; -----------------------------------------------------------------------------
; UiFlushRightRow: Flush first 11 cells of RamLinePgt/Pct to Right UI row A
; -----------------------------------------------------------------------------
UiFlushRightRow:
    call UiGetRowVramAddr
    push hl
    call VdpSetWriteAddr
    ld hl, RamLinePgt
    ld b, 88
.fp_lp:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    djnz .fp_lp

    pop hl
    ld de, 0x2000
    add hl, de
    call VdpSetWriteAddr
    ld hl, RamLinePct
    ld b, 11
.fc_lp:
    ld a, (hl)
    inc hl
    ld c, 8
.fc_8:
    out (VDP_DATA), a
    dec c
    jr nz, .fc_8
    djnz .fc_lp
    ret

; -----------------------------------------------------------------------------
; UiFlushMsgRow: Flush all 32 cells of RamLinePgt/Pct to Bottom Msg row A (17..23)
; -----------------------------------------------------------------------------
UiFlushMsgRow:
    call UiGetRowVramAddr
    push hl
    call VdpSetWriteAddr
    ld hl, RamLinePgt
    ld b, 0                 ; 256 bytes
.mp_lp:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    djnz .mp_lp

    pop hl
    ld de, 0x2000
    add hl, de
    call VdpSetWriteAddr
    ld hl, RamLinePct
    ld b, 32
.mc_lp:
    ld a, (hl)
    inc hl
    ld c, 8
.mc_8:
    out (VDP_DATA), a
    dec c
    jr nz, .mc_8
    djnz .mc_lp
    ret

; -----------------------------------------------------------------------------
; UiDrawPropStrBuf: Draw proportional string HL at X=B (px) with color A
; -----------------------------------------------------------------------------
UiDrawPropStrBuf:
    ld (VarCurTextColor), a
    ld a, 2
    ld (0x7000), a
.loop:
    ld a, (hl)
    or a
    ret z
    push hl                 ; save string ptr
    push bc                 ; B = X_px

    sub 0x20
    jr nc, .c1
    xor a
.c1:
    cp 96
    jr c, .c2
    xor a
.c2:
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    ld de, FontPropData
    add hl, de
    ld a, (hl)              ; advance width
    ld (VarTmpOff), a
    inc hl                  ; HL = 7 glyph rows

    ld a, b
    and 0x07
    ld (VarTmpBaseY), a     ; VarTmpBaseY = shift (0..7)
    ld a, b
    rrca
    rrca
    rrca
    and 0x1F
    ld (VarTmpX), a         ; VarTmpX = cell_x (0..31)

    ; Set RamLinePct[cell_x]
    ld e, a
    ld d, 0
    push hl
    ld hl, RamLinePct
    add hl, de
    ld a, (VarCurTextColor)
    ld (hl), a
    ld l, e
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    ld de, RamLinePgt
    add hl, de
    ex de, hl               ; DE = RamLinePgt + cell_x * 8
    pop hl                  ; HL = 7 glyph rows

    ld b, 7
.row_lp:
    push bc
    ld a, (hl)
    inc hl
    or a
    jr z, .next_row
    ld c, 0
    ld a, (VarTmpBaseY)
    or a
    jr z, .no_sh
    ld b, a
    ; Restore glyph byte? We overwrote A! Reload from (hl-1)
    dec hl
    ld a, (hl)
    inc hl
.sh_lp:
    srl a
    rr c
    djnz .sh_lp
    jr .do_or
.no_sh:
    dec hl
    ld a, (hl)
    inc hl
.do_or:
    ld b, a
    ld a, (de)
    or b
    ld (de), a
    ld a, c
    or a
    jr z, .next_row
    ld a, (VarTmpX)
    cp 31
    jr nc, .next_row
    push hl
    push de
    ld hl, 8
    add hl, de
    ld a, (hl)
    or c
    ld (hl), a
    ld a, (VarTmpX)
    inc a
    ld e, a
    ld d, 0
    ld hl, RamLinePct
    add hl, de
    ld a, (VarCurTextColor)
    ld (hl), a
    pop de
    pop hl
.next_row:
    inc de
    pop bc
    djnz .row_lp

    pop bc                  ; B = X_px
    ld a, (VarTmpOff)
    add a, b
    ld b, a
    pop hl                  ; string ptr
    inc hl
    jp .loop

; -----------------------------------------------------------------------------
; UiDrawIconRight: Draw 8x8 icon A at Right UI (col B=0..10, row C=0..16)
; -----------------------------------------------------------------------------
UiDrawIconRight:
    push bc
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl              ; * 16
    ld de, IconData
    add hl, de
    ex de, hl               ; DE = IconData + id*16
    pop bc

    push de
    push bc
    ld a, c
    call UiGetRowVramAddr   ; HL = row PGT base
    pop bc
    pop de
    ld a, b
    add a, a
    add a, a
    add a, a
    ld c, a
    ld b, 0
    add hl, bc              ; HL = cell PGT VRAM addr
    push hl

    ld a, 2
    ld (0x7000), a
    call VdpSetWriteAddr
    ex de, hl
    ld b, 8
.ic_p:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    djnz .ic_p
    ex de, hl               ; DE = PCT bytes

    pop hl
    ld bc, 0x2000
    add hl, bc
    call VdpSetWriteAddr
    ex de, hl
    ld b, 8
.ic_c:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    djnz .ic_c
    ret

; -----------------------------------------------------------------------------
; UiDrawRightDividerRow: Draw horizontal divider on Right UI row A
; -----------------------------------------------------------------------------
UiDrawRightDividerRow:
    push af
    ld a, 0xE1
    call UiClearLineBuf
    ld hl, RamLinePgt + 4
    ld b, 11
.rd_lp:
    ld (hl), 0xFF
    ld de, 8
    add hl, de
    djnz .rd_lp
    call UiBorderRightBuf
    pop af
    jp UiFlushRightRow

; -----------------------------------------------------------------------------
; UiDrawFramesBoth: Draw Right UI Dividers & Bottom Message Frame Borders
; -----------------------------------------------------------------------------
UiDrawFramesBoth:
    call UiInitPnt
    ld a, 2
    call UiDrawRightDividerRow
    ld a, 9
    call UiDrawRightDividerRow
    ld a, 13
    call UiDrawRightDividerRow

    ; Bottom Frame Top Border (row 17) & Bottom Border (row 23)
    ld a, 0xE1
    call UiClearLineBuf
    ld hl, RamLinePgt + 4
    ld b, 32
.bf_t:
    ld (hl), 0xFF
    ld de, 8
    add hl, de
    djnz .bf_t
    ; Set top-left & top-right corner stubs
    ld hl, RamLinePgt + 4
    ld b, 4
.bf_s1:
    set 7, (hl)
    inc hl
    djnz .bf_s1
    ld hl, RamLinePgt + 31 * 8 + 4
    ld b, 4
.bf_s2:
    set 0, (hl)
    inc hl
    djnz .bf_s2
    ld a, 17
    call UiFlushMsgRow

    ld a, 0xE1
    call UiClearLineBuf
    ld hl, RamLinePgt + 3
    ld b, 32
.bf_b:
    ld (hl), 0xFF
    ld de, 8
    add hl, de
    djnz .bf_b
    ; Set bottom-left & bottom-right corner stubs
    ld hl, RamLinePgt
    ld b, 4
.bf_s3:
    set 7, (hl)
    inc hl
    djnz .bf_s3
    ld hl, RamLinePgt + 31 * 8
    ld b, 4
.bf_s4:
    set 0, (hl)
    inc hl
    djnz .bf_s4
    ld a, 23
    call UiFlushMsgRow
    jp UiClearMsgBoth

; -----------------------------------------------------------------------------
; UiDrawStatusAll: Draw all 17 rows of Right Status Panel
; -----------------------------------------------------------------------------
UiDrawStatusAll:
    call UiUpdateAreaHeader
    call UiUpdateEquipNames
    call UiUpdateDynamicStats
    jp UiUpdateShards

UiUpdateAreaHeader:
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
    push de
    ld a, 0xB1              ; Gold
    call UiClearLineBuf
    pop hl
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    xor a
    call UiFlushRightRow

    pop hl
    ld e, (hl)
    inc hl
    ld d, (hl)
    push de
    ld a, 0xF1              ; White
    call UiClearLineBuf
    pop hl
    ld b, 4
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 1
    jp UiFlushRightRow

UiUpdateHpMp:
    ; Row 4: HP + Poison icon + XXX/XXX
    ld a, 0xF1
    call UiClearLineBuf
    ld hl, StrLblHp
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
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
    ld b, 32                ; cell 4 (32px), clear of icon at col 2..3
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 4
    call UiFlushRightRow

    ; Row 5: MP + State icon + XXX/XXX
    ld a, 0xF1
    call UiClearLineBuf
    ld hl, StrLblMp
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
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
    ld b, 32
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 5
    call UiFlushRightRow

    jp UiUpdateStateText

UiUpdateStateText:
    ld a, (VarPoisoned)
    or a
    ld a, 15
    jr z, .hp_ic
    ld a, 16
.hp_ic:
    ld b, 2
    ld c, 4
    call UiDrawIconRight

    ld a, (VarWardActive)
    or a
    jr z, .chk_t
    ld a, 17
    jr .mp_ic
.chk_t:
    ld a, (VarTorchSteps)
    or a
    ld a, 15
    jr z, .mp_ic
    ld a, 8
.mp_ic:
    ld b, 2
    ld c, 5
    jp UiDrawIconRight

UiUpdateDynamicStats:
    ; Row 3: ALDRIC  LV XX
    ld a, 0xF1
    call UiClearLineBuf
    ld hl, StrHeroName
    ld b, 4
    ld a, 0xF1
    call UiDrawPropStrBuf
    ld hl, StrLblLv
    ld b, 48
    ld a, 0xB1
    call UiDrawPropStrBuf
    ld a, (VarLv)
    ld de, BufLvStr
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, BufLvStr
    ld b, 64
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 3
    call UiFlushRightRow

    call UiUpdateHpMp

    ; Row 6: STR XXX DEF XXX
    ld a, 0xF1
    call UiClearLineBuf
    ld hl, StrLblStr
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
    ld a, (VarStr)
    ld l, a
    ld h, 0
    ld de, Buf6Str
    call UiFmt3
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 24
    ld a, 0xF1
    call UiDrawPropStrBuf
    ld hl, StrLblDef
    ld b, 40
    ld a, 0xB1
    call UiDrawPropStrBuf
    ld a, (VarDef)
    ld l, a
    ld h, 0
    ld de, Buf6Str
    call UiFmt3
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 64
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 6
    call UiFlushRightRow

    ; Row 7: EXP XXXXXX
    ld a, 0xF1
    call UiClearLineBuf
    ld hl, StrLblExp
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
    ld hl, (VarExp)
    ld de, Buf6Str
    call UiFmt6
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 40
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 7
    call UiFlushRightRow

    ; Row 8: GOLD XXXXXX
    ld a, 0xF1
    call UiClearLineBuf
    ld hl, StrLblGold
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
    ld hl, (VarGold)
    ld de, Buf6Str
    call UiFmt6
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 40
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 8
    call UiFlushRightRow

    ; Row 14: Key, Torch, Potion
    ld a, 0xF1
    call UiClearLineBuf
    ld a, (VarKeys)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 16
    ld a, 0xF1
    call UiDrawPropStrBuf
    ld a, (VarTorches)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 40
    ld a, 0xF1
    call UiDrawPropStrBuf
    ld a, (VarPotions)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 64
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 14
    call UiFlushRightRow
    ld a, 7
    ld b, 1
    ld c, 14
    call UiDrawIconRight
    ld a, 8
    ld b, 4
    ld c, 14
    call UiDrawIconRight
    ld a, 9
    ld b, 7
    ld c, 14
    call UiDrawIconRight

    jp UiUpdateFooterRow

UiUpdateShards:
    ld a, 0xF1
    call UiClearLineBuf
    ld hl, StrLblShards
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 15
    call UiFlushRightRow

    ld a, (VarShards)
    bit 0, a
    ld a, 11
    jr z, .s0
    ld a, 12
.s0:
    ld b, 6
    ld c, 15
    call UiDrawIconRight
    ld a, (VarShards)
    bit 1, a
    ld a, 11
    jr z, .s1
    ld a, 13
.s1:
    ld b, 7
    ld c, 15
    call UiDrawIconRight
    ld a, (VarShards)
    bit 2, a
    ld a, 11
    jr z, .s2
    ld a, 14
.s2:
    ld b, 8
    ld c, 15
    jp UiDrawIconRight

UiUpdateFooterRow:
    ld a, 0xF1
    call UiClearLineBuf
    ld a, (VarTorchSteps)
    or a
    jr nz, .sh_light
    ld hl, StrLblPos
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
    ld a, (VarPlayerX)
    ld de, BufPosStr
    call UiFmt2Z
    ld a, ','
    ld (de), a
    inc de
    ld a, (VarPlayerY)
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, BufPosStr
    ld b, 48
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 16
    jp UiFlushRightRow
.sh_light:
    ld hl, StrLblLight
    ld b, 4
    ld a, 0xB1
    call UiDrawPropStrBuf
    ld a, (VarTorchSteps)
    ld l, a
    ld h, 0
    ld de, BufPosStr
    call UiFmt3
    xor a
    ld (de), a
    ld hl, BufPosStr
    ld b, 56
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 16
    jp UiFlushRightRow

UiUpdateEquipNames:
    ld a, (VarWpnId)
    ld hl, WpnNameTbl
    call .get_ptr
    push hl
    ld a, 0xF1
    call UiClearLineBuf
    pop hl
    ld b, 16
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 10
    call UiFlushRightRow
    ld a, 2
    ld b, 1
    ld c, 10
    call UiDrawIconRight

    ld a, (VarArmId)
    ld hl, ArmNameTbl
    call .get_ptr
    push hl
    ld a, 0xF1
    call UiClearLineBuf
    pop hl
    ld b, 16
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 11
    call UiFlushRightRow
    ld a, 3
    ld b, 1
    ld c, 11
    call UiDrawIconRight

    ld a, (VarShdId)
    ld hl, ShdNameTbl
    call .get_ptr
    push hl
    ld a, 0xF1
    call UiClearLineBuf
    pop hl
    ld b, 16
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderRightBuf
    ld a, 12
    call UiFlushRightRow
    ld a, 6
    ld b, 1
    ld c, 12
    jp UiDrawIconRight

.get_ptr:
    add a, a
    ld e, a
    ld d, 0
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    ret

; -----------------------------------------------------------------------------
; Bottom Message Box Helpers (rows 18..22)
; -----------------------------------------------------------------------------
UiClearMsgBoth:
    ld c, 18
.cl_lp:
    push bc
    ld a, 0xF1
    call UiClearLineBuf
    call UiBorderMsgBuf
    pop bc
    push bc
    ld a, c
    call UiFlushMsgRow
    pop bc
    inc c
    ld a, c
    cp 23
    jr nz, .cl_lp
    ret

; UiShowMessage4: HL = ptr to 4 line pointers (null-terminated)
UiShowMessage4:
    push hl
    call UiClearMsgBoth
    pop hl
    ld c, 18
    ld b, 4
.msg_lp:
    push bc
    ld e, (hl)
    inc hl
    ld d, (hl)
    inc hl
    push hl
    ld a, d
    or e
    jr z, .skip
    push de
    push bc
    ld a, 0xF1
    call UiClearLineBuf
    pop bc
    pop hl
    push bc
    ld b, 8
    ld a, 0xF1
    call UiDrawPropStrBuf
    call UiBorderMsgBuf
    pop bc
    ld a, c
    call UiFlushMsgRow
.skip:
    pop hl
    pop bc
    inc c
    djnz .msg_lp
    ret

; -----------------------------------------------------------------------------
; Number Formatting & Stats Recalculation
; -----------------------------------------------------------------------------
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

UiFmt2:
    push hl
    push bc
    ld l, a
    ld h, 0
    ld bc, 10
    call UiDivDigit
    or a
    jr nz, .f2_nz
    ld a, ' '
    jr .f2_w
.f2_nz:
    add a, '0'
.f2_w:
    ld (de), a
    inc de
    ld a, l
    add a, '0'
    ld (de), a
    inc de
    pop bc
    pop hl
    ret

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

UiFmt6:
    push bc
    ld a, ' '
    ld (de), a
    inc de
    xor a
    ld (VarFmtNZ), a
    ld bc, 10000
    call .f6_dig
    ld bc, 1000
    call .f6_dig
    ld bc, 100
    call .f6_dig
    ld bc, 10
    call .f6_dig
    ld a, l
    add a, '0'
    ld (de), a
    inc de
    pop bc
    ret
.f6_dig:
    call UiDivDigit
    ld c, a
    ld a, (VarFmtNZ)
    or c
    jr nz, .f6_nz
    ld a, ' '
    ld (de), a
    inc de
    ret
.f6_nz:
    ld a, 1
    ld (VarFmtNZ), a
    ld a, c
    add a, '0'
    ld (de), a
    inc de
    ret

UiDivDigit:
    xor a
.div_lp:
    or a
    sbc hl, bc
    jr c, .div_done
    inc a
    jr .div_lp
.div_done:
    add hl, bc
    ret

RecalcStats:
    ld a, (VarLv)
    dec a
    cp 15
    jr c, .lv_ok
    ld a, 14
.lv_ok:
    ld e, a
    ld d, 0
    push de
    ld hl, LvBaseStrTbl
    add hl, de
    ld b, (hl)
    ld a, (VarWpnId)
    ld e, a
    ld hl, WpnBonusTbl
    add hl, de
    ld a, (hl)
    add a, b
    ld (VarStr), a

    pop de
    ld hl, LvBaseDefTbl
    add hl, de
    ld b, (hl)
    ld a, (VarArmId)
    ld e, a
    ld hl, ArmBonusTbl
    add hl, de
    ld a, (hl)
    add a, b
    ld b, a
    ld a, (VarShdId)
    ld e, a
    ld hl, ShdBonusTbl
    add hl, de
    ld a, (hl)
    add a, b
    ld (VarDef), a
    ret

; -----------------------------------------------------------------------------
; Strings & Tables
; -----------------------------------------------------------------------------
StrHeroName:    db "ALDRIC", 0
StrLblLv:       db "LV", 0
StrLblHp:       db "HP", 0
StrLblMp:       db "MP", 0
StrLblStr:      db "STR", 0
StrLblDef:      db "DEF", 0
StrLblExp:      db "EXP", 0
StrLblGold:     db "GOLD", 0
StrLblShards:   db "SHARDS:", 0
StrLblPos:      db "POS:", 0
StrLblLight:    db "LIGHT:", 0

AreaHeaderTbl:
    dw StrM0A, StrM0B
    dw StrM1A, StrM1B
    dw StrM2A, StrM2B
    dw StrM3A, StrM3B
    dw StrM4A, StrM4B
    dw StrM5A, StrM5B
    dw StrM6A, StrM6B
    dw StrM7A, StrM7B
    dw StrM8A, StrM8B
    dw StrM9A, StrM9B
    dw StrM10A, StrM10B
    dw StrM11A, StrM11B
    dw StrM12A, StrM12B
    dw StrM13A, StrM13B

StrM0A:  db "SOLIS SANCTUM", 0
StrM0B:  db "SAFE ZONE", 0
StrM1A:  db "VALE OF SOLIS", 0
StrM1B:  db "OVERWORLD", 0
StrM2A:  db "LINDEN TOWN", 0
StrM2B:  db "SAFE ZONE", 0
StrM3A:  db "SUNKEN KEEP", 0
StrM3B:  db "B1F", 0
StrM4A:  db "SUNKEN KEEP", 0
StrM4B:  db "B2F", 0
StrM5A:  db "ASHEN MINE", 0
StrM5B:  db "B1F (DARK)", 0
StrM6A:  db "ASHEN MINE", 0
StrM6B:  db "B2F (DARK)", 0
StrM7A:  db "MIST TOWER", 0
StrM7B:  db "1F", 0
StrM8A:  db "MIST TOWER", 0
StrM8B:  db "2F", 0
StrM9A:  db "ANCIENT CRYPT", 0
StrM9B:  db "B1F", 0
StrM10A: db "ANCIENT CRYPT", 0
StrM10B: db "B2F", 0
StrM11A: db "DARK CITADEL", 0
StrM11B: db "B1F", 0
StrM12A: db "DARK CITADEL", 0
StrM12B: db "B2F", 0
StrM13A: db "DARK CITADEL", 0
StrM13B: db "THRONE", 0

WpnNameTbl:  dw StrWpn, StrWpnIron, StrWpnSteel, StrWpnSun
ArmNameTbl:  dw StrArm, StrArmScale, StrArmPlate, StrArmSolis
ShdNameTbl:  dw StrShd, StrShdIron, StrShdTower, StrShdAegis

StrWpn:      db "RUST SWORD", 0
StrWpnIron:  db "IRON SWORD", 0
StrWpnSteel: db "STEEL SWORD", 0
StrWpnSun:   db "SUNBLADE", 0
StrArm:      db "CLOTH TUNIC", 0
StrArmScale: db "SCALE MAIL", 0
StrArmPlate: db "PLATE ARMOR", 0
StrArmSolis: db "SOLIS MAIL", 0
StrShd:      db "WOOD SHIELD", 0
StrShdIron:  db "IRON SHIELD", 0
StrShdTower: db "TOWER SHLD", 0
StrShdAegis: db "AEGIS SHLD", 0

LvBaseStrTbl: db 6, 9, 13, 17, 22, 27, 32, 37, 42, 48, 54, 60, 66, 73, 80
LvBaseDefTbl: db 4, 6, 9, 12, 15, 19, 23, 27, 31, 36, 41, 46, 51, 57, 63
WpnBonusTbl:  db 3, 9, 18, 32
ArmBonusTbl:  db 2, 8, 16, 26
ShdBonusTbl:  db 2, 6, 12, 20
