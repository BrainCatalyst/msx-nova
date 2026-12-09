#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#19 Rev 2) — DOMINOES FULL-SIZE EDITION!
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, Locked 60fps, Zero TMS9918A Color Clash):
  - TRUE FULL-SIZE 32x16 px Tabletop Dominoes & 16x32 px Vertical Hand Dominoes (16x16 px per half —
    4x the pixel resolution of 8x8 tiles!) with giant bold 3x3/4x4 Ebony pips, rounded corners & center bar!
  - Adaptive Full-Size Serpentine Emerald Baize Tabletop:
      * 3 spacious rows of 7 (21 full-size 32x16 tiles) with Gold U-turn elbows & bold 16x8 [L]/[R] badges
      * Automatically compacts to 4 rows of 7 (ALL 28 full-size 32x16 tiles!) in marathon rounds!
  - Full-Size 16x32 Vertical Mahogany Hand Rack:
      * Playable tiles glow Bright Gold; unplayable stay Classic Ivory White
      * Spacious stride-3 layout (up to 10 tiles) -> auto-compacts to stride-2 (up to 14 tiles)
  - 60-Column Proportional Slim Font HUD (Rows 0, 1, 20, 21, 22, 23), Smart Tactical CPU AI,
    Highest-Double Opening, Both-End L/R Choice, Boneyard Drawing & Match-to-100!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_domino_z80():
    return """; PJ06 #9-19 Rev 2 DOMINOES FULL-SIZE — 32x16 Table & 16x32 Hand + 60-Col Slim Font (MSX1 SCREEN 2)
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

; Domino encoding: byte = (left_pip << 4) | right_pip (0..6 each; $00 is valid [0|0]!)
RAM_DECK    EQU $C000   ; 28B shuffled Double-Six deck / Boneyard
RAM_P_HAND  EQU $C020   ; 24B Player hand tiles
RAM_C_HAND  EQU $C040   ; 24B CPU hand tiles
RAM_CHAIN   EQU $C060   ; 32B Played chain on table (0=Left End .. len-1=Right End)

RAM_PNT     EQU $CA00   ; 768B Screen Name Table
RAM_SAT_BUF EQU $CD00   ; 128B Sprite Attribute Table buffer
RAM_SLIM    EQU $CE00   ; 256B Proportional Slim Font Row Buffer
RAM_STR_BUF EQU $CF00   ; 80B Dynamic ASCII string formatter

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_RNG2      EQU $D002
V_KEY_L     EQU $D003
V_KEY_R     EQU $D004
V_KEY_ACT   EQU $D005   ; SPACE / Z / Trig
V_KEY_DRAW  EQU $D006   ; D key (Draw / Pass)
V_KEY_NEW   EQU $D007   ; N key (New Match)
V_OLD_L     EQU $D008
V_OLD_R     EQU $D009
V_OLD_ACT   EQU $D00A
V_OLD_DRAW  EQU $D00B
V_OLD_NEW   EQU $D00C
V_REP_TMR   EQU $D00D

; Game State: 0=PLAYER_TURN, 1=CHOOSE_END (L/R), 2=CPU_THINK, 3=ROUND_OVER
G_STATE     EQU $D010
G_P_CNT     EQU $D011   ; Player hand tile count (0..20)
G_C_CNT     EQU $D012   ; CPU hand tile count (0..20)
G_YARD_CNT  EQU $D013   ; Remaining Boneyard tiles (0..14)
G_YARD_POS  EQU $D014   ; Next draw index in RAM_DECK (14..28)
G_CHAIN_LEN EQU $D015   ; Tiles on table (0..28)
G_LEFT_END  EQU $D016   ; Open left pip value (0..6, $FF if empty)
G_RIGHT_END EQU $D017   ; Open right pip value (0..6, $FF if empty)
G_CUR_IDX   EQU $D018   ; Selected index in Player hand (0..G_P_CNT-1)
G_PASS_CNT  EQU $D019   ; Consecutive passes (2 -> BLOCKED GAME!)
G_CPU_TMR   EQU $D01A   ; CPU beat timer
G_P_SC_LO   EQU $D01C   ; 16-bit Player Match Score
G_P_SC_HI   EQU $D01D
G_C_SC_LO   EQU $D01E   ; 16-bit CPU Match Score
G_C_SC_HI   EQU $D01F
G_RND_PTS   EQU $D020   ; Points won in last round
G_RND_WIN   EQU $D021   ; 1=Player Domino, 2=CPU Domino, 3=Player Blocked, 4=CPU Blocked, 5=Tie Blocked
G_MATCH_END EQU $D022   ; 0=round only, 1=Player won 100+, 2=CPU won 100+
G_BANNER    EQU $D023   ; 0=your_turn, 1=choose_end, 2=cpu_think, 3=you_drew, 4=cpu_drew, 5=you_pass, 6=cpu_pass, 7=round_over, 8=cant_play
G_LAST_SIDE EQU $D024   ; 0=none, 1=Player, 2=CPU
G_LAST_TILE EQU $D025   ; Last domino byte played
G_LAST_END  EQU $D026   ; 0=opening, 1=LEFT, 2=RIGHT

; AI & Scratch
AI_BEST_SC  EQU $D028
AI_BEST_IDX EQU $D029
AI_BEST_END EQU $D02A   ; 1=LEFT, 2=RIGHT
TMP_0       EQU $D02C
TMP_1       EQU $D02D
TMP_2       EQU $D02E
TMP_3       EQU $D02F
TMP_4       EQU $D030
TMP_5       EQU $D031
TMP_6       EQU $D032
TMP_7       EQU $D033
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

    ; Upload Full-Size Dominoes Bank-Specific Tile Sets!
    ; Bank 0 (tiles 0..71 = 576B): Chrome + Horizontal 32x16 Dominoes
    LD HL, DATA_B01_PGT
    LD DE, VRAM_PGT0
    LD BC, 576
    CALL VDP_LDIRVM
    LD HL, DATA_B01_PCT
    LD DE, VRAM_PCT0
    LD BC, 576
    CALL VDP_LDIRVM

    ; Bank 1 (tiles 0..71 = 576B + tiles 128..155 = 224B Row 15 Vertical Hand Top-Cap)
    LD HL, DATA_B01_PGT
    LD DE, VRAM_PGT1
    LD BC, 576
    CALL VDP_LDIRVM
    LD HL, DATA_B01_PCT
    LD DE, VRAM_PCT1
    LD BC, 576
    CALL VDP_LDIRVM
    LD HL, DATA_B1V_PGT
    LD DE, VRAM_PGT1 + 128*8
    LD BC, 224
    CALL VDP_LDIRVM
    LD HL, DATA_B1V_PCT
    LD DE, VRAM_PCT1 + 128*8
    LD BC, 224
    CALL VDP_LDIRVM

    ; Bank 2 (tiles 0..15 = 128B Chrome + tiles 16..99 = 672B Rows 16..18 Vertical Hand!)
    LD HL, DATA_B01_PGT
    LD DE, VRAM_PGT2
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_B01_PCT
    LD DE, VRAM_PCT2
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_B2V_PGT
    LD DE, VRAM_PGT2 + 16*8
    LD BC, 672
    CALL VDP_LDIRVM
    LD HL, DATA_B2V_PCT
    LD DE, VRAM_PCT2 + 16*8
    LD BC, 672
    CALL VDP_LDIRVM

    ; Sprites
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD A, $5B
    LD (V_RNG), A
    LD A, $E7
    LD (V_RNG2), A

    ; Pre-render Static Row 23 Control Guide (Bank 2 tiles 224..255)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N

    CALL DM_NEW_MATCH

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL DM_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL DM_CHECK_NEW
    CALL DM_TICK_STATE
    CALL DM_BUILD_SAT
    CALL DM_PSG_UPDATE
    JP MAIN_LOOP

; Complete 28 Unique Double-Six Dominoes ([0|0] .. [6|6])
DECK_28:
    DB $00, $01, $02, $03, $04, $05, $06
    DB $11, $12, $13, $14, $15, $16
    DB $22, $23, $24, $25, $26
    DB $33, $34, $35, $36
    DB $44, $45, $46
    DB $55, $56
    DB $66

; ============================================================================
; New Match (0-0) & New Round (Shuffle 28, Deal 7 vs 7, 14 Boneyard!)
; ============================================================================
DM_NEW_MATCH:
    XOR A
    LD (G_P_SC_LO), A
    LD (G_P_SC_HI), A
    LD (G_C_SC_LO), A
    LD (G_C_SC_HI), A
    LD (G_MATCH_END), A

DM_NEW_ROUND:
    LD HL, DECK_28
    LD DE, RAM_DECK
    LD BC, 28
    LDIR
    LD B, 27
.sh_l:
    CALL NEXT_RNG
    LD C, B
    INC C
.sh_m: CP C
    JR C, .sh_mo
    SUB C
    JR .sh_m
.sh_mo:
    LD E, A
    LD D, 0
    LD HL, RAM_DECK
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A
    PUSH HL
    LD E, B
    LD D, 0
    LD HL, RAM_DECK
    ADD HL, DE
    LD A, (HL)
    LD C, A
    LD A, (TMP_0)
    LD (HL), A
    POP HL
    LD (HL), C
    DJNZ .sh_l

    LD HL, RAM_DECK
    LD DE, RAM_P_HAND
    LD BC, 7
    LDIR
    LD HL, RAM_DECK + 7
    LD DE, RAM_C_HAND
    LD BC, 7
    LDIR

    LD A, 7
    LD (G_P_CNT), A
    LD (G_C_CNT), A
    LD A, 14
    LD (G_YARD_CNT), A
    LD (G_YARD_POS), A
    XOR A
    LD (G_CHAIN_LEN), A
    LD (G_CUR_IDX), A
    LD (G_PASS_CNT), A
    LD (G_LAST_SIDE), A
    LD (G_BANNER), A
    LD A, $FF
    LD (G_LEFT_END), A
    LD (G_RIGHT_END), A

    ; Official Opening Rule: Highest Double (or highest pip tile) goes first!
    CALL FIND_BEST_OPENER_P
    LD (TMP_1), A
    LD A, D
    LD (TMP_2), A
    CALL FIND_BEST_OPENER_C
    LD A, (TMP_2)
    CP D
    JR NC, .p_starts
    LD A, 2
    LD (G_STATE), A
    LD (G_BANNER), A
    LD A, 20
    LD (G_CPU_TMR), A
    CALL DM_RENDER_FULL
    RET
.p_starts:
    LD A, (TMP_1)
    LD (G_CUR_IDX), A
    XOR A
    LD (G_STATE), A
    LD (G_BANNER), A
    CALL DM_RENDER_FULL
    RET

SCORE_OPENER_A:
    LD C, A
    AND $0F
    LD B, A
    LD A, C
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    CP B
    JR NZ, .so_nd
    ADD A, A
    ADD A, 64
    RET
.so_nd:
    ADD A, B
    RET

FIND_BEST_OPENER_P:
    LD HL, RAM_P_HAND
    LD B, 7
    JR FIND_BEST_OPENER_HL
FIND_BEST_OPENER_C:
    LD HL, RAM_C_HAND
    LD B, 7
FIND_BEST_OPENER_HL:
    LD D, 0
    LD E, 0
    LD C, 0
.fo_l:
    PUSH BC
    LD A, (HL)
    CALL SCORE_OPENER_A
    POP BC
    CP D
    JR C, .fo_n
    LD D, A
    LD E, C
.fo_n:
    INC HL
    INC C
    DJNZ .fo_l
    LD A, E
    RET

; ============================================================================
; Domino Match & Chain Placement Helpers
; ============================================================================
CHECK_TILE_MATCH:
    LD B, A
    LD A, (G_CHAIN_LEN)
    OR A
    JR NZ, .cm_ne
    LD A, 3
    RET
.cm_ne:
    LD A, B
    AND $0F
    LD C, A
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD B, A
    LD D, 0
    LD A, (G_LEFT_END)
    CP B
    JR Z, .cm_l
    CP C
    JR NZ, .cm_r
.cm_l:
    SET 0, D
.cm_r:
    LD A, (G_RIGHT_END)
    CP B
    JR Z, .cm_r2
    CP C
    JR NZ, .cm_dn
.cm_r2:
    SET 1, D
.cm_dn:
    LD A, D
    RET

PLAYER_HAS_PLAYABLE:
    LD A, (G_P_CNT)
    OR A
    RET Z
    LD B, A
    LD HL, RAM_P_HAND
.pp_l:
    PUSH BC
    LD A, (HL)
    CALL CHECK_TILE_MATCH
    POP BC
    OR A
    JR NZ, .pp_y
    INC HL
    DJNZ .pp_l
    XOR A
    RET
.pp_y:
    LD A, 1
    RET

PLACE_ON_CHAIN:
    LD B, A
    LD (G_LAST_TILE), A
    LD A, (G_CHAIN_LEN)
    OR A
    JR NZ, .pc_ne
    LD A, B
    LD (RAM_CHAIN), A
    LD A, 1
    LD (G_CHAIN_LEN), A
    XOR A
    LD (G_LAST_END), A
    JR .pc_upd_ends

.pc_ne:
    LD A, C
    CP 1
    JR NZ, .pc_right

    ; --- PREPEND ONTO LEFT END (orient so right nibble == G_LEFT_END!) ---
    LD A, B
    AND $0F
    LD HL, G_LEFT_END
    CP (HL)
    JR Z, .pl_or
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    LD B, A
.pl_or:
    ; Explicit backward shift loop (Z80 & MSX1Emu safe!)
    PUSH BC
    LD A, (G_CHAIN_LEN)
    LD B, A
    LD L, A
    DEC L
    LD H, 0
    LD DE, RAM_CHAIN
    ADD HL, DE
    LD D, H
    LD E, L
    INC DE
.pl_sh:
    LD A, (HL)
    LD (DE), A
    DEC HL
    DEC DE
    DJNZ .pl_sh
    POP BC
    LD A, B
    LD (RAM_CHAIN), A
    LD HL, G_CHAIN_LEN
    INC (HL)
    LD A, 1
    LD (G_LAST_END), A
    JR .pc_upd_ends

.pc_right:
    ; --- APPEND ONTO RIGHT END (orient so left nibble == G_RIGHT_END!) ---
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD HL, G_RIGHT_END
    CP (HL)
    JR Z, .pr_or
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    LD B, A
.pr_or:
    LD A, (G_CHAIN_LEN)
    LD E, A
    LD D, 0
    LD HL, RAM_CHAIN
    ADD HL, DE
    LD (HL), B
    LD HL, G_CHAIN_LEN
    INC (HL)
    LD A, 2
    LD (G_LAST_END), A

.pc_upd_ends:
    LD A, (RAM_CHAIN)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD (G_LEFT_END), A
    LD A, (G_CHAIN_LEN)
    DEC A
    LD E, A
    LD D, 0
    LD HL, RAM_CHAIN
    ADD HL, DE
    LD A, (HL)
    AND $0F
    LD (G_RIGHT_END), A
    XOR A
    LD (G_PASS_CNT), A
    RET

REMOVE_HAND_IDX:
    LD C, A
    LD A, (IX+0)
    DEC A
    LD (IX+0), A
    SUB C
    RET Z
    LD B, A
    LD E, C
    LD D, 0
    ADD HL, DE
    LD D, H
    LD E, L
    INC HL
    LD C, B
    LD B, 0
    LDIR
    RET

SUM_HAND_PIPS:
    LD A, B
    OR A
    RET Z
    LD C, 0
.sh_p:
    LD A, (HL)
    LD D, A
    AND $0F
    ADD A, C
    LD C, A
    LD A, D
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    ADD A, C
    LD C, A
    INC HL
    DJNZ .sh_p
    LD A, C
    RET

; ============================================================================
; Controls & State Machine ([N] New, [L/R] Select/Choose End, [SPACE] Play, [D] Draw/Pass)
; ============================================================================
DM_CHECK_NEW:
    LD A, (V_KEY_NEW)
    LD B, A
    LD A, (V_OLD_NEW)
    LD C, A
    LD A, B
    LD (V_OLD_NEW), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, 1
    CALL PLAY_SFX
    CALL DM_NEW_MATCH
    RET

DM_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, DM_ST_PLAYER
    CP 1
    JP Z, DM_ST_CHOOSE
    CP 2
    JP Z, DM_ST_CPU
    ; State 3: ROUND_OVER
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
    LD A, 1
    CALL PLAY_SFX
    LD A, (G_MATCH_END)
    OR A
    JP NZ, DM_NEW_MATCH
    JP DM_NEW_ROUND

DM_ST_CHOOSE:
    LD A, (V_KEY_L)
    LD B, A
    LD A, (V_OLD_L)
    LD C, A
    LD A, B
    LD (V_OLD_L), A
    OR A
    JR Z, .ch_r
    LD A, C
    OR A
    JR NZ, .ch_r
    LD C, 1
    JP EXEC_PLAYER_PLAY_END_C
.ch_r:
    LD A, (V_KEY_R)
    LD B, A
    LD A, (V_OLD_R)
    LD C, A
    LD A, B
    LD (V_OLD_R), A
    OR A
    JR Z, .ch_can
    LD A, C
    OR A
    JR NZ, .ch_can
    LD C, 2
    JP EXEC_PLAYER_PLAY_END_C
.ch_can:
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
    XOR A
    LD (G_STATE), A
    LD (G_BANNER), A
    LD A, 6
    CALL PLAY_SFX
    CALL DM_RENDER_FULL
    RET

DM_ST_PLAYER:
    LD A, (V_KEY_L)
    LD (V_OLD_L), A
    LD A, (V_KEY_R)
    LD (V_OLD_R), A

    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR NZ, .lr_d
    XOR A
    LD (V_REP_TMR), A
    JR .pl_drw
.lr_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .lr_go
    DEC A
    LD (V_REP_TMR), A
    JR .pl_drw
.lr_go:
    LD A, 7
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .lr_r
    LD A, (G_CUR_IDX)
    OR A
    JR NZ, .l1
    LD A, (G_P_CNT)
.l1:
    DEC A
    LD (G_CUR_IDX), A
    JR .lr_ok
.lr_r:
    LD A, (G_CUR_IDX)
    INC A
    LD HL, G_P_CNT
    CP (HL)
    JR C, .r1
    XOR A
.r1:
    LD (G_CUR_IDX), A
.lr_ok:
    LD A, 6
    CALL PLAY_SFX
    CALL RENDER_TILE_INSPECTOR

.pl_drw:
    LD A, (V_KEY_DRAW)
    LD B, A
    LD A, (V_OLD_DRAW)
    LD C, A
    LD A, B
    LD (V_OLD_DRAW), A
    OR A
    JR Z, .pl_act
    LD A, C
    OR A
    JR NZ, .pl_act
    CALL PLAYER_HAS_PLAYABLE
    OR A
    JR Z, .do_pdraw
    LD A, 8
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    CALL DM_RENDER_FULL
    RET

.do_pdraw:
    LD A, (G_YARD_CNT)
    OR A
    JR Z, .do_ppass
    LD A, (G_P_CNT)
    CP 14
    JR NC, .do_ppass
    LD A, (G_YARD_POS)
    LD E, A
    LD D, 0
    LD HL, RAM_DECK
    ADD HL, DE
    LD B, (HL)
    INC A
    LD (G_YARD_POS), A
    LD HL, G_YARD_CNT
    DEC (HL)
    LD A, (G_P_CNT)
    LD (G_CUR_IDX), A
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD (HL), B
    LD HL, G_P_CNT
    INC (HL)
    LD A, 3
    LD (G_BANNER), A
    LD A, 3
    CALL PLAY_SFX
    CALL DM_RENDER_FULL
    RET

.do_ppass:
    LD HL, G_PASS_CNT
    INC (HL)
    LD A, (HL)
    CP 2
    JP NC, RESOLVE_BLOCKED_ROUND
    LD A, 5
    LD (G_BANNER), A
    LD A, 2
    LD (G_STATE), A
    LD A, 20
    LD (G_CPU_TMR), A
    LD A, 2
    CALL PLAY_SFX
    CALL DM_RENDER_FULL
    RET

.pl_act:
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

    CALL PLAYER_HAS_PLAYABLE
    OR A
    JP Z, .do_pdraw

    LD A, (G_CUR_IDX)
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    CALL CHECK_TILE_MATCH
    OR A
    JR NZ, .pa_ok
    LD A, 8
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    CALL DM_RENDER_FULL
    RET
.pa_ok:
    CP 1
    JR Z, .pa_l
    CP 2
    JR Z, .pa_r
    LD A, (G_CHAIN_LEN)
    OR A
    JR Z, .pa_r
    LD A, (G_LEFT_END)
    LD HL, G_RIGHT_END
    CP (HL)
    JR Z, .pa_r
    LD A, 1
    LD (G_STATE), A
    LD (G_BANNER), A
    LD A, 3
    CALL PLAY_SFX
    CALL DM_RENDER_FULL
    RET
.pa_l:
    LD C, 1
    JR EXEC_PLAYER_PLAY_END_C
.pa_r:
    LD C, 2

EXEC_PLAYER_PLAY_END_C:
    PUSH BC
    LD A, (G_CUR_IDX)
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    POP BC
    PUSH AF
    CALL PLACE_ON_CHAIN
    POP AF
    LD A, 1
    LD (G_LAST_SIDE), A

    LD A, (G_CUR_IDX)
    LD HL, RAM_P_HAND
    LD IX, G_P_CNT
    CALL REMOVE_HAND_IDX
    LD A, (G_P_CNT)
    OR A
    JP Z, PLAYER_DOMINO_WIN
    LD HL, G_CUR_IDX
    CP (HL)
    JR NZ, .ep_c1
    DEC (HL)
.ep_c1:
    LD A, 1
    CALL PLAY_SFX
    LD A, 2
    LD (G_STATE), A
    LD (G_BANNER), A
    LD A, 20
    LD (G_CPU_TMR), A
    CALL DM_RENDER_FULL
    RET

; ============================================================================
; Round End Scoring & Match-to-100
; ============================================================================
PLAYER_DOMINO_WIN:
    LD HL, RAM_C_HAND
    LD A, (G_C_CNT)
    LD B, A
    CALL SUM_HAND_PIPS
    LD (G_RND_PTS), A
    LD E, A
    LD D, 0
    LD HL, (G_P_SC_LO)
    ADD HL, DE
    LD (G_P_SC_LO), HL
    LD A, 1
    LD (G_RND_WIN), A
    LD A, 4
    CALL PLAY_SFX
    JP FINISH_ROUND_CHECK

CPU_DOMINO_WIN:
    LD HL, RAM_P_HAND
    LD A, (G_P_CNT)
    LD B, A
    CALL SUM_HAND_PIPS
    LD (G_RND_PTS), A
    LD E, A
    LD D, 0
    LD HL, (G_C_SC_LO)
    ADD HL, DE
    LD (G_C_SC_LO), HL
    LD A, 2
    LD (G_RND_WIN), A
    LD A, 2
    CALL PLAY_SFX
    JP FINISH_ROUND_CHECK

RESOLVE_BLOCKED_ROUND:
    LD HL, RAM_P_HAND
    LD A, (G_P_CNT)
    LD B, A
    CALL SUM_HAND_PIPS
    LD (TMP_0), A
    LD HL, RAM_C_HAND
    LD A, (G_C_CNT)
    LD B, A
    CALL SUM_HAND_PIPS
    LD (TMP_1), A
    LD B, A
    LD A, (TMP_0)
    CP B
    JR Z, .bl_tie
    JR NC, .bl_cpu
    LD A, B
    LD HL, TMP_0
    SUB (HL)
    LD (G_RND_PTS), A
    LD E, A
    LD D, 0
    LD HL, (G_P_SC_LO)
    ADD HL, DE
    LD (G_P_SC_LO), HL
    LD A, 3
    LD (G_RND_WIN), A
    LD A, 4
    CALL PLAY_SFX
    JR FINISH_ROUND_CHECK
.bl_cpu:
    SUB B
    LD (G_RND_PTS), A
    LD E, A
    LD D, 0
    LD HL, (G_C_SC_LO)
    ADD HL, DE
    LD (G_C_SC_LO), HL
    LD A, 4
    LD (G_RND_WIN), A
    LD A, 2
    CALL PLAY_SFX
    JR FINISH_ROUND_CHECK
.bl_tie:
    XOR A
    LD (G_RND_PTS), A
    LD A, 5
    LD (G_RND_WIN), A
    LD A, 3
    CALL PLAY_SFX

FINISH_ROUND_CHECK:
    XOR A
    LD (G_MATCH_END), A
    LD HL, (G_P_SC_LO)
    LD DE, 100
    OR A
    SBC HL, DE
    JR C, .fr_c
    LD A, 1
    LD (G_MATCH_END), A
    JR .fr_go
.fr_c:
    LD HL, (G_C_SC_LO)
    LD DE, 100
    OR A
    SBC HL, DE
    JR C, .fr_go
    LD A, 2
    LD (G_MATCH_END), A
.fr_go:
    LD A, 7
    LD (G_BANNER), A
    LD A, 3
    LD (G_STATE), A
    CALL DM_RENDER_FULL
    RET

; ============================================================================
; State 2: Smart Tactical Dominoes CPU AI
; ============================================================================
DM_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (V_KEY_DRAW)
    LD (V_OLD_DRAW), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ

    XOR A
    LD (AI_BEST_SC), A
    LD A, $FF
    LD (AI_BEST_IDX), A

    LD A, (G_C_CNT)
    OR A
    JP Z, CPU_DOMINO_WIN
    LD B, 0
.ai_l:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_C_HAND
    ADD HL, DE
    LD A, (HL)
    LD (TMP_3), A
    CALL CHECK_TILE_MATCH
    LD (TMP_4), A
    OR A
    JR Z, .ai_nx

    LD A, (TMP_3)
    AND $0F
    LD C, A
    LD A, (TMP_3)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD D, A
    CP C
    LD E, 0
    JR NZ, .ai_nd
    LD E, 12
.ai_nd:
    ADD A, C
    LD C, A
    ADD A, C
    ADD A, C
    ADD A, E
    ADD A, 20
    LD D, A

    LD A, (TMP_4)
    BIT 0, A
    LD C, 1
    JR NZ, .ai_cmp
    LD C, 2
.ai_cmp:
    LD A, (AI_BEST_SC)
    CP D
    JR NC, .ai_nx
    LD A, D
    LD (AI_BEST_SC), A
    LD A, B
    LD (AI_BEST_IDX), A
    LD A, C
    LD (AI_BEST_END), A
.ai_nx:
    POP BC
    INC B
    LD A, (G_C_CNT)
    CP B
    JR NZ, .ai_l

    LD A, (AI_BEST_IDX)
    CP $FF
    JR Z, .cpu_stuck

    LD E, A
    LD D, 0
    LD HL, RAM_C_HAND
    ADD HL, DE
    LD A, (HL)
    LD HL, AI_BEST_END
    LD C, (HL)
    CALL PLACE_ON_CHAIN
    LD A, 2
    LD (G_LAST_SIDE), A
    LD A, (AI_BEST_IDX)
    LD HL, RAM_C_HAND
    LD IX, G_C_CNT
    CALL REMOVE_HAND_IDX
    LD A, (G_C_CNT)
    OR A
    JP Z, CPU_DOMINO_WIN
    LD A, 1
    CALL PLAY_SFX
    XOR A
    LD (G_STATE), A
    LD (G_BANNER), A
    CALL DM_RENDER_FULL
    RET

.cpu_stuck:
    LD A, (G_YARD_CNT)
    OR A
    JR Z, .cpu_pass
    LD A, (G_C_CNT)
    CP 18
    JR NC, .cpu_pass
    LD A, (G_YARD_POS)
    LD E, A
    LD D, 0
    LD HL, RAM_DECK
    ADD HL, DE
    LD B, (HL)
    INC A
    LD (G_YARD_POS), A
    LD HL, G_YARD_CNT
    DEC (HL)
    LD A, (G_C_CNT)
    LD E, A
    LD D, 0
    LD HL, RAM_C_HAND
    ADD HL, DE
    LD (HL), B
    LD HL, G_C_CNT
    INC (HL)
    LD A, 4
    LD (G_BANNER), A
    LD A, 18
    LD (G_CPU_TMR), A
    LD A, 6
    CALL PLAY_SFX
    CALL DM_RENDER_FULL
    RET

.cpu_pass:
    LD HL, G_PASS_CNT
    INC (HL)
    LD A, (HL)
    CP 2
    JP NC, RESOLVE_BLOCKED_ROUND
    LD A, 6
    LD (G_BANNER), A
    XOR A
    LD (G_STATE), A
    LD A, 3
    CALL PLAY_SFX
    CALL DM_RENDER_FULL
    RET

; ============================================================================
; FULL-SIZE 32x16 Tabletop + 16x32 Mahogany Hand Rack Renderer!
; ============================================================================
DM_RENDER_FULL:
    ; 1) Clear PNT to Dark Slate (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails: Row 2 (thick top rail), Row 13 (table/rack divider), Row 19 (rack/status divider)
    LD HL, RAM_PNT + 2*32
    LD DE, RAM_PNT + 2*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 13*32
    LD DE, RAM_PNT + 13*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR
    LD HL, RAM_PNT + 19*32
    LD DE, RAM_PNT + 19*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Fill Emerald Green Baize Tabletop (Rows 3..12, cols 1..30)
    LD B, 3
.tb_l:
    LD A, B
    CALL PNT_ROW_HL
    INC HL
    PUSH HL
    POP DE
    INC DE
    PUSH BC
    LD (HL), 4
    LD BC, 29
    LDIR
    POP BC
    INC B
    LD A, B
    CP 13
    JR C, .tb_l

    ; Fill Dark Mahogany Hand Rack (Rows 14..18, cols 1..30)
    LD B, 14
.rk_l:
    LD A, B
    CALL PNT_ROW_HL
    INC HL
    PUSH HL
    POP DE
    INC DE
    PUSH BC
    LD (HL), 5
    LD BC, 29
    LDIR
    POP BC
    INC B
    LD A, B
    CP 19
    JR C, .rk_l

    ; Assign 60-Col Slim Font Strips:
    ;   Row 0  (Bank 0 224..255): Top HUD
    ;   Row 1  (Bank 0 192..223): CPU Hand Count + Live Open Ends [L] & [R]!
    ;   Row 20 (Bank 2 128..159): Primary Banner
    ;   Row 21 (Bank 2 160..191): Selected Hand Tile Inspector
    ;   Row 22 (Bank 2 192..223): Last Move & Goal:100
    ;   Row 23 (Bank 2 224..255): Static Control Guide
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 1*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32
    LD A, 128
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 21*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 22*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; 2) Draw FULL-SIZE 32x16 Serpentine Tabletop Chain!
    LD A, (G_CHAIN_LEN)
    OR A
    JP Z, .no_chain

    ; Draw Gold Turn Elbows (Normal 3-row mode for len<=21 vs Compact 4-row mode for len>21!)
    CP 22
    JR NC, .el_compact

    ; --- Normal Mode Elbows (Bands at Rows 4..5, 7..8, 10..11) ---
    CP 8
    JR C, .el_done
    ; Right U-turn col 30 (Row 5 TR -> Row 6 Vert -> Row 7 BR)
    LD A, 8
    LD (RAM_PNT + 5*32 + 30), A
    LD A, 7
    LD (RAM_PNT + 6*32 + 30), A
    LD A, 9
    LD (RAM_PNT + 7*32 + 30), A
    LD A, (G_CHAIN_LEN)
    CP 15
    JR C, .el_done
    ; Left U-turn col 1 (Row 8 TL -> Row 9 Vert -> Row 10 BL)
    LD A, 10
    LD (RAM_PNT + 8*32 + 1), A
    LD A, 7
    LD (RAM_PNT + 9*32 + 1), A
    LD A, 11
    LD (RAM_PNT + 10*32 + 1), A
    JR .el_done

.el_compact:
    ; --- Compact 4-Band Mode Elbows (Bands at Rows 3..4, 5..6, 7..8, 9..10 -> holds ALL 28!) ---
    LD A, 8
    LD (RAM_PNT + 4*32 + 30), A
    LD A, 9
    LD (RAM_PNT + 5*32 + 30), A
    LD A, 10
    LD (RAM_PNT + 6*32 + 1), A
    LD A, 11
    LD (RAM_PNT + 7*32 + 1), A
    LD A, 8
    LD (RAM_PNT + 8*32 + 30), A
    LD A, 9
    LD (RAM_PNT + 9*32 + 30), A

.el_done:
    ; Loop i = 0 .. G_CHAIN_LEN-1: draw full 32x16 (4x2 tiles) domino!
    LD B, 0
.ch_l:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_CHAIN
    ADD HL, DE
    LD A, (HL)
    LD D, A
    AND $0F
    LD (TMP_1), A           ; right pip b
    LD A, D
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD (TMP_0), A           ; left pip a

    LD A, B
    CALL CHAIN_IDX_TO_RC    ; -> B = top row, C = left col, A = dir (0=L->R, 1=R->L)
    OR A
    JR Z, .ch_lr
    ; R -> L: draw b on Left 16x16 half, a on Right 16x16 half!
    LD A, (TMP_1)
    LD (TMP_6), A           ; left half pip
    LD A, (TMP_0)
    LD (TMP_7), A           ; right half pip
    JR .ch_put
.ch_lr:
    ; L -> R: draw a on Left 16x16 half, b on Right 16x16 half!
    LD A, (TMP_0)
    LD (TMP_6), A           ; left half pip
    LD A, (TMP_1)
    LD (TMP_7), A           ; right half pip

.ch_put:
    ; Compute tile bases: HL_base = 16 + TMP_6*4, HR_base = 44 + TMP_7*4!
    LD A, (TMP_6)
    ADD A, A
    ADD A, A
    ADD A, 16
    LD D, A                 ; D = HL_TL
    LD A, (TMP_7)
    ADD A, A
    ADD A, A
    ADD A, 44
    LD E, A                 ; E = HR_TL

    ; Write top row (row B, cols C..C+3): HL_TL, HL_TR, HR_TL, HR_TR
    LD A, B
    PUSH BC
    PUSH DE
    CALL PNT_ROW_HL
    LD E, C
    LD D, 0
    ADD HL, DE
    POP DE
    LD (HL), D              ; HL_TL
    INC HL
    INC D
    LD (HL), D              ; HL_TR
    INC HL
    LD (HL), E              ; HR_TL
    INC HL
    INC E
    LD (HL), E              ; HR_TR

    ; Write bottom row (row B+1, cols C..C+3): HL_BL, HL_BR, HR_BL, HR_BR
    LD BC, 29               ; +32 - 3 = +29!
    ADD HL, BC
    INC D
    LD (HL), D              ; HL_BL
    INC HL
    INC D
    LD (HL), D              ; HL_BR
    INC HL
    INC E
    LD (HL), E              ; HR_BL
    INC HL
    INC E
    LD (HL), E              ; HR_BR
    POP BC

    POP BC
    INC B
    LD A, (G_CHAIN_LEN)
    CP B
    JP NZ, .ch_l

    ; Stamp Bold 16x8 Open-End Badges '[L ↓]' (12,13) & '[R ↓]' (14,15)!
    LD A, (G_CHAIN_LEN)
    CP 22
    JR NC, .bdg_compact

    ; Normal mode: '[L ↓]' sits directly above Tile 0 Left Half (Row 3, cols 2..3)!
    LD A, 12
    LD (RAM_PNT + 3*32 + 2), A
    LD A, 13
    LD (RAM_PNT + 3*32 + 3), A
    ; '[R ↓]' sits directly above Tile (len-1) Open Half (Row B-1, col C+2 if L->R else C)!
    LD A, (G_CHAIN_LEN)
    DEC A
    CALL CHAIN_IDX_TO_RC    ; -> B=row, C=col, A=dir
    OR A
    JR NZ, .rb_n
    INC C
    INC C
.rb_n:
    LD A, B
    DEC A
    CALL PNT_ROW_HL
    LD E, C
    LD D, 0
    ADD HL, DE
    LD (HL), 14
    INC HL
    LD (HL), 15
    JR .no_chain

.bdg_compact:
    ; Compact 4-row mode: Cyan '[L' beside Tile 0 (Row 3 col 1) & Yellow '[R↑]' on Row 11 pointing up at Band 3!
    LD A, 12
    LD (RAM_PNT + 3*32 + 1), A
    LD A, (G_CHAIN_LEN)
    DEC A
    CALL CHAIN_IDX_TO_RC
    LD A, 11
    CALL PNT_ROW_HL
    LD E, C
    LD D, 0
    ADD HL, DE
    LD (HL), 14
    INC HL
    LD (HL), 6              ; Up-arrow '↑]' pointing directly at Band 3 open end!

.no_chain:
    ; 3) Draw FULL-SIZE 16x32 Vertical Player Hand Rack (Rows 15..18)!
    ;    <= 10 tiles: spacious stride=3 starting col 1 (cols 1, 4, 7, ..., 28)
    ;    11..14 tiles: compact stride=2 starting col 2 (cols 2, 4, 6, ..., 28)
    LD A, (G_P_CNT)
    OR A
    JP Z, .no_phand
    CP 14
    JR C, .ph_ok
    LD A, 14
.ph_ok:
    LD (TMP_5), A           ; visible count
    LD B, 0
.ph_l:
    PUSH BC
    LD E, B
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A           ; domino byte
    CALL CHECK_TILE_MATCH
    OR A
    LD C, 0                 ; White offset = 0
    JR Z, .ph_w
    LD C, 14                ; Bright Gold Playable offset = 14!
.ph_w:
    LD A, C
    LD (TMP_4), A           ; save gold offset (0 or 14)

    ; TMP_6 = top_pip*2 + gold_off, TMP_7 = bot_pip*2 + gold_off
    LD A, (TMP_0)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    ADD A, A
    ADD A, C
    LD (TMP_6), A
    LD A, (TMP_0)
    AND $0F
    ADD A, A
    ADD A, C
    LD (TMP_7), A

    POP BC
    PUSH BC
    LD A, B
    CALL HAND_IDX_TO_COL    ; -> A = left screen col!
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 15*32
    ADD HL, DE              ; Row 15 col C (Bank 1!)

    ; Row 15 (Bank 1): 128 + TMP_6 (TL, TR)
    LD A, (TMP_6)
    ADD A, 128
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

    ; Row 16 (Bank 2): 16 + TMP_6 (BL, BR + center divider)
    LD BC, 31
    ADD HL, BC
    LD A, (TMP_6)
    ADD A, 16
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

    ; Row 17 (Bank 2): 44 + TMP_7 (Bot TL, TR)
    LD BC, 31
    ADD HL, BC
    LD A, (TMP_7)
    ADD A, 44
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

    ; Row 18 (Bank 2): 72 + TMP_7 (Bot BL, BR + rounded bottom)
    LD BC, 31
    ADD HL, BC
    LD A, (TMP_7)
    ADD A, 72
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

    POP BC
    INC B
    LD A, (TMP_5)
    CP B
    JP NZ, .ph_l
.no_phand:

    ; 4) Render All Dynamic 60-Col Slim Font Rows!
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_OPEN_ENDS_ROW
    CALL RENDER_BANNER_AND_LAST
    CALL RENDER_TILE_INSPECTOR

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Map hand index A -> left screen column! (stride 3 col 1 if G_P_CNT <= 10, else stride 2 col 2!)
HAND_IDX_TO_COL:
    LD C, A
    LD A, (G_P_CNT)
    CP 11
    JR NC, .hc_2
    ; stride 3: 1 + C*3
    LD A, C
    ADD A, C
    ADD A, C
    INC A
    RET
.hc_2:
    ; stride 2: 2 + C*2
    LD A, C
    ADD A, C
    ADD A, 2
    RET

; Map chain index A (0..27) -> B = top row, C = left col, A = dir (0=L->R, 1=R->L)!
; 7 full-size 32x16 dominoes per row across cols 2..29!
; Normal (len<=21): Bands at Rows 4, 7, 10!  Compact (len>21): Bands at Rows 3, 5, 7, 9!
CHAIN_IDX_TO_RC:
    LD D, A                 ; idx 0..27
    ; Compute band = idx / 7 (0..3) and pos = idx % 7 (0..6)
    LD E, 0
.ci_d:
    CP 7
    JR C, .ci_m
    SUB 7
    INC E
    JR .ci_d
.ci_m:
    ; E = band (0..3), A = pos (0..6)
    LD D, A                 ; pos
    LD A, (G_CHAIN_LEN)
    CP 22
    JR NC, .ci_cmp
    ; Normal mode: top row = 4 + band*3 (4, 7, 10)
    LD A, E
    ADD A, E
    ADD A, E
    ADD A, 4
    LD B, A
    JR .ci_col
.ci_cmp:
    ; Compact 4-band mode: top row = 3 + band*2 (3, 5, 7, 9)
    LD A, E
    ADD A, E
    ADD A, 3
    LD B, A
.ci_col:
    ; Even band (0, 2) -> L->R: col = 2 + pos*4, dir = 0
    ; Odd  band (1, 3) -> R->L: col = 26 - pos*4, dir = 1
    BIT 0, E
    JR NZ, .ci_rl
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, 2
    LD C, A
    XOR A
    RET
.ci_rl:
    LD A, D
    ADD A, A
    ADD A, A
    LD D, A
    LD A, 26
    SUB D
    LD C, A
    LD A, 1
    RET

PNT_ROW_HL:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE
    RET

; ============================================================================
; Dynamic 60-Col Slim Font Panels (Zero Color Bleed!)
; ============================================================================
RENDER_TOP_HUD_SLIM:
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU_L
    CALL APP_STR_DE
    LD HL, (G_P_SC_LO)
    CALL APP_DEC3_HL
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 64
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU_L
    CALL APP_STR_DE
    LD HL, (G_C_SC_LO)
    CALL APP_DEC3_HL
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 120
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YRD_L
    CALL APP_STR_DE
    LD A, (G_YARD_CNT)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 184
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 8)*8
    LD BC, 7*8
    LD A, $31
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 15)*8
    LD BC, 8*8
    LD A, $91
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 23)*8
    LD BC, 9*8
    LD A, $71
    CALL VDP_FILLVM
    EI
    RET

RENDER_OPEN_ENDS_ROW:
    ; Row 1 (Bank 0 192..223):
    ;   col 0..14  (x=4):   "CPU HAND: 07 TILES" (Red $91)
    ;   col 15..22 (x=120): "OPEN: [L]=4"        (Cyan $71)
    ;   col 23..31 (x=184): "[R]=6"              (Yellow $B1)
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_CH_L
    CALL APP_STR_DE
    LD A, (G_C_CNT)
    CALL APP_DEC2_DE
    LD HL, STR_CH_R
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR

    LD A, (G_CHAIN_LEN)
    OR A
    JR NZ, .oe_has
    LD HL, STR_OE_EMP
    LD B, 120
    CALL SLIM_DRAW_STR
    JR .oe_up
.oe_has:
    LD DE, RAM_STR_BUF
    LD HL, STR_OE_1
    CALL APP_STR_DE
    LD A, (G_LEFT_END)
    ADD A, '0'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 120
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_OE_2
    CALL APP_STR_DE
    LD A, (G_RIGHT_END)
    ADD A, '0'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 184
    CALL SLIM_DRAW_STR
.oe_up:
    LD DE, VRAM_PGT0 + 192*8
    LD BC, 256
    LD A, $91
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (192 + 15)*8
    LD BC, 8*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (192 + 23)*8
    LD BC, 9*8
    LD A, $B1
    CALL VDP_FILLVM
    EI
    RET

RENDER_BANNER_AND_LAST:
    ; --- Row 20 (Bank 2 128..159): Primary Banner ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_BANNER)
    OR A
    JR NZ, .b1
    LD HL, STR_BN_0
    CALL APP_STR_DE
    LD C, $31
    JP .b_up
.b1: CP 1
    JR NZ, .b2
    LD HL, STR_BN_1A
    CALL APP_STR_DE
    LD A, (G_LEFT_END)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_BN_1B
    CALL APP_STR_DE
    LD A, (G_RIGHT_END)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD C, $B1
    JP .b_up
.b2: CP 2
    JR NZ, .b3
    LD HL, STR_BN_2
    CALL APP_STR_DE
    LD C, $71
    JP .b_up
.b3: CP 3
    JR NZ, .b4
    LD HL, STR_BN_3
    CALL APP_STR_DE
    LD C, $71
    JP .b_up
.b4: CP 4
    JR NZ, .b5
    LD HL, STR_BN_4
    CALL APP_STR_DE
    LD C, $B1
    JP .b_up
.b5: CP 5
    JR NZ, .b6
    LD HL, STR_BN_5
    CALL APP_STR_DE
    LD C, $91
    JP .b_up
.b6: CP 6
    JR NZ, .b7
    LD HL, STR_BN_6
    CALL APP_STR_DE
    LD C, $31
    JP .b_up
.b7: CP 7
    JR NZ, .b8
    LD A, (G_RND_WIN)
    CP 1
    JR NZ, .rw2
    LD HL, STR_RW_PD
    LD C, $31
    JR .rw_pts
.rw2: CP 2
    JR NZ, .rw3
    LD HL, STR_RW_CD
    LD C, $91
    JR .rw_pts
.rw3: CP 3
    JR NZ, .rw4
    LD HL, STR_RW_PB
    LD C, $31
    JR .rw_pts
.rw4: CP 4
    JR NZ, .rw5
    LD HL, STR_RW_CB
    LD C, $91
    JR .rw_pts
.rw5:
    LD HL, STR_RW_TI
    CALL APP_STR_DE
    LD C, $B1
    JR .b_up
.rw_pts:
    PUSH BC
    CALL APP_STR_DE
    LD A, (G_RND_PTS)
    CALL APP_DEC2_DE
    LD HL, STR_RW_END
    CALL APP_STR_DE
    POP BC
    JR .b_up
.b8:
    LD HL, STR_BN_8
    CALL APP_STR_DE
    LD C, $91
.b_up:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 128*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N

    ; --- Row 22 (Bank 2 192..223): Last Move & Match-to-100 Info ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_LAST_SIDE)
    OR A
    JR NZ, .lm_h
    LD HL, STR_LM_0
    CALL APP_STR_DE
    JR .lm_u
.lm_h:
    CP 1
    LD HL, STR_LM_P
    JR Z, .lm_s
    LD HL, STR_LM_C
.lm_s:
    CALL APP_STR_DE
    LD A, (G_LAST_TILE)
    CALL APP_DOMINO_DE
    LD A, (G_LAST_END)
    OR A
    LD HL, STR_LM_E0
    JR Z, .lm_e
    CP 1
    LD HL, STR_LM_EL
    JR Z, .lm_e
    LD HL, STR_LM_ER
.lm_e:
    CALL APP_STR_DE
    LD HL, STR_LM_100
    CALL APP_STR_DE
.lm_u:
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD BC, 256
    LD A, $E1
    CALL SLIM_UPLOAD_N
    RET

; Row 21 (Bank 2 160..191): Live Selected Hand Tile Inspector!
RENDER_TILE_INSPECTOR:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_STATE)
    CP 3
    JR NZ, .ti_act
    LD A, (G_MATCH_END)
    CP 1
    LD HL, STR_MT_WIN
    LD C, $31
    JR Z, .ti_s
    CP 2
    LD HL, STR_MT_LOS
    LD C, $91
    JR Z, .ti_s
    LD HL, STR_MT_NXT
    LD C, $B1
.ti_s:
    PUSH BC
    CALL APP_STR_DE
    POP BC
    JP .ti_up

.ti_act:
    LD A, (G_P_CNT)
    OR A
    JP Z, .ti_up
    LD HL, STR_TI_1
    CALL APP_STR_DE
    PUSH DE
    LD A, (G_CUR_IDX)
    LD E, A
    LD D, 0
    LD HL, RAM_P_HAND
    ADD HL, DE
    LD A, (HL)
    POP DE
    LD (TMP_0), A
    CALL APP_DOMINO_DE
    PUSH DE
    LD A, (TMP_0)
    CALL CHECK_TILE_MATCH
    POP DE
    OR A
    JR NZ, .ti_pl
    PUSH DE
    CALL PLAYER_HAS_PLAYABLE
    POP DE
    OR A
    JR NZ, .ti_no
    LD HL, STR_TI_DRW
    CALL APP_STR_DE
    LD C, $B1
    JR .ti_up
.ti_no:
    LD HL, STR_TI_NO
    CALL APP_STR_DE
    LD C, $E1
    JR .ti_up
.ti_pl:
    CP 1
    JR NZ, .ti_p2
    LD HL, STR_TI_L
    LD C, $71
    JR .ti_pa
.ti_p2: CP 2
    JR NZ, .ti_p3
    LD HL, STR_TI_R
    LD C, $B1
    JR .ti_pa
.ti_p3:
    LD A, (G_CHAIN_LEN)
    OR A
    LD HL, STR_TI_OP
    LD C, $31
    JR Z, .ti_pa
    LD HL, STR_TI_B
    LD C, $31
.ti_pa:
    PUSH BC
    CALL APP_STR_DE
    POP BC
.ti_up:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT2 + 160*8
    LD A, C
    LD BC, 256
    CALL SLIM_UPLOAD_N
    RET

APP_DOMINO_DE:
    LD B, A
    LD A, '['
    LD (DE), A
    INC DE
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, B
    AND $0F
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, ']'
    LD (DE), A
    INC DE
    RET

FILL_SEQ_N:
    LD (HL), A
    INC HL
    INC A
    DJNZ FILL_SEQ_N
    RET

; ============================================================================
; 60-Column Proportional Slim Font Engine & Decimal Formatter
; ============================================================================
SLIM_CLEAR_ROW:
    LD HL, RAM_SLIM
    LD DE, RAM_SLIM + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    RET

SLIM_UPLOAD_N:
    DI
    PUSH AF
    PUSH BC
    PUSH DE
    LD HL, RAM_SLIM
    CALL VDP_LDIRVM
    POP HL
    LD DE, $2000
    ADD HL, DE
    POP BC
    POP AF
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
.a2t: CP 10
    JR C, .a2o
    SUB 10
    INC B
    JR .a2t
.a2o:
    ADD A, '0'
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    LD (DE), A
    INC DE
    RET

APP_DEC3_HL:
    PUSH DE
    LD B, '0'
    LD DE, 100
.h3h:
    OR A
    SBC HL, DE
    JR C, .h3hd
    INC B
    JR .h3h
.h3hd:
    ADD HL, DE
    LD A, L
    POP DE
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    JP APP_DEC2_DE

; ============================================================================
; Sprites: Blinking Down Arrow '▼' centered over selected 16x32 Hand Domino!
; ============================================================================
DM_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JR NC, .sat_end
    LD A, (G_P_CNT)
    OR A
    JR Z, .sat_end

    ; Y = Row 14*8 - 1 = 111, X = col*8 + 4 (centered over 16px-wide full-size hand domino!)
    LD (HL), 14*8 - 1
    INC HL
    LD A, (G_CUR_IDX)
    CALL HAND_IDX_TO_COL
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD A, (V_FRAME)
    AND 16
    LD A, $0B
    JR Z, .sc1
    LD A, $07
.sc1:
    LD (HL), A
    INC HL

.sat_end:
    LD (HL), $D0
    RET

DM_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 8
    OTIR
    RET

; ============================================================================
; Input, PSG, RNG, VDP
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_ACT), A
    LD (V_KEY_DRAW), A
    LD (V_KEY_NEW), A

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
    BIT 7, A
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    LD A, 3
    CALL SNSMAT
    BIT 1, A
    JR NZ, .nd
    LD A, 1
    LD (V_KEY_DRAW), A
.nd:
    LD A, 4
    CALL SNSMAT
    BIT 3, A
    JR NZ, .nn
    LD A, 1
    LD (V_KEY_NEW), A
.nn:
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

DM_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 1
    JP Z, .s1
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
    LD E, $52
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $34
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4:
    LD A, (SFX_TMR)
    CP 12
    JR NC, .v1
    CP 6
    JR NC, .v2
    LD E, $20
    JR .vg
.v2: LD E, $2A
    JR .vg
.v1: LD E, $36
.vg:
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
    CP 4
    JR Z, .stl
    LD A, 6
    LD (SFX_TMR), A
    RET
.stl:
    LD A, 18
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
    ADD A, 23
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

; ============================================================================
; 60-Column Slim-Font Strings
; ============================================================================
STR_TITLE:     DB "DOMINOES", 0
STR_YOU_L:     DB "YOU:", 0
STR_CPU_L:     DB "CPU:", 0
STR_YRD_L:     DB "YARD:", 0

STR_CH_L:      DB "CPU HAND: ", 0
STR_CH_R:      DB " TILES", 0
STR_OE_EMP:    DB "OPEN: EMPTY TABLE", 0
STR_OE_1:      DB "OPEN: [L]=", 0
STR_OE_2:      DB "[R]=", 0

STR_BN_0:      DB "YOUR TURN! PLAY A GOLD TILE [SPACE] OR [D] DRAW!", 0
STR_BN_1A:     DB "BOTH ENDS MATCH! PRESS [LEFT] L=", 0
STR_BN_1B:     DB " OR [RIGHT] R=", 0
STR_BN_2:      DB "CPU IS EXAMINING ITS DOMINOES...", 0
STR_BN_3:      DB "DREW A DOMINO FROM THE BONEYARD!", 0
STR_BN_4:      DB "CPU HAD NO MATCH -- DRAWING FROM BONEYARD...", 0
STR_BN_5:      DB "NO LEGAL PLAYS -- YOU PASSED TO CPU!", 0
STR_BN_6:      DB "CPU PASSED (BONEYARD EMPTY)! YOUR TURN!", 0
STR_BN_8:      DB "SELECT A GOLD-LIT PLAYABLE TILE FIRST!", 0

STR_RW_PD:     DB "DOMINO!! YOU CLEARED YOUR HAND (+", 0
STR_RW_CD:     DB "CPU DOMINO! CPU CLEARED ITS HAND (+", 0
STR_RW_PB:     DB "BLOCKED! YOU WIN LOWEST PIPS (+", 0
STR_RW_CB:     DB "BLOCKED! CPU WINS LOWEST PIPS (+", 0
STR_RW_TI:     DB "BLOCKED TIE! EQUAL PIP TOTALS (0 PTS)!", 0
STR_RW_END:    DB " PTS)!", 0

STR_MT_WIN:    DB "MATCH CHAMPION!! YOU REACHED 100+ PTS! [SPACE] NEW", 0
STR_MT_LOS:    DB "MATCH OVER! CPU REACHED 100+ PTS! [SPACE] RETRY", 0
STR_MT_NXT:    DB "ROUND COMPLETE! PRESS [SPACE] TO DEAL NEXT ROUND!", 0

STR_TI_1:      DB "SELECTED ", 0
STR_TI_OP:     DB " -- OPENING PLAY! [SPACE] PLACE", 0
STR_TI_L:      DB " -- PLAYABLE ON LEFT [L]! [SPACE]", 0
STR_TI_R:      DB " -- PLAYABLE ON RIGHT [R]! [SPACE]", 0
STR_TI_B:      DB " -- PLAYABLE ON BOTH [L] & [R]!", 0
STR_TI_NO:     DB " -- NO MATCH (PICK A GOLD TILE)", 0
STR_TI_DRW:    DB " -- NO PLAYS! PRESS [D] OR [SPACE] DRAW", 0

STR_LM_0:      DB "DOUBLE-SIX DRAW DOMINOES -- FIRST TO 100 PTS WINS!", 0
STR_LM_P:      DB "LAST: YOU PLAYED ", 0
STR_LM_C:      DB "LAST: CPU PLAYED ", 0
STR_LM_E0:     DB " (OPEN)", 0
STR_LM_EL:     DB " ON [L]", 0
STR_LM_ER:     DB " ON [R]", 0
STR_LM_100:    DB " -- GOAL:100", 0

STR_GUIDE:     DB "[L/R] TILE  [SPACE] PLAY  [D] DRAW/PASS  [N] NEW MATCH", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/domino_assets/dm_sgt.bin"
    ORG $6400
DATA_B01_PGT:
    INCBIN "build/domino_assets/dm_b01_pgt.bin"
DATA_B01_PCT:
    INCBIN "build/domino_assets/dm_b01_pct.bin"
DATA_B1V_PGT:
    INCBIN "build/domino_assets/dm_b1v_pgt.bin"
DATA_B1V_PCT:
    INCBIN "build/domino_assets/dm_b1v_pct.bin"
DATA_B2V_PGT:
    INCBIN "build/domino_assets/dm_b2v_pgt.bin"
DATA_B2V_PCT:
    INCBIN "build/domino_assets/dm_b2v_pct.bin"
"""

def build_domino():
    src = make_domino_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_dominoes.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_dominoes.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built FULL-SIZE pj06_dominoes.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_domino()
