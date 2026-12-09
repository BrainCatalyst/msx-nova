#!/usr/bin/env python3
"""
PJ06 NOVA CHRONICLE — Classic Hybrid RPG PoC (build/pj06_rpg_classic.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, C-BIOS & Real Hardware Compatible, 0 Color Clash)

Seamless 3-Scene Hybrid Classic RPG inside ONE Unified 3-Window + Minimap Shell:
  1) 2D CASTLE TOWN (SOLIS TOWN, 16x12 @ 8x8px): The King (Quest & Ending), Inn (Full Heal),
     Armory (Steel Sword / Knight Shield / Potions), Elder (Hints), South Gate to Overworld.
  2) 2D OVERWORLD (VALE OF NOVA, 16x12 @ 8x8px): Plains, Emerald Forests, Mountains, River & Bridges,
     Solis Town, Emerald Healing Shrine, Field Gold Chest, Eclipse Crypt Entrance, Field Battles.
  3) FIRST-PERSON 3D DUNGEON (ECLIPSE CRYPT B1F & B2F): Unified 7-Course Stone Masonry + [V] Live
     Wireframe Toggle, Fog-of-War Auto-Map, Wooden & Locked Iron Doors, Iron Key, Dark Knight Boss,
     and the Solar Seal Relic to return to the King!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler


def make_y_tables_asm():
    lines = ["Y_TO_PGT_TBL:"]
    words = []
    for y in range(112):
        row = y >> 3
        ly = y & 7
        addr = (0xC000 + row * 128 + ly) if row < 7 else (0xC380 + (row - 7) * 128 + ly)
        words.append(f"${addr:04X}")
    for i in range(0, 112, 8):
        lines.append("    DW " + ", ".join(words[i:i + 8]))
    return "\n".join(lines)


def make_rpg_z80():
    y_tbl_asm = make_y_tables_asm()
    return f"""; PJ06 NOVA CHRONICLE — 2D Overworld + 2D Town + First-Person 3D Dungeon Classic RPG
; MSX1 SCREEN 2 (256x192, 32KB Flat ROM, Monotone + 3 Restrained Accents)

; --- MSX1 BIOS ---
ENASLT      EQU $0024
CHGMOD      EQU $005F
GTSTCK      EQU $00D5
GTTRIG      EQU $00D8
RSLREG      EQU $0138
SNSMAT      EQU $0141
EXPTBL      EQU $FCC1
SLTTBL      EQU $FCC5

; --- Hardware Ports ---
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

; --- RAM Map ($C000-$E4FF, SP=$F380) ---
RAM_VIEW_B0 EQU $C000       ; 896B (3D Viewport / Battle Bitmap Top Half, tiles 16..127)
RAM_VIEW_B1 EQU $C380       ; 896B (Bottom Half)
RAM_VCL_B0  EQU $C700       ; 896B (PCT Top Half, exact +$0700)
RAM_VCL_B1  EQU $CA80       ; 896B (PCT Bottom Half, exact +$0700)
RAM_INFO_B0 EQU $CE00       ; 896B (Right-Top Minimap + Compass, tiles 128..239)
RAM_INFO_B1 EQU $D180       ; 896B (Right-Bottom Hero Info Window)
RAM_MSG_PGT EQU $D500       ; 2048B (Bottom Bank-2 Message Window, tiles 0..255)
RAM_PNT_BUF EQU $DD00       ; 768B (Full 32x24 PNT Mirror)
RAM_MAPS    EQU $E000       ; 768B (4 x 192B live maps: 0=Overworld, 1=Town, 2=B1F, 3=B2F)
LOG_BUF_0   EQU $E300       ; 60B
LOG_BUF_1   EQU $E33C       ; 60B
LOG_BUF_2   EQU $E378       ; 60B
LOG_BUF_3   EQU $E3B4       ; 60B

; --- Variables ($E400-$E4FF) ---
V_FRAME     EQU $E400
V_RNG       EQU $E402       ; 2B
V_KEY_L     EQU $E404
V_KEY_R     EQU $E405
V_KEY_U     EQU $E406
V_KEY_D     EQU $E407
V_KEY_A     EQU $E408       ; Z / SPACE
V_KEY_B     EQU $E409       ; X
V_KEY_C     EQU $E40A       ; C (Potion)
V_KEY_V     EQU $E40B       ; V (3D STONE <-> WIRE)
V_KEY_M     EQU $E40C       ; M (BGM)
V_KEY_ESC   EQU $E40D       ; ESC (New Game)

V_OLD_L     EQU $E410
V_OLD_R     EQU $E411
V_OLD_U     EQU $E412
V_OLD_D     EQU $E413
V_OLD_A     EQU $E414
V_OLD_B     EQU $E415
V_OLD_C     EQU $E416
V_OLD_V     EQU $E417
V_OLD_M     EQU $E418
V_OLD_ESC   EQU $E419

G_SCENE     EQU $E420       ; 0=2D OVERWORLD, 1=2D TOWN, 2=3D DUNGEON
G_MAP       EQU $E421       ; 0=OVERWORLD, 1=TOWN, 2=CRYPT B1F, 3=CRYPT B2F
G_MODE      EQU $E422       ; 0=EXPLORE, 1=BATTLE, 2=VICTORY, 3=GAMEOVER
G_VIEW      EQU $E423       ; 0=STONE, 1=WIRE (3D dungeon view style)
PL_X        EQU $E424       ; 0..15
PL_Y        EQU $E425       ; 0..11
PL_DIR      EQU $E426       ; 0=N, 1=E, 2=S, 3=W
PL_LV       EQU $E427
PL_HP       EQU $E428
PL_MHP      EQU $E429
PL_ATK      EQU $E42A
PL_DEF      EQU $E42B
PL_EXP      EQU $E42C       ; 2B
PL_NEXT     EQU $E42E       ; 2B
PL_GOLD     EQU $E430       ; 2B
PL_POT      EQU $E432
PL_KEY      EQU $E433
PL_RELIC    EQU $E434       ; 1 = Solar Seal claimed!
SHOP_TIER   EQU $E435       ; 0=Sword(30G), 1=Shield(50G), 2+=Potion(20G)
PL_GUARD    EQU $E436
PL_STEPS    EQU $E437
SHRINE_GIFT EQU $E438       ; 1 = Overworld shrine free potion already granted

EN_ID       EQU $E43A
EN_HP       EQU $E43B
EN_MHP      EQU $E43C
EN_ATK      EQU $E43D
EN_DEF      EQU $E43E
EN_EXP      EQU $E43F
EN_GOLD     EQU $E440
EN_IS_BOSS  EQU $E441
EN_FLASH    EQU $E442

G_BGM_ON    EQU $E444
G_PNT_DRT   EQU $E445       ; 1=rebuild & upload PNT
G_VIEW_DRT  EQU $E446       ; 1=redraw 128x112 3D/Battle bitmap & upload
G_INFO_DRT  EQU $E447       ; 1=redraw Right Pane (Minimap + Hero Info) & upload
SFX_TMR     EQU $E448
SFX_TYPE    EQU $E449
BGM_TMR     EQU $E44A
BGM_STEP    EQU $E44B

TW_ACTIVE   EQU $E44C
TW_IDX      EQU $E44D
TW_X        EQU $E44E
TW_Y        EQU $E44F
TW_TMR      EQU $E450

; Scratchpad ($E460..$E4AF)
TMP_0       EQU $E460
TMP_1       EQU $E461
TMP_2       EQU $E462
TMP_3       EQU $E463
TMP_4       EQU $E464
TMP_5       EQU $E465
FW_COL      EQU $E468
FW_NCOL     EQU $E469
FW_YT       EQU $E46A
FW_H        EQU $E46B
FW_DEPTH    EQU $E46C
FW_COLOR    EQU $E46D
FW_Y        EQU $E46E
FW_ROWIDX   EQU $E46F
PT_COL      EQU $E470
PT_NCOL     EQU $E471
PT_Y        EQU $E472
PT_H        EQU $E473
PT_COLOR    EQU $E474
PT_PTR      EQU $E476       ; 2B
NUM_STR     EQU $E480       ; 16B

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
    LD B, $E0               ; SCREEN 2, Display ON, 8x8 Hardware Sprites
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

    ; Load Frame tiles 0..15 (128B) into Bank 0 & Bank 1
    LD HL, DATA_FRAME_PGT
    LD DE, VRAM_PGT0
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_FRAME_PGT
    LD DE, VRAM_PGT1
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_FRAME_PCT
    LD DE, VRAM_PCT0
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_FRAME_PCT
    LD DE, VRAM_PCT1
    LD BC, 128
    CALL VDP_LDIRVM

    ; Load 2D Overworld + Town Tiles 240..255 (128B) into BOTH Bank 0 & Bank 1 (+$0780)!
    LD HL, DATA_TILES2D_PGT
    LD DE, VRAM_PGT0 + $0780
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_TILES2D_PGT
    LD DE, VRAM_PGT1 + $0780
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_TILES2D_PCT
    LD DE, VRAM_PCT0 + $0780
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_TILES2D_PCT
    LD DE, VRAM_PCT1 + $0780
    LD BC, 128
    CALL VDP_LDIRVM

    ; Load 16 8x8 Hardware Sprites (128B -> VRAM_SGT)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL INIT_INFO_COLORS
    CALL INIT_MSG_WINDOW
    CALL NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT_ALL

    ; Battle hit-flash countdown
    LD A, (EN_FLASH)
    OR A
    JR Z, .no_fl
    DEC A
    LD (EN_FLASH), A
    JR NZ, .no_fl
    LD A, 1
    LD (G_VIEW_DRT), A
.no_fl:

    ; Rebuild & upload PNT whenever scene/2D map changes
    LD A, (G_PNT_DRT)
    OR A
    JR Z, .no_pnt
    XOR A
    LD (G_PNT_DRT), A
    CALL BUILD_SCENE_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.no_pnt:

    ; Redraw 128x112 3D / Battle bitmap on demand
    LD A, (G_VIEW_DRT)
    OR A
    JR Z, .no_vw
    XOR A
    LD (G_VIEW_DRT), A
    CALL RENDER_VIEWPORT_BMP
    CALL UPLOAD_3D_VIEW
.no_vw:

    ; Redraw Right Pane (Minimap + Hero Info) on demand
    LD A, (G_INFO_DRT)
    OR A
    JR Z, .no_inf
    XOR A
    LD (G_INFO_DRT), A
    CALL INFO_DRAW_ALL
.no_inf:

    CALL MSG_TICK
    CALL READ_INPUTS

    ; Global [V] Toggle STONE <-> WIREFRAME (active in 3D Dungeon!)
    LD A, (V_KEY_V)
    LD HL, V_OLD_V
    CALL EDGE_KEY
    OR A
    JR Z, .chk_m
    LD A, (G_VIEW)
    XOR 1
    LD (G_VIEW), A
    LD A, 1
    LD (G_INFO_DRT), A
    LD A, (G_SCENE)
    CP 2
    JR NZ, .v_snd
    LD A, 1
    LD (G_VIEW_DRT), A
.v_snd:
    LD A, 1
    CALL PLAY_SFX
    LD A, (G_VIEW)
    OR A
    LD HL, MSG_VIEW_STN
    JR Z, .v_p
    LD HL, MSG_VIEW_WIR
.v_p:
    CALL MSG_PUSH

.chk_m:
    LD A, (V_KEY_M)
    LD HL, V_OLD_M
    CALL EDGE_KEY
    OR A
    JR Z, .chk_esc
    LD A, (G_BGM_ON)
    XOR 1
    LD (G_BGM_ON), A
    LD A, 1
    LD (G_INFO_DRT), A
    CALL PLAY_SFX
    LD A, (G_BGM_ON)
    OR A
    LD HL, MSG_BGM_ON
    JR NZ, .m_p
    LD HL, MSG_BGM_OFF
.m_p:
    CALL MSG_PUSH

.chk_esc:
    LD A, (V_KEY_ESC)
    LD HL, V_OLD_ESC
    CALL EDGE_KEY
    OR A
    JR Z, .disp_mode
    CALL NEW_GAME
    JR .after_mode

.disp_mode:
    LD A, (G_MODE)
    OR A
    JR Z, .m_exp
    CP 1
    JR Z, .m_bat
    ; Victory / Game Over: [Z/SPACE] starts new adventure
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .after_mode
    CALL NEW_GAME
    JR .after_mode
.m_exp:
    LD A, (G_SCENE)
    CP 2
    JR Z, .m_e3d
    CALL EXPLORE_2D_UPDATE
    JR .after_mode
.m_e3d:
    CALL EXPLORE_3D_UPDATE
    JR .after_mode
.m_bat:
    CALL BATTLE_UPDATE

.after_mode:
    CALL RPG_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; NEW GAME — START IN CASTLE TOWN OF SOLIS!
; ============================================================================
NEW_GAME:
    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $58
    LD (HL), 0
    LDIR
    LD HL, LOG_BUF_0
    LD DE, LOG_BUF_0 + 1
    LD BC, 239
    LD (HL), 0
    LDIR

    ; Copy all 4 pristine 16x12 maps (768B) into RAM_MAPS
    LD HL, DATA_MAPS
    LD DE, RAM_MAPS
    LD BC, 768
    LDIR

    ; Mark Overworld (Map 0) & Solis Town (Map 1) fully visible (bit 7 = 1)
    LD HL, RAM_MAPS
    LD BC, 384
.ng_rev:
    SET 7, (HL)
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .ng_rev

    LD HL, $5A3C
    LD (V_RNG), HL

    LD A, 1
    LD (G_BGM_ON), A
    LD (PL_LV), A
    LD (G_SCENE), A         ; Start in 2D SOLIS TOWN!
    LD (G_MAP), A           ; Map 1 = SOLIS TOWN
    LD A, 24
    LD (PL_HP), A
    LD (PL_MHP), A
    LD A, 6
    LD (PL_ATK), A
    LD A, 2
    LD (PL_DEF), A
    LD HL, 20
    LD (PL_NEXT), HL
    LD HL, 20               ; Starting purse: 20 GOLD
    LD (PL_GOLD), HL
    LD A, 2
    LD (PL_POT), A
    LD A, 7
    LD (PL_X), A
    LD A, 7
    LD (PL_Y), A
    XOR A
    LD (PL_DIR), A          ; Face North toward the King!
    LD (G_MODE), A
    LD (G_VIEW), A          ; Default 3D view = Unified 7-Course STONE!

    CALL UPDATE_HP_COLOR
    CALL UPDATE_KEY_COLOR
    CALL MSG_DRAW_CTRL_2D

    LD HL, MSG_INTRO0
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_INTRO1
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_INTRO2
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_INTRO3
    CALL MSG_PUSH

    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_INFO_DRT), A
    RET

; ============================================================================
; PRNG & MAP ACCESS HELPERS
; ============================================================================
NEXT_RNG:
    LD HL, (V_RNG)
    LD A, H
    RRA
    LD A, L
    RRA
    XOR H
    LD H, A
    LD A, L
    RRA
    LD A, H
    RRA
    XOR L
    LD L, A
    LD (V_RNG), HL
    LD A, L
    RET

; Get pointer HL & raw byte A for (B=x 0..15, C=y 0..11) on current G_MAP (0..3)
GET_CELL_RAW:
    LD A, B
    CP 16
    JR NC, .gcr_oob
    LD A, C
    CP 12
    JR NC, .gcr_oob
    LD A, (G_MAP)
    LD HL, RAM_MAPS
    OR A
    JR Z, .gcr_m0
    LD DE, 192
.gcr_ml:
    ADD HL, DE
    DEC A
    JR NZ, .gcr_ml
.gcr_m0:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR B
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    RET
.gcr_oob:
    LD A, 1
    RET

; Effective cell value (0..15): if bit6 (opened/looted) is set -> 0 in 3D, 1 (PLAINS) in Overworld!
GET_CELL_EFF:
    CALL GET_CELL_RAW
    BIT 6, A
    JR NZ, .gce_op
    AND $0F
    RET
.gce_op:
    LD A, (G_SCENE)
    OR A
    JR Z, .gce_ow
    XOR A
    RET
.gce_ow:
    LD A, 1                 ; Looted field chest becomes PLAINS
    RET

; 3D solidity check: returns A=1 if Wall(1), Door(2), LockedDoor(7); E=tile type
IS_CELL_SOLID:
    CALL GET_CELL_EFF
    LD E, A
    CP 1
    JR Z, .ics_y
    CP 2
    JR Z, .ics_y
    CP 7
    JR Z, .ics_y
    XOR A
    RET
.ics_y:
    LD A, 1
    RET

; Relative coordinate from player (D=fwd, E=right) -> B=x, C=y
REL_TO_MAP:
    LD A, (PL_DIR)
    OR A
    JR Z, .rtm_n
    CP 1
    JR Z, .rtm_e
    CP 2
    JR Z, .rtm_s
    LD A, (PL_X)
    SUB D
    LD B, A
    LD A, (PL_Y)
    SUB E
    LD C, A
    RET
.rtm_n:
    LD A, (PL_X)
    ADD A, E
    LD B, A
    LD A, (PL_Y)
    SUB D
    LD C, A
    RET
.rtm_e:
    LD A, (PL_X)
    ADD A, D
    LD B, A
    LD A, (PL_Y)
    ADD A, E
    LD C, A
    RET
.rtm_s:
    LD A, (PL_X)
    SUB E
    LD B, A
    LD A, (PL_Y)
    ADD A, D
    LD C, A
    RET

MARK_EXPLORED:
    LD A, B
    CP 16
    RET NC
    LD A, C
    CP 12
    RET NC
    CALL GET_CELL_RAW
    SET 7, (HL)
    RET

REVEAL_AROUND_PLAYER:
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL MARK_EXPLORED
    LD A, (PL_X)
    DEC A
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL MARK_EXPLORED
    LD A, (PL_X)
    INC A
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL MARK_EXPLORED
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    DEC A
    LD C, A
    CALL MARK_EXPLORED
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    INC A
    LD C, A
    CALL MARK_EXPLORED
    LD D, 1
    LD E, 0
    CALL REL_TO_MAP
    CALL MARK_EXPLORED
    CALL IS_CELL_SOLID
    OR A
    RET NZ
    LD D, 1
    LD E, $FF
    CALL REL_TO_MAP
    CALL MARK_EXPLORED
    LD D, 1
    LD E, 1
    CALL REL_TO_MAP
    CALL MARK_EXPLORED
    LD D, 2
    LD E, 0
    CALL REL_TO_MAP
    CALL MARK_EXPLORED
    RET

; ============================================================================
; 2D OVERWORLD & TOWN EXPLORATION ENGINE
; ============================================================================
EXPLORE_2D_UPDATE:
    LD A, (V_KEY_C)
    LD HL, V_OLD_C
    CALL EDGE_KEY
    OR A
    JR Z, .e2_u
    CALL DO_USE_POTION
    RET
.e2_u:
    LD A, (V_KEY_U)
    LD HL, V_OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .e2_d
    LD A, 0
    JP TRY_MOVE_2D
.e2_d:
    LD A, (V_KEY_D)
    LD HL, V_OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .e2_l
    LD A, 2
    JP TRY_MOVE_2D
.e2_l:
    LD A, (V_KEY_L)
    LD HL, V_OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .e2_r
    LD A, 3
    JP TRY_MOVE_2D
.e2_r:
    LD A, (V_KEY_R)
    LD HL, V_OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .e2_a
    LD A, 1
    JP TRY_MOVE_2D
.e2_a:
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    ; [Z/SPACE]: Interact with tile directly in front of hero!
    LD D, 1
    LD E, 0
    CALL REL_TO_MAP
    LD A, (G_SCENE)
    OR A
    JR Z, .e2_ow_act
    CALL TOWN_INTERACT_BC
    RET
.e2_ow_act:
    LD HL, MSG_OW_LOOK
    CALL MSG_PUSH
    LD A, 1
    CALL PLAY_SFX
    RET

; Move Hero 1 tile in direction A (0=N, 1=E, 2=S, 3=W) on 2D Overworld or Town
TRY_MOVE_2D:
    LD (PL_DIR), A
    LD D, 1
    LD E, 0
    CALL REL_TO_MAP
    PUSH BC
    CALL GET_CELL_EFF
    POP BC

    LD D, A                 ; D = target tile value
    LD A, (G_SCENE)
    OR A
    JP NZ, .mv_town

    ; --- OVERWORLD MOVEMENT ---
    LD A, D
    CP 4                    ; MOUNTAIN
    JP Z, .mv_blk
    CP 5                    ; WATER
    JP Z, .mv_blk
    ; Walkable! Update position
    LD A, B
    LD (PL_X), A
    LD A, C
    LD (PL_Y), A
    LD A, 1
    LD (G_INFO_DRT), A
    LD A, 6
    CALL PLAY_SFX

    ; Check Overworld landmarks!
    LD A, D
    CP 7                    ; SOLIS TOWN -> Enter Town!
    JP Z, ENTER_TOWN_SCENE
    CP 8                    ; ECLIPSE CRYPT -> Enter First-Person 3D Dungeon!
    JP Z, ENTER_CRYPT_B1F
    CP 9                    ; EMERALD FIELD SHRINE!
    JR Z, .ow_shrine
    CP 10                   ; FIELD TREASURE CHEST!
    JR Z, .ow_chest

    ; Random Overworld encounters on Plains(1) or Forest(3) (Roads/Bridges are safe!)
    CP 1
    JR Z, .ow_enc
    CP 3
    JR Z, .ow_enc
    RET
.ow_enc:
    LD (TMP_0), A           ; remember terrain (1=plains, 3=forest)
    LD HL, PL_STEPS
    INC (HL)
    LD A, (HL)
    CP 5
    RET C
    CALL NEXT_RNG
    AND 7
    CP 2
    RET NC
    XOR A
    LD (PL_STEPS), A
    CALL START_OVERWORLD_BATTLE
    RET

.ow_shrine:
    LD A, (PL_MHP)
    LD (PL_HP), A
    CALL UPDATE_HP_COLOR
    LD A, (SHRINE_GIFT)
    OR A
    JR NZ, .ow_sh2
    LD A, 1
    LD (SHRINE_GIFT), A
    LD HL, PL_POT
    INC (HL)
    LD HL, MSG_OW_SH_GIFT
    JR .ow_sh3
.ow_sh2:
    LD HL, MSG_SHRINE
.ow_sh3:
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_INFO_DRT), A
    RET

.ow_chest:
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL GET_CELL_RAW
    SET 6, (HL)             ; Mark field chest looted
    LD HL, (PL_GOLD)
    LD DE, 40
    ADD HL, DE
    LD (PL_GOLD), HL
    LD HL, MSG_OW_CHEST
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_INFO_DRT), A
    RET

.mv_blk:
    LD A, 5
    CALL PLAY_SFX
    RET

    ; --- TOWN MOVEMENT ---
.mv_town:
    LD A, D
    CP 11                   ; TOWN WALL
    JP Z, .mv_blk
    CP 3                    ; TREE
    JP Z, .mv_blk
    ; Interactive NPCs/Shops: bumping them triggers dialogue directly!
    CP 12                   ; KING
    JP Z, TOWN_TALK_KING
    CP 9                    ; INN
    JP Z, TOWN_VISIT_INN
    CP 10                   ; ARMORY
    JP Z, TOWN_VISIT_ARMORY
    CP 13                   ; ELDER
    JP Z, TOWN_TALK_ELDER
    CP 14                   ; SOUTH GATE -> Exit to 2D Overworld!
    JP Z, EXIT_TOWN_TO_OW

    ; Walkable town road/carpet
    LD A, B
    LD (PL_X), A
    LD A, C
    LD (PL_Y), A
    LD A, 1
    LD (G_INFO_DRT), A
    LD A, 6
    CALL PLAY_SFX
    RET

TOWN_INTERACT_BC:
    CALL GET_CELL_EFF
    CP 12
    JP Z, TOWN_TALK_KING
    CP 9
    JP Z, TOWN_VISIT_INN
    CP 10
    JP Z, TOWN_VISIT_ARMORY
    CP 13
    JP Z, TOWN_TALK_ELDER
    LD HL, MSG_TN_LOOK
    CALL MSG_PUSH
    LD A, 1
    CALL PLAY_SFX
    RET

TOWN_TALK_KING:
    LD A, (PL_RELIC)
    OR A
    JR NZ, .king_win
    LD HL, MSG_KING_Q1
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_KING_Q2
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    RET
.king_win:
    LD A, 2                 ; GRAND VICTORY!
    LD (G_MODE), A
    LD HL, MSG_END0
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_END1
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_END2
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    RET

TOWN_VISIT_INN:
    LD HL, (PL_GOLD)
    LD A, H
    OR A
    JR NZ, .inn_pay
    LD A, L
    CP 10
    JR C, .inn_free
.inn_pay:
    LD DE, 10
    OR A
    SBC HL, DE
    LD (PL_GOLD), HL
    LD HL, MSG_INN_PAY
    JR .inn_heal
.inn_free:
    LD HL, MSG_INN_FREE
.inn_heal:
    CALL MSG_PUSH
    LD A, (PL_MHP)
    LD (PL_HP), A
    CALL UPDATE_HP_COLOR
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_INFO_DRT), A
    RET

TOWN_VISIT_ARMORY:
    LD A, (SHOP_TIER)
    OR A
    JR Z, .sh_t0
    CP 1
    JR Z, .sh_t1
    ; Tier 2+: Healing Potion (20 GOLD)
    LD HL, (PL_GOLD)
    LD DE, 20
    OR A
    SBC HL, DE
    JR C, .sh_poor20
    LD (PL_GOLD), HL
    LD HL, PL_POT
    INC (HL)
    LD HL, MSG_BUY_POT
    JR .sh_ok
.sh_poor20:
    LD HL, MSG_NEED_20
    JR .sh_no

.sh_t0:
    ; Tier 0: Steel Sword +3 ATK (30 GOLD)
    LD HL, (PL_GOLD)
    LD DE, 30
    OR A
    SBC HL, DE
    JR C, .sh_poor30
    LD (PL_GOLD), HL
    LD A, (PL_ATK)
    ADD A, 3
    LD (PL_ATK), A
    LD A, 1
    LD (SHOP_TIER), A
    LD HL, MSG_BUY_SWD
    JR .sh_ok
.sh_poor30:
    LD HL, MSG_NEED_30
    JR .sh_no

.sh_t1:
    ; Tier 1: Knight Shield +3 DEF (50 GOLD)
    LD HL, (PL_GOLD)
    LD DE, 50
    OR A
    SBC HL, DE
    JR C, .sh_poor50
    LD (PL_GOLD), HL
    LD A, (PL_DEF)
    ADD A, 3
    LD (PL_DEF), A
    LD A, 2
    LD (SHOP_TIER), A
    LD HL, MSG_BUY_SHD
    JR .sh_ok
.sh_poor50:
    LD HL, MSG_NEED_50
.sh_no:
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET
.sh_ok:
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_INFO_DRT), A
    RET

TOWN_TALK_ELDER:
    LD A, (PL_RELIC)
    OR A
    JR NZ, .el_win
    LD HL, MSG_ELDER1
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_ELDER2
    CALL MSG_PUSH
    LD A, 1
    CALL PLAY_SFX
    RET
.el_win:
    LD HL, MSG_ELDER_WIN
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    RET

; ============================================================================
; SEAMLESS SCENE TRANSITIONS (TOWN <-> OVERWORLD <-> FIRST-PERSON 3D CRYPT!)
; ============================================================================
ENTER_TOWN_SCENE:
    LD A, 1
    LD (G_SCENE), A
    LD (G_MAP), A
    LD A, 7
    LD (PL_X), A
    LD A, 10
    LD (PL_Y), A
    XOR A
    LD (PL_DIR), A          ; Face North into town
    CALL MSG_DRAW_CTRL_2D
    LD HL, MSG_ENT_TOWN
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_INFO_DRT), A
    RET

EXIT_TOWN_TO_OW:
    XOR A
    LD (G_SCENE), A
    LD (G_MAP), A
    LD A, 4
    LD (PL_X), A
    LD A, 9
    LD (PL_Y), A
    LD A, 2                 ; Face South on Overworld
    LD (PL_DIR), A
    CALL MSG_DRAW_CTRL_2D
    LD HL, MSG_ENT_OW
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_INFO_DRT), A
    RET

ENTER_CRYPT_B1F:
    LD A, 2
    LD (G_SCENE), A         ; Switch seamlessly to FIRST-PERSON 3D DUNGEON!
    LD (G_MAP), A           ; Map 2 = CRYPT B1F
    LD A, 1
    LD (PL_X), A
    LD A, 10
    LD (PL_Y), A
    XOR A
    LD (PL_DIR), A          ; Face North down stone corridor!
    CALL REVEAL_AROUND_PLAYER
    CALL MSG_DRAW_CTRL_3D
    LD HL, MSG_ENT_B1F
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

EXIT_CRYPT_TO_OW:
    XOR A
    LD (G_SCENE), A         ; Back to 2D OVERWORLD!
    LD (G_MAP), A
    LD A, 12
    LD (PL_X), A
    LD A, 2
    LD (PL_Y), A
    LD A, 2
    LD (PL_DIR), A
    CALL MSG_DRAW_CTRL_2D
    LD HL, MSG_EXIT_CRYPT
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_INFO_DRT), A
    RET

; ============================================================================
; FIRST-PERSON 3D DUNGEON EXPLORATION (CRYPT B1F & B2F)
; ============================================================================
EXPLORE_3D_UPDATE:
    LD A, (V_KEY_C)
    LD HL, V_OLD_C
    CALL EDGE_KEY
    OR A
    JR Z, .e3_l
    CALL DO_USE_POTION
    RET
.e3_l:
    LD A, (V_KEY_L)
    LD HL, V_OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .e3_r
    LD A, (PL_DIR)
    DEC A
    AND 3
    LD (PL_DIR), A
    CALL REVEAL_AROUND_PLAYER
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    LD A, 6
    CALL PLAY_SFX
    RET
.e3_r:
    LD A, (V_KEY_R)
    LD HL, V_OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .e3_u
    LD A, (PL_DIR)
    INC A
    AND 3
    LD (PL_DIR), A
    CALL REVEAL_AROUND_PLAYER
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    LD A, 6
    CALL PLAY_SFX
    RET
.e3_u:
    LD A, (V_KEY_U)
    LD HL, V_OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .e3_d
    LD D, 1
    LD E, 0
    CALL TRY_STEP_3D
    RET
.e3_d:
    LD A, (V_KEY_D)
    LD HL, V_OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .e3_a
    LD D, $FF
    LD E, 0
    CALL TRY_STEP_3D
    RET
.e3_a:
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    ; [Z] on Stairs Up at current cell exits immediately!
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL GET_CELL_EFF
    CP 4
    JP Z, ACT_STEP_UP
    ; Otherwise interact 1 step ahead
    LD D, 1
    LD E, 0
    CALL REL_TO_MAP
    PUSH BC
    CALL GET_CELL_EFF
    POP BC
    CP 2
    JP Z, ACT_DOOR
    CP 7
    JP Z, ACT_LDOOR
    CP 5
    JP Z, ACT_CHEST_BC
    CP 6
    JP Z, ACT_SHRINE
    CP 8
    JP Z, ACT_BOSS
    CP 9
    JP Z, ACT_RELIC
    LD HL, MSG_INSPECT
    CALL MSG_PUSH
    LD A, 1
    CALL PLAY_SFX
    RET

TRY_STEP_3D:
    CALL REL_TO_MAP
    PUSH BC
    CALL GET_CELL_EFF
    POP BC
    CP 1
    JP Z, ACT_WALL
    CP 2
    JP Z, ACT_DOOR
    CP 7
    JP Z, ACT_LDOOR
    CP 8
    JP Z, ACT_BOSS

    LD A, B
    LD (PL_X), A
    LD A, C
    LD (PL_Y), A
    CALL REVEAL_AROUND_PLAYER
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    LD A, 2
    CALL PLAY_SFX

    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL GET_CELL_EFF
    CP 3
    JP Z, ACT_STEP_DN
    CP 4
    JP Z, ACT_STEP_UP
    CP 5
    JP Z, ACT_CHEST_BC
    CP 6
    JP Z, ACT_SHRINE
    CP 9
    JP Z, ACT_RELIC

    ; Dungeon random encounter roll
    LD HL, PL_STEPS
    INC (HL)
    LD A, (HL)
    CP 6
    RET C
    CALL NEXT_RNG
    AND 7
    CP 2
    RET NC
    XOR A
    LD (PL_STEPS), A
    CALL START_DUNGEON_BATTLE
    RET

ACT_WALL:
    LD HL, MSG_BUMP
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET

ACT_DOOR:
    CALL GET_CELL_RAW
    SET 6, (HL)
    SET 7, (HL)
    LD HL, MSG_DOOR_OPEN
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

ACT_LDOOR:
    LD A, (PL_KEY)
    OR A
    JR NZ, .ld_un
    LD HL, MSG_LOCKED
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET
.ld_un:
    DEC A
    LD (PL_KEY), A
    PUSH BC
    CALL UPDATE_KEY_COLOR
    POP BC
    CALL GET_CELL_RAW
    SET 6, (HL)
    SET 7, (HL)
    LD HL, MSG_UNLOCKED
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

ACT_BOSS:
    CALL START_BOSS_BATTLE
    RET

ACT_STEP_DN:
    ; B1F -> B2F
    LD A, 3
    LD (G_MAP), A
    LD A, 1
    LD (PL_X), A
    LD (PL_Y), A
    LD A, 2                 ; Face South
    LD (PL_DIR), A
    CALL REVEAL_AROUND_PLAYER
    LD HL, MSG_DESC_B2
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

ACT_STEP_UP:
    LD A, (G_MAP)
    CP 2
    JP Z, EXIT_CRYPT_TO_OW  ; B1F Stairs Up -> back out onto 2D Overworld!
    ; B2F -> B1F
    LD A, 2
    LD (G_MAP), A
    LD A, 14
    LD (PL_X), A
    LD A, 1
    LD (PL_Y), A
    LD A, 3                 ; Face West
    LD (PL_DIR), A
    CALL REVEAL_AROUND_PLAYER
    LD HL, MSG_ASC_B1
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

ACT_CHEST_BC:
    CALL GET_CELL_RAW
    SET 6, (HL)
    LD A, (G_MAP)
    CP 2
    JR NZ, .ch_b2
    ; B1F: x < 6 -> IRON KEY! else Potion + 50 GOLD
    LD A, B
    CP 6
    JR NC, .ch_b1b
    LD HL, PL_KEY
    INC (HL)
    CALL UPDATE_KEY_COLOR
    LD HL, MSG_CHEST_KEY
    JR .ch_dn
.ch_b1b:
    LD HL, PL_POT
    INC (HL)
    LD HL, (PL_GOLD)
    LD DE, 50
    ADD HL, DE
    LD (PL_GOLD), HL
    LD HL, MSG_CHEST_POT
    JR .ch_dn
.ch_b2:
    LD HL, PL_POT
    INC (HL)
    INC (HL)
    LD HL, (PL_GOLD)
    LD DE, 80
    ADD HL, DE
    LD (PL_GOLD), HL
    LD HL, MSG_CHEST_B2
.ch_dn:
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

ACT_SHRINE:
    LD A, (PL_MHP)
    LD (PL_HP), A
    CALL UPDATE_HP_COLOR
    LD HL, MSG_SHRINE
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_INFO_DRT), A
    RET

ACT_RELIC:
    CALL GET_CELL_RAW
    SET 6, (HL)
    LD A, 1
    LD (PL_RELIC), A
    CALL UPDATE_KEY_COLOR
    ; Warp hero triumphantly back to Overworld Crypt entrance to return Seal to the King!
    XOR A
    LD (G_SCENE), A
    LD (G_MAP), A
    LD A, 12
    LD (PL_X), A
    LD A, 2
    LD (PL_Y), A
    LD A, 2
    LD (PL_DIR), A
    CALL MSG_DRAW_CTRL_2D
    LD HL, MSG_RELIC0
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_RELIC1
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_INFO_DRT), A
    RET

DO_USE_POTION:
    LD A, (PL_POT)
    OR A
    JR NZ, .dp_ok
    LD HL, MSG_NO_POT
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET
.dp_ok:
    DEC A
    LD (PL_POT), A
    LD A, (PL_HP)
    ADD A, 14
    LD B, A
    LD A, (PL_MHP)
    CP B
    JR NC, .dp_st
    LD B, A
.dp_st:
    LD A, B
    LD (PL_HP), A
    CALL UPDATE_HP_COLOR
    LD HL, MSG_HEALED
    CALL MSG_PUSH
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_INFO_DRT), A
    RET

; ============================================================================
; FIRST-PERSON TURN-BASED BATTLE (WORKS IN BOTH OVERWORLD & 3D DUNGEON!)
; ============================================================================
START_OVERWORLD_BATTLE:
    XOR A
    LD (EN_IS_BOSS), A
    LD (PL_GUARD), A
    ; Northern crags (y <= 4) -> Skeleton(1)/Gargoyle(2); Forest -> Skeleton(1); Plains -> Slime(0)
    LD A, (PL_Y)
    CP 5
    JR C, .sow_n
    LD A, (TMP_0)
    CP 3
    LD A, 1                 ; Forest -> SKELETON
    JR Z, .sow_go
    XOR A                   ; Plains -> SLIME
    JR .sow_go
.sow_n:
    CALL NEXT_RNG
    AND 1                   ; 0=SLIME or 1=SKELETON (fair North Vale balance!)
.sow_go:
    CALL INIT_ENEMY_BY_ID
    RET

START_DUNGEON_BATTLE:
    XOR A
    LD (EN_IS_BOSS), A
    LD (PL_GUARD), A
    CALL NEXT_RNG
    AND 1
    LD B, A
    LD A, (G_MAP)
    SUB 2                   ; 0=B1F, 1=B2F
    ADD A, B                ; B1F: Slime/Skeleton, B2F: Skeleton/Gargoyle
    CP 3
    JR C, .sd_go
    LD A, 2
.sd_go:
    CALL INIT_ENEMY_BY_ID
    RET

START_BOSS_BATTLE:
    LD A, 1
    LD (EN_IS_BOSS), A
    XOR A
    LD (PL_GUARD), A
    LD A, 3                 ; DARK KNIGHT
    CALL INIT_ENEMY_BY_ID
    RET

INIT_ENEMY_BY_ID:
    LD (EN_ID), A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, MONSTER_TBL
    ADD HL, DE
    LD A, (HL)
    LD (EN_HP), A
    LD (EN_MHP), A
    INC HL
    LD A, (HL)
    LD (EN_ATK), A
    INC HL
    LD A, (HL)
    LD (EN_DEF), A
    INC HL
    LD A, (HL)
    LD (EN_EXP), A
    INC HL
    LD A, (HL)
    LD (EN_GOLD), A

    LD A, 1
    LD (G_MODE), A
    LD (G_PNT_DRT), A       ; Ensure Left Viewport PNT maps bitmap tiles 16..127!
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    CALL MSG_DRAW_CTRL_BAT

    LD A, (EN_ID)
    OR A
    LD HL, MSG_ENC_0
    JR Z, .ie_m
    CP 1
    LD HL, MSG_ENC_1
    JR Z, .ie_m
    CP 2
    LD HL, MSG_ENC_2
    JR Z, .ie_m
    LD HL, MSG_ENC_3
.ie_m:
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_BAT_CMD
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET

RESTORE_SCENE_CTRL:
    LD A, (G_SCENE)
    CP 2
    JP Z, MSG_DRAW_CTRL_3D
    JP MSG_DRAW_CTRL_2D

BATTLE_UPDATE:
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .bu_b
    CALL BATTLE_ATTACK
    RET
.bu_b:
    LD A, (V_KEY_B)
    LD HL, V_OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .bu_c
    LD A, 1
    LD (PL_GUARD), A
    LD HL, MSG_GUARD
    CALL MSG_PUSH_INSTANT
    CALL ENEMY_COUNTER
    RET
.bu_c:
    LD A, (V_KEY_C)
    LD HL, V_OLD_C
    CALL EDGE_KEY
    OR A
    JR Z, .bu_f
    CALL DO_USE_POTION
    CALL ENEMY_COUNTER
    RET
.bu_f:
    LD A, (V_KEY_D)
    LD HL, V_OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (EN_IS_BOSS)
    OR A
    JR Z, .bu_fl
    LD HL, MSG_NO_FLEE
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET
.bu_fl:
    XOR A
    LD (G_MODE), A
    CALL RESTORE_SCENE_CTRL
    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    LD HL, MSG_FLED
    CALL MSG_PUSH
    LD A, 6
    CALL PLAY_SFX
    RET

BATTLE_ATTACK:
    CALL NEXT_RNG
    AND 1
    LD B, A
    LD A, (PL_ATK)
    ADD A, B
    LD B, A
    LD A, (PL_GUARD)
    OR A
    JR Z, .ba_ng
    LD A, B
    ADD A, 3
    LD B, A
    XOR A
    LD (PL_GUARD), A
.ba_ng:
    LD A, (EN_DEF)
    LD C, A
    LD A, B
    SUB C
    JR C, .ba_min
    CP 2
    JR NC, .ba_ok
.ba_min:
    LD A, 2
.ba_ok:
    LD B, A
    LD A, 6
    LD (EN_FLASH), A
    LD A, 1
    LD (G_VIEW_DRT), A
    LD A, (EN_HP)
    SUB B
    JR C, .ba_win
    JR Z, .ba_win
    LD (EN_HP), A
    LD HL, MSG_STRIKE
    CALL MSG_PUSH_INSTANT
    LD A, 3
    CALL PLAY_SFX
    CALL ENEMY_COUNTER
    RET

.ba_win:
    XOR A
    LD (EN_HP), A
    LD (G_MODE), A
    LD (EN_FLASH), A
    CALL RESTORE_SCENE_CTRL

    LD A, (EN_IS_BOSS)
    OR A
    JR Z, .bw_rew
    LD B, 7
    LD C, 2
    CALL GET_CELL_RAW
    SET 6, (HL)
    LD HL, MSG_BOSS_WIN
    CALL MSG_PUSH_INSTANT
.bw_rew:
    LD A, (EN_EXP)
    LD E, A
    LD D, 0
    LD HL, (PL_EXP)
    ADD HL, DE
    LD (PL_EXP), HL

    LD A, (EN_GOLD)
    LD E, A
    LD D, 0
    LD HL, (PL_GOLD)
    ADD HL, DE
    LD (PL_GOLD), HL

    LD HL, (PL_EXP)
    LD DE, (PL_NEXT)
    OR A
    SBC HL, DE
    JR C, .bw_nl
    LD HL, PL_LV
    INC (HL)
    LD A, (PL_MHP)
    ADD A, 6
    LD (PL_MHP), A
    LD (PL_HP), A
    CALL UPDATE_HP_COLOR
    LD A, (PL_ATK)
    ADD A, 2
    LD (PL_ATK), A
    LD HL, PL_DEF
    INC (HL)
    LD HL, (PL_NEXT)
    LD DE, 25
    ADD HL, DE
    LD (PL_NEXT), HL
    LD HL, MSG_LVL_UP
    CALL MSG_PUSH
    JR .bw_fn
.bw_nl:
    LD HL, MSG_VICTORY
    CALL MSG_PUSH
.bw_fn:
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_PNT_DRT), A
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

ENEMY_COUNTER:
    CALL NEXT_RNG
    AND 1
    LD B, A
    LD A, (EN_ATK)
    ADD A, B
    LD B, A
    LD A, (PL_DEF)
    LD C, A
    LD A, B
    SUB C
    JR C, .ec_mn
    CP 1
    JR NC, .ec_g
.ec_mn:
    LD A, 1
.ec_g:
    LD B, A
    LD A, (PL_GUARD)
    OR A
    JR Z, .ec_ap
    SRL B
    LD A, B
    OR A
    JR NZ, .ec_ap
    LD B, 1
.ec_ap:
    LD A, (PL_HP)
    SUB B
    JR C, .ec_die
    JR Z, .ec_die
    LD (PL_HP), A
    CALL UPDATE_HP_COLOR
    LD HL, MSG_EN_HIT
    CALL MSG_PUSH
    LD A, 1
    LD (G_INFO_DRT), A
    RET
.ec_die:
    XOR A
    LD (PL_HP), A
    CALL UPDATE_HP_COLOR
    LD A, 3
    LD (G_MODE), A
    CALL RESTORE_SCENE_CTRL
    LD HL, MSG_DEAD0
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_DEAD1
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    LD A, 1
    LD (G_INFO_DRT), A
    RET

; ============================================================================
; VIEWPORT BITMAP RENDERER (3D DUNGEON OR OVERWORLD MOONLIT BATTLE BACKDROP!)
; ============================================================================
RENDER_VIEWPORT_BMP:
    LD A, (G_SCENE)
    CP 2
    JP Z, RENDER_3D_VIEW
    ; Overworld Field Battle Backdrop!
    LD A, (G_MODE)
    CP 1
    RET NZ
    ; Clear PGT/PCT
    LD HL, RAM_VIEW_B0
    LD DE, RAM_VIEW_B0 + 1
    LD BC, 1791
    LD (HL), 0
    LDIR
    LD HL, RAM_VCL_B0
    LD DE, RAM_VCL_B0 + 1
    LD BC, 1791
    LD (HL), $E1
    LDIR
    ; Draw crisp moonlit horizon line at y=86 and sparse night stars
    LD A, 86
    CALL GET_Y_PGT_HL
    LD B, 16
    LD DE, 8
.fb_hl:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .fb_hl
    ; Distant mountain ridge line at y=68 ($AA) and starry sky accents
    LD HL, STAR_COORDS
    LD B, 8
.fb_st:
    PUSH BC
    LD C, (HL)              ; y
    INC HL
    LD A, (HL)              ; col
    INC HL
    LD E, (HL)              ; bit mask
    INC HL
    PUSH HL
    PUSH DE
    PUSH AF
    LD A, C
    CALL GET_Y_PGT_HL
    POP AF
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    POP DE
    LD (HL), E
    LD A, H
    ADD A, 7
    LD H, A
    LD (HL), $F1            ; Crisp White stars!
    POP HL
    POP BC
    DJNZ .fb_st
    ; Overlay Active Monster!
    LD A, (EN_FLASH)
    AND 2
    RET NZ
    LD A, (EN_ID)
    ADD A, 12
    CALL DRAW_OBJ_BY_ID
    RET

; ============================================================================
; 3D FIRST-PERSON DUNGEON RENDERER (UNIFIED 7-COURSE STONE / WIREFRAME!)
; ============================================================================
RENDER_3D_VIEW:
    LD HL, RAM_VIEW_B0
    LD DE, RAM_VIEW_B0 + 1
    LD BC, 1791
    LD (HL), 0
    LDIR
    LD HL, RAM_VCL_B0
    LD DE, RAM_VCL_B0 + 1
    LD BC, 1791
    LD (HL), $E1
    LDIR

    ; --- DEPTH 4 ---
    LD D, 4
    LD E, $FF
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d4_r
    LD A, 5
    LD B, 2
    LD C, 4
    CALL DRAW_FRONT_AT_DEPTH
.d4_r:
    LD D, 4
    LD E, 1
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d4_c
    LD A, 9
    LD B, 2
    LD C, 4
    CALL DRAW_FRONT_AT_DEPTH
.d4_c:
    LD D, 4
    LD E, 0
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .r3d_d3
    LD A, 7
    LD B, 2
    LD C, 4
    CALL DRAW_FRONT_AT_DEPTH

.r3d_d3:
    LD D, 3
    LD E, $FE
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d3_r2
    LD A, 0
    LD B, 2
    LD C, 3
    CALL DRAW_FRONT_AT_DEPTH
.d3_r2:
    LD D, 3
    LD E, 2
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d3_l
    LD A, 14
    LD B, 2
    LD C, 3
    CALL DRAW_FRONT_AT_DEPTH
.d3_l:
    LD D, 3
    LD E, $FF
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d3_r
    LD A, 2
    LD B, 4
    LD C, 3
    CALL DRAW_FRONT_AT_DEPTH
    LD A, 3
    CALL DRAW_SIDE_BY_IDX
.d3_r:
    LD D, 3
    LD E, 1
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d3_c
    LD A, 10
    LD B, 4
    LD C, 3
    CALL DRAW_FRONT_AT_DEPTH
    LD A, 7
    CALL DRAW_SIDE_BY_IDX
.d3_c:
    LD D, 3
    LD E, 0
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .r3d_d2
    PUSH DE
    LD A, 6
    LD B, 4
    LD C, 3
    CALL DRAW_FRONT_AT_DEPTH
    POP DE
    LD A, E
    CP 2
    JR Z, .d3_dr
    CP 7
    JR NZ, .r3d_d2
.d3_dr:
    LD A, 2
    CALL DRAW_OBJ_BY_ID

.r3d_d2:
    LD D, 2
    LD E, $FF
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d2_r
    LD A, 0
    LD B, 5
    LD C, 2
    CALL DRAW_FRONT_AT_DEPTH
    LD A, 2
    CALL DRAW_SIDE_BY_IDX
.d2_r:
    LD D, 2
    LD E, 1
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d2_c
    LD A, 11
    LD B, 5
    LD C, 2
    CALL DRAW_FRONT_AT_DEPTH
    LD A, 6
    CALL DRAW_SIDE_BY_IDX
.d2_c:
    LD D, 2
    LD E, 0
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d2_obj
    PUSH DE
    LD A, 5
    LD B, 6
    LD C, 2
    CALL DRAW_FRONT_AT_DEPTH
    POP DE
    LD A, E
    CP 2
    JR Z, .d2_dr
    CP 7
    JR NZ, .r3d_d1
.d2_dr:
    LD A, 1
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d1
.d2_obj:
    LD A, E
    CP 5
    JR NZ, .d2_o3
    LD A, 4
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d1
.d2_o3:
    CP 3
    JR NZ, .d2_o4
    LD A, 6
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d1
.d2_o4:
    CP 4
    JR NZ, .d2_o6
    LD A, 8
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d1
.d2_o6:
    CP 6
    JR NZ, .r3d_d1
    LD A, 10
    CALL DRAW_OBJ_BY_ID

.r3d_d1:
    LD D, 1
    LD E, $FF
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d1_r
    PUSH DE
    LD A, 0
    LD B, 3
    LD C, 1
    CALL DRAW_FRONT_AT_DEPTH
    POP DE
    LD A, E
    CP 2
    JR Z, .d1_ld
    CP 7
    JR Z, .d1_ld
    LD A, 1
    JR .d1_lg
.d1_ld:
    LD A, 9
.d1_lg:
    CALL DRAW_SIDE_BY_IDX
.d1_r:
    LD D, 1
    LD E, 1
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d1_c
    PUSH DE
    LD A, 13
    LD B, 3
    LD C, 1
    CALL DRAW_FRONT_AT_DEPTH
    POP DE
    LD A, E
    CP 2
    JR Z, .d1_rd
    CP 7
    JR Z, .d1_rd
    LD A, 5
    JR .d1_rg
.d1_rd:
    LD A, 11
.d1_rg:
    CALL DRAW_SIDE_BY_IDX
.d1_c:
    LD D, 1
    LD E, 0
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d1_obj
    PUSH DE
    LD A, 3
    LD B, 10
    LD C, 1
    CALL DRAW_FRONT_AT_DEPTH
    POP DE
    LD A, E
    CP 2
    JR Z, .d1_dr
    CP 7
    JR NZ, .r3d_d0
.d1_dr:
    LD A, 0
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_obj:
    LD A, E
    CP 5
    JR NZ, .d1_o3
    LD A, 3
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o3:
    CP 3
    JR NZ, .d1_o4
    LD A, 5
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o4:
    CP 4
    JR NZ, .d1_o6
    LD A, 7
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o6:
    CP 6
    JR NZ, .d1_o8
    LD A, 9
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o8:
    CP 8
    JR NZ, .d1_o9
    LD A, 15
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o9:
    CP 9
    JR NZ, .r3d_d0
    LD A, 11
    CALL DRAW_OBJ_BY_ID

.r3d_d0:
    LD D, 0
    LD E, $FF
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .d0_r
    LD A, E
    CP 2
    JR Z, .d0_ld
    CP 7
    JR Z, .d0_ld
    LD A, 0
    JR .d0_lg
.d0_ld:
    LD A, 8
.d0_lg:
    CALL DRAW_SIDE_BY_IDX
.d0_r:
    LD D, 0
    LD E, 1
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .r3d_bt
    LD A, E
    CP 2
    JR Z, .d0_rd
    CP 7
    JR Z, .d0_rd
    LD A, 4
    JR .d0_rg
.d0_rd:
    LD A, 10
.d0_rg:
    CALL DRAW_SIDE_BY_IDX

.r3d_bt:
    LD A, (G_MODE)
    CP 1
    RET NZ
    LD A, (EN_FLASH)
    AND 2
    RET NZ
    LD A, (EN_ID)
    ADD A, 12
    CALL DRAW_OBJ_BY_ID
    RET

GET_Y_PGT_HL:
    LD L, A
    LD H, 0
    ADD HL, HL
    LD DE, Y_TO_PGT_TBL
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    RET

DRAW_FRONT_AT_DEPTH:
    LD (FW_COL), A
    LD A, B
    LD (FW_NCOL), A
    LD A, C
    LD (FW_DEPTH), A
    DEC C
    LD B, 0
    LD HL, FRONT_YT_TBL
    ADD HL, BC
    LD A, (HL)
    LD (FW_YT), A
    LD (FW_Y), A
    LD HL, FRONT_H_TBL
    ADD HL, BC
    LD A, (HL)
    LD (FW_H), A
    LD A, (FW_DEPTH)
    CP 1
    LD A, $F1
    JR Z, .fw_cs
    LD A, $E1
.fw_cs:
    LD (FW_COLOR), A
    XOR A
    LD (FW_ROWIDX), A

    LD A, (FW_DEPTH)
    DEC A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, DATA_FRONTWALLS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD HL, DATA_FRONTWALLS
    ADD HL, DE
    LD (PT_PTR), HL

.fw_ylp:
    LD A, (FW_Y)
    CALL GET_Y_PGT_HL
    LD A, (FW_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE

    LD A, (G_VIEW)
    OR A
    JR NZ, .fw_wrow

    PUSH HL
    LD HL, (PT_PTR)
    LD A, (FW_COL)
    LD E, A
    LD D, 0
    ADD HL, DE
    EX DE, HL
    POP HL
    LD A, (FW_NCOL)
    LD B, A
    LD C, 0
.fw_sclp:
    LD A, (DE)
    INC DE
    PUSH DE
    LD D, A
    LD A, C
    OR A
    LD A, D
    JR NZ, .fw_snr
    OR $80
.fw_snr:
    LD D, A
    LD A, B
    CP 1
    LD A, D
    JR NZ, .fw_swr
    OR $01
.fw_swr:
    POP DE
    LD (HL), A
    PUSH HL
    LD A, H
    ADD A, 7
    LD H, A
    LD A, (FW_COLOR)
    LD (HL), A
    POP HL
    LD A, L
    ADD A, 8
    LD L, A
    JR NC, .fw_snc
    INC H
.fw_snc:
    INC C
    DJNZ .fw_sclp
    LD HL, (PT_PTR)
    LD DE, 16
    ADD HL, DE
    LD (PT_PTR), HL
    JR .fw_ny

.fw_wrow:
    LD A, (FW_ROWIDX)
    OR A
    JR Z, .fw_eh
    LD B, A
    LD A, (FW_H)
    DEC A
    CP B
    JR Z, .fw_eh
    LD E, 0
    JR .fw_cl
.fw_eh:
    LD E, $FF
.fw_cl:
    LD A, (FW_NCOL)
    LD B, A
    LD C, 0
.fw_clp:
    LD A, E
    LD D, A
    LD A, C
    OR A
    LD A, D
    JR NZ, .fw_nr
    OR $80
.fw_nr:
    LD D, A
    LD A, B
    CP 1
    LD A, D
    JR NZ, .fw_wr
    OR $01
.fw_wr:
    LD (HL), A
    PUSH HL
    LD A, H
    ADD A, 7
    LD H, A
    LD A, (FW_COLOR)
    LD (HL), A
    POP HL
    LD A, L
    ADD A, 8
    LD L, A
    JR NC, .fw_nc
    INC H
.fw_nc:
    INC C
    DJNZ .fw_clp

.fw_ny:
    LD HL, FW_Y
    INC (HL)
    LD HL, FW_ROWIDX
    INC (HL)
    LD A, (FW_H)
    CP (HL)
    JP NZ, .fw_ylp
    RET

DRAW_SIDE_BY_IDX:
    LD B, A
    LD A, (G_VIEW)
    OR A
    LD A, B
    JR Z, .ds_st
    ADD A, 12
.ds_st:
    LD L, A
    LD H, 0
    ADD HL, HL
    LD DE, DATA_SIDEWALLS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD HL, DATA_SIDEWALLS
    ADD HL, DE
    LD A, (HL)
    LD (PT_COL), A
    INC HL
    LD A, (HL)
    LD (PT_NCOL), A
    INC HL
    LD A, (HL)
    LD (PT_Y), A
    INC HL
    LD A, (HL)
    LD (PT_H), A
    INC HL
    LD A, (HL)
    LD (PT_COLOR), A
    INC HL
    LD (PT_PTR), HL
.ds_ylp:
    LD A, (PT_Y)
    CALL GET_Y_PGT_HL
    LD A, (PT_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    EX DE, HL
    LD HL, (PT_PTR)
    LD A, (PT_NCOL)
    LD B, A
.ds_clp:
    LD C, (HL)
    INC HL
    LD A, (DE)
    AND C
    OR (HL)
    INC HL
    LD (DE), A
    LD A, C
    CP $FF
    JR Z, .ds_sk
    PUSH DE
    LD A, D
    ADD A, 7
    LD D, A
    LD A, (PT_COLOR)
    LD (DE), A
    POP DE
.ds_sk:
    LD A, E
    ADD A, 8
    LD E, A
    JR NC, .ds_nc
    INC D
.ds_nc:
    DJNZ .ds_clp
    LD (PT_PTR), HL
    LD HL, PT_Y
    INC (HL)
    LD HL, PT_H
    DEC (HL)
    JR NZ, .ds_ylp
    RET

DRAW_OBJ_BY_ID:
    LD L, A
    LD H, 0
    ADD HL, HL
    LD DE, DATA_OBJECTS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    LD HL, DATA_OBJECTS
    ADD HL, DE
    LD A, (HL)
    LD (PT_COL), A
    INC HL
    LD A, (HL)
    LD (PT_NCOL), A
    INC HL
    LD A, (HL)
    LD (PT_Y), A
    INC HL
    LD A, (HL)
    LD (PT_H), A
    INC HL
    LD (PT_PTR), HL
.do_ylp:
    LD A, (PT_Y)
    CALL GET_Y_PGT_HL
    LD A, (PT_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    EX DE, HL
    LD HL, (PT_PTR)
    LD A, (HL)
    LD (PT_COLOR), A
    INC HL
    LD A, (PT_NCOL)
    LD B, A
.do_clp:
    LD C, (HL)
    INC HL
    LD A, (DE)
    AND C
    OR (HL)
    INC HL
    LD (DE), A
    LD A, C
    CP $FF
    JR Z, .do_sk
    PUSH DE
    LD A, D
    ADD A, 7
    LD D, A
    LD A, (PT_COLOR)
    LD (DE), A
    POP DE
.do_sk:
    LD A, E
    ADD A, 8
    LD E, A
    JR NC, .do_nc
    INC D
.do_nc:
    DJNZ .do_clp
    LD (PT_PTR), HL
    LD HL, PT_Y
    INC (HL)
    LD HL, PT_H
    DEC (HL)
    JR NZ, .do_ylp
    RET

UPLOAD_3D_VIEW:
    DI
    LD HL, VRAM_PGT0 + $0080
    LD DE, RAM_VIEW_B0
    CALL UPLOAD_896B
    LD HL, VRAM_PGT1 + $0080
    LD DE, RAM_VIEW_B1
    CALL UPLOAD_896B
    LD HL, VRAM_PCT0 + $0080
    LD DE, RAM_VCL_B0
    CALL UPLOAD_896B
    LD HL, VRAM_PCT1 + $0080
    LD DE, RAM_VCL_B1
    CALL UPLOAD_896B
    EI
    RET

UPLOAD_896B:
    CALL VDP_SET_WR
    EX DE, HL
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
    LD B, 128
    OTIR
    RET

; ============================================================================
; DYNAMIC PNT BUILDER — INSTANTLY SWAPS LEFT VIEWPORT BETWEEN 2D TILES & 3D BITMAP!
; ============================================================================
BUILD_SCENE_PNT:
    LD HL, RAM_PNT_BUF
    LD DE, RAM_PNT_BUF + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; 1) Left Viewport Hairline Frame (cols 0..17, rows 0..15)
    LD HL, RAM_PNT_BUF
    LD (HL), 8
    INC HL
    LD B, 16
.sp_ft:
    LD (HL), 6
    INC HL
    DJNZ .sp_ft
    LD (HL), 9
    LD D, 1
.sp_fs:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF
    ADD HL, BC
    LD (HL), 7
    LD BC, 17
    ADD HL, BC
    LD (HL), 7
    INC D
    LD A, D
    CP 15
    JR C, .sp_fs
    LD HL, RAM_PNT_BUF + 15*32
    LD (HL), 10
    INC HL
    LD B, 16
.sp_fb:
    LD (HL), 6
    INC HL
    DJNZ .sp_fb
    LD (HL), 11

    ; 2) Choose Left Viewport Interior: Bitmap (3D or Battle) vs 2D Tiles (Overworld/Town)!
    LD A, (G_MODE)
    CP 1
    JR Z, .sp_bmp
    LD A, (G_SCENE)
    CP 2
    JR Z, .sp_bmp

    ; --- 2D OVERWORLD / TOWN MODE (16x12 centered at screen rows 2..13, cols 1..16, tiles 240..255!) ---
    XOR A
    LD (TMP_0), A           ; my = 0..11
.sp2_y:
    XOR A
    LD (TMP_1), A           ; mx = 0..15
.sp2_x:
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL GET_CELL_EFF
    ADD A, 240              ; Map to Bank 0/1 tiles 240..255!
    PUSH AF
    LD A, (TMP_0)
    ADD A, 2                ; screen row 2..13
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (TMP_1)
    INC A                   ; screen col 1..16
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT_BUF
    ADD HL, DE
    POP AF
    LD (HL), A
    LD A, (TMP_1)
    INC A
    LD (TMP_1), A
    CP 16
    JR C, .sp2_x
    LD A, (TMP_0)
    INC A
    LD (TMP_0), A
    CP 12
    JR C, .sp2_y
    JR .sp_right

    ; --- 3D DUNGEON / BATTLE BITMAP MODE (tiles 16..127 in Bank 0 & Bank 1!) ---
.sp_bmp:
    LD D, 1
    LD E, 16
.sp_v0:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF + 1
    ADD HL, BC
    LD B, 16
.sp_v0c:
    LD (HL), E
    INC HL
    INC E
    DJNZ .sp_v0c
    INC D
    LD A, D
    CP 8
    JR C, .sp_v0
    LD D, 8
    LD E, 16
.sp_v1:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF + 1
    ADD HL, BC
    LD B, 16
.sp_v1c:
    LD (HL), E
    INC HL
    INC E
    DJNZ .sp_v1c
    INC D
    LD A, D
    CP 15
    JR C, .sp_v1

.sp_right:
    ; 3) Right Pane (cols 18..31, rows 0..15) -> Bank 0/1 tiles 128..239
    LD D, 0
.sp_ri:
    LD L, D
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, RAM_PNT_BUF + 18
    ADD HL, BC
    LD A, D
    AND 7
    ADD A, A
    LD C, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB C
    OR $80
    LD B, 14
.sp_ric:
    LD (HL), A
    INC HL
    INC A
    DJNZ .sp_ric
    INC D
    LD A, D
    CP 16
    JR C, .sp_ri

    ; 4) Bottom Message Window (Bank 2, rows 16..23) -> tiles 0..255
    LD HL, RAM_PNT_BUF + 16*32
    XOR A
    LD B, 0
.sp_bm:
    LD (HL), A
    INC HL
    INC A
    DJNZ .sp_bm
    RET

; ============================================================================
; HARDWARE SPRITES: 2D HERO (LEFT VIEWPORT) + MINIMAP CURSOR & LANDMARKS!
; ============================================================================
UPDATE_SAT_ALL:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR

    ; If in 2D Explore Mode (G_SCENE < 2 and G_MODE == 0), draw 2-Layer 8x8 Hero Sprite in Left Viewport!
    LD A, (G_MODE)
    OR A
    JR NZ, .sat_mm
    LD A, (G_SCENE)
    CP 2
    JR NC, .sat_mm

    ; Screen X = (1 + PL_X) * 8, Screen Y = (2 + PL_Y) * 8 - 1
    LD A, (PL_X)
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (PL_Y)
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD C, A
    ; Map PL_DIR (0=N,1=E,2=S,3=W) to Hero sprite pat base (8=D,10=U,12=L,14=R)
    LD A, (PL_DIR)
    LD E, A
    LD D, 0
    LD HL, HERO_DIR_PAT
    ADD HL, DE
    LD D, (HL)

    LD A, C
    OUT (VDP_DATA), A
    LD A, B
    OUT (VDP_DATA), A
    LD A, D
    OUT (VDP_DATA), A
    LD A, 15                ; Layer 0: Crisp White helm/face/blade
    OUT (VDP_DATA), A

    LD A, C
    OUT (VDP_DATA), A
    LD A, B
    OUT (VDP_DATA), A
    LD A, D
    INC A
    OUT (VDP_DATA), A
    LD A, 14                ; Layer 1: Soft Gray armor/cloak/boots
    OUT (VDP_DATA), A

.sat_mm:
    ; Minimap Hero Cursor Sprite (White/Amber pulsing!)
    LD A, (PL_Y)
    ADD A, A
    ADD A, A
    ADD A, 7
    OUT (VDP_DATA), A
    LD A, (PL_X)
    ADD A, A
    ADD A, A
    ADD A, 152
    OUT (VDP_DATA), A
    LD A, (G_SCENE)
    CP 2
    JR Z, .sat_arr
    LD A, 7                 ; 4x4 bright dot in 2D scenes
    JR .sat_pc0
.sat_arr:
    LD A, (PL_DIR)          ; Directional arrow N/E/S/W in 3D Dungeon!
.sat_pc0:
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND $10
    LD A, 15
    JR Z, .sat_pc1
    LD A, 11
.sat_pc1:
    OUT (VDP_DATA), A

    ; Emit up to 6 Colored Minimap Landmarks for current scene!
    LD A, 6
    LD (TMP_5), A
    XOR A
    LD (TMP_0), A
.sat_y:
    XOR A
    LD (TMP_1), A
.sat_x:
    LD A, (TMP_5)
    OR A
    JP Z, .sat_end
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL GET_CELL_RAW
    BIT 7, A
    JP Z, .sat_nx
    BIT 6, A
    JP NZ, .sat_nx
    AND $0F
    LD E, A
    LD A, (G_SCENE)
    OR A
    JR Z, .sl_ow
    CP 1
    JR Z, .sl_tn
    ; 3D Dungeon landmarks
    LD A, E
    CP 3
    JR Z, .em_grn
    CP 4
    JR Z, .em_grn
    CP 6
    JR Z, .em_grn
    CP 5
    JR Z, .em_amb
    CP 9
    JR Z, .em_amb
    CP 8
    JR Z, .em_red
    JP .sat_nx
.sl_ow:
    LD A, E
    CP 7                    ; Solis Town -> Amber
    JR Z, .em_amb
    CP 10                   ; Field Chest -> Amber
    JR Z, .em_amb
    CP 9                    ; Shrine -> Emerald
    JR Z, .em_grn
    CP 8                    ; Eclipse Crypt -> Red
    JR Z, .em_red
    JP .sat_nx
.sl_tn:
    LD A, E
    CP 12                   ; King -> Amber
    JR Z, .em_amb
    CP 10                   ; Armory -> Amber
    JR Z, .em_amb
    CP 9                    ; Inn -> Emerald
    JR Z, .em_grn
    JP .sat_nx
.em_grn:
    LD E, 4
    LD C, 3
    JR .em_go
.em_amb:
    LD E, 5
    LD C, 11
    JR .em_go
.em_red:
    LD E, 6
    LD C, 8
.em_go:
    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    ADD A, 7
    OUT (VDP_DATA), A
    LD A, (TMP_1)
    ADD A, A
    ADD A, A
    ADD A, 152
    OUT (VDP_DATA), A
    LD A, E
    OUT (VDP_DATA), A
    LD A, C
    OUT (VDP_DATA), A
    LD HL, TMP_5
    DEC (HL)
.sat_nx:
    LD A, (TMP_1)
    INC A
    LD (TMP_1), A
    CP 16
    JP C, .sat_x
    LD A, (TMP_0)
    INC A
    LD (TMP_0), A
    CP 12
    JP C, .sat_y

.sat_end:
    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

; ============================================================================
; RIGHT PANE: MINIMAP (BANK 0) + HERO INFORMATION WINDOW (BANK 1)
; ============================================================================
INFO_SET_ROW_COL:
    PUSH DE
    LD C, A
    AND 7
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB E
    OR $80
    ADD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    BIT 3, C
    LD A, VRAM_PCT0 / 256
    JR Z, .irc0
    LD A, VRAM_PCT1 / 256
.irc0:
    ADD A, H
    LD H, A
    POP DE
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    LD B, 0
    LD A, E
    DI
    CALL VDP_FILLVM
    EI
    RET

INIT_INFO_COLORS:
    LD HL, VRAM_PCT0 + $0400
    LD BC, 896
    LD A, $E1
    DI
    CALL VDP_FILLVM
    LD HL, VRAM_PCT1 + $0400
    LD BC, 896
    LD A, $E1
    CALL VDP_FILLVM
    EI
    LD A, 0
    LD B, 0
    LD D, 9
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 8
    LD B, 0
    LD D, 14
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 9
    LD B, 4
    LD D, 10
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 10
    LD B, 4
    LD D, 10
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 11
    LD B, 4
    LD D, 10
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 12
    LD B, 4
    LD D, 10
    LD E, $F1
    CALL INFO_SET_ROW_COL
    LD A, 13
    LD B, 5
    LD D, 9
    LD E, $F1
    CALL INFO_SET_ROW_COL
    RET

UPDATE_HP_COLOR:
    LD A, (PL_HP)
    CP 7
    LD E, $81
    JR C, .uhp
    LD E, $F1
.uhp:
    LD A, 9
    LD B, 4
    LD D, 10
    CALL INFO_SET_ROW_COL
    RET

UPDATE_KEY_COLOR:
    LD A, (PL_RELIC)
    OR A
    LD E, $B1
    JR NZ, .ukg
    LD A, (PL_KEY)
    OR A
    LD E, $F1
    JR Z, .ukg
    LD E, $B1
.ukg:
    LD A, 12
    LD B, 8
    LD D, 6
    CALL INFO_SET_ROW_COL
    RET

INFO_CALC_ADDR:
    LD A, C
    AND $38
    RRCA
    RRCA
    RRCA
    ADD A, A
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB E
    LD E, A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $0F
    ADD A, E
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND 7
    OR L
    LD L, A
    BIT 6, C
    JR NZ, .ica1
    LD DE, RAM_INFO_B0
    ADD HL, DE
    RET
.ica1:
    LD DE, RAM_INFO_B1
    ADD HL, DE
    RET

INFO_PLOT_CHAR:
    SUB 32
    JR NC, .i1
    XOR A
.i1:
    CP 64
    JR C, .i2
    XOR A
.i2:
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
    CP 106
    JR NC, .idn
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD D, 6
.ir_lp:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .ishd
    LD E, A
.ish:
    SRL H
    RR L
    DEC E
    JR NZ, .ish
.ishd:
    PUSH HL
    CALL INFO_CALC_ADDR
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .inr
    LD A, B
    CP 104
    JR NC, .inr
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.inr:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .ir_lp
    POP BC
.idn:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

INFO_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL INFO_PLOT_CHAR
    POP HL
    INC HL
    JR INFO_DRAW_STR

INFO_DRAW_HLINE:
    LD (TMP_5), A
    LD B, 4
    CALL INFO_CALC_ADDR
    LD B, 13
    LD DE, 8
    LD A, (TMP_5)
.ihl:
    LD (HL), A
    ADD HL, DE
    DJNZ .ihl
    RET

DRAW_MINIMAP:
    ; Frame around 64x48 minimap (x=8..71, y=8..55)
    LD B, 8
    LD C, 7
    CALL INFO_CALC_ADDR
    LD B, 8
    LD DE, 8
.mm_ft:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .mm_ft
    LD B, 8
    LD C, 56
    CALL INFO_CALC_ADDR
    LD B, 8
    LD DE, 8
.mm_fb:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .mm_fb
    LD C, 8
.mm_fs:
    PUSH BC
    LD B, 0
    CALL INFO_CALC_ADDR
    LD A, (HL)
    OR $01
    LD (HL), A
    POP BC
    PUSH BC
    LD B, 72
    CALL INFO_CALC_ADDR
    LD A, (HL)
    OR $80
    LD (HL), A
    POP BC
    INC C
    LD A, C
    CP 56
    JR C, .mm_fs

    XOR A
    LD (TMP_0), A
.mm_y:
    XOR A
    LD (TMP_1), A
.mm_x:
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL GET_CELL_RAW
    BIT 7, A
    JP Z, .mm_nx
    BIT 6, A
    JR NZ, .mm_fl
    AND $0F
    LD E, A
    LD A, (G_SCENE)
    OR A
    JR Z, .mg_ow
    CP 1
    JR Z, .mg_tn
    ; 3D Dungeon glyphs
    LD A, E
    CP 1
    JR Z, .mm_wl
    CP 2
    JR Z, .mm_dr
    CP 7
    JR Z, .mm_dr
    CP 3
    JR Z, .mm_st
    CP 4
    JR Z, .mm_st
    JR .mm_fl
.mg_ow:
    LD A, E
    CP 4                    ; Mountain
    JR Z, .mm_wl
    CP 5                    ; Water
    JR Z, .mm_wt
    CP 3                    ; Forest
    JR Z, .mm_fr
    CP 6                    ; Bridge
    JR Z, .mm_dr
    JR .mm_fl
.mg_tn:
    LD A, E
    CP 11                   ; Town Wall
    JR Z, .mm_wl
    CP 3                    ; Tree
    JR Z, .mm_fr
    CP 14                   ; Gate
    JR Z, .mm_dr
    JR .mm_fl

.mm_wl:
    LD DE, MM_GLYPH_WALL
    JR .mm_sp
.mm_wt:
    LD DE, MM_GLYPH_WATER
    JR .mm_sp
.mm_fr:
    LD DE, MM_GLYPH_FOREST
    JR .mm_sp
.mm_dr:
    LD DE, MM_GLYPH_DOOR
    JR .mm_sp
.mm_st:
    LD DE, MM_GLYPH_STAIR
    JR .mm_sp
.mm_fl:
    LD DE, MM_GLYPH_FLOOR
.mm_sp:
    PUSH DE
    LD A, (TMP_1)
    ADD A, A
    ADD A, A
    ADD A, 8
    LD B, A
    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    ADD A, 8
    LD C, A
    CALL INFO_CALC_ADDR
    POP DE
    LD A, (TMP_1)
    AND 1
    JR NZ, .mm_lo
    LD B, 4
.mm_hi:
    LD A, (DE)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR (HL)
    LD (HL), A
    INC HL
    INC DE
    DJNZ .mm_hi
    JR .mm_nx
.mm_lo:
    LD B, 4
.mm_ll:
    LD A, (DE)
    OR (HL)
    LD (HL), A
    INC HL
    INC DE
    DJNZ .mm_ll
.mm_nx:
    LD A, (TMP_1)
    INC A
    LD (TMP_1), A
    CP 16
    JP C, .mm_x
    LD A, (TMP_0)
    INC A
    LD (TMP_0), A
    CP 12
    JP C, .mm_y
    RET

INFO_DRAW_ALL:
    LD HL, RAM_INFO_B0
    LD DE, RAM_INFO_B0 + 1
    LD BC, 895
    LD (HL), 0
    LDIR
    LD HL, RAM_INFO_B1
    LD DE, RAM_INFO_B1 + 1
    LD BC, 895
    LD (HL), 0
    LDIR

    ; Map Title Header
    LD A, (G_MAP)
    OR A
    LD HL, STR_M_OW
    JR Z, .ih_go
    CP 1
    LD HL, STR_M_TN
    JR Z, .ih_go
    CP 2
    LD HL, STR_M_B1
    JR Z, .ih_go
    LD HL, STR_M_B2
.ih_go:
    LD B, 4
    LD C, 1
    CALL INFO_DRAW_STR

    ; Right badge: [2D] / [STN] / [WIR]
    LD A, (G_SCENE)
    CP 2
    JR NZ, .ih_2d
    LD A, (G_VIEW)
    OR A
    LD HL, STR_TAG_STN
    JR Z, .ih_b
    LD HL, STR_TAG_WIR
    JR .ih_b
.ih_2d:
    LD HL, STR_TAG_2D
.ih_b:
    LD B, 78
    LD C, 1
    CALL INFO_DRAW_STR

    CALL DRAW_MINIMAP

    ; Compass Rose + Dir + Coords
    LD HL, STR_COMP_N
    LD B, 90
    LD C, 11
    CALL INFO_DRAW_STR
    LD HL, STR_COMP_WE
    LD B, 78
    LD C, 19
    CALL INFO_DRAW_STR
    LD HL, STR_COMP_S
    LD B, 90
    LD C, 27
    CALL INFO_DRAW_STR
    LD HL, STR_FAC
    LD B, 77
    LD C, 38
    CALL INFO_DRAW_STR
    LD A, (PL_DIR)
    LD E, A
    LD D, 0
    LD HL, DIR_CHAR_TBL
    ADD HL, DE
    LD A, (HL)
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    CALL INFO_DRAW_STR
    LD A, (PL_X)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 77
    LD C, 47
    CALL INFO_DRAW_STR
    LD HL, STR_COMMA
    CALL INFO_DRAW_STR
    LD A, (PL_Y)
    CALL FMT_DEC2
    LD HL, NUM_STR
    CALL INFO_DRAW_STR

    LD A, $AA
    LD C, 61
    CALL INFO_DRAW_HLINE

    ; --- BANK 1: HERO INFORMATION WINDOW ---
    LD HL, STR_HERO
    LD B, 4
    LD C, 65
    CALL INFO_DRAW_STR
    LD HL, STR_LV
    LD B, 74
    LD C, 65
    CALL INFO_DRAW_STR
    LD A, (PL_LV)
    CALL FMT_DEC2
    LD HL, NUM_STR
    CALL INFO_DRAW_STR

    LD HL, STR_HP
    LD B, 4
    LD C, 73
    CALL INFO_DRAW_STR
    LD A, (PL_HP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 36
    LD C, 73
    CALL INFO_DRAW_STR
    LD HL, STR_SLASH
    CALL INFO_DRAW_STR
    LD A, (PL_MHP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    CALL INFO_DRAW_STR

    LD HL, STR_ATK
    LD B, 4
    LD C, 81
    CALL INFO_DRAW_STR
    LD A, (PL_ATK)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 36
    LD C, 81
    CALL INFO_DRAW_STR
    LD HL, STR_DEF
    LD B, 60
    LD C, 81
    CALL INFO_DRAW_STR
    LD A, (PL_DEF)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 88
    LD C, 81
    CALL INFO_DRAW_STR

    LD HL, STR_EXP
    LD B, 4
    LD C, 89
    CALL INFO_DRAW_STR
    LD HL, (PL_EXP)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 36
    LD C, 89
    CALL INFO_DRAW_STR
    LD HL, STR_SLASH
    CALL INFO_DRAW_STR
    LD HL, (PL_NEXT)
    CALL FMT_DEC3
    LD HL, NUM_STR
    CALL INFO_DRAW_STR

    LD HL, STR_POT
    LD B, 4
    LD C, 97
    CALL INFO_DRAW_STR
    LD A, (PL_POT)
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 36
    LD C, 97
    CALL INFO_DRAW_STR
    LD A, (PL_RELIC)
    OR A
    JR NZ, .id_seal
    LD HL, STR_KEY
    LD B, 60
    LD C, 97
    CALL INFO_DRAW_STR
    LD A, (PL_KEY)
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 88
    LD C, 97
    CALL INFO_DRAW_STR
    JR .id_r13
.id_seal:
    LD HL, STR_SEAL_OK
    LD B, 64
    LD C, 97
    CALL INFO_DRAW_STR

.id_r13:
    LD A, (G_MODE)
    CP 1
    JR Z, .id_foe
    LD HL, STR_GOLD
    LD B, 4
    LD C, 105
    CALL INFO_DRAW_STR
    LD HL, (PL_GOLD)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 44
    LD C, 105
    CALL INFO_DRAW_STR
    JR .id_r14
.id_foe:
    LD HL, STR_FOE_HP
    LD B, 4
    LD C, 105
    CALL INFO_DRAW_STR
    LD A, (EN_HP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 44
    LD C, 105
    CALL INFO_DRAW_STR
    LD HL, STR_SLASH
    CALL INFO_DRAW_STR
    LD A, (EN_MHP)
    CALL FMT_DEC2
    LD HL, NUM_STR
    CALL INFO_DRAW_STR

.id_r14:
    LD A, (G_VIEW)
    OR A
    LD HL, STR_V_STN
    JR Z, .id_v
    LD HL, STR_V_WIR
.id_v:
    LD B, 4
    LD C, 113
    CALL INFO_DRAW_STR
    LD A, (G_BGM_ON)
    OR A
    LD HL, STR_BGM1
    JR NZ, .id_b
    LD HL, STR_BGM0
.id_b:
    LD B, 60
    LD C, 113
    CALL INFO_DRAW_STR

    LD A, $FF
    LD C, 124
    CALL INFO_DRAW_HLINE

    DI
    LD HL, VRAM_PGT0 + $0400
    LD DE, RAM_INFO_B0
    CALL UPLOAD_896B
    LD HL, VRAM_PGT1 + $0400
    LD DE, RAM_INFO_B1
    CALL UPLOAD_896B
    EI
    RET

; ============================================================================
; BOTTOM MESSAGE WINDOW (Bank 2: 256x64px, 4-Line 60-Col Typewriter!)
; ============================================================================
INIT_MSG_WINDOW:
    LD HL, VRAM_PCT2
    LD BC, 2048
    LD A, $E1
    DI
    CALL VDP_FILLVM
    LD HL, VRAM_PCT2 + 8
    LD BC, 72
    LD A, $F1
    CALL VDP_FILLVM
    LD HL, VRAM_PCT2 + 4*256
    LD BC, 256
    LD A, $F1
    CALL VDP_FILLVM
    EI

    LD HL, RAM_MSG_PGT
    LD DE, RAM_MSG_PGT + 1
    LD BC, 2047
    LD (HL), 0
    LDIR

    LD HL, RAM_MSG_PGT + 3
    LD B, 32
    LD DE, 8
.mt_lp:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .mt_lp
    LD HL, RAM_MSG_PGT + 8
    LD B, 72
.mcl:
    LD (HL), 0
    INC HL
    DJNZ .mcl
    LD HL, STR_MSG_HDR
    LD B, 10
    LD C, 1
    CALL MSG_DRAW_STR

    LD HL, RAM_MSG_PGT + 5*256 + 4
    LD B, 32
    LD DE, 8
.md_lp:
    LD (HL), $AA
    ADD HL, DE
    DJNZ .md_lp

    LD HL, RAM_MSG_PGT + 7*256 + 4
    LD B, 32
    LD DE, 8
.mb_lp:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .mb_lp

    CALL MSG_DRAW_CTRL_2D
    CALL MSG_UPLOAD_ALL
    RET

MSG_DRAW_CTRL_2D:
    LD HL, STR_CTRL_2D
    JR MSG_SET_CTRL_BAR
MSG_DRAW_CTRL_3D:
    LD HL, STR_CTRL_3D
    JR MSG_SET_CTRL_BAR
MSG_DRAW_CTRL_BAT:
    LD HL, STR_CTRL_BAT
MSG_SET_CTRL_BAR:
    PUSH HL
    LD HL, RAM_MSG_PGT + 6*256
    LD DE, RAM_MSG_PGT + 6*256 + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    POP HL
    LD B, 6
    LD C, 49
    CALL MSG_DRAW_STR
    LD HL, RAM_MSG_PGT + 6*256
    LD DE, VRAM_PGT2 + 6*256
    LD BC, 256
    DI
    CALL VDP_LDIRVM
    EI
    RET

MSG_PLOT_CHAR:
    SUB 32
    JR NC, .m1
    XOR A
.m1:
    CP 64
    JR C, .m2
    XOR A
.m2:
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
    CP 250
    JR NC, .mdn
    PUSH BC
    LD A, B
    AND 7
    LD (TMP_3), A
    LD D, 6
.mr_lp:
    PUSH DE
    PUSH HL
    LD A, (HL)
    LD H, A
    LD L, 0
    LD A, (TMP_3)
    OR A
    JR Z, .mshd
    LD E, A
.msh:
    SRL H
    RR L
    DEC E
    JR NZ, .msh
.mshd:
    PUSH HL
    LD A, C
    AND $38
    RRCA
    RRCA
    RRCA
    ADD A, RAM_MSG_PGT / 256
    LD H, A
    LD A, B
    AND $F8
    LD E, A
    LD A, C
    AND 7
    OR E
    LD L, A
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .mnr
    LD A, B
    CP 248
    JR NC, .mnr
    LD A, E
    LD DE, 8
    ADD HL, DE
    OR (HL)
    LD (HL), A
.mnr:
    POP HL
    INC HL
    INC C
    POP DE
    DEC D
    JR NZ, .mr_lp
    POP BC
.mdn:
    LD A, (TMP_2)
    INC A
    ADD A, B
    LD B, A
    RET

MSG_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL MSG_PLOT_CHAR
    POP HL
    INC HL
    JR MSG_DRAW_STR

MSG_UPLOAD_ALL:
    LD HL, VRAM_PGT2
    DI
    CALL VDP_SET_WR
    LD HL, RAM_MSG_PGT
    LD C, VDP_DATA
    LD D, 8
.mu_lp:
    LD B, 0
    OTIR
    DEC D
    JR NZ, .mu_lp
    EI
    RET

MSG_UPLOAD_16B:
    LD A, C
    AND $38
    RRCA
    RRCA
    RRCA
    LD D, A
    LD A, B
    AND $F8
    LD L, A
    LD A, D
    ADD A, VRAM_PGT2 / 256
    LD H, A
    DI
    CALL VDP_SET_WR
    LD A, D
    ADD A, RAM_MSG_PGT / 256
    LD H, A
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    RET

MSG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 180
    LDIR
    POP HL
    LD DE, LOG_BUF_3
    LD BC, 59
.msc:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .msc
    XOR A
    LD (DE), A
    RET

MSG_CLEAR_LINES:
    LD HL, RAM_MSG_PGT + 256
    LD DE, RAM_MSG_PGT + 257
    LD BC, 1023
    LD (HL), 0
    LDIR
    RET

MSG_PUSH_INSTANT:
    CALL MSG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    CALL MSG_CLEAR_LINES
    LD HL, LOG_BUF_0
    LD B, 6
    LD C, 10
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 6
    LD C, 18
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 6
    LD C, 26
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_3
    LD B, 6
    LD C, 34
    CALL MSG_DRAW_STR
    LD HL, RAM_MSG_PGT + 256
    LD DE, VRAM_PGT2 + 256
    LD BC, 1024
    DI
    CALL VDP_LDIRVM
    EI
    RET

MSG_PUSH:
    CALL MSG_SHIFT_IN
    CALL MSG_CLEAR_LINES
    LD HL, LOG_BUF_0
    LD B, 6
    LD C, 10
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 6
    LD C, 18
    CALL MSG_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 6
    LD C, 26
    CALL MSG_DRAW_STR
    LD HL, RAM_MSG_PGT + 256
    LD DE, VRAM_PGT2 + 256
    LD BC, 1024
    DI
    CALL VDP_LDIRVM
    EI
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 6
    LD (TW_X), A
    LD A, 34
    LD (TW_Y), A
    RET

MSG_TICK:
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
    LD HL, LOG_BUF_3
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .twe
    PUSH AF
    LD A, (TW_X)
    LD B, A
    LD (TMP_0), A
    LD A, (TW_Y)
    LD C, A
    POP AF
    CALL MSG_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL MSG_UPLOAD_16B
    RET
.twe:
    XOR A
    LD (TW_ACTIVE), A
    RET

; ============================================================================
; INPUTS, SCENE-ADAPTIVE 2CH PSG BGM & SFX, LOW-LEVEL HELPERS
; ============================================================================
EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

READ_INPUTS:
    LD HL, V_KEY_L
    LD DE, V_KEY_L + 1
    LD BC, 9
    LD (HL), 0
    LDIR

    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r81
    LD A, 1
    LD (V_KEY_A), A
.r81:
    BIT 4, B
    JR NZ, .r82
    LD A, 1
    LD (V_KEY_L), A
.r82:
    BIT 5, B
    JR NZ, .r83
    LD A, 1
    LD (V_KEY_U), A
.r83:
    BIT 6, B
    JR NZ, .r84
    LD A, 1
    LD (V_KEY_D), A
.r84:
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (V_KEY_R), A

.r5:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r51
    LD A, 1
    LD (V_KEY_A), A
.r51:
    BIT 5, B
    JR NZ, .r52
    LD A, 1
    LD (V_KEY_B), A
.r52:
    BIT 3, B
    JR NZ, .r4
    LD A, 1
    LD (V_KEY_V), A

.r4:
    LD A, 4
    CALL SNSMAT
    BIT 2, A
    JR NZ, .r3
    LD A, 1
    LD (V_KEY_M), A

.r3:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r7
    LD A, 1
    LD (V_KEY_C), A

.r7:
    LD A, 7
    CALL SNSMAT
    BIT 2, A
    JR NZ, .joy
    LD A, 1
    LD (V_KEY_ESC), A

.joy:
    LD A, 1
    CALL GTSTCK
    CP 1
    JR Z, .ju
    CP 3
    JR Z, .jr
    CP 5
    JR Z, .jd
    CP 7
    JR Z, .jl
    JR .jt1
.ju: LD A, 1
     LD (V_KEY_U), A
     JR .jt1
.jr: LD A, 1
     LD (V_KEY_R), A
     JR .jt1
.jd: LD A, 1
     LD (V_KEY_D), A
     JR .jt1
.jl: LD A, 1
     LD (V_KEY_L), A
.jt1:
    LD A, 1
    CALL GTTRIG
    OR A
    JR Z, .jt2
    LD A, 1
    LD (V_KEY_A), A
.jt2:
    LD A, 2
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_B), A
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
    JR Z, .sf6
    CP 4
    JR Z, .sf4
    CP 3
    JR Z, .sf3
    LD A, 6
    LD (SFX_TMR), A
    RET
.sf6:
    LD A, 2
    LD (SFX_TMR), A
    RET
.sf3:
    LD A, 10
    LD (SFX_TMR), A
    RET
.sf4:
    LD A, 18
    LD (SFX_TMR), A
    RET

RPG_PSG_UPDATE:
    LD A, (G_BGM_ON)
    OR A
    JR Z, .bm_m
    LD A, (G_MODE)
    CP 2
    JR NC, .bm_m

    LD HL, BGM_TMR
    INC (HL)
    LD A, (G_MODE)
    CP 1
    LD A, (HL)
    JR Z, .bm_fast
    AND $17
    JR NZ, .bm_env
    JR .bm_st
.bm_fast:
    AND $0B
    JR NZ, .bm_env
.bm_st:
    LD A, (BGM_STEP)
    INC A
    AND 15
    LD (BGM_STEP), A
    LD E, A
    LD D, 0
    ; Scene-adaptive melody: Town/Overworld (heroic major) vs 3D Crypt (dark minor)!
    LD A, (G_SCENE)
    CP 2
    LD HL, MEL_FIELD_LO
    JR NZ, .bm_m1
    LD HL, MEL_CRYPT_LO
.bm_m1:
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
    LD A, (BGM_STEP)
    SRL A
    LD E, A
    LD D, 0
    LD HL, BASS_RPG_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, 3
    CALL PSG_OUT
    LD A, 9
    LD E, 4
    CALL PSG_OUT
    JR .sfx_go
.bm_env:
    CP 12
    JR NZ, .sfx_go
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    JR .sfx_go
.bm_m:
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 0
    CALL PSG_OUT

.sfx_go:
    LD A, (SFX_TMR)
    OR A
    JP Z, .s_off
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 1
    JP Z, .s1
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    CP 5
    JP Z, .s5
    LD A, 4
    LD E, $B0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 7
    CALL PSG_OUT
    RET
.s1:
    LD A, 4
    LD E, $50
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3:
    LD A, C
    ADD A, A
    ADD A, $22
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4:
    LD A, C
    ADD A, $16
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s5:
    LD A, 4
    LD E, $D0
    CALL PSG_OUT
    LD A, 5
    LD E, 3
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $34
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 4
    CALL PSG_OUT
    RET
.s_off:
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

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT_BUF
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
    RET

FMT_DEC3:
    PUSH BC
    LD IX, NUM_STR
    LD DE, 100
    CALL .f3d
    LD DE, 10
    CALL .f3d
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), 0
    POP BC
    RET
.f3d:
    LD B, '0'
.f3l:
    OR A
    SBC HL, DE
    JR C, .f3o
    INC B
    JR .f3l
.f3o:
    ADD HL, DE
    LD (IX+0), B
    INC IX
    RET

FMT_DEC2:
    PUSH BC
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
    POP BC
    RET

; ============================================================================
; TABLES & SCENARIO STRINGS
; ============================================================================
{y_tbl_asm}

FRONT_YT_TBL:   DB 21, 35, 42, 49
FRONT_H_TBL:    DB 70, 42, 28, 14

HERO_DIR_PAT:   DB 10, 14, 8, 12   ; 0=N(Up), 1=E(Right), 2=S(Down), 3=W(Left)
DIR_CHAR_TBL:   DB "NESW"

; Starry night battle backdrop coordinates (y, col, mask)
STAR_COORDS:
    DB 10, 2, $40,  16, 13, $10,  22, 5, $08,  12, 9, $80
    DB 28, 1, $20,  24, 14, $04,  34, 3, $10,  30, 11, $40

; 4x4 Minimap Cell Glyphs
MM_GLYPH_WALL:   DB $0F, $0D, $0B, $0F
MM_GLYPH_FLOOR:  DB $00, $02, $00, $00
MM_GLYPH_DOOR:   DB $00, $0F, $0F, $00
MM_GLYPH_STAIR:  DB $01, $03, $07, $0F
MM_GLYPH_WATER:  DB $00, $0A, $00, $05
MM_GLYPH_FOREST: DB $04, $0E, $04, $00

; Monster Table (HP, ATK, DEF, EXP, GOLD, pad x3)
MONSTER_TBL:
    DB 10, 4, 1, 8,  14, 0, 0, 0   ; 0: SLIME
    DB 14, 5, 2, 14, 24, 0, 0, 0   ; 1: SKELETON
    DB 24, 8, 3, 22, 40, 0, 0, 0   ; 2: GARGOYLE
    DB 38, 10, 4, 50, 99, 0, 0, 0  ; 3: DARK KNIGHT

MEL_FIELD_LO:
    DB $55, $40, $35, $2B, $35, $40, $55, $6A
    DB $55, $40, $2B, $1F, $2B, $35, $40, $55
MEL_CRYPT_LO:
    DB $7E, $6A, $55, $6A, $7E, $97, $87, $7E
    DB $6A, $55, $4C, $55, $6A, $7E, $87, $97
BASS_RPG_LO:
    DB $AA, $AA, $87, $87, $71, $71, $87, $AA

STR_M_OW:       DB "VALE NOVA", 0
STR_M_TN:       DB "SOLIS TWN", 0
STR_M_B1:       DB "CRYPT B1F", 0
STR_M_B2:       DB "CRYPT B2F", 0
STR_TAG_2D:     DB "[2D]", 0
STR_TAG_STN:    DB "[STN]", 0
STR_TAG_WIR:    DB "[WIR]", 0
STR_COMP_N:     DB "N", 0
STR_COMP_WE:    DB "W + E", 0
STR_COMP_S:     DB "S", 0
STR_FAC:        DB "DIR:", 0
STR_COMMA:      DB ",", 0

STR_HERO:       DB "NOVA HERO", 0
STR_LV:         DB "LV", 0
STR_HP:         DB "HP", 0
STR_ATK:        DB "ATK", 0
STR_DEF:        DB "DEF", 0
STR_EXP:        DB "EXP", 0
STR_POT:        DB "POT", 0
STR_KEY:        DB "KEY", 0
STR_SEAL_OK:    DB "SEAL:OK", 0
STR_GOLD:       DB "GOLD", 0
STR_FOE_HP:     DB "FOE", 0
STR_SLASH:      DB "/", 0
STR_V_STN:      DB "[V]STONE", 0
STR_V_WIR:      DB "[V]WIRE", 0
STR_BGM1:       DB "BGM:ON", 0
STR_BGM0:       DB "BGM:OFF", 0

STR_MSG_HDR:    DB "MESSAGE LOG", 0
STR_CTRL_2D:    DB "[ARROWS]WALK [Z]TALK/ACT [C]HEAL [M]BGM [ESC]RESET", 0
STR_CTRL_3D:    DB "[U/D]STEP [L/R]TURN [Z]ACT [C]HEAL [V]VIEW [M]BGM", 0
STR_CTRL_BAT:   DB "BATTLE: [Z]ATTACK  [X]GUARD  [C]POTION  [DOWN]FLEE", 0

MSG_INTRO0:     DB "> NOVA CHRONICLE - THE SOLAR SEAL HAS BEEN STOLEN!", 0
MSG_INTRO1:     DB "> SPEAK TO THE KING NORTH, OR VISIT INN & ARMORY.", 0
MSG_INTRO2:     DB "> EXIT SOUTH GATE TO EXPLORE THE VALE OF NOVA.", 0
MSG_INTRO3:     DB "> BRAVE THE NORTH 3D CRYPT AND RESTORE THE LIGHT!", 0

MSG_KING_Q1:    DB "> KING: THE DARK KNIGHT TOOK THE SOLAR SEAL NORTH!", 0
MSG_KING_Q2:    DB "> KING: FIND THE IRON KEY IN CRYPT B1F & SLAY HIM!", 0
MSG_ELDER1:     DB "> ELDER: CROSS THE RIVER BRIDGE TO THE RED CRYPT.", 0
MSG_ELDER2:     DB "> ELDER: REST AT THE INN & BUY GEAR AT THE ARMORY!", 0
MSG_ELDER_WIN:  DB "> ELDER: YOU HAVE THE SOLAR SEAL! BRING IT TO KING!", 0
MSG_INN_PAY:    DB "> INN: YOU REST SOUNDLY FOR 10 GOLD. HP RESTORED!", 0
MSG_INN_FREE:   DB "> INN: OUR HERO RESTS FREE OF CHARGE! HP FULL!", 0
MSG_BUY_SWD:    DB "> ARMORY: BOUGHT STEEL SWORD (+3 ATK) FOR 30 GOLD!", 0
MSG_BUY_SHD:    DB "> ARMORY: BOUGHT KNIGHT SHIELD (+3 DEF) FOR 50G!", 0
MSG_BUY_POT:    DB "> ARMORY: BOUGHT HEALING POTION (+1 POT) FOR 20G!", 0
MSG_NEED_30:    DB "> ARMORY: STEEL SWORD (+3 ATK) COSTS 30 GOLD!", 0
MSG_NEED_50:    DB "> ARMORY: KNIGHT SHIELD (+3 DEF) COSTS 50 GOLD!", 0
MSG_NEED_20:    DB "> ARMORY: HEALING POTION COSTS 20 GOLD!", 0
MSG_TN_LOOK:    DB "> QUIET STONE STREETS OF SOLIS CASTLE TOWN.", 0
MSG_OW_LOOK:    DB "> WIND SWEEPS ACROSS THE DARKENED VALE OF NOVA.", 0
MSG_OW_SH_GIFT: DB "> EMERALD SHRINE: HP FULL + RECEIVED FREE POTION!", 0
MSG_OW_CHEST:   DB "> HIDDEN CHEST! FOUND 40 GOLD IN THE WESTERN COVE!", 0

MSG_ENT_TOWN:   DB "> ENTERING SOLIS TOWN. VISIT KING, INN, OR ARMORY.", 0
MSG_ENT_OW:     DB "> STEPPING OUT INTO THE VALE OF NOVA (OVERWORLD).", 0
MSG_ENT_B1F:    DB "> ENTERING ECLIPSE CRYPT B1F (3D VIEW! [V] TOGGLE).", 0
MSG_EXIT_CRYPT: DB "> CLIMBED OUT OF THE CRYPT BACK TO THE OVERWORLD.", 0

MSG_VIEW_STN:   DB "> 3D VIEW: ARCHITECTURAL 7-COURSE STONE MASONRY.", 0
MSG_VIEW_WIR:   DB "> 3D VIEW: CLASSIC MONOCHROME WIREFRAME.", 0
MSG_BGM_ON:     DB "> 2CH PSG MUSIC: ENABLED.", 0
MSG_BGM_OFF:    DB "> 2CH PSG MUSIC: MUTED.", 0
MSG_BUMP:       DB "> SOLID STONE WALL BLOCKS YOUR PATH.", 0
MSG_DOOR_OPEN:  DB "> CREAK... YOU PUSH OPEN THE HEAVY WOODEN DOOR.", 0
MSG_LOCKED:     DB "> LOCKED IRON DOOR! FIND THE IRON KEY ON B1F!", 0
MSG_UNLOCKED:   DB "> CLANK! THE IRON KEY UNLOCKS THE SANCTUM DOOR!", 0
MSG_INSPECT:    DB "> COLD ANCIENT MASONRY ECHOES IN THE CRYPT.", 0
MSG_DESC_B2:    DB "> DESCENDING TO CRYPT B2F: THE SHADOW SANCTUM...", 0
MSG_ASC_B1:     DB "> ASCENDING BACK TO CRYPT B1F.", 0

MSG_CHEST_KEY:  DB "> TREASURE! FOUND THE IRON KEY FOR B2F SANCTUM!", 0
MSG_CHEST_POT:  DB "> TREASURE! FOUND HEALING POTION & 50 GOLD!", 0
MSG_CHEST_B2:   DB "> TREASURE! FOUND 2 POTIONS & 80 GOLD!", 0
MSG_SHRINE:     DB "> EMERALD SHRINE GLOWS! YOUR HP IS FULLY RESTORED!", 0
MSG_NO_POT:     DB "> NO POTIONS LEFT! BUY MORE AT SOLIS ARMORY.", 0
MSG_HEALED:     DB "> DRANK A POTION! RECOVERED +14 HP.", 0

MSG_ENC_0:      DB "> AN EMERALD SLIME BLOCKS YOUR PATH!", 0
MSG_ENC_1:      DB "> A SKELETON WARRIOR EMERGES FROM THE SHADOWS!", 0
MSG_ENC_2:      DB "> A STONE GARGOYLE SWOOPS DOWN FROM ABOVE!", 0
MSG_ENC_3:      DB "> BOSS! THE DARK KNIGHT GUARDS THE SOLAR SEAL!", 0
MSG_BAT_CMD:    DB "> CHOOSE: [Z]ATTACK  [X]GUARD  [C]POTION  [DOWN]FLEE", 0
MSG_STRIKE:     DB "> YOU STRIKE THE FOE WITH A CLEAN BLOW!", 0
MSG_GUARD:      DB "> SHIELD RAISED! DAMAGE HALVED & NEXT HIT BOOSTED!", 0
MSG_EN_HIT:     DB "> THE MONSTER STRIKES BACK!", 0
MSG_NO_FLEE:    DB "> CANNOT FLEE FROM THE DARK KNIGHT!", 0
MSG_FLED:       DB "> YOU ESCAPED SAFELY FROM BATTLE.", 0
MSG_VICTORY:    DB "> VICTORY! MONSTER DEFEATED - GAINED EXP & GOLD!", 0
MSG_BOSS_WIN:   DB "> THE DARK KNIGHT FALLS! CLAIM THE SOLAR SEAL!", 0
MSG_LVL_UP:     DB "> LEVEL UP!! MAX HP +6, ATK +2, DEF +1, HP FULL!", 0

MSG_RELIC0:     DB "> SOLAR SEAL CLAIMED! LIGHT WARPS YOU TO THE VALE!", 0
MSG_RELIC1:     DB "> RETURN TO SOLIS TOWN & PRESENT IT TO THE KING!", 0
MSG_END0:       DB "> KING: DAWN RETURNS TO NOVA! PRAISE OUR HERO!!", 0
MSG_END1:       DB "> *** NOVA CHRONICLE COMPLETE - CONGRATULATIONS! ***", 0
MSG_END2:       DB "> PRESS [Z / SPACE] OR [ESC] FOR A NEW ADVENTURE.", 0
MSG_DEAD0:      DB "> YOU HAVE FALLEN IN THE ECLIPSE OF NOVA...", 0
MSG_DEAD1:      DB "> PRESS [Z / SPACE] OR [ESC] TO TRY AGAIN.", 0

; ============================================================================
; BINARY ASSETS (Page 1 @ $6900 + Page 2 @ $8000)
; ============================================================================
    ORG $6E00
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
DATA_FRAME_PGT:
    INCBIN "build/d3d_assets/d3d_frame_pgt.bin"
DATA_FRAME_PCT:
    INCBIN "build/d3d_assets/d3d_frame_pct.bin"
DATA_TILES2D_PGT:
    INCBIN "build/rpg_assets/rpg_tiles2d_pgt.bin"
DATA_TILES2D_PCT:
    INCBIN "build/rpg_assets/rpg_tiles2d_pct.bin"
DATA_SGT:
    INCBIN "build/rpg_assets/rpg_sgt.bin"
DATA_MAPS:
    INCBIN "build/rpg_assets/rpg_maps.bin"
DATA_FRONTWALLS:
    INCBIN "build/d3d_assets/d3d_frontwalls.bin"

    ORG $8000
DATA_SIDEWALLS:
    INCBIN "build/d3d_assets/d3d_sidewalls.bin"
DATA_OBJECTS:
    INCBIN "build/d3d_assets/d3d_objects.bin"
"""


def build_rpg():
    src = make_rpg_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_rpg_classic.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    assert syms["MSG_DEAD1"] + 64 < syms["DATA_FONT_SLIM"], f"Code overflow into $6E00: {syms[chr(77)+chr(83)+chr(71)+chr(95)+chr(68)+chr(69)+chr(65)+chr(68)+chr(49)]:04X}"
    assert syms["DATA_FRONTWALLS"] + 2472 < 0x8000, "Page1 data overflow into $8000"
    rom_path = os.path.join(BASE_DIR, "build", "pj06_rpg_classic.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    # Exact used bytes across both 16KB banks
    code_end = max((i for i in range(0x2E00) if rom[i] != 0), default=0) + 1
    p1_data_end = max((i for i in range(0x2E00, 0x4000) if rom[i] != 0), default=0x2E00) - 0x2E00 + 1
    p2_data_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    total_used = code_end + p1_data_end + p2_data_end
    print(
        f"Built pj06_rpg_classic.rom: {len(rom)}B (code={code_end}B + p1data={p1_data_end}B + p2data={p2_data_end}B = "
        f"{total_used}B / 32768B = {total_used/32768*100:.1f}%, free={32768-total_used}B)"
    )


if __name__ == "__main__":
    build_rpg()
