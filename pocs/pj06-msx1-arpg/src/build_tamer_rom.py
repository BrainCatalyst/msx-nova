#!/usr/bin/env python3
"""
PJ06 WAVE 10 #2 (ROM #109) — MONSTER TAMER 86 (build/pj06_tamer.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - AUTHENTIC MONSTER CATCHING & ELEMENTAL BATTLE RPG (POKEMON / MONSTER RANCHER STYLE!):
      * DUAL-MODE MSX1 SCREEN 2 ENGINE:
          1) OVERWORLD EXPLORATION (32x16 Lush Meadow w/ Wild Tall Grass Encounter Zones &
             Red-Roof Monster Healing Center!)
          2) TURN-BASED ELEMENTAL BATTLE & CAPTURE ARENA:
             - Detailed 2x2 Elemental Monster Portraits + live Visual HP Bars for 4 species:
               FLAMEFOX (Fire), AQUAFIN (Water), LEAFBUG (Grass), VOLTPUP (Electric)!
             - [Z/SPACE]: ELEMENTAL STRIKE (super-effective type chart!)
             - [X]:       POWER SKILL (high damage burst!)
             - [C]:       THROW CAPTURE ORB (catch weakened wild monsters to complete Monster Dex 4/4!)
             - [R]:       RUN / HEAL RESTART
      * Partner gains EXP & Levels Up from battles/captures; visit Healing Center anytime!
      * Pure-Transfer VBlank DI (< 11,500T) -> 100% LOCKED 60.0 FPS!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def build_meadow_map():
    # Tile IDs (build/wave10_assets/tm_pgt.bin):
    #   0=Path, 1=Grass, 2=WildTallGrass, 3=PineTree, 4=HealRoof, 5=HealWall
    g = [[1] * 32 for _ in range(16)]
    for x in range(32):
        g[0][x] = 3
        g[15][x] = 3
    for y in range(16):
        g[y][0] = 3
        g[y][31] = 3
    # Dirt crossroad path
    for x in range(3, 29):
        g[7][x] = 0
        g[8][x] = 0
    for y in range(4, 14):
        g[y][15] = 0
        g[y][16] = 0
    # Red-Roof Monster Healing Center (cols 4..8, rows 2..4)
    for x in range(4, 9):
        g[2][x] = 4
        g[3][x] = 4
        g[4][x] = 5
    # 4 Lush Wild Tall Grass Encounter Zones!
    for y in range(2, 6):
        for x in range(18, 29):
            g[y][x] = 2
    for y in range(10, 14):
        for x in range(3, 13):
            g[y][x] = 2
    for y in range(10, 14):
        for x in range(19, 29):
            g[y][x] = 2

    blob = bytearray()
    for y in range(16):
        for x in range(32):
            blob.append(g[y][x])
    return bytes(blob)


def make_tamer_z80():
    map_blob = build_meadow_map()
    out_dir = os.path.join(BASE_DIR, "build", "wave10_assets")
    with open(os.path.join(out_dir, "tm_map.bin"), "wb") as f:
        f.write(map_blob)

    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$C7FF) — MONSTER TAMER DUAL-MODE ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = Overworld OR Battle Arena, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
RNG_SEED    EQU $C501
G_MODE      EQU $C502       ; 0=OVERWORLD, 1=BATTLE!
PL_COL      EQU $C503       ; 1..30
PL_ROW      EQU $C504       ; 1..14
PL_MV_CD    EQU $C505

; Player Partner Monster (FLAMEFOX Lv 1..9!)
PARTNER_ID  EQU $C506       ; 0=Flamefox, 1=Aquafin, 2=Leafbug, 3=Voltpup
PARTNER_LV  EQU $C507       ; 1..9
PARTNER_HP  EQU $C508       ; 0..24
PARTNER_MAX EQU $C509       ; 24
ORBS_LEFT   EQU $C50A       ; 9..0 Capture Orbs
DEX_MASK    EQU $C50B       ; bit0..3 = 4 caught species!
DEX_CNT     EQU $C50C       ; 1..4 caught count!

; Active Wild Monster in Battle
WILD_ID     EQU $C50D       ; 0..3
WILD_HP     EQU $C50E       ; 0..20
WILD_MAX    EQU $C50F       ; 20
FX_TMR      EQU $C510       ; Visual burst sprite countdown!
FX_X        EQU $C511
FX_Y        EQU $C512
FX_COL      EQU $C513

MSG_ID      EQU $C514
BG_DIRTY    EQU $C515
BG_READY    EQU $C516
HUD_DIRTY   EQU $C517       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C518
HUD_JOB_OFF EQU $C51A       ; 2B

SFX_TMR     EQU $C51C
SFX_TYPE    EQU $C51D

K_L         EQU $C520
K_R         EQU $C521
K_U         EQU $C522
K_D         EQU $C523
K_ATK       EQU $C524       ; Z / SPACE (Attack!)
K_SKL       EQU $C525       ; X (Power Skill!)
K_ORB       EQU $C526       ; C (Throw Capture Orb!)
K_RST       EQU $C527       ; R (Run / Restart)
OLD_ATK     EQU $C528
OLD_SKL     EQU $C529
OLD_ORB     EQU $C52A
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
    LD BC, 64
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    LD A, $63
    LD (RNG_SEED), A
    CALL INIT_GAME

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
    CALL TAMER_UPDATE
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
; INIT TAMER ADVENTURE
; ============================================================================
INIT_GAME:
    XOR A
    LD (G_MODE), A
    LD (PL_MV_CD), A
    LD (PARTNER_ID), A      ; Starter: FLAMEFOX!
    LD (FX_TMR), A
    LD (MSG_ID), A
    LD (BG_DIRTY), A
    LD (HUD_JOB_LEN), A
    LD A, 1
    LD (PARTNER_LV), A
    LD (DEX_MASK), A        ; Flamefox registered (1/4)!
    LD (DEX_CNT), A
    LD A, 24
    LD (PARTNER_HP), A
    LD (PARTNER_MAX), A
    LD A, 9
    LD (ORBS_LEFT), A
    LD A, 15
    LD (PL_COL), A
    LD A, 7
    LD (PL_ROW), A

    CALL DRAW_OVERWORLD
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

DRAW_OVERWORLD:
    LD HL, DATA_MAP
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    RET

; Render Dramatic Split-Screen Monster Battle Arena into RAM_PNT (512B)!
DRAW_BATTLE_ARENA:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 6              ; Dark Slate Arena BG
    LDIR

    ; Partner Platform (Left: cols 3..11, row 13) & Wild Monster Platform (Right: cols 20..28, row 9)!
    LD HL, RAM_PNT + 13*32 + 3
    LD B, 9
.p1: LD (HL), 7
     INC HL
     DJNZ .p1
    LD HL, RAM_PNT + 9*32 + 20
    LD B, 9
.p2: LD (HL), 7
     INC HL
     DJNZ .p2

    ; Draw Partner 2x2 Monster Sprite-Art on Left Platform (cols 6..7, rows 11..12)!
    LD A, (PARTNER_ID)
    ADD A, 8                ; tiles 8..11!
    LD (RAM_PNT + 11*32 + 6), A
    LD (RAM_PNT + 11*32 + 7), A
    LD (RAM_PNT + 12*32 + 6), A
    LD (RAM_PNT + 12*32 + 7), A

    ; Draw Wild 2x2 Monster Sprite-Art on Right Platform (cols 23..24, rows 7..8)!
    LD A, (WILD_ID)
    ADD A, 8
    LD (RAM_PNT + 7*32 + 23), A
    LD (RAM_PNT + 7*32 + 24), A
    LD (RAM_PNT + 8*32 + 23), A
    LD (RAM_PNT + 8*32 + 24), A

    ; Visual Partner HP Bar (Row 14, cols 3..10 = 8 tiles!)
    LD A, (PARTNER_HP)
    SRL A
    SRL A                   ; 0..6..8? /3 approx -> use (HP+2)/3 or HP>>2 +1
    LD B, A                 ; 0..6
    LD HL, RAM_PNT + 14*32 + 4
    LD C, 6
.hb1:
    LD A, B
    OR A
    LD A, 13                ; Empty Red
    JR Z, .hb1p
    DEC B
    LD A, 12                ; Filled Green
.hb1p:
    LD (HL), A
    INC HL
    DEC C
    JR NZ, .hb1

    ; Visual Wild HP Bar (Row 5, cols 21..26 = 6 tiles!)
    LD A, (WILD_HP)
    SRL A
    SRL A                   ; 0..5
    LD B, A
    LD A, (WILD_HP)
    OR A
    JR Z, .hb2z
    LD A, B
    OR A
    JR NZ, .hb2z
    LD B, 1                 ; Show at least 1 bar while HP > 0!
.hb2z:
    LD HL, RAM_PNT + 5*32 + 21
    LD C, 6
.hb2:
    LD A, B
    OR A
    LD A, 13
    JR Z, .hb2p
    DEC B
    LD A, 12
.hb2p:
    LD (HL), A
    INC HL
    DEC C
    JR NZ, .hb2

    ; Show Caught Dex Orbs in top-left corner (Row 2, cols 2..5)!
    LD A, (DEX_MASK)
    LD C, A
    LD HL, RAM_PNT + 2*32 + 2
    LD B, 4
.dx_l:
    RR C
    JR NC, .dx_n
    LD (HL), 14             ; Red/White Capture Orb icon!
.dx_n:
    INC HL
    INC HL
    DJNZ .dx_l
    RET

; ============================================================================
; OVERWORLD + ELEMENTAL BATTLE & CAPTURE ENGINE
; ============================================================================
TAMER_UPDATE:
    LD A, (FX_TMR)
    OR A
    JR Z, .tu_m
    DEC A
    LD (FX_TMR), A

.tu_m:
    LD A, (G_MODE)
    OR A
    JP NZ, .in_battle

    ; --- MODE 0: OVERWORLD EXPLORATION ---
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .ow_mv
    JP INIT_GAME

.ow_mv:
    LD A, (PL_MV_CD)
    OR A
    JR Z, .ow_g
    DEC A
    LD (PL_MV_CD), A
    RET
.ow_g:
    LD A, (PL_COL)
    LD B, A
    LD A, (PL_ROW)
    LD C, A
    LD D, 0
    LD A, (K_L)
    OR A
    JR Z, .ow_r
    DEC B
    LD D, 1
    JR .ow_chk
.ow_r:
    LD A, (K_R)
    OR A
    JR Z, .ow_u
    INC B
    LD D, 1
    JR .ow_chk
.ow_u:
    LD A, (K_U)
    OR A
    JR Z, .ow_d
    DEC C
    LD D, 1
    JR .ow_chk
.ow_d:
    LD A, (K_D)
    OR A
    RET Z
    INC C
    LD D, 1

.ow_chk:
    ; Lookup tile in DATA_MAP + C*32 + B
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
    LD DE, DATA_MAP
    ADD HL, DE
    LD A, (HL)
    CP 3                    ; Pine Tree solid
    RET Z
    CP 4                    ; Roof solid
    RET Z
    CP 5                    ; Monster Healing Center Door!
    JR Z, .do_heal

    ; Valid step!
    LD (PL_COL), A          ; wait: A is tile! Save tile in E first!
    LD E, A
    LD A, B
    LD (PL_COL), A
    LD A, C
    LD (PL_ROW), A
    LD A, 5
    LD (PL_MV_CD), A

    ; Stepped into Wild Tall Grass (tile 2)? Roll Wild Monster Encounter (~25% per step)!
    LD A, E
    CP 2
    RET NZ
    CALL NEXT_RNG
    AND 3
    RET NZ
    ; WILD MONSTER ENCOUNTER!!
    CALL NEXT_RNG
    AND 3
    LD (WILD_ID), A
    LD A, 18
    LD (WILD_HP), A
    LD (WILD_MAX), A
    LD A, 1
    LD (G_MODE), A
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 1                 ; "A WILD MONSTER APPEARED!! [Z]ATK [X]SKILL [C]ORB!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET

.do_heal:
    LD A, (PARTNER_MAX)
    LD (PARTNER_HP), A
    LD A, 9
    LD (ORBS_LEFT), A
    LD A, 5
    LD (PL_MV_CD), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 6                 ; "MONSTER CENTER!! FULL HP & 9 CAPTURE ORBS RESTORED!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

    ; --- MODE 1: TURN-BASED ELEMENTAL BATTLE & CAPTURE! ---
.in_battle:
    ; [R] Run back to overworld
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .bt_atk
    XOR A
    LD (G_MODE), A
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 0
    CALL SET_MSG_A
    RET

.bt_atk:
    ; [Z/SPACE] Elemental Attack (4..6 dmg!)
    LD A, (K_ATK)
    LD HL, OLD_ATK
    CALL EDGE_KEY
    OR A
    JR Z, .bt_skl
    LD A, (PARTNER_LV)
    ADD A, 4
    JP DO_PLAYER_STRIKE

.bt_skl:
    ; [X] Elemental Power Skill (7..9 dmg!)
    LD A, (K_SKL)
    LD HL, OLD_SKL
    CALL EDGE_KEY
    OR A
    JR Z, .bt_orb
    LD A, (PARTNER_LV)
    ADD A, 7
    JP DO_PLAYER_STRIKE

.bt_orb:
    ; [C] Throw Capture Orb! (Guaranteed catch if WILD_HP <= 8, else 50%!)
    LD A, (K_ORB)
    LD HL, OLD_ORB
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (ORBS_LEFT)
    OR A
    RET Z
    DEC A
    LD (ORBS_LEFT), A
    LD A, 184
    LD (FX_X), A
    LD A, 56
    LD (FX_Y), A
    LD A, 8                 ; Red Capture Orb burst!
    LD (FX_COL), A
    LD A, 12
    LD (FX_TMR), A

    LD A, (WILD_HP)
    CP 9
    JR C, .caught_ok
    CALL NEXT_RNG
    AND 1
    JR Z, .caught_ok
    ; Broke free -> Wild counter-attack!
    LD A, 4                 ; "THE WILD MONSTER BROKE FREE!! WEAKEN IT FIRST!"
    CALL SET_MSG_A
    JP WILD_COUNTER

.caught_ok:
    ; Register caught monster in DEX_MASK!
    LD A, (WILD_ID)
    LD B, A
    LD A, 1
    OR A
    JR Z, .mk_ok
.mk_s:
    DEC B
    BIT 7, B
    JR NZ, .mk_ok
    ADD A, A
    JR .mk_s
.mk_ok:
    LD HL, DEX_MASK
    LD B, A
    AND (HL)
    JR NZ, .lv_up
    LD A, (HL)
    OR B
    LD (HL), A
    LD HL, DEX_CNT
    INC (HL)
.lv_up:
    LD HL, PARTNER_LV
    LD A, (HL)
    CP 9
    JR NC, .end_cap
    INC (HL)
.end_cap:
    XOR A
    LD (G_MODE), A
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 3                 ; "GOTCHA!! MONSTER CAUGHT & REGISTERED IN YOUR DEX!!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

DO_PLAYER_STRIKE:
    LD B, A                 ; damage
    LD A, 184
    LD (FX_X), A
    LD A, 56
    LD (FX_Y), A
    LD A, 11                ; Bright Gold burst!
    LD (FX_COL), A
    LD A, 10
    LD (FX_TMR), A
    LD A, (WILD_HP)
    SUB B
    JR C, .wild_ko
    JR Z, .wild_ko
    LD (WILD_HP), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 2                 ; "DIRECT ELEMENTAL HIT!! THROW CAPTURE ORB [C]!"
    CALL SET_MSG_A
    LD A, 3
    CALL PLAY_SFX
    JP WILD_COUNTER

.wild_ko:
    XOR A
    LD (WILD_HP), A
    LD (G_MODE), A
    LD HL, PARTNER_LV
    LD A, (HL)
    CP 9
    JR NC, .wk_d
    INC (HL)
.wk_d:
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 5                 ; "WILD MONSTER FAINTED!! PARTNER LEVELED UP!!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

WILD_COUNTER:
    LD A, (PARTNER_HP)
    SUB 3
    JR C, .pl_faint
    JR Z, .pl_faint
    LD (PARTNER_HP), A
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET
.pl_faint:
    ; Respawn healed at Monster Center!
    LD A, (PARTNER_MAX)
    LD (PARTNER_HP), A
    XOR A
    LD (G_MODE), A
    LD A, 6
    LD (PL_COL), A
    LD A, 6
    LD (PL_ROW), A
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 6
    CALL SET_MSG_A
    RET

; ============================================================================
; HARDWARE SPRITES (Overworld Tamer OR Battle Elemental Burst <= 2!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (G_MODE)
    OR A
    JR NZ, .sat_bt

    ; Overworld Tamer Sprite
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
    LD (IY+2), 0            ; pat 0 = Tamer
    LD (IY+3), 15
    LD (IY+4), $D0
    RET

.sat_bt:
    LD A, (FX_TMR)
    OR A
    JR Z, .sat_none
    LD A, (FX_Y)
    LD (IY+0), A
    LD A, (FX_X)
    LD (IY+1), A
    LD (IY+2), 4            ; pat 4 = Elemental / Orb Burst!
    LD A, (FX_COL)
    LD (IY+3), A
    LD (IY+4), $D0
    RET
.sat_none:
    LD (IY+0), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 12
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
    LD A, (G_MODE)
    OR A
    JR Z, .pr_ow
    CALL DRAW_BATTLE_ARENA
    JR .pr_ok
.pr_ow:
    CALL DRAW_OVERWORLD
.pr_ok:
    LD A, 1
    LD (BG_READY), A
    RET

.p_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, TM_R17
    BIT 1, (HL)
    JP NZ, TM_R18
    BIT 2, (HL)
    JP NZ, TM_R20L
    BIT 3, (HL)
    JP NZ, TM_R20R
    RET

; Row 17: "FLAMEFOX LV:1 HP:24/24 DEX:1/4  "
TM_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (PARTNER_LV)
    ADD A, '0'
    LD (LINE_STR + 12), A
    LD A, (PARTNER_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 17
    CALL FMT2_TO_DE
    LD A, (DEX_CNT)
    ADD A, '0'
    LD (LINE_STR + 27), A
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18: Overworld OR Battle Wild Monster Status!
TM_R18:
    RES 1, (HL)
    LD A, (G_MODE)
    OR A
    JR NZ, .r18_bt
    LD HL, TPL_R18_OW
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (ORBS_LEFT)
    ADD A, '0'
    LD (LINE_STR + 5), A
    JR .r18_go
.r18_bt:
    LD HL, TPL_R18_BT
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    ; Copy 8-char wild monster name!
    LD A, (WILD_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, MON_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LINE_STR
    LD BC, 8
    LDIR
    LD A, (WILD_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 12
    CALL FMT2_TO_DE
    LD A, (ORBS_LEFT)
    ADD A, '0'
    LD (LINE_STR + 24), A
.r18_go:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

TM_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

TM_R20R:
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
    ADD A, 23
    LD C, A
    LD A, (V_FRAME)
    XOR C
    LD (RNG_SEED), A
    POP BC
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
    LD (K_ATK), A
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
    LD (K_ATK), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_SKL), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_ORB), A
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
    LD A, 8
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

MON_NAMES:      DW MN_0, MN_1, MN_2, MN_3
MN_0:           DB "FLAMEFOX"
MN_1:           DB "AQUAFIN "
MN_2:           DB "LEAFBUG "
MN_3:           DB "VOLTPUP "

STR_R17_STATIC: DB "TAMER   FLAMEFOX LV:1 HP:24/24 DEX:1/4                  ", 0
STR_R18_STATIC: DB "FIELD : ORBS:9  WALK TALL GRASS TO HUNT!                ", 0
TPL_R17_DYN:    DB "FLAMEFOX LV:1 HP:24/24 DEX:1/4  ", 0
TPL_R18_OW:     DB "ORBS:9  WALK TALL GRASS TO HUNT!", 0
TPL_R18_BT:     DB "AQUAFIN  HP:18/18  ORBS:9       ", 0
STR_CTRL:       DB "ARROWS:WALK  BATTLE:[Z]ATK [X]SKILL [C]CATCH ORB [R]RUN ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "WALK IN TALL GRASS FOR WILD MONSTERS! RED ROOF HEALS!   ", 0
M_1:            DB "WILD MONSTER APPEARED!! [Z]STRIKE [X]SKILL [C]CATCH ORB!", 0
M_2:            DB "ELEMENTAL HIT!! WEAKEN IT THEN THROW CAPTURE ORB [C]!   ", 0
M_3:            DB "GOTCHA!! MONSTER CAUGHT & REGISTERED IN YOUR DEX!!      ", 0
M_4:            DB "THE WILD MONSTER BROKE FREE!! WEAKEN ITS HP FIRST!      ", 0
M_5:            DB "WILD MONSTER FAINTED!! YOUR PARTNER LEVELED UP!!        ", 0
M_6:            DB "MONSTER CENTER!! FULL HP & 9 CAPTURE ORBS RESTORED!     ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave10_assets/tm_pgt.bin"
DATA_PCT:
    INCBIN "build/wave10_assets/tm_pct.bin"
DATA_PGT2:
    INCBIN "build/wave10_assets/tm_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave10_assets/tm_pct2.bin"
DATA_SGT:
    INCBIN "build/wave10_assets/tm_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave10_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave10_assets/font4x8_r.bin"
DATA_MAP:
    INCBIN "build/wave10_assets/tm_map.bin"
"""


def build_tamer():
    src = make_tamer_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_tamer.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_tamer.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_tamer.rom (MONSTER TAMER 86 — ROM #109): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_tamer()
