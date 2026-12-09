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
; RAM MEMORY MAP ($C000..$F37F)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B  ($C000..$C2FF)
RAM_SAT     EQU $C300       ; 128B  ($C300..$C37F)
SP_OWN      EQU $C400       ; 24B   (0=Open, 1=P1, 2=CPU)
SP_LVL      EQU $C420       ; 24B   (0..3 upgrade houses/hotel)

V_FRAME     EQU $C500
RNG_L       EQU $C502
RNG_H       EQU $C503
TURN_NUM    EQU $C504
CUR_PL      EQU $C505       ; 0=P1, 1=CPU
PHASE       EQU $C506       ; 0=WAIT_ROLL, 1=ROLLING, 2=HOPPING, 3=P1_DECIDE, 4=PAUSE, 5=GAMEOVER
PH_TMR      EQU $C507
DIE_VAL     EQU $C508       ; 1..6
STEPS_LEFT  EQU $C509
DECIDE_MODE EQU $C50A       ; 0=BUY, 1=UPGRADE
WINNER      EQU $C50B       ; 1=P1, 2=CPU

PL_POS      EQU $C510       ; 2B
PL_CASH     EQU $C512       ; 4B (signed 16-bit LE)
PL_DEEDS    EQU $C516       ; 2B
PL_NET      EQU $C518       ; 4B (Net worth = cash + property values)

G_DIRTY     EQU $C51C
MSG_ID      EQU $C51D
CUR_SP_IDX  EQU $C51E

SFX_TMR     EQU $C520
SFX_TYPE    EQU $C521

K_A         EQU $C530
K_B         EQU $C531
K_N         EQU $C532
OLD_A       EQU $C534
OLD_B       EQU $C535
OLD_N       EQU $C536

TMP_0       EQU $C540
TMP_1       EQU $C541
TMP_2       EQU $C542
TMP_3       EQU $C543
TMP_HL      EQU $C544
T4_TIDS     EQU $C548       ; 3B: per-bank dynamic tile ID allocators [bank0, bank1, bank2]
T4_BANK     EQU $C54B
T4_COL      EQU $C54C
T4_ROW      EQU $C54D
T4_ATTR     EQU $C54E
T4_BUF      EQU $C550       ; 8B tile scratch
CELL_STR    EQU $C558       ; 8B space string scratch
LINE_STR    EQU $C560       ; 64B formatted line scratch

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

    ; Load compact base tiles (0..55 = 448B) to ALL 3 SCREEN 2 Banks!
    ; Leaves tiles 56..255 (200 tiles/bank!) free for 4x8 HD typography!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 448
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 448
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 448
    CALL VDP_LDIRVM

    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 448
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 448
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 448
    CALL VDP_LDIRVM

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 64
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD A, $5A
    LD (RNG_L), A
    LD A, $A3
    LD (RNG_H), A
    CALL INIT_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_dr
    XOR A
    LD (G_DIRTY), A
    CALL CALC_NET_WORTHS
    CALL RENDER_BOARD_PNT
    CALL BLIT_PNT_FULL
.no_dr:
    CALL UPDATE_SAT
    CALL BLIT_SAT
    EI

    CALL READ_INPUTS
    CALL GAME_TICK
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    LD HL, SP_OWN
    LD DE, SP_OWN + 1
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, SP_LVL
    LD DE, SP_LVL + 1
    LD BC, 23
    LD (HL), 0
    LDIR

    LD A, 1
    LD (TURN_NUM), A
    LD (DIE_VAL), A
    XOR A
    LD (CUR_PL), A
    LD (PHASE), A
    LD (PH_TMR), A
    LD (STEPS_LEFT), A
    LD (WINNER), A
    LD (PL_POS), A
    LD (PL_POS + 1), A
    LD (PL_DEEDS), A
    LD (PL_DEEDS + 1), A
    LD (MSG_ID), A
    LD (CUR_SP_IDX), A

    LD HL, 1500
    LD (PL_CASH), HL
    LD (PL_CASH + 2), HL
    LD (PL_NET), HL
    LD (PL_NET + 2), HL

    LD A, 1
    LD (G_DIRTY), A
    RET

; Compute total Net Worth (Cash + owned property values) for both P1 and CPU!
CALC_NET_WORTHS:
    LD HL, (PL_CASH)
    LD (PL_NET), HL
    LD HL, (PL_CASH + 2)
    LD (PL_NET + 2), HL
    XOR A
    LD (TMP_0), A
.cn_l:
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, SP_OWN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .cn_nx
    PUSH AF
    LD A, (TMP_0)
    CALL GET_SP_PTR
    LD DE, 4
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)              ; DE = property price
    POP AF
    CP 1
    JR NZ, .cn_c
    LD HL, (PL_NET)
    ADD HL, DE
    LD (PL_NET), HL
    JR .cn_nx
.cn_c:
    LD HL, (PL_NET + 2)
    ADD HL, DE
    LD (PL_NET + 2), HL
.cn_nx:
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 24
    JR C, .cn_l
    RET

; ============================================================================
; MAIN TURN STATE MACHINE
; ============================================================================
GAME_TICK:
    LD A, (K_N)
    LD HL, OLD_N
    CALL EDGE_KEY
    OR A
    JR Z, .gt_ph
    CALL INIT_GAME
    LD A, 2
    CALL PLAY_SFX
    RET

.gt_ph:
    LD A, (PHASE)
    OR A
    JP Z, PH_WAIT_ROLL
    CP 1
    JP Z, PH_ROLLING
    CP 2
    JP Z, PH_HOPPING
    CP 3
    JP Z, PH_P1_DECIDE
    CP 4
    JP Z, PH_PAUSE
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    CALL INIT_GAME
    RET

PH_WAIT_ROLL:
    LD A, (CUR_PL)
    OR A
    JR NZ, .cpu_wait
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    JR .start_roll
.cpu_wait:
    LD A, (PH_TMR)
    OR A
    JR Z, .start_roll
    DEC A
    LD (PH_TMR), A
    RET
.start_roll:
    LD A, 1
    LD (PHASE), A
    LD A, 14
    LD (PH_TMR), A
    LD A, 1
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

PH_ROLLING:
    LD A, (PH_TMR)
    OR A
    JR Z, .roll_done
    DEC A
    LD (PH_TMR), A
    AND 1
    RET NZ
    CALL RAND_1_TO_6
    LD (DIE_VAL), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.roll_done:
    CALL RAND_1_TO_6
    LD (DIE_VAL), A
    LD (STEPS_LEFT), A
    LD A, 2
    LD (PHASE), A
    LD A, 6
    LD (PH_TMR), A
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

PH_HOPPING:
    LD A, (PH_TMR)
    OR A
    JR Z, .do_hop
    DEC A
    LD (PH_TMR), A
    RET
.do_hop:
    LD A, (CUR_PL)
    LD E, A
    LD D, 0
    LD HL, PL_POS
    ADD HL, DE
    LD A, (HL)
    INC A
    CP 24
    JR C, .no_go
    XOR A
    LD (HL), A
    LD (CUR_SP_IDX), A
    PUSH HL
    LD DE, 200
    CALL ADD_CUR_CASH_DE
    LD A, 4
    CALL PLAY_SFX
    POP HL
    JR .hop_st
.no_go:
    LD (HL), A
    LD (CUR_SP_IDX), A
    LD A, 1
    CALL PLAY_SFX
.hop_st:
    LD A, 1
    LD (G_DIRTY), A
    LD HL, STEPS_LEFT
    DEC (HL)
    JR Z, .landed
    LD A, 6
    LD (PH_TMR), A
    RET
.landed:
    JP RESOLVE_LANDING

RESOLVE_LANDING:
    LD A, (CUR_SP_IDX)
    CALL GET_SP_PTR
    INC HL
    INC HL
    LD A, (HL)              ; type: 0=GO, 1=PROP, 2=TAX, 3=EVT, 4=PARK, 5=AUDIT
    OR A
    JR Z, .rl_go
    CP 1
    JR Z, .rl_prop
    CP 2
    JR Z, .rl_tax
    CP 3
    JR Z, .rl_evt
    CP 4
    JR Z, .rl_park
    LD DE, 100
    CALL SUB_CUR_CASH_DE
    LD A, 8
    JP ENTER_PAUSE_MSG

.rl_go:
    LD A, 1
    JP ENTER_PAUSE_MSG
.rl_tax:
    LD DE, 120
    CALL SUB_CUR_CASH_DE
    LD A, 6
    JP ENTER_PAUSE_MSG
.rl_park:
    LD DE, 100
    CALL ADD_CUR_CASH_DE
    LD A, 7
    JP ENTER_PAUSE_MSG
.rl_evt:
    CALL NEXT_RNG
    BIT 0, A
    JR Z, .ev_bad
    LD DE, 150
    CALL ADD_CUR_CASH_DE
    LD A, 9
    JP ENTER_PAUSE_MSG
.ev_bad:
    LD DE, 80
    CALL SUB_CUR_CASH_DE
    LD A, 10
    JP ENTER_PAUSE_MSG

.rl_prop:
    LD A, (CUR_SP_IDX)
    LD E, A
    LD D, 0
    LD HL, SP_OWN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .pr_free
    LD B, A
    LD A, (CUR_PL)
    INC A
    CP B
    JR Z, .pr_own
    ; Pay rent!
    LD A, (CUR_SP_IDX)
    CALL CALC_RENT_SP_DE
    PUSH DE
    CALL SUB_CUR_CASH_DE
    POP DE
    CALL ADD_RIVAL_CASH_DE
    LD A, 3
    CALL PLAY_SFX
    LD A, 4
    JP ENTER_PAUSE_MSG

.pr_own:
    LD A, (CUR_SP_IDX)
    LD E, A
    LD D, 0
    LD HL, SP_LVL
    ADD HL, DE
    LD A, (HL)
    CP 3
    JR NC, .pr_max
    LD A, (CUR_SP_IDX)
    CALL GET_PRICE_SP_DE
    SRL D
    RR E
    LD A, (CUR_PL)
    OR A
    JR NZ, .cpu_upg
    CALL CAN_CUR_AFFORD_DE
    JR C, .pr_broke
    LD A, 1
    LD (DECIDE_MODE), A
    LD A, 3
    LD (PHASE), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.cpu_upg:
    LD HL, 200
    ADD HL, DE
    EX DE, HL
    CALL CAN_CUR_AFFORD_DE
    JR C, .pr_max
    CALL DO_UPGRADE_CUR
    LD A, 5
    JP ENTER_PAUSE_MSG
.pr_max:
    LD A, 11
    JP ENTER_PAUSE_MSG

.pr_free:
    LD A, (CUR_SP_IDX)
    CALL GET_PRICE_SP_DE
    LD A, (CUR_PL)
    OR A
    JR NZ, .cpu_buy
    CALL CAN_CUR_AFFORD_DE
    JR C, .pr_broke
    XOR A
    LD (DECIDE_MODE), A
    LD A, 3
    LD (PHASE), A
    LD A, 1
    LD (G_DIRTY), A
    RET
.cpu_buy:
    LD HL, 150
    ADD HL, DE
    EX DE, HL
    CALL CAN_CUR_AFFORD_DE
    JR C, .pr_broke
    CALL DO_BUY_CUR
    LD A, 2
    JP ENTER_PAUSE_MSG

.pr_broke:
    LD A, 3
    JP ENTER_PAUSE_MSG

PH_P1_DECIDE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .pd_x
    LD A, (DECIDE_MODE)
    OR A
    JR NZ, .pd_u
    CALL DO_BUY_CUR
    LD A, 2
    JP ENTER_PAUSE_MSG
.pd_u:
    CALL DO_UPGRADE_CUR
    LD A, 5
    JP ENTER_PAUSE_MSG
.pd_x:
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 3
    JP ENTER_PAUSE_MSG

DO_BUY_CUR:
    LD A, (CUR_SP_IDX)
    CALL GET_PRICE_SP_DE
    CALL SUB_CUR_CASH_DE
    LD A, (CUR_SP_IDX)
    LD E, A
    LD D, 0
    LD HL, SP_OWN
    ADD HL, DE
    LD A, (CUR_PL)
    INC A
    LD (HL), A
    LD HL, PL_DEEDS
    LD A, (CUR_PL)
    LD E, A
    ADD HL, DE
    INC (HL)
    LD A, 4
    CALL PLAY_SFX
    RET

DO_UPGRADE_CUR:
    LD A, (CUR_SP_IDX)
    CALL GET_PRICE_SP_DE
    SRL D
    RR E
    CALL SUB_CUR_CASH_DE
    LD A, (CUR_SP_IDX)
    LD E, A
    LD D, 0
    LD HL, SP_LVL
    ADD HL, DE
    INC (HL)
    LD A, 4
    CALL PLAY_SFX
    RET

ENTER_PAUSE_MSG:
    LD (MSG_ID), A
    CALL CHECK_WIN_COND
    OR A
    JR Z, .ep_ok
    LD (WINNER), A
    LD A, 5
    LD (PHASE), A
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.ep_ok:
    LD A, 4
    LD (PHASE), A
    LD A, 24
    LD (PH_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    RET

PH_PAUSE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    JR NZ, .end_turn
    LD A, (PH_TMR)
    OR A
    JR Z, .end_turn
    DEC A
    LD (PH_TMR), A
    RET
.end_turn:
    LD A, (CUR_PL)
    XOR 1
    LD (CUR_PL), A
    OR A
    JR NZ, .to_cpu
    LD HL, TURN_NUM
    INC (HL)
    XOR A
    LD (PHASE), A
    LD (PH_TMR), A
    JR .et_d
.to_cpu:
    XOR A
    LD (PHASE), A
    LD A, 14
    LD (PH_TMR), A
.et_d:
    LD A, (CUR_PL)
    LD E, A
    LD D, 0
    LD HL, PL_POS
    ADD HL, DE
    LD A, (HL)
    LD (CUR_SP_IDX), A
    LD A, 1
    LD (G_DIRTY), A
    RET

CHECK_WIN_COND:
    LD HL, (PL_CASH)
    BIT 7, H
    JR NZ, .w_cpu
    LD HL, (PL_CASH + 2)
    BIT 7, H
    JR NZ, .w_p1
    LD HL, (PL_CASH)
    LD DE, 3000
    OR A
    SBC HL, DE
    JR NC, .w_p1
    LD HL, (PL_CASH + 2)
    LD DE, 3000
    OR A
    SBC HL, DE
    JR NC, .w_cpu
    XOR A
    RET
.w_p1: LD A, 1
       RET
.w_cpu: LD A, 2
        RET

; ============================================================================
; SPACE LOOKUP (24B STRIDE: A*24 = (A*3)*8) & RENT ARITHMETIC
; ============================================================================
GET_SP_PTR:
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL              ; *2
    ADD HL, DE              ; *3
    ADD HL, HL              ; *6
    ADD HL, HL              ; *12
    ADD HL, HL              ; *24!
    LD DE, SP_TBL
    ADD HL, DE
    RET

GET_PRICE_SP_DE:
    CALL GET_SP_PTR
    LD DE, 4
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    RET

; Input A = space index -> Output DE = live rent = price * (lvl+1) / 4
CALC_RENT_SP_DE:
    PUSH AF
    CALL GET_PRICE_SP_DE
    SRL D
    RR E
    SRL D
    RR E                    ; base 25%
    POP AF
    LD C, A
    LD B, 0
    LD HL, SP_LVL
    ADD HL, BC
    LD A, (HL)
    INC A
    LD B, A
    LD HL, 0
.cr_l:
    ADD HL, DE
    DJNZ .cr_l
    EX DE, HL
    RET

CAN_CUR_AFFORD_DE:
    LD A, (CUR_PL)
    OR A
    JR NZ, .ca_c
    LD HL, (PL_CASH)
    JR .ca_g
.ca_c:
    LD HL, (PL_CASH + 2)
.ca_g:
    BIT 7, H
    SCF
    RET NZ
    OR A
    SBC HL, DE
    RET

ADD_CUR_CASH_DE:
    LD A, (CUR_PL)
    OR A
    JR NZ, .ac_c
    LD HL, (PL_CASH)
    ADD HL, DE
    LD (PL_CASH), HL
    RET
.ac_c:
    LD HL, (PL_CASH + 2)
    ADD HL, DE
    LD (PL_CASH + 2), HL
    RET

ADD_RIVAL_CASH_DE:
    LD A, (CUR_PL)
    OR A
    JR Z, .ar_c
    LD HL, (PL_CASH)
    ADD HL, DE
    LD (PL_CASH), HL
    RET
.ar_c:
    LD HL, (PL_CASH + 2)
    ADD HL, DE
    LD (PL_CASH + 2), HL
    RET

SUB_CUR_CASH_DE:
    LD A, (CUR_PL)
    OR A
    JR NZ, .sc_c
    LD HL, (PL_CASH)
    OR A
    SBC HL, DE
    LD (PL_CASH), HL
    RET
.sc_c:
    LD HL, (PL_CASH + 2)
    OR A
    SBC HL, DE
    LD (PL_CASH + 2), HL
    RET

; ============================================================================
; FULL HIGH-DENSITY 4x8 BOARD, PLAZA & CONSOLE RENDERER
; ============================================================================
RENDER_BOARD_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Reset per-bank dynamic 4x8 tile ID allocators to 56 (200 free tiles per bank!)
    LD A, 56
    LD (T4_TIDS + 0), A
    LD (T4_TIDS + 1), A
    LD (T4_TIDS + 2), A

    ; 1) Draw all 24 Perimeter Board Spaces with 6-char 4x8 City Names & Live $Price/Rent!
    XOR A
    LD (TMP_0), A
.rb_l:
    LD A, (TMP_0)
    CALL GET_SP_PTR
    LD B, (HL)              ; col
    INC HL
    LD C, (HL)              ; row
    INC HL
    LD A, (HL)              ; type
    LD (TMP_1), A
    INC HL
    LD A, (HL)              ; dist_tile (4..10)
    LD (TMP_2), A
    INC HL
    LD E, (HL)              ; price lo
    INC HL
    LD D, (HL)              ; price hi
    INC HL
    LD (TMP_HL), HL         ; ptr to board6 (6B)

    PUSH BC
    PUSH DE
    ; Row 0 of space: [dist][own][lvl][dist_end]
    CALL PNT_ADDR_BC
    LD A, (TMP_2)
    LD (HL), A
    INC HL

    LD A, (TMP_0)
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, SP_OWN
    ADD HL, DE
    LD A, (HL)
    LD (TMP_3), A           ; save owner (0,1,2)
    POP HL
    OR A
    JR Z, .t1_d
    ADD A, 10
    JR .t1_w
.t1_d:
    LD A, (TMP_2)
.t1_w:
    LD (HL), A
    INC HL

    LD A, (TMP_0)
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, SP_LVL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JR Z, .t2_d
    ADD A, 12
    JR .t2_w
.t2_d:
    LD A, (TMP_2)
.t2_w:
    LD (HL), A
    INC HL

    LD A, (TMP_2)
    ADD A, 36               ; 4..10 -> 40..46 Right-End Caps!
    LD (HL), A

    ; Right vertical hairlines on row+1 and row+2 at col+3
    LD DE, 32
    ADD HL, DE
    LD (HL), 2
    ADD HL, DE
    LD (HL), 2

    POP DE                  ; DE = price
    POP BC                  ; B=col, C=row
    PUSH BC
    PUSH DE

    ; Row 1 of space (col..col+2, row+1): 6-char 4x8 City Name (White)!
    LD HL, (TMP_HL)
    LD DE, CELL_STR
    LD BC, 6
    LDIR
    XOR A
    LD (DE), A
    POP DE
    POP BC
    PUSH BC
    PUSH DE
    INC C                   ; row + 1
    LD HL, CELL_STR
    LD E, $F1               ; White 4x8
    CALL PUT_STR4

    ; Row 2 of space (col..col+2, row+2): Price ($100) or Live Toll (R:$090) or Special Tag!
    POP DE                  ; DE = price
    POP BC                  ; B=col, C=row
    PUSH BC
    LD A, (TMP_1)
    CP 1
    JR NZ, .sp_spec
    LD A, (TMP_3)           ; owner?
    OR A
    JR Z, .sp_open
    ; Owned -> show live rent "R:$XXX" in Owner's Color (Cyan $71 for P1, Crimson $91 for CPU)!
    LD HL, TPL_R6
    LD DE, CELL_STR
    LD BC, 7
    LDIR
    LD A, (TMP_0)
    CALL CALC_RENT_SP_DE
    EX DE, HL
    LD DE, CELL_STR + 3
    CALL FMT3_TO_DE
    LD A, (TMP_3)
    CP 1
    LD E, $71
    JR Z, .sp_pr2
    LD E, $91
    JR .sp_pr2
.sp_open:
    PUSH DE                 ; save price before LDIR clobbers DE!
    LD HL, TPL_P6
    LD DE, CELL_STR
    LD BC, 7
    LDIR
    POP HL                  ; HL = exact price!
    LD DE, CELL_STR + 2
    CALL FMT3_TO_DE
    LD E, $E1               ; Silver price
    JR .sp_pr2
.sp_spec:
    ; Special space tag (6 chars + null = 7B stride)
    OR A
    JR Z, .ss_go
    CP 2
    JR Z, .ss_tx
    CP 3
    JR Z, .ss_ev
    CP 4
    JR Z, .ss_pk
    LD HL, TAG_AUD
    LD E, $91
    JR .sp_pr2
.ss_go: LD HL, TAG_GO
        LD E, $31
        JR .sp_pr2
.ss_tx: LD HL, TAG_TAX
        LD E, $91
        JR .sp_pr2
.ss_ev: LD HL, TAG_EVT
        LD E, $B1
        JR .sp_pr2
.ss_pk: LD HL, TAG_PRK
        LD E, $31
.sp_pr2:
    POP BC
    INC C
    INC C                   ; row + 2
    LD A, (TMP_1)
    CP 1
    JR NZ, .sp_call
    LD HL, CELL_STR
.sp_call:
    CALL PUT_STR4

    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 24
    JP C, .rb_l

    ; 2) Draw Center Plaza Frame (cols 4..27, rows 3..14 -> Tiles 47..54!)
    LD B, 4
    LD C, 3
    CALL PNT_ADDR_BC
    LD (HL), 47
    INC HL
    LD B, 22
.bt_l: LD (HL), 48
       INC HL
       DJNZ .bt_l
    LD (HL), 49

    LD C, 4
.bm_l:
    PUSH BC
    LD B, 4
    CALL PNT_ADDR_BC
    LD (HL), 50
    LD DE, 23
    ADD HL, DE
    LD (HL), 51
    POP BC
    INC C
    LD A, C
    CP 14
    JR C, .bm_l

    LD B, 4
    LD C, 14
    CALL PNT_ADDR_BC
    LD (HL), 52
    INC HL
    LD B, 22
.bb_l: LD (HL), 53
       INC HL
       DJNZ .bb_l
    LD (HL), 54

    ; 3) Center Plaza Row 4: "METRO TYCOON HD         TRN:01   GOAL:$3000" (44 chars!)
    LD HL, TPL_HDR
    LD DE, LINE_STR
    LD BC, 45
    LDIR
    LD A, (TURN_NUM)
    LD HL, LINE_STR + 28
    CALL FMT2_TO_HL
    LD HL, LINE_STR
    LD B, 5
    LD C, 4
    LD E, $71               ; Cyan Header
    CALL PUT_STR4

    ; 4) Center Plaza Row 5 & 6: P1 & CPU Full Finance Rows + Giant 16x16 Die (cols 24..25)!
    ;    ">P1  CASH:$1500  DEEDS:00  NET:$1500  " (38 chars = cols 5..23!)
    LD HL, TPL_P1
    LD DE, LINE_STR
    LD BC, 39
    LDIR
    LD A, (CUR_PL)
    OR A
    JR NZ, .p1_ns
    LD A, '>'
    LD (LINE_STR), A
.p1_ns:
    LD HL, (PL_CASH)
    LD DE, LINE_STR + 11
    CALL FMT4_SIGNED_DE
    LD A, (PL_DEEDS)
    LD HL, LINE_STR + 23
    CALL FMT2_TO_HL
    LD HL, (PL_NET)
    LD DE, LINE_STR + 32
    CALL FMT4_SIGNED_DE
    LD HL, LINE_STR
    LD B, 5
    LD C, 5
    LD E, $F1               ; Crisp White P1 row
    CALL PUT_STR4

    ; CPU Row 6
    LD HL, TPL_CPU
    LD DE, LINE_STR
    LD BC, 39
    LDIR
    LD A, (CUR_PL)
    OR A
    JR Z, .cp_ns
    LD A, '>'
    LD (LINE_STR), A
.cp_ns:
    LD HL, (PL_CASH + 2)
    LD DE, LINE_STR + 11
    CALL FMT4_SIGNED_DE
    LD A, (PL_DEEDS + 1)
    LD HL, LINE_STR + 23
    CALL FMT2_TO_HL
    LD HL, (PL_NET + 2)
    LD DE, LINE_STR + 32
    CALL FMT4_SIGNED_DE
    LD HL, LINE_STR
    LD B, 5
    LD C, 6
    LD E, $E1               ; Silver CPU row
    CALL PUT_STR4

    ; Giant 16x16 Die (cols 24..25, rows 5..6, tiles 16..39!)
    LD A, (DIE_VAL)
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 16               ; base tile = 16 + (DIE_VAL-1)*4
    PUSH AF
    LD B, 24
    LD C, 5
    CALL PNT_ADDR_BC
    POP AF
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD BC, 31
    ADD HL, BC
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

    ; Row 7: Sleek Plaza Divider
    LD HL, STR_PLZDIV
    LD B, 5
    LD C, 7
    LD E, $41               ; Calm Dark-Blue rule
    CALL PUT_STR4

    ; 5) Center Plaza Rows 8..10: RICH PROPERTY DEED CARD & 4-TIER RENT SCHEDULE!
    ; Row 8: "SITE: FUKUOKA  [CRM ]  PRICE:$360  LV:0    "
    LD HL, TPL_SITE
    LD DE, LINE_STR
    LD BC, 45
    LDIR
    LD A, (CUR_SP_IDX)
    CALL GET_SP_PTR
    PUSH HL
    LD DE, 12               ; offset 12 = name8 (8B)
    ADD HL, DE
    LD DE, LINE_STR + 6
    LD BC, 8
    LDIR
    ; offset 20 = dist4 (4B)
    LD DE, LINE_STR + 16
    LD BC, 4
    LDIR
    POP HL
    LD DE, 4
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL               ; HL = price
    LD DE, LINE_STR + 30
    CALL FMT3_TO_DE
    LD A, (CUR_SP_IDX)
    LD E, A
    LD D, 0
    LD HL, SP_LVL
    ADD HL, DE
    LD A, (HL)
    ADD A, '0'
    LD (LINE_STR + 38), A
    LD HL, LINE_STR
    LD B, 5
    LD C, 8
    LD E, $F1
    CALL PUT_STR4

    ; Row 9: "OWN : OPEN     LIVE RENT:$090  UPGRADE:$180"
    LD HL, TPL_OWN
    LD DE, LINE_STR
    LD BC, 45
    LDIR
    LD A, (CUR_SP_IDX)
    LD E, A
    LD D, 0
    LD HL, SP_OWN
    ADD HL, DE
    LD A, (HL)
    OR A
    LD HL, STR_OW0
    JR Z, .ow_c
    CP 1
    LD HL, STR_OW1
    JR Z, .ow_c
    LD HL, STR_OW2
.ow_c:
    LD DE, LINE_STR + 6
    LD BC, 4
    LDIR
    LD A, (CUR_SP_IDX)
    CALL CALC_RENT_SP_DE
    EX DE, HL
    LD DE, LINE_STR + 26
    CALL FMT3_TO_DE
    LD A, (CUR_SP_IDX)
    CALL GET_PRICE_SP_DE
    SRL D
    RR E
    EX DE, HL
    LD DE, LINE_STR + 40
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 5
    LD C, 9
    LD E, $E1
    CALL PUT_STR4

    ; Row 10: "TIERS: L0:$090  L1:$180  L2:$270  L3:$360  " (Full 4-Level Rent Schedule!)
    LD HL, TPL_TIER
    LD DE, LINE_STR
    LD BC, 45
    LDIR
    LD A, (CUR_SP_IDX)
    CALL GET_PRICE_SP_DE    ; DE = price
    SRL D
    RR E
    SRL D
    RR E                    ; DE = base 25% (L0)
    PUSH DE
    LD H, D
    LD L, E
    LD DE, LINE_STR + 11
    CALL FMT3_TO_DE         ; L0
    POP BC                  ; BC = base
    PUSH BC
    LD H, B
    LD L, C
    ADD HL, BC              ; 2x (L1)
    LD DE, LINE_STR + 20
    CALL FMT3_TO_DE
    POP BC
    PUSH BC
    LD H, B
    LD L, C
    ADD HL, BC
    ADD HL, BC              ; 3x (L2)
    LD DE, LINE_STR + 29
    CALL FMT3_TO_DE
    POP BC
    LD H, B
    LD L, C
    ADD HL, BC
    ADD HL, BC
    ADD HL, BC              ; 4x (L3)
    LD DE, LINE_STR + 38
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 5
    LD C, 10
    LD E, $B1               ; Warm Amber Rent Tiers!
    CALL PUT_STR4

    ; 6) Center Plaza Rows 12..13: Action Prompt / Live Turn Event!
    LD A, (PHASE)
    CP 5
    JR Z, .pr_win
    CP 3
    JR Z, .pr_dec
    OR A
    JR Z, .pr_wait
    ; Event Message (stride 44)
    LD A, (MSG_ID)
    CALL PRINT_MSG_R12
    JR .pr_sub

.pr_wait:
    LD A, (CUR_PL)
    OR A
    LD HL, STR_P1ROLL
    LD E, $31
    JR Z, .pw_w
    LD HL, STR_CPROLL
    LD E, $B1
.pw_w:
    LD B, 5
    LD C, 12
    CALL PUT_STR4
    JR .pr_sub

.pr_dec:
    LD A, (DECIDE_MODE)
    OR A
    LD HL, STR_BUYQ
    JR Z, .pd_w
    LD HL, STR_UPGQ
.pd_w:
    LD B, 5
    LD C, 12
    LD E, $31
    CALL PUT_STR4
    LD HL, STR_ZX
    LD B, 5
    LD C, 13
    LD E, $F1
    CALL PUT_STR4
    JR .bot_bar

.pr_win:
    LD A, (WINNER)
    CP 1
    LD HL, STR_WINP1
    JR Z, .wn_w
    LD HL, STR_WINCP
.wn_w:
    LD B, 5
    LD C, 12
    LD E, $31
    CALL PUT_STR4
    LD HL, STR_AGAIN
    LD B, 5
    LD C, 13
    LD E, $F1
    CALL PUT_STR4
    JR .bot_bar

.pr_sub:
    LD HL, STR_TIP
    LD B, 5
    LD C, 13
    LD E, $E1
    CALL PUT_STR4

    ; 7) Bottom Console (Rows 18..23: 60 chars/row high-density status!)
.bot_bar:
    LD HL, RAM_PNT + 18*32
    LD B, 32
.bd_l: LD (HL), 1
       INC HL
       DJNZ .bd_l

    ; Row 19: Live Board Summary ("BOARD: P1 OWNS 05  CPU OWNS 04  OPEN SITES:09  WIN:$3000")
    LD HL, TPL_SUM
    LD DE, LINE_STR
    LD BC, 58
    LDIR
    LD A, (PL_DEEDS)
    LD HL, LINE_STR + 15
    CALL FMT2_TO_HL
    LD A, (PL_DEEDS + 1)
    LD HL, LINE_STR + 28
    CALL FMT2_TO_HL
    ; Open sites = 18 - P1_DEEDS - CPU_DEEDS
    LD A, 18
    LD HL, PL_DEEDS
    SUB (HL)
    INC HL
    SUB (HL)
    LD HL, LINE_STR + 43
    CALL FMT2_TO_HL
    LD HL, LINE_STR
    LD B, 1
    LD C, 19
    LD E, $F1
    CALL PUT_STR4

    ; Row 21: District Reference & Upgrade Rule
    LD HL, STR_DIST
    LD B, 1
    LD C, 21
    LD E, $E1
    CALL PUT_STR4

    ; Row 23: Full Controls
    LD HL, STR_CTRL
    LD B, 1
    LD C, 23
    LD E, $71
    CALL PUT_STR4
    RET

; Print MSG_TBL[A] (stride 44 = 43 chars + null) at (5, 12)
PRINT_MSG_R12:
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, DE              ; *5
    ADD HL, HL              ; *10
    ADD HL, DE              ; *11
    ADD HL, HL              ; *22
    ADD HL, HL              ; *44!
    LD DE, MSG_TBL
    ADD HL, DE
    LD B, 5
    LD C, 12
    LD E, $B1
    JP PUT_STR4

; ============================================================================
; AUTOMATIC MULTI-BANK 4x8 HALF-WIDTH TEXT RENDERER (USES T4_TIDS[row>>3]!)
; ============================================================================
PUT_STR4:
    LD A, B
    LD (T4_COL), A
    LD A, C
    LD (T4_ROW), A
    LD A, E
    LD (T4_ATTR), A
    ; Auto-compute VRAM bank = row >> 3 (0, 1, or 2)!
    LD A, C
    SRL A
    SRL A
    SRL A
    LD (T4_BANK), A
.ps_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .ps_sp
    INC HL
    LD E, A
    JR .ps_pk
.ps_sp:
    LD E, ' '
.ps_pk:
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
    POP IX

    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    POP IY

    LD HL, T4_BUF
    LD B, 8
.pk_r:
    LD A, (IY+0)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    OR (IX+0)
    LD (HL), A
    INC HL
    INC IX
    INC IY
    DJNZ .pk_r

    ; Allocate next tile ID from T4_TIDS[T4_BANK]!
    LD A, (T4_BANK)
    LD E, A
    LD D, 0
    LD HL, T4_TIDS
    ADD HL, DE
    LD A, (HL)              ; current tid
    INC (HL)                ; increment allocator for this bank!
    PUSH AF

    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (T4_BANK)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, H
    LD D, A
    LD E, L
    PUSH DE
    LD HL, T4_BUF
    LD BC, 8
    CALL VDP_LDIRVM
    POP DE
    LD A, D
    ADD A, $20
    LD H, A
    LD L, E
    CALL VDP_SET_WR
    LD A, (T4_ATTR)
    LD B, 8
.wr_c:
    OUT (VDP_DATA), A
    DJNZ .wr_c

    LD A, (T4_COL)
    LD B, A
    LD A, (T4_ROW)
    LD C, A
    CALL PNT_ADDR_BC
    POP AF
    LD (HL), A
    LD HL, T4_COL
    INC (HL)
    POP HL
    JP .ps_l

PNT_ADDR_BC:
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
    RET

; ============================================================================
; HARDWARE SPRITE PAWNS (2x 16x16 HW SPRITES -> max_spr/line = 2!)
; ============================================================================
UPDATE_SAT:
    LD A, (PL_POS)
    CALL GET_SP_PTR
    LD B, (HL)
    INC HL
    LD C, (HL)
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 7
    DEC A
    LD (RAM_SAT + 0), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 1
    LD (RAM_SAT + 1), A
    XOR A
    LD (RAM_SAT + 2), A
    LD A, 7
    LD (RAM_SAT + 3), A

    LD A, (PL_POS + 1)
    CALL GET_SP_PTR
    LD B, (HL)
    INC HL
    LD C, (HL)
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 7
    DEC A
    LD (RAM_SAT + 4), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 14
    LD (RAM_SAT + 5), A
    LD A, 4
    LD (RAM_SAT + 6), A
    LD A, 9
    LD (RAM_SAT + 7), A

    LD A, $D0
    LD (RAM_SAT + 8), A
    RET

BLIT_SAT:
    LD HL, RAM_SAT
    LD DE, VRAM_SAT
    LD BC, 12
    JP VDP_LDIRVM

; ============================================================================
; NUMBER FORMATTERS, PRNG, INPUTS & PSG SFX
; ============================================================================
FMT4_SIGNED_DE:
    PUSH IX
    PUSH DE
    POP IX
    BIT 7, H
    JR Z, .fs_p
    LD (IX+0), '-'
    LD (IX+1), '0'
    LD (IX+2), '0'
    LD (IX+3), '0'
    POP IX
    RET
.fs_p:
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

FMT2_TO_HL:
    LD B, '0'
.f2:
    CP 10
    JR C, .f2d
    SUB 10
    INC B
    JR .f2
.f2d:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
    RET

NEXT_RNG:
    LD HL, (RNG_L)
    LD A, H
    OR L
    JR NZ, .rn_ok
    LD HL, $ACE1
.rn_ok:
    SRL H
    RR L
    JR NC, .rn_nc
    LD A, H
    XOR $B4
    LD H, A
.rn_nc:
    LD (RNG_L), HL
    LD A, L
    RET

RAND_1_TO_6:
    CALL NEXT_RNG
    AND 7
    CP 6
    JR NC, RAND_1_TO_6
    INC A
    RET

READ_INPUTS:
    XOR A
    LD (K_A), A
    LD (K_B), A
    LD (K_N), A
    LD A, 8
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r1
    LD A, 1
    LD (K_A), A
.r1:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r2
    LD A, 1
    LD (K_A), A
.r2:
    BIT 5, B
    JR NZ, .r3
    LD A, 1
    LD (K_B), A
.r3:
    LD A, 4
    CALL SNSMAT
    BIT 3, A
    JR NZ, .joy
    LD A, 1
    LD (K_N), A
.joy:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (K_A), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 18
    JR Z, .st
    CP 3
    LD A, 12
    JR Z, .st
    LD A, 5
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s2
    CP 3
    JR Z, .s3
    CP 4
    JR Z, .s4
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $68
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s2:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $34
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $B0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s4:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $18
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 13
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

TPL_P6:     DB " $000 ", 0
TPL_R6:     DB "R:$000", 0
TAG_GO:     DB "+$200 ", 0
TAG_TAX:    DB "-$120 ", 0
TAG_EVT:    DB "EVENT ", 0
TAG_PRK:    DB "+$100 ", 0
TAG_AUD:    DB "-$100 ", 0

TPL_HDR:    DB "METRO TYCOON HD         TRN:01   GOAL:$3000 ", 0
TPL_P1:     DB " P1  CASH:$0000  DEEDS:00  NET:$0000  ", 0
TPL_CPU:    DB " CPU CASH:$0000  DEEDS:00  NET:$0000  ", 0
STR_PLZDIV: DB "--------------------------------------------", 0
TPL_SITE:   DB "SITE: XXXXXXXX [XXXX]  PRICE:$000  LV:0     ", 0
TPL_OWN:    DB "OWN : XXXX     LIVE RENT:$000  UPGRADE:$000 ", 0
TPL_TIER:   DB "TIERS: L0:$000  L1:$000  L2:$000  L3:$000   ", 0
STR_OW0:    DB "OPEN"
STR_OW1:    DB "P1  "
STR_OW2:    DB "CPU "

STR_P1ROLL: DB "P1 TURN: PRESS [Z] OR [SPACE] TO ROLL DIE!  ", 0
STR_CPROLL: DB "CPU TURN: ROLLING DIE & EVALUATING DEED...  ", 0
STR_BUYQ:   DB "UNOWNED PROPERTY! PURCHASE THIS DEED?       ", 0
STR_UPGQ:   DB "YOUR PROPERTY! BUILD HOUSE UPGRADE (50%)?   ", 0
STR_ZX:     DB "[Z]:YES, CONFIRM    [X]:PASS TURN           ", 0
STR_WINP1:  DB "VICTORY!! P1 WINS THE METRO TYCOON CUP!!    ", 0
STR_WINCP:  DB "GAME OVER! CPU CLAIMS THE METRO TYCOON CUP! ", 0
STR_AGAIN:  DB "PRESS [Z] OR [N] TO START A NEW MATCH!      ", 0
STR_TIP:    DB "PASS GO:+$200  LAND ON OWN DEED TO UPGRADE! ", 0

TPL_SUM:    DB "BOARD: P1 OWNS 00  CPU OWNS 00  OPEN SITES:18  WIN:$3000 ", 0
STR_DIST:   DB "DISTRICTS: EMR:2 CYN:3 AMB:4 MAG:2 CRM:3 GLD:4 (18 DEEDS)", 0
STR_CTRL:   DB "[Z/SPACE]:ROLL / BUY / UPGRADE    [X]:PASS    [N]:NEW    ", 0

; 43 chars + null = 44B stride!
MSG_TBL:
    DB "WELCOME TO METRO TYCOON! PRESS [Z] TO ROLL!", 0   ; 0
    DB "PASSED GO! COLLECTED +$200 SALARY BONUS!   ", 0   ; 1
    DB "DEED ACQUIRED! PROPERTY ADDED TO PORTFOLIO!", 0   ; 2
    DB "PASSED ON PROPERTY / INSUFFICIENT FUNDS!   ", 0   ; 3
    DB "RIVAL PROPERTY! PAID LIVE RENT TO OWNER!   ", 0   ; 4
    DB "CONSTRUCTED HOUSE UPGRADE! RENT INCREASED! ", 0   ; 5
    DB "MUNICIPAL TAX OFFICE! PAID -$120 CITY TAX! ", 0   ; 6
    DB "FREE PARKING GRANT! COLLECTED +$100 BONUS! ", 0   ; 7
    DB "TAX AUDIT DETENTION! PAID -$100 AUDIT FINE!", 0   ; 8
    DB "CHANCE CARD: MARKET BOOM! DIVIDEND +$150!  ", 0   ; 9
    DB "CHANCE CARD: BUILDING REPAIR BILL -$080!   ", 0   ; 10
    DB "OWNED SITE AT MAX HOTEL TIER - SAFE REST!  ", 0   ; 11

SP_TBL:
    DB 0, 0, 0, 10
    DW 200
    DB "START!", "GO +$200", "SPEC" ; 0 (24B)
    DB 4, 0, 1, 4
    DW 100
    DB "SHIBUY", "SHIBUYA ", "EMR " ; 1 (24B)
    DB 8, 0, 1, 4
    DW 120
    DB "HARAJU", "HARAJUKU", "EMR " ; 2 (24B)
    DB 12, 0, 3, 10
    DW 100
    DB "CHANCE", "CHANCE! ", "CARD" ; 3 (24B)
    DB 16, 0, 1, 5
    DW 140
    DB "UENO  ", "UENO PK ", "CYN " ; 4 (24B)
    DB 20, 0, 1, 5
    DW 160
    DB "AKIBA ", "AKIBA   ", "CYN " ; 5 (24B)
    DB 24, 0, 1, 5
    DW 180
    DB "GINZA ", "GINZA   ", "CYN " ; 6 (24B)
    DB 28, 0, 2, 10
    DW 120
    DB "CTYTAX", "CITY TAX", "TAX " ; 7 (24B)
    DB 28, 3, 1, 6
    DW 200
    DB "ROPPON", "ROPPONGI", "AMB " ; 8 (24B)
    DB 28, 6, 1, 6
    DW 220
    DB "YOKOHA", "YOKOHAMA", "AMB " ; 9 (24B)
    DB 28, 9, 1, 6
    DW 240
    DB "KAMAKU", "KAMAKURA", "AMB " ; 10 (24B)
    DB 28, 12, 1, 6
    DW 260
    DB "SHINJU", "SHINJUKU", "AMB " ; 11 (24B)
    DB 28, 15, 4, 10
    DW 100
    DB "FREEPK", "FREE PRK", "SPEC" ; 12 (24B)
    DB 24, 15, 1, 7
    DW 280
    DB "NAGOYA", "NAGOYA  ", "MAG " ; 13 (24B)
    DB 20, 15, 1, 7
    DW 300
    DB "KYOTO ", "KYOTO   ", "MAG " ; 14 (24B)
    DB 16, 15, 3, 10
    DW 100
    DB "CHANCE", "CHANCE! ", "CARD" ; 15 (24B)
    DB 12, 15, 1, 8
    DW 320
    DB "OSAKA ", "OSAKA   ", "CRM " ; 16 (24B)
    DB 8, 15, 1, 8
    DW 340
    DB "KOBE  ", "KOBE    ", "CRM " ; 17 (24B)
    DB 4, 15, 1, 8
    DW 360
    DB "FUKUOK", "FUKUOKA ", "CRM " ; 18 (24B)
    DB 0, 15, 5, 10
    DW 100
    DB "AUDIT!", "TAX AUD ", "FINE" ; 19 (24B)
    DB 0, 12, 1, 9
    DW 380
    DB "SAPPOR", "SAPPORO ", "GLD " ; 20 (24B)
    DB 0, 9, 1, 9
    DW 420
    DB "OKINAW", "OKINAWA ", "GLD " ; 21 (24B)
    DB 0, 6, 1, 9
    DW 460
    DB "TOKYOB", "TOKYOBAY", "GLD " ; 22 (24B)
    DB 0, 3, 1, 9
    DW 500
    DB "SKYTWR", "SKYTOWER", "GLD " ; 23 (24B)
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
    INCBIN "build/wave4_assets/bg_pgt.bin"
DATA_PCT:
    INCBIN "build/wave4_assets/bg_pct.bin"
DATA_SGT:
    INCBIN "build/wave4_assets/bg_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave4_assets/font4x8.bin"
