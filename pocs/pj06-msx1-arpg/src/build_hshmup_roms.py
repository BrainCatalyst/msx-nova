#!/usr/bin/env python3
"""
PJ06 Horizontal SHMUP MSX1 32KB Flat ROM Builder
Builds 2 iconic Horizontal SHMUPs on 32x16 (256x128px = 18:9 Widescreen) with:
  - TRUE 1px (8-phase) 60fps horizontal scrolling (8x-unrolled RAM_PAIR_MAP + OTIRx2)
  - ZERO-FPS-DROP 16-byte incremental Typewriter Log (only uploads 2 tiles/char!)
  - SAT-first VBlank priority
  1) build/pj06_gradius_1px.rom — Gradius style (Power-Up Gauge, Capsules, Laser, Trailing Option, Shield)
  2) build/pj06_rtype_1px.rom   — R-TYPE style (Hold-[Z] Wave Cannon Charge Bar + [X] Detachable Force Pod!)
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_hshmup_z80(is_rtype):
    if is_rtype == 0:
        area = "GRADIUS 1PX"
        ed_tag = "STAGE 1"
        pgt_file = "build/hshmup_assets/grad1_pgt.bin"
        pct_file = "build/hshmup_assets/grad1_pct.bin"
        lut_file = "build/hshmup_assets/grad1_hlut.bin"
        map_file = "build/hshmup_assets/map_gradius.bin"
        key_guide = "[ARROWS]FLY  [Z/SPC]FIRE  [X]ACTIVATE POWER-UP"
        b1 = "> GRADIUS 1PX (8-PHASE) 60FPS WIDESCREEN READY."
        b2 = "> COLLECT RED CAPSULES & PRESS [X] TO POWER UP!"
        b3 = "> UNLOCK LASER, TRAILING OPTION ORB & SHIELD!"
    else:
        area = "R-TYPE 1PX"
        ed_tag = "STAGE 1"
        pgt_file = "build/hshmup_assets/rtyp1_pgt.bin"
        pct_file = "build/hshmup_assets/rtyp1_pct.bin"
        lut_file = "build/hshmup_assets/rtyp1_hlut.bin"
        map_file = "build/hshmup_assets/map_rtype.bin"
        key_guide = "[ARROWS]FLY  [Z/SPC]SHOT/HOLD BEAM  [X]FORCE POD"
        b1 = "> R-TYPE 1PX (8-PHASE) 60FPS WIDESCREEN READY."
        b2 = "> HOLD [Z] TO CHARGE WAVE CANNON, RELEASE TO FIRE!"
        b3 = "> PRESS [X] TO LAUNCH OR RECALL GOLDEN FORCE POD!"

    unroll8 = """    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC HL
    INC DE
""" * 8

    return f"""; ============================================================================
; PJ06 HORIZONTAL SHMUP: {area} ({ed_tag})
; MSX1 32KB Flat ROM ($4000-$BFFF), C-BIOS & Real MSX1 Compatible
; 32x16 (256x128px, 18:9 Widescreen) + 1px 60fps + 16B Zero-Drop Typewriter!
; ============================================================================

IS_RTYPE    EQU {is_rtype}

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
RAM_MAP      EQU $C800      ; 2048B mutable 128x16 looping stage
RAM_PNT_BUF  EQU $D000      ; 512B 32x16 PNT buffer
RAM_PAIR_MAP EQU $D400      ; 2048B pre-packed (tile_L<<4)|tile_R (wraps col 127->0!)

; --- Variables ($D200-$D3FF) ---
VAR_BASE    EQU $D200
V_FRAME     EQU $D200
V_KEY_DIR   EQU $D201       ; bit0=R, 1=L, 2=D, 3=U
V_KEY_FIRE  EQU $D202
V_KEY_FIR_O EQU $D203
V_KEY_ACT   EQU $D204       ; [X]: PowerUp (Gradius) / Force Pod (R-TYPE)
V_KEY_ACT_O EQU $D205

; Player (screen X in 8..224, Y in 12..108)
PL_X        EQU $D210
PL_Y        EQU $D211
PL_SPEED    EQU $D212       ; 1..2 px/frame
PL_LIFE     EQU $D213
PL_INV      EQU $D214
PL_SCORE    EQU $D215       ; 2B (units of 10 pts)
PL_FIRE_CD  EQU $D217

; Gradius Power-Ups
GR_METER    EQU $D218       ; 0=none, 1=SPD, 2=MSL, 3=DBL, 4=LSR, 5=OPT, 6=SHD
GR_HAS_MSL  EQU $D219
GR_HAS_DBL  EQU $D21A
GR_HAS_LSR  EQU $D21B
GR_HAS_OPT  EQU $D21C
GR_SHIELD   EQU $D21D       ; shield hits left (0..2)

; R-TYPE Wave Cannon & Force Pod
RT_CHARGE   EQU $D21E       ; 0..64 charge level
RT_FORCE_ST EQU $D21F       ; 0=docked front, 1=launched/hovering, 2=recalling
RT_FORCE_X  EQU $D220
RT_FORCE_Y  EQU $D221
RT_BEAM_ACT EQU $D222       ; Wave Cannon active frames
RT_BEAM_X   EQU $D223
RT_BEAM_Y   EQU $D224

; Camera: CAM_X in 0..1023 (128 tiles x 8px, wraps cleanly via & $3FF!)
CAM_X       EQU $D226       ; 2B
HUD_DIRTY   EQU $D228

; 3 Player Shots (3 x 4B = 12B: active/type, x, y, vy)
SHOT_TAB    EQU $D22A       ; $D22A..$D235

; Gradius Power Capsule (active, x, y)
CAP_ACT     EQU $D236
CAP_X       EQU $D237
CAP_Y       EQU $D238

; Spark
SPARK_TMR   EQU $D23A
SPARK_X     EQU $D23B
SPARK_Y     EQU $D23C

; PSG
SFX_TMR     EQU $D23E
SFX_TYPE    EQU $D23F
BGM_TMR     EQU $D240
BGM_IDX     EQU $D241

; Typewriter Log (with 16-byte incremental upload -> ZERO FPS DROP!)
TW_ACTIVE   EQU $D244
TW_IDX      EQU $D245
TW_X        EQU $D246
TW_TMR      EQU $D247
LOG_BUF_0   EQU $D248       ; 52B
LOG_BUF_1   EQU $D27C       ; 52B
LOG_BUF_2   EQU $D2B0       ; 52B

; 5 Enemies x 6B = 30B ($D2F0..$D30D): active, type(0..2), x, y, vy, timer
ENEMY_TAB   EQU $D2F0
NUM_ENEMIES EQU 5
SPAWN_TMR   EQU $D310
BOSS_HP     EQU $D311
BOSS_TY     EQU $D312
BOSS_DIR    EQU $D313
BOSS_RESPAWN EQU $D314

; Gradius Option Trail Ring Buffer: 16 entries x 2B (X, Y) = 32B ($D320..$D33F)
TRAIL_BUF   EQU $D320
TRAIL_HEAD  EQU $D340       ; 0..15

TMP_0       EQU $D344
TMP_1       EQU $D345
TMP_2       EQU $D346
TMP_3       EQU $D347
NUM_STR     EQU $D350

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

    ; Load Sprites ($3800)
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

    ; Map Bank 2 PNT 1:1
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
; MAIN 60FPS LOOP (SAT FIRST -> OTIR PNT -> 1PX H-SCROLL -> 16B TYPEWRITER!)
; ============================================================================
MAIN_LOOP:
    HALT

    LD HL, V_FRAME
    INC (HL)

    ; 1. VBlank Priority: SAT FIRST, then 512B OTIR PNT burst!
    DI
    CALL UPDATE_SAT
    CALL BLIT_PNT_PLAYFIELD
    EI

    ; 2. Continuous 1px/frame Horizontal Scroll (60px/s, loops 0..1023!)
    LD HL, (CAM_X)
    INC HL
    LD A, H
    AND 3                   ; Wrap 0..1023 (128 tiles x 8px)
    LD H, A
    LD (CAM_X), HL
    CALL BUILD_PNT_BUFFER   ; 8x-unrolled RAM_PAIR_MAP (~17.7k T-states!)
    CALL STAMP_BG_OBJECTS   ; Stamp 3x2 BG Big Core + 48px BG Beam (ZERO SPRITES!)

    ; 3. Zero-Drop 16-Byte Incremental Typewriter Tick!
    CALL LOG_TICK

    ; 4. Refresh Status HUD only when dirty (via fast OTIR!)
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_STATUS
.no_hud:

    ; 5. Inputs & Game Logic
    CALL READ_INPUT
    CALL UPDATE_PLAYER
    CALL UPDATE_SHOTS
    LD A, IS_RTYPE
    OR A
    JR NZ, .rt_upd
    CALL UPDATE_CAPSULE
    JR .en_upd
.rt_upd:
    CALL UPDATE_FORCE_AND_BEAM
.en_upd:
    CALL UPDATE_ENEMIES
    CALL UPDATE_TIMERS
    CALL PSG_UPDATE

    JP MAIN_LOOP

; ============================================================================
; MAP_ROM_PAGE2 & FAST VDP HELPERS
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
; INIT GAME & PRE-PACKED LOOPING PAIR MAP
; ============================================================================
INIT_GAME:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0150
    LD (HL), 0
    LDIR

    LD HL, DATA_MAP
    LD DE, RAM_MAP
    LD BC, 2048
    LDIR
    CALL BUILD_PAIR_MAP

    ; Initial ship position (left-center)
    LD A, 36
    LD (PL_X), A
    LD A, 60
    LD (PL_Y), A
    LD A, 2
    LD (PL_SPEED), A
    LD A, 3
    LD (PL_LIFE), A

    ; Init Gradius Option trail buffer to ship pos
    LD HL, TRAIL_BUF
    LD B, 16
.tr_i:
    LD (HL), 24
    INC HL
    LD (HL), 60
    INC HL
    DJNZ .tr_i

    LD A, 12
    LD (BOSS_HP), A
    LD A, 6
    LD (BOSS_TY), A
    ; Init R-TYPE Force Pod docked in front of ship
    LD A, 45
    LD (RT_FORCE_X), A
    LD A, 60
    LD (RT_FORCE_Y), A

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

; Pre-pack 128x16 RAM_PAIR_MAP with clean wrap at col 127 -> col 0!
BUILD_PAIR_MAP:
    PUSH HL
    PUSH DE
    PUSH BC
    LD HL, RAM_MAP
    LD DE, RAM_PAIR_MAP
    LD B, 16
.bp_r:
    PUSH BC
    PUSH HL                 ; save row start for col 127 wrap
    LD B, 127
.bp_c:
    LD A, (HL)
    RLCA
    RLCA
    RLCA
    RLCA
    INC HL
    OR (HL)
    LD (DE), A
    INC DE
    DJNZ .bp_c
    ; Col 127 wraps to Col 0!
    LD A, (HL)
    RLCA
    RLCA
    RLCA
    RLCA
    POP IX                  ; IX = row start (col 0)
    OR (IX+0)
    LD (DE), A
    INC HL
    INC DE
    POP BC
    DJNZ .bp_r
    POP BC
    POP DE
    POP HL
    RET

; ============================================================================
; 8x-UNROLLED 32x16 1PX (8-PHASE) LOOPING H-SCROLL BUILDER (~17.7k T-states!)
; ============================================================================
BUILD_PNT_BUFFER:
    ; tx0 = (CAM_X >> 3) & 127
    LD HL, (CAM_X)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    AND 127
    LD (TMP_2), A           ; tx0 (0..127)

    ; Handle wrap cleanly when tx0 > 96 (right edge wraps to col 0)
    CP 97
    JP NC, .build_wrap

    ; Fast non-wrapping path (tx0 <= 96)!
    LD E, A
    LD D, 0
    LD A, (CAM_X)
    AND 7
    JR NZ, .hs_fast

    ; Phase 0 fast copy
    LD HL, RAM_MAP
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    LD B, 16
.p0_r:
    PUSH BC
    LD BC, 32
    LDIR
    LD BC, 96
    ADD HL, BC
    POP BC
    DJNZ .p0_r
    RET

.hs_fast:
    DEC A
    ADD A, DATA_HLUT / 256
    LD B, A                 ; B = LUT page!
    LD HL, RAM_PAIR_MAP
    ADD HL, DE
    LD DE, RAM_PNT_BUF

    LD A, 16
.hs_r:
    LD (TMP_0), A
    LD A, 4
.hs_c:
    LD (TMP_1), A
{unroll8}    LD A, (TMP_1)
    DEC A
    JR NZ, .hs_c
    PUSH BC
    LD BC, 96
    ADD HL, BC
    POP BC
    LD A, (TMP_0)
    DEC A
    JR NZ, .hs_r
    RET

.build_wrap:
    ; Wrapping seam path (tx0 in 97..127): wrap col index with AND 127
    LD A, (CAM_X)
    AND 7
    JR Z, .wrap_p0
    DEC A
    ADD A, DATA_HLUT / 256
    LD (TMP_3), A
    LD HL, RAM_PAIR_MAP
    LD DE, RAM_PNT_BUF
    LD A, 16
.wr_r:
    LD (TMP_0), A
    LD A, (TMP_2)
    LD (TMP_1), A           ; cur col
    LD A, (TMP_3)
    LD B, A
    LD A, 32
.wr_c:
    PUSH AF
    PUSH HL
    LD A, (TMP_1)
    LD C, A
    ADD A, L
    LD L, A
    JR NC, .wnc
    INC H
.wnc:
    LD C, (HL)
    LD A, (BC)
    LD (DE), A
    INC DE
    POP HL
    LD A, (TMP_1)
    INC A
    AND 127
    LD (TMP_1), A
    POP AF
    DEC A
    JR NZ, .wr_c
    PUSH BC
    LD BC, 128
    ADD HL, BC
    POP BC
    LD A, (TMP_0)
    DEC A
    JR NZ, .wr_r
    RET

.wrap_p0:
    LD HL, RAM_MAP
    LD DE, RAM_PNT_BUF
    LD B, 16
.wp0_r:
    PUSH BC
    LD A, (TMP_2)
    LD C, A
    LD B, 32
.wp0_c:
    PUSH HL
    LD A, C
    ADD A, L
    LD L, A
    JR NC, .wpnc
    INC H
.wpnc:
    LD A, (HL)
    LD (DE), A
    INC DE
    POP HL
    INC C
    RES 7, C
    DJNZ .wp0_c
    LD BC, 128
    ADD HL, BC
    POP BC
    DJNZ .wp0_r
    RET

; ============================================================================
; INPUTS & PLAYER UPDATE
; ============================================================================
READ_INPUT:
    XOR A
    LD (V_KEY_DIR), A
    LD (V_KEY_FIRE), A
    LD (V_KEY_ACT), A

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
    LD (V_KEY_FIRE), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_FIRE), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_ACT), A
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
    LD (V_KEY_FIRE), A
    RET

UPDATE_PLAYER:
    LD A, (PL_SPEED)
    LD C, A
    LD A, (V_KEY_DIR)
    LD B, A
    OR A
    JR Z, .skip_trail
    ; Record Option trail whenever moving!
    LD A, (TRAIL_HEAD)
    INC A
    AND 15
    LD (TRAIL_HEAD), A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, TRAIL_BUF
    ADD HL, DE
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_Y)
    LD (HL), A

.skip_trail:
    BIT 0, B
    JR Z, .ml
    LD A, (PL_X)
    ADD A, C
    CP 225
    JR C, .mxr
    LD A, 224
.mxr: LD (PL_X), A
.ml:
    BIT 1, B
    JR Z, .md
    LD A, (PL_X)
    SUB C
    CP 8
    JR NC, .mxl
    LD A, 8
.mxl: LD (PL_X), A
.md:
    BIT 2, B
    JR Z, .mu
    LD A, (PL_Y)
    ADD A, C
    CP 109
    JR C, .myd
    LD A, 108
.myd: LD (PL_Y), A
.mu:
    BIT 3, B
    JR Z, .act_chk
    LD A, (PL_Y)
    SUB C
    CP 12
    JR NC, .myu
    LD A, 12
.myu: LD (PL_Y), A

.act_chk:
    ; [X] edge trigger
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_KEY_ACT_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_ACT_O), A
    LD A, C
    OR A
    JR Z, .fire_chk
    LD A, IS_RTYPE
    OR A
    JR NZ, .rt_toggle_force
    CALL GRADIUS_POWER_UP
    JR .fire_chk
.rt_toggle_force:
    LD A, (RT_FORCE_ST)
    OR A
    JR NZ, .rt_rec
    LD A, 1                 ; Launch Force Pod forward!
    LD (RT_FORCE_ST), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_RT_LAUNCH
    CALL LOG_PUSH
    JR .fire_chk
.rt_rec:
    LD A, 2                 ; Recall Force Pod!
    LD (RT_FORCE_ST), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_RT_RECALL
    CALL LOG_PUSH

.fire_chk:
    ; Fire handling: Gradius rapid shot vs R-TYPE tap-shot + hold-charge Wave Cannon!
    LD A, (PL_FIRE_CD)
    OR A
    JR Z, .fc_0
    DEC A
    LD (PL_FIRE_CD), A
.fc_0:
    LD A, IS_RTYPE
    OR A
    JR NZ, .rt_fire

    ; --- GRADIUS FIRE ---
    LD A, (V_KEY_FIRE)
    OR A
    RET Z
    LD A, (PL_FIRE_CD)
    OR A
    RET NZ
    LD A, (PL_X)
    ADD A, 8
    LD B, A
    LD A, (PL_Y)
    LD C, A
    LD A, (GR_HAS_LSR)
    INC A                   ; 1=normal, 2=laser
    CALL SPAWN_SHOT
    ; If Option active, also fire from Option!
    LD A, (GR_HAS_OPT)
    OR A
    JR Z, .gf_cd
    CALL GET_OPTION_POS     ; B=opt_x, C=opt_y
    LD A, B
    ADD A, 6
    LD B, A
    LD A, (GR_HAS_LSR)
    INC A
    CALL SPAWN_SHOT
.gf_cd:
    LD A, 7
    LD (PL_FIRE_CD), A
    LD A, 1
    CALL PLAY_SFX
    RET

.rt_fire:
    ; --- R-TYPE FIRE + HOLD CHARGE WAVE CANNON! ---
    LD A, (V_KEY_FIRE)
    LD B, A
    LD A, (V_KEY_FIR_O)
    LD C, A
    LD A, B
    LD (V_KEY_FIR_O), A

    LD A, B
    OR A
    JR Z, .rt_released
    ; Button held: on rising edge fire normal shot, while held charge RT_CHARGE!
    LD A, C
    OR A
    JR NZ, .rt_charging
    LD A, (PL_X)
    ADD A, 8
    LD B, A
    LD A, (PL_Y)
    LD C, A
    LD A, 1
    CALL SPAWN_SHOT
    LD A, 1
    CALL PLAY_SFX
.rt_charging:
    LD A, (RT_CHARGE)
    CP 62
    RET NC
    INC A
    LD (RT_CHARGE), A
    AND 3
    RET NZ
    LD A, 1
    LD (HUD_DIRTY), A       ; Smoothly update BEAM charge bar!
    RET

.rt_released:
    ; If released with charge >= 18 -> UNLEASH WAVE CANNON!
    LD A, (RT_CHARGE)
    CP 18
    JR C, .rt_clr_ch
    LD A, 1
    LD (RT_BEAM_ACT), A
    LD A, (PL_X)
    ADD A, 8
    LD (RT_BEAM_X), A
    LD A, (PL_Y)
    LD (RT_BEAM_Y), A
    LD A, 5
    CALL PLAY_SFX
    LD HL, MSG_RT_BEAM
    CALL LOG_PUSH
.rt_clr_ch:
    LD A, (RT_CHARGE)
    OR A
    RET Z
    XOR A
    LD (RT_CHARGE), A
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Spawn shot: A=type(1=shot, 2=laser), B=x, C=y
SPAWN_SHOT:
    LD E, A
    LD HL, SHOT_TAB
    LD D, 3
.ss_f:
    LD A, (HL)
    OR A
    JR Z, .ss_put
    INC HL
    INC HL
    INC HL
    INC HL
    DEC D
    JR NZ, .ss_f
    RET
.ss_put:
    LD (HL), E
    INC HL
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), 0
    RET

; Returns B=opt_x, C=opt_y (8 frames behind ship in TRAIL_BUF)
GET_OPTION_POS:
    LD A, (TRAIL_HEAD)
    SUB 8
    AND 15
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, TRAIL_BUF
    ADD HL, DE
    LD B, (HL)
    INC HL
    LD C, (HL)
    RET

; Gradius [X] Power-Up Activation!
GRADIUS_POWER_UP:
    LD A, (GR_METER)
    OR A
    RET Z
    CP 1
    JR Z, .gp_1
    CP 2
    JR Z, .gp_2
    CP 3
    JR Z, .gp_3
    CP 4
    JR Z, .gp_4
    CP 5
    JR Z, .gp_5
    ; 6 = SHIELD
    LD A, 2
    LD (GR_SHIELD), A
    LD HL, MSG_GR_SHD
    JR .gp_done
.gp_1:
    LD A, 3
    LD (PL_SPEED), A
    LD HL, MSG_GR_SPD
    JR .gp_done
.gp_2:
    LD A, 1
    LD (GR_HAS_MSL), A
    LD HL, MSG_GR_MSL
    JR .gp_done
.gp_3:
    LD A, 1
    LD (GR_HAS_DBL), A
    LD HL, MSG_GR_DBL
    JR .gp_done
.gp_4:
    LD A, 1
    LD (GR_HAS_LSR), A
    LD HL, MSG_GR_LSR
    JR .gp_done
.gp_5:
    LD A, 1
    LD (GR_HAS_OPT), A
    LD HL, MSG_GR_OPT
.gp_done:
    XOR A
    LD (GR_METER), A
    CALL LOG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; SHOTS, CAPSULES, FORCE POD, WAVE CANNON & ENEMIES
; ============================================================================
UPDATE_SHOTS:
    LD IX, SHOT_TAB
    LD B, 3
.us_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .us_n
    LD A, (IX+1)
    ADD A, 5                ; Fast 5px/frame rightward shot!
    CP 248
    JP NC, .us_k
    LD (IX+1), A

    ; Check enemies
    PUSH IX
    LD IY, ENEMY_TAB
    LD C, NUM_ENEMIES
.us_en:
    LD A, (IY+0)
    OR A
    JR Z, .ue_n
    LD A, (IX+1)
    SUB (IY+2)
    JR NC, .udx
    NEG
.udx:
    CP 9
    JR NC, .ue_n
    LD A, (IX+2)
    SUB (IY+3)
    JR NC, .udy
    NEG
.udy:
    CP 9
    JR NC, .ue_n
    ; HIT ENEMY!
    LD (IY+0), 0
    ; Laser (type 2) pierces! Normal shot (1) disappears.
    LD A, (IX+0)
    CP 2
    JR Z, .u_prc
    LD (IX+0), 0
.u_prc:
    LD A, (IY+2)
    LD (SPARK_X), A
    LD A, (IY+3)
    LD (SPARK_Y), A
    LD A, 8
    LD (SPARK_TMR), A
    LD HL, (PL_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    ; In Gradius, drop Red Power Capsule if none active!
    LD A, IS_RTYPE
    OR A
    JR NZ, .ue_done
    LD A, (CAP_ACT)
    OR A
    JR NZ, .ue_done
    LD A, 1
    LD (CAP_ACT), A
    LD A, (IY+2)
    LD (CAP_X), A
    LD A, (IY+3)
    LD (CAP_Y), A
.ue_done:
    POP IX
    JP .us_n
.ue_n:
    LD DE, 6
    ADD IY, DE
    DEC C
    JR NZ, .us_en
    POP IX
    JP .us_n

.us_k:
    LD (IX+0), 0
.us_n:
    LD DE, 4
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .us_lp
    RET

UPDATE_CAPSULE:
    LD A, (CAP_ACT)
    OR A
    RET Z
    LD A, (CAP_X)
    DEC A
    CP 4
    JR NC, .cp_m
    XOR A
    LD (CAP_ACT), A
    RET
.cp_m:
    LD (CAP_X), A
    ; Check pickup
    LD A, (PL_X)
    LD B, A
    LD A, (CAP_X)
    SUB B
    JR NC, .cdx
    NEG
.cdx:
    CP 9
    RET NC
    LD A, (PL_Y)
    LD B, A
    LD A, (CAP_Y)
    SUB B
    JR NC, .cdy
    NEG
.cdy:
    CP 9
    RET NC
    XOR A
    LD (CAP_ACT), A
    LD A, (GR_METER)
    INC A
    CP 7
    JR C, .cm_o
    LD A, 1
.cm_o:
    LD (GR_METER), A
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_GR_CAP
    CALL LOG_PUSH
    RET

UPDATE_FORCE_AND_BEAM:
    ; 1. Force Pod movement
    LD A, (RT_FORCE_ST)
    OR A
    JR NZ, .uf_flt
    ; Docked right in front of R-9!
    LD A, (PL_X)
    ADD A, 9
    LD (RT_FORCE_X), A
    LD A, (PL_Y)
    LD (RT_FORCE_Y), A
    JR .uf_hit
.uf_flt:
    CP 1
    JR NZ, .uf_rec
    ; Launched: fly forward to X=180 and hover
    LD A, (RT_FORCE_X)
    CP 180
    JR NC, .uf_hit
    ADD A, 3
    LD (RT_FORCE_X), A
    JR .uf_hit
.uf_rec:
    ; Recalling toward PL_X+9, PL_Y
    LD A, (PL_X)
    ADD A, 9
    LD B, A
    LD A, (RT_FORCE_X)
    SUB B
    JR C, .ur_r
    CP 4
    JR C, .ur_dock
    LD A, (RT_FORCE_X)
    SUB 3
    LD (RT_FORCE_X), A
    JR .ur_y
.ur_r:
    LD A, (RT_FORCE_X)
    ADD A, 3
    LD (RT_FORCE_X), A
.ur_y:
    LD A, (PL_Y)
    LD B, A
    LD A, (RT_FORCE_Y)
    CP B
    JR Z, .uf_hit
    JR C, .ury_d
    DEC A
    DEC A
    LD (RT_FORCE_Y), A
    JR .uf_hit
.ury_d:
    INC A
    INC A
    LD (RT_FORCE_Y), A
    JR .uf_hit
.ur_dock:
    XOR A
    LD (RT_FORCE_ST), A

.uf_hit:
    ; Indestructible Force Pod destroys any enemy on contact!
    LD IY, ENEMY_TAB
    LD C, NUM_ENEMIES
.fh_lp:
    LD A, (IY+0)
    OR A
    JR Z, .fh_n
    LD A, (RT_FORCE_X)
    SUB (IY+2)
    JR NC, .fdx
    NEG
.fdx:
    CP 9
    JR NC, .fh_n
    LD A, (RT_FORCE_Y)
    SUB (IY+3)
    JR NC, .fdy
    NEG
.fdy:
    CP 9
    JR NC, .fh_n
    LD (IY+0), 0
    LD A, (IY+2)
    LD (SPARK_X), A
    LD A, (IY+3)
    LD (SPARK_Y), A
    LD A, 8
    LD (SPARK_TMR), A
    LD HL, (PL_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
.fh_n:
    LD DE, 6
    ADD IY, DE
    DEC C
    JR NZ, .fh_lp

    ; 2. Wave Cannon Piercing Beam
    LD A, (RT_BEAM_ACT)
    OR A
    RET Z
    LD A, (RT_BEAM_X)
    ADD A, 6
    CP 248
    JR C, .bm_m
    XOR A
    LD (RT_BEAM_ACT), A
    RET
.bm_m:
    LD (RT_BEAM_X), A
    LD IY, ENEMY_TAB
    LD C, NUM_ENEMIES
.bh_lp:
    LD A, (IY+0)
    OR A
    JR Z, .bh_n
    LD A, (RT_BEAM_X)
    SUB (IY+2)
    JR NC, .bdx
    NEG
.bdx:
    CP 11
    JR NC, .bh_n
    LD A, (RT_BEAM_Y)
    SUB (IY+3)
    JR NC, .bdy
    NEG
.bdy:
    CP 11
    JR NC, .bh_n
    LD (IY+0), 0
    LD A, (IY+2)
    LD (SPARK_X), A
    LD A, (IY+3)
    LD (SPARK_Y), A
    LD A, 8
    LD (SPARK_TMR), A
    LD HL, (PL_SCORE)
    LD DE, 20               ; +200 pts!
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
.bh_n:
    LD DE, 6
    ADD IY, DE
    DEC C
    JR NZ, .bh_lp
    RET

UPDATE_ENEMIES:
    LD HL, SPAWN_TMR
    INC (HL)
    LD A, (HL)
    CP 32
    JR C, .mv_e
    LD (HL), 0
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.sp:
    LD A, (IX+0)
    OR A
    JR Z, .dsp
    LD DE, 6
    ADD IX, DE
    DJNZ .sp
    JR .mv_e
.dsp:
    LD (IX+0), 1
    LD A, (V_FRAME)
    AND 3
    CP 3
    JR C, .st_o
    XOR A
.st_o:
    LD (IX+1), A
    LD (IX+2), 246          ; Right edge
    LD A, (V_FRAME)
    RLCA
    RLCA
    AND $3F
    ADD A, 28               ; Y in 28..91
    LD (IX+3), A
    LD (IX+4), 1
    LD (IX+5), 0

.mv_e:
    LD IX, ENEMY_TAB
    LD B, NUM_ENEMIES
.mel:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .men
    INC (IX+5)
    LD A, (IX+2)
    SUB 2                   ; 2px/frame leftward
    CP 4
    JR NC, .mx_o
    LD (IX+0), 0
    JP .men
.mx_o:
    LD (IX+2), A
    ; Sine-like vertical wave
    LD A, (IX+5)
    AND $20
    LD A, (IX+3)
    JR Z, .ew_d
    DEC A
    CP 16
    JR NC, .ew_s
    LD A, 16
    JR .ew_s
.ew_d:
    INC A
    CP 104
    JR C, .ew_s
    LD A, 104
.ew_s:
    LD (IX+3), A

    ; Player collision
    LD A, (PL_INV)
    OR A
    JP NZ, .men
    LD A, (PL_X)
    SUB (IX+2)
    JR NC, .pxp
    NEG
.pxp:
    CP 7
    JP NC, .men
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .pyp
    NEG
.pyp:
    CP 7
    JP NC, .men
    LD (IX+0), 0
    ; Gradius Shield check
    LD A, (GR_SHIELD)
    OR A
    JR Z, .pdmg
    DEC A
    LD (GR_SHIELD), A
    LD A, 35
    LD (PL_INV), A
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_SHD_HIT
    CALL LOG_PUSH
    JP .men
.pdmg:
    LD A, 2
    CALL PLAY_SFX
    LD A, (PL_LIFE)
    DEC A
    JR NZ, .plo
    LD A, 3
.plo:
    LD (PL_LIFE), A
    LD A, 45
    LD (PL_INV), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_HIT
    CALL LOG_PUSH
.men:
    LD DE, 6
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .mel
    RET

; ============================================================================
; UPDATE_SAT (VBlank FIRST!)
; ============================================================================
UPDATE_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR

    ; Sprite 0: Ship
    LD A, (PL_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (PL_X)
    OUT (VDP_DATA), A
    LD A, IS_RTYPE
    OUT (VDP_DATA), A       ; 0=VicViper, 1=R-9
    LD A, (PL_INV)
    AND 2
    LD A, 15                ; Bright White ship
    JR Z, .sc0
    LD A, 9
.sc0:
    OUT (VDP_DATA), A

    ; Sprite 1: Gradius Option OR R-TYPE Force Pod!
    LD A, IS_RTYPE
    OR A
    JR NZ, .sp_force
    LD A, (GR_HAS_OPT)
    OR A
    JR Z, .sp1_h
    CALL GET_OPTION_POS     ; B=x, C=y
    LD A, C
    DEC A
    OUT (VDP_DATA), A
    LD A, B
    OUT (VDP_DATA), A
    LD A, 4                 ; SPR_OPTION
    OUT (VDP_DATA), A
    LD A, 8                 ; Glowing Red Option!
    OUT (VDP_DATA), A
    JR .sp2
.sp_force:
    LD A, (RT_FORCE_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (RT_FORCE_X)
    OUT (VDP_DATA), A
    LD A, 5                 ; SPR_FORCE
    OUT (VDP_DATA), A
    LD A, 11                ; Golden Force Pod!
    OUT (VDP_DATA), A
    JR .sp2
.sp1_h:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A

.sp2:
    ; Sprite 2: Gradius Capsule OR R-TYPE Wave Cannon Beam!
    LD A, IS_RTYPE
    OR A
    JR NZ, .sp_beam
    LD A, (CAP_ACT)
    OR A
    JR Z, .sp2_h
    LD A, (CAP_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (CAP_X)
    OUT (VDP_DATA), A
    LD A, 6                 ; SPR_CAPSULE
    OUT (VDP_DATA), A
    LD A, 8                 ; Red Power Capsule!
    OUT (VDP_DATA), A
    JR .sp3
.sp_beam:
    ; Wave Cannon is now rendered 100% in BG PNT (48px blazing beam, 0 sprites!)
    JR .sp2_h
.sp2_h:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A

.sp3:
    ; Sprites 3..5: 3 Player Shots
    LD IX, SHOT_TAB
    LD B, 3
.ss_l:
    LD A, (IX+0)
    OR A
    JR Z, .ss_h
    LD A, (IX+2)
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OUT (VDP_DATA), A
    LD A, (IX+0)
    CP 2
    LD A, 2                 ; SPR_SHOT
    LD E, 11                ; Yellow
    JR NZ, .ss_o
    LD A, 3                 ; SPR_LASER
    LD E, 7                 ; Cyan laser!
.ss_o:
    OUT (VDP_DATA), A
    LD A, E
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
    LD DE, 4
    ADD IX, DE
    DJNZ .ss_l

    ; Sprite 6: Spark
    LD A, (SPARK_TMR)
    OR A
    JR Z, .sk_h
    LD A, (SPARK_Y)
    DEC A
    OUT (VDP_DATA), A
    LD A, (SPARK_X)
    OUT (VDP_DATA), A
    LD A, 10
    OUT (VDP_DATA), A
    LD A, 11
    OUT (VDP_DATA), A
    JR .s_ens
.sk_h:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A

.s_ens:
    ; SAT Priority Rotation: rotate starting enemy index (0..4) every frame to prevent permanent dropout!
    LD A, (V_FRAME)
    AND 3                   ; start_idx = 0..3
    LD C, A
    LD B, NUM_ENEMIES
.sel:
    PUSH BC
    ; Compute IX = ENEMY_TAB + C*6
    LD A, C
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, E                ; C*6
    LD E, A
    LD D, 0
    LD IX, ENEMY_TAB
    ADD IX, DE
    LD A, (IX+0)
    OR A
    JR Z, .seh
    LD A, (IX+3)
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+2)
    OUT (VDP_DATA), A
    LD A, (IX+1)
    ADD A, 7                ; 7, 8, 9
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OR A
    LD A, 9
    JR Z, .sec
    CP 1
    LD A, 13
    JR Z, .sec
    LD A, 3
.sec:
    OUT (VDP_DATA), A
    JR .sen
.seh:
    LD A, 200
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
.sen:
    POP BC
    INC C
    LD A, C
    CP NUM_ENEMIES
    JR C, .sen_ok
    LD C, 0
.sen_ok:
    DJNZ .sel

    LD A, $D0
    OUT (VDP_DATA), A
    RET


; ============================================================================
; BG LARGE BATTLESHIP (3x2 = 24x16px) & BG PIERCING WAVE CANNON (48px) -> 0 SPRITES!
; ============================================================================
STAMP_BG_OBJECTS:
    ; 1. Update & Stamp 3x2 BG Big Core Battleship at col 26, row BOSS_TY!
    LD A, (BOSS_HP)
    OR A
    JR NZ, .sb_alive
    LD A, (BOSS_RESPAWN)
    OR A
    JP Z, .sb_beam
    DEC A
    LD (BOSS_RESPAWN), A
    JP NZ, .sb_beam
    LD A, 12
    LD (BOSS_HP), A
    JP .sb_beam

.sb_alive:
    ; Bob vertically every 24 frames between row 4 and row 9
    LD A, (V_FRAME)
    AND $1F
    JR NZ, .sb_draw
    LD A, (BOSS_DIR)
    OR A
    JR NZ, .sb_up
    LD A, (BOSS_TY)
    INC A
    CP 10
    JR C, .sb_sy
    LD A, 1
    LD (BOSS_DIR), A
    LD A, 9
    JR .sb_sy
.sb_up:
    LD A, (BOSS_TY)
    DEC A
    CP 4
    JR NC, .sb_sy
    XOR A
    LD (BOSS_DIR), A
    LD A, 4
.sb_sy:
    LD (BOSS_TY), A

.sb_draw:
    ; RAM_PNT_BUF + BOSS_TY*32 + 26
    LD A, (BOSS_TY)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *32
    LD DE, RAM_PNT_BUF + 26
    ADD HL, DE
    LD (HL), 240
    INC HL
    LD (HL), 241
    INC HL
    LD (HL), 242
    LD DE, 30
    ADD HL, DE
    LD (HL), 243
    INC HL
    LD (HL), 244
    INC HL
    LD (HL), 245

    ; Check if BG Beam hits Big Core (col 26..28, row BOSS_TY..BOSS_TY+1)
    LD A, (RT_BEAM_ACT)
    OR A
    JP Z, .sb_beam
    LD A, (RT_BEAM_X)
    CP 168                  ; beam reaches col 26 (26*8 - 40 = 168)
    JP C, .sb_beam
    LD A, (RT_BEAM_Y)
    RRCA
    RRCA
    RRCA
    AND $0F
    LD B, A
    LD A, (BOSS_TY)
    CP B
    JR Z, .sb_hit
    INC A
    CP B
    JP NZ, .sb_beam
.sb_hit:
    LD A, 212
    LD (SPARK_X), A
    LD A, (RT_BEAM_Y)
    LD (SPARK_Y), A
    LD A, 8
    LD (SPARK_TMR), A
    LD A, (BOSS_HP)
    SUB 4
    JR C, .sb_dead
    JR Z, .sb_dead
    LD (BOSS_HP), A
    JP .sb_beam
.sb_dead:
    XOR A
    LD (BOSS_HP), A
    LD A, 160
    LD (BOSS_RESPAWN), A
    LD HL, (PL_SCORE)
    LD DE, 100              ; +1000 PTS!
    ADD HL, DE
    LD (PL_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_BOSS_DEAD
    CALL LOG_PUSH

.sb_beam:
    ; 2. Stamp 6-tile (48px) Blazing BG Wave Cannon Beam (ZERO SPRITES!)
    LD A, (RT_BEAM_ACT)
    OR A
    RET Z
    LD A, (RT_BEAM_Y)
    RRCA
    RRCA
    RRCA
    AND $0F                 ; ty (0..15)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *32
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    LD A, (RT_BEAM_X)
    RRCA
    RRCA
    RRCA
    AND $1F                 ; tx (0..31)
    LD E, A
    LD D, 0
    ADD HL, DE              ; HL = beam start in RAM_PNT_BUF
    LD C, A                 ; C = current tx
    ; Tail (248), 4x Body (249), Head (250) clipped to tx < 32
    LD (HL), 248
    LD B, 4
.bm_lp:
    INC C
    LD A, C
    CP 32
    RET NC
    INC HL
    LD (HL), 249
    DJNZ .bm_lp
    INC C
    LD A, C
    CP 32
    RET NC
    INC HL
    LD (HL), 250
    RET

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
; BANK 2 (256x64px) HUD + ZERO-FPS-DROP 16-BYTE INCREMENTAL TYPEWRITER!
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
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 768 + 8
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

; FAST OTIR row upload (2.4x faster than VDP_LDIRVM!)
HUD_UPLOAD_ROWS:
    ; A = start tile row (0..7), B = num rows (1..3)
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
    POP AF                  ; A = num rows (was in B)
    LD C, VDP_DATA
.ur_lp:
    LD B, 0
    OTIR                    ; 256 bytes in 5,376 T-states!
    DEC A
    JR NZ, .ur_lp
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
    LD B, 120
    LD C, 1
    CALL HUD_DRAW_STR
    DI
    LD A, $71
    LD HL, VRAM_PCT2 + 24*8
    LD BC, 7*8
    CALL VDP_FILLVM
    EI
    LD HL, STR_ST_1PX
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

    ; Row 1: SHIP + SCORE
    LD HL, DATA_SPRITES + 13*8
    LD B, 1
    LD C, 9
    CALL HUD_DRAW_ICON
    LD HL, STR_SHIP
    LD B, 16
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_LIFE)
    ADD A, '0'
    LD B, 40
    LD C, 10
    CALL PLOT_SLIM_CHAR

    LD HL, STR_SCORE
    LD B, 144
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (PL_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 176
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 191
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2 & 3: Gradius Power-Up Gauge OR R-TYPE BEAM Charge Bar!
    LD A, IS_RTYPE
    OR A
    JR NZ, .hud_rt

    ; --- GRADIUS POWER-UP GAUGE ---
    LD HL, STR_GR_BAR
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    ; Draw pointer "^" under active GR_METER slot (1..6)!
    LD A, (GR_METER)
    OR A
    JR Z, .gr_up
    DEC A
    LD E, A
    LD D, 0
    LD HL, GR_PTR_X
    ADD HL, DE
    LD B, (HL)
    LD C, 25
    LD HL, STR_GR_PTR
    CALL HUD_DRAW_STR
    JR .gr_up

.hud_rt:
    ; --- R-TYPE WAVE CANNON BEAM CHARGE BAR! ---
    LD HL, STR_RT_BEAM
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (RT_CHARGE)
    LD B, A
    LD C, 62
    LD D, 6                 ; col 6..13 (64px smooth 1px bar!)
    LD E, 18
    CALL HUD_DRAW_BAR64
    LD HL, STR_RT_FORCE
    LD B, 144
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_RT_HINT
    LD B, 8
    LD C, 25
    CALL HUD_DRAW_STR

.gr_up:
    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

GR_PTR_X:
    DB 12, 52, 92, 132, 172, 212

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

HUD_DRAW_BAR64:
    LD A, C
    OR A
    RET Z
    PUSH DE
    LD L, B
    LD H, 0
    ADD HL, HL
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    OR A
    SBC HL, DE
    LD E, C
    LD D, 0
    XOR A
.dv:
    OR A
    SBC HL, DE
    JR C, .dvd
    INC A
    JR .dv
.dvd:
    CP 63
    JR C, .fo
    LD A, 62
.fo:
    LD (TMP_0), A
    POP DE
    LD B, 5
.by:
    PUSH BC
    PUSH DE
    LD A, 5
    SUB B
    LD (TMP_1), A
    LD A, E
    RRCA
    RRCA
    RRCA
    AND 7
    LD H, A
    LD A, E
    AND 7
    LD L, A
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, L
    LD L, A
    JR NC, .bn
    INC H
.bn:
    LD BC, RAM_HUD_PGT
    ADD HL, BC
    LD C, 0
.bx:
    LD A, (TMP_1)
    OR A
    JR Z, .bfe
    CP 4
    JR Z, .bfe
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (TMP_0)
    INC A
    SUB B
    JR C, .be
    JR Z, .be
    CP 8
    JR NC, .bs
    PUSH HL
    LD HL, BAR_MASK_TAB
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    POP HL
    JR .bb
.be: XOR A
    JR .bb
.bs: LD A, $FF
.bb:
    LD B, A
    LD A, C
    OR A
    JR NZ, .nbl
    SET 7, B
.nbl:
    CP 7
    JR NZ, .nbr
    SET 0, B
.nbr:
    LD A, B
    JR .bst
.bfe: LD A, $FF
.bst:
    LD (HL), A
    LD DE, 8
    ADD HL, DE
    INC C
    LD A, C
    CP 8
    JR C, .bx
    POP DE
    INC E
    POP BC
    DJNZ .by
    RET

BAR_MASK_TAB:
    DB $00, $80, $C0, $E0, $F0, $F8, $FC, $FE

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

; ============================================================================
; ZERO-FPS-DROP 16-BYTE INCREMENTAL TYPEWRITER!
; ============================================================================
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

    ; Plot 1 char at (TW_X, y=49) -> ONLY upload the 2 touched tiles (16 bytes via OTIR = ~450 T-states!)
    PUSH AF
    LD A, (TW_X)
    LD B, A
    LD (TMP_0), A           ; save old X for 16-byte upload!
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)

    ; Upload ONLY 16 bytes (2 tiles) at Row 6, col = (TMP_0 >> 3)!
    LD A, (TMP_0)
    AND $F8                 ; tile_col * 8 (0..240)
    CP 248
    JR C, .up16_ok
    LD A, 240
.up16_ok:
    LD D, A                 ; preserve tile_col*8 across VDP_SET_WR!
    LD L, A
    LD H, (VRAM_PGT2 / 256) + 6
    DI
    CALL VDP_SET_WR
    LD L, D
    LD H, (RAM_HUD_PGT / 256) + 6
    LD C, VDP_DATA
    LD B, 16
    OTIR                    ; ONLY 16 BYTES! ZERO FPS DROP!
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
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 2
    JR Z, .s2
    CP 4
    JR Z, .s4
    CP 5
    JR Z, .s5
    ; 3 = Explosion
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
.s1: ; Laser shot
    LD A, 4
    LD E, $34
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
.s4: ; PowerUp / Force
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
.s5: ; Wave Cannon Roar!
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 13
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
    DB $97, $7E, $71, $7E, $97, $65, $71, $7E

; ============================================================================
; STRINGS
; ============================================================================
STR_AREA:      DB "{area}", 0
STR_ED_TAG:    DB "{ed_tag}", 0
STR_ST_1PX:    DB "[1PX 60F]", 0
STR_SHIP:      DB "SHIP", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_GR_BAR:    DB "[SPD]  [MSL]  [DBL]  [LSR]  [OPT]  [SHD]", 0
STR_GR_PTR:    DB "^SEL", 0
STR_RT_BEAM:   DB "BEAM", 0
STR_RT_FORCE:  DB "FORCE POD: [X]", 0
STR_RT_HINT:   DB "HOLD [Z] TO CHARGE WAVE CANNON!", 0
STR_KEY_GUIDE: DB "{key_guide}", 0

MSG_B1:        DB "{b1}", 0
MSG_B2:        DB "{b2}", 0
MSG_B3:        DB "{b3}", 0
MSG_GR_CAP:    DB "> POWER CAPSULE! PRESS [X] TO ACTIVATE.", 0
MSG_GR_SPD:    DB "> SPEED UP ACTIVATED!", 0
MSG_GR_MSL:    DB "> MISSILE LAUNCHER EQUIPPED!", 0
MSG_GR_DBL:    DB "> DOUBLE SHOT ACTIVATED!", 0
MSG_GR_LSR:    DB "> PIERCING CYAN LASER EQUIPPED!", 0
MSG_GR_OPT:    DB "> TRAILING OPTION ORB DEPLOYED!", 0
MSG_GR_SHD:    DB "> FRONT SHIELD ACTIVATED (2 HITS)!", 0
MSG_RT_BEAM:   DB "> MAX WAVE CANNON FIRED! PIERCED FOES!", 0
MSG_RT_LAUNCH: DB "> FORCE POD LAUNCHED FORWARD!", 0
MSG_RT_RECALL: DB "> FORCE POD RECALLING TO R-9!", 0
MSG_SHD_HIT:   DB "> SHIELD ABSORBED IMPACT!", 0
MSG_HIT:       DB "> SHIP DAMAGED! WATCH ENEMY WAVES!", 0
MSG_BOSS_DEAD: DB "> BG BIG CORE DESTROYED! +1000 BONUS!", 0

; ============================================================================
; BINARY ASSETS (256B-Aligned H-LUTs!)
; ============================================================================
    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"             ; 512B
DATA_SPRITES:
    INCBIN "build/hshmup_assets/hshmup_sprites.bin" ; 128B

    ORG $6400
DATA_HLUT:
    INCBIN "{lut_file}"                             ; 1792B (7 x 256B)

    ORG $7000
DATA_MAP:
    INCBIN "{map_file}"                             ; 2048B (128 x 16)

    ORG $8000
DATA_PGT:
    INCBIN "{pgt_file}"                             ; 2048B
DATA_PCT:
    INCBIN "{pct_file}"                             ; 2048B
"""

def build_hshmup_all():
    for is_rt, fname in [(0, "pj06_gradius_1px.rom"), (1, "pj06_rtype_1px.rom")]:
        src = make_hshmup_z80(is_rt)
        asm_path = os.path.join(BASE_DIR, "build", fname.replace(".rom", ".asm"))
        with open(asm_path, "w") as f: f.write(src)
        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        rom_path = os.path.join(BASE_DIR, "build", fname)
        with open(rom_path, "wb") as f: f.write(rom)
        print(f"Built {fname}: {len(rom)}B (used {used}B / 32768B, code $4000..${syms['BGM_NOTES']+8:04X})")

if __name__ == "__main__":
    build_hshmup_all()
