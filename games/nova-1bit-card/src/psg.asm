; ============================================================================
; NOVA: CRIMSON ECLIPSE — PSG (AY-3-8910) Sound & Music Driver
; ============================================================================

PSG_INIT:
    CALL BIOS_GICINI
    XOR A
    LD (PSG_SFX_ID), A
    LD (PSG_SFX_TMR), A
    LD (PSG_BGM_STEP), A
    LD (PSG_BGM_TMR), A
    LD A, 1
    LD (PSG_BGM_ON), A
    ; Mixer: Ch A tone ON, Ch B tone ON, Ch C tone+noise OFF initially
    LD A, 7
    LD E, 0xB8              ; 10111000: Tone A,B,C ON; Noise OFF
    CALL BIOS_WRTPSG
    RET

; Trigger SFX: A = SFX_ID
PSG_PLAY_SFX:
    LD (PSG_SFX_ID), A
    LD A, 14
    LD (PSG_SFX_TMR), A
    RET

; Called once per VBlank (60Hz)
PSG_UPDATE:
    ; --- 1. Update Minimal Dark Gothic Arpeggio on Channel A ---
    LD A, (PSG_BGM_ON)
    OR A
    JR Z, .no_bgm
    LD A, (PSG_BGM_TMR)
    OR A
    JR Z, .next_note
    DEC A
    LD (PSG_BGM_TMR), A
    ; Soft decay on Ch A volume
    SRL A
    SRL A
    ADD A, 3
    CP 9
    JR C, .vol_ok
    LD A, 8
.vol_ok:
    LD E, A
    LD A, 8                 ; Reg 8 = Ch A volume
    CALL BIOS_WRTPSG
    JR .upd_sfx
.next_note:
    LD A, 18                ; 18 frames per 8th note (~3.3 notes/sec)
    LD (PSG_BGM_TMR), A
    LD A, (PSG_BGM_STEP)
    INC A
    AND 0x0F
    LD (PSG_BGM_STEP), A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BGM_NOTES
    ADD HL, DE
    LD E, (HL)              ; Fine tune
    LD A, 0
    CALL BIOS_WRTPSG
    INC HL
    LD E, (HL)              ; Coarse tune
    LD A, 1
    CALL BIOS_WRTPSG
    LD A, 8
    LD E, 7                 ; Subtle volume
    CALL BIOS_WRTPSG
    JR .upd_sfx
.no_bgm:
    LD A, 8
    LD E, 0
    CALL BIOS_WRTPSG

    ; --- 2. Update SFX on Channel B & Noise ---
.upd_sfx:
    LD A, (PSG_SFX_TMR)
    OR A
    JR Z, .sfx_off
    DEC A
    LD (PSG_SFX_TMR), A
    LD B, A                 ; B = remaining timer (13..0)
    LD A, (PSG_SFX_ID)
    CP SFX_CURSOR
    JP Z, .sfx_cursor
    CP SFX_SLIDE
    JP Z, .sfx_slide
    CP SFX_SLASH
    JP Z, .sfx_slash
    CP SFX_HURT
    JP Z, .sfx_hurt
    CP SFX_HEAL
    JP Z, .sfx_heal
    CP SFX_PACT
    JP Z, .sfx_pact
    CP SFX_DENY
    JP Z, .sfx_deny
    CP SFX_BOSS
    JP Z, .sfx_boss
.sfx_off:
    LD A, 9
    LD E, 0
    CALL BIOS_WRTPSG
    LD A, 10
    LD E, 0
    CALL BIOS_WRTPSG
    LD A, 7
    LD E, 0xB8
    CALL BIOS_WRTPSG
    RET

.sfx_cursor:
    LD A, B
    CP 11
    JR C, .sfx_off
    LD E, 90
    LD D, 0
    LD A, 10
    JP .play_b_tone

.sfx_slide:
    LD A, B
    CP 9
    JR C, .sfx_off
    LD E, 6                 ; Noise period
    LD A, 6
    CALL BIOS_WRTPSG
    LD A, 7
    LD E, 0x98              ; Noise on Ch C
    CALL BIOS_WRTPSG
    LD A, 10
    LD E, 8
    CALL BIOS_WRTPSG
    RET

.sfx_slash:
    LD A, 14
    SUB B
    ADD A, A
    ADD A, 4
    LD E, A
    LD A, 6                 ; Sweeping noise
    CALL BIOS_WRTPSG
    LD A, 7
    LD E, 0x98
    CALL BIOS_WRTPSG
    LD A, 10
    LD E, B
    CALL BIOS_WRTPSG
    RET

.sfx_hurt:
    LD A, 14
    SUB B
    ADD A, A
    ADD A, A
    ADD A, 180
    LD E, A
    LD D, 2                 ; Low crunch tone
    LD A, 12
    CALL .play_b_tone
    LD E, 24
    LD A, 6
    CALL BIOS_WRTPSG
    LD A, 7
    LD E, 0x98
    CALL BIOS_WRTPSG
    LD A, 10
    LD E, B
    CALL BIOS_WRTPSG
    RET

.sfx_heal:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, 120
    LD E, A
    LD D, 0
    LD A, 11
    JR .play_b_tone

.sfx_pact:
    LD A, B
    AND 1
    ADD A, A
    ADD A, A
    ADD A, 160
    LD E, A
    LD D, 1
    LD A, 12
    JR .play_b_tone

.sfx_deny:
    LD E, 220
    LD D, 3
    LD A, 10
    JR .play_b_tone

.sfx_boss:
    LD E, 200
    LD D, 4
    LD A, 13
    ; fallthrough to .play_b_tone

; Helper: Ch B tone (DE=period, A=vol)
.play_b_tone:
    PUSH AF
    LD A, 2
    CALL BIOS_WRTPSG
    LD A, 3
    LD E, D
    CALL BIOS_WRTPSG
    POP AF
    LD E, A
    LD A, 9
    CALL BIOS_WRTPSG
    RET
