; =============================================================================
; ui.asm - 3-Region Fixed UI, 6x8 Font, 8x8 Icons, Status & Message Frame
; =============================================================================

; -----------------------------------------------------------------------------
; UiUploadFontAndIcons:
;   Expands 1-bit font6x8 (96 chars) to Page 3:
;     Y=768..791 (White color 3), Y=792..815 (Gold color 4)
;   Uploads 8x8 icons to Page 3: Y=816..823
; -----------------------------------------------------------------------------
UiUploadFontAndIcons:
    ; Select Bank 2 at 0x8000 (Data Bank)
    ld a, 2
    ld (0x7000), a

    ; Upload White Font (Color 3) to Y=768..791
    ld c, 3
    ld de, 768
    call .upload_font_strip

    ; Upload Gold Font (Color 4) to Y=792..815
    ld c, 4
    ld de, 792
    call .upload_font_strip

    ; Upload 11 8x8 Icons to Page 3 (Y=816..823, X=0..87)
    ld b, 0                 ; icon index 0..10
.icon_loop:
    push bc
    ld a, b
    ; src = IconData + icon_idx * 32
    ld l, a
    ld h, 0
    add hl, hl              ; *2
    add hl, hl              ; *4
    add hl, hl              ; *8
    add hl, hl              ; *16
    add hl, hl              ; *32
    ld de, IconData
    add hl, de              ; HL = src
    ex de, hl               ; DE = src
    ; dst X_byte = icon_idx * 4, Y = 816..823
    ld a, b
    add a, a
    add a, a                ; A = icon_idx * 4
    ld c, a                 ; C = X_byte
    ld b, 8                 ; 8 lines
    ld hl, 816              ; Y = 816
.icon_line:
    push bc
    push de
    push hl
    ; VRAM addr = (Y - 512) * 128 + X_byte, with A16=1
    ld de, 512
    or a
    sbc hl, de
    ; HL * 128
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    add hl, hl
    ld b, 0
    add hl, bc              ; HL = offset in upper 64KB
    ld a, 1
    call VdpSetWriteAddr
    pop hl
    pop de
    ; Write 4 bytes
    ld b, 4
.icon_4b:
    ld a, (de)
    out (VDP_DATA), a
    inc de
    djnz .icon_4b
    inc hl                  ; next Y
    pop bc
    djnz .icon_line
    pop bc
    inc b
    ld a, b
    cp 18
    jr nz, .icon_loop
    ret

; C = fg color (1..15), DE = base Y (768 or 792)
.upload_font_strip:
    ld (VarFontColor), a
    ld a, c
    ld (VarFontColor), a
    ld (VarFontBaseY), de

    ld b, 0                 ; char index 0..95
.char_loop:
    push bc
    ; calc row = idx / 40, col = idx % 40
    ld a, b
    ld c, 0
    cp 40
    jr c, .got_rc
    sub 40
    inc c
    cp 40
    jr c, .got_rc
    sub 40
    inc c
.got_rc:
    ; A = col (0..39), C = row (0..2)
    ld e, a                 ; E = col
    add a, a
    add a, e                ; A = col * 3 (bytes, since 6px = 3 bytes)
    ld (VarFontXByte), a

    ; base_y = VarFontBaseY + row * 8
    ld a, c
    add a, a
    add a, a
    add a, a                ; A = row * 8
    ld hl, (VarFontBaseY)
    ld e, a
    ld d, 0
    add hl, de              ; HL = start Y in Page 3

    ; src = FontData + idx * 8
    ld a, b
    ld e, a
    ld d, 0
    ex de, hl               ; DE = start Y, HL = idx
    add hl, hl
    add hl, hl
    add hl, hl
    ld bc, FontData
    add hl, bc              ; HL = src
    ex de, hl               ; HL = start Y, DE = src

    ld b, 8                 ; 8 lines
.line_loop:
    push bc
    push de
    push hl
    ; VRAM offset = (Y - 512) * 128 + X_byte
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

    ld a, (de)              ; 1-bit row (bits 7..3 = pixels 0..4, bit2 = 0)
    inc de
    ld c, a
    ; byte 0: pix 0, 1
    call .two_pix
    out (VDP_DATA), a
    ; byte 1: pix 2, 3
    call .two_pix
    out (VDP_DATA), a
    ; byte 2: pix 4, 5 (pix5 always bg=1)
    call .two_pix
    out (VDP_DATA), a

    inc hl
    pop bc
    djnz .line_loop

    pop bc
    inc b
    ld a, b
    cp 96
    jr nz, .char_loop
    ret

; Shift C left by 2 bits, pack 2 pixels into A (fg = VarFontColor, bg = 1)
.two_pix:
    ld a, (VarFontColor)
    ld b, a
    ; pixel 0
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
; UiDrawCharBoth: Draw char A at (B=X, C=Y) on BOTH Page 0 and Page 1
;   E = color mode (0=white, 1=gold)
; -----------------------------------------------------------------------------
UiDrawCharBoth:
    push af
    push bc
    push de
    call .draw_one
    ; Now draw on Page 1 (Y + 256)
    pop de
    pop bc
    pop af
    push bc
    push de
    ld l, c
    ld h, 1                 ; H=1 -> +256
    call .draw_one_hl
    pop de
    pop bc
    ret

.draw_one:
    ld l, c
    ld h, 0
.draw_one_hl:
    ; A = char (0x20..0x7F), B = DX, HL = DY, E = color (0/1)
    sub 0x20
    jr nc, .ok_ch
    xor a
.ok_ch:
    cp 96
    jr c, .ok_ch2
    xor a
.ok_ch2:
    ld c, 0
    cp 40
    jr c, .rc_ok
    sub 40
    inc c
    cp 40
    jr c, .rc_ok
    sub 40
    inc c
.rc_ok:
    ; A = col, C = row
    push hl                 ; save DY
    push bc                 ; save DX in B, row in C
    ; SX = col * 6
    ld l, a
    ld h, 0
    add hl, hl              ; *2
    ld d, h
    ld e, l
    add hl, hl              ; *4
    add hl, de              ; *6
    ld (RamVdpCmd + 0), hl  ; SX

    ; SY = 768 + row * 8 + (E ? 24 : 0)
    pop bc
    ld a, c
    add a, a
    add a, a
    add a, a                ; row * 8
    ld l, a
    ld h, 0
    ld de, 768
    add hl, de
    pop de                  ; DE = DY
    push af
    ld a, (VarCurTextColor)
    or a
    jr z, .no_gold
    push de
    ld de, 24
    add hl, de
    pop de
.no_gold:
    pop af
    ld (RamVdpCmd + 2), hl  ; SY
    ld l, b
    ld h, 0
    ld (RamVdpCmd + 4), hl  ; DX
    ld (RamVdpCmd + 6), de  ; DY
    ld hl, 6
    ld (RamVdpCmd + 8), hl  ; NX = 6
    ld hl, 8
    ld (RamVdpCmd + 10), hl ; NY = 8
    jp VdpHMMM_Buf

; -----------------------------------------------------------------------------
; UiPrintStrBoth: Print null-terminated string HL at (B=X, C=Y), A=color(0/1)
; -----------------------------------------------------------------------------
UiPrintStrBoth:
    ld (VarCurTextColor), a
.loop:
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
    add a, 6
    ld b, a
    jr .loop

; -----------------------------------------------------------------------------
; UiDrawIconBoth: Draw 8x8 icon A at (B=X, C=Y) on Page 0 & Page 1
; -----------------------------------------------------------------------------
UiDrawIconBoth:
    ; SX = A * 8, SY = 816
    ld l, a
    ld h, 0
    add hl, hl
    add hl, hl
    add hl, hl
    ld (RamVdpCmd + 0), hl  ; SX
    ld hl, 816
    ld (RamVdpCmd + 2), hl  ; SY
    ld l, b
    ld h, 0
    ld (RamVdpCmd + 4), hl  ; DX
    ld l, c
    ld h, 0
    ld (RamVdpCmd + 6), hl  ; DY (Page 0)
    ld hl, 8
    ld (RamVdpCmd + 8), hl  ; NX = 8
    ld (RamVdpCmd + 10), hl ; NY = 8
    call VdpHMMM_Buf
    ; Page 1
    ld hl, (RamVdpCmd + 6)
    ld de, 256
    add hl, de
    ld (RamVdpCmd + 6), hl
    jp VdpHMMM_Buf

; -----------------------------------------------------------------------------
; UiDrawFramesBoth: Draw Right Status Frame (168,0,88x156) and Bottom Frame (0,156,256x56)
; -----------------------------------------------------------------------------
UiDrawFramesBoth:
    ld bc, 0
    call .draw_page
    ld bc, 256
    jp .draw_page

.draw_page:
    ; Right frame bg (168, 0+BC, 88, 156, 0x11)
    ld hl, 168
    ld d, 0
    ld e, 0
    ex de, hl
    add hl, bc
    ex de, hl               ; HL=168, DE=0+BC
    ld (RamVdpCmd + 0), hl
    ld (RamVdpCmd + 2), de
    ld hl, 88
    ld (RamVdpCmd + 4), hl
    ld hl, 156
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV

    ; Right frame border (color 0x22)
    ; Top (168, 0+BC, 88, 1)
    ld hl, 168
    ld (RamVdpCmd + 0), hl
    ld h, b
    ld l, c
    ld (RamVdpCmd + 2), hl
    ld hl, 88
    ld (RamVdpCmd + 4), hl
    ld hl, 1
    ld (RamVdpCmd + 6), hl
    ld a, 0x22
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    call VdpHMMV
    ; Bottom (168, 155+BC, 88, 1)
    ld hl, 155
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ; Left (168, 0+BC, 2, 156)
    ld h, b
    ld l, c
    ld (RamVdpCmd + 2), hl
    ld hl, 2
    ld (RamVdpCmd + 4), hl
    ld hl, 156
    ld (RamVdpCmd + 6), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ; Right (254, 0+BC, 2, 156)
    ld hl, 254
    ld (RamVdpCmd + 0), hl
    ld hl, RamVdpCmd
    call VdpHMMV

    ; Dividers in Right frame (X=172, NX=78, NY=1, Y=22, 85, 118)
    ld hl, 172
    ld (RamVdpCmd + 0), hl
    ld hl, 78
    ld (RamVdpCmd + 4), hl
    ld hl, 1
    ld (RamVdpCmd + 6), hl
    ld hl, 22
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 85
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 118
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV

    ; Bottom frame bg (0, 156+BC, 256, 56, 0x11)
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

    ; Bottom frame borders (0x22)
    ld a, 0x22
    ld (RamVdpCmd + 8), a
    ld hl, 1
    ld (RamVdpCmd + 6), hl
    ld hl, RamVdpCmd
    call VdpHMMV          ; Top Y=156
    ld hl, 211
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV          ; Bottom Y=211
    ld hl, 156
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, 2
    ld (RamVdpCmd + 4), hl
    ld hl, 56
    ld (RamVdpCmd + 6), hl
    ld hl, RamVdpCmd
    call VdpHMMV          ; Left X=0
    ld hl, 254
    ld (RamVdpCmd + 0), hl
    ld hl, RamVdpCmd
    call VdpHMMV          ; Right X=254

    ; Corner accents (color 0x77, 4x2 at bottom corners)
    ld a, 0x77
    ld (RamVdpCmd + 8), a
    ld hl, 4
    ld (RamVdpCmd + 4), hl
    ld hl, 2
    ld (RamVdpCmd + 6), hl
    ld hl, 2
    ld (RamVdpCmd + 0), hl
    ld hl, 157
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, RamVdpCmd
    call VdpHMMV
    ld hl, 250
    ld (RamVdpCmd + 0), hl
    ld hl, RamVdpCmd
    jp VdpHMMV

; -----------------------------------------------------------------------------
; UiDrawStatusAll: Populate Right Status Frame (14 rows + icons)
; -----------------------------------------------------------------------------
UiDrawStatusAll:
    ; Row 1 & 2: Area header
    ld hl, StrArea1
    ld b, 172
    ld c, 4
    ld a, 1                 ; gold
    call UiPrintStrBoth
    ld hl, StrArea2
    ld b, 172
    ld c, 13
    ld a, 0                 ; white
    call UiPrintStrBoth

    ; Row 3: ALDRIC LV01
    ld hl, StrHeroLv
    ld b, 172
    ld c, 25
    ld a, 0
    call UiPrintStrBoth

    ; Rows 4..8: Text labels + right-aligned values (right edge X=250)
    ld hl, StrLblHp
    ld b, 172
    ld c, 35
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrHpVal
    ld b, 208
    ld c, 35
    ld a, 0
    call UiPrintStrBoth

    ld hl, StrLblMp
    ld b, 172
    ld c, 45
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrMpVal
    ld b, 208
    ld c, 45
    ld a, 0
    call UiPrintStrBoth

    ld hl, StrLblStr
    ld b, 172
    ld c, 55
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrAtkVal
    ld b, 192
    ld c, 55
    ld a, 0
    call UiPrintStrBoth
    ld hl, StrLblDef
    ld b, 214
    ld c, 55
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrDefVal
    ld b, 238
    ld c, 55
    ld a, 0
    call UiPrintStrBoth

    ld hl, StrLblExp
    ld b, 172
    ld c, 65
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrExpVal
    ld b, 214
    ld c, 65
    ld a, 0
    call UiPrintStrBoth

    ld hl, StrLblGold
    ld b, 172
    ld c, 75
    ld a, 1
    call UiPrintStrBoth
    ld hl, StrGoldVal
    ld b, 214
    ld c, 75
    ld a, 0
    call UiPrintStrBoth

    ; Rows 9..11: Equipment
    ld a, 2
    ld b, 172
    ld c, 88
    call UiDrawIconBoth
    ld hl, StrWpn
    ld b, 182
    ld c, 88
    ld a, 0
    call UiPrintStrBoth

    ld a, 3
    ld b, 172
    ld c, 98
    call UiDrawIconBoth
    ld hl, StrArm
    ld b, 182
    ld c, 98
    ld a, 0
    call UiPrintStrBoth

    ld a, 6
    ld b, 172
    ld c, 108
    call UiDrawIconBoth
    ld hl, StrShd
    ld b, 182
    ld c, 108
    ld a, 0
    call UiPrintStrBoth

    ; Row 12: Key, Torch, Potion (3 items in 1 row, right edge X=250)
    ld a, 7                 ; Key
    ld b, 172
    ld c, 121
    call UiDrawIconBoth
    ld hl, StrKeyVal
    ld b, 182
    ld c, 121
    ld a, 0
    call UiPrintStrBoth

    ld a, 8                 ; Torch
    ld b, 200
    ld c, 121
    call UiDrawIconBoth
    ld hl, StrTorchVal
    ld b, 210
    ld c, 121
    ld a, 0
    call UiPrintStrBoth

    ld a, 9                 ; Potion
    ld b, 228
    ld c, 121
    call UiDrawIconBoth
    ld hl, StrPotnVal
    ld b, 238
    ld c, 121
    ld a, 0
    call UiPrintStrBoth

    ; Row 13: Sunstone Shards status
    ld hl, StrLblShards
    ld b, 172
    ld c, 131
    ld a, 1                 ; gold label
    call UiPrintStrBoth
    call UiUpdateShards

    ; Row 14: Pos / Light footer & HP/MP side status icons
    call UiUpdateStateText
    jp UiUpdateFooterRow

UiUpdateShards:
    ld a, (VarShards)
    bit 0, a
    ld a, 11
    jr z, .s0
    ld a, 12
.s0:
    ld b, 218
    ld c, 131
    call UiDrawIconBoth

    ld a, (VarShards)
    bit 1, a
    ld a, 11
    jr z, .s1
    ld a, 13
.s1:
    ld b, 230
    ld c, 131
    call UiDrawIconBoth

    ld a, (VarShards)
    bit 2, a
    ld a, 11
    jr z, .s2
    ld a, 14
.s2:
    ld b, 242
    ld c, 131
    jp UiDrawIconBoth

; Update HP/MP side status icons (X=190, Y=35 Poison / Y=45 Ward or Torch)
UiUpdateStateText:
    ld a, (VarPoisoned)
    or a
    ld a, 15                ; Blank
    jr z, .hp_ic
    ld a, 16                ; Poison icon
.hp_ic:
    ld b, 190
    ld c, 35
    call UiDrawIconBoth

    ld a, (VarWardActive)
    or a
    jr z, .chk_torch_ic
    ld a, 17                ; Ward aura shield icon
    jr .mp_ic
.chk_torch_ic:
    ld a, (VarTorchSteps)
    or a
    ld a, 15                ; Blank
    jr z, .mp_ic
    ld a, 8                 ; Torch flame icon
.mp_ic:
    ld b, 190
    ld c, 45
    jp UiDrawIconBoth

; Row 14: Show POS:XX,YY (or LIGHT:XXX when torch is lit)
UiUpdateFooterRow:
    ld a, (VarTorchSteps)
    or a
    jr nz, .show_light
    ld hl, StrLblPos
    ld b, 172
    ld c, 141
    ld a, 1
    call UiPrintStrBoth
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
    ld b, 220
    ld c, 141
    xor a
    jp UiPrintStrBoth
.show_light:
    ld hl, StrLblLight
    ld b, 172
    ld c, 141
    ld a, 1
    call UiPrintStrBoth
    ld a, (VarTorchSteps)
    ld l, a
    ld h, 0
    ld de, BufPosStr
    call UiFmt3
    ld a, ' '
    ld (de), a
    inc de
    xor a
    ld (de), a
    ld hl, BufPosStr
    ld b, 226
    ld c, 141
    xor a
    jp UiPrintStrBoth

; -----------------------------------------------------------------------------
; UiClearMsgBoth: Clear bottom message box interior
; -----------------------------------------------------------------------------
UiClearMsgBoth:
    ld bc, 0
    call .clr
    ld bc, 256
.clr:
    ld hl, 6
    ld (RamVdpCmd + 0), hl
    ld hl, 160
    add hl, bc
    ld (RamVdpCmd + 2), hl
    ld hl, 244
    ld (RamVdpCmd + 4), hl
    ld hl, 48
    ld (RamVdpCmd + 6), hl
    ld a, 0x11
    ld (RamVdpCmd + 8), a
    ld hl, RamVdpCmd
    jp VdpHMMV

; -----------------------------------------------------------------------------
; UiShowMessage4: Show 4-line message (HL = ptr to 4 pointers)
; -----------------------------------------------------------------------------
UiShowMessage4:
    push hl
    call UiClearMsgBoth
    pop hl
    ld c, 162
    ld b, 4
.msg_loop:
    push bc
    ld e, (hl)
    inc hl
    ld d, (hl)
    inc hl
    push hl
    ld a, d
    or e
    jr z, .skip_line
    ex de, hl
    ld b, 8
    xor a
    call UiPrintStrBoth
.skip_line:
    pop hl
    pop bc
    ld a, c
    add a, 12
    ld c, a
    djnz .msg_loop
    ret

StrArea1:       db "VALE OF SOLIS", 0
StrArea2:       db "OVERWORLD    ", 0
StrHeroLv:      db "ALDRIC   LV01", 0
StrLblHp:       db "HP", 0
StrLblMp:       db "MP", 0
StrLblStr:      db "STR", 0
StrLblDef:      db "DEF", 0
StrLblExp:      db "EXP", 0
StrLblGold:     db "GOLD", 0
StrHpVal:       db " 24/ 24", 0
StrMpVal:       db "  6/  6", 0
StrAtkVal:      db " 9", 0
StrDefVal:      db " 6", 0
StrExpVal:      db "     0", 0
StrGoldVal:     db "   120", 0
StrWpn:         db "RUST SWORD ", 0
StrArm:         db "CLOTH TUNIC", 0
StrShd:         db "WOOD SHIELD", 0
StrKeyVal:      db "01", 0
StrTorchVal:    db "02", 0
StrPotnVal:     db "03", 0
StrLblShards:   db "SHARDS:", 0
StrLblPos:      db "POS:    ", 0
StrLblLight:    db "LIGHT:   ", 0

; -----------------------------------------------------------------------------
; Dynamic Status Formatting & Update (uses RAM buffers)
; -----------------------------------------------------------------------------
; Format HL (0..999) into 3-char right-aligned string at DE
UiFmt3:
    push bc
    ld bc, 100
    call UiDivDigit
    ld (VarFmtNZ), a        ; nonzero flag (safe from ld bc,10)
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

; Format A (0..99) into 2-char space-padded string at DE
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

; Format A (0..99) into 2-char zero-padded string at DE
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

; Format HL (0..65535) into 6-char right-aligned string at DE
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

; Update HP & MP lines on Right Status Frame
UiUpdateHpMp:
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
    ld b, 208
    ld c, 35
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
    ld b, 208
    ld c, 45
    xor a
    jp UiPrintStrBoth

; Update LV, STR, DEF, EXP, GOLD, POTN
UiUpdateDynamicStats:
    ld a, (VarLv)
    ld de, BufLvStr
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, BufLvStr
    ld b, 238
    ld c, 25
    xor a
    call UiPrintStrBoth

    call UiUpdateHpMp

    ld a, (VarStr)
    ld l, a
    ld h, 0
    ld de, Buf6Str
    call UiFmt3
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 190
    ld c, 55
    xor a
    call UiPrintStrBoth

    ld a, (VarDef)
    ld l, a
    ld h, 0
    ld de, Buf6Str
    call UiFmt3
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 232
    ld c, 55
    xor a
    call UiPrintStrBoth

    ld hl, (VarExp)
    ld de, Buf6Str
    call UiFmt6
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 214
    ld c, 65
    xor a
    call UiPrintStrBoth

    ld hl, (VarGold)
    ld de, Buf6Str
    call UiFmt6
    xor a
    ld (de), a
    ld hl, Buf6Str
    ld b, 214
    ld c, 75
    xor a
    call UiPrintStrBoth

    ld a, (VarKeys)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 182
    ld c, 121
    xor a
    call UiPrintStrBoth

    ld a, (VarTorches)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 210
    ld c, 121
    xor a
    call UiPrintStrBoth

    ld a, (VarPotions)
    ld de, Buf2Str
    call UiFmt2Z
    xor a
    ld (de), a
    ld hl, Buf2Str
    ld b, 238
    ld c, 121
    xor a
    call UiPrintStrBoth
    call UiUpdateStateText
    jp UiUpdateFooterRow

; -----------------------------------------------------------------------------
; UiUpdateAreaHeader: Update rows 1 & 2 based on VarCurrentMap (0..4)
; -----------------------------------------------------------------------------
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
    ld c, 13
    xor a
    jp UiPrintStrBoth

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
StrM0B:  db "SAFE ZONE    ", 0
StrM1A:  db "VALE OF SOLIS", 0
StrM1B:  db "OVERWORLD    ", 0
StrM2A:  db "LINDEN TOWN  ", 0
StrM2B:  db "SAFE ZONE    ", 0
StrM3A:  db "SUNKEN KEEP  ", 0
StrM3B:  db "B1F          ", 0
StrM4A:  db "SUNKEN KEEP  ", 0
StrM4B:  db "B2F          ", 0
StrM5A:  db "ASHEN MINE   ", 0
StrM5B:  db "B1F (DARK)   ", 0
StrM6A:  db "ASHEN MINE   ", 0
StrM6B:  db "B2F (DARK)   ", 0
StrM7A:  db "MIST TOWER   ", 0
StrM7B:  db "1F           ", 0
StrM8A:  db "MIST TOWER   ", 0
StrM8B:  db "2F           ", 0
StrM9A:  db "ANCIENT CRYPT", 0
StrM9B:  db "B1F          ", 0
StrM10A: db "ANCIENT CRYPT", 0
StrM10B: db "B2F          ", 0
StrM11A: db "DARK CITADEL ", 0
StrM11B: db "B1F          ", 0
StrM12A: db "DARK CITADEL ", 0
StrM12B: db "B2F          ", 0
StrM13A: db "DARK CITADEL ", 0
StrM13B: db "THRONE       ", 0

; -----------------------------------------------------------------------------
; UiUpdateEquipNames: Update rows 9..11 based on VarWpnId / VarArmId / VarShdId
; -----------------------------------------------------------------------------
UiUpdateEquipNames:
    ld a, (VarWpnId)
    ld hl, WpnNameTbl
    call .get_ptr
    ld b, 182
    ld c, 88
    xor a
    call UiPrintStrBoth

    ld a, (VarArmId)
    ld hl, ArmNameTbl
    call .get_ptr
    ld b, 182
    ld c, 98
    xor a
    call UiPrintStrBoth

    ld a, (VarShdId)
    ld hl, ShdNameTbl
    call .get_ptr
    ld b, 182
    ld c, 108
    xor a
    jp UiPrintStrBoth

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

WpnNameTbl:  dw StrWpn, StrWpnIron, StrWpnSteel, StrWpnSun
ArmNameTbl:  dw StrArm, StrArmScale, StrArmPlate, StrArmSolis
ShdNameTbl:  dw StrShd, StrShdIron, StrShdTower, StrShdAegis

StrWpnIron:  db "IRON SWORD ", 0
StrWpnSteel: db "STEEL SWORD", 0
StrWpnSun:   db "SUNBLADE   ", 0
StrArmScale: db "SCALE MAIL ", 0
StrArmPlate: db "PLATE ARMOR", 0
StrArmSolis: db "SOLIS MAIL ", 0
StrShdIron:  db "IRON SHIELD", 0
StrShdTower: db "TOWER SHLD ", 0
StrShdAegis: db "AEGIS SHLD ", 0

; -----------------------------------------------------------------------------
; RecalcStats: Compute VarStr & VarDef from VarLv (1..15) + equipment bonuses
; -----------------------------------------------------------------------------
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

LvBaseStrTbl: db 6, 9, 13, 17, 22, 27, 32, 37, 42, 48, 54, 60, 66, 73, 80
LvBaseDefTbl: db 4, 6, 9, 12, 15, 19, 23, 27, 31, 36, 41, 46, 51, 57, 63
WpnBonusTbl:  db 3, 9, 18, 32
ArmBonusTbl:  db 2, 8, 16, 26
ShdBonusTbl:  db 2, 6, 12, 20


