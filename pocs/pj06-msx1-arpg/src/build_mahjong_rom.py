#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#8 Rev 2) — 2-PLAYER RIICHI MAHJONG (Full-Screen 32x24 + 60-Col Slim Font!)
Authentic 2-Player Japanese Riichi Mahjong vs Smart CPU on MSX1 SCREEN 2:
  - ALL 34 authentic 16x16 Mahjong tiles (1m..9m, 1p..9p, 1s..9s, 東南西北白發中) — ZERO color clash!
  - High-Density Proportional 4x6 Slim Font (DATA_FONT_SLIM, ~60 chars/row!) across ALL HUD bars:
      * Row 0 Top HUD (Bank 0 tiles 224..255): Full title, Round, Wall remaining, Player & CPU points
      * Rows 9-10 Center Lacquer Bar (Bank 1 tiles 160..223): Live 16x16 Dora Indicator + Dora name + Turn/Win Alert
      * Rows 20-21 Yaku & Wait Panel (Bank 2 tiles 160..223): Full Yaku names (RIICHI, MENZEN TSUMO, TANYAO,
        PINFU, YAKUHAI, CHIITOITSU, TOITOI, HONITSU, CHINITSU, DORA) & Tenpai wait status
      * Row 23 Control Bar (Bank 2 tiles 224..255): Complete readable key guide
  - Exact 14-Tile Win Checker, Tenpai/Wait Scanner, Smart Connectedness CPU AI, locked 60fps!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_mahjong_z80():
    return """; PJ06 #9-8 Rev 2: 2-PLAYER RIICHI MAHJONG — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2)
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

; RAM Layout
RAM_WALL    EQU $C000   ; 136B shuffled wall (0..33)
RAM_P_HAND  EQU $C100   ; 14B player hand
RAM_C_HAND  EQU $C120   ; 14B CPU hand
RAM_P_RIV   EQU $C140   ; 24B player discards
RAM_C_RIV   EQU $C160   ; 24B CPU discards
RAM_HIST    EQU $C200   ; 34B histogram
RAM_WORK    EQU $C240   ; 34B working copy
RAM_PNT     EQU $CA00   ; 768B Full 32x24 Screen Name Table
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer
RAM_SLIM    EQU $CE00   ; 256B Single-Row Proportional Slim Font Strip Buffer (32 tiles x 8B)
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter buffer

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_ACT   EQU $D005
V_KEY_RCH   EQU $D006
V_KEY_WIN   EQU $D007
V_KEY_RST   EQU $D008
V_OLD_ACT   EQU $D009
V_OLD_RCH   EQU $D00A
V_OLD_WIN   EQU $D00B
V_OLD_RST   EQU $D00C
V_REP_TMR   EQU $D00D

G_STATE     EQU $D010   ; 0=P_TURN, 1=CPU_THINK, 2=P_RON_PROMPT, 3=SHOWDOWN
G_ROUND     EQU $D011   ; 1..4 (E1..E4)
G_WALL_POS  EQU $D012
G_WALL_REM  EQU $D013   ; 48 down to 0
G_DORA_IND  EQU $D014
G_DORA_TILE EQU $D015
G_CUR_IDX   EQU $D016   ; 0..13
G_P_RIV_CNT EQU $D017
G_C_RIV_CNT EQU $D018
G_P_RIICHI  EQU $D019
G_C_RIICHI  EQU $D01A
G_P_CAN_WIN EQU $D01B
G_P_CAN_RCH EQU $D01C
G_WAIT_CNT  EQU $D01D
G_LAST_DISC EQU $D01E
G_CPU_TMR   EQU $D01F
G_SHOW_RES  EQU $D020   ; 0=DRAW, 1=P_TSUMO, 2=P_RON, 3=C_TSUMO, 4=C_RON
G_WIN_IS_TS EQU $D021
G_WIN_IS_RC EQU $D022
G_WIN_HAN   EQU $D023
G_YAKU_BITS EQU $D024
G_IS_CHIN   EQU $D025
G_DORA_CNT  EQU $D026
G_WIN_PTS_L EQU $D027
G_WIN_PTS_H EQU $D028
G_POT_K     EQU $D029

G_P_PTS_L   EQU $D02A
G_P_PTS_H   EQU $D02B
G_C_PTS_L   EQU $D02C
G_C_PTS_H   EQU $D02D

M_PAIR_T    EQU $D030
M_TRI_CNT   EQU $D031
M_SEQ_CNT   EQU $D032
M_WIN_KIND  EQU $D033
AI_BEST_I   EQU $D034
AI_BEST_SC  EQU $D035
AI_TRY_I    EQU $D036
AI_CUR_SC   EQU $D037
TMP_0       EQU $D038
TMP_1       EQU $D039
TMP_2       EQU $D03A
TMP_3       EQU $D03B
TMP_4       EQU $D03C
SFX_TMR     EQU $D03E
SFX_TYPE    EQU $D03F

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

    ; Upload 156 Mahjong + Table tiles (1248B) to Bank 0, 1, 2 (leaving tiles 160..255 FREE for 60-col Slim Font!)
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 1248
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1248
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1248
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1248
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 1248
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 1248
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    ; Pre-render static Row 23 Slim Control Guide once into Bank 2 tiles 224..255!
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD A, $E1               ; Cool Gray/Silver guide on Black
    CALL SLIM_UPLOAD_ROW
    ; Highlight key bracket zones in Bright Cyan/White
    LD HL, VRAM_PCT2 + 224*8
    LD BC, 32*8
    LD A, $F1
    DI
    CALL VDP_FILLVM
    EI

    CALL MJ_MATCH_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL MJ_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL MJ_CHECK_RESET
    CALL MJ_TICK_STATE
    CALL MJ_BUILD_SAT
    CALL MJ_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; Match Init & Hand Deal
; ============================================================================
MJ_MATCH_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $004F
    LD (HL), 0
    LDIR
    LD A, $6D
    LD (V_RNG), A
    LD A, $39
    LD (V_RNG2), A
    LD A, 1
    LD (G_ROUND), A
    LD HL, 250
    LD (G_P_PTS_L), HL
    LD (G_C_PTS_L), HL
    XOR A
    LD (G_POT_K), A
    CALL MJ_DEAL_HAND
    RET

MJ_DEAL_HAND:
    XOR A
    LD (G_P_RIV_CNT), A
    LD (G_C_RIV_CNT), A
    LD (G_P_RIICHI), A
    LD (G_C_RIICHI), A
    LD (G_P_CAN_WIN), A
    LD (G_P_CAN_RCH), A
    LD (G_WAIT_CNT), A
    LD (G_SHOW_RES), A
    LD (G_WIN_HAN), A
    LD (G_YAKU_BITS), A
    LD A, 48
    LD (G_WALL_REM), A
    LD A, 13
    LD (G_CUR_IDX), A

    LD HL, RAM_WALL
    LD B, 0
.bw_l:
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    LD (HL), B
    INC HL
    INC B
    LD A, B
    CP 34
    JR C, .bw_l

    LD B, 135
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
    LD H, RAM_WALL / 256
    LD D, (HL)
    LD L, A
    LD E, (HL)
    LD (HL), D
    LD L, B
    LD (HL), E
    POP BC
    DJNZ .sf_l

    LD HL, RAM_WALL
    LD DE, RAM_P_HAND
    LD BC, 13
    LDIR
    LD DE, RAM_C_HAND
    LD BC, 13
    LDIR
    LD A, (HL)
    LD (G_DORA_IND), A
    CALL CALC_NEXT_DORA
    LD (G_DORA_TILE), A
    LD A, 27
    LD (G_WALL_POS), A

    LD A, $FF
    LD (RAM_P_HAND + 13), A
    LD (RAM_C_HAND + 13), A

    LD HL, RAM_P_HAND
    CALL SORT_13_TILES
    LD HL, RAM_C_HAND
    CALL SORT_13_TILES

    CALL PLAYER_START_TURN
    RET

CALC_NEXT_DORA:
    CP 27
    JR NC, .nd_hon
    LD B, A
.nd_m:
    CP 9
    JR C, .nd_s
    SUB 9
    JR .nd_m
.nd_s:
    CP 8
    JR Z, .nd_w9
    LD A, B
    INC A
    RET
.nd_w9:
    LD A, B
    SUB 8
    RET
.nd_hon:
    CP 30
    JR Z, .nd_ew
    CP 33
    JR Z, .nd_dr
    INC A
    RET
.nd_ew:
    LD A, 27
    RET
.nd_dr:
    LD A, 31
    RET

SORT_13_TILES:
    LD B, 12
.s1:
    PUSH BC
    PUSH HL
.s2:
    LD A, (HL)
    INC HL
    CP (HL)
    JR C, .sn
    JR Z, .sn
    LD D, (HL)
    LD (HL), A
    DEC HL
    LD (HL), D
    INC HL
.sn:
    DJNZ .s2
    POP HL
    POP BC
    DJNZ .s1
    RET

DRAW_WALL_TILE:
    LD A, (G_WALL_REM)
    OR A
    JR NZ, .dw_ok
    LD A, $FF
    RET
.dw_ok:
    DEC A
    LD (G_WALL_REM), A
    LD A, (G_WALL_POS)
    LD L, A
    INC A
    LD (G_WALL_POS), A
    LD H, RAM_WALL / 256
    LD A, (HL)
    RET

PLAYER_START_TURN:
    CALL DRAW_WALL_TILE
    CP $FF
    JP Z, TRIGGER_DRAW_END
    LD (RAM_P_HAND + 13), A
    LD A, 13
    LD (G_CUR_IDX), A
    XOR A
    LD (G_STATE), A
    LD (G_P_CAN_WIN), A
    LD (G_P_CAN_RCH), A

    LD HL, RAM_P_HAND
    LD A, 1
    LD (G_WIN_IS_TS), A
    LD A, (G_P_RIICHI)
    LD (G_WIN_IS_RC), A
    CALL EVAL_HAND_14_WIN
    OR A
    JR Z, .pst_chk_rch
    LD A, 1
    LD (G_P_CAN_WIN), A
    LD A, 4
    CALL PLAY_SFX
    JR .pst_rend

.pst_chk_rch:
    LD A, (G_P_RIICHI)
    OR A
    JR NZ, .pst_rend
    CALL CHECK_PLAYER_TENPAI_ANY
    LD (G_P_CAN_RCH), A

.pst_rend:
    CALL MJ_RENDER_FULL
    RET

TRIGGER_DRAW_END:
    LD A, 3
    LD (G_STATE), A
    XOR A
    LD (G_SHOW_RES), A
    LD A, 2
    CALL PLAY_SFX
    CALL MJ_RENDER_FULL
    RET

MJ_CHECK_RESET:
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
    CALL MJ_MATCH_INIT
    RET

MJ_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, MJ_ST_PLAYER
    CP 1
    JP Z, MJ_ST_CPU
    CP 2
    JP Z, MJ_ST_RON_PROMPT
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
    LD A, (G_ROUND)
    INC A
    CP 5
    JR C, .nr_ok
    LD A, 1
    LD HL, 250
    LD (G_P_PTS_L), HL
    LD (G_C_PTS_L), HL
.nr_ok:
    LD (G_ROUND), A
    LD A, 1
    CALL PLAY_SFX
    CALL MJ_DEAL_HAND
    RET

MJ_ST_PLAYER:
    LD A, (V_KEY_WIN)
    LD B, A
    LD A, (V_OLD_WIN)
    LD C, A
    LD A, B
    LD (V_OLD_WIN), A
    OR A
    JR Z, .sp_rch
    LD A, C
    OR A
    JR NZ, .sp_rch
    LD A, (G_P_CAN_WIN)
    OR A
    JR Z, .sp_rch
    LD A, 1
    LD (G_SHOW_RES), A
    CALL FINISH_PLAYER_WIN
    RET

.sp_rch:
    LD A, (V_KEY_RCH)
    LD B, A
    LD A, (V_OLD_RCH)
    LD C, A
    LD A, B
    LD (V_OLD_RCH), A
    OR A
    JR Z, .sp_lr
    LD A, C
    OR A
    JR NZ, .sp_lr
    LD A, (G_P_CAN_RCH)
    OR A
    JR Z, .sp_lr
    LD A, (G_P_RIICHI)
    OR A
    JR NZ, .sp_lr
    LD A, (G_CUR_IDX)
    CALL CHECK_PLAYER_TENPAI_WITHOUT_A
    OR A
    JR NZ, .do_p_rch
    LD A, 2
    CALL PLAY_SFX
    RET
.do_p_rch:
    LD A, 1
    LD (G_P_RIICHI), A
    LD HL, (G_P_PTS_L)
    LD DE, 10
    OR A
    SBC HL, DE
    LD (G_P_PTS_L), HL
    LD HL, G_POT_K
    INC (HL)
    LD A, 4
    CALL PLAY_SFX
    JP PLAYER_DO_DISCARD

.sp_lr:
    LD A, (G_P_RIICHI)
    OR A
    JR Z, .sp_mv
    LD A, 13
    LD (G_CUR_IDX), A
    JR .sp_act

.sp_mv:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR NZ, .has_lr
    XOR A
    LD (V_REP_TMR), A
    JR .sp_act
.has_lr:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .do_lr
    DEC A
    LD (V_REP_TMR), A
    JR .sp_act
.do_lr:
    LD A, 6
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (G_CUR_IDX)
    OR A
    JR NZ, .ml1
    LD A, 14
.ml1:
    DEC A
    LD (G_CUR_IDX), A
    LD A, 6
    CALL PLAY_SFX
    JR .sp_act
.mr:
    LD A, (G_CUR_IDX)
    INC A
    CP 14
    JR C, .mr1
    XOR A
.mr1:
    LD (G_CUR_IDX), A
    LD A, 6
    CALL PLAY_SFX

.sp_act:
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

PLAYER_DO_DISCARD:
    LD A, (G_CUR_IDX)
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    LD (G_LAST_DISC), A
    LD A, (RAM_P_HAND + 13)
    LD (HL), A
    LD A, $FF
    LD (RAM_P_HAND + 13), A
    LD HL, RAM_P_HAND
    CALL SORT_13_TILES

    LD A, (G_P_RIV_CNT)
    CP 24
    JR NC, .pr_sk
    LD E, A
    INC A
    LD (G_P_RIV_CNT), A
    LD D, 0
    LD HL, RAM_P_RIV
    ADD HL, DE
    LD A, (G_LAST_DISC)
    LD (HL), A
.pr_sk:
    LD A, 1
    CALL PLAY_SFX

    CALL SCAN_PLAYER_WAITS_13
    LD (G_WAIT_CNT), A

    LD A, (G_LAST_DISC)
    LD (RAM_C_HAND + 13), A
    LD HL, RAM_C_HAND
    XOR A
    LD (G_WIN_IS_TS), A
    LD A, (G_C_RIICHI)
    LD (G_WIN_IS_RC), A
    CALL EVAL_HAND_14_WIN
    OR A
    JR Z, .no_c_ron
    LD A, 4
    LD (G_SHOW_RES), A
    CALL FINISH_CPU_WIN
    RET
.no_c_ron:
    LD A, $FF
    LD (RAM_C_HAND + 13), A

    LD A, 1
    LD (G_STATE), A
    LD A, 16
    LD (G_CPU_TMR), A
    CALL MJ_RENDER_FULL
    RET

MJ_ST_CPU:
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ

    CALL DRAW_WALL_TILE
    CP $FF
    JP Z, TRIGGER_DRAW_END
    LD (RAM_C_HAND + 13), A

    LD HL, RAM_C_HAND
    LD A, 1
    LD (G_WIN_IS_TS), A
    LD A, (G_C_RIICHI)
    LD (G_WIN_IS_RC), A
    CALL EVAL_HAND_14_WIN
    OR A
    JR Z, .cpu_disc
    LD A, 3
    LD (G_SHOW_RES), A
    CALL FINISH_CPU_WIN
    RET

.cpu_disc:
    LD A, (G_C_RIICHI)
    OR A
    JR Z, .cpu_ai
    LD A, 13
    JR .cpu_exec_d
.cpu_ai:
    CALL CPU_CHOOSE_DISCARD
.cpu_exec_d:
    LD E, A
    LD D, 0
    LD HL, RAM_C_HAND
    ADD HL, DE
    LD A, (HL)
    LD (G_LAST_DISC), A
    LD A, (RAM_C_HAND + 13)
    LD (HL), A
    LD A, $FF
    LD (RAM_C_HAND + 13), A
    LD HL, RAM_C_HAND
    CALL SORT_13_TILES

    LD A, (G_C_RIV_CNT)
    CP 24
    JR NC, .cr_sk
    LD E, A
    INC A
    LD (G_C_RIV_CNT), A
    LD D, 0
    LD HL, RAM_C_RIV
    ADD HL, DE
    LD A, (G_LAST_DISC)
    LD (HL), A
.cr_sk:
    LD A, 1
    CALL PLAY_SFX

    LD A, (G_C_RIICHI)
    OR A
    JR NZ, .chk_p_ron
    CALL CHECK_CPU_TENPAI_13
    OR A
    JR Z, .chk_p_ron
    LD A, 1
    LD (G_C_RIICHI), A
    LD HL, (G_C_PTS_L)
    LD DE, 10
    OR A
    SBC HL, DE
    LD (G_C_PTS_L), HL
    LD HL, G_POT_K
    INC (HL)
    LD A, 4
    CALL PLAY_SFX

.chk_p_ron:
    LD A, (G_LAST_DISC)
    LD (RAM_P_HAND + 13), A
    LD HL, RAM_P_HAND
    XOR A
    LD (G_WIN_IS_TS), A
    LD A, (G_P_RIICHI)
    LD (G_WIN_IS_RC), A
    CALL EVAL_HAND_14_WIN
    OR A
    JR Z, .no_p_ron
    LD A, 2
    LD (G_STATE), A
    LD A, 4
    CALL PLAY_SFX
    CALL MJ_RENDER_FULL
    RET
.no_p_ron:
    LD A, $FF
    LD (RAM_P_HAND + 13), A
    CALL PLAYER_START_TURN
    RET

MJ_ST_RON_PROMPT:
    LD A, (V_KEY_WIN)
    LD B, A
    LD A, (V_OLD_WIN)
    LD C, A
    LD A, B
    LD (V_OLD_WIN), A
    OR A
    JR Z, .rp_pass
    LD A, C
    OR A
    JR NZ, .rp_pass
    LD A, 2
    LD (G_SHOW_RES), A
    CALL FINISH_PLAYER_WIN
    RET
.rp_pass:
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
    LD A, $FF
    LD (RAM_P_HAND + 13), A
    CALL PLAYER_START_TURN
    RET

FINISH_PLAYER_WIN:
    LD A, 3
    LD (G_STATE), A
    CALL CALC_WIN_POINTS
    LD HL, (G_WIN_PTS_L)
    LD DE, (G_P_PTS_L)
    ADD HL, DE
    LD A, (G_POT_K)
    CALL ADD_A_X10_TO_HL
    LD (G_P_PTS_L), HL
    LD HL, (G_C_PTS_L)
    LD DE, (G_WIN_PTS_L)
    OR A
    SBC HL, DE
    LD (G_C_PTS_L), HL
    XOR A
    LD (G_POT_K), A
    LD A, 4
    CALL PLAY_SFX
    CALL MJ_RENDER_FULL
    RET

FINISH_CPU_WIN:
    LD A, 3
    LD (G_STATE), A
    CALL CALC_WIN_POINTS
    LD HL, (G_WIN_PTS_L)
    LD DE, (G_C_PTS_L)
    ADD HL, DE
    LD A, (G_POT_K)
    CALL ADD_A_X10_TO_HL
    LD (G_C_PTS_L), HL
    LD HL, (G_P_PTS_L)
    LD DE, (G_WIN_PTS_L)
    OR A
    SBC HL, DE
    LD (G_P_PTS_L), HL
    XOR A
    LD (G_POT_K), A
    LD A, 2
    CALL PLAY_SFX
    CALL MJ_RENDER_FULL
    RET

ADD_A_X10_TO_HL:
    OR A
    RET Z
    LD B, A
    LD DE, 10
.axl:
    ADD HL, DE
    DJNZ .axl
    RET

HAN_PTS_TBL:
    DW 10, 20, 39, 77, 80, 120, 120, 160, 160, 160, 240, 240, 320

CALC_WIN_POINTS:
    LD A, (G_WIN_HAN)
    OR A
    JR NZ, .cwp1
    LD A, 1
.cwp1:
    CP 14
    JR C, .cwp2
    LD A, 13
.cwp2:
    DEC A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, HAN_PTS_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD (G_WIN_PTS_L), DE
    RET

; ============================================================================
; EXACT 14-TILE WIN CHECKER & YAKU EVALUATOR
; ============================================================================
EVAL_HAND_14_WIN:
    CALL BUILD_HIST_14
    CALL CHECK_HIST_WIN_RAW
    OR A
    RET Z

    XOR A
    LD (G_YAKU_BITS), A
    LD (G_WIN_HAN), A
    LD (G_IS_CHIN), A
    LD (G_DORA_CNT), A

    LD A, (G_WIN_IS_RC)
    OR A
    JR Z, .yk_ts
    LD HL, G_YAKU_BITS
    SET 0, (HL)
    LD HL, G_WIN_HAN
    INC (HL)
.yk_ts:
    LD A, (G_WIN_IS_TS)
    OR A
    JR Z, .yk_chi
    LD HL, G_YAKU_BITS
    SET 1, (HL)
    LD HL, G_WIN_HAN
    INC (HL)
.yk_chi:
    LD A, (M_WIN_KIND)
    CP 2
    JR NZ, .yk_std
    LD HL, G_YAKU_BITS
    SET 5, (HL)
    LD A, (G_WIN_HAN)
    ADD A, 2
    LD (G_WIN_HAN), A
    JR .yk_tan

.yk_std:
    LD A, (M_TRI_CNT)
    CP 4
    JR NZ, .yk_pin
    LD HL, G_YAKU_BITS
    SET 6, (HL)
    LD A, (G_WIN_HAN)
    ADD A, 2
    LD (G_WIN_HAN), A
    JR .yk_yak

.yk_pin:
    LD A, (M_SEQ_CNT)
    CP 4
    JR NZ, .yk_yak
    LD A, (M_PAIR_T)
    CP 27
    JR Z, .yk_yak
    CP 31
    JR NC, .yk_yak
    LD HL, G_YAKU_BITS
    SET 3, (HL)
    LD HL, G_WIN_HAN
    INC (HL)

.yk_yak:
    LD B, 0
    LD A, (RAM_HIST + 27)
    CP 3
    JR C, .yy1
    INC B
.yy1:
    LD A, (RAM_HIST + 31)
    CP 3
    JR C, .yy2
    INC B
.yy2:
    LD A, (RAM_HIST + 32)
    CP 3
    JR C, .yy3
    INC B
.yy3:
    LD A, (RAM_HIST + 33)
    CP 3
    JR C, .yy4
    INC B
.yy4:
    LD A, B
    OR A
    JR Z, .yk_tan
    LD HL, G_YAKU_BITS
    SET 4, (HL)
    LD A, (G_WIN_HAN)
    ADD A, B
    LD (G_WIN_HAN), A

.yk_tan:
    LD A, (RAM_HIST + 0)
    LD HL, RAM_HIST + 8
    OR (HL)
    LD HL, RAM_HIST + 9
    OR (HL)
    LD HL, RAM_HIST + 17
    OR (HL)
    LD HL, RAM_HIST + 18
    OR (HL)
    LD HL, RAM_HIST + 26
    OR (HL)
    OR A
    JR NZ, .yk_fl
    LD HL, RAM_HIST + 27
    LD B, 7
.yt_h:
    OR (HL)
    INC HL
    DJNZ .yt_h
    OR A
    JR NZ, .yk_fl
    LD HL, G_YAKU_BITS
    SET 2, (HL)
    LD HL, G_WIN_HAN
    INC (HL)

.yk_fl:
    LD C, 0
    LD HL, RAM_HIST
    LD B, 9
    XOR A
.f0: OR (HL)
    INC HL
    DJNZ .f0
    OR A
    JR Z, .f1s
    SET 0, C
.f1s:
    LD B, 9
    XOR A
.f1: OR (HL)
    INC HL
    DJNZ .f1
    OR A
    JR Z, .f2s
    SET 1, C
.f2s:
    LD B, 9
    XOR A
.f2: OR (HL)
    INC HL
    DJNZ .f2
    OR A
    JR Z, .f3s
    SET 2, C
.f3s:
    LD B, 7
    XOR A
.f3: OR (HL)
    INC HL
    DJNZ .f3
    OR A
    JR Z, .fchk
    SET 3, C
.fchk:
    LD A, C
    AND 7
    CP 1
    JR Z, .one_s
    CP 2
    JR Z, .one_s
    CP 4
    JR NZ, .yk_done
.one_s:
    LD HL, G_YAKU_BITS
    SET 7, (HL)
    BIT 3, C
    JR NZ, .is_hon
    LD A, 1
    LD (G_IS_CHIN), A
    LD A, (G_WIN_HAN)
    ADD A, 6
    LD (G_WIN_HAN), A
    JR .yk_done
.is_hon:
    LD A, (G_WIN_HAN)
    ADD A, 3
    LD (G_WIN_HAN), A

.yk_done:
    LD A, (G_WIN_HAN)
    OR A
    RET Z
    LD A, (G_DORA_TILE)
    LD E, A
    LD D, 0
    LD HL, RAM_HIST
    ADD HL, DE
    LD A, (HL)
    LD (G_DORA_CNT), A
    LD HL, G_WIN_HAN
    ADD A, (HL)
    LD (HL), A
    LD A, 1
    RET

BUILD_HIST_14:
    PUSH HL
    LD HL, RAM_HIST
    LD DE, RAM_HIST + 1
    LD BC, 33
    LD (HL), 0
    LDIR
    POP HL
    LD B, 14
.bh_l:
    LD A, (HL)
    INC HL
    CP 34
    JR NC, .bh_n
    PUSH HL
    LD E, A
    LD D, 0
    LD HL, RAM_HIST
    ADD HL, DE
    INC (HL)
    POP HL
.bh_n:
    DJNZ .bh_l
    RET

CHECK_HIST_WIN_RAW:
    XOR A
    LD (M_WIN_KIND), A
    LD HL, RAM_HIST
    LD B, 34
    LD C, 0
.ch_l:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .ch_n
    CP 2
    JR NZ, .try_std
    INC C
.ch_n:
    DJNZ .ch_l
    LD A, C
    CP 7
    JR NZ, .try_std
    LD A, 2
    LD (M_WIN_KIND), A
    LD A, 1
    RET

.try_std:
    LD C, 0
.ts_p:
    LD E, C
    LD D, 0
    LD HL, RAM_HIST
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR C, .ts_np
    PUSH BC
    LD HL, RAM_HIST
    LD DE, RAM_WORK
    LD BC, 34
    LDIR
    POP BC
    LD E, C
    LD D, 0
    LD HL, RAM_WORK
    ADD HL, DE
    LD A, (HL)
    SUB 2
    LD (HL), A
    LD A, C
    LD (M_PAIR_T), A
    PUSH BC
    CALL CAN_MELD_12_WORK
    POP BC
    OR A
    JR Z, .ts_np
    LD A, 1
    LD (M_WIN_KIND), A
    RET
.ts_np:
    INC C
    LD A, C
    CP 34
    JR C, .ts_p
    XOR A
    RET

CAN_MELD_12_WORK:
    XOR A
    LD (M_TRI_CNT), A
    LD (M_SEQ_CNT), A
    LD HL, RAM_WORK
    CALL CHECK_SUIT_9
    OR A
    RET Z
    LD HL, RAM_WORK + 9
    CALL CHECK_SUIT_9
    OR A
    RET Z
    LD HL, RAM_WORK + 18
    CALL CHECK_SUIT_9
    OR A
    RET Z
    LD HL, RAM_WORK + 27
    LD B, 7
.ch_h:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .ch_hn
    CP 3
    JR NZ, .cm_no
    LD A, (M_TRI_CNT)
    INC A
    LD (M_TRI_CNT), A
.ch_hn:
    DJNZ .ch_h
    LD A, 1
    RET
.cm_no:
    XOR A
    RET

CHECK_SUIT_9:
    LD B, 0
.cs_l:
    LD A, (HL)
    OR A
    JR Z, .cs_n
    CP 3
    JR C, .cs_seq
    SUB 3
    LD (HL), A
    LD A, (M_TRI_CNT)
    INC A
    LD (M_TRI_CNT), A
    JR .cs_l
.cs_seq:
    LD C, A
    LD A, B
    CP 7
    JR NC, .cs_fail
    LD (HL), 0
    INC HL
    LD A, (HL)
    SUB C
    JR C, .cs_fail
    LD (HL), A
    INC HL
    LD A, (HL)
    SUB C
    JR C, .cs_fail
    LD (HL), A
    DEC HL
    DEC HL
    LD A, (M_SEQ_CNT)
    ADD A, C
    LD (M_SEQ_CNT), A
.cs_n:
    INC HL
    INC B
    LD A, B
    CP 9
    JR C, .cs_l
    LD A, 1
    RET
.cs_fail:
    XOR A
    RET

SCAN_PLAYER_WAITS_13:
    LD A, (RAM_P_HAND + 13)
    PUSH AF
    LD C, 0
    LD B, 0
.sw_l:
    LD A, B
    LD (RAM_P_HAND + 13), A
    PUSH BC
    LD HL, RAM_P_HAND
    CALL BUILD_HIST_14
    CALL CHECK_HIST_WIN_RAW
    POP BC
    OR A
    JR Z, .sw_n
    INC C
.sw_n:
    INC B
    LD A, B
    CP 34
    JR C, .sw_l
    POP AF
    LD (RAM_P_HAND + 13), A
    LD A, C
    RET

CHECK_PLAYER_TENPAI_WITHOUT_A:
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD B, (HL)
    LD A, (RAM_P_HAND + 13)
    LD (HL), A
    PUSH HL
    PUSH BC
    CALL SCAN_PLAYER_WAITS_13
    POP BC
    POP HL
    LD (HL), B
    OR A
    RET Z
    LD A, 1
    RET

CHECK_PLAYER_TENPAI_ANY:
    LD B, 0
.pa_l:
    PUSH BC
    LD A, B
    CALL CHECK_PLAYER_TENPAI_WITHOUT_A
    POP BC
    OR A
    RET NZ
    INC B
    LD A, B
    CP 14
    JR C, .pa_l
    XOR A
    RET

CHECK_CPU_TENPAI_13:
    LD B, 0
.ct_l:
    LD A, B
    LD (RAM_C_HAND + 13), A
    PUSH BC
    LD HL, RAM_C_HAND
    CALL BUILD_HIST_14
    CALL CHECK_HIST_WIN_RAW
    POP BC
    OR A
    JR NZ, .ct_y
    INC B
    LD A, B
    CP 34
    JR C, .ct_l
    LD A, $FF
    LD (RAM_C_HAND + 13), A
    XOR A
    RET
.ct_y:
    LD A, $FF
    LD (RAM_C_HAND + 13), A
    LD A, 1
    RET

CPU_CHOOSE_DISCARD:
    XOR A
    LD (AI_BEST_I), A
    LD (AI_BEST_SC), A
    LD (AI_TRY_I), A
.ai_lp:
    LD HL, RAM_HIST
    LD DE, RAM_HIST + 1
    LD BC, 33
    LD (HL), 0
    LDIR
    LD HL, RAM_C_HAND
    LD B, 0
.ai_h:
    LD A, (AI_TRY_I)
    CP B
    JR Z, .ai_hn
    LD A, (HL)
    CP 34
    JR NC, .ai_hn
    PUSH HL
    LD E, A
    LD D, 0
    LD HL, RAM_HIST
    ADD HL, DE
    INC (HL)
    POP HL
.ai_hn:
    INC HL
    INC B
    LD A, B
    CP 14
    JR C, .ai_h

    LD C, 0
    LD B, 0
.ai_sc:
    LD E, B
    LD D, 0
    LD HL, RAM_HIST
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .ai_sn
    CP 3
    JR C, .as_p2
    LD A, C
    ADD A, 12
    LD C, A
    JR .as_dora
.as_p2:
    CP 2
    JR NZ, .as_dora
    LD A, C
    ADD A, 6
    LD C, A
.as_dora:
    LD A, (G_DORA_TILE)
    CP B
    JR NZ, .as_con
    LD A, C
    ADD A, 4
    LD C, A
.as_con:
    LD A, B
    CP 27
    JR NC, .ai_sn
.as_m:
    CP 9
    JR C, .as_p
    SUB 9
    JR .as_m
.as_p:
    OR A
    JR Z, .as_adj
    CP 8
    JR Z, .as_adj
    INC C
.as_adj:
    CP 8
    JR NC, .ai_sn
    INC HL
    LD D, (HL)
    LD A, D
    OR A
    JR Z, .as_g2
    LD A, C
    ADD A, 5
    LD C, A
.as_g2:
    LD A, B
.as_m2:
    CP 9
    JR C, .as_p2c
    SUB 9
    JR .as_m2
.as_p2c:
    CP 7
    JR NC, .ai_sn
    INC HL
    LD A, (HL)
    OR A
    JR Z, .ai_sn
    LD A, C
    ADD A, 2
    LD C, A
    LD A, D
    OR A
    JR Z, .ai_sn
    LD A, C
    ADD A, 6
    LD C, A
.ai_sn:
    INC B
    LD A, B
    CP 34
    JR C, .ai_sc
    LD A, (AI_BEST_SC)
    CP C
    JR NC, .ai_nx
    LD A, C
    LD (AI_BEST_SC), A
    LD A, (AI_TRY_I)
    LD (AI_BEST_I), A
.ai_nx:
    LD A, (AI_TRY_I)
    INC A
    LD (AI_TRY_I), A
    CP 14
    JP C, .ai_lp
    LD A, (AI_BEST_I)
    RET

; ============================================================================
; Full-Screen 32x24 Mahjong Renderer with 60-Col Proportional Slim Font!
; ============================================================================
MJ_RENDER_FULL:
    ; 1) Clear PNT to Dark-Green Mahjong felt (tile 140)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 140
    LDIR

    ; 2) Gold rails (Row 1, Row 19 divider, Row 22)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 142
    LDIR
    LD HL, RAM_PNT + 19*32
    LD DE, RAM_PNT + 19*32 + 1
    LD BC, 31
    LD (HL), 155
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 143
    LDIR

    ; 3) Assign Slim-Font Dynamic Tile Strips in RAM_PNT:
    ;    Row 0  -> Bank 0 tiles 224..255
    ;    Row 9  -> Bank 1 tiles 160..191 (overwritten at cols 5..6 by 16x16 Dora tile!)
    ;    Row 10 -> Bank 1 tiles 192..223 (overwritten at cols 5..6 by 16x16 Dora tile!)
    ;    Row 20 -> Bank 2 tiles 160..191
    ;    Row 21 -> Bank 2 tiles 192..223
    ;    Row 23 -> Bank 2 tiles 224..255 (static control guide!)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 9*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 10*32
    LD A, 192
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 20*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 21*32
    LD A, 192
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 23*32
    LD A, 224
    CALL FILL_SEQ_32

    ; 4) Render Row 0 Top Slim HUD (60-col high-density!)
    ;    "2P RIICHI MAHJONG  RND:E1  WALL:48  YOU:25000  CPU:25000"
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TOP_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, RAM_STR_BUF
    LD HL, STR_TOP_RND
    CALL APP_STR_DE
    LD A, (G_ROUND)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_TOP_WALL
    CALL APP_STR_DE
    LD A, (G_WALL_REM)
    CALL APP_DEC2_DE
    LD HL, STR_TOP_YOU
    CALL APP_STR_DE
    LD HL, (G_P_PTS_L)
    CALL APP_PTS5_DE
    LD HL, STR_TOP_CPU
    CALL APP_STR_DE
    LD HL, (G_C_PTS_L)
    CALL APP_PTS5_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 84
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 224*8
    LD A, $F1               ; White base
    CALL SLIM_UPLOAD_ROW
    ; Color accents on Row 0: cols 10..31 -> Bright Yellow/Cyan highlights!
    DI
    LD HL, VRAM_PCT0 + (224 + 10)*8
    LD BC, 9*8
    LD A, $71               ; Cyan RND/WALL
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 19)*8
    LD BC, 13*8
    LD A, $B1               ; Bright Yellow YOU/CPU scores!
    CALL VDP_FILLVM
    EI

    ; 5) CPU Hand (Rows 2..3, cols 2..27)
    LD B, 0
.rc_h:
    LD E, B
    LD D, 0
    LD HL, RAM_C_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .rc_hn
    LD C, A
    LD A, (G_STATE)
    CP 3
    JR Z, .rc_sh
    LD C, 34
.rc_sh:
    LD A, B
    ADD A, A
    ADD A, 2
    LD D, 2
    LD E, A
    LD A, C
    PUSH BC
    CALL STAMP_MJ_TILE
    POP BC
.rc_hn:
    INC B
    LD A, B
    CP 14
    JR C, .rc_h

    ; 6) CPU Riichi Stick (Row 4, cols 14..16)
    LD A, (G_C_RIICHI)
    OR A
    JR Z, .no_cr_st
    LD A, 152
    LD (RAM_PNT + 4*32 + 14), A
    LD A, 153
    LD (RAM_PNT + 4*32 + 15), A
    LD A, 154
    LD (RAM_PNT + 4*32 + 16), A
.no_cr_st:

    ; 7) CPU River (Rows 5..8, 2x12)
    LD A, (G_C_RIV_CNT)
    OR A
    JR Z, .done_criv
    LD B, 0
.rcr_l:
    LD A, (G_C_RIV_CNT)
    CP B
    JR Z, .done_criv
    JR C, .done_criv
    LD E, B
    LD D, 0
    LD HL, RAM_C_RIV
    ADD HL, DE
    LD C, (HL)
    LD A, B
    CP 12
    JR C, .rcr_r0
    SUB 12
    ADD A, A
    ADD A, 4
    LD E, A
    LD D, 7
    JR .rcr_st
.rcr_r0:
    ADD A, A
    ADD A, 4
    LD E, A
    LD D, 5
.rcr_st:
    LD A, C
    PUSH BC
    CALL STAMP_MJ_TILE
    POP BC
    INC B
    JR .rcr_l
.done_criv:

    ; 8) Center Lacquer Bar (Rows 9..10): 16x16 DORA Tile at cols 5..6 + Slim Font Info!
    LD A, (G_DORA_IND)
    LD D, 9
    LD E, 5
    CALL STAMP_MJ_TILE
    CALL RENDER_CENTER_SLIM_BAR

    ; 9) Player River (Rows 11..14, 2x12)
    LD A, (G_P_RIV_CNT)
    OR A
    JR Z, .done_priv
    LD B, 0
.rpr_l:
    LD A, (G_P_RIV_CNT)
    CP B
    JR Z, .done_priv
    JR C, .done_priv
    LD E, B
    LD D, 0
    LD HL, RAM_P_RIV
    ADD HL, DE
    LD C, (HL)
    LD A, B
    CP 12
    JR C, .rpr_r0
    SUB 12
    ADD A, A
    ADD A, 4
    LD E, A
    LD D, 13
    JR .rpr_st
.rpr_r0:
    ADD A, A
    ADD A, 4
    LD E, A
    LD D, 11
.rpr_st:
    LD A, C
    PUSH BC
    CALL STAMP_MJ_TILE
    POP BC
    INC B
    JR .rpr_l
.done_priv:

    ; 10) Player Riichi Stick (Row 15, cols 14..16)
    LD A, (G_P_RIICHI)
    OR A
    JR Z, .no_pr_st
    LD A, 152
    LD (RAM_PNT + 15*32 + 14), A
    LD A, 153
    LD (RAM_PNT + 15*32 + 15), A
    LD A, 154
    LD (RAM_PNT + 15*32 + 16), A
.no_pr_st:

    ; 11) Player Hand (Rows 16..17)
    LD B, 0
.rp_h:
    LD E, B
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .rp_hn
    LD C, A
    LD A, B
    CP 13
    JR Z, .rp_14
    ADD A, A
    INC A
    JR .rp_st
.rp_14:
    LD A, 28
.rp_st:
    LD E, A
    LD D, 16
    LD A, C
    PUSH BC
    CALL STAMP_MJ_TILE
    POP BC
.rp_hn:
    INC B
    LD A, B
    CP 14
    JR C, .rp_h

    ; 12) Bottom 2-Line Slim Yaku / Status Panel (Rows 20..21)
    CALL RENDER_BOTTOM_SLIM_PANEL

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

RENDER_CENTER_SLIM_BAR:
    ; --- Row 9 (Bank 1 tiles 160..191) ---
    CALL SLIM_CLEAR_ROW
    LD HL, STR_DORA_IND
    LD B, 4
    CALL SLIM_DRAW_STR

    LD A, (G_STATE)
    OR A
    JR NZ, .c9_n0
    LD A, (G_P_CAN_WIN)
    OR A
    LD HL, STR_TSUMO_RDY
    JR NZ, .c9_dr
    LD A, (G_P_RIICHI)
    OR A
    LD HL, STR_IN_RIICHI
    JR NZ, .c9_dr
    LD A, (G_P_CAN_RCH)
    OR A
    LD HL, STR_TENPAI_RCH
    JR NZ, .c9_dr
    LD HL, STR_YOUR_TURN
    JR .c9_dr
.c9_n0:
    CP 1
    LD HL, STR_CPU_TURN
    JR Z, .c9_dr
    CP 2
    LD HL, STR_RON_RDY
    JR Z, .c9_dr
    LD A, (G_SHOW_RES)
    OR A
    LD HL, STR_RES_DRAW
    JR Z, .c9_dr
    CP 1
    LD HL, STR_RES_PTSM
    JR Z, .c9_dr
    CP 2
    LD HL, STR_RES_PRON
    JR Z, .c9_dr
    CP 3
    LD HL, STR_RES_CTSM
    JR Z, .c9_dr
    LD HL, STR_RES_CRON
.c9_dr:
    LD B, 64                ; col 8 (right of 16x16 Dora tile!)
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 160*8
    LD A, $B1               ; Bright Yellow primary alert
    CALL SLIM_UPLOAD_ROW
    DI
    LD HL, VRAM_PCT1 + 160*8
    LD BC, 5*8
    LD A, $71               ; Cyan "DORA:" label
    CALL VDP_FILLVM
    EI

    ; --- Row 10 (Bank 1 tiles 192..223) ---
    CALL SLIM_CLEAR_ROW
    LD HL, STR_IND_SUB
    LD B, 4
    CALL SLIM_DRAW_STR

    LD A, (G_STATE)
    CP 3
    JR NZ, .c10_play
    LD A, (G_SHOW_RES)
    OR A
    JR Z, .c10_drw
    ; Showdown Score Line: "TOTAL: 03 HAN   +03900 PTS   (DORA +0)"
    LD DE, RAM_STR_BUF
    LD HL, STR_TOT_LBL
    CALL APP_STR_DE
    LD A, (G_WIN_HAN)
    CALL APP_DEC2_DE
    LD HL, STR_HAN_LBL
    CALL APP_STR_DE
    LD HL, (G_WIN_PTS_L)
    CALL APP_PTS5_DE
    LD HL, STR_PTS_LBL
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    JR .c10_out
.c10_drw:
    LD HL, STR_DRAW_SUB
    JR .c10_out
.c10_play:
    ; Play info line: "RIICHI POT: 00000  |  DORA BONUS: +1 HAN EACH"
    LD DE, RAM_STR_BUF
    LD HL, STR_POT_PFX
    CALL APP_STR_DE
    LD A, (G_POT_K)
    CALL APP_DEC2_DE
    LD HL, STR_POT_SFX
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
.c10_out:
    LD B, 64
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 192*8
    LD A, $F1               ; Crisp White secondary info
    CALL SLIM_UPLOAD_ROW
    DI
    LD HL, VRAM_PCT1 + 192*8
    LD BC, 5*8
    LD A, $E1               ; Subtle Gray "IND" sub-label
    CALL VDP_FILLVM
    EI
    RET

RENDER_BOTTOM_SLIM_PANEL:
    ; --- Row 20 (Bank 2 tiles 160..191) ---
    CALL SLIM_CLEAR_ROW
    LD A, (G_STATE)
    CP 3
    JR Z, .b20_show
    ; Play mode: show live Tenpai Wait status OR goal summary
    LD A, (G_WAIT_CNT)
    OR A
    JR Z, .b20_nt
    LD DE, RAM_STR_BUF
    LD HL, STR_TENP_PFX
    CALL APP_STR_DE
    LD A, (G_WAIT_CNT)
    CALL APP_DEC2_DE
    LD HL, STR_TENP_SFX
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 160*8
    LD A, $31               ; Light Green Tenpai highlight!
    CALL SLIM_UPLOAD_ROW
    JR .b21_play
.b20_nt:
    LD HL, STR_GOAL_FULL
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 160*8
    LD A, $71               ; Cyan informative line
    CALL SLIM_UPLOAD_ROW
.b21_play:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_YAKU_FULL
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD A, $E1               ; Soft Silver
    CALL SLIM_UPLOAD_ROW
    RET

.b20_show:
    LD A, (G_SHOW_RES)
    OR A
    JR NZ, .b20_yk
    LD HL, STR_DRAW_FULL
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 160*8
    LD A, $E1
    CALL SLIM_UPLOAD_ROW
    JP .b21_next
.b20_yk:
    LD DE, RAM_STR_BUF
    LD HL, STR_YK_HDR
    CALL APP_STR_DE
    LD A, (G_YAKU_BITS)
    LD B, A
    BIT 0, B
    JR Z, .y1
    LD HL, STR_YF_RCH
    CALL APP_STR_DE
.y1: BIT 1, B
    JR Z, .y2
    LD HL, STR_YF_TSM
    CALL APP_STR_DE
.y2: BIT 2, B
    JR Z, .y3
    LD HL, STR_YF_TAN
    CALL APP_STR_DE
.y3: BIT 3, B
    JR Z, .y4
    LD HL, STR_YF_PIN
    CALL APP_STR_DE
.y4: BIT 4, B
    JR Z, .y5
    LD HL, STR_YF_YAK
    CALL APP_STR_DE
.y5: BIT 5, B
    JR Z, .y6
    LD HL, STR_YF_CHI
    CALL APP_STR_DE
.y6: BIT 6, B
    JR Z, .y7
    LD HL, STR_YF_TOI
    CALL APP_STR_DE
.y7: BIT 7, B
    JR Z, .y8
    LD A, (G_IS_CHIN)
    OR A
    LD HL, STR_YF_HON
    JR Z, .y7s
    LD HL, STR_YF_CHN
.y7s:
    CALL APP_STR_DE
.y8:
    LD A, (G_DORA_CNT)
    OR A
    JR Z, .y_trim
    LD HL, STR_YF_DOR
    CALL APP_STR_DE
    LD A, (G_DORA_CNT)
    ADD A, '0'
    LD (DE), A
    INC DE
    JR .ydn
.y_trim:
    DEC DE
    DEC DE
.ydn:
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 160*8
    LD A, $31               ; Bright Green Yaku breakdown!
    CALL SLIM_UPLOAD_ROW
.b21_next:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_NEXT_FULL
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD A, $B1               ; Yellow prompt
    CALL SLIM_UPLOAD_ROW
    RET

FILL_SEQ_32:
    LD B, 32
.fs32:
    LD (HL), A
    INC HL
    INC A
    DJNZ .fs32
    RET

STAMP_MJ_TILE:
    ADD A, A
    ADD A, A
    LD C, A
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
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    LD DE, 31
    ADD HL, DE
    INC C
    LD (HL), C
    INC HL
    INC C
    LD (HL), C
    RET

; ============================================================================
; 60-Column Proportional Slim Font Strip Engine (DATA_FONT_SLIM -> RAM_SLIM -> VRAM!)
; ============================================================================
SLIM_CLEAR_ROW:
    LD HL, RAM_SLIM
    LD DE, RAM_SLIM + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    RET

; Upload 256B RAM_SLIM -> VRAM PGT at DE, and fill 256B PCT at DE+$2000 with color A!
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

; Render ASCII string (HL) into RAM_SLIM starting at pixel X = B (0..248), vertical offset y=1..6!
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
    LD A, (HL)              ; char pixel width (3..5)
    LD (TMP_2), A
    INC HL                  ; HL -> 6 bitmap rows
    LD A, B
    CP 248
    JR NC, .spd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A           ; bit shift 0..7
    LD C, 1                 ; start scanline y = 1..6 inside 8px row!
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
    ; Write H into RAM_SLIM[(B & $F8) + C] and L into RAM_SLIM[(B & $F8) + 8 + C]!
    LD A, B
    AND $F8
    ADD A, C
    LD E, A                 ; low byte in page $CE00!
    LD A, H
    LD H, RAM_SLIM / 256
    LD D, L                 ; save right spillover in D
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
    INC A                   ; +1px crisp kerning!
    ADD A, B
    JR NC, .sp_ok
    LD A, 250               ; clamp at right edge, never wrap 8-bit!
.sp_ok:
    LD B, A
    RET

; Dynamic ASCII string helpers (append to DE)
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

APP_PTS5_DE:
    BIT 7, H
    JR Z, .ap5p
    LD HL, 0
.ap5p:
    LD BC, 100
    CALL .ap5d
    LD BC, 10
    CALL .ap5d
    LD A, L
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, '0'
    LD (DE), A
    INC DE
    LD (DE), A
    INC DE
    RET
.ap5d:
    LD A, '0'
.ap5l:
    OR A
    SBC HL, BC
    JR C, .ap5r
    INC A
    JR .ap5l
.ap5r:
    ADD HL, BC
    LD (DE), A
    INC DE
    RET

; ============================================================================
; Sprites: 16x16 Hand Selection Box + Up-Arrow ▲ Pointer!
; ============================================================================
MJ_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    OR A
    JR NZ, .sat_end
    LD A, (G_CUR_IDX)
    CP 13
    JR Z, .sx14
    ADD A, A
    INC A
    JR .sx_ok
.sx14:
    LD A, 28
.sx_ok:
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    LD E, 16*8
    LD A, (V_FRAME)
    AND 16
    LD C, $07
    JR Z, .sc1
    LD C, $0D
.sc1:
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 7
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 7
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL
    LD A, 145
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 4
    LD (HL), A
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), $0B
    INC HL
.sat_end:
    LD (HL), $D0
    RET

MJ_BLIT_SAT:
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
    LD (V_KEY_ACT), A
    LD (V_KEY_RCH), A
    LD (V_KEY_WIN), A
    LD (V_KEY_RST), A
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
    BIT 4, B
    JR NZ, .nw
    LD A, 1
    LD (V_KEY_WIN), A
.nw:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    LD A, 3
    CALL SNSMAT
    LD B, A
    BIT 6, B
    JR NZ, .ni
    LD A, 1
    LD (V_KEY_RCH), A
.ni:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_ACT), A
    RET

MJ_PSG_UPDATE:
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
    LD E, $38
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
    LD E, $20
    JR NC, .s4o
    LD E, $16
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
    LD E, $24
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
STR_TOP_TITLE: DB "RIICHI MAHJONG", 0
STR_TOP_RND:   DB "EAST ", 0
STR_TOP_WALL:  DB "  WALL:", 0
STR_TOP_YOU:   DB "  YOU:", 0
STR_TOP_CPU:   DB "  CPU:", 0

STR_DORA_IND:  DB "DORA:", 0
STR_IND_SUB:   DB "(IND)", 0
STR_YOUR_TURN: DB "YOUR TURN -- SELECT TILE TO DISCARD", 0
STR_TSUMO_RDY: DB "TSUMO WIN READY!!  PRESS [W] TO CLAIM WIN!", 0
STR_IN_RIICHI: DB "RIICHI ACTIVE -- AUTO WAIT (PRESS [SPACE])", 0
STR_TENPAI_RCH:DB "TENPAI READY!!  PRESS [I] TO DECLARE RIICHI!", 0
STR_CPU_TURN:  DB "CPU IS THINKING & CHOOSING DISCARD...", 0
STR_RON_RDY:   DB "RON OPPORTUNITY!!  [W] CLAIM RON  /  [SP] PASS", 0
STR_RES_DRAW:  DB "EXHAUSTIVE DRAW -- WALL DEPLETED (NO WINNER)", 0
STR_RES_PTSM:  DB "PLAYER WINS BY MENZEN TSUMO!!", 0
STR_RES_PRON:  DB "PLAYER WINS BY RON!!", 0
STR_RES_CTSM:  DB "CPU WINS BY MENZEN TSUMO!", 0
STR_RES_CRON:  DB "CPU WINS BY RON!", 0

STR_POT_PFX:   DB "RIICHI POT: ", 0
STR_POT_SFX:   DB "000 PTS  /  DORA +1 HAN EACH", 0
STR_TOT_LBL:   DB "SCORE: ", 0
STR_HAN_LBL:   DB " HAN   +", 0
STR_PTS_LBL:   DB " PTS TRANSFERRED", 0
STR_DRAW_SUB:  DB "BOTH HANDS REVEALED -- SCORE UNCHANGED", 0

STR_TENP_PFX:  DB "TENPAI!!  ", 0
STR_TENP_SFX:  DB " WINNING WAIT TYPE(S) -- READY FOR RON/TSUMO!", 0
STR_GOAL_FULL: DB "GOAL: 4 MELDS (SEQ/TRI) + 1 PAIR  OR  7 PAIRS (CHIITOITSU)", 0
STR_YAKU_FULL: DB "YAKU: RIICHI/TSUMO/TANYAO/PINFU/YAKUHAI/TOITOI/FLUSH", 0
STR_DRAW_FULL: DB "NO PLAYER COMPLETED A HAND BEFORE THE 48-DRAW WALL ENDED.", 0
STR_NEXT_FULL: DB "PRESS [SPACE] TO DEAL NEXT ROUND  /  [R] NEW MATCH", 0

STR_YK_HDR:    DB "YAKU: ", 0
STR_YF_RCH:    DB "RIICHI + ", 0
STR_YF_TSM:    DB "TSUMO + ", 0
STR_YF_TAN:    DB "TANYAO + ", 0
STR_YF_PIN:    DB "PINFU + ", 0
STR_YF_YAK:    DB "YAKUHAI + ", 0
STR_YF_CHI:    DB "CHIITOI + ", 0
STR_YF_TOI:    DB "TOITOI + ", 0
STR_YF_HON:    DB "HONITSU + ", 0
STR_YF_CHN:    DB "CHINITSU + ", 0
STR_YF_DOR:    DB "DORA ", 0

STR_GUIDE:     DB "[<][>] SELECT  [SP] DISCARD  [I] RIICHI  [W] WIN  [R] NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/mahjong_assets/mj_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/mahjong_assets/mj_pgt.bin"
    ORG $6C00
DATA_PCT:
    INCBIN "build/mahjong_assets/mj_pct.bin"
"""

def build_mahjong():
    src = make_mahjong_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_mahjong.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_mahjong.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_mahjong.rom (Rev 2 — 60-Col Slim Font!): {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_mahjong()
