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
D_STATE     EQU $C502       ; 0=P1_TURN, 1=CPU_THINK, 2=GAME_OVER
TURN_WHO    EQU $C503       ; 0=YOU, 1=CPU
P1_CNT      EQU $C504       ; 0..10
CPU_CNT     EQU $C505       ; 0..10
P1_CUR      EQU $C506       ; 0..P1_CNT-1
PAIR_MOD    EQU $C507       ; 0=Single, 1=Pair selected (P1_CUR & P1_CUR+1!)
FIELD_CNT   EQU $C508       ; 0=Empty, 1=Single, 2=Pair
FIELD_RK    EQU $C509       ; 0..12 ($FF when empty)
FIELD_C0    EQU $C50A
FIELD_C1    EQU $C50B
PAUSE_TMR   EQU $C50C
TMP_A       EQU $C50D
TMP_B       EQU $C50E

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
K_ACT       EQU $C52B
K_PASS      EQU $C52C
K_RST       EQU $C52D
OLD_U       EQU $C52E
OLD_L       EQU $C52F
OLD_R       EQU $C530
OLD_ACT     EQU $C531
OLD_PASS    EQU $C532
OLD_RST     EQU $C533

P1_HAND     EQU $C540       ; 10B (card = (suit<<4)|rank; rank 0='3'..12='2')
CPU_HAND    EQU $C550       ; 10B
DECK_BUF    EQU $C560       ; 52B shuffle deck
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
    LD A, $75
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
    CALL DAIFUGO_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    ; Build 52-card deck: suit 0..3 x rank 0..12
    LD HL, DECK_BUF
    LD C, 0                 ; suit 0..3
.dk_s:
    LD B, 0                 ; rank 0..12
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

    ; Shuffle 52 cards via Fisher-Yates!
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

    ; Deal 10 cards to P1_HAND and 10 cards to CPU_HAND!
    LD HL, DECK_BUF
    LD DE, P1_HAND
    LD BC, 10
    LDIR
    LD DE, CPU_HAND
    LD BC, 10
    LDIR

    LD A, 10
    LD (P1_CNT), A
    LD (CPU_CNT), A
    LD HL, P1_HAND
    CALL SORT_HAND_10
    LD HL, CPU_HAND
    CALL SORT_HAND_10

    XOR A
    LD (D_STATE), A
    LD (TURN_WHO), A
    LD (P1_CUR), A
    LD (PAIR_MOD), A
    LD (FIELD_CNT), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD A, $FF
    LD (FIELD_RK), A

    CALL RENDER_TABLE
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

; Bubble-sort 10 cards at HL ascending by Daifugo rank (low nibble 0..12)!
SORT_HAND_10:
    LD C, 9
.so_out:
    PUSH HL
    LD B, C
.so_in:
    LD A, (HL)
    AND $0F
    LD D, A
    INC HL
    LD A, (HL)
    AND $0F
    CP D
    JR NC, .so_ok
    ; Swap (HL-1) and (HL)
    LD E, (HL)
    DEC HL
    LD D, (HL)
    LD (HL), E
    INC HL
    LD (HL), D
.so_ok:
    DJNZ .so_in
    POP HL
    DEC C
    JR NZ, .so_out
    RET

; Render entire 32x16 Emerald Felt Table + CPU cards + Field Pile + Player cards!
RENDER_TABLE:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    ; Gold table rims on Row 0 and Row 15!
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

    ; CPU Hand (Row 2, cols 1 + i*3, face-down backs!)
    LD A, (CPU_CNT)
    OR A
    JR Z, .rt_fld
    LD B, A
    LD E, 1
.rt_c:
    PUSH BC
    PUSH DE
    LD C, 2
    CALL DRAW_BACK_EC
    POP DE
    LD A, E
    ADD A, 3
    LD E, A
    POP BC
    DJNZ .rt_c

.rt_fld:
    ; Center Field Pile (Row 6)!
    LD A, (FIELD_CNT)
    OR A
    JR Z, .rt_emp
    CP 1
    JR Z, .rt_s1
    ; Pair on table (cols 13 & 16, row 6)!
    LD A, (FIELD_C0)
    LD E, 13
    LD C, 6
    CALL DRAW_CARD_AEC
    LD A, (FIELD_C1)
    LD E, 16
    LD C, 6
    CALL DRAW_CARD_AEC
    JR .rt_p1
.rt_s1:
    LD A, (FIELD_C0)
    LD E, 15
    LD C, 6
    CALL DRAW_CARD_AEC
    JR .rt_p1
.rt_emp:
    LD E, 15
    LD C, 6
    CALL DRAW_EMPTY_EC

.rt_p1:
    ; Player Hand (Row 11, cols 1 + i*3, face-up sorted!)
    LD A, (P1_CNT)
    OR A
    JR Z, .rt_dn
    LD B, A
    LD HL, P1_HAND
    LD E, 1
.rt_pl:
    PUSH BC
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD C, 11
    CALL DRAW_CARD_AEC
    POP HL
    POP DE
    LD A, E
    ADD A, 3
    LD E, A
    INC HL
    POP BC
    DJNZ .rt_pl

.rt_dn:
    LD A, 1
    LD (BG_READY), A
    RET

; Draw face-up card A ((suit<<4)|rank) at tile (E=col, C=row)!
DRAW_CARD_AEC:
    PUSH AF
    CALL CALC_PNT_IX        ; IX = &RAM_PNT[C*32 + E]
    POP AF
    LD B, A
    AND $0F                 ; rank 0..12
    LD D, A
    LD A, B
    SRL A
    SRL A
    SRL A
    SRL A                   ; suit 0..3 (0=Spade, 1=Heart, 2=Diamond, 3=Club)
    LD E, A
    ; Red rank (18+rank) if suit 1 or 2, else Black rank (5+rank)!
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

DAIFUGO_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .du_s
    JP INIT_GAME
.du_s:
    LD A, (D_STATE)
    OR A
    JR Z, .st_p1
    CP 1
    JP Z, DF_ST_CPU
    RET

.st_p1:
    ; L/R cursor navigation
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
    XOR A
    LD (PAIR_MOD), A
    LD A, 1
    CALL PLAY_SFX
.ck_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ck_up
    LD A, (P1_CNT)
    DEC A
    LD B, A
    LD A, (P1_CUR)
    CP B
    JR NC, .ck_up
    INC A
    LD (P1_CUR), A
    XOR A
    LD (PAIR_MOD), A
    LD A, 1
    CALL PLAY_SFX
.ck_up:
    ; [UP] toggles PAIR mode if P1_CUR and P1_CUR+1 share the same rank!
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ck_pass
    CALL CHECK_P1_CAN_PAIR
    OR A
    JR Z, .ck_pass
    LD A, (PAIR_MOD)
    XOR 1
    LD (PAIR_MOD), A
    LD A, 1
    CALL PLAY_SFX
.ck_pass:
    ; [X] PASS -> clears field (if field non-empty) & hands lead to CPU!
    LD A, (K_PASS)
    LD HL, OLD_PASS
    CALL EDGE_KEY
    OR A
    JR Z, .ck_play
    LD A, (FIELD_CNT)
    OR A
    JR Z, .ck_play          ; Cannot pass on empty free lead!
    XOR A
    LD (FIELD_CNT), A
    LD (PAIR_MOD), A
    LD A, $FF
    LD (FIELD_RK), A
    LD A, 1
    LD (TURN_WHO), A
    LD (D_STATE), A
    LD A, 28
    LD (PAUSE_TMR), A
    LD A, 2                 ; "YOU PASSED!! FIELD CLEARED — CPU LEADS!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX
    JP RENDER_TABLE

.ck_play:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    ; Determine requested play count (1 or 2)
    LD A, (FIELD_CNT)
    CP 2
    JR NZ, .pl_nc
    ; Field requires a PAIR! Auto-verify pair at P1_CUR!
    CALL CHECK_P1_CAN_PAIR
    OR A
    JR Z, .bad_play
    LD A, 2
    JR .pl_chk
.pl_nc:
    CP 1
    JR Z, .pl_s1
    ; Empty field: use PAIR_MOD (0->1, 1->2)
    LD A, (PAIR_MOD)
    INC A
    JR .pl_chk
.pl_s1:
    LD A, 1
.pl_chk:
    LD (TMP_A), A           ; play count (1 or 2)
    ; Get rank of P1_HAND[P1_CUR]
    LD A, (P1_CUR)
    LD E, A
    LD D, 0
    LD HL, P1_HAND
    ADD HL, DE
    LD A, (HL)
    LD (TMP_B), A           ; card 0
    AND $0F                 ; rank 0..12
    LD C, A
    ; Must beat FIELD_RK if FIELD_CNT > 0!
    LD A, (FIELD_CNT)
    OR A
    JR Z, .ok_play
    LD A, (FIELD_RK)
    CP C                    ; need C > FIELD_RK -> Carry when FIELD_RK < C!
    JR C, .ok_play
.bad_play:
    LD A, 1                 ; "MUST PLAY HIGHER CARD/PAIR THAN TABLE (OR [X] PASS)!"
    CALL SET_MSG_A
    RET

.ok_play:
    ; Play 1 or 2 cards onto the table!
    LD A, (TMP_A)
    LD (FIELD_CNT), A
    LD A, C
    LD (FIELD_RK), A
    LD A, (TMP_B)
    LD (FIELD_C0), A
    LD A, (TMP_A)
    CP 2
    JR NZ, .rm1
    ; Also save card 1 & remove 2 cards starting at P1_CUR!
    LD A, (P1_CUR)
    INC A
    LD E, A
    LD D, 0
    LD HL, P1_HAND
    ADD HL, DE
    LD A, (HL)
    LD (FIELD_C1), A
    LD A, (P1_CUR)
    CALL REMOVE_P1_AT_A
.rm1:
    LD A, (P1_CUR)
    CALL REMOVE_P1_AT_A
    XOR A
    LD (PAIR_MOD), A
    ; Clamp cursor
    LD A, (P1_CNT)
    OR A
    JR Z, .p1_wins
    LD B, A
    LD A, (P1_CUR)
    CP B
    JR C, .cur_ok
    LD A, B
    DEC A
    LD (P1_CUR), A
.cur_ok:
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    ; Check 8-GIRI (rank == 5)!!
    LD A, (FIELD_RK)
    CP 5
    JR NZ, .pass_to_cpu
    XOR A
    LD (FIELD_CNT), A
    LD A, $FF
    LD (FIELD_RK), A
    LD A, 3                 ; "8-GIRI!! TABLE CLEARED!! LEAD ANY CARD AGAIN!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    JP RENDER_TABLE

.pass_to_cpu:
    LD A, 1
    LD (TURN_WHO), A
    LD (D_STATE), A
    LD A, 28
    LD (PAUSE_TMR), A
    LD A, 4                 ; "NICE PLAY!! CPU THINKING OF A COUNTER..."
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    JP RENDER_TABLE

.p1_wins:
    LD A, 2
    LD (D_STATE), A
    LD A, 6                 ; "HAND EMPTY!! YOU ARE DAIFUGO!! PRESS [R] REMATCH!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4
    CALL PLAY_SFX
    JP RENDER_TABLE

; Check if P1_CUR and P1_CUR+1 exist & have identical rank! Returns A=1 yes, 0 no!
CHECK_P1_CAN_PAIR:
    LD A, (P1_CUR)
    INC A
    LD HL, P1_CNT
    CP (HL)
    JR NC, .cp_no
    LD E, A
    LD D, 0
    LD HL, P1_HAND
    ADD HL, DE
    LD B, (HL)
    DEC HL
    LD A, (HL)
    AND $0F
    LD C, A
    LD A, B
    AND $0F
    CP C
    JR NZ, .cp_no
    LD A, 1
    RET
.cp_no:
    XOR A
    RET

; Remove card at index A from P1_HAND and decrement P1_CNT!
REMOVE_P1_AT_A:
    LD HL, P1_CNT
    DEC (HL)
    LD C, A
    LD A, (HL)
    SUB C                   ; number of bytes to shift left
    RET Z
    RET C
    LD B, A
    LD E, C
    LD D, 0
    LD HL, P1_HAND
    ADD HL, DE
.rp_l:
    INC HL
    LD A, (HL)
    DEC HL
    LD (HL), A
    INC HL
    DJNZ .rp_l
    RET

REMOVE_CPU_AT_A:
    LD HL, CPU_CNT
    DEC (HL)
    LD C, A
    LD A, (HL)
    SUB C
    RET Z
    RET C
    LD B, A
    LD E, C
    LD D, 0
    LD HL, CPU_HAND
    ADD HL, DE
.rc_l:
    INC HL
    LD A, (HL)
    DEC HL
    LD (HL), A
    INC HL
    DJNZ .rc_l
    RET

; --- Smart CPU Turn! ---
DF_ST_CPU:
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    LD A, (FIELD_CNT)
    CP 2
    JR Z, .cpu_pair
    ; Empty (0) or Single (1): find lowest CPU card with rank > FIELD_RK (or index 0 if empty)!
    LD A, (CPU_CNT)
    LD B, A
    LD C, 0                 ; idx = 0..CPU_CNT-1
    LD HL, CPU_HAND
.cs_lp:
    LD A, (HL)
    AND $0F
    LD D, A
    LD A, (FIELD_CNT)
    OR A
    JR Z, .cs_hit
    LD A, (FIELD_RK)
    CP D                    ; Carry if FIELD_RK < D!
    JR C, .cs_hit
    INC HL
    INC C
    DJNZ .cs_lp
    JP .cpu_pass

.cs_hit:
    LD A, 1
    LD (FIELD_CNT), A
    LD A, D
    LD (FIELD_RK), A
    LD A, (HL)
    LD (FIELD_C0), A
    LD A, C
    CALL REMOVE_CPU_AT_A
    JR .cpu_after

.cpu_pair:
    ; Scan CPU_HAND for lowest pair with rank > FIELD_RK!
    LD A, (CPU_CNT)
    CP 2
    JR C, .cpu_pass
    DEC A
    LD B, A
    LD C, 0
    LD HL, CPU_HAND
.cp_lp:
    LD A, (HL)
    AND $0F
    LD D, A
    INC HL
    LD A, (HL)
    AND $0F
    CP D
    JR NZ, .cp_nx
    LD A, (FIELD_RK)
    CP D
    JR C, .cp_hit
.cp_nx:
    INC C
    DJNZ .cp_lp
    JR .cpu_pass

.cp_hit:
    LD A, 2
    LD (FIELD_CNT), A
    LD A, D
    LD (FIELD_RK), A
    LD A, (HL)
    LD (FIELD_C1), A
    DEC HL
    LD A, (HL)
    LD (FIELD_C0), A
    LD A, C
    CALL REMOVE_CPU_AT_A
    LD A, C
    CALL REMOVE_CPU_AT_A

.cpu_after:
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, (CPU_CNT)
    OR A
    JR Z, .cpu_wins
    ; Check CPU 8-GIRI (rank == 5)!!
    LD A, (FIELD_RK)
    CP 5
    JR NZ, .to_p1_turn
    XOR A
    LD (FIELD_CNT), A
    LD A, $FF
    LD (FIELD_RK), A
    LD A, 28
    LD (PAUSE_TMR), A
    LD A, 5                 ; "CPU PLAYED 8-GIRI!! TABLE CLEARED — CPU LEADS!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    JP RENDER_TABLE

.cpu_pass:
    XOR A
    LD (FIELD_CNT), A
    LD A, $FF
    LD (FIELD_RK), A
    LD (TURN_WHO), A
    LD (D_STATE), A
    LD A, 5                 ; Wait -> let's use msg 0 for CPU pass -> P1 free lead!
    LD A, 0                 ; "CPU PASSED!! YOUR FREE LEAD! PLAY SINGLE OR [UP] PAIR!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    JP RENDER_TABLE

.to_p1_turn:
    XOR A
    LD (TURN_WHO), A
    LD (D_STATE), A
    LD A, 0
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    JP RENDER_TABLE

.cpu_wins:
    LD A, 2
    LD (D_STATE), A
    LD A, 7                 ; "CPU WINS DAIFUGO!! PRESS [R] FOR REMATCH!"
    CALL SET_MSG_A
    LD A, 3
    CALL PLAY_SFX
    JP RENDER_TABLE

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (D_STATE)
    OR A
    JR NZ, .us_off
    LD A, (P1_CNT)
    OR A
    JR Z, .us_off
    ; Sprite 0: Primary Card Cursor at x=(1+P1_CUR*3)*8, y=11*8-1 = 87!
    LD (IY+0), 87
    LD A, (P1_CUR)
    LD B, A
    ADD A, A
    ADD A, B                ; *3
    INC A                   ; +1
    ADD A, A
    ADD A, A
    ADD A, A                ; *8
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 11           ; Bright Yellow!
    ; Sprite 1: Optional 2nd card highlight when PAIR_MOD == 1 or FIELD_CNT == 2!
    LD A, (PAIR_MOD)
    OR A
    JR Z, .us_1
    LD (IY+4), 87
    LD A, (IY+1)
    ADD A, 24
    LD (IY+5), A
    LD (IY+6), 0
    LD (IY+7), 7            ; Cyan Pair Highlight!
    LD (IY+8), $D0
    RET
.us_1:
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
    LD B, 12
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
    JP NZ, DF_R17
    BIT 1, (HL)
    JP NZ, DF_R18
    BIT 2, (HL)
    JP NZ, DF_R20L
    BIT 3, (HL)
    JP NZ, DF_R20R
    RET
DF_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (P1_CNT)
    LD HL, LINE_STR + 4
    CALL FMT2_A_HL
    LD A, (CPU_CNT)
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
DF_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (TURN_WHO)
    OR A
    JR Z, .r18_f
    LD A, 'C'
    LD (LINE_STR + 5), A
    LD A, 'P'
    LD (LINE_STR + 6), A
    LD A, 'U'
    LD (LINE_STR + 7), A
.r18_f:
    LD A, (FIELD_CNT)
    ADD A, '0'
    LD (LINE_STR + 15), A
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
DF_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
DF_R20R:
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
    ADD A, 53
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
    LD (K_ACT), A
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
    LD (K_ACT), A
.r5:
    BIT 5, B                ; [X] = row 5 bit 5!
    JR NZ, .r6
    LD A, 1
    LD (K_PASS), A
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
    ADD A, $22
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

STR_R17_STATIC: DB "DAIFUGO YOU:10  CPU:10  [3..A<2 8=GIRI]                 ", 0
STR_R18_STATIC: DB "TABLE : TURN:YOU  PILE:0  [UP:PAIR]                     ", 0
TPL_R17_DYN:    DB "YOU:10  CPU:10  [3..A<2 8=GIRI] ", 0
TPL_R18_DYN:    DB "TURN:YOU  PILE:0  [UP:PAIR]     ", 0
STR_CTRL:       DB "L/R:PICK  [UP]:PAIR  [Z]:PLAY  [X]:PASS  [R]:NEW DEAL   ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7
M_0:            DB "YOUR TURN!! PLAY A STRONGER CARD/PAIR OR [X] TO PASS!   ", 0
M_1:            DB "ILLEGAL PLAY!! MUST BEAT TABLE RANK & MATCH CARD COUNT! ", 0
M_2:            DB "YOU PASSED!! TABLE CLEARED — CPU TAKES FREE LEAD!       ", 0
M_3:            DB "8-GIRI!! TABLE CLEARED!! LEAD ANY CARD OR PAIR AGAIN!   ", 0
M_4:            DB "CARD PLAYED!! CPU IS CHOOSING A COUNTERPLAY...          ", 0
M_5:            DB "CPU PLAYED 8-GIRI!! TABLE CLEARED — CPU LEADS AGAIN!    ", 0
M_6:            DB "HAND EMPTY!! YOU ARE DAIFUGO!! PRESS [R] FOR REMATCH!   ", 0
M_7:            DB "CPU EMPTIED HAND FIRST!! CPU WINS! PRESS [R] TO REPLAY! ", 0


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
