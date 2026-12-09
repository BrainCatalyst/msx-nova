; =============================================================================
; sound.asm - PSG (AY-3-8910) Dark Fantasy BGM & SFX Driver (C-BIOS safe)
; =============================================================================

PSG_REG     equ 0xA0
PSG_DATA    equ 0xA1

; -----------------------------------------------------------------------------
; PsgWrite: Write E to PSG register A
; -----------------------------------------------------------------------------
PsgWrite:
    out (PSG_REG), a
    ld a, e
    out (PSG_DATA), a
    ret

; -----------------------------------------------------------------------------
; SoundInit: Initialize PSG channels (Ch A/B = BGM, Ch C = SFX)
; -----------------------------------------------------------------------------
SoundInit:
    ; R#7 = 0xB8 (1011 1000b: PortA=in, PortB=out, Noise=off, Tone ABC=on)
    ld e, 0xB8
    ld a, 7
    call PsgWrite
    xor a
    ld (VarBgmPos), a
    ld (VarBgmTick), a
    ld (VarSfxType), a
    ld (VarSfxTick), a
    ld e, 0
    ld a, 8
    call PsgWrite
    ld e, 0
    ld a, 9
    call PsgWrite
    ld e, 0
    ld a, 10
    jp PsgWrite

; -----------------------------------------------------------------------------
; SoundPlaySfx: Trigger SFX A (1=Step, 2=Bump, 3=Inspect, 4=Poison, 5=Heal)
; -----------------------------------------------------------------------------
SoundPlaySfx:
    ld (VarSfxType), a
    xor a
    ld (VarSfxTick), a
    ret

; Mute BGM channels A & B (used during defeat jingle)
SoundMuteBgm:
    ld e, 0
    ld a, 8
    call PsgWrite
    ld e, 0
    ld a, 9
    jp PsgWrite

; -----------------------------------------------------------------------------
; SoundUpdate: Call once per frame (60Hz)
; -----------------------------------------------------------------------------
SoundUpdate:
    call .update_bgm
    jp .update_sfx

; --- BGM Sequencer (16-step dark fantasy minor loop, 16 frames/step) ---
.update_bgm:
    ld a, (VarBgmTick)
    or a
    jr z, .bgm_next_note
    dec a
    ld (VarBgmTick), a
    cp 8
    ret nz
    ld e, 4
    ld a, 8
    jp PsgWrite

.bgm_next_note:
    ld a, 16
    ld (VarBgmTick), a
    ld a, (VarBgmPos)
    ld e, a
    inc a
    and 0x0F
    ld (VarBgmPos), a

    ld d, 0
    ld hl, BgmMelodyTbl
    add hl, de
    add hl, de
    ld a, (hl)
    inc hl
    ld h, (hl)
    ld l, a
    ld a, l
    or h
    jr z, .bgm_rest_a
    ld e, l
    xor a                   ; R#0 Ch A fine
    call PsgWrite
    ld e, h
    ld a, 1                 ; R#1 Ch A coarse
    call PsgWrite
    ld e, 6
    ld a, 8
    call PsgWrite
    jr .bgm_ch_b
.bgm_rest_a:
    ld e, 0
    ld a, 8
    call PsgWrite

.bgm_ch_b:
    ld a, (VarBgmPos)
    dec a
    and 0x0C
    rrca
    rrca
    ld e, a
    ld d, 0
    ld hl, BgmBassTbl
    add hl, de
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ld a, 2                 ; R#2 Ch B fine
    call PsgWrite
    ld e, d
    ld a, 3                 ; R#3 Ch B coarse
    call PsgWrite
    ld e, 4
    ld a, 9
    jp PsgWrite

; --- SFX Sequencer (Ch C) ---
.update_sfx:
    ld a, (VarSfxType)
    or a
    ret z
    ld b, a
    ld a, (VarSfxTick)
    inc a
    ld (VarSfxTick), a
    dec a
    ld c, a

    ld a, b
    dec a
    jr z, .sfx_step
    dec a
    jr z, .sfx_bump
    dec a
    jr z, .sfx_inspect
    dec a
    jr z, .sfx_poison
    dec a
    jp z, .sfx_heal
    jp .sfx_defeat

.sfx_step:
    ld a, c
    cp 2
    jp nc, .sfx_end
    ld e, 0x80
    ld a, 4
    call PsgWrite
    ld e, 0x02
    ld a, 5
    call PsgWrite
    ld e, 5
    ld a, 10
    jp PsgWrite

.sfx_bump:
    ld a, c
    cp 4
    jp nc, .sfx_end
    ld e, 0xC0
    ld a, 4
    call PsgWrite
    ld e, 0x05
    ld a, 5
    call PsgWrite
    ld e, 7
    ld a, 10
    jp PsgWrite

.sfx_inspect:
    ld a, c
    cp 10
    jp nc, .sfx_end
    cp 4
    jr c, .ins_1
    ld e, 0x6B              ; High A5
    ld a, 4
    call PsgWrite
    ld e, 0x00
    ld a, 5
    call PsgWrite
    ld e, 9
    ld a, 10
    jp PsgWrite
.ins_1:
    ld e, 0x8E              ; E5
    ld a, 4
    call PsgWrite
    ld e, 0x00
    ld a, 5
    call PsgWrite
    ld e, 9
    ld a, 10
    jp PsgWrite

.sfx_poison:
    ld a, c
    cp 14
    jp nc, .sfx_end
    ld a, c
    add a, a
    add a, a
    add a, 0x40
    ld e, a
    ld a, 4
    call PsgWrite
    ld e, 0x03
    ld a, 5
    call PsgWrite
    ld e, 8
    ld a, 10
    jp PsgWrite

.sfx_heal:
    ld a, c
    cp 18
    jp nc, .sfx_end
    cp 12
    jr nc, .heal_3
    cp 6
    jr nc, .heal_2
    ld e, 0xD5              ; A4
    ld d, 0x00
    jr .heal_out
.heal_2:
    ld e, 0xAA              ; C#5
    ld d, 0x00
    jr .heal_out
.heal_3:
    ld e, 0x8E              ; E5
    ld d, 0x00
.heal_out:
    ld a, 4
    call PsgWrite
    ld e, d
    ld a, 5
    call PsgWrite
    ld e, 9
    ld a, 10
    jp PsgWrite

; SFX 6: Defeat descending minor jingle (48 frames: D4 -> C4 -> Bb3 -> A3)
.sfx_defeat:
    ld a, c
    cp 48
    jp nc, .sfx_end
    cp 36
    jr nc, .df_4
    cp 24
    jr nc, .df_3
    cp 12
    jr nc, .df_2
    ld e, 0x7C              ; D4 (0x017C)
    ld d, 0x01
    jr .df_out
.df_2:
    ld e, 0xAB              ; C4 (0x01AB)
    ld d, 0x01
    jr .df_out
.df_3:
    ld e, 0xDF              ; Bb3 (0x01DF)
    ld d, 0x01
    jr .df_out
.df_4:
    ld e, 0xFC              ; A3 (0x01FC)
    ld d, 0x01
.df_out:
    ld a, 4
    call PsgWrite
    ld e, d
    ld a, 5
    call PsgWrite
    ld e, 10
    ld a, 10
    jp PsgWrite

.sfx_end:
    xor a
    ld (VarSfxType), a
    ld e, 0
    ld a, 10
    jp PsgWrite

; D-minor ambient dark fantasy melody (16 steps, 0=rest)
BgmMelodyTbl:
    dw 0x017C   ; D4
    dw 0x0000
    dw 0x0140   ; F4
    dw 0x00FE   ; A4
    dw 0x011E   ; G4
    dw 0x0000
    dw 0x0140   ; F4
    dw 0x0153   ; E4
    dw 0x017C   ; D4
    dw 0x0000
    dw 0x01AB   ; C4
    dw 0x017C   ; D4
    dw 0x0153   ; E4
    dw 0x0000
    dw 0x00FE   ; A4
    dw 0x0000

BgmBassTbl:
    dw 0x02F8   ; D3
    dw 0x0356   ; C3
    dw 0x03BE   ; Bb2
    dw 0x03F7   ; A2
