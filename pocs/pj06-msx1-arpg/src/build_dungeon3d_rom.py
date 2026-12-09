#!/usr/bin/env python3
"""
PJ06 LABYRINTH 3D - WIREFRAME & STONE-WALL EDITIONS
Builds TWO verified MSX1 SCREEN 2 32KB Flat ROMs sharing the unified 3D Dungeon RPG engine:
  1) build/pj06_dungeon3d_wire.rom  - Classic Wizardry-style Monochrome Wireframe + 3 Accents (default WIRE)
  2) build/pj06_dungeon3d_stone.rom - Architectural 1-Bit Depth-Shaded Stone Masonry + 3 Accents (default STONE)
Both ROMs feature live [V] switching between WIRE and STONE so styles can be compared on the spot!

Architecture (256x192 SCREEN 2, 3-Window + Auto-Map Layout, 0 Color Clash):
  - Left Upper  (144x128px, cols 0..17, rows 0..15): Framed 128x112 First-Person 3D Viewport (Bank 0+1 tiles 16..127)
  - Right Top   (112x64px,  cols 18..31, rows 0..7): 16x12 Full-Floor Auto-Map (4x4px/cell) + Compass + Coords + HW Sprites
  - Right Bot   (112x64px,  cols 18..31, rows 8..15): Explorer Information Window (LV, HP, ATK/DEF, EXP, POT, KEY, GOLD)
  - Bottom Full (256x64px,  cols 0..31, rows 16..23): Bank-2 4-Line 60-Col Typewriter Message Window + Controls Bar
  - Full 3-Floor Dungeon (B1F Crypt, B2F Sunken Vault, B3F Shadow Sanctum), 4 First-Person Monsters, Boss & Crown Relic!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler


def make_y_tables_asm():
    """Generates exact 112-entry Y -> RAM_VIEW_PGT address table ($C000/$C380) for cols 0..15."""
    lines = ["Y_TO_PGT_TBL:"]
    words = []
    for y in range(112):
        row = y >> 3
        ly = y & 7
        if row < 7:
            addr = 0xC000 + row * 128 + ly
        else:
            addr = 0xC380 + (row - 7) * 128 + ly
        words.append(f"${addr:04X}")
    for i in range(0, 112, 8):
        lines.append("    DW " + ", ".join(words[i:i + 8]))
    return "\n".join(lines)


def make_dungeon3d_z80(default_view=0, edition_tag="STONE"):
    y_tbl_asm = make_y_tables_asm()
    return f"""; PJ06 LABYRINTH 3D ({edition_tag} EDITION) - MSX1 SCREEN 2 32KB Flat ROM
; Default View Mode: {default_view} (0=STONE, 1=WIRE) - Live toggleable with [V]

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

; --- VRAM Map ---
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
; 3D Viewport 128x112 bitmap (tiles 16..127 in Bank 0 & Bank 1 -> VRAM +$0080..+$03FF)
RAM_VIEW_B0 EQU $C000       ; 896B (y=0..55, 16 cols x 7 rows x 8B)
RAM_VIEW_B1 EQU $C380       ; 896B (y=56..111)
RAM_VCL_B0  EQU $C700       ; 896B PCT exact +$0700 from RAM_VIEW_B0!
RAM_VCL_B1  EQU $CA80       ; 896B PCT exact +$0700 from RAM_VIEW_B1!
; Right Pane (14 cols x 16 rows, tiles 128..239 -> VRAM +$0400..+$077F)
RAM_INFO_B0 EQU $CE00       ; 896B (Minimap + Compass)
RAM_INFO_B1 EQU $D180       ; 896B (Information Window)
; Bottom Message Window (Bank 2, tiles 0..255)
RAM_MSG_PGT EQU $D500       ; 2048B ($D500..$DCFF)
RAM_PNT_BUF EQU $DD00       ; 768B  ($DD00..$DFFF)
; 3 Dungeon Floors live state (3 x 192B = 576B; bit7=EXPLORED, bit6=OPEN/LOOTED, low4=type)
RAM_MAP_VIS EQU $E000       ; 576B  ($E000..$E23F)
; 4-Line 60-Col Message Log Buffers
LOG_BUF_0   EQU $E280       ; 60B
LOG_BUF_1   EQU $E2BC       ; 60B
LOG_BUF_2   EQU $E2F8       ; 60B
LOG_BUF_3   EQU $E334       ; 60B

; --- Variables ($E400-$E4FF) ---
V_FRAME     EQU $E400
V_RNG       EQU $E402       ; 2B LFSR PRNG
V_KEY_L     EQU $E404
V_KEY_R     EQU $E405
V_KEY_U     EQU $E406
V_KEY_D     EQU $E407
V_KEY_A     EQU $E408       ; Z / SPACE
V_KEY_B     EQU $E409       ; X
V_KEY_C     EQU $E40A       ; C (Potion)
V_KEY_V     EQU $E40B       ; V (Toggle STONE / WIRE)
V_KEY_M     EQU $E40C       ; M (Toggle BGM)
V_KEY_ESC   EQU $E40D       ; ESC (Reset)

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

G_MODE      EQU $E420       ; 0=EXPLORE, 1=BATTLE, 2=VICTORY, 3=GAMEOVER
G_VIEW      EQU $E421       ; 0=STONE, 1=WIRE
G_FLOOR     EQU $E422       ; 0=B1F, 1=B2F, 2=B3F
PL_X        EQU $E423       ; 0..15
PL_Y        EQU $E424       ; 0..11
PL_DIR      EQU $E425       ; 0=N, 1=E, 2=S, 3=W
PL_LV       EQU $E426
PL_HP       EQU $E427
PL_MHP      EQU $E428
PL_ATK      EQU $E429
PL_DEF      EQU $E42A
PL_EXP      EQU $E42C       ; 2B
PL_NEXT     EQU $E42E       ; 2B
PL_GOLD     EQU $E430       ; 2B
PL_POT      EQU $E432
PL_KEY      EQU $E433
PL_GUARD    EQU $E434
PL_STEPS    EQU $E435       ; Encounter step counter

EN_ID       EQU $E438       ; 0=SLIME, 1=SKELETON, 2=GARGOYLE, 3=DARK KNIGHT
EN_HP       EQU $E439
EN_MHP      EQU $E43A
EN_ATK      EQU $E43B
EN_DEF      EQU $E43C
EN_EXP      EQU $E43D
EN_GOLD     EQU $E43E
EN_IS_BOSS  EQU $E43F
EN_FLASH    EQU $E440       ; Battle hit flash timer

G_BGM_ON    EQU $E442
G_VIEW_DRT  EQU $E443       ; 1=redraw 3D viewport & upload
G_INFO_DRT  EQU $E444       ; 1=redraw Right Pane (Minimap + Info) & upload
SFX_TMR     EQU $E445
SFX_TYPE    EQU $E446
BGM_TMR     EQU $E447
BGM_STEP    EQU $E448

TW_ACTIVE   EQU $E44A
TW_IDX      EQU $E44B
TW_X        EQU $E44C
TW_Y        EQU $E44D
TW_TMR      EQU $E44E

; Scratchpad ($E460..$E4AF)
TMP_0       EQU $E460
TMP_1       EQU $E461
TMP_2       EQU $E462
TMP_3       EQU $E463
TMP_4       EQU $E464
TMP_5       EQU $E465
TMP_6       EQU $E466
TMP_7       EQU $E467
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
DYN_MSG     EQU $E490       ; 64B dynamic battle/loot message builder

DEFAULT_VIEW EQU {default_view}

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

    ; Load 8x8 Minimap Landmark Sprites (48B -> VRAM_SGT)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 48
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    ; Build Static 3-Window PNT Once!
    CALL BUILD_STATIC_PNT
    DI
    CALL BLIT_PNT_FULL
    EI

    CALL INIT_INFO_COLORS
    CALL INIT_MSG_WINDOW
    CALL NEW_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_MINIMAP_SAT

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

    ; Redraw 3D Viewport on demand (~1.2 frames via OTIR!)
    LD A, (G_VIEW_DRT)
    OR A
    JR Z, .no_vw
    XOR A
    LD (G_VIEW_DRT), A
    CALL RENDER_3D_VIEW
    CALL UPLOAD_3D_VIEW
.no_vw:

    ; Redraw Right Pane (Auto-Map + Information Window) on demand
    LD A, (G_INFO_DRT)
    OR A
    JR Z, .no_inf
    XOR A
    LD (G_INFO_DRT), A
    CALL INFO_DRAW_ALL
.no_inf:

    CALL MSG_TICK
    CALL READ_INPUTS

    ; Global [V] Toggle STONE <-> WIREFRAME live!
    LD A, (V_KEY_V)
    LD HL, V_OLD_V
    CALL EDGE_KEY
    OR A
    JR Z, .chk_m
    LD A, (G_VIEW)
    XOR 1
    LD (G_VIEW), A
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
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
    ; Mode 2=VICTORY or 3=GAMEOVER: press [Z/SPACE] to restart
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .after_mode
    CALL NEW_GAME
    JR .after_mode
.m_exp:
    CALL EXPLORE_UPDATE
    JR .after_mode
.m_bat:
    CALL BATTLE_UPDATE

.after_mode:
    CALL D3D_PSG_UPDATE
    JP MAIN_LOOP

; ============================================================================
; NEW GAME INITIALIZATION
; ============================================================================
NEW_GAME:
    ; Clear variables & log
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

    ; Copy 3 pristine 16x12 floor maps (576B) into RAM_MAP_VIS
    LD HL, DATA_FLOORS
    LD DE, RAM_MAP_VIS
    LD BC, 576
    LDIR

    LD HL, $5A3C
    LD (V_RNG), HL

    LD A, DEFAULT_VIEW
    LD (G_VIEW), A
    LD A, 1
    LD (G_BGM_ON), A
    LD (PL_LV), A
    LD A, 24
    LD (PL_HP), A
    LD (PL_MHP), A
    LD A, 6
    LD (PL_ATK), A
    LD A, 2
    LD (PL_DEF), A
    LD HL, 20
    LD (PL_NEXT), HL
    LD A, 2
    LD (PL_POT), A
    XOR A
    LD (G_MODE), A
    LD (G_FLOOR), A
    LD (PL_KEY), A
    LD (PL_DIR), A          ; Face NORTH (0)
    LD A, 1
    LD (PL_X), A
    LD A, 10
    LD (PL_Y), A

    CALL REVEAL_AROUND_PLAYER
    CALL UPDATE_HP_COLOR
    CALL UPDATE_KEY_COLOR
    CALL MSG_DRAW_CTRL_EXPLORE

    LD HL, MSG_BOOT0
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_BOOT1
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_BOOT2
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_BOOT3
    CALL MSG_PUSH

    LD A, 1
    LD (G_VIEW_DRT), A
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

; Get pointer HL to cell (B=x 0..15, C=y 0..11) on current G_FLOOR.
; Returns A = full byte (bit7=explored, bit6=opened, low4=type). Out-of-bounds returns A=1 (WALL).
GET_CELL_RAW:
    LD A, B
    CP 16
    JR NC, .gcr_wall
    LD A, C
    CP 12
    JR NC, .gcr_wall
    ; offset = G_FLOOR * 192 + y * 16 + x
    LD A, (G_FLOOR)
    LD HL, RAM_MAP_VIS
    OR A
    JR Z, .gcr_f0
    LD DE, 192
.gcr_fl:
    ADD HL, DE
    DEC A
    JR NZ, .gcr_fl
.gcr_f0:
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
.gcr_wall:
    LD A, 1
    RET

; Get effective visual/logical cell type (0..9) where OPENED doors/chests/boss become 0 (FLOOR)!
GET_CELL_EFF:
    CALL GET_CELL_RAW
    BIT 6, A
    JR NZ, .gce_open
    AND $0F
    RET
.gce_open:
    XOR A
    RET

; Is cell (B, C) solid for 3D wall rendering? Returns A=1 if Wall(1), Closed Door(2), Locked Door(7); else 0.
; Also preserves tile type in E.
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

; Compute relative grid coordinate from player (PL_X, PL_Y, PL_DIR):
; Input: D = forward steps (0..4), E = right offset (-2..+2 signed byte)
; Output: B = map_x, C = map_y
REL_TO_MAP:
    LD A, (PL_DIR)
    OR A
    JR Z, .rtm_n
    CP 1
    JR Z, .rtm_e
    CP 2
    JR Z, .rtm_s
    ; WEST (3): fwd=(-1,0), right=(0,-1)
    LD A, (PL_X)
    SUB D
    LD B, A
    LD A, (PL_Y)
    SUB E
    LD C, A
    RET
.rtm_n:
    ; NORTH (0): fwd=(0,-1), right=(+1,0)
    LD A, (PL_X)
    ADD A, E
    LD B, A
    LD A, (PL_Y)
    SUB D
    LD C, A
    RET
.rtm_e:
    ; EAST (1): fwd=(+1,0), right=(0,+1)
    LD A, (PL_X)
    ADD A, D
    LD B, A
    LD A, (PL_Y)
    ADD A, E
    LD C, A
    RET
.rtm_s:
    ; SOUTH (2): fwd=(0,+1), right=(-1,0)
    LD A, (PL_X)
    SUB E
    LD B, A
    LD A, (PL_Y)
    ADD A, D
    LD C, A
    RET

; Mark cell (B, C) as EXPLORED (bit 7) if in bounds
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

; Reveal player cell + 4 orthogonal neighbors + 2 cells ahead along sightline!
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
    ; Also reveal cell 1 step ahead (and if not solid, 2 steps ahead + flanks)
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
; STATE 0: EXPLORATION UPDATE
; ============================================================================
EXPLORE_UPDATE:
    ; [C] Drink Potion
    LD A, (V_KEY_C)
    LD HL, V_OLD_C
    CALL EDGE_KEY
    OR A
    JR Z, .eu_l
    CALL DO_USE_POTION
    RET

.eu_l:
    LD A, (V_KEY_L)
    LD HL, V_OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .eu_r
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

.eu_r:
    LD A, (V_KEY_R)
    LD HL, V_OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .eu_u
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

.eu_u:
    LD A, (V_KEY_U)
    LD HL, V_OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .eu_d
    LD D, 1
    LD E, 0
    CALL TRY_STEP_REL
    RET

.eu_d:
    LD A, (V_KEY_D)
    LD HL, V_OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .eu_a
    LD D, $FF               ; -1 step (step backward)
    LD E, 0
    CALL TRY_STEP_REL
    RET

.eu_a:
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    CALL TRY_INTERACT_AHEAD
    RET

; Step to relative offset (D=fwd +1 or -1, E=0)
TRY_STEP_REL:
    CALL REL_TO_MAP
    PUSH BC
    CALL GET_CELL_EFF
    POP BC
    ; Check solid obstacles
    CP 1
    JP Z, .ts_wall
    CP 2
    JP Z, ACT_DOOR
    CP 7
    JP Z, ACT_LDOOR
    CP 8
    JP Z, ACT_BOSS

    ; Move player to (B, C)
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

    ; Check floor feature stepped onto!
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
    JP Z, ACT_STEP_CHEST
    CP 6
    JP Z, ACT_STEP_SHRINE
    CP 9
    JP Z, ACT_CROWN

    ; Random encounter roll after safe steps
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
    CALL START_RANDOM_BATTLE
    RET

.ts_wall:
    LD HL, MSG_BUMP
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET

ACT_DOOR:
    ; Automatically open regular door!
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
    JR NZ, .ts_unlock
    LD HL, MSG_LOCKED
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET
.ts_unlock:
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
    ; Descend floor!
    LD A, (G_FLOOR)
    INC A
    LD (G_FLOOR), A
    CP 1
    JR NZ, .sd_b3
    LD A, 14
    LD (PL_X), A
    LD A, 1
    LD (PL_Y), A
    LD A, 2                 ; Face SOUTH
    LD (PL_DIR), A
    LD HL, MSG_DESC_B2
    JR .sd_go
.sd_b3:
    LD A, 1
    LD (PL_X), A
    LD A, 1
    LD (PL_Y), A
    LD A, 2                 ; Face SOUTH
    LD (PL_DIR), A
    LD HL, MSG_DESC_B3
.sd_go:
    CALL MSG_PUSH
    CALL REVEAL_AROUND_PLAYER
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

ACT_STEP_UP:
    LD A, (G_FLOOR)
    OR A
    RET Z
    DEC A
    LD (G_FLOOR), A
    OR A
    JR NZ, .su_b2
    LD A, 14
    LD (PL_X), A
    LD A, 1
    LD (PL_Y), A
    LD A, 3                 ; Face WEST
    LD (PL_DIR), A
    LD HL, MSG_ASC_B1
    JR .su_go
.su_b2:
    LD A, 1
    LD (PL_X), A
    LD A, 1
    LD (PL_Y), A
    LD A, 2
    LD (PL_DIR), A
    LD HL, MSG_ASC_B2
.su_go:
    CALL MSG_PUSH
    CALL REVEAL_AROUND_PLAYER
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

ACT_STEP_CHEST:
    CALL OPEN_CHEST_AT_BC
    RET

ACT_STEP_SHRINE:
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

ACT_CROWN:
    LD A, 2
    LD (G_MODE), A
    LD HL, MSG_WIN0
    CALL MSG_PUSH_INSTANT
    LD HL, MSG_WIN1
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    RET

TRY_INTERACT_AHEAD:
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
    JR Z, .ia_ch
    CP 6
    JR Z, .ia_sh
    CP 8
    JP Z, ACT_BOSS
    CP 9
    JP Z, ACT_CROWN
    LD HL, MSG_INSPECT
    CALL MSG_PUSH
    LD A, 1
    CALL PLAY_SFX
    RET
.ia_ch:
    CALL OPEN_CHEST_AT_BC
    RET
.ia_sh:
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

OPEN_CHEST_AT_BC:
    CALL GET_CELL_RAW
    SET 6, (HL)             ; Mark chest looted
    LD A, (G_FLOOR)
    OR A
    JR Z, .oc_b1
    CP 1
    JR Z, .oc_b2
    ; B3F Chest: +2 Potions & +80 Gold
    LD HL, PL_POT
    INC (HL)
    INC (HL)
    LD HL, (PL_GOLD)
    LD DE, 80
    ADD HL, DE
    LD (PL_GOLD), HL
    LD HL, MSG_CHEST_B3
    JR .oc_done
.oc_b1:
    ; B1F: if x < 6 -> Bronze Sword (+2 ATK), else +1 Potion & +40G
    LD A, B
    CP 6
    JR NC, .oc_b1b
    LD A, (PL_ATK)
    ADD A, 2
    LD (PL_ATK), A
    LD HL, MSG_CHEST_SWD
    JR .oc_done
.oc_b1b:
    LD HL, PL_POT
    INC (HL)
    LD HL, (PL_GOLD)
    LD DE, 40
    ADD HL, DE
    LD (PL_GOLD), HL
    LD HL, MSG_CHEST_POT
    JR .oc_done
.oc_b2:
    ; B2F: if x < 5 -> IRON KEY! else Iron Shield (+2 DEF)
    LD A, B
    CP 5
    JR NC, .oc_b2b
    LD HL, PL_KEY
    INC (HL)
    CALL UPDATE_KEY_COLOR
    LD HL, MSG_CHEST_KEY
    JR .oc_done
.oc_b2b:
    LD A, (PL_DEF)
    ADD A, 2
    LD (PL_DEF), A
    LD HL, MSG_CHEST_SHD
.oc_done:
    CALL MSG_PUSH
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_VIEW_DRT), A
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
; STATE 1: TURN-BASED FIRST-PERSON 3D BATTLE
; ============================================================================
START_RANDOM_BATTLE:
    XOR A
    LD (EN_IS_BOSS), A
    LD (PL_GUARD), A
    CALL NEXT_RNG
    AND 1
    LD B, A
    LD A, (G_FLOOR)
    ADD A, B                ; B1F: 0/1 (Slime/Skel), B2F: 1/2 (Skel/Garg), B3F: 2 (Garg)
    CP 3
    JR C, .sb_ok
    LD A, 2
.sb_ok:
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
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8 -> 8 bytes per monster record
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
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    CALL MSG_DRAW_CTRL_BATTLE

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

BATTLE_UPDATE:
    ; [Z/SPACE] ATTACK
    LD A, (V_KEY_A)
    LD HL, V_OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .bu_b
    CALL BATTLE_ATTACK
    RET
.bu_b:
    ; [X] GUARD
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
    ; [C] POTION
    LD A, (V_KEY_C)
    LD HL, V_OLD_C
    CALL EDGE_KEY
    OR A
    JR Z, .bu_f
    CALL DO_USE_POTION
    CALL ENEMY_COUNTER
    RET
.bu_f:
    ; [DOWN] FLEE
    LD A, (V_KEY_D)
    LD HL, V_OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (EN_IS_BOSS)
    OR A
    JR Z, .bu_flok
    LD HL, MSG_NO_FLEE
    CALL MSG_PUSH
    LD A, 5
    CALL PLAY_SFX
    RET
.bu_flok:
    XOR A
    LD (G_MODE), A
    LD A, 1
    LD (G_VIEW_DRT), A
    LD (G_INFO_DRT), A
    CALL MSG_DRAW_CTRL_EXPLORE
    LD HL, MSG_FLED
    CALL MSG_PUSH
    LD A, 6
    CALL PLAY_SFX
    RET

BATTLE_ATTACK:
    ; Player damage = max(2, PL_ATK + (guard?3:0) + (rng&1) - EN_DEF)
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
    CALL MSG_DRAW_CTRL_EXPLORE

    ; If boss defeated, clear Boss cell (7, 2) on B3F!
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
    ; Award EXP & GOLD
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

    ; Check Level Up!
    LD HL, (PL_EXP)
    LD DE, (PL_NEXT)
    OR A
    SBC HL, DE
    JR C, .bw_nolv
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
    JR .bw_fin
.bw_nolv:
    LD HL, MSG_VICTORY
    CALL MSG_PUSH
.bw_fin:
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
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
    JR C, .ec_min
    CP 1
    JR NC, .ec_g
.ec_min:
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
    CALL MSG_DRAW_CTRL_EXPLORE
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
; 3D FIRST-PERSON DUNGEON RENDERER (128x112 BITMAP CANVAS, BACK-TO-FRONT!)
; ============================================================================
RENDER_3D_VIEW:
    ; 1) Clear PGT (1792B -> $00) & PCT (1792B -> $E1 Soft Gray on Black)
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

    ; 2) Clean pure black floor & ceiling for calm monochrome depth contrast

.r3d_d4:
    ; --- DEPTH 4 (Horizon y=49..62, h=14) ---
    LD D, 4
    LD E, $FF               ; left(4) -> cols 5..6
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
    LD E, 1                 ; right(4) -> cols 9..10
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
    LD E, 0                 ; center(4) -> cols 7..8
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .r3d_d3
    LD A, 7
    LD B, 2
    LD C, 4
    CALL DRAW_FRONT_AT_DEPTH

.r3d_d3:
    ; --- DEPTH 3 (y=42..69, h=28) ---
    ; Far flanks left2(3) cols 0..1 & right2(3) cols 14..15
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
    LD A, 3                 ; Side wall Left d=3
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
    LD A, 7                 ; Side wall Right d=3
    CALL DRAW_SIDE_BY_IDX
.d3_c:
    LD D, 3
    LD E, 0
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .r3d_d2
    PUSH DE                 ; E = tile type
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
    LD A, 2                 ; Object #2 = Front Door d=3
    CALL DRAW_OBJ_BY_ID

.r3d_d2:
    ; --- DEPTH 2 (y=35..76, h=42) ---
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
    LD A, 2                 ; Side wall Left d=2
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
    LD A, 6                 ; Side wall Right d=2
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
    LD A, 1                 ; Object #1 = Front Door d=2
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d1
.d2_obj:
    ; Non-solid floor/ceiling objects at d=2
    LD A, E
    CP 5                    ; CHEST
    JR NZ, .d2_o3
    LD A, 4
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d1
.d2_o3:
    CP 3                    ; STAIRS DN
    JR NZ, .d2_o4
    LD A, 6
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d1
.d2_o4:
    CP 4                    ; STAIRS UP
    JR NZ, .d2_o6
    LD A, 8
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d1
.d2_o6:
    CP 6                    ; SHRINE
    JR NZ, .r3d_d1
    LD A, 10
    CALL DRAW_OBJ_BY_ID

.r3d_d1:
    ; --- DEPTH 1 (y=21..90, h=70) ---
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
    LD A, 1                 ; Normal Left d=1
    JR .d1_lgo
.d1_ld:
    LD A, 9                 ; Side Door Left d=1
.d1_lgo:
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
    LD A, 5                 ; Normal Right d=1
    JR .d1_rgo
.d1_rd:
    LD A, 11                ; Side Door Right d=1
.d1_rgo:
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
    LD A, 0                 ; Object #0 = Front Door d=1
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_obj:
    LD A, E
    CP 5
    JR NZ, .d1_o3
    LD A, 3                 ; CHEST d=1
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o3:
    CP 3
    JR NZ, .d1_o4
    LD A, 5                 ; STAIRS DN d=1
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o4:
    CP 4
    JR NZ, .d1_o6
    LD A, 7                 ; STAIRS UP d=1
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o6:
    CP 6
    JR NZ, .d1_o8
    LD A, 9                 ; SHRINE d=1
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o8:
    CP 8
    JR NZ, .d1_o9
    LD A, 15                ; DARK KNIGHT visible down sanctum corridor!
    CALL DRAW_OBJ_BY_ID
    JR .r3d_d0
.d1_o9:
    CP 9
    JR NZ, .r3d_d0
    LD A, 11                ; CROWN OF NOVA!
    CALL DRAW_OBJ_BY_ID

.r3d_d0:
    ; --- DEPTH 0 (Immediate Left & Right Side Walls, y=0..111) ---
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
    LD A, 0                 ; Normal Left d=0
    JR .d0_lgo
.d0_ld:
    LD A, 8                 ; Side Door Left d=0
.d0_lgo:
    CALL DRAW_SIDE_BY_IDX
.d0_r:
    LD D, 0
    LD E, 1
    CALL REL_TO_MAP
    CALL IS_CELL_SOLID
    OR A
    JR Z, .r3d_bat
    LD A, E
    CP 2
    JR Z, .d0_rd
    CP 7
    JR Z, .d0_rd
    LD A, 4                 ; Normal Right d=0
    JR .d0_rgo
.d0_rd:
    LD A, 10                ; Side Door Right d=0
.d0_rgo:
    CALL DRAW_SIDE_BY_IDX

.r3d_bat:
    ; If in Battle (G_MODE == 1), draw Active Monster in center of 3D corridor!
    LD A, (G_MODE)
    CP 1
    RET NZ
    ; Skip monster for brief hit-flash blink!
    LD A, (EN_FLASH)
    AND 2
    RET NZ
    LD A, (EN_ID)
    ADD A, 12               ; 12=SLIME, 13=SKELETON, 14=GARGOYLE, 15=DARK KNIGHT
    CALL DRAW_OBJ_BY_ID
    RET

; Draw subtle floor horizon dots at scanline C with pattern A across cols 2..13
DRAW_FLOOR_GUIDE:
    LD (TMP_0), A
    LD A, C
    CALL GET_Y_PGT_HL
    LD DE, 16               ; start col 2
    ADD HL, DE
    LD B, 12
    LD DE, 8
    LD A, (TMP_0)
.dfg_lp:
    LD (HL), A
    PUSH HL
    LD A, H
    ADD A, 7
    LD H, A
    LD (HL), $41            ; Whisper-quiet dark blue-slate dot on black
    POP HL
    LD A, (TMP_0)
    ADD HL, DE
    DJNZ .dfg_lp
    RET

; Lookup scanline A (0..111) -> HL = RAM_VIEW_B0/B1 base addr for col 0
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

; Draw Front Wall Rectangle: A=col_start(0..15), B=n_cols(1..16), C=depth(1..4)
DRAW_FRONT_AT_DEPTH:
    LD (FW_COL), A
    LD A, B
    LD (FW_NCOL), A
    LD A, C
    LD (FW_DEPTH), A

    ; Lookup yT & height from depth 1..4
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

    ; Color: d=1 -> Crisp White ($F1), d=2..4 -> Soft Gray ($E1)
    LD A, (FW_DEPTH)
    CP 1
    LD A, $F1
    JR Z, .fw_cset
    LD A, $E1
.fw_cset:
    LD (FW_COLOR), A
    XOR A
    LD (FW_ROWIDX), A

    ; Lookup pre-rendered 16-col STONE front wall plane pointer for depth 1..4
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
    ; Advance HL by FW_COL * 8
    LD A, (FW_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE

    LD A, (G_VIEW)
    OR A
    JR NZ, .fw_wire_row     ; WIRE mode uses crisp procedural 1px outline!

    ; --- STONE MODE: Blit exact 7-course architectural limestone columns from DATA_FRONTWALLS! ---
    PUSH HL
    LD HL, (PT_PTR)
    LD A, (FW_COL)
    LD E, A
    LD D, 0
    ADD HL, DE
    EX DE, HL               ; DE = src byte pointer for (row, FW_COL)
    POP HL                  ; HL = dest PGT pointer
    LD A, (FW_NCOL)
    LD B, A
    LD C, 0
.fw_sclp:
    LD A, (DE)
    INC DE
    ; Left vertical edge on C == 0
    PUSH DE
    LD D, A
    LD A, C
    OR A
    LD A, D
    JR NZ, .fw_snr
    OR $80
.fw_snr:
    ; Right vertical edge on B == 1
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
    ; Advance PT_PTR to next 16-col row
    LD HL, (PT_PTR)
    LD DE, 16
    ADD HL, DE
    LD (PT_PTR), HL
    JR .fw_next_y

.fw_wire_row:
    LD A, (FW_ROWIDX)
    OR A
    JR Z, .fw_edge_h
    LD B, A
    LD A, (FW_H)
    DEC A
    CP B
    JR Z, .fw_edge_h
    LD E, 0
    JR .fw_cols
.fw_edge_h:
    LD E, $FF
.fw_cols:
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

.fw_next_y:
    LD HL, FW_Y
    INC (HL)
    LD HL, FW_ROWIDX
    INC (HL)
    LD A, (FW_H)
    CP (HL)
    JP NZ, .fw_ylp
    RET

; Draw Pre-Rendered Diagonal Side Wall Patch: A = local index 0..11 (auto adds +12 if WIRE mode!)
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
    ; Header: col_s, n_cols, yT, h, color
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
    ADD HL, DE              ; HL = dest PGT
    EX DE, HL               ; DE = dest PGT
    LD HL, (PT_PTR)         ; HL = src (keep_mask, pix_byte)
    LD A, (PT_NCOL)
    LD B, A
.ds_clp:
    LD C, (HL)              ; keep_mask
    INC HL
    LD A, (DE)
    AND C
    OR (HL)                 ; | pix_byte
    INC HL
    LD (DE), A
    ; If keep_mask != $FF (patch touched this byte), update PCT at DE + $0700!
    LD A, C
    CP $FF
    JR Z, .ds_skc
    PUSH DE
    LD A, D
    ADD A, 7
    LD D, A
    LD A, (PT_COLOR)
    LD (DE), A
    POP DE
.ds_skc:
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

; Draw Pre-Rendered Object / Monster Overlay Patch (per-scanline color!): A = object ID 0..15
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
    ; Header: col_s, n_cols, yT, h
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
    EX DE, HL               ; DE = dest PGT
    LD HL, (PT_PTR)
    LD A, (HL)              ; Per-scanline color byte!
    LD (PT_COLOR), A
    INC HL
    LD A, (PT_NCOL)
    LD B, A
.do_clp:
    LD C, (HL)              ; keep_mask
    INC HL
    LD A, (DE)
    AND C
    OR (HL)                 ; | pix_byte
    INC HL
    LD (DE), A
    LD A, C
    CP $FF
    JR Z, .do_skc
    PUSH DE
    LD A, D
    ADD A, 7
    LD D, A
    LD A, (PT_COLOR)
    LD (DE), A
    POP DE
.do_skc:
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

; Fast OTIR Upload of 128x112 3D Viewport (PGT0/1 + PCT0/1 at tiles 16..127 -> +$0080, 896B each)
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
    OTIR                    ; 256B
    OTIR                    ; 512B
    OTIR                    ; 768B
    LD B, 128
    OTIR                    ; 896B!
    RET

; ============================================================================
; STATIC 3-WINDOW PNT BUILDER (16x14 Viewport + 14x16 Right Pane + 32x8 Msg)
; ============================================================================
BUILD_STATIC_PNT:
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

    ; 2) Map Left 3D Viewport Inner 16x14 (cols 1..16, rows 1..14) -> tiles 16..127 in Bank 0 & Bank 1!
    ; Bank 0 rows 1..7 (7 rows x 16 cols = tiles 16..127)
    LD D, 1                 ; screen row 1..7
    LD E, 16                ; starting tile 16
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

    ; Bank 1 rows 8..14 (7 rows x 16 cols = tiles 16..127)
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

    ; 3) Map Right Pane (cols 18..31, rows 0..15) -> tiles 128..239 in Bank 0 & Bank 1!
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

    ; 4) Map Bottom Message Window (Bank 2, rows 16..23) -> tiles 0..255!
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
; RIGHT PANE: AUTO-MAP MINIMAP (BANK 0) + INFORMATION WINDOW (BANK 1)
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

    ; Row 0: MAP B1F Header Crisp White ($F1)
    LD A, 0
    LD B, 0
    LD D, 9
    LD E, $F1
    CALL INFO_SET_ROW_COL
    ; Row 8: EXPLORER + LV Crisp White ($F1)
    LD A, 8
    LD B, 0
    LD D, 14
    LD E, $F1
    CALL INFO_SET_ROW_COL
    ; Live numeric values on rows 9..13 in Crisp White ($F1)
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
    LD E, $81               ; Red low-HP alert!
    JR C, .uhp_go
    LD E, $F1               ; Crisp White normal HP
.uhp_go:
    LD A, 9
    LD B, 4
    LD D, 10
    CALL INFO_SET_ROW_COL
    RET

UPDATE_KEY_COLOR:
    LD A, (PL_KEY)
    OR A
    LD E, $F1
    JR Z, .uk_go
    LD E, $B1               ; Amber Gold when Key is held!
.uk_go:
    LD A, 12
    LD B, 9
    LD D, 5
    CALL INFO_SET_ROW_COL
    RET

; Compute RAM address in RAM_INFO_B0 ($CE00) / RAM_INFO_B1 ($D180) for (B=x 0..111, C=y 0..127)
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

; Render 16x12 Auto-Map at Right Pane x=8..71, y=8..55 (4x4px per cell, Bank 0 cols 1..8, rows 1..6!)
DRAW_MINIMAP:
    ; Subtle 1px box around 64x48 minimap (top y=7, bottom y=56, left x=7, right x=72)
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
    ; Left & right vertical box lines (x=7 in col 0 bit0=$01, x=72 in col 9 bit7=$80) for y=8..55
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

    ; Stamp all 16x12 explored cells!
    XOR A
    LD (TMP_0), A           ; my = 0..11
.mm_y:
    XOR A
    LD (TMP_1), A           ; mx = 0..15
.mm_x:
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL GET_CELL_RAW
    BIT 7, A                ; Explored?
    JR Z, .mm_nx
    ; Determine 4x4 glyph pointer DE
    BIT 6, A
    JR NZ, .mm_fl           ; Opened door/chest -> floor
    AND $0F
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
    CP 5
    JR Z, .mm_ch
    CP 6
    JR Z, .mm_sh
    JR .mm_fl
.mm_wl:
    LD DE, MM_GLYPH_WALL
    JR .mm_stmp
.mm_dr:
    LD DE, MM_GLYPH_DOOR
    JR .mm_stmp
.mm_st:
    LD DE, MM_GLYPH_STAIR
    JR .mm_stmp
.mm_ch:
    LD DE, MM_GLYPH_CHEST
    JR .mm_stmp
.mm_sh:
    LD DE, MM_GLYPH_SHRINE
    JR .mm_stmp
.mm_fl:
    LD DE, MM_GLYPH_FLOOR
.mm_stmp:
    ; Compute pixel coords: x = 8 + mx*4, y = 8 + my*4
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
    CALL INFO_CALC_ADDR     ; HL = Bank 0 RAM addr for top row of 4x4 cell
    POP DE
    LD A, (TMP_1)
    AND 1
    JR NZ, .mm_lo
    ; Upper nibble (left half of 8px tile)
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
    ; Lower nibble (right half of 8px tile)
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

; Update Hardware Sprites over Minimap (Player White Arrow + Discovered Emerald Stairs + Amber Chests!)
UPDATE_MINIMAP_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR

    ; Sprite 0: Player Directional Arrow (Crisp White $0F, subtle blink every 16f)
    LD A, (PL_Y)
    ADD A, A
    ADD A, A
    ADD A, 7                ; 8 + y*4 - 1
    OUT (VDP_DATA), A
    LD A, (PL_X)
    ADD A, A
    ADD A, A
    ADD A, 152              ; (18+1)*8 = 152
    OUT (VDP_DATA), A
    LD A, (PL_DIR)          ; pat 0=N, 1=E, 2=S, 3=W
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND $10
    LD A, 15                ; Bright White
    JR Z, .sat_pc
    LD A, 11                ; Gentle warm Amber pulse so player cursor pops instantly!
.sat_pc:
    OUT (VDP_DATA), A

    ; Scan current floor for discovered Stairs (Emerald $03) & unlooted Chests (Amber $0B) (up to 6 landmarks)
    LD D, 6                 ; max landmark sprites
    XOR A
    LD (TMP_0), A           ; y=0..11
.sat_y:
    XOR A
    LD (TMP_1), A           ; x=0..15
.sat_x:
    LD A, D
    OR A
    JR Z, .sat_end
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_0)
    LD C, A
    CALL GET_CELL_RAW
    BIT 7, A                ; Explored?
    JR Z, .sat_nx
    BIT 6, A                ; Looted?
    JR NZ, .sat_nx
    AND $0F
    CP 3                    ; STAIRS DN
    JR Z, .sat_st
    CP 4                    ; STAIRS UP
    JR Z, .sat_st
    CP 5                    ; CHEST
    JR Z, .sat_ch
    CP 6                    ; SHRINE
    JR Z, .sat_st
    CP 9                    ; CROWN
    JR Z, .sat_ch
    JR .sat_nx
.sat_st:
    LD E, 4                 ; pat 4 (stairs)
    LD C, 3                 ; Emerald
    JR .sat_emit
.sat_ch:
    LD E, 5                 ; pat 5 (chest)
    LD C, 11                ; Amber
.sat_emit:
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
    DEC D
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

INFO_DRAW_ALL:
    ; Clear both 896B Right Pane banks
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

    ; --- BANK 0: AUTO-MAP + COMPASS ---
    LD HL, STR_MAP_HDR
    LD B, 4
    LD C, 1
    CALL INFO_DRAW_STR
    LD A, (G_FLOOR)
    ADD A, '1'
    LD (NUM_STR), A
    LD A, 'F'
    LD (NUM_STR + 1), A
    XOR A
    LD (NUM_STR + 2), A
    LD HL, NUM_STR
    CALL INFO_DRAW_STR

    ; View Mode Tag right of MAP B1F
    LD A, (G_VIEW)
    OR A
    LD HL, STR_TAG_STN
    JR Z, .id_vt
    LD HL, STR_TAG_WIR
.id_vt:
    LD B, 78
    LD C, 1
    CALL INFO_DRAW_STR

    CALL DRAW_MINIMAP

    ; Compass Rose & Coords beside minimap (x=76..108)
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

    ; Active Facing & Coords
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

    ; Divider between Minimap and Information Window at y=61
    LD A, $AA
    LD C, 61
    CALL INFO_DRAW_HLINE

    ; --- BANK 1: EXPLORER INFORMATION WINDOW ---
    ; Row 8 (y=65): EXPLORER   LV XX
    LD HL, STR_EXPLORER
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

    ; Row 9 (y=73): HP  XX/XX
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

    ; Row 10 (y=81): ATK XX  DEF XX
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

    ; Row 11 (y=89): EXP XXX/XXX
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

    ; Row 12 (y=97): POT X   KEY X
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

    ; Row 13 (y=105): GOLD XXX (or ENEMY HP in Battle!)
    LD A, (G_MODE)
    CP 1
    JR Z, .id_ehp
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
.id_ehp:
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
    ; Row 14 (y=113): [V]STONE/WIRE + BGM:ON/OFF
    LD A, (G_VIEW)
    OR A
    LD HL, STR_V_STN
    JR Z, .id_vs
    LD HL, STR_V_WIR
.id_vs:
    LD B, 4
    LD C, 113
    CALL INFO_DRAW_STR
    LD A, (G_BGM_ON)
    OR A
    LD HL, STR_BGM1
    JR NZ, .id_bg
    LD HL, STR_BGM0
.id_bg:
    LD B, 60
    LD C, 113
    CALL INFO_DRAW_STR

    ; Bottom hairline at y=124
    LD A, $FF
    LD C, 124
    CALL INFO_DRAW_HLINE

    ; Upload Bank 0 & Bank 1 Right Pane (896B each -> +$0400)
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
; BOTTOM MESSAGE WINDOW ENGINE (Bank 2: 256x64px, 4-Line 60-Col Typewriter!)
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

    ; Top hairline at y=3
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

    ; Subtle dotted divider at row 5 (y=44)
    LD HL, RAM_MSG_PGT + 5*256 + 4
    LD B, 32
    LD DE, 8
.md_lp:
    LD (HL), $AA
    ADD HL, DE
    DJNZ .md_lp

    ; Bottom hairline at row 7 (y=60)
    LD HL, RAM_MSG_PGT + 7*256 + 4
    LD B, 32
    LD DE, 8
.mb_lp:
    LD (HL), $FF
    ADD HL, DE
    DJNZ .mb_lp

    CALL MSG_DRAW_CTRL_EXPLORE
    CALL MSG_UPLOAD_ALL
    RET

MSG_DRAW_CTRL_EXPLORE:
    LD HL, STR_CTRL_EXP
    JR MSG_SET_CTRL_BAR
MSG_DRAW_CTRL_BATTLE:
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
; INPUTS, PSG BAROQUE DUNGEON BGM & SFX, LOW-LEVEL HELPERS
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
    ; Row 5: b3=V, b5=X, b7=Z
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
    ; Row 4: b2=M
    LD A, 4
    CALL SNSMAT
    BIT 2, A
    JR NZ, .r3
    LD A, 1
    LD (V_KEY_M), A

.r3:
    ; Row 3: b0=C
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
    LD A, 3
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

D3D_PSG_UPDATE:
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
    AND $1F                 ; Calm brooding minor-key dungeon tempo
    JR NZ, .bm_env
    JR .bm_step
.bm_fast:
    AND $0B                 ; Faster battle tension tempo!
    JR NZ, .bm_env
.bm_step:
    LD A, (BGM_STEP)
    INC A
    AND 15
    LD (BGM_STEP), A
    LD E, A
    LD D, 0
    LD HL, D3D_MEL_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 2
    CALL PSG_OUT
    LD A, 8
    LD E, 5
    CALL PSG_OUT
    LD A, (BGM_STEP)
    SRL A
    LD E, A
    LD D, 0
    LD HL, D3D_BASS_LO
    ADD HL, DE
    LD E, (HL)
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, 4
    CALL PSG_OUT
    LD A, 9
    LD E, 4
    CALL PSG_OUT
    JR .sfx_go
.bm_env:
    CP 14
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
    ; Footstep thud (2)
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
    LD E, $3C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 5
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
; TABLES & STRINGS
; ============================================================================
{y_tbl_asm}

FRONT_YT_TBL:   DB 21, 35, 42, 49
FRONT_H_TBL:    DB 70, 42, 28, 14

; Depth-shaded 1-bit stone masonry patterns (8 bytes per depth d=1..4)
STONE_BRICK_TBL:
    ; d=1 (Crisp foreground ashlar stone blocks)
    DB $00, $7E, $7E, $7E, $00, $E7, $E7, $E7
    ; d=2 (Mid-distance medium stone courses)
    DB $00, $7E, $7E, $00, $00, $E7, $E7, $00
    ; d=3 (Far stone fine dither)
    DB $00, $55, $00, $AA, $00, $55, $00, $AA
    ; d=4 (Deep horizon shadow fog)
    DB $00, $44, $00, $11, $00, $44, $00, $11

; 4x4 Minimap Cell Glyphs (low nibble = 4px row)
MM_GLYPH_WALL:   DB $0F, $0D, $0B, $0F
MM_GLYPH_FLOOR:  DB $00, $02, $00, $00
MM_GLYPH_DOOR:   DB $00, $0F, $0F, $00
MM_GLYPH_STAIR:  DB $01, $03, $07, $0F
MM_GLYPH_CHEST:  DB $06, $0F, $06, $00
MM_GLYPH_SHRINE: DB $04, $0E, $04, $00

; Monster Stats Table (8B/entry: HP, ATK, DEF, EXP, GOLD, pad, pad, pad)
MONSTER_TBL:
    DB 10, 4, 1, 8,  12, 0, 0, 0   ; 0: SLIME
    DB 16, 6, 2, 14, 24, 0, 0, 0   ; 1: SKELETON
    DB 24, 8, 3, 22, 40, 0, 0, 0   ; 2: GARGOYLE
    DB 38, 10, 4, 50, 99, 0, 0, 0  ; 3: DARK KNIGHT (Boss)

DIR_CHAR_TBL:   DB "NESW"

; Minor-key baroque dungeon BGM
D3D_MEL_LO:
    DB $7E, $6A, $55, $6A, $7E, $97, $87, $7E
    DB $6A, $55, $4C, $55, $6A, $7E, $87, $97
D3D_BASS_LO:
    DB $FE, $FE, $D5, $D5, $BE, $BE, $D5, $FE

STR_MAP_HDR:    DB "MAP B", 0
STR_TAG_STN:    DB "[STN]", 0
STR_TAG_WIR:    DB "[WIR]", 0
STR_COMP_N:     DB "N", 0
STR_COMP_WE:    DB "W + E", 0
STR_COMP_S:     DB "S", 0
STR_FAC:        DB "DIR:", 0
STR_COMMA:      DB ",", 0

STR_EXPLORER:   DB "EXPLORER", 0
STR_LV:         DB "LV", 0
STR_HP:         DB "HP", 0
STR_ATK:        DB "ATK", 0
STR_DEF:        DB "DEF", 0
STR_EXP:        DB "EXP", 0
STR_POT:        DB "POT", 0
STR_KEY:        DB "KEY", 0
STR_GOLD:       DB "GOLD", 0
STR_FOE_HP:     DB "FOE", 0
STR_SLASH:      DB "/", 0
STR_V_STN:      DB "[V]STONE", 0
STR_V_WIR:      DB "[V]WIRE", 0
STR_BGM1:       DB "BGM:ON", 0
STR_BGM0:       DB "BGM:OFF", 0

STR_MSG_HDR:    DB "MESSAGE LOG", 0
STR_CTRL_EXP:   DB "[U/D]STEP [L/R]TURN [Z]ACT [C]HEAL [V]VIEW [M]BGM", 0
STR_CTRL_BAT:   DB "BATTLE: [Z]ATTACK  [X]GUARD  [C]POTION  [DOWN]FLEE", 0

MSG_BOOT0:      DB "> LABYRINTH 3D ({edition_tag} EDITION) - 3-FLOOR EXPEDITION.", 0
MSG_BOOT1:      DB "> YOU ENTER THE B1F ENTRY CRYPT. AUTO-MAP IS ACTIVE.", 0
MSG_BOOT2:      DB "> FIND THE IRON KEY ON B2F AND CLAIM THE B3F CROWN!", 0
MSG_BOOT3:      DB "> PRESS [V] ANYTIME TO SWITCH STONE <-> WIREFRAME.", 0

MSG_VIEW_STN:   DB "> VIEW MODE: ARCHITECTURAL STONE MASONRY [STONE].", 0
MSG_VIEW_WIR:   DB "> VIEW MODE: CLASSIC MONOCHROME WIREFRAME [WIRE].", 0
MSG_BGM_ON:     DB "> DUNGEON 2CH PSG BGM: ENABLED.", 0
MSG_BGM_OFF:    DB "> DUNGEON 2CH PSG BGM: MUTED.", 0
MSG_BUMP:       DB "> SOLID STONE WALL BLOCKS YOUR PATH.", 0
MSG_DOOR_OPEN:  DB "> CREAK... YOU PUSH OPEN THE HEAVY WOODEN DOOR.", 0
MSG_LOCKED:     DB "> LOCKED IRON DOOR! YOU NEED THE IRON KEY FROM B2F.", 0
MSG_UNLOCKED:   DB "> CLANK! THE IRON KEY UNLOCKS THE SANCTUM DOOR!", 0
MSG_INSPECT:    DB "> COLD DAMP STONE ECHOES IN THE DARK CORRIDOR.", 0

MSG_DESC_B2:    DB "> DESCENDING TO B2F: THE SUNKEN VAULT...", 0
MSG_DESC_B3:    DB "> DESCENDING TO B3F: THE SHADOW SANCTUM...", 0
MSG_ASC_B1:     DB "> ASCENDING BACK TO B1F: THE ENTRY CRYPT.", 0
MSG_ASC_B2:     DB "> ASCENDING BACK TO B2F: THE SUNKEN VAULT.", 0

MSG_CHEST_SWD:  DB "> TREASURE! FOUND BRONZE SWORD (+2 ATK)!", 0
MSG_CHEST_POT:  DB "> TREASURE! FOUND HEALING POTION & 40 GOLD!", 0
MSG_CHEST_KEY:  DB "> TREASURE! FOUND THE IRON KEY FOR B3F SANCTUM!", 0
MSG_CHEST_SHD:  DB "> TREASURE! FOUND IRON SHIELD (+2 DEF)!", 0
MSG_CHEST_B3:   DB "> TREASURE! FOUND 2 POTIONS & 80 GOLD!", 0
MSG_SHRINE:     DB "> EMERALD SHRINE GLOWS! YOUR HP IS FULLY RESTORED!", 0
MSG_NO_POT:     DB "> NO POTIONS LEFT IN YOUR PACK!", 0
MSG_HEALED:     DB "> DRANK A POTION! RECOVERED +14 HP.", 0

MSG_ENC_0:      DB "> AN EMERALD SLIME OOZES OUT OF THE SHADOWS!", 0
MSG_ENC_1:      DB "> A SKELETON WARRIOR BLOCKS THE CORRIDOR!", 0
MSG_ENC_2:      DB "> A STONE GARGOYLE SWOOPS DOWN WITH RED EYES!", 0
MSG_ENC_3:      DB "> BOSS! THE DARK KNIGHT GUARDS THE ROYAL CROWN!", 0
MSG_BAT_CMD:    DB "> CHOOSE: [Z]ATTACK  [X]GUARD  [C]POTION  [DOWN]FLEE", 0
MSG_STRIKE:     DB "> YOU SLASH THE FOE WITH A CLEAN BLOW!", 0
MSG_GUARD:      DB "> YOU RAISE YOUR SHIELD! NEXT STRIKE POWERED UP!", 0
MSG_EN_HIT:     DB "> THE MONSTER STRIKES BACK!", 0
MSG_NO_FLEE:    DB "> CANNOT FLEE FROM THE DARK KNIGHT!", 0
MSG_FLED:       DB "> YOU SLIP BACK INTO THE CORRIDOR SAFELY.", 0
MSG_VICTORY:    DB "> VICTORY! MONSTER DEFEATED - GAINED EXP & GOLD!", 0
MSG_BOSS_WIN:   DB "> THE DARK KNIGHT FALLS! THE CROWN LIES AHEAD!", 0
MSG_LVL_UP:     DB "> LEVEL UP!! MAX HP +6, ATK +2, DEF +1, HP FULL!", 0

MSG_WIN0:       DB "> YOU CLAIM THE CROWN OF NOVA! LABYRINTH CONQUERED!!", 0
MSG_WIN1:       DB "> PRESS [Z / SPACE] OR [ESC] FOR A NEW EXPEDITION.", 0
MSG_DEAD0:      DB "> YOU HAVE FALLEN IN THE DARKNESS OF THE LABYRINTH...", 0
MSG_DEAD1:      DB "> PRESS [Z / SPACE] OR [ESC] TO TRY AGAIN.", 0

; ============================================================================
; BINARY ASSETS ($8000..$BFFF)
; ============================================================================
    ORG $6800
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
DATA_FRAME_PGT:
    INCBIN "build/d3d_assets/d3d_frame_pgt.bin"
DATA_FRAME_PCT:
    INCBIN "build/d3d_assets/d3d_frame_pct.bin"
DATA_SGT:
    INCBIN "build/d3d_assets/d3d_sgt.bin"
DATA_FLOORS:
    INCBIN "build/d3d_assets/d3d_floors.bin"
DATA_FRONTWALLS:
    INCBIN "build/d3d_assets/d3d_frontwalls.bin"

    ORG $8000
DATA_SIDEWALLS:
    INCBIN "build/d3d_assets/d3d_sidewalls.bin"
DATA_OBJECTS:
    INCBIN "build/d3d_assets/d3d_objects.bin"
"""


def build_edition(rom_name, default_view, edition_tag):
    src = make_dungeon3d_z80(default_view=default_view, edition_tag=edition_tag)
    asm_path = os.path.join(BASE_DIR, "build", f"{rom_name}.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", f"{rom_name}.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    # Calculate exact non-zero ROM utilization
    # Code segment ($4000..$7FFF) + Data segment ($8000..$BFFF)
    code_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    data_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    total_used = code_end + data_end
    print(
        f"Built {rom_name}.rom: {len(rom)}B (code={code_end}B + data={data_end}B = "
        f"{total_used}B / 32768B = {total_used/32768*100:.1f}%, free={32768-total_used}B)"
    )


if __name__ == "__main__":
    build_edition("pj06_dungeon3d_wire", default_view=1, edition_tag="WIRE")
    build_edition("pj06_dungeon3d_stone", default_view=0, edition_tag="STONE")
