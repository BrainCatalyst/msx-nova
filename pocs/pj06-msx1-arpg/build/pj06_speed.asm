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

RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
RNG_SEED    EQU $C501
S_STATE     EQU $C502       ; 0=PLAYING, 1=GAME_OVER
P1_CUR      EQU $C503       ; 0..3
PILE_L      EQU $C504       ; card byte ((suit<<4)|rank)
PILE_R      EQU $C505
P1_DK_IDX   EQU $C506       ; 0..16 remaining in player draw deck
CPU_DK_IDX  EQU $C507       ; 0..16 remaining in CPU draw deck
P1_REM      EQU $C508       ; total remaining (hand + deck: 20..0)
CPU_REM     EQU $C509       ; total remaining (20..0)
CPU_TMR     EQU $C50A       ; real-time CPU action cooldown
STALE_TMR   EQU $C50B       ; auto-flip timer when nobody plays
RES_IDX     EQU $C50C       ; reserve card index (0..11) for stalemate flips
P1_STREAK   EQU $C50D

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B
SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527
K_U         EQU $C528
K_L         EQU $C529
K_R         EQU $C52A
K_PL        EQU $C52B       ; [Z/SPACE] -> Left Pile
K_PR        EQU $C52C       ; [X] -> Right Pile
K_RST       EQU $C52D
OLD_U       EQU $C52E
OLD_L       EQU $C52F
OLD_R       EQU $C530
OLD_PL      EQU $C531
OLD_PR      EQU $C532
OLD_RST     EQU $C533

P1_HAND     EQU $C540       ; 4B ($FF = empty slot!)
CPU_HAND    EQU $C544       ; 4B ($FF = empty slot!)
P1_DECK     EQU $C548       ; 16B
CPU_DECK    EQU $C558       ; 16B
DECK_BUF    EQU $C568       ; 52B full shuffled deck
LINE_STR    EQU $C5B0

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
    LD B, $E2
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
    LD BC, 320
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 320
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 320
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 320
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
    LD BC, 32
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI
    LD A, $3D
    LD (RNG_SEED), A
    CALL INIT_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    DI
    CALL BLIT_SAT
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB
.vb_done:
    EI
    CALL READ_INPUTS
    CALL SPEED_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    ; Build 52-card deck
    LD HL, DECK_BUF
    LD C, 0
.dk_s:
    LD B, 0
.dk_r:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR B
    LD (HL), A
    INC HL
    INC B
    LD A, B
    CP 13
    JR C, .dk_r
    INC C
    LD A, C
    CP 4
    JR C, .dk_s

    ; Shuffle 52 cards!
    LD B, 51
.sh_l:
    PUSH BC
    CALL NEXT_RNG
.sh_m:
    CP 52
    JR C, .sh_o
    SUB 52
    JR .sh_m
.sh_o:
    POP BC
    LD E, A
    LD D, 0
    LD HL, DECK_BUF
    ADD HL, DE
    PUSH HL
    LD E, B
    LD D, 0
    LD HL, DECK_BUF
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD C, A
    LD A, (DE)
    LD (HL), A
    LD A, C
    LD (DE), A
    DJNZ .sh_l

    ; Deal:
    ;   DECK_BUF[0..3]   -> P1_HAND (4)
    ;   DECK_BUF[4..19]  -> P1_DECK (16)
    ;   DECK_BUF[20..23] -> CPU_HAND (4)
    ;   DECK_BUF[24..39] -> CPU_DECK (16)
    ;   DECK_BUF[40]     -> PILE_L
    ;   DECK_BUF[41]     -> PILE_R
    ;   DECK_BUF[42..51] -> Stalemate Flip Reserve (10 cards, wraps cleanly!)
    LD HL, DECK_BUF
    LD DE, P1_HAND
    LD BC, 4
    LDIR
    LD DE, P1_DECK
    LD BC, 16
    LDIR
    LD DE, CPU_HAND
    LD BC, 4
    LDIR
    LD DE, CPU_DECK
    LD BC, 16
    LDIR
    LD A, (HL)
    LD (PILE_L), A
    INC HL
    LD A, (HL)
    LD (PILE_R), A

    XOR A
    LD (S_STATE), A
    LD (P1_CUR), A
    LD (RES_IDX), A
    LD (P1_STREAK), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD A, 16
    LD (P1_DK_IDX), A
    LD (CPU_DK_IDX), A
    LD A, 20
    LD (P1_REM), A
    LD (CPU_REM), A
    LD A, 48
    LD (CPU_TMR), A
    LD A, 180
    LD (STALE_TMR), A

    CALL RENDER_TABLE
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

; Render 32x16 Emerald Felt Table + CPU Deck & 4 Cards + Center Piles + Player Deck & 4 Cards!
RENDER_TABLE:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT
    LD B, 32
.rt_t: LD (HL), 1
       INC HL
       DJNZ .rt_t
    LD HL, RAM_PNT + 15*32
    LD B, 32
.rt_b: LD (HL), 1
       INC HL
       DJNZ .rt_b

    ; CPU Draw Deck at (2, 2)
    LD E, 2
    LD C, 2
    LD A, (CPU_DK_IDX)
    OR A
    JR Z, .cd_e
    CALL DRAW_BACK_EC
    JR .cd_h
.cd_e:
    CALL DRAW_EMPTY_EC
.cd_h:
    ; CPU 4 Face-Up Hand Cards at cols 8, 12, 16, 20, row 2!
    LD HL, CPU_HAND
    LD B, 4
    LD E, 8
.ch_l:
    PUSH BC
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD C, 2
    CP $FF
    JR Z, .ch_em
    CALL DRAW_CARD_AEC
    JR .ch_nx
.ch_em:
    CALL DRAW_EMPTY_EC
.ch_nx:
    POP HL
    POP DE
    LD A, E
    ADD A, 4
    LD E, A
    INC HL
    POP BC
    DJNZ .ch_l

    ; Center Zone (Row 6): Left Reserve (6), PILE_L (11), PILE_R (18), Right Reserve (24)!
    LD E, 6
    LD C, 6
    CALL DRAW_BACK_EC
    LD A, (PILE_L)
    LD E, 11
    LD C, 6
    CALL DRAW_CARD_AEC
    LD A, (PILE_R)
    LD E, 18
    LD C, 6
    CALL DRAW_CARD_AEC
    LD E, 24
    LD C, 6
    CALL DRAW_BACK_EC

    ; Player Draw Deck at (2, 11)
    LD E, 2
    LD C, 11
    LD A, (P1_DK_IDX)
    OR A
    JR Z, .pd_e
    CALL DRAW_BACK_EC
    JR .pd_h
.pd_e:
    CALL DRAW_EMPTY_EC
.pd_h:
    ; Player 4 Face-Up Hand Cards at cols 8, 12, 16, 20, row 11!
    LD HL, P1_HAND
    LD B, 4
    LD E, 8
.ph_l:
    PUSH BC
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD C, 11
    CP $FF
    JR Z, .ph_em
    CALL DRAW_CARD_AEC
    JR .ph_nx
.ph_em:
    CALL DRAW_EMPTY_EC
.ph_nx:
    POP HL
    POP DE
    LD A, E
    ADD A, 4
    LD E, A
    INC HL
    POP BC
    DJNZ .ph_l

    LD A, 1
    LD (BG_READY), A
    RET

DRAW_CARD_AEC:
    PUSH AF
    CALL CALC_PNT_IX
    POP AF
    LD B, A
    AND $0F
    LD D, A
    LD A, B
    SRL A
    SRL A
    SRL A
    SRL A
    LD E, A
    CP 1
    JR Z, .dc_red
    CP 2
    JR Z, .dc_red
    LD A, D
    ADD A, 5
    JR .dc_tl
.dc_red:
    LD A, D
    ADD A, 18
.dc_tl:
    LD (IX+0), A
    LD A, E
    ADD A, 31
    LD (IX+1), A
    LD (IX+32), 3
    LD (IX+33), 4
    RET

DRAW_BACK_EC:
    CALL CALC_PNT_IX
    LD A, 2
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+32), A
    LD (IX+33), A
    RET

DRAW_EMPTY_EC:
    CALL CALC_PNT_IX
    LD A, 35
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+32), A
    LD (IX+33), A
    RET

CALC_PNT_IX:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    PUSH HL
    POP IX
    RET

; Check if card A is +-1 cyclic adjacent to pile card B! Returns A=1 yes, 0 no!
IS_ADJ_AB:
    AND $0F
    LD C, A
    LD A, B
    AND $0F
    LD B, A
    LD A, C
    SUB B
    JR NC, .ia_p
    ADD A, 13
.ia_p:
    CP 1
    JR Z, .ia_y
    CP 12
    JR Z, .ia_y
    XOR A
    RET
.ia_y:
    LD A, 1
    RET

SPEED_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .su_s
    JP INIT_GAME
.su_s:
    LD A, (S_STATE)
    OR A
    RET NZ                  ; GAME OVER!

    ; L/R cursor selection (0..3)
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .ck_r
    LD A, (P1_CUR)
    OR A
    JR Z, .ck_r
    DEC A
    LD (P1_CUR), A
    LD A, 1
    CALL PLAY_SFX
.ck_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ck_up
    LD A, (P1_CUR)
    CP 3
    JR NC, .ck_up
    INC A
    LD (P1_CUR), A
    LD A, 1
    CALL PLAY_SFX
.ck_up:
    ; [UP] Manual Flip fresh center piles on stalemate!
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ck_pl
    CALL FLIP_CENTER_PILES
    RET

.ck_pl:
    ; [Z/SPACE]: Try playing selected card onto LEFT PILE!
    LD A, (K_PL)
    LD HL, OLD_PL
    CALL EDGE_KEY
    OR A
    JR Z, .ck_pr
    LD HL, PILE_L
    CALL TRY_P1_PLAY_HL
    RET

.ck_pr:
    ; [X]: Try playing selected card onto RIGHT PILE!
    LD A, (K_PR)
    LD HL, OLD_PR
    CALL EDGE_KEY
    OR A
    JR Z, .cpu_tick
    LD HL, PILE_R
    CALL TRY_P1_PLAY_HL
    RET

.cpu_tick:
    ; Real-time CPU opponent countdown!
    LD HL, CPU_TMR
    DEC (HL)
    JR NZ, .stale_tick
    LD A, 46
    LD (CPU_TMR), A
    CALL CPU_TRY_PLAY

.stale_tick:
    ; Auto-flip center piles if neither side played for 3.5 sec!
    LD HL, STALE_TMR
    DEC (HL)
    RET NZ
    JP FLIP_CENTER_PILES

; Try playing P1_HAND[P1_CUR] onto center pile at HL (PILE_L or PILE_R)!
TRY_P1_PLAY_HL:
    PUSH HL
    LD A, (P1_CUR)
    LD E, A
    LD D, 0
    LD HL, P1_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .tp_no
    LD D, A                 ; D = card
    POP HL                  ; HL = &PILE_L or &PILE_R
    LD B, (HL)              ; B = pile top card
    LD A, D
    PUSH HL
    PUSH DE
    CALL IS_ADJ_AB
    POP DE
    POP HL
    OR A
    JR Z, .tp_bad
    ; LEGAL SPEED PLAY!!
    LD (HL), D
    ; Refill P1_HAND[P1_CUR] from P1_DECK (if any left) or set $FF!
    LD A, (P1_CUR)
    LD E, A
    LD D, 0
    LD HL, P1_HAND
    ADD HL, DE
    LD A, (P1_DK_IDX)
    OR A
    JR Z, .tp_emp
    DEC A
    LD (P1_DK_IDX), A
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, P1_DECK
    ADD HL, DE
    LD A, (HL)
    POP HL
    LD (HL), A
    JR .tp_cnt
.tp_emp:
    LD (HL), $FF
.tp_cnt:
    LD A, 180
    LD (STALE_TMR), A
    LD HL, P1_STREAK
    INC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 2
    CALL PLAY_SFX
    LD HL, P1_REM
    DEC (HL)
    JR Z, .p1_wins
    LD A, 1                 ; "FAST SLAP!! KEEP CHAINING +-1 CARDS!"
    CALL SET_MSG_A
    JP RENDER_TABLE
.p1_wins:
    LD A, 1
    LD (S_STATE), A
    LD A, 5                 ; "ZERO CARDS LEFT!! YOU WIN SPEED CARDS 86!! [R]"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    JP RENDER_TABLE
.tp_no:
    POP HL
    RET
.tp_bad:
    XOR A
    LD (P1_STREAK), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 2                 ; "NOT +-1 ADJACENT!! CHECK LEFT [Z] OR RIGHT [X] PILE!"
    JP SET_MSG_A

; Real-time CPU checks its 4 hand cards against PILE_L & PILE_R!
CPU_TRY_PLAY:
    LD B, 4
    LD C, 0
.ct_lp:
    PUSH BC
    LD E, C
    LD D, 0
    LD HL, CPU_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .ct_nx
    LD D, A
    ; Test PILE_L first
    LD A, (PILE_L)
    LD B, A
    LD A, D
    PUSH DE
    CALL IS_ADJ_AB
    POP DE
    OR A
    JR NZ, .ct_hl
    ; Test PILE_R
    LD A, (PILE_R)
    LD B, A
    LD A, D
    PUSH DE
    CALL IS_ADJ_AB
    POP DE
    OR A
    JR NZ, .ct_hr
.ct_nx:
    POP BC
    INC C
    DJNZ .ct_lp
    RET

.ct_hl:
    LD A, D
    LD (PILE_L), A
    JR .ct_fin
.ct_hr:
    LD A, D
    LD (PILE_R), A
.ct_fin:
    POP BC                  ; C = played slot index (0..3)
    LD E, C
    LD D, 0
    LD HL, CPU_HAND
    ADD HL, DE
    LD A, (CPU_DK_IDX)
    OR A
    JR Z, .ct_em
    DEC A
    LD (CPU_DK_IDX), A
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, CPU_DECK
    ADD HL, DE
    LD A, (HL)
    POP HL
    LD (HL), A
    JR .ct_rem
.ct_em:
    LD (HL), $FF
.ct_rem:
    LD A, 180
    LD (STALE_TMR), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 1
    CALL PLAY_SFX
    LD HL, CPU_REM
    DEC (HL)
    JR Z, .cpu_wins
    LD A, 3                 ; "CPU SLAPPED A CARD!! HURRY UP!!"
    CALL SET_MSG_A
    JP RENDER_TABLE
.cpu_wins:
    LD A, 1
    LD (S_STATE), A
    LD A, 6                 ; "CPU CLEARED ALL 20 CARDS!! PRESS [R] FOR REMATCH!"
    CALL SET_MSG_A
    LD A, 3
    CALL PLAY_SFX
    JP RENDER_TABLE

; Flip 2 fresh cards onto PILE_L and PILE_R!
FLIP_CENTER_PILES:
    LD A, 180
    LD (STALE_TMR), A
    ; Generate fresh random valid card bytes from RNG (suit 0..3, rank 0..12)
    CALL GEN_FRESH_CARD
    LD (PILE_L), A
    CALL GEN_FRESH_CARD
    LD (PILE_R), A
    LD A, 4                 ; "STALEMATE FLIP!! TWO FRESH CENTER CARDS DEALT!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    JP RENDER_TABLE

GEN_FRESH_CARD:
    CALL NEXT_RNG
    LD B, A
    AND 3                   ; suit 0..3
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    LD A, B
    SRL A
    SRL A
.gfc_m:
    CP 13
    JR C, .gfc_o
    SUB 13
    JR .gfc_m
.gfc_o:
    OR C
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (S_STATE)
    OR A
    JR NZ, .us_off
    ; Cursor at col 8 + P1_CUR*4, row 11 -> x=(8+P1_CUR*4)*8, y=87!
    LD (IY+0), 87
    LD A, (P1_CUR)
    ADD A, A
    ADD A, A
    ADD A, 8
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 11           ; Bright Yellow!
    LD (IY+4), $D0
    RET
.us_off:
    LD (IY+0), $D0
    RET

; --- Shared VBlank/HUD/Input/SFX ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 8
    OTIR
    RET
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
PREPARE_NEXT_VDP:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, SP_R17
    BIT 1, (HL)
    JP NZ, SP_R18
    BIT 2, (HL)
    JP NZ, SP_R20L
    BIT 3, (HL)
    JP NZ, SP_R20R
    RET
SP_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (P1_REM)
    LD HL, LINE_STR + 4
    CALL FMT2_A_HL
    LD A, (CPU_REM)
    LD HL, LINE_STR + 12
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
SP_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (P1_STREAK)
    LD HL, LINE_STR + 7
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
SP_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
SP_R20R:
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
FMT2_A_HL:
    LD B, '0'
.f2:
    CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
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
NEXT_RNG:
    PUSH BC
    LD A, (RNG_SEED)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 59
    LD C, A
    LD A, (V_FRAME)
    XOR C
    LD (RNG_SEED), A
    POP BC
    RET
READ_INPUTS:
    LD HL, K_U
    LD DE, K_U + 1
    LD BC, 5
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_PL), A
.r1: BIT 4, B
     JR NZ, .r2
     LD A, 1
     LD (K_L), A
.r2: BIT 5, B
     JR NZ, .r3
     LD A, 1
     LD (K_U), A
.r3: BIT 7, B
     JR NZ, .r4
     LD A, 1
     LD (K_R), A
.r4:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (K_PL), A
.r5:
    BIT 5, B                ; [X] = row 5 bit 5 -> Right Pile!
    JR NZ, .r6
    LD A, 1
    LD (K_PR), A
.r6:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    RET NZ
    LD A, 1
    LD (K_RST), A
    RET
PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 7
    LD (SFX_TMR), A
    RET
SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $18
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

STR_R17_STATIC: DB "SPEED   YOU:20  CPU:20  [RACE TO ZERO!]                 ", 0
STR_R18_STATIC: DB "CHAIN : STREAK:00  [Z:LEFT  X:RIGHT]                    ", 0
TPL_R17_DYN:    DB "YOU:20  CPU:20  [RACE TO ZERO!] ", 0
TPL_R18_DYN:    DB "STREAK:00  [Z:LEFT  X:RIGHT]    ", 0
STR_CTRL:       DB "L/R:CARD  [Z]:LEFT PILE  [X]:RIGHT PILE  [UP]:FLIP  [R] ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "GO!! SLAP +-1 CARDS ONTO LEFT [Z] OR RIGHT [X] PILE!!   ", 0
M_1:            DB "FAST SLAP!! KEEP CHAINING CARDS BEFORE CPU BEATS YOU!   ", 0
M_2:            DB "NOT +-1 ADJACENT!! TRY OTHER PILE OR [UP] TO FLIP!      ", 0
M_3:            DB "CPU SLAPPED A CARD ONTO THE CENTER!! HURRY UP!!         ", 0
M_4:            DB "STALEMATE FLIP!! TWO FRESH CENTER CARDS DEALT!          ", 0
M_5:            DB "ZERO CARDS LEFT!! YOU WIN SPEED CARDS 86!! [R]:REMATCH  ", 0
M_6:            DB "CPU CLEARED ALL 20 CARDS!! PRESS [R] FOR REMATCH!       ", 0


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
DATA_PGT:       INCBIN "build/wave11_assets/cd_pgt.bin"
DATA_PCT:       INCBIN "build/wave11_assets/cd_pct.bin"
DATA_PGT2:      INCBIN "build/wave11_assets/cd_pgt2.bin"
DATA_PCT2:      INCBIN "build/wave11_assets/cd_pct2.bin"
DATA_SGT:       INCBIN "build/wave11_assets/cd_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
