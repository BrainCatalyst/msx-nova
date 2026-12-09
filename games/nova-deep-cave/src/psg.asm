; ============================================================================
; NOVA: HOLLOW CRYPT - 3ch PSG AY-3-8910 Sound & SFX Driver
; ============================================================================

PSG_INIT:
        CALL BIOS_GICINI
        ; Enable Tone A, B, C; disable Noise by default (R#7 = 0xB8)
        LD A, 7
        LD E, 0xB8
        CALL BIOS_WRTPSG
        XOR A
        LD (PSG_SFX_CNT), A
        LD (PSG_BGM_IDX), A
        LD (PSG_BGM_CNT), A
        LD A, 1
        LD (PSG_BGM_EN), A
        RET

; Trigger SFX ID in A (0..11) on Channel C
PSG_PLAY_SFX:
        LD (PSG_SFX_ID), A
        LD A, 8
        LD (PSG_SFX_CNT), A
        ; Set immediate tone on Ch C (Reg 4,5) + Volume (Reg 10)
        LD A, (PSG_SFX_ID)
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, SFX_PITCH_TBL
        ADD HL, DE
        LD E, (HL)
        LD A, 4
        CALL BIOS_WRTPSG
        INC HL
        LD E, (HL)
        LD A, 5
        CALL BIOS_WRTPSG
        LD A, 10
        LD E, 11
        CALL BIOS_WRTPSG
        RET

; Called every VBlank (60Hz)
PSG_TICK:
        ; Update SFX on Ch C
        LD A, (PSG_SFX_CNT)
        OR A
        JR Z, .SFX_OFF
        DEC A
        LD (PSG_SFX_CNT), A
        LD E, A
        ADD A, 3
        LD E, A
        LD A, 10
        CALL BIOS_WRTPSG
        JR .BGM_TICK
.SFX_OFF:
        LD A, 10
        LD E, 0
        CALL BIOS_WRTPSG

.BGM_TICK:
        LD A, (PSG_BGM_EN)
        OR A
        RET Z
        LD HL, PSG_BGM_CNT
        LD A, (HL)
        OR A
        JR Z, .NEXT_NOTE
        DEC (HL)
        RET
.NEXT_NOTE:
        LD (HL), 14 ; slow dark ambient pulse
        LD A, (PSG_BGM_IDX)
        INC A
        AND 0x0F
        LD (PSG_BGM_IDX), A
        ADD A, A
        LD E, A
        LD D, 0
        LD HL, BGM_NOTES
        ADD HL, DE
        LD E, (HL)
        LD A, 0
        CALL BIOS_WRTPSG
        INC HL
        LD E, (HL)
        LD A, 1
        CALL BIOS_WRTPSG
        ; Quiet atmospheric volume on Ch A
        LD A, 8
        LD E, 5
        CALL BIOS_WRTPSG
        RET

; 12 SFX base tone periods (12-bit PSG dividers)
SFX_PITCH_TBL:
        DW 0x0380 ; 0: STEP
        DW 0x0240 ; 1: HIT
        DW 0x04A0 ; 2: HURT
        DW 0x0160 ; 3: KILL
        DW 0x0120 ; 4: PICKUP
        DW 0x0190 ; 5: UNLOCK
        DW 0x0580 ; 6: ERROR
        DW 0x00D0 ; 7: SPELL
        DW 0x0320 ; 8: SHATTER
        DW 0x0140 ; 9: HEAL
        DW 0x02A0 ; 10: STAIRS
        DW 0x00F0 ; 11: VICTORY

; 16-note minimal dark minor arpeggio (Ch A)
BGM_NOTES:
        DW 0x0358, 0x0280, 0x023C, 0x0280
        DW 0x0358, 0x023C, 0x01C5, 0x023C
        DW 0x03BA, 0x02C8, 0x023C, 0x02C8
        DW 0x03F4, 0x02F8, 0x0280, 0x02F8
