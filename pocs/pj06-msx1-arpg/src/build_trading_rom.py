#!/usr/bin/env python3
"""
PJ06 WAVE 10 #3 (ROM #110) — AGE OF SAIL 86 (build/pj06_trading.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - AUTHENTIC MARITIME TRADING & PIRATE SIM (UNCHARTED WATERS / TAIPAN! STYLE!):
      * 32x16 Maritime Sea Chart featuring 5 Historic Trade Ports across Ocean & Spice Islands:
          0) LISBON  (col=3,  row=4)  — Cheap ORE, High SILK/SPICE demand!
          1) VENICE  (col=13, row=3)  — Top SPICE prices!
          2) CAIRO   (col=16, row=11) — Balanced Mediterranean hub!
          3) CALICUT (col=24, row=8)  — Cheap SPICE source!
          4) MALACCA (col=28, row=13) — Cheap SILK source, High ORE demand!
      * Sail your White Merchant Tall Ship smoothly across ocean lanes ([ARROWS]) while dodging
        (or cannon-blasting with [Z] at sea!) a patrolling Crimson Pirate Galleon!
      * Dock at any Port to trade live dynamic cargo prices:
          - [X] Cycle Commodity: SILK / SPICE / GOLD ORE
          - [Z/SPACE] BUY 1 crate at current port price (up to 20 hold capacity)
          - [C] SELL ALL crates of selected commodity for massive arbitrage profit!
      * Reach 2,000+ Ducats to earn the title GRAND ADMIRAL!!
      * Zero scroll, max_spr/line <= 3, Pure-Transfer VBlank DI (< 3,500T) -> 100% LOCKED 60.0 FPS!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def build_sea_chart():
    # Tile IDs (build/wave10_assets/trd_pgt.bin):
    #   0=DeepSea, 1=Shoals, 2=GreenLand, 3=DesertCoast, 4=TradingPort, 5=CompassRose, 6=SeaLane
    g = [[0] * 32 for _ in range(16)]
    # Iberia / Europe landmass (top-left)
    for y in range(0, 4):
        for x in range(0, 15):
            g[y][x] = 2
    g[3][2] = 1; g[3][4] = 1; g[3][12] = 1; g[3][14] = 1
    # North Africa / Egypt desert coast (bottom-left-center)
    for y in range(11, 16):
        for x in range(0, 18):
            g[y][x] = 3
    g[11][15] = 1; g[11][17] = 1
    # India / Spice Islands (right side)
    for y in range(0, 8):
        for x in range(22, 32):
            g[y][x] = 2
    for y in range(12, 16):
        for x in range(27, 32):
            g[y][x] = 2
    # Central island obstacle
    g[7][10] = 2; g[7][11] = 2; g[8][10] = 1; g[8][11] = 1
    # Compass Rose in open Atlantic
    g[8][4] = 5
    # Dotted sea trade lanes connecting ports!
    for x in range(4, 24, 2):
        if g[6][x] == 0:
            g[6][x] = 6
    for x in range(17, 27, 2):
        if g[10][x] == 0:
            g[10][x] = 6

    # 5 Historic Trading Ports (tile 4, strictly reachable from adjacent sea!)
    ports = [
        (3, 4),    # 0: LISBON
        (13, 3),   # 1: VENICE
        (16, 11),  # 2: CAIRO
        (24, 8),   # 3: CALICUT
        (28, 13),  # 4: MALACCA
    ]
    for (px, py) in ports:
        g[py][px] = 4

    blob = bytearray()
    for y in range(16):
        for x in range(32):
            blob.append(g[y][x])
    return bytes(blob)


def make_trading_z80():
    sea_blob = build_sea_chart()
    out_dir = os.path.join(BASE_DIR, "build", "wave10_assets")
    with open(os.path.join(out_dir, "trd_sea.bin"), "wb") as f:
        f.write(sea_blob)

    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$C7FF) — MARITIME TRADING SIM ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Sea Chart, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
SHIP_X      EQU $C501       ; pixel X (8..240)
SHIP_Y      EQU $C502       ; pixel Y (8..116)
PORT_ID     EQU $C503       ; $FF=AT SEA, 0..4=DOCKED AT PORT!
OLD_PORT    EQU $C504
GOOD_ID     EQU $C505       ; Selected commodity: 0=SILK, 1=SPICE, 2=ORE
DUCATS      EQU $C506       ; 2B Gold Ducats (starts at 300!)
CARGO_QTY   EQU $C508       ; 3B: [0]=Silk, [1]=Spice, [2]=Ore
HOLD_USED   EQU $C50B       ; 0..20 total crates aboard
SHIP_HP     EQU $C50C       ; 10..0 hull integrity
WIN_FLAG    EQU $C50D       ; 1 when DUCATS >= 2000!

; Patrolling Pirate Galleon
PIR_X       EQU $C50E
PIR_Y       EQU $C50F
PIR_VX      EQU $C510       ; signed
PIR_VY      EQU $C511       ; signed
PIR_STUN    EQU $C512       ; stunned after player cannon hit!
BOOM_TMR    EQU $C513
BOOM_X      EQU $C514
BOOM_Y      EQU $C515

MSG_ID      EQU $C516
BG_READY    EQU $C517
HUD_DIRTY   EQU $C518       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C519
HUD_JOB_OFF EQU $C51A       ; 2B

SFX_TMR     EQU $C51C
SFX_TYPE    EQU $C51D

K_L         EQU $C520
K_R         EQU $C521
K_U         EQU $C522
K_D         EQU $C523
K_BUY       EQU $C524       ; Z / SPACE (Buy at port OR Fire Cannon at sea!)
K_GOOD      EQU $C525       ; X (Cycle Commodity!)
K_SELL      EQU $C526       ; C (Sell all of selected commodity!)
K_RST       EQU $C527       ; R (New Voyage)
OLD_BUY     EQU $C528
OLD_GOOD    EQU $C529
OLD_SELL    EQU $C52A
OLD_RST     EQU $C52B

LINE_STR    EQU $C560       ; 64B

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

    CALL INIT_VOYAGE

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
    CALL BLIT_PNT_TOP       ; 512B 2xOTIR (~10,800T — boot only!)
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,750T)!
.vb_done:
    EI

    CALL READ_INPUTS
    CALL SAIL_UPDATE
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
; INIT NEW MARITIME VOYAGE
; ============================================================================
INIT_VOYAGE:
    LD HL, DATA_SEA
    LD DE, RAM_PNT
    LD BC, 512
    LDIR

    XOR A
    LD (GOOD_ID), A         ; SILK
    LD (CARGO_QTY), A
    LD (CARGO_QTY + 1), A
    LD (CARGO_QTY + 2), A
    LD (HOLD_USED), A
    LD (WIN_FLAG), A
    LD (PIR_STUN), A
    LD (BOOM_TMR), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD (PORT_ID), A         ; Start docked right at LISBON!
    LD (OLD_PORT), A

    LD HL, 300
    LD (DUCATS), HL
    LD A, 10
    LD (SHIP_HP), A
    LD A, 24                ; LISBON Harbor (col=3, row=4 -> 24,32)
    LD (SHIP_X), A
    LD A, 36
    LD (SHIP_Y), A

    ; Pirate Galleon patrols mid-sea (144, 64)!
    LD A, 144
    LD (PIR_X), A
    LD A, 64
    LD (PIR_Y), A
    LD A, 1
    LD (PIR_VX), A
    LD (PIR_VY), A

    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

; Lookup sea tile at pixel (B=px, C=py) -> A = tile (0=Sea, 1=Shoal, 2/3=Land, 4=Port, 5=Comp, 6=Lane)
GET_SEA_TILE:
    LD A, C
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    ADD A, 4
    SRL A
    SRL A
    SRL A
    OR L
    LD L, A
    LD DE, DATA_SEA
    ADD HL, DE
    LD A, (HL)
    RET

; ============================================================================
; SAILING + 5-PORT ARBITRAGE TRADING + PIRATE CANNON ENGINE
; ============================================================================
SAIL_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .su_fx
    JP INIT_VOYAGE

.su_fx:
    LD A, (BOOM_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (BOOM_TMR), A
.t1:
    LD A, (PIR_STUN)
    OR A
    JR Z, .mv_ship
    DEC A
    LD (PIR_STUN), A

    ; 1) Sail Merchant Tall Ship Smoothly (1px/frame across sea & ports!)
.mv_ship:
    LD A, (SHIP_X)
    LD B, A
    LD A, (SHIP_Y)
    LD C, A
    LD A, (K_L)
    OR A
    JR Z, .ms_r
    LD A, B
    CP 6
    JR C, .ms_u
    DEC B
    JR .ms_u
.ms_r:
    LD A, (K_R)
    OR A
    JR Z, .ms_u
    LD A, B
    CP 240
    JR NC, .ms_u
    INC B
.ms_u:
    LD A, (K_U)
    OR A
    JR Z, .ms_d
    LD A, C
    CP 6
    JR C, .ms_chk
    DEC C
    JR .ms_chk
.ms_d:
    LD A, (K_D)
    OR A
    JR Z, .ms_chk
    LD A, C
    CP 116
    JR NC, .ms_chk
    INC C

.ms_chk:
    CALL GET_SEA_TILE
    CP 2                    ; Solid Land?
    JR Z, .chk_port
    CP 3                    ; Solid Desert?
    JR Z, .chk_port
    LD A, B
    LD (SHIP_X), A
    LD A, C
    LD (SHIP_Y), A

    ; 2) Detect Docking Proximity to any of the 5 Trading Ports (within 14px!)
.chk_port:
    LD HL, PORT_COORDS
    LD B, 0
.cp_l:
    LD A, (HL)              ; port px
    INC HL
    LD D, (HL)              ; port py
    INC HL
    LD E, A
    LD A, (SHIP_X)
    SUB E
    BIT 7, A
    JR Z, .px_p
    NEG
.px_p:
    CP 14
    JR NC, .cp_n
    LD A, (SHIP_Y)
    SUB D
    BIT 7, A
    JR Z, .py_p
    NEG
.py_p:
    CP 14
    JR C, .at_port
.cp_n:
    INC B
    LD A, B
    CP 5
    JR C, .cp_l
    LD B, $FF               ; AT SEA!
.at_port:
    LD A, B
    LD (PORT_ID), A
    LD HL, OLD_PORT
    CP (HL)
    JR Z, .trade_keys
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    CP $FF
    JR Z, .msg_sea
    LD A, 1                 ; "DOCKED IN PORT!! [X]GOOD [Z]BUY [C]SELL ALL!"
    CALL SET_MSG_A
    JR .trade_keys
.msg_sea:
    LD A, 0                 ; "SAILING THE HIGH SEAS!! WATCH FOR THE PIRATE GALLEON!"
    CALL SET_MSG_A

    ; 3) Trading / Cannon Commands!
.trade_keys:
    ; [X] Cycle Commodity (0=SILK, 1=SPICE, 2=ORE)
    LD A, (K_GOOD)
    LD HL, OLD_GOOD
    CALL EDGE_KEY
    OR A
    JR Z, .tk_buy
    LD A, (GOOD_ID)
    INC A
    CP 3
    JR C, .gs_ok
    XOR A
.gs_ok:
    LD (GOOD_ID), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX

.tk_buy:
    LD A, (K_BUY)
    LD HL, OLD_BUY
    CALL EDGE_KEY
    OR A
    JP Z, .tk_sell
    LD A, (PORT_ID)
    CP $FF
    JR Z, .fire_cannon      ; At sea -> FIRE BROADSIDE CANNON at Pirate!!

    ; DOCKED AT PORT: BUY 1 CRATE of GOOD_ID!
    LD A, (HOLD_USED)
    CP 20
    JP NC, .tk_sell         ; Hold full!
    CALL GET_CUR_PRICE      ; E = unit price (20..180), D = 0
    LD HL, (DUCATS)
    OR A
    SBC HL, DE
    JR C, .no_gold
    LD (DUCATS), HL
    LD HL, HOLD_USED
    INC (HL)
    LD A, (GOOD_ID)
    LD E, A
    LD D, 0
    LD HL, CARGO_QTY
    ADD HL, DE
    INC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 2                 ; "CARGO LOADED!! SAIL TO ANOTHER PORT TO SELL HIGH!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    JR .tk_sell
.no_gold:
    LD A, 5                 ; "NOT ENOUGH DUCATS!! SELL CARGO AT A HIGH-DEMAND PORT!"
    CALL SET_MSG_A
    JR .tk_sell

.fire_cannon:
    ; Fire broadside cannon at Pirate if within 48px!
    LD A, (SHIP_X)
    LD HL, PIR_X
    SUB (HL)
    BIT 7, A
    JR Z, .cx_p
    NEG
.cx_p:
    CP 48
    JR NC, .tk_sell
    LD A, (SHIP_Y)
    LD HL, PIR_Y
    SUB (HL)
    BIT 7, A
    JR Z, .cy_p
    NEG
.cy_p:
    CP 48
    JR NC, .tk_sell
    ; DIRECT CANNON HIT ON PIRATE GALLEON -> +80 BOUNTY DUCATS!!
    LD A, 90
    LD (PIR_STUN), A
    LD A, (PIR_X)
    LD (BOOM_X), A
    LD A, (PIR_Y)
    LD (BOOM_Y), A
    LD A, 12
    LD (BOOM_TMR), A
    LD HL, (DUCATS)
    LD DE, 80
    ADD HL, DE
    LD (DUCATS), HL
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4                 ; "CANNON BROADSIDE HIT!! PIRATE REPULSED (+80 DUCATS)!"
    CALL SET_MSG_A
    LD A, 3
    CALL PLAY_SFX

.tk_sell:
    LD A, (K_SELL)
    LD HL, OLD_SELL
    CALL EDGE_KEY
    OR A
    JR Z, .upd_pirate
    LD A, (PORT_ID)
    CP $FF
    JR Z, .upd_pirate       ; Can only sell in port!
    LD A, (GOOD_ID)
    LD E, A
    LD D, 0
    LD HL, CARGO_QTY
    ADD HL, DE
    LD B, (HL)              ; qty to sell
    LD A, B
    OR A
    JR Z, .upd_pirate
    LD (HL), 0              ; Clear crates of this good!
    LD A, (HOLD_USED)
    SUB B
    LD (HOLD_USED), A
    PUSH BC                 ; preserve qty B before GET_CUR_PRICE!
    CALL GET_CUR_PRICE      ; DE = unit price
    POP BC
    LD HL, (DUCATS)
.sl_l:
    ADD HL, DE
    DJNZ .sl_l
    LD (DUCATS), HL
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    ; Check GRAND ADMIRAL victory (DUCATS >= 2000)!
    LD HL, (DUCATS)
    LD DE, 2000
    OR A
    SBC HL, DE
    JR C, .sl_ok
    LD A, 1
    LD (WIN_FLAG), A
    LD A, 6                 ; "2000+ DUCATS!! GRAND ADMIRAL VICTORY!! [R] NEW VOYAGE!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    JR .upd_pirate
.sl_ok:
    LD A, 3                 ; "CARGO SOLD FOR PROFIT!! KEEP TRADING TO 2000 DUCATS!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX

    ; 4) Patrol Crimson Pirate Galleon across Mid-Ocean!
.upd_pirate:
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD A, (PIR_STUN)
    OR A
    RET NZ
    LD A, (PIR_X)
    LD HL, PIR_VX
    ADD A, (HL)
    CP 56
    JR C, .px_f
    CP 196
    JR NC, .px_f
    LD (PIR_X), A
    JR .py_m
.px_f:
    LD A, (PIR_VX)
    NEG
    LD (PIR_VX), A
.py_m:
    LD A, (PIR_Y)
    LD HL, PIR_VY
    ADD A, (HL)
    CP 44
    JR C, .py_f
    CP 84
    JR NC, .py_f
    LD (PIR_Y), A
    RET
.py_f:
    LD A, (PIR_VY)
    NEG
    LD (PIR_VY), A
    RET

; Helper: Lookup price DE = PORT_PRICES[PORT_ID*3 + GOOD_ID]!
GET_CUR_PRICE:
    LD A, (PORT_ID)
    LD B, A
    ADD A, A
    ADD A, B                ; PORT_ID * 3
    LD HL, GOOD_ID
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, PORT_PRICES
    ADD HL, DE
    LD E, (HL)
    LD D, 0
    RET

; ============================================================================
; HARDWARE SPRITES (White Tall Ship + Crimson Pirate Galleon + Cannon Boom <=3!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    ; Sprite 0: Player White Merchant Tall Ship
    LD A, (SHIP_Y)
    LD (IY+0), A
    LD A, (SHIP_X)
    LD (IY+1), A
    LD (IY+2), 0            ; pat 0 = Tall Ship
    LD (IY+3), 15           ; Bright White Sails!

    ; Sprite 1: Crimson Pirate Galleon (blinks Gray when stunned!)
    LD A, (PIR_Y)
    LD (IY+4), A
    LD A, (PIR_X)
    LD (IY+5), A
    LD (IY+6), 4            ; pat 4 = Pirate Galleon
    LD A, (PIR_STUN)
    OR A
    LD A, 8                 ; Crimson Red Pirate!
    JR Z, .pc_s
    LD A, 14                ; Stunned Gray!
.pc_s:
    LD (IY+7), A

    ; Sprite 2: Cannonball Explosion Burst
    LD A, (BOOM_TMR)
    OR A
    JR Z, .no_bm
    LD A, (BOOM_Y)
    LD (IY+8), A
    LD A, (BOOM_X)
    LD (IY+9), A
    LD (IY+10), 8
    LD (IY+11), 11          ; Bright Gold Explosion!
    LD (IY+12), $D0
    RET
.no_bm:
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
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, TD_R17
    BIT 1, (HL)
    JP NZ, TD_R18
    BIT 2, (HL)
    JP NZ, TD_R20L
    BIT 3, (HL)
    JP NZ, TD_R20R
    RET

; Row 17: "LISBON  DUC:0300G HOLD:00/20    "
TD_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (PORT_ID)
    CP $FF
    JR NZ, .p_nm
    LD HL, PN_SEA
    JR .p_cp
.p_nm:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PORT_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
.p_cp:
    LD DE, LINE_STR
    LD BC, 7
    LDIR
    LD HL, (DUCATS)
    LD DE, LINE_STR + 12
    CALL FMT4_TO_DE
    LD A, (HOLD_USED)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 23
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18: "SILK  QTY:00 PRC:120G           "
TD_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (GOOD_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, GOOD_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LINE_STR
    LD BC, 5
    LDIR
    LD A, (GOOD_ID)
    LD E, A
    LD D, 0
    LD HL, CARGO_QTY
    ADD HL, DE
    LD L, (HL)
    LD H, 0
    LD DE, LINE_STR + 10
    CALL FMT2_TO_DE
    LD A, (PORT_ID)
    CP $FF
    JR Z, .pr_sea
    CALL GET_CUR_PRICE
    EX DE, HL
    LD DE, LINE_STR + 17
    CALL FMT3_TO_DE
    JR .r18_g
.pr_sea:
    LD HL, STR_ATSEA
    LD DE, LINE_STR + 17
    LD BC, 4
    LDIR
.r18_g:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

TD_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

TD_R20R:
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
    LD (K_BUY), A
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
    LD (K_BUY), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_GOOD), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_SELL), A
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
    JR Z, .s_can
    CP 4
    JR Z, .s_coin
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $28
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
.s_can:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 18
    CALL PSG_OUT
    LD A, 8
    LD E, 13
    CALL PSG_OUT
    RET
.s_coin:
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

; 5 Port pixel centers: LISBON(24,32), VENICE(104,24), CAIRO(128,88), CALICUT(192,64), MALACCA(224,104)
PORT_COORDS:    DB 24, 32,  104, 24,  128, 88,  192, 64,  224, 104

; Arbitrage Market Price Matrix (5 ports x 3 goods: SILK, SPICE, ORE)!
; Buy cheap ORE in Lisbon(40) -> sell Malacca(150)! Buy cheap SPICE in Calicut(35) -> sell Venice(160)!
PORT_PRICES:
    DB 120, 140,  40   ; 0: LISBON  (Cheap ORE=40, High SPICE=140)
    DB 130, 160,  70   ; 1: VENICE  (Top SPICE=160!)
    DB  85,  80,  90   ; 2: CAIRO   (Mid Hub)
    DB  70,  35, 110   ; 3: CALICUT (Cheap SPICE=35!)
    DB  40,  60, 150   ; 4: MALACCA (Cheap SILK=40, Top ORE=150!)

PORT_NAMES:     DW PN_0, PN_1, PN_2, PN_3, PN_4
PN_0:           DB "LISBON "
PN_1:           DB "VENICE "
PN_2:           DB "CAIRO  "
PN_3:           DB "CALICUT"
PN_4:           DB "MALACCA"
PN_SEA:         DB "AT SEA "

GOOD_NAMES:     DW GN_0, GN_1, GN_2
GN_0:           DB "SILK "
GN_1:           DB "SPICE"
GN_2:           DB "ORE  "
STR_ATSEA:      DB "--- "

STR_R17_STATIC: DB "SAIL 86 LISBON  DUC:0300G HOLD:00/20                    ", 0
STR_R18_STATIC: DB "CARGO : SILK  QTY:00 PRC:120G                           ", 0
TPL_R17_DYN:    DB "LISBON  DUC:0300G HOLD:00/20    ", 0
TPL_R18_DYN:    DB "SILK  QTY:00 PRC:120G           ", 0
STR_CTRL:       DB "ARROWS:SAIL  [Z]:BUY/CANNON  [X]:GOOD  [C]:SELL ALL  [R]", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "SAIL BETWEEN 5 PORTS! BUY LOW, SELL HIGH TO 2000 DUCATS!", 0
M_1:            DB "DOCKED IN PORT!! [X]SELECT GOOD  [Z]BUY  [C]SELL ALL!   ", 0
M_2:            DB "CARGO LOADED!! SAIL TO A HIGH-DEMAND PORT TO SELL!      ", 0
M_3:            DB "CARGO SOLD FOR BIG PROFIT!! GOAL: 2000 DUCATS!          ", 0
M_4:            DB "CANNON BROADSIDE!! PIRATE GALLEON REPULSED (+80 DUCATS)!", 0
M_5:            DB "NOT ENOUGH DUCATS!! SAIL & SELL YOUR CARGO FIRST!       ", 0
M_6:            DB "2000+ DUCATS!! GRAND ADMIRAL VICTORY!! [R] NEW VOYAGE!  ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave10_assets/trd_pgt.bin"
DATA_PCT:
    INCBIN "build/wave10_assets/trd_pct.bin"
DATA_PGT2:
    INCBIN "build/wave10_assets/trd_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave10_assets/trd_pct2.bin"
DATA_SGT:
    INCBIN "build/wave10_assets/trd_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave10_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave10_assets/font4x8_r.bin"
DATA_SEA:
    INCBIN "build/wave10_assets/trd_sea.bin"
"""


def build_trading():
    src = make_trading_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_trading.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_trading.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_trading.rom (AGE OF SAIL 86 — ROM #110): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_trading()
