; --- MSX1 BIOS & Hardware Ports ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_SGT    EQU $3800

; ============================================================================
; RAM MEMORY MAP ($C000..$C8FF) — 4-LANE PSG RHYTHM ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 4-Lane Highway + EQ, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 48B  (Pre-built in EI, blitted in 750T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
G_MODE      EQU $C501       ; 0=PLAY, 1=SONG_CLEAR, 2=FAILED
SONG_ID     EQU $C502       ; 0..2
BEAT_STEP   EQU $C503       ; 0..67 total song steps!
BEAT_TMR    EQU $C504       ; frames until next beat step
STEP_LEN    EQU $C505       ; 15=120BPM, 12=140BPM, 10=165BPM

SCORE       EQU $C506       ; 2B
COMBO       EQU $C508       ; 2B
GROOVE      EQU $C50C       ; 0..100 (starts at 50!)
PERF_CNT    EQU $C50D       ; Perfect hits count
MISS_CNT    EQU $C50E       ; Miss count

LANE_FLASH  EQU $C510       ; 4B (lanes 0..3 flash countdown)
EQ_LVL      EQU $C514       ; 4B (0..6 animated spectrum bars)

MEL_VOL     EQU $C518
BASS_VOL    EQU $C519
HAT_VOL     EQU $C51A

; 8 Active Falling Notes (4B each at $C520..$C53F):
;   +0: active(0/1), +1: lane(0..3), +2: y_px(0..124), +3: pad
NOTE_TBL    EQU $C520

MSG_ID      EQU $C542
BG_DIRTY    EQU $C543
BG_READY    EQU $C544
HUD_DIRTY   EQU $C545       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C546
HUD_JOB_OFF EQU $C548       ; 2B

K_L0        EQU $C54A       ; Lane 0 (LEFT / D)
K_L1        EQU $C54B       ; Lane 1 (DOWN / F)
K_L2        EQU $C54C       ; Lane 2 (UP   / J)
K_L3        EQU $C54D       ; Lane 3 (RIGHT/ K)
K_SONG      EQU $C54E       ; C (Switch song!)
K_RST       EQU $C54F       ; R (Restart)
OLD_L0      EQU $C550
OLD_L1      EQU $C551
OLD_L2      EQU $C552
OLD_L3      EQU $C553
OLD_SONG    EQU $C554
OLD_RST     EQU $C555

TMP_0       EQU $C558
TMP_1       EQU $C559
LINE_STR    EQU $C560       ; 64B

    ORG $4000
    DB "AB"
    DW START
    DS 12, 0

START:
    DI
    LD SP, $F380
    CALL MAP_ROM_PAGE2
    EI
    LD A, 2
    CALL CHGMOD
    DI
    LD B, $02
    LD C, 0
    CALL VDP_WR_REG
    LD B, $E2               ; SCREEN 2 + 16x16 HW Sprites!
    LD C, 1
    CALL VDP_WR_REG
    LD B, $06
    LD C, 2
    CALL VDP_WR_REG
    LD B, $FF
    LD C, 3
    CALL VDP_WR_REG
    LD B, $03
    LD C, 4
    CALL VDP_WR_REG
    LD B, $36
    LD C, 5
    CALL VDP_WR_REG
    LD B, $07
    LD C, 6
    CALL VDP_WR_REG
    LD B, $01
    LD C, 7
    CALL VDP_WR_REG

    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM

    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 64
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 64
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 64
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    XOR A
    LD (SONG_ID), A
    CALL INIT_SONG

; ============================================================================
; LOCKED 60.0 FPS ZERO-JITTER RHYTHM LOOP (VBlank DI <= 11,500T STRICTLY!)
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL BLIT_SAT           ; 36B OTIR (~780T) -> ultra-smooth 60fps falling notes!
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP       ; 512B 2xOTIR (~10,800T) -> 100% inside 15.4kT VBlank!
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,750T)!
.vb_done:
    EI

    CALL READ_INPUTS
    CALL RHYTHM_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL PSG_SEQ_ENV
    JP MAIN_LOOP

BLIT_PNT_TOP:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

BLIT_HUD_JOB:
    LD B, A
    XOR A
    LD (HUD_JOB_LEN), A
    LD HL, (HUD_JOB_OFF)
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PAT
    LD C, VDP_DATA
    OTIR
    RET

; ============================================================================
; ONE-TIME BANK 2 CONSOLE SETUP
; ============================================================================
INIT_CONSOLE_STATIC:
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT + 16*32
    LD B, 32
.bz: LD (HL), 1
     INC HL
     DJNZ .bz

    LD HL, RAM_PNT + 17*32 + 1
    LD A, 48
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 28
    CALL FILL_SEQ_PNT

    LD D, 16
    LD B, 28
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 28
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 28
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 28
    LD A, $31
    CALL FILL_PCT2_RUN

    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_BOOT
    LD HL, STR_R17_STATIC
    LD A, 48
    CALL STREAM_STR4_BOOT
    LD HL, STR_R18_STATIC
    LD A, 80
    CALL STREAM_STR4_BOOT

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    LD HL, RAM_PNT + 512
    LD C, VDP_DATA
    LD B, 0
    OTIR
    RET

FILL_SEQ_PNT:
.fs: LD (HL), A
     INC A
     INC HL
     DJNZ .fs
     RET

FILL_PCT2_RUN:
    PUSH AF
    PUSH BC
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PCT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP BC
    POP AF
.fp_t:
    LD C, 8
.fp_r:
    OUT (VDP_DATA), A
    DEC C
    JR NZ, .fp_r
    DJNZ .fp_t
    RET

STREAM_STR4_BOOT:
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PGT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP HL
.sb_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .sb_sp
    INC HL
    LD E, A
    JR .sb_pk
.sb_sp:
    LD E, ' '
.sb_pk:
    PUSH HL
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.sb_r:
    LD A, (DE)
    OR (HL)
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .sb_r
    POP HL
    JR .sb_l

; ============================================================================
; INIT SONG & STATIC 4-LANE NEON STAGE
; ============================================================================
INIT_SONG:
    XOR A
    LD (G_MODE), A
    LD (BEAT_STEP), A
    LD (PERF_CNT), A
    LD (MISS_CNT), A
    LD (MEL_VOL), A
    LD (BASS_VOL), A
    LD (HAT_VOL), A
    LD (MSG_ID), A
    LD (BG_DIRTY), A
    LD (BG_READY), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (SCORE), HL
    LD (COMBO), HL
    LD A, 50
    LD (GROOVE), A

    LD HL, LANE_FLASH
    LD DE, LANE_FLASH + 1
    LD BC, 7
    LD (HL), 0
    LDIR
    LD HL, NOTE_TBL
    LD DE, NOTE_TBL + 1
    LD BC, 31
    LD (HL), 0
    LDIR

    LD A, (SONG_ID)
    LD E, A
    LD D, 0
    LD HL, SONG_TEMPOS
    ADD HL, DE
    LD A, (HL)
    LD (STEP_LEN), A
    LD A, 4
    LD (BEAT_TMR), A

    LD A, 7
    LD E, $98               ; Tone Ch A+B + Noise Ch C!
    CALL PSG_OUT
    LD A, 6
    LD E, 5
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 0
    CALL PSG_OUT

    CALL BUILD_STAGE_PNT
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

BUILD_STAGE_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    LD HL, RAM_PNT
    LD B, 16
.st_r:
    PUSH BC
    PUSH HL
    LD DE, 7
    ADD HL, DE
    LD (HL), 17
    INC HL
    LD C, 4
.st_l:
    LD (HL), 1
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), 2
    INC HL
    DEC C
    JR NZ, .st_l
    LD (HL), 17
    POP HL
    LD DE, 32
    ADD HL, DE
    POP BC
    DJNZ .st_r

    ; Judge Line Receptors at Row 13 (Y=104) & Arrow Headers at Row 14 (Y=112)!
    LD IX, LANE_FLASH
    LD HL, RAM_PNT + 13*32 + 8
    LD DE, RAM_PNT + 14*32 + 8
    LD B, 4
    LD C, 9
.jr_l:
    LD A, (IX+0)
    OR A
    LD A, 4
    JR Z, .jr_t
    LD A, 5
.jr_t:
    LD (HL), 1
    INC HL
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 2
    INC HL
    EX DE, HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    LD (HL), C
    INC HL
    LD (HL), 2
    INC HL
    EX DE, HL
    INC IX
    INC C
    DJNZ .jr_l

    ; Side Spectrum EQ Bars (Left cols 2..5 & Right cols 26..29, rising from Row 14!)
    LD IX, EQ_LVL
    LD B, 0
.eq_b:
    LD A, (IX+0)
    OR A
    JR Z, .eq_nx
    LD C, A
    LD D, 14
.eq_v:
    PUSH BC
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, H
    ADD A, $C0
    LD H, A
    LD A, D
    CP 12
    LD E, 6
    JR NC, .eq_p
    CP 10
    LD E, 7
    JR NC, .eq_p
    LD E, 8
.eq_p:
    LD A, 2
    ADD A, B
    PUSH HL
    ADD A, L
    LD L, A
    LD (HL), E
    POP HL
    LD A, 29
    SUB B
    ADD A, L
    LD L, A
    LD (HL), E
    POP BC
    DEC D
    DEC C
    JR NZ, .eq_v
.eq_nx:
    INC IX
    INC B
    LD A, B
    CP 4
    JR C, .eq_b
    RET

; ============================================================================
; RHYTHM SEQUENCER + TIMING JUDGE ENGINE
; ============================================================================
RHYTHM_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .chk_s
    JP INIT_SONG

.chk_s:
    LD A, (K_SONG)
    LD HL, OLD_SONG
    CALL EDGE_KEY
    OR A
    JR Z, .ru_m
    LD A, (SONG_ID)
    INC A
    CP 3
    JR C, .ss_ok
    XOR A
.ss_ok:
    LD (SONG_ID), A
    JP INIT_SONG

.ru_m:
    LD A, (G_MODE)
    OR A
    RET NZ

    LD HL, LANE_FLASH
    LD B, 4
.df_l:
    LD A, (HL)
    OR A
    JR Z, .df_n
    DEC (HL)
    LD A, 1
    LD (BG_DIRTY), A
.df_n:
    INC HL
    DJNZ .df_l

    LD A, (V_FRAME)
    AND 3
    JR NZ, .beat_chk
    LD HL, EQ_LVL
    LD B, 4
.de_l:
    LD A, (HL)
    OR A
    JR Z, .de_n
    DEC (HL)
    LD A, 1
    LD (BG_DIRTY), A
.de_n:
    INC HL
    DJNZ .de_l

.beat_chk:
    LD HL, BEAT_TMR
    DEC (HL)
    JP NZ, .move_notes
    LD A, (STEP_LEN)
    LD (HL), A

    LD A, (BEAT_STEP)
    CP 68
    JR C, .do_step
    LD A, 1
    LD (G_MODE), A
    LD A, 5
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET

.do_step:
    LD B, A
    INC A
    LD (BEAT_STEP), A
    LD A, B
    CP 64
    JP NC, .move_notes

    LD A, (SONG_ID)
    LD H, 0
    LD L, A
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    AND 31
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, DATA_SONGS
    ADD HL, DE

    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    LD A, E
    OR D
    JR Z, .no_mel
    PUSH HL
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, D
    CALL PSG_OUT
    LD A, 12
    LD (MEL_VOL), A
    LD A, 6
    LD (EQ_LVL + 1), A
    LD A, 5
    LD (EQ_LVL + 2), A
    POP HL
.no_mel:
    LD A, (HL)
    INC HL
    PUSH HL
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BASS_LUT
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, D
    CALL PSG_OUT
    LD A, 10
    LD (BASS_VOL), A
    LD A, 5
    LD (EQ_LVL + 0), A
    LD A, 8
    LD (HAT_VOL), A
    LD A, 4
    LD (EQ_LVL + 3), A
    LD A, 1
    LD (BG_DIRTY), A
    POP HL

    LD A, (HL)
    OR A
    JR Z, .move_notes
    LD B, A
    BIT 0, B
    JR Z, .sp1
    LD A, 0
    CALL SPAWN_NOTE_LANE
.sp1:
    BIT 1, B
    JR Z, .sp2
    LD A, 1
    CALL SPAWN_NOTE_LANE
.sp2:
    BIT 2, B
    JR Z, .sp3
    LD A, 2
    CALL SPAWN_NOTE_LANE
.sp3:
    BIT 3, B
    JR Z, .move_notes
    LD A, 3
    CALL SPAWN_NOTE_LANE

.move_notes:
    LD IX, NOTE_TBL
    LD B, 8
.mn_l:
    LD A, (IX+0)
    OR A
    JR Z, .mn_nx
    LD A, (IX+2)
    ADD A, 2
    LD (IX+2), A
    CP 122
    JR C, .mn_nx
    LD (IX+0), 0
    CALL ON_NOTE_MISS
.mn_nx:
    LD DE, 4
    ADD IX, DE
    DJNZ .mn_l

    LD A, (K_L0)
    LD HL, OLD_L0
    CALL EDGE_KEY
    OR A
    JR Z, .in1
    LD A, 0
    CALL JUDGE_LANE_A
.in1:
    LD A, (K_L1)
    LD HL, OLD_L1
    CALL EDGE_KEY
    OR A
    JR Z, .in2
    LD A, 1
    CALL JUDGE_LANE_A
.in2:
    LD A, (K_L2)
    LD HL, OLD_L2
    CALL EDGE_KEY
    OR A
    JR Z, .in3
    LD A, 2
    CALL JUDGE_LANE_A
.in3:
    LD A, (K_L3)
    LD HL, OLD_L3
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 3
    JP JUDGE_LANE_A

SPAWN_NOTE_LANE:
    PUSH BC
    LD C, A
    LD IX, NOTE_TBL
    LD B, 8
.sn_l:
    LD A, (IX+0)
    OR A
    JR Z, .sn_put
    LD DE, 4
    ADD IX, DE
    DJNZ .sn_l
    POP BC
    RET
.sn_put:
    LD (IX+0), 1
    LD (IX+1), C
    LD (IX+2), 0
    POP BC
    RET

JUDGE_LANE_A:
    LD C, A
    LD E, A
    LD D, 0
    LD HL, LANE_FLASH
    ADD HL, DE
    LD (HL), 6
    LD A, 1
    LD (BG_DIRTY), A

    LD IX, NOTE_TBL
    LD B, 8
    LD D, $FF
    LD HL, 0
.jl_l:
    LD A, (IX+0)
    OR A
    JR Z, .jl_nx
    LD A, (IX+1)
    CP C
    JR NZ, .jl_nx
    LD A, (IX+2)
    SUB 104
    BIT 7, A
    JR Z, .jl_ab
    NEG
.jl_ab:
    CP D
    JR NC, .jl_nx
    LD D, A
    PUSH IX
    POP HL
.jl_nx:
    PUSH DE
    LD DE, 4
    ADD IX, DE
    POP DE
    DJNZ .jl_l

    LD A, D
    CP 19
    RET NC

    LD (HL), 0
    LD A, D
    LD (TMP_0), A
    LD HL, (COMBO)
    INC HL
    LD (COMBO), HL
    LD A, (TMP_0)
    CP 6
    JR C, .aw_perf
    CP 12
    JR C, .aw_grt
    LD DE, 50
    LD B, 1
    LD C, 3
    JR .aw_go
.aw_perf:
    LD HL, PERF_CNT
    INC (HL)
    LD DE, 300
    LD B, 4
    LD C, 1
    JR .aw_go
.aw_grt:
    LD DE, 150
    LD B, 2
    LD C, 2
.aw_go:
    LD HL, (SCORE)
    ADD HL, DE
    LD (SCORE), HL
    LD A, (GROOVE)
    ADD A, B
    CP 100
    JR C, .ag_s
    LD A, 100
.ag_s:
    LD (GROOVE), A
    LD A, C
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET

ON_NOTE_MISS:
    LD HL, 0
    LD (COMBO), HL
    LD HL, MISS_CNT
    INC (HL)
    LD A, (GROOVE)
    SUB 6
    JR NC, .om_s
    XOR A
.om_s:
    LD (GROOVE), A
    LD A, 4
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD IX, NOTE_TBL
    LD B, 8
.us_l:
    LD A, (IX+0)
    OR A
    JR Z, .us_nx
    LD A, (IX+2)
    LD (IY+0), A
    LD A, (IX+1)
    LD E, A
    LD D, 0
    LD HL, LANE_X_TBL
    ADD HL, DE
    LD A, (HL)
    LD (IY+1), A
    LD (IY+2), 0
    LD HL, LANE_COL_TBL
    ADD HL, DE
    LD A, (HL)
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE
.us_nx:
    LD DE, 4
    ADD IX, DE
    DJNZ .us_l
    LD (IY+0), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 36
    OTIR
    RET

PREPARE_NEXT_VDP:
    LD A, (BG_DIRTY)
    OR A
    JR Z, .p_hud
    LD A, (BG_READY)
    OR A
    JR NZ, .p_hud
    LD A, (V_FRAME)
    AND 1
    JR NZ, .p_hud
    XOR A
    LD (BG_DIRTY), A
    CALL BUILD_STAGE_PNT
    LD A, 1
    LD (BG_READY), A
    RET

.p_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, RH_R17
    BIT 1, (HL)
    JP NZ, RH_R18
    BIT 2, (HL)
    JP NZ, RH_R20L
    BIT 3, (HL)
    JP NZ, RH_R20R
    RET

RH_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (SONG_ID)
    ADD A, '1'
    LD (LINE_STR + 4), A
    LD HL, (COMBO)
    LD DE, LINE_STR + 10
    CALL FMT3_TO_DE
    LD A, (PERF_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 18
    CALL FMT2_TO_DE
    LD HL, (SCORE)
    LD DE, LINE_STR + 25
    CALL FMT5_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

RH_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (GROOVE)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 4
    CALL FMT3_TO_DE
    LD A, (GROOVE)
    LD B, 0
.gb_d:
    CP 10
    JR C, .gb_ok
    SUB 10
    INC B
    JR .gb_d
.gb_ok:
    LD A, B
    OR A
    JR Z, .gb_nm
    LD HL, LINE_STR + 10
.gb_f:
    LD (HL), '#'
    INC HL
    DJNZ .gb_f
.gb_nm:
    LD A, (SONG_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SONG_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LINE_STR + 22
    LD BC, 10
    LDIR
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

RH_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

RH_R20R:
    RES 3, (HL)
    CALL GET_MSG_HL
    LD DE, 28
    ADD HL, DE
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 126*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

GET_MSG_HL:
    LD A, (MSG_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MSG_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    RET

PACK_STR4_TO_RAM:
    EXX
    LD DE, RAM_HUD_PAT
    EXX
.pk_t:
    PUSH BC
    LD D, (HL)
    INC HL
    LD E, (HL)
    INC HL
    PUSH HL
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.pk_r:
    LD A, (DE)
    OR (HL)
    EXX
    LD (DE), A
    INC DE
    EXX
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    POP BC
    DJNZ .pk_t
    RET

SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    SET 3, (HL)
    RET

PSG_SEQ_ENV:
    LD A, (MEL_VOL)
    LD E, A
    LD A, 8
    CALL PSG_OUT
    LD A, (MEL_VOL)
    OR A
    JR Z, .e2
    LD A, (V_FRAME)
    AND 1
    JR NZ, .e2
    LD HL, MEL_VOL
    DEC (HL)
.e2:
    LD A, (BASS_VOL)
    LD E, A
    LD A, 9
    CALL PSG_OUT
    LD A, (BASS_VOL)
    OR A
    JR Z, .e3
    LD A, (V_FRAME)
    AND 1
    JR NZ, .e3
    LD HL, BASS_VOL
    DEC (HL)
.e3:
    LD A, (HAT_VOL)
    LD E, A
    LD A, 10
    CALL PSG_OUT
    LD A, (HAT_VOL)
    OR A
    RET Z
    DEC A
    DEC A
    BIT 7, A
    JR Z, .e3s
    XOR A
.e3s:
    LD (HAT_VOL), A
    RET

FMT5_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 10000
    CALL FMT_DIV_DE
    LD DE, 1000
    CALL FMT_DIV_DE
    LD DE, 100
    CALL FMT_DIV_DE
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET

FMT3_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 100
    CALL FMT_DIV_DE
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET

FMT2_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET

FMT_DIV_DE:
    LD B, '0'
.fl:
    OR A
    SBC HL, DE
    JR C, .fo
    INC B
    JR .fl
.fo:
    ADD HL, DE
    LD (IX+0), B
    INC IX
    RET

READ_INPUTS:
    LD HL, K_L0
    LD DE, K_L0 + 1
    LD BC, 5
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 4, B
    JR NZ, .r1
    LD A, 1
    LD (K_L0), A
.r1: BIT 6, B
     JR NZ, .r2
     LD A, 1
     LD (K_L1), A
.r2: BIT 5, B
     JR NZ, .r3
     LD A, 1
     LD (K_L2), A
.r3: BIT 7, B
     JR NZ, .r4
     LD A, 1
     LD (K_L3), A
.r4:
    LD A, 3
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r3d
    LD A, 1
    LD (K_SONG), A
.r3d:
    BIT 1, B
    JR NZ, .r3f
    LD A, 1
    LD (K_L0), A
.r3f:
    BIT 3, B
    JR NZ, .r3j
    LD A, 1
    LD (K_L1), A
.r3j:
    BIT 7, B
    JR NZ, .r4k
    LD A, 1
    LD (K_L2), A
.r4k:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r4r
    LD A, 1
    LD (K_L3), A
.r4r:
    BIT 7, B
    RET NZ
    LD A, 1
    LD (K_RST), A
    RET

SONG_TEMPOS:    DB 15, 12, 10
LANE_X_TBL:     DB 72, 104, 136, 168
LANE_COL_TBL:   DB 13, 7, 3, 8
BASS_LUT:       DB 249, 3, 87, 3, 250, 2, 167, 2, 129, 2, 59, 2

SONG_NAMES:     DW SN_1, SN_2, SN_3
SN_1:           DB "NEON PULSE"
SN_2:           DB "CYBER FUNK"
SN_3:           DB "HYPER BOSS"

STR_R17_STATIC: DB "BEAT 86 SNG:1 CMB:000 PRF:00 SCR:00000                  ", 0
STR_R18_STATIC: DB "GROOVE: GRV:050% [#####.....] NEON PULSE                ", 0
TPL_R17_DYN:    DB "SNG:1 CMB:000 PRF:00 SCR:00000  ", 0
TPL_R18_DYN:    DB "GRV:050% [..........] NEON PULSE", 0
STR_CTRL:       DB "ARROWS OR [D/F/J/K]:HIT NOTES  [C]:SONG  [R]:RESTART    ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5
M_0:            DB "HIT NOTES ON THE GOLD LINE!! SYNC WITH THE PSG BEAT!    ", 0
M_1:            DB "PERFECT!! (+300 PTS) ON THE BEAT!! KEEP THE COMBO!      ", 0
M_2:            DB "GREAT! (+150 PTS) SMOOTH RHYTHM!!                       ", 0
M_3:            DB "GOOD! (+50 PTS) WATCH THE GOLD JUDGE RECEPTOR!          ", 0
M_4:            DB "MISS!! STAY LOCKED TO THE 3-VOICE PSG CHIPTUNE BEAT!    ", 0
M_5:            DB "SONG CLEAR!! AWESOME PSG GROOVE!! [C]:NEXT  [R]:REPLAY! ", 0


MAP_ROM_PAGE2:
    CALL RSLREG
    RRCA
    RRCA
    AND $03
    LD C, A
    LD HL, EXPTBL
    LD B, 0
    ADD HL, BC
    LD A, (HL)
    AND $80
    OR C
    LD C, A
    BIT 7, C
    JR Z, .de
    LD HL, SLTTBL
    LD A, C
    AND $03
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    AND $0C
    OR C
    LD C, A
.de:
    LD A, C
    LD H, $80
    CALL ENASLT
    RET

VDP_WR_REG:
    LD A, B
    OUT (VDP_CTRL), A
    LD A, C
    OR $80
    OUT (VDP_CTRL), A
    RET

VDP_SET_WR:
    LD A, L
    OUT (VDP_CTRL), A
    LD A, H
    OR $40
    OUT (VDP_CTRL), A
    RET

VDP_LDIRVM:
    EX DE, HL
    CALL VDP_SET_WR
    EX DE, HL
.lp:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
    RET

PSG_OUT:
    OUT (PSG_REG), A
    LD A, E
    OUT (PSG_WR), A
    RET

PSG_INIT:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

; Write null-terminated string HL to RAM_PNT at (col=B, row=C), adding tile offset D (0 or 96 or 160)
PNT_STR:
    PUSH DE
    PUSH HL
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    EX DE, HL               ; DE = PNT dest
    POP HL                  ; HL = string
    POP BC                  ; B = tile offset (was D)
.ps_lp:
    LD A, (HL)
    OR A
    RET Z
    CP ' '
    JR Z, .ps_sp
    ADD A, B
    JR .ps_wr
.ps_sp:
    XOR A
.ps_wr:
    LD (DE), A
    INC HL
    INC DE
    JR .ps_lp

    ORG $8000
DATA_PGT:
    INCBIN "build/wave9_assets/rh_pgt.bin"
DATA_PCT:
    INCBIN "build/wave9_assets/rh_pct.bin"
DATA_PGT2:
    INCBIN "build/wave9_assets/rh_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave9_assets/rh_pct2.bin"
DATA_SGT:
    INCBIN "build/wave9_assets/rh_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave9_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave9_assets/font4x8_r.bin"
DATA_SONGS:
    INCBIN "build/wave9_assets/rh_songs.bin"
