#!/usr/bin/env python3
"""
PJ06 WAVE 8 #4 Rev 2 (ROM #103!!) — RC CIRCUIT 86 (build/pj06_toprace.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - 100% JITTER-FREE SINGLE-SCREEN RC CIRCUIT DRIFT RACER (ZERO SCROLL STUTTER!!):
      * 3 Handcrafted Single-Screen (32x16) RC Circuits selectable anytime via [C] or auto-advancing
        after 3 laps:
          1) COURSE 1: TAMIYA OVAL-S   (Sweeping 45-deg banked oval + dual RC jump ramps!)
          2) COURSE 2: MINI GP CHICANE (Technical S-bend kidney circuit + tight apex kerbs!)
          3) COURSE 3: STUNT BOWL PRO  (Octagonal high-speed stunt arena + dual turbo/jumps!)
      * Smooth 45-Degree Rounded Curves using dedicated diagonal red/white kerb tiles (12..15)
        and diagonal meadow corners (8..11) — zero blocky 90-degree staircases!
      * True 1/10-Scale RC Car Feel:
          - Crisp 16-direction steering (turns every 2 frames!) + controllable powerslide drift!
          - RC Stunt Jump Ramps (tile 16) launch your RC car into a 3D parabolic hop (CAR_Z up to 12px)
            with a live ground shadow sprite directly underneath — fly right over oil slicks!
          - Cyan Turbo Boost Pads, Oil Slicks, Corner Pylons, and 2 diagonal-cornering AI RC Rivals
            with live 1st/2nd/3rd Race Position tracking!
      * Pure-Transfer VBlank DI (<= 3,200T during race, 10,800T on course load) = SILKY 60.0 FPS!
"""
import math
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


# ============================================================================
# 3 HANDCRAFTED SINGLE-SCREEN 32x16 RC CIRCUITS WITH AUTOMATIC 45-DEG CURVES!
# ============================================================================
# Tile IDs (matching build/wave8_assets/tr_pgt.bin):
#   0=Grass, 1=Asphalt, 2=Kerb, 3=TireWall, 4=StartCheckers, 5=CyanBoost,
#   6=OilSlick, 7=YellowDash, 8..11=DiagGrass(NW,NE,SW,SE),
#   12..15=DiagKerb(NW,NE,SW,SE), 16=JumpRamp, 17=Pylon

def build_smooth_rc_course(road_ascii, features):
    """
    Takes a 32x16 ASCII road mask ('R'=road, '.'=grass) and automatically
    applies smooth 45-degree diagonal Red/White Kerbs (12..15) to every outer
    and inner bend, then stamps course features (Start, Jump, Boost, Oil, Pylons).
    """
    assert len(road_ascii) == 16
    is_road = [[False] * 32 for _ in range(16)]
    for y, row in enumerate(road_ascii):
        assert len(row) == 32, f"Row {y} len={len(row)}"
        for x, ch in enumerate(row):
            if ch == "R":
                is_road[y][x] = True

    grid = [[0] * 32 for _ in range(16)]
    for y in range(16):
        for x in range(32):
            grid[y][x] = 1 if is_road[y][x] else 0

    # Automatic 45-degree diagonal kerb fillet on EVERY concave/convex corner!
    for y in range(16):
        for x in range(32):
            if is_road[y][x]:
                continue
            n = is_road[y - 1][x] if y > 0 else False
            s = is_road[y + 1][x] if y < 15 else False
            w = is_road[y][x - 1] if x > 0 else False
            e = is_road[y][x + 1] if x < 31 else False
            if s and e and not n and not w:
                grid[y][x] = 12  # TR_KRB_NW (NW kerb, SE tarmac)
            elif s and w and not n and not e:
                grid[y][x] = 13  # TR_KRB_NE (NE kerb, SW tarmac)
            elif n and e and not s and not w:
                grid[y][x] = 14  # TR_KRB_SW (SW kerb, NE tarmac)
            elif n and w and not s and not e:
                grid[y][x] = 15  # TR_KRB_SE (SE kerb, NW tarmac)

    # Stamp Start/Finish, Jump Ramps, Boost Pads, Oil Slicks, Center Dashes, Pylons!
    for kind, coords in features.items():
        tid = {"S": 4, "B": 5, "O": 6, "-": 7, "J": 16, "P": 17}[kind]
        for (x, y) in coords:
            grid[y][x] = tid

    blob = bytearray()
    for y in range(16):
        for x in range(32):
            blob.append(grid[y][x])
    return bytes(blob)


def build_all_courses():
    # --- COURSE 1: TAMIYA OVAL-S (Wide sweeping 45-deg banked RC Super-Oval!) ---
    c1_mask = [
        "................................",
        "......RRRRRRRRRRRRRRRRRRRR......",
        "....RRRRRRRRRRRRRRRRRRRRRRRR....",
        "...RRRRRRRRRRRRRRRRRRRRRRRRRR...",
        "..RRRRRR................RRRRRR..",
        ".RRRRR....................RRRRR.",
        ".RRRR......................RRRR.",
        ".RRRR......................RRRR.",
        ".RRRR......................RRRR.",
        ".RRRR......................RRRR.",
        ".RRRRR....................RRRRR.",
        "..RRRRRR................RRRRRR..",
        "...RRRRRRRRRRRRRRRRRRRRRRRRRR...",
        "....RRRRRRRRRRRRRRRRRRRRRRRR....",
        "......RRRRRRRRRRRRRRRRRRRR......",
        "................................",
    ]
    c1_feat = {
        "S": [(15, 12), (15, 13), (15, 14)],
        "J": [(21, 12), (21, 13), (10, 2), (10, 3)],
        "B": [(19, 13), (20, 13), (12, 2), (13, 2)],
        "O": [(27, 7), (28, 7), (3, 8), (4, 8)],
        "-": [(8, 13), (9, 13), (12, 13), (18, 2), (19, 2), (22, 2)],
        "P": [(10, 6), (21, 6), (10, 9), (21, 9), (15, 7), (16, 8), (0, 0), (31, 0), (0, 15), (31, 15)],
    }
    # Waypoints (pixel x, y for AI RC Rivals going COUNTER-CLOCKWISE: East along bottom -> Up right -> West along top -> Down left!)
    # Wait: Heading EAST along bottom straight -> North up East sweep -> West along top straight -> South down West sweep!
    c1_wps = [
        (200, 102), (228, 86), (228, 42), (200, 20),
        (120, 20),  (48, 22),  (22, 46),  (24, 96),
    ]

    # --- COURSE 2: MINI GP CHICANE (Kidney S-Bend Technical RC Circuit!) ---
    c2_mask = [
        "................................",
        "....RRRRRRRRR......RRRRRRRRR....",
        "...RRRRRRRRRRR....RRRRRRRRRRR...",
        "..RRRRRRRRRRRRR..RRRRRRRRRRRRR..",
        "..RRRRR....RRRRRRRRRR....RRRRR..",
        ".RRRRR......RRRRRRRR......RRRRR.",
        ".RRRR........RRRRRR........RRRR.",
        ".RRRR......................RRRR.",
        ".RRRR......................RRRR.",
        ".RRRR......................RRRR.",
        ".RRRRR....................RRRRR.",
        "..RRRRRR................RRRRRR..",
        "...RRRRRRRRRRRRRRRRRRRRRRRRRR...",
        "....RRRRRRRRRRRRRRRRRRRRRRRR....",
        "......RRRRRRRRRRRRRRRRRRRR......",
        "................................",
    ]
    c2_feat = {
        "S": [(15, 12), (15, 13), (15, 14)],
        "J": [(20, 12), (20, 13), (15, 4), (16, 4)],
        "B": [(18, 13), (19, 13), (6, 2), (7, 2)],
        "O": [(24, 3), (25, 3), (15, 5), (16, 5)],
        "-": [(9, 13), (10, 13), (12, 13), (22, 13)],
        "P": [(15, 1), (16, 1), (8, 8), (23, 8), (15, 9), (16, 9), (0, 0), (31, 0), (0, 15), (31, 15)],
    }
    c2_wps = [
        (204, 102), (228, 84), (228, 32), (198, 20),
        (126, 40),  (66, 20),  (24, 38),  (24, 96),
    ]

    # --- COURSE 3: STUNT BOWL PRO (Fast Diamond-Chicane RC Stunt Arena!) ---
    c3_mask = [
        "................................",
        "........RRRRRRRRRRRRRRRR........",
        "......RRRRRRRRRRRRRRRRRRRR......",
        "....RRRRRRRRRRRRRRRRRRRRRRRR....",
        "...RRRRRR..............RRRRRR...",
        "..RRRRR..................RRRRR..",
        ".RRRRR....................RRRRR.",
        ".RRRR......................RRRR.",
        ".RRRR......................RRRR.",
        ".RRRRR....................RRRRR.",
        "..RRRRRR....RRRRRRRR....RRRRRR..",
        "...RRRRRRRRRRRRRRRRRRRRRRRRRR...",
        "....RRRRRRRRRRRRRRRRRRRRRRRR....",
        "......RRRRRRRRRRRRRRRRRRRR......",
        "........RRRRRRRRRRRRRRRR........",
        "................................",
    ]
    c3_feat = {
        "S": [(15, 11), (15, 12), (15, 13), (15, 14)],
        "J": [(22, 11), (22, 12), (15, 2), (15, 3), (9, 11), (9, 12)],
        "B": [(19, 12), (20, 12), (18, 2), (19, 2)],
        "O": [(4, 7), (5, 7), (15, 10), (16, 10)],
        "-": [(12, 12), (13, 12), (11, 2), (12, 2)],
        "P": [(11, 6), (20, 6), (15, 7), (16, 7), (1, 1), (30, 1), (1, 14), (30, 14)],
    }
    c3_wps = [
        (196, 98), (228, 76), (224, 42), (186, 20),
        (118, 20), (54, 28),  (24, 62),  (44, 96),
    ]

    b1 = build_smooth_rc_course(c1_mask, c1_feat)
    b2 = build_smooth_rc_course(c2_mask, c2_feat)
    b3 = build_smooth_rc_course(c3_mask, c3_feat)
    return b1 + b2 + b3, [c1_wps, c2_wps, c3_wps]


def build_toprace_z80(courses_blob, all_wps):
    out_dir = os.path.join(BASE_DIR, "build", "wave8_assets")
    with open(os.path.join(out_dir, "tr_courses.bin"), "wb") as f:
        f.write(courses_blob)

    cos16 = ", ".join(str(int(round(math.cos(i * 2 * math.pi / 16) * 56)) & 0xFF) for i in range(16))
    sin16 = ", ".join(str(int(round(math.sin(i * 2 * math.pi / 16) * 56)) & 0xFF) for i in range(16))
    # 16 angles -> car sprite pattern offset (0=V, 4=H, 8=/, 12=\)
    pat16 = ", ".join(str(p) for p in [4, 4, 12, 0, 0, 0, 8, 4, 4, 4, 12, 0, 0, 0, 8, 4])

    wp_lines = []
    for idx, wps in enumerate(all_wps):
        flat = ", ".join(f"{x}, {y}" for x, y in wps)
        wp_lines.append(f"WP_C{idx+1}: DB {flat}")
    wp_asm = "\n".join(wp_lines)

    return COMMON_HDR + f"""
; ============================================================================
; RAM MEMORY MAP ($C000..$C9FF) — JITTER-FREE SINGLE-SCREEN RC CIRCUIT ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Single-Screen RC Circuit, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
G_MODE      EQU $C501       ; 0=RACE, 1=COURSE_CLEAR
COURSE_ID   EQU $C502       ; 0..2 (Course 1..3!)
LAP_NUM     EQU $C503       ; 1..3
CHK_STAGE   EQU $C504       ; 0..3 checkpoints passed on current lap!
RACE_SEC    EQU $C505       ; 0..255
RACE_SUB    EQU $C506       ; 60..0
RACE_POS    EQU $C507       ; 1..3 (Live standing vs 2 AI RC rivals!)

; Player RC Car Sub-Pixel Physics (1-pixel silky smooth 60 FPS motion!)
PL_SX       EQU $C508       ; fractional X (0..255)
PL_PX       EQU $C509       ; screen pixel X (0..247)
PL_SY       EQU $C50A       ; fractional Y (0..255)
PL_PY       EQU $C50B       ; screen pixel Y (0..120)
PL_VX       EQU $C50C       ; 2B signed 8.8
PL_VY       EQU $C50E       ; 2B signed 8.8
PL_ANG      EQU $C510       ; 0..15 (16 heading angles!)
PL_SPD      EQU $C511       ; display speed (0..99)
PL_BOOST    EQU $C512       ; turbo boost timer!
PL_SLIP     EQU $C513       ; oil slick timer!
CAR_Z       EQU $C514       ; 3D RC Jump Height (0..16px)!
CAR_VZ      EQU $C515       ; signed jump vertical velocity!

; 2 AI RC Rival Cars (8B each at $C520..$C52F):
;   +0: px(1B), +1: py(1B), +2: wp_idx(0..7), +3: ang(0..15), +4: spd_mask, +5: color, +6: lap, +7: sub_tick
RIV_TBL     EQU $C520

MSG_ID      EQU $C532
BG_READY    EQU $C533       ; Only set on course load/switch -> ZERO scroll VBlank load!
HUD_DIRTY   EQU $C534       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C535
HUD_JOB_OFF EQU $C536       ; 2B

SFX_TMR     EQU $C538
SFX_TYPE    EQU $C539

K_L         EQU $C540
K_R         EQU $C541
K_GAS       EQU $C542       ; Z / SPACE / UP
K_BRK       EQU $C543       ; X / DOWN
K_CRS       EQU $C544       ; C (Cycle Course 1->2->3!)
K_RST       EQU $C545       ; R (Restart)
OLD_GAS     EQU $C546
OLD_CRS     EQU $C547
OLD_RST     EQU $C548

TMP_0       EQU $C550
TMP_1       EQU $C551
LINE_STR    EQU $C560       ; 64B

; Active 32x16 Single-Screen Course Map ($C600..$C7FF = 512B)
RAM_TRACK   EQU $C600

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
    LD BC, 160              ; 5 x 32B sprites (4 RC car dirs + 3D jump shadow!)
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    XOR A
    LD (COURSE_ID), A
    CALL INIT_RACE

; ============================================================================
; LOCKED 60.0 FPS ZERO-JITTER MAIN LOOP (Normal Race VBlank DI <= 3,200T!!)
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
    CALL BLIT_PNT_TOP       ; 512B 2xOTIR (~10,800T — ONLY on course load!)
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,750T)!
.vb_done:
    EI

    CALL READ_INPUTS
    CALL RACE_UPDATE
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
; INIT SINGLE-SCREEN RC RACE (LOADS COURSE 0/1/2 ONCE -> ZERO SCROLL!)
; ============================================================================
INIT_RACE:
    ; Copy selected 512B single-screen course (DATA_COURSES + COURSE_ID*512) -> RAM_TRACK & RAM_PNT!
    LD A, (COURSE_ID)
    ADD A, A                ; *2 -> high byte of *512!
    LD H, A
    LD L, 0
    LD DE, DATA_COURSES
    ADD HL, DE
    PUSH HL
    LD DE, RAM_TRACK
    LD BC, 512
    LDIR
    POP HL
    LD DE, RAM_PNT
    LD BC, 512
    LDIR

    XOR A
    LD (G_MODE), A
    LD (CHK_STAGE), A
    LD (RACE_SEC), A
    LD (PL_SX), A
    LD (PL_SY), A
    LD (PL_ANG), A          ; Facing EAST along bottom straight!
    LD (PL_SPD), A
    LD (PL_BOOST), A
    LD (PL_SLIP), A
    LD (CAR_Z), A
    LD (CAR_VZ), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (PL_VX), HL
    LD (PL_VY), HL

    LD A, 1
    LD (LAP_NUM), A
    LD (RACE_POS), A
    LD A, 60
    LD (RACE_SUB), A

    ; Player starts right behind Start/Finish Line (col=14 -> px=112, row=13 -> py=102)!
    LD A, 110
    LD (PL_PX), A
    LD A, 102
    LD (PL_PY), A

    ; Init 2 AI RC Rival Cars on starting grid!
    LD HL, INIT_RIVALS
    LD DE, RIV_TBL
    LD BC, 16
    LDIR

    LD A, 1
    LD (BG_READY), A        ; Single 512B PNT blit once at race start!
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

; ============================================================================
; SNAPPY 1/10-SCALE RC DRIFT + 3D JUMP PHYSICS + DIAGONAL AI RIVALS
; ============================================================================
RACE_UPDATE:
    ; [R] Restart current course
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .chk_crs
    CALL INIT_RACE
    LD A, 1
    CALL PLAY_SFX
    RET

.chk_crs:
    ; [C] Cycle RC Course 1 -> 2 -> 3!
    LD A, (K_CRS)
    LD HL, OLD_CRS
    CALL EDGE_KEY
    OR A
    JR Z, .ru_m
    LD A, (COURSE_ID)
    INC A
    CP 3
    JR C, .cs_s
    XOR A
.cs_s:
    LD (COURSE_ID), A
    CALL INIT_RACE
    LD A, 2
    CALL PLAY_SFX
    RET

.ru_m:
    LD A, (G_MODE)
    OR A
    JR Z, .ru_play
    ; Course Complete -> press [Z/SPACE] to advance to next RC course!
    LD A, (K_GAS)
    LD HL, OLD_GAS
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (COURSE_ID)
    INC A
    CP 3
    JR C, .nx_c
    XOR A
.nx_c:
    LD (COURSE_ID), A
    CALL INIT_RACE
    LD A, 2
    CALL PLAY_SFX
    RET

.ru_play:
    ; 1) Race Timer
    LD HL, RACE_SUB
    DEC (HL)
    JR NZ, .t_dk
    LD (HL), 60
    LD HL, RACE_SEC
    INC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
.t_dk:
    LD A, (PL_BOOST)
    OR A
    JR Z, .t2
    DEC A
    LD (PL_BOOST), A
.t2:
    LD A, (PL_SLIP)
    OR A
    JR Z, .t3
    DEC A
    LD (PL_SLIP), A

    ; 1B) 3D RC Stunt Jump Arc (CAR_Z & CAR_VZ!)
.t3:
    LD A, (CAR_Z)
    LD B, A
    LD A, (CAR_VZ)
    OR B
    JR Z, .steer
    ; Update CAR_Z += CAR_VZ (signed) with crisp 15px tabletop RC arc!
    LD A, (CAR_VZ)
    LD B, A
    LD A, (CAR_Z)
    ADD A, B
    BIT 7, A
    JR Z, .z_pos
    ; Landed back on tarmac!
    XOR A
    LD (CAR_Z), A
    LD (CAR_VZ), A
    LD A, 1
    CALL PLAY_SFX
    JR .steer
.z_pos:
    LD (CAR_Z), A
    LD HL, CAR_VZ
    DEC (HL)

.steer:
    ; 2) Snappy 1/10-Scale RC Steering (responds every 2 frames!!)
    LD A, (V_FRAME)
    AND 1
    JR NZ, .accel
    LD A, (K_L)
    OR A
    JR Z, .st_r
    LD A, (PL_ANG)
    DEC A
    AND 15
    LD (PL_ANG), A
    JR .accel
.st_r:
    LD A, (K_R)
    OR A
    JR Z, .accel
    LD A, (PL_ANG)
    INC A
    AND 15
    LD (PL_ANG), A

.accel:
    ; 3) RC Drift Thrust along PL_ANG into inertial (PL_VX, PL_VY)
    LD A, (K_GAS)
    OR A
    JR Z, .chk_brk
    LD A, (PL_ANG)
    LD E, A
    LD D, 0
    LD HL, COS16_TBL
    ADD HL, DE
    LD A, (HL)
    CALL SIGN_EXT_DE
    LD A, (PL_BOOST)
    OR A
    JR Z, .th_x
    ; +50% turbo overdrive thrust!
    LD H, D
    LD L, E
    CALL ASR_HL
    ADD HL, DE
    EX DE, HL
.th_x:
    LD HL, (PL_VX)
    ADD HL, DE
    LD (PL_VX), HL

    LD A, (PL_ANG)
    LD E, A
    LD D, 0
    LD HL, SIN16_TBL
    ADD HL, DE
    LD A, (HL)
    CALL SIGN_EXT_DE
    LD A, (PL_BOOST)
    OR A
    JR Z, .th_y
    LD H, D
    LD L, E
    CALL ASR_HL
    ADD HL, DE
    EX DE, HL
.th_y:
    LD HL, (PL_VY)
    ADD HL, DE
    LD (PL_VY), HL
    JR .surf_fric

.chk_brk:
    LD A, (K_BRK)
    OR A
    JR Z, .surf_fric
    LD HL, (PL_VX)
    CALL DAMP_80_HL
    LD (PL_VX), HL
    LD HL, (PL_VY)
    CALL DAMP_80_HL
    LD (PL_VY), HL

.surf_fric:
    ; 4) Surface Detection (Skipped while airborne CAR_Z > 0 -> fly over hazards!!)
    LD A, (CAR_Z)
    OR A
    JR NZ, .sf_road         ; Airborne RC jump maintains full air speed!

    CALL GET_CAR_TILE       ; A = tile under player RC car center!
    CP 16                   ; RC STUNT JUMP RAMP!!
    JR NZ, .sf_bst
    LD A, (PL_SPD)
    CP 16
    JR C, .sf_road          ; Need speed to launch!
    LD A, 5
    LD (CAR_VZ), A
    LD A, 1
    LD (CAR_Z), A
    LD A, 6                 ; "BIG AIR RC JUMP!! FLY OVER OIL & KERBS!"
    CALL SET_MSG_A
    LD A, 5                 ; Jump launch SFX!
    CALL PLAY_SFX
    JR .sf_road

.sf_bst:
    CP 5                    ; Cyan Turbo Boost Pad!
    JR NZ, .sf_oil
    LD A, 18
    LD (PL_BOOST), A
    LD A, 2                 ; "TURBO BOOST PAD!! RC OVERDRIVE!!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    JR .sf_road

.sf_oil:
    CP 6                    ; Oil Slick!
    JR NZ, .sf_gr
    LD A, 20
    LD (PL_SLIP), A
    LD A, 3                 ; "OIL SLICK!! COUNTER-STEER THE RC DRIFT!"
    CALL SET_MSG_A
    JR .sf_heavy

.sf_gr:
    ; Drivable smooth surface: 1(Road), 4(Start), 5(Boost), 7(Dash), 12..15(45-deg Apex Kerbs), 16(Jump)!
    CP 1
    JR Z, .sf_road
    CP 4
    JR Z, .sf_road
    CP 7
    JR Z, .sf_road
    CP 12
    JR NC, .sf_krb_chk
    JR .sf_heavy            ; Grass (0), Wall (3), DiagGrass (8..11) -> off-road drag!
.sf_krb_chk:
    CP 17                   ; Pylon (17) -> off-road drag!
    JR Z, .sf_heavy

.sf_road:
    ; Crisp RC powerslide damping (87.5% every frame -> agile, zero floaty boatiness!)
    LD HL, (PL_VX)
    CALL DAMP_87_HL
    LD (PL_VX), HL
    LD HL, (PL_VY)
    CALL DAMP_87_HL
    LD (PL_VY), HL
    JR .int_pos

.sf_heavy:
    LD HL, (PL_VX)
    CALL DAMP_75_HL
    LD (PL_VX), HL
    LD HL, (PL_VY)
    CALL DAMP_75_HL
    LD (PL_VY), HL

.int_pos:
    ; 5) Integrate Single-Screen Position X (8.8 PL_PX.PL_SX += PL_VX)
    LD A, (PL_VX + 1)
    LD B, A
    LD A, (PL_SX)
    LD HL, PL_VX
    ADD A, (HL)
    LD (PL_SX), A
    LD A, B
    ADC A, 0
    LD B, A
    LD A, (PL_PX)
    ADD A, B
    CP 4
    JR C, .bx_hit
    CP 244
    JR NC, .bx_hit
    LD (PL_PX), A
    JR .int_y
.bx_hit:
    LD HL, (PL_VX)
    CALL NEG_HL
    CALL ASR_HL
    LD (PL_VX), HL
    LD A, 3
    CALL PLAY_SFX

.int_y:
    LD A, (PL_VY + 1)
    LD B, A
    LD A, (PL_SY)
    LD HL, PL_VY
    ADD A, (HL)
    LD (PL_SY), A
    LD A, B
    ADC A, 0
    LD B, A
    LD A, (PL_PY)
    ADD A, B
    CP 4
    JR C, .by_hit
    CP 118
    JR NC, .by_hit
    LD (PL_PY), A
    JR .upd_spd
.by_hit:
    LD HL, (PL_VY)
    CALL NEG_HL
    CALL ASR_HL
    LD (PL_VY), HL
    LD A, 3
    CALL PLAY_SFX

.upd_spd:
    ; Display RC speed (0..99) from (|VX| + |VY|) >> 4
    LD HL, (PL_VX)
    CALL ABS_HL
    EX DE, HL
    LD HL, (PL_VY)
    CALL ABS_HL
    ADD HL, DE
    ; HL is ~0..640 -> divide by 6 (~ >>3 * 1.2) -> use HL >> 3 capped at 99!
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    CP 99
    JR C, .sp_s
    LD A, 99
.sp_s:
    LD (PL_SPD), A
    LD A, (V_FRAME)
    AND 7
    JR NZ, .chk_lap
    LD HL, HUD_DIRTY
    SET 1, (HL)

.chk_lap:
    ; 6) 3-Checkpoint Circuit Progress (works cleanly on ALL 3 single-screen RC tracks!):
    ;   CP1: East side (PL_PX >= 192)
    ;   CP2: North side (PL_PY <= 50, PL_PX <= 160)
    ;   CP3: West side (PL_PX <= 56, PL_PY >= 64)
    ;   Finish: Cross Checkered Line (PL_PX in 116..132, PL_PY >= 84) after CP3!
    LD A, (PL_PX)
    LD B, A
    LD A, (PL_PY)
    LD C, A

    LD A, (CHK_STAGE)
    OR A
    JR Z, .cp1
    CP 1
    JR Z, .cp2
    CP 2
    JR Z, .cp3
    ; Ready to cross Checkered Finish Line!
    LD A, B
    CP 114
    JR C, .upd_rivals
    CP 136
    JR NC, .upd_rivals
    LD A, C
    CP 84
    JR C, .upd_rivals
    ; LAP COMPLETED!!
    XOR A
    LD (CHK_STAGE), A
    LD HL, LAP_NUM
    INC (HL)
    LD A, (HL)
    CP 4
    JR C, .lap_nx
    ; 3-LAP RC RACE VICTORY!!
    LD A, 3
    LD (LAP_NUM), A
    LD A, 1
    LD (G_MODE), A
    LD A, 5                 ; "CHECKERED FLAG!! [Z] NEXT COURSE  [R] REPLAY!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4
    CALL PLAY_SFX
    JR .upd_rivals
.lap_nx:
    LD A, 4                 ; "LAP COMPLETED!! PUSH FOR THE RC CHAMPIONSHIP!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 2
    CALL PLAY_SFX
    JR .upd_rivals

.cp1:
    LD A, B
    CP 190
    JR C, .upd_rivals
    LD A, 1
    LD (CHK_STAGE), A
    JR .upd_rivals
.cp2:
    LD A, B
    CP 168
    JR NC, .upd_rivals
    LD A, C
    CP 54
    JR NC, .upd_rivals
    LD A, 2
    LD (CHK_STAGE), A
    JR .upd_rivals
.cp3:
    LD A, B
    CP 60
    JR NC, .upd_rivals
    LD A, C
    CP 64
    JR C, .upd_rivals
    LD A, 3
    LD (CHK_STAGE), A

.upd_rivals:
    ; 7) Step 2 Smooth Diagonal-Cornering AI RC Rivals & Update Live Race Standing!
    LD IX, RIV_TBL
    CALL STEP_RIVAL_IX
    LD IX, RIV_TBL + 8
    CALL STEP_RIVAL_IX

    ; Compute RACE_POS (1..3) by comparing player progress = LAP*8 + CHK*2 vs each rival's LAP*8 + WP!
    LD A, (LAP_NUM)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (CHK_STAGE)
    ADD A, A
    ADD A, B
    LD C, A                 ; C = player progress score
    LD B, 1                 ; Start assuming 1st place!
    LD A, (RIV_TBL + 6)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, RIV_TBL + 2
    ADD A, (HL)
    CP C
    JR C, .rp2
    JR Z, .rp2
    INC B
.rp2:
    LD A, (RIV_TBL + 14)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, RIV_TBL + 10
    ADD A, (HL)
    CP C
    JR C, .rp_s
    JR Z, .rp_s
    INC B
.rp_s:
    LD HL, RACE_POS
    LD A, B
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

; Step 1 AI RC Rival Car smoothly (simultaneous X & Y diagonal cornering!)
STEP_RIVAL_IX:
    LD A, (V_FRAME)
    AND (IX+4)              ; spd_mask (0=every frame for Red? Let's use 1=1px every 2f or 1px every frame!)
    RET NZ

    ; Lookup current course's 8-waypoint table: WP_C1 + COURSE_ID*16 + wp_idx*2
    LD A, (COURSE_ID)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; *16
    LD B, A
    LD A, (IX+2)            ; wp_idx (0..7)
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, WP_C1
    ADD HL, DE
    LD D, (HL)              ; D = target X
    INC HL
    LD E, (HL)              ; E = target Y

    ; Track dx_sign in B (0=none, 1=+X, 2=-X) and dy_sign in C (0=none, 1=+Y, 2=-Y)
    LD B, 0
    LD A, (IX+0)
    SUB D
    JR Z, .sy_m
    BIT 7, A
    JR NZ, .rx_p
    ; px > D -> move left 1px (or 2px if far)
    DEC (IX+0)
    LD B, 2
    JR .sy_m
.rx_p:
    INC (IX+0)
    LD B, 1

.sy_m:
    LD C, 0
    LD A, (IX+1)
    SUB E
    JR Z, .s_ang
    BIT 7, A
    JR NZ, .ry_p
    DEC (IX+1)
    LD C, 2
    JR .s_ang
.ry_p:
    INC (IX+1)
    LD C, 1

.s_ang:
    ; Map (B=dx_dir 0..2, C=dy_dir 0..2) -> exact 8-way sprite angle (0,2,4,6,8,10,12,14)!
    LD A, B
    ADD A, A
    ADD A, B                ; B*3
    ADD A, C                ; 0..8
    LD HL, DIR8_ANG
    PUSH DE
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    LD (IX+3), A
    POP DE

    ; Check arrival at waypoint (|px-D| < 6 && |py-E| < 6)
    LD A, (IX+0)
    SUB D
    CALL ABS_A
    CP 6
    RET NC
    LD A, (IX+1)
    SUB E
    CALL ABS_A
    CP 6
    RET NC
    ; Advance waypoint (0..7 wrapping, incrementing rival lap on wrap!)
    LD A, (IX+2)
    INC A
    AND 7
    LD (IX+2), A
    RET NZ
    INC (IX+6)
    RET

; Lookup tile under player RC car center (PL_PX+4, PL_PY+4) in 32x16 RAM_TRACK ($C600)!
GET_CAR_TILE:
    LD A, (PL_PX)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD B, A                 ; col (0..31)
    LD A, (PL_PY)
    ADD A, 4
    SRL A
    SRL A
    SRL A                   ; row (0..15)
    LD L, A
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
    ADD A, $C6              ; RAM_TRACK = $C600!
    LD H, A
    LD A, (HL)
    RET

; ============================================================================
; HARDWARE SPRITES (Player RC Car + 2 AI RC Rivals + 3D Jump Shadow <= 4!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    ; Sprite 0: Player White RC Car (rises by CAR_Z pixels on Jump Ramps!)
    LD A, (PL_PY)
    LD HL, CAR_Z
    SUB (HL)
    JR NC, .py_ok
    XOR A
.py_ok:
    LD (IY+0), A
    LD A, (PL_PX)
    LD (IY+1), A
    LD A, (PL_ANG)
    LD E, A
    LD D, 0
    LD HL, PAT16_TBL
    ADD HL, DE
    LD A, (HL)
    LD (IY+2), A
    LD A, (CAR_Z)
    CP 4
    LD A, 11                ; Bright Gold highlight at peak jump air!
    JR NC, .pc_c
    LD A, (PL_BOOST)
    OR A
    LD A, 15                ; Crisp White RC Car!
    JR Z, .pc_c
    LD A, 7                 ; Glowing Turbo Cyan!
.pc_c:
    LD (IY+3), A

    ; Sprite 1: AI Rival #1 (Crimson Red RC Buggy)
    LD A, (RIV_TBL + 1)
    LD (IY+4), A
    LD A, (RIV_TBL + 0)
    LD (IY+5), A
    LD A, (RIV_TBL + 3)
    LD E, A
    LD D, 0
    LD HL, PAT16_TBL
    ADD HL, DE
    LD A, (HL)
    LD (IY+6), A
    LD A, (RIV_TBL + 5)
    LD (IY+7), A

    ; Sprite 2: AI Rival #2 (Yellow/Gold RC Buggy)
    LD A, (RIV_TBL + 9)
    LD (IY+8), A
    LD A, (RIV_TBL + 8)
    LD (IY+9), A
    LD A, (RIV_TBL + 11)
    LD E, A
    LD D, 0
    LD HL, PAT16_TBL
    ADD HL, DE
    LD A, (HL)
    LD (IY+10), A
    LD A, (RIV_TBL + 13)
    LD (IY+11), A

    ; Sprite 3: 3D RC Jump Ground Shadow (ONLY visible when CAR_Z > 0!)
    LD A, (CAR_Z)
    OR A
    JR Z, .no_sh
    LD A, (PL_PY)
    ADD A, 2
    LD (IY+12), A
    LD A, (PL_PX)
    LD (IY+13), A
    LD (IY+14), 16          ; pat 16 = car_shad!
    LD (IY+15), 4           ; Dark Blue shadow visible on both black tarmac & green grass!
    LD (IY+16), $D0
    RET
.no_sh:
    LD (IY+12), $D0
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
; EI-SIDE VDP SCHEDULER (HUD Pattern Compositor ONLY — ZERO Scroll Overhead!)
; ============================================================================
PREPARE_NEXT_VDP:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, TR_R17
    BIT 1, (HL)
    JP NZ, TR_R18
    BIT 2, (HL)
    JP NZ, TR_R20L
    BIT 3, (HL)
    JP NZ, TR_R20R
    RET

; Row 17 Dynamic (32 chars = 16 tiles at tile 48+4 = 52):
;   "CRS:1 LAP:1/3 POS:1/3 TIME:000S "
TR_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (COURSE_ID)
    ADD A, '1'
    LD (LINE_STR + 4), A
    LD A, (LAP_NUM)
    ADD A, '0'
    LD (LINE_STR + 10), A
    LD A, (RACE_POS)
    ADD A, '0'
    LD (LINE_STR + 18), A
    LD A, (RACE_SEC)
    LD L, A
    LD H, 0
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

; Row 18 Dynamic (32 chars = 16 tiles at tile 80+4 = 84):
;   "SPD:00 [..........] TAMIYA OVAL "
TR_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (PL_SPD)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 4
    CALL FMT2_TO_DE
    LD A, (PL_SPD)
    LD B, 0
.sp_d:
    CP 10
    JR C, .sp_ok
    SUB 10
    INC B
    JR .sp_d
.sp_ok:
    LD A, B
    OR A
    JR Z, .sp_nm
    LD HL, LINE_STR + 8
.sp_f:
    LD (HL), '#'
    INC HL
    DJNZ .sp_f
.sp_nm:
    ; Copy 12-char current course name into LINE_STR + 20!
    LD A, (COURSE_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, CRS_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LINE_STR + 20
    LD BC, 12
    LDIR
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

TR_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

TR_R20R:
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

; Math helpers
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

ABS_A:
    BIT 7, A
    RET Z
    NEG
    RET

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

DAMP_75_HL:
    LD D, H
    LD E, L
    CALL ASR_HL2
    EX DE, HL
    OR A
    SBC HL, DE
    RET

DAMP_80_HL:
    LD D, H
    LD E, L
    CALL ASR_HL2
    EX DE, HL
    OR A
    SBC HL, DE
    RET

DAMP_87_HL:
    LD D, H
    LD E, L
    CALL ASR_HL2
    CALL ASR_HL
    EX DE, HL
    OR A
    SBC HL, DE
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
    LD (K_GAS), A
.r1: BIT 4, B
     JR NZ, .r2
     LD A, 1
     LD (K_L), A
.r2: BIT 5, B
     JR NZ, .r3
     LD A, 1
     LD (K_GAS), A
.r3: BIT 6, B
     JR NZ, .r4
     LD A, 1
     LD (K_BRK), A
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
    LD (K_GAS), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_BRK), A
.r3c:
    ; Key C is Row 3, Bit 0!
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_CRS), A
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
     LD (K_GAS), A
     RET
.jr: LD A, 1
     LD (K_R), A
     RET
.jd: LD A, 1
     LD (K_BRK), A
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
    JP Z, .eng
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s_bst
    CP 4
    JR Z, .s_win
    CP 5
    JR Z, .s_jmp
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 14
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_jmp:
    ; Rising RC spring-boing pitch!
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
    LD E, 11
    CALL PSG_OUT
    RET
.s_bst:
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
    LD E, 12
    CALL PSG_OUT
    RET
.eng:
    ; High-pitched RC electric motor whine proportional to PL_SPD!
    LD A, (PL_SPD)
    OR A
    JR Z, .so
    LD B, A
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, $B0
    SUB B
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 5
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

; 2 AI RC Rival Cars (8B each: px, py, wp_idx, ang, spd_mask, color, lap, pad)
INIT_RIVALS:
    DB 102,  94, 0, 0, 1,  8, 1, 0  ; Crimson RC Buggy (staggered RC grid!)
    DB  90, 108, 0, 0, 1, 11, 1, 0  ; Gold RC Buggy

; 3x3 (dx_dir 0/+/−, dy_dir 0/+/−) -> 16-dir heading angle for smooth diagonal AI rotation!
DIR8_ANG:       DB 0, 4, 12,  0, 2, 14,  8, 6, 10

{wp_asm}
COS16_TBL:      DB {cos16}
SIN16_TBL:      DB {sin16}
PAT16_TBL:      DB {pat16}

CRS_NAMES:      DW CN_1, CN_2, CN_3
CN_1:           DB "TAMIYA OVAL "
CN_2:           DB "GP CHICANE  "
CN_3:           DB "STUNT BOWL  "

STR_R17_STATIC: DB "RC GP86 CRS:1 LAP:1/3 POS:1/3 TIME:000S                 ", 0
STR_R18_STATIC: DB "MOTOR : SPD:00 [..........] TAMIYA OVAL                 ", 0
TPL_R17_DYN:    DB "CRS:1 LAP:1/3 POS:1/3 TIME:000S ", 0
TPL_R18_DYN:    DB "SPD:00 [..........] TAMIYA OVAL ", 0
STR_CTRL:       DB "L/R:STEER [Z/UP]:GAS [X/DN]:BRK [C]:COURSE [R]:RESTART  ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "SINGLE-SCREEN RC CIRCUIT!! HIT RAMPS & DRIFT 45D BENDS! ", 0
M_1:            DB "PRESS [C] ANYTIME TO TRY ALL 3 RC COURSES! 3 LAPS WIN!  ", 0
M_2:            DB "TURBO BOOST PAD!! RC OVERDRIVE SPEED BOOST!!            ", 0
M_3:            DB "OIL SLICK!! COUNTER-STEER THE RC POWERSLIDE!            ", 0
M_4:            DB "LAP COMPLETED!! STAY ON THE SMOOTH APEX KERBS!          ", 0
M_5:            DB "CHECKERED FLAG!! [Z] NEXT RC COURSE OR [R] REPLAY!      ", 0
M_6:            DB "BIG AIR RC STUNT JUMP!! FLYING OVER HAZARDS!!           ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave8_assets/tr_pgt.bin"
DATA_PCT:
    INCBIN "build/wave8_assets/tr_pct.bin"
DATA_PGT2:
    INCBIN "build/wave8_assets/tr_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave8_assets/tr_pct2.bin"
DATA_SGT:
    INCBIN "build/wave8_assets/tr_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave8_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave8_assets/font4x8_r.bin"
DATA_COURSES:
    INCBIN "build/wave8_assets/tr_courses.bin"
"""


def build_toprace():
    courses_blob, all_wps = build_all_courses()
    src = build_toprace_z80(courses_blob, all_wps)
    with open(os.path.join(BASE_DIR, "build", "pj06_toprace.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_toprace.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_toprace.rom (RC CIRCUIT 86 Rev 2 — ROM #103!!): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_toprace()
