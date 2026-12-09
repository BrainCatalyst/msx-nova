#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#16) — MANCALA / KALAH (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Tactile Carved-Mahogany Mancala / Kalah Board Game on TMS9918A SCREEN 2 (32KB Flat ROM):
  - Full-width symmetric Carved Teak/Mahogany board featuring 12 large 24x24 (3x3 tile) rounded wooden bowls
    filled with multicolored glossy gemstone pebbles (Emerald, Ruby, Sapphire, Amber, Amethyst) + twin 4x9
    vertically-filling Grand Stores + counter-clockwise sowing flow arrows — ZERO TMS9918A color clash!
  - Live Tactical Sowing Forecast: hovering any pit [1-6] computes the exact counter-clockwise landing pit in
    real time, highlighting the destination bowl/store with a blinking Forecast Star Sprite and predicting
    [EXTRA TURN!!] or [CAPTURES +XX!] before you sow!
  - Animated Stone-by-Stone Sowing with rising wooden marimba PSG SFX and active drop sparkle!
  - 100% Authentic Kalah Rules: Counter-clockwise sowing (skipping opponent's Store), Free Extra Turn on
    landing in your Store, Opposite-Pit Capture on landing in your own empty pit, End-Game Sweep &
    [M] Classic 4-Stone (48) vs Fast 3-Stone (36) mode toggle!
  - Smart Tactical CPU AI prioritizing Extra-Turn chains, high-value Captures & defensive disruption!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_mancala_z80():
    return """; PJ06 #9-16 MANCALA / KALAH — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

; Mancala Board State (14 pits counter-clockwise):
;   0..5  = Player Pits #1..#6 (bottom row, left-to-right)
;   6     = Player Grand Store (Right!)
;   7..12 = CPU Pits (top row, right-to-left: 12=leftmost .. 7=rightmost)
;   13    = CPU Grand Store (Left!)
RAM_PITS    EQU $C000   ; 14B active pit stone counts
RAM_SIM     EQU $C020   ; 14B AI simulation buffer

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
V_KEY_ACT   EQU $D005
V_KEY_NUM   EQU $D006   ; 0=none, 1..6 direct pit sow key!
V_KEY_MODE  EQU $D007   ; M key (4-stone vs 3-stone)
V_KEY_RST   EQU $D008   ; R key (New Match)
V_OLD_ACT   EQU $D009
V_OLD_NUM   EQU $D00A
V_OLD_MODE  EQU $D00B
V_OLD_RST   EQU $D00C
V_REP_TMR   EQU $D00D

; Game State: 0=PLAYER_TURN, 1=SOWING_ANIM, 2=CPU_WAIT, 3=GAME_OVER
G_STATE     EQU $D010
G_MODE      EQU $D011   ; 0=CLASSIC (4 stones/pit = 48), 1=FAST (3 stones/pit = 36)
G_CUR_PIT   EQU $D012   ; 0..5 hovered Player pit
G_TURN      EQU $D013   ; Turn counter (1..255)
G_WIN_SIDE  EQU $D014   ; 1=YOU WIN, 2=CPU WINS, 3=DRAW
G_BANNER    EQU $D015   ; 0=your_turn, 1=p_extra, 2=p_cap, 3=sowing, 4=cpu_wait, 5=c_extra, 6=c_cap, 7=win, 8=lose, 9=draw
G_CAP_AMT   EQU $D016   ; Captured stone count for banner
G_CPU_TMR   EQU $D017   ; CPU think delay
G_LAST_SIDE EQU $D018   ; 0=none, 1=Player, 2=CPU
G_LAST_PIT  EQU $D019   ; Pit sowed (0..5 or 7..12)
G_LAST_STN  EQU $D01A   ; Stones sowed

; Sowing Animation State
SOW_SIDE    EQU $D01C   ; 0=Player, 1=CPU
SOW_POS     EQU $D01D   ; Active pit index 0..13 ($FF when not sowing)
SOW_HAND    EQU $D01E   ; Stones remaining in hand
SOW_TMR     EQU $D01F   ; Frames until next stone drop

; Real-Time Landing Forecast for G_CUR_PIT
FC_TYPE     EQU $D020   ; 0=empty, 1=normal, 2=EXTRA_TURN, 3=CAPTURE
FC_DST      EQU $D021   ; 0..13 destination pit/store
FC_CAP      EQU $D022   ; Capture amount if FC_TYPE==3

; AI & Scratch
AI_BEST_SC  EQU $D024
AI_BEST_PIT EQU $D025
TMP_0       EQU $D028
TMP_1       EQU $D029
TMP_2       EQU $D02A
TMP_3       EQU $D02B
TMP_4       EQU $D02C
TMP_5       EQU $D02D
SFX_TMR     EQU $D03D
SFX_TYPE    EQU $D03E
SFX_PITCH   EQU $D03F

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

    ; Upload 64 Mancala BG tiles (512B) to Bank 0, 1, 2 (tiles 128..255 FREE in ALL 3 banks!)
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    XOR A
    LD (G_MODE), A          ; 0 = 4-Stone Classic
    LD A, $55
    LD (V_RNG), A
    LD A, $C3
    LD (V_RNG2), A

    CALL MC_INIT_STATIC_SLIM
    CALL MC_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL MC_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL MC_CHECK_SYS_KEYS
    CALL MC_TICK_STATE
    CALL MC_BUILD_SAT
    CALL MC_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; Pre-render Static 60-Col Slim Font Board Headers (Row 2, Row 15) & Guide (Row 23)
; ============================================================================
MC_INIT_STATIC_SLIM:
    ; Bank 0 Row 2 (tiles 160..191): "CPU STORE" (L) | "CPU PITS (F..A) <-- SOW" (C) | "YOUR STORE" (R)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_HDR_CS
    LD B, 8
    CALL SLIM_DRAW_STR
    LD HL, STR_HDR_CP
    LD B, 72
    CALL SLIM_DRAW_STR
    LD HL, STR_HDR_YS
    LD B, 200
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 160*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT0 + (160 + 0)*8
    LD BC, 8*8
    LD A, $91               ; Light Red CPU STORE
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (160 + 24)*8
    LD BC, 8*8
    LD A, $31               ; Light Green YOUR STORE
    CALL VDP_FILLVM
    EI

    ; Bank 1 Row 15 (tiles 192..223): Crisp "[1]  [2]  [3]  [4]  [5]  [6]" under each 24x24 Player bowl!
    ;   Bowl centers: cols 7..9 (x=62), 10..12 (x=86), 13..15 (x=110), 16..18 (x=134), 19..21 (x=158), 22..24 (x=182)!
    CALL SLIM_CLEAR_ROW
    LD HL, STR_P1
    LD B, 61
    CALL SLIM_DRAW_STR
    LD HL, STR_P2
    LD B, 85
    CALL SLIM_DRAW_STR
    LD HL, STR_P3
    LD B, 109
    CALL SLIM_DRAW_STR
    LD HL, STR_P4
    LD B, 133
    CALL SLIM_DRAW_STR
    LD HL, STR_P5
    LD B, 157
    CALL SLIM_DRAW_STR
    LD HL, STR_P6
    LD B, 181
    CALL SLIM_DRAW_STR
    LD HL, STR_SOW_R
    LD B, 204
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT1 + 192*8
    LD BC, 256
    LD A, $B1               ; Bright Yellow pit keys!
    CALL SLIM_UPLOAD_N
    DI
    LD HL, VRAM_PCT1 + (192 + 25)*8
    LD BC, 7*8
    LD A, $31               ; Light Green "SOW -->"
    CALL VDP_FILLVM
    EI

    ; Bank 2 Row 23 (tiles 224..255): Control Guide
    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD BC, 256
    LD A, $F1
    CALL SLIM_UPLOAD_N
    RET

; ============================================================================
; New Mancala Match Init (4-Stone Classic = 48 or 3-Stone Fast = 36!)
; ============================================================================
MC_NEW_GAME:
    LD A, (G_MODE)
    OR A
    LD C, 4
    JR Z, .ng_st
    LD C, 3
.ng_st:
    LD HL, RAM_PITS
    LD B, 6
.ng_p:
    LD (HL), C
    INC HL
    DJNZ .ng_p
    LD (HL), 0              ; Pit 6 = Player Store
    INC HL
    LD B, 6
.ng_c:
    LD (HL), C
    INC HL
    DJNZ .ng_c
    LD (HL), 0              ; Pit 13 = CPU Store

    XOR A
    LD (G_STATE), A         ; 0 = PLAYER_TURN
    LD (G_WIN_SIDE), A
    LD (G_BANNER), A
    LD (G_LAST_SIDE), A
    LD (G_CAP_AMT), A
    LD A, 1
    LD (G_TURN), A
    LD A, 2                 ; Start cursor on Pit #3 (which in 4-stone lands straight in YOUR STORE -> instant Extra Turn demo!)
    LD (G_CUR_PIT), A
    LD A, $FF
    LD (SOW_POS), A

    CALL COMPUTE_FORECAST
    CALL MC_RENDER_FULL
    RET

; ============================================================================
; Real-Time Landing Forecast for Hovered Player Pit (G_CUR_PIT 0..5)
;   Outputs: FC_TYPE (0=empty, 1=normal, 2=EXTRA_TURN, 3=CAPTURE), FC_DST (0..13), FC_CAP
; ============================================================================
COMPUTE_FORECAST:
    LD A, (G_CUR_PIT)
    LD E, A
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .fc_sim
    XOR A
    LD (FC_TYPE), A         ; Empty pit!
    RET

.fc_sim:
    ; Exact dry-run on RAM_SIM (14B) — 100% accurate even on full-lap wraps (k >= 13)!
    LD HL, RAM_PITS
    LD DE, RAM_SIM
    LD BC, 14
    LDIR

    LD A, (G_CUR_PIT)
    LD E, A
    LD D, 0
    LD HL, RAM_SIM
    ADD HL, DE
    LD B, (HL)              ; B = k stones
    LD (HL), 0
    LD C, A                 ; C = pos (starts at G_CUR_PIT)
.fc_l:
    INC C
    LD A, C
    CP 13                   ; skip CPU store (13)!
    JR C, .fc_ok
    LD C, 0
.fc_ok:
    LD E, C
    LD D, 0
    LD HL, RAM_SIM
    ADD HL, DE
    INC (HL)
    DJNZ .fc_l

    LD A, C
    LD (FC_DST), A
    ; Check Extra Turn (pos == 6)!
    CP 6
    JR NZ, .fc_cap
    LD A, 2
    LD (FC_TYPE), A
    RET
.fc_cap:
    ; Check Opposite Capture (pos < 6 && RAM_SIM[pos] == 1 && RAM_SIM[12-pos] > 0)!
    CP 6
    JR NC, .fc_norm
    LD E, A
    LD D, 0
    LD HL, RAM_SIM
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR NZ, .fc_norm
    LD A, 12
    SUB C
    LD E, A
    LD D, 0
    LD HL, RAM_SIM
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .fc_norm
    INC A                   ; total captured = 1 + opposite!
    LD (FC_CAP), A
    LD A, 3
    LD (FC_TYPE), A
    RET
.fc_norm:
    LD A, 1
    LD (FC_TYPE), A
    RET

; ============================================================================
; System Keys ([R] New Match, [M] 4/3-Stone Toggle) & Game State Machine
; ============================================================================
MC_CHECK_SYS_KEYS:
    ; [R] Reset
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    JR Z, .ck_m
    LD A, C
    OR A
    JR NZ, .ck_m
    LD A, 1
    CALL PLAY_SFX
    CALL MC_NEW_GAME
    RET
.ck_m:
    ; [M] Toggle 4-Stone Classic <-> 3-Stone Fast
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
    CALL MC_NEW_GAME
    RET

MC_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, MC_ST_PLAYER
    CP 1
    JP Z, MC_ST_SOWING
    CP 2
    JP Z, MC_ST_CPU
    ; State 3: GAME_OVER -> SPACE starts new match!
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
    CALL MC_NEW_GAME
    RET

; State 0: PLAYER_TURN
MC_ST_PLAYER:
    ; 1) Direct [1]..[6] pit selection & immediate sow!
    LD A, (V_KEY_NUM)
    LD B, A
    LD A, (V_OLD_NUM)
    LD C, A
    LD A, B
    LD (V_OLD_NUM), A
    OR A
    JR Z, .pl_lr
    LD A, C
    OR A
    JR NZ, .pl_lr
    DEC B                   ; pit 0..5
    LD A, B
    LD (G_CUR_PIT), A
    CALL TRY_PLAYER_SOW
    RET

.pl_lr:
    ; 2) Left / Right Pit Selection (0..5)
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    OR A
    JR NZ, .lr_d
    XOR A
    LD (V_REP_TMR), A
    JR .pl_act
.lr_d:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .lr_go
    DEC A
    LD (V_REP_TMR), A
    JR .pl_act
.lr_go:
    LD A, 7
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .lr_r
    LD A, (G_CUR_PIT)
    OR A
    JR NZ, .l1
    LD A, 6
.l1:
    DEC A
    LD (G_CUR_PIT), A
    JR .lr_ok
.lr_r:
    LD A, (G_CUR_PIT)
    INC A
    CP 6
    JR C, .r1
    XOR A
.r1:
    LD (G_CUR_PIT), A
.lr_ok:
    LD A, 6
    LD (SFX_PITCH), A
    CALL PLAY_SFX
    CALL COMPUTE_FORECAST
    CALL RENDER_FORECAST_ROW

.pl_act:
    ; 3) [SPACE] / [Z] / Trigger -> Sow G_CUR_PIT!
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
    CALL TRY_PLAYER_SOW
    RET

TRY_PLAYER_SOW:
    LD A, (G_CUR_PIT)
    LD E, A
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .tp_go
    LD A, 2
    CALL PLAY_SFX
    RET
.tp_go:
    LD (G_LAST_STN), A
    LD A, 1
    LD (G_LAST_SIDE), A
    LD A, (G_CUR_PIT)
    LD (G_LAST_PIT), A
    LD B, 0                 ; side = Player (0)
    CALL START_SOW_AB
    RET

; Begin Animated Stone-by-Stone Sowing from Pit A (0..12), Side B (0=Player, 1=CPU)!
START_SOW_AB:
    LD (SOW_POS), A
    LD E, A
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    LD (SOW_HAND), A
    LD (HL), 0
    LD A, B
    LD (SOW_SIDE), A
    LD A, 1
    LD (SOW_TMR), A         ; drop 1st stone on next frame!
    LD A, 3
    LD (G_BANNER), A        ; "SOWING..."
    LD A, 1
    LD (G_STATE), A         ; SOWING_ANIM
    CALL MC_RENDER_FULL
    RET

; State 1: Animated Stone-by-Stone Sowing!
MC_ST_SOWING:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (V_KEY_NUM)
    LD (V_OLD_NUM), A
    LD HL, SOW_TMR
    DEC (HL)
    RET NZ

    ; Advance SOW_POS counter-clockwise, skipping opponent's Store!
    LD A, (SOW_POS)
    INC A
    CP 14
    JR C, .sw_m
    XOR A
.sw_m:
    LD B, A
    LD A, (SOW_SIDE)
    OR A
    JR NZ, .sw_skc
    ; Player skips CPU Store (13)
    LD A, B
    CP 13
    JR NZ, .sw_ok
    XOR A
    LD B, A
    JR .sw_ok
.sw_skc:
    ; CPU skips Player Store (6)
    LD A, B
    CP 6
    JR NZ, .sw_ok
    LD B, 7
.sw_ok:
    LD A, B
    LD (SOW_POS), A
    LD E, B
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    INC (HL)                ; drop 1 stone!

    ; Rising marimba wooden tick SFX!
    LD A, B
    LD (SFX_PITCH), A
    LD A, 6
    CALL PLAY_SFX

    LD HL, SOW_HAND
    DEC (HL)
    JR Z, .sw_finish

    ; More stones in hand -> wait 5 frames & render active drop glow!
    LD A, 5
    LD (SOW_TMR), A
    CALL MC_RENDER_FULL
    RET

.sw_finish:
    ; All stones dropped! Evaluate Extra Turn, Opposite Capture & Game-End Sweep!
    LD A, (SOW_SIDE)
    OR A
    JR NZ, .fin_cpu

    ; --- Player Sowing Finished at SOW_POS ---
    LD A, (SOW_POS)
    CP 6
    JR NZ, .fp_cap
    ; PLAYER EXTRA TURN!!
    LD B, 1                 ; extra_turn = 1
    LD A, 1
    LD (G_BANNER), A
    LD A, 3
    CALL PLAY_SFX
    JP .fin_chk_end

.fp_cap:
    LD B, 0                 ; extra_turn = 0
    CP 6
    JR NC, .fp_norm
    LD E, A
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR NZ, .fp_norm
    ; Landed in own empty pit! Check opposite pit (12 - SOW_POS)!
    LD A, (SOW_POS)
    LD C, A
    LD A, 12
    SUB C
    LD E, A
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .fp_norm
    ; CAPTURE!!
    LD (HL), 0              ; clear opposite CPU pit
    INC A                   ; +1 own last stone
    LD (G_CAP_AMT), A
    LD HL, RAM_PITS + 6
    ADD A, (HL)
    LD (HL), A              ; add to Player Store!
    LD E, C
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD (HL), 0              ; clear landing pit
    LD A, 2
    LD (G_BANNER), A        ; "CAPTURE!!"
    LD A, 3
    CALL PLAY_SFX
    JP .fin_chk_end
.fp_norm:
    LD A, 4
    LD (G_BANNER), A        ; "CPU THINKING..."
    JP .fin_chk_end

.fin_cpu:
    ; --- CPU Sowing Finished at SOW_POS ---
    LD A, (SOW_POS)
    CP 13
    JR NZ, .fc_cap2
    ; CPU EXTRA TURN!!
    LD B, 1
    LD A, 5
    LD (G_BANNER), A
    LD A, 1
    CALL PLAY_SFX
    JP .fin_chk_end

.fc_cap2:
    LD B, 0
    CP 7
    JR C, .fc_norm2
    CP 13
    JR NC, .fc_norm2
    LD E, A
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR NZ, .fc_norm2
    LD A, (SOW_POS)
    LD C, A
    LD A, 12
    SUB C
    LD E, A
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .fc_norm2
    ; CPU CAPTURE!!
    LD (HL), 0
    INC A
    LD (G_CAP_AMT), A
    LD HL, RAM_PITS + 13
    ADD A, (HL)
    LD (HL), A
    LD E, C
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD (HL), 0
    LD A, 6
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    JR .fin_chk_end
.fc_norm2:
    XOR A
    LD (G_BANNER), A        ; "YOUR TURN!"

.fin_chk_end:
    ; Clear active drop marker
    LD A, $FF
    LD (SOW_POS), A

    ; Check Game-End Sweep: sum(0..5) == 0 OR sum(7..12) == 0!
    PUSH BC                 ; save B = extra_turn
    CALL SUM_PLAYER_PITS
    LD D, A
    CALL SUM_CPU_PITS
    LD E, A
    LD A, D
    OR A
    JR Z, .do_sweep
    LD A, E
    OR A
    JR Z, .do_sweep
    POP BC

    ; Not ended! Decide next turn based on SOW_SIDE & B (extra_turn)!
    LD A, (SOW_SIDE)
    OR A
    JR NZ, .nx_fc
    ; Player just sowed:
    LD A, B
    OR A
    JR NZ, .to_pl_keep
    ; Switch to CPU!
    LD A, 2
    LD (G_STATE), A
    LD A, 20
    LD (G_CPU_TMR), A
    CALL MC_RENDER_FULL
    RET
.to_pl_keep:
    XOR A
    LD (G_STATE), A
    CALL COMPUTE_FORECAST
    CALL MC_RENDER_FULL
    RET

.nx_fc:
    ; CPU just sowed:
    LD A, B
    OR A
    JR Z, .to_pl_new
    ; CPU Extra Turn!
    LD A, 2
    LD (G_STATE), A
    LD A, 20
    LD (G_CPU_TMR), A
    CALL MC_RENDER_FULL
    RET
.to_pl_new:
    LD HL, G_TURN
    INC (HL)
    XOR A
    LD (G_STATE), A
    CALL COMPUTE_FORECAST
    CALL MC_RENDER_FULL
    RET

.do_sweep:
    POP BC
    ; Sweep remaining Player pits into Store 6 & remaining CPU pits into Store 13!
    LD A, (RAM_PITS + 6)
    ADD A, D
    LD (RAM_PITS + 6), A
    LD A, (RAM_PITS + 13)
    ADD A, E
    LD (RAM_PITS + 13), A
    XOR A
    LD HL, RAM_PITS
    LD B, 6
.swp1: LD (HL), A
    INC HL
    DJNZ .swp1
    LD HL, RAM_PITS + 7
    LD B, 6
.swp2: LD (HL), A
    INC HL
    DJNZ .swp2

    ; Determine Winner: RAM_PITS[6] vs RAM_PITS[13]!
    LD A, (RAM_PITS + 6)
    LD HL, RAM_PITS + 13
    CP (HL)
    JR Z, .end_drw
    JR C, .end_los
    LD A, 1
    LD (G_WIN_SIDE), A
    LD A, 7
    LD (G_BANNER), A
    LD A, 4
    CALL PLAY_SFX
    JR .end_go
.end_los:
    LD A, 2
    LD (G_WIN_SIDE), A
    LD A, 8
    LD (G_BANNER), A
    LD A, 2
    CALL PLAY_SFX
    JR .end_go
.end_drw:
    LD A, 3
    LD (G_WIN_SIDE), A
    LD A, 9
    LD (G_BANNER), A
    LD A, 3
    CALL PLAY_SFX
.end_go:
    LD A, 3
    LD (G_STATE), A
    CALL COMPUTE_FORECAST
    CALL MC_RENDER_FULL
    RET

SUM_PLAYER_PITS:
    LD HL, RAM_PITS
    LD B, 6
    XOR A
.sp_l: ADD A, (HL)
    INC HL
    DJNZ .sp_l
    RET

SUM_CPU_PITS:
    LD HL, RAM_PITS + 7
    LD B, 6
    XOR A
.sc_l: ADD A, (HL)
    INC HL
    DJNZ .sc_l
    RET

; ============================================================================
; State 2: Smart Tactical CPU AI (Extra-Turn Chains, Captures & Disruption!)
; ============================================================================
MC_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD A, (V_KEY_NUM)
    LD (V_OLD_NUM), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ

    CALL CPU_PICK_BEST_PIT  ; -> A = pit 7..12
    LD (G_LAST_PIT), A
    LD E, A
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    LD (G_LAST_STN), A
    LD A, 2
    LD (G_LAST_SIDE), A
    LD A, (G_LAST_PIT)
    LD B, 1                 ; side = CPU (1)
    CALL START_SOW_AB
    RET

; Evaluate all 6 CPU pits (7..12) via exact RAM_SIM dry-run -> returns A = best pit 7..12!
CPU_PICK_BEST_PIT:
    XOR A
    LD (AI_BEST_SC), A
    LD A, 7
    LD (AI_BEST_PIT), A

    LD B, 7                 ; pit = 7..12
.cp_l:
    LD E, B
    LD D, 0
    LD HL, RAM_PITS
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, .cp_nx

    ; Copy RAM_PITS -> RAM_SIM
    PUSH BC
    LD HL, RAM_PITS
    LD DE, RAM_SIM
    LD BC, 14
    LDIR
    POP BC

    ; Dry-run CPU sow from pit B!
    LD E, B
    LD D, 0
    LD HL, RAM_SIM
    ADD HL, DE
    LD D, (HL)              ; D = stones
    LD (HL), 0
    LD C, B                 ; C = pos
.cs_l:
    INC C
    LD A, C
    CP 6                    ; skip Player Store (6)!
    JR NZ, .cs_m
    LD C, 7
    JR .cs_ok
.cs_m:
    CP 14
    JR C, .cs_ok
    LD C, 0
.cs_ok:
    PUSH DE
    LD E, C
    LD D, 0
    LD HL, RAM_SIM
    ADD HL, DE
    INC (HL)
    POP DE
    DEC D
    JR NZ, .cs_l

    ; Score outcome: Base = 20 + StoreGain*6 + RNG(0..3)
    LD A, (RAM_SIM + 13)
    LD HL, RAM_PITS + 13
    SUB (HL)                ; store gain
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D                ; *6
    ADD A, 20
    LD D, A                 ; D = score
    CALL NEXT_RNG
    AND 3
    ADD A, D
    LD D, A

    ; Priority 1: FREE EXTRA TURN (C == 13)! +80 (plus slight bonus for higher pit 12..7 so chains execute cleanly!)
    LD A, C
    CP 13
    JR NZ, .cs_cap
    LD A, D
    ADD A, 80
    ADD A, B                ; prefer pit closer to Store 13 (12 > 11 > ... > 7) for optimal chain order!
    LD D, A
    JR .cs_cmp

.cs_cap:
    ; Priority 2: OPPOSITE CAPTURE (7 <= C <= 12 && RAM_SIM[C] == 1 && RAM_SIM[12-C] > 0)!
    CP 7
    JR C, .cs_cmp
    LD E, C
    LD H, 0
    LD L, E
    PUSH DE
    LD DE, RAM_SIM
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP 1
    JR NZ, .cs_cmp
    LD A, 12
    SUB C
    LD E, A
    LD H, 0
    LD L, E
    PUSH DE
    LD DE, RAM_SIM
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR A
    JR Z, .cs_cmp
    ; Capture bonus = +45 + opp*4!
    ADD A, A
    ADD A, A
    ADD A, 45
    ADD A, D
    JR NC, .cc_ok
    LD A, 250
.cc_ok:
    LD D, A

.cs_cmp:
    LD A, (AI_BEST_SC)
    CP D
    JR NC, .cp_nx
    LD A, D
    LD (AI_BEST_SC), A
    LD A, B
    LD (AI_BEST_PIT), A

.cp_nx:
    INC B
    LD A, B
    CP 13
    JP C, .cp_l

    LD A, (AI_BEST_PIT)
    RET

; ============================================================================
; Full-Screen 32x24 Carved Mahogany Mancala Renderer + 60-Col Slim Font!
; ============================================================================
MC_RENDER_FULL:
    ; 1) Clear PNT to Dark Warm Slate (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold Rails (Row 1, Row 16, Row 22)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Assign 60-Col Slim Font Strips:
    ;   Row 0  (Bank 0 224..255): Top HUD
    ;   Row 2  (Bank 0 160..191): Static Board Store/Flow Headers
    ;   Row 15 (Bank 1 192..223): Static "[1]..[6] SOW -->" Labels
    ;   Row 18 (Bank 2 128..159): Action / Bonus / Capture Banner
    ;   Row 19 (Bank 2 160..191): Live Sowing Forecast!
    ;   Row 20 (Bank 2 192..223): Last Move & Mode Info
    ;   Row 23 (Bank 2 224..255): Static Control Guide
    LD HL, RAM_PNT + 0*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 2*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 15*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 18*32
    LD A, 128
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 19*32
    LD A, 160
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 20*32
    LD A, 192
    LD B, 32
    CALL FILL_SEQ_N
    LD HL, RAM_PNT + 23*32
    LD A, 224
    LD B, 32
    CALL FILL_SEQ_N

    ; 2) Draw Carved Mahogany Board Base (Rows 3..14, cols 1..30)!
    ;    Row 3 = Top Bevel (tile 5), Row 14 = Bottom Bevel (tile 6)
    LD HL, RAM_PNT + 3*32 + 1
    LD DE, RAM_PNT + 3*32 + 2
    LD BC, 29
    LD (HL), 5
    LDIR
    LD HL, RAM_PNT + 14*32 + 1
    LD DE, RAM_PNT + 14*32 + 2
    LD BC, 29
    LD (HL), 6
    LDIR

    ;    Rows 4..13 = Teak Wood (tile 4) inside cols 2..29, Left Rail (tile 7) at col 1, Right Rail (tile 8) at col 30!
    LD B, 4
.wd_l:
    LD A, B
    CALL PNT_ROW_HL
    INC HL                  ; col 1
    LD (HL), 7
    INC HL                  ; col 2
    PUSH HL
    POP DE
    INC DE
    PUSH BC
    LD (HL), 4
    LD BC, 27
    LDIR
    POP BC
    LD (HL), 4              ; wait: LDIR leaves HL at col 29 -> set col 30!
    INC HL
    LD (HL), 8              ; col 30 right rail
    INC B
    LD A, B
    CP 14
    JR C, .wd_l

    ; 3) Draw Center Counter-Clockwise Flow Arrows on Rows 8..9 (cols 8,11,14,17,20,23)!
    LD B, 0
.ar_l:
    LD A, B
    ADD A, B
    ADD A, B
    ADD A, 8                ; center col of each 3-tile pit (8,11,14,17,20,23)
    LD E, A
    LD D, 0
    LD HL, RAM_PNT + 8*32
    ADD HL, DE
    LD (HL), 9              ; CPU '←'
    LD HL, RAM_PNT + 9*32
    ADD HL, DE
    LD (HL), 10             ; Player '→'
    INC B
    LD A, B
    CP 6
    JR C, .ar_l

    ; 4) Draw Both Tall 4x10 Grand Stores!
    ;    Left = CPU Store (pit 13) at cols 2..5, Rows 4..13
    LD A, (RAM_PITS + 13)
    LD C, 2                 ; left col
    LD D, 13                ; pit idx
    CALL DRAW_GRAND_STORE
    ;    Right = Player Store (pit 6) at cols 26..29, Rows 4..13
    LD A, (RAM_PITS + 6)
    LD C, 26                ; left col
    LD D, 6                 ; pit idx
    CALL DRAW_GRAND_STORE

    ; 5) Draw 6 CPU Bowls (pits 12..7 left-to-right on Rows 5..7) + White-on-Red counts on Row 4!
    LD B, 0                 ; visual slot 0..5 -> pit = 12 - B
.cb_l:
    PUSH BC
    LD A, 12
    SUB B
    LD D, A
    LD E, A
    LD H, 0
    LD L, E
    PUSH DE
    LD DE, RAM_PITS
    ADD HL, DE
    POP DE
    LD A, (HL)              ; A = stone count
    LD (TMP_0), A
    ; Screen col = 7 + B*3
    LD A, B
    ADD A, B
    ADD A, B
    ADD A, 7
    LD C, A                 ; C = top-left col of 3x3 bowl
    ; Draw 2-digit CPU count on Row 4 at (col, col+1) using digits 32..41!
    LD A, (TMP_0)
    PUSH BC
    PUSH DE
    LD B, 4                 ; row 4
    LD E, 32                ; digit base 32
    CALL DRAW_2DIG_RC
    POP DE
    POP BC
    ; Draw 24x24 (3x3) carved bowl on Rows 5..7 at col C!
    LD A, (TMP_0)
    LD B, 5                 ; top row 5
    CALL DRAW_BOWL_3X3
    POP BC
    INC B
    LD A, B
    CP 6
    JR C, .cb_l

    ; 6) Draw 6 Player Bowls (pits 0..5 left-to-right on Rows 10..12) + Yellow-on-Green counts on Row 13!
    LD B, 0                 ; pit 0..5
.pb_l:
    PUSH BC
    LD D, B                 ; D = pit index (0..5)
    LD E, B
    LD H, 0
    LD L, E
    PUSH DE
    LD DE, RAM_PITS
    ADD HL, DE
    POP DE
    LD A, (HL)
    LD (TMP_0), A
    LD A, B
    ADD A, B
    ADD A, B
    ADD A, 7
    LD C, A                 ; col
    ; Draw 2-digit Player count on Row 13 at (col, col+1) using digits 42..51!
    LD A, (TMP_0)
    PUSH BC
    PUSH DE
    LD B, 13                ; row 13
    LD E, 42                ; digit base 42
    CALL DRAW_2DIG_RC
    POP DE
    POP BC
    ; Draw 24x24 (3x3) carved bowl on Rows 10..12 at col C!
    LD A, (TMP_0)
    LD B, 10                ; top row 10
    CALL DRAW_BOWL_3X3
    POP BC
    INC B
    LD A, B
    CP 6
    JR C, .pb_l

    ; 7) Render Dynamic 60-Col Slim Font Rows!
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_BANNER_AND_LAST
    CALL RENDER_FORECAST_ROW

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Draw 4x10 Grand Store at cols C..C+3, Rows 4..13 with A stones and pit ID D!
DRAW_GRAND_STORE:
    LD (TMP_0), A           ; stone count (0..48)
    LD (TMP_1), A
    ; Top row (Row 4): TL (12), TC_0 (16), TC_0 (16), TR (13)
    LD A, 4
    CALL PNT_ROW_HL
    LD E, C
    LD D, 0
    ADD HL, DE
    LD (HL), 12
    INC HL
    LD (HL), 16
    INC HL
    LD (HL), 16
    INC HL
    LD (HL), 13

    ; Bottom row (Row 13): BL (14), BC_0 (17), BC_0 (17), BR (15)
    LD A, 13
    CALL PNT_ROW_HL
    LD E, C
    LD D, 0
    ADD HL, DE
    LD (HL), 14
    INC HL
    LD (HL), 17
    INC HL
    LD (HL), 17
    INC HL
    LD (HL), 15

    ; Interior Rows 5..12 (8 rows): ML_0(18), inner1, inner2, MR_0(19)
    ;   Row 8 holds the crisp 2-digit Store Score Plaque (52..61)!
    ;   Rows 12,11,10,9,7,6,5 fill with stacked jewel pairs (29/30) as stone count rises (1 row per 3 stones)!
    LD B, 5                 ; screen row 5..12
.gs_r:
    PUSH BC
    LD A, B
    CALL PNT_ROW_HL
    LD E, C
    LD D, 0
    ADD HL, DE
    LD (HL), 18             ; Left curved inner edge
    INC HL
    ; Decide jewel fill for rows != 8: threshold = (13 - row) * 3 - 2 (Row 12 needs >=1, Row 11 >=4, Row 10 >=7, Row 9 >=10, Row 7 >=14, Row 6 >=18, Row 5 >=22!)
    LD A, B
    CP 8
    JR Z, .gs_scr
    LD A, 13
    SUB B                   ; 1..8 (bottom=1, top=8)
    ADD A, A
    ADD A, A                ; *4
    SUB 3                   ; 1, 5, 9, 13, 17, 21, 25, 29
    LD E, A
    LD A, (TMP_0)
    CP E
    JR C, .gs_emp
    ; Alternate jewel tile 29 & 30!
    LD A, B
    AND 1
    ADD A, 29
    LD (HL), A
    INC HL
    LD A, B
    INC A
    AND 1
    ADD A, 29
    LD (HL), A
    INC HL
    JR .gs_rt
.gs_emp:
    LD (HL), 11             ; Dark empty basin
    INC HL
    LD (HL), 11
    INC HL
    JR .gs_rt
.gs_scr:
    ; Row 8: Draw 2-digit crystal Store Score (52..61) at cols C+1, C+2!
    LD A, (TMP_0)
    LD E, 0
.gd10:
    CP 10
    JR C, .gdo
    SUB 10
    INC E
    JR .gd10
.gdo:
    ADD A, 52               ; ones tile
    LD D, A
    LD A, E
    ADD A, 52               ; tens tile
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
.gs_rt:
    LD (HL), 19             ; Right curved inner edge
    POP BC
    INC B
    LD A, B
    CP 13
    JR C, .gs_r
    RET

; Draw 2-digit count A at (Row=B, Col=C, C+1) using digit tile base E!
DRAW_2DIG_RC:
    PUSH AF
    PUSH DE
    LD A, B
    CALL PNT_ROW_HL
    POP DE
    LD B, 0
    ADD HL, BC              ; HL = row*32 + C
    POP AF
    LD B, 0
.d2t: CP 10
    JR C, .d2o
    SUB 10
    INC B
    JR .d2t
.d2o:
    ADD A, E                ; ones tile
    LD C, A
    LD A, B
    ADD A, E                ; tens tile
    LD (HL), A
    INC HL
    LD (HL), C
    RET

; Draw 24x24 (3x3 tile) Carved Wooden Bowl with multicolored glossy gemstones!
;   Input: A = stone count (0..48), B = top screen row (5 or 10), C = left screen col, D = pit ID (0..12)
;   Visual mapping (5 inner tiles: TC, ML, MC, MR, BC):
;     0: TC_0, ML_0, 11(emp), MR_0, BC_0
;     1: TC_0, ML_0, MC_1,    MR_0, BC_0
;     2: TC_0, ML_1, 11(emp), MR_1, BC_0
;     3: TC_0, ML_1, MC_1,    MR_1, BC_0
;     4: TC_0, ML_1, MC_2,    MR_1, BC_0   (4 distinct glossy gems!)
;     5: TC_1, ML_1, MC_2,    MR_1, BC_0
;     6: TC_1, ML_1, MC_2,    MR_1, BC_1
;     7: TC_1, ML_1, MC_3,    MR_1, BC_1
;    8+: TC_1, ML_2, MC_3,    MR_2, BC_1   (9 sparkling 4-color gems!)
BOWL_LUT:
    ; 5 bytes per count 0..8: [TC, ML, MC, MR, BC]
    DB 16, 18, 11, 19, 17   ; 0 stones
    DB 16, 18, 24, 19, 17   ; 1 stone
    DB 16, 22, 11, 23, 17   ; 2 stones
    DB 16, 22, 24, 23, 17   ; 3 stones
    DB 16, 22, 25, 23, 17   ; 4 stones
    DB 20, 22, 25, 23, 17   ; 5 stones
    DB 20, 22, 25, 23, 21   ; 6 stones
    DB 20, 22, 26, 23, 21   ; 7 stones
    DB 20, 27, 26, 28, 21   ; 8+ stones

DRAW_BOWL_3X3:
    ; Clamp stone count A to 0..8
    CP 8
    JR C, .bw_ok
    LD A, 8
.bw_ok:
    ; IX = BOWL_LUT + A*5
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, E                ; A*5
    LD E, A
    LD A, D
    LD (TMP_5), A           ; save pit ID
    LD D, 0
    LD IX, BOWL_LUT
    ADD IX, DE

    ; Row B+0: TL(12), TC(IX+0), TR(13)
    LD A, B
    CALL PNT_ROW_HL
    LD E, C
    LD D, 0
    ADD HL, DE
    LD (HL), 12
    INC HL
    LD A, (IX+0)
    LD (HL), A
    INC HL
    LD (HL), 13

    ; Row B+1: ML(IX+1), MC(IX+2 — or Active Drop Sparkle 31 if SOW_POS == pit ID!), MR(IX+3)
    LD DE, 30
    ADD HL, DE
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (SOW_POS)
    LD E, A
    LD A, (TMP_5)
    CP E
    LD A, 31                ; Active sowing drop sparkle!
    JR Z, .bw_mc
    LD A, (IX+2)
.bw_mc:
    LD (HL), A
    INC HL
    LD A, (IX+3)
    LD (HL), A

    ; Row B+2: BL(14), BC(IX+4), BR(15)
    LD DE, 30
    ADD HL, DE
    LD (HL), 14
    INC HL
    LD A, (IX+4)
    LD (HL), A
    INC HL
    LD (HL), 15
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
; Dynamic 60-Col Slim Font HUD, Banner & Real-Time Forecast Panels!
; ============================================================================
RENDER_TOP_HUD_SLIM:
    ; Exact tile-aligned multi-color Top HUD:
    ;   col 0..7   (x=4):   MANCALA  (White  $F1)
    ;   col 8..14  (x=64):  YOU:00   (Green  $31)
    ;   col 15..22 (x=120): CPU:00   (Red    $91)
    ;   col 23..31 (x=184): TURN:001 (Yellow $B1)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_YOU_L
    CALL APP_STR_DE
    LD A, (RAM_PITS + 6)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 64
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_CPU_L
    CALL APP_STR_DE
    LD A, (RAM_PITS + 13)
    CALL APP_DEC2_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 120
    CALL SLIM_DRAW_STR

    LD DE, RAM_STR_BUF
    LD HL, STR_TRN_L
    CALL APP_STR_DE
    LD A, (G_TURN)
    CALL APP_DEC3_A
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
    LD A, $B1
    CALL VDP_FILLVM
    EI
    RET

RENDER_BANNER_AND_LAST:
    ; --- Row 18 (Bank 2 128..159): Primary Banner ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_BANNER)
    OR A
    JR NZ, .b1
    LD HL, STR_BN_YOU
    CALL APP_STR_DE
    LD C, $31
    JP .b_up
.b1: CP 1
    JR NZ, .b2
    LD HL, STR_BN_PEX
    CALL APP_STR_DE
    LD C, $B1
    JP .b_up
.b2: CP 2
    JR NZ, .b3
    LD HL, STR_BN_PCP1
    CALL APP_STR_DE
    LD A, (G_CAP_AMT)
    CALL APP_DEC2_DE
    LD HL, STR_BN_PCP2
    CALL APP_STR_DE
    LD C, $B1
    JP .b_up
.b3: CP 3
    JR NZ, .b4
    LD HL, STR_BN_SOW
    CALL APP_STR_DE
    LD A, (SOW_HAND)
    CALL APP_DEC2_DE
    LD C, $71
    JP .b_up
.b4: CP 4
    JR NZ, .b5
    LD HL, STR_BN_CPU
    CALL APP_STR_DE
    LD C, $71
    JP .b_up
.b5: CP 5
    JR NZ, .b6
    LD HL, STR_BN_CEX
    CALL APP_STR_DE
    LD C, $91
    JP .b_up
.b6: CP 6
    JR NZ, .b7
    LD HL, STR_BN_CCP1
    CALL APP_STR_DE
    LD A, (G_CAP_AMT)
    CALL APP_DEC2_DE
    LD HL, STR_BN_CCP2
    CALL APP_STR_DE
    LD C, $91
    JP .b_up
.b7: CP 7
    JR NZ, .b8
    LD HL, STR_BN_WIN
    CALL APP_STR_DE
    LD C, $31
    JP .b_up
.b8: CP 8
    JR NZ, .b9
    LD HL, STR_BN_LOS
    CALL APP_STR_DE
    LD C, $91
    JR .b_up
.b9:
    LD HL, STR_BN_DRW
    CALL APP_STR_DE
    LD C, $B1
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

    ; --- Row 20 (Bank 2 192..223): Last Move + Mode ---
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_LAST_SIDE)
    OR A
    JR NZ, .lm_has
    LD HL, STR_LM_RUL
    CALL APP_STR_DE
    JR .lm_md
.lm_has:
    CP 1
    JR NZ, .lm_c
    LD HL, STR_LM_P
    CALL APP_STR_DE
    LD A, (G_LAST_PIT)
    ADD A, '1'
    LD (DE), A
    INC DE
    JR .lm_cnt
.lm_c:
    LD HL, STR_LM_C
    CALL APP_STR_DE
    LD A, (G_LAST_PIT)
    SUB 7                   ; 0..5 -> 'A'..'F'
    ADD A, 'A'
    LD (DE), A
    INC DE
.lm_cnt:
    LD A, '('
    LD (DE), A
    INC DE
    LD A, (G_LAST_STN)
    CALL APP_DEC2_DE
    LD A, ')'
    LD (DE), A
    INC DE
.lm_md:
    LD A, (G_MODE)
    OR A
    LD HL, STR_MD_4
    JR Z, .md_a
    LD HL, STR_MD_3
.md_a:
    CALL APP_STR_DE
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

; Row 19 (Bank 2 160..191): LIVE SOWING FORECAST!
RENDER_FORECAST_ROW:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_STATE)
    CP 3
    JR NZ, .rf_act
    ; Game Over final score breakdown!
    LD HL, STR_FIN_1
    CALL APP_STR_DE
    LD A, (RAM_PITS + 6)
    CALL APP_DEC2_DE
    LD HL, STR_FIN_2
    CALL APP_STR_DE
    LD A, (RAM_PITS + 13)
    CALL APP_DEC2_DE
    LD HL, STR_FIN_3
    CALL APP_STR_DE
    LD C, $B1
    JP .rf_up

.rf_act:
    OR A
    JR Z, .rf_pl
    ; CPU / Sowing animation -> show rules tip
    LD HL, STR_FC_WAIT
    CALL APP_STR_DE
    LD C, $E1
    JP .rf_up

.rf_pl:
    ; "PIT #3 (04) -> YOUR STORE! [EXTRA TURN!!]"
    LD HL, STR_FC_P
    CALL APP_STR_DE
    LD A, (G_CUR_PIT)
    ADD A, '1'
    LD (DE), A
    INC DE
    LD A, ' '
    LD (DE), A
    INC DE
    LD A, '('
    LD (DE), A
    INC DE
    LD A, (G_CUR_PIT)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, RAM_PITS
    ADD HL, DE
    POP DE
    LD A, (HL)
    CALL APP_DEC2_DE
    LD A, ')'
    LD (DE), A
    INC DE

    LD A, (FC_TYPE)
    OR A
    JR NZ, .rf_nz
    LD HL, STR_FC_EMP
    CALL APP_STR_DE
    LD C, $91
    JP .rf_up
.rf_nz:
    CP 2
    JR NZ, .rf_cap
    LD HL, STR_FC_EXT
    CALL APP_STR_DE
    LD C, $31               ; Light Green EXTRA TURN!
    JP .rf_up
.rf_cap:
    CP 3
    JR NZ, .rf_nrm
    LD HL, STR_FC_CP1
    CALL APP_STR_DE
    LD A, (FC_DST)
    ADD A, '1'
    LD (DE), A
    INC DE
    LD HL, STR_FC_CP2
    CALL APP_STR_DE
    LD A, (FC_CAP)
    CALL APP_DEC2_DE
    LD HL, STR_FC_CP3
    CALL APP_STR_DE
    LD C, $B1               ; Bright Yellow CAPTURE!!
    JR .rf_up
.rf_nrm:
    LD HL, STR_FC_TO
    CALL APP_STR_DE
    LD A, (FC_DST)
    CP 6
    JR C, .rf_yp
    LD HL, STR_FC_CPIT
    CALL APP_STR_DE
    LD A, (FC_DST)
    SUB 7
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD C, $71
    JR .rf_up
.rf_yp:
    LD HL, STR_FC_YPIT
    CALL APP_STR_DE
    LD A, (FC_DST)
    ADD A, '1'
    LD (DE), A
    INC DE
    LD C, $71
.rf_up:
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

APP_DEC3_A:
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
; Sprites: 24x24 Active Bowl Selector (4 corners) + Blinking Forecast Star (1 sprite)!
;   Max 3 sprites per scanline -> 100% TMS9918A hardware safe!
; ============================================================================
MC_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    OR A
    JR NZ, .sat_end

    ; 1) 24x24 Selector Corners around Player Pit G_CUR_PIT (col = 7+p*3, row = 10..12)
    LD A, (G_CUR_PIT)
    LD C, A
    ADD A, C
    ADD A, C                ; p*3
    ADD A, 7
    ADD A, A
    ADD A, A
    ADD A, A                ; X = (7 + p*3)*8
    LD E, A
    LD D, 10*8 - 1          ; Y = 79
    LD A, (V_FRAME)
    AND 16
    LD C, $0F               ; Bright White
    JR Z, .sc1
    LD C, $07               ; Cyan
.sc1:
    ; TL (0)
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    ; TR (1) at X+16
    LD (HL), D
    INC HL
    LD A, E
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    ; BL (2) at Y+16
    LD A, D
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    ; BR (3) at Y+16, X+16
    LD A, D
    ADD A, 16
    LD (HL), A
    INC HL
    LD A, E
    ADD A, 16
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL

    ; 2) Blinking Forecast Landing Star Sprite (SGT 4) on destination pit/store (if FC_TYPE > 0)!
    LD A, (FC_TYPE)
    OR A
    JR Z, .sat_end
    LD A, (V_FRAME)
    AND 8
    JR Z, .sat_end
    LD A, (FC_DST)
    CALL PIT_TO_CENTER_DE   ; -> D = Y, E = X
    LD (HL), D
    INC HL
    LD (HL), E
    INC HL
    LD (HL), 4              ; Forecast Star!
    INC HL
    LD A, (FC_TYPE)
    CP 2
    LD A, $03               ; Light Green star for EXTRA TURN!
    JR Z, .st_c
    CP 3
    LD A, $0B               ; Bright Yellow star for CAPTURE!
    JR Z, .st_c
    LD A, $0F               ; White star for normal landing!
.st_c:
    LD (HL), A
    INC HL

.sat_end:
    LD (HL), $D0
    RET

; Map Pit 0..13 -> Center Sprite (D = Y, E = X)!
PIT_TO_CENTER_DE:
    CP 6
    JR Z, .pc_p6
    CP 13
    JR Z, .pc_p13
    CP 6
    JR C, .pc_pl
    ; CPU pit 7..12 -> visual slot = 12 - A, row = 6!
    LD B, A
    LD A, 12
    SUB B
    LD B, A
    ADD A, B
    ADD A, B
    ADD A, 8
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 6*8 - 1
    RET
.pc_pl:
    ; Player pit 0..5 -> row = 11!
    LD B, A
    ADD A, B
    ADD A, B
    ADD A, 8
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 11*8 - 1
    RET
.pc_p6:
    LD E, 27*8 + 4
    LD D, 6*8 - 1
    RET
.pc_p13:
    LD E, 3*8 + 4
    LD D, 6*8 - 1
    RET

MC_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 24
    OTIR
    RET

; ============================================================================
; Input ([L/R], [SPACE]/[Z], Direct [1]..[6], [M] Mode, [R] New), Marimba PSG, RNG, VDP
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_ACT), A
    LD (V_KEY_NUM), A
    LD (V_KEY_MODE), A
    LD (V_KEY_RST), A

    ; Row 0: Direct keys '1'..'6' (bits 1..6)
    XOR A
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .n2
    LD A, 1
    LD (V_KEY_NUM), A
    JR .dn_n
.n2: BIT 2, B
    JR NZ, .n3
    LD A, 2
    LD (V_KEY_NUM), A
    JR .dn_n
.n3: BIT 3, B
    JR NZ, .n4
    LD A, 3
    LD (V_KEY_NUM), A
    JR .dn_n
.n4: BIT 4, B
    JR NZ, .n5
    LD A, 4
    LD (V_KEY_NUM), A
    JR .dn_n
.n5: BIT 5, B
    JR NZ, .n6
    LD A, 5
    LD (V_KEY_NUM), A
    JR .dn_n
.n6: BIT 6, B
    JR NZ, .dn_n
    LD A, 6
    LD (V_KEY_NUM), A
.dn_n:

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
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 2, B
    JR NZ, .nm
    LD A, 1
    LD (V_KEY_MODE), A
.nm:
    BIT 7, B
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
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

MC_PSG_UPDATE:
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
    ; SFX 2: Low wooden thud / defeat
    LD A, 4
    LD E, $B0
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
    LD E, $48
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    ; Extra Turn / Capture bright chime!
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
    ; Victory arpeggio!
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
    ; Rising wooden marimba pebble drop (pitch depends on pit index SFX_PITCH!)
    LD A, (SFX_PITCH)
    AND 15
    ADD A, A
    LD B, A
    LD A, $4A
    SUB B
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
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
    LD A, 7
    LD (SFX_TMR), A
    RET
.stl:
    LD A, 18
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 3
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
    ADD A, 13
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
STR_TITLE:     DB "MANCALA", 0
STR_YOU_L:     DB "YOU:", 0
STR_CPU_L:     DB "CPU:", 0
STR_TRN_L:     DB "TURN:", 0

STR_HDR_CS:    DB "CPU STORE", 0
STR_HDR_CP:    DB "CPU PITS (F..A)  <-- SOW", 0
STR_HDR_YS:    DB "YOUR STORE", 0

STR_P1:        DB "[1]", 0
STR_P2:        DB "[2]", 0
STR_P3:        DB "[3]", 0
STR_P4:        DB "[4]", 0
STR_P5:        DB "[5]", 0
STR_P6:        DB "[6]", 0
STR_SOW_R:     DB "SOW -->", 0

STR_BN_YOU:    DB "YOUR TURN! PICK PIT [1-6 / L-R] & [SPACE] TO SOW!", 0
STR_BN_PEX:    DB "EXTRA TURN!! LAST STONE LANDED IN YOUR STORE!", 0
STR_BN_PCP1:   DB "CAPTURE!! YOU STOLE ", 0
STR_BN_PCP2:   DB " STONES INTO YOUR STORE!", 0
STR_BN_SOW:    DB "SOWING COUNTER-CLOCKWISE... STONES IN HAND: ", 0
STR_BN_CPU:    DB "CPU IS CHOOSING A PIT TO SOW...", 0
STR_BN_CEX:    DB "CPU EXTRA TURN! CPU LANDED IN ITS STORE!", 0
STR_BN_CCP1:   DB "ALERT! CPU CAPTURED ", 0
STR_BN_CCP2:   DB " STONES FROM YOUR PIT!", 0
STR_BN_WIN:    DB "VICTORY!! YOU WON THE MANCALA MATCH! [SPACE] NEW", 0
STR_BN_LOS:    DB "DEFEAT! CPU COLLECTED MORE STONES! [SPACE] RETRY", 0
STR_BN_DRW:    DB "DRAW GAME!! EQUAL STONES IN BOTH STORES! [SPACE]", 0

STR_FC_P:      DB "FORECAST PIT #", 0
STR_FC_EMP:    DB " -- EMPTY PIT (CHOOSE ANOTHER!)", 0
STR_FC_EXT:    DB " -> YOUR STORE! [EXTRA TURN!!]", 0
STR_FC_CP1:    DB " -> EMPTY PIT #", 0
STR_FC_CP2:    DB "! [CAPTURE +", 0
STR_FC_CP3:    DB "!]", 0
STR_FC_TO:     DB " -> LANDS IN ", 0
STR_FC_YPIT:   DB "YOUR PIT #", 0
STR_FC_CPIT:   DB "CPU PIT ", 0
STR_FC_WAIT:   DB "RULE: LAND IN STORE = FREE TURN  --  EMPTY = STEAL!", 0

STR_FIN_1:     DB "FINAL SCORE:  YOUR STORE ", 0
STR_FIN_2:     DB "  VS  CPU STORE ", 0
STR_FIN_3:     DB "!", 0

STR_LM_RUL:    DB "STORE = EXTRA TURN, OWN EMPTY = STEAL OPPOSITE", 0
STR_LM_P:      DB "LAST: YOU SOWED #", 0
STR_LM_C:      DB "LAST: CPU SOWED ", 0
STR_MD_4:      DB "  --  4-STONE", 0
STR_MD_3:      DB "  --  3-STONE", 0
STR_GUIDE:     DB "[L/R] PIT  [SPACE / 1-6] SOW  [M] 3/4 STONES  [R] NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/mancala_assets/mc_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/mancala_assets/mc_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/mancala_assets/mc_pct.bin"
"""

def build_mancala():
    src = make_mancala_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_mancala.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_mancala.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_mancala.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_mancala()
