; =============================================================================
; sound.asm - Phase 5 Full PSG 3ch (AY-3-8910) BGM & SFX Driver (C-BIOS safe)
;   - 3-Channel BGM (Ch A=Lead w/ envelope, Ch B=Harmony/Arp, Ch C=Walking Bass)
;   - Ch C seamlessly ducks for SFX (1..8) and automatically resumes Bass!
;   - 8 Full Compositions in Bank 15 (0=Title, 1=Castle, 2=Town, 3=Field,
;     4=Dungeon, 5=Battle, 6=Boss, 7=Ending)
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
; SoundInit: Initialize PSG channels (Tone ABC ON, Noise OFF, C-BIOS safe)
; -----------------------------------------------------------------------------
SoundInit:
    ld e, 0xB8              ; 1011 1000b: PortA=in, PortB=out, Tone ABC=ON, Noise=OFF
    ld a, 7
    call PsgWrite
    xor a
    ld (VarBgmPos), a
    ld (VarBgmTick), a
    ld (VarSfxType), a
    ld (VarSfxTick), a
    ld (VarBgmMuted), a
    ld a, 0xFF
    ld (VarBgmId), a
    call SoundMuteAll
    ret

SoundMuteAll:
    ld e, 0
    ld a, 8
    call PsgWrite
    ld e, 0
    ld a, 9
    call PsgWrite
    ld e, 0
    ld a, 10
    jp PsgWrite

SoundMuteBgm:
    ld a, 1
    ld (VarBgmMuted), a
    ld e, 0
    ld a, 8
    call PsgWrite
    ld e, 0
    ld a, 9
    call PsgWrite
    ld a, (VarSfxType)
    or a
    ret nz
    ld e, 0
    ld a, 10
    jp PsgWrite

; -----------------------------------------------------------------------------
; SoundPlayMapBgm: Automatically select BGM for VarCurrentMap (0..11)
;   Map 0       -> 1 (Castle)
;   Map 1       -> 3 (Overworld)
;   Maps 2,4,5,7,8 -> 2 (Town/Village)
;   Maps 3,6,9,10,11 -> 4 (Dungeon/Ruins/Charlock)
; -----------------------------------------------------------------------------
SoundPlayMapBgm:
    ld a, (VarCurrentMap)
    cp 14
    jr c, .ok_m
    xor a
.ok_m:
    ld e, a
    ld d, 0
    ld hl, MapBgmTbl
    add hl, de
    ld a, (hl)
    jp SoundPlayBgm

MapBgmTbl:
    db 1, 3, 2, 4, 2, 2, 4, 2, 2, 4, 4, 4, 1, 1

; -----------------------------------------------------------------------------
; SoundPlayBgm: Start BGM A (0..7) from Bank 15 (no-op if already playing)
; -----------------------------------------------------------------------------
SoundPlayBgm:
    ld b, a
    ld a, (VarBgmMuted)
    or a
    jr nz, .force_start
    ld a, (VarBgmId)
    cp b
    ret z
.force_start:
    ld a, b
    ld (VarBgmId), a
    xor a
    ld (VarBgmMuted), a
    ld (VarBgmPos), a
    ld (VarBgmTick), a

    ; Read 11-byte song header from Bank 15 into RAM
    ld a, 15
    ld (0x7800), a
    ld a, b
    add a, a
    ld e, a
    ld d, 0
    ld hl, BgmSongTable
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ex de, hl
    ld de, VarBgmTempo
    ld bc, 11
    ldir
    ret

; -----------------------------------------------------------------------------
; SoundPlaySfx: Trigger SFX A (1=Step, 2=Bump, 3=Confirm, 4=Hit, 5=Heal/Spell,
;   6=Defeat, 7=Victory/LvUp Fanfare, 8=Enemy Fire/Spell)
; -----------------------------------------------------------------------------
SoundPlaySfx:
    ld (VarSfxType), a
    xor a
    ld (VarSfxTick), a
    ret

; -----------------------------------------------------------------------------
; SoundUpdate: Call once per frame (60Hz)
; -----------------------------------------------------------------------------
SoundUpdate:
    call .update_bgm
    jp .update_sfx

; --- 3-Channel PSG BGM Sequencer (Bank 15) ---
.update_bgm:
    ld a, (VarBgmMuted)
    or a
    ret nz
    ld a, (VarBgmId)
    cp 8
    ret nc

    ld a, (VarBgmTick)
    or a
    jr z, .bgm_next_step
    dec a
    ld (VarBgmTick), a

    ; Gentle attack->decay volume envelope on Ch A & Ch B!
    ld b, a
    ld a, (VarBgmTempo)
    srl a
    cp b
    ret nz
    ; Halfway through step -> soften Ch A & Ch B by -2 for crisp articulation
    ld a, (VarBgmCurVolA)
    cp 3
    jr c, .env_b
    sub 2
    ld e, a
    ld a, 8
    call PsgWrite
.env_b:
    ld a, (VarBgmCurVolB)
    cp 3
    ret c
    sub 2
    ld e, a
    ld a, 9
    jp PsgWrite

.bgm_next_step:
    ld a, (VarBgmTempo)
    ld (VarBgmTick), a

    ; Map Bank 15 to 0xA000-0xBFFF
    ld a, 15
    ld (0x7800), a

    ; Step index = VarBgmPos (advance modulo VarBgmLenMask)
    ld a, (VarBgmPos)
    ld c, a
    inc a
    ld hl, VarBgmLenMask
    and (hl)
    ld (VarBgmPos), a

    ; --- Channel A (Lead) ---
    ld l, c
    ld h, 0
    add hl, hl
    ld de, (VarBgmPtrA)
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ld a, d
    and e
    cp 0xFF                 ; 0xFFFF = tie/sustain!
    jr z, .do_ch_b
    ld a, d
    or e
    jr z, .rest_a
    xor a                   ; R#0 Ch A fine
    call PsgWrite
    ld e, d
    ld a, 1                 ; R#1 Ch A coarse
    call PsgWrite
    ld a, (VarBgmVolA)
    ld (VarBgmCurVolA), a
    ld e, a
    ld a, 8
    call PsgWrite
    jr .do_ch_b
.rest_a:
    xor a
    ld (VarBgmCurVolA), a
    ld e, 0
    ld a, 8
    call PsgWrite

    ; --- Channel B (Harmony / Arpeggio) ---
.do_ch_b:
    ld l, c
    ld h, 0
    add hl, hl
    ld de, (VarBgmPtrB)
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ld a, d
    and e
    cp 0xFF
    jr z, .do_ch_c
    ld a, d
    or e
    jr z, .rest_b
    ld a, 2                 ; R#2 Ch B fine
    call PsgWrite
    ld e, d
    ld a, 3                 ; R#3 Ch B coarse
    call PsgWrite
    ld a, (VarBgmVolB)
    ld (VarBgmCurVolB), a
    ld e, a
    ld a, 9
    call PsgWrite
    jr .do_ch_c
.rest_b:
    xor a
    ld (VarBgmCurVolB), a
    ld e, 0
    ld a, 9
    call PsgWrite

    ; --- Channel C (Walking Bass; skipped while SFX active on Ch C!) ---
.do_ch_c:
    ld a, (VarSfxType)
    or a
    ret nz
    ld l, c
    ld h, 0
    add hl, hl
    ld de, (VarBgmPtrC)
    add hl, de
    ld e, (hl)
    inc hl
    ld d, (hl)
    ld a, d
    and e
    cp 0xFF
    ret z
    ld a, d
    or e
    jr z, .rest_c
    ld a, 4                 ; R#4 Ch C fine
    call PsgWrite
    ld e, d
    ld a, 5                 ; R#5 Ch C coarse
    call PsgWrite
    ld a, (VarBgmVolC)
    ld e, a
    ld a, 10
    jp PsgWrite
.rest_c:
    ld e, 0
    ld a, 10
    jp PsgWrite

; =============================================================================
; SFX Sequencer (Ch C — 8 Distinct Classic RPG Sound Effects & Fanfares)
; =============================================================================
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
    jr z, .sfx_confirm
    dec a
    jr z, .sfx_hit
    dec a
    jp z, .sfx_heal
    dec a
    jp z, .sfx_defeat
    dec a
    jp z, .sfx_fanfare
    jp .sfx_fire

; SFX 1: Soft cursor / step blip
.sfx_step:
    ld a, c
    cp 2
    jp nc, .sfx_end
    ld e, 0x90
    ld a, 4
    call PsgWrite
    ld e, 0x01
    ld a, 5
    call PsgWrite
    ld e, 6
    ld a, 10
    jp PsgWrite

; SFX 2: Low bump / error thud
.sfx_bump:
    ld a, c
    cp 5
    jp nc, .sfx_end
    ld e, 0xD0
    ld a, 4
    call PsgWrite
    ld e, 0x05
    ld a, 5
    call PsgWrite
    ld e, 8
    ld a, 10
    jp PsgWrite

; SFX 3: Confirm / Stairs / Slash crisp chime
.sfx_confirm:
    ld a, c
    cp 10
    jp nc, .sfx_end
    cp 4
    jr c, .cf_1
    ld e, 0x6B              ; A5
    ld d, 0x00
    jr .cf_out
.cf_1:
    ld e, 0x8E              ; E5
    ld d, 0x00
.cf_out:
    ld a, 4
    call PsgWrite
    ld e, d
    ld a, 5
    call PsgWrite
    ld e, 10
    ld a, 10
    jp PsgWrite

; SFX 4: Hit / Poison descending crunch
.sfx_hit:
    ld a, c
    cp 12
    jp nc, .sfx_end
    ld a, c
    add a, a
    add a, a
    add a, a
    add a, 0x40
    ld e, a
    ld a, 4
    call PsgWrite
    ld e, 0x03
    ld a, 5
    call PsgWrite
    ld e, 10
    ld a, 10
    jp PsgWrite

; SFX 5: Heal / Spell / Chest shimmering rising arpeggio (C5 -> E5 -> G5 -> C6)
.sfx_heal:
    ld a, c
    cp 20
    jp nc, .sfx_end
    cp 15
    jr nc, .hl_4
    cp 10
    jr nc, .hl_3
    cp 5
    jr nc, .hl_2
    ld e, 0xD5              ; C5
    ld d, 0x00
    jr .hl_out
.hl_2:
    ld e, 0xAA              ; E5
    ld d, 0x00
    jr .hl_out
.hl_3:
    ld e, 0x8E              ; G5
    ld d, 0x00
    jr .hl_out
.hl_4:
    ld e, 0x6B              ; C6
    ld d, 0x00
.hl_out:
    ld a, 4
    call PsgWrite
    ld e, d
    ld a, 5
    call PsgWrite
    ld e, 10
    ld a, 10
    jp PsgWrite

; SFX 6: Defeat descending minor jingle (D4 -> C4 -> Bb3 -> A3)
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
    ld e, 0x7C              ; D4
    ld d, 0x01
    jr .df_out
.df_2:
    ld e, 0xAB              ; C4
    ld d, 0x01
    jr .df_out
.df_3:
    ld e, 0xDF              ; Bb3
    ld d, 0x01
    jr .df_out
.df_4:
    ld e, 0xFC              ; A3
    ld d, 0x01
.df_out:
    ld a, 4
    call PsgWrite
    ld e, d
    ld a, 5
    call PsgWrite
    ld e, 11
    ld a, 10
    jp PsgWrite

; SFX 7: Victory / Level-Up Bright Fanfare (G4 -> C5 -> E5 -> G5 -> E5 -> C6!)
.sfx_fanfare:
    ld a, c
    cp 40
    jp nc, .sfx_end
    cp 26
    jr nc, .fn_6
    cp 20
    jr nc, .fn_5
    cp 15
    jr nc, .fn_4
    cp 10
    jr nc, .fn_3
    cp 5
    jr nc, .fn_2
    ld e, 0x1E              ; G4 (0x011E)
    ld d, 0x01
    jr .fn_out
.fn_2:
    ld e, 0xD5              ; C5
    ld d, 0x00
    jr .fn_out
.fn_3:
    ld e, 0xA9              ; E5
    ld d, 0x00
    jr .fn_out
.fn_4:
    ld e, 0x8E              ; G5
    ld d, 0x00
    jr .fn_out
.fn_5:
    ld e, 0xA9              ; E5
    ld d, 0x00
    jr .fn_out
.fn_6:
    ld e, 0x6A              ; C6
    ld d, 0x00
.fn_out:
    ld a, 4
    call PsgWrite
    ld e, d
    ld a, 5
    call PsgWrite
    ld e, 12
    ld a, 10
    jp PsgWrite

; SFX 8: Enemy Fire Breath / Spell Whoosh (rapid tone+noise sweep)
.sfx_fire:
    ld a, c
    cp 18
    jp nc, .sfx_fire_end
    ; Enable Noise on Ch C (R#7 = 0x98: Tone ABC ON, Noise C ON)
    ld e, 0x98
    ld a, 7
    call PsgWrite
    ld a, c
    add a, 4
    ld e, a
    ld a, 6                 ; R#6 Noise Period sweep
    call PsgWrite
    ld a, c
    add a, a
    add a, a
    add a, 0x60
    ld e, a
    ld a, 4
    call PsgWrite
    ld e, 0x01
    ld a, 5
    call PsgWrite
    ld e, 11
    ld a, 10
    jp PsgWrite
.sfx_fire_end:
    ld e, 0xB8              ; Restore pure Tone ABC ON, Noise OFF
    ld a, 7
    call PsgWrite
.sfx_end:
    xor a
    ld (VarSfxType), a
    ld e, 0
    ld a, 10
    jp PsgWrite
