#!/usr/bin/env python3
"""
PJ06 Vertical SHMUP MSX1 32KB Flat ROM Builder
Builds 2 iconic Vertical SHMUPs with TRUE 1px (8-phase) 60fps vertical scrolling
(ZERO color clash thanks to TMS9918A per-scanline colors!), centered 20x16 arcade viewport
with left/right bezels, and our shared Bank 2 Proportional Slim Font HUD + Typewriter Log:
  1) build/pj06_starforce_1px.rom — Star Force style (Rapid Shot + Destructible Ground Cores)
  2) build/pj06_twinbee_1px.rom   — TwinBee style (Air Shot + Ground Bomb + Color-Changing Bells!)
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_vshmup_z80(is_twinbee):
    if is_twinbee == 0:
        area = "STAR FORCE 1PX"
        ed_tag = "AREA 01"
        pgt_file = "build/vshmup_assets/sf1_pgt.bin"
        pct_file = "build/vshmup_assets/sf1_pct.bin"
        lut_file = "build/vshmup_assets/sf1_vlut.bin"
        map_file = "build/vshmup_assets/map_starforce.bin"
        key_guide = "[ARROWS]FLY  [Z/SPC]RAPID SHOT  [1PX 60FPS SCROLL]"
        b1 = "> STAR FORCE 1PX (8-PHASE) 60FPS READY."
        b2 = "> DESTROY AERIAL FIGHTERS & GOLD GROUND CORES!"
        b3 = "> ZERO COLOR CLASH ON PER-SCANLINE VERTICAL SCROLL."
    else:
        area = "TWINBEE 1PX"
        ed_tag = "STAGE 1"
        pgt_file = "build/vshmup_assets/tb1_pgt.bin"
        pct_file = "build/vshmup_assets/tb1_pct.bin"
        lut_file = "build/vshmup_assets/tb1_vlut.bin"
        map_file = "build/vshmup_assets/map_twinbee.bin"
        key_guide = "[ARROWS]FLY  [Z/SPC]AIR SHOT  [X]GROUND BOMB"
        b1 = "> TWINBEE 1PX (8-PHASE) 60FPS READY."
        b2 = "> SHOOT WHITE CLOUDS FOR COLOR-CHANGING BELLS!"
        b3 = "> DROP [X] BOMBS ON ISLAND CANNONS FOR +500 PTS!"

    return f"""; ============================================================================
; PJ06 VERTICAL SHMUP: {area} ({ed_tag})
; MSX1 32KB Flat ROM ($4000-$BFFF), C-BIOS & Real MSX1 Compatible
; Centered 20x16 (160x128px) Playfield + Side Bezels + Bank 2 Slim HUD
; ============================================================================

IS_TWINBEE  EQU {is_twinbee}

; --- MSX1 BIOS ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

; --- Ports ---
VDP_DATA    EQU $98
VDP_CTRL    EQU $99
PSG_REG     EQU $A0
PSG_WR      EQU $A1

; --- VRAM ---
VRAM_PGT0   EQU $0000
VRAM_PGT1   EQU $0800
VRAM_PGT2   EQU $1000
VRAM_PNT    EQU $1800
VRAM_SAT    EQU $1B00
VRAM_PCT0   EQU $2000
VRAM_PCT1   EQU $2800
VRAM_PCT2   EQU $3000
VRAM_SGT    EQU $3800

; --- RAM ($C000-$DBFF) ---
RAM_HUD_PGT  EQU $C000      ; 2048B Bank 2 bitmap mirror
RAM_MAP      EQU $C800      ; 2048B mutable 64 rows x 32B (cols 0..19 active)
RAM_PNT_BUF  EQU $D000      ; 512B 32x16 PNT buffer (includes side bezels!)
RAM_VPAIR    EQU $D400      ; 2048B pre-packed (map[y][x]<<4)|map[(y+1)&63][x]

; --- Variables ($D200-$D3FF) ---
VAR_BASE    EQU $D200
V_FRAME     EQU $D200
V_KEY_DIR   EQU $D201       ; bit0=R, 1=L, 2=D, 3=U
V_KEY_SHOT  EQU $D202
V_KEY_BOMB  EQU $D203
V_KEY_BMB_O EQU $D204

; Player (screen X in 48..200, Y in 8..116 inside centered 20x16 viewport!)
PL_X        EQU $D210
PL_Y        EQU $D211
PL_SPEED    EQU $D212       ; 1 or 2 px/frame
PL_TWIN     EQU $D213       ; 0=normal, 1=wide twin shot
PL_BARRIER  EQU $D214       ; 0/1 shield
PL_LIFE     EQU $D215
PL_INV      EQU $D216
PL_SCORE    EQU $D217       ; 2B (in units of 10 pts)
PL_CORES    EQU $D219       ; Ground targets destroyed
PL_FIRE_CD  EQU $D21A

; Vertical Scroll Camera: CAM_Y in 0..511 (64 tiles x 8px, wraps cleanly via & $1FF!)
CAM_Y       EQU $D21C       ; 2B
HUD_DIRTY   EQU $D21E

; 3 Player Air Shots (3 x 3B = 9B: active, x, y)
SHOT_TAB    EQU $D220       ; $D220..$D228

; 1 TwinBee Ground Bomb (active timer, x, y)
BOMB_TMR    EQU $D22A
BOMB_X      EQU $D22B
BOMB_Y      EQU $D22C

; 1 TwinBee Bouncing Bell (active, x, y, vy_signed, color_state 0=Yel,1=Cyan,2=Wht,3=Grn)
BELL_ACT    EQU $D22E
BELL_X      EQU $D22F
BELL_Y      EQU $D230
BELL_VY     EQU $D231
BELL_COL    EQU $D232

; Explosion Spark
SPARK_TMR   EQU $D234
SPARK_X     EQU $D235
SPARK_Y     EQU $D236

; PSG
SFX_TMR     EQU $D238
SFX_TYPE    EQU $D239
BGM_TMR     EQU $D23A
BGM_IDX     EQU $D23B

; Typewriter Log
TW_ACTIVE   EQU $D23C
TW_IDX      EQU $D23D
TW_X        EQU $D23E
TW_TMR      EQU $D23F
LOG_BUF_0   EQU $D240       ; 52B
LOG_BUF_1   EQU $D274       ; 52B
LOG_BUF_2   EQU $D2A8       ; 52B

; 5 Aerial Enemies x 6B = 30B ($D300..$D31D): active, type(0..2), x, y, vx, timer
ENEMY_TAB   EQU $D300
NUM_ENEMIES EQU 5
SPAWN_TMR   EQU $D320

TMP_0       EQU $D330
TMP_1       EQU $D331
TMP_2       EQU $D332
TMP_3       EQU $D333
NUM_STR     EQU $D340

; ============================================================================
; ROM HEADER ($4000)
; ============================================================================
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

    ; Load 16 SHMUP 8x8 sprites ($3800)
    LD HL, DATA_SPRITES
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    ; Load Bank 0+1 PGT & PCT
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM

    ; Map Bank 2 PNT ($1A00..$1AFF) 1:1 to 0..255
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL INIT_GAME

; ============================================================================
; MAIN 60FPS LOOP (SAT FIRST -> OTIR PNT -> 1PX VERTICAL SCROLL!)
; ============================================================================
MAIN_LOOP:
    HALT

    LD HL, V_FRAME
    INC (HL)

    ; 1. VBlank Priority: SAT FIRST, then 512B OTIR PNT burst (both inside VBlank!)
    DI
    CALL UPDATE_SAT
    CALL BLIT_PNT_PLAYFIELD
    EI

    ; 2. Scroll Camera UP through map (visual scrolls DOWN 1px every single frame = 60px/s!)
    LD HL, (CAM_Y)
    DEC HL
    LD A, H
    AND 1                   ; Wrap 0..511 (64 tiles x 8px)
    LD H, A
    LD (CAM_Y), HL
    CALL BUILD_PNT_BUFFER   ; Ultra-fast 20x16 (320 tiles) -> ~10.5k T-states!

    ; 3. Typewriter Log & HUD refresh
    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_STATUS
.no_hud:

    ; 4. Inputs, Player, Shots, Bomb, Bell, Enemies, PSG
    CALL READ_INPUT
    CALL UPDATE_PLAYER
    CALL UPDATE_SHOTS
    LD A, IS_TWINBEE
    OR A
    CALL NZ, UPDATE_BOMB
    LD A, IS_TWINBEE
    OR A
    CALL NZ, UPDATE_BELL
    CALL UPDATE_ENEMIES
    CALL UPDATE_TIMERS
    CALL PSG_UPDATE

    JP MAIN_LOOP

; ============================================================================
; MAP_ROM_PAGE2 & VDP LOW-LEVEL
; ============================================================================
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

BLIT_PNT_PLAYFIELD:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

; ============================================================================
; INIT GAME & SIDE BEZELS IN RAM_PNT_BUF
; ============================================================================
INIT_GAME:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0140
    LD (HL), 0
    LDIR

    LD HL, DATA_MAP
    LD DE, RAM_MAP
    LD BC, 2048
    LDIR
    CALL BUILD_VPAIR_MAP

    ; Pre-fill static Left (cols 0..5) & Right (cols 26..31) Arcade Bezels in RAM_PNT_BUF!
    LD HL, RAM_PNT_BUF
    LD B, 16
.bz_r:
    PUSH BC
    ; Cols 0..4 = 255 (bezel bg), Col 5 = 253 (bezel left edge)
    LD B, 5
.bzl:
    LD (HL), 255
    INC HL
    DJNZ .bzl
    LD (HL), 253
    INC HL
    ; Skip 20 playfield cols (6..25)
    LD DE, 20
    ADD HL, DE
    ; Col 26 = 254 (bezel right edge), Cols 27..31 = 255
    LD (HL), 254
    INC HL
    LD B, 5
.bzr:
    LD (HL), 255
    INC HL
    DJNZ .bzr
    POP BC
    DJNZ .bz_r

    ; Initial player state (center bottom of 20x16 viewport: X=124, Y=104)
    LD A, 124
    LD (PL_X), A
    LD A, 104
    LD (PL_Y), A
    LD A, 2
    LD (PL_SPEED), A
    LD A, 3
    LD (PL_LIFE), A
    LD HL, 400
    LD (CAM_Y), HL

    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_HEADER
    CALL BUILD_PNT_BUFFER
    LD A, 1
    LD (HUD_DIRTY), A

    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

; Pre-pack RAM_VPAIR[y][x] = (RAM_MAP[y][x]<<4) | RAM_MAP[(y+1)&63][x]
BUILD_VPAIR_MAP:
    PUSH HL
    PUSH DE
    PUSH BC
    LD HL, RAM_MAP
    LD DE, RAM_VPAIR
    LD B, 64
.vp_row:
    PUSH BC
    ; Compute next row ptr in IX (wrap row 63 -> row 0!)
    LD A, B
    CP 1
    JR NZ, .vp_nrm
    LD IX, RAM_MAP
    JR .vp_cols
.vp_nrm:
    PUSH HL
    POP IX
    LD BC, 32
    ADD IX, BC
.vp_cols:
    LD B, 20
.vp_c:
    LD A, (HL)
    RLCA
    RLCA
    RLCA
    RLCA
    OR (IX+0)
    LD (DE), A
    INC HL
    INC IX
    INC DE
    DJNZ .vp_c
    LD BC, 12               ; pad 32 - 20 = 12
    ADD HL, BC
    EX DE, HL
    ADD HL, BC
    EX DE, HL
    POP BC
    DJNZ .vp_row
    POP BC
    POP DE
    POP HL
    RET

; ============================================================================
; ULTRA-FAST 20x16 (320-TILE) 1PX (8-PHASE) VERTICAL SCROLL BUILDER (~10.5k T!)
; ============================================================================
BUILD_PNT_BUFFER:
    ; ty0 = (CAM_Y >> 3) & 63
    LD HL, (CAM_Y)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    AND 63
    LD (TMP_2), A           ; current map row (0..63)

    ; sub_y = CAM_Y & 7
    LD A, (CAM_Y)
    AND 7
    JR NZ, .v_shift

    ; Phase 0: copy 20 bytes per row from RAM_MAP into RAM_PNT_BUF+6 (skipping left bezel!)
    LD DE, RAM_PNT_BUF + 6
    LD A, 16
.p0_r:
    LD (TMP_0), A
    ; HL = RAM_MAP + TMP_2 * 32
    LD A, (TMP_2)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_MAP
    ADD HL, BC
    LD BC, 20
    LDIR
    ; Advance DE by 12 (skip right + next left bezel!)
    EX DE, HL
    LD BC, 12
    ADD HL, BC
    EX DE, HL
    LD A, (TMP_2)
    INC A
    AND 63
    LD (TMP_2), A
    LD A, (TMP_0)
    DEC A
    JR NZ, .p0_r
    RET

.v_shift:
    ; A = 1..7 -> LUT page = DATA_VLUT/256 + (A - 1)
    DEC A
    ADD A, DATA_VLUT / 256
    LD (TMP_3), A           ; save LUT page

    LD DE, RAM_PNT_BUF + 6
    LD A, 16
.vs_r:
    LD (TMP_0), A
    ; HL = RAM_VPAIR + TMP_2 * 32
    LD A, (TMP_2)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_VPAIR
    ADD HL, BC
    LD A, (TMP_3)
    LD B, A                 ; B = LUT page! (BC = O(1) LUT ptr!)

    ; Unrolled 10x2 = 20 tiles per row! (~33T/tile x 320 = ~10.5k T-states!)
    LD A, 2
.vs_half:
    LD (TMP_1), A
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
    LD A, (TMP_1)
    DEC A
    JR NZ, .vs_half

    ; Advance DE by 12 (bezel columns)
    EX DE, HL
    LD BC, 12
    ADD HL, BC
    EX DE, HL
    LD A, (TMP_2)
    INC A
    AND 63
    LD (TMP_2), A
    LD A, (TMP_0)
    DEC A
    JR NZ, .vs_r
    RET

; ============================================================================
; INPUTS & PLAYER MOVEMENT
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_DIR), A
    LD (V_KEY_SHOT), A
    LD (V_KEY_BOMB), A

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nr
    LD A, (V_KEY_DIR)
    OR 1
    LD (V_KEY_DIR), A
.nr:
    BIT 4, B
    JR NZ, .nl
    LD A, (V_KEY_DIR)
    OR 2
    LD (V_KEY_DIR), A
.nl:
    BIT 6, B
    JR NZ, .nd
    LD A, (V_KEY_DIR)
    OR 4
    LD (V_KEY_DIR), A
.nd:
    BIT 5, B
    JR NZ, .nu
    LD A, (V_KEY_DIR)
    OR 8
    LD (V_KEY_DIR), A
.nu:
    BIT 0, B
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_SHOT), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_SHOT), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_BOMB), A
.nx:
    LD A, 1
    CALL GTSTCK
    OR A
    JR Z, .jt
    CP 1
    JR Z, .ju
    CP 3
    JR Z, .jr
    CP 5
    JR Z, .jd
    CP 7
    JR Z, .jl
    JR .jt
.jr: LD A, (V_KEY_DIR)
    OR 1
    LD (V_KEY_DIR), A
    JR .jt
.jl: LD A, (V_KEY_DIR)
    OR 2
    LD (V_KEY_DIR), A
    JR .jt
.jd: LD A, (V_KEY_DIR)
    OR 4
    LD (V_KEY_DIR), A
    JR .jt
.ju: LD A, (V_KEY_DIR)
    OR 8
    LD (V_KEY_DIR), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_SHOT), A
    RET

UPDATE_PLAYER:
    ; Move within 20x16 centered viewport: X in 48..200, Y in 8..116
    LD A, (PL_SPEED)
    LD C, A
    LD A, (V_KEY_DIR)
    LD B, A
    BIT 0, B
    JR Z, .ml
    LD A, (PL_X)
    ADD A, C
    CP 201
    JR C, .mxr
    LD A, 200
.mxr: LD (PL_X), A
.ml:
    BIT 1, B
    JR Z, .md
    LD A, (PL_X)
    SUB C
    CP 48
    JR NC, .mxl
    LD A, 48
.mxl: LD (PL_X), A
.md:
    BIT 2, B
    JR Z, .mu
    LD A, (PL_Y)
    ADD A, C
    CP 117
    JR C, .myd
    LD A, 116
.myd: LD (PL_Y), A
.mu:
    BIT 3, B
    JR Z, .fire_chk
    LD A, (PL_Y)
    SUB C
    CP 8
    JR NC, .myu
    LD A, 8
.myu: LD (PL_Y), A

.fire_chk:
    ; Rapid Air Shot [Z/SPACE]
    LD A, (PL_FIRE_CD)
    OR A
    JR Z, .can_fire
    DEC A
    LD (PL_FIRE_CD), A
    JR .bomb_chk
.can_fire:
    LD A, (V_KEY_SHOT)
    OR A
    JR Z, .bomb_chk
    ; Find free shot slot (3 slots)
    LD HL, SHOT_TAB
    LD B, 3
.fs:
    LD A, (HL)
    OR A
    JR Z, .spawn_shot
    INC HL
    INC HL
    INC HL
    DJNZ .fs
    JR .bomb_chk
.spawn_shot:
    LD (HL), 1
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_Y)
    SUB 6
    LD (HL), A
    LD A, 6                 ; Fast rapid fire (10 shots/sec!)
    LD (PL_FIRE_CD), A
    LD A, 1
    CALL PLAY_SFX

.bomb_chk:
    ; TwinBee Ground Bomb [X]
    LD A, IS_TWINBEE
    OR A
    RET Z
    LD A, (V_KEY_BOMB)
    LD B, A
    LD A, (V_KEY_BMB_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_BMB_O), A
    LD A, C
    OR A
    RET Z
    LD A, (BOMB_TMR)
    OR A
    RET NZ
    LD A, 18                ; Bomb falls 18 frames then impacts ground!
    LD (BOMB_TMR), A
    LD A, (PL_X)
    LD (BOMB_X), A
    LD A, (PL_Y)
    SUB 6
    LD (BOMB_Y), A
    LD A, 5
    CALL PLAY_SFX
    RET

; ============================================================================
; AIR SHOTS: HIT AERIAL ENEMIES, STAR FORCE CORES, TWINBEE CLOUDS & BELLS!
; ============================================================================
UPDATE_SHOTS:
    LD IX, SHOT_TAB
    LD B, 3
.sh_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .sh_nxt
    LD A, (IX+2)
    SUB 4                   ; Fast 4px/frame upward shot!
    JP C, .sh_kill
    CP 4
    JP C, .sh_kill
    LD (IX+2), A

    ; 1. Check Aerial Enemies
    PUSH IX
    LD IY, ENEMY_TAB
    LD C, NUM_ENEMIES
.sh_en:
    LD A, (IY+0)
    OR A
    JR Z, .sen_n
    LD A, (IX+1)
    SUB (IY+2)
    JR NC, .sdx
    NEG
.sdx:
    CP 9
    JR NC, .sen_n
    LD A, (IX+2)
    SUB (IY+3)
    JR NC, .sdy
    NEG
.sdy:
    CP 9
    JR NC, .sen_n
    ; HIT AERIAL ENEMY!
    LD (IY+0), 0
    LD (IX+0), 0
    LD A, (IY+2)
    LD (SPARK_X), A
    LD A, (IY+3)
    LD (SPARK_Y), A
    LD A, 8
    LD (SPARK_TMR), A
    LD HL, (PL_SCORE)
    LD DE, 10               ; +100 pts
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    POP IX
    JP .sh_nxt
.sen_n:
    LD DE, 6
    ADD IY, DE
    DEC C
    JR NZ, .sh_en
    POP IX

    ; 2. TwinBee: Check Shooting the Falling Bell (Bounce + Cycle Color!)
    LD A, IS_TWINBEE
    OR A
    JR Z, .chk_bg_hit
    LD A, (BELL_ACT)
    OR A
    JR Z, .chk_bg_hit
    LD A, (IX+1)
    LD B, A
    LD A, (BELL_X)
    SUB B
    JR NC, .bdx
    NEG
.bdx:
    CP 9
    JR NC, .chk_bg_hit
    LD A, (IX+2)
    LD B, A
    LD A, (BELL_Y)
    SUB B
    JR NC, .bdy
    NEG
.bdy:
    CP 9
    JR NC, .chk_bg_hit
    ; BOUNCE BELL & CYCLE COLOR!
    LD (IX+0), 0
    LD A, $F4               ; Upward bounce (-12)
    LD (BELL_VY), A
    LD A, (BELL_COL)
    INC A
    AND 3
    LD (BELL_COL), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_BELL_HIT
    CALL LOG_PUSH
    JP .sh_nxt

.chk_bg_hit:
    ; 3. Check BG Tile at Shot (Star Force: Core=5, TwinBee: Cloud=4)
    LD A, (IX+1)
    LD B, A                 ; screen X (48..200)
    LD A, (IX+2)
    LD C, A                 ; screen Y (0..127)
    CALL GET_MAP_AT_SCREEN
    LD A, IS_TWINBEE
    OR A
    JR NZ, .tb_cloud
    ; Star Force: Destroy Ground Core (5 -> 6 Crater!)
    LD A, (HL)
    CP 5
    JP NZ, .sh_nxt
    LD (HL), 6
    CALL BUILD_VPAIR_MAP
    LD (IX+0), 0
    LD A, (IX+1)
    LD (SPARK_X), A
    LD A, (IX+2)
    LD (SPARK_Y), A
    LD A, 10
    LD (SPARK_TMR), A
    LD HL, PL_CORES
    INC (HL)
    LD HL, (PL_SCORE)
    LD DE, 50               ; +500 pts!
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_SF_CORE
    CALL LOG_PUSH
    JP .sh_nxt

.tb_cloud:
    ; TwinBee: Shoot Cloud (4 -> 0) to spawn a Bouncing Yellow Bell!
    LD A, (HL)
    CP 4
    JP NZ, .sh_nxt
    LD (HL), 0
    CALL BUILD_VPAIR_MAP
    LD (IX+0), 0
    LD A, (BELL_ACT)
    OR A
    JP NZ, .sh_nxt
    LD A, 1
    LD (BELL_ACT), A
    LD A, (IX+1)
    LD (BELL_X), A
    LD A, (IX+2)
    LD (BELL_Y), A
    LD A, $F6
    LD (BELL_VY), A
    XOR A
    LD (BELL_COL), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_BELL_POP
    CALL LOG_PUSH
    JP .sh_nxt

.sh_kill:
    LD (IX+0), 0
.sh_nxt:
    LD DE, 3
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .sh_lp
    RET

; Map screen (B=x in 48..207, C=y in 0..127) -> HL = RAM_MAP pointer
GET_MAP_AT_SCREEN:
    LD A, B
    SUB 44                  ; center offset (48 - 4)
    SRL A
    SRL A
    SRL A                   ; tx (0..19)
    CP 20
    JR C, .tx_o
    LD A, 19
.tx_o:
    LD (TMP_0), A
    ; world_y = (CAM_Y + C) & 511 -> ty = world_y >> 3 (0..63)
    LD HL, (CAM_Y)
    LD E, C
    LD D, 0
    ADD HL, DE
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    AND 63
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *32
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_MAP
    ADD HL, DE
    RET

; ============================================================================
; TWINBEE GROUND BOMB & BOUNCING COLOR BELL
; ============================================================================
UPDATE_BOMB:
    LD A, (BOMB_TMR)
    OR A
    RET Z
    DEC A
    LD (BOMB_TMR), A
    LD A, (BOMB_Y)
    SUB 2
    LD (BOMB_Y), A
    LD A, (BOMB_TMR)
    OR A
    RET NZ
    ; Impact! Check Ground Cannon (5 -> 6 Crater!)
    LD A, (BOMB_X)
    LD B, A
    LD A, (BOMB_Y)
    LD C, A
    CALL GET_MAP_AT_SCREEN
    LD A, (HL)
    CP 5
    RET NZ
    LD (HL), 6
    CALL BUILD_VPAIR_MAP
    LD A, (BOMB_X)
    LD (SPARK_X), A
    LD A, (BOMB_Y)
    LD (SPARK_Y), A
    LD A, 10
    LD (SPARK_TMR), A
    LD HL, PL_CORES
    INC (HL)
    LD HL, (PL_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_TB_BOMB
    CALL LOG_PUSH
    RET

UPDATE_BELL:
    LD A, (BELL_ACT)
    OR A
    RET Z
    ; Gravity on bell every 2 frames
    LD A, (V_FRAME)
    AND 1
    JR NZ, .bl_catch
    LD A, (BELL_VY)
    INC A
    BIT 7, A
    JR NZ, .bvy_o
    CP 4
    JR C, .bvy_o
    LD A, 4
.bvy_o:
    LD (BELL_VY), A
    ; Add signed VY/2 to BELL_Y
    SRA A
    LD B, A
    LD A, (BELL_Y)
    ADD A, B
    CP 122
    JR C, .by_o
    XOR A
    LD (BELL_ACT), A
    RET
.by_o:
    LD (BELL_Y), A

.bl_catch:
    LD A, (PL_X)
    LD B, A
    LD A, (BELL_X)
    SUB B
    JR NC, .cdx
    NEG
.cdx:
    CP 9
    RET NC
    LD A, (PL_Y)
    LD B, A
    LD A, (BELL_Y)
    SUB B
    JR NC, .cdy
    NEG
.cdy:
    CP 9
    RET NC
    ; CAUGHT BELL! Apply power-up based on BELL_COL (0=Bonus,1=Speed,2=Twin,3=Barrier)
    XOR A
    LD (BELL_ACT), A
    LD A, 4
    CALL PLAY_SFX
    LD A, (BELL_COL)
    OR A
    JR Z, .bc_0
    CP 1
    JR Z, .bc_1
    CP 2
    JR Z, .bc_2
    LD A, 1
    LD (PL_BARRIER), A
    LD HL, MSG_BELL_BAR
    JR .bc_fin
.bc_0:
    LD HL, (PL_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (PL_SCORE), HL
    LD HL, MSG_BELL_PTS
    JR .bc_fin
.bc_1:
    LD A, 3
    LD (PL_SPEED), A
    LD HL, MSG_BELL_SPD
    JR .bc_fin
.bc_2:
    LD A, 1
    LD (PL_TWIN), A
    LD HL, MSG_BELL_TWN
.bc_fin:
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_HEADER
    RET

; ============================================================================
; AERIAL ENEMIES (SPAWN + WEAVE + COLLISION)
; ============================================================================
UPDATE_ENEMIES:
    LD HL, SPAWN_TMR
    INC (HL)
    LD A, (HL)
    CP 36
    JR C, .mv_en
    LD (HL), 0
    ; Spawn new enemy in free slot
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.sp_lp:
    LD A, (IX+0)
    OR A
    JR Z, .do_sp
    LD DE, 6
    ADD IX, DE
    DJNZ .sp_lp
    JR .mv_en
.do_sp:
    LD (IX+0), 1
    LD A, (V_FRAME)
    AND 3
    CP 3
    JR C, .st_o
    XOR A
.st_o:
    LD (IX+1), A            ; type 0..2
    LD A, (V_FRAME)
    RLCA
    RLCA
    AND $7F
    ADD A, 56               ; X in 56..183
    LD (IX+2), A
    LD (IX+3), 2            ; top of screen
    LD (IX+4), 1            ; vx
    LD (IX+5), 0

.mv_en:
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.me_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .me_n
    INC (IX+5)
    ; Move down 1px every frame (or 2px for type 2)
    LD A, (IX+3)
    INC A
    CP 122
    JR C, .my_o
    LD (IX+0), 0
    JP .me_n
.my_o:
    LD (IX+3), A
    ; Weave left/right
    LD A, (IX+5)
    AND 1
    JR NZ, .e_col
    LD A, (IX+5)
    AND $20
    LD A, (IX+2)
    JR Z, .ew_r
    DEC A
    CP 50
    JR NC, .ew_s
    LD A, 50
    JR .ew_s
.ew_r:
    INC A
    CP 198
    JR C, .ew_s
    LD A, 198
.ew_s:
    LD (IX+2), A

.e_col:
    LD A, (PL_INV)
    OR A
    JP NZ, .me_n
    LD A, (PL_X)
    SUB (IX+2)
    JR NC, .ex_p
    NEG
.ex_p:
    CP 7
    JR NC, .me_n
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .ey_p
    NEG
.ey_p:
    CP 7
    JR NC, .me_n
    ; HIT PLAYER!
    LD (IX+0), 0
    LD A, (PL_BARRIER)
    OR A
    JR Z, .p_dmg
    XOR A
    LD (PL_BARRIER), A
    LD A, 35
    LD (PL_INV), A
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_BAR_BRK
    CALL LOG_PUSH
    CALL HUD_DRAW_HEADER
    JP .me_n
.p_dmg:
    LD A, 2
    CALL PLAY_SFX
    LD A, (PL_LIFE)
    DEC A
    JR NZ, .pl_o
    LD A, 3
.pl_o:
    LD (PL_LIFE), A
    LD A, 50
    LD (PL_INV), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_HIT
    CALL LOG_PUSH
.me_n:
    LD DE, 6
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .me_lp
    RET

; ============================================================================
; UPDATE_SAT (VBlank FIRST!)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR

    ; Sprite 0: Player Ship
    LD A, (PL_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (PL_X)
    OUT (VDP_DATA), A
    LD A, IS_TWINBEE
    OUT (VDP_DATA), A       ; 0=StarForce ship, 1=TwinBee ship
    LD A, (PL_INV)
    AND 2
    LD A, 15                ; Bright White ship (or Light Green if Barrier!)
    JR Z, .pc1
    LD A, 9
    JR .pc2
.pc1:
    LD B, A
    LD A, (PL_BARRIER)
    OR A
    LD A, B
    JR Z, .pc2
    LD A, 3                 ; Green Barrier tint!
.pc2:
    OUT (VDP_DATA), A

    ; Sprites 1..3: Player Air Shots
    LD IX, SHOT_TAB
    LD B, 3
.ss_lp:
    LD A, (IX+0)
    OR A
    JR Z, .ss_h
    LD A, (IX+2)
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OUT (VDP_DATA), A
    LD A, (PL_TWIN)
    ADD A, 2                ; 2=SHOT_1, 3=SHOT_2
    OUT (VDP_DATA), A
    LD A, 11                ; Yellow laser
    OUT (VDP_DATA), A
    JR .ss_n
.ss_h:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
.ss_n:
    INC IX
    INC IX
    INC IX
    DJNZ .ss_lp

    ; Sprite 4: TwinBee Ground Bomb
    LD A, (BOMB_TMR)
    OR A
    JR Z, .sb_h
    LD A, (BOMB_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (BOMB_X)
    OUT (VDP_DATA), A
    LD A, 4                 ; SPR_BOMB
    OUT (VDP_DATA), A
    LD A, 9                 ; Light Red
    OUT (VDP_DATA), A
    JR .s_bell
.sb_h:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A

.s_bell:
    ; Sprite 5: TwinBee Color-Changing Bell
    LD A, (BELL_ACT)
    OR A
    JR Z, .sbl_h
    LD A, (BELL_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (BELL_X)
    OUT (VDP_DATA), A
    LD A, 5                 ; SPR_BELL
    OUT (VDP_DATA), A
    LD A, (BELL_COL)
    LD E, A
    LD D, 0
    LD HL, BELL_PAL
    ADD HL, DE
    LD A, (HL)
    OUT (VDP_DATA), A
    JR .s_spk
.sbl_h:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A

.s_spk:
    ; Sprite 6: Explosion Spark
    LD A, (SPARK_TMR)
    OR A
    JR Z, .sp_h
    LD A, (SPARK_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (SPARK_X)
    OUT (VDP_DATA), A
    LD A, 10                ; SPR_SPARK
    OUT (VDP_DATA), A
    LD A, 11
    OUT (VDP_DATA), A
    JR .s_ens
.sp_h:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A

.s_ens:
    ; Sprites 7..11: 5 Aerial Enemies
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.se_lp:
    LD A, (IX+0)
    OR A
    JR Z, .se_h
    LD A, (IX+3)
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+2)
    OUT (VDP_DATA), A
    LD A, (IX+1)
    ADD A, 6                ; 6, 7, 8
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OR A
    LD A, 9                 ; Red
    JR Z, .se_c
    CP 1
    LD A, 13                ; Magenta
    JR Z, .se_c
    LD A, 7                 ; Cyan
.se_c:
    OUT (VDP_DATA), A
    JR .se_n
.se_h:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
.se_n:
    LD DE, 6
    ADD IX, DE
    DJNZ .se_lp

    LD A, $D0
    OUT (VDP_DATA), A
    RET

BELL_PAL:
    DB 11, 7, 15, 3         ; Yellow, Cyan, White, Light Green

UPDATE_TIMERS:
    LD A, (PL_INV)
    OR A
    JR Z, .t1
    DEC A
    LD (PL_INV), A
.t1:
    LD A, (SPARK_TMR)
    OR A
    RET Z
    DEC A
    LD (SPARK_TMR), A
    RET

; ============================================================================
; BANK 2 (256x64px) PROPORTIONAL SLIM FONT HUD & TYPEWRITER LOG
; ============================================================================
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
    LD BC, 15*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 15*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 256 + 18*8
    LD BC, 13*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 512 + 8
    LD BC, 15*8
    CALL VDP_FILLVM
    LD A, $31
    LD HL, VRAM_PCT2 + 512 + 18*8
    LD BC, 13*8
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
    PUSH AF
    LD H, A
    LD L, 0
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    ADD A, VRAM_PGT2 / 256
    LD D, A
    LD E, 0
    LD C, 0
    DI
    CALL VDP_LDIRVM
    EI
    RET

HUD_DRAW_HEADER:
    LD C, 1
    LD B, 7
    CALL HUD_CLEAR_STRIP
    LD HL, STR_AREA
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_ED_TAG
    LD B, 128
    LD C, 1
    CALL HUD_DRAW_STR
    LD A, (PL_BARRIER)
    OR A
    JR NZ, .hb_bar
    LD A, (PL_TWIN)
    OR A
    JR NZ, .hb_twn
    LD HL, STR_ST_NRM
    LD E, $71
    JR .hb_dr
.hb_bar:
    LD HL, STR_ST_BAR
    LD E, $31
    JR .hb_dr
.hb_twn:
    LD HL, STR_ST_TWN
    LD E, $F1
.hb_dr:
    PUSH HL
    DI
    LD A, E
    LD HL, VRAM_PCT2 + 24*8
    LD BC, 7*8
    CALL VDP_FILLVM
    EI
    POP HL
    LD B, 196
    LD C, 1
    CALL HUD_DRAW_STR
    LD A, 0
    LD B, 1
    CALL HUD_UPLOAD_ROWS
    RET

HUD_DRAW_STATUS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    ; Row 1: Ship icon + LIFE + Ground Cores/Cannons count
    LD HL, DATA_SPRITES + 12*8
    LD B, 1
    LD C, 9
    CALL HUD_DRAW_ICON
    LD HL, STR_LIFE
    LD B, 16
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_LIFE)
    ADD A, '0'
    LD B, 40
    LD C, 10
    CALL PLOT_SLIM_CHAR

    LD HL, DATA_SPRITES + 14*8
    LD B, 18
    LD C, 9
    CALL HUD_DRAW_ICON
    LD HL, STR_CORES
    LD B, 152
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_CORES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 186
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2: SCORE + Scroll/Bell info
    LD HL, STR_SCORE
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (PL_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 55
    LD C, 18
    CALL HUD_DRAW_STR

    LD HL, STR_MODE_INFO
    LD B, 144
    LD C, 18
    CALL HUD_DRAW_STR

    ; Row 3: Viewport spec
    LD HL, STR_SPEC_LINE
    LD B, 8
    LD C, 25
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_DRAW_ICON:
    LD D, 8
.ic:
    PUSH DE
    PUSH HL
    LD A, (HL)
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
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, L
    LD L, A
    JR NC, .inc2
    INC H
.inc2:
    LD DE, RAM_HUD_PGT
    ADD HL, DE
    POP AF
    LD (HL), A
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .ic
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
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, 6
    LD B, 1
    CALL HUD_UPLOAD_ROWS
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

FMT_DEC2:
    LD B, '0'
.f2: CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    ADD A, '0'
    LD HL, NUM_STR
    LD (HL), B
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 0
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

; ============================================================================
; PSG SOUND
; ============================================================================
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

PSG_UPDATE:
    LD HL, BGM_TMR
    INC (HL)
    LD A, (HL)
    AND 7
    JR NZ, .bdec
    LD A, (BGM_IDX)
    INC A
    AND 7
    LD (BGM_IDX), A
    LD E, A
    LD D, 0
    LD HL, BGM_NOTES
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 5
    CALL PSG_OUT
    JR .su
.bdec:
    CP 4
    JR NZ, .su
    LD A, 8
    LD E, 0
    CALL PSG_OUT
.su:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD B, A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 2
    JR Z, .s2
    CP 4
    JR Z, .s4
    ; 3/5 = Explosion / Bomb
    LD A, 4
    LD E, $C0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s1: ; Crisp Laser Shot
    LD A, 4
    LD E, $38
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s2: ; Hit
    LD A, 4
    LD E, $E0
    CALL PSG_OUT
    LD A, 5
    LD E, 4
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s4: ; Bell chime!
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
.s6:
    LD A, 4
    LD E, $28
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

BGM_NOTES:
    DB $D5, $AA, $8E, $AA, $D5, $7E, $8E, $AA

; ============================================================================
; STRINGS
; ============================================================================
STR_AREA:      DB "{area}", 0
STR_ED_TAG:    DB "{ed_tag}", 0
STR_ST_NRM:    DB "[1PX 60F]", 0
STR_ST_BAR:    DB "[BARRIER]", 0
STR_ST_TWN:    DB "[TWIN!]", 0
STR_LIFE:      DB "SHIP", 0
STR_CORES:     DB "GROUND", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_MODE_INFO: DB "SCROLL: 1PX 8-PH", 0
STR_SPEC_LINE: DB "VIEWPORT: 20X16 (160X128)  ZERO COLOR CLASH", 0
STR_KEY_GUIDE: DB "{key_guide}", 0

MSG_B1:        DB "{b1}", 0
MSG_B2:        DB "{b2}", 0
MSG_B3:        DB "{b3}", 0
MSG_SF_CORE:   DB "> GROUND CORE DESTROYED! +500 BONUS PTS!", 0
MSG_TB_BOMB:   DB "> DIRECT BOMB HIT ON ISLAND CANNON! +500!", 0
MSG_BELL_POP:  DB "> BELL APPEARED! SHOOT IT TO CHANGE COLOR!", 0
MSG_BELL_HIT:  DB "> BELL BOUNCED! COLOR CYCLED!", 0
MSG_BELL_PTS:  DB "> CAUGHT YELLOW BELL! +500 BONUS PTS!", 0
MSG_BELL_SPD:  DB "> CAUGHT CYAN BELL! SPEED UP!", 0
MSG_BELL_TWN:  DB "> CAUGHT WHITE BELL! TWIN WIDE SHOT!", 0
MSG_BELL_BAR:  DB "> CAUGHT GREEN BELL! BARRIER ACTIVATED!", 0
MSG_BAR_BRK:   DB "> BARRIER ABSORBED ENEMY IMPACT!", 0
MSG_HIT:       DB "> SHIP DAMAGED! EVADE ENEMY FORMATION!", 0

; ============================================================================
; BINARY ASSETS (256B-Aligned V-LUTs!)
; ============================================================================
    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"             ; 512B
DATA_SPRITES:
    INCBIN "build/vshmup_assets/vshmup_sprites.bin" ; 128B

    ORG $6400
DATA_VLUT:
    INCBIN "{lut_file}"                             ; 1792B (7 x 256B)

    ORG $7000
DATA_MAP:
    INCBIN "{map_file}"                             ; 2048B (64 x 32B)

    ORG $8000
DATA_PGT:
    INCBIN "{pgt_file}"                             ; 2048B
DATA_PCT:
    INCBIN "{pct_file}"                             ; 2048B
"""

def build_vshmup_all():
    for is_tb, fname in [(0, "pj06_starforce_1px.rom"), (1, "pj06_twinbee_1px.rom")]:
        src = make_vshmup_z80(is_tb)
        asm_path = os.path.join(BASE_DIR, "build", fname.replace(".rom", ".asm"))
        with open(asm_path, "w") as f: f.write(src)
        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        rom_path = os.path.join(BASE_DIR, "build", fname)
        with open(rom_path, "wb") as f: f.write(rom)
        print(f"Built {fname}: {len(rom)}B (used {used}B / 32768B, code $4000..${syms['BGM_NOTES']+8:04X})")

if __name__ == "__main__":
    build_vshmup_all()
