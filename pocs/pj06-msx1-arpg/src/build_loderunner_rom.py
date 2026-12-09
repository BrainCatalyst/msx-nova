#!/usr/bin/env python3
"""
PJ06 #4 Puzzle Action — LODE RUNNER 8x8 (MSX1 SCREEN 2 32KB Flat ROM)
Authentic 28x16 original Lode Runner map geometry inside PJ06's 32x16 upper playfield
+ Bank 2 Proportional Slim HUD & 16B incremental OTIR typewriter log + PSG!
Features:
  - Dig Left [Z] / Dig Right [X] / Dig Facing [SPACE] with laser spark & PSG sweep
  - 8 simultaneous regenerating brick pits (open -> crumbling warning -> solid brick)
  - 3 chasing Guards with pit-trapping, gold-stealing, head-walking bridge, pit-crushing (+100)
  - 3 hand-crafted 28x16 classic stages with hidden Escape Ladders revealed on all-gold pickup
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

# 3 Classic 28x16 Stages (exact original Lode Runner 28x16 dimensions!)
# Legend: '.'=0 empty, '#'=1 brick, '='=2 concrete, 'H'=3 ladder, '-'=4 rope,
#         '$'=5 gold, 'E'=6 escape ladder (hidden until all gold taken), 'P'=player, 'G'=guard
STAGES = [
    # Stage 1: CLASSIC VAULT (6 gold, 2 guards)
    [
        "....................E.......",
        "....$...............E.......",
        ".#######H#######....E.......",
        "........H.......----H.......",
        "........H..##H###...H..$....",
        "........H..##H..G...H#######",
        "....G...H..##H......H.......",
        ".##H#####..##H......H.......",
        "...H.........H...$..H.......",
        "...H..$......H#######H##....",
        "...H######H##H.......H......",
        "...H......H..H...$...H......",
        "...H......H..H#######H......",
        "...H...P..H..........H...$..",
        "###H######H##########H######",
        "============================",
    ],
    # Stage 2: THE PIT TRAP (6 gold, 3 guards)
    [
        ".............E..............",
        ".............E..............",
        "..$....G.....E.....G....$...",
        ".#####H#####.E.#####H#####..",
        "......H......-------H.......",
        "......H..$.....$....H.......",
        ".....#H#############H#......",
        "......H.............H.......",
        "..G...H..---------..H.......",
        ".#####H#...........#H#####..",
        "......H.............H.......",
        "......H...$.....$...H.......",
        "......H#############H.......",
        "......H......P......H.......",
        "######H#############H#######",
        "============================",
    ],
    # Stage 3: CHAMBER OF GOLD (7 gold, 3 guards)
    [
        ".........................E..",
        "...$...........G.........E..",
        ".#####H#################HE..",
        "......H..................H..",
        "..----H----...$..$..$....H..",
        "......H.....#########....H..",
        "..G...H.....#.......#....H..",
        ".#####H##...#...G...#..##H##",
        "......H.....#..###..#....H..",
        "......H.....#..#$#..#....H..",
        "......H.....#########....H..",
        "..$...H..................H..",
        ".#####H##################H..",
        "......H.......P.....$....H..",
        "######H##################H##",
        "============================",
    ],
]

def encode_stages():
    # Each stage: 16 rows x 32 cols = 512B (cols 0..1 & 30..31 = tile 9 border)
    # Plus header (16B): pl_x, pl_y, gold_cnt, guard_cnt, (gx, gy)*3, pad
    out = bytearray()
    ch_map = {'.': 0, '#': 1, '=': 2, 'H': 3, '-': 4, '$': 5, 'E': 6, 'P': 0, 'G': 0}
    for s_idx, rows in enumerate(STAGES):
        assert len(rows) == 16, f"Stage {s_idx} must have 16 rows"
        pl_x, pl_y = 14*8, 13*8
        guards = []
        gold_cnt = 0
        grid = bytearray(512)
        for r, line in enumerate(rows):
            assert len(line) == 28, f"Stage {s_idx} row {r} len={len(line)} != 28"
            grid[r*32 + 0] = 9
            grid[r*32 + 1] = 9
            grid[r*32 + 30] = 9
            grid[r*32 + 31] = 9
            for c, ch in enumerate(line):
                col = c + 2
                if ch == 'P':
                    pl_x, pl_y = col * 8, r * 8
                elif ch == 'G':
                    guards.append((col * 8, r * 8))
                elif ch == '$':
                    gold_cnt += 1
                grid[r*32 + col] = ch_map[ch]
        hdr = bytearray(16)
        hdr[0] = pl_x
        hdr[1] = pl_y
        hdr[2] = gold_cnt
        hdr[3] = min(3, len(guards))
        for gi in range(3):
            if gi < len(guards):
                hdr[4 + gi*2] = guards[gi][0]
                hdr[5 + gi*2] = guards[gi][1]
            else:
                hdr[4 + gi*2] = 0
                hdr[5 + gi*2] = 0
        out.extend(hdr)
        out.extend(grid)
    return bytes(out)

def make_loderunner_z80():
    return """; PJ06 LODE RUNNER 8x8 — Classic 28x16 Puzzle Action (MSX1 SCREEN 2 32KB Flat ROM)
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

RAM_HUD_PGT EQU $C000
RAM_MAP     EQU $C800   ; 512B (16x32 live stage map)
RAM_SAT_BUF EQU $CA00   ; 64B SAT buffer
RAM_HOLES   EQU $CA40   ; 8 holes x 4B (active, col, row, timer)
RAM_GUARDS  EQU $CA60   ; 3 guards x 8B (active, x, y, state, timer, dir, has_gold, spawn_x)

VAR_BASE    EQU $CB00
V_FRAME     EQU $CB00
V_RNG       EQU $CB01
V_KEY_L     EQU $CB02
V_KEY_R     EQU $CB03
V_KEY_U     EQU $CB04
V_KEY_D     EQU $CB05
V_KEY_DL    EQU $CB06   ; Z = Dig Left
V_KEY_DR    EQU $CB07   ; X = Dig Right
V_KEY_DS    EQU $CB08   ; SPACE = Dig Facing
V_OLD_DIG   EQU $CB09

PL_X        EQU $CB10
PL_Y        EQU $CB11
PL_DIR      EQU $CB12   ; 0=Right, 1=Left
PL_STATE    EQU $CB13   ; 0=Walk, 1=Climb, 2=Rope, 3=Fall
PL_DIG_CD   EQU $CB14
LASER_TMR   EQU $CB15
LASER_X     EQU $CB16
LASER_Y     EQU $CB17

G_STAGE     EQU $CB20   ; 0..2
G_GOLD_GOT  EQU $CB21
G_GOLD_TOT  EQU $CB22
G_ESCAPE    EQU $CB23   ; 1 when escape ladder revealed
G_LIVES     EQU $CB24
G_SCORE     EQU $CB26   ; 16-bit (displayed x10)
HUD_DIRTY   EQU $CB28

SFX_TMR     EQU $CB2A
SFX_TYPE    EQU $CB2B
TW_ACTIVE   EQU $CB30
TW_IDX      EQU $CB31
TW_X        EQU $CB32
TW_TMR      EQU $CB33
LOG_BUF_0   EQU $CB40
LOG_BUF_1   EQU $CB74
LOG_BUF_2   EQU $CBA8

TMP_0       EQU $CC00
TMP_1       EQU $CC01
TMP_2       EQU $CC02
TMP_3       EQU $CC03
NUM_STR     EQU $CC10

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

    ; Load identical crisp 8x8 tile patterns into Bank 0 & Bank 1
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
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    ; Bank 2 PNT = linear 0..255 for Proportional Slim HUD
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL LR_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL LR_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_UPDATE_NUMS
.no_hud:

    CALL READ_INPUT
    CALL LR_UPDATE_PLAYER
    CALL LR_UPDATE_HOLES
    CALL LR_UPDATE_GUARDS
    CALL LR_BUILD_SAT
    CALL LR_PSG_UPDATE
    JP MAIN_LOOP

LR_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00FF
    LD (HL), 0
    LDIR
    LD A, $5B
    LD (V_RNG), A
    LD A, 5
    LD (G_LIVES), A
    XOR A
    LD (G_STAGE), A
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL LR_LOAD_STAGE
    RET

; Load stage (G_STAGE = 0..2) into RAM_MAP + VRAM_PNT + Guards
LR_LOAD_STAGE:
    ; Clear holes & guards
    LD HL, RAM_HOLES
    LD DE, RAM_HOLES + 1
    LD BC, 55
    LD (HL), 0
    LDIR
    XOR A
    LD (G_GOLD_GOT), A
    LD (G_ESCAPE), A
    LD (PL_DIG_CD), A
    LD (LASER_TMR), A
    LD (PL_DIR), A
    LD (PL_STATE), A

    ; Compute stage ptr: DATA_STAGES + G_STAGE * 528
    LD HL, DATA_STAGES
    LD A, (G_STAGE)
    OR A
    JR Z, .st_p
    LD B, A
    LD DE, 528
.st_lp:
    ADD HL, DE
    DJNZ .st_lp
.st_p:
    ; Read 16B header
    LD A, (HL)
    LD (PL_X), A
    INC HL
    LD A, (HL)
    LD (PL_Y), A
    INC HL
    LD A, (HL)
    LD (G_GOLD_TOT), A
    INC HL
    LD A, (HL)
    LD B, A
    INC HL
    LD IX, RAM_GUARDS
    LD C, 3
.gd_i:
    LD A, B
    OR A
    JR Z, .gd_z
    DEC B
    LD (IX+0), 1
    LD A, (HL)
    LD (IX+1), A
    LD (IX+7), A    ; spawn_x
    INC HL
    LD A, (HL)
    LD (IX+2), A
    INC HL
    LD (IX+3), 0    ; state=chase
    LD (IX+4), 0    ; timer
    LD (IX+5), 0    ; dir
    LD (IX+6), 0    ; has_gold
    JR .gd_n
.gd_z:
    LD (IX+0), 0
    INC HL
    INC HL
.gd_n:
    LD DE, 8
    ADD IX, DE
    DEC C
    JR NZ, .gd_i
    ; Skip 6 pad bytes in 16B header
    LD DE, 6
    ADD HL, DE

    ; Copy 512B map to RAM_MAP
    LD DE, RAM_MAP
    LD BC, 512
    LDIR

    ; Upload 512B map to VRAM_PNT (masking tile 6 Escape Ladder as 0 Empty!)
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_MAP
    LD BC, 512
.up_m:
    LD A, (HL)
    CP 6
    JR NZ, .up_o
    XOR A
.up_o:
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .up_m
    EI

    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Helper: GET_MAP_TILE(B=col, C=row) -> A=tile (preserves BC)
GET_MAP_TILE:
    LD A, C
    CP 16
    JR C, .gm1
    LD A, 2
    RET
.gm1:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    AND 31
    ADD A, L
    LD L, A
    LD DE, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    RET

; Helper: SET_MAP_TILE(B=col, C=row, A=tile) -> updates RAM_MAP & VRAM_PNT
SET_MAP_TILE:
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    AND 31
    ADD A, L
    LD L, A
    PUSH HL
    LD DE, RAM_MAP
    ADD HL, DE
    POP DE
    POP AF
    LD (HL), A
    ; Write single byte to VRAM_PNT + DE
    PUSH AF
    LD HL, VRAM_PNT
    ADD HL, DE
    DI
    CALL VDP_SET_WR
    POP AF
    OUT (VDP_DATA), A
    EI
    RET

; Helper: IS_SOLID_FOR_WALK(A=tile) -> Z if passable, NZ if blocking
IS_SOLID_WALK:
    CP 1
    RET Z
    CP 2
    RET Z
    CP 8
    RET Z
    CP 9
    RET

; Helper: IS_SUPPORT_TILE(A=tile) -> Z if supports standing (1,2,3,6,8,9), NZ if air
; Also checks if a trapped guard is at (B=col, C=row)!
CHECK_SUPPORT:
    CALL GET_MAP_TILE
    CP 1
    RET Z
    CP 2
    RET Z
    CP 3
    RET Z
    CP 6
    JR Z, .cs_esc
    CP 8
    RET Z
    CP 9
    RET Z
    ; Check if a trapped guard sits at (B, C) -> Runner can walk on their head!
    PUSH IX
    LD IX, RAM_GUARDS
    LD D, 3
.cs_g:
    LD A, (IX+0)
    OR A
    JR Z, .cs_gn
    LD A, (IX+3)
    CP 1
    JR NZ, .cs_gn
    LD A, (IX+1)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    CP B
    JR NZ, .cs_gn
    LD A, (IX+2)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    CP C
    JR NZ, .cs_gn
    POP IX
    XOR A       ; Z = supported!
    RET
.cs_gn:
    LD A, D
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .cs_g
    POP IX
    LD A, 1
    OR A        ; NZ = not supported
    RET
.cs_esc:
    LD A, (G_ESCAPE)
    OR A
    JR NZ, .cs_yes
    LD A, 1
    OR A
    RET
.cs_yes:
    XOR A
    RET

; Reveal all Hidden Escape Ladders (tile 6) in VRAM!
REVEAL_ESCAPE:
    LD A, 1
    LD (G_ESCAPE), A
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_MAP
    LD BC, 512
.re_lp:
    LD A, (HL)
    OUT (VDP_DATA), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .re_lp
    EI
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_ESC
    CALL LOG_PUSH
    RET

LR_UPDATE_PLAYER:
    LD A, (PL_DIG_CD)
    OR A
    JR Z, .nd
    DEC A
    LD (PL_DIG_CD), A
.nd:
    LD A, (LASER_TMR)
    OR A
    JR Z, .nl
    DEC A
    LD (LASER_TMR), A
.nl:
    ; Compute center tile (B=tx, C=ty)
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A

    ; 1) Gold pickup check at (B, C)
    CALL GET_MAP_TILE
    CP 5
    JR NZ, .chk_win
    XOR A
    CALL SET_MAP_TILE
    LD HL, (G_SCORE)
    LD DE, 25
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_GOLD_GOT
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, (G_GOLD_GOT)
    LD D, A
    LD A, (G_GOLD_TOT)
    CP D
    JR NZ, .chk_win
    CALL REVEAL_ESCAPE

.chk_win:
    ; Stage clear if G_ESCAPE==1 and PL_Y <= 4!
    LD A, (G_ESCAPE)
    OR A
    JR Z, .chk_grav
    LD A, (PL_Y)
    CP 5
    JR NC, .chk_grav
    ; STAGE CLEAR!
    LD HL, (G_SCORE)
    LD DE, 100
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, (G_STAGE)
    INC A
    CP 3
    JR C, .st_o
    XOR A
.st_o:
    LD (G_STAGE), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_CLR
    CALL LOG_PUSH
    CALL LR_LOAD_STAGE
    RET

.chk_grav:
    ; Recompute (B=tx, C=ty)
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A

    ; On Ladder (3) or active Escape Ladder (6)? -> Supported!
    CALL GET_MAP_TILE
    CP 3
    JR Z, .on_supp
    CP 6
    JR NZ, .chk_rope
    LD A, (G_ESCAPE)
    OR A
    JR NZ, .on_supp
.chk_rope:
    CALL GET_MAP_TILE
    CP 4
    JR NZ, .chk_bel
    LD A, (PL_Y)
    AND 7
    JR NZ, .chk_bel
    LD A, (V_KEY_D)
    OR A
    JR NZ, .do_fall
    LD A, 2
    LD (PL_STATE), A
    JR .do_ctrl

.chk_bel:
    ; If Y not aligned to 8px, fall until aligned
    LD A, (PL_Y)
    AND 7
    JR NZ, .do_fall
    INC C
    CALL CHECK_SUPPORT
    PUSH AF
    DEC C
    POP AF
    JR Z, .on_supp

.do_fall:
    LD A, 3
    LD (PL_STATE), A
    ; Snap X gently to column center while falling
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (PL_X), A
    LD A, (PL_Y)
    ADD A, 2
    CP 112
    JR C, .fy_s
    LD A, 112
.fy_s:
    LD (PL_Y), A
    RET

.on_supp:
    XOR A
    LD (PL_STATE), A

.do_ctrl:
    ; Digging check (edge-triggered or cooldown)
    LD A, (PL_DIG_CD)
    OR A
    JR NZ, .mv_ud
    LD A, (V_KEY_DL)
    OR A
    JR Z, .chk_dr
    LD D, $FF       ; dx = -1 (Left)
    CALL LR_TRY_DIG
    RET
.chk_dr:
    LD A, (V_KEY_DR)
    OR A
    JR Z, .chk_ds
    LD D, 1         ; dx = +1 (Right)
    CALL LR_TRY_DIG
    RET
.chk_ds:
    LD A, (V_KEY_DS)
    OR A
    JR Z, .mv_ud
    LD A, (PL_DIR)
    OR A
    LD D, 1
    JR Z, .ds_g
    LD D, $FF
.ds_g:
    CALL LR_TRY_DIG
    RET

.mv_ud:
    ; UP: climb if current tile is ladder (3 or active 6)
    LD A, (V_KEY_U)
    OR A
    JR Z, .mv_dn
    CALL GET_MAP_TILE
    CP 3
    JR Z, .cl_u
    CP 6
    JR NZ, .mv_lr
    LD A, (G_ESCAPE)
    OR A
    JR Z, .mv_lr
.cl_u:
    ; Snap X to ladder column
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (PL_X), A
    LD A, (PL_Y)
    OR A
    JR Z, .mv_lr
    ; Check head collision at (B, (PL_Y-1)>>3)
    DEC A
    LD (TMP_0), A
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    CALL IS_SOLID_WALK
    JR Z, .mv_lr
    LD A, (TMP_0)
    LD (PL_Y), A
    LD A, 1
    LD (PL_STATE), A
    RET

.mv_dn:
    LD A, (V_KEY_D)
    OR A
    JR Z, .mv_lr
    ; Climb down if current tile or tile below is ladder (3/6), or drop off rope
    CALL GET_MAP_TILE
    CP 3
    JR Z, .cl_d
    CP 6
    JR Z, .cl_de
    INC C
    CALL GET_MAP_TILE
    DEC C
    CP 3
    JR Z, .cl_d
    CP 6
    JR Z, .cl_de
    JR .mv_lr
.cl_de:
    LD A, (G_ESCAPE)
    OR A
    JR Z, .mv_lr
.cl_d:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (PL_X), A
    LD A, (PL_Y)
    ADD A, 8
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    CALL IS_SOLID_WALK
    JR Z, .mv_lr
    LD A, (PL_Y)
    INC A
    LD (PL_Y), A
    LD A, 1
    LD (PL_STATE), A
    RET

.mv_lr:
    ; Align Y gently to 8px row when moving left/right
    LD A, (V_KEY_L)
    OR A
    JR Z, .mv_r
    LD A, 1
    LD (PL_DIR), A
    ; Snap Y if within 2px of row
    LD A, (PL_Y)
    AND 7
    JR Z, .ml_c
    CP 4
    JR C, .ml_yu
    LD A, (PL_Y)
    INC A
    LD (PL_Y), A
    JR .ml_c
.ml_yu:
    LD A, (PL_Y)
    DEC A
    LD (PL_Y), A
.ml_c:
    LD A, (PL_X)
    DEC A
    LD (TMP_0), A
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    CALL IS_SOLID_WALK
    RET Z
    LD A, (TMP_0)
    LD (PL_X), A
    RET

.mv_r:
    LD A, (V_KEY_R)
    OR A
    RET Z
    XOR A
    LD (PL_DIR), A
    LD A, (PL_Y)
    AND 7
    JR Z, .mr_c
    CP 4
    JR C, .mr_yu
    LD A, (PL_Y)
    INC A
    LD (PL_Y), A
    JR .mr_c
.mr_yu:
    LD A, (PL_Y)
    DEC A
    LD (PL_Y), A
.mr_c:
    LD A, (PL_X)
    ADD A, 8
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    CALL IS_SOLID_WALK
    RET Z
    LD A, (PL_X)
    INC A
    LD (PL_X), A
    RET

; Try to dig brick at (B + D, C + 1) if (B + D, C) is clear!
LR_TRY_DIG:
    LD A, B
    ADD A, D
    CP 2
    RET C
    CP 30
    RET NC
    LD B, A         ; target col
    ; Check tile above target (B, C) is empty (0), rope (4), or dug hole (7)
    CALL GET_MAP_TILE
    OR A
    JR Z, .td_a
    CP 4
    JR Z, .td_a
    CP 7
    RET NZ
.td_a:
    INC C           ; target row = ty + 1
    CALL GET_MAP_TILE
    CP 1            ; Must be diggable brick!
    RET NZ
    ; Find free slot in RAM_HOLES
    LD IX, RAM_HOLES
    LD E, 8
.td_s:
    LD A, (IX+0)
    OR A
    JR Z, .td_go
    LD A, E
    PUSH DE
    LD DE, 4
    ADD IX, DE
    POP DE
    DEC E
    JR NZ, .td_s
    RET
.td_go:
    LD (IX+0), 1
    LD (IX+1), B
    LD (IX+2), C
    LD (IX+3), 240  ; ~4 seconds open
    LD A, 7         ; Dug Hole tile
    CALL SET_MAP_TILE
    LD A, 16
    LD (PL_DIG_CD), A
    LD A, 10
    LD (LASER_TMR), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (LASER_X), A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD (LASER_Y), A
    LD A, 1
    CALL PLAY_SFX
    RET

; Update all 8 dug hole timers & pit regeneration!
LR_UPDATE_HOLES:
    LD IX, RAM_HOLES
    LD D, 8
.uh_lp:
    PUSH DE
    LD A, (IX+0)
    OR A
    JP Z, .uh_n
    DEC (IX+3)
    LD A, (IX+3)
    CP 40
    JR NZ, .uh_c0
    ; Show regenerating brick warning!
    LD B, (IX+1)
    LD C, (IX+2)
    LD A, 8
    CALL SET_MAP_TILE
    JP .uh_n
.uh_c0:
    OR A
    JP NZ, .uh_n
    ; Snap back to solid brick (1)!
    LD (IX+0), 0
    LD B, (IX+1)
    LD C, (IX+2)
    LD A, 1
    CALL SET_MAP_TILE
    ; Check if any Guard is crushed in (B, C)
    PUSH IX
    LD IY, RAM_GUARDS
    LD E, 3
.ug_cr:
    LD A, (IY+0)
    OR A
    JR Z, .ug_cn
    LD A, (IY+1)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    CP B
    JR NZ, .ug_cn
    LD A, (IY+2)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    CP C
    JR NZ, .ug_cn
    ; Crush Guard -> +100 score & respawn at top!
    LD A, (IY+7)
    LD (IY+1), A
    LD (IY+2), 8
    LD (IY+3), 0
    LD (IY+4), 0
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_CRUSH
    CALL LOG_PUSH
.ug_cn:
    PUSH DE
    LD DE, 8
    ADD IY, DE
    POP DE
    DEC E
    JR NZ, .ug_cr
    POP IX
    ; Check if Runner was buried in (B, C)
    LD A, (PL_X)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    CP B
    JR NZ, .uh_n
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    CP C
    JR NZ, .uh_n
    POP DE
    CALL LR_PLAYER_DIE
    RET
.uh_n:
    LD DE, 4
    ADD IX, DE
    POP DE
    DEC D
    JP NZ, .uh_lp
    RET

LR_PLAYER_DIE:
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .pd_o
    LD A, 5
.pd_o:
    LD (G_LIVES), A
    LD HL, MSG_DIE
    CALL LOG_PUSH
    CALL LR_LOAD_STAGE
    RET

; Update 3 Chasing Guards (move every 2nd frame for fair classic pacing!)
LR_UPDATE_GUARDS:
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD IX, RAM_GUARDS
    LD D, 3
.gd_lp:
    PUSH DE
    LD A, (IX+0)
    OR A
    JP Z, .gd_nxt

    ; State 1: Trapped in Dug Hole!
    LD A, (IX+3)
    CP 1
    JR NZ, .gd_chase
    DEC (IX+4)
    JP NZ, .gd_nxt
    ; Climb out of pit!
    LD (IX+3), 0
    LD A, (IX+2)
    SUB 8
    LD (IX+2), A
    ; Step 1 tile toward runner if clear
    LD A, (PL_X)
    CP (IX+1)
    JR C, .gc_l
    LD A, (IX+1)
    ADD A, 8
    LD (IX+1), A
    JP .gd_nxt
.gc_l:
    LD A, (IX+1)
    SUB 8
    LD (IX+1), A
    JP .gd_nxt

.gd_chase:
    ; Compute Guard center tile (B=gx, C=gy)
    LD A, (IX+1)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    LD A, (IX+2)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A

    ; Fell into Dug Hole (7)?
    CALL GET_MAP_TILE
    CP 7
    JR NZ, .gd_gold
    LD (IX+3), 1        ; TRAPPED!
    LD (IX+4), 85       ; ~2.8 sec (85 * 2 frames)
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IX+1), A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IX+2), A
    ; Drop stolen gold right above pit!
    LD A, (IX+6)
    OR A
    JR Z, .gd_tr_s
    LD (IX+6), 0
    DEC C
    LD A, 5
    CALL SET_MAP_TILE
.gd_tr_s:
    LD A, 5
    CALL PLAY_SFX
    JP .gd_nxt

.gd_gold:
    ; Steal Gold if empty-handed!
    CP 5
    JR NZ, .gd_grav
    LD A, (IX+6)
    OR A
    JR NZ, .gd_grav
    LD (IX+6), 1
    XOR A
    CALL SET_MAP_TILE

.gd_grav:
    ; Gravity check for Guard
    CALL GET_MAP_TILE
    CP 3
    JR Z, .gd_ai
    CP 4
    JR Z, .gd_ai
    LD A, (IX+2)
    AND 7
    JR NZ, .gd_fl
    INC C
    CALL GET_MAP_TILE
    DEC C
    CP 1
    JR Z, .gd_ai
    CP 2
    JR Z, .gd_ai
    CP 3
    JR Z, .gd_ai
    CP 8
    JR Z, .gd_ai
.gd_fl:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IX+1), A
    LD A, (IX+2)
    ADD A, 2
    LD (IX+2), A
    JP .gd_hit

.gd_ai:
    ; Vertical chase if on ladder (3) and Runner Y differs
    CALL GET_MAP_TILE
    CP 3
    JR NZ, .gd_hz
    LD A, (PL_Y)
    SUB (IX+2)
    JR Z, .gd_hz
    BIT 7, A
    JR Z, .gd_dn
    ; Climb UP
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IX+1), A
    LD A, (IX+2)
    OR A
    JR Z, .gd_hz
    DEC A
    LD (TMP_0), A
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    CALL IS_SOLID_WALK
    JR Z, .gd_hz
    LD A, (TMP_0)
    LD (IX+2), A
    JR .gd_hit
.gd_dn:
    ; Climb DOWN
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IX+1), A
    LD A, (IX+2)
    ADD A, 8
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_MAP_TILE
    CALL IS_SOLID_WALK
    JR Z, .gd_hz
    INC (IX+2)
    JR .gd_hit

.gd_hz:
    ; Horizontal chase toward PL_X (align Y to row first)
    LD A, (IX+2)
    AND $F8
    LD (IX+2), A
    LD A, (PL_X)
    CP (IX+1)
    JR Z, .gd_hit
    JR C, .gd_l
    ; Walk RIGHT
    LD A, (IX+1)
    ADD A, 8
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    CALL GET_MAP_TILE
    CALL IS_SOLID_WALK
    JR Z, .gd_hit
    INC (IX+1)
    JR .gd_hit
.gd_l:
    LD A, (IX+1)
    DEC A
    LD (TMP_0), A
    RRCA
    RRCA
    RRCA
    AND 31
    LD B, A
    CALL GET_MAP_TILE
    CALL IS_SOLID_WALK
    JR Z, .gd_hit
    LD A, (TMP_0)
    LD (IX+1), A

.gd_hit:
    ; Lethal collision with Runner?
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .gh_x
    NEG
.gh_x:
    CP 6
    JR NC, .gd_nxt
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .gh_y
    NEG
.gh_y:
    CP 6
    JR NC, .gd_nxt
    POP DE
    CALL LR_PLAYER_DIE
    RET

.gd_nxt:
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JP NZ, .gd_lp
    RET

LR_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Runner (White $0F)
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_STATE)
    CP 3
    LD C, 7
    JR Z, .rp_s
    CP 2
    LD C, 6
    JR Z, .rp_s
    CP 1
    JR NZ, .rp_w
    LD A, (PL_Y)
    AND 4
    LD C, 4
    JR Z, .rp_s
    LD C, 5
    JR .rp_s
.rp_w:
    LD A, (PL_DIR)
    ADD A, A
    LD C, A
    LD A, (PL_X)
    AND 4
    JR Z, .rp_s
    INC C
.rp_s:
    LD (HL), C
    INC HL
    LD (HL), $0F
    INC HL

    ; Sprites 1..3: Guards (Light Red $09 normal, Bright Yellow $0B if carrying gold, Magenta $0D if trapped!)
    LD IX, RAM_GUARDS
    LD B, 3
.gs_lp:
    LD A, (IX+0)
    OR A
    JR Z, .gs_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (IX+3)
    CP 1
    JR Z, .gs_tr
    LD A, (IX+1)
    AND 4
    LD C, 8
    JR Z, .gs_p
    LD C, 9
.gs_p:
    LD (HL), C
    INC HL
    LD A, (IX+6)
    OR A
    LD A, $09
    JR Z, .gs_c
    LD A, $0B
.gs_c:
    LD (HL), A
    INC HL
    JR .gs_n
.gs_tr:
    LD (HL), 10
    INC HL
    LD (HL), $0D
    INC HL
.gs_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .gs_lp

    ; Optional Dig Laser Spark Sprite (Cyan $07)
    LD A, (LASER_TMR)
    OR A
    JR Z, .sat_end
    LD A, (LASER_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (LASER_X)
    LD (HL), A
    INC HL
    LD (HL), 11
    INC HL
    LD (HL), $07
    INC HL

.sat_end:
    LD (HL), $D0
    RET

LR_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 24
    OTIR
    RET

HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_STAGE
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_GOLD
    LD B, 80
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_SCORE
    LD B, 160
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_LIVES
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_HINT
    LD B, 80
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    ; Clear only numeric spans: STAGE(x=40..55), GOLD(x=112..143), SCORE(x=192..223), LIVES(x=40..55)
    LD HL, RAM_HUD_PGT + 256 + 40
    LD DE, RAM_HUD_PGT + 256 + 41
    LD BC, 15
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 112
    LD DE, RAM_HUD_PGT + 256 + 113
    LD BC, 31
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 192
    LD DE, RAM_HUD_PGT + 256 + 193
    LD BC, 31
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 40
    LD DE, RAM_HUD_PGT + 512 + 41
    LD BC, 15
    LD (HL), 0
    LDIR

    LD A, (G_STAGE)
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_GOLD_GOT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 112
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_SLASH
    LD B, 124
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_GOLD_TOT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 130
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 192
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 207
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_LIVES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    ; Upload only those 96B via 4 short OTIRs
    DI
    LD HL, VRAM_PGT2 + 256 + 40
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 256 + 40
    LD C, VDP_DATA
    LD B, 16
    OTIR
    LD HL, VRAM_PGT2 + 256 + 112
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 256 + 112
    LD C, VDP_DATA
    LD B, 32
    OTIR
    LD HL, VRAM_PGT2 + 256 + 192
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 256 + 192
    LD C, VDP_DATA
    LD B, 32
    OTIR
    LD HL, VRAM_PGT2 + 512 + 40
    CALL VDP_SET_WR
    LD HL, RAM_HUD_PGT + 512 + 40
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_DL), A
    LD (V_KEY_DR), A
    LD (V_KEY_DS), A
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
    LD (V_KEY_DS), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_DL), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_DR), A
.nx:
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
    LD (V_KEY_DS), A
    RET

LR_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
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
    ; Die / Crush low rumble
    LD A, 4
    LD E, $B0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s1: ; Dig laser downward sweep!
    LD A, (SFX_TMR)
    NEG
    ADD A, 12
    ADD A, A
    ADD A, A
    ADD A, $30
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3: ; Gold chime
    LD A, 4
    LD E, $38
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4: ; Escape Ladder / Stage Clear fanfare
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
.s5: ; Guard trapped in pit
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s6: ; Typewriter tick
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
    RET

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
    LD BC, 16*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 24*8
    LD BC, 7*8
    CALL VDP_FILLVM
    LD A, $B1
    LD HL, VRAM_PCT2 + 256 + 8
    LD BC, 30*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 512 + 8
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
    LD HL, STR_TITLE
    LD B, 8
    LD C, 1
    CALL HUD_DRAW_STR
    LD HL, STR_BADGE
    LD B, 196
    LD C, 1
    CALL HUD_DRAW_STR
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
    POP AF
    LD C, VDP_DATA
.ur:
    LD B, 0
    OTIR
    DEC A
    JR NZ, .ur
    EI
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
    LD (TMP_0), A
    LD C, 49
    POP AF
    PUSH AF
    CALL PLOT_SLIM_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    AND $F8
    CP 248
    JR C, .u16
    LD A, 240
.u16:
    LD D, A
    LD L, A
    LD H, (VRAM_PGT2 / 256) + 6
    DI
    CALL VDP_SET_WR
    LD L, D
    LD H, (RAM_HUD_PGT / 256) + 6
    LD C, VDP_DATA
    LD B, 16
    OTIR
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
    LD A, 10
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

STR_TITLE:     DB "LODE RUNNER 8X8", 0
STR_BADGE:     DB "[28X16]", 0
STR_STAGE:     DB "STAGE", 0
STR_GOLD:      DB "GOLD", 0
STR_SLASH:     DB "/", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_LIVES:     DB "LIVES", 0
STR_HINT:      DB "DIG PITS & WALK OVER GUARDS!", 0
STR_KEY_GUIDE: DB "[ARROWS]MOVE  [Z]DIG-L  [X]DIG-R  [SP]DIG", 0

MSG_B1:        DB "> LODE RUNNER 8X8 (28X16 CLASSIC) READY!", 0
MSG_B2:        DB "> COLLECT ALL GOLD TO REVEAL ESCAPE LADDER!", 0
MSG_B3:        DB "> TRAP GUARDS IN PITS & WALK ON THEIR HEADS!", 0
MSG_ESC:       DB "> ALL GOLD! CLIMB THE CYAN ESCAPE LADDER!", 0
MSG_CLR:       DB "> STAGE CLEAR! +1000 BONUS! NEXT VAULT!", 0
MSG_CRUSH:     DB "> GUARD CRUSHED IN PIT! +100 BONUS!", 0
MSG_DIE:       DB "> CAUGHT! RETRYING CURRENT VAULT...", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/lr_assets/lr_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/lr_assets/lr_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/lr_assets/lr_pct.bin"
    ORG $6800
DATA_STAGES:
    INCBIN "build/lr_assets/lr_stages.bin"
"""

def build_loderunner():
    stage_bin = encode_stages()
    st_path = os.path.join(BASE_DIR, "build", "lr_assets", "lr_stages.bin")
    os.makedirs(os.path.dirname(st_path), exist_ok=True)
    with open(st_path, "wb") as f:
        f.write(stage_bin)
    src = make_loderunner_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_loderunner.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_loderunner.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_loderunner.rom: {len(rom)}B (used {used}B / 32768B, stages={len(stage_bin)}B)")

if __name__ == "__main__":
    build_loderunner()
