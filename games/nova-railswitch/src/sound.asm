; =============================================================================
; sound.asm - 3-Channel AY-3-8910 PSG BGM & Railroad SFX Engine
; =============================================================================

INIT_SOUND:
        XOR A
        LD (BGM_MUTE), A
        LD (BGM_POS), A
        LD (BGM_TIMER), A
        LD (SFX_ID), A
        LD (SFX_TIMER), A
        ; Enable Tone A, B, C; disable noise initially (R7 = %10111000 = $B8)
        LD A, 7
        LD E, $B8
        CALL WRTPSG
        RET

START_BGM:
        XOR A
        LD (BGM_POS), A
        LD A, 1
        LD (BGM_TIMER), A
        RET

STOP_BGM:
        XOR A
        LD (BGM_TIMER), A
        CALL SILENCE_BGM_CH
        RET

SILENCE_BGM_CH:
        LD A, 8
        LD E, 0
        CALL WRTPSG
        LD A, 9
        LD E, 0
        CALL WRTPSG
        RET

; Trigger SFX: A = 1(Clack), 2(Chime), 3(Whistle), 4(Beep), 5(Crash), 6(CloseCall/Win)
PLAY_SFX:
        LD (SFX_ID), A
        CP 5
        JR Z, .psfx_crash
        CP 6
        JR Z, .psfx_zing
        CP 3
        JR Z, .psfx_whistle
        CP 2
        JR Z, .psfx_chime
        LD A, 6
        LD (SFX_TIMER), A
        RET
.psfx_zing:
        LD A, 16
        LD (SFX_TIMER), A
        RET
.psfx_chime:
        LD A, 18
        LD (SFX_TIMER), A
        RET
.psfx_whistle:
        LD A, 22
        LD (SFX_TIMER), A
        RET
.psfx_crash:
        LD A, 45
        LD (SFX_TIMER), A
        RET

UPDATE_SOUND:
        CALL UPDATE_SFX
        LD A, (GAME_STATE)
        CP 1
        RET NZ
        LD A, (BGM_MUTE)
        OR A
        RET NZ
        CALL UPDATE_BGM
        RET

; Channel C + Noise SFX Handler
UPDATE_SFX:
        LD A, (SFX_TIMER)
        OR A
        RET Z
        DEC A
        LD (SFX_TIMER), A
        JR NZ, .usfx_play
        ; End SFX: silence Ch C & disable noise
        LD A, 10
        LD E, 0
        CALL WRTPSG
        LD A, 7
        LD E, $B8
        CALL WRTPSG
        RET

.usfx_play:
        LD B, A                 ; remaining frames
        LD A, (SFX_ID)
        CP 1
        JR Z, .sfx_clack
        CP 2
        JR Z, .sfx_chime
        CP 3
        JR Z, .sfx_whistle
        CP 4
        JR Z, .sfx_beep
        CP 6
        JP Z, .sfx_zing
        ; 5 = Crash (Noise burst + descending volume)
        LD A, 6
        LD E, 24                ; Noise period
        CALL WRTPSG
        LD A, 7
        LD E, $98               ; Enable Noise on Ch C + Tone A/B
        CALL WRTPSG
        LD A, B
        SRL A
        SRL A
        ADD A, 3
        CP 15
        JR C, .cr_v
        LD A, 15
.cr_v:
        LD E, A
        LD A, 10
        CALL WRTPSG
        RET

.sfx_clack:
        ; Short crisp mechanical click
        LD A, 4
        LD E, 90
        CALL WRTPSG
        LD A, 5
        LD E, 0
        CALL WRTPSG
        LD A, 10
        LD E, 13
        CALL WRTPSG
        RET

.sfx_chime:
        ; Two-tone station bell (E5 -> A5)
        LD A, B
        CP 9
        JR C, .ch_hi
        LD E, 170               ; low chime
        JR .ch_out
.ch_hi:
        LD E, 127               ; high chime
.ch_out:
        LD A, 4
        CALL WRTPSG
        LD A, 5
        LD E, 0
        CALL WRTPSG
        LD A, 10
        LD E, 12
        CALL WRTPSG
        RET

.sfx_whistle:
        ; Train whistle (bright high tone)
        LD A, 4
        LD E, 142
        CALL WRTPSG
        LD A, 5
        LD E, 0
        CALL WRTPSG
        LD A, 10
        LD E, 11
        CALL WRTPSG
        RET

.sfx_beep:
        ; Signal hold beep
        LD A, 4
        LD E, 200
        CALL WRTPSG
        LD A, 5
        LD E, 0
        CALL WRTPSG
        LD A, 10
        LD E, 10
        CALL WRTPSG
        RET

.sfx_zing:
        ; Rising sparkling arpeggio for Close Call / Shift Clear
        LD A, B
        ADD A, A
        ADD A, A
        ADD A, 70
        LD E, A
        LD A, 4
        CALL WRTPSG
        LD A, 5
        LD E, 0
        CALL WRTPSG
        LD A, 10
        LD E, 13
        CALL WRTPSG
        RET

; Upbeat 16-step Railroad BGM (Ch A Melody + Ch B Chugging Bass)
UPDATE_BGM:
        LD HL, BGM_TIMER
        DEC (HL)
        RET NZ
        ; Tempo speeds up slightly with LEVEL: 12 - LEVEL/2
        LD A, (LEVEL)
        SRL A
        LD B, A
        LD A, 12
        SUB B
        CP 6
        JR NC, .ub_t
        LD A, 6
.ub_t:
        LD (HL), A

        LD A, (BGM_POS)
        LD C, A
        INC A
        AND 15
        LD (BGM_POS), A

        ; Channel A Melody (2 bytes per note)
        LD A, C
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, BGM_MELODY
        ADD HL, DE
        LD E, (HL)
        LD A, 0
        CALL WRTPSG
        INC HL
        LD E, (HL)
        LD A, 1
        CALL WRTPSG
        LD A, 8
        LD E, 9
        CALL WRTPSG

        ; Channel B Chugging Bass
        LD A, C
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, BGM_BASS
        ADD HL, DE
        LD E, (HL)
        LD A, 2
        CALL WRTPSG
        INC HL
        LD E, (HL)
        LD A, 3
        CALL WRTPSG
        LD A, 9
        LD E, 8
        CALL WRTPSG
        RET

; 16-step driving chiptune railroad motif (PSG 12-bit periods)
BGM_MELODY:
        DW 284, 253, 213, 253, 284, 213, 190, 213
        DW 253, 213, 190, 170, 190, 213, 253, 284
BGM_BASS:
        DW 568, 568, 426, 426, 568, 568, 380, 426
        DW 506, 506, 380, 380, 426, 426, 506, 568
