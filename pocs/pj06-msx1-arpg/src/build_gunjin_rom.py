#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#13) — GUNJIN SHOGI / STRATEGO (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Authentic Tactical Hidden-Rank Fog-of-War Board Game on MSX1 (32KB Flat ROM):
  - 6x8 Battlefield split by a Central River with Twin Bridges (Cols B & E) and dual North/South HQ Bases!
  - 16-Piece Asymmetric Army per side rendered in crisp 16x16 (2x2 tile) armored military plaques:
      GEN(9) > COL(8) > PLN(7, flies over river!) > MAJ(6) > CPT(5) > LT(4) > ENG(3, defuses mines!) > SPY(1, kills GEN!)
      + Immovable MINE (x3) & FLAG (x1) — ZERO TMS9918A color clash!
  - True Fog-of-War: Enemy units stay hidden behind Crimson '?' armor until surviving combat (then flip face-up!)
    and reveal completely at Game Over.
  - Flexible Pre-Battle Deployment: Smart default formation ready to launch with [A], OR freely swap pieces
    with [SPACE] / randomize formation with [S]!
  - Fair Tactical CPU Commander AI: Respects Fog-of-War (uses exact ranks only against revealed player pieces,
    probes unknown units with scouts/mid-ranks, pushes bridges & hunts Player HQ!).
  - High-Density 60-Column Proportional Slim Font (DATA_FONT_SLIM) for HUD, Rank Hierarchy, Special Rules,
    Live Battlefield Intel, Detailed Combat Report & Hovered Unit Inspector!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_gunjin_z80():
    return """; PJ06 #9-13 GUNJIN SHOGI / STRATEGO — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

; Board cell encoding (64B, sq = r*8 + c, r=0..7, c=0..5):
;   0       = empty
;   bits0..3 = unit type 1..10:
;              1=FLAG, 2=MINE, 3=SPY(1), 4=ENG(3), 5=LT(4),
;              6=CPT(5), 7=MAJ(6), 8=PLN(7), 9=COL(8), 10=GEN(9)
;   bit 4 ($10) = owner (0=Player Blue, 1=CPU Red)
;   bit 6 ($40) = revealed in combat
RAM_BOARD   EQU $C000   ; 64B Board state
RAM_SHUF    EQU $C080   ; 16B Shuffle scratch buffer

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
V_KEY_U     EQU $D005
V_KEY_D     EQU $D006
V_KEY_ACT   EQU $D007
V_KEY_AUTO  EQU $D008   ; A key (Launch Battle / Auto)
V_KEY_SHUF  EQU $D009   ; S key (Shuffle Deploy Formation)
V_KEY_RST   EQU $D00A   ; R key (New Battle)
V_OLD_ACT   EQU $D00B
V_OLD_AUTO  EQU $D00C
V_OLD_SHUF  EQU $D00D
V_OLD_RST   EQU $D00E
V_REP_TMR   EQU $D00F

; Game State: 0=DEPLOY, 1=PLAYER_TURN, 2=CPU_WAIT, 3=GAME_OVER
G_STATE     EQU $D010
G_CUR_R     EQU $D011   ; 0..7
G_CUR_C     EQU $D012   ; 0..5
G_SEL_SQ    EQU $D013   ; $FF=none, else r*8+c
G_TURN      EQU $D014   ; Turn counter (1..255)
G_P_ALIVE   EQU $D015   ; Player living pieces (0..16)
G_C_ALIVE   EQU $D016   ; CPU living pieces (0..16)
G_C_REV     EQU $D017   ; CPU currently revealed living pieces
G_WIN_SIDE  EQU $D018   ; 0=none, 1=Player Win, 2=CPU Win
G_CPU_TMR   EQU $D019   ; CPU think delay frames
G_LOG_CODE  EQU $D01A   ; 0..11 Combat/Event log type
G_LOG_ATK   EQU $D01B   ; Unit type 1..10
G_LOG_DEF   EQU $D01C   ; Unit type 1..10
G_LOG_SQ    EQU $D01D   ; Destination square (r*8+c)

; Move/AI Scratch
AI_BEST_SC  EQU $D020
AI_BEST_FR  EQU $D021
AI_BEST_TO  EQU $D022
AI_CUR_FR   EQU $D023
AI_CUR_TO   EQU $D024
MV_FR       EQU $D025
MV_TO       EQU $D026
TMP_0       EQU $D028
TMP_1       EQU $D029
TMP_2       EQU $D02A
TMP_3       EQU $D02B
TMP_4       EQU $D02C
TMP_5       EQU $D02D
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

    ; Upload 120 Gunjin Shogi BG tiles (960B) to Bank 0, 1, 2 (tiles 128..255 FREE in ALL 3 banks!)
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

    LD A, $6B
    LD (V_RNG), A
    LD A, $D5
    LD (V_RNG2), A

    CALL GJ_INIT_STATIC_SLIM
    CALL GJ_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL GJ_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL GJ_CHECK_SYS_KEYS
    CALL GJ_TICK_STATE
    CALL GJ_BUILD_SAT
    CALL GJ_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; Pre-render Static 60-Col Slim Font Sidebar (Rank Chart, Rules) & Control Guide
; ============================================================================
GJ_INIT_STATIC_SLIM:
    ; Bank 0 Right Sidebar (15 tiles = 120B each, rows 2..7 -> tiles 128..217)
    LD HL, STR_SB_R0
    LD DE, VRAM_PGT0 + 128*8
    LD BC, 120
    LD A, $B1               ; Yellow: RANK HIERARCHY:
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_R1
    LD DE, VRAM_PGT0 + 143*8
    LD BC, 120
    LD A, $F1               ; White: 9 GEN > 8 COL > 7 PLN*
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_R2
    LD DE, VRAM_PGT0 + 158*8
    LD BC, 120
    LD A, $F1               ; White: 6 MAJ > 5 CPT > 4 LT
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_R3
    LD DE, VRAM_PGT0 + 173*8
    LD BC, 120
    LD A, $71               ; Cyan: 3 ENG > 1 SPY > FLAG
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_R4
    LD DE, VRAM_PGT0 + 188*8
    LD BC, 120
    LD A, $B1               ; Yellow: SPECIAL RULES:
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_R5
    LD DE, VRAM_PGT0 + 203*8
    LD BC, 120
    LD A, $31               ; Green: *PLN FLIES OVER RIVER
    CALL SLIM_PUT_LABEL

    ; Bank 1 Right Sidebar Static Rules (rows 8..11 -> tiles 128..187)
    LD HL, STR_SB_R6
    LD DE, VRAM_PGT1 + 128*8
    LD BC, 120
    LD A, $31               ; Green: ENG(3) DEFUSES MINE!
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_R7
    LD DE, VRAM_PGT1 + 143*8
    LD BC, 120
    LD A, $31               ; Green: SPY(1) BEATS GEN(9)!
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_R8
    LD DE, VRAM_PGT1 + 158*8
    LD BC, 120
    LD A, $91               ; Light Red: MINE DESTROYS ATTACKER
    CALL SLIM_PUT_LABEL
    LD HL, STR_SB_R9
    LD DE, VRAM_PGT1 + 173*8
    LD BC, 120
    LD A, $B1               ; Yellow: BATTLEFIELD INTEL:
    CALL SLIM_PUT_LABEL

    ; Bank 2 Row 23 (tiles 224..255): Static Controls Guide
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    RET

SLIM_PUT_LABEL:
    PUSH AF
    PUSH BC
    PUSH DE
    PUSH HL
    CALL SLIM_CLEAR_ROW
    POP HL
    LD B, 2
    CALL SLIM_DRAW_STR
    POP DE
    POP BC
    POP AF
    JP SLIM_UPLOAD_N

; ============================================================================
; New Battle & Smart Formation Generator (16 Pieces per Side, Protected Flag & HQ!)
; ============================================================================
; 12 mobile ranks to shuffle into front/flank slots:
;   GEN(10), COL(9), PLN(8), MAJ(7)x2, CPT(6)x2, LT(5)x2, ENG(4)x2, SPY(3)
MOBILE_ROSTER:
    DB 10, 9, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3

; 12 Tactical Front/Mid Slots for Player (r=4..7, avoiding HQ (7,2)/(7,3) & back-row Flag/Mine guard slots)
; Specifically:
;   Back defense: Flag at one of (7,0),(7,1),(7,4),(7,5); Mines at 2 HQ-front squares (6,2),(6,3) + 1 next to Flag!
;   Wait: let's define 2 clean defensive presets (Flag Left vs Flag Right) + full shuffle of 12 mobile ranks + 1 extra mine!
P_SLOTS_LEFT:
    ; Flag=(7,0), Mines=(7,1),(6,0),(6,2), then 12 mobile slots across rows 4..6 & (7,4),(7,5):
    DB 7*8+0, 7*8+1, 6*8+0, 6*8+2
    DB 4*8+1, 4*8+4, 4*8+2, 4*8+3, 4*8+0, 4*8+5, 5*8+1, 5*8+4, 5*8+2, 5*8+3, 6*8+3, 6*8+4
P_SLOTS_RIGHT:
    ; Flag=(7,5), Mines=(7,4),(6,5),(6,3), then 12 mobile slots:
    DB 7*8+5, 7*8+4, 6*8+5, 6*8+3
    DB 4*8+1, 4*8+4, 4*8+2, 4*8+3, 4*8+0, 4*8+5, 5*8+1, 5*8+4, 5*8+2, 5*8+3, 6*8+2, 6*8+1

C_SLOTS_LEFT:
    ; CPU Flag=(0,0), Mines=(0,1),(1,0),(1,2), then 12 mobile slots across rows 1..3:
    DB 0*8+0, 0*8+1, 1*8+0, 1*8+2
    DB 3*8+1, 3*8+4, 3*8+2, 3*8+3, 3*8+0, 3*8+5, 2*8+1, 2*8+4, 2*8+2, 2*8+3, 1*8+3, 1*8+4
C_SLOTS_RIGHT:
    ; CPU Flag=(0,5), Mines=(0,4),(1,5),(1,3), then 12 mobile slots:
    DB 0*8+5, 0*8+4, 1*8+5, 1*8+3
    DB 3*8+1, 3*8+4, 3*8+2, 3*8+3, 3*8+0, 3*8+5, 2*8+1, 2*8+4, 2*8+2, 2*8+3, 1*8+2, 1*8+1

GJ_NEW_GAME:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 63
    LD (HL), 0
    LDIR

    XOR A
    LD (G_STATE), A         ; 0 = DEPLOY
    LD (G_WIN_SIDE), A
    LD (G_LOG_CODE), A
    LD (G_C_REV), A
    LD A, 1
    LD (G_TURN), A
    LD A, 16
    LD (G_P_ALIVE), A
    LD (G_C_ALIVE), A
    LD A, 4
    LD (G_CUR_R), A
    LD A, 1
    LD (G_CUR_C), A
    LD A, $FF
    LD (G_SEL_SQ), A

    ; Deploy CPU Army (owner bit $10) & Player Army (owner bit $00)
    CALL DEPLOY_CPU_ARMY
    CALL DEPLOY_PLAYER_ARMY
    CALL GJ_COUNT_UNITS
    CALL GJ_RENDER_FULL
    RET

; Fisher-Yates shuffle 12 mobile units in RAM_SHUF[0..11]
SHUFFLE_12_MOBILE:
    LD HL, MOBILE_ROSTER
    LD DE, RAM_SHUF
    LD BC, 12
    LDIR
    LD B, 11                ; i = 11 down to 1
.sf_l:
    CALL NEXT_RNG
    LD C, B
    INC C                   ; mod (i+1)
.sf_m:
    CP C
    JR C, .sf_mo
    SUB C
    JR .sf_m
.sf_mo:
    ; Swap RAM_SHUF[B] and RAM_SHUF[A]
    LD E, A
    LD D, 0
    LD HL, RAM_SHUF
    ADD HL, DE              ; HL = &RAM_SHUF[j]
    LD D, (HL)
    PUSH HL
    LD E, B
    LD H, 0
    LD L, E
    LD DE, RAM_SHUF
    ADD HL, DE              ; HL = &RAM_SHUF[i]
    LD A, (HL)              ; old [i]
    LD E, A
    POP HL                  ; &RAM_SHUF[j]
    LD A, (HL)              ; old [j]
    LD (HL), E              ; [j] = old [i]
    PUSH AF
    LD E, B
    LD D, 0
    LD HL, RAM_SHUF
    ADD HL, DE
    POP AF
    LD (HL), A              ; [i] = old [j]
    DJNZ .sf_l
    RET

; Clear Player half (r=4..7) and place fresh shuffled Player formation!
DEPLOY_PLAYER_ARMY:
    LD HL, RAM_BOARD + 4*8
    LD DE, RAM_BOARD + 4*8 + 1
    LD BC, 31
    LD (HL), 0
    LDIR
    CALL SHUFFLE_12_MOBILE
    CALL NEXT_RNG
    AND 1
    LD HL, P_SLOTS_LEFT
    JR Z, .dp_go
    LD HL, P_SLOTS_RIGHT
.dp_go:
    LD C, $00               ; Player owner mask
    JP PLACE_ARMY_FROM_HL

DEPLOY_CPU_ARMY:
    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 31
    LD (HL), 0
    LDIR
    CALL SHUFFLE_12_MOBILE
    CALL NEXT_RNG
    AND 1
    LD HL, C_SLOTS_LEFT
    JR Z, .dc_go
    LD HL, C_SLOTS_RIGHT
.dc_go:
    LD C, $10               ; CPU owner mask
    ; Fall through to PLACE_ARMY_FROM_HL!

; Place Flag + 3 Mines + 12 shuffled mobile units using slot table HL and owner mask C!
PLACE_ARMY_FROM_HL:
    ; Slot 0 = FLAG (1 | C)
    LD E, (HL)
    INC HL
    LD D, 0
    PUSH HL
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, 1
    OR C
    LD (HL), A
    POP HL

    ; Slots 1..3 = 3x MINE (2 | C)
    LD B, 3
.pm_l:
    LD E, (HL)
    INC HL
    LD D, 0
    PUSH HL
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, 2
    OR C
    LD (HL), A
    POP HL
    DJNZ .pm_l

    ; Slots 4..15 = 12 shuffled units from RAM_SHUF[0..11]
    LD IX, RAM_SHUF
    LD B, 12
.pu_l:
    LD E, (HL)
    INC HL
    LD D, 0
    PUSH HL
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (IX+0)
    INC IX
    OR C
    LD (HL), A
    POP HL
    DJNZ .pu_l
    RET

; Recount living Player pieces, living CPU pieces, and Revealed CPU pieces!
GJ_COUNT_UNITS:
    XOR A
    LD (G_P_ALIVE), A
    LD (G_C_ALIVE), A
    LD (G_C_REV), A
    LD B, 0                 ; r = 0..7
.cu_r:
    LD C, 0                 ; c = 0..5
.cu_c:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .cu_n
    BIT 4, A
    JR NZ, .cu_cpu
    LD HL, G_P_ALIVE
    INC (HL)
    JR .cu_n
.cu_cpu:
    LD HL, G_C_ALIVE
    INC (HL)
    BIT 6, A
    JR Z, .cu_n
    LD HL, G_C_REV
    INC (HL)
.cu_n:
    INC C
    LD A, C
    CP 6
    JR C, .cu_c
    INC B
    LD A, B
    CP 8
    JR C, .cu_r
    RET

; ============================================================================
; Controls & Game State Machine
; ============================================================================
GJ_CHECK_SYS_KEYS:
    ; [R] New Battle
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
    CALL GJ_NEW_GAME
    RET

GJ_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, GJ_ST_DEPLOY
    CP 1
    JP Z, GJ_ST_PLAYER
    CP 2
    JP Z, GJ_ST_CPU
    ; State 3: GAME_OVER -> SPACE starts new battle!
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
    CALL GJ_NEW_GAME
    RET

; Shared 6x8 Cursor Navigation -> A=1 if moved
MOVE_CURSOR_6X8:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .mc_d
    XOR A
    LD (V_REP_TMR), A
    RET
.mc_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .mc_go
    DEC A
    LD (V_REP_TMR), A
    XOR A
    RET
.mc_go:
    LD A, 7
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mc_r
    LD A, (G_CUR_C)
    OR A
    JR NZ, .ml1
    LD A, 6
.ml1:
    DEC A
    LD (G_CUR_C), A
    JR .mc_ok
.mc_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mc_u
    LD A, (G_CUR_C)
    INC A
    CP 6
    JR C, .mr1
    XOR A
.mr1:
    LD (G_CUR_C), A
    JR .mc_ok
.mc_u:
    LD A, (V_KEY_U)
    OR A
    JR Z, .mc_dn
    LD A, (G_CUR_R)
    OR A
    JR NZ, .mu1
    LD A, 8
.mu1:
    DEC A
    LD (G_CUR_R), A
    JR .mc_ok
.mc_dn:
    LD A, (G_CUR_R)
    INC A
    CP 8
    JR C, .md1
    XOR A
.md1:
    LD (G_CUR_R), A
.mc_ok:
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    RET

; State 0: DEPLOY (Swap units in South half r=4..7, [S] Shuffle, [A] Start Battle!)
GJ_ST_DEPLOY:
    ; [A] Launch Battle immediately!
    LD A, (V_KEY_AUTO)
    LD B, A
    LD A, (V_OLD_AUTO)
    LD C, A
    LD A, B
    LD (V_OLD_AUTO), A
    OR A
    JR Z, .dp_shuf
    LD A, C
    OR A
    JR NZ, .dp_shuf
    LD A, 1
    LD (G_STATE), A
    LD (G_LOG_CODE), A
    LD A, $FF
    LD (G_SEL_SQ), A
    LD A, 3
    CALL PLAY_SFX
    CALL GJ_RENDER_FULL
    RET

.dp_shuf:
    ; [S] Shuffle Player Formation!
    LD A, (V_KEY_SHUF)
    LD B, A
    LD A, (V_OLD_SHUF)
    LD C, A
    LD A, B
    LD (V_OLD_SHUF), A
    OR A
    JR Z, .dp_mv
    LD A, C
    OR A
    JR NZ, .dp_mv
    LD A, $FF
    LD (G_SEL_SQ), A
    CALL DEPLOY_PLAYER_ARMY
    LD A, 1
    CALL PLAY_SFX
    CALL GJ_RENDER_FULL
    RET

.dp_mv:
    CALL MOVE_CURSOR_6X8
    OR A
    JR Z, .dp_act
    ; Keep cursor in Player territory r=4..7 during DEPLOY!
    LD A, (G_CUR_R)
    CP 4
    JR NC, .dp_cl
    LD A, 4
    LD (G_CUR_R), A
.dp_cl:
    CALL RENDER_BOTTOM_INSPECTOR
    CALL UPDATE_PREVIEW_TILE

.dp_act:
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

    ; Compute cursor sq = r*8 + c (disallow swapping onto Player HQ squares (7,2)/(7,3) so HQ stays open!)
    LD A, (G_CUR_R)
    CP 7
    JR NZ, .dp_noh
    LD A, (G_CUR_C)
    CP 2
    JR Z, .dp_bad
    CP 3
    JR Z, .dp_bad
.dp_noh:
    LD A, (G_CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, G_CUR_C
    OR (HL)
    LD B, A                 ; B = cur_sq
    LD A, (G_SEL_SQ)
    CP $FF
    JR NZ, .dp_swap
    ; Select piece at B (must be non-empty)
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .dp_bad
    LD A, B
    LD (G_SEL_SQ), A
    LD A, 1
    CALL PLAY_SFX
    CALL GJ_RENDER_FULL
    RET
.dp_swap:
    ; Swap RAM_BOARD[G_SEL_SQ] <-> RAM_BOARD[B]
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE              ; HL = &sel
    LD C, (HL)
    PUSH HL
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE              ; HL = &cur
    LD A, (HL)
    LD (HL), C
    POP HL
    LD (HL), A
    LD A, $FF
    LD (G_SEL_SQ), A
    LD A, 1
    CALL PLAY_SFX
    CALL GJ_RENDER_FULL
    RET
.dp_bad:
    LD A, 2
    CALL PLAY_SFX
    RET

; State 1: PLAYER_TURN
GJ_ST_PLAYER:
    CALL MOVE_CURSOR_6X8
    OR A
    JR Z, .pl_act
    CALL RENDER_BOTTOM_INSPECTOR
    CALL UPDATE_PREVIEW_TILE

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

    ; Compute cur_sq
    LD A, (G_CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, G_CUR_C
    OR (HL)
    LD B, A                 ; B = cur_sq
    LD E, B
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD C, (HL)              ; C = piece at cur_sq

    ; Check if selecting/re-selecting own movable piece (owner==0 and type>=3)!
    LD A, C
    OR A
    JR Z, .pl_try_mv
    BIT 4, A
    JR NZ, .pl_try_mv       ; enemy piece -> try attack!
    ; Own piece! If already selected same square -> deselect!
    LD A, (G_SEL_SQ)
    CP B
    JR NZ, .pl_chk_mob
    LD A, $FF
    LD (G_SEL_SQ), A
    LD A, 6
    CALL PLAY_SFX
    CALL GJ_RENDER_FULL
    RET
.pl_chk_mob:
    LD A, C
    AND $0F
    CP 3                    ; 1=FLAG, 2=MINE are immovable!
    JR C, .pl_err
    LD A, B
    LD (G_SEL_SQ), A
    LD A, 1
    CALL PLAY_SFX
    CALL GJ_RENDER_FULL
    RET

.pl_try_mv:
    LD A, (G_SEL_SQ)
    CP $FF
    JR Z, .pl_err
    LD (MV_FR), A
    LD A, B
    LD (MV_TO), A
    CALL IS_MOVE_LEGAL      ; -> A=1 legal, 0 illegal
    OR A
    JR Z, .pl_err

    ; Execute Player Move / Combat!
    LD A, $FF
    LD (G_SEL_SQ), A
    CALL EXEC_PLAYER_MOVE
    RET
.pl_err:
    LD A, 2
    CALL PLAY_SFX
    RET

; ============================================================================
; Legal Move Validator: MV_FR -> MV_TO (Respects Bridges B/E & Aircraft Flight!)
;   Returns A = 1 if legal, 0 if illegal!
; ============================================================================
IS_MOVE_LEGAL:
    LD A, (MV_FR)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    LD C, A                 ; C = mover piece
    AND $0F
    CP 3
    JR C, .ml_no            ; FLAG / MINE cannot move!

    ; Check destination not occupied by same owner!
    LD A, (MV_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .ml_geo
    XOR C
    BIT 4, A
    JR Z, .ml_no            ; same owner -> blocked!

.ml_geo:
    ; Extract (fr_r, fr_c) and (to_r, to_c)
    LD A, (MV_FR)
    AND 7
    LD D, A                 ; D = fr_c
    LD A, (MV_FR)
    RRCA
    RRCA
    RRCA
    AND 7
    LD B, A                 ; B = fr_r

    LD A, (MV_TO)
    AND 7
    LD E, A                 ; E = to_c
    LD A, (MV_TO)
    RRCA
    RRCA
    RRCA
    AND 7                   ; A = to_r

    ; Compute |to_r - fr_r| + |to_c - fr_c| == 1 (1-step orthogonal!)
    SUB B
    JR NC, .dr_p
    NEG
.dr_p:
    LD (TMP_0), A           ; |dr|
    LD A, E
    SUB D
    JR NC, .dc_p
    NEG
.dc_p:
    LD HL, TMP_0
    ADD A, (HL)
    CP 1
    JR NZ, .ml_no

    ; Check Central River Crossing (between r=3 and r=4)!
    LD A, (TMP_0)
    OR A
    JR Z, .ml_yes           ; horizontal move -> never crosses river!
    ; Vertical move: check if one is r=3 and other is r=4 -> (fr_r + to_r) == 7!
    LD A, (MV_TO)
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, B
    CP 7
    JR NZ, .ml_yes          ; not crossing between row 3 and row 4!
    ; Crossing the river! Allowed if Bridge column (c==1 or c==4) OR Aircraft (PLN == type 8)!
    LD A, D                 ; col
    CP 1
    JR Z, .ml_yes
    CP 4
    JR Z, .ml_yes
    LD A, C
    AND $0F
    CP 8                    ; PLN (Aircraft) flies straight across the river!
    JR Z, .ml_yes
.ml_no:
    XOR A
    RET
.ml_yes:
    LD A, 1
    RET

; ============================================================================
; Combat Resolver: RESOLVE_COMBAT(B = atk_type 1..10, C = def_type 1..10)
;   Returns A: 0 = MUTUAL KO (Both Die), 1 = ATTACKER WINS, 2 = DEFENDER WINS!
; ============================================================================
RESOLVE_COMBAT:
    ; 1) Defender is FLAG (1) -> Attacker ALWAYS wins!
    LD A, C
    CP 1
    JR NZ, .rc_mine
    LD A, 1
    RET
.rc_mine:
    ; 2) Defender is MINE (2) -> ENG (4) defuses & wins (1); everyone else MUTUAL KO (0)!
    CP 2
    JR NZ, .rc_spy
    LD A, B
    CP 4                    ; ENG
    LD A, 1
    RET Z
    XOR A                   ; Boom! Both die!
    RET
.rc_spy:
    ; 3) SPY (3) vs GEN (10) -> SPY ALWAYS WINS (whether attacking OR defending)!
    LD A, B
    CP 3
    JR NZ, .rc_s2
    LD A, C
    CP 10                   ; SPY attacks GEN -> SPY wins (1)!
    JR NZ, .rc_rank
    LD A, 1
    RET
.rc_s2:
    CP 10
    JR NZ, .rc_rank
    LD A, C
    CP 3                    ; GEN attacks SPY -> SPY wins (2)!
    JR NZ, .rc_rank
    LD A, 2
    RET
.rc_rank:
    ; 4) Standard Rank Comparison: B vs C!
    LD A, B
    CP C
    JR NZ, .rc_neq
    XOR A                   ; Same rank -> Mutual KO (0)!
    RET
.rc_neq:
    JR C, .rc_def           ; B < C -> Defender wins (2)!
    LD A, 1                 ; B > C -> Attacker wins (1)!
    RET
.rc_def:
    LD A, 2
    RET

; ============================================================================
; Execute Player Move / Combat & Victory Check
; ============================================================================
EXEC_PLAYER_MOVE:
    LD A, (MV_FR)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    LD (TMP_4), A           ; mover byte
    LD (HL), 0              ; vacate source

    LD A, (MV_TO)
    LD (G_LOG_SQ), A
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    LD (TMP_5), A           ; target byte (0 or enemy)

    LD A, (TMP_4)
    AND $0F
    LD (G_LOG_ATK), A
    LD A, (TMP_5)
    OR A
    JR NZ, .ep_clash

    ; Simple tactical move into empty square!
    LD A, (TMP_4)
    LD (HL), A
    LD A, 2
    LD (G_LOG_CODE), A
    LD A, 1
    CALL PLAY_SFX
    JP .ep_chk_hq

.ep_clash:
    AND $0F
    LD (G_LOG_DEF), A
    LD C, A
    LD A, (G_LOG_ATK)
    LD B, A
    CALL RESOLVE_COMBAT     ; -> 0=KO, 1=ATK WIN, 2=DEF WIN
    OR A
    JR Z, .ep_ko
    CP 1
    JR Z, .ep_awin
    ; Defender (CPU) wins -> reveal surviving CPU piece!
    LD A, (MV_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    SET 6, (HL)             ; Flip Enemy Rank Face-Up!
    LD A, 4
    LD (G_LOG_CODE), A
    LD A, 2
    CALL PLAY_SFX
    JP .ep_to_cpu

.ep_ko:
    ; Mutual KO -> clear target square!
    LD A, (MV_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 0
    LD A, 5
    LD (G_LOG_CODE), A
    LD A, 5
    CALL PLAY_SFX
    JP .ep_to_cpu

.ep_awin:
    ; Player wins clash! Move player unit onto MV_TO & mark player unit revealed ($40)!
    LD A, (MV_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (TMP_4)
    OR $40                  ; Combat exposes survivor to CPU memory too!
    LD (HL), A
    LD A, 3
    LD (G_LOG_CODE), A
    LD A, 3
    CALL PLAY_SFX
    ; Captured Enemy FLAG (1)? Instant Victory!
    LD A, (G_LOG_DEF)
    CP 1
    JP Z, PLAYER_WINS_GAME

.ep_chk_hq:
    ; Occupied Enemy HQ (r=0, c=2 or c=3 -> sq 2 or sq 3)? Instant Victory!
    LD A, (MV_TO)
    CP 2
    JP Z, PLAYER_WINS_GAME
    CP 3
    JP Z, PLAYER_WINS_GAME

.ep_to_cpu:
    CALL GJ_COUNT_UNITS
    ; Check if CPU has ANY movable units left!
    CALL HAS_CPU_MOVABLE
    OR A
    JP Z, PLAYER_WINS_GAME
    LD A, 2
    LD (G_STATE), A
    LD A, 18
    LD (G_CPU_TMR), A
    CALL GJ_RENDER_FULL
    RET

PLAYER_WINS_GAME:
    LD A, 1
    LD (G_WIN_SIDE), A
    LD A, 3
    LD (G_STATE), A
    LD A, 10
    LD (G_LOG_CODE), A
    CALL REVEAL_ALL_CPU
    CALL GJ_COUNT_UNITS
    LD A, 4
    CALL PLAY_SFX
    CALL GJ_RENDER_FULL
    RET

CPU_WINS_GAME:
    LD A, 2
    LD (G_WIN_SIDE), A
    LD A, 3
    LD (G_STATE), A
    LD A, 11
    LD (G_LOG_CODE), A
    CALL REVEAL_ALL_CPU
    CALL GJ_COUNT_UNITS
    LD A, 2
    CALL PLAY_SFX
    CALL GJ_RENDER_FULL
    RET

REVEAL_ALL_CPU:
    LD HL, RAM_BOARD
    LD B, 64
.ra_l:
    LD A, (HL)
    OR A
    JR Z, .ra_n
    BIT 4, A
    JR Z, .ra_n
    SET 6, (HL)
.ra_n:
    INC HL
    DJNZ .ra_l
    RET

; Check if CPU has at least 1 movable unit (owner=1, type>=3) -> A=1/0
HAS_CPU_MOVABLE:
    LD HL, RAM_BOARD
    LD B, 64
.hc_l:
    LD A, (HL)
    OR A
    JR Z, .hc_n
    BIT 4, A
    JR Z, .hc_n
    AND $0F
    CP 3
    JR C, .hc_n
    LD A, 1
    RET
.hc_n:
    INC HL
    DJNZ .hc_l
    XOR A
    RET

; Check if Player has at least 1 movable unit (owner=0, type>=3) -> A=1/0
HAS_P_MOVABLE:
    LD HL, RAM_BOARD
    LD B, 64
.hp_l:
    LD A, (HL)
    OR A
    JR Z, .hp_n
    BIT 4, A
    JR NZ, .hp_n
    AND $0F
    CP 3
    JR C, .hp_n
    LD A, 1
    RET
.hp_n:
    INC HL
    DJNZ .hp_l
    XOR A
    RET

; ============================================================================
; State 2: Fair Tactical CPU Commander AI (Respects Fog of War!)
; ============================================================================
GJ_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ

    CALL CPU_PICK_BEST_MOVE ; -> AI_BEST_FR, AI_BEST_TO (AI_BEST_SC > 0)
    LD A, (AI_BEST_SC)
    OR A
    JP Z, PLAYER_WINS_GAME  ; CPU trapped/no moves!

    ; Execute CPU Move / Combat!
    LD A, (AI_BEST_FR)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    LD (TMP_4), A           ; CPU mover byte
    LD (HL), 0

    LD A, (AI_BEST_TO)
    LD (G_LOG_SQ), A
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    LD (TMP_5), A           ; Target byte (0 or Player)

    LD A, (TMP_4)
    AND $0F
    LD (G_LOG_ATK), A
    LD A, (TMP_5)
    OR A
    JR NZ, .ec_clash

    ; Simple CPU advance!
    LD A, (TMP_4)
    LD (HL), A
    LD A, 6
    LD (G_LOG_CODE), A
    LD A, 6
    CALL PLAY_SFX
    JP .ec_chk_hq

.ec_clash:
    AND $0F
    LD (G_LOG_DEF), A
    LD C, A
    LD A, (G_LOG_ATK)
    LD B, A
    CALL RESOLVE_COMBAT
    OR A
    JR Z, .ec_ko
    CP 1
    JR Z, .ec_awin
    ; Player Defense Wins! Reveal player unit to CPU memory; CPU attacker destroyed!
    LD A, (AI_BEST_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    SET 6, (HL)
    LD A, 8
    LD (G_LOG_CODE), A
    LD A, 3
    CALL PLAY_SFX
    JP .ec_done

.ec_ko:
    LD A, (AI_BEST_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD (HL), 0
    LD A, 9
    LD (G_LOG_CODE), A
    LD A, 5
    CALL PLAY_SFX
    JP .ec_done

.ec_awin:
    ; CPU Attacker Wins -> Flip surviving CPU unit FACE-UP ($40) on the board!
    LD A, (AI_BEST_TO)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (TMP_4)
    OR $40                  ; Revealed to player!
    LD (HL), A
    LD A, 7
    LD (G_LOG_CODE), A
    LD A, 2
    CALL PLAY_SFX
    ; Captured Player FLAG (1)? CPU Wins!
    LD A, (G_LOG_DEF)
    CP 1
    JP Z, CPU_WINS_GAME

.ec_chk_hq:
    ; Occupied Player HQ (r=7, c=2 or c=3 -> sq 58 or 59)? CPU Wins!
    LD A, (AI_BEST_TO)
    CP 7*8+2
    JP Z, CPU_WINS_GAME
    CP 7*8+3
    JP Z, CPU_WINS_GAME

.ec_done:
    CALL GJ_COUNT_UNITS
    CALL HAS_P_MOVABLE
    OR A
    JP Z, CPU_WINS_GAME
    LD HL, G_TURN
    INC (HL)
    LD A, 1
    LD (G_STATE), A
    CALL GJ_RENDER_FULL
    RET

; Scan all CPU movable pieces & 4 directions, score fairly under Fog of War!
CPU_PICK_BEST_MOVE:
    XOR A
    LD (AI_BEST_SC), A
    LD B, 0                 ; r = 0..7
.ai_r:
    LD C, 0                 ; c = 0..5
.ai_c:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD (AI_CUR_FR), A
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .ai_nc
    BIT 4, A
    JR Z, .ai_nc            ; not CPU
    AND $0F
    CP 3
    JR C, .ai_nc            ; FLAG/MINE immovable

    ; Try 4 orthogonal neighbors (Down first, then Left, Right, Up)
    ; 0: Down (r+1, c)
    LD A, B
    CP 7
    JR NC, .d_l
    INC A
    CALL AI_EVAL_CAND_AC
.d_l:
    ; 1: Left (r, c-1)
    LD A, C
    OR A
    JR Z, .d_r
    DEC C
    LD A, B
    CALL AI_EVAL_CAND_AC
    INC C
.d_r:
    ; 2: Right (r, c+1)
    LD A, C
    CP 5
    JR NC, .d_u
    INC C
    LD A, B
    CALL AI_EVAL_CAND_AC
    DEC C
.d_u:
    ; 3: Up (r-1, c)
    LD A, B
    OR A
    JR Z, .ai_nc
    DEC A
    CALL AI_EVAL_CAND_AC

.ai_nc:
    INC C
    LD A, C
    CP 6
    JR C, .ai_c
    INC B
    LD A, B
    CP 8
    JR C, .ai_r
    RET

; Evaluate candidate move (AI_CUR_FR) -> (A=to_r, C=to_c)! Preserves B, C!
AI_EVAL_CAND_AC:
    PUSH BC
    LD D, A                 ; D = to_r
    ADD A, A
    ADD A, A
    ADD A, A
    OR C                    ; A = to_sq
    LD (AI_CUR_TO), A
    LD (MV_TO), A
    LD A, (AI_CUR_FR)
    LD (MV_FR), A
    PUSH DE
    CALL IS_MOVE_LEGAL
    POP DE
    OR A
    JP Z, .ae_ret

    ; Base score = 20 + small RNG jitter (0..7)
    CALL NEXT_RNG
    AND 7
    ADD A, 20
    LD E, A                 ; E = score

    ; Bonus for occupying Player HQ (7,2) or (7,3)!
    LD A, (AI_CUR_TO)
    CP 7*8+2
    JR Z, .ae_hq
    CP 7*8+3
    JR NZ, .ae_adv
.ae_hq:
    LD A, E
    ADD A, 140
    LD E, A
    JR .ae_tgt

.ae_adv:
    ; Bonus for advancing South (higher to_r) & funneling toward bridges (c=1 or c=4) when North of river!
    LD A, D                 ; to_r
    LD B, A
    LD A, (AI_CUR_FR)
    RRCA
    RRCA
    RRCA
    AND 7                   ; fr_r
    CP B
    JR NC, .ae_br
    ; Moving South! +16 bonus (even bigger +24 for crossing river into r=4!)
    LD A, E
    ADD A, 16
    LD E, A
    LD A, B
    CP 4
    JR NZ, .ae_br
    LD A, E
    ADD A, 12
    LD E, A
.ae_br:
    ; If North of river (to_r <= 3), small +6 bonus for stepping onto bridge columns c=1 or c=4
    LD A, D
    CP 4
    JR NC, .ae_tgt
    LD A, C
    CP 1
    JR Z, .ae_b1
    CP 4
    JR NZ, .ae_tgt
.ae_b1:
    LD A, E
    ADD A, 6
    LD E, A

.ae_tgt:
    ; Check if destination holds a Player unit (Fair Fog-of-War scoring!)
    LD A, (AI_CUR_TO)
    LD L, A
    LD H, 0
    LD BC, RAM_BOARD
    ADD HL, BC
    LD A, (HL)
    OR A
    JR Z, .ae_cmp

    ; Attacking a Player unit!
    BIT 6, A
    JR Z, .ae_unk
    ; Player unit IS REVEALED -> CPU computes exact combat outcome!
    AND $0F
    LD C, A                 ; def_type
    LD A, (AI_CUR_FR)
    LD L, A
    LD H, 0
    LD DE, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    AND $0F
    LD B, A                 ; atk_type
    PUSH DE                 ; wait E was score! Save score properly!
    POP DE
    ; Re-save score E cleanly on stack
    PUSH DE
    CALL RESOLVE_COMBAT     ; -> 0=KO, 1=CPU WIN, 2=CPU LOSS
    POP DE
    CP 1
    JR NZ, .ae_r2
    LD A, E
    ADD A, 55               ; Winning known fight!
    LD E, A
    JR .ae_cmp
.ae_r2:
    OR A
    JR NZ, .ae_r3
    LD A, E
    ADD A, 12               ; Equal trade
    LD E, A
    JR .ae_cmp
.ae_r3:
    ; Losing known fight -> heavy penalty (score = 2)
    LD E, 2
    JR .ae_cmp

.ae_unk:
    ; UNREVEALED Player unit -> Probe intelligently! Prefer mid-ranks/ENG/scouts (+32), cautious with GEN/SPY (+10)
    LD A, (AI_CUR_FR)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, RAM_BOARD
    ADD HL, DE
    POP DE
    LD A, (HL)
    AND $0F
    CP 10                   ; GEN
    JR Z, .ae_cau
    CP 3                    ; SPY
    JR Z, .ae_cau
    LD A, E
    ADD A, 34               ; Confident probe!
    LD E, A
    JR .ae_cmp
.ae_cau:
    LD A, E
    ADD A, 10
    LD E, A

.ae_cmp:
    LD A, (AI_BEST_SC)
    CP E
    JR NC, .ae_ret
    LD A, E
    LD (AI_BEST_SC), A
    LD A, (AI_CUR_FR)
    LD (AI_BEST_FR), A
    LD A, (AI_CUR_TO)
    LD (AI_BEST_TO), A
.ae_ret:
    POP BC
    RET

; ============================================================================
; Full-Screen 32x24 Tactical Board Renderer + 60-Col Slim Font!
; ============================================================================
GJ_RENDER_FULL:
    ; 1) Clear PNT to Dark Military Slate (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Top Gold Rail (Row 1) & Bottom Divider (Row 19)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 19*32
    LD DE, RAM_PNT + 19*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Vertical Gold Divider (col 14, Rows 2..18) separating Battlefield from Tactical Sidebar
    LD B, 2
.vd_l:
    LD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 14
    ADD HL, DE
    LD (HL), 7
    INC B
    LD A, B
    CP 19
    JR C, .vd_l

    ; Assign Full-Width 60-Col Slim Font Strips:
    ;   Row 0  (Bank 0 224..255): Top HUD
    ;   Row 20 (Bank 2 128..159): Combat / Action Report
    ;   Row 21 (Bank 2 160..191): Hovered Unit Inspector
    ;   Row 22 (Bank 2 192..223): Goal / Phase Tip
    ;   Row 23 (Bank 2 224..255): Controls Guide
    LD HL, RAM_PNT + 0*32
    LD A, 224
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

    ; Assign Right Tactical Sidebar 15-Tile Strips (cols 16..30):
    ;   Bank 0 Rows 2..7 -> tiles 128..217 (6 x 15)
    LD HL, RAM_PNT + 2*32 + 16
    LD A, 128
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 3*32 + 16
    LD A, 143
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 4*32 + 16
    LD A, 158
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 5*32 + 16
    LD A, 173
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 6*32 + 16
    LD A, 188
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 7*32 + 16
    LD A, 203
    LD B, 15
    CALL FILL_SEQ_N
    ;   Bank 1 Rows 8..15 -> tiles 128..247 (8 x 15)
    LD HL, RAM_PNT + 8*32 + 16
    LD A, 128
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 9*32 + 16
    LD A, 143
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 10*32 + 16
    LD A, 158
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 11*32 + 16
    LD A, 173
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 12*32 + 16
    LD A, 188
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 13*32 + 16
    LD A, 203
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 14*32 + 16
    LD A, 218
    LD B, 15
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 15*32 + 16
    LD A, 233
    LD B, 15
    CALL FILL_SEQ_N

    ; 2) Draw Central River & Twin Bridges on Row 10 (cols 2..13) + '~' at col 1
    LD A, 15
    LD (RAM_PNT + 10*32 + 1), A
    LD B, 0                 ; col 0..5
.rv_l:
    LD A, B
    CP 1
    JR Z, .rv_br
    CP 4
    JR Z, .rv_br
    LD C, 12                ; River water
    JR .rv_p
.rv_br:
    LD C, 13                ; Wooden bridge!
.rv_p:
    LD A, B
    ADD A, A
    ADD A, 2
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 10*32
    ADD HL, DE
    LD (HL), C
    INC HL
    LD (HL), C
    INC B
    LD A, B
    CP 6
    JR C, .rv_l

    ; Column Labels 'A'..'F' on Row 19 (cols 2,4,6,8,10,12)
    LD B, 0
.cl_l:
    LD A, B
    ADD A, A
    ADD A, 2
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 19*32
    ADD HL, DE
    LD A, B
    ADD A, 100              ; tiles 100..105 = 'A'..'F'
    LD (HL), A
    INC B
    LD A, B
    CP 6
    JR C, .cl_l

    ; 3) Render All 6x8 Battlefield Cells (2x2 tiles each!) + Row Digits '1'..'8' at col 1
    LD B, 0                 ; r = 0..7
.bd_r:
    PUSH BC
    LD A, B
    CALL ROW_TO_SCR_Y       ; -> A = top screen row
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE              ; HL = top-row base in RAM_PNT
    ; Row digit '1'..'8' at col 1!
    INC HL
    LD A, B
    ADD A, 106              ; tiles 106..113 = '1'..'8'
    LD (HL), A
    INC HL                  ; HL = col 2 (start of board!)

    LD C, 0                 ; c = 0..5
.bd_c:
    PUSH BC
    PUSH HL
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD (TMP_1), A           ; sq = r*8+c
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)              ; cell byte
    OR A
    JR NZ, .cell_occ

    ; Empty square! Check if legal move target when a piece is selected in PLAYER_TURN!
    LD A, (G_STATE)
    CP 1
    JR NZ, .chk_hq_f
    LD A, (G_SEL_SQ)
    CP $FF
    JR Z, .chk_hq_f
    LD (MV_FR), A
    LD A, (TMP_1)
    LD (MV_TO), A
    CALL IS_MOVE_LEGAL
    OR A
    JR Z, .chk_hq_f
    LD A, 14                ; Bright Green legal move highlight!
    JR .draw_flat

.chk_hq_f:
    ; Check if HQ square: (0,2), (0,3), (7,2), (7,3) -> Golden HQ Floor (tile 11)!
    LD A, (TMP_1)
    CP 2
    JR Z, .is_hq
    CP 3
    JR Z, .is_hq
    CP 7*8+2
    JR Z, .is_hq
    CP 7*8+3
    JR Z, .is_hq
    LD A, 10                ; Normal battlefield grass
    JR .draw_flat
.is_hq:
    LD A, 11                ; HQ Star Base!
.draw_flat:
    POP HL
    LD (HL), A
    INC HL
    LD (HL), A
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC HL
    LD (HL), A
    LD DE, -31
    ADD HL, DE              ; advance HL by +2 from cell start!
    JR .bd_cn

.cell_occ:
    ; Occupied! Compute base tile of 2x2 unit plaque (TL, TR, BL, BR)!
    CALL PIECE_TO_BASE_TILE ; -> A = base tile (16..52, 56, or 60..96)
    POP HL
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
    LD DE, -31
    ADD HL, DE
.bd_cn:
    POP BC
    INC C
    LD A, C
    CP 6
    JP C, .bd_c

    POP BC
    INC B
    LD A, B
    CP 8
    JP C, .bd_r

    ; 4) Stamp Live Hovered Unit Preview (Rows 16..17, cols 22..23) & Dynamic Slim Panels!
    CALL STAMP_PREVIEW_PNT
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_INTEL_SIDEBAR
    CALL RENDER_COMBAT_LOG_SLIM
    CALL RENDER_BOTTOM_INSPECTOR

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Map non-zero board byte A -> base 16x16 tile ID (TL)!
PIECE_TO_BASE_TILE:
    BIT 4, A
    JR NZ, .p2_cpu
    ; Player (Blue): 16 + (type-1)*4
    AND $0F
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 16
    RET
.p2_cpu:
    BIT 6, A
    JR NZ, .p2_rev
    LD A, 56                ; Hidden Crimson '?' plaque!
    RET
.p2_rev:
    ; Revealed Enemy (Crimson): 60 + (type-1)*4
    AND $0F
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 60
    RET

ROW_TO_SCR_Y:
    CP 4
    JR C, .ry_n
    ADD A, A
    ADD A, 3
    RET
.ry_n:
    ADD A, A
    ADD A, 2
    RET

; Stamp hovered cell's 16x16 emblem at Right-Bottom Preview Box (Rows 16..17, cols 22..23) in RAM_PNT!
STAMP_PREVIEW_PNT:
    LD A, (G_CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, G_CUR_C
    OR (HL)
    LD E, A
    LD D, 0
    LD HL, RAM_BOARD
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .sp_occ
    ; Empty -> check HQ
    LD A, E
    CP 2
    JR Z, .sp_hq
    CP 3
    JR Z, .sp_hq
    CP 7*8+2
    JR Z, .sp_hq
    CP 7*8+3
    JR Z, .sp_hq
    LD A, 10
    JR .sp_flat
.sp_hq:
    LD A, 11
.sp_flat:
    LD (RAM_PNT + 16*32 + 22), A
    LD (RAM_PNT + 16*32 + 23), A
    LD (RAM_PNT + 17*32 + 22), A
    LD (RAM_PNT + 17*32 + 23), A
    RET
.sp_occ:
    CALL PIECE_TO_BASE_TILE
    LD (RAM_PNT + 16*32 + 22), A
    INC A
    LD (RAM_PNT + 16*32 + 23), A
    INC A
    LD (RAM_PNT + 17*32 + 22), A
    INC A
    LD (RAM_PNT + 17*32 + 23), A
    RET

; Fast VRAM update of just the 2x2 Preview Box on cursor move (zero flicker!)
UPDATE_PREVIEW_TILE:
    CALL STAMP_PREVIEW_PNT
    DI
    LD HL, RAM_PNT + 16*32 + 22
    LD DE, VRAM_PNT + 16*32 + 22
    LD BC, 2
    CALL VDP_LDIRVM
    LD HL, RAM_PNT + 17*32 + 22
    LD DE, VRAM_PNT + 17*32 + 22
    LD BC, 2
    CALL VDP_LDIRVM
    EI
    RET

; ============================================================================
; Dynamic 60-Col Slim Font Panels (HUD, Intel Sidebar, Combat Log, Unit Inspector)
; ============================================================================
RENDER_TOP_HUD_SLIM:
    ; Exact tile-aligned multi-color Top HUD:
    ;   col 0..9   (x=4):   GUNJIN SHOGI (White $F1)
    ;   col 10..17 (x=80):  TURN:001     (Cyan  $71)
    ;   col 18..24 (x=144): YOU:16       (Green $31)
    ;   col 25..31 (x=200): CPU:16       (Red   $91)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_TRN_L
    CALL APP_STR_DE
    LD A, (G_TURN)
    CALL APP_DEC3_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 80
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU_L
    CALL APP_STR_DE
    LD A, (G_P_ALIVE)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 144
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU_L
    CALL APP_STR_DE
    LD A, (G_C_ALIVE)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 200
    CALL SLIM_DRAW_STR

    LD DE, VRAM_PGT0 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (224 + 10)*8
    LD BC, 8*8
    LD A, $71
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 18)*8
    LD BC, 7*8
    LD A, $31
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 25)*8
    LD BC, 7*8
    LD A, $91
    CALL VDP_FILLVM
    EI
    RET

RENDER_INTEL_SIDEBAR:
    ; Bank 1 Rows 12..15 (15 tiles = 120B each -> tiles 188, 203, 218, 233)
    ; Row 12: "YOUR UNITS: 16/16"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_IN_Y
    CALL APP_STR_DE
    LD A, (G_P_ALIVE)
    CALL APP_DEC2_DE
    LD HL, STR_SL16
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 188*8
    LD BC, 120
    LD A, $71
    CALL SLIM_UPLOAD_N

    ; Row 13: "CPU UNITS:  16/16"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_IN_C
    CALL APP_STR_DE
    LD A, (G_C_ALIVE)
    CALL APP_DEC2_DE
    LD HL, STR_SL16
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 203*8
    LD BC, 120
    LD A, $91
    CALL SLIM_UPLOAD_N

    ; Row 14: "CPU REVEALED: 00"
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_IN_R
    CALL APP_STR_DE
    LD A, (G_C_REV)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 2
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 218*8
    LD BC, 120
    LD A, $B1
    CALL SLIM_UPLOAD_N

    ; Row 15: Current Phase Badge
    CALL SLIM_CLEAR_ROW
    LD A, (G_STATE)
    OR A
    JR NZ, .ph_1
    LD HL, STR_PH_DEP
    LD C, $71
    JR .ph_go
.ph_1:
    CP 1
    JR NZ, .ph_2
    LD HL, STR_PH_YOU
    LD C, $31
    JR .ph_go
.ph_2:
    CP 2
    JR NZ, .ph_3
    LD HL, STR_PH_CPU
    LD C, $B1
    JR .ph_go
.ph_3:
    LD A, (G_WIN_SIDE)
    CP 1
    LD HL, STR_PH_WIN
    LD C, $31
    JR Z, .ph_go
    LD HL, STR_PH_LOS
    LD C, $81
.ph_go:
    PUSH BC
    LD B, 2
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT1 + 233*8
    LD A, C
    LD BC, 120
    CALL SLIM_UPLOAD_N
    RET

RENDER_COMBAT_LOG_SLIM:
    ; Row 20 (Bank 2 128..159)
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_LOG_CODE)
    OR A
    JR NZ, .lg_1
    LD HL, STR_LG_DEP
    CALL APP_STR_DE
    LD C, $71
    JP .lg_up
.lg_1:
    CP 1
    JR NZ, .lg_2
    LD HL, STR_LG_BEG
    CALL APP_STR_DE
    LD C, $B1
    JP .lg_up
.lg_2:
    CP 2
    JR NZ, .lg_3
    LD HL, STR_LG_PMV
    CALL APP_STR_DE
    LD A, (G_LOG_ATK)
    CALL APP_UNIT_SHORT
    LD HL, STR_TO
    CALL APP_STR_DE
    CALL APP_LOG_SQ
    LD HL, STR_CPUW
    CALL APP_STR_DE
    LD C, $E1
    JP .lg_up
.lg_3:
    CP 3
    JR NZ, .lg_4
    LD HL, STR_LG_PWN
    CALL APP_STR_DE
    LD A, (G_LOG_ATK)
    CALL APP_UNIT_SHORT
    LD HL, STR_BEAT_C
    CALL APP_STR_DE
    LD A, (G_LOG_DEF)
    CALL APP_UNIT_SHORT
    LD HL, STR_AT
    CALL APP_STR_DE
    CALL APP_LOG_SQ
    LD C, $31               ; Light Green win!
    JP .lg_up
.lg_4:
    CP 4
    JR NZ, .lg_5
    LD HL, STR_LG_PLS
    CALL APP_STR_DE
    LD A, (G_LOG_ATK)
    CALL APP_UNIT_SHORT
    LD HL, STR_LOST_C
    CALL APP_STR_DE
    LD A, (G_LOG_DEF)
    CALL APP_UNIT_SHORT
    LD HL, STR_AT
    CALL APP_STR_DE
    CALL APP_LOG_SQ
    LD C, $91
    JP .lg_up
.lg_5:
    CP 5
    JR NZ, .lg_6
    LD HL, STR_LG_KO
    CALL APP_STR_DE
    LD A, (G_LOG_ATK)
    CALL APP_UNIT_SHORT
    LD HL, STR_AND_C
    CALL APP_STR_DE
    LD A, (G_LOG_DEF)
    CALL APP_UNIT_SHORT
    LD HL, STR_AT
    CALL APP_STR_DE
    CALL APP_LOG_SQ
    LD C, $B1
    JP .lg_up
.lg_6:
    CP 6
    JR NZ, .lg_7
    LD HL, STR_LG_CMV
    CALL APP_STR_DE
    CALL APP_LOG_SQ
    LD HL, STR_YTRN
    CALL APP_STR_DE
    LD C, $71
    JP .lg_up
.lg_7:
    CP 7
    JR NZ, .lg_8
    LD HL, STR_LG_CWN
    CALL APP_STR_DE
    LD A, (G_LOG_ATK)
    CALL APP_UNIT_SHORT
    LD HL, STR_BEAT_Y
    CALL APP_STR_DE
    LD A, (G_LOG_DEF)
    CALL APP_UNIT_SHORT
    LD HL, STR_AT
    CALL APP_STR_DE
    CALL APP_LOG_SQ
    LD C, $91
    JP .lg_up
.lg_8:
    CP 8
    JR NZ, .lg_9
    LD HL, STR_LG_DFW
    CALL APP_STR_DE
    LD A, (G_LOG_DEF)
    CALL APP_UNIT_SHORT
    LD HL, STR_BEAT_C
    CALL APP_STR_DE
    LD A, (G_LOG_ATK)
    CALL APP_UNIT_SHORT
    LD HL, STR_AT
    CALL APP_STR_DE
    CALL APP_LOG_SQ
    LD C, $31
    JP .lg_up
.lg_9:
    CP 9
    JR NZ, .lg_10
    LD HL, STR_LG_KO
    CALL APP_STR_DE
    LD A, (G_LOG_DEF)
    CALL APP_UNIT_SHORT
    LD HL, STR_AND_C
    CALL APP_STR_DE
    LD A, (G_LOG_ATK)
    CALL APP_UNIT_SHORT
    LD HL, STR_AT
    CALL APP_STR_DE
    CALL APP_LOG_SQ
    LD C, $B1
    JP .lg_up
.lg_10:
    CP 10
    JR NZ, .lg_11
    LD HL, STR_LG_WIN
    CALL APP_STR_DE
    LD C, $31
    JR .lg_up
.lg_11:
    LD HL, STR_LG_LOS
    CALL APP_STR_DE
    LD C, $81
.lg_up:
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

    ; Row 22 (Bank 2 192..223): Objective / Deploy Reminder
    CALL SLIM_CLEAR_ROW
    LD A, (G_STATE)
    OR A
    LD HL, STR_TIP_DEP
    JR Z, .r22_s
    CP 3
    LD HL, STR_TIP_END
    JR Z, .r22_s
    LD HL, STR_TIP_BAT
.r22_s:
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD BC, 256
    LD A, $E1
    CALL SLIM_UPLOAD_N
    RET

; Row 21 (Bank 2 160..191): Live Hovered Cell & Unit Inspector!
RENDER_BOTTOM_INSPECTOR:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    ; Append coordinate "B-5: "
    LD A, (G_CUR_C)
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (G_CUR_R)
    ADD A, '1'
    LD (DE), A
    INC DE
    LD A, ':'
    LD (DE), A
    INC DE
    LD A, ' '
    LD (DE), A
    INC DE

    ; Inspect RAM_BOARD[G_CUR_R, G_CUR_C] (preserve DE = RAM_STR_BUF write ptr!)
    LD A, (G_CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, G_CUR_C
    OR (HL)
    LD C, A                 ; C = cur_sq
    LD B, 0
    LD IX, RAM_BOARD
    ADD IX, BC
    LD A, (IX+0)
    OR A
    JR NZ, .ri_occ
    ; Empty square: HQ or Terrain?
    LD A, C
    CP 2
    JR Z, .ri_ehq
    CP 3
    JR Z, .ri_ehq
    CP 7*8+2
    JR Z, .ri_phq
    CP 7*8+3
    JR Z, .ri_phq
    LD HL, STR_IN_EMP
    CALL APP_STR_DE
    LD C, $E1
    JR .ri_up
.ri_ehq:
    LD HL, STR_IN_EHQ
    CALL APP_STR_DE
    LD C, $B1
    JR .ri_up
.ri_phq:
    LD HL, STR_IN_PHQ
    CALL APP_STR_DE
    LD C, $71
    JR .ri_up

.ri_occ:
    BIT 4, A
    JR NZ, .ri_cpu
    ; Player Unit -> Full name & tactical note! (Save A across APP_STR_DE!)
    PUSH AF
    LD HL, STR_YOUR_SP
    CALL APP_STR_DE
    POP AF
    AND $0F
    CALL APP_UNIT_DESC
    LD C, $71               ; Cyan
    JR .ri_up
.ri_cpu:
    BIT 6, A
    JR NZ, .ri_crev
    ; Unrevealed Fog-of-War Enemy!
    LD HL, STR_IN_HID
    CALL APP_STR_DE
    LD C, $91               ; Light Red
    JR .ri_up
.ri_crev:
    PUSH AF
    LD HL, STR_CPU_SP
    CALL APP_STR_DE
    POP AF
    AND $0F
    CALL APP_UNIT_DESC
    LD C, $B1               ; Bright Yellow revealed enemy!
.ri_up:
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

APP_LOG_SQ:
    LD A, (G_LOG_SQ)
    AND 7
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (G_LOG_SQ)
    RRCA
    RRCA
    RRCA
    AND 7
    ADD A, '1'
    LD (DE), A
    INC DE
    RET

APP_UNIT_SHORT:
    DEC A
    ADD A, A
    LD L, A
    LD H, 0
    LD BC, UNIT_SHORT_PTRS
    ADD HL, BC
    LD C, (HL)
    INC HL
    LD H, (HL)
    LD L, C
    JP APP_STR_DE

APP_UNIT_DESC:
    DEC A
    ADD A, A
    LD L, A
    LD H, 0
    LD BC, UNIT_DESC_PTRS
    ADD HL, BC
    LD C, (HL)
    INC HL
    LD H, (HL)
    LD L, C
    JP APP_STR_DE

FILL_SEQ_N:
    LD (HL), A
    INC HL
    INC A
    DJNZ FILL_SEQ_N
    RET

; ============================================================================
; 60-Column Proportional Slim Font Engine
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

APP_DEC3_DE:
    LD B, '0'
.a3h: CP 100
    JR C, .a3t
    SUB 100
    INC B
    JR .a3h
.a3t:
    LD C, A
    LD A, B
    LD (DE), A
    INC DE
    LD A, C
    JP APP_DEC2_DE

; ============================================================================
; Sprites: Selected Unit Frame (Solid Yellow, 4 corners) + Cursor Frame (Blink Cyan/White, 4 corners)
;   Max 4 sprites per scanline -> 100% TMS9918A hardware compliant!
; ============================================================================
GJ_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 3
    JR Z, .sat_end

    ; 1) Selected Piece 16x16 Frame (Solid Bright Yellow $0B)
    LD A, (G_SEL_SQ)
    CP $FF
    JR Z, .sat_cur
    LD C, A
    AND 7
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A                ; X = (2 + c*2)*8
    LD E, A
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7
    CALL ROW_TO_SCR_Y
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A                   ; Y = scr_y*8 - 1
    LD D, A
    LD A, $0B               ; Bright Yellow
    CALL EMIT_16X16_FRAME

.sat_cur:
    ; 2) Active Cursor 16x16 Frame (Blink Cyan $07 <-> Magenta $0D — crisp on EVERY tile!)
    LD A, (G_CUR_C)
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD A, (G_CUR_R)
    CALL ROW_TO_SCR_Y
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD D, A
    LD A, (V_FRAME)
    AND 16
    LD A, $07               ; Cyan
    JR Z, .sc1
    LD A, $0D               ; Magenta
.sc1:
    CALL EMIT_16X16_FRAME

.sat_end:
    LD (HL), $D0
    RET

; Emit 4 corner sprites at (Y=D, X=E, Color=A) into (HL++)
EMIT_16X16_FRAME:
    LD C, A
    ; TL (0)
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    ; TR (1)
    LD (HL), D
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    ; BL (2)
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    ; BR (3)
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD A, E
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL
    RET

GJ_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 36
    OTIR
    RET

; ============================================================================
; Input ([ARW], [SPACE]/[Z], [A] Start, [S] Shuffle, [R] New), PSG, RNG, VDP
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_AUTO), A
    LD (V_KEY_SHUF), A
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
    BIT 7, B                ; Z
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 0, B                ; S (Row 5 bit 0 = Shuffle!)
    JR NZ, .nsh
    LD A, 1
    LD (V_KEY_SHUF), A
.nsh:
    LD A, 4
    CALL SNSMAT
    BIT 7, A                ; R (Reset)
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    LD A, 2
    CALL SNSMAT
    BIT 6, A                ; A (Launch Battle!)
    JR NZ, .na
    LD A, 1
    LD (V_KEY_AUTO), A
.na:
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

GJ_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 5
    JP Z, .s5
    CP 4
    JP Z, .s4
    CP 3
    JP Z, .s3
    CP 1
    JP Z, .s1
    ; SFX 2: Defeat / Loss low tone
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $B0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s1:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $4C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    ; Combat Win Trumpet!
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $30
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s4:
    ; Victory Fanfare Arpeggio
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, (SFX_TMR)
    CP 12
    JR NC, .v1
    CP 6
    JR NC, .v2
    LD E, $22
    JR .vg
.v2: LD E, $2C
    JR .vg
.v1: LD E, $38
.vg:
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s5:
    ; Mine / Mutual Explosion (PSG Noise!)
    LD A, 6
    LD E, 24
    CALL PSG_OUT
    LD A, 7
    LD E, $98
    CALL PSG_OUT
    LD A, 4
    LD E, $90
    CALL PSG_OUT
    LD A, 5
    LD E, 3
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s6:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
    CP 4
    JR Z, .stl
    LD A, 8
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
    ADD A, 19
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
STR_TITLE:     DB "GUNJIN SHOGI", 0
STR_TRN_L:     DB "TURN:", 0
STR_YOU_L:     DB "YOU:", 0
STR_CPU_L:     DB "CPU:", 0

STR_SB_R0:     DB "RANK HIERARCHY:", 0
STR_SB_R1:     DB "9:GEN > 8:COL > 7:PLN*", 0
STR_SB_R2:     DB "6:MAJ > 5:CPT > 4:LT", 0
STR_SB_R3:     DB "3:ENG > 1:SPY > FLAG", 0
STR_SB_R4:     DB "SPECIAL RULES:", 0
STR_SB_R5:     DB "*PLN FLIES OVER RIVER!", 0
STR_SB_R6:     DB "ENG(3) DEFUSES MINES!", 0
STR_SB_R7:     DB "SPY(1) BEATS GEN(9)!", 0
STR_SB_R8:     DB "MINE BLOWS UP ATTACKER", 0
STR_SB_R9:     DB "BATTLEFIELD INTEL:", 0

STR_IN_Y:      DB "YOUR UNITS: ", 0
STR_IN_C:      DB "CPU UNITS:  ", 0
STR_SL16:      DB "/16", 0
STR_IN_R:      DB "CPU REVEALED: ", 0
STR_PH_DEP:    DB "PHASE: DEPLOY [A]=GO", 0
STR_PH_YOU:    DB "PHASE: YOUR TURN!", 0
STR_PH_CPU:    DB "PHASE: CPU MOVING...", 0
STR_PH_WIN:    DB "RESULT: VICTORY!!", 0
STR_PH_LOS:    DB "RESULT: DEFEAT!", 0

STR_LG_DEP:    DB "DEPLOY: [SPACE] SWAP UNITS, [S] SHUFFLE, OR [A] START!", 0
STR_LG_BEG:    DB "BATTLE START! ADVANCE VIA BRIDGES (B/E) OR FLY [PLN]!", 0
STR_LG_PMV:    DB "MOVED YOUR ", 0
STR_TO:        DB " TO ", 0
STR_CPUW:      DB " -- CPU THINKING...", 0
STR_LG_PWN:    DB "CLASH WIN! YOUR ", 0
STR_LG_PLS:    DB "CLASH LOSS! YOUR ", 0
STR_LG_KO:     DB "MUTUAL KO! YOUR ", 0
STR_BEAT_C:    DB " BEAT CPU ", 0
STR_LOST_C:    DB " LOST TO CPU ", 0
STR_AND_C:     DB " & CPU ", 0
STR_AT:        DB " AT ", 0
STR_LG_CMV:    DB "CPU ADVANCED TO ", 0
STR_YTRN:      DB " -- YOUR TURN!", 0
STR_LG_CWN:    DB "ALERT! CPU ", 0
STR_BEAT_Y:    DB " BEAT YOUR ", 0
STR_LG_DFW:    DB "DEFENSE WIN! YOUR ", 0
STR_LG_WIN:    DB "VICTORY!! ENEMY HQ / FLAG CAPTURED! [SPACE] NEW", 0
STR_LG_LOS:    DB "DEFEAT! YOUR HQ / FLAG WAS LOST! [SPACE] RETRY", 0

STR_IN_EMP:    DB "EMPTY BATTLEFIELD SECTOR", 0
STR_IN_EHQ:    DB "ENEMY [HQ] -- OCCUPY THIS SQUARE TO WIN!", 0
STR_IN_PHQ:    DB "YOUR [HQ] -- DEFEND THIS BASE AT ALL COSTS!", 0
STR_IN_HID:    DB "HIDDEN ENEMY UNIT [?] -- RANK UNKNOWN UNTIL CLASH!", 0
STR_YOUR_SP:   DB "YOUR ", 0
STR_CPU_SP:    DB "CPU ", 0

STR_TIP_DEP:   DB "GOAL: OCCUPY ENEMY [HQ] (C/D-1) OR CAPTURE ENEMY FLAG!", 0
STR_TIP_BAT:   DB "BRIDGES AT COLS B & E!  ONLY [7:PLN] FLIES OVER RIVER!", 0
STR_TIP_END:   DB "ALL ENEMY RANKS REVEALED! PRESS [SPACE] FOR NEW GAME!", 0
STR_GUIDE:     DB "[ARW] MOVE  [SPACE] ACT  [A] START  [S] SHUFFLE  [R] NEW", 0

UNIT_SHORT_PTRS:
    DW US1, US2, US3, US4, US5, US6, US7, US8, US9, US10
US1:  DB "FLAG", 0
US2:  DB "MINE", 0
US3:  DB "1:SPY", 0
US4:  DB "3:ENG", 0
US5:  DB "4:LT", 0
US6:  DB "5:CPT", 0
US7:  DB "6:MAJ", 0
US8:  DB "7:PLN", 0
US9:  DB "8:COL", 0
US10: DB "9:GEN", 0

UNIT_DESC_PTRS:
    DW UD1, UD2, UD3, UD4, UD5, UD6, UD7, UD8, UD9, UD10
UD1:  DB "FLAG (IMMOVABLE) -- PROTECT! CAPTURE = WIN!", 0
UD2:  DB "MINE (IMMOVABLE) -- DESTROYS ALL EXCEPT ENG!", 0
UD3:  DB "1:SPY -- WEAKEST RANK, BUT KILLS 9:GEN!", 0
UD4:  DB "3:ENG (ENGINEER) -- ONLY UNIT TO DEFUSE MINES!", 0
UD5:  DB "4:LT (LIEUTENANT) -- FRONTLINE SCOUT UNIT", 0
UD6:  DB "5:CPT (CAPTAIN) -- TACTICAL INFANTRY OFFICER", 0
UD7:  DB "6:MAJ (MAJOR) -- STRONG FIELD COMMANDER", 0
UD8:  DB "7:PLN (AIRCRAFT) -- FLIES DIRECTLY OVER RIVER!", 0
UD9:  DB "8:COL (COLONEL) -- BEATS ALL EXCEPT 9:GEN/MINE", 0
UD10: DB "9:GEN (GENERAL) -- SUPREME! BEATEN BY SPY/MINE", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/gunjin_assets/gj_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/gunjin_assets/gj_pgt.bin"
    ORG $6800
DATA_PCT:
    INCBIN "build/gunjin_assets/gj_pct.bin"
"""

def build_gunjin():
    src = make_gunjin_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_gunjin.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_gunjin.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_gunjin.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_gunjin()
