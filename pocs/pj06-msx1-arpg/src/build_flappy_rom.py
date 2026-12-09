#!/usr/bin/env python3
"""
PJ06 #4 Puzzle Action — FLAPPY 8x8 Rev 4 (TRUE 4px Half-Tile Engine on MSX1 SCREEN 2!)
Authentic DB-SOFT Flappy mechanics with 4px half-tile stone shifting & half-ledge balancing:
  - 64-half-col x 16-row logical grid (4px horizontal resolution!) rendered via 14 composite BG tiles
  - Flappy moves in silky 4px horizontal steps & 8px vertical steps (NO gravity on Flappy!)
  - Push Brown & Blue Stones by 4px (half a tile!): stones balance in mid-air if EVEN 4px is supported!
  - Brown Stones NEVER break from falling; they SHATTER ONLY when pinched (4-way) against Wall/Floor/Stone/Enemy!
  - Sleeping Mushrooms [Z/X/SPACE] put Unicorns to sleep (Zzz), Brown Stone drop crushes Unicorns (+200), [R] instant retry!
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

# 3 Classic 22x16 Flappy Scenes (placed at cols 5..26 -> half-cols 10..53; outer cols 0..4 & 27..31 = border)
# Legend: '.'=0 empty, '#'=1 wall, 'B'=brown stone, '*'=blue stone,
#         'G'=blue goal, 'M'=sleeping mushroom, 'P'=Flappy, 'U'=Unicorn
SCENES = [
    # Scene 1: BLUE STONE TRIAL (Half-shift stones off ledges & guide Blue Stone to Goal!)
    [
        "######################",
        "#....................#",
        "#..*...B.......M.....#",
        "#..#####.....#####...#",
        "#....................#",
        "#......B.............#",
        "#....#####...#####...#",
        "#..P.................#",
        "#..#####.............#",
        "#............B.......#",
        "#..........#####.....#",
        "#...M................#",
        "#..............U.....#",
        "#....................#",
        "#...................G#",
        "######################",
    ],
    # Scene 2: DROP & CRUSH (Half-shift Brown Stone over Unicorn, guide Blue Stone to Goal!)
    [
        "######################",
        "#....................#",
        "#....*.......B.......#",
        "#...####....###......#",
        "#....................#",
        "#.......M......M.....#",
        "#....######..#####...#",
        "#..P.................#",
        "#......##....##......#",
        "#......##....##......#",
        "#....B...............#",
        "#...###..............#",
        "#...........U........#",
        "#..................G.#",
        "#............#######.#",
        "######################",
    ],
    # Scene 3: SLEEPING GUARD (Sleep Unicorns, pinch/drop Brown Stones, bring Blue Stone home!)
    [
        "######################",
        "#....................#",
        "#..M....*.......M....#",
        "#.....#####..........#",
        "#....................#",
        "#..B.........B.......#",
        "#..###.....#####.....#",
        "#......U.............#",
        "#....#####.....###...#",
        "#..P.................#",
        "#............M.......#",
        "#....###...#####.....#",
        "#...............U....#",
        "#....................#",
        "#...................G#",
        "######################",
    ],
]

def encode_scenes():
    # Each scene: 16B header (pl_x, pl_y, en_cnt, en0_x, en0_y, en1_x, en1_y, goal_hc, goal_row, pad...)
    #           + 1024B half-map (16 rows x 64 half-cols)
    out = bytearray()
    for s_idx, rows in enumerate(SCENES):
        assert len(rows) == 16
        pl_x, pl_y = 8*8, 7*8
        goal_hc, goal_row = 25*2, 14
        enemies = []
        hgrid = bytearray(1024)
        for r, line in enumerate(rows):
            assert len(line) == 22
            for hc in range(64):
                hgrid[r*64 + hc] = 8  # outer border
            for i, ch in enumerate(line):
                hc = (i + 5) * 2
                if ch == '.':
                    hgrid[r*64 + hc] = 0; hgrid[r*64 + hc + 1] = 0
                elif ch == '#':
                    hgrid[r*64 + hc] = 1; hgrid[r*64 + hc + 1] = 1
                elif ch == 'B':
                    hgrid[r*64 + hc] = 2; hgrid[r*64 + hc + 1] = 3
                elif ch == '*':
                    hgrid[r*64 + hc] = 4; hgrid[r*64 + hc + 1] = 5
                elif ch == 'G':
                    hgrid[r*64 + hc] = 6; hgrid[r*64 + hc + 1] = 6
                    goal_hc, goal_row = hc, r
                elif ch == 'M':
                    hgrid[r*64 + hc] = 7; hgrid[r*64 + hc + 1] = 7
                elif ch == 'P':
                    hgrid[r*64 + hc] = 0; hgrid[r*64 + hc + 1] = 0
                    pl_x, pl_y = (i + 5) * 8, r * 8
                elif ch == 'U':
                    hgrid[r*64 + hc] = 0; hgrid[r*64 + hc + 1] = 0
                    enemies.append(((i + 5) * 8, r * 8))
        hdr = bytearray(16)
        hdr[0] = pl_x
        hdr[1] = pl_y
        hdr[2] = min(2, len(enemies))
        for ei in range(2):
            if ei < len(enemies):
                hdr[3 + ei*2] = enemies[ei][0]
                hdr[4 + ei*2] = enemies[ei][1]
        hdr[7] = goal_hc
        hdr[8] = goal_row
        out.extend(hdr)
        out.extend(hgrid)
    return bytes(out)

def make_flappy_z80():
    return """; PJ06 FLAPPY 8x8 Rev 4 — TRUE 4px Half-Tile Engine (MSX1 SCREEN 2 32KB Flat ROM)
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
RAM_HMAP    EQU $C800   ; 1024B (16 rows x 64 half-cols, 4px horizontal resolution!)
RAM_HFALL   EQU $CC00   ; 1024B (1=stone fell on last gravity tick!)
RAM_SAT_BUF EQU $D000   ; 48B SAT buffer
RAM_ENEMIES EQU $D040   ; 2 enemies x 8B (active, x, y, state, timer, dx, dy, pad)

VAR_BASE    EQU $D100
V_FRAME     EQU $D100
V_RNG       EQU $D101
V_KEY_L     EQU $D102
V_KEY_R     EQU $D103
V_KEY_U     EQU $D104
V_KEY_D     EQU $D105
V_KEY_FIRE  EQU $D106
V_KEY_RETRY EQU $D107
V_OLD_FIRE  EQU $D108
V_OLD_RETRY EQU $D109

PL_X        EQU $D110
PL_Y        EQU $D111
PL_MV_TMR   EQU $D112   ; 0=aligned (4px X, 8px Y), 1..8=stepping
PL_VX       EQU $D113
PL_VY       EQU $D114
PL_DIR      EQU $D115
PL_FAC_X    EQU $D116
PL_FAC_Y    EQU $D117
GRAV_TMR    EQU $D118
GOAL_HC     EQU $D119
GOAL_ROW    EQU $D11A

SHOT_ACT    EQU $D11C
SHOT_X      EQU $D11D
SHOT_Y      EQU $D11E
SHOT_VX     EQU $D11F
SHOT_VY     EQU $D120

G_SCENE     EQU $D122
G_MUSH      EQU $D123
G_LIVES     EQU $D124
G_SCORE     EQU $D126
HUD_DIRTY   EQU $D128

SFX_TMR     EQU $D12A
SFX_TYPE    EQU $D12B
TW_ACTIVE   EQU $D130
TW_IDX      EQU $D131
TW_X        EQU $D132
TW_TMR      EQU $D133
LOG_BUF_0   EQU $D140
LOG_BUF_1   EQU $D174
LOG_BUF_2   EQU $D1A8

TMP_0       EQU $D200
TMP_1       EQU $D201
TMP_2       EQU $D202
TMP_3       EQU $D203
TMP_4       EQU $D204
TMP_5       EQU $D205
NUM_STR     EQU $D210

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

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL FL_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL FL_BLIT_SAT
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
    CALL FL_CHECK_RETRY
    CALL FL_UPDATE_PLAYER
    CALL FL_UPDATE_SHOT
    CALL FL_UPDATE_GRAVITY
    CALL FL_UPDATE_ENEMIES
    CALL FL_BUILD_SAT
    CALL FL_PSG_UPDATE
    JP MAIN_LOOP

FL_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00FF
    LD (HL), 0
    LDIR
    LD A, $6D
    LD (V_RNG), A
    LD A, 5
    LD (G_LIVES), A
    XOR A
    LD (G_SCENE), A
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL FL_LOAD_SCENE
    RET

FL_LOAD_SCENE:
    LD HL, RAM_HFALL
    LD DE, RAM_HFALL + 1
    LD BC, 1023
    LD (HL), 0
    LDIR
    XOR A
    LD (PL_MV_TMR), A
    LD (SHOT_ACT), A
    LD (GRAV_TMR), A
    LD (PL_DIR), A
    LD (PL_FAC_Y), A
    LD A, 1
    LD (PL_FAC_X), A
    LD (G_MUSH), A

    ; Scene ptr = DATA_SCENES + G_SCENE * 1040
    LD HL, DATA_SCENES
    LD A, (G_SCENE)
    OR A
    JR Z, .sc_p
    LD B, A
    LD DE, 1040
.sc_lp:
    ADD HL, DE
    DJNZ .sc_lp
.sc_p:
    LD A, (HL)
    LD (PL_X), A
    INC HL
    LD A, (HL)
    LD (PL_Y), A
    INC HL
    LD A, (HL)
    LD B, A
    INC HL
    LD IX, RAM_ENEMIES
    LD C, 2
.en_i:
    LD A, B
    OR A
    JR Z, .en_z
    DEC B
    LD (IX+0), 1
    LD A, (HL)
    LD (IX+1), A
    INC HL
    LD A, (HL)
    LD (IX+2), A
    INC HL
    LD (IX+3), 0
    LD (IX+4), 0
    LD (IX+5), $FF
    LD (IX+6), 0
    JR .en_n
.en_z:
    LD (IX+0), 0
    INC HL
    INC HL
.en_n:
    LD DE, 8
    ADD IX, DE
    DEC C
    JR NZ, .en_i
    ; Read GOAL_HC, GOAL_ROW (bytes 7, 8), skip 7 pad bytes (total 16B header)
    LD A, (HL)
    LD (GOAL_HC), A
    INC HL
    LD A, (HL)
    LD (GOAL_ROW), A
    LD DE, 8
    ADD HL, DE

    LD DE, RAM_HMAP
    LD BC, 1024
    LDIR

    CALL RENDER_FULL_MAP
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; --- 4px HALF-TILE ADDRESS & COMPOSITE RENDERER ---
; GET_HCELL(B=hc 0..63, C=row 0..15) -> A=val (preserves BC)
GET_HCELL:
    LD A, C
    CP 16
    JR C, .gh1
    LD A, 1
    RET
.gh1:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL      ; row * 64
    LD A, B
    AND 63
    ADD A, L
    LD L, A
    LD DE, RAM_HMAP
    ADD HL, DE
    LD A, (HL)
    RET

; SET_HCELL(B=hc 0..63, C=row 0..15, A=val) -> writes RAM_HMAP & updates VRAM tile (B>>1, C)
SET_HCELL:
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    AND 63
    ADD A, L
    LD L, A
    LD DE, RAM_HMAP
    ADD HL, DE
    POP AF
    LD (HL), A
    PUSH BC
    SRL B           ; col = hc >> 1
    CALL RENDER_TILE
    POP BC
    RET

; GET_HFALL(B=hc, C=row) -> A, SET_HFALL(B=hc, C=row, A=val)
GET_HFALL:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    AND 63
    ADD A, L
    LD L, A
    LD DE, RAM_HFALL
    ADD HL, DE
    LD A, (HL)
    RET

SET_HFALL:
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    AND 63
    ADD A, L
    LD L, A
    LD DE, RAM_HFALL
    ADD HL, DE
    POP AF
    LD (HL), A
    RET

; Composite (L=RAM_HMAP[row*64+col*2], R=RAM_HMAP[row*64+col*2+1]) -> Tile ID in A
; Input: B=col(0..31), C=row(0..15). Writes 1 byte to VRAM_PNT + row*32 + col!
RENDER_TILE:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL      ; row * 64
    LD A, B
    ADD A, A
    ADD A, L
    LD L, A
    LD DE, RAM_HMAP
    ADD HL, DE
    LD D, (HL)      ; D = L half
    INC HL
    LD E, (HL)      ; E = R half
    CALL COMPOSITE_LR
    PUSH AF
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL      ; row * 32
    LD A, B
    ADD A, L
    LD L, A
    LD DE, VRAM_PNT
    ADD HL, DE
    DI
    CALL VDP_SET_WR
    POP AF
    OUT (VDP_DATA), A
    EI
    RET

; Render entire 16x32 map to VRAM_PNT
RENDER_FULL_MAP:
    LD HL, VRAM_PNT
    DI
    CALL VDP_SET_WR
    LD HL, RAM_HMAP
    LD BC, 512
.rfm_lp:
    PUSH BC
    LD D, (HL)
    INC HL
    LD E, (HL)
    INC HL
    PUSH HL
    CALL COMPOSITE_LR
    OUT (VDP_DATA), A
    POP HL
    POP BC
    DEC BC
    LD A, B
    OR C
    JR NZ, .rfm_lp
    EI
    RET

; Map (D=L_half, E=R_half) -> SCREEN 2 tile ID (0..13) in A
COMPOSITE_LR:
    LD A, D
    CP 1
    JR Z, .c_wall
    CP 8
    JR Z, .c_bord
    CP 7
    JR Z, .c_mush
    CP 2
    JR Z, .c_bl
    CP 4
    JR Z, .c_ul
    CP 3
    JR Z, .c_br
    CP 5
    JR Z, .c_ur
    ; L is 0 (Empty) or 6 (Goal): check R!
    LD A, E
    CP 2
    LD A, 7         ; Empty + Brown Left-Half
    RET Z
    LD A, E
    CP 4
    LD A, 9         ; Empty + Blue Left-Half
    RET Z
    LD A, D
    CP 6
    LD A, 4         ; Blue Goal
    RET Z
    XOR A           ; Empty 0
    RET
.c_wall: LD A, 1
    RET
.c_bord: LD A, 6
    RET
.c_mush: LD A, 5
    RET
.c_bl:   LD A, 2    ; Aligned Brown Stone (2,3)
    RET
.c_ul:   LD A, 3    ; Aligned Blue Stone (4,5)
    RET
.c_br:
    LD A, E
    CP 2
    LD A, 11        ; Brown Right + Brown Left touching!
    RET Z
    LD A, E
    CP 4
    LD A, 13        ; Brown Right + Blue Left touching!
    RET Z
    LD A, 8         ; Brown Right + Empty
    RET
.c_ur:
    LD A, E
    CP 2
    LD A, 12        ; Blue Right + Brown Left touching!
    RET Z
    LD A, 10        ; Blue Right + Empty
    RET

; Restore Blue Goal (6) at (GOAL_HC, GOAL_ROW) & (GOAL_HC+1, GOAL_ROW) if empty
RESTORE_GOAL:
    LD A, (GOAL_HC)
    LD B, A
    LD A, (GOAL_ROW)
    LD C, A
    CALL GET_HCELL
    OR A
    JR NZ, .rg2
    LD A, 6
    CALL SET_HCELL
.rg2:
    INC B
    CALL GET_HCELL
    OR A
    RET NZ
    LD A, 6
    CALL SET_HCELL
    RET

; Check if any active enemy overlaps half-col B, row C -> Z if occupied, NZ if clear
ENEMY_AT_HCELL:
    PUSH IX
    LD IX, RAM_ENEMIES
    LD D, 2
.ea_lp:
    LD A, (IX+0)
    OR A
    JR Z, .ea_n
    LD A, (IX+2)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    CP C
    JR NZ, .ea_n
    ; Enemy occupies half-cols [ex>>2, (ex>>2)+1]
    LD A, (IX+1)
    ADD A, 2
    SRL A
    SRL A           ; enemy left half-col
    CP B
    JR Z, .ea_hit
    INC A
    CP B
    JR Z, .ea_hit
.ea_n:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .ea_lp
    POP IX
    LD A, 1
    OR A
    RET
.ea_hit:
    POP IX
    XOR A
    RET

; Helper: Is half-cell value A passable for walking? (0=empty, 6=goal, 7=mushroom -> Z)
IS_HPASS:
    OR A
    RET Z
    CP 6
    RET Z
    CP 7
    RET

; Helper: Pick up mushroom if tile (B=hc, C=row) is 7 (clears both halves of that tile!)
PICK_MUSH_IF:
    CALL GET_HCELL
    CP 7
    RET NZ
    PUSH BC
    LD A, B
    AND $FE
    LD B, A
    XOR A
    CALL SET_HCELL
    INC B
    XOR A
    CALL SET_HCELL
    POP BC
    LD HL, G_MUSH
    INC (HL)
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    RET

; Helper: Shatter Brown Stone whose LEFT half is at (B=st_hc, C=row)!
SHATTER_BROWN:
    XOR A
    CALL SET_HCELL
    CALL SET_HFALL
    INC B
    XOR A
    CALL SET_HCELL
    CALL SET_HFALL
    CALL RESTORE_GOAL
    LD HL, (G_SCORE)
    LD DE, 5
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_BREAK
    CALL LOG_PUSH
    RET

FL_CHECK_RETRY:
    LD A, (V_KEY_RETRY)
    LD B, A
    LD A, (V_OLD_RETRY)
    LD C, A
    LD A, B
    LD (V_OLD_RETRY), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD HL, MSG_RETRY
    CALL LOG_PUSH
    CALL FL_LOAD_SCENE
    RET

FL_SCENE_CLEAR:
    LD HL, (G_SCORE)
    LD DE, 100
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, (G_SCENE)
    INC A
    CP 3
    JR C, .sc_o
    XOR A
.sc_o:
    LD (G_SCENE), A
    LD A, 4
    CALL PLAY_SFX
    LD HL, MSG_CLR
    CALL LOG_PUSH
    CALL FL_LOAD_SCENE
    RET

FL_PLAYER_DIE:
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
    CALL FL_LOAD_SCENE
    RET

FL_UPDATE_PLAYER:
    ; Throw Sleeping Mushroom check (edge-triggered [Z/X/SPACE])
    LD A, (V_KEY_FIRE)
    LD B, A
    LD A, (V_OLD_FIRE)
    LD C, A
    LD A, B
    LD (V_OLD_FIRE), A
    OR A
    JR Z, .mv_chk
    LD A, C
    OR A
    JR NZ, .mv_chk
    LD A, (SHOT_ACT)
    OR A
    JR NZ, .mv_chk
    LD A, (G_MUSH)
    OR A
    JR Z, .mv_chk
    DEC A
    LD (G_MUSH), A
    LD A, 1
    LD (HUD_DIRTY), A
    LD (SHOT_ACT), A
    LD A, (PL_X)
    LD (SHOT_X), A
    LD A, (PL_Y)
    LD (SHOT_Y), A
    LD A, (PL_FAC_X)
    ADD A, A
    LD (SHOT_VX), A
    LD A, (PL_FAC_Y)
    ADD A, A
    LD (SHOT_VY), A
    LD A, 1
    CALL PLAY_SFX

.mv_chk:
    LD A, (PL_MV_TMR)
    OR A
    JR Z, .mv_new
    DEC A
    LD (PL_MV_TMR), A
    LD A, (PL_X)
    LD HL, PL_VX
    ADD A, (HL)
    LD (PL_X), A
    LD A, (PL_Y)
    LD HL, PL_VY
    ADD A, (HL)
    LD (PL_Y), A
    RET

.mv_new:
    ; Flappy occupies half-cols (pl_hc, pl_hc+1) at row pl_row!
    LD A, (PL_X)
    SRL A
    SRL A
    LD (TMP_2), A   ; pl_hc (0..63)
    LD A, (PL_Y)
    RRCA
    RRCA
    RRCA
    AND 15
    LD (TMP_3), A   ; pl_row (0..15)

    LD A, (V_KEY_L)
    OR A
    JP NZ, .go_left
    LD A, (V_KEY_R)
    OR A
    JP NZ, .go_right
    LD A, (V_KEY_U)
    OR A
    JP NZ, .go_up
    LD A, (V_KEY_D)
    OR A
    JP NZ, .go_down
    RET

; --- MOVE / PUSH RIGHT BY 4px (1 HALF-TILE!) ---
.go_right:
    XOR A
    LD (PL_DIR), A
    LD (PL_FAC_Y), A
    LD A, 1
    LD (PL_FAC_X), A
    LD A, (TMP_2)
    ADD A, 2
    LD B, A         ; B = pl_hc + 2 (cell right of Flappy)
    LD A, (TMP_3)
    LD C, A
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .pr_st
    CALL PICK_MUSH_IF
    LD A, 1
    LD (PL_VX), A
    XOR A
    LD (PL_VY), A
    LD A, 4         ; 4px half-tile step!
    LD (PL_MV_TMR), A
    RET
.pr_st:
    ; Must be Stone Left-Half: 2 (Brown) or 4 (Blue)
    CP 2
    JR Z, .pr_is
    CP 4
    RET NZ
.pr_is:
    LD (TMP_0), A   ; 2 or 4
    LD A, B
    LD (TMP_4), A   ; st_hc = pl_hc + 2
    ADD A, 2
    LD B, A         ; cell right of stone = st_hc + 2
    CALL ENEMY_AT_HCELL
    JR Z, .pr_pinch
    CALL GET_HCELL
    OR A
    JR Z, .pr_push
    CP 6
    JR NZ, .pr_pinch
    LD A, (TMP_0)
    CP 4            ; Blue Stone can enter Blue Goal!
    JR Z, .pr_push
.pr_pinch:
    LD A, (TMP_0)
    CP 2
    RET NZ          ; Blue Stone never shatters!
    LD A, (TMP_4)
    LD B, A
    CALL SHATTER_BROWN
    RET
.pr_push:
    ; Shift Stone RIGHT by 4px: (st_hc, st_hc+1) -> (st_hc+1, st_hc+2)!
    LD A, (TMP_4)
    LD B, A
    XOR A
    CALL SET_HCELL
    CALL SET_HFALL
    INC B
    LD A, (TMP_0)
    CALL SET_HCELL
    XOR A
    CALL SET_HFALL
    INC B
    LD A, (TMP_0)
    INC A           ; right half (3 or 5)
    CALL SET_HCELL
    XOR A
    CALL SET_HFALL
    CALL RESTORE_GOAL
    LD A, 5
    CALL PLAY_SFX
    ; Check Blue Stone aligned on Blue Goal!
    LD A, (TMP_0)
    CP 4
    JR NZ, .pr_step
    LD A, (TMP_4)
    INC A
    LD HL, GOAL_HC
    CP (HL)
    JR NZ, .pr_step
    LD A, (TMP_3)
    LD HL, GOAL_ROW
    CP (HL)
    JP Z, FL_SCENE_CLEAR
.pr_step:
    LD A, 1
    LD (PL_VX), A
    XOR A
    LD (PL_VY), A
    LD A, 4
    LD (PL_MV_TMR), A
    RET

; --- MOVE / PUSH LEFT BY 4px (1 HALF-TILE!) ---
.go_left:
    LD A, 1
    LD (PL_DIR), A
    XOR A
    LD (PL_FAC_Y), A
    LD A, $FF
    LD (PL_FAC_X), A
    LD A, (TMP_2)
    DEC A
    LD B, A         ; B = pl_hc - 1 (cell left of Flappy)
    LD A, (TMP_3)
    LD C, A
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .pl_st
    CALL PICK_MUSH_IF
    LD A, $FF
    LD (PL_VX), A
    XOR A
    LD (PL_VY), A
    LD A, 4         ; 4px half-tile step!
    LD (PL_MV_TMR), A
    RET
.pl_st:
    ; Must be Stone Right-Half: 3 (Brown) or 5 (Blue)
    CP 3
    JR Z, .pl_is
    CP 5
    RET NZ
.pl_is:
    DEC A           ; convert to Left-Half ID: 2 (Brown) or 4 (Blue)
    LD (TMP_0), A
    LD A, B
    DEC A
    LD (TMP_4), A   ; st_hc = pl_hc - 2
    DEC A
    LD B, A         ; cell left of stone = st_hc - 1
    CALL ENEMY_AT_HCELL
    JR Z, .pl_pinch
    CALL GET_HCELL
    OR A
    JR Z, .pl_push
    CP 6
    JR NZ, .pl_pinch
    LD A, (TMP_0)
    CP 4
    JR Z, .pl_push
.pl_pinch:
    LD A, (TMP_0)
    CP 2
    RET NZ
    LD A, (TMP_4)
    LD B, A
    CALL SHATTER_BROWN
    RET
.pl_push:
    ; Shift Stone LEFT by 4px: (st_hc, st_hc+1) -> (st_hc-1, st_hc)!
    LD A, (TMP_4)
    INC A
    LD B, A
    XOR A
    CALL SET_HCELL
    CALL SET_HFALL
    DEC B
    LD A, (TMP_0)
    INC A           ; right half (3 or 5)
    CALL SET_HCELL
    XOR A
    CALL SET_HFALL
    DEC B
    LD A, (TMP_0)   ; left half (2 or 4)
    CALL SET_HCELL
    XOR A
    CALL SET_HFALL
    CALL RESTORE_GOAL
    LD A, 5
    CALL PLAY_SFX
    LD A, (TMP_0)
    CP 4
    JR NZ, .pl_step
    LD A, (TMP_4)
    DEC A
    LD HL, GOAL_HC
    CP (HL)
    JR NZ, .pl_step
    LD A, (TMP_3)
    LD HL, GOAL_ROW
    CP (HL)
    JP Z, FL_SCENE_CLEAR
.pl_step:
    LD A, $FF
    LD (PL_VX), A
    XOR A
    LD (PL_VY), A
    LD A, 4
    LD (PL_MV_TMR), A
    RET

; --- MOVE UP / VERTICAL PINCH-CRUSH AGAINST CEILING ---
.go_up:
    XOR A
    LD (PL_FAC_X), A
    LD A, $FF
    LD (PL_FAC_Y), A
    LD A, (TMP_3)
    DEC A
    LD C, A         ; target row = pl_row - 1
    LD A, (TMP_2)
    LD B, A         ; left half
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .pu_chk
    INC B           ; right half
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .pu_chk
    ; Both halves clear! Pick any mushroom & step UP 8px!
    DEC B
    CALL PICK_MUSH_IF
    INC B
    CALL PICK_MUSH_IF
    XOR A
    LD (PL_VX), A
    LD A, $FF
    LD (PL_VY), A
    LD A, 8
    LD (PL_MV_TMR), A
    RET
.pu_chk:
    ; Check if Brown Stone (2 or 3) is pinched against ceiling/wall/stone/enemy at row C-1!
    CP 2
    JR Z, .pu_b
    CP 3
    RET NZ
    DEC B           ; B = Brown Stone left half
.pu_b:
    LD A, B
    LD (TMP_4), A
    DEC C           ; row above Brown Stone
    CALL CHECK_VBLOCK
    RET NZ          ; Not blocked above -> not pinched!
    INC C
    LD A, (TMP_4)
    LD B, A
    CALL SHATTER_BROWN
    RET

; --- MOVE DOWN / VERTICAL PINCH-CRUSH AGAINST FLOOR ---
.go_down:
    XOR A
    LD (PL_FAC_X), A
    LD A, 1
    LD (PL_FAC_Y), A
    LD A, (TMP_3)
    INC A
    LD C, A         ; target row = pl_row + 1
    LD A, (TMP_2)
    LD B, A
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .pd_chk
    INC B
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .pd_chk
    DEC B
    CALL PICK_MUSH_IF
    INC B
    CALL PICK_MUSH_IF
    XOR A
    LD (PL_VX), A
    LD A, 1
    LD (PL_VY), A
    LD A, 8
    LD (PL_MV_TMR), A
    RET
.pd_chk:
    CP 2
    JR Z, .pd_b
    CP 3
    RET NZ
    DEC B           ; B = Brown Stone left half
.pd_b:
    LD A, B
    LD (TMP_4), A
    INC C           ; row below Brown Stone
    CALL CHECK_VBLOCK
    RET NZ          ; Empty below -> not pinched!
    DEC C
    LD A, (TMP_4)
    LD B, A
    CALL SHATTER_BROWN
    RET

; Helper: CHECK_VBLOCK(B=st_hc, C=check_row) -> Z if EITHER half (B,C) or (B+1,C) is blocked by wall/stone/enemy!
CHECK_VBLOCK:
    CALL ENEMY_AT_HCELL
    RET Z
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .cv_yes
    INC B
    CALL ENEMY_AT_HCELL
    JR Z, .cv_yes
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .cv_yes
    LD A, 1
    OR A            ; NZ = open
    RET
.cv_yes:
    XOR A           ; Z = blocked (pinched!)
    RET

; Update Thrown Sleeping Mushroom Projectile
FL_UPDATE_SHOT:
    LD A, (SHOT_ACT)
    OR A
    RET Z
    LD A, (SHOT_X)
    LD HL, SHOT_VX
    ADD A, (HL)
    LD (SHOT_X), A
    LD A, (SHOT_Y)
    LD HL, SHOT_VY
    ADD A, (HL)
    LD (SHOT_Y), A
    LD A, (SHOT_X)
    ADD A, 4
    SRL A
    SRL A
    AND 63
    LD B, A
    LD A, (SHOT_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .sh_kill
    LD IX, RAM_ENEMIES
    LD D, 2
.sh_e:
    LD A, (IX+0)
    OR A
    JR Z, .sh_en
    LD A, (SHOT_X)
    SUB (IX+1)
    JR NC, .sdx
    NEG
.sdx:
    CP 8
    JR NC, .sh_en
    LD A, (SHOT_Y)
    SUB (IX+2)
    JR NC, .sdy
    NEG
.sdy:
    CP 8
    JR NC, .sh_en
    LD (IX+3), 1
    LD (IX+4), 240
    XOR A
    LD (SHOT_ACT), A
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_SLEEP
    CALL LOG_PUSH
    RET
.sh_en:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .sh_e
    RET
.sh_kill:
    XOR A
    LD (SHOT_ACT), A
    RET

; --- TRUE 4px HALF-LEDGE BALANCING GRAVITY (runs every 6 frames, bottom-to-top!) ---
; A stone at (hc, hc+1) ONLY falls if BOTH (hc, r+1) AND (hc+1, r+1) are completely unsupported!
FL_UPDATE_GRAVITY:
    LD HL, GRAV_TMR
    INC (HL)
    LD A, (HL)
    CP 6
    RET C
    XOR A
    LD (HL), A

    LD C, 14            ; row = 14 down to 1
.gr_row:
    LD B, 12            ; hc = 12..51 (playable interior half-cols)
.gr_col:
    PUSH BC
    CALL GET_HCELL
    CP 2
    JR Z, .gr_st
    CP 4
    JP NZ, .gr_nxt
.gr_st:
    LD (TMP_0), A       ; 2=Brown Left, 4=Blue Left
    ; Check if Flappy overlaps (B, C+1) or (B+1, C+1)!
    LD A, (PL_Y)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    LD D, A
    LD A, C
    INC A
    CP D
    JR NZ, .gr_bel
    ; Flappy is on row C+1! Check horizontal overlap with [B, B+1] (Flappy spans [pl_hc, pl_hc+1])
    LD A, (PL_X)
    ADD A, 2
    SRL A
    SRL A               ; pl_hc
    SUB B               ; pl_hc - B in {-1, 0, +1} -> overlaps!
    CP 2
    JR C, .gr_pl_ov
    CP $FF
    JR NZ, .gr_bel
.gr_pl_ov:
    ; Flappy is directly underneath! If stone was ALREADY falling -> SQUASH! Else Flappy balances it!
    CALL GET_HFALL
    OR A
    JP Z, .gr_nxt
    POP BC
    CALL FL_PLAYER_DIE
    RET

.gr_bel:
    ; Check BOTH half-cells below: (B, C+1) and (B+1, C+1)!
    INC C
    CALL GET_HCELL
    LD (TMP_1), A       ; left below
    INC B
    CALL GET_HCELL
    LD (TMP_2), A       ; right below
    DEC B
    DEC C
    ; Left below must be 0 (or 6 if Blue Stone)
    LD A, (TMP_1)
    OR A
    JR Z, .gr_b2
    CP 6
    JP NZ, .gr_stop
    LD A, (TMP_0)
    CP 4
    JP NZ, .gr_stop
.gr_b2:
    ; Right below must ALSO be 0 (or 6 if Blue Stone) -> otherwise BALANCES ON HALF-LEDGE!
    LD A, (TMP_2)
    OR A
    JR Z, .gr_can
    CP 6
    JP NZ, .gr_stop
    LD A, (TMP_0)
    CP 4
    JP NZ, .gr_stop

.gr_can:
    ; Check if an Enemy is directly below at row C+1 overlapping [B, B+1]
    INC C
    PUSH IX
    LD IX, RAM_ENEMIES
    LD D, 2
.gr_en:
    LD A, (IX+0)
    OR A
    JR Z, .gr_enn
    LD A, (IX+2)
    ADD A, 4
    RRCA
    RRCA
    RRCA
    AND 15
    CP C
    JR NZ, .gr_enn
    LD A, (IX+1)
    ADD A, 2
    SRL A
    SRL A
    SUB B
    CP 2
    JR C, .gr_ehit
    CP $FF
    JR NZ, .gr_enn
.gr_ehit:
    LD A, (TMP_0)
    CP 2
    JR NZ, .gr_bl_en
    LD (IX+0), 0        ; Brown Stone CRUSHES Unicorn!
    LD HL, (G_SCORE)
    LD DE, 20
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 1
    LD (HUD_DIRTY), A
    LD A, 2
    CALL PLAY_SFX
    LD HL, MSG_CRUSH
    CALL LOG_PUSH
    JR .gr_enn
.gr_bl_en:
    POP IX
    DEC C
    JR .gr_stop
.gr_enn:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .gr_en
    POP IX
    DEC C

    ; Drop stone 1 row down! (clears (B,C),(B+1,C), writes (B,C+1),(B+1,C+1), sets HFALL=1)
    XOR A
    CALL SET_HCELL
    CALL SET_HFALL
    INC B
    XOR A
    CALL SET_HCELL
    CALL SET_HFALL
    DEC B
    INC C
    LD A, (TMP_0)
    CALL SET_HCELL
    LD A, 1
    CALL SET_HFALL
    INC B
    LD A, (TMP_0)
    INC A
    CALL SET_HCELL
    LD A, 1
    CALL SET_HFALL
    DEC B
    CALL RESTORE_GOAL
    ; Did Blue Stone land aligned on Blue Goal?!
    LD A, (TMP_0)
    CP 4
    JR NZ, .gr_d2
    LD A, B
    LD HL, GOAL_HC
    CP (HL)
    JR NZ, .gr_d2
    LD A, C
    LD HL, GOAL_ROW
    CP (HL)
    JR NZ, .gr_d2
    POP BC
    JP FL_SCENE_CLEAR
.gr_d2:
    DEC C
    JR .gr_nxt

.gr_stop:
    ; Intact landing! Brown Stone NEVER shatters from falling onto floor!
    XOR A
    CALL SET_HFALL
    INC B
    XOR A
    CALL SET_HFALL
    DEC B

.gr_nxt:
    POP BC
    INC B
    LD A, B
    CP 52
    JP C, .gr_col
    DEC C
    LD A, C
    OR A
    JP NZ, .gr_row
    RET

; Update Unicorn Enemies (move every 4th frame)
FL_UPDATE_ENEMIES:
    LD A, (V_FRAME)
    AND 3
    RET NZ
    LD IX, RAM_ENEMIES
    LD D, 2
.eu_lp:
    PUSH DE
    LD A, (IX+0)
    OR A
    JP Z, .eu_n
    LD A, (IX+3)
    OR A
    JR Z, .eu_mv
    DEC (IX+4)
    JP NZ, .eu_n
    LD (IX+3), 0
    JP .eu_n

.eu_mv:
    LD A, (IX+1)
    AND 3
    JP NZ, .eu_step
    LD A, (IX+2)
    AND 7
    JP NZ, .eu_step
    LD A, (IX+1)
    SRL A
    SRL A
    LD B, A         ; enemy left half-col
    LD A, (IX+2)
    RRCA
    RRCA
    RRCA
    AND 15
    LD C, A         ; enemy row
    LD A, (PL_X)
    CP (IX+1)
    JR Z, .eu_try_y
    JR C, .eu_hl
    INC B
    INC B
    CALL GET_HCELL
    DEC B
    DEC B
    CALL IS_HPASS
    JR NZ, .eu_try_y
    LD (IX+5), 1
    LD (IX+6), 0
    JR .eu_step
.eu_hl:
    DEC B
    CALL GET_HCELL
    INC B
    CALL IS_HPASS
    JR NZ, .eu_try_y
    LD (IX+5), $FF
    LD (IX+6), 0
    JR .eu_step
.eu_try_y:
    LD A, (PL_Y)
    CP (IX+2)
    JR Z, .eu_stop
    JR C, .eu_vu
    INC C
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .eu_st_d
    INC B
    CALL GET_HCELL
    DEC B
    CALL IS_HPASS
    JR NZ, .eu_st_d
    DEC C
    LD (IX+5), 0
    LD (IX+6), 1
    JR .eu_step
.eu_st_d:
    DEC C
    JR .eu_stop
.eu_vu:
    DEC C
    CALL GET_HCELL
    CALL IS_HPASS
    JR NZ, .eu_st_u
    INC B
    CALL GET_HCELL
    DEC B
    CALL IS_HPASS
    JR NZ, .eu_st_u
    INC C
    LD (IX+5), 0
    LD (IX+6), $FF
    JR .eu_step
.eu_st_u:
    INC C
.eu_stop:
    LD (IX+5), 0
    LD (IX+6), 0

.eu_step:
    LD A, (IX+1)
    ADD A, (IX+5)
    LD (IX+1), A
    LD A, (IX+2)
    ADD A, (IX+6)
    LD (IX+2), A

    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .ehx
    NEG
.ehx:
    CP 6
    JR NC, .eu_n
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .ehy
    NEG
.ehy:
    CP 6
    JR NC, .eu_n
    POP DE
    CALL FL_PLAYER_DIE
    RET

.eu_n:
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC D
    JP NZ, .eu_lp
    RET

FL_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_DIR)
    ADD A, A
    LD C, A
    LD A, (V_FRAME)
    AND 8
    JR Z, .fp_s
    INC C
.fp_s:
    LD (HL), C
    INC HL
    LD (HL), $0B
    INC HL

    LD IX, RAM_ENEMIES
    LD B, 2
.es_lp:
    LD A, (IX+0)
    OR A
    JR Z, .es_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (IX+3)
    OR A
    JR NZ, .es_sl
    LD A, (V_FRAME)
    AND 8
    LD C, 4
    JR Z, .es_p
    LD C, 5
.es_p:
    LD (HL), C
    INC HL
    LD (HL), $09
    INC HL
    JR .es_n
.es_sl:
    LD (HL), 6
    INC HL
    LD (HL), $07
    INC HL
.es_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .es_lp

    LD A, (SHOT_ACT)
    OR A
    JR Z, .sat_e
    LD A, (SHOT_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (SHOT_X)
    LD (HL), A
    INC HL
    LD (HL), 7
    INC HL
    LD (HL), $08
    INC HL

.sat_e:
    LD (HL), $D0
    RET

FL_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_SCENE
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_MUSH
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
    LD HL, STR_GOAL
    LD B, 80
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    LD HL, RAM_HUD_PGT + 256 + 40
    LD DE, RAM_HUD_PGT + 256 + 41
    LD BC, 15
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 112
    LD DE, RAM_HUD_PGT + 256 + 113
    LD BC, 15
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

    LD A, (G_SCENE)
    INC A
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_MUSH)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 112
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
    LD B, 16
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
    LD (V_KEY_FIRE), A
    LD (V_KEY_RETRY), A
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
    LD (V_KEY_FIRE), A
.nx:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RETRY), A
.nrt:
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
    LD (V_KEY_FIRE), A
    RET

FL_PSG_UPDATE:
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
    LD A, 4
    LD E, $A0
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s1:
    LD A, 4
    LD E, $40
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3:
    LD A, 4
    LD E, $30
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4:
    LD A, 4
    LD E, $20
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s5:
    LD A, 4
    LD E, $70
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 8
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
    LD A, 8
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

STR_TITLE:     DB "FLAPPY 8X8", 0
STR_BADGE:     DB "[4PX/H]", 0
STR_SCENE:     DB "SCENE", 0
STR_MUSH:      DB "MUSH", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_LIVES:     DB "LIVES", 0
STR_GOAL:      DB "4PX HALF-TILE SHIFT READY!", 0
STR_KEY_GUIDE: DB "[ARROWS]4PX MOVE/PUSH  [Z/X/SP]MUSH  [R]RETRY", 0

MSG_B1:        DB "> FLAPPY 8X8 (4PX HALF-TILE ENGINE) READY!", 0
MSG_B2:        DB "> PUSH STONES BY 4PX! BALANCE ON HALF-LEDGES!", 0
MSG_B3:        DB "> PINCH BROWN STONES TO CRUSH! [R]RETRY", 0
MSG_SLEEP:     DB "> UNICORN ASLEEP (ZZZ)! DROP A STONE OR PASS!", 0
MSG_CRUSH:     DB "> UNICORN CRUSHED BY BROWN STONE! +200!", 0
MSG_BREAK:     DB "> BROWN STONE PINCH-CRUSHED! +50!", 0
MSG_CLR:       DB "> SCENE CLEAR! +1000 BONUS! NEXT PUZZLE!", 0
MSG_DIE:       DB "> OUCH! RETRYING CURRENT SCENE...", 0
MSG_RETRY:     DB "> SCENE RESET! TRY ANOTHER STRATEGY!", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/fl_assets/fl_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/fl_assets/fl_pgt.bin"
    ORG $6600
DATA_PCT:
    INCBIN "build/fl_assets/fl_pct.bin"
    ORG $6800
DATA_SCENES:
    INCBIN "build/fl_assets/fl_scenes.bin"
"""

def build_flappy():
    sc_bin = encode_scenes()
    sc_path = os.path.join(BASE_DIR, "build", "fl_assets", "fl_scenes.bin")
    os.makedirs(os.path.dirname(sc_path), exist_ok=True)
    with open(sc_path, "wb") as f:
        f.write(sc_bin)
    src = make_flappy_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_flappy.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_flappy.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_flappy.rom (4px Half-Tile Engine): {len(rom)}B (used {used}B / 32768B, scenes={len(sc_bin)}B)")

if __name__ == "__main__":
    build_flappy()
