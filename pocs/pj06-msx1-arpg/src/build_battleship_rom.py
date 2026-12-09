#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#11) — NAVAL BATTLESHIP (Full-Screen 32x24 + 60-Col Slim Font, MSX1 SCREEN 2)
Authentic 10x10 Dual-Grid Naval Combat vs Smart Hunt/Target CPU AI on MSX1 (32KB Flat ROM):
  - Twin 10x10 Naval Radar Grids side-by-side (Left: Enemy Target Radar, Right: Your Fleet Defense)
  - 5 Official Classic Warships (Carrier 5, Battleship 4, Cruiser 3, Submarine 3, Destroyer 2 = 17 cells)
    rendered with directional steel Bow/Mid-Turret/Stern hull tiles — ZERO color clash!
  - Flexible Fleet Deployment: Manual placement ([ARW] move, [T] rotate H/V, [SPACE] place) with
    real-time BG-tile Ghost Preview (zero TMS9918A 4-sprite-per-line dropout even on 5-cell Carrier!)
    OR instant [A] AUTO-DEPLOY to jump straight into combat!
  - Smart Hunt/Target CPU AI: checkerboard parity search in Hunt Mode, axis-locking orthogonal
    finish in Target Mode!
  - High-Density 60-Column Proportional Slim Font (DATA_FONT_SLIM) for HUD, Live Tactical Log,
    5-Ship Fleet Health Roster & Aiming Telemetry!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_battleship_z80():
    return """; PJ06 #9-11 NAVAL BATTLESHIP — Full-Screen 32x24 + 60-Col Slim Font (MSX1 SCREEN 2 32KB Flat ROM)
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

; Grid cell encoding (sq = r*16 + c, r=0..9, c=0..9):
;   bits 0..2: ship_id (0=water, 1..5=Car/Bat/Cru/Sub/Des)
;   bits 3..5: hull_shape (0=HBow, 1=HMid, 2=HStern, 3=VBow, 4=VMid, 5=VStern)
;   bit 6 ($40): SHOT fired
;   bit 7 ($80): SUNK
RAM_P_GRID  EQU $C000   ; 160B Player Fleet Grid
RAM_E_GRID  EQU $C100   ; 160B Enemy Fleet Grid
RAM_P_HP    EQU $C200   ; 5B Player ship remaining HP [5,4,3,3,2]
RAM_E_HP    EQU $C208   ; 5B Enemy ship remaining HP [5,4,3,3,2]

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
V_KEY_ROT   EQU $D008   ; T key (Rotate H/V)
V_KEY_AUTO  EQU $D009   ; A key (Auto-Deploy)
V_KEY_RST   EQU $D00A   ; R key (New Battle)
V_OLD_ACT   EQU $D00B
V_OLD_ROT   EQU $D00C
V_OLD_AUTO  EQU $D00D
V_OLD_RST   EQU $D00E
V_REP_TMR   EQU $D00F

; Game State: 0=DEPLOY, 1=PLAYER_TURN, 2=CPU_WAIT, 3=GAME_OVER
G_STATE     EQU $D010
G_CUR_R     EQU $D011   ; 0..9
G_CUR_C     EQU $D012   ; 0..9
G_DEP_IDX   EQU $D013   ; 0..4 ship index being deployed
G_DEP_DIR   EQU $D014   ; 0=Horizontal, 1=Vertical
G_SHOTS     EQU $D015   ; Player shots fired (0..100)
G_P_HITS    EQU $D016   ; Player hits landed (0..17)
G_C_HITS    EQU $D017   ; CPU hits landed (0..17)
G_E_ALIVE   EQU $D018   ; Enemy ships alive (5..0)
G_P_ALIVE   EQU $D019   ; Player ships alive (5..0)
G_CPU_TMR   EQU $D01A   ; CPU fire beat timer
G_LAST_CR   EQU $D01B   ; Last CPU shot row ($FF=none)
G_LAST_CC   EQU $D01C   ; Last CPU shot col
G_WIN_SIDE  EQU $D01D   ; 1=Player Win, 2=CPU Win
G_LOG_CODE  EQU $D01E   ; 0=deploy, 1=your_turn, 2=p_miss, 3=p_hit, 4=p_sunk, 5=c_miss, 6=c_hit, 7=c_sunk, 8=p_win, 9=c_win
G_LOG_R     EQU $D01F   ; Coordinate row for tactical log
G_LOG_C     EQU $D020   ; Coordinate col for tactical log
G_LOG_SHP   EQU $D021   ; Ship ID (1..5) for sunk alert
G_AI_MODE   EQU $D022   ; 0=HUNT, 1=TARGET (displayed in telemetry!)

; Placement / Scratch
PL_GRID_HI  EQU $D028   ; RAM_P_GRID/256 or RAM_E_GRID/256
PL_R        EQU $D029
PL_C        EQU $D02A
PL_DIR      EQU $D02B
PL_LEN      EQU $D02C
PL_ID       EQU $D02D
TMP_0       EQU $D030
TMP_1       EQU $D031
TMP_2       EQU $D032
TMP_3       EQU $D033
TMP_4       EQU $D034
TMP_5       EQU $D035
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

    ; Upload 64 Battleship tiles (512B) to Bank 0, 1, 2 (tiles 128..255 FREE for 60-col Slim Font!)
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

    ; Pre-render static Row 3 Twin Radar Titles (Bank 0 tiles 192..223) & Row 23 Guide (Bank 2 224..255)
    CALL SLIM_CLEAR_ROW
    LD HL, STR_HDR_E
    LD B, 20
    CALL SLIM_DRAW_STR
    LD HL, STR_HDR_P
    LD B, 156
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 192*8
    LD A, $71               ; Cyan radar titles!
    CALL SLIM_UPLOAD_ROW
    DI
    LD HL, VRAM_PCT0 + (192 + 17)*8
    LD BC, 15*8
    LD A, $31               ; Light Green for YOUR FLEET!
    CALL VDP_FILLVM
    EI

    CALL SLIM_CLEAR_ROW
    LD HL, STR_GUIDE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW

    CALL BS_NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL BS_BLIT_SAT
    EI

    CALL READ_INPUT
    CALL BS_CHECK_RESET
    CALL BS_TICK_STATE
    CALL BS_BUILD_SAT
    CALL BS_PSG_UPDATE
    JP MAIN_LOOP

SHIP_LENS:
    DB 5, 4, 3, 3, 2

; ============================================================================
; New Battle Init
; ============================================================================
BS_NEW_GAME:
    LD HL, RAM_P_GRID
    LD DE, RAM_P_GRID + 1
    LD BC, 159
    LD (HL), 0
    LDIR
    LD HL, RAM_E_GRID
    LD DE, RAM_E_GRID + 1
    LD BC, 159
    LD (HL), 0
    LDIR

    LD HL, SHIP_LENS
    LD DE, RAM_P_HP
    LD BC, 5
    LDIR
    LD HL, SHIP_LENS
    LD DE, RAM_E_HP
    LD BC, 5
    LDIR

    XOR A
    LD (G_STATE), A         ; 0 = DEPLOY
    LD (G_DEP_IDX), A
    LD (G_DEP_DIR), A
    LD (G_SHOTS), A
    LD (G_P_HITS), A
    LD (G_C_HITS), A
    LD (G_WIN_SIDE), A
    LD (G_LOG_CODE), A
    LD (G_AI_MODE), A
    LD A, 5
    LD (G_E_ALIVE), A
    LD (G_P_ALIVE), A
    LD A, 3
    LD (G_CUR_R), A
    LD A, 2
    LD (G_CUR_C), A
    LD A, $FF
    LD (G_LAST_CR), A
    LD A, $5A
    LD (V_RNG), A
    LD A, $C7
    LD (V_RNG2), A

    ; Auto-deploy Enemy Fleet cleanly into RAM_E_GRID!
    LD A, RAM_E_GRID / 256
    LD (PL_GRID_HI), A
    XOR A
    CALL AUTO_DEPLOY_FROM_A

    CALL BS_RENDER_FULL
    RET

; Randomly place ships index A..4 into grid page (PL_GRID_HI) with zero overlap!
AUTO_DEPLOY_FROM_A:
    LD (TMP_5), A           ; ship idx 0..4
.ad_l:
    LD A, (TMP_5)
    LD E, A
    LD D, 0
    LD HL, SHIP_LENS
    ADD HL, DE
    LD A, (HL)
    LD (PL_LEN), A
    LD A, (TMP_5)
    INC A
    LD (PL_ID), A           ; ship_id 1..5
.ad_try:
    CALL NEXT_RNG
    AND 1
    LD (PL_DIR), A
    CALL NEXT_RNG
.m10a: CP 10
    JR C, .o10a
    SUB 10
    JR .m10a
.o10a:
    LD (PL_R), A
    CALL NEXT_RNG
.m10b: CP 10
    JR C, .o10b
    SUB 10
    JR .m10b
.o10b:
    LD (PL_C), A
    CALL CAN_PLACE_SHIP
    OR A
    JR Z, .ad_try
    CALL DO_PLACE_SHIP
    LD A, (TMP_5)
    INC A
    LD (TMP_5), A
    CP 5
    JR C, .ad_l
    RET

; Check if ship (PL_R, PL_C, PL_DIR, PL_LEN) fits inside 10x10 grid (PL_GRID_HI) with zero overlap -> A=1/0
CAN_PLACE_SHIP:
    LD A, (PL_R)
    LD B, A
    LD A, (PL_C)
    LD C, A
    LD A, (PL_LEN)
    LD D, A
.cp_l:
    LD A, B
    CP 10
    JR NC, .cp_no
    LD A, C
    CP 10
    JR NC, .cp_no
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD A, (PL_GRID_HI)
    LD H, A
    LD A, (HL)
    OR A
    JR NZ, .cp_no
    LD A, (PL_DIR)
    OR A
    JR NZ, .cp_v
    INC C
    JR .cp_n
.cp_v:
    INC B
.cp_n:
    DEC D
    JR NZ, .cp_l
    LD A, 1
    RET
.cp_no:
    XOR A
    RET

; Place ship (PL_ID, PL_R, PL_C, PL_DIR, PL_LEN) with directional hull shapes into (PL_GRID_HI)!
DO_PLACE_SHIP:
    LD A, (PL_R)
    LD B, A
    LD A, (PL_C)
    LD C, A
    LD D, 0                 ; step 0..PL_LEN-1
.dp_l:
    ; Shape: if D==0 -> Bow (0/3); elif D==PL_LEN-1 -> Stern (2/5); else Mid (1/4)
    LD A, D
    OR A
    LD E, 0
    JR Z, .dp_d
    LD A, (PL_LEN)
    DEC A
    CP D
    LD E, 2
    JR Z, .dp_d
    LD E, 1
.dp_d:
    LD A, (PL_DIR)
    OR A
    JR Z, .dp_h
    LD A, E
    ADD A, 3                ; Vertical shapes 3,4,5!
    LD E, A
.dp_h:
    ; cell = (shape << 3) | PL_ID
    LD A, E
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, PL_ID
    OR (HL)
    LD E, A
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD A, (PL_GRID_HI)
    LD H, A
    LD (HL), E

    LD A, (PL_DIR)
    OR A
    JR NZ, .dp_v
    INC C
    JR .dp_n
.dp_v:
    INC B
.dp_n:
    INC D
    LD A, (PL_LEN)
    CP D
    JR NZ, .dp_l
    RET

; ============================================================================
; Controls & State Machine
; ============================================================================
BS_CHECK_RESET:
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
    CALL BS_NEW_GAME
    RET

BS_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, BS_ST_DEPLOY
    CP 1
    JP Z, BS_ST_PLAYER
    CP 2
    JP Z, BS_ST_CPU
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
    CALL BS_NEW_GAME
    RET

; Shared 10x10 cursor movement -> returns A=1 if moved
MOVE_CURSOR_10X10:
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
    LD A, 6
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mc_r
    LD A, (G_CUR_C)
    OR A
    JR NZ, .ml1
    LD A, 10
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
    CP 10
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
    LD A, 10
.mu1:
    DEC A
    LD (G_CUR_R), A
    JR .mc_ok
.mc_dn:
    LD A, (G_CUR_R)
    INC A
    CP 10
    JR C, .md1
    XOR A
.md1:
    LD (G_CUR_R), A
.mc_ok:
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    RET

; State 0: Manual Fleet Deployment (or instant [A] Auto-Deploy!)
BS_ST_DEPLOY:
    ; [A] Instant Auto-Deploy remaining ships & enter Battle!
    LD A, (V_KEY_AUTO)
    LD B, A
    LD A, (V_OLD_AUTO)
    LD C, A
    LD A, B
    LD (V_OLD_AUTO), A
    OR A
    JR Z, .dp_rot
    LD A, C
    OR A
    JR NZ, .dp_rot
    LD A, RAM_P_GRID / 256
    LD (PL_GRID_HI), A
    LD A, (G_DEP_IDX)
    CALL AUTO_DEPLOY_FROM_A
    LD A, 1
    LD (G_STATE), A
    LD (G_LOG_CODE), A
    LD A, 4
    LD (G_CUR_R), A
    LD (G_CUR_C), A
    LD A, 3
    CALL PLAY_SFX
    CALL BS_RENDER_FULL
    RET

.dp_rot:
    ; [T] Rotate Horizontal <-> Vertical
    LD A, (V_KEY_ROT)
    LD B, A
    LD A, (V_OLD_ROT)
    LD C, A
    LD A, B
    LD (V_OLD_ROT), A
    OR A
    JR Z, .dp_mv
    LD A, C
    OR A
    JR NZ, .dp_mv
    LD A, (G_DEP_DIR)
    XOR 1
    LD (G_DEP_DIR), A
    LD A, 6
    CALL PLAY_SFX
    CALL BS_RENDER_FULL
    RET

.dp_mv:
    CALL MOVE_CURSOR_10X10
    OR A
    JR Z, .dp_act
    CALL BS_RENDER_FULL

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

    ; Try placing current ship (G_DEP_IDX) at (G_CUR_R, G_CUR_C, G_DEP_DIR)
    LD A, RAM_P_GRID / 256
    LD (PL_GRID_HI), A
    LD A, (G_CUR_R)
    LD (PL_R), A
    LD A, (G_CUR_C)
    LD (PL_C), A
    LD A, (G_DEP_DIR)
    LD (PL_DIR), A
    LD A, (G_DEP_IDX)
    LD E, A
    LD D, 0
    LD HL, SHIP_LENS
    ADD HL, DE
    LD A, (HL)
    LD (PL_LEN), A
    LD A, (G_DEP_IDX)
    INC A
    LD (PL_ID), A
    CALL CAN_PLACE_SHIP
    OR A
    JR NZ, .dp_ok
    LD A, 2
    CALL PLAY_SFX
    RET
.dp_ok:
    CALL DO_PLACE_SHIP
    LD A, 1
    CALL PLAY_SFX
    LD A, (G_DEP_IDX)
    INC A
    LD (G_DEP_IDX), A
    CP 5
    JR C, .dp_nx
    ; All 5 ships placed -> BEGIN BATTLE!
    LD A, 1
    LD (G_STATE), A
    LD (G_LOG_CODE), A
    LD A, 4
    LD (G_CUR_R), A
    LD (G_CUR_C), A
    LD A, 3
    CALL PLAY_SFX
.dp_nx:
    CALL BS_RENDER_FULL
    RET

; State 1: Player Turn — Aim Enemy Radar & Fire!
BS_ST_PLAYER:
    CALL MOVE_CURSOR_10X10
    OR A
    JR Z, .pl_act
    CALL RENDER_TELEMETRY_ROW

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

    ; Check if RAM_E_GRID[r,c] already fired!
    LD A, (G_CUR_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, G_CUR_C
    OR (HL)
    LD L, A
    LD H, RAM_E_GRID / 256
    LD A, (HL)
    BIT 6, A
    JR Z, .pf_go
    LD A, 2
    CALL PLAY_SFX
    RET
.pf_go:
    SET 6, (HL)             ; mark SHOT!
    LD HL, G_SHOTS
    INC (HL)
    LD A, (G_CUR_R)
    LD (G_LOG_R), A
    LD A, (G_CUR_C)
    LD (G_LOG_C), A

    LD A, (G_CUR_R)
    RLCA
    RLCA
    RLCA
    RLCA
    LD HL, G_CUR_C
    OR (HL)
    LD L, A
    LD H, RAM_E_GRID / 256
    LD A, (HL)
    AND $07                 ; ship_id 0..5
    OR A
    JR Z, .pf_miss

    ; DIRECT HIT on Enemy Ship A (1..5)!
    LD (G_LOG_SHP), A
    LD HL, G_P_HITS
    INC (HL)
    DEC A
    LD E, A
    LD D, 0
    LD HL, RAM_E_HP
    ADD HL, DE
    DEC (HL)
    JR NZ, .pf_hit_only
    ; SUNK!! Mark all cells of ship (G_LOG_SHP) in RAM_E_GRID with $80!
    LD A, (G_LOG_SHP)
    LD B, A
    LD H, RAM_E_GRID / 256
    CALL MARK_SHIP_SUNK
    LD HL, G_E_ALIVE
    DEC (HL)
    JR NZ, .pf_sunk_cont
    ; ALL 5 ENEMY SHIPS SUNK -> VICTORY!!
    LD A, 1
    LD (G_WIN_SIDE), A
    LD A, 3
    LD (G_STATE), A
    LD A, 8
    LD (G_LOG_CODE), A
    LD A, 4
    CALL PLAY_SFX
    CALL BS_RENDER_FULL
    RET
.pf_sunk_cont:
    LD A, 4
    LD (G_LOG_CODE), A      ; ENEMY SHIP SUNK!
    LD A, 4
    CALL PLAY_SFX
    JR .pf_to_cpu
.pf_hit_only:
    LD A, 3
    LD (G_LOG_CODE), A      ; DIRECT HIT!
    LD A, 3
    CALL PLAY_SFX
    JR .pf_to_cpu
.pf_miss:
    LD A, 2
    LD (G_LOG_CODE), A      ; MISS SPLASH!
    LD A, 5
    CALL PLAY_SFX
.pf_to_cpu:
    LD A, 2
    LD (G_STATE), A
    LD A, 18
    LD (G_CPU_TMR), A
    CALL BS_RENDER_FULL
    RET

; Mark all cells of ship B (1..5) in grid page H with bit 7 ($80 SUNK)!
MARK_SHIP_SUNK:
    LD C, 0
.ms_l:
    LD L, C
    LD A, (HL)
    AND $07
    CP B
    JR NZ, .ms_n
    SET 7, (HL)
.ms_n:
    INC C
    LD A, C
    CP 160
    JR C, .ms_l
    RET

; ============================================================================
; State 2: Smart Hunt/Target Naval CPU AI Turn!
; ============================================================================
BS_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ

    CALL CPU_CHOOSE_TARGET  ; -> B=r (0..9), C=c (0..9)
    LD A, B
    LD (G_LAST_CR), A
    LD (G_LOG_R), A
    LD A, C
    LD (G_LAST_CC), A
    LD (G_LOG_C), A

    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_P_GRID / 256
    SET 6, (HL)             ; mark CPU SHOT!
    LD A, (HL)
    AND $07
    OR A
    JR Z, .cf_miss

    ; CPU HIT Player Ship A (1..5)!
    LD (G_LOG_SHP), A
    LD HL, G_C_HITS
    INC (HL)
    DEC A
    LD E, A
    LD D, 0
    LD HL, RAM_P_HP
    ADD HL, DE
    DEC (HL)
    JR NZ, .cf_hit
    LD A, (G_LOG_SHP)
    LD B, A
    LD H, RAM_P_GRID / 256
    CALL MARK_SHIP_SUNK
    LD HL, G_P_ALIVE
    DEC (HL)
    JR NZ, .cf_sunk
    ; CPU SUNK ALL 5 PLAYER SHIPS -> DEFEAT!
    LD A, 2
    LD (G_WIN_SIDE), A
    LD A, 3
    LD (G_STATE), A
    LD A, 9
    LD (G_LOG_CODE), A
    LD A, 2
    CALL PLAY_SFX
    CALL BS_RENDER_FULL
    RET
.cf_sunk:
    LD A, 7
    LD (G_LOG_CODE), A
    LD A, 2
    CALL PLAY_SFX
    JR .cf_done
.cf_hit:
    LD A, 6
    LD (G_LOG_CODE), A
    LD A, 3
    CALL PLAY_SFX
    JR .cf_done
.cf_miss:
    LD A, 5
    LD (G_LOG_CODE), A
    LD A, 5
    CALL PLAY_SFX
.cf_done:
    LD A, 1
    LD (G_STATE), A
    CALL BS_RENDER_FULL
    RET

; Smart Naval AI:
;   1) TARGET MODE: Scan RAM_P_GRID for any unsunk HIT cell ($40 set, $80 clear, ship_id > 0).
;      First prefer an orthogonal neighbor aligned with a 2nd adjacent HIT! Else any unshot neighbor!
;   2) PARITY HUNT MODE: Random unshot cell with (r+c) even; fallback any unshot cell!
CPU_CHOOSE_TARGET:
    LD B, 0                 ; r = 0..9
.ct_r:
    LD C, 0                 ; c = 0..9
.ct_c:
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_P_GRID / 256
    LD A, (HL)
    BIT 6, A
    JR Z, .ct_nc            ; not shot
    BIT 7, A
    JR NZ, .ct_nc           ; already sunk
    AND $07
    JR Z, .ct_nc            ; water miss
    ; Found an active unsunk HIT at (B, C)! Check 4 orthogonal neighbors!
    LD A, 1
    LD (G_AI_MODE), A       ; TARGET MODE!
    ; Up (B-1, C)
    LD A, B
    OR A
    JR Z, .tn_d
    DEC A
    CALL IS_P_UNSHOT
    JR Z, .tn_d
    DEC B
    RET
.tn_d:
    ; Down (B+1, C)
    LD A, B
    CP 9
    JR NC, .tn_l
    INC A
    CALL IS_P_UNSHOT
    JR Z, .tn_l
    INC B
    RET
.tn_l:
    ; Left (B, C-1)
    LD A, C
    OR A
    JR Z, .tn_r
    DEC C
    LD A, B
    CALL IS_P_UNSHOT
    JR NZ, .tn_ok
    INC C
.tn_r:
    ; Right (B, C+1)
    LD A, C
    CP 9
    JR NC, .ct_nc
    INC C
    LD A, B
    CALL IS_P_UNSHOT
    JR NZ, .tn_ok
    DEC C
.ct_nc:
    INC C
    LD A, C
    CP 10
    JR C, .ct_c
    INC B
    LD A, B
    CP 10
    JR C, .ct_r

    ; Phase 2: PARITY HUNT MODE (checkerboard (r+c) & 1 == 0)!
    XOR A
    LD (G_AI_MODE), A
    LD D, 60                ; 60 random parity probes
.hp_l:
    CALL NEXT_RNG
.h1: CP 10
    JR C, .h1o
    SUB 10
    JR .h1
.h1o:
    LD B, A
    CALL NEXT_RNG
.h2: CP 10
    JR C, .h2o
    SUB 10
    JR .h2
.h2o:
    LD C, A
    ADD A, B
    AND 1
    JR NZ, .hp_n
    LD A, B
    CALL IS_P_UNSHOT
    RET NZ
.hp_n:
    DEC D
    JR NZ, .hp_l

    ; Deterministic fallback: first unshot cell
    LD B, 0
.fb_r:
    LD C, 0
.fb_c:
    LD A, B
    CALL IS_P_UNSHOT
    RET NZ
    INC C
    LD A, C
    CP 10
    JR C, .fb_c
    INC B
    LD A, B
    CP 10
    JR C, .fb_r
    LD B, 0
    LD C, 0
    RET
.tn_ok:
    RET

; Check if RAM_P_GRID[A, C] is unshot (bit 6 == 0) -> NZ (A=1) if unshot, Z (A=0) if already shot!
IS_P_UNSHOT:
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD L, A
    LD H, RAM_P_GRID / 256
    BIT 6, (HL)
    JR NZ, .ipu_no
    LD A, 1
    OR A
    RET
.ipu_no:
    XOR A
    RET

; ============================================================================
; Full-Screen 32x24 Naval Radar Renderer + 60-Col Proportional Slim Font!
; ============================================================================
BS_RENDER_FULL:
    ; 1) Clear PNT to Naval Steel Console (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Gold/Cyan Rails (Row 1, Row 17 divider, Row 22)
    LD HL, RAM_PNT + 1*32
    LD DE, RAM_PNT + 1*32 + 1
    LD BC, 31
    LD (HL), 2
    LDIR
    LD HL, RAM_PNT + 17*32
    LD DE, RAM_PNT + 17*32 + 1
    LD BC, 31
    LD (HL), 15
    LDIR
    LD HL, RAM_PNT + 22*32
    LD DE, RAM_PNT + 22*32 + 1
    LD BC, 31
    LD (HL), 3
    LDIR

    ; Assign 60-Col Slim Font Dynamic Tile Strips:
    ;   Row 0  -> Bank 0 224..255 (Top HUD)
    ;   Row 2  -> Bank 0 160..191 (Tactical Action Log)
    ;   Row 3  -> Bank 0 192..223 (Static Twin Grid Headers!)
    ;   Row 18 -> Bank 2 128..159 (Enemy 5-Ship Fleet Roster)
    ;   Row 19 -> Bank 2 160..191 (Your 5-Ship Fleet Roster)
    ;   Row 20 -> Bank 2 192..223 (Aim Telemetry / Deploy Prompt)
    ;   Row 23 -> Bank 2 224..255 (Static Control Guide!)
    LD HL, RAM_PNT + 0*32
    LD A, 224
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 2*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 3*32
    LD A, 192
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 18*32
    LD A, 128
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 19*32
    LD A, 160
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 20*32
    LD A, 192
    CALL FILL_SEQ_32
    LD HL, RAM_PNT + 23*32
    LD A, 224
    CALL FILL_SEQ_32

    ; 2) Draw Axis Headers ('A'..'J' on Row 4, '0'..'9' on Col 1 & Col 18) + Steel Frames!
    LD B, 0
.ax_l:
    LD A, B
    ADD A, 34               ; 'A'..'J'
    LD E, B
    LD D, 0
    LD HL, RAM_PNT + 4*32 + 3
    ADD HL, DE
    LD (HL), A
    LD HL, RAM_PNT + 4*32 + 20
    ADD HL, DE
    LD (HL), A
    ; Top & Bottom frame bars (Row 5 & Row 16)
    LD HL, RAM_PNT + 5*32 + 3
    ADD HL, DE
    LD (HL), 5
    LD HL, RAM_PNT + 16*32 + 3
    ADD HL, DE
    LD (HL), 9
    LD HL, RAM_PNT + 5*32 + 20
    ADD HL, DE
    LD (HL), 5
    LD HL, RAM_PNT + 16*32 + 20
    ADD HL, DE
    LD (HL), 9
    INC B
    LD A, B
    CP 10
    JR C, .ax_l

    ; Frame corners for Left (cols 2..13) & Right (cols 19..30)
    LD A, 4
    LD (RAM_PNT + 5*32 + 2), A
    LD (RAM_PNT + 5*32 + 19), A
    LD A, 6
    LD (RAM_PNT + 5*32 + 13), A
    LD (RAM_PNT + 5*32 + 30), A
    LD A, 8
    LD (RAM_PNT + 16*32 + 2), A
    LD (RAM_PNT + 16*32 + 19), A
    LD A, 10
    LD (RAM_PNT + 16*32 + 13), A
    LD (RAM_PNT + 16*32 + 30), A

    ; Center Naval Compass Emblem between radars (Rows 10..11, col 16)
    LD A, 23
    LD (RAM_PNT + 10*32 + 16), A

    ; 3) Render Both 10x10 Grids (Rows 6..15)
    LD B, 0                 ; r = 0..9
.rg_r:
    ; Row digit '0'..'9' at col 1 and col 18 + side steel bars at cols 2,13,19,30
    LD A, B
    ADD A, 6
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT
    ADD HL, DE              ; HL = start of screen row (6+r)
    LD A, B
    ADD A, 24               ; '0'..'9'
    INC HL
    LD (HL), A              ; col 1 = digit
    INC HL
    LD (HL), 7              ; col 2 = left bar
    PUSH HL
    LD DE, 11
    ADD HL, DE
    LD (HL), 7              ; col 13 = right bar
    LD DE, 5
    ADD HL, DE
    LD (HL), A              ; col 18 = digit
    INC HL
    LD (HL), 7              ; col 19 = left bar
    LD DE, 11
    ADD HL, DE
    LD (HL), 7              ; col 30 = right bar
    POP HL                  ; HL = col 2

    INC HL                  ; HL = col 3 (Left Enemy Radar!)
    LD C, 0                 ; c = 0..9
.rg_c:
    PUSH HL
    ; Left Cell: Enemy Radar RAM_E_GRID[B, C]
    LD A, B
    RLCA
    RLCA
    RLCA
    RLCA
    OR C
    LD E, A
    LD L, E
    LD H, RAM_E_GRID / 256
    LD A, (HL)
    CALL ENEMY_CELL_TO_TILE
    POP HL
    LD (HL), A

    ; Right Cell: Your Fleet RAM_P_GRID[B, C] (at HL + 17)
    PUSH HL
    LD L, E
    LD H, RAM_P_GRID / 256
    LD A, (HL)
    CALL PLAYER_CELL_TO_TILE
    POP HL
    PUSH HL
    LD DE, 17
    ADD HL, DE
    LD (HL), A
    POP HL

    INC HL
    INC C
    LD A, C
    CP 10
    JR C, .rg_c

    INC B
    LD A, B
    CP 10
    JR C, .rg_r

    ; 4) If in STATE 0 (DEPLOY), stamp BG-tile Ghost Ship Preview onto Right Fleet Grid!
    LD A, (G_STATE)
    OR A
    CALL Z, STAMP_DEPLOY_GHOST

    ; 5) Render All 60-Col Slim Font Dynamic Rows!
    CALL RENDER_TOP_HUD_SLIM
    CALL RENDER_LOG_ROW_SLIM
    CALL RENDER_FLEET_ROSTERS_SLIM
    CALL RENDER_TELEMETRY_ROW

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM
    EI
    RET

; Map Enemy Grid cell A -> display tile ID (hides unshot ships until G_STATE == 3!)
ENEMY_CELL_TO_TILE:
    BIT 7, A
    JR NZ, .ec_sunk
    BIT 6, A
    JR NZ, .ec_shot
    ; Unshot: if GAME_OVER (G_STATE == 3) and ship_id > 0 -> reveal Green sonar ghost (22)!
    AND $07
    JR Z, .ec_wat
    LD A, (G_STATE)
    CP 3
    LD A, 22
    RET Z
.ec_wat:
    LD A, 11                ; Dark Blue ocean wave
    RET
.ec_shot:
    AND $07
    LD A, 12                ; White MISS splash
    RET Z
    LD A, 13                ; Bright Red/Yellow HIT flame!
    RET
.ec_sunk:
    LD A, 14                ; Crimson SUNK wreck!
    RET

; Map Player Grid cell A -> display tile ID (always shows directional steel warship hulls!)
PLAYER_CELL_TO_TILE:
    BIT 7, A
    JR NZ, .pc_sunk
    BIT 6, A
    JR NZ, .pc_shot
    LD D, A
    AND $07
    JR Z, .pc_wat
    ; Extract shape (bits 3..5) -> tiles 16..21!
    LD A, D
    RRCA
    RRCA
    RRCA
    AND $07
    ADD A, 16
    RET
.pc_wat:
    LD A, 11
    RET
.pc_shot:
    AND $07
    LD A, 12                ; MISS splash
    RET Z
    LD A, 13                ; HIT flame!
    RET
.pc_sunk:
    LD A, 14                ; SUNK wreck!
    RET

; Stamp Ghost Ship Preview on Your Fleet Grid (Right) using tile 22 (Green OK) or 13 (Red blocked!)
STAMP_DEPLOY_GHOST:
    LD A, RAM_P_GRID / 256
    LD (PL_GRID_HI), A
    LD A, (G_CUR_R)
    LD (PL_R), A
    LD A, (G_CUR_C)
    LD (PL_C), A
    LD A, (G_DEP_DIR)
    LD (PL_DIR), A
    LD A, (G_DEP_IDX)
    LD E, A
    LD D, 0
    LD HL, SHIP_LENS
    ADD HL, DE
    LD A, (HL)
    LD (PL_LEN), A
    CALL CAN_PLACE_SHIP
    OR A
    LD A, 22                ; Light Green ghost hull
    JR NZ, .sg_t
    LD A, 13                ; Red blocked warning!
.sg_t:
    LD (TMP_0), A

    LD A, (G_CUR_R)
    LD B, A
    LD A, (G_CUR_C)
    LD C, A
    LD A, (PL_LEN)
    LD D, A
.sg_l:
    LD A, B
    CP 10
    RET NC
    LD A, C
    CP 10
    RET NC
    ; Stamp TMP_0 at RAM_PNT[(6+B)*32 + 20 + C]
    PUSH BC
    PUSH DE
    LD A, B
    ADD A, 6
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    ADD A, 20
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (TMP_0)
    LD (HL), A
    POP DE
    POP BC
    LD A, (G_DEP_DIR)
    OR A
    JR NZ, .sg_v
    INC C
    JR .sg_n
.sg_v:
    INC B
.sg_n:
    DEC D
    JR NZ, .sg_l
    RET

RENDER_TOP_HUD_SLIM:
    ; "NAVAL BATTLESHIP   SHOTS:000   HITS:00/17   ENEMY:5/5"
    CALL SLIM_CLEAR_ROW
    LD HL, STR_TITLE
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, RAM_STR_BUF
    LD HL, STR_SH_L
    CALL APP_STR_DE
    LD A, (G_SHOTS)
    CALL APP_DEC3_DE
    LD HL, STR_HT_L
    CALL APP_STR_DE
    LD A, (G_P_HITS)
    CALL APP_DEC2_DE
    LD HL, STR_EN_L
    CALL APP_STR_DE
    LD A, (G_E_ALIVE)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_SL5
    CALL APP_STR_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 72
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT0 + 224*8
    LD A, $F1
    CALL SLIM_UPLOAD_ROW
    DI
    LD HL, VRAM_PCT0 + (224 + 9)*8
    LD BC, 12*8
    LD A, $71               ; Cyan SHOTS/HITS
    CALL VDP_FILLVM
    LD HL, VRAM_PCT0 + (224 + 21)*8
    LD BC, 11*8
    LD A, $B1               ; Bright Yellow ENEMY FLEET!
    CALL VDP_FILLVM
    EI
    RET

RENDER_LOG_ROW_SLIM:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_LOG_CODE)
    OR A
    JR NZ, .rl_1
    LD HL, STR_LOG_DEP
    CALL APP_STR_DE
    LD C, $71
    JP .rl_out
.rl_1:
    CP 1
    JR NZ, .rl_2
    LD HL, STR_LOG_START
    CALL APP_STR_DE
    LD C, $B1
    JP .rl_out
.rl_2:
    CP 2
    JR NZ, .rl_3
    LD HL, STR_LOG_PMISS
    CALL APP_STR_DE
    CALL APP_LOG_COORD
    LD HL, STR_LOG_CPUW
    CALL APP_STR_DE
    LD C, $E1
    JP .rl_out
.rl_3:
    CP 3
    JR NZ, .rl_4
    LD HL, STR_LOG_PHIT
    CALL APP_STR_DE
    CALL APP_LOG_COORD
    LD HL, STR_LOG_EX2
    CALL APP_STR_DE
    LD C, $B1
    JP .rl_out
.rl_4:
    CP 4
    JR NZ, .rl_5
    LD HL, STR_LOG_PSUNK
    CALL APP_STR_DE
    CALL APP_LOG_SHIP
    LD HL, STR_LOG_SUNK2
    CALL APP_STR_DE
    LD C, $31               ; Light Green celebration!
    JP .rl_out
.rl_5:
    CP 5
    JR NZ, .rl_6
    LD HL, STR_LOG_CMISS
    CALL APP_STR_DE
    CALL APP_LOG_COORD
    LD HL, STR_LOG_YTURN
    CALL APP_STR_DE
    LD C, $71
    JP .rl_out
.rl_6:
    CP 6
    JR NZ, .rl_7
    LD HL, STR_LOG_CHIT
    CALL APP_STR_DE
    CALL APP_LOG_COORD
    LD HL, STR_LOG_YTURN
    CALL APP_STR_DE
    LD C, $91               ; Light Red hit warning!
    JP .rl_out
.rl_7:
    CP 7
    JR NZ, .rl_8
    LD HL, STR_LOG_CSUNK
    CALL APP_STR_DE
    CALL APP_LOG_SHIP
    LD HL, STR_LOG_YTURN
    CALL APP_STR_DE
    LD C, $81               ; Bright Red!
    JP .rl_out
.rl_8:
    CP 8
    JR NZ, .rl_9
    LD HL, STR_LOG_WIN
    CALL APP_STR_DE
    LD C, $31
    JP .rl_out
.rl_9:
    LD HL, STR_LOG_LOSE
    CALL APP_STR_DE
    LD C, $81
.rl_out:
    XOR A
    LD (DE), A
    PUSH BC
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    POP BC
    LD DE, VRAM_PGT0 + 160*8
    LD A, C
    CALL SLIM_UPLOAD_ROW
    RET

APP_LOG_COORD:
    LD A, (G_LOG_C)
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (G_LOG_R)
    ADD A, '0'
    LD (DE), A
    INC DE
    RET

APP_LOG_SHIP:
    LD A, (G_LOG_SHP)
    DEC A
    ADD A, A
    LD L, A
    LD H, 0
    LD BC, SHIP_NAME_PTRS
    ADD HL, BC
    LD C, (HL)
    INC HL
    LD H, (HL)
    LD L, C
    CALL APP_STR_DE
    RET

RENDER_FLEET_ROSTERS_SLIM:
    ; Row 18: Enemy Fleet 5-Ship HP Roster
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_R_ENEMY
    CALL APP_STR_DE
    LD IX, RAM_E_HP
    CALL FORMAT_5_SHIPS_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 128*8
    LD A, $91               ; Coral/Red Enemy Roster
    CALL SLIM_UPLOAD_ROW

    ; Row 19: Your Fleet 5-Ship HP Roster
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD HL, STR_R_YOURS
    CALL APP_STR_DE
    LD IX, RAM_P_HP
    CALL FORMAT_5_SHIPS_DE
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 160*8
    LD A, $31               ; Light Green Your Roster
    CALL SLIM_UPLOAD_ROW
    RET

FORMAT_5_SHIPS_DE:
    LD B, 0                 ; 0..4
.f5_l:
    PUSH BC
    LD A, B
    ADD A, A
    LD L, A
    LD H, 0
    LD BC, SHIP_SHORT_PTRS
    ADD HL, BC
    LD C, (HL)
    INC HL
    LD H, (HL)
    LD L, C
    CALL APP_STR_DE
    POP BC
    LD A, (IX+0)
    INC IX
    OR A
    JR NZ, .f5_ok
    LD HL, STR_X_SUNK
    CALL APP_STR_DE
    JR .f5_n
.f5_ok:
    LD C, A
    LD A, '('
    LD (DE), A
    INC DE
    LD A, C
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, ')'
    LD (DE), A
    INC DE
    LD A, ' '
    LD (DE), A
    INC DE
    LD (DE), A
    INC DE
.f5_n:
    INC B
    LD A, B
    CP 5
    JR C, .f5_l
    RET

RENDER_TELEMETRY_ROW:
    CALL SLIM_CLEAR_ROW
    LD DE, RAM_STR_BUF
    LD A, (G_STATE)
    OR A
    JR NZ, .rt_bat
    ; Deploy prompt: "DEPLOY: CARRIER (LEN 5)  DIR:HORIZ  --  [SP] PLACE  [A] AUTO"
    LD HL, STR_DEP_P
    CALL APP_STR_DE
    LD A, (G_DEP_IDX)
    INC A
    LD (G_LOG_SHP), A
    CALL APP_LOG_SHIP
    LD A, (G_DEP_DIR)
    OR A
    LD HL, STR_DIR_H
    JR Z, .rd1
    LD HL, STR_DIR_V
.rd1:
    CALL APP_STR_DE
    LD HL, STR_DEP_H
    CALL APP_STR_DE
    JR .rt_up
.rt_bat:
    CP 3
    JR NZ, .rt_aim
    LD HL, STR_GO_NEXT
    CALL APP_STR_DE
    JR .rt_up
.rt_aim:
    ; Aim Telemetry: "AIM RADAR: E-4   |   CPU AI: HUNT MODE   |   YOUR FLEET: 5/5"
    LD HL, STR_AIM_P
    CALL APP_STR_DE
    LD A, (G_CUR_C)
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, '-'
    LD (DE), A
    INC DE
    LD A, (G_CUR_R)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD A, (G_AI_MODE)
    OR A
    LD HL, STR_AI_H
    JR Z, .rai1
    LD HL, STR_AI_T
.rai1:
    CALL APP_STR_DE
    LD A, (G_P_ALIVE)
    ADD A, '0'
    LD (DE), A
    INC DE
    LD HL, STR_SL5
    CALL APP_STR_DE
.rt_up:
    XOR A
    LD (DE), A
    LD HL, RAM_STR_BUF
    LD B, 4
    CALL SLIM_DRAW_STR
    LD DE, VRAM_PGT2 + 192*8
    LD A, $B1               ; Bright Yellow Telemetry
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
; Sprites: Targeting Crosshair (Left Radar) + Last CPU Shot Marker (Right Fleet)
; ============================================================================
BS_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 1
    JR NZ, .sat_last

    ; 1) Pulsing Yellow/Red Target Crosshair on Enemy Radar (col 3+c, row 6+r)
    LD A, (G_CUR_R)
    ADD A, 6
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (HL), A
    INC HL
    LD A, (G_CUR_C)
    ADD A, 3
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD (HL), 0              ; Crosshair sprite
    INC HL
    LD A, (V_FRAME)
    AND 16
    LD A, $0B               ; Bright Yellow
    JR Z, .sc1
    LD A, $08               ; Bright Red
.sc1:
    LD (HL), A
    INC HL

.sat_last:
    ; 2) Last CPU Shot Ring on Your Fleet Grid (col 20+c, row 6+r)
    LD A, (G_LAST_CR)
    CP $FF
    JR Z, .sat_end
    LD A, (V_FRAME)
    AND 8
    JR Z, .sat_end
    LD A, (G_LAST_CR)
    ADD A, 6
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (HL), A
    INC HL
    LD A, (G_LAST_CC)
    ADD A, 20
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD (HL), 2              ; Ring sprite
    INC HL
    LD (HL), $07            ; Cyan flash
    INC HL

.sat_end:
    LD (HL), $D0
    RET

BS_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 16
    OTIR
    RET

; ============================================================================
; Input, Explosive Naval PSG SFX (Tone + White Noise!), RNG, VDP & Slot Mapper
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_ROT), A
    LD (V_KEY_AUTO), A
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
    BIT 1, B                ; T (row 5 bit 1 = Rotate!)
    JR NZ, .nt
    LD A, 1
    LD (V_KEY_ROT), A
.nt:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B                ; R (Reset)
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    LD A, 2
    CALL SNSMAT
    LD B, A
    BIT 6, B                ; A (row 2 bit 6 = Auto-Deploy!)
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

BS_PSG_UPDATE:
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
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    CP 1
    JP Z, .s1
    ; Error / defeat buzz
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 4
    LD E, $C0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
    ; HIT Explosion (PSG Noise on Ch C + low boom!)
    LD A, 6
    LD E, 22
    CALL PSG_OUT
    LD A, 7
    LD E, $98               ; Enable Noise + Tone on Ch C!
    CALL PSG_OUT
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 3
    CALL PSG_OUT
    LD A, 10
    LD E, 13
    CALL PSG_OUT
    RET
.s4:
    ; SUNK / Victory Boom!
    LD A, 6
    LD E, 28
    CALL PSG_OUT
    LD A, 7
    LD E, $98
    CALL PSG_OUT
    LD A, 4
    LD E, $40
    CALL PSG_OUT
    LD A, 5
    LD E, 4
    CALL PSG_OUT
    LD A, 10
    LD E, 14
    CALL PSG_OUT
    RET
.s5:
    ; Water Splash (High-pitched soft PSG Noise!)
    LD A, 6
    LD E, 6
    CALL PSG_OUT
    LD A, 7
    LD E, $9C               ; Noise only on Ch C
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s6:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
    LD A, 9
    LD (SFX_TMR), A
    RET
.stl:
    LD A, 16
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

; ============================================================================
; 60-Column Slim-Font Strings
; ============================================================================
STR_TITLE:     DB "BATTLESHIP", 0
STR_SH_L:      DB "SHOTS:", 0
STR_HT_L:      DB "  HITS:", 0
STR_EN_L:      DB "/17   ENEMY:", 0
STR_SL5:       DB "/5", 0

STR_HDR_E:     DB "ENEMY WATERS (RADAR)", 0
STR_HDR_P:     DB "YOUR FLEET (DEFENSE)", 0

STR_LOG_DEP:   DB "DEPLOY 5 SHIPS MANUALLY OR PRESS [A] FOR AUTO-DEPLOY!", 0
STR_LOG_START: DB "BATTLE STATIONS!!  AIM TARGET RADAR + [SPACE] TO FIRE SALVO!", 0
STR_LOG_PMISS: DB "SPLASH! YOUR SALVO MISSED AT ", 0
STR_LOG_CPUW:  DB " -- ENEMY RETURNING FIRE...", 0
STR_LOG_PHIT:  DB "DIRECT HIT!! ENEMY HULL DAMAGED AT ", 0
STR_LOG_EX2:   DB "!!  CPU RETURNING FIRE...", 0
STR_LOG_PSUNK: DB "KABOOM!! YOU SUNK THE ENEMY ", 0
STR_LOG_SUNK2: DB "!!", 0
STR_LOG_CMISS: DB "ENEMY MISSED AT ", 0
STR_LOG_CHIT:  DB "WARNING! YOUR SHIP HIT AT ", 0
STR_LOG_CSUNK: DB "MAYDAY!! CPU SUNK YOUR ", 0
STR_LOG_YTURN: DB " -- YOUR TURN TO FIRE!", 0
STR_LOG_WIN:   DB "VICTORY!! ALL 5 ENEMY WARSHIPS DESTROYED!!", 0
STR_LOG_LOSE:  DB "DEFEAT! YOUR FLEET WAS SUNK -- ENEMY SHIPS REVEALED!", 0

STR_R_ENEMY:   DB "ENEMY: ", 0
STR_R_YOURS:   DB "YOURS: ", 0
STR_X_SUNK:    DB "[X]  ", 0

SHIP_NAME_PTRS:
    DW SN1, SN2, SN3, SN4, SN5
SN1: DB "CARRIER", 0
SN2: DB "BATTLESHIP", 0
SN3: DB "CRUISER", 0
SN4: DB "SUBMARINE", 0
SN5: DB "DESTROYER", 0

SHIP_SHORT_PTRS:
    DW SS1, SS2, SS3, SS4, SS5
SS1: DB "CAR", 0
SS2: DB "BAT", 0
SS3: DB "CRU", 0
SS4: DB "SUB", 0
SS5: DB "DES", 0

STR_DEP_P:     DB "DEPLOY: ", 0
STR_DIR_H:     DB " [H] ", 0
STR_DIR_V:     DB " [V] ", 0
STR_DEP_H:     DB "-- [SP] PLACE  [T] ROT  [A] AUTO", 0
STR_AIM_P:     DB "AIM TARGET: ", 0
STR_AI_H:      DB "  |  CPU AI: HUNT MODE  |  YOURS:", 0
STR_AI_T:      DB "  |  CPU AI: TARGETING! |  YOURS:", 0
STR_GO_NEXT:   DB "BATTLE COMPLETE! PRESS [SPACE] OR [R] FOR NEW NAVAL MATCH!", 0
STR_GUIDE:     DB "[ARW] AIM  [SP] FIRE/PLACE  [T] ROTATE  [A] AUTO  [R] NEW", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/battleship_assets/bs_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/battleship_assets/bs_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/battleship_assets/bs_pct.bin"
"""

def build_battleship():
    src = make_battleship_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_battleship.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_battleship.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_battleship.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_battleship()
