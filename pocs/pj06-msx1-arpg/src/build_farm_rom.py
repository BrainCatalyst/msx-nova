#!/usr/bin/env python3
"""
PJ06 WAVE 9 #3 (ROM #106) — HARVEST PIXEL 86 (build/pj06_farm.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - AUTHENTIC COZY FARMING & SLOW-LIFE SIM (HARVEST MOON / STARDEW VALLEY STYLE!):
      * 32x16 Single-Screen Farmstead featuring Red-Roof Farmhouse, Seed Shop Stall,
        Wooden Shipping Bin, Blue Refill Pond, Fenced 22x8 Arable Plot, and Pine Trees!
      * Full Daily Farming Loop:
          - [ARROWS] Walk freely around your farm (Target Selector highlights tile in front!)
          - [X] Cycle Tool: HOE -> TURNIP(10G) -> CORN(20G) -> BERRY(30G) -> WATER
          - [Z/SPACE] Use tool on tile in front (Hoe tills soil, Seed plants & deducts Gold,
            Water irrigates furrows, Harvest ships RIPE Turnip/+30G, Corn/+65G, Strawberry/+110G!)
          - [C] Sleep to Next Day (DAY++) — restores Energy (20/20), advances all watered crops
            through 4 visual growth stages (Seed -> Sprout -> Leafy Bush -> Ripe Crop!),
            and rolls Sunny / Rainy weather (Rain auto-waters EVERY crop w/ animated Rain Sprites!)
      * Pure-Transfer VBlank DI (< 11,500T) -> 100% LOCKED 60.0 FPS!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def build_farm_map():
    # Tile IDs (build/wave9_assets/fm_pgt.bin):
    #   0=Grass, 1=Fence, 2=Dirt, 3=Tilled, 4=Wet, 5=Seed, 6=Sprout, 7=Bush,
    #   8=RipeTurnip, 9=RipeCorn, 10=RipeBerry, 11=WaterPond, 12=ShippingBin,
    #   13=Roof, 14=HouseWall, 15=SeedShop, 16=PineTree
    g = [[0] * 32 for _ in range(16)]
    # Border pine trees & wooden fences
    for x in range(32):
        g[0][x] = 16 if (x % 2 == 0) else 1
        g[15][x] = 1
    for y in range(1, 15):
        g[y][0] = 16 if (y % 3 == 0) else 1
        g[y][31] = 16 if (y % 3 == 0) else 1

    # Red-Roof Farmhouse (cols 2..6, rows 1..3)
    for x in range(2, 7):
        g[1][x] = 13
        g[2][x] = 13
        g[3][x] = 14
    # Seed Shop Stall (cols 11..14, rows 2..3)
    for x in range(11, 15):
        g[2][x] = 15
        g[3][x] = 15
    # Wooden Shipping Bin (cols 18..19, row 3)
    g[3][18] = 12
    g[3][19] = 12
    # Blue Refill Pond (cols 24..28, rows 2..4)
    for y in range(2, 5):
        for x in range(24, 29):
            g[y][x] = 11

    # 22x8 Arable Farm Field (cols 4..25, rows 6..13) with starter tilled strip!
    for y in range(6, 14):
        for x in range(4, 26):
            g[y][x] = 2     # Untilled dirt
    for x in range(6, 12):
        g[7][x] = 3         # Pre-tilled starter garden bed!
        g[8][x] = 3

    blob = bytearray()
    for y in range(16):
        for x in range(32):
            blob.append(g[y][x])
    return bytes(blob)


def make_farm_z80():
    farm_blob = build_farm_map()
    out_dir = os.path.join(BASE_DIR, "build", "wave9_assets")
    with open(os.path.join(out_dir, "fm_map.bin"), "wb") as f:
        f.write(farm_blob)

    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$C9FF) — COZY FARMING SIM ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Farmstead, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
RNG_SEED    EQU $C501
DAY_NUM     EQU $C502       ; 1..99
WEATHER     EQU $C503       ; 0=SUNNY, 1=RAINY (auto-waters all crops!)
PL_COL      EQU $C504       ; 1..30
PL_ROW      EQU $C505       ; 1..14
PL_DX       EQU $C506       ; facing delta X (-1, 0, +1)
PL_DY       EQU $C507       ; facing delta Y (-1, 0, +1)
PL_MV_CD    EQU $C508
TOOL_ID     EQU $C509       ; 0=HOE, 1=TURNIP, 2=CORN, 3=BERRY, 4=WATER
ENERGY      EQU $C50A       ; 0..20
WATER_CAN   EQU $C50B       ; 0..20
GOLD        EQU $C50C       ; 2B (starts at 100G!)
HARVEST_CNT EQU $C50E       ; 2B total crops shipped!

MSG_ID      EQU $C510
BG_DIRTY    EQU $C511
BG_READY    EQU $C512
HUD_DIRTY   EQU $C513       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C514
HUD_JOB_OFF EQU $C516       ; 2B

SFX_TMR     EQU $C518
SFX_TYPE    EQU $C519

K_L         EQU $C520
K_R         EQU $C521
K_U         EQU $C522
K_D         EQU $C523
K_ACT       EQU $C524       ; Z / SPACE (Use Tool / Harvest!)
K_TOOL      EQU $C525       ; X (Cycle Tool/Seed!)
K_SLEEP     EQU $C526       ; C (Sleep -> Next Day!)
K_RST       EQU $C527       ; R (New Farm)
OLD_ACT     EQU $C528
OLD_TOOL    EQU $C529
OLD_SLEEP   EQU $C52A
OLD_RST     EQU $C52B

TGT_COL     EQU $C530
TGT_ROW     EQU $C531
LINE_STR    EQU $C560       ; 64B

; Live 32x16 Farm Tile Grid ($C600..$C7FF = 512B)
RAM_FARM    EQU $C600
; Per-Tile Crop Metadata ($C800..$C9FF = 512B; +$0200 from RAM_FARM!):
;   bits 0..1: crop type (0=none, 1=Turnip, 2=Corn, 3=Strawberry)
;   bits 2..4: growth stage (0=seed, 1=sprout, 2=bush, 3=RIPE!)
;   bit  7:    watered today (1=will grow overnight!)
RAM_CROP    EQU $C800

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

    LD A, $53
    LD (RNG_SEED), A
    CALL INIT_FARM

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL BLIT_SAT           ; 20B OTIR (~450T)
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
    CALL FARM_UPDATE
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
; INIT FARMSTEAD
; ============================================================================
INIT_FARM:
    LD HL, DATA_FARM
    LD DE, RAM_FARM
    LD BC, 512
    LDIR
    LD HL, RAM_CROP
    LD DE, RAM_CROP + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    XOR A
    LD (WEATHER), A         ; Day 1 Sunny!
    LD (PL_MV_CD), A
    LD (PL_DX), A
    LD (MSG_ID), A
    LD (BG_DIRTY), A
    LD (BG_READY), A
    LD (HUD_JOB_LEN), A
    LD A, 1
    LD (DAY_NUM), A
    LD (PL_DY), A           ; Facing South toward garden!
    LD (TOOL_ID), A         ; Start with TURNIP SEEDS equipped on pre-tilled plot!
    LD A, 8
    LD (PL_COL), A
    LD A, 6
    LD (PL_ROW), A
    LD A, 20
    LD (ENERGY), A
    LD (WATER_CAN), A
    LD HL, 120
    LD (GOLD), HL
    LD HL, 0
    LD (HARVEST_CNT), HL

    LD HL, RAM_FARM
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

; Helper: (B=col 0..31, C=row 0..15) -> HL = RAM_FARM + row*32 + col
GET_FARM_HL:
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
; FARMING & DAY-NIGHT GROWTH ENGINE
; ============================================================================
FARM_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .chk_tl
    JP INIT_FARM

.chk_tl:
    ; [X] Cycle Tool (0=HOE, 1=TURNIP, 2=CORN, 3=BERRY, 4=WATER)
    LD A, (K_TOOL)
    LD HL, OLD_TOOL
    CALL EDGE_KEY
    OR A
    JR Z, .chk_slp
    LD A, (TOOL_ID)
    INC A
    CP 5
    JR C, .ts_ok
    XOR A
.ts_ok:
    LD (TOOL_ID), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX

.chk_slp:
    ; [C] Sleep -> Next Day (grows watered crops + rolls Sunny/Rainy weather!)
    LD A, (K_SLEEP)
    LD HL, OLD_SLEEP
    CALL EDGE_KEY
    OR A
    JR Z, .chk_act
    CALL ADVANCE_DAY
    RET

.chk_act:
    ; [Z/SPACE] Use Tool / Harvest / Interact on Tile in Front!
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .walk
    CALL DO_FARM_ACTION

.walk:
    LD A, (PL_MV_CD)
    OR A
    JR Z, .w_go
    DEC A
    LD (PL_MV_CD), A
    RET

.w_go:
    LD A, (PL_COL)
    LD B, A
    LD A, (PL_ROW)
    LD C, A
    LD D, 0
    LD A, (K_L)
    OR A
    JR Z, .w_r
    LD A, -1 & $FF
    LD (PL_DX), A
    XOR A
    LD (PL_DY), A
    DEC B
    LD D, 1
    JR .w_chk
.w_r:
    LD A, (K_R)
    OR A
    JR Z, .w_u
    LD A, 1
    LD (PL_DX), A
    XOR A
    LD (PL_DY), A
    INC B
    LD D, 1
    JR .w_chk
.w_u:
    LD A, (K_U)
    OR A
    JR Z, .w_d
    XOR A
    LD (PL_DX), A
    LD A, -1 & $FF
    LD (PL_DY), A
    DEC C
    LD D, 1
    JR .w_chk
.w_d:
    LD A, (K_D)
    OR A
    RET Z
    XOR A
    LD (PL_DX), A
    LD A, 1
    LD (PL_DY), A
    INC C
    LD D, 1

.w_chk:
    LD A, D
    OR A
    RET Z
    CALL GET_FARM_HL
    LD A, (HL)
    ; Solid tiles: 1(Fence), 11(Pond), 12(Bin), 13(Roof), 14(House), 15(Shop), 16(Tree)
    CP 1
    RET Z
    CP 11
    RET NC
    LD A, B
    LD (PL_COL), A
    LD A, C
    LD (PL_ROW), A
    LD A, 5
    LD (PL_MV_CD), A
    RET

; Execute context-sensitive action on tile directly in front of farmer!
DO_FARM_ACTION:
    LD A, (PL_COL)
    LD HL, PL_DX
    ADD A, (HL)
    LD B, A
    LD A, (PL_ROW)
    LD HL, PL_DY
    ADD A, (HL)
    LD C, A
    CALL GET_FARM_HL        ; HL = RAM_FARM cell
    LD A, (HL)

    ; 1) Facing Pond (11) -> Refill Watering Can!
    CP 11
    JR NZ, .a_hs
    LD A, 20
    LD (WATER_CAN), A
    LD A, 5                 ; "WATERING CAN REFILLED (20/20) AT THE FARM POND!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 2
    CALL PLAY_SFX
    RET

.a_hs:
    ; 2) Facing Farmhouse Door (14) -> Sleep to Next Day!
    CP 14
    JR NZ, .a_harv
    JP ADVANCE_DAY

.a_harv:
    ; 3) Facing RIPE CROP (8=Turnip, 9=Corn, 10=Strawberry) -> Harvest & Ship for Gold!!
    CP 8
    JR C, .a_tool
    CP 11
    JR NC, .a_tool
    SUB 8                   ; 0=Turnip(30G), 1=Corn(65G), 2=Berry(110G)
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, CROP_PRICES
    ADD HL, DE
    LD E, (HL)
    LD D, 0
    LD HL, (GOLD)
    ADD HL, DE
    LD (GOLD), HL
    LD HL, (HARVEST_CNT)
    INC HL
    LD (HARVEST_CNT), HL
    POP HL
    LD (HL), 3              ; Revert to tilled soil ready for replanting!
    INC H
    INC H                   ; HL -> RAM_CROP (+$0200)
    LD (HL), 0
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4                 ; "HARVEST SHIPPED!! GOLD EARNED — PLANT & GROW MORE!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

.a_tool:
    ; Check Stamina > 0 for farm tools
    LD A, (ENERGY)
    OR A
    JR NZ, .a_tgo
    LD A, 6                 ; "OUT OF ENERGY!! PRESS [C] TO SLEEP TO NEXT DAY!"
    CALL SET_MSG_A
    RET
.a_tgo:
    LD A, (TOOL_ID)
    OR A
    JR Z, .use_hoe
    CP 4
    JR Z, .use_water
    ; TOOL_ID 1..3 = PLANT SEEDS (Turnip=10G, Corn=20G, Berry=30G)!
    LD D, A                 ; crop type 1..3
    LD A, (HL)
    CP 3                    ; Tilled Dry
    JR Z, .pl_ok
    CP 4                    ; Tilled Wet
    RET NZ
.pl_ok:
    ; Check Gold >= Seed Cost (10, 20, 30)
    PUSH HL
    LD A, D
    DEC A
    LD E, A
    LD A, 0
    LD HL, SEED_COSTS
    LD C, E
    LD B, 0
    ADD HL, BC
    LD E, (HL)              ; E = cost
    LD D, 0
    LD HL, (GOLD)
    OR A
    SBC HL, DE
    JR NC, .pay_ok
    POP HL
    LD A, 7                 ; "NOT ENOUGH GOLD FOR SEEDS!! HARVEST RIPE CROPS!"
    CALL SET_MSG_A
    RET
.pay_ok:
    LD (GOLD), HL
    POP HL
    LD (HL), 5              ; Planted Seed tile (5)!
    INC H
    INC H                   ; HL -> RAM_CROP
    LD A, (TOOL_ID)         ; crop type 1..3, stage 0
    ; If Rainy today -> auto-water immediately!
    LD B, A
    LD A, (WEATHER)
    OR A
    LD A, B
    JR Z, .ps_w
    OR $80                  ; watered bit 7!
.ps_w:
    LD (HL), A
    LD HL, ENERGY
    DEC (HL)
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 2                 ; "SEEDS PLANTED!! WATER THEM [X->WATER] & SLEEP [C]!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET

.use_hoe:
    LD A, (HL)
    CP 2                    ; Untilled Dirt -> Tilled Furrow (3)!
    RET NZ
    LD (HL), 3
    LD HL, ENERGY
    DEC (HL)
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1                 ; "SOIL TILLED!! SWITCH TO SEEDS [X] TO PLANT!"
    CALL SET_MSG_A
    LD A, 1
    CALL PLAY_SFX
    RET

.use_water:
    LD A, (WATER_CAN)
    OR A
    RET Z
    LD A, (HL)
    CP 3                    ; Tilled Dry -> Wet Soil (4)
    JR Z, .wt_soil
    CP 5                    ; Seed/Sprout/Bush (5..7) -> mark watered!
    RET C
    CP 8
    RET NC
    INC H
    INC H                   ; HL -> RAM_CROP
    SET 7, (HL)             ; Watered today!
    JR .wt_done
.wt_soil:
    LD (HL), 4              ; Wet Soil (4)!
.wt_done:
    LD HL, WATER_CAN
    DEC (HL)
    LD HL, ENERGY
    DEC (HL)
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 3                 ; "CROP WATERED!! PRESS [C] TO SLEEP & GROW OVERNIGHT!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET

; Overnight Crop Growth + Weather Roll!
ADVANCE_DAY:
    LD HL, DAY_NUM
    INC (HL)
    LD A, 20
    LD (ENERGY), A          ; Full morning stamina!
    ; Roll Weather (1-in-3 Rainy -> auto-waters all planted crops!)
    CALL NEXT_RNG
    AND 3
    CP 3
    LD A, 0
    JR NZ, .wr_s
    LD A, 1                 ; RAINY DAY!!
.wr_s:
    LD (WEATHER), A

    ; Scan arable field rows 6..13 (256 cells -> <18,000T = 100% locked 60.0 FPS!):
    LD HL, RAM_FARM + 6*32
    LD DE, RAM_CROP + 6*32
    LD BC, 256
.ad_l:
    LD A, (DE)
    OR A
    JR Z, .ad_soil
    ; Has crop! If bit 7 (watered yesterday) -> grow 1 stage!
    BIT 7, A
    JR Z, .ad_rain
    PUSH BC                 ; preserve 512B loop counter BC!
    RES 7, A
    LD B, A
    AND $1C                 ; stage bits 2..4 (0, 4, 8, 12)
    CP 12                   ; already ripe (stage 3)?
    LD A, B
    JR NC, .ad_upd_t
    ADD A, 4                ; stage++!
.ad_upd_t:
    LD (DE), A
    LD B, A
    AND $1C
    CP 4
    JR Z, .st1
    CP 8
    JR Z, .st2
    LD A, B
    AND 3
    ADD A, 7
    LD (HL), A
    POP BC
    JR .ad_rain
.st1:
    LD (HL), 6
    POP BC
    JR .ad_rain
.st2:
    LD (HL), 7
    POP BC
.ad_rain:
    ; If today is RAINY -> auto-water every crop!
    LD A, (WEATHER)
    OR A
    JR Z, .ad_nx
    LD A, (DE)
    SET 7, A
    LD (DE), A
    JR .ad_nx
.ad_soil:
    ; Dry out unplanted wet soil (4 -> 3) unless rainy
    LD A, (HL)
    CP 4
    JR NZ, .ad_nx
    LD A, (WEATHER)
    OR A
    JR NZ, .ad_nx
    LD (HL), 3
.ad_nx:
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .ad_l

    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, (WEATHER)
    OR A
    LD A, 8                 ; "NEW MORNING!! WATERED CROPS GREW OVERNIGHT!"
    JR Z, .ad_m
    LD A, 9                 ; "RAINY MORNING!! ALL CROPS AUTO-WATERED TODAY!"
.ad_m:
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

; ============================================================================
; HARDWARE SPRITES (Farmer + Target Tile Selector + Optional Rain Drops <=4!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    ; Sprite 0: Straw-Hat Farmer (White/Gold)
    LD A, (PL_ROW)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+0), A
    LD A, (PL_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0            ; pat 0 = Farmer
    LD (IY+3), 15           ; Bright White!

    ; Sprite 1: Target Tile Selector in front of farmer (Bright Yellow!)
    LD A, (PL_ROW)
    LD HL, PL_DY
    ADD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+4), A
    LD A, (PL_COL)
    LD HL, PL_DX
    ADD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+5), A
    LD (IY+6), 4            ; pat 4 = Selector Frame!
    LD (IY+7), 11           ; Gold!

    ; Sprites 2..3: Animated Rain Sprites on Rainy Days!
    LD A, (WEATHER)
    OR A
    JR Z, .no_rn
    LD A, (V_FRAME)
    ADD A, A
    AND 111
    LD (IY+8), A
    LD (IY+9), 72
    LD (IY+10), 8           ; pat 8 = Rain Drop!
    LD (IY+11), 7           ; Cyan Rain!
    ADD A, 48
    AND 111
    LD (IY+12), A
    LD (IY+13), 168
    LD (IY+14), 8
    LD (IY+15), 7
    LD (IY+16), $D0
    RET
.no_rn:
    LD (IY+8), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

PREPARE_NEXT_VDP:
    LD A, (BG_DIRTY)
    OR A
    JR Z, .p_hud
    LD A, (BG_READY)
    OR A
    JR NZ, .p_hud
    XOR A
    LD (BG_DIRTY), A
    LD HL, RAM_FARM
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    LD A, 1
    LD (BG_READY), A
    RET

.p_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, FM_R17
    BIT 1, (HL)
    JP NZ, FM_R18
    BIT 2, (HL)
    JP NZ, FM_R20L
    BIT 3, (HL)
    JP NZ, FM_R20R
    RET

; Row 17 Dynamic (32 chars = 16 tiles at tile 52):
;   "DAY:01 SUN GOLD:0120G SHIP:000  "
FM_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (DAY_NUM)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 4
    CALL FMT2_TO_DE
    LD A, (WEATHER)
    OR A
    JR Z, .w_ok
    LD HL, STR_RAIN
    LD DE, LINE_STR + 7
    LD BC, 4
    LDIR
.w_ok:
    LD HL, (GOLD)
    LD DE, LINE_STR + 16
    CALL FMT4_TO_DE
    LD HL, (HARVEST_CNT)
    LD DE, LINE_STR + 27
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18 Dynamic (32 chars = 16 tiles at tile 84):
;   "HOE      ENG:20/20 WAT:20/20    "
FM_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (TOOL_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, TOOL_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LINE_STR
    LD BC, 8
    LDIR
    LD A, (ENERGY)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 13
    CALL FMT2_TO_DE
    LD A, (WATER_CAN)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 23
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

FM_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

FM_R20R:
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
    ADD A, 37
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

FMT3_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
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
    LD (K_ACT), A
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
    LD (K_ACT), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_TOOL), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_SLEEP), A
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
    CP 4
    JR Z, .s_harv
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $30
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
.s_harv:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, $18
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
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

SEED_COSTS:     DB 10, 20, 30
CROP_PRICES:    DB 30, 65, 110
STR_RAIN:       DB "RAIN"

TOOL_NAMES:     DW TN_0, TN_1, TN_2, TN_3, TN_4
TN_0:           DB "HOE     "
TN_1:           DB "TURNIP10"
TN_2:           DB "CORN  20"
TN_3:           DB "BERRY 30"
TN_4:           DB "WATERCAN"

STR_R17_STATIC: DB "FARM 86 DAY:01 SUN  GLD:0120G SHIP:000                  ", 0
STR_R18_STATIC: DB "TOOL  : TURNIP10 ENG:20/20 WAT:20/20                    ", 0
TPL_R17_DYN:    DB "DAY:01 SUN  GLD:0120G SHIP:000  ", 0
TPL_R18_DYN:    DB "HOE      ENG:20/20 WAT:20/20    ", 0
STR_CTRL:       DB "ARROWS:WALK  [Z]:USE/HARVEST  [X]:TOOL  [C]:NEXT DAY [R]", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7, M_8, M_9
M_0:            DB "WELCOME TO HARVEST PIXEL!! PLANT, WATER & SLEEP TO GROW!", 0
M_1:            DB "SOIL TILLED!! PRESS [X] FOR SEEDS THEN [Z] TO PLANT!    ", 0
M_2:            DB "SEEDS PLANTED!! WATER THEM [X->WATER] & SLEEP [C]!      ", 0
M_3:            DB "CROP WATERED!! PRESS [C] TO SLEEP & GROW OVERNIGHT!     ", 0
M_4:            DB "RIPE CROP SHIPPED!! GOLD EARNED — GROW YOUR FARM!       ", 0
M_5:            DB "WATERING CAN REFILLED (20/20) AT THE FARM POND!         ", 0
M_6:            DB "OUT OF ENERGY!! PRESS [C] TO REST UNTIL NEXT MORNING!   ", 0
M_7:            DB "NOT ENOUGH GOLD FOR SEEDS!! HARVEST RIPE CROPS FIRST!   ", 0
M_8:            DB "SUNNY MORNING!! WATERED CROPS GREW OVERNIGHT!           ", 0
M_9:            DB "RAINY MORNING!! ALL PLANTED CROPS AUTO-WATERED TODAY!   ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave9_assets/fm_pgt.bin"
DATA_PCT:
    INCBIN "build/wave9_assets/fm_pct.bin"
DATA_PGT2:
    INCBIN "build/wave9_assets/fm_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave9_assets/fm_pct2.bin"
DATA_SGT:
    INCBIN "build/wave9_assets/fm_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave9_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave9_assets/font4x8_r.bin"
DATA_FARM:
    INCBIN "build/wave9_assets/fm_map.bin"
"""


def build_farm():
    src = make_farm_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_farm.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_farm.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_farm.rom (HARVEST PIXEL 86 — ROM #106): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_farm()
