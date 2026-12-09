#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#9 Rev 2) — CLASSIC CARD SUITE (3-in-1 + 60-Col Slim Font, MSX1 SCREEN 2)
Three iconic playing card games in ONE 32KB Flat MSX1 ROM ([M] switches modes seamlessly!)
with High-Density 60-Column Proportional Slim Font (DATA_FONT_SLIM):
  - MODE 0: KLONDIKE SOLITAIRE (7-column cascaded tableau + Stock/Waste + 4 Suit Foundations)
  - MODE 1: VIDEO POKER (5-Card Draw Jacks or Better + Full 9-Tier Slim Casino Paytable!)
  - MODE 2: BLACKJACK (21 — Soft-Ace 11/1, Dealer Stands on 17, 3:2 Blackjack, 5-col spaced cards!)
Zero TMS9918A color clash!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_cards_z80():
    return """; PJ06 #9-9 Rev 2: CLASSIC CARD SUITE (Klondike + Video Poker + Blackjack) + 60-Col Slim Font!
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

; RAM Tables
RAM_DECK    EQU $C000
RAM_STOCK   EQU $C040
RAM_WASTE   EQU $C060
RAM_FOUND   EQU $C080
RAM_TAB     EQU $C100
RAM_TAB_LEN EQU $C200

RAM_PK_HAND EQU $C220
RAM_PK_HOLD EQU $C228
RAM_PK_RCNT EQU $C230

RAM_BJ_PLR  EQU $C250
RAM_BJ_DLR  EQU $C260

RAM_PNT     EQU $CA00   ; 768B Screen Name Table
RAM_SAT_BUF EQU $CD00   ; 128B SAT buffer
RAM_SLIM    EQU $CE00   ; 256B Proportional Slim Font Row Buffer (32 tiles x 8B)
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_U     EQU $D005
V_KEY_D     EQU $D006
V_KEY_ACT   EQU $D007
V_KEY_MODE  EQU $D008
V_KEY_RST   EQU $D009
V_KEY_DRAW  EQU $D00A
V_KEY_FND   EQU $D00B
V_KEY_HIT   EQU $D00C
V_KEY_STND  EQU $D00D
V_OLD_ACT   EQU $D00E
V_OLD_MODE  EQU $D00F
V_OLD_RST   EQU $D010
V_OLD_DRAW  EQU $D011
V_OLD_FND   EQU $D012
V_OLD_HIT   EQU $D013
V_OLD_STND  EQU $D014
V_REP_TMR   EQU $D015

G_MODE      EQU $D018   ; 0=KLONDIKE, 1=VIDEO POKER, 2=BLACKJACK
G_BANK_L    EQU $D01A
G_BANK_H    EQU $D01B
G_DECK_POS  EQU $D01C

KL_STOCK_N  EQU $D020
KL_WASTE_N  EQU $D021
KL_CUR_ROW  EQU $D022
KL_CUR_COL  EQU $D023
KL_SEL_ON   EQU $D024
KL_SEL_COL  EQU $D025
KL_SEL_IDX  EQU $D026
KL_MOVES    EQU $D027
KL_FND_TOT  EQU $D028
KL_WON      EQU $D029

PK_STAGE    EQU $D030
PK_CUR      EQU $D031
PK_RANK_ID  EQU $D032
PK_PAYOUT   EQU $D033

BJ_STAGE    EQU $D038
BJ_P_CNT    EQU $D039
BJ_D_CNT    EQU $D03A
BJ_P_VAL    EQU $D03B
BJ_D_VAL    EQU $D03C
BJ_BET      EQU $D03D
BJ_RES      EQU $D03E

TMP_0       EQU $D044
TMP_1       EQU $D045
TMP_2       EQU $D046
TMP_3       EQU $D047
TMP_4       EQU $D048
TMP_5       EQU $D049
SFX_TMR     EQU $D04E
SFX_TYPE    EQU $D04F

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
    LD B, $E0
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

    ; Upload 120 Card + Felt + HOLD tiles (960B) to Bank 0/1/2 (tiles 128..255 FREE for 60-col Slim Font!)
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 960
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 960
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 960
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 960
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 960
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 960
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL CARDS_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL CARDS_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL CARDS_CHECK_GLOBAL
    CALL CARDS_TICK
    CALL CARDS_BUILD_SAT
    CALL CARDS_PSG_UPDATE
    JP MAIN_LOOP

CARDS_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $004F
    LD (HL), 0
    LDIR
    LD A, $4F
    LD (V_RNG), A
    LD A, $B3
    LD (V_RNG2), A
    LD HL, 100
    LD (G_BANK_L), HL
    XOR A
    LD (G_MODE), A
    CALL START_CUR_MODE
    RET

START_CUR_MODE:
    LD A, (G_MODE)
    OR A
    JP Z, KL_INIT
    CP 1
    JP Z, PK_INIT
    JP BJ_INIT

CARDS_CHECK_GLOBAL:
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    JR Z, .cg_rst
    LD A, C
    OR A
    JR NZ, .cg_rst
    LD A, (G_MODE)
    INC A
    CP 3
    JR C, .cm_ok
    XOR A
.cm_ok:
    LD (G_MODE), A
    LD A, 3
    CALL PLAY_SFX
    CALL START_CUR_MODE
    RET
.cg_rst:
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, 1
    CALL PLAY_SFX
    CALL START_CUR_MODE
    RET

CARDS_TICK:
    LD A, (G_MODE)
    OR A
    JP Z, KL_TICK
    CP 1
    JP Z, PK_TICK
    JP BJ_TICK

; ============================================================================
; Shared 52-Card Deck Builder & Shuffler
; ============================================================================
BUILD_SHUFFLE_52:
    LD HL, RAM_DECK
    LD B, 0
.bs_s:
    LD C, 0
.bs_r:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD (HL), A
    INC HL
    INC C
    LD A, C
    CP 13
    JR C, .bs_r
    INC B
    LD A, B
    CP 4
    JR C, .bs_s

    LD B, 51
.sf_l:
    PUSH BC
    LD A, B
    INC A
    LD C, A
    CALL NEXT_RNG
.sf_m:
    CP C
    JR C, .sf_ok
    SUB C
    JR .sf_m
.sf_ok:
    LD L, B
    LD H, RAM_DECK / 256
    LD D, (HL)
    LD L, A
    LD E, (HL)
    LD (HL), D
    LD L, B
    LD (HL), E
    POP BC
    DJNZ .sf_l
    XOR A
    LD (G_DECK_POS), A
    RET

DEAL_ONE_CARD:
    LD A, (G_DECK_POS)
    LD L, A
    INC A
    LD (G_DECK_POS), A
    LD H, RAM_DECK / 256
    LD A, (HL)
    RET

IS_CARD_RED:
    RRCA
    RRCA
    RRCA
    RRCA
    AND 3
    CP 1
    JR Z, .icr_y
    CP 2
    JR Z, .icr_y
    XOR A
    RET
.icr_y:
    LD A, 1
    RET

; ============================================================================
; MODE 0: KLONDIKE SOLITAIRE
; ============================================================================
KL_INIT:
    CALL BUILD_SHUFFLE_52
    XOR A
    LD (KL_WASTE_N), A
    LD (KL_SEL_ON), A
    LD (KL_MOVES), A
    LD (KL_FND_TOT), A
    LD (KL_WON), A
    LD (KL_CUR_COL), A
    LD A, 1
    LD (KL_CUR_ROW), A
    LD HL, RAM_FOUND
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), 0

    LD B, 0
.ki_c:
    PUSH BC
    LD A, B
    INC A
    LD E, B
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD (HL), A
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    LD L, A
    LD H, RAM_TAB / 256
    LD C, B
    INC C
.ki_l:
    PUSH HL
    CALL DEAL_ONE_CARD
    POP HL
    LD D, A
    LD A, C
    CP 1
    JR Z, .ki_up
    SET 7, D
.ki_up:
    LD (HL), D
    INC HL
    DEC C
    JR NZ, .ki_l
    POP BC
    INC B
    LD A, B
    CP 7
    JR C, .ki_c

    LD HL, RAM_STOCK
    LD B, 24
.ki_st:
    PUSH HL
    CALL DEAL_ONE_CARD
    POP HL
    LD (HL), A
    INC HL
    DJNZ .ki_st
    LD A, 24
    LD (KL_STOCK_N), A

    CALL KL_RENDER
    RET

KL_TICK:
    LD A, (V_KEY_DRAW)
    LD B, A
    LD A, (V_OLD_DRAW)
    LD C, A
    LD A, B
    LD (V_OLD_DRAW), A
    OR A
    JR Z, .kt_fnd
    LD A, C
    OR A
    JR NZ, .kt_fnd
    CALL KL_DRAW_STOCK
    RET

.kt_fnd:
    LD A, (V_KEY_FND)
    LD B, A
    LD A, (V_OLD_FND)
    LD C, A
    LD A, B
    LD (V_OLD_FND), A
    OR A
    JR Z, .kt_mv
    LD A, C
    OR A
    JR NZ, .kt_mv
    CALL KL_AUTO_FOUNDATION
    RET

.kt_mv:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .km_d
    XOR A
    LD (V_REP_TMR), A
    JR .kt_act
.km_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .km_go
    DEC A
    LD (V_REP_TMR), A
    JR .kt_act
.km_go:
    LD A, 7
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .km_r
    LD A, (KL_CUR_COL)
    OR A
    JR NZ, .kml1
    LD A, 7
.kml1:
    DEC A
    LD (KL_CUR_COL), A
    LD A, 6
    CALL PLAY_SFX
    JR .kt_act
.km_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .km_u
    LD A, (KL_CUR_COL)
    INC A
    CP 7
    JR C, .kmr1
    XOR A
.kmr1:
    LD (KL_CUR_COL), A
    LD A, 6
    CALL PLAY_SFX
    JR .kt_act
.km_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .km_dn
    XOR A
    LD (KL_CUR_ROW), A
    LD A, 6
    CALL PLAY_SFX
    JR .kt_act
.km_dn:
    LD A, 1
    LD (KL_CUR_ROW), A
    LD A, 6
    CALL PLAY_SFX

.kt_act:
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ

    LD A, (KL_CUR_ROW)
    OR A
    JR NZ, .act_tab
    LD A, (KL_CUR_COL)
    OR A
    JR NZ, .top_w
    XOR A
    LD (KL_SEL_ON), A
    CALL KL_DRAW_STOCK
    RET
.top_w:
    CP 1
    JR NZ, .top_f
    LD A, (KL_WASTE_N)
    OR A
    JR NZ, .sel_w
    LD A, 2
    CALL PLAY_SFX
    RET
.sel_w:
    LD A, 1
    LD (KL_SEL_ON), A
    LD A, 1
    CALL PLAY_SFX
    RET
.top_f:
    LD A, (KL_SEL_ON)
    OR A
    RET Z
    CALL KL_TRY_PLACE_FOUND
    RET

.act_tab:
    LD A, (KL_SEL_ON)
    OR A
    JR NZ, .tab_drop
    LD A, (KL_CUR_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .ts_f
    LD A, 2
    CALL PLAY_SFX
    RET
.ts_f:
    LD B, A
    LD A, (KL_CUR_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    LD L, A
    LD H, RAM_TAB / 256
    LD C, 0
.ts_l:
    BIT 7, (HL)
    JR Z, .ts_hit
    INC HL
    INC C
    DJNZ .ts_l
    RET
.ts_hit:
    LD A, 2
    LD (KL_SEL_ON), A
    LD A, (KL_CUR_COL)
    LD (KL_SEL_COL), A
    LD A, C
    LD (KL_SEL_IDX), A
    LD A, 1
    CALL PLAY_SFX
    RET

.tab_drop:
    CP 2
    JR NZ, .td_go
    LD A, (KL_SEL_COL)
    LD HL, KL_CUR_COL
    CP (HL)
    JR NZ, .td_go
    XOR A
    LD (KL_SEL_ON), A
    LD A, 6
    CALL PLAY_SFX
    RET
.td_go:
    CALL KL_TRY_PLACE_TAB
    RET

KL_DRAW_STOCK:
    XOR A
    LD (KL_SEL_ON), A
    LD A, (KL_STOCK_N)
    OR A
    JR Z, .ks_rec
    DEC A
    LD (KL_STOCK_N), A
    LD E, A
    LD D, 0
    LD HL, RAM_STOCK
    ADD HL, DE
    LD B, (HL)
    LD A, (KL_WASTE_N)
    LD E, A
    INC A
    LD (KL_WASTE_N), A
    LD D, 0
    LD HL, RAM_WASTE
    ADD HL, DE
    LD (HL), B
    LD HL, KL_MOVES
    INC (HL)
    LD A, 1
    CALL PLAY_SFX
    CALL KL_RENDER
    RET
.ks_rec:
    LD A, (KL_WASTE_N)
    OR A
    RET Z
    LD B, A
    LD (KL_STOCK_N), A
    XOR A
    LD (KL_WASTE_N), A
    LD HL, RAM_WASTE
    LD E, B
    DEC E
    LD D, 0
    ADD HL, DE
    LD DE, RAM_STOCK
.kr_l:
    LD A, (HL)
    LD (DE), A
    DEC HL
    INC DE
    DJNZ .kr_l
    LD A, 1
    CALL PLAY_SFX
    CALL KL_RENDER
    RET

CAN_PLACE_FOUND_C:
    LD A, C
    RRCA
    RRCA
    RRCA
    RRCA
    AND 3
    LD E, A
    LD D, 0
    LD HL, RAM_FOUND
    ADD HL, DE
    LD A, C
    AND $0F
    CP (HL)
    JR NZ, .cpf_no
    INC (HL)
    LD HL, KL_FND_TOT
    INC (HL)
    LD A, (HL)
    CP 52
    JR NZ, .cpf_ok
    LD A, 1
    LD (KL_WON), A
.cpf_ok:
    LD A, 1
    RET
.cpf_no:
    XOR A
    RET

KL_AUTO_FOUNDATION:
    XOR A
    LD (KL_SEL_ON), A
    LD A, (KL_CUR_ROW)
    OR A
    JR Z, .af_w
    LD A, (KL_CUR_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .af_fail
    DEC A
    LD B, A
    LD A, (KL_CUR_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    OR B
    LD L, A
    LD H, RAM_TAB / 256
    LD C, (HL)
    BIT 7, C
    JR NZ, .af_fail
    CALL CAN_PLACE_FOUND_C
    OR A
    JR Z, .af_fail
    LD A, (KL_CUR_COL)
    CALL KL_POP_TAB_1
    LD HL, KL_MOVES
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    CALL KL_RENDER
    RET
.af_w:
    LD A, (KL_WASTE_N)
    OR A
    JR Z, .af_fail
    DEC A
    LD E, A
    LD D, 0
    LD HL, RAM_WASTE
    ADD HL, DE
    LD C, (HL)
    CALL CAN_PLACE_FOUND_C
    OR A
    JR Z, .af_fail
    LD HL, KL_WASTE_N
    DEC (HL)
    LD HL, KL_MOVES
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    CALL KL_RENDER
    RET
.af_fail:
    LD A, 2
    CALL PLAY_SFX
    RET

KL_TRY_PLACE_FOUND:
    LD A, (KL_SEL_ON)
    CP 1
    JR Z, .tpf_w
    LD A, (KL_SEL_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .tpf_no
    DEC A
    LD B, A
    LD A, (KL_SEL_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    OR B
    LD L, A
    LD H, RAM_TAB / 256
    LD C, (HL)
    CALL CAN_PLACE_FOUND_C
    OR A
    JR Z, .tpf_no
    LD A, (KL_SEL_COL)
    CALL KL_POP_TAB_1
    JR .tpf_ok
.tpf_w:
    LD A, (KL_WASTE_N)
    OR A
    JR Z, .tpf_no
    DEC A
    LD E, A
    LD D, 0
    LD HL, RAM_WASTE
    ADD HL, DE
    LD C, (HL)
    CALL CAN_PLACE_FOUND_C
    OR A
    JR Z, .tpf_no
    LD HL, KL_WASTE_N
    DEC (HL)
.tpf_ok:
    XOR A
    LD (KL_SEL_ON), A
    LD HL, KL_MOVES
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    CALL KL_RENDER
    RET
.tpf_no:
    XOR A
    LD (KL_SEL_ON), A
    LD A, 2
    CALL PLAY_SFX
    RET

KL_POP_TAB_1:
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    DEC A
    LD (HL), A
    OR A
    RET Z
    DEC A
    LD B, A
    LD A, E
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    OR B
    LD L, A
    LD H, RAM_TAB / 256
    RES 7, (HL)
    RET

KL_TRY_PLACE_TAB:
    LD A, (KL_SEL_ON)
    CP 1
    JR NZ, .pt_ft
    LD A, (KL_WASTE_N)
    DEC A
    LD E, A
    LD D, 0
    LD HL, RAM_WASTE
    ADD HL, DE
    LD C, (HL)
    JR .pt_chk
.pt_ft:
    LD A, (KL_SEL_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, KL_SEL_IDX
    OR (HL)
    LD L, A
    LD H, RAM_TAB / 256
    LD C, (HL)

.pt_chk:
    LD A, (KL_CUR_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .pt_ne
    LD A, C
    AND $0F
    CP 12
    JR Z, .pt_exec
    JP .pt_fail
.pt_ne:
    CP 19
    JP NC, .pt_fail
    DEC A
    LD B, A
    LD A, (KL_CUR_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    OR B
    LD L, A
    LD H, RAM_TAB / 256
    LD B, (HL)
    LD A, C
    AND $0F
    INC A
    LD D, A
    LD A, B
    AND $0F
    CP D
    JP NZ, .pt_fail
    LD A, C
    CALL IS_CARD_RED
    LD D, A
    LD A, B
    CALL IS_CARD_RED
    CP D
    JP Z, .pt_fail

.pt_exec:
    LD A, (KL_SEL_ON)
    CP 1
    JR NZ, .pe_run
    LD A, (KL_CUR_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD B, (HL)
    INC (HL)
    LD A, (KL_CUR_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    OR B
    LD L, A
    LD H, RAM_TAB / 256
    LD (HL), C
    LD HL, KL_WASTE_N
    DEC (HL)
    JR .pe_done

.pe_run:
    LD A, (KL_SEL_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD A, (HL)
    LD B, A
    LD A, (KL_SEL_IDX)
    LD C, A
    LD A, B
    SUB C
    LD (TMP_0), A
    LD (HL), C
    LD A, (KL_SEL_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD (TMP_1), A
    LD A, (KL_CUR_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD B, (HL)
    LD A, (TMP_0)
    ADD A, B
    LD (HL), A
    LD A, (KL_CUR_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    OR B
    LD E, A
    LD D, RAM_TAB / 256
    LD A, (TMP_1)
    LD L, A
    LD H, RAM_TAB / 256
    LD A, (TMP_0)
    LD B, A
.pr_cp:
    LD A, (HL)
    LD (DE), A
    INC HL
    INC DE
    DJNZ .pr_cp

    LD A, (KL_SEL_COL)
    LD E, A
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .pe_done
    DEC A
    LD B, A
    LD A, (KL_SEL_COL)
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    OR B
    LD L, A
    LD H, RAM_TAB / 256
    RES 7, (HL)

.pe_done:
    XOR A
    LD (KL_SEL_ON), A
    LD HL, KL_MOVES
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    CALL KL_RENDER
    RET

.pt_fail:
    XOR A
    LD (KL_SEL_ON), A
    LD A, 2
    CALL PLAY_SFX
    RET

KL_RENDER:
    CALL CLEAR_TABLE_FELT

    ; Row 0 Slim HUD: "KLONDIKE SOLITAIRE   MOVES:000   FOUND:00/52   STOCK:24"
    CALL SLIM_CLEAR_ROW
    LD HL, STR_KL_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, RAM_STR_BUF
    LD HL, STR_KL_MOV
    CALL APP_STR_DE
    LD A, (KL_MOVES)
    CALL APP_DEC3_DE
    LD HL, STR_KL_FND
    CALL APP_STR_DE
    LD A, (KL_FND_TOT)
    CALL APP_DEC2_DE
    LD HL, STR_KL_52
    CALL APP_STR_DE
    LD A, (KL_STOCK_N)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 96
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW
    DI
    LD HL, VRAM_PCT0 + (224 + 12)*8
    LD BC, 6*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 18)*8
    LD BC, 14*8
    LD A, $B1
    CALL VDP_FILLVM
    EI

    ; Row 23 Slim Guide
    CALL SLIM_CLEAR_ROW
    LD HL, STR_KL_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW

    ; Stock & Waste
    LD A, (KL_STOCK_N)
    OR A
    LD D, 2
    LD E, 2
    JR Z, .kr_se
    CALL STAMP_CARD_BACK_3X4
    JR .kr_w
.kr_se:
    CALL STAMP_EMPTY_3X4
.kr_w:
    LD A, (KL_WASTE_N)
    OR A
    LD D, 2
    LD E, 6
    JR Z, .kr_we
    DEC A
    LD L, A
    LD H, 0
    LD BC, RAM_WASTE
    ADD HL, BC
    LD A, (HL)
    CALL STAMP_CARD_3X4
    JR .kr_f
.kr_we:
    CALL STAMP_EMPTY_3X4
.kr_f:
    LD B, 0
.kr_fl:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_FOUND
    ADD HL, DE
    LD C, (HL)
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, 14
    LD E, A
    LD D, 2
    LD A, C
    OR A
    JR Z, .kr_fe
    DEC A
    LD C, A
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    CALL STAMP_CARD_3X4
    JR .kr_fn
.kr_fe:
    PUSH DE
    CALL STAMP_EMPTY_3X4
    POP DE
    LD A, B
    ADD A, 62
    LD C, A
    INC D
    INC E
    CALL CALC_PNT_DE
    LD (HL), C
.kr_fn:
    POP BC
    INC B
    LD A, B
    CP 4
    JR C, .kr_fl

    LD B, 0
.kr_tc:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_TAB_LEN
    ADD HL, DE
    LD C, (HL)
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, 2
    LD (TMP_2), A
    LD A, C
    OR A
    JR NZ, .kr_tne
    LD D, 7
    LD A, (TMP_2)
    LD E, A
    CALL STAMP_EMPTY_3X4
    JR .kr_tnx
.kr_tne:
    LD A, 7
    LD (TMP_3), A
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    RLCA
    LD L, A
    LD H, RAM_TAB / 256
    LD D, 0
.kr_tl:
    LD A, D
    INC A
    CP C
    JR Z, .kr_front
    LD A, (HL)
    PUSH HL
    PUSH BC
    PUSH DE
    LD B, A
    LD A, (TMP_3)
    LD D, A
    LD A, (TMP_2)
    LD E, A
    LD A, B
    BIT 7, A
    JR NZ, .kr_hd_bk
    CALL STAMP_CARD_HDR_3
    JR .kr_hd_nx
.kr_hd_bk:
    CALL STAMP_BACK_HDR_3
.kr_hd_nx:
    POP DE
    POP BC
    POP HL
    LD A, (TMP_3)
    CP 18
    JR NC, .kr_nc_r
    INC A
    LD (TMP_3), A
.kr_nc_r:
    INC HL
    INC D
    JR .kr_tl
.kr_front:
    LD A, (HL)
    LD B, A
    LD A, (TMP_3)
    LD D, A
    LD A, (TMP_2)
    LD E, A
    LD A, B
    CALL STAMP_CARD_3X4
.kr_tnx:
    POP BC
    INC B
    LD A, B
    CP 7
    JP C, .kr_tc

    CALL BLIT_PNT_VRAM
    RET

; ============================================================================
; MODE 1: VIDEO POKER (5-Card Draw — Jacks or Better)
; ============================================================================
PK_INIT:
    XOR A
    LD (PK_CUR), A
    CALL PK_NEW_HAND
    RET

PK_NEW_HAND:
    LD HL, (G_BANK_L)
    LD DE, 5
    OR A
    SBC HL, DE
    JR NC, .pnh_ok
    LD HL, 95
.pnh_ok:
    LD (G_BANK_L), HL
    CALL BUILD_SHUFFLE_52
    LD B, 5
    LD HL, RAM_PK_HAND
    LD DE, RAM_PK_HOLD
.pnh_d:
    PUSH HL
    PUSH DE
    CALL DEAL_ONE_CARD
    POP DE
    POP HL
    LD (HL), A
    XOR A
    LD (DE), A
    INC HL
    INC DE
    DJNZ .pnh_d
    XOR A
    LD (PK_STAGE), A
    LD (PK_RANK_ID), A
    LD (PK_PAYOUT), A
    CALL PK_RENDER
    RET

PK_TICK:
    LD A, (PK_STAGE)
    OR A
    JR Z, .pt_hold
    LD A, (V_KEY_ACT)
    LD HL, V_KEY_DRAW
    OR (HL)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, 1
    CALL PLAY_SFX
    CALL PK_NEW_HAND
    RET

.pt_hold:
    LD A, (V_KEY_DRAW)
    LD B, A
    LD A, (V_OLD_DRAW)
    LD C, A
    LD A, B
    LD (V_OLD_DRAW), A
    OR A
    JR Z, .pt_lr
    LD A, C
    OR A
    JR NZ, .pt_lr
    CALL PK_DO_DRAW
    RET

.pt_lr:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR NZ, .pl_d
    XOR A
    LD (V_REP_TMR), A
    JR .pt_act
.pl_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .pl_go
    DEC A
    LD (V_REP_TMR), A
    JR .pt_act
.pl_go:
    LD A, 7
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .pl_r
    LD A, (PK_CUR)
    OR A
    JR NZ, .pl1
    LD A, 5
.pl1:
    DEC A
    LD (PK_CUR), A
    LD A, 6
    CALL PLAY_SFX
    JR .pt_act
.pl_r:
    LD A, (PK_CUR)
    INC A
    CP 5
    JR C, .plr1
    XOR A
.plr1:
    LD (PK_CUR), A
    LD A, 6
    CALL PLAY_SFX

.pt_act:
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, (PK_CUR)
    LD E, A
    LD D, 0
    LD HL, RAM_PK_HOLD
    ADD HL, DE
    LD A, (HL)
    XOR 1
    LD (HL), A
    LD A, 1
    CALL PLAY_SFX
    CALL PK_RENDER
    RET

PK_DO_DRAW:
    LD B, 5
    LD HL, RAM_PK_HAND
    LD DE, RAM_PK_HOLD
.pdd_l:
    LD A, (DE)
    OR A
    JR NZ, .pdd_n
    PUSH HL
    PUSH DE
    CALL DEAL_ONE_CARD
    POP DE
    POP HL
    LD (HL), A
.pdd_n:
    INC HL
    INC DE
    DJNZ .pdd_l

    CALL PK_EVAL_HAND
    LD A, (PK_PAYOUT)
    OR A
    JR Z, .pdd_lo
    LD E, A
    LD D, 0
    LD HL, (G_BANK_L)
    ADD HL, DE
    LD (G_BANK_L), HL
    LD A, 4
    CALL PLAY_SFX
    JR .pdd_en
.pdd_lo:
    LD A, 2
    CALL PLAY_SFX
.pdd_en:
    LD A, 1
    LD (PK_STAGE), A
    CALL PK_RENDER
    RET

PK_PAY_TBL:
    DB 0, 5, 10, 15, 20, 30, 45, 125, 250, 255

PK_EVAL_HAND:
    LD HL, RAM_PK_RCNT
    LD DE, RAM_PK_RCNT + 1
    LD BC, 12
    LD (HL), 0
    LDIR

    LD A, (RAM_PK_HAND)
    AND $30
    LD (TMP_0), A
    LD A, 1
    LD (TMP_1), A

    LD B, 5
    LD HL, RAM_PK_HAND
.pe_h:
    LD A, (HL)
    INC HL
    LD C, A
    AND $30
    LD DE, TMP_0
    EX DE, HL
    CP (HL)
    EX DE, HL
    JR Z, .pe_s1
    XOR A
    LD (TMP_1), A
.pe_s1:
    LD A, C
    AND $0F
    PUSH HL
    LD E, A
    LD D, 0
    LD HL, RAM_PK_RCNT
    ADD HL, DE
    INC (HL)
    POP HL
    DJNZ .pe_h

    XOR A
    LD (TMP_2), A
    LD (TMP_3), A
    LD (TMP_4), A
    LD B, 0
    LD HL, RAM_PK_RCNT
.pe_c:
    LD A, (HL)
    INC HL
    LD C, A
    LD A, (TMP_2)
    CP C
    JR NC, .pe_m1
    LD A, C
    LD (TMP_2), A
.pe_m1:
    LD A, C
    CP 2
    JR NZ, .pe_cn
    LD A, (TMP_3)
    INC A
    LD (TMP_3), A
    LD A, B
    OR A
    JR Z, .pe_jb
    CP 10
    JR C, .pe_cn
.pe_jb:
    LD A, 1
    LD (TMP_4), A
.pe_cn:
    INC B
    LD A, B
    CP 13
    JR C, .pe_c

    XOR A
    LD (TMP_5), A
    LD A, (TMP_2)
    CP 1
    JR NZ, .pe_res
    LD A, (RAM_PK_RCNT + 0)
    LD HL, RAM_PK_RCNT + 9
    AND (HL)
    INC HL
    AND (HL)
    INC HL
    AND (HL)
    INC HL
    AND (HL)
    OR A
    JR Z, .pe_st
    LD A, 2
    LD (TMP_5), A
    JR .pe_res
.pe_st:
    LD B, 0
.ps_l:
    LD E, B
    LD D, 0
    LD HL, RAM_PK_RCNT
    ADD HL, DE
    LD A, (HL)
    INC HL
    AND (HL)
    INC HL
    AND (HL)
    INC HL
    AND (HL)
    INC HL
    AND (HL)
    OR A
    JR Z, .ps_n
    LD A, 1
    LD (TMP_5), A
    JR .pe_res
.ps_n:
    INC B
    LD A, B
    CP 9
    JR C, .ps_l

.pe_res:
    LD A, (TMP_1)
    OR A
    JR Z, .pr_nf
    LD A, (TMP_5)
    CP 2
    LD B, 9
    JR Z, .pr_set
    CP 1
    LD B, 8
    JR Z, .pr_set
.pr_nf:
    LD A, (TMP_2)
    CP 4
    LD B, 7
    JR Z, .pr_set
    CP 3
    JR NZ, .pr_n3
    LD A, (TMP_3)
    OR A
    LD B, 6
    JR NZ, .pr_set
.pr_n3:
    LD A, (TMP_1)
    OR A
    LD B, 5
    JR NZ, .pr_set
    LD A, (TMP_5)
    OR A
    LD B, 4
    JR NZ, .pr_set
    LD A, (TMP_2)
    CP 3
    LD B, 3
    JR Z, .pr_set
    LD A, (TMP_3)
    CP 2
    LD B, 2
    JR Z, .pr_set
    LD A, (TMP_4)
    OR A
    LD B, 1
    JR NZ, .pr_set
    LD B, 0
.pr_set:
    LD A, B
    LD (PK_RANK_ID), A
    LD E, B
    LD D, 0
    LD HL, PK_PAY_TBL
    ADD HL, DE
    LD A, (HL)
    LD (PK_PAYOUT), A
    RET

PK_RENDER:
    CALL CLEAR_TABLE_FELT

    ; Assign Slim rows: Row 2..4 -> Bank 0 tiles 128..223; Rows 17..19 -> Bank 2 tiles 128..223
    LD HL, RAM_PNT + 2*32
    LD A, 128
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 3*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 4*32
    LD A, 192
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 5*32
    LD DE, RAM_PNT + 5*32 + 1
    LD BC, 31
    LD (HL), 59             ; gold divider below paytable!
    LDIR

    LD HL, RAM_PNT + 17*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 18*32
    LD A, 192
    CALL FILL_SEQ_32

    ; Row 0 Slim HUD: "VIDEO POKER (JACKS OR BETTER)   BANK:$100   BET:$05"
    CALL SLIM_CLEAR_ROW
    LD HL, STR_PK_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, RAM_STR_BUF
    LD HL, STR_BANK_LBL
    CALL APP_STR_DE
    LD HL, (G_BANK_L)
    CALL APP_DEC3_HL_DE
    LD HL, STR_PK_BET
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 144
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW
    DI
    LD HL, VRAM_PCT0 + (224 + 18)*8
    LD BC, 14*8
    LD A, $B1               ; Bright Yellow Bankroll & Bet!
    CALL VDP_FILLVM
    EI

    ; Rows 2..4 High-Density 60-Col Casino Payout Table!
    CALL SLIM_CLEAR_ROW
    LD HL, STR_PK_PAY1
    LD B, 6
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 128*8
    LD A, $B1               ; Bright Yellow top tier!
    CALL SLIM_UPLOAD_ROW

    CALL SLIM_CLEAR_ROW
    LD HL, STR_PK_PAY2
    LD B, 6
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 160*8
    LD A, $71               ; Cyan mid tier!
    CALL SLIM_UPLOAD_ROW

    CALL SLIM_CLEAR_ROW
    LD HL, STR_PK_PAY3
    LD B, 6
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 192*8
    LD A, $E1               ; Silver base tier!
    CALL SLIM_UPLOAD_ROW

    ; 5 Large 4x5 Playing Cards (Rows 8..12, cols 2, 8, 14, 20, 26)
    LD B, 0
.pk_c:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_PK_HAND
    ADD HL, DE
    LD C, (HL)
    LD A, B
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, E
    ADD A, 2
    LD E, A
    LD D, 8
    LD A, C
    CALL STAMP_CARD_4X5
    POP BC
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_PK_HOLD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .pk_nh
    LD A, B
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, E
    ADD A, 2
    LD E, A
    LD D, 14
    CALL CALC_PNT_DE
    LD (HL), 114
    INC HL
    LD (HL), 115
    INC HL
    LD (HL), 116
    INC HL
    LD (HL), 117
.pk_nh:
    POP BC
    INC B
    LD A, B
    CP 5
    JR C, .pk_c

    ; Rows 17..18 Slim Result / Instruction Banner
    CALL SLIM_CLEAR_ROW
    LD A, (PK_STAGE)
    OR A
    JR NZ, .pk_sr
    LD HL, STR_PK_INST1
    LD B, 10
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 160*8
    LD A, $B1
    CALL SLIM_UPLOAD_ROW
    CALL SLIM_CLEAR_ROW
    LD HL, STR_PK_INST2
    LD B, 10
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD A, $E1
    CALL SLIM_UPLOAD_ROW
    JR .pk_gd
.pk_sr:
    LD A, (PK_RANK_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PK_NAME_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD B, 12
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 160*8
    LD A, (PK_RANK_ID)
    OR A
    LD A, $31               ; Light Green win celebration!
    JR NZ, .pks_c
    LD A, $E1               ; Gray no-win
.pks_c:
    CALL SLIM_UPLOAD_ROW
    CALL SLIM_CLEAR_ROW
    LD HL, STR_PK_NEXT
    LD B, 12
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD A, $B1
    CALL SLIM_UPLOAD_ROW

.pk_gd:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_PK_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW
    CALL BLIT_PNT_VRAM
    RET

; ============================================================================
; MODE 2: BLACKJACK (21)
; ============================================================================
BJ_INIT:
    CALL BJ_NEW_HAND
    RET

BJ_NEW_HAND:
    LD HL, (G_BANK_L)
    LD DE, 10
    OR A
    SBC HL, DE
    JR NC, .bnh_ok
    LD HL, 90
.bnh_ok:
    LD (G_BANK_L), HL
    LD A, 10
    LD (BJ_BET), A
    XOR A
    LD (BJ_STAGE), A
    LD (BJ_RES), A
    CALL BUILD_SHUFFLE_52

    CALL DEAL_ONE_CARD
    LD (RAM_BJ_PLR + 0), A
    CALL DEAL_ONE_CARD
    LD (RAM_BJ_DLR + 0), A
    CALL DEAL_ONE_CARD
    LD (RAM_BJ_PLR + 1), A
    CALL DEAL_ONE_CARD
    LD (RAM_BJ_DLR + 1), A
    LD A, 2
    LD (BJ_P_CNT), A
    LD (BJ_D_CNT), A

    CALL BJ_CALC_TOTALS
    LD A, (BJ_P_VAL)
    CP 21
    JR NZ, .bnh_r
    LD A, 1
    LD (BJ_STAGE), A
    LD A, 1
    LD (BJ_RES), A
    LD HL, (G_BANK_L)
    LD DE, 25
    ADD HL, DE
    LD (G_BANK_L), HL
    LD A, 4
    CALL PLAY_SFX
.bnh_r:
    CALL BJ_RENDER
    RET

BJ_TICK:
    LD A, (BJ_STAGE)
    OR A
    JR Z, .bj_play
    LD A, (V_KEY_ACT)
    LD HL, V_KEY_HIT
    OR (HL)
    LD HL, V_KEY_DRAW
    OR (HL)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, 1
    CALL PLAY_SFX
    CALL BJ_NEW_HAND
    RET

.bj_play:
    LD A, (V_KEY_HIT)
    LD HL, V_KEY_ACT
    OR (HL)
    LD B, A
    LD A, (V_OLD_HIT)
    LD C, A
    LD A, B
    LD (V_OLD_HIT), A
    OR A
    JR Z, .bj_st
    LD A, C
    OR A
    JR NZ, .bj_st
    CALL BJ_DO_HIT
    RET
.bj_st:
    LD A, (V_KEY_STND)
    LD B, A
    LD A, (V_OLD_STND)
    LD C, A
    LD A, B
    LD (V_OLD_STND), A
    OR A
    JR Z, .bj_dbl
    LD A, C
    OR A
    JR NZ, .bj_dbl
    CALL BJ_DO_STAND
    RET
.bj_dbl:
    LD A, (V_KEY_DRAW)
    LD B, A
    LD A, (V_OLD_DRAW)
    LD C, A
    LD A, B
    LD (V_OLD_DRAW), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, (BJ_P_CNT)
    CP 2
    RET NZ
    LD HL, (G_BANK_L)
    LD DE, 10
    OR A
    SBC HL, DE
    RET C
    LD (G_BANK_L), HL
    LD A, 20
    LD (BJ_BET), A
    CALL BJ_DO_HIT
    LD A, (BJ_STAGE)
    OR A
    RET NZ
    CALL BJ_DO_STAND
    RET

BJ_DO_HIT:
    LD A, (BJ_P_CNT)
    CP 6
    RET NC
    LD E, A
    INC A
    LD (BJ_P_CNT), A
    LD D, 0
    LD HL, RAM_BJ_PLR
    ADD HL, DE
    PUSH HL
    CALL DEAL_ONE_CARD
    POP HL
    LD (HL), A
    CALL BJ_CALC_TOTALS
    LD A, (BJ_P_VAL)
    CP 22
    JR C, .bh_ok
    LD A, 1
    LD (BJ_STAGE), A
    LD A, 5
    LD (BJ_RES), A
    LD A, 2
    CALL PLAY_SFX
    CALL BJ_RENDER
    RET
.bh_ok:
    LD A, 1
    CALL PLAY_SFX
    CP 21
    JR Z, .bh_21
    CALL BJ_RENDER
    RET
.bh_21:
    CALL BJ_DO_STAND
    RET

BJ_DO_STAND:
.bds_l:
    CALL BJ_CALC_TOTALS
    LD A, (BJ_D_VAL)
    CP 17
    JR NC, .bds_cmp
    LD A, (BJ_D_CNT)
    CP 6
    JR NC, .bds_cmp
    LD E, A
    INC A
    LD (BJ_D_CNT), A
    LD D, 0
    LD HL, RAM_BJ_DLR
    ADD HL, DE
    PUSH HL
    CALL DEAL_ONE_CARD
    POP HL
    LD (HL), A
    JR .bds_l

.bds_cmp:
    LD A, 1
    LD (BJ_STAGE), A
    LD A, (BJ_D_VAL)
    CP 22
    JR C, .bds_nb
    LD A, 3
    LD (BJ_RES), A
    CALL BJ_PAY_WIN
    JR .bds_r
.bds_nb:
    LD B, A
    LD A, (BJ_P_VAL)
    CP B
    JR Z, .bds_push
    JR C, .bds_lose
    LD A, 2
    LD (BJ_RES), A
    CALL BJ_PAY_WIN
    JR .bds_r
.bds_push:
    LD A, 4
    LD (BJ_RES), A
    LD A, (BJ_BET)
    LD E, A
    LD D, 0
    LD HL, (G_BANK_L)
    ADD HL, DE
    LD (G_BANK_L), HL
    LD A, 1
    CALL PLAY_SFX
    JR .bds_r
.bds_lose:
    LD A, 6
    LD (BJ_RES), A
    LD A, 2
    CALL PLAY_SFX
.bds_r:
    CALL BJ_RENDER
    RET

BJ_PAY_WIN:
    LD A, (BJ_BET)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, (G_BANK_L)
    ADD HL, DE
    LD (G_BANK_L), HL
    LD A, 4
    CALL PLAY_SFX
    RET

BJ_CALC_TOTALS:
    LD HL, RAM_BJ_PLR
    LD A, (BJ_P_CNT)
    CALL BJ_EVAL_ONE
    LD (BJ_P_VAL), A
    LD HL, RAM_BJ_DLR
    LD A, (BJ_D_CNT)
    CALL BJ_EVAL_ONE
    LD (BJ_D_VAL), A
    RET

BJ_EVAL_ONE:
    LD B, A
    LD C, 0
    LD D, 0
.be_l:
    LD A, (HL)
    INC HL
    AND $0F
    OR A
    JR NZ, .be_na
    LD A, C
    ADD A, 11
    LD C, A
    INC D
    JR .be_n
.be_na:
    CP 9
    JR C, .be_num
    LD A, C
    ADD A, 10
    LD C, A
    JR .be_n
.be_num:
    INC A
    ADD A, C
    LD C, A
.be_n:
    DJNZ .be_l
.be_adj:
    LD A, C
    CP 22
    RET C
    LD A, D
    OR A
    JR Z, .be_ret
    DEC D
    LD A, C
    SUB 10
    LD C, A
    JR .be_adj
.be_ret:
    LD A, C
    RET

BJ_RENDER:
    CALL CLEAR_TABLE_FELT

    ; Assign Slim rows: Row 2 -> Bank 0 160..191; Rows 10,11,13 -> Bank 1 128..223
    LD HL, RAM_PNT + 2*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 10*32
    LD A, 128
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 11*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 13*32
    LD A, 192
    CALL FILL_SEQ_32

    ; Row 0 Slim HUD: "CASINO BLACKJACK (3:2)   BANK:$100   BET:$10"
    CALL SLIM_CLEAR_ROW
    LD HL, STR_BJ_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, RAM_STR_BUF
    LD HL, STR_BANK_LBL
    CALL APP_STR_DE
    LD HL, (G_BANK_L)
    CALL APP_DEC3_HL_DE
    LD HL, STR_BJ_BET_L
    CALL APP_STR_DE
    LD A, (BJ_BET)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 136
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW
    DI
    LD HL, VRAM_PCT0 + (224 + 17)*8
    LD BC, 15*8
    LD A, $B1
    CALL VDP_FILLVM
    EI

    ; Row 2 Slim Dealer Header
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_BJ_DLR
    CALL APP_STR_DE
    LD A, (BJ_STAGE)
    OR A
    JR Z, .bj_dq
    LD A, (BJ_D_VAL)
    CALL APP_DEC2_DE
    LD HL, STR_BJ_DFIN
    CALL APP_STR_DE
    JR .bj_do
.bj_dq:
    LD HL, STR_BJ_DHID
    CALL APP_STR_DE
.bj_do:
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 8
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 160*8
    LD A, $71               ; Cyan Dealer label
    CALL SLIM_UPLOAD_ROW

    ; Dealer Cards (Rows 4..8, col = 2 + i*5 -> crisp 1-tile green gap between cards!)
    LD A, (BJ_D_CNT)
    LD B, A
    LD C, 0
.bdc_l:
    PUSH BC
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, C                ; i*5!
    ADD A, 2
    LD E, A
    LD D, 4
    LD A, (BJ_STAGE)
    OR A
    JR NZ, .bdc_sh
    LD A, C
    CP 1
    JR NZ, .bdc_sh
    CALL STAMP_CARD_BACK_4X5
    JR .bdc_n
.bdc_sh:
    LD A, C
    LD L, A
    LD H, 0
    LD BC, RAM_BJ_DLR
    ADD HL, BC
    LD A, (HL)
    CALL STAMP_CARD_4X5
.bdc_n:
    POP BC
    INC C
    LD A, C
    CP B
    JR C, .bdc_l

    ; Rows 10..11 Center Banner
    CALL SLIM_CLEAR_ROW
    LD A, (BJ_RES)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, BJ_MSG_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD B, 8
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 128*8
    LD A, $B1               ; Bright Yellow status
    CALL SLIM_UPLOAD_ROW

    CALL SLIM_CLEAR_ROW
    LD A, (BJ_STAGE)
    OR A
    LD HL, STR_BJ_SUB_P
    JR Z, .bjs2
    LD HL, STR_PK_NEXT
.bjs2:
    LD B, 8
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 160*8
    LD A, $E1
    CALL SLIM_UPLOAD_ROW

    ; Row 13 Slim Player Header
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_BJ_PLR
    CALL APP_STR_DE
    LD A, (BJ_P_VAL)
    CALL APP_DEC2_DE
    LD HL, STR_BJ_PNOTE
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 8
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 192*8
    LD A, $31               ; Light Green Player header!
    CALL SLIM_UPLOAD_ROW

    ; Player Cards (Rows 15..19, col = 2 + i*5 -> crisp 1-tile green gap!)
    LD A, (BJ_P_CNT)
    LD B, A
    LD C, 0
.bpc_l:
    PUSH BC
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, C                ; i*5!
    ADD A, 2
    LD E, A
    LD D, 15
    LD A, C
    LD L, A
    LD H, 0
    LD BC, RAM_BJ_PLR
    ADD HL, BC
    LD A, (HL)
    CALL STAMP_CARD_4X5
    POP BC
    INC C
    LD A, C
    CP B
    JR C, .bpc_l

    ; Row 23 Slim Guide
    CALL SLIM_CLEAR_ROW
    LD HL, STR_BJ_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW
    CALL BLIT_PNT_VRAM
    RET

; ============================================================================
; Shared Card Rendering & 60-Col Slim Font Engine
; ============================================================================
CLEAR_TABLE_FELT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 57
    LDIR
    LD HL, RAM_PNT + 0*32
    LD A, 224
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 59
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 60
    LDIR
    LD HL, RAM_PNT + 23*32
    LD A, 224
    CALL FILL_SEQ_32
    RET

FILL_SEQ_32:
    LD B, 32
.fs32:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fs32
    RET

BLIT_PNT_VRAM:
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

CALC_PNT_DE:
    LD L, D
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
    RET

DECODE_CARD_TILES:
    LD B, A
    AND $0F
    LD C, A
    LD A, B
    CALL IS_CARD_RED
    OR A
    LD A, C
    JR Z, .dct_b
    ADD A, 13
.dct_b:
    LD C, A
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND 3
    LD B, C
    LD C, A
    ADD A, 26
    LD E, A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, 30
    LD C, E
    RET

STAMP_CARD_HDR_3:
    PUSH DE
    CALL DECODE_CARD_TILES
    POP DE
    CALL CALC_PNT_DE
    LD (HL), B
    INC HL
    LD (HL), 46
    INC HL
    LD (HL), C
    RET

STAMP_BACK_HDR_3:
    CALL CALC_PNT_DE
    LD (HL), 51
    INC HL
    LD (HL), 51
    INC HL
    LD (HL), 51
    RET

STAMP_CARD_3X4:
    PUSH DE
    CALL DECODE_CARD_TILES
    LD (TMP_4), A
    POP DE
    CALL CALC_PNT_DE
    LD (HL), B
    INC HL
    LD (HL), 46
    INC HL
    LD (HL), C
    LD DE, 30
    ADD HL, DE
    LD A, (TMP_4)
    LD (HL), 47
    INC HL
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, 30
    ADD HL, DE
    INC A
    LD (HL), 47
    INC HL
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, 30
    ADD HL, DE
    LD (HL), 48
    INC HL
    LD (HL), 48
    INC HL
    LD (HL), 48
    RET

STAMP_CARD_BACK_3X4:
    CALL CALC_PNT_DE
    LD (HL), 51
    INC HL
    LD (HL), 51
    INC HL
    LD (HL), 51
    LD DE, 30
    ADD HL, DE
    LD (HL), 52
    INC HL
    LD (HL), 52
    INC HL
    LD (HL), 52
    LD DE, 30
    ADD HL, DE
    LD (HL), 52
    INC HL
    LD (HL), 52
    INC HL
    LD (HL), 52
    LD DE, 30
    ADD HL, DE
    LD (HL), 53
    INC HL
    LD (HL), 53
    INC HL
    LD (HL), 53
    RET

STAMP_EMPTY_3X4:
    CALL CALC_PNT_DE
    LD (HL), 54
    INC HL
    LD (HL), 54
    INC HL
    LD (HL), 54
    LD DE, 30
    ADD HL, DE
    LD (HL), 55
    INC HL
    LD (HL), 55
    INC HL
    LD (HL), 55
    LD DE, 30
    ADD HL, DE
    LD (HL), 55
    INC HL
    LD (HL), 55
    INC HL
    LD (HL), 55
    LD DE, 30
    ADD HL, DE
    LD (HL), 56
    INC HL
    LD (HL), 56
    INC HL
    LD (HL), 56
    RET

STAMP_CARD_4X5:
    PUSH DE
    CALL DECODE_CARD_TILES
    LD (TMP_4), A
    POP DE
    CALL CALC_PNT_DE
    LD (HL), B
    INC HL
    LD (HL), 46
    INC HL
    LD (HL), 46
    INC HL
    LD (HL), C
    LD DE, 29
    ADD HL, DE
    LD A, (TMP_4)
    LD (HL), 47
    INC HL
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    INC HL
    LD (HL), 47
    LD DE, 29
    ADD HL, DE
    INC A
    LD (HL), 47
    INC HL
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    INC HL
    LD (HL), 47
    LD DE, 29
    ADD HL, DE
    LD (HL), 47
    INC HL
    LD (HL), 47
    INC HL
    LD (HL), 47
    INC HL
    LD (HL), 47
    LD DE, 29
    ADD HL, DE
    LD (HL), 48
    INC HL
    LD (HL), 48
    INC HL
    LD (HL), 48
    INC HL
    LD (HL), 48
    RET

STAMP_CARD_BACK_4X5:
    CALL CALC_PNT_DE
    LD B, 4
.cb0: LD (HL), 51
    INC HL
    DJNZ .cb0
    LD C, 3
.cbm:
    LD DE, 28
    ADD HL, DE
    LD B, 4
.cb1: LD (HL), 52
    INC HL
    DJNZ .cb1
    DEC C
    JR NZ, .cbm
    LD DE, 28
    ADD HL, DE
    LD B, 4
.cb2: LD (HL), 53
    INC HL
    DJNZ .cb2
    RET

; ============================================================================
; 60-Column Proportional Slim Font Engine (DATA_FONT_SLIM -> RAM_SLIM -> VRAM!)
; ============================================================================
SLIM_CLEAR_ROW:
    LD HL, RAM_SLIM
    LD DE, RAM_SLIM + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    RET

SLIM_UPLOAD_ROW:
    DI
    PUSH AF
    PUSH DE
    LD HL, RAM_SLIM
    LD BC, 256
    CALL VDP_LDIRVM
    POP HL
    LD DE, $2000
    ADD HL, DE
    POP AF
    LD BC, 256
    CALL VDP_FILLVM
    EI
    RET

SLIM_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SLIM_PLOT_CHAR
    POP HL
    INC HL
    JR SLIM_DRAW_STR

SLIM_PLOT_CHAR:
    SUB 32
    JR NC, .sp1
    XOR A
.sp1:
    CP 64
    JR C, .sp2
    XOR A
.sp2:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT_SLIM
    ADD HL, DE
    LD A, (HL)
    LD (TMP_2), A
    INC HL
    LD A, B
    CP 248
    JR NC, .spd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD C, 1
    LD D, 6
.spr:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .shd
    LD E, A
.shl:
    SRL H
    RR L
    DEC E
    JR NZ, .shl
.shd:
    LD A, B
    AND $F8
    ADD A, C
    LD E, A
    LD A, H
    LD H, RAM_SLIM / 256
    LD D, L
    LD L, E
    OR (HL)
    LD (HL), A
    LD A, D
    OR A
    JR Z, .nr2
    LD A, B
    CP 248
    JR NC, .nr2
    LD A, E
    ADD A, 8
    LD L, A
    LD A, D
    OR (HL)
    LD (HL), A
.nr2:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .spr
    POP BC
.spd:
    LD A, (TMP_2)
    INC A
    ADD A, B
    JR NC, .sp_ok
    LD A, 250
.sp_ok:
    LD B, A
    RET

APP_STR_DE:
    LD A, (HL)
    OR A
    RET Z
    LD (DE), A
    INC HL
    INC DE
    JR APP_STR_DE

APP_DEC2_DE:
    LD B, '0'
.ad2t: CP 10
    JR C, .ad2o
    SUB 10
    INC B
    JR .ad2t
.ad2o:
    ADD A, '0'
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    LD (DE), A
    INC DE
    RET

APP_DEC3_DE:
    LD B, '0'
.ad3h: CP 100
    JR C, .ad3t
    SUB 100
    INC B
    JR .ad3h
.ad3t:
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    JP APP_DEC2_DE

APP_DEC3_HL_DE:
    LD BC, 100
    CALL .a3d
    LD BC, 10
    CALL .a3d
    LD A, L
    ADD A, '0'
    LD (DE), A
    INC DE
    RET
.a3d:
    LD A, '0'
.a3l:
    OR A
    SBC HL, BC
    JR C, .a3r
    INC A
    JR .a3l
.a3r:
    ADD HL, BC
    LD (DE), A
    INC DE
    RET

; ============================================================================
; Sprites
; ============================================================================
CARDS_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_MODE)
    OR A
    JR Z, .sat_kl
    CP 1
    JR Z, .sat_pk
    JP .sat_end

.sat_kl:
    LD A, (KL_CUR_COL)
    ADD A, A
    ADD A, A
    ADD A, 3
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    LD A, (KL_CUR_ROW)
    OR A
    LD E, 10
    JR Z, .sk1
    LD E, 49
.sk1:
    LD A, (V_FRAME)
    AND 16
    LD C, $0B
    JR Z, .sk2
    LD C, $07
.sk2:
    LD (HL), E
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), C
    INC HL
    LD A, (KL_SEL_ON)
    OR A
    JR Z, .sat_end
    CP 1
    JR NZ, .sk_st
    LD A, 46
    LD (HL), A
    INC HL
    LD A, 56
    LD (HL), A
    INC HL
    LD (HL), 5
    INC HL
    LD (HL), $08
    INC HL
    JP .sat_end
.sk_st:
    LD A, (KL_SEL_COL)
    ADD A, A
    ADD A, A
    ADD A, 3
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    LD A, (KL_SEL_IDX)
    ADD A, 7
    CP 19
    JR C, .sky
    LD A, 18
.sky:
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 5
    INC HL
    LD (HL), $08
    INC HL
    JP .sat_end

.sat_pk:
    LD A, (PK_STAGE)
    OR A
    JR NZ, .sat_end
    LD A, (PK_CUR)
    ADD A, A
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 3
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD D, A
    LD A, 56
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), $0B
    INC HL

.sat_end:
    LD (HL), $D0
    RET

CARDS_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 32
    OTIR
    RET

; ============================================================================
; Input, PSG SFX, RNG, VDP & Slot Mapper
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_MODE), A
    LD (V_KEY_RST), A
    LD (V_KEY_DRAW), A
    LD (V_KEY_FND), A
    LD (V_KEY_HIT), A
    LD (V_KEY_STND), A

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nr
    LD A, 1
    LD (V_KEY_R), A
.nr:
    BIT 4, B
    JR NZ, .nl
    LD A, 1
    LD (V_KEY_L), A
.nl:
    BIT 5, B
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_U), A
.nu:
    BIT 6, B
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_D), A
.nd:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_ACT), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 0, B
    JR NZ, .nst
    LD A, 1
    LD (V_KEY_STND), A
.nst:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    BIT 2, B
    JR NZ, .nmd
    LD A, 1
    LD (V_KEY_MODE), A
.nmd:
    LD A, 3
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .ndr
    LD A, 1
    LD (V_KEY_DRAW), A
.ndr:
    BIT 3, B
    JR NZ, .nfn
    LD A, 1
    LD (V_KEY_FND), A
.nfn:
    BIT 5, B
    JR NZ, .nht
    LD A, 1
    LD (V_KEY_HIT), A
.nht:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    CP 5
    JR Z, .jd
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_U), A
    JR .jt
.jd: LD A, 1
    LD (V_KEY_D), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

CARDS_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 1
    JP Z, .s1
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    LD A, 4
    LD E, $B8
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
    LD A, 4
    LD E, $3C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $24
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    LD A, (SFX_TMR)
    CP 4
    LD E, $22
    JR NC, .s4o
    LD E, $18
.s4o:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $26
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 4
    CALL PSG_OUT
    RET
.soff:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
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

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 6
    JR Z, .stw
    LD A, 8
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

NEXT_RNG:
    LD A, (V_RNG)
    OR A
    JR NZ, .r1
    LD A, $A7
.r1:
    SRL A
    JR NC, .r2
    XOR $B8
.r2:
    LD (V_RNG), A
    LD HL, V_RNG2
    ADD A, (HL)
    ADD A, 17
    LD (HL), A
    RET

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

VDP_FILLVM:
    LD D, A
    CALL VDP_SET_WR
.lp:
    LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .lp
    RET

; High-Density 60-Column Slim-Font Strings!
STR_KL_TITLE: DB "KLONDIKE SOLITAIRE", 0
STR_KL_MOV:   DB "MOVES:", 0
STR_KL_FND:   DB "  FOUND:", 0
STR_KL_52:    DB "/52  STK:", 0
STR_KL_GUIDE: DB "[ARW]MV [SP]PICK/DROP [D]DRAW [F]FOUND [M]MODE [R]NEW", 0

STR_PK_TITLE: DB "VIDEO POKER (JACKS OR BETTER)", 0
STR_BANK_LBL: DB "BANK:$", 0
STR_PK_BET:   DB "  BET:$05", 0
STR_PK_PAY1:  DB "ROYAL FLUSH:$255    STR FLUSH:$250    4 OF A KIND:$125", 0
STR_PK_PAY2:  DB "FULL HOUSE:$45      FLUSH:$30         STRAIGHT:$20", 0
STR_PK_PAY3:  DB "3 OF A KIND:$15     TWO PAIR:$10      JACKS OR BETTER:$5", 0
STR_PK_INST1: DB "USE [<][>] TO SELECT CARDS  --  PRESS [SPACE] TO HOLD", 0
STR_PK_INST2: DB "PRESS [D] TO DRAW REPLACEMENT CARDS & EVALUATE!", 0
STR_PK_NEXT:  DB "PRESS [SPACE] OR [D] FOR NEXT DEAL   /   [M] SWITCH GAME", 0
STR_PK_GUIDE: DB "[<][>] SELECT  [SP] HOLD  [D] DRAW  [M] MODE  [R] NEW", 0

PK_NAME_PTRS:
    DW STR_PN0, STR_PN1, STR_PN2, STR_PN3, STR_PN4, STR_PN5, STR_PN6, STR_PN7, STR_PN8, STR_PN9
STR_PN0: DB "NO WINNING HAND -- BETTER LUCK NEXT DEAL!", 0
STR_PN1: DB "JACKS OR BETTER!!  YOU WIN +$5", 0
STR_PN2: DB "TWO PAIR!!  YOU WIN +$10", 0
STR_PN3: DB "THREE OF A KIND!!  YOU WIN +$15", 0
STR_PN4: DB "STRAIGHT!!  YOU WIN +$20", 0
STR_PN5: DB "FLUSH!!  YOU WIN +$30", 0
STR_PN6: DB "FULL HOUSE!!  YOU WIN +$45", 0
STR_PN7: DB "FOUR OF A KIND!!  YOU WIN +$125", 0
STR_PN8: DB "STRAIGHT FLUSH!!  YOU WIN +$250", 0
STR_PN9: DB "ROYAL FLUSH!!  JACKPOT WIN +$255!!", 0

STR_BJ_TITLE: DB "CASINO BLACKJACK (3:2 PAY)", 0
STR_BJ_BET_L: DB "  BET:$", 0
STR_BJ_DLR:   DB "DEALER HAND: ", 0
STR_BJ_DHID:  DB "??   (HOLE CARD HIDDEN -- STANDS ON 17)", 0
STR_BJ_DFIN:  DB "   (DEALER FINAL HAND)", 0
STR_BJ_PLR:   DB "PLAYER HAND: ", 0
STR_BJ_PNOTE: DB "   (ACES COUNT 11 OR 1 AUTOMATICALLY)", 0
STR_BJ_SUB_P: DB "CHOOSE ACTION: [H/SP] HIT  /  [S] STAND  /  [D] DOUBLE DOWN", 0
STR_BJ_GUIDE: DB "[H/SP] HIT   [S] STAND   [D] DOUBLE   [M] MODE   [R] NEW", 0

BJ_MSG_PTRS:
    DW STR_BM0, STR_BM1, STR_BM2, STR_BM3, STR_BM4, STR_BM5, STR_BM6
STR_BM0: DB "YOUR TURN -- BEAT THE DEALER WITHOUT GOING OVER 21!", 0
STR_BM1: DB "NATURAL BLACKJACK!!  YOU WIN 3:2 PAYOUT (+$15)!!", 0
STR_BM2: DB "PLAYER WINS!!  YOUR HAND BEATS THE DEALER!", 0
STR_BM3: DB "DEALER BUSTS OVER 21!!  PLAYER WINS!!", 0
STR_BM4: DB "PUSH (TIE) -- YOUR BET HAS BEEN RETURNED.", 0
STR_BM5: DB "PLAYER BUSTS OVER 21 -- DEALER WINS THIS HAND.", 0
STR_BM6: DB "DEALER WINS THIS HAND -- TRY AGAIN!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/cards_assets/cards_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/cards_assets/cards_pgt.bin"
    ORG $6C00
DATA_PCT:
    INCBIN "build/cards_assets/cards_pct.bin"
"""

def build_cards():
    src = make_cards_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_cards.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_cards.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_cards.rom (Rev 2 — 60-Col Slim Font!): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_cards()
