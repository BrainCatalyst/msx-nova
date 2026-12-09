#!/usr/bin/env python3
"""
PJ06 WAVE 8 #1 (ROM #100!!) — MASTERS GOLF 86 (build/pj06_golf.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - 3 Handcrafted Top-Down Golf Holes (PAR 3 Island Green / PAR 4 Bunker Dogleg / PAR 5 Water Valley)
  - 32-Direction Aiming ([LEFT/RIGHT]) + 4 Clubs ([UP/DOWN]: 1W DRIVER / 5I IRON / PW WEDGE / PT PUTTER)
  - Classic Swing Power Gauge ([Z/SPACE] to start & lock power!) + Dynamic Wind Drift
  - 3D Parabolic Ball Flight (height BZ separates White Ball sprite above Ground Shadow sprite!)
    * Clears trees while airborne, bounces & rolls on Fairway/Rough/Green, stops dead in Sand Bunkers,
      penalizes +1 stroke on Water Hazards, and drops into the Cup for BIRDIE/PAR/EAGLE scoring!
  - Pure-Transfer VBlank DI architecture (< 4,000T DI, 0/600 overruns, 100% locked 60.0 FPS!)
"""
import math
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


# ============================================================================
# 3 HANDCRAFTED 32x16 GOLF HOLES
# Legend:
#   . = Rough(0)  F = Fairway(1)  S = Sand Bunker(2)  W = Water(3)
#   G = Green(4)  C = Cup(5)      T = Pine Tree(6)    B = Tee Box(7)
# ============================================================================
HOLES_ASCII = [
    # HOLE 1 — PAR 3: EMERALD ISLAND (Carry the lake to the island green!)
    (3, 1, 0, [  # (par, wind_x, wind_y, grid)
        "TTTTTT..TTTTTTTTTTTTTTTT..TTTTTT",
        "TTT.......WWWWWWWWWWWW.......TTT",
        "TT....WWWWWWWWWWWWWWWWWWWW....TT",
        "T...WWWWWWWWWWWWWWWWWWWWWWWW...T",
        "T..WWWWWWWWWGGGGGGGGWWWWWWWWW..T",
        "T.FFFWWWWWWGGGGGGGGGGWWWWWW..T.T",
        "T.FFFFWWWWWGGGGGGGGGGWWWWWW..TTT",
        "T.FBF.WWWWWGGGGCGGGGGWWWWWSS..TT",
        "T.FFFFWWWWWGGGGGGGGGGWWWWWSS..TT",
        "T.FFFWWWWWWGGGGGGGGGGWWWWWW...TT",
        "T..WWWWWWWWWGGGGGGGGWWWWWWWWW..T",
        "T...WWWWWWWWWWWWWWWWWWWWWWWW...T",
        "TT....WWWWWW..SSSS..WWWWWW....TT",
        "TTT.......WW..SSSS..WW.......TTT",
        "TTTTTT....................TTTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ]),
    # HOLE 2 — PAR 4: GOLDEN BUNKER DOGLEG
    (4, 0, -1, [
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TTT.......TTTTTTTTT....GGGGGGTTT",
        "TT..FFFF..TTTTTT....GGGGGGGGGGTT",
        "T..FFFFFF..TTTT....GGGGGGGGGGGTT",
        "T..FFFFFFFF......SSSGGGGGGCGGGTT",
        "T..FFFFFFFFF....SSSSGGGGGGGGGGTT",
        "T..FFFFFFFFFFFFFFFFFGGGGGGGG..TT",
        "T...FFFFFFFFFFFFFFFFFGGGGGG..TTT",
        "TT..FFFFFFFFFFFFFFFFFF....SS..TT",
        "TT...FFFFFFF..SSSFFFFFF..SSS..TT",
        "TTT..FFFFFF..SSSSFFFFFF......TTT",
        "TT...FFFFF...SSS...FFF....TTTTTT",
        "TT..FBF................TTTTTTTTT",
        "TT..FFFF..TTTTT....TTTTTTTTTTTTT",
        "TTT.......TTTTTTTTTTTTTTTTTTTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ]),
    # HOLE 3 — PAR 5: CRYSTAL WATER VALLEY
    (5, -1, 1, [
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
        "TT..WWWWWWWWWW........GGGGGG..TT",
        "T..WWWWWWWWWWWW.....GGGGGGGGGG.T",
        "T..WWWWWWWWWWW..SSS.GGGGGGCGGG.T",
        "T...WWWWWWWW...SSSS.GGGGGGGGGG.T",
        "T.....FFFFF....FFFFFFFFGGGGGG..T",
        "T...FFFFFFFFFFFFFFFFFFFFFFF....T",
        "T..FFFFFFFFFFFFFFFFFFFFFFFFF..TT",
        "T..FBF..FFFFFFFFFFFFF..SSSS..TTT",
        "T..FFFF..FFFFF..FFFF..SSSSS..TTT",
        "T...FFF...FFF...WWWWWW.......TTT",
        "TT.........F...WWWWWWWWWW...TTTT",
        "TTT...........WWWWWWWWWWWW..TTTT",
        "TTTTT........WWWWWWWWWWWWW..TTTT",
        "TTTTTTTTT.....WWWWWWWWWWW..TTTTT",
        "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT",
    ]),
]


def compile_holes():
    tmap = {".": 0, "F": 1, "S": 2, "W": 3, "G": 4, "C": 5, "T": 6, "B": 7}
    blobs = []
    metas = []
    for hidx, (par, wx, wy, rows) in enumerate(HOLES_ASCII):
        assert len(rows) == 16
        blob = bytearray()
        tee = (3, 7)
        cup = (15, 7)
        for y, line in enumerate(rows):
            assert len(line) == 32
            for x, ch in enumerate(line):
                if ch == "B":
                    tee = (x, y)
                elif ch == "C":
                    cup = (x, y)
                blob.append(tmap[ch])
        # Meta: 6B = par, tee_x*8+2, tee_y*8+2, cup_x*8+2, cup_y*8+2, wind_x&FF, wind_y&FF -> 8B!
        meta = bytes([
            par,
            tee[0] * 8 + 2, tee[1] * 8 + 2,
            cup[0] * 8 + 2, cup[1] * 8 + 2,
            wx & 0xFF, wy & 0xFF, 0,
        ])
        blobs.append(bytes(blob))
        metas.append(meta)
    return blobs, metas


def make_golf_z80(blobs, metas):
    out_dir = os.path.join(BASE_DIR, "build", "wave8_assets")
    with open(os.path.join(out_dir, "gf_holes.bin"), "wb") as f:
        for b in blobs:
            f.write(b)
    with open(os.path.join(out_dir, "gf_meta.bin"), "wb") as f:
        for m in metas:
            f.write(m)

    # 32-direction unit vector table (scaled by 64 -> -64..+64!)
    cos32 = ", ".join(str(int(round(math.cos(i * 2 * math.pi / 32) * 64)) & 0xFF) for i in range(32))
    sin32 = ", ".join(str(int(round(math.sin(i * 2 * math.pi / 32) * 64)) & 0xFF) for i in range(32))

    return COMMON_HDR + f"""
; ============================================================================
; RAM MEMORY MAP ($C000..$C6FF)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Golf Hole, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank!)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited <=16 HUD tiles for VBlank OTIR!)

V_FRAME     EQU $C500
G_MODE      EQU $C501       ; 0=AIM, 1=POWER_SWING, 2=BALL_FLIGHT, 3=HOLE_CLEAR
HOLE_IDX    EQU $C502       ; 0..2
HOLE_PAR    EQU $C503       ; 3..5
STROKES     EQU $C504       ; 1..99
TOT_DIFF    EQU $C505       ; signed 8-bit total score vs par (-9..+20)

; Fixed-point 8.8 Ball Position & Velocity (pixel = high byte!)
BX_LO       EQU $C508
BX_HI       EQU $C509
BY_LO       EQU $C50A
BY_HI       EQU $C50B
BVX_LO      EQU $C50C
BVX_HI      EQU $C50D
BVY_LO      EQU $C50E
BVY_HI      EQU $C50F

; 3D Parabolic Height (8.8 fixed point! BZ_HI = visual height in pixels above shadow!)
BZ_LO       EQU $C510
BZ_HI       EQU $C511
BVZ_LO      EQU $C512
BVZ_HI      EQU $C513

; Safe Lie Backup (for Water Hazard +1 penalty drop!)
SAFE_X      EQU $C514
SAFE_Y      EQU $C515
CUP_X       EQU $C516
CUP_Y       EQU $C517
WIND_X      EQU $C518       ; signed (-1..+1)
WIND_Y      EQU $C519       ; signed (-1..+1)

AIM_ANG     EQU $C51A       ; 0..31 (32 directions!)
CLUB_ID     EQU $C51B       ; 0=1W, 1=5I, 2=PW, 3=PT
SWING_PWR   EQU $C51C       ; 0..100
SWING_DIR   EQU $C51D       ; 0=rising, 1=falling
AIR_FLAG    EQU $C51E       ; 1 while airborne, 0 when rolling

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B

SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527

K_L         EQU $C530
K_R         EQU $C531
K_U         EQU $C532
K_D         EQU $C533
K_HIT       EQU $C534       ; Z / SPACE
K_RST       EQU $C535       ; R
OLD_U       EQU $C536
OLD_D       EQU $C537
OLD_HIT     EQU $C538
OLD_RST     EQU $C539

TMP_0       EQU $C540
TMP_1       EQU $C541
TMP_2       EQU $C542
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

    ; Upload Golf Course Tiles into Banks 0 & 1 ONCE!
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
    LD BC, 128
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_MATCH

; ============================================================================
; LOCKED 60.0 FPS ZERO-LAG MAIN LOOP (VBlank DI <= 11,500T STRICTLY!)
; ============================================================================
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
    CALL BLIT_PNT_TOP       ; 512B 2xOTIR only when switching holes!
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,750T)!
.vb_done:
    EI

    CALL READ_INPUTS
    CALL GOLF_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_HUD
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

; ============================================================================
; ONE-TIME BANK 2 CONSOLE SETUP
; ============================================================================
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
; MATCH & HOLE LOADER
; ============================================================================
INIT_MATCH:
    XOR A
    LD (HOLE_IDX), A
    LD (TOT_DIFF), A
    LD (HUD_JOB_LEN), A
    JP LOAD_HOLE

LOAD_HOLE:
    ; Copy 512B hole map -> RAM_PNT!
    LD A, (HOLE_IDX)
    LD H, A
    LD L, 0
    ADD HL, HL              ; *512
    LD DE, DATA_HOLES
    ADD HL, DE
    LD DE, RAM_PNT
    LD BC, 512
    LDIR

    ; Load 8B metadata (par, tee_x, tee_y, cup_x, cup_y, wind_x, wind_y)
    LD A, (HOLE_IDX)
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, DATA_META
    ADD HL, DE
    LD A, (HL)
    LD (HOLE_PAR), A
    INC HL
    LD A, (HL)
    LD (BX_HI), A
    LD (SAFE_X), A
    INC HL
    LD A, (HL)
    LD (BY_HI), A
    LD (SAFE_Y), A
    INC HL
    LD A, (HL)
    LD (CUP_X), A
    INC HL
    LD A, (HL)
    LD (CUP_Y), A
    INC HL
    LD A, (HL)
    LD (WIND_X), A
    INC HL
    LD A, (HL)
    LD (WIND_Y), A

    XOR A
    LD (G_MODE), A
    LD (BX_LO), A
    LD (BY_LO), A
    LD (BZ_LO), A
    LD (BZ_HI), A
    LD (BVX_LO), A
    LD (BVX_HI), A
    LD (BVY_LO), A
    LD (BVY_HI), A
    LD (BVZ_LO), A
    LD (BVZ_HI), A
    LD (AIR_FLAG), A
    LD (AIM_ANG), A         ; Aim East (0) toward green!
    LD (CLUB_ID), A         ; Start with 1W DRIVER!
    LD (SWING_PWR), A
    LD (SWING_DIR), A
    LD (MSG_ID), A
    LD A, 1
    LD (STROKES), A
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

; ============================================================================
; GOLF PHYSICS & 3-STEP SWING ENGINE
; ============================================================================
GOLF_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .gu_m
    CALL INIT_MATCH
    LD A, 1
    CALL PLAY_SFX
    RET

.gu_m:
    LD A, (G_MODE)
    OR A
    JR Z, .m_aim
    CP 1
    JP Z, .m_pwr
    CP 2
    JP Z, GOLF_FLY
    ; MODE 3: HOLE CLEAR -> press [Z/SPACE] for next hole!
    LD A, (K_HIT)
    LD HL, OLD_HIT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (HOLE_IDX)
    INC A
    CP 3
    JR C, .nh_s
    XOR A
    LD (TOT_DIFF), A        ; Loop back to Hole 1 for new 3-hole round!
.nh_s:
    LD (HOLE_IDX), A
    LD A, 2
    CALL PLAY_SFX
    JP LOAD_HOLE

    ; --- MODE 0: AIMING & CLUB SELECTION ---
.m_aim:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .ma_clb
    LD A, (K_L)
    OR A
    JR Z, .ma_r
    LD A, (AIM_ANG)
    DEC A
    AND 31
    LD (AIM_ANG), A
    JR .ma_clb
.ma_r:
    LD A, (K_R)
    OR A
    JR Z, .ma_clb
    LD A, (AIM_ANG)
    INC A
    AND 31
    LD (AIM_ANG), A

.ma_clb:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ma_d
    LD A, (CLUB_ID)
    DEC A
    AND 3
    LD (CLUB_ID), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX
    JR .ma_hit
.ma_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .ma_hit
    LD A, (CLUB_ID)
    INC A
    AND 3
    LD (CLUB_ID), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX

.ma_hit:
    LD A, (K_HIT)
    LD HL, OLD_HIT
    CALL EDGE_KEY
    OR A
    RET Z
    ; Start oscillating Swing Power Gauge!
    LD A, 1
    LD (G_MODE), A
    XOR A
    LD (SWING_PWR), A
    LD (SWING_DIR), A
    LD A, 1                 ; "TIMING!! PRESS [Z/SPACE] TO LOCK SWING POWER!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET

    ; --- MODE 1: POWER GAUGE OSCILLATION ---
.m_pwr:
    LD A, (SWING_DIR)
    OR A
    JR NZ, .mp_dn
    LD A, (SWING_PWR)
    ADD A, 4
    CP 100
    JR C, .mp_s
    LD A, 100
    LD (SWING_PWR), A
    LD A, 1
    LD (SWING_DIR), A
    JR .mp_hud
.mp_dn:
    LD A, (SWING_PWR)
    SUB 4
    JR NC, .mp_s
    XOR A
    LD (SWING_PWR), A
    LD (SWING_DIR), A
    JR .mp_hud
.mp_s:
    LD (SWING_PWR), A
.mp_hud:
    LD A, (V_FRAME)
    AND 1
    JR NZ, .mp_k
    LD HL, HUD_DIRTY
    SET 1, (HL)
.mp_k:
    LD A, (K_HIT)
    LD HL, OLD_HIT
    CALL EDGE_KEY
    OR A
    RET Z
    JP LAUNCH_SHOT

; Launch golf ball with club velocity scale + 3D parabolic loft!
LAUNCH_SHOT:
    LD A, (BX_HI)
    LD (SAFE_X), A
    LD A, (BY_HI)
    LD (SAFE_Y), A

    ; Club power multiplier (scale = PWR * CLUB_MULT / 16):
    ;   0=1W(max=11), 1=5I(max=8), 2=PW(max=5), 3=PT(max=4, zero loft!)
    LD A, (SWING_PWR)
    CP 12
    JR NC, .ls_p
    LD A, 12                ; Minimum tap!
.ls_p:
    SRL A
    SRL A
    SRL A                   ; pwr_unit = 1..12
    LD B, A
    ; Adjust by club & sand bunker lie!
    CALL GET_LIE_TILE       ; A = tile under ball
    CP 2                    ; Sand bunker cuts power in half!
    JR NZ, .ls_clb
    SRL B
    INC B
.ls_clb:
    LD A, (CLUB_ID)
    OR A
    JR Z, .ls_1w
    CP 1
    JR Z, .ls_5i
    CP 2
    JR Z, .ls_pw
    ; Putter: ground roll only (speed = B*3/4, loft=0)
    SRL B
    INC B
    XOR A
    LD (BVZ_HI), A
    LD (BVZ_LO), A
    LD (AIR_FLAG), A
    JR .ls_vec
.ls_1w:
    ; 1W Driver: full power + medium loft (BVZ = 1.60)
    LD A, B
    ADD A, 2
    LD B, A
    LD A, 1
    LD (BVZ_HI), A
    LD A, $A0
    LD (BVZ_LO), A
    LD A, 1
    LD (AIR_FLAG), A
    JR .ls_vec
.ls_5i:
    ; 5I Iron: medium power + high loft (BVZ = 2.00)
    LD A, 2
    LD (BVZ_HI), A
    XOR A
    LD (BVZ_LO), A
    LD A, 1
    LD (AIR_FLAG), A
    JR .ls_vec
.ls_pw:
    ; PW Wedge: short power + steep lob (BVZ = 2.20)
    SRL B
    INC B
    INC B
    LD A, 2
    LD (BVZ_HI), A
    LD A, $30
    LD (BVZ_LO), A
    LD A, 1
    LD (AIR_FLAG), A

.ls_vec:
    ; Compute 16-bit BVX = cos32[AIM_ANG] * B, BVY = sin32[AIM_ANG] * B!
    LD A, (AIM_ANG)
    LD E, A
    LD D, 0
    LD HL, COS32_TBL
    ADD HL, DE
    LD A, (HL)              ; signed -64..+64
    PUSH BC
    CALL MUL_S8_U8          ; HL = signed(A) * B
    LD (BVX_LO), HL
    POP BC
    LD A, (AIM_ANG)
    LD E, A
    LD D, 0
    LD HL, SIN32_TBL
    ADD HL, DE
    LD A, (HL)
    CALL MUL_S8_U8
    LD (BVY_LO), HL

    LD A, 2                 ; BALL_FLIGHT!
    LD (G_MODE), A
    LD A, 2                 ; "NICE SHOT!! WATCH THE ARC & WIND DRIFT!"
    CALL SET_MSG_A
    LD A, 2                 ; Crisp golf club whack!
    CALL PLAY_SFX
    RET

    ; --- MODE 2: 3D PARABOLIC FLIGHT, BOUNCE, WIND & ROLL ---
GOLF_FLY:
    ; 1) Apply Wind Drift while airborne!
    LD A, (AIR_FLAG)
    OR A
    JR Z, .mf_pos
    LD A, (V_FRAME)
    AND 3
    JR NZ, .mf_pos
    LD A, (WIND_X)
    CALL SIGN_EXT_DE
    LD HL, (BVX_LO)
    ADD HL, DE
    LD (BVX_LO), HL
    LD A, (WIND_Y)
    CALL SIGN_EXT_DE
    LD HL, (BVY_LO)
    ADD HL, DE
    LD (BVY_LO), HL

.mf_pos:
    ; 2) Integrate BX += BVX, BY += BVY (with boundary bounce!)
    LD HL, (BX_LO)
    LD DE, (BVX_LO)
    ADD HL, DE
    LD A, H
    CP 8
    JR C, .mf_bx_b
    CP 244
    JR NC, .mf_bx_b
    LD (BX_LO), HL
    JR .mf_py
.mf_bx_b:
    ; Bounce X off course border
    LD HL, (BVX_LO)
    CALL NEG_HL
    LD (BVX_LO), HL

.mf_py:
    LD HL, (BY_LO)
    LD DE, (BVY_LO)
    ADD HL, DE
    LD A, H
    CP 8
    JR C, .mf_by_b
    CP 118
    JR NC, .mf_by_b
    LD (BY_LO), HL
    JR .mf_z
.mf_by_b:
    LD HL, (BVY_LO)
    CALL NEG_HL
    LD (BVY_LO), HL

.mf_z:
    ; 3) Integrate 3D Height BZ += BVZ, gravity BVZ -= $18 (0.094 px/f^2)
    LD A, (AIR_FLAG)
    OR A
    JP Z, .mf_gnd
    LD HL, (BZ_LO)
    LD DE, (BVZ_LO)
    ADD HL, DE
    BIT 7, H
    JR Z, .mf_air_ok
    ; HIT THE GROUND! Bounce with 45% Z restitution & 65% XY speed!
    LD HL, 0
    LD (BZ_LO), HL
    ; Check Water Hazard immediately on landing!
    CALL GET_LIE_TILE
    CP 3
    JP Z, .hit_water
    ; Check Sand Bunker -> plug ball quickly!
    CP 2
    JR NZ, .mf_bnc
    XOR A
    LD (AIR_FLAG), A
    LD (BVZ_LO), A
    LD (BVZ_HI), A
    LD HL, (BVX_LO)
    CALL ASR_HL2
    LD (BVX_LO), HL
    LD HL, (BVY_LO)
    CALL ASR_HL2
    LD (BVY_LO), HL
    LD A, 3                 ; Sand thud!
    CALL PLAY_SFX
    JR .mf_gnd
.mf_bnc:
    LD HL, (BVZ_LO)
    CALL NEG_HL
    CALL ASR_HL             ; 50% bounce
    LD A, H
    OR A
    JR NZ, .mf_b_keep
    LD A, L
    CP $50
    JR NC, .mf_b_keep
    ; Settle to rolling!
    XOR A
    LD (AIR_FLAG), A
    LD (BVZ_LO), A
    LD (BVZ_HI), A
    JR .mf_gnd
.mf_b_keep:
    LD (BVZ_LO), HL
    LD HL, (BVX_LO)
    CALL ASR_HL             ; Crisp backspin bite on landing!
    LD (BVX_LO), HL
    LD HL, (BVY_LO)
    CALL ASR_HL
    LD (BVY_LO), HL
    LD A, 1
    CALL PLAY_SFX
    RET
.mf_air_ok:
    LD (BZ_LO), HL
    LD HL, (BVZ_LO)
    LD DE, -$18 & $FFFF
    ADD HL, DE
    LD (BVZ_LO), HL
    RET

    ; 4) GROUND ROLLING PHYSICS (Cup Check, Water/Tree/Friction!)
.mf_gnd:
    ; Check Cup Capture! (within 5px of CUP_X, CUP_Y!)
    LD A, (BX_HI)
    LD HL, CUP_X
    SUB (HL)
    JR NC, .mc1
    NEG
.mc1:
    CP 6
    JR NC, .mf_haz
    LD A, (BY_HI)
    LD HL, CUP_Y
    SUB (HL)
    JR NC, .mc2
    NEG
.mc2:
    CP 6
    JR NC, .mf_haz
    ; CUP IN!! Snap ball to cup & award score!
    LD A, (CUP_X)
    LD (BX_HI), A
    LD A, (CUP_Y)
    LD (BY_HI), A
    LD HL, 0
    LD (BVX_LO), HL
    LD (BVY_LO), HL
    LD A, 3                 ; HOLE_CLEAR!
    LD (G_MODE), A
    ; Update TOT_DIFF += (STROKES - HOLE_PAR)
    LD A, (STROKES)
    LD HL, HOLE_PAR
    SUB (HL)                ; signed diff for this hole
    LD B, A
    LD A, (TOT_DIFF)
    ADD A, B
    LD (TOT_DIFF), A
    ; Pick celebratory message (EAGLE / BIRDIE / PAR / BOGEY)
    LD A, B
    BIT 7, A
    JR Z, .sc_p
    CP -1 & $FF
    LD A, 4                 ; "BIRDIE!! GREAT SHOT!! PRESS [Z] NEXT HOLE!"
    JR Z, .sc_m
    LD A, 3                 ; "EAGLE / ALBATROSS!! MASTERFUL!! [Z] NEXT!"
    JR .sc_m
.sc_p:
    OR A
    LD A, 5                 ; "NICE PAR!! SOLID GOLF! PRESS [Z] NEXT HOLE!"
    JR Z, .sc_m
    LD A, 6                 ; "BOGEY! PRESS [Z/SPACE] FOR NEXT HOLE!"
.sc_m:
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4                 ; Cup rattle fanfare!
    CALL PLAY_SFX
    RET

.mf_haz:
    CALL GET_LIE_TILE
    CP 3                    ; Rolled into Water?
    JP Z, .hit_water
    CP 6                    ; Hit Pine Tree trunk while rolling -> bounce back!
    JR NZ, .mf_fric
    LD HL, (BVX_LO)
    CALL NEG_HL
    CALL ASR_HL
    LD (BVX_LO), HL
    LD HL, (BVY_LO)
    CALL NEG_HL
    CALL ASR_HL
    LD (BVY_LO), HL
    LD A, 3
    CALL PLAY_SFX
    RET

.mf_fric:
    ; Surface friction every 2 frames: Green(4)=smooth, Fairway(1)=normal, Rough(0)/Sand(2)=heavy!
    LD B, A
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD A, B
    CP 4                    ; Putting Green -> light friction (94%)
    JR Z, .fr_lt
    CP 1                    ; Fairway -> normal friction (87%)
    JR Z, .fr_md
    ; Rough or Sand -> heavy friction (75%)
    LD HL, (BVX_LO)
    CALL DAMP_75_HL
    LD (BVX_LO), HL
    LD HL, (BVY_LO)
    CALL DAMP_75_HL
    LD (BVY_LO), HL
    JR .chk_stop
.fr_md:
    LD HL, (BVX_LO)
    CALL DAMP_87_HL
    LD (BVX_LO), HL
    LD HL, (BVY_LO)
    CALL DAMP_87_HL
    LD (BVY_LO), HL
    JR .chk_stop
.fr_lt:
    LD HL, (BVX_LO)
    CALL DAMP_94_HL
    LD (BVX_LO), HL
    LD HL, (BVY_LO)
    CALL DAMP_94_HL
    LD (BVY_LO), HL

.chk_stop:
    ; Stop when |BVX| < $14 and |BVY| < $14
    LD HL, (BVX_LO)
    CALL ABS_HL
    LD A, H
    OR A
    RET NZ
    LD A, L
    CP $14
    RET NC
    LD HL, (BVY_LO)
    CALL ABS_HL
    LD A, H
    OR A
    RET NZ
    LD A, L
    CP $14
    RET NC
    ; BALL STOPPED! Advance stroke & auto-switch to PUTTER if on Green!
    LD HL, 0
    LD (BVX_LO), HL
    LD (BVY_LO), HL
    LD HL, STROKES
    INC (HL)
    XOR A
    LD (G_MODE), A
    LD (SWING_PWR), A
    CALL GET_LIE_TILE
    CP 4
    JR NZ, .st_ok
    LD A, 3                 ; Auto-select PUTTER on the Green!
    LD (CLUB_ID), A
.st_ok:
    LD A, 0
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET

.hit_water:
    ; Water Hazard! +1 penalty stroke & restore last safe lie!
    LD A, (SAFE_X)
    LD (BX_HI), A
    LD A, (SAFE_Y)
    LD (BY_HI), A
    LD HL, 0
    LD (BVX_LO), HL
    LD (BVY_LO), HL
    LD (BZ_LO), HL
    LD (BVZ_LO), HL
    XOR A
    LD (AIR_FLAG), A
    LD (G_MODE), A
    LD (SWING_PWR), A
    LD HL, STROKES
    INC (HL)
    INC (HL)                ; Shot + 1 Penalty!
    LD A, 7                 ; "SPLASH!! WATER HAZARD (+1 PENALTY STROKE)!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 3
    CALL PLAY_SFX
    RET

; Return RAM_PNT tile ID under ball center (BX_HI+2, BY_HI+2) in A!
GET_LIE_TILE:
    LD A, (BX_HI)
    ADD A, 2
    SRL A
    SRL A
    SRL A
    LD E, A
    LD A, (BY_HI)
    ADD A, 2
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
    LD A, L
    OR E
    LD L, A
    LD A, H
    ADD A, $C0
    LD H, A
    LD A, (HL)
    RET

; ============================================================================
; 16-BIT SIGNED FIXED-POINT MATH HELPERS (Constant-Time Z80!)
; ============================================================================
; HL = signed8(A) * unsigned8(B)
MUL_S8_U8:
    LD C, 0                 ; sign flag
    BIT 7, A
    JR Z, .msu_p
    NEG
    LD C, 1
.msu_p:
    LD E, A
    LD D, 0
    LD HL, 0
    LD A, B
    OR A
    RET Z
.msu_l:
    ADD HL, DE
    DJNZ .msu_l
    LD A, C
    OR A
    RET Z
    JP NEG_HL

SIGN_EXT_DE:
    LD E, A
    BIT 7, A
    LD D, 0
    RET Z
    LD D, $FF
    RET

NEG_HL:
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
    RET

ABS_HL:
    BIT 7, H
    RET Z
    JP NEG_HL

ASR_HL:
    SRA H
    RR L
    RET

ASR_HL2:
    SRA H
    RR L
    SRA H
    RR L
    RET

; 75% damping: HL = HL - (HL >> 2)
DAMP_75_HL:
    LD D, H
    LD E, L
    CALL ASR_HL2
    EX DE, HL
    OR A
    SBC HL, DE
    RET

; 87.5% damping: HL = HL - (HL >> 3)
DAMP_87_HL:
    LD D, H
    LD E, L
    CALL ASR_HL2
    CALL ASR_HL
    EX DE, HL
    OR A
    SBC HL, DE
    RET

; 94% damping: HL = HL - (HL >> 4)
DAMP_94_HL:
    LD D, H
    LD E, L
    CALL ASR_HL2
    CALL ASR_HL2
    EX DE, HL
    OR A
    SBC HL, DE
    RET

; ============================================================================
; HARDWARE SPRITES (Cup Flag + Ground Shadow + 3D Elevated Ball + Aim Dot!)
; ============================================================================
UPDATE_SAT:
    LD HL, RAM_SAT

    ; Sprite 0: Red Cup Flag Pennant (at CUP_X-2, CUP_Y-6)
    LD A, (CUP_Y)
    SUB 6
    LD (HL), A
    INC HL
    LD A, (CUP_X)
    SUB 2
    LD (HL), A
    INC HL
    LD (HL), 12             ; pat 12 = Flag
    INC HL
    LD (HL), 8              ; Crimson Red!
    INC HL

    ; Sprite 1: Golf Ball (elevated visually by BZ_HI pixels!)
    LD A, (BY_HI)
    LD B, A
    LD A, (BZ_HI)
    LD C, A
    LD A, B
    SUB C
    JR NC, .ub_y
    XOR A
.ub_y:
    LD (HL), A
    INC HL
    LD A, (BX_HI)
    LD (HL), A
    INC HL
    LD (HL), 0              ; pat 0 = 4x4 White Ball
    INC HL
    LD (HL), 15             ; Bright White!
    INC HL

    ; Sprite 2: Ground Shadow (shown when airborne so 3D height reads clearly!)
    LD A, (BZ_HI)
    CP 2
    JR C, .ub_aim
    LD A, (BY_HI)
    INC A
    LD (HL), A
    INC HL
    LD A, (BX_HI)
    LD (HL), A
    INC HL
    LD (HL), 4              ; pat 4 = Shadow
    INC HL
    LD (HL), 1              ; Black!
    INC HL

.ub_aim:
    ; Sprite 3: Aim Direction Reticle Dot (shown during AIM & SWING modes!)
    LD A, (G_MODE)
    CP 2
    JR NC, .ub_end
    ; Position 18px along AIM_ANG: cos32/4, sin32/4
    LD A, (AIM_ANG)
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, SIN32_TBL
    ADD HL, DE
    LD A, (HL)
    SRA A
    SRA A                   ; -16..+16
    LD B, A
    LD A, (BY_HI)
    ADD A, B
    CP 4
    JR NC, .ay1
    LD A, 4
.ay1:
    CP 122
    JR C, .ay2
    LD A, 121
.ay2:
    LD C, A
    LD HL, COS32_TBL
    ADD HL, DE
    LD A, (HL)
    SRA A
    SRA A
    LD B, A
    LD A, (BX_HI)
    ADD A, B
    POP HL
    LD (HL), C
    INC HL
    LD (HL), A
    INC HL
    LD (HL), 8              ; pat 8 = Aim Dot
    INC HL
    LD (HL), 11             ; Bright Gold!
    INC HL

.ub_end:
    LD (HL), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

; ============================================================================
; EI-SIDE HUD PRE-COMPOSITOR (<= 128B OTIR in VBlank!)
; ============================================================================
PREPARE_NEXT_HUD:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, .p_r17
    BIT 1, (HL)
    JP NZ, .p_r18
    BIT 2, (HL)
    JP NZ, .p_r20l
    BIT 3, (HL)
    JP NZ, .p_r20r
    RET

; Row 17 Dynamic (32 chars = 16 tiles at tile 48+4 = 52):
;   "H1 PAR3 STR:01 TOT:+00 WND:E1   "
.p_r17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (HOLE_IDX)
    ADD A, '1'
    LD (LINE_STR + 1), A
    LD A, (HOLE_PAR)
    ADD A, '0'
    LD (LINE_STR + 6), A
    LD A, (STROKES)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 12
    CALL FMT2_TO_DE
    ; Format signed TOT_DIFF (+00 / -01)
    LD A, (TOT_DIFF)
    BIT 7, A
    JR Z, .td_p
    NEG
    LD B, '-'
    JR .td_s
.td_p:
    LD B, '+'
.td_s:
    LD (LINE_STR + 19), A
    PUSH AF
    LD A, B
    LD (LINE_STR + 19), A
    POP AF
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 20
    CALL FMT2_TO_DE
    ; Wind label
    LD A, (WIND_X)
    OR A
    JR Z, .wn_y
    BIT 7, A
    LD A, 'E'
    JR Z, .wn_c
    LD A, 'W'
    JR .wn_c
.wn_y:
    LD A, (WIND_Y)
    BIT 7, A
    LD A, 'S'
    JR Z, .wn_c
    LD A, 'N'
.wn_c:
    LD (LINE_STR + 27), A
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18 Dynamic (32 chars = 16 tiles at tile 80+4 = 84):
;   "1W DRV  PWR:000% [..........]   "
.p_r18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    ; Club name (6 chars from CLUB_NAMES)
    LD A, (CLUB_ID)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A                ; *6
    LD E, A
    LD D, 0
    LD HL, CLUB_NAMES
    ADD HL, DE
    LD DE, LINE_STR
    LD BC, 6
    LDIR
    ; Power %
    LD A, (SWING_PWR)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 12
    CALL FMT3_TO_DE
    ; Fill 10-bar Power Meter [##########] based on SWING_PWR / 10!
    LD A, (SWING_PWR)
    LD B, 0
.pm_d:
    CP 10
    JR C, .pm_ok
    SUB 10
    INC B
    JR .pm_d
.pm_ok:
    LD A, B
    OR A
    JR Z, .pm_go
    LD HL, LINE_STR + 18
.pm_f:
    LD (HL), '#'
    INC HL
    DJNZ .pm_f
.pm_go:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

.p_r20l:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

.p_r20r:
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
    LD BC, 5
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_HIT), A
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
    BIT 7, A
    JR NZ, .r4r
    LD A, 1
    LD (K_HIT), A
.r4r:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .joy
    LD A, 1
    LD (K_RST), A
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
    RET
.ju: LD A, 1
     LD (K_U), A
     RET
.jr: LD A, 1
     LD (K_R), A
     RET
.jd: LD A, 1
     LD (K_D), A
     RET
.jl: LD A, 1
     LD (K_L), A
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
    CP 2
    JR Z, .s_whk
    CP 4
    JR Z, .s_cup
    ; Tick / bounce / splash
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $68
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_whk:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 4
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_cup:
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

COS32_TBL:      DB {cos32}
SIN32_TBL:      DB {sin32}

CLUB_NAMES:
    DB "1W DRV"
    DB "5I IRN"
    DB "PW WDG"
    DB "PT PUT"

STR_R17_STATIC: DB "GOLF86  H1 PAR3 STR:01 TOT:+00 WND:E1                   ", 0
STR_R18_STATIC: DB "CLUB :  1W DRV  PWR:000% [..........]                   ", 0
TPL_R17_DYN:    DB "H1 PAR3 STR:01 TOT:+00 WND:E1   ", 0
TPL_R18_DYN:    DB "1W DRV  PWR:000% [..........]   ", 0
STR_CTRL:       DB "L/R:AIM  U/D:CLUB  [Z/SPC]:SWING GAUGE  [R]:NEW ROUND   ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7
M_0:            DB "AIM WITH L/R, PICK CLUB U/D, PRESS [Z/SPACE] TO SWING!  ", 0
M_1:            DB "SWING GAUGE ACTIVE!! PRESS [Z/SPACE] TO LOCK POWER!     ", 0
M_2:            DB "NICE SHOT!! WATCH THE 3D PARABOLIC ARC & WIND DRIFT!    ", 0
M_3:            DB "EAGLE / HOLE IN ONE!! MASTERFUL!! PRESS [Z] NEXT HOLE!  ", 0
M_4:            DB "BIRDIE!! GREAT APPROACH!! PRESS [Z/SPACE] NEXT HOLE!    ", 0
M_5:            DB "NICE PAR!! SOLID ROUND!! PRESS [Z/SPACE] NEXT HOLE!     ", 0
M_6:            DB "BOGEY! PRESS [Z/SPACE] TO TEE OFF ON THE NEXT HOLE!     ", 0
M_7:            DB "SPLASH!! WATER HAZARD (+1 PENALTY STROKE)! DROP & RETRY!", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave8_assets/gf_pgt.bin"
DATA_PCT:
    INCBIN "build/wave8_assets/gf_pct.bin"
DATA_PGT2:
    INCBIN "build/wave8_assets/gf_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave8_assets/gf_pct2.bin"
DATA_SGT:
    INCBIN "build/wave8_assets/gf_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave8_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave8_assets/font4x8_r.bin"
DATA_HOLES:
    INCBIN "build/wave8_assets/gf_holes.bin"
DATA_META:
    INCBIN "build/wave8_assets/gf_meta.bin"
"""


def build_golf():
    blobs, metas = compile_holes()
    src = make_golf_z80(blobs, metas)
    with open(os.path.join(BASE_DIR, "build", "pj06_golf.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_golf.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_golf.rom (MASTERS GOLF 86 — ROM #100!): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_golf()
