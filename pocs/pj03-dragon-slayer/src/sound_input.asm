; =============================================================================
; src/sound_input.asm - Shared PSG AY-3-8910 Sound + Keyboard & Joystick Driver
;   C-BIOS compatible (direct I/O ports 0xA0..0xA2, 0xA9..0xAA)
;   NOTE: Joystick Port 1 uses PSG R#15 = 0xBF (pins 6/7 HIGH/released)
; =============================================================================

PSG_REG     equ 0xA0
PSG_WR      equ 0xA1
PSG_RD      equ 0xA2

ReadKeyRow:
    ld b, a
    in a, (0xAA) : and 0xF0 : or b : out (0xAA), a
    in a, (0xA9) : cpl : ret

; Returns Row 8 bit format: Bit0=SPACE/TRG_A, Bit4=LEFT, Bit5=UP, Bit6=DOWN, Bit7=RIGHT
ReadInputCombined:
    in a, (0xAA) : and 0xF0 : or 8 : out (0xAA), a
    in a, (0xA9) : cpl : ld c, a

    ; Joystick Port 1: R#15 = 0xBF (Port 1 select, pins 6/7 HIGH)
    ld a, 15 : out (PSG_REG), a : ld a, 0xBF : out (PSG_WR), a
    ld a, 14 : out (PSG_REG), a : in a, (PSG_RD) : cpl : and 0x3F : ld b, a
    ld a, c
    bit 0, b : jr z, .j1 : set 5, a  ; UP
.j1: bit 1, b : jr z, .j2 : set 6, a ; DOWN
.j2: bit 2, b : jr z, .j3 : set 4, a ; LEFT
.j3: bit 3, b : jr z, .j4 : set 7, a ; RIGHT
.j4: bit 4, b : jr z, .j5 : set 0, a ; TRG A -> SPACE
.j5: ret

CheckMagicKeys:
    ld a, (VarMgcCd) : or a : jr z, .go
    dec a : ld (VarMgcCd), a : ret
.go:
    ld a, 3 : call ReadKeyRow
    bit 7, a : jr nz, .mj
    bit 0, a : jr nz, .mc
    bit 3, a : jr nz, .mf
    ld a, 4 : call ReadKeyRow
    bit 7, a : jr nz, .mr
    bit 2, a : jr nz, .mm
    bit 1, a : jr nz, .ml
    ld a, 5 : call ReadKeyRow
    bit 5, a : jr nz, .mx
    bit 7, a : jr nz, .mz
    ret
.mj: ld a, 0 : jr .dm
.mr: ld a, 1 : jr .dm
.mm: ld a, 2 : jr .dm
.mc: ld a, 3 : jr .dm
.mx: ld a, 4 : jr .dm
.mz: ld a, 5 : jr .dm
.ml: ld a, 6 : jr .dm
.mf: ld a, 7
.dm:
    push af : ld a, 16 : ld (VarMgcCd), a : pop af
    jp GameCastMagic

PsgWrite:
    out (PSG_REG), a : ld a, e : out (PSG_WR), a : ret

SoundInit:
    ld a, 7 : ld e, 0xB8 : call PsgWrite   ; Tone A, B, C ON
    ld a, 8 : ld e, 0 : call PsgWrite
    ld a, 9 : ld e, 0 : call PsgWrite
    ld a, 10: ld e, 0 : call PsgWrite
    xor a : ld (VarSfxType), a : ld (VarSfxTick), a : ld (VarBgmActive), a : ret

; SFX: 1=step, 2=bump, 3=item/home, 4=hit/zound, 5=magic, 6=clear/crown, 7=ghost_steal
SoundPlaySfx:
    ld (VarSfxType), a : ld a, 12 : ld (VarSfxTick), a : ret

SoundStartFanfare:
    ld a, 1 : ld (VarBgmActive), a : xor a : ld (VarBgmPos), a
    ld a, 1 : ld (VarBgmTick), a : ret

SoundUpdate:
    ld a, (VarBgmActive) : or a : jr z, .upd_sfx
    ld a, (VarBgmTick) : dec a : ld (VarBgmTick), a : jr nz, .upd_sfx
    ld a, (VarBgmPos) : ld l, a : ld h, 0 : add hl, hl : add hl, hl
    ld de, FanfareNotes : add hl, de
    ld a, (hl) : cp 0xFF : jr z, .bgm_done
    ; Ch A melody
    ld e, a : ld a, 0 : call PsgWrite : inc hl
    ld e, (hl) : ld a, 1 : call PsgWrite
    ; Ch C bass octave lower (period * 2)
    ld d, (hl) : dec hl : ld e, (hl) : sla e : rl d
    ld a, 4 : call PsgWrite
    ld e, d : ld a, 5 : call PsgWrite
    inc hl : inc hl
    ld a, (hl) : ld (VarBgmTick), a : inc hl
    ld e, (hl) : ld a, 8 : call PsgWrite
    ld a, e : or a : jr z, .c_m : sub 3 : jr nc, .c_m : xor a
.c_m: ld e, a : ld a, 10 : call PsgWrite
    ld a, (VarBgmPos) : inc a : ld (VarBgmPos), a
    jr .upd_sfx
.bgm_done:
    xor a : ld (VarBgmActive), a
    ld a, 8 : ld e, 0 : call PsgWrite
    ld a, 10 : ld e, 0 : call PsgWrite

.upd_sfx:
    ld a, (VarSfxTick) : or a : ret z
    dec a : ld (VarSfxTick), a : jr nz, .sfx_run
    ld a, 9 : ld e, 0 : call PsgWrite : xor a : ld (VarSfxType), a : ret
.sfx_run:
    ld b, a : ld a, (VarSfxType)
    cp 1 : jp z, .sfx_step
    cp 2 : jp z, .sfx_bump
    cp 3 : jp z, .sfx_item
    cp 4 : jp z, .sfx_hit
    cp 5 : jp z, .sfx_magic
    cp 7 : jp z, .sfx_steal
    ; 6 = crown / stage clear arpeggio
    ld a, b : add a, a : add a, a : ld e, a : ld a, 2 : call PsgWrite
    ld a, 3 : ld e, 0 : call PsgWrite : ld a, 9 : ld e, 13 : call PsgWrite : ret
.sfx_step:
    ld a, b : cp 10 : jp c, .sfx_mute
    ld a, 2 : ld e, 0x80 : call PsgWrite : ld a, 3 : ld e, 0x01 : call PsgWrite
    ld a, 9 : ld e, 6 : call PsgWrite : ret
.sfx_bump:
    ld a, 2 : ld e, 0xC0 : call PsgWrite : ld a, 3 : ld e, 0x03 : call PsgWrite
    ld a, 9 : ld e, 9 : call PsgWrite : ret
.sfx_item:
    ld a, 14 : sub b : add a, a : add a, a : add a, a : ld e, a
    ld a, 0xF0 : sub e : ld e, a : ld a, 2 : call PsgWrite
    ld a, 3 : ld e, 0 : call PsgWrite : ld a, 9 : ld e, 11 : call PsgWrite : ret
.sfx_hit:
    ld a, b : rrca : and 0x07 : add a, 1 : ld e, a : ld a, 3 : call PsgWrite
    ld a, 2 : ld e, 0x40 : call PsgWrite : ld a, 9 : ld e, 13 : call PsgWrite : ret
.sfx_magic:
    ld a, b : rlca : rlca : rlca : ld e, a : ld a, 2 : call PsgWrite
    ld a, 3 : ld e, 0x01 : call PsgWrite : ld a, 9 : ld e, 11 : call PsgWrite : ret
.sfx_steal:
    ld a, 14 : sub b : rlca : rlca : rlca : rlca : ld e, a
    ld a, 2 : call PsgWrite : ld a, 3 : ld e, 0x01 : call PsgWrite
    ld a, 9 : ld e, 12 : call PsgWrite : ret
.sfx_mute:
    ld a, 9 : ld e, 0 : call PsgWrite : ret

FanfareNotes:
    db 0xD5, 0x00, 7, 12   ; C5
    db 0xA8, 0x00, 7, 12   ; E5
    db 0x8E, 0x00, 7, 12   ; G5
    db 0x6A, 0x00, 12, 13  ; C6
    db 0x8E, 0x00, 5, 12   ; G5
    db 0x6A, 0x00, 18, 13  ; C6
    db 0x00, 0x00, 5, 0
    db 0xBD, 0x00, 7, 12   ; D5
    db 0x9F, 0x00, 7, 12   ; F5
    db 0x7E, 0x00, 7, 12   ; A5
    db 0x5F, 0x00, 20, 13  ; D6
    db 0xFF
