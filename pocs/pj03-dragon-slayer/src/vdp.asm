; =============================================================================
; src/vdp.asm - MSX2 V9938 SCREEN 7 (512x212 / 16-color) & PSG AY-3-8910 Driver
;   C-BIOS compatible (direct I/O ports 0x98..0x9B & 0xA0..0xA1)
; =============================================================================

VDP_DATA    equ 0x98
VDP_CTRL    equ 0x99
VDP_PAL     equ 0x9A
VDP_IREG    equ 0x9B

PSG_REG     equ 0xA0
PSG_WR      equ 0xA1

; -----------------------------------------------------------------------------
; VdpWriteReg: A = value, C = register number
; -----------------------------------------------------------------------------
VdpWriteReg:
    out (VDP_CTRL), a
    ld a, c
    or 0x80
    out (VDP_CTRL), a
    ret

; -----------------------------------------------------------------------------
; VdpWaitCmd: Wait until V9938 VDP command completes (S#2 bit 0 == 0)
; -----------------------------------------------------------------------------
VdpWaitCmd:
    ld a, 2 : ld c, 15 : call VdpWriteReg
.w:
    in a, (VDP_CTRL)
    bit 0, a
    jr nz, .w
    xor a : ld c, 15 : jp VdpWriteReg

; -----------------------------------------------------------------------------
; VdpExecCmd: Execute 15-byte VDP command block at HL (R#32..R#46)
; -----------------------------------------------------------------------------
VdpExecCmd:
    push hl
    call VdpWaitCmd
    ld a, 32 : ld c, 17 : call VdpWriteReg
    pop hl
    ld b, 15
    ld c, VDP_IREG
    otir
    ret

; -----------------------------------------------------------------------------
; VdpSetWriteXY: D = X_byte (0..255 = X/2), HL = Y (0..511)
;   SCREEN 7 linear address = Y*256 + X_byte -> R#14 = Y>>6, H = Y&0x3F, L = D
; -----------------------------------------------------------------------------
VdpSetWriteXY:
    push hl
    ; R#14 = (HL >> 6) & 7
    add hl, hl
    add hl, hl              ; H now holds Y >> 6
    ld a, h
    and 0x07
    ld c, 14
    call VdpWriteReg
    pop hl
    ld a, d
    out (VDP_CTRL), a       ; low byte (X_byte)
    ld a, l
    and 0x3F
    or 0x40                 ; write flag
    out (VDP_CTRL), a       ; high byte (Y & 0x3F)
    ret

; -----------------------------------------------------------------------------
; VdpInitScreen7: Configure V9938 for SCREEN 7 (512x212, 16 colors, Sprites OFF)
; -----------------------------------------------------------------------------
VdpInitScreen7:
    ld a, 0x0A : ld c, 0  : call VdpWriteReg  ; G6 (SCREEN 7)
    ld a, 0x00 : ld c, 1  : call VdpWriteReg  ; Display OFF
    ld a, 0x1F : ld c, 2  : call VdpWriteReg  ; Page 0 (0x00000)
    ld a, 0x01 : ld c, 7  : call VdpWriteReg  ; Border = Black (1)
    ld a, 0x0A : ld c, 8  : call VdpWriteReg  ; 128KB VRAM, Sprites OFF
    ld a, 0x80 : ld c, 9  : call VdpWriteReg  ; 212 lines, 60Hz
    xor a : ld c, 14 : call VdpWriteReg
    xor a : ld c, 15 : call VdpWriteReg
    xor a : ld c, 18 : call VdpWriteReg
    xor a : ld c, 23 : call VdpWriteReg
    ret

VdpDisplayOn:
    ld a, 0x40 : ld c, 1 : jp VdpWriteReg

VdpDisplayOff:
    xor a : ld c, 1 : jp VdpWriteReg

; -----------------------------------------------------------------------------
; VdpLoadPalette: HL = 32-byte palette table (16 colors x 2B)
; -----------------------------------------------------------------------------
VdpLoadPalette:
    xor a : ld c, 16 : call VdpWriteReg
    ld b, 32
    ld c, VDP_PAL
    otir
    ret

; -----------------------------------------------------------------------------
; WaitVSync: Wait for V9938 vertical retrace rising edge (S#2 bit 6)
; -----------------------------------------------------------------------------
WaitVSync:
    ld a, 2 : ld c, 15 : call VdpWriteReg
.w0:
    in a, (VDP_CTRL)
    bit 6, a
    jr nz, .w0
.w1:
    in a, (VDP_CTRL)
    bit 6, a
    jr z, .w1
    xor a : ld c, 15 : jp VdpWriteReg

; -----------------------------------------------------------------------------
; VdpClearRect: Fill rectangle on Page 0 using HMMV
;   RamCmd+4=DX(2), +6=DY(2), +8=NX(2), +10=NY(2), +12=CLR(byte, 2px packed)
; -----------------------------------------------------------------------------
VdpFillRect:
    ; Caller fills DX, DY, NX, NY, CLR in RamCmd; sets ARG=0, CMD=0xC0
    xor a
    ld (RamCmd + 13), a
    ld a, 0xC0              ; HMMV
    ld (RamCmd + 14), a
    ld hl, RamCmd
    jp VdpExecCmd

VdpClearScreen:
    ld hl, 0   : ld (RamCmd + 4), hl   ; DX = 0
    ld hl, 0   : ld (RamCmd + 6), hl   ; DY = 0
    ld hl, 512 : ld (RamCmd + 8), hl   ; NX = 512
    ld hl, 212 : ld (RamCmd + 10), hl  ; NY = 212
    ld a, 0x11 : ld (RamCmd + 12), a   ; Color 1 (Black)
    call VdpFillRect
    jp VdpWaitCmd

; -----------------------------------------------------------------------------
; VdpUploadAtlas: Upload 24 tiles (32x16) to Page 1 Y=256..287,
;                 and 16 4-color sprites (32x16) to Page 1 Y=288..303.
; -----------------------------------------------------------------------------
VdpUploadAtlas:
    ; 1. Map Bank 2 at 0x8000 -> upload 24 map tiles (tiles32x16.bin)
    ld a, 2
    ld (0x7000), a
    ld hl, PaletteData
    call VdpLoadPalette

    ld ix, Tile32x16Data
    xor a                   ; tile id 0..23
.t_lp:
    push af
    ; row = A >> 4 (0 or 1), col = A & 15
    ld b, a
    and 0x0F
    add a, a : add a, a : add a, a : add a, a  ; col * 16 = X_byte
    ld d, a
    ld a, b
    and 0x10                ; 0 or 16
    ld l, a
    ld h, 1                 ; HL = 256 + row*16
    call .upload_one_32x16
    pop af
    inc a
    cp 24
    jr nz, .t_lp

    ; 2. Map Bank 3 at 0xA000 -> upload 16 4-color sprites to Y=288..303
    ld a, 3
    ld (0x7800), a
    ld ix, Spr32x16Data
    xor a                   ; spr id 0..15
.s_lp:
    push af
    add a, a : add a, a : add a, a : add a, a  ; col * 16 = X_byte
    ld d, a
    ld hl, 288              ; Y = 288 (Row 2 of Page 1 atlas)
    call .upload_one_32x16
    pop af
    inc a
    cp 16
    jr nz, .s_lp
    ret

; Upload 16 rows x 16 bytes from IX to (X_byte=D, Y=HL)
.upload_one_32x16:
    ld b, 16
.u_row:
    push bc
    push hl
    push de
    call VdpSetWriteXY
    ld b, 16
.u_col:
    ld a, (ix+0)
    out (VDP_DATA), a
    inc ix
    djnz .u_col
    pop de
    pop hl
    inc hl
    pop bc
    djnz .u_row
    ret

; -----------------------------------------------------------------------------
; BlitTileHMMM: Copy 32x16 map tile A (0..23) from Page 1 atlas to (DX=HL, DY=DE)
; -----------------------------------------------------------------------------
BlitTileHMMM:
    push af
    ld (RamCmd + 4), hl     ; DX
    ld (RamCmd + 6), de     ; DY
    pop af
    ld b, a
    and 0x0F
    ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl ; *32
    ld (RamCmd + 0), hl     ; SX
    ld a, b
    and 0x10                ; 0 or 16
    ld l, a : ld h, 1       ; SY = 256 + row*16
    ld (RamCmd + 2), hl
    ld hl, 32 : ld (RamCmd + 8), hl
    ld hl, 16 : ld (RamCmd + 10), hl
    xor a : ld (RamCmd + 12), a
    ld (RamCmd + 13), a
    ld a, 0xD0              ; HMMM (fastest 2px/byte copy)
    ld (RamCmd + 14), a
    ld hl, RamCmd
    jp VdpExecCmd

; -----------------------------------------------------------------------------
; BlitSpriteLMMM: Overlay 32x16 4-color sprite A (0..15) with Color 0 transparent
;   at (DX=HL, DY=DE) on Page 0 using LMMM + TIMP (CMD=0x98)
; -----------------------------------------------------------------------------
BlitSpriteLMMM:
    push af
    ld (RamCmd + 4), hl     ; DX
    ld (RamCmd + 6), de     ; DY
    pop af
    and 0x0F
    ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl : add hl, hl : add hl, hl ; *32
    ld (RamCmd + 0), hl     ; SX
    ld hl, 288
    ld (RamCmd + 2), hl     ; SY = 288
    ld hl, 32 : ld (RamCmd + 8), hl
    ld hl, 16 : ld (RamCmd + 10), hl
    xor a : ld (RamCmd + 12), a
    ld (RamCmd + 13), a
    ld a, 0x98              ; LMMM + TIMP (transparent color 0!)
    ld (RamCmd + 14), a
    ld hl, RamCmd
    jp VdpExecCmd

; -----------------------------------------------------------------------------
; PrintStr: Draw null-terminated ASCII string on SCREEN 7 Page 0
;   B = X_col (0..63, each char 8px = 4 bytes)
;   C = Y_px  (0..203)
;   DE = string ptr (in Bank 2 or RAM)
;   A = fg color (1..15, bg = 1 Black)
; -----------------------------------------------------------------------------
PrintStr:
    ld (VarTxtFg), a
    ld a, b
    add a, a : add a, a     ; X_byte = X_col * 4
    ld (VarTxtXb), a
    ld a, c
    ld (VarTxtY), a

    call VdpWaitCmd
    ld a, 2
    ld (0x7000), a          ; Ensure Bank 2 (Font8x8Data) mapped at 0x8000

.ch_lp:
    ld a, (de)
    or a
    ret z
    inc de
    push de

    sub 32
    and 0x3F
    ld l, a : ld h, 0
    add hl, hl : add hl, hl : add hl, hl  ; *8
    ld de, Font8x8Data
    add hl, de              ; HL = glyph ptr (8 bytes)

    ld a, (VarTxtY)
    ld e, a                 ; E = current Y
    ld b, 8
.row_lp:
    push bc
    push hl
    push de
    ld l, e : ld h, 0
    ld a, (VarTxtXb)
    ld d, a
    call VdpSetWriteXY
    pop de
    pop hl
    ld c, (hl)              ; C = 8-bit glyph row
    inc hl
    ; Emit 4 bytes (8 pixels, 2px per byte)
    ld b, 4
.px_lp:
    ld a, 0x11              ; default bg=1, bg=1
    rlc c
    jr nc, .p_hi0
    ld a, (VarTxtFg)
    rlca : rlca : rlca : rlca
    or 0x01
.p_hi0:
    rlc c
    jr nc, .p_lo0
    and 0xF0
    ld d, a
    ld a, (VarTxtFg)
    or d
.p_lo0:
    out (VDP_DATA), a
    djnz .px_lp
    inc e
    pop bc
    djnz .row_lp

    ld a, (VarTxtXb)
    add a, 4
    ld (VarTxtXb), a
    pop de
    jr .ch_lp

; -----------------------------------------------------------------------------
; PrintNum5: Print 16-bit HL as 5-digit decimal at X_col=B, Y_px=C, color=15
; -----------------------------------------------------------------------------
PrintNum5:
    push bc
    push de
    ld de, BufNumStr
    ld bc, 10000 : call .dig
    ld bc, 1000  : call .dig
    ld bc, 100   : call .dig
    ld bc, 10    : call .dig
    ld a, l
    add a, '0'
    ld (de), a
    inc de
    xor a
    ld (de), a
    pop de
    pop bc
    ld de, BufNumStr
    ld a, 15
    jp PrintStr
.dig:
    ld a, '0' - 1
.dl:
    inc a
    or a
    sbc hl, bc
    jr nc, .dl
    add hl, bc
    ld (de), a
    inc de
    ret

; =============================================================================
; PSG AY-3-8910 Sound Engine (PC-88 LEVEL 2.0 SSG Fanfare & SFX)
; =============================================================================
PsgWrite:
    out (PSG_REG), a
    ld a, e
    out (PSG_WR), a
    ret

SoundInit:
    ld a, 7 : ld e, 0xB8 : call PsgWrite
    ld a, 8 : ld e, 0    : call PsgWrite
    ld a, 9 : ld e, 0    : call PsgWrite
    ld a, 10: ld e, 0    : call PsgWrite
    xor a
    ld (VarSfxType), a
    ld (VarSfxTick), a
    ld (VarBgmActive), a
    ret

SoundPlaySfx:
    ld (VarSfxType), a
    ld a, 12
    ld (VarSfxTick), a
    ret

SoundStartFanfare:
    ld a, 1
    ld (VarBgmActive), a
    xor a
    ld (VarBgmPos), a
    ld a, 1
    ld (VarBgmTick), a
    ret

SoundUpdate:
    ld a, (VarBgmActive)
    or a
    jr z, .upd_sfx
    ld a, (VarBgmTick)
    dec a
    ld (VarBgmTick), a
    jr nz, .upd_sfx
    ld a, (VarBgmPos)
    ld l, a : ld h, 0
    add hl, hl : add hl, hl
    ld de, FanfareNotes
    add hl, de
    ld a, (hl)
    cp 0xFF
    jr z, .bgm_done
    ld e, a : ld a, 0 : call PsgWrite
    inc hl
    ld e, (hl) : ld a, 1 : call PsgWrite
    inc hl
    ld a, (hl) : ld (VarBgmTick), a
    inc hl
    ld e, (hl) : ld a, 8 : call PsgWrite
    ld a, (VarBgmPos) : inc a : ld (VarBgmPos), a
    jr .upd_sfx
.bgm_done:
    xor a : ld (VarBgmActive), a
    ld a, 8 : ld e, 0 : call PsgWrite

.upd_sfx:
    ld a, (VarSfxTick)
    or a
    ret z
    dec a
    ld (VarSfxTick), a
    jr nz, .sfx_run
    ld a, 9 : ld e, 0 : call PsgWrite
    xor a : ld (VarSfxType), a
    ret
.sfx_run:
    ld b, a
    ld a, (VarSfxType)
    cp 1 : jp z, .sfx_step
    cp 2 : jp z, .sfx_bump
    cp 3 : jp z, .sfx_item
    cp 4 : jp z, .sfx_hit
    cp 5 : jp z, .sfx_magic
    ld a, b : add a, a : add a, a
    ld e, a : ld a, 2 : call PsgWrite
    ld a, 3 : ld e, 0 : call PsgWrite
    ld a, 9 : ld e, 12: call PsgWrite
    ret
.sfx_step:
    ld a, b : cp 10 : jp c, .sfx_mute
    ld a, 2 : ld e, 0x80 : call PsgWrite
    ld a, 3 : ld e, 0x01 : call PsgWrite
    ld a, 9 : ld e, 6    : call PsgWrite
    ret
.sfx_bump:
    ld a, 2 : ld e, 0xC0 : call PsgWrite
    ld a, 3 : ld e, 0x03 : call PsgWrite
    ld a, 9 : ld e, 9    : call PsgWrite
    ret
.sfx_item:
    ld a, 14 : sub b : add a, a : add a, a : add a, a : ld e, a
    ld a, 0xF0 : sub e : ld e, a
    ld a, 2 : call PsgWrite
    ld a, 3 : ld e, 0 : call PsgWrite
    ld a, 9 : ld e, 11: call PsgWrite
    ret
.sfx_hit:
    ld a, b : rrca : and 0x07 : add a, 1 : ld e, a
    ld a, 3 : call PsgWrite
    ld a, 2 : ld e, 0x40 : call PsgWrite
    ld a, 9 : ld e, 13   : call PsgWrite
    ret
.sfx_magic:
    ld a, b : rlca : rlca : rlca : ld e, a
    ld a, 2 : call PsgWrite
    ld a, 3 : ld e, 0x01 : call PsgWrite
    ld a, 9 : ld e, 11   : call PsgWrite
    ret
.sfx_mute:
    ld a, 9 : ld e, 0 : call PsgWrite
    ret

FanfareNotes:
    db 0xD5, 0x00, 8, 12
    db 0xA8, 0x00, 8, 12
    db 0x8E, 0x00, 8, 12
    db 0x6A, 0x00, 14, 13
    db 0x8E, 0x00, 6, 12
    db 0x6A, 0x00, 22, 13
    db 0x00, 0x00, 6, 0
    db 0xBD, 0x00, 8, 12
    db 0x9F, 0x00, 8, 12
    db 0x7E, 0x00, 8, 12
    db 0x5F, 0x00, 22, 13
    db 0xFF
