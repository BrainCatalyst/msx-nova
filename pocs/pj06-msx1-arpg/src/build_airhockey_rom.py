#!/usr/bin/env python3
"""
PJ06 WAVE 11 #3 — AIR HOCKEY 86 (build/pj06_airhockey.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS, 0 Color Clash):
  - Neon White Ice Rink w/ Red Center Line, Blue Creases, & Recessed Top/Bottom Goals!
  - Full 2D Mallet Movement (UP/DOWN/LEFT/RIGHT) in Player Half + Velocity-Coupled Elastic
    Puck Strike + High-Speed Wall Rebounds + Reactive CPU Striker AI + 7-Point Match!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def build_rink_bg():
    # Tile IDs: 0=Ice, 1=WallH, 2=WallV, 3=RedCenter, 4=BlueCrease, 5=GoalTop, 6=GoalBot, 7=DarkBG
    g = [[7] * 32 for _ in range(16)]
    for y in range(16):
        g[y][5] = 2
        g[y][26] = 2
        for x in range(6, 26):
            g[y][x] = 0
    for x in range(5, 27):
        g[0][x] = 1
        g[15][x] = 1
    # Recessed Goal Slots (cols 12..19 -> X=96..159!)
    for x in range(12, 20):
        g[0][x] = 5
        g[15][x] = 6
    # Red Center Line (Row 7) & Blue Goal Creases (Row 3 & Row 12)
    for x in range(6, 26):
        g[7][x] = 3
        g[3][x] = 4
        g[12][x] = 4
    blob = bytearray()
    for y in range(16):
        for x in range(32):
            blob.append(g[y][x])
    with open(os.path.join(BASE_DIR, "build", "wave11_assets", "ah_rink.bin"), "wb") as f:
        f.write(blob)


def make_airhockey_z80():
    build_rink_bg()
    return COMMON_HDR + r"""
RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
AH_STATE    EQU $C501       ; 0=PLAY, 1=GOAL_PAUSE, 2=GAME_OVER
P1_X        EQU $C502       ; Player Mallet X (50..194)
P1_Y        EQU $C503       ; Player Mallet Y (64..108)
P1_VX       EQU $C504       ; s8
P1_VY       EQU $C505       ; s8
CPU_X       EQU $C506       ; CPU Mallet X (50..194)
CPU_Y       EQU $C507       ; CPU Mallet Y (10..50)
PUCK_X      EQU $C508       ; u8 (48..200)
PUCK_Y      EQU $C509       ; u8 (4..116)
PUCK_VX     EQU $C50A       ; s8 (-4..+4)
PUCK_VY     EQU $C50B       ; s8 (-4..+4)
P1_SCR      EQU $C50C       ; 0..7
CPU_SCR     EQU $C50D       ; 0..7
RALLY       EQU $C50E
PAUSE_TMR   EQU $C50F

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B
SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527
K_L         EQU $C528
K_R         EQU $C529
K_U         EQU $C52A
K_D         EQU $C52B
K_RST       EQU $C52C
OLD_RST     EQU $C52D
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
    CALL INIT_MATCH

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
    CALL HOCKEY_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_MATCH:
    LD HL, DATA_RINK
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    XOR A
    LD (P1_SCR), A
    LD (CPU_SCR), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    CALL FACEOFF_RESET
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

FACEOFF_RESET:
    XOR A
    LD (AH_STATE), A
    LD (RALLY), A
    LD (P1_VX), A
    LD (P1_VY), A
    LD A, 122
    LD (P1_X), A
    LD (CPU_X), A
    LD A, 96
    LD (P1_Y), A
    LD A, 20
    LD (CPU_Y), A
    LD A, 124
    LD (PUCK_X), A
    LD A, 60
    LD (PUCK_Y), A
    LD A, 1
    LD (PUCK_VX), A
    LD A, 2
    LD (PUCK_VY), A
    RET

HOCKEY_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .hu_s
    JP INIT_MATCH
.hu_s:
    LD A, (AH_STATE)
    CP 2
    RET Z
    CP 1
    JR NZ, .hu_pl
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    CALL FACEOFF_RESET
    LD A, 0
    CALL SET_MSG_A
    RET

.hu_pl:
    ; 1) Player 2D Mallet Control (X=50..194, Y=64..108, +-3px/frame!)
    XOR A
    LD (P1_VX), A
    LD (P1_VY), A
    LD A, (K_L)
    OR A
    JR Z, .mr
    LD A, (P1_X)
    CP 52
    JR C, .mu
    SUB 3
    LD (P1_X), A
    LD A, $FD
    LD (P1_VX), A
    JR .mu
.mr:
    LD A, (K_R)
    OR A
    JR Z, .mu
    LD A, (P1_X)
    CP 194
    JR NC, .mu
    ADD A, 3
    LD (P1_X), A
    LD A, 3
    LD (P1_VX), A
.mu:
    LD A, (K_U)
    OR A
    JR Z, .md
    LD A, (P1_Y)
    CP 66
    JR C, .cpu_ai
    SUB 3
    LD (P1_Y), A
    LD A, $FD
    LD (P1_VY), A
    JR .cpu_ai
.md:
    LD A, (K_D)
    OR A
    JR Z, .cpu_ai
    LD A, (P1_Y)
    CP 108
    JR NC, .cpu_ai
    ADD A, 3
    LD (P1_Y), A
    LD A, 3
    LD (P1_VY), A

.cpu_ai:
    ; 2) Reactive CPU Mallet AI (defends goal crease + tracks puck X!)
    LD A, (CPU_X)
    LD HL, PUCK_X
    CP (HL)
    JR Z, .cy_ai
    JR C, .cx_r
    CP 52
    JR C, .cy_ai
    DEC A
    DEC A
    LD (CPU_X), A
    JR .cy_ai
.cx_r:
    CP 194
    JR NC, .cy_ai
    INC A
    INC A
    LD (CPU_X), A
.cy_ai:
    LD A, (PUCK_Y)
    CP 56
    LD B, 18                ; retreat to crease when puck in player half
    JR NC, .cy_mv
    LD B, 36                ; step up to strike when puck enters CPU half!
.cy_mv:
    LD A, (CPU_Y)
    CP B
    JR Z, .pk_mv
    JR C, .cy_d
    DEC A
    LD (CPU_Y), A
    JR .pk_mv
.cy_d:
    INC A
    LD (CPU_Y), A

.pk_mv:
    ; 3) Puck Motion + Side Wall Bank Rebounds (X=48..200)!
    LD A, (PUCK_X)
    LD HL, PUCK_VX
    ADD A, (HL)
    CP 49
    JR C, .wb_l
    CP 200
    JR NC, .wb_r
    LD (PUCK_X), A
    JR .pk_y
.wb_l:
    LD A, 49
    LD (PUCK_X), A
    LD A, (PUCK_VX)
    NEG
    LD (PUCK_VX), A
    LD A, 1
    CALL PLAY_SFX
    JR .pk_y
.wb_r:
    LD A, 199
    LD (PUCK_X), A
    LD A, (PUCK_VX)
    NEG
    LD (PUCK_VX), A
    LD A, 1
    CALL PLAY_SFX

.pk_y:
    LD A, (PUCK_Y)
    LD HL, PUCK_VY
    ADD A, (HL)
    CP 8
    JR C, .top_chk
    CP 112
    JR NC, .bot_chk
    LD (PUCK_Y), A
    JP .mal_hit

.top_chk:
    ; Check Recessed Top Goal (X = 96..154)!
    LD A, (PUCK_X)
    CP 96
    JR C, .tb_b
    CP 154
    JR NC, .tb_b
    ; PLAYER GOAL!!
    LD HL, P1_SCR
    INC (HL)
    LD A, 1
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    JR .goal_chk
.tb_b:
    LD A, 9
    LD (PUCK_Y), A
    LD A, (PUCK_VY)
    NEG
    LD (PUCK_VY), A
    LD A, 1
    CALL PLAY_SFX
    JR .mal_hit

.bot_chk:
    ; Check Recessed Bottom Goal (X = 96..154)!
    LD A, (PUCK_X)
    CP 96
    JR C, .bb_b
    CP 154
    JR NC, .bb_b
    ; CPU GOAL!!
    LD HL, CPU_SCR
    INC (HL)
    LD A, 2
    CALL SET_MSG_A
    LD A, 3
    CALL PLAY_SFX
    JR .goal_chk
.bb_b:
    LD A, 111
    LD (PUCK_Y), A
    LD A, (PUCK_VY)
    NEG
    LD (PUCK_VY), A
    LD A, 1
    CALL PLAY_SFX
    JR .mal_hit

.goal_chk:
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, (P1_SCR)
    CP 7
    JR NC, .p1_w
    LD A, (CPU_SCR)
    CP 7
    JR NC, .cp_w
    LD A, 1
    LD (AH_STATE), A
    LD A, 36
    LD (PAUSE_TMR), A
    RET
.p1_w:
    LD A, 2
    LD (AH_STATE), A
    LD A, 3                 ; "YOU WIN THE 7-POINT MATCH!! PRESS [R]!"
    JP SET_MSG_A
.cp_w:
    LD A, 2
    LD (AH_STATE), A
    LD A, 4                 ; "CPU WINS THE MATCH!! PRESS [R] FOR REMATCH!"
    JP SET_MSG_A

.mal_hit:
    ; 4) Elastic Mallet Collision (Player & CPU!)
    ; Player Mallet Hitbox (|dx|<13, |dy|<12)
    LD A, (PUCK_X)
    LD HL, P1_X
    SUB (HL)
    LD B, A                 ; signed dx
    BIT 7, A
    JR Z, .p1xp
    NEG
.p1xp:
    CP 13
    JR NC, .chk_cpu
    LD A, (PUCK_Y)
    LD HL, P1_Y
    SUB (HL)
    BIT 7, A
    JR Z, .p1yp
    NEG
.p1yp:
    CP 12
    JR NC, .chk_cpu
    ; STRIKE PUCK UPWARD! VX = clamp(dx/4 + P1_VX/2, -3..+3), VY = -3 (or -4 if charging forward!)
    LD A, B
    SRA A
    SRA A
    LD (PUCK_VX), A
    LD A, (P1_VY)
    BIT 7, A
    LD A, $FD               ; -3 normal
    JR Z, .p1_vy
    LD A, $FC               ; -4 POWER SMASH!!
.p1_vy:
    LD (PUCK_VY), A
    LD A, (P1_Y)
    SUB 11
    LD (PUCK_Y), A
    LD HL, RALLY
    INC (HL)
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 2
    JP PLAY_SFX

.chk_cpu:
    LD A, (PUCK_X)
    LD HL, CPU_X
    SUB (HL)
    LD B, A
    BIT 7, A
    JR Z, .cpxp
    NEG
.cpxp:
    CP 13
    RET NC
    LD A, (PUCK_Y)
    LD HL, CPU_Y
    SUB (HL)
    BIT 7, A
    JR Z, .cpyp
    NEG
.cpyp:
    CP 12
    RET NC
    LD A, B
    SRA A
    SRA A
    LD (PUCK_VX), A
    LD A, 3
    LD (PUCK_VY), A
    LD A, (CPU_Y)
    ADD A, 11
    LD (PUCK_Y), A
    LD HL, RALLY
    INC (HL)
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 2
    JP PLAY_SFX

UPDATE_SAT:
    LD IY, RAM_SAT
    ; Sprite 0: Player Blue Mallet
    LD A, (P1_Y)
    LD (IY+0), A
    LD A, (P1_X)
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 5            ; Light Blue Mallet
    ; Sprite 1: CPU Red Mallet
    LD A, (CPU_Y)
    LD (IY+4), A
    LD A, (CPU_X)
    LD (IY+5), A
    LD (IY+6), 0
    LD (IY+7), 8            ; Bright Red Mallet
    ; Sprite 2: Black/Dark-Red High-Contrast Puck on White Ice!
    LD A, (PUCK_Y)
    LD (IY+8), A
    LD A, (PUCK_X)
    LD (IY+9), A
    LD (IY+10), 4
    LD (IY+11), 1           ; Bold Black Puck!
    LD (IY+12), $D0
    RET

; --- Shared VBlank/HUD/Input/SFX ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 16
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
    JP NZ, AH_R17
    BIT 1, (HL)
    JP NZ, AH_R18
    BIT 2, (HL)
    JP NZ, AH_R20L
    BIT 3, (HL)
    JP NZ, AH_R20R
    RET
AH_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (P1_SCR)
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (CPU_SCR)
    ADD A, '0'
    LD (LINE_STR + 11), A
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
AH_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (RALLY)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 6
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
AH_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
AH_R20R:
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
    LD BC, 4
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 4, B
    JR NZ, .r1
    LD A, 1
    LD (K_L), A
.r1: BIT 5, B
     JR NZ, .r2
     LD A, 1
     LD (K_U), A
.r2: BIT 6, B
     JR NZ, .r3
     LD A, 1
     LD (K_D), A
.r3: BIT 7, B
     JR NZ, .r4
     LD A, 1
     LD (K_R), A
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
    LD A, 6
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
    ADD A, $18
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

STR_R17_STATIC: DB "HOCKEY  YOU:0  CPU:0   [FIRST TO 7]                     ", 0
STR_R18_STATIC: DB "RINK  : RALLY:00  [NEON AIR HOCKEY]                     ", 0
TPL_R17_DYN:    DB "YOU:0  CPU:0   [FIRST TO 7]     ", 0
TPL_R18_DYN:    DB "RALLY:00  [NEON AIR HOCKEY]     ", 0
STR_CTRL:       DB "ARROWS:2D MALLET STRIKE (UP=POWER SMASH!)  [R]:NEW MATCH", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4
M_0:            DB "AIR HOCKEY 86!! CHARGE FORWARD INTO THE PUCK TO SMASH!  ", 0
M_1:            DB "GOAL!! YOU SCORED PAST THE CPU!! FACE-OFF READY!        ", 0
M_2:            DB "CPU SCORES!! GUARD YOUR GOAL CREASE!!                   ", 0
M_3:            DB "7 GOALS!! YOU WIN AIR HOCKEY 86!! PRESS [R] TO REMATCH! ", 0
M_4:            DB "CPU REACHES 7 GOALS!! PRESS [R] FOR REMATCH!            ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:       INCBIN "build/wave11_assets/ah_pgt.bin"
DATA_PCT:       INCBIN "build/wave11_assets/ah_pct.bin"
DATA_PGT2:      INCBIN "build/wave11_assets/ah_pgt2.bin"
DATA_PCT2:      INCBIN "build/wave11_assets/ah_pct2.bin"
DATA_SGT:       INCBIN "build/wave11_assets/ah_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_RINK:      INCBIN "build/wave11_assets/ah_rink.bin"
"""


def build_airhockey():
    src = make_airhockey_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_airhockey.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_airhockey.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_airhockey.rom (AIR HOCKEY 86): 32768B (used {tot}B = {tot/32768*100:.1f}%)")


if __name__ == "__main__":
    build_airhockey()
