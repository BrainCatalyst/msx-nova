; =============================================================================
; vdp.asm - TMS9918A SCREEN 2 Low-level Driver (MSX1 / C-BIOS compatible)
;   VRAM Map (16KB):
;     0x0000 - 0x17FF : PGT (Pattern Generator Table, 3 banks x 2048B)
;     0x1800 - 0x1AFF : PNT (Pattern Name Table, 32 x 24 = 768B)
;     0x1B00 - 0x1B7F : SAT (Sprite Attribute Table, 128B)
;     0x2000 - 0x37FF : PCT (Pattern Color Table, 3 banks x 2048B)
;     0x3800 - 0x3FFF : SGT (Sprite Pattern Generator Table, 2048B)
; =============================================================================

VDP_DATA    equ 0x98
VDP_CTRL    equ 0x99

; TMS9918A Colors
COL_BLACK   equ 0x01
COL_GREEN   equ 0x02
COL_DBLUE   equ 0x04
COL_DRED    equ 0x06
COL_CYAN    equ 0x07
COL_RED     equ 0x08
COL_DYEL    equ 0x0A
COL_LYEL    equ 0x0B
COL_GRAY    equ 0x0E
COL_WHITE   equ 0x0F

; -----------------------------------------------------------------------------
; VdpWriteReg: Write value E to VDP Register A
; -----------------------------------------------------------------------------
VdpWriteReg:
    ld c, a
    ld a, e
    out (VDP_CTRL), a
    ld a, c
    or 0x80
    out (VDP_CTRL), a
    ret

; -----------------------------------------------------------------------------
; VdpSetWriteAddr: Set 14-bit VRAM write address in HL (0x0000..0x3FFF)
; -----------------------------------------------------------------------------
VdpSetWriteAddr:
    ld a, l
    out (VDP_CTRL), a
    ld a, h
    and 0x3F
    or 0x40
    out (VDP_CTRL), a
    ret

; -----------------------------------------------------------------------------
; VdpSetReadAddr: Set 14-bit VRAM read address in HL (0x0000..0x3FFF)
; -----------------------------------------------------------------------------
VdpSetReadAddr:
    ld a, l
    out (VDP_CTRL), a
    ld a, h
    and 0x3F
    out (VDP_CTRL), a
    ret

; -----------------------------------------------------------------------------
; VdpInitScreen2: Initialize TMS9918A into SCREEN 2 (256x192, 8x8 sprites)
; -----------------------------------------------------------------------------
VdpInitScreen2:
    ld a, 2
    call 0x005F             ; BIOS CHGMOD (SCREEN 2)
    di
    ld e, 0x02              ; R#0: M3=1 (Graphics II)
    xor a
    call VdpWriteReg
    ld e, 0x80              ; R#1: 16K, Blanked, IE0=0, 8x8 sprites
    ld a, 1
    call VdpWriteReg
    ld e, 0x06              ; R#2: PNT = 0x1800
    ld a, 2
    call VdpWriteReg
    ld e, 0xFF              ; R#3: PCT = 0x2000 (full 3 banks)
    ld a, 3
    call VdpWriteReg
    ld e, 0x03              ; R#4: PGT = 0x0000 (full 3 banks)
    ld a, 4
    call VdpWriteReg
    ld e, 0x36              ; R#5: SAT = 0x1B00
    ld a, 5
    call VdpWriteReg
    ld e, 0x07              ; R#6: SGT = 0x3800
    ld a, 6
    call VdpWriteReg
    ld e, 0x01              ; R#7: Border = Black
    ld a, 7
    call VdpWriteReg

    ; Clear PGT (0x0000..0x17FF)
    ld hl, 0x0000
    ld bc, 0x1800
    xor a
    call VdpFillBytes

    ; Clear PNT & SAT (0x1800..0x1FFF)
    ld hl, 0x1800
    ld bc, 0x0800
    xor a
    call VdpFillBytes

    ; Init PCT (0x2000..0x37FF) with White on Black (0xF1)
    ld hl, 0x2000
    ld bc, 0x1800
    ld a, 0xF1
    call VdpFillBytes

    ; Clear SGT (0x3800..0x3FFF)
    ld hl, 0x3800
    ld bc, 0x0800
    xor a
    call VdpFillBytes

    ; Hide all sprites
    ld hl, 0x1B00
    call VdpSetWriteAddr
    ld a, 0xD0
    out (VDP_DATA), a
    ret

; -----------------------------------------------------------------------------
; VdpDisplayOn: Enable display (IE0=0, polling VSYNC via S#0 bit7)
; -----------------------------------------------------------------------------
VdpDisplayOn:
    ld e, 0xC0              ; 16K, Display ON, IE0=0, 8x8 sprites
    ld a, 1
    jp VdpWriteReg

; -----------------------------------------------------------------------------
; VdpSetBorder: Set border/backdrop color A (1..15)
; -----------------------------------------------------------------------------
VdpSetBorder:
    ld e, a
    ld a, 7
    jp VdpWriteReg

; -----------------------------------------------------------------------------
; VdpWriteBytes: Copy BC bytes from DE to VRAM HL
; -----------------------------------------------------------------------------
VdpWriteBytes:
    call VdpSetWriteAddr
    ex de, hl
.loop:
    ld a, (hl)
    out (VDP_DATA), a
    inc hl
    dec bc
    ld a, b
    or c
    jr nz, .loop
    ret

; -----------------------------------------------------------------------------
; VdpFillBytes: Fill BC bytes at VRAM HL with value A
; -----------------------------------------------------------------------------
VdpFillBytes:
    push af
    call VdpSetWriteAddr
    pop af
    ld d, a
.flp:
    ld a, d
    out (VDP_DATA), a
    dec bc
    ld a, b
    or c
    jr nz, .flp
    ret

; -----------------------------------------------------------------------------
; WaitVSync: Wait for next VBLANK (S#0 bit 7 == 1, with IE0=0)
; -----------------------------------------------------------------------------
WaitVSync:
    push af
    in a, (VDP_CTRL)        ; clear any pending F flag
.w_in:
    in a, (VDP_CTRL)
    and 0x80
    jr z, .w_in
    pop af
    ret
