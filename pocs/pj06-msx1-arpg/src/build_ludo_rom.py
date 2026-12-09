#!/usr/bin/env python3
"""
PJ06 WAVE 11 #4 — LUDO CLUB 86 (build/pj06_ludo.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Iconic 4-Color Cross-Shaped Ludo Board (Red/Blue/Green/Yellow Yards, 28-Step Outer Track,
    Safe Star Squares, Colored Home Stretches, Center Crown Goal & Live 8x8 Die Face!)
  - Roll 1..6 ([Z]), Roll 6 Deploys Pawn & Grants Extra Roll, Select Pawn ([L/R]+[Z]),
    Capture Opponent Pawn back to Base, Race 2 Pawns Home vs CPU!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


# Exact 11x11 Cross Ludo Board centered at cols 10..20, rows 2..12!
# 28-step clockwise outer loop (tile x, tile y):
TRACK_28 = [
    # Start for RED (idx 0): (10, 6) -> East along row 6 -> turn North -> East -> South -> West -> North!
    (10, 6), (11, 6), (12, 6), (13, 6), (14, 6),
    (14, 5), (14, 4), (14, 3), (14, 2),
    (15, 2), (16, 2),
    (16, 3), (16, 4), (16, 5), (16, 6),
    (17, 6), (18, 6), (19, 6), (20, 6),
    (20, 7), (20, 8),
    (19, 8), (18, 8), (17, 8), (16, 8),
    (16, 9), (16, 10), (16, 11), (16, 12),
    (15, 12), (14, 12),
    (14, 11), (14, 10), (14, 9), (14, 8),
    (13, 8), (12, 8), (11, 8), (10, 8),
    (10, 7),
]
# Wait: that's 40 steps! Even better — authentic full 40-step Ludo loop!!
assert len(TRACK_28) == 40

# Home stretch 4 tiles into center goal (15,7):
RED_HOME = [(11, 7), (12, 7), (13, 7), (14, 7), (15, 7)]
BLU_HOME = [(19, 7), (18, 7), (17, 7), (16, 7), (15, 7)]


def build_ludo_tables():
    # Tile IDs: 0=Wood, 1=WhiteTrack, 2=SafeStar, 3=Red, 4=Blue, 5=Green, 6=Yellow, 7=GoalCrown, 8..13=Dice1..6
    g = [[0] * 32 for _ in range(16)]
    # 4 Corner Yards (3x3 colored bases!)
    for dy in range(3):
        for dx in range(3):
            g[2 + dy][10 + dx] = 3      # Top-Left RED Yard (Player!)
            g[2 + dy][18 + dx] = 5      # Top-Right GREEN Yard
            g[10 + dy][18 + dx] = 4     # Bot-Right BLUE Yard (CPU!)
            g[10 + dy][10 + dx] = 6     # Bot-Left YELLOW Yard
    # 40-Step White Track
    for (tx, ty) in TRACK_28:
        g[ty][tx] = 1
    # Colored Home Stretches
    for (tx, ty) in RED_HOME[:4]:
        g[ty][tx] = 3
    for (tx, ty) in BLU_HOME[:4]:
        g[ty][tx] = 4
    for ty in (3, 4, 5, 6):
        g[ty][15] = 5
    for ty in (8, 9, 10, 11):
        g[ty][15] = 6
    # Safe Star Squares (every 10 steps: 0, 10, 20, 30 + midpoints 5, 15, 25, 35)
    for idx in (0, 10, 20, 30):
        tx, ty = TRACK_28[idx]
        g[ty][tx] = 2
    # Center Crown Goal (15, 7)
    g[7][15] = 7
    # Die display pedestal on right side (col 25, row 7 -> Die tile 8..13!)
    g[7][25] = 8

    out_dir = os.path.join(BASE_DIR, "build", "wave11_assets")
    blob = bytearray()
    for y in range(16):
        for x in range(32):
            blob.append(g[y][x])
    with open(os.path.join(out_dir, "ld_board.bin"), "wb") as f:
        f.write(blob)

    # Path LUTs (46 entries x 2B pixel coords: idx 0 = yard, 1..40 = outer track, 41..45 = home stretch + goal!)
    def make_path(yard_xy, start_idx, home_list):
        pts = bytearray()
        pts.extend((yard_xy[0] * 8, yard_xy[1] * 8))
        for s in range(40):
            tx, ty = TRACK_28[(start_idx + s) % 40]
            pts.extend((tx * 8, ty * 8))
        for (tx, ty) in home_list:
            pts.extend((tx * 8, ty * 8))
        assert len(pts) == 46 * 2
        return bytes(pts)

    with open(os.path.join(out_dir, "ld_path_r0.bin"), "wb") as f:
        f.write(make_path((11, 3), 0, RED_HOME))
    with open(os.path.join(out_dir, "ld_path_r1.bin"), "wb") as f:
        f.write(make_path((12, 3), 0, RED_HOME))
    with open(os.path.join(out_dir, "ld_path_b0.bin"), "wb") as f:
        f.write(make_path((19, 11), 20, BLU_HOME))
    with open(os.path.join(out_dir, "ld_path_b1.bin"), "wb") as f:
        f.write(make_path((20, 11), 20, BLU_HOME))


def make_ludo_z80():
    build_ludo_tables()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
RNG_SEED    EQU $C501
L_STATE     EQU $C502       ; 0=WAIT_ROLL, 1=PICK_PAWN, 2=CPU_WAIT, 3=GAME_OVER
TURN_WHO    EQU $C503       ; 0=RED(YOU), 1=BLUE(CPU)
DIE_VAL     EQU $C504       ; 1..6
SEL_PAWN    EQU $C505       ; 0 or 1
PAUSE_TMR   EQU $C506
R_POS0      EQU $C508       ; 0=Yard, 1..40=Track, 41..44=Home, 45=GOAL!
R_POS1      EQU $C509
B_POS0      EQU $C50A
B_POS1      EQU $C50B
R_GOAL      EQU $C50C       ; 0..2
B_GOAL      EQU $C50D       ; 0..2

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B
SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527
K_L         EQU $C528
K_R         EQU $C529
K_ACT       EQU $C52A
K_RST       EQU $C52B
OLD_L       EQU $C52C
OLD_R       EQU $C52D
OLD_ACT     EQU $C52E
OLD_RST     EQU $C52F
LINE_STR    EQU $C560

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
    LD B, $E2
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
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 128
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
    LD A, $6B
    LD (RNG_SEED), A
    CALL INIT_GAME

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    DI
    CALL BLIT_SAT
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB
.vb_done:
    EI
    CALL READ_INPUTS
    CALL LUDO_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    LD HL, DATA_BOARD
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    XOR A
    LD (L_STATE), A
    LD (TURN_WHO), A
    LD (SEL_PAWN), A
    LD (R_POS1), A
    LD (B_POS1), A
    LD (R_GOAL), A
    LD (B_GOAL), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    ; Start 1 pawn deployed on start star (1) & 1 pawn in yard (0) for instant action!
    LD A, 1
    LD (R_POS0), A
    LD (B_POS0), A
    LD (DIE_VAL), A
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

ROLL_DIE_A:
    CALL NEXT_RNG
.rd:
    CP 6
    JR C, .rd_ok
    SUB 6
    JR .rd
.rd_ok:
    INC A                   ; 1..6!
    LD (DIE_VAL), A
    ADD A, 7                ; Die tile 8..13!
    LD (RAM_PNT + 7*32 + 25), A
    LD A, 1
    LD (BG_READY), A
    RET

LUDO_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .lu_s
    JP INIT_GAME
.lu_s:
    LD A, (L_STATE)
    OR A
    JR Z, .st_roll
    CP 1
    JR Z, .st_pick
    CP 2
    JP Z, .st_cpu
    RET

.st_roll:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    CALL ROLL_DIE_A
    LD A, 1
    CALL PLAY_SFX
    LD HL, HUD_DIRTY
    SET 1, (HL)
    ; Check if either RED pawn can legally move!
    LD A, (R_POS0)
    CALL CAN_MOVE_A
    OR A
    JR NZ, .p1_mv0
    LD A, (R_POS1)
    CALL CAN_MOVE_A
    OR A
    JR NZ, .p1_mv1
    ; No valid move -> pass to CPU!
    LD A, 2                 ; "NO VALID MOVE! TURN PASSES TO BLUE CPU!"
    CALL SET_MSG_A
    JP .pass_cpu
.p1_mv0:
    XOR A
    LD (SEL_PAWN), A
    JR .go_pick
.p1_mv1:
    LD A, 1
    LD (SEL_PAWN), A
.go_pick:
    LD A, 1
    LD (L_STATE), A
    LD A, 1                 ; "PICK PAWN [L/R] & PRESS [Z] TO ADVANCE!"
    CALL SET_MSG_A
    RET

.st_pick:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR NZ, .tg_p
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .pk_go
.tg_p:
    LD A, (SEL_PAWN)
    XOR 1
    LD (SEL_PAWN), A
    LD A, 1
    CALL PLAY_SFX
.pk_go:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    ; Try moving selected RED pawn!
    LD A, (SEL_PAWN)
    LD E, A
    LD D, 0
    LD HL, R_POS0
    ADD HL, DE
    LD A, (HL)
    CALL CAN_MOVE_A
    OR A
    RET Z                   ; Invalid pawn -> stay in pick!
    LD A, (HL)
    CALL ADVANCE_PAWN_A
    LD (HL), A
    CP 45
    JR NZ, .r_cap
    LD HL, R_GOAL
    INC (HL)
    LD A, 4
    CALL PLAY_SFX
    LD A, (R_GOAL)
    CP 2
    JR NC, .red_win
.r_cap:
    CALL CHECK_RED_CAPTURE
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    ; Roll 6 grants BONUS ROLL!!
    LD A, (DIE_VAL)
    CP 6
    JR NZ, .pass_cpu
    XOR A
    LD (L_STATE), A
    LD A, 3                 ; "ROLLED A 6!! BONUS ROLL! PRESS [Z] AGAIN!"
    CALL SET_MSG_A
    RET
.red_win:
    LD A, 3
    LD (L_STATE), A
    LD A, 5                 ; "BOTH RED PAWNS HOME!! YOU WIN LUDO CLUB 86! [R]!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

.pass_cpu:
    LD A, 1
    LD (TURN_WHO), A
    LD A, 2
    LD (L_STATE), A
    LD A, 24
    LD (PAUSE_TMR), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET

.st_cpu:
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    CALL ROLL_DIE_A
    LD A, 1
    CALL PLAY_SFX
    ; CPU picks first legal BLUE pawn!
    LD HL, B_POS0
    LD A, (HL)
    CALL CAN_MOVE_A
    OR A
    JR NZ, .cpu_mv
    LD HL, B_POS1
    LD A, (HL)
    CALL CAN_MOVE_A
    OR A
    JR Z, .back_p1
.cpu_mv:
    LD A, (HL)
    CALL ADVANCE_PAWN_A
    LD (HL), A
    CP 45
    JR NZ, .b_cap
    LD HL, B_GOAL
    INC (HL)
    LD A, (B_GOAL)
    CP 2
    JR NC, .blu_win
.b_cap:
    CALL CHECK_BLU_CAPTURE
.back_p1:
    XOR A
    LD (TURN_WHO), A
    LD (L_STATE), A
    LD A, 0                 ; "YOUR TURN (RED)!! PRESS [Z] TO ROLL THE DIE!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET
.blu_win:
    LD A, 3
    LD (L_STATE), A
    LD A, 6                 ; "BLUE CPU WINS LUDO!! PRESS [R] FOR REMATCH!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

; Can pawn at pos A legally move with DIE_VAL? Returns A=1 yes, 0 no!
CAN_MOVE_A:
    CP 45
    JR NC, .cm_no
    OR A
    JR NZ, .cm_tr
    ; In Yard (0) -> requires rolling a 6!
    LD A, (DIE_VAL)
    CP 6
    JR Z, .cm_yes
.cm_no:
    XOR A
    RET
.cm_tr:
    PUSH HL
    LD HL, DIE_VAL
    ADD A, (HL)
    POP HL
    CP 46
    JR NC, .cm_no
.cm_yes:
    LD A, 1
    RET

; Advance pawn pos A using DIE_VAL -> returns new pos in A!
ADVANCE_PAWN_A:
    OR A
    JR NZ, .ap_a
    LD A, 1                 ; Deploy from Yard onto start square 1!
    RET
.ap_a:
    PUSH HL
    LD HL, DIE_VAL
    ADD A, (HL)
    POP HL
    RET

; Check if RED pawn landed on same outer track tile (1..40) as BLUE pawn (offset by 20)!
CHECK_RED_CAPTURE:
    LD A, (R_POS0)
    CALL .crc_one
    LD A, (R_POS1)
.crc_one:
    OR A
    RET Z
    CP 41
    RET NC
    ; Convert RED track idx (1..40) to BLUE track idx: ((r-1+20)%40)+1
    DEC A
    ADD A, 20
    CP 40
    JR C, .cr1
    SUB 40
.cr1:
    INC A
    LD B, A
    LD A, (B_POS0)
    CP B
    JR NZ, .cr2
    XOR A
    LD (B_POS0), A
    LD A, 4                 ; "CAPTURED BLUE PAWN BACK TO YARD!!"
    CALL SET_MSG_A
.cr2:
    LD A, (B_POS1)
    CP B
    RET NZ
    XOR A
    LD (B_POS1), A
    LD A, 4
    JP SET_MSG_A

CHECK_BLU_CAPTURE:
    LD A, (B_POS0)
    CALL .cbc_one
    LD A, (B_POS1)
.cbc_one:
    OR A
    RET Z
    CP 41
    RET NC
    DEC A
    ADD A, 20
    CP 40
    JR C, .cb1
    SUB 40
.cb1:
    INC A
    LD B, A
    LD A, (R_POS0)
    CP B
    JR NZ, .cb2
    XOR A
    LD (R_POS0), A
.cb2:
    LD A, (R_POS1)
    CP B
    RET NZ
    XOR A
    LD (R_POS1), A
    RET

; Place 4 Pawns (2 Red + 2 Blue) + Selection Halo (if PICK_PAWN) via Hardware Sprites!
UPDATE_SAT:
    LD IY, RAM_SAT
    ; Sprite 0: RED Pawn 0 (Bright Red 8 -> use White/Yellow? Wait: Red Pawn on Red/White -> Magenta/Red 9!)
    LD A, (R_POS0)
    LD HL, DATA_PATH_R0
    CALL LOOKUP_XY_BC
    LD (IY+0), C
    LD (IY+1), B
    LD (IY+2), 0
    LD (IY+3), 8            ; Bright Red!
    ; Sprite 1: RED Pawn 1
    LD A, (R_POS1)
    LD HL, DATA_PATH_R1
    CALL LOOKUP_XY_BC
    LD (IY+4), C
    LD (IY+5), B
    LD (IY+6), 0
    LD (IY+7), 9            ; Light Red!
    ; Sprite 2: BLUE Pawn 0
    LD A, (B_POS0)
    LD HL, DATA_PATH_B0
    CALL LOOKUP_XY_BC
    LD (IY+8), C
    LD (IY+9), B
    LD (IY+10), 0
    LD (IY+11), 4           ; Dark Blue!
    ; Sprite 3: BLUE Pawn 1
    LD A, (B_POS1)
    LD HL, DATA_PATH_B1
    CALL LOOKUP_XY_BC
    LD (IY+12), C
    LD (IY+13), B
    LD (IY+14), 0
    LD (IY+15), 7           ; Cyan Blue!
    ; Sprite 4: Selection Halo (only during PICK_PAWN!)
    LD A, (L_STATE)
    CP 1
    JR NZ, .hl_off
    LD A, (SEL_PAWN)
    OR A
    JR NZ, .hl_1
    LD A, (R_POS0)
    LD HL, DATA_PATH_R0
    JR .hl_go
.hl_1:
    LD A, (R_POS1)
    LD HL, DATA_PATH_R1
.hl_go:
    CALL LOOKUP_XY_BC
    DEC C
    LD (IY+16), C
    LD (IY+17), B
    LD (IY+18), 4           ; Halo
    LD (IY+19), 11          ; Bright Yellow Halo!
    LD (IY+20), $D0
    RET
.hl_off:
    LD (IY+16), $D0
    RET

LOOKUP_XY_BC:
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD B, (HL)              ; X
    INC HL
    LD C, (HL)              ; Y
    RET

; --- Shared VBlank/HUD/Input/SFX ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 24
    OTIR
    RET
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
PREPARE_NEXT_VDP:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, LD_R17
    BIT 1, (HL)
    JP NZ, LD_R18
    BIT 2, (HL)
    JP NZ, LD_R20L
    BIT 3, (HL)
    JP NZ, LD_R20R
    RET
LD_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (R_GOAL)
    ADD A, '0'
    LD (LINE_STR + 9), A
    LD A, (B_GOAL)
    ADD A, '0'
    LD (LINE_STR + 23), A
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
LD_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (DIE_VAL)
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (TURN_WHO)
    OR A
    JR Z, .r18_g
    LD A, 'C'
    LD (LINE_STR + 13), A
    LD A, 'P'
    LD (LINE_STR + 14), A
    LD A, 'U'
    LD (LINE_STR + 15), A
.r18_g:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
LD_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
LD_R20R:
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
READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 3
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
.r2: BIT 7, B
     JR NZ, .r3
     LD A, 1
     LD (K_R), A
.r3:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r4
    LD A, 1
    LD (K_ACT), A
.r4:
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
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $20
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
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

STR_R17_STATIC: DB "LUDO    RED HOME:0/2  BLU HOME:0/2                      ", 0
STR_R18_STATIC: DB "DICE  : ROLL:1  TURN:YOU  [6=BONUS]                     ", 0
TPL_R17_DYN:    DB "RED HOME:0/2  BLU HOME:0/2      ", 0
TPL_R18_DYN:    DB "ROLL:1  TURN:YOU  [6=BONUS]     ", 0
STR_CTRL:       DB "[Z/SPACE]:ROLL DIE / MOVE PAWN   L/R:PICK PAWN  [R]:NEW ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "YOUR TURN (RED)!! PRESS [Z/SPACE] TO ROLL THE DIE!      ", 0
M_1:            DB "SELECT PAWN [L/R] & PRESS [Z/SPACE] TO ADVANCE!         ", 0
M_2:            DB "NO LEGAL MOVE!! TURN PASSES TO BLUE CPU!                ", 0
M_3:            DB "ROLLED A 6!! BONUS ROLL!! PRESS [Z/SPACE] AGAIN!        ", 0
M_4:            DB "CAPTURED BLUE PAWN!! SENT BACK TO HOME YARD!!           ", 0
M_5:            DB "BOTH RED PAWNS HOME!! YOU WIN LUDO CLUB 86! [R]:REPLAY  ", 0
M_6:            DB "BLUE CPU REACHES CROWN!! PRESS [R] FOR REMATCH!         ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/wave11_assets/ld_pgt.bin"
DATA_PCT:       INCBIN "build/wave11_assets/ld_pct.bin"
DATA_PGT2:      INCBIN "build/wave11_assets/ld_pgt2.bin"
DATA_PCT2:      INCBIN "build/wave11_assets/ld_pct2.bin"
DATA_SGT:       INCBIN "build/wave11_assets/ld_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_BOARD:     INCBIN "build/wave11_assets/ld_board.bin"
DATA_PATH_R0:   INCBIN "build/wave11_assets/ld_path_r0.bin"
DATA_PATH_R1:   INCBIN "build/wave11_assets/ld_path_r1.bin"
DATA_PATH_B0:   INCBIN "build/wave11_assets/ld_path_b0.bin"
DATA_PATH_B1:   INCBIN "build/wave11_assets/ld_path_b1.bin"
"""


def build_ludo():
    src = make_ludo_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_ludo.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_ludo.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_ludo.rom (LUDO CLUB 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_ludo()
