#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#6) — SHOGI 8x8 (MSX1 SCREEN 2 32KB Flat ROM)
Authentic Japanese Shogi on MSX1 SCREEN 2 — Dual-Mode [S]:
  - 5x5 MINI-SHOGI (5五将棋, default): 16x16 (2x2 tiles/sq) Pentagonal Koma with crisp
    9x9 Kanji glyphs (歩銀金角飛玉 / Red と全馬龍), Hollow Sente ▲ vs Solid Gote ▽!
  - 9x9 FULL SHOGI (本将棋, [S] toggle): 8x8 (1x1 tile/sq) full 81-square board with
    all 8 piece types (P L N S G B R K) & Red promoted pieces!
  - Complete Shogi Rules: 100% check-safe move generator, Promotion zone (last 1 rank in
    5x5, last 3 ranks in 9x9), Captured Piece Stands (Komadai / 持ち駒台), Hand Drops [H]
    with Nifu (二歩) & dead-end drop prohibition, Check / Checkmate (詰み) detection!
  - Smart Z80 2-Ply CPU AI (material + hand value + promotion + hanging-piece safety + check).
  - 1P-CPU / 2P-VS toggle [M], Board Size [S], Hand/Drop toggle [H], Instant Reset [R].
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_shogi_z80():
    return """; PJ06 SHOGI 8x8 — 5x5 Mini-Shogi (16x16 Kanji) & 9x9 Full Shogi (MSX1 SCREEN 2 32KB Flat ROM)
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

; 256-byte page-aligned RAM tables (0x88-style sq = r*16 + c, r=0..8, c=0..8 -> $00..$88)
RAM_HUD_PGT EQU $C000   ; 2048B Bank 2 HUD
RAM_BOARD   EQU $C800   ; 144B board (sq = r*16+c; 0=empty, bits0..3=1..8 P..K, bit4=prom, bit5=$20 Gote)
RAM_SAVE    EQU $C900   ; 144B board snapshot for CPU 2-Ply
RAM_PNT     EQU $CA00   ; 512B upper playfield Name Table (32x16)
RAM_SAT_BUF EQU $CC00   ; 32B SAT buffer
RAM_LEGAL   EQU $CD00   ; 144B legal destination flags for selected piece/drop (page-aligned!)
RAM_MOVES   EQU $CE00   ; 512B legal move list (up to 255 moves x 2B: src[$00..$88 or $F1..$F7], dst)

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_KEY_L     EQU $D002
V_KEY_R     EQU $D003
V_KEY_U     EQU $D004
V_KEY_D     EQU $D005
V_KEY_ACT   EQU $D006
V_KEY_MODE  EQU $D007
V_KEY_RST   EQU $D008
V_KEY_SIZE  EQU $D009
V_KEY_HAND  EQU $D00A
V_OLD_ACT   EQU $D00B
V_OLD_MODE  EQU $D00C
V_OLD_RST   EQU $D00D
V_OLD_SIZE  EQU $D00E
V_OLD_HAND  EQU $D00F

; Captured Piece Hands (index 1..7 = P,L,N,S,G,B,R)
HAND_SENTE  EQU $D010   ; 8 bytes ($D010..$D017)
HAND_GOTE   EQU $D018   ; 8 bytes ($D018..$D01F)
SAVE_HANDS  EQU $D020   ; 16 bytes snapshot during CPU search

V_REP_TMR   EQU $D030
CUR_R       EQU $D031   ; 0..G_SIZE-1
CUR_C       EQU $D032   ; 0..G_SIZE-1
CUR_ZONE    EQU $D033   ; 0=Board, 1=Komadai Hand tray
CUR_HSLOT   EQU $D034   ; 0..6 index into HAND_ORDER (R,B,G,S,N,L,P)
SEL_SQ      EQU $D035   ; $FF=none, $00..$88=board sq, $F1..$F7=hand piece type 1..7
G_TURN      EQU $D036   ; 0=Sente (▲), $20=Gote (▽)
G_MODE      EQU $D037   ; 0=1P-CPU, 1=2P-VS
G_BMODE     EQU $D038   ; 0=5x5 MINI (default), 1=9x9 FULL
G_SIZE      EQU $D039   ; 5 or 9
G_PROM_N    EQU $D03A   ; 1 (5x5) or 3 (9x9)
G_STATE     EQU $D03B   ; 0=INPUT, 1=CPU_WAIT, 2=GAME_OVER
G_MOVES     EQU $D03C   ; Move counter (1..255)
G_MV_CNT    EQU $D03D   ; Legal moves count (0..255)
G_IN_CHK    EQU $D03E   ; 1 if current King in check
G_LAST_SRC  EQU $D03F   ; $FF=none, else board sq or $F1..$F7
G_LAST_DST  EQU $D040   ; $FF=none, else board sq
G_END_TYPE  EQU $D041   ; 1=Sente Wins, 2=Gote Wins
G_CPU_TMR   EQU $D042
HUD_DIRTY   EQU $D043

; Move-gen & Attack scratch
MG_COL      EQU $D048
MG_OPP      EQU $D049
MG_SRC      EQU $D04A
MG_SR       EQU $D04B
MG_SC       EQU $D04C
MG_PC       EQU $D04D
MG_CAP      EQU $D04E
MG_MOVED    EQU $D04F
ATK_R       EQU $D050
ATK_C       EQU $D051
ATK_COL     EQU $D052
ATK_FWD     EQU $D053   ; +1 if ATK_COL==0 (Sente attacks UP), $FF (-1) if ATK_COL==$20 (Gote)
ATK_BIT     EQU $D054
ATK_RAY_B   EQU $D055
ATK_LANCE   EQU $D056

; AI scratch
AI_BEST_SRC EQU $D058
AI_BEST_DST EQU $D059
AI_BEST_LO  EQU $D05A
AI_BEST_HI  EQU $D05B
AI_IDX      EQU $D05C
AI_CNT      EQU $D05D
AI_MAX_CAP  EQU $D05E
AI_MAX_HI   EQU $D05F
AI_DEF_F    EQU $D060
AI_PROM_F   EQU $D061
AI_CAP_F    EQU $D062
AI_S_KR     EQU $D063   ; Sente King row (for 9x9 drop relevance)
AI_S_KC     EQU $D064   ; Sente King col

SFX_TMR     EQU $D068
SFX_TYPE    EQU $D069
TW_ACTIVE   EQU $D06A
TW_IDX      EQU $D06B
TW_X        EQU $D06C
TW_TMR      EQU $D06D
LOG_BUF_0   EQU $D070
LOG_BUF_1   EQU $D0A4
LOG_BUF_2   EQU $D0D8

TMP_0       EQU $D110
TMP_1       EQU $D111
TMP_2       EQU $D112
TMP_3       EQU $D113
TMP_4       EQU $D114
TMP_5       EQU $D115
NUM_STR     EQU $D120
DYN_MSG     EQU $D130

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

    ; Upload 160 BG tiles (1280B) to Bank 0 & Bank 1
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1280
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL SHG_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL SHG_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_UPDATE_NUMS
.no_hud:

    CALL READ_INPUT
    CALL SHG_CHECK_CTRL
    CALL SHG_TICK_STATE
    CALL SHG_BUILD_SAT
    CALL SHG_PSG_UPDATE
    JP MAIN_LOOP

; Hand display order (7 piece types, strongest -> pawn): R(7), B(6), G(5), S(4), N(3), L(2), P(1)
HAND_ORDER:
    DB 7, 6, 5, 4, 3, 2, 1

; 5x5 Mini-Shogi initial board (5x5 -> placed into r=0..4, c=0..4)
; Gote ($20|t): r=0: R,B,S,G,K; r=1: .,.,.,.,P
; Sente (t):    r=3: P,.,.,.,.; r=4: K,G,S,B,R
INIT_5X5:
    DB $27,$26,$24,$25,$28
    DB $00,$00,$00,$00,$21
    DB $00,$00,$00,$00,$00
    DB $01,$00,$00,$00,$00
    DB $08,$05,$04,$06,$07

; 9x9 Full Shogi initial board (9x9 -> r=0..8, c=0..8)
INIT_9X9:
    DB $22,$23,$24,$25,$28,$25,$24,$23,$22
    DB $00,$27,$00,$00,$00,$00,$00,$26,$00
    DB $21,$21,$21,$21,$21,$21,$21,$21,$21
    DB $00,$00,$00,$00,$00,$00,$00,$00,$00
    DB $00,$00,$00,$00,$00,$00,$00,$00,$00
    DB $00,$00,$00,$00,$00,$00,$00,$00,$00
    DB $01,$01,$01,$01,$01,$01,$01,$01,$01
    DB $00,$06,$00,$00,$00,$00,$00,$07,$00
    DB $02,$03,$04,$05,$08,$05,$04,$03,$02

SHG_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00FF
    LD (HL), 0
    LDIR
    LD A, $6D
    LD (V_RNG), A
    XOR A
    LD (G_MODE), A          ; 0 = 1P-CPU
    LD (G_BMODE), A         ; 0 = 5x5 MINI-SHOGI (16x16 Kanji Koma!)
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL SHG_NEW_MATCH
    RET

SHG_NEW_MATCH:
    ; Clear RAM_BOARD (144B) & Hands (16B)
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 143
    LD (HL), 0
    LDIR
    LD HL, HAND_SENTE
    LD DE, HAND_SENTE + 1
    LD BC, 15
    LD (HL), 0
    LDIR
    CALL CLEAR_LEGAL_MAP

    LD A, (G_BMODE)
    OR A
    JR NZ, .nm_9
    ; 5x5 Mini-Shogi setup
    LD A, 5
    LD (G_SIZE), A
    LD A, 1
    LD (G_PROM_N), A
    LD HL, INIT_5X5
    LD B, 5
    JR .nm_cp
.nm_9:
    LD A, 9
    LD (G_SIZE), A
    LD A, 3
    LD (G_PROM_N), A
    LD HL, INIT_9X9
    LD B, 9
.nm_cp:
    ; Copy B rows x B cols from HL into RAM_BOARD[r*16 + c]
    LD D, 0             ; r = 0..B-1
.nm_rl:
    PUSH BC
    LD A, D
    RLCA
    RLCA
    RLCA
    RLCA
    LD E, A             ; E = r*16
    LD A, (G_SIZE)
    LD C, A             ; col count
.nm_cl:
    LD A, (HL)
    INC HL
    PUSH HL
    LD L, E
    LD H, RAM_BOARD / 256
    LD (HL), A
    POP HL
    INC E
    DEC C
    JR NZ, .nm_cl
    POP BC
    INC D
    DJNZ .nm_rl

    ; Initial cursor: bottom-right Pawn/Rook area (r=3,c=0 in 5x5; r=6,c=7 in 9x9)
    LD A, (G_BMODE)
    OR A
    JR NZ, .c9
    LD A, 3
    LD (CUR_R), A
    XOR A
    LD (CUR_C), A
    JR .c_ok
.c9:
    LD A, 6
    LD (CUR_R), A
    LD A, 7
    LD (CUR_C), A
.c_ok:
    XOR A
    LD (CUR_ZONE), A
    LD (CUR_HSLOT), A
    LD (G_TURN), A          ; 0 = Sente goes first!
    LD (G_STATE), A
    LD (G_IN_CHK), A
    LD (G_END_TYPE), A
    LD A, $FF
    LD (SEL_SQ), A
    LD (G_LAST_SRC), A
    LD (G_LAST_DST), A
    LD A, 1
    LD (G_MOVES), A

    LD A, 0
    CALL GEN_ALL_LEGAL
    CALL SHG_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

CLEAR_LEGAL_MAP:
    LD HL, RAM_LEGAL
    LD DE, RAM_LEGAL + 1
    LD BC, 143
    LD (HL), 0
    LDIR
    RET

SHG_CHECK_CTRL:
    ; [R] Reset
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    JR Z, .chk_m
    LD A, C
    OR A
    JR NZ, .chk_m
    LD A, 1
    CALL PLAY_SFX
    LD HL, MSG_RST
    CALL LOG_PUSH
    CALL SHG_NEW_MATCH
    RET
.chk_m:
    ; [M] Mode 1P-CPU / 2P-VS
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    JR Z, .chk_s
    LD A, C
    OR A
    JR NZ, .chk_s
    LD A, (G_MODE)
    XOR 1
    LD (G_MODE), A
    LD A, 3
    CALL PLAY_SFX
    OR A
    JR Z, .m1
    LD HL, MSG_M2P
    JR .mg
.m1:
    LD HL, MSG_M1P
.mg:
    CALL LOG_PUSH
    CALL SHG_NEW_MATCH
    RET
.chk_s:
    ; [S] Board Size 5x5 MINI / 9x9 FULL
    LD A, (V_KEY_SIZE)
    LD B, A
    LD A, (V_OLD_SIZE)
    LD C, A
    LD A, B
    LD (V_OLD_SIZE), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, (G_BMODE)
    XOR 1
    LD (G_BMODE), A
    LD A, 3
    CALL PLAY_SFX
    OR A
    JR Z, .s5
    LD HL, MSG_S9
    JR .sg
.s5:
    LD HL, MSG_S5
.sg:
    CALL LOG_PUSH
    CALL SHG_NEW_MATCH
    RET

SHG_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, SHG_ST_INPUT
    CP 1
    JP Z, SHG_ST_CPU
    ; State 2: GAME_OVER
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
    LD HL, MSG_RST
    CALL LOG_PUSH
    CALL SHG_NEW_MATCH
    RET

; Helper: Check if current player has ANY piece in hand -> A=first valid slot 0..6, or $FF if empty!
FIND_FIRST_HAND_SLOT:
    LD HL, HAND_SENTE
    LD A, (G_TURN)
    OR A
    JR Z, .fh1
    LD HL, HAND_GOTE
.fh1:
    LD B, 0             ; slot 0..6
.fh_l:
    PUSH HL
    LD E, B
    LD D, 0
    LD HL, HAND_ORDER
    ADD HL, DE
    LD E, (HL)          ; piece type 1..7
    POP HL
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JR NZ, .fh_ok
    INC B
    LD A, B
    CP 7
    JR C, .fh_l
    LD A, $FF
    RET
.fh_ok:
    LD A, B
    RET

SHG_ST_INPUT:
    ; [H] Hand/Drop tray toggle!
    LD A, (V_KEY_HAND)
    LD B, A
    LD A, (V_OLD_HAND)
    LD C, A
    LD A, B
    LD (V_OLD_HAND), A
    OR A
    JR Z, .chk_dir
    LD A, C
    OR A
    JR NZ, .chk_dir
    LD A, (CUR_ZONE)
    OR A
    JR NZ, .h_to_b
    ; Board -> Hand tray (only if player holds at least 1 captured piece!)
    CALL FIND_FIRST_HAND_SLOT
    CP $FF
    JR NZ, .h_ent
    LD A, 2
    CALL PLAY_SFX
    JR .chk_dir
.h_ent:
    LD (CUR_HSLOT), A
    LD A, 1
    LD (CUR_ZONE), A
    LD A, $FF
    LD (SEL_SQ), A
    CALL CLEAR_LEGAL_MAP
    CALL SHG_RENDER_FULL
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.h_to_b:
    XOR A
    LD (CUR_ZONE), A
    CALL SHG_RENDER_FULL
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.chk_dir:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .has_d
    XOR A
    LD (V_REP_TMR), A
    JP .chk_act
.has_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .do_mv
    DEC A
    LD (V_REP_TMR), A
    JP .chk_act
.do_mv:
    LD A, 8
    LD (V_REP_TMR), A
    LD A, (CUR_ZONE)
    OR A
    JP NZ, .mv_hand

    ; --- Board Cursor Movement ---
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (CUR_C)
    OR A
    JR NZ, .ml_dec
    ; At left edge (c=0): if Gote's turn & has hand pieces, enter Left Komadai!
    LD A, (G_TURN)
    OR A
    JR Z, .ml_wr
    CALL FIND_FIRST_HAND_SLOT
    CP $FF
    JR NZ, .enter_h
.ml_wr:
    LD A, (G_SIZE)
    DEC A
    LD (CUR_C), A
    JP .mv_ok
.ml_dec:
    DEC A
    LD (CUR_C), A
    JP .mv_ok
.mr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (CUR_C)
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR C, .mr_st
    ; At right edge: if Sente's turn & has hand pieces, enter Right Komadai!
    LD A, (G_TURN)
    OR A
    JR NZ, .mr_wr
    CALL FIND_FIRST_HAND_SLOT
    CP $FF
    JR NZ, .enter_h
.mr_wr:
    XOR A
.mr_st:
    LD (CUR_C), A
    JP .mv_ok
.enter_h:
    LD (CUR_HSLOT), A
    LD A, 1
    LD (CUR_ZONE), A
    LD A, $FF
    LD (SEL_SQ), A
    CALL CLEAR_LEGAL_MAP
    CALL SHG_RENDER_FULL
    JP .mv_ok
.mu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (CUR_R)
    OR A
    JR NZ, .mu_d
    LD A, (G_SIZE)
.mu_d:
    DEC A
    LD (CUR_R), A
    JP .mv_ok
.md:
    LD A, (V_KEY_D)
    OR A
    JP Z, .chk_act
    LD A, (CUR_R)
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR C, .md_st
    XOR A
.md_st:
    LD (CUR_R), A
    JP .mv_ok

.mv_hand:
    ; --- Komadai Hand Tray Cursor Movement ---
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR Z, .mh_ud
    ; Left or Right exits Hand tray back to Board!
    XOR A
    LD (CUR_ZONE), A
    CALL SHG_RENDER_FULL
    JP .mv_ok
.mh_ud:
    LD A, (V_KEY_U)
    OR A
    JR Z, .mh_dn
    LD A, (CUR_HSLOT)
    OR A
    JR NZ, .mhu1
    LD A, 7
.mhu1:
    DEC A
    LD (CUR_HSLOT), A
    CALL SHG_RENDER_FULL
    JP .mv_ok
.mh_dn:
    LD A, (V_KEY_D)
    OR A
    JP Z, .chk_act
    LD A, (CUR_HSLOT)
    INC A
    CP 7
    JR C, .mhd1
    XOR A
.mhd1:
    LD (CUR_HSLOT), A
    CALL SHG_RENDER_FULL

.mv_ok:
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A

.chk_act:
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

    ; If in Komadai Hand Tray -> try selecting hand piece for Drop!
    LD A, (CUR_ZONE)
    OR A
    JR Z, .act_board
    LD A, (CUR_HSLOT)
    LD E, A
    LD D, 0
    LD HL, HAND_ORDER
    ADD HL, DE
    LD E, (HL)          ; piece type 1..7
    ; Check count > 0
    LD HL, HAND_SENTE
    LD A, (G_TURN)
    OR A
    JR Z, .ah1
    LD HL, HAND_GOTE
.ah1:
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .ah_no
    ; Select drop piece ($F0 | type) & check if it has >=1 legal drop square!
    LD A, E
    OR $F0
    LD (SEL_SQ), A
    CALL FILL_LEGAL_FOR_SEL
    OR A
    JR Z, .ah_no
    ; Return cursor to Board with all legal drop squares lit up!
    XOR A
    LD (CUR_ZONE), A
    LD A, 1
    CALL PLAY_SFX
    CALL SHG_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.ah_no:
    LD A, $FF
    LD (SEL_SQ), A
    LD A, 2
    CALL PLAY_SFX
    RET

.act_board:
    ; cur_sq = (CUR_R << 4) | CUR_C -> E
    LD A, (CUR_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, CUR_C
    OR (HL)
    LD E, A

    ; Already selected?
    LD A, (SEL_SQ)
    CP $FF
    JR Z, .try_sel
    ; Clicking same board square -> deselect!
    CP E
    JR NZ, .chk_leg_dst
    LD A, $FF
    LD (SEL_SQ), A
    CALL CLEAR_LEGAL_MAP
    CALL SHG_RENDER_FULL
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.chk_leg_dst:
    ; Is E a legal target in RAM_LEGAL?
    LD L, E
    LD H, RAM_LEGAL / 256
    LD A, (HL)
    OR A
    JR Z, .try_sel
    ; Execute legal move or drop (B=SEL_SQ, C=E)!
    LD A, (SEL_SQ)
    LD B, A
    LD C, E
    CALL SHG_EXEC_AND_ADVANCE
    RET

.try_sel:
    LD L, E
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .sel_no
    AND $20
    LD HL, G_TURN
    CP (HL)
    JR NZ, .sel_no
    LD A, E
    LD (SEL_SQ), A
    CALL FILL_LEGAL_FOR_SEL
    OR A
    JR NZ, .sel_ok
    LD A, $FF
    LD (SEL_SQ), A
    LD A, 2
    CALL PLAY_SFX
    RET
.sel_ok:
    LD A, 1
    CALL PLAY_SFX
    CALL SHG_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.sel_no:
    LD A, $FF
    LD (SEL_SQ), A
    CALL CLEAR_LEGAL_MAP
    CALL SHG_RENDER_FULL
    LD A, 2
    CALL PLAY_SFX
    RET

SHG_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ
    CALL CPU_CHOOSE_MOVE
    LD A, (AI_BEST_SRC)
    LD B, A
    LD A, (AI_BEST_DST)
    LD C, A
    ; Move board cursor to CPU destination visually
    AND $0F
    LD (CUR_C), A
    LD A, C
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD (CUR_R), A
    XOR A
    LD (CUR_ZONE), A
    CALL SHG_EXEC_AND_ADVANCE
    RET

; Fill RAM_LEGAL[dst]=1 for all moves in RAM_MOVES where src == SEL_SQ; returns A=count (capped 255)!
FILL_LEGAL_FOR_SEL:
    CALL CLEAR_LEGAL_MAP
    LD A, (G_MV_CNT)
    OR A
    RET Z
    LD B, A             ; loop counter (1..255)
    LD C, 0             ; matched count
    LD HL, RAM_MOVES
.fls_l:
    LD A, (SEL_SQ)
    CP (HL)
    INC HL
    JR NZ, .fls_n
    LD E, (HL)
    PUSH HL
    LD L, E
    LD H, RAM_LEGAL / 256
    LD (HL), 1
    POP HL
    INC C
.fls_n:
    INC HL
    DJNZ .fls_l
    LD A, C
    RET

; Execute move/drop (B=src [$00..$88 or $F1..$F7], C=dst [$00..$88]) permanently!
SHG_EXEC_AND_ADVANCE:
    LD A, B
    LD (G_LAST_SRC), A
    LD A, C
    LD (G_LAST_DST), A
    LD A, $FF
    LD (SEL_SQ), A
    XOR A
    LD (CUR_ZONE), A
    PUSH BC
    CALL CLEAR_LEGAL_MAP
    POP BC

    ; Record capture flag (only for board moves, drops are always onto empty squares)
    LD L, C
    LD H, RAM_BOARD / 256
    LD A, (HL)
    LD (AI_CAP_F), A
    XOR A
    LD (AI_PROM_F), A

    ; Apply move/drop to RAM_BOARD & HAND_SENTE/HAND_GOTE (incl. capture-to-hand & promotion!)
    LD A, (G_TURN)
    CALL APPLY_MOVE_BOARD

    ; Snap / Capture SFX
    LD A, (AI_CAP_F)
    OR A
    LD A, 1
    JR Z, .ea_s
    LD A, 3
.ea_s:
    CALL PLAY_SFX

    ; Log move cleanly: "> SENTE: 5D->5C!" or "> SENTE: P*3C!"
    CALL BUILD_MOVE_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH

    ; Switch turn (0 <-> $20)
    LD A, (G_TURN)
    XOR $20
    LD (G_TURN), A
    OR A
    JR NZ, .ea_g
    LD HL, G_MOVES
    INC (HL)
.ea_g:
    ; Generate all legal moves for the new player & check Check / Checkmate!
    LD A, (G_TURN)
    CALL GEN_ALL_LEGAL
    LD A, (G_TURN)
    CALL IS_KING_IN_CHECK
    LD (G_IN_CHK), A

    LD A, (G_MV_CNT)
    OR A
    JR NZ, .ea_cont

    ; ZERO legal moves -> CHECKMATE (TSUMI)!
    LD A, 2
    LD (G_STATE), A
    CALL SHG_RENDER_FULL
    LD A, 4
    CALL PLAY_SFX
    LD A, (G_TURN)
    OR A
    JR Z, .ea_gw
    LD A, 1
    LD (G_END_TYPE), A
    LD HL, MSG_MATE_S
    JR .ea_elg
.ea_gw:
    LD A, 2
    LD (G_END_TYPE), A
    LD HL, MSG_MATE_G
.ea_elg:
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.ea_cont:
    LD A, (G_IN_CHK)
    OR A
    JR Z, .ea_st
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_CHK
    CALL LOG_PUSH
.ea_st:
    LD A, (G_MODE)
    OR A
    JR NZ, .ea_hm
    LD A, (G_TURN)
    CP $20
    JR NZ, .ea_hm
    LD A, 1
    LD (G_STATE), A
    LD A, 12
    LD (G_CPU_TMR), A
    JR .ea_fin
.ea_hm:
    XOR A
    LD (G_STATE), A
.ea_fin:
    CALL SHG_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; Apply Move or Drop: A=owner(0/$20), B=src($00..$88 or $F1..$F7), C=dst($00..$88)
; Updates RAM_BOARD & HAND_SENTE / HAND_GOTE, and applies Shogi Promotion!
; ============================================================================
APPLY_MOVE_BOARD:
    LD (TMP_5), A       ; owner
    LD A, B
    CP $F0
    JR NC, .am_drop

    ; --- Board Move ---
    LD L, C
    LD H, RAM_BOARD / 256
    LD A, (HL)          ; captured piece (if any)
    OR A
    JR Z, .am_mv
    ; Add captured base piece (1..7) to mover's hand!
    AND $07             ; strips owner ($20) and promoted ($10) -> base 1..7 (K=8 never captured)
    JR Z, .am_mv
    LD E, A
    LD D, 0
    LD HL, HAND_SENTE
    LD A, (TMP_5)
    OR A
    JR Z, .am_h1
    LD HL, HAND_GOTE
.am_h1:
    ADD HL, DE
    INC (HL)
.am_mv:
    LD L, B
    LD H, RAM_BOARD / 256
    LD A, (HL)          ; moving piece
    LD (HL), 0
    LD D, A             ; D = moving piece

    ; Check Promotion Eligibility:
    ; Only unpromoted P(1), L(2), N(3), S(4), B(6), R(7) can promote (NOT G=5, NOT K=8, NOT already $10)!
    BIT 4, D
    JR NZ, .am_put
    LD A, D
    AND $0F
    CP 5
    JR Z, .am_put
    CP 8
    JR Z, .am_put

    ; Is src row OR dst row in mover's promotion zone?
    LD A, (TMP_5)
    OR A
    JR NZ, .am_gp
    ; Sente promotion zone: row < G_PROM_N
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD HL, G_PROM_N
    CP (HL)
    JR C, .am_do_p
    LD A, C
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    CP (HL)
    JR NC, .am_put
    JR .am_do_p
.am_gp:
    ; Gote promotion zone: row >= G_SIZE - G_PROM_N
    LD A, (G_SIZE)
    LD HL, G_PROM_N
    SUB (HL)
    LD E, A             ; E = G_SIZE - G_PROM_N (4 in 5x5, 6 in 9x9)
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    CP E
    JR NC, .am_do_p
    LD A, C
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    CP E
    JR C, .am_put
.am_do_p:
    SET 4, D            ; Promote!
    LD A, 1
    LD (AI_PROM_F), A
.am_put:
    LD L, C
    LD H, RAM_BOARD / 256
    LD (HL), D
    RET

.am_drop:
    ; --- Hand Drop: piece = B & 7 (1..7), decrement mover's hand & place on C ---
    AND $07
    LD E, A
    LD D, 0
    LD HL, HAND_SENTE
    LD A, (TMP_5)
    OR A
    JR Z, .ad_h1
    LD HL, HAND_GOTE
.ad_h1:
    ADD HL, DE
    DEC (HL)
    LD A, (TMP_5)
    OR E                ; owner | base_type (always unpromoted on drop!)
    LD L, C
    LD H, RAM_BOARD / 256
    LD (HL), A
    RET

; ============================================================================
; Attack & Check Engine: IS_KING_IN_CHECK(A=owner) & IS_SQ_ATTACKED(B=sq, C=atk_owner)
; ============================================================================
; 24-byte Attack Capability Bitmask Table indexed by (piece & $1F):
;   bit0=$01: fwd 1-step      bit1=$02: fwd-diag 1-step
;   bit2=$04: side 1-step     bit3=$08: back 1-step
;   bit4=$10: back-diag 1-step bit5=$20: knight jump
;   bit6=$40: ortho ray       bit7=$80: diag ray
ATK_MASK_TBL:
    DB $00, $01, $00, $20, $13, $0F, $80, $40, $1F
    DB $00, $00, $00, $00, $00, $00, $00, $00
    DB $0F, $0F, $0F, $0F, $00, $8D, $52

IS_KING_IN_CHECK:
    LD C, A
    OR 8                ; target King value (8 or $28)
    LD D, A
    ; Scan r=0..G_SIZE-1, c=0..G_SIZE-1
    LD A, (G_SIZE)
    LD E, A             ; E = G_SIZE
    LD B, 0             ; r = 0
.fk_r:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    LD L, A             ; L = r*16
    LD H, RAM_BOARD / 256
    PUSH BC
    LD B, E             ; col counter = G_SIZE
.fk_c:
    LD A, (HL)
    CP D
    JR Z, .fk_f
    INC L
    DJNZ .fk_c
    POP BC
    INC B
    LD A, B
    CP E
    JR C, .fk_r
    XOR A
    RET
.fk_f:
    POP BC
    LD B, L             ; B = King sq (r*16 + c)
    LD A, C
    XOR $20
    LD C, A             ; attacker owner
    ; fall through to IS_SQ_ATTACKED!

; IS_SQ_ATTACKED: B=sq(r*16+c), C=attacker_owner(0 or $20) -> A=1 attacked, 0 safe
IS_SQ_ATTACKED:
    LD A, B
    AND $0F
    LD (ATK_C), A
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD (ATK_R), A
    LD A, C
    LD (ATK_COL), A
    ; ATK_FWD: +1 if Sente (0) attacks from below, -1 ($FF) if Gote ($20) attacks from above!
    OR A
    LD A, 1
    JR Z, .af_s
    LD A, $FF
.af_s:
    LD (ATK_FWD), A

    ; 1) 1-step forward-from-attacker: (r + F, c) -> mask $01
    LD A, (ATK_R)
    LD HL, ATK_FWD
    ADD A, (HL)
    LD B, A
    LD A, (ATK_C)
    LD C, A
    LD D, $01
    CALL .chk_step_mask
    RET NZ

    ; 2) 1-step forward-diagonals: (r + F, c-1) and (r + F, c+1) -> mask $02
    LD A, (ATK_R)
    LD HL, ATK_FWD
    ADD A, (HL)
    LD B, A
    LD A, (ATK_C)
    DEC A
    LD C, A
    LD D, $02
    CALL .chk_step_mask
    RET NZ
    LD A, (ATK_R)
    LD HL, ATK_FWD
    ADD A, (HL)
    LD B, A
    LD A, (ATK_C)
    INC A
    LD C, A
    LD D, $02
    CALL .chk_step_mask
    RET NZ

    ; 3) 1-step sideways: (r, c-1) and (r, c+1) -> mask $04
    LD A, (ATK_R)
    LD B, A
    LD A, (ATK_C)
    DEC A
    LD C, A
    LD D, $04
    CALL .chk_step_mask
    RET NZ
    LD A, (ATK_R)
    LD B, A
    LD A, (ATK_C)
    INC A
    LD C, A
    LD D, $04
    CALL .chk_step_mask
    RET NZ

    ; 4) 1-step backward: (r - F, c) -> mask $08
    LD A, (ATK_R)
    LD HL, ATK_FWD
    SUB (HL)
    LD B, A
    LD A, (ATK_C)
    LD C, A
    LD D, $08
    CALL .chk_step_mask
    RET NZ

    ; 5) 1-step backward-diagonals: (r - F, c-1) and (r - F, c+1) -> mask $10
    LD A, (ATK_R)
    LD HL, ATK_FWD
    SUB (HL)
    LD B, A
    LD A, (ATK_C)
    DEC A
    LD C, A
    LD D, $10
    CALL .chk_step_mask
    RET NZ
    LD A, (ATK_R)
    LD HL, ATK_FWD
    SUB (HL)
    LD B, A
    LD A, (ATK_C)
    INC A
    LD C, A
    LD D, $10
    CALL .chk_step_mask
    RET NZ

    ; 6) Knight jumps: (r + 2*F, c ± 1) -> mask $20
    LD A, (ATK_FWD)
    ADD A, A
    LD HL, ATK_R
    ADD A, (HL)
    LD B, A
    LD A, (ATK_C)
    DEC A
    LD C, A
    LD D, $20
    CALL .chk_step_mask
    RET NZ
    LD A, (ATK_FWD)
    ADD A, A
    LD HL, ATK_R
    ADD A, (HL)
    LD B, A
    LD A, (ATK_C)
    INC A
    LD C, A
    LD D, $20
    CALL .chk_step_mask
    RET NZ

    ; 7) Orthogonal rays (4 dirs): R(7), +R($17) [mask $40] + Lance(2) on (dr=ATK_FWD, dc=0)!
    LD A, (ATK_FWD)
    LD (TMP_0), A       ; dr = ATK_FWD (check Lance here!)
    XOR A
    LD (TMP_1), A
    LD A, $40
    LD (ATK_RAY_B), A
    LD A, 1
    LD (ATK_LANCE), A   ; allow Lance on this ray!
    CALL .trace_one_ray
    RET NZ

    XOR A
    LD (ATK_LANCE), A
    LD A, (ATK_FWD)
    NEG
    LD (TMP_0), A       ; dr = -ATK_FWD
    XOR A
    LD (TMP_1), A
    CALL .trace_one_ray
    RET NZ

    XOR A
    LD (TMP_0), A
    LD A, 1
    LD (TMP_1), A       ; right
    CALL .trace_one_ray
    RET NZ

    XOR A
    LD (TMP_0), A
    LD A, $FF
    LD (TMP_1), A       ; left
    CALL .trace_one_ray
    RET NZ

    ; 8) Diagonal rays (4 dirs): B(6), +B($16) [mask $80]
    LD A, $80
    LD (ATK_RAY_B), A
    LD HL, DIAG_OFFS
    LD E, 4
.ad_l:
    LD A, (HL)
    LD (TMP_0), A
    INC HL
    LD A, (HL)
    LD (TMP_1), A
    INC HL
    PUSH HL
    PUSH DE
    CALL .trace_one_ray
    POP DE
    POP HL
    RET NZ
    DEC E
    JR NZ, .ad_l
    XOR A
    RET

; Check if board(B, C) is in-bounds, belongs to ATK_COL, and has (ATK_MASK & D) != 0 -> NZ (A=1)
.chk_step_mask:
    LD A, (G_SIZE)
    LD E, A
    LD A, B
    CP E
    JR NC, .csm_no
    LD A, C
    CP E
    JR NC, .csm_no
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .csm_no
    LD E, A
    AND $20
    LD HL, ATK_COL
    CP (HL)
    JR NZ, .csm_no
    LD A, E
    AND $1F
    LD E, A
    LD A, D
    LD (ATK_BIT), A
    LD D, 0
    LD HL, ATK_MASK_TBL
    ADD HL, DE
    LD A, (ATK_BIT)
    AND (HL)
    JR Z, .csm_no
    LD A, 1
    OR A
    RET
.csm_no:
    XOR A
    RET

; Trace single ray (dr=TMP_0, dc=TMP_1) checking ATK_COL + (ATK_MASK & ATK_RAY_B) or Lance (if ATK_LANCE=1)
.trace_one_ray:
    LD A, (ATK_R)
    LD B, A
    LD A, (ATK_C)
    LD C, A
    LD A, (G_SIZE)
    LD E, A
.tor_l:
    LD A, (TMP_0)
    ADD A, B
    CP E
    JR NC, .tor_no
    LD B, A
    LD A, (TMP_1)
    ADD A, C
    CP E
    JR NC, .tor_no
    LD C, A
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .tor_l        ; empty -> keep tracing!
    ; Hit piece A!
    LD D, A
    AND $20
    LD HL, ATK_COL
    CP (HL)
    JR NZ, .tor_no      ; friendly blocker
    LD A, D
    AND $1F
    ; Check Lance if ATK_LANCE == 1
    CP 2
    JR NZ, .tor_m
    LD A, (ATK_LANCE)
    OR A
    JR NZ, .tor_yes
    JR .tor_no
.tor_m:
    LD E, A
    LD D, 0
    LD HL, ATK_MASK_TBL
    ADD HL, DE
    LD A, (ATK_RAY_B)
    AND (HL)
    JR NZ, .tor_yes
.tor_no:
    XOR A
    RET
.tor_yes:
    LD A, 1
    OR A
    RET

ORTHO_OFFS:  DB $FF,$00, $01,$00, $00,$FF, $00,$01
DIAG_OFFS:   DB $FF,$FF, $FF,$01, $01,$FF, $01,$01
KING_OFFS:   DB $FF,$FF, $FF,$00, $FF,$01, $00,$FF, $00,$01, $01,$FF, $01,$00, $01,$01
; Sente (up) & Gote (down) offset tables for Silver (5) and Gold (6)
S_SLV_OFFS:  DB $FF,$FF, $FF,$00, $FF,$01, $01,$FF, $01,$01
G_SLV_OFFS:  DB $01,$FF, $01,$00, $01,$01, $FF,$FF, $FF,$01
S_GLD_OFFS:  DB $FF,$FF, $FF,$00, $FF,$01, $00,$FF, $00,$01, $01,$00
G_GLD_OFFS:  DB $01,$FF, $01,$00, $01,$01, $00,$FF, $00,$01, $FF,$00

; ============================================================================
; Complete Legal Move & Drop Generator: GEN_ALL_LEGAL(A = owner: 0=Sente, $20=Gote)
; Populates RAM_MOVES[0..G_MV_CNT-1] (up to 255 moves x 2B: src, dst) — 100% check-safe!
; ============================================================================
GEN_ALL_LEGAL:
    LD (MG_COL), A
    XOR $20
    LD (MG_OPP), A
    XOR A
    LD (G_MV_CNT), A

    ; --- PHASE 1: Board Moves (r=0..G_SIZE-1, c=0..G_SIZE-1) ---
    LD B, 0             ; r
.gb_r:
    LD C, 0             ; c
.gb_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD E, A             ; save sq in E across LD HL, MG_COL!
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JP Z, .gb_nc
    LD D, A
    AND $20
    LD HL, MG_COL
    CP (HL)
    JP NZ, .gb_nc

    ; Friendly piece D at (B, C)!
    LD A, E
    LD (MG_SRC), A
    LD A, B
    LD (MG_SR), A
    LD A, C
    LD (MG_SC), A
    LD A, D
    LD (MG_PC), A

    PUSH BC
    ; Dispatch by (D & $1F):
    AND $1F
    CP 1
    JP Z, .gen_pawn
    CP 2
    JP Z, .gen_lance
    CP 3
    JP Z, .gen_knight
    CP 4
    JP Z, .gen_silver
    CP 5
    JP Z, .gen_gold
    CP 6
    JP Z, .gen_bishop
    CP 7
    JP Z, .gen_rook
    CP 8
    JP Z, .gen_king
    CP 22
    JP Z, .gen_horse
    CP 23
    JP Z, .gen_dragon
    ; Promoted P/L/N/S (17..20) move exactly like Gold!
    JP .gen_gold

.gen_done_pc:
    POP BC
.gb_nc:
    INC C
    LD A, (G_SIZE)
    CP C
    JP NZ, .gb_c
    INC B
    LD A, (G_SIZE)
    CP B
    JP NZ, .gb_r

    ; --- PHASE 2: Legal Hand Drops (piece types 1..7 in MG_COL's hand!) ---
    LD A, 1             ; t = 1..7 (P,L,N,S,G,B,R)
.gd_t:
    LD (TMP_4), A
    LD E, A
    LD D, 0
    LD HL, HAND_SENTE
    LD A, (MG_COL)
    OR A
    JR Z, .gdh1
    LD HL, HAND_GOTE
.gdh1:
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, .gd_nt        ; 0 in hand -> skip!

    LD A, (TMP_4)
    OR $F0
    LD (MG_SRC), A      ; drop src = $F1..$F7!

    ; Scan all empty squares (r, c) respecting dead-end & Nifu (二歩)!
    LD B, 0             ; r
.gd_r:
    ; Dead-end rank check for P(1), L(2), N(3)
    LD A, (TMP_4)
    CP 4
    JR NC, .gd_rk       ; S,G,B,R can drop on any rank!
    LD A, (MG_COL)
    OR A
    JR NZ, .gd_rg
    ; Sente: P/L cannot drop on r==0; N cannot drop on r<=1
    LD A, B
    OR A
    JP Z, .gd_nr
    LD A, (TMP_4)
    CP 3
    JR NZ, .gd_rk
    LD A, B
    CP 2
    JP C, .gd_nr
    JR .gd_rk
.gd_rg:
    ; Gote: P/L cannot drop on r==G_SIZE-1; N cannot drop on r>=G_SIZE-2
    LD A, (G_SIZE)
    DEC A
    CP B
    JP Z, .gd_nr
    LD A, (TMP_4)
    CP 3
    JR NZ, .gd_rk
    DEC A
    CP B
    JP Z, .gd_nr
.gd_rk:
    LD C, 0             ; c
.gd_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .gd_nc       ; occupied -> cannot drop!

    ; Nifu (二歩) check if dropping Pawn (TMP_4 == 1)!
    LD A, (TMP_4)
    CP 1
    JR NZ, .gd_try
    PUSH BC
    CALL .check_nifu_col ; C=col -> Z if clear, NZ if friendly unpromoted Pawn exists on col!
    POP BC
    JR NZ, .gd_nc
.gd_try:
    PUSH BC
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    CALL TRY_ADD_DROP
    POP BC
.gd_nc:
    INC C
    LD A, (G_SIZE)
    CP C
    JR NZ, .gd_c
.gd_nr:
    INC B
    LD A, (G_SIZE)
    CP B
    JP NZ, .gd_r

.gd_nt:
    LD A, (TMP_4)
    INC A
    CP 8
    JP C, .gd_t
    RET

; Check if col C already has an unpromoted Pawn of MG_COL -> NZ if Nifu!
.check_nifu_col:
    LD A, (MG_COL)
    OR 1                ; target = $01 (Sente P) or $21 (Gote p)
    LD D, A
    LD A, (G_SIZE)
    LD E, A
    LD B, 0             ; r = 0..G_SIZE-1
.nf_l:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    CP D
    JR Z, .nf_y
    INC B
    LD A, B
    CP E
    JR C, .nf_l
    XOR A
    RET
.nf_y:
    LD A, 1
    OR A
    RET

; --- Piece Generators ---
.gen_pawn:
    LD A, (MG_COL)
    OR A
    LD A, (MG_SR)
    JR NZ, .gp_g
    DEC A
    JR .gp_c
.gp_g:
    INC A
.gp_c:
    LD HL, G_SIZE
    CP (HL)
    JP NC, .gen_done_pc
    LD B, A
    LD A, (MG_SC)
    LD C, A
    CALL .try_step_bc
    JP .gen_done_pc

.gen_lance:
    LD A, (MG_COL)
    OR A
    LD A, $FF
    JR Z, .gl_s
    LD A, 1
.gl_s:
    LD (TMP_2), A
    XOR A
    LD (TMP_3), A
    CALL .gen_one_ray
    JP .gen_done_pc

.gen_knight:
    LD A, (MG_COL)
    OR A
    LD A, (MG_SR)
    JR NZ, .gn_g
    SUB 2
    JR .gn_c
.gn_g:
    ADD A, 2
.gn_c:
    LD HL, G_SIZE
    CP (HL)
    JP NC, .gen_done_pc
    LD B, A
    LD A, (MG_SC)
    DEC A
    LD C, A
    PUSH BC
    CALL .try_step_bc
    POP BC
    LD A, (MG_SC)
    INC A
    LD C, A
    CALL .try_step_bc
    JP .gen_done_pc

.gen_silver:
    LD HL, S_SLV_OFFS
    LD A, (MG_COL)
    OR A
    JR Z, .gs1
    LD HL, G_SLV_OFFS
.gs1:
    LD E, 5
    CALL .gen_leaper
    JP .gen_done_pc

.gen_gold:
    LD HL, S_GLD_OFFS
    LD A, (MG_COL)
    OR A
    JR Z, .gg1
    LD HL, G_GLD_OFFS
.gg1:
    LD E, 6
    CALL .gen_leaper
    JP .gen_done_pc

.gen_king:
    LD HL, KING_OFFS
    LD E, 8
    CALL .gen_leaper
    JP .gen_done_pc

.gen_bishop:
    LD HL, DIAG_OFFS
    LD E, 4
    CALL .gen_slider
    JP .gen_done_pc

.gen_rook:
    LD HL, ORTHO_OFFS
    LD E, 4
    CALL .gen_slider
    JP .gen_done_pc

.gen_horse:
    LD HL, DIAG_OFFS
    LD E, 4
    CALL .gen_slider
    LD HL, ORTHO_OFFS
    LD E, 4
    CALL .gen_leaper
    JP .gen_done_pc

.gen_dragon:
    LD HL, ORTHO_OFFS
    LD E, 4
    CALL .gen_slider
    LD HL, DIAG_OFFS
    LD E, 4
    CALL .gen_leaper
    JP .gen_done_pc

; Step to (B, C): checks bounds & friendly block, then TRY_ADD_LEGAL!
.try_step_bc:
    LD A, (G_SIZE)
    LD D, A
    LD A, B
    CP D
    RET NC
    LD A, C
    CP D
    RET NC
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .tsb_ok
    AND $20
    LD HL, MG_COL
    CP (HL)
    RET Z               ; friendly blocks
.tsb_ok:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    JP TRY_ADD_LEGAL

.gen_leaper:
.lp_l:
    PUSH DE
    LD A, (MG_SR)
    ADD A, (HL)
    INC HL
    LD B, A
    LD A, (MG_SC)
    ADD A, (HL)
    INC HL
    LD C, A
    PUSH HL
    CALL .try_step_bc
    POP HL
    POP DE
    DEC E
    JR NZ, .lp_l
    RET

.gen_slider:
.sl_d:
    PUSH DE
    LD A, (HL)
    LD (TMP_2), A
    INC HL
    LD A, (HL)
    LD (TMP_3), A
    INC HL
    PUSH HL
    CALL .gen_one_ray
    POP HL
    POP DE
    DEC E
    JR NZ, .sl_d
    RET

.gen_one_ray:
    LD A, (MG_SR)
    LD B, A
    LD A, (MG_SC)
    LD C, A
.sr_s:
    LD A, (TMP_2)
    ADD A, B
    LD HL, G_SIZE
    CP (HL)
    RET NC
    LD B, A
    LD A, (TMP_3)
    ADD A, C
    CP (HL)
    RET NC
    LD C, A
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD D, A             ; save sq in D across LD HL, MG_COL!
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .sr_em
    AND $20
    LD HL, MG_COL
    CP (HL)
    RET Z               ; friendly blocks ray
    ; Opponent capture -> legal & stop!
    LD A, D
    JP TRY_ADD_LEGAL
.sr_em:
    PUSH BC
    LD A, L
    CALL TRY_ADD_LEGAL
    POP BC
    JR .sr_s

; TRY_ADD_LEGAL: A=dst (board move from MG_SRC). Tests king safety & appends to RAM_MOVES!
TRY_ADD_LEGAL:
    LD D, A             ; D = dst
    LD A, (G_MV_CNT)
    CP 255
    RET NC
    ; Temporarily apply board move
    LD A, (MG_SRC)
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    LD (MG_MOVED), A
    LD (HL), 0
    LD L, D
    LD A, (HL)
    LD (MG_CAP), A
    LD A, (MG_MOVED)
    LD (HL), A

    PUSH DE
    LD A, (MG_COL)
    CALL IS_KING_IN_CHECK
    POP DE

    ; Restore board immediately!
    PUSH AF
    LD A, (MG_SRC)
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (MG_MOVED)
    LD (HL), A
    LD L, D
    LD A, (MG_CAP)
    LD (HL), A
    POP AF
    OR A
    RET NZ              ; own King in check -> ILLEGAL!

    JP APPEND_MOVE_D

; TRY_ADD_DROP: A=dst (drop piece MG_SRC=$F1..$F7 onto empty dst). Tests king safety!
TRY_ADD_DROP:
    LD D, A             ; D = dst
    LD A, (G_MV_CNT)
    CP 255
    RET NC
    ; Temporarily place dropped piece on RAM_BOARD[D]
    LD A, (MG_SRC)
    AND $07
    LD HL, MG_COL
    OR (HL)
    LD L, D
    LD H, RAM_BOARD / 256
    LD (HL), A

    PUSH DE
    LD A, (MG_COL)
    CALL IS_KING_IN_CHECK
    POP DE

    ; Clear RAM_BOARD[D] back to 0!
    LD L, D
    LD H, RAM_BOARD / 256
    LD (HL), 0
    OR A
    RET NZ              ; own King still in check -> ILLEGAL!

APPEND_MOVE_D:
    ; Append (MG_SRC, D) to RAM_MOVES[G_MV_CNT * 2] (16-bit offset -> supports 255 moves!)
    LD A, (G_MV_CNT)
    LD L, A
    LD H, 0
    INC A
    LD (G_MV_CNT), A
    ADD HL, HL
    LD DE, RAM_MOVES
    ; Wait: D was dst! Save D first!
    ; (Re-entry: save D in A? Let's use E=dst safely!)
    ; Actually fix cleanly: preserve D via C!
    RET

; WAIT -> Replace APPEND_MOVE_D cleanly right below so D isn't clobbered by LD DE, RAM_MOVES!
"""

# Let's make sure APPEND_MOVE_D doesn't clobber D! Let's write the rest cleanly in one cohesive string!
def make_shogi_z80_full():
    s = make_shogi_z80()
    # Replace the placeholder APPEND_MOVE_D cleanly!
    bad = """APPEND_MOVE_D:
    ; Append (MG_SRC, D) to RAM_MOVES[G_MV_CNT * 2] (16-bit offset -> supports 255 moves!)
    LD A, (G_MV_CNT)
    LD L, A
    LD H, 0
    INC A
    LD (G_MV_CNT), A
    ADD HL, HL
    LD DE, RAM_MOVES
    ; Wait: D was dst! Save D first!
    ; (Re-entry: save D in A? Let's use E=dst safely!)
    ; Actually fix cleanly: preserve D via C!
    RET

; WAIT -> Replace APPEND_MOVE_D cleanly right below so D isn't clobbered by LD DE, RAM_MOVES!"""
    good = """APPEND_MOVE_D:
    ; Append (MG_SRC, D) to RAM_MOVES[G_MV_CNT * 2] (16-bit offset -> up to 255 moves!)
    LD C, D             ; save dst in C
    LD A, (G_MV_CNT)
    LD L, A
    LD H, 0
    INC A
    LD (G_MV_CNT), A
    ADD HL, HL
    LD DE, RAM_MOVES
    ADD HL, DE
    LD A, (MG_SRC)
    LD (HL), A
    INC HL
    LD (HL), C
    RET

; ============================================================================
; Smart Z80 2-Ply Shogi CPU AI (Gote = $20)
; Score = Static_Gote_Eval (board + hands + advance) - Sente_Best_Threat + Check Bonus
; ============================================================================
CPU_CHOOSE_MOVE:
    ; Best = -10000 ($D8F0) so signed SBC HL,DE never overflows
    LD A, $F0
    LD (AI_BEST_LO), A
    LD A, $D8
    LD (AI_BEST_HI), A
    LD A, (RAM_MOVES)
    LD (AI_BEST_SRC), A
    LD A, (RAM_MOVES + 1)
    LD (AI_BEST_DST), A

    LD A, (G_MV_CNT)
    LD (AI_CNT), A
    OR A
    RET Z

    ; Locate Sente King (for fast 9x9 drop relevance filter when G_MV_CNT > 64)
    CALL LOCATE_SENTE_KING

    ; Snapshot live RAM_BOARD (144B) & Hands (16B)
    LD HL, RAM_BOARD
    LD DE, RAM_SAVE
    LD BC, 144
    LDIR
    LD HL, HAND_SENTE
    LD DE, SAVE_HANDS
    LD BC, 16
    LDIR

    XOR A
    LD (AI_IDX), A
.ai_lp:
    ; Fetch move i: (B=src, C=dst) from RAM_MOVES[i*2]
    LD A, (AI_IDX)
    LD L, A
    LD H, 0
    ADD HL, HL
    LD DE, RAM_MOVES
    ADD HL, DE
    LD B, (HL)
    INC HL
    LD C, (HL)

    ; Speed guard for 9x9 when many drop moves exist (G_MV_CNT > 64):
    ; Always evaluate ALL board moves; for drops in 9x9, evaluate drops within 2 squares of Sente King or rank >= 4!
    LD A, (G_BMODE)
    OR A
    JR Z, .ai_go
    LD A, (AI_CNT)
    CP 65
    JR C, .ai_go
    LD A, B
    CP $F0
    JR C, .ai_go        ; board move -> always evaluate!
    ; Drop in 9x9: check if dst is close to Sente King (|dr|<=2 and |dc|<=2)
    LD A, C
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD HL, AI_S_KR
    SUB (HL)
    JR NC, .dr1
    NEG
.dr1:
    CP 3
    JP NC, .ai_nx
    LD A, C
    AND $0F
    LD HL, AI_S_KC
    SUB (HL)
    JR NC, .dc1
    NEG
.dc1:
    CP 3
    JP NC, .ai_nx

.ai_go:
    PUSH BC
    ; Restore board & hands
    LD HL, RAM_SAVE
    LD DE, RAM_BOARD
    LD BC, 144
    LDIR
    LD HL, SAVE_HANDS
    LD DE, HAND_SENTE
    LD BC, 16
    LDIR
    POP BC

    ; Apply candidate Gote ($20) move/drop!
    PUSH BC
    LD A, $20
    CALL APPLY_MOVE_BOARD
    POP BC

    ; 1) Static Evaluation for Gote -> HL
    PUSH BC
    CALL AI_EVAL_GOTE
    PUSH HL

    ; 2) 2-Ply: Inspect Sente's highest immediate capture threat against Gote pieces!
    LD HL, 0
    LD (AI_MAX_CAP), HL
    LD B, 0             ; r = 0..G_SIZE-1
.cp_r:
    LD C, 0             ; c = 0..G_SIZE-1
.cp_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    BIT 5, A
    JR Z, .cp_nc        ; empty or Sente piece
    AND $1F
    CP 8
    JR Z, .cp_nc        ; skip Gote King
    PUSH AF             ; piece & $1F
    PUSH BC
    LD B, L             ; sq
    LD C, 0             ; attacked by Sente?
    CALL IS_SQ_ATTACKED
    POP BC
    OR A
    JR Z, .cp_np
    ; Under attack by Sente! Defended by Gote ($20)?
    PUSH BC
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD B, A
    LD C, $20
    CALL IS_SQ_ATTACKED
    POP BC
    LD (AI_DEF_F), A
    POP AF              ; piece & $1F
    CALL GET_PIECE_VAL  ; -> HL = value
    LD A, (AI_DEF_F)
    OR A
    JR Z, .cp_cmp
    SRL H
    RR L                ; defended -> half threat
.cp_cmp:
    LD DE, (AI_MAX_CAP)
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    JR C, .cp_nc
    LD (AI_MAX_CAP), HL
    JR .cp_nc
.cp_np:
    POP AF
.cp_nc:
    INC C
    LD A, (G_SIZE)
    CP C
    JR NZ, .cp_c
    INC B
    LD A, (G_SIZE)
    CP B
    JR NZ, .cp_r

    ; Check if Sente King is in Check -> +18 bonus!
    LD A, 0
    CALL IS_KING_IN_CHECK
    LD D, A

    POP HL              ; HL = static score
    LD A, D
    OR A
    JR Z, .sub_th
    LD DE, 18
    ADD HL, DE
.sub_th:
    LD DE, (AI_MAX_CAP)
    OR A
    SBC HL, DE
    ; Tiny RNG tie-breaker (0..3)
    LD A, (V_RNG)
    AND 3
    LD E, A
    LD D, 0
    ADD HL, DE

    POP BC              ; restore (B=src, C=dst)
    LD A, (AI_BEST_LO)
    LD E, A
    LD A, (AI_BEST_HI)
    LD D, A
    PUSH HL
    OR A
    SBC HL, DE
    JP M, .ai_nb
    POP HL
    LD A, L
    LD (AI_BEST_LO), A
    LD A, H
    LD (AI_BEST_HI), A
    LD A, B
    LD (AI_BEST_SRC), A
    LD A, C
    LD (AI_BEST_DST), A
    JR .ai_nx
.ai_nb:
    POP HL

.ai_nx:
    LD A, (AI_IDX)
    INC A
    LD (AI_IDX), A
    LD HL, AI_CNT
    CP (HL)
    JP C, .ai_lp

    ; Restore original live RAM_BOARD & Hands!
    LD HL, RAM_SAVE
    LD DE, RAM_BOARD
    LD BC, 144
    LDIR
    LD HL, SAVE_HANDS
    LD DE, HAND_SENTE
    LD BC, 16
    LDIR
    RET

LOCATE_SENTE_KING:
    LD A, (G_SIZE)
    LD E, A
    LD B, 0
.lk_r:
    LD C, 0
.lk_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    CP 8                ; Sente King
    JR Z, .lk_f
    INC C
    LD A, C
    CP E
    JR C, .lk_c
    INC B
    LD A, B
    CP E
    JR C, .lk_r
    RET
.lk_f:
    LD A, B
    LD (AI_S_KR), A
    LD A, C
    LD (AI_S_KC), A
    RET

; Piece value in HL for (piece & $1F): 1..8 unpromoted, 17..23 promoted (preserves B, C!)
GET_PIECE_VAL:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SHG_VALS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    RET

SHG_VALS:
    DW 0, 20, 60, 64, 96, 112, 160, 184, 0
    DW 0, 0, 0, 0, 0, 0, 0, 0
    DW 116, 116, 116, 116, 0, 210, 236

; Static Evaluation for Gote (+Gote, -Sente) -> signed HL
AI_EVAL_GOTE:
    LD HL, 0
    ; 1) Board pieces + advancement bonus (row*2 for Gote, (SIZE-1-row)*2 for Sente)
    LD B, 0             ; r
.eg_r:
    LD C, 0             ; c
.eg_c:
    PUSH HL
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    POP HL
    OR A
    JR Z, .eg_nc
    LD (TMP_0), A       ; full piece byte (safe across GET_PIECE_VAL!)
    PUSH HL
    AND $1F
    CALL GET_PIECE_VAL  ; HL = base/prom value (preserves B, C!)
    ; Add advancement bonus (not for King)
    LD A, (TMP_0)
    AND $0F
    CP 8
    JR Z, .eg_ap
    LD A, (TMP_0)
    BIT 5, A
    JR Z, .eg_sa
    ; Gote: +r*2
    LD A, B
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    JR .eg_ap
.eg_sa:
    ; Sente: +(G_SIZE - 1 - r)*2
    LD A, (G_SIZE)
    DEC A
    SUB B
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
.eg_ap:
    EX DE, HL           ; DE = piece score
    POP HL              ; HL = running sum
    LD A, (TMP_0)
    BIT 5, A
    JR Z, .eg_sub
    ADD HL, DE
    JR .eg_nc
.eg_sub:
    OR A
    SBC HL, DE
.eg_nc:
    INC C
    LD A, (G_SIZE)
    CP C
    JR NZ, .eg_c
    INC B
    LD A, (G_SIZE)
    CP B
    JR NZ, .eg_r

    ; 2) Captured Hand Pieces (count * piece_val) — Gote adds, Sente subtracts!
    LD B, 1             ; type 1..7
.eh_l:
    PUSH HL
    LD A, B
    CALL GET_PIECE_VAL  ; HL = piece value
    EX DE, HL           ; DE = piece value
    POP HL
    ; Gote hand[B]
    PUSH HL
    LD HL, HAND_GOTE
    LD A, B
    ADD A, L
    LD L, A
    LD A, (HL)
    POP HL
    OR A
    JR Z, .eh_s
.eh_gl:
    ADD HL, DE
    DEC A
    JR NZ, .eh_gl
.eh_s:
    ; Sente hand[B]
    PUSH HL
    LD HL, HAND_SENTE
    LD A, B
    ADD A, L
    LD L, A
    LD A, (HL)
    POP HL
    OR A
    JR Z, .eh_n
.eh_sl:
    OR A
    SBC HL, DE
    DEC A
    JR NZ, .eh_sl
.eh_n:
    INC B
    LD A, B
    CP 8
    JR C, .eh_l
    RET

; ============================================================================
; Render Upper Playfield (32x16): Dual-Scale Board (5x5 16x16 OR 9x9 8x8) + Komadai
; ============================================================================
; Mapping (piece & $1F) -> 5x5 tile index offset (0..9) for Sente/Gote:
;   1(P)->0, 4(S)->1, 5(G)->2, 6(B)->3, 7(R)->4, 8(K)->5, 17(+P)->6, 20(+S)->7, 22(+B)->8, 23(+R)->9
TBL_5X5_IDX:
    DB 0, 0, 0, 0, 1, 2, 3, 4, 5
    DB 0, 0, 0, 0, 0, 0, 0, 0
    DB 6, 0, 0, 7, 0, 8, 9

; Mapping (piece & $1F) -> 9x9 tile index offset (0..13) for Sente/Gote:
;   1..8 -> 0..7; 17..20 -> 8..11; 22 -> 12; 23 -> 13
TBL_9X9_IDX:
    DB 0, 0, 1, 2, 3, 4, 5, 6, 7
    DB 0, 0, 0, 0, 0, 0, 0, 0
    DB 8, 9, 10, 11, 0, 12, 13

SHG_RENDER_FULL:
    ; 1) Fill backdrop with tile 118
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 118
    LDIR

    ; 2) Render Komadai (Left=Gote cols 2..6, Right=Sente cols 25..29)
    ; Dividers on row 3
    LD HL, RAM_PNT + 3*32 + 2
    LD B, 5
.kd1: LD (HL), 124
    INC HL
    DJNZ .kd1
    LD HL, RAM_PNT + 3*32 + 25
    LD B, 5
.kd2: LD (HL), 124
    INC HL
    DJNZ .kd2

    ; Turn Star (122) & Check Warning '!' (123) on row 2
    LD A, (G_STATE)
    CP 2
    JR Z, .no_st
    LD A, (G_TURN)
    OR A
    JR NZ, .st_g
    LD A, 122
    LD (RAM_PNT + 2*32 + 27), A
    LD A, (G_IN_CHK)
    OR A
    JR Z, .no_st
    LD A, 123
    LD (RAM_PNT + 2*32 + 29), A
    JR .no_st
.st_g:
    LD A, 122
    LD (RAM_PNT + 2*32 + 4), A
    LD A, (G_IN_CHK)
    OR A
    JR Z, .no_st
    LD A, 123
    LD (RAM_PNT + 2*32 + 2), A
.no_st:

    ; Render Gote Hand slots (rows 4..10, cols 3,4,5 = [Icon] 'x' [Count])
    LD B, 0             ; slot 0..6
.rh_g:
    LD E, B
    LD D, 0
    LD HL, HAND_ORDER
    ADD HL, DE
    LD E, (HL)          ; piece type 1..7
    LD HL, HAND_GOTE
    ADD HL, DE
    LD A, (HL)          ; count
    OR A
    JR Z, .rh_gn
    LD (TMP_0), A       ; count
    ; PNT row = (4 + B)*32 + 3
    LD A, B
    ADD A, 4
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 3
    ADD HL, DE
    ; Icon tile = 132 + piece_type (133..139)
    PUSH HL
    LD E, B
    LD D, 0
    LD HL, HAND_ORDER
    ADD HL, DE
    LD A, (HL)
    ADD A, 132
    POP HL
    LD (HL), A
    INC HL
    LD (HL), 159        ; 'x'
    INC HL
    LD A, (TMP_0)
    CP 10
    JR C, .rgd
    LD A, 9
.rgd:
    ADD A, 140          ; '0'..'9'
    LD (HL), A
.rh_gn:
    INC B
    LD A, B
    CP 7
    JR C, .rh_g

    ; Render Sente Hand slots (rows 4..10, cols 26,27,28 = [Icon] 'x' [Count])
    LD B, 0
.rh_s:
    LD E, B
    LD D, 0
    LD HL, HAND_ORDER
    ADD HL, DE
    LD E, (HL)
    LD HL, HAND_SENTE
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .rh_sn
    LD (TMP_0), A
    LD A, B
    ADD A, 4
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 26
    ADD HL, DE
    PUSH HL
    LD E, B
    LD D, 0
    LD HL, HAND_ORDER
    ADD HL, DE
    LD A, (HL)
    ADD A, 125          ; 126..132
    POP HL
    LD (HL), A
    INC HL
    LD (HL), 159        ; 'x'
    INC HL
    LD A, (TMP_0)
    CP 10
    JR C, .rsd
    LD A, 9
.rsd:
    ADD A, 140
    LD (HL), A
.rh_sn:
    INC B
    LD A, B
    CP 7
    JR C, .rh_s

    ; Hand selection arrow '>' if CUR_ZONE == 1
    LD A, (CUR_ZONE)
    OR A
    JR Z, .r_brd
    LD A, (CUR_HSLOT)
    ADD A, 4
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (G_TURN)
    OR A
    LD DE, RAM_PNT + 25
    JR Z, .ha1
    LD DE, RAM_PNT + 2
.ha1:
    ADD HL, DE
    LD (HL), 125        ; '>'

.r_brd:
    LD A, (G_BMODE)
    OR A
    JP NZ, .render_9x9

    ; --- 5x5 MINI-SHOGI BOARD (cols 11..20, rows 3..12, 2x2 tiles/sq) ---
    ; File numbers '5'..'1' on row 1, cols 11,13,15,17,19
    LD HL, RAM_PNT + 1*32 + 11
    LD A, 145           ; '5'
    LD B, 5
.f5_l:
    LD (HL), A
    DEC A
    INC HL
    INC HL
    DJNZ .f5_l
    ; Top & Bottom wooden frames (rows 2 and 13, cols 11..20)
    LD HL, RAM_PNT + 2*32 + 11
    LD B, 10
.tb5a: LD (HL), 121
    INC HL
    DJNZ .tb5a
    LD HL, RAM_PNT + 13*32 + 11
    LD B, 10
.tb5b: LD (HL), 121
    INC HL
    DJNZ .tb5b
    ; Left (col 10) & Right (col 21) frames (rows 3..12)
    LD HL, RAM_PNT + 3*32 + 10
    LD B, 10
.lr5:
    LD (HL), 119
    PUSH HL
    LD DE, 11
    ADD HL, DE
    LD (HL), 120
    POP HL
    LD DE, 32
    ADD HL, DE
    DJNZ .lr5
    ; Rank letters 'A'..'E' on col 22, rows 3,5,7,9,11
    LD HL, RAM_PNT + 3*32 + 22
    LD A, 150           ; 'A'
    LD B, 5
.rk5:
    LD (HL), A
    INC A
    LD DE, 64
    ADD HL, DE
    DJNZ .rk5

    ; Render 5x5 squares (r=0..4, c=0..4)
    LD B, 0             ; r
.r5_r:
    LD C, 0             ; c
.r5_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD (TMP_0), A       ; sq
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .r5_pc
    ; Empty -> check RAM_LEGAL[sq]
    LD H, RAM_LEGAL / 256
    LD A, (HL)
    OR A
    LD A, 0
    JR Z, .r5_pl
    LD A, 4
    JR .r5_pl
.r5_pc:
    LD D, A
    AND $1F
    LD E, A
    LD A, D
    LD D, 0
    LD HL, TBL_5X5_IDX
    ADD HL, DE
    LD E, (HL)          ; 0..9
    SLA E
    SLA E               ; *4
    BIT 5, A
    LD A, E
    JR Z, .r5_s
    ADD A, 48           ; Gote 5x5 bank (48..87)
    JR .r5_pl
.r5_s:
    ADD A, 8            ; Sente 5x5 bank (8..47)
.r5_pl:
    LD (TMP_1), A       ; TL tile ID
    ; PNT addr = RAM_PNT + (3 + r*2)*32 + (11 + c*2)
    LD A, B
    ADD A, A
    ADD A, 3
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    ADD A, A
    ADD A, 11
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (TMP_1)
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A
    INC HL
    INC A
    LD (HL), A

    INC C
    LD A, C
    CP 5
    JR NZ, .r5_c
    INC B
    LD A, B
    CP 5
    JR NZ, .r5_r
    JP .rf_blit

    ; --- 9x9 FULL SHOGI BOARD (cols 11..19, rows 3..11, 1x1 tile/sq) ---
.render_9x9:
    ; File numbers '9'..'1' on row 1, cols 11..19
    LD HL, RAM_PNT + 1*32 + 11
    LD A, 149           ; '9'
    LD B, 9
.f9_l:
    LD (HL), A
    DEC A
    INC HL
    DJNZ .f9_l
    ; Top & Bottom frames (rows 2 & 12, cols 11..19)
    LD HL, RAM_PNT + 2*32 + 11
    LD B, 9
.tb9a: LD (HL), 121
    INC HL
    DJNZ .tb9a
    LD HL, RAM_PNT + 12*32 + 11
    LD B, 9
.tb9b: LD (HL), 121
    INC HL
    DJNZ .tb9b
    ; Left (col 10), Right (col 20) frames + Rank letters 'A'..'I' on col 21
    LD HL, RAM_PNT + 3*32 + 10
    LD A, 150           ; 'A'
    LD B, 9
.lr9:
    LD (HL), 119
    PUSH HL
    LD DE, 10
    ADD HL, DE
    LD (HL), 120
    INC HL
    LD (HL), A
    POP HL
    INC A
    LD DE, 32
    ADD HL, DE
    DJNZ .lr9

    ; Render 9x9 squares (r=0..8, c=0..8)
    LD B, 0
.r9_r:
    LD C, 0
.r9_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .r9_pc
    LD H, RAM_LEGAL / 256
    LD A, (HL)
    OR A
    LD A, 88            ; empty 9x9
    JR Z, .r9_pl
    LD A, 89            ; legal dot 9x9
    JR .r9_pl
.r9_pc:
    LD D, A
    AND $1F
    LD E, A
    LD A, D
    LD D, 0
    LD HL, TBL_9X9_IDX
    ADD HL, DE
    LD E, (HL)          ; 0..13
    BIT 5, A
    LD A, E
    JR Z, .r9_s
    ADD A, 104          ; Gote 9x9 (104..117)
    JR .r9_pl
.r9_s:
    ADD A, 90           ; Sente 9x9 (90..103)
.r9_pl:
    LD (TMP_1), A
    ; PNT addr = RAM_PNT + (3+r)*32 + (11+c)
    LD A, B
    ADD A, 3
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    ADD A, 11
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (TMP_1)
    LD (HL), A

    INC C
    LD A, C
    CP 9
    JR NZ, .r9_c
    INC B
    LD A, B
    CP 9
    JR NZ, .r9_r

.rf_blit:
    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; Build SAT: Adaptive 16x16 (5x5) OR 8x8 (9x9 / Komadai) Cursor + Selected/Last Badge
; ============================================================================
SHG_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JP Z, .sat_lm

    ; Cursor pulse color
    LD A, (V_FRAME)
    AND 16
    LD C, $07           ; Bright Cyan
    JR Z, .sc_z
    LD C, $0F           ; White pulse
.sc_z:
    ; If CUR_ZONE == 1 -> single 8x8 cursor sprite (pat 4) on Komadai icon!
    LD A, (CUR_ZONE)
    OR A
    JR Z, .sc_brd
    LD A, (CUR_HSLOT)
    ADD A, 4
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (HL), A          ; y - 1
    INC HL
    LD A, (G_TURN)
    OR A
    LD A, 26*8
    JR Z, .shx
    LD A, 3*8
.shx:
    LD (HL), A          ; x
    INC HL
    LD (HL), 4          ; 8x8 box cursor
    INC HL
    LD (HL), C
    INC HL
    JP .sat_lm

.sc_brd:
    ; Check if hovering over a legal capture square -> Bright Red ($08)!
    LD A, (CUR_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD B, A
    LD A, (CUR_C)
    OR B
    PUSH HL
    LD L, A
    LD H, RAM_LEGAL / 256
    LD A, (HL)
    OR A
    JR Z, .sc_nm
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .sc_nm
    POP HL
    LD C, $08           ; Bright Red capture reticle!
    JR .sc_sz
.sc_nm:
    POP HL
.sc_sz:
    LD A, (G_BMODE)
    OR A
    JR NZ, .sc_9

    ; 5x5 Mode: 16x16 Cursor (4 sprites 0..3) at x = 88 + c*16, y = 24 + r*16
    LD A, (CUR_C)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 88
    LD D, A
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 24
    LD E, A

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
    JR .sat_lm

.sc_9:
    ; 9x9 Mode: single 8x8 box cursor (pat 4) at x = 88 + c*8, y = 24 + r*8
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 23           ; 24 - 1
    LD (HL), A
    INC HL
    LD A, (CUR_C)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 88
    LD (HL), A
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), C
    INC HL

.sat_lm:
    ; Badge Sprite (pat 5): Selected Board Square (Cyan) OR Last Destination (Red)
    LD A, (SEL_SQ)
    CP $F0
    JR NC, .sat_ld      ; $FF or hand-drop ($F1..$F7) -> show last dst if any
    LD C, $07
    JR .sat_p
.sat_ld:
    LD A, (G_LAST_DST)
    CP $FF
    JR Z, .sat_e
    LD C, $08
.sat_p:
    LD B, A             ; sq = r*16 + c
    LD A, (G_BMODE)
    OR A
    JR NZ, .sp_9
    ; 5x5: y = 24 + r*16, x = 89 + c*16
    LD A, B
    AND $F0             ; r*16
    ADD A, 24
    LD (HL), A          ; y+1 - 1
    INC HL
    LD A, B
    AND $0F
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 89
    LD (HL), A
    INC HL
    LD (HL), 5
    INC HL
    LD (HL), C
    INC HL
    JR .sat_e
.sp_9:
    ; 9x9: y = 24 + r*8, x = 88 + c*8
    LD A, B
    RRCA
    AND $78             ; r*8
    ADD A, 23
    LD (HL), A
    INC HL
    LD A, B
    AND $0F
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 88
    LD (HL), A
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), C
    INC HL

.sat_e:
    LD (HL), $D0
    RET

SHG_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 24
    OTIR
    RET

; Dynamic Move Log: "> SENTE: 5D->5C *CAP* *PRO*!" or "> SENTE: P*3C!"
BUILD_MOVE_LOG:
    LD HL, MSG_MV_S
    LD A, (G_TURN)
    OR A
    JR Z, .bml1
    LD HL, MSG_MV_G
.bml1:
    LD DE, DYN_MSG
    CALL APPEND_STR_DE
    LD A, (G_LAST_SRC)
    CP $F0
    JR NC, .bml_drp
    CALL APPEND_SQ_DE
    LD HL, STR_ARR
    CALL APPEND_STR_DE
    LD A, (G_LAST_DST)
    CALL APPEND_SQ_DE
    JR .bml_fl
.bml_drp:
    AND $07
    DEC A
    LD L, A
    LD H, 0
    LD BC, PC_CHARS
    ADD HL, BC
    LD A, (HL)
    LD (DE), A
    INC DE
    LD A, '*'
    LD (DE), A
    INC DE
    LD A, (G_LAST_DST)
    CALL APPEND_SQ_DE
.bml_fl:
    LD A, (AI_CAP_F)
    OR A
    JR Z, .bml_pr
    LD HL, STR_CAP
    CALL APPEND_STR_DE
.bml_pr:
    LD A, (AI_PROM_F)
    OR A
    JR Z, .bml_e
    LD HL, STR_PROM
    CALL APPEND_STR_DE
.bml_e:
    LD A, '!'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    RET

PC_CHARS: DB "PLNSGBRK"

APPEND_STR_DE:
    LD A, (HL)
    OR A
    RET Z
    LD (DE), A
    INC HL
    INC DE
    JR APPEND_STR_DE

; Append Japanese-Standard Shogi Coordinate (File '5'..'1' or '9'..'1' + Rank 'A'..'I') to DE!
APPEND_SQ_DE:
    LD B, A
    AND $0F             ; c
    LD C, A
    LD A, (G_SIZE)
    SUB C
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F             ; r
    ADD A, 'A'
    LD (DE), A
    INC DE
    RET

; ============================================================================
; Bank 2 HUD
; ============================================================================
HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_MOVE
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_TURN
    LD B, 76
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_STAT
    LD B, 152
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_CUR
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_LAST
    LD B, 76
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_BOARD
    LD B, 152
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    LD HL, RAM_HUD_PGT + 256 + 40
    LD DE, RAM_HUD_PGT + 256 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 104
    LD DE, RAM_HUD_PGT + 256 + 105
    LD BC, 39
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 184
    LD DE, RAM_HUD_PGT + 256 + 185
    LD BC, 55
    LD (HL), 0
    LDIR

    LD HL, RAM_HUD_PGT + 512 + 40
    LD DE, RAM_HUD_PGT + 512 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 104
    LD DE, RAM_HUD_PGT + 512 + 105
    LD BC, 39
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 184
    LD DE, RAM_HUD_PGT + 512 + 185
    LD BC, 55
    LD (HL), 0
    LDIR

    ; Row 1: MOVE, TURN, STAT
    LD A, (G_MOVES)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_STATE)
    CP 2
    JR Z, .ht_go
    LD A, (G_TURN)
    OR A
    JR NZ, .ht_g
    LD HL, STR_T_SNT
    JR .ht_d
.ht_g:
    LD A, (G_MODE)
    OR A
    JR NZ, .ht_g2
    LD HL, STR_T_CPU
    JR .ht_d
.ht_g2:
    LD HL, STR_T_GOT
    JR .ht_d
.ht_go:
    LD HL, STR_T_END
.ht_d:
    LD B, 106
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_STATE)
    CP 2
    LD HL, STR_S_MAT
    JR Z, .hs_d
    LD A, (G_IN_CHK)
    OR A
    LD HL, STR_S_OK
    JR Z, .hs_d
    LD HL, STR_S_CHK
.hs_d:
    LD B, 184
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2: CUR (coord or HAND), LAST, BOARD (5X5 / 9X9 + 1P/2P)
    LD A, (CUR_ZONE)
    OR A
    JR Z, .hc_b
    LD HL, STR_HAND
    JR .hc_d
.hc_b:
    LD A, (CUR_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, CUR_C
    OR (HL)
    LD DE, NUM_STR
    CALL APPEND_SQ_DE
    XOR A
    LD (DE), A
    LD HL, NUM_STR
.hc_d:
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_LAST_DST)
    CP $FF
    JR NZ, .hl_m
    LD HL, STR_DASH
    JR .hl_d
.hl_m:
    LD DE, NUM_STR
    LD A, (G_LAST_SRC)
    CP $F0
    JR NC, .hl_dr
    CALL APPEND_SQ_DE
    LD A, '-'
    LD (DE), A
    INC DE
    JR .hl_d2
.hl_dr:
    AND $07
    DEC A
    LD L, A
    LD H, 0
    LD BC, PC_CHARS
    ADD HL, BC
    LD A, (HL)
    LD (DE), A
    INC DE
    LD A, '*'
    LD (DE), A
    INC DE
.hl_d2:
    LD A, (G_LAST_DST)
    CALL APPEND_SQ_DE
    XOR A
    LD (DE), A
    LD HL, NUM_STR
.hl_d:
    LD B, 106
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_BMODE)
    OR A
    JR NZ, .hb_9
    LD A, (G_MODE)
    OR A
    LD HL, STR_B5_1P
    JR Z, .hb_d
    LD HL, STR_B5_2P
    JR .hb_d
.hb_9:
    LD A, (G_MODE)
    OR A
    LD HL, STR_B9_1P
    JR Z, .hb_d
    LD HL, STR_B9_2P
.hb_d:
    LD B, 184
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 2
    CALL HUD_UPLOAD_ROWS
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_MODE), A
    LD (V_KEY_RST), A
    LD (V_KEY_SIZE), A
    LD (V_KEY_HAND), A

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
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_ACT), A
.nx:
    BIT 0, B            ; Row 5 bit 0 = 'S'
    JR NZ, .nsz
    LD A, 1
    LD (V_KEY_SIZE), A
.nsz:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B            ; Row 4 bit 7 = 'R'
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    BIT 2, B            ; Row 4 bit 2 = 'M'
    JR NZ, .nmd
    LD A, 1
    LD (V_KEY_MODE), A
.nmd:
    LD A, 3
    CALL SNSMAT
    LD B, A
    BIT 5, B            ; Row 3 bit 5 = 'H'
    JR NZ, .nhd
    LD A, 1
    LD (V_KEY_HAND), A
.nhd:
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

SHG_PSG_UPDATE:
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
    ; Wooden Koma snap!
    LD A, 4
    LD E, $54
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $2C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    LD A, 4
    LD E, $1C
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
    RET

HUD_INIT_STATIC:
    LD HL, RAM_HUD_PGT
    LD DE, RAM_HUD_PGT + 1
    LD BC, 2047
    LD (HL), 0
    LDIR
    DI
    LD A, $E1
    LD HL, VRAM_PCT2
    LD BC, 2048
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 8
    LD BC, 16*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 21*8
    LD BC, 10*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $F1
    LD HL, VRAM_PCT2 + 6*256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $FF
    LD C, 0
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 33
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 56
    CALL HUD_DRAW_HLINE
    LD A, $FF
    LD C, 63
    CALL HUD_DRAW_HLINE
    LD HL, STR_TITLE
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_BADGE
    LD B, 174
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_KEY_GUIDE
    LD B, 8
    LD C, 57
    CALL HUD_DRAW_STR
    LD HL, RAM_HUD_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    EI
    RET

HUD_DRAW_HLINE:
    PUSH AF
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    LD B, 32
.hlp:
    LD (HL), A
    LD DE, 8
    ADD HL, DE
    DJNZ .hlp
    RET

HUD_CLEAR_STRIP:
.csr:
    PUSH BC
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD DE, RAM_HUD_PGT + 8
    ADD HL, DE
    LD B, 30
.csc:
    LD (HL), 0
    LD DE, 8
    ADD HL, DE
    DJNZ .csc
    POP BC
    INC C
    DJNZ .csr
    RET

HUD_UPLOAD_ROWS:
    PUSH BC
    PUSH AF
    LD H, A
    LD L, 0
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    ADD A, VRAM_PGT2 / 256
    LD D, A
    LD E, 0
    EX DE, HL
    DI
    CALL VDP_SET_WR
    EX DE, HL
    POP AF
    LD C, VDP_DATA
.ur:
    LD B, 0
    OTIR
    DEC A
    JR NZ, .ur
    EI
    RET

HUD_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL PLOT_SLIM_CHAR
    POP HL
    INC HL
    JR HUD_DRAW_STR

PLOT_SLIM_CHAR:
    SUB 32
    JR NC, .o1
    XOR A
.o1:
    CP 64
    JR C, .o2
    XOR A
.o2:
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
    JR NC, .sd
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD D, 6
.sr:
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
    PUSH HL
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, C
    AND 7
    LD L, A
    LD A, B
    AND $F8
    ADD A, L
    LD L, A
    JR NC, .pn
    INC H
.pn:
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 248
    JR NC, .nr2
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.nr2:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .sr
    POP BC
.sd:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

LOG_PUSH_INSTANT:
    CALL LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD C, 35
    LD B, 20
    CALL HUD_CLEAR_STRIP
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 35
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 42
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 8
    LD C, 49
    CALL HUD_DRAW_STR
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

LOG_PUSH:
    CALL LOG_SHIFT_IN
    LD C, 35
    LD B, 20
    CALL HUD_CLEAR_STRIP
    LD HL, LOG_BUF_0
    LD B, 8
    LD C, 35
    CALL HUD_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 8
    LD C, 42
    CALL HUD_DRAW_STR
    LD A, 4
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 8
    LD (TW_X), A
    RET

LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 52
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 52
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 51
.lsc:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .lsc
    XOR A
    LD (DE), A
    RET

LOG_TICK:
    LD A, (TW_ACTIVE)
    OR A
    RET Z
    LD HL, TW_TMR
    INC (HL)
    LD A, (HL)
    AND 1
    RET NZ
    LD A, (TW_IDX)
    LD E, A
    LD D, 0
    LD HL, LOG_BUF_2
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .twe
    PUSH AF
    LD A, (TW_X)
    LD B, A
    LD (TMP_0), A
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    AND $F8
    CP 248
    JR C, .u16
    LD A, 240
.u16:
    LD D, A
    LD L, A
    LD H, (VRAM_PGT2 / 256) + 6
    DI
    CALL VDP_SET_WR
    LD L, D
    LD H, (RAM_HUD_PGT / 256) + 6
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    POP AF
    CP ' '
    RET Z
    LD A, (SFX_TMR)
    OR A
    RET NZ
    LD A, 6
    CALL PLAY_SFX
    RET
.twe:
    XOR A
    LD (TW_ACTIVE), A
    RET

FMT_DEC3:
    LD B, '0'
.f3h: CP 100
    JR C, .f3t
    SUB 100
    INC B
    JR .f3h
.f3t:
    LD C, '0'
.f3t2: CP 10
    JR C, .f3o
    SUB 10
    INC C
    JR .f3t2
.f3o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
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
    LD A, 6
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

STR_TITLE:     DB "SHOGI 8X8", 0
STR_BADGE:     DB "[TABLETOP #6]", 0
STR_MOVE:      DB "MOVE", 0
STR_TURN:      DB "TURN", 0
STR_STAT:      DB "STAT", 0
STR_CUR:       DB "CUR", 0
STR_LAST:      DB "LAST", 0
STR_BOARD:     DB "TYPE", 0
STR_DASH:      DB "-----", 0
STR_HAND:      DB "HAND", 0
STR_T_SNT:     DB "SENTE", 0
STR_T_GOT:     DB "GOTE", 0
STR_T_CPU:     DB "CPU..", 0
STR_T_END:     DB "FINISH", 0
STR_S_OK:      DB "OK", 0
STR_S_CHK:     DB "CHECK!", 0
STR_S_MAT:     DB "TSUMI!", 0
STR_B5_1P:     DB "5X5 1P", 0
STR_B5_2P:     DB "5X5 2P", 0
STR_B9_1P:     DB "9X9 1P", 0
STR_B9_2P:     DB "9X9 2P", 0
STR_ARR:       DB "->", 0
STR_CAP:       DB " *CAP*", 0
STR_PROM:      DB " *PRO*", 0
STR_KEY_GUIDE: DB "[ARW]MV [SP]PUT [H]DROP [S]5/9 [M]1P/2P [R]RST", 0

MSG_B1:        DB "> SHOGI 8X8 (5X5 KANJI / 9X9 FULL) READY!", 0
MSG_B2:        DB "> [SP] PICK/MOVE, [H] DROP CAPTURED PIECE!", 0
MSG_B3:        DB "> [S] SWITCH 5X5 MINI <-> 9X9 FULL! SENTE 1ST!", 0
MSG_MV_S:      DB "> SENTE: ", 0
MSG_MV_G:      DB "> GOTE: ", 0
MSG_CHK:       DB "> OTE! KING IS IN CHECK!", 0
MSG_MATE_S:    DB "> TSUMI! SENTE WINS! PRESS SPACE FOR NEW.", 0
MSG_MATE_G:    DB "> TSUMI! GOTE WINS! PRESS SPACE FOR NEW.", 0
MSG_RST:       DB "> BOARD RESET! NEW SHOGI MATCH STARTED!", 0
MSG_M1P:       DB "> MODE: 1P (SENTE) VS CPU (GOTE)!", 0
MSG_M2P:       DB "> MODE: 2P LOCAL VERSUS MATCH!", 0
MSG_S5:        DB "> BOARD: 5X5 MINI-SHOGI (16X16 KANJI KOMA)!", 0
MSG_S9:        DB "> BOARD: 9X9 FULL SHOGI (8X8 CLASSIC)!", 0

    ORG $6400
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6600
DATA_SGT:
    INCBIN "build/shogi_assets/shogi_sgt.bin"
    ORG $6800
DATA_PGT:
    INCBIN "build/shogi_assets/shogi_pgt.bin"
    ORG $6D00
DATA_PCT:
    INCBIN "build/shogi_assets/shogi_pct.bin"
"""
    assert bad in s
    return s.replace(bad, good)

def build_shogi():
    src = make_shogi_z80_full()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_shogi.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_shogi.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_shogi.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_shogi()
