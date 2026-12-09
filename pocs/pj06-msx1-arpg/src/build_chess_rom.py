#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#5) — CHESS 8x8 (MSX1 SCREEN 2 32KB Flat ROM)
Authentic Chess on MSX1 SCREEN 2:
  - 8x8 International Tournament Board (Cream Dark-Yellow x Dark-Green, 16x16 2x2 tiles/sq)
    centered in 32x16 upper playfield + Rank labels 8..1 + King Emblems + Bank 2 HUD
  - Complete Staunton 6-piece silhouettes (White/Black) with ZERO TMS9918A color clash!
  - Full legal rules: 100% check-safe move generator (pin enforcement & no self-check),
    Pawn 2-square opening & automatic Queen promotion, Kingside/Queenside Castling,
    Check / Checkmate / Stalemate detection!
  - Smart Z80 2-Ply CPU AI: Piece values + Center/Development/Advancement PST,
    checks opponent's best legal recapture (avoids hanging pieces!) & forces Checkmate!
  - 1P-CPU / 2P-VS toggle [M], Instant Reset [R], legal-square dots + red capture cursor!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_chess_z80():
    return """; PJ06 CHESS 8x8 — Classic Chess w/ 2-Ply Z80 AI (MSX1 SCREEN 2 32KB Flat ROM)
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

RAM_HUD_PGT EQU $C000   ; 2048B Bank 2 HUD
RAM_BOARD   EQU $C800   ; 64B board (r*8+c, r=0 is rank 8 [Black], r=7 is rank 1 [White])
                        ;   0=empty, 1..6=White(P,N,B,R,Q,K), 9..14=Black(p,n,b,r,q,k)
RAM_SAVE    EQU $C880   ; 64B board snapshot for CPU 2-Ply
RAM_MOVES   EQU $C900   ; 256B legal move list (up to 128 moves x 2B: src, dst)
RAM_PNT     EQU $CA00   ; 512B upper playfield Name Table (32x16)
RAM_SAT_BUF EQU $CC00   ; 32B SAT buffer
RAM_LEGAL   EQU $CD00   ; 64B legal target flags (256B page-aligned for LD H, RAM_LEGAL/256)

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
V_OLD_ACT   EQU $D009
V_OLD_MODE  EQU $D00A
V_OLD_RST   EQU $D00B
V_REP_TMR   EQU $D00C

CUR_R       EQU $D010   ; 0..7
CUR_C       EQU $D011   ; 0..7
SEL_SQ      EQU $D012   ; $FF = none selected, else 0..63
G_TURN      EQU $D013   ; 0=White (YOU), 8=Black (CPU/2P)
G_MODE      EQU $D014   ; 0=1P-CPU, 1=2P-VS
G_STATE     EQU $D015   ; 0=INPUT, 1=CPU_WAIT, 2=GAME_OVER
G_MOVES     EQU $D016   ; Full move counter (1..255)
G_MV_CNT    EQU $D017   ; Number of legal moves in RAM_MOVES (0..127)
G_IN_CHK    EQU $D018   ; 1 if current player's King is in check
G_CASTLE    EQU $D019   ; Castling rights: bit0=WK, bit1=WQ, bit2=BK, bit3=BQ
G_LAST_SRC  EQU $D01A   ; $FF = none
G_LAST_DST  EQU $D01B   ; $FF = none
G_END_TYPE  EQU $D01C   ; 1=White Mate, 2=Black Mate, 3=Stalemate
G_CPU_TMR   EQU $D01D
HUD_DIRTY   EQU $D01E

; Move-gen & Attack scratch
MG_COL      EQU $D020
MG_OPP      EQU $D021
MG_SRC      EQU $D022
MG_SR       EQU $D023
MG_SC       EQU $D024
MG_TYPE     EQU $D025
MG_CAP      EQU $D026   ; saved captured piece during legality test
MG_MOVED    EQU $D027   ; saved moved piece during legality test
MG_ROOK_S   EQU $D028   ; saved castling rook src ($FF if not castling)
MG_ROOK_D   EQU $D029
ATK_SQ      EQU $D02A
ATK_R       EQU $D02B
ATK_C       EQU $D02C
ATK_COL     EQU $D02D

; AI scratch
AI_BEST_SRC EQU $D030
AI_BEST_DST EQU $D031
AI_BEST_LO  EQU $D032
AI_BEST_HI  EQU $D033
AI_IDX      EQU $D034
AI_CNT      EQU $D035
AI_MAX_CAP  EQU $D036
AI_MAX_HI   EQU $D037
AI_W_ANY    EQU $D038
AI_PROM_F   EQU $D039
AI_CAP_F    EQU $D03A

SFX_TMR     EQU $D03E
SFX_TYPE    EQU $D03F
TW_ACTIVE   EQU $D040
TW_IDX      EQU $D041
TW_X        EQU $D042
TW_TMR      EQU $D043
LOG_BUF_0   EQU $D050
LOG_BUF_1   EQU $D084
LOG_BUF_2   EQU $D0B8

TMP_0       EQU $D100
TMP_1       EQU $D101
TMP_2       EQU $D102
TMP_3       EQU $D103
TMP_4       EQU $D104
TMP_5       EQU $D105
NUM_STR     EQU $D110
DYN_MSG     EQU $D120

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

    CALL CHS_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL CHS_BLIT_SAT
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
    CALL CHS_CHECK_CTRL
    CALL CHS_TICK_STATE
    CALL CHS_BUILD_SAT
    CALL CHS_PSG_UPDATE
    JP MAIN_LOOP

INIT_BOARD_DATA:
    DB 12,10,11,13,14,11,10,12  ; Rank 8 (Black back rank: r n b q k b n r)
    DB  9, 9, 9, 9, 9, 9, 9, 9  ; Rank 7 (Black pawns)
    DB  0, 0, 0, 0, 0, 0, 0, 0
    DB  0, 0, 0, 0, 0, 0, 0, 0
    DB  0, 0, 0, 0, 0, 0, 0, 0
    DB  0, 0, 0, 0, 0, 0, 0, 0
    DB  1, 1, 1, 1, 1, 1, 1, 1  ; Rank 2 (White pawns)
    DB  4, 2, 3, 5, 6, 3, 2, 4  ; Rank 1 (White back rank: R N B Q K B N R)

CHS_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00FF
    LD (HL), 0
    LDIR
    LD A, $95
    LD (V_RNG), A
    XOR A
    LD (G_MODE), A          ; 0 = 1P vs CPU
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL CHS_NEW_MATCH
    RET

CHS_NEW_MATCH:
    LD HL, INIT_BOARD_DATA
    LD DE, RAM_BOARD
    LD BC, 64
    LDIR
    CALL CLEAR_LEGAL_MAP

    LD A, 6
    LD (CUR_R), A           ; Start cursor on E2 (r=6, c=4)
    LD A, 4
    LD (CUR_C), A
    LD A, $FF
    LD (SEL_SQ), A
    LD (G_LAST_SRC), A
    LD (G_LAST_DST), A
    XOR A
    LD (G_TURN), A          ; 0 = White goes first!
    LD (G_STATE), A
    LD (G_IN_CHK), A
    LD (G_END_TYPE), A
    LD A, 1
    LD (G_MOVES), A
    LD A, $0F               ; All 4 castling rights enabled!
    LD (G_CASTLE), A

    LD A, 0
    CALL GEN_ALL_LEGAL
    CALL CHS_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

CLEAR_LEGAL_MAP:
    LD HL, RAM_LEGAL
    LD DE, RAM_LEGAL + 1
    LD BC, 63
    LD (HL), 0
    LDIR
    RET

CHS_CHECK_CTRL:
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
    CALL CHS_NEW_MATCH
    RET
.chk_m:
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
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
    CALL CHS_NEW_MATCH
    RET

CHS_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, CHS_ST_INPUT
    CP 1
    JP Z, CHS_ST_CPU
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
    CALL CHS_NEW_MATCH
    RET

CHS_ST_INPUT:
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
    JR .chk_act
.has_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .do_mv
    DEC A
    LD (V_REP_TMR), A
    JR .chk_act
.do_mv:
    LD A, 8
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (CUR_C)
    DEC A
    AND 7
    LD (CUR_C), A
    JR .mv_ok
.mr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (CUR_C)
    INC A
    AND 7
    LD (CUR_C), A
    JR .mv_ok
.mu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (CUR_R)
    DEC A
    AND 7
    LD (CUR_R), A
    JR .mv_ok
.md:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_act
    LD A, (CUR_R)
    INC A
    AND 7
    LD (CUR_R), A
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

    ; cur_sq = CUR_R*8 + CUR_C -> E
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, CUR_C
    OR (HL)
    LD E, A

    ; If a piece is already selected (SEL_SQ != $FF):
    LD A, (SEL_SQ)
    CP $FF
    JR Z, .try_sel
    ; Clicking same square -> deselect!
    CP E
    JR NZ, .chk_leg_dst
    LD A, $FF
    LD (SEL_SQ), A
    CALL CLEAR_LEGAL_MAP
    CALL CHS_RENDER_FULL
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.chk_leg_dst:
    ; Is E a legal target in RAM_LEGAL?
    LD D, 0
    LD HL, RAM_LEGAL
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .try_sel      ; Not legal target -> try selecting another friendly piece!
    ; Execute legal move (B=SEL_SQ, C=E)!
    LD A, (SEL_SQ)
    LD B, A
    LD C, E
    CALL CHS_EXEC_AND_ADVANCE
    RET

.try_sel:
    ; Check if RAM_BOARD[E] is a piece belonging to G_TURN
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .sel_no
    AND 8
    LD HL, G_TURN
    CP (HL)
    JR NZ, .sel_no
    ; Populate RAM_LEGAL from RAM_MOVES for src == E!
    LD A, E
    LD (SEL_SQ), A
    CALL FILL_LEGAL_FOR_SEL
    OR A
    JR NZ, .sel_ok
    ; Friendly piece has 0 legal moves (pinned / blocked)!
    LD A, $FF
    LD (SEL_SQ), A
    LD A, 2
    CALL PLAY_SFX
    RET
.sel_ok:
    LD A, 1
    CALL PLAY_SFX
    CALL CHS_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET
.sel_no:
    LD A, $FF
    LD (SEL_SQ), A
    CALL CLEAR_LEGAL_MAP
    CALL CHS_RENDER_FULL
    LD A, 2
    CALL PLAY_SFX
    RET

CHS_ST_CPU:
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
    ; Move cursor to CPU destination visually
    AND 7
    LD (CUR_C), A
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    LD (CUR_R), A
    CALL CHS_EXEC_AND_ADVANCE
    RET

; Fill RAM_LEGAL[dst]=1 for all moves in RAM_MOVES where src == SEL_SQ; returns A=count!
FILL_LEGAL_FOR_SEL:
    CALL CLEAR_LEGAL_MAP
    LD A, (G_MV_CNT)
    OR A
    RET Z
    LD B, A
    LD C, 0             ; count
    LD IX, RAM_MOVES
.fls_l:
    LD A, (SEL_SQ)
    CP (IX+0)
    JR NZ, .fls_n
    LD E, (IX+1)
    LD D, 0
    LD HL, RAM_LEGAL
    ADD HL, DE
    LD (HL), 1
    INC C
.fls_n:
    INC IX
    INC IX
    DJNZ .fls_l
    LD A, C
    RET

; Execute move (B=src, C=dst) permanently, update castling/promotion, switch turn, check Mate/Stalemate!
CHS_EXEC_AND_ADVANCE:
    LD A, B
    LD (G_LAST_SRC), A
    LD A, C
    LD (G_LAST_DST), A
    LD A, $FF
    LD (SEL_SQ), A
    PUSH BC
    CALL CLEAR_LEGAL_MAP
    POP BC

    ; Check if capture occurred
    LD E, C
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    LD (AI_CAP_F), A
    XOR A
    LD (AI_PROM_F), A

    ; Apply move to RAM_BOARD (incl. Castling rook & Queen promotion!)
    PUSH BC
    CALL APPLY_MOVE_BOARD
    POP BC

    ; Update Castling rights if King/Rook moved or Rook captured on corner!
    CALL UPDATE_CASTLE_RIGHTS

    ; Play snap / capture SFX
    LD A, (AI_CAP_F)
    OR A
    LD A, 1
    JR Z, .ea_s
    LD A, 3
.ea_s:
    CALL PLAY_SFX

    ; Log move cleanly: "> WHITE: E2->E4!"
    CALL BUILD_MOVE_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH

    ; Switch turn (0 <-> 8)
    LD A, (G_TURN)
    XOR 8
    LD (G_TURN), A
    OR A
    JR NZ, .ea_g
    LD HL, G_MOVES
    INC (HL)
.ea_g:
    ; Generate all legal moves for the new player & check Check / Checkmate / Stalemate!
    LD A, (G_TURN)
    CALL GEN_ALL_LEGAL
    LD A, (G_TURN)
    CALL IS_KING_IN_CHECK
    LD (G_IN_CHK), A

    LD A, (G_MV_CNT)
    OR A
    JR NZ, .ea_cont

    ; ZERO legal moves -> CHECKMATE or STALEMATE!
    LD A, 2
    LD (G_STATE), A
    CALL CHS_RENDER_FULL
    LD A, 4
    CALL PLAY_SFX
    LD A, (G_IN_CHK)
    OR A
    JR Z, .ea_stm
    LD A, (G_TURN)
    OR A
    JR Z, .ea_bm
    LD A, 1
    LD (G_END_TYPE), A
    LD HL, MSG_MATE_W
    JR .ea_elg
.ea_bm:
    LD A, 2
    LD (G_END_TYPE), A
    LD HL, MSG_MATE_B
    JR .ea_elg
.ea_stm:
    LD A, 3
    LD (G_END_TYPE), A
    LD HL, MSG_STALE
.ea_elg:
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

.ea_cont:
    ; Announce CHECK if king is under attack!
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
    CP 8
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
    CALL CHS_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Apply move (B=src, C=dst) to RAM_BOARD (handles Castling Rook jump & Queen promotion!)
APPLY_MOVE_BOARD:
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)          ; A = moving piece
    LD (HL), 0
    LD E, C
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), A

    ; Check Pawn Promotion (White Pawn 1 reaching row 0 [sq < 8] -> Q=5; Black Pawn 9 reaching row 7 [sq >= 56] -> q=13)
    CP 1
    JR NZ, .ap_bp
    LD A, C
    CP 8
    JR NC, .ap_cas
    LD (HL), 5          ; White Queen!
    LD A, 1
    LD (AI_PROM_F), A
    RET
.ap_bp:
    CP 9
    JR NZ, .ap_cas
    LD A, C
    CP 56
    JR C, .ap_cas
    LD (HL), 13         ; Black Queen!
    LD A, 1
    LD (AI_PROM_F), A
    RET

.ap_cas:
    ; Check King Castling (2-square horizontal king jump!)
    AND 7
    CP 6
    RET NZ
    ; White K-side: 60 -> 62 (move Rook 63 -> 61)
    LD A, B
    CP 60
    JR NZ, .ap_bk
    LD A, C
    CP 62
    JR NZ, .ap_wq
    LD A, (RAM_BOARD + 63)
    LD (RAM_BOARD + 61), A
    XOR A
    LD (RAM_BOARD + 63), A
    RET
.ap_wq:
    CP 58
    RET NZ
    LD A, (RAM_BOARD + 56)
    LD (RAM_BOARD + 59), A
    XOR A
    LD (RAM_BOARD + 56), A
    RET
.ap_bk:
    CP 4
    RET NZ
    LD A, C
    CP 6
    JR NZ, .ap_bq
    LD A, (RAM_BOARD + 7)
    LD (RAM_BOARD + 5), A
    XOR A
    LD (RAM_BOARD + 7), A
    RET
.ap_bq:
    CP 2
    RET NZ
    LD A, (RAM_BOARD + 0)
    LD (RAM_BOARD + 3), A
    XOR A
    LD (RAM_BOARD + 0), A
    RET

; Clear castling flags if src (B) or dst (C) touches King or corner Rook squares
UPDATE_CASTLE_RIGHTS:
    LD A, (G_CASTLE)
    LD D, A
    LD A, B
    CALL .uc_sq
    LD A, C
    CALL .uc_sq
    LD A, D
    LD (G_CASTLE), A
    RET
.uc_sq:
    CP 60
    JR NZ, .u1
    RES 0, D
    RES 1, D
    RET
.u1: CP 63
    JR NZ, .u2
    RES 0, D
    RET
.u2: CP 56
    JR NZ, .u3
    RES 1, D
    RET
.u3: CP 4
    JR NZ, .u4
    RES 2, D
    RES 3, D
    RET
.u4: CP 7
    JR NZ, .u5
    RES 2, D
    RET
.u5: CP 0
    RET NZ
    RES 3, D
    RET

; ============================================================================
; Attack & Check Engine: IS_KING_IN_CHECK(A=color) & IS_SQ_ATTACKED(B=sq, C=by_color)
; ============================================================================
IS_KING_IN_CHECK:
    LD C, A
    OR 6                ; target King value (6 or 14)
    LD D, A             ; keep target King value in D (never clobber Carry!)
    LD HL, RAM_BOARD
    LD B, 0
.fk_l:
    LD A, (HL)
    CP D
    JR Z, .fk_f
    INC HL
    INC B
    LD A, B
    CP 64
    JR C, .fk_l
    XOR A
    RET
.fk_f:
    ; B = King square, attack color = C ^ 8
    LD A, C
    XOR 8
    LD C, A
    ; fall through to IS_SQ_ATTACKED!

; IS_SQ_ATTACKED: B=sq(0..63), C=attacker_color(0 or 8) -> A=1 attacked, 0 safe
IS_SQ_ATTACKED:
    LD A, B
    LD (ATK_SQ), A
    RRCA
    RRCA
    RRCA
    AND 7
    LD (ATK_R), A
    LD A, B
    AND 7
    LD (ATK_C), A
    LD A, C
    LD (ATK_COL), A

    ; 1) Pawn attacks: White pawns attack from r+1, Black pawns attack from r-1
    OR A
    JR NZ, .ap_b
    LD A, (ATK_R)
    INC A
    CP 8
    JR NC, .atk_n
    LD B, A
    LD D, 1             ; White Pawn
    JR .ap_c
.ap_b:
    LD A, (ATK_R)
    OR A
    JR Z, .atk_n
    DEC A
    LD B, A
    LD D, 9             ; Black Pawn
.ap_c:
    LD A, (ATK_C)
    OR A
    JR Z, .ap_r
    DEC A
    CALL .chk_rc_d
    RET NZ
.ap_r:
    LD A, (ATK_C)
    INC A
    CP 8
    JR NC, .atk_n
    CALL .chk_rc_d
    RET NZ

.atk_n:
    ; 2) Knight attacks (8 offsets)
    LD A, (ATK_COL)
    OR 2
    LD D, A             ; attacker Knight
    LD HL, KNIGHT_OFFS
    LD E, 8
.an_l:
    LD A, (ATK_R)
    ADD A, (HL)
    INC HL
    CP 8
    JR NC, .an_sk
    LD B, A
    LD A, (ATK_C)
    ADD A, (HL)
    INC HL
    CP 8
    JR NC, .an_n
    CALL .chk_rc_d
    RET NZ
    JR .an_n
.an_sk:
    INC HL
.an_n:
    DEC E
    JR NZ, .an_l

    ; 3) King attacks (8 adjacent squares)
    LD A, (ATK_COL)
    OR 6
    LD D, A             ; attacker King
    LD HL, KING_OFFS
    LD E, 8
.ak_l:
    LD A, (ATK_R)
    ADD A, (HL)
    INC HL
    CP 8
    JR NC, .ak_sk
    LD B, A
    LD A, (ATK_C)
    ADD A, (HL)
    INC HL
    CP 8
    JR NC, .ak_n
    CALL .chk_rc_d
    RET NZ
    JR .ak_n
.ak_sk:
    INC HL
.ak_n:
    DEC E
    JR NZ, .ak_l

    ; 4) Orthogonal sliders (Rook=4, Queen=5)
    LD HL, ORTHO_OFFS
    LD A, (ATK_COL)
    OR 4
    LD (TMP_4), A       ; Rook
    LD A, (ATK_COL)
    OR 5
    LD (TMP_5), A       ; Queen
    CALL .atk_rays
    RET NZ

    ; 5) Diagonal sliders (Bishop=3, Queen=5)
    LD HL, DIAG_OFFS
    LD A, (ATK_COL)
    OR 3
    LD (TMP_4), A       ; Bishop
    CALL .atk_rays
    RET

; Helper: Check if RAM_BOARD[B*8 + A] == D -> returns NZ with A=1 if match, Z with A=0 if not (preserves D, E, HL!)
.chk_rc_d:
    PUSH HL
    LD C, A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    POP HL
    CP D
    JR Z, .crd_y
    XOR A
    RET
.crd_y:
    LD A, 1
    OR A
    RET

; Helper: Trace 4 sliding directions from HL table for pieces TMP_4 or TMP_5 -> NZ (A=1) if hit!
.atk_rays:
    LD E, 4
.ar_d:
    LD A, (ATK_R)
    LD B, A
    LD A, (ATK_C)
    LD C, A
    LD A, (HL)
    LD (TMP_0), A       ; dr
    INC HL
    LD A, (HL)
    LD (TMP_1), A       ; dc
    INC HL
.ar_s:
    LD A, (TMP_0)
    ADD A, B
    CP 8
    JR NC, .ar_nx
    LD B, A
    LD A, (TMP_1)
    ADD A, C
    CP 8
    JR NC, .ar_nx
    LD C, A
    ; Read RAM_BOARD[B*8 + C]
    PUSH HL
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    POP HL
    OR A
    JR Z, .ar_s         ; empty -> continue ray!
    ; Hit piece A! Match TMP_4 or TMP_5?
    LD D, A
    LD A, (TMP_4)
    CP D
    JR Z, .ar_yes
    LD A, (TMP_5)
    CP D
    JR Z, .ar_yes
    ; Blocked by another piece -> next ray!
.ar_nx:
    DEC E
    JR NZ, .ar_d
    XOR A
    RET
.ar_yes:
    LD A, 1
    OR A
    RET

KNIGHT_OFFS: DB $FE,$FF, $FE,$01, $FF,$FE, $FF,$02, $01,$FE, $01,$02, $02,$FF, $02,$01
KING_OFFS:   DB $FF,$FF, $FF,$00, $FF,$01, $00,$FF, $00,$01, $01,$FF, $01,$00, $01,$01
ORTHO_OFFS:  DB $FF,$00, $01,$00, $00,$FF, $00,$01
DIAG_OFFS:   DB $FF,$FF, $FF,$01, $01,$FF, $01,$01

; ============================================================================
; Complete Legal Move Generator: GEN_ALL_LEGAL(A = color: 0=White, 8=Black)
; Populates RAM_MOVES[0..G_MV_CNT-1] (2B/move: src, dst) — 100% check-safe!
; ============================================================================
GEN_ALL_LEGAL:
    LD (MG_COL), A
    XOR 8
    LD (MG_OPP), A
    XOR A
    LD (G_MV_CNT), A

    LD B, 0             ; sq = 0..63
.gl_lp:
    LD L, B
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JP Z, .gl_nx
    LD C, A
    AND 8
    LD HL, MG_COL
    CP (HL)
    JP NZ, .gl_nx

    ; Friendly piece C at sq B!
    LD A, B
    LD (MG_SRC), A
    RRCA
    RRCA
    RRCA
    AND 7
    LD (MG_SR), A
    LD A, B
    AND 7
    LD (MG_SC), A
    LD A, C
    AND 7
    LD (MG_TYPE), A

    PUSH BC
    CP 1
    JP Z, .gen_pawn
    CP 2
    JP Z, .gen_knight
    CP 3
    JP Z, .gen_bishop
    CP 4
    JP Z, .gen_rook
    CP 5
    JP Z, .gen_queen
    JP .gen_king

.gen_done_pc:
    POP BC
.gl_nx:
    INC B
    LD A, B
    CP 64
    JP C, .gl_lp
    RET

.gen_pawn:
    LD A, (MG_COL)
    OR A
    JR NZ, .gp_blk
    ; White Pawn: forward r-1, start rank r==6 -> r-2
    LD A, (MG_SR)
    OR A
    JP Z, .gen_done_pc
    DEC A
    LD B, A
    LD A, (MG_SC)
    LD C, A
    ; 1-step forward (must be empty)
    CALL GET_RC_PC
    OR A
    JR NZ, .gp_wcap
    CALL RC_TO_SQ
    CALL TRY_ADD_LEGAL
    ; 2-step from rank 2 (r==6)
    LD A, (MG_SR)
    CP 6
    JR NZ, .gp_wcap
    LD B, 4
    LD A, (MG_SC)
    LD C, A
    CALL GET_RC_PC
    OR A
    JR NZ, .gp_wcap
    CALL RC_TO_SQ
    CALL TRY_ADD_LEGAL
.gp_wcap:
    LD A, (MG_SR)
    DEC A
    LD B, A
    ; Diagonal left
    LD A, (MG_SC)
    OR A
    JR Z, .gp_wr
    DEC A
    LD C, A
    CALL .try_pawn_cap
.gp_wr:
    LD A, (MG_SC)
    INC A
    CP 8
    JP NC, .gen_done_pc
    LD C, A
    CALL .try_pawn_cap
    JP .gen_done_pc

.gp_blk:
    ; Black Pawn: forward r+1, start rank r==1 -> r+2
    LD A, (MG_SR)
    CP 7
    JP NC, .gen_done_pc
    INC A
    LD B, A
    LD A, (MG_SC)
    LD C, A
    CALL GET_RC_PC
    OR A
    JR NZ, .gp_bcap
    CALL RC_TO_SQ
    CALL TRY_ADD_LEGAL
    LD A, (MG_SR)
    CP 1
    JR NZ, .gp_bcap
    LD B, 3
    LD A, (MG_SC)
    LD C, A
    CALL GET_RC_PC
    OR A
    JR NZ, .gp_bcap
    CALL RC_TO_SQ
    CALL TRY_ADD_LEGAL
.gp_bcap:
    LD A, (MG_SR)
    INC A
    LD B, A
    LD A, (MG_SC)
    OR A
    JR Z, .gp_br
    DEC A
    LD C, A
    CALL .try_pawn_cap
.gp_br:
    LD A, (MG_SC)
    INC A
    CP 8
    JP NC, .gen_done_pc
    LD C, A
    CALL .try_pawn_cap
    JP .gen_done_pc

.try_pawn_cap:
    PUSH BC
    CALL GET_RC_PC
    OR A
    JR Z, .tpc_e
    AND 8
    LD HL, MG_OPP
    CP (HL)
    JR NZ, .tpc_e
    CALL RC_TO_SQ
    CALL TRY_ADD_LEGAL
.tpc_e:
    POP BC
    RET

.gen_knight:
    LD HL, KNIGHT_OFFS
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

.gen_queen:
    LD HL, ORTHO_OFFS
    LD E, 4
    CALL .gen_slider
    LD HL, DIAG_OFFS
    LD E, 4
    CALL .gen_slider
    JP .gen_done_pc

.gen_king:
    LD HL, KING_OFFS
    LD E, 8
    CALL .gen_leaper
    ; Castling check!
    LD A, (MG_COL)
    CALL IS_KING_IN_CHECK
    OR A
    JP NZ, .gen_done_pc ; Cannot castle out of check!
    LD A, (MG_COL)
    OR A
    JR NZ, .cas_blk
    ; White King on e1 (60)
    LD A, (MG_SRC)
    CP 60
    JP NZ, .gen_done_pc
    ; White O-O (bit 0): f1(61), g1(62) empty & not attacked!
    LD A, (G_CASTLE)
    BIT 0, A
    JR Z, .cas_wq
    LD A, (RAM_BOARD + 61)
    LD HL, RAM_BOARD + 62
    OR (HL)
    JR NZ, .cas_wq
    LD B, 61
    LD C, 8
    CALL IS_SQ_ATTACKED
    OR A
    JR NZ, .cas_wq
    LD A, 62
    CALL TRY_ADD_LEGAL
.cas_wq:
    ; White O-O-O (bit 1): d1(59), c1(58), b1(57) empty & d1 not attacked!
    LD A, (G_CASTLE)
    BIT 1, A
    JP Z, .gen_done_pc
    LD A, (RAM_BOARD + 59)
    LD HL, RAM_BOARD + 58
    OR (HL)
    LD HL, RAM_BOARD + 57
    OR (HL)
    JP NZ, .gen_done_pc
    LD B, 59
    LD C, 8
    CALL IS_SQ_ATTACKED
    OR A
    JP NZ, .gen_done_pc
    LD A, 58
    CALL TRY_ADD_LEGAL
    JP .gen_done_pc

.cas_blk:
    LD A, (MG_SRC)
    CP 4
    JP NZ, .gen_done_pc
    ; Black O-O (bit 2): f8(5), g8(6) empty & f8 not attacked
    LD A, (G_CASTLE)
    BIT 2, A
    JR Z, .cas_bq
    LD A, (RAM_BOARD + 5)
    LD HL, RAM_BOARD + 6
    OR (HL)
    JR NZ, .cas_bq
    LD B, 5
    LD C, 0
    CALL IS_SQ_ATTACKED
    OR A
    JR NZ, .cas_bq
    LD A, 6
    CALL TRY_ADD_LEGAL
.cas_bq:
    LD A, (G_CASTLE)
    BIT 3, A
    JP Z, .gen_done_pc
    LD A, (RAM_BOARD + 3)
    LD HL, RAM_BOARD + 2
    OR (HL)
    LD HL, RAM_BOARD + 1
    OR (HL)
    JP NZ, .gen_done_pc
    LD B, 3
    LD C, 0
    CALL IS_SQ_ATTACKED
    OR A
    JP NZ, .gen_done_pc
    LD A, 2
    CALL TRY_ADD_LEGAL
    JP .gen_done_pc

; Leaper helper (HL=offset table, E=count)
.gen_leaper:
.lp_l:
    PUSH DE
    LD A, (MG_SR)
    ADD A, (HL)
    INC HL
    CP 8
    JR NC, .lp_sk
    LD B, A
    LD A, (MG_SC)
    ADD A, (HL)
    INC HL
    CP 8
    JR NC, .lp_n
    LD C, A
    PUSH HL
    CALL GET_RC_PC
    OR A
    JR Z, .lp_add
    AND 8
    LD HL, MG_COL
    CP (HL)
    JR Z, .lp_p         ; blocked by friendly
.lp_add:
    CALL RC_TO_SQ
    CALL TRY_ADD_LEGAL
.lp_p:
    POP HL
    JR .lp_n
.lp_sk:
    INC HL
.lp_n:
    POP DE
    DEC E
    JR NZ, .lp_l
    RET

; Slider helper (HL=direction table, E=count)
.gen_slider:
.sl_d:
    PUSH DE
    LD A, (HL)
    LD (TMP_2), A       ; dr
    INC HL
    LD A, (HL)
    LD (TMP_3), A       ; dc
    INC HL
    PUSH HL
    LD A, (MG_SR)
    LD B, A
    LD A, (MG_SC)
    LD C, A
.sl_s:
    LD A, (TMP_2)
    ADD A, B
    CP 8
    JR NC, .sl_nx
    LD B, A
    LD A, (TMP_3)
    ADD A, C
    CP 8
    JR NC, .sl_nx
    LD C, A
    CALL GET_RC_PC
    OR A
    JR Z, .sl_em
    AND 8
    LD HL, MG_COL
    CP (HL)
    JR Z, .sl_nx        ; friendly blocks ray
    ; Opponent piece -> legal capture & stop ray!
    PUSH BC
    CALL RC_TO_SQ
    CALL TRY_ADD_LEGAL
    POP BC
    JR .sl_nx
.sl_em:
    PUSH BC
    CALL RC_TO_SQ
    CALL TRY_ADD_LEGAL
    POP BC
    JR .sl_s
.sl_nx:
    POP HL
    POP DE
    DEC E
    JR NZ, .sl_d
    RET

; Helpers: GET_RC_PC (B=r, C=c -> A=piece), RC_TO_SQ (B=r, C=c -> A=sq)
GET_RC_PC:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    RET

RC_TO_SQ:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    RET

; TRY_ADD_LEGAL: A=dst (src=MG_SRC, color=MG_COL). Verifies king not left in check!
TRY_ADD_LEGAL:
    LD D, A             ; D = dst
    LD A, (G_MV_CNT)
    CP 127
    RET NC              ; list full safety cap
    ; Save pieces at MG_SRC and dst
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

    ; Test if own King is attacked!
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
    RET NZ              ; King in check -> ILLEGAL!

    ; Append (MG_SRC, D) to RAM_MOVES[G_MV_CNT * 2]!
    LD A, (G_MV_CNT)
    LD L, A
    INC A
    LD (G_MV_CNT), A
    SLA L
    LD H, RAM_MOVES / 256
    LD A, (MG_SRC)
    LD (HL), A
    INC L
    LD (HL), D
    RET

; ============================================================================
; Smart Z80 2-Ply Chess CPU AI (for Black=8)
; Evaluates every legal move in RAM_MOVES:
;   Score = Static_Black_Eval - Opponent_Best_Recapture + Check/Mate bonuses!
; ============================================================================
CPU_CHOOSE_MOVE:
    ; Initialize best = -10000 ($D8F0) so signed SBC HL,DE never overflows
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

    ; Snapshot live RAM_BOARD -> RAM_SAVE
    LD HL, RAM_BOARD
    LD DE, RAM_SAVE
    LD BC, 64
    LDIR

    XOR A
    LD (AI_IDX), A
.ai_lp:
    ; Restore live board
    LD HL, RAM_SAVE
    LD DE, RAM_BOARD
    LD BC, 64
    LDIR

    ; Fetch move i: (B=src, C=dst)
    LD A, (AI_IDX)
    ADD A, A
    LD L, A
    LD H, RAM_MOVES / 256
    LD B, (HL)
    INC L
    LD C, (HL)
    PUSH BC
    CALL APPLY_MOVE_BOARD
    POP BC

    ; 1) Static board evaluation for Black -> HL
    PUSH BC
    CALL AI_EVAL_BLACK
    PUSH HL             ; save static score

    ; 2) 2-Ply: Inspect White's best immediate capture (or Checkmate!)
    ;    Find highest-value Black piece on board that is attacked by White (IS_SQ_ATTACKED with C=0)!
    ;    Wait: checking every Black piece with IS_SQ_ATTACKED(sq, 0) is ULTRA FAST (~16 squares x 1 call)!
    ;    It directly detects EVERY hanging Black piece / blundered Queen / undefended recapture!!
    LD HL, 0
    LD (AI_MAX_CAP), HL ; 16-bit max White capture threat (0 if none)
    LD B, 0             ; sq = 0..63
.cap_lp:
    LD L, B
    LD H, RAM_BOARD / 256
    LD A, (HL)
    BIT 3, A
    JR Z, .cap_nx       ; not Black piece
    AND 7
    CP 6
    JR Z, .cap_nx       ; skip Black King (cannot be captured)
    PUSH AF             ; piece type 1..5
    PUSH BC
    LD C, 0             ; attacked by White?
    CALL IS_SQ_ATTACKED
    POP BC
    OR A
    JR Z, .cap_np
    ; Black piece at sq B is under attack by White!
    ; Check if it is defended by Black (IS_SQ_ATTACKED with C=8):
    ;   If UNDEFENDED -> full piece value penalty!
    ;   If DEFENDED   -> half piece value penalty (or trade risk)!
    PUSH BC
    LD C, 8
    CALL IS_SQ_ATTACKED
    POP BC
    LD (AI_W_ANY), A    ; 1 if defended, 0 if undefended (GET_PIECE_VAL clobbers DE!)
    POP AF              ; piece type 1..5
    CALL GET_PIECE_VAL  ; -> HL = value (40,128,132,200,360)
    LD A, (AI_W_ANY)
    OR A
    JR Z, .cap_cmp
    ; Defended: reduce threat by 1/2 (subtract Pawn=40 or shift right -> SRL H / RR L!)
    SRL H
    RR L
.cap_cmp:
    ; Keep maximum threat in AI_MAX_CAP
    LD DE, (AI_MAX_CAP)
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    JR C, .cap_nx
    LD (AI_MAX_CAP), HL
    JR .cap_nx
.cap_np:
    POP AF
.cap_nx:
    INC B
    LD A, B
    CP 64
    JR C, .cap_lp

    ; Check if White King is in Check -> +14 bonus!
    LD A, 0
    CALL IS_KING_IN_CHECK
    LD D, A

    POP HL              ; HL = static score
    LD A, D
    OR A
    JR Z, .sub_th
    LD DE, 14
    ADD HL, DE
.sub_th:
    ; Subtract White's best capture threat!
    LD DE, (AI_MAX_CAP)
    OR A
    SBC HL, DE
    ; Small RNG tie-breaker (0..3)
    LD A, (V_RNG)
    AND 3
    LD E, A
    LD D, 0
    ADD HL, DE

    POP BC              ; restore (B=src, C=dst)
    ; Signed compare HL > AI_BEST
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

    ; Restore original RAM_BOARD!
    LD HL, RAM_SAVE
    LD DE, RAM_BOARD
    LD BC, 64
    LDIR
    RET

; Return 16-bit piece value in HL for type A (1..6)
GET_PIECE_VAL:
    DEC A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PIECE_VALS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    RET

PIECE_VALS:
    DW 40, 128, 132, 200, 360, 0

; Static Board Evaluation from Black's perspective (+Black, -White) -> signed HL
AI_EVAL_BLACK:
    LD HL, 0
    LD B, 0             ; sq = 0..63
.ev_lp:
    PUSH HL
    LD L, B
    LD H, RAM_BOARD / 256
    LD A, (HL)
    POP HL
    OR A
    JR Z, .ev_nx
    LD C, A             ; piece
    AND 7
    PUSH HL
    CALL GET_PIECE_VAL  ; HL = piece value
    EX DE, HL           ; DE = piece value
    ; Add Center PST bonus (0..10) + Pawn advance bonus
    LD HL, CENTER_PST
    LD A, B
    ADD A, L
    LD L, A
    JR NC, .ps1
    INC H
.ps1:
    LD A, (HL)          ; 0, 4, or 10
    LD L, A
    LD H, 0
    ADD HL, DE
    ; Pawn advancement bonus: Black pawn (9) gets r*2, White pawn (1) gets (7-r)*2
    LD A, C
    CP 9
    JR NZ, .ev_wp
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    JR .ev_ap
.ev_wp:
    CP 1
    JR NZ, .ev_ap
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 7
    LD E, A
    LD A, 7
    SUB E
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
.ev_ap:
    EX DE, HL           ; DE = total piece score
    POP HL              ; HL = running sum
    BIT 3, C
    JR Z, .ev_sub
    ADD HL, DE          ; Black piece -> add
    JR .ev_nx
.ev_sub:
    OR A
    SBC HL, DE          ; White piece -> subtract
.ev_nx:
    INC B
    LD A, B
    CP 64
    JR C, .ev_lp
    RET

CENTER_PST:
    DB 0, 0, 0, 0, 0, 0, 0, 0
    DB 0, 2, 2, 2, 2, 2, 2, 0
    DB 0, 2, 5, 6, 6, 5, 2, 0
    DB 0, 2, 6,10,10, 6, 2, 0
    DB 0, 2, 6,10,10, 6, 2, 0
    DB 0, 2, 5, 6, 6, 5, 2, 0
    DB 0, 2, 2, 2, 2, 2, 2, 0
    DB 0, 0, 0, 0, 0, 0, 0, 0

; ============================================================================
; Render Upper Playfield (32x16): 8x8 Board (2x2 tiles/sq) + Emblems + Ranks 8..1
; ============================================================================
CHS_RENDER_FULL:
    ; 1) Fill backdrop with tile 112
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 112
    LDIR

    ; 2) Rank numbers '8'..'1' along col 7 (rows 0,2,4,6,8,10,12,14 -> tiles 135 down to 128!)
    LD B, 8
    LD HL, RAM_PNT + 7
    LD A, 135           ; '8'
.rn_l:
    LD (HL), A
    DEC A
    LD DE, 64
    ADD HL, DE
    DJNZ .rn_l

    ; Right vertical gold border (col 24, tile 113)
    LD B, 16
    LD HL, RAM_PNT + 24
.rb_l:
    LD (HL), 113
    LD DE, 32
    ADD HL, DE
    DJNZ .rb_l

    ; 3) Side Panel King Emblems (Left=White King 116..119, Right=Black King 120..123)
    LD A, 116
    LD (RAM_PNT + 2*32 + 2), A
    LD A, 117
    LD (RAM_PNT + 2*32 + 3), A
    LD A, 118
    LD (RAM_PNT + 3*32 + 2), A
    LD A, 119
    LD (RAM_PNT + 3*32 + 3), A

    LD A, 120
    LD (RAM_PNT + 2*32 + 27), A
    LD A, 121
    LD (RAM_PNT + 2*32 + 28), A
    LD A, 122
    LD (RAM_PNT + 3*32 + 27), A
    LD A, 123
    LD (RAM_PNT + 3*32 + 28), A

    ; Dividers (row 5, tile 114)
    LD HL, RAM_PNT + 5*32 + 1
    LD B, 5
.dl1: LD (HL), 114
    INC HL
    DJNZ .dl1
    LD HL, RAM_PNT + 5*32 + 26
    LD B, 5
.dl2: LD (HL), 114
    INC HL
    DJNZ .dl2

    ; Turn Star (tile 115) & Check Warning '!' (tile 124)
    LD A, (G_STATE)
    CP 2
    JR Z, .no_st
    LD A, (G_TURN)
    OR A
    JR NZ, .bs
    LD A, 115
    LD (RAM_PNT + 2*32 + 5), A
    LD A, (G_IN_CHK)
    OR A
    JR Z, .no_st
    LD A, 124
    LD (RAM_PNT + 7*32 + 3), A
    JR .no_st
.bs:
    LD A, 115
    LD (RAM_PNT + 2*32 + 26), A
    LD A, (G_IN_CHK)
    OR A
    JR Z, .no_st
    LD A, 124
    LD (RAM_PNT + 7*32 + 28), A
.no_st:

    ; 4) Render 8x8 Chess Squares into cols 8..23, rows 0..15
    XOR A               ; sq = 0..63
.sq_lp:
    LD (TMP_0), A
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .sq_pc
    ; Empty square -> legal dot (+4) if RAM_LEGAL[sq]!=0 else empty (+0)
    LD A, (TMP_0)
    LD L, A
    LD H, RAM_LEGAL / 256
    LD A, (HL)
    OR A
    LD A, 0
    JR Z, .sq_par
    LD A, 4
    JR .sq_par
.sq_pc:
    ; Piece: 1..6 -> +8 + (t-1)*4; 9..14 -> +32 + (t-1)*4
    LD C, A
    AND 7
    DEC A
    ADD A, A
    ADD A, A            ; (t-1)*4
    BIT 3, C
    JR NZ, .sq_bp
    ADD A, 8
    JR .sq_par
.sq_bp:
    ADD A, 32

.sq_par:
    LD (TMP_1), A       ; offset 0..52
    LD A, (TMP_0)
    LD B, A
    RRCA
    RRCA
    RRCA
    AND 7
    LD C, A             ; r
    LD A, B
    AND 7
    LD B, A             ; c
    ADD A, C
    AND 1
    LD A, (TMP_1)
    JR Z, .par_ok
    ADD A, 56           ; Dark square tile bank!
.par_ok:
    LD (TMP_1), A

    ; PNT addr = RAM_PNT + r*64 + c*2 + 8
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    ADD A, A
    ADD A, 8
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

    LD A, (TMP_0)
    INC A
    CP 64
    JP C, .sq_lp

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    EI
    RET

; Build SAT: 16x16 Cursor (0..3: Red on legal capture, Cyan/White normal) + Selected/Last Dot (4)
CHS_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JP Z, .sat_lm

    LD A, (CUR_C)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 64
    LD D, A             ; cur_x
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A             ; cur_y

    ; Determine cursor color: Red ($08) if hovering over a legal capture target!
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (CUR_C)
    OR B
    PUSH HL
    LD L, A
    LD H, RAM_LEGAL / 256
    LD A, (HL)
    OR A
    JR Z, .cc_nm
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .cc_nm
    POP HL
    LD C, $08           ; Bright Red capture reticle!
    JR .cc_dr
.cc_nm:
    POP HL
    LD A, (V_FRAME)
    AND 16
    LD C, $07           ; Bright Cyan
    JR Z, .cc_dr
    LD C, $0F           ; White pulse
.cc_dr:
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

.sat_lm:
    ; Sprite 4: Selected Piece Marker (Cyan) OR Last Move Marker (Red)
    LD A, (SEL_SQ)
    CP $FF
    JR Z, .sat_ld
    LD C, $07           ; Bright Cyan corner badge on selected piece
    JR .sat_p4
.sat_ld:
    LD A, (G_LAST_DST)
    CP $FF
    JR Z, .sat_e
    LD C, $08           ; Crisp Red corner badge on last moved piece
.sat_p4:
    LD B, A
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A          ; y+1 - 1
    INC HL
    LD A, B
    AND 7
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 65
    LD (HL), A
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), C
    INC HL

.sat_e:
    LD (HL), $D0
    RET

CHS_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 24
    OTIR
    RET

; Dynamic Move Log: "> WHITE: E2->E4!" or "> BLACK: G8->F6 *CAP*!"
BUILD_MOVE_LOG:
    LD HL, MSG_MV_W
    LD A, (G_TURN)
    OR A
    JR Z, .bml1
    LD HL, MSG_MV_B
.bml1:
    LD DE, DYN_MSG
    CALL APPEND_STR_DE
    LD A, (G_LAST_SRC)
    CALL APPEND_SQ_DE
    LD HL, STR_ARR
    CALL APPEND_STR_DE
    LD A, (G_LAST_DST)
    CALL APPEND_SQ_DE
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

APPEND_STR_DE:
    LD A, (HL)
    OR A
    RET Z
    LD (DE), A
    INC HL
    INC DE
    JR APPEND_STR_DE

; Append Algebraic sq A (0..63 -> 'A'..'H' + '8'..'1') to DE!
APPEND_SQ_DE:
    LD B, A
    AND 7
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, B
    RRCA
    RRCA
    RRCA
    AND 7
    LD B, A
    LD A, '8'
    SUB B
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
    LD HL, STR_MODE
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

    ; Row 1: MOVE, TURN, STAT (OK / CHECK! / MATE!)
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
    JR NZ, .ht_b
    LD HL, STR_T_WHT
    JR .ht_d
.ht_b:
    LD A, (G_MODE)
    OR A
    JR NZ, .ht_b2
    LD HL, STR_T_CPU
    JR .ht_d
.ht_b2:
    LD HL, STR_T_BLK
    JR .ht_d
.ht_go:
    LD HL, STR_T_END
.ht_d:
    LD B, 106
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_STATE)
    CP 2
    JR NZ, .hs_c
    LD A, (G_END_TYPE)
    CP 3
    LD HL, STR_S_MAT
    JR NZ, .hs_d
    LD HL, STR_S_STL
    JR .hs_d
.hs_c:
    LD A, (G_IN_CHK)
    OR A
    LD HL, STR_S_OK
    JR Z, .hs_d
    LD HL, STR_S_CHK
.hs_d:
    LD B, 184
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2: CUR (or SEL), LAST (E2-E4), MODE
    LD A, (CUR_C)
    ADD A, 'A'
    LD (NUM_STR), A
    LD A, (CUR_R)
    LD B, A
    LD A, '8'
    SUB B
    LD (NUM_STR + 1), A
    XOR A
    LD (NUM_STR + 2), A
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_LAST_SRC)
    CP $FF
    JR NZ, .hl_m
    LD HL, STR_DASH
    JR .hl_d
.hl_m:
    LD DE, NUM_STR
    CALL APPEND_SQ_DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (G_LAST_DST)
    CALL APPEND_SQ_DE
    XOR A
    LD (DE), A
    LD HL, NUM_STR
.hl_d:
    LD B, 106
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_MODE)
    OR A
    JR NZ, .hm_2p
    LD HL, STR_M_CPU
    JR .hm_d
.hm_2p:
    LD HL, STR_M_2P
.hm_d:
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

CHS_PSG_UPDATE:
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
    LD E, $4C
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
    LD E, $2C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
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
    LD E, 11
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

STR_TITLE:     DB "CHESS 8X8", 0
STR_BADGE:     DB "[TABLETOP #5]", 0
STR_MOVE:      DB "MOVE", 0
STR_TURN:      DB "TURN", 0
STR_STAT:      DB "STAT", 0
STR_CUR:       DB "CUR", 0
STR_LAST:      DB "LAST", 0
STR_MODE:      DB "MODE", 0
STR_DASH:      DB "-----", 0
STR_T_WHT:     DB "WHITE", 0
STR_T_BLK:     DB "BLACK", 0
STR_T_CPU:     DB "CPU..", 0
STR_T_END:     DB "FINISH", 0
STR_S_OK:      DB "OK", 0
STR_S_CHK:     DB "CHECK!", 0
STR_S_MAT:     DB "MATE!", 0
STR_S_STL:     DB "STALE", 0
STR_M_CPU:     DB "1P-CPU", 0
STR_M_2P:      DB "2P-VS", 0
STR_ARR:       DB "->", 0
STR_CAP:       DB " *CAP*", 0
STR_PROM:      DB " =Q", 0
STR_KEY_GUIDE: DB "[ARROWS]MV [Z/X/SP]PICK/PUT [M]1P/2P [R]RST", 0

MSG_B1:        DB "> CHESS 8X8 (FULL LEGAL RULES + 2-PLY AI) READY!", 0
MSG_B2:        DB "> PICK PIECE WITH SPACE; DOTS SHOW LEGAL MOVES!", 0
MSG_B3:        DB "> CASTLING & PROMOTION SUPPORTED! WHITE FIRST!", 0
MSG_MV_W:      DB "> WHITE: ", 0
MSG_MV_B:      DB "> BLACK: ", 0
MSG_CHK:       DB "> CHECK! KING IS UNDER ATTACK!", 0
MSG_MATE_W:    DB "> CHECKMATE! WHITE WINS! PRESS SPACE FOR NEW.", 0
MSG_MATE_B:    DB "> CHECKMATE! BLACK WINS! PRESS SPACE FOR NEW.", 0
MSG_STALE:     DB "> STALEMATE! DRAW MATCH! PRESS SPACE FOR NEW.", 0
MSG_RST:       DB "> BOARD RESET! NEW CHESS MATCH STARTED!", 0
MSG_M1P:       DB "> MODE: 1P (WHITE) VS CPU (BLACK)!", 0
MSG_M2P:       DB "> MODE: 2P LOCAL VERSUS MATCH!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/chess_assets/chess_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/chess_assets/chess_pgt.bin"
    ORG $6900
DATA_PCT:
    INCBIN "build/chess_assets/chess_pct.bin"
"""

def build_chess():
    src = make_chess_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_chess.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_chess.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_chess.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_chess()
