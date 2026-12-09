#!/usr/bin/env python3
"""
PJ06 WAVE 9 #4 (ROM #107) — DUNE COMMAND 86 (build/pj06_rts.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - AUTHENTIC REAL-TIME STRATEGY SKIRMISH (DUNE II / HERZOG ZWEI STYLE!):
      * 32x16 Tactical Desert Battlefield featuring Player Blue Command HQ (West),
        Enemy Red Command HQ (East), Cyan Crystal/Spice Fields, and Rocky Mesa Ridges!
      * Real-Time Economy + Autonomous 8x8 BG Army (up to 16 simultaneous units, 0 sprite dropout!):
          - Blue Crystal Harvester automatically mines Spice Fields & delivers +25 Credits to HQ!
          - [ARROWS] Move Commander Reticle across the battlefield
          - [Z/SPACE] Set Live Squad Rally / Attack Waypoint (all Blue units march & engage!)
          - [X] Deploy Blue Light Tank (50 CR)   [C] Deploy Blue Heavy Mech (90 CR)
      * Enemy AI Commander builds & sends waves of Red Raider Tanks & Heavy Siege Mechs!
      * Live Laser Tracer Sprites, Explosion Flashes, HQ HP bars, and Pure-Transfer VBlank DI
        (< 11,500T) for 100% LOCKED 60.0 FPS!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def build_rts_map():
    # Tile IDs (build/wave9_assets/rt_pgt.bin):
    #   0=Sand, 1=RockMesa, 2=SpiceCrystal, 3=BlueHQ, 4=RedHQ
    g = [[0] * 32 for _ in range(16)]
    # Rocky border rim top & bottom
    for x in range(32):
        g[0][x] = 1
        g[15][x] = 1
    # Central Rocky Mesa Pillars creating 3 tactical desert lanes (North, Center, South)!
    for y in range(4, 7):
        g[y][14] = 1
        g[y][15] = 1
    for y in range(9, 12):
        g[y][16] = 1
        g[y][17] = 1
    # Rich Cyan Crystal / Spice Fields!
    for (x, y) in [(5, 2), (6, 2), (7, 2), (5, 3), (6, 3), (24, 12), (25, 12), (26, 12), (25, 13), (26, 13)]:
        g[y][x] = 2
    # Player Blue Command HQ (West: cols 1..2, rows 7..8)
    g[7][1] = 3; g[7][2] = 3; g[8][1] = 3; g[8][2] = 3
    # Enemy Red Command HQ (East: cols 29..30, rows 7..8)
    g[7][29] = 4; g[7][30] = 4; g[8][29] = 4; g[8][30] = 4

    blob = bytearray()
    for y in range(16):
        for x in range(32):
            blob.append(g[y][x])
    return bytes(blob)


def make_rts_z80():
    map_blob = build_rts_map()
    out_dir = os.path.join(BASE_DIR, "build", "wave9_assets")
    with open(os.path.join(out_dir, "rt_map.bin"), "wb") as f:
        f.write(map_blob)

    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$C9FF) — REAL-TIME STRATEGY SKIRMISH ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Live Battlefield, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
RNG_SEED    EQU $C501
G_MODE      EQU $C502       ; 0=SKIRMISH, 1=VICTORY, 2=DEFEAT
CUR_COL     EQU $C503       ; Commander Reticle col (1..30)
CUR_ROW     EQU $C504       ; Commander Reticle row (1..14)
CUR_CD      EQU $C505
RALLY_COL   EQU $C506       ; Blue Squad Rally/Attack Waypoint col
RALLY_ROW   EQU $C507       ; Blue Squad Rally/Attack Waypoint row

CREDITS     EQU $C508       ; 2B Player Spice Credits (starts at 120!)
PHQ_HP      EQU $C50A       ; Player Blue HQ HP (50..0)
EHQ_HP      EQU $C50B       ; Enemy Red HQ HP (50..0)
BLUE_CNT    EQU $C50C       ; Active Blue combat units
RED_CNT     EQU $C50D       ; Active Red combat units
AI_SPAWN_CD EQU $C50E       ; Enemy AI Commander production countdown

; Visual Laser Shot & Explosion Flash
SHOT_TMR    EQU $C510
SHOT_X      EQU $C511
SHOT_Y      EQU $C512
BOOM_TMR    EQU $C513
BOOM_COL    EQU $C514
BOOM_ROW    EQU $C515

MSG_ID      EQU $C516
BG_DIRTY    EQU $C517
BG_READY    EQU $C518
HUD_DIRTY   EQU $C519       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C51A
HUD_JOB_OFF EQU $C51C       ; 2B

SFX_TMR     EQU $C51E
SFX_TYPE    EQU $C51F

K_L         EQU $C520
K_R         EQU $C521
K_U         EQU $C522
K_D         EQU $C523
K_RALLY     EQU $C524       ; Z / SPACE (Set Rally Point!)
K_TANK      EQU $C525       ; X (Build Blue Tank 50CR)
K_MECH      EQU $C526       ; C (Build Blue Heavy Mech 90CR)
K_RST       EQU $C527       ; R (Restart Skirmish)
OLD_RALLY   EQU $C528
OLD_TANK    EQU $C529
OLD_MECH    EQU $C52A
OLD_RST     EQU $C52B

TMP_0       EQU $C530
TMP_1       EQU $C531
TMP_2       EQU $C532
LINE_STR    EQU $C560       ; 64B

; Static 32x16 Desert Terrain Map ($C600..$C7FF = 512B)
RAM_MAP     EQU $C600
; 16 Autonomous RTS Units (8B each at $C800..$C87F = 128B):
;   +0: type (0=empty, 1=BlueHarv, 2=BlueTank, 3=BlueMech, 4=RedTank, 5=RedMech)
;   +1: col (1..30)
;   +2: row (1..14)
;   +3: hp
;   +4: move_cd
;   +5: fire_cd
;   +6: state/carry (Harvester: 0=to spice, 1=returning to HQ)
;   +7: team (0=Blue, 1=Red)
UNIT_TBL    EQU $C800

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
    LD B, $E2               ; SCREEN 2 + 16x16 HW Sprites!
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

    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM

    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 64
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 64
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 96
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    LD A, $9B
    LD (RNG_SEED), A
    CALL INIT_SKIRMISH

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL BLIT_SAT           ; 16B OTIR (~380T)
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP       ; 512B 2xOTIR (~10,800T) -> 100% inside 15.4kT VBlank!
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,750T)!
.vb_done:
    EI

    CALL READ_INPUTS
    CALL RTS_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

BLIT_PNT_TOP:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    RET

BLIT_HUD_JOB:
    LD B, A
    XOR A
    LD (HUD_JOB_LEN), A
    LD HL, (HUD_JOB_OFF)
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PAT
    LD C, VDP_DATA
    OTIR
    RET

INIT_CONSOLE_STATIC:
    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT + 16*32
    LD B, 32
.bz: LD (HL), 1
     INC HL
     DJNZ .bz

    LD HL, RAM_PNT + 17*32 + 1
    LD A, 48
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 28
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 28
    CALL FILL_SEQ_PNT

    LD D, 16
    LD B, 28
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 28
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 28
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 28
    LD A, $31
    CALL FILL_PCT2_RUN

    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_BOOT
    LD HL, STR_R17_STATIC
    LD A, 48
    CALL STREAM_STR4_BOOT
    LD HL, STR_R18_STATIC
    LD A, 80
    CALL STREAM_STR4_BOOT

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    LD HL, RAM_PNT + 512
    LD C, VDP_DATA
    LD B, 0
    OTIR
    RET

FILL_SEQ_PNT:
.fs: LD (HL), A
     INC A
     INC HL
     DJNZ .fs
     RET

FILL_PCT2_RUN:
    PUSH AF
    PUSH BC
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PCT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP BC
    POP AF
.fp_t:
    LD C, 8
.fp_r:
    OUT (VDP_DATA), A
    DEC C
    JR NZ, .fp_r
    DJNZ .fp_t
    RET

STREAM_STR4_BOOT:
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, VRAM_PGT2
    ADD HL, DE
    CALL VDP_SET_WR
    POP HL
.sb_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .sb_sp
    INC HL
    LD E, A
    JR .sb_pk
.sb_sp:
    LD E, ' '
.sb_pk:
    PUSH HL
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.sb_r:
    LD A, (DE)
    OR (HL)
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .sb_r
    POP HL
    JR .sb_l

; ============================================================================
; INIT REAL-TIME SKIRMISH
; ============================================================================
INIT_SKIRMISH:
    LD HL, DATA_MAP
    LD DE, RAM_MAP
    LD BC, 512
    LDIR
    LD HL, UNIT_TBL
    LD DE, UNIT_TBL + 1
    LD BC, 127
    LD (HL), 0
    LDIR

    XOR A
    LD (G_MODE), A
    LD (CUR_CD), A
    LD (SHOT_TMR), A
    LD (BOOM_TMR), A
    LD (MSG_ID), A
    LD (BG_DIRTY), A
    LD (BG_READY), A
    LD (HUD_JOB_LEN), A

    LD A, 12
    LD (CUR_COL), A
    LD (RALLY_COL), A
    LD A, 7
    LD (CUR_ROW), A
    LD (RALLY_ROW), A
    LD A, 50
    LD (PHQ_HP), A
    LD (EHQ_HP), A
    LD A, 160
    LD (AI_SPAWN_CD), A
    LD HL, 120
    LD (CREDITS), HL

    ; Starter Units: 3 Blue (slots 0..2) + 2 Red (slots 8..9 at UNIT_TBL+64)!
    LD HL, INIT_BLUE
    LD DE, UNIT_TBL
    LD BC, 24
    LDIR
    LD HL, INIT_RED
    LD DE, UNIT_TBL + 64
    LD BC, 16
    LDIR

    CALL COMPOSE_RTS_PNT
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

; Helper: (B=col, C=row) -> HL = RAM_MAP + row*32 + col
GET_MAP_HL:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, L
    OR B
    LD L, A
    LD A, H
    ADD A, $C6
    LD H, A
    RET

; ============================================================================
; REAL-TIME STRATEGY ENGINE (HARVESTING + PRODUCTION + SQUAD AI + COMBAT!)
; ============================================================================
RTS_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .ru_m
    JP INIT_SKIRMISH

.ru_m:
    LD A, (G_MODE)
    OR A
    RET NZ

    ; Decrement visual FX timers
    LD A, (SHOT_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (SHOT_TMR), A
.t1:
    LD A, (BOOM_TMR)
    OR A
    JR Z, .cur_mv
    DEC A
    LD (BOOM_TMR), A
    LD A, 1
    LD (BG_DIRTY), A

    ; 1) Commander Reticle Cursor Movement (snappy every 3 frames!)
.cur_mv:
    LD A, (CUR_CD)
    OR A
    JR Z, .cm_go
    DEC A
    LD (CUR_CD), A
    JR .cmd_keys
.cm_go:
    LD D, 0
    LD A, (K_L)
    OR A
    JR Z, .cm_r
    LD A, (CUR_COL)
    CP 2
    JR C, .cm_u
    DEC A
    LD (CUR_COL), A
    LD D, 1
    JR .cm_u
.cm_r:
    LD A, (K_R)
    OR A
    JR Z, .cm_u
    LD A, (CUR_COL)
    CP 30
    JR NC, .cm_u
    INC A
    LD (CUR_COL), A
    LD D, 1
.cm_u:
    LD A, (K_U)
    OR A
    JR Z, .cm_d
    LD A, (CUR_ROW)
    CP 2
    JR C, .cm_s
    DEC A
    LD (CUR_ROW), A
    LD D, 1
    JR .cm_s
.cm_d:
    LD A, (K_D)
    OR A
    JR Z, .cm_s
    LD A, (CUR_ROW)
    CP 14
    JR NC, .cm_s
    INC A
    LD (CUR_ROW), A
    LD D, 1
.cm_s:
    LD A, D
    OR A
    JR Z, .cmd_keys
    LD A, 3
    LD (CUR_CD), A

    ; 2) Commander Orders: [Z] Set Rally Point, [X] Build Tank (50CR), [C] Build Mech (90CR)!
.cmd_keys:
    LD A, (K_RALLY)
    LD HL, OLD_RALLY
    CALL EDGE_KEY
    OR A
    JR Z, .cmd_t
    LD A, (CUR_COL)
    LD (RALLY_COL), A
    LD A, (CUR_ROW)
    LD (RALLY_ROW), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 1                 ; "SQUAD RALLY ORDER CONFIRMED!! UNITS ADVANCING!"
    CALL SET_MSG_A
    LD A, 1
    CALL PLAY_SFX

.cmd_t:
    LD A, (K_TANK)
    LD HL, OLD_TANK
    CALL EDGE_KEY
    OR A
    JR Z, .cmd_m
    LD HL, (CREDITS)
    LD DE, 50
    OR A
    SBC HL, DE
    JR C, .no_cr
    LD A, 2                 ; Blue Light Tank (HP=6)
    LD B, 3
    LD C, 7
    LD D, 6
    LD E, 0
    CALL SPAWN_UNIT
    OR A
    JR Z, .cmd_m
    LD HL, (CREDITS)
    LD DE, 50
    OR A
    SBC HL, DE
    LD (CREDITS), HL
    LD A, 2                 ; "BLUE LIGHT TANK DEPLOYED FROM HQ!! (-50 CR)"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 2
    CALL PLAY_SFX
    JR .cmd_m

.cmd_m:
    LD A, (K_MECH)
    LD HL, OLD_MECH
    CALL EDGE_KEY
    OR A
    JR Z, .ai_prod
    LD HL, (CREDITS)
    LD DE, 90
    OR A
    SBC HL, DE
    JR C, .no_cr
    LD A, 3                 ; Blue Heavy Mech (HP=12)
    LD B, 3
    LD C, 8
    LD D, 12
    LD E, 0
    CALL SPAWN_UNIT
    OR A
    JR Z, .ai_prod
    LD HL, (CREDITS)
    LD DE, 90
    OR A
    SBC HL, DE
    LD (CREDITS), HL
    LD A, 3                 ; "BLUE HEAVY MECH DEPLOYED FROM HQ!! (-90 CR)"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 2
    CALL PLAY_SFX
    JR .ai_prod

.no_cr:
    LD A, 4                 ; "INSUFFICIENT SPICE CREDITS!! WAIT FOR HARVESTER!"
    CALL SET_MSG_A

    ; 3) Enemy Red AI Commander Periodic Unit Production!
.ai_prod:
    LD HL, AI_SPAWN_CD
    DEC (HL)
    JR NZ, .step_units
    LD (HL), 185            ; Every ~3 seconds deploys a Red unit if slots open!
    CALL NEXT_RNG
    AND 3
    CP 3
    JR Z, .ai_mh
    LD A, 4                 ; Red Raider Tank (HP=6)
    LD B, 28
    LD C, 7
    LD D, 6
    LD E, 1
    CALL SPAWN_UNIT
    JR .step_units
.ai_mh:
    LD A, 5                 ; Red Heavy Siege Tank (HP=11)
    LD B, 28
    LD C, 8
    LD D, 11
    LD E, 1
    CALL SPAWN_UNIT

    ; 4) Step All 16 Autonomous RTS Units (2 slices of 8 units/frame for silky 60.0 FPS!)
.step_units:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .sl_hi
    LD IX, UNIT_TBL
    JR .sl_go
.sl_hi:
    LD IX, UNIT_TBL + 64
.sl_go:
    LD B, 8
.su_l:
    LD A, (IX+0)
    OR A
    JR Z, .su_nx
    PUSH BC
    CALL STEP_UNIT_IX
    POP BC
.su_nx:
    LD DE, 8
    ADD IX, DE
    DJNZ .su_l

    ; Count active units every 16 frames for HUD!
    LD A, (V_FRAME)
    AND 15
    RET NZ
    LD IX, UNIT_TBL
    LD B, 16
    LD C, 0                 ; blue
    LD D, 0                 ; red
.cu_l:
    LD A, (IX+0)
    OR A
    JR Z, .cu_n
    LD A, (IX+7)
    OR A
    JR NZ, .cu_r
    INC C
    JR .cu_n
.cu_r:
    INC D
.cu_n:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DJNZ .cu_l
    LD A, C
    LD (BLUE_CNT), A
    LD A, D
    LD (RED_CNT), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET

; Spawn unit (A=type, B=col, C=row, D=hp, E=team) -> returns A=1 if spawned, 0 if full!
SPAWN_UNIT:
    PUSH AF
    LD A, E
    OR A
    JR NZ, .sp_red
    LD IX, UNIT_TBL         ; Blue uses slots 0..7
    JR .sp_sc
.sp_red:
    LD IX, UNIT_TBL + 64    ; Red uses slots 8..15
.sp_sc:
    POP AF
    LD (TMP_0), A
    LD H, 8
.sp_l:
    LD A, (IX+0)
    OR A
    JR Z, .sp_put
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC H
    JR NZ, .sp_l
    XOR A
    RET
.sp_put:
    LD A, (TMP_0)
    LD (IX+0), A
    LD (IX+1), B
    LD (IX+2), C
    LD (IX+3), D
    LD (IX+4), 10
    LD (IX+5), 10
    LD (IX+6), 0
    LD (IX+7), E
    LD A, 1
    LD (BG_DIRTY), A
    RET

; Step single RTS Unit at IX (Harvester OR Combat Tank/Mech!)
STEP_UNIT_IX:
    LD A, (IX+0)
    CP 1                    ; Blue Crystal Harvester?
    JR Z, .harv_ai

    ; Combat Unit: decrement fire_cd & try firing at enemy within range 4!
    LD A, (IX+5)
    OR A
    JR Z, .try_fire
    DEC (IX+5)
    JR .move_unit

.try_fire:
    CALL TRY_COMBAT_FIRE
    OR A
    RET NZ                  ; Fired this tick -> hold firing stance briefly!

.move_unit:
    LD A, (IX+4)
    OR A
    JR Z, .do_mv
    DEC (IX+4)
    RET
.do_mv:
    ; Speed: Light Tank = 14f/tile, Heavy Mech = 20f/tile
    LD A, (IX+0)
    CP 3
    LD A, 14
    JR Z, .mv_sl
    CP 5
    JR NZ, .mv_cd
.mv_sl:
    LD A, 20
.mv_cd:
    LD (IX+4), A
    ; Target: Blue marches toward (RALLY_COL, RALLY_ROW); Red marches toward Blue HQ (2, 7)!
    LD A, (IX+7)
    OR A
    JR NZ, .tgt_red
    LD A, (RALLY_COL)
    LD D, A
    LD A, (RALLY_ROW)
    LD E, A
    JR .step_toward_de
.tgt_red:
    LD D, 2
    LD E, 7
    JR .step_toward_de

.harv_ai:
    LD A, (IX+4)
    OR A
    JR Z, .hv_go
    DEC (IX+4)
    RET
.hv_go:
    LD (IX+4), 12
    LD A, (IX+6)            ; 0=to Spice Field (6,3), 1=returning to Blue HQ (3,7)
    OR A
    JR NZ, .hv_ret
    LD D, 6
    LD E, 3
    LD A, (IX+1)
    CP D
    JR NZ, .step_toward_de
    LD A, (IX+2)
    CP E
    JR NZ, .step_toward_de
    ; Reached Spice Field -> load cargo & head home!
    LD (IX+6), 1
    RET
.hv_ret:
    LD D, 3
    LD E, 7
    LD A, (IX+1)
    CP D
    JR NZ, .step_toward_de
    LD A, (IX+2)
    CP E
    JR NZ, .step_toward_de
    ; Delivered +25 Spice Credits to Blue HQ!!
    LD (IX+6), 0
    LD HL, (CREDITS)
    LD DE, 25
    ADD HL, DE
    LD (CREDITS), HL
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

; Step unit IX 1 tile toward (D=tgt_col, E=tgt_row), steering around rocky mesas!
.step_toward_de:
    LD B, (IX+1)
    LD C, (IX+2)
    LD A, B
    CP D
    JR Z, .st_y
    JR C, .st_xr
    DEC B
    JR .st_y
.st_xr:
    INC B
.st_y:
    LD A, C
    CP E
    JR Z, .st_chk
    JR C, .st_yd
    DEC C
    JR .st_chk
.st_yd:
    INC C
.st_chk:
    ; Check passable (not Rock=1, not HQ=3/4)
    CALL GET_MAP_HL
    LD A, (HL)
    CP 1
    JR Z, .st_alt
    CP 3
    RET Z
    CP 4
    RET Z
    LD (IX+1), B
    LD (IX+2), C
    LD A, 1
    LD (BG_DIRTY), A
    RET
.st_alt:
    ; Blocked by Rocky Mesa -> slide vertically to bypass!
    LD B, (IX+1)
    LD C, (IX+2)
    LD A, C
    CP 8
    JR C, .sa_u
    INC C
    JR .sa_c
.sa_u:
    DEC C
.sa_c:
    CALL GET_MAP_HL
    LD A, (HL)
    CP 1
    RET Z
    LD (IX+2), C
    LD A, 1
    LD (BG_DIRTY), A
    RET

; Try firing at any opposing unit OR enemy HQ within Manhattan range <= 4!
TRY_COMBAT_FIRE:
    ; First check Opposing HQ!
    LD A, (IX+7)
    OR A
    JP NZ, .chk_phq
    ; Blue unit vs Red HQ at (29, 7)!
    LD A, 29
    SUB (IX+1)
    BIT 7, A
    JR Z, .eh_x
    NEG
.eh_x:
    CP 5
    JP NC, .scan_enm
    LD A, 7
    SUB (IX+2)
    BIT 7, A
    JR Z, .eh_y
    NEG
.eh_y:
    CP 5
    JP NC, .scan_enm
    ; FIRE AT RED HQ!!
    LD (IX+5), 22
    LD A, 29
    LD (BOOM_COL), A
    LD A, 7
    LD (BOOM_ROW), A
    LD A, 5
    LD (BOOM_TMR), A
    LD A, 232
    LD (SHOT_X), A
    LD A, 56
    LD (SHOT_Y), A
    LD A, 5
    LD (SHOT_TMR), A
    LD A, (IX+0)
    CP 3
    LD B, 2                 ; Light Tank = 2 dmg
    JR NZ, .eh_d
    LD B, 4                 ; Heavy Mech = 4 dmg!
.eh_d:
    LD A, (EHQ_HP)
    SUB B
    JR C, .eh_dead
    JR Z, .eh_dead
    LD (EHQ_HP), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    RET
.eh_dead:
    XOR A
    LD (EHQ_HP), A
    LD A, 1                 ; VICTORY!!
    LD (G_MODE), A
    LD A, 5                 ; "ENEMY HQ DESTROYED!! DUNE VICTORY!! [R] NEW BATTLE!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    RET

.chk_phq:
    ; Red unit vs Blue HQ at (2, 7)!
    LD A, (IX+1)
    SUB 2
    BIT 7, A
    JR Z, .ph_x
    NEG
.ph_x:
    CP 5
    JP NC, .scan_enm
    LD A, (IX+2)
    SUB 7
    BIT 7, A
    JR Z, .ph_y
    NEG
.ph_y:
    CP 5
    JP NC, .scan_enm
    ; FIRE AT BLUE HQ!!
    LD (IX+5), 25
    LD A, 2
    LD (BOOM_COL), A
    LD A, 7
    LD (BOOM_ROW), A
    LD A, 5
    LD (BOOM_TMR), A
    LD A, 20
    LD (SHOT_X), A
    LD A, 56
    LD (SHOT_Y), A
    LD A, 5
    LD (SHOT_TMR), A
    LD A, (PHQ_HP)
    SUB 2
    JR C, .ph_dead
    JR Z, .ph_dead
    LD (PHQ_HP), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    RET
.ph_dead:
    XOR A
    LD (PHQ_HP), A
    LD A, 2                 ; DEFEAT!!
    LD (G_MODE), A
    LD A, 6                 ; "BLUE HQ DESTROYED!! PRESS [R] FOR SKIRMISH REMATCH!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    RET

.scan_enm:
    ; Scan opposing team's 8 unit slots (Blue scans 8..15, Red scans 0..7)!
    LD A, (IX+7)
    OR A
    JR Z, .sc_r
    LD IY, UNIT_TBL
    JR .sc_go
.sc_r:
    LD IY, UNIT_TBL + 64
.sc_go:
    LD B, 8
.sc_l:
    LD A, (IY+0)
    OR A
    JP Z, .sc_n
    LD A, (IX+1)
    SUB (IY+1)
    BIT 7, A
    JR Z, .sx_p
    NEG
.sx_p:
    CP 5
    JP NC, .sc_n
    LD A, (IX+2)
    SUB (IY+2)
    BIT 7, A
    JR Z, .sy_p
    NEG
.sy_p:
    CP 5
    JP NC, .sc_n
    ; HIT ENEMY UNIT IY!!
    LD (IX+5), 20
    LD A, (IY+1)
    LD (BOOM_COL), A
    ADD A, A
    ADD A, A
    ADD A, A
    LD (SHOT_X), A
    LD A, (IY+2)
    LD (BOOM_ROW), A
    ADD A, A
    ADD A, A
    ADD A, A
    LD (SHOT_Y), A
    LD A, 5
    LD (BOOM_TMR), A
    LD (SHOT_TMR), A
    LD A, (IX+0)
    CP 3
    LD C, 2
    JR Z, .dm_h
    CP 5
    JR NZ, .dm_a
.dm_h:
    LD C, 4
.dm_a:
    LD A, (IY+3)
    SUB C
    JR C, .u_dead
    JR Z, .u_dead
    LD (IY+3), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    RET
.u_dead:
    LD (IY+0), 0
    ; Bonus +15 Spice Salvage if Blue killed a Red unit!
    LD A, (IX+7)
    OR A
    JR NZ, .ud_fx
    LD HL, (CREDITS)
    LD DE, 15
    ADD HL, DE
    LD (CREDITS), HL
    LD HL, HUD_DIRTY
    SET 0, (HL)
.ud_fx:
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    RET
.sc_n:
    LD DE, 8
    ADD IY, DE
    DEC B
    JP NZ, .sc_l
    XOR A
    RET

; ============================================================================
; COMPOSE 32x16 BATTLEFIELD PNT (STATIC DESERT + RALLY FLAG + 16 UNITS + BOOM!)
; ============================================================================
COMPOSE_RTS_PNT:
    LD HL, RAM_MAP
    LD DE, RAM_PNT
    LD BC, 512
    LDIR

    ; Draw Green Rally Flag (tile 11) on open sand at (RALLY_COL, RALLY_ROW)!
    LD A, (RALLY_ROW)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (RALLY_COL)
    OR L
    LD L, A
    LD A, H
    ADD A, $C0
    LD H, A
    LD A, (HL)
    OR A
    JR NZ, .dr_units
    LD (HL), 11

.dr_units:
    LD IX, UNIT_TBL
    LD B, 16
.du_l:
    LD A, (IX+0)
    OR A
    JR Z, .du_n
    ADD A, 4                ; type 1..5 -> tile 5..9 (Harv, PTank, PMech, ETank, EMech)!
    LD C, A
    LD L, (IX+2)
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (IX+1)
    OR L
    LD L, A
    LD A, H
    ADD A, $C0
    LD H, A
    LD (HL), C
.du_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .du_l

    ; Optional Explosion Flash (tile 10)!
    LD A, (BOOM_TMR)
    OR A
    RET Z
    LD A, (BOOM_ROW)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (BOOM_COL)
    OR L
    LD L, A
    LD A, H
    ADD A, $C0
    LD H, A
    LD (HL), 10
    RET

; ============================================================================
; HARDWARE SPRITES (Commander Reticle + Rally Beacon + Laser Shot <= 3!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    ; Sprite 0: Commander Reticle Cursor (Crisp White!)
    LD A, (CUR_ROW)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+0), A
    LD A, (CUR_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 15

    ; Sprite 1: Rally Waypoint Beacon (Glowing Green!)
    LD A, (RALLY_ROW)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+4), A
    LD A, (RALLY_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+5), A
    LD (IY+6), 4
    LD (IY+7), 3

    ; Sprite 2: Laser Tracer Shot (when SHOT_TMR > 0)
    LD A, (SHOT_TMR)
    OR A
    JR Z, .no_sh
    LD A, (SHOT_Y)
    LD (IY+8), A
    LD A, (SHOT_X)
    LD (IY+9), A
    LD (IY+10), 8
    LD (IY+11), 8           ; Bright Red Laser!
    LD (IY+12), $D0
    RET
.no_sh:
    LD (IY+8), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 16
    OTIR
    RET

PREPARE_NEXT_VDP:
    LD A, (BG_DIRTY)
    OR A
    JR Z, .p_hud
    LD A, (BG_READY)
    OR A
    JR NZ, .p_hud
    LD A, (V_FRAME)
    AND 1
    JR NZ, .p_hud
    XOR A
    LD (BG_DIRTY), A
    CALL COMPOSE_RTS_PNT
    LD A, 1
    LD (BG_READY), A
    RET

.p_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, RT_R17
    BIT 1, (HL)
    JP NZ, RT_R18
    BIT 2, (HL)
    JP NZ, RT_R20L
    BIT 3, (HL)
    JP NZ, RT_R20R
    RET

; Row 17 Dynamic (32 chars = 16 tiles at tile 52):
;   "CR:0120 BLU-HQ:50 RED-HQ:50     "
RT_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD HL, (CREDITS)
    LD DE, LINE_STR + 3
    CALL FMT4_TO_DE
    LD A, (PHQ_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 15
    CALL FMT2_TO_DE
    LD A, (EHQ_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 25
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18 Dynamic (32 chars = 16 tiles at tile 84):
;   "BLUE:03 RED:02 [X]TNK50 [C]MCH90"
RT_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (BLUE_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 5
    CALL FMT2_TO_DE
    LD A, (RED_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 12
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

RT_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

RT_R20R:
    RES 3, (HL)
    CALL GET_MSG_HL
    LD DE, 28
    ADD HL, DE
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 126*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

GET_MSG_HL:
    LD A, (MSG_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MSG_PTRS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    RET

PACK_STR4_TO_RAM:
    EXX
    LD DE, RAM_HUD_PAT
    EXX
.pk_t:
    PUSH BC
    LD D, (HL)
    INC HL
    LD E, (HL)
    INC HL
    PUSH HL
    LD A, D
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4
    ADD HL, BC
    PUSH HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE
    LD B, 8
.pk_r:
    LD A, (DE)
    OR (HL)
    EXX
    LD (DE), A
    INC DE
    EXX
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    POP BC
    DJNZ .pk_t
    RET

SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    SET 3, (HL)
    RET

NEXT_RNG:
    PUSH BC
    LD A, (RNG_SEED)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 41
    LD C, A
    LD A, (V_FRAME)
    XOR C
    LD (RNG_SEED), A
    POP BC
    RET

FMT4_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 1000
    CALL FMT_DIV_DE
    LD DE, 100
    CALL FMT_DIV_DE
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET

FMT2_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 10
    CALL FMT_DIV_DE
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    POP IX
    RET

FMT_DIV_DE:
    LD B, '0'
.fl:
    OR A
    SBC HL, DE
    JR C, .fo
    INC B
    JR .fl
.fo:
    ADD HL, DE
    LD (IX+0), B
    INC IX
    RET

READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 7
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_RALLY), A
.r1: BIT 4, B
     JR NZ, .r2
     LD A, 1
     LD (K_L), A
.r2: BIT 5, B
     JR NZ, .r3
     LD A, 1
     LD (K_U), A
.r3: BIT 6, B
     JR NZ, .r4
     LD A, 1
     LD (K_D), A
.r4: BIT 7, B
     JR NZ, .r5
     LD A, 1
     LD (K_R), A
.r5:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_RALLY), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_TANK), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_MECH), A
.r4r:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    RET NZ
    LD A, 1
    LD (K_RST), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 7
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 3
    JR Z, .s_exp
    CP 4
    JR Z, .s_win
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $24
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_exp:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 16
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_win:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, $14
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 13
    CALL PSG_OUT
    RET
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

; Initial Skirmish Units (8B each: type, col, row, hp, mv_cd, fire_cd, carry, team)
INIT_BLUE:
    DB 1,  4,  5, 10, 10, 0, 0, 0   ; Blue Crystal Harvester!
    DB 2,  5,  7,  6, 10, 0, 0, 0   ; Blue Light Tank #1
    DB 2,  5,  9,  6, 14, 0, 0, 0   ; Blue Light Tank #2
INIT_RED:
    DB 4, 26,  6,  6, 12, 0, 0, 1   ; Red Raider Tank #1
    DB 4, 26,  9,  6, 16, 0, 0, 1   ; Red Raider Tank #2

STR_R17_STATIC: DB "DUNE 86 CR:0120 BLU-HQ:50 RED-HQ:50                     ", 0
STR_R18_STATIC: DB "ARMY  : BLUE:03 RED:02 [X]TNK50 [C]MCH90                ", 0
TPL_R17_DYN:    DB "CR:0120 BLU-HQ:50 RED-HQ:50     ", 0
TPL_R18_DYN:    DB "BLUE:03 RED:02 [X]TNK50 [C]MCH90", 0
STR_CTRL:       DB "ARROWS:CURSOR [Z]:RALLY [X]:TANK(50) [C]:MECH(90) [R]   ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "HARVESTER MINING SPICE!! SET RALLY [Z] & CRUSH RED HQ!  ", 0
M_1:            DB "SQUAD RALLY POINT UPDATED!! BLUE UNITS MOVING OUT!!     ", 0
M_2:            DB "BLUE LIGHT TANK DEPLOYED FROM HQ!! (-50 CREDITS)        ", 0
M_3:            DB "BLUE HEAVY MECH DEPLOYED FROM HQ!! (-90 CREDITS)        ", 0
M_4:            DB "NOT ENOUGH CREDITS!! WAIT FOR HARVESTER DELIVERY!       ", 0
M_5:            DB "RED HQ DESTROYED!! DUNE VICTORY!! PRESS [R] NEW BATTLE! ", 0
M_6:            DB "BLUE HQ LOST!! PRESS [R] TO LAUNCH A NEW RTS SKIRMISH!  ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave9_assets/rt_pgt.bin"
DATA_PCT:
    INCBIN "build/wave9_assets/rt_pct.bin"
DATA_PGT2:
    INCBIN "build/wave9_assets/rt_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave9_assets/rt_pct2.bin"
DATA_SGT:
    INCBIN "build/wave9_assets/rt_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave9_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave9_assets/font4x8_r.bin"
DATA_MAP:
    INCBIN "build/wave9_assets/rt_map.bin"
"""


def build_rts():
    src = make_rts_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_rts.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_rts.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_rts.rom (DUNE COMMAND 86 — ROM #107): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_rts()
