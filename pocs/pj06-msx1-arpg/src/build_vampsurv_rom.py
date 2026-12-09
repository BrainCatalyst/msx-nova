#!/usr/bin/env python3
"""
PJ06 WAVE 7 #2 — HORDE SURVIVOR 86 (VAMPIRE SURVIVORS BG-HORDE, ZERO-LAG 60.0 FPS REV 2)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - ZERO-LAG REAL-MSX1 ARCHITECTURE (Eliminates all VBlank overrun & stutter!):
      * Pure-transfer VBlank DI section (< 10,500 T-states strictly inside 15.4kT VBlank!):
          - Always blits RAM_SAT (20B) at 60Hz for butter-smooth HW sprites.
          - Strictly 1 VRAM job per frame (either 448B inner PNT OTIR OR <=128B pre-rendered HUD OTIR).
          - ZERO CPU math or font compositing inside DI!
      * O(1) 32x16 Spatial Occupancy Map (RAM_EN_MAP at $C400):
          - Instant constant-time weapon hit checks (no 28-enemy nested loops!).
          - Anti-stacking collision so all 28 BG enemies fan out and swarm around the survivor!
      * 4-Slice Staggered Swarm AI (7 enemies/slice every 2 frames) + Dirty-Pointer Differential PNT Clear!
      * Crystal-Clear Center Modal Popup ("LEVEL UP!! [Z]BOLT [X]ORB [C]AURA" / "GAME OVER! PUSH [R]")
        so level-up pauses are unmistakable and never look like a freeze!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def encode_popup_tiles(text):
    """Map uppercase popup text to tile IDs 9..31 in vs_pgt.bin."""
    m = {
        " ": 9, "=": 10,
        "L": 11, "E": 12, "V": 13, "U": 14, "P": 15, "!": 16,
        "G": 17, "A": 18, "M": 19, "O": 20, "R": 21, "S": 22,
        "[": 23, "]": 24, "Z": 25, "X": 26, "C": 27,
        "B": 28, "T": 29, "H": 30, "K": 31,
    }
    return ", ".join(str(m[ch]) for ch in text)


def make_vampsurv_z80():
    pop_bar = encode_popup_tiles("=" * 24)
    pop_lv1 = encode_popup_tiles("       LEVEL UP!!       ")
    pop_lv2 = encode_popup_tiles(" [Z]BOLT [X]ORB [C]AURA ")
    pop_go1 = encode_popup_tiles("       GAME OVER!       ")
    pop_go2 = encode_popup_tiles("        PUSH [R]        ")

    return COMMON_HDR + f"""
; ============================================================================
; RAM MEMORY MAP ($C000..$CBFF) — 256B ALIGNED FOR O(1) ZERO-LAG ACCESS
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Courtyard, rows 16..23 = Console)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_EN_MAP  EQU $C400       ; 512B (32x16 O(1) Enemy Occupancy Map: 0=empty, 1..28=slot+1)

; 28 Simultaneous BG Horde Enemies (4B each at $C600..$C66F):
;   +0: type (0=empty, 2=Bat, 3=Zombie, 4=Skel, 5=Reaper)
;   +1: col (1..30)   +2: row (1..14)   +3: hp
HORDE_MAX   EQU 28
EN_TBL      EQU $C600

; 16 Simultaneous BG XP Gems (3B each at $C680..$C6AF):
;   +0: active, +1: col (1..30), +2: row (1..14)
GEM_MAX     EQU 16
GEM_TBL     EQU $C680

; Pre-rendered HUD Pattern Transfer Buffer (max 16 tiles = 128B, composited in EI!)
RAM_HUD_PAT EQU $C700       ; 128B

; Differential Clear List (up to 96 16-bit RAM_PNT addresses = 192B at $C800..$C8BF)
DRAWN_PTRS  EQU $C800

; State Variables ($C900..$C9FF)
V_FRAME     EQU $C900
RNG_SEED    EQU $C901
VS_MODE     EQU $C902       ; 0=SURVIVE, 1=LEVEL_UP_MENU, 2=DEAD
AI_SLICE    EQU $C903       ; 0..3 (4 slices x 7 enemies = 28!)
PL_X        EQU $C904       ; Pixel X (10..230)
PL_Y        EQU $C905       ; Pixel Y (10..104)
PL_HP       EQU $C906       ; 0..100
PL_LV       EQU $C907       ; 1..99
PL_XP       EQU $C908       ; 0..XP_NEXT
XP_NEXT     EQU $C909       ; starts 8, grows +5 per level
PL_KILLS    EQU $C90A       ; 2B
TIME_SEC    EQU $C90C       ; 0..255
TIME_SUB    EQU $C90D       ; 60..0
HORDE_CNT   EQU $C90E       ; active monsters currently swarming!

; Auto-Weapon Build Levels
LV_BOLT     EQU $C910       ; 1..9
LV_ORBIT    EQU $C911       ; 1..9 (1->2 orbiting Holy Blades!)
LV_AURA     EQU $C912       ; 0..9 (Garlic Aura ring!)

; Orbit & Auto-Bolt state
ORB_ANG     EQU $C914       ; 0..15
ORB1_X      EQU $C915
ORB1_Y      EQU $C916
ORB2_X      EQU $C917
ORB2_Y      EQU $C918

BOLT_ACT    EQU $C91A
BOLT_X      EQU $C91B
BOLT_Y      EQU $C91C
BOLT_VX     EQU $C91D       ; s8 (-4..+4)
BOLT_VY     EQU $C91E       ; s8 (-4..+4)
BOLT_CD     EQU $C91F
BOLT_LIFE   EQU $C920

PL_HURT     EQU $C922
POP_TMR     EQU $C923
POP_COL     EQU $C924
POP_ROW     EQU $C925
MSG_ID      EQU $C926

; Zero-Lag VBlank Double-Buffered Scheduler Flags
BG_DIRTY    EQU $C927       ; 1 = RAM_PNT needs rebuild in EI
BG_READY    EQU $C928       ; 1 = RAM_PNT is ready for VBlank OTIR blit!
BG_FULL_CLR EQU $C929       ; 1 = full inner 30x14 clear (after popup closes)
DRAWN_CNT   EQU $C92A       ; number of entries in DRAWN_PTRS (0..95)
HUD_DIRTY   EQU $C92B       ; b0=R17 dyn, b1=R18 dyn, b2=R20 left, b3=R20 right
HUD_JOB_LEN EQU $C92C       ; 0 = idle, else byte count (<=128) to OTIR in VBlank!
HUD_JOB_OFF EQU $C92E       ; 2B VRAM destination address in VRAM_PGT2!

SFX_TMR     EQU $C930
SFX_TYPE    EQU $C931

K_L         EQU $C934
K_R         EQU $C935
K_U         EQU $C936
K_D         EQU $C937
K_1         EQU $C938       ; Z / SPACE
K_2         EQU $C939       ; X
K_3         EQU $C93A       ; C
K_RST       EQU $C93B       ; R
OLD_1       EQU $C93C
OLD_2       EQU $C93D
OLD_3       EQU $C93E
OLD_RST     EQU $C93F

TMP_0       EQU $C940
TMP_1       EQU $C941
TMP_2       EQU $C942
TMP_3       EQU $C943
TMP_PTR     EQU $C944       ; 2B
LINE_STR    EQU $C960       ; 64B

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

    ; Upload Courtyard + 8x8 BG Horde + Popup Banner Tiles into Banks 0 & 1 ONCE!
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

    LD A, $A7
    LD (RNG_SEED), A
    CALL INIT_GAME

; ============================================================================
; LOCKED 60.0 FPS ZERO-LAG MAIN LOOP (VBlank DI <= 10,500T STRICTLY!)
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    ; --- PURE-TRANSFER VBLANK WINDOW (ZERO CPU MATH INSIDE DI!) ---
    DI
    CALL BLIT_SAT           ; 20B OTIR (~450T) -> 60Hz silky HW sprites!
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_INNER     ; 448B OTIR (rows 1..14 = ~9,500T) -> fits 100% inside VBlank!
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,800T) -> fits 100% inside VBlank!
.vb_done:
    EI

    ; --- ALL LOGIC & BUFFER PREPARATION IN EI (INTERRUPTS ENABLED!) ---
    CALL READ_INPUTS
    CALL VAMPSURV_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP   ; Prepares AT MOST ONE next-frame VDP buffer (BG or HUD)!
    CALL SFX_UPDATE
    JP MAIN_LOOP

; Blit Rows 1..14 (448 bytes = 256 + 192) -> 9,450T total! Outer walls (row 0 & 15) are static!
BLIT_PNT_INNER:
    LD HL, VRAM_PNT + 32
    CALL VDP_SET_WR
    LD HL, RAM_PNT + 32
    LD C, VDP_DATA
    LD B, 0
    OTIR                    ; 256 bytes
    LD B, 192
    OTIR                    ; 192 bytes -> total 448 bytes!
    RET

; Blit pre-composited RAM_HUD_PAT (HUD_JOB_LEN bytes <= 128) to VRAM_PGT2 + HUD_JOB_OFF!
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
; ONE-TIME BANK 2 CONSOLE SETUP (Static Labels Drawn ONCE at Boot!)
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

    ; Render static text lines ONCE during boot!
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

; Boot-only direct VRAM 4x8 text writer (never called during gameplay!)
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
; INIT NEW RUN (Static Perimeter Walls Built ONCE!)
; ============================================================================
INIT_GAME:
    ; Clear RAM_EN_MAP (512B), EN_TBL (112B), GEM_TBL (48B)
    LD HL, RAM_EN_MAP
    LD DE, RAM_EN_MAP + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    LD HL, EN_TBL
    LD DE, EN_TBL + 1
    LD BC, 175
    LD (HL), 0
    LDIR

    ; Build static courtyard floor + stone perimeter walls ONCE!
    CALL CLEAR_PLAYFIELD_WALLS

    ; Blit full top 512B (including static row 0 & row 15 walls) ONCE!
    DI
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    EI

    XOR A
    LD (VS_MODE), A
    LD (AI_SLICE), A
    LD (PL_XP), A
    LD (TIME_SEC), A
    LD (HORDE_CNT), A
    LD (LV_AURA), A
    LD (ORB_ANG), A
    LD (BOLT_ACT), A
    LD (BOLT_CD), A
    LD (PL_HURT), A
    LD (POP_TMR), A
    LD (MSG_ID), A
    LD (BG_READY), A
    LD (BG_FULL_CLR), A
    LD (DRAWN_CNT), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (PL_KILLS), HL

    LD A, 120
    LD (PL_X), A
    LD A, 56
    LD (PL_Y), A
    LD A, 100
    LD (PL_HP), A
    LD A, 1
    LD (PL_LV), A
    LD (LV_BOLT), A
    LD (LV_ORBIT), A
    LD A, 12
    LD (XP_NEXT), A
    LD A, 60
    LD (TIME_SUB), A

    ; Pre-spawn 16 perimeter monsters so horde action begins immediately!
    LD B, 16
.sp0:
    PUSH BC
    CALL SPAWN_HORDE_ENEMY
    POP BC
    DJNZ .sp0

    LD A, 1
    LD (BG_DIRTY), A
    LD A, $0F               ; Refresh R17 + R18 + R20L + R20R smoothly across first 4 frames!
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

CLEAR_PLAYFIELD_WALLS:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    LD HL, RAM_PNT
    LD B, 32
.w0: LD (HL), 1
     INC HL
     DJNZ .w0
    LD HL, RAM_PNT + 15*32
    LD B, 32
.w1: LD (HL), 1
     INC HL
     DJNZ .w1
    LD HL, RAM_PNT + 32
    LD DE, 31
    LD B, 14
.ws: LD (HL), 1
     ADD HL, DE
     LD (HL), 1
     INC HL
     DJNZ .ws
    XOR A
    LD (DRAWN_CNT), A
    RET

; ============================================================================
; VAMPIRE SURVIVORS ENGINE — O(1) COLLISION + 4-SLICE HORDE + CLEAR POPUPS
; ============================================================================
VAMPSURV_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .md_c
    CALL INIT_GAME
    LD A, 1
    CALL PLAY_SFX
    RET

.md_c:
    LD A, (VS_MODE)
    OR A
    JR Z, .vs_play
    CP 1
    RET NZ                  ; DEAD -> press [R]

    ; --- 3-CHOICE LEVEL-UP POPUP MENU ([Z/SPACE] BOLT / [X] ORBIT / [C] AURA+HEAL) ---
    LD A, (K_1)
    LD HL, OLD_1
    CALL EDGE_KEY
    OR A
    JR Z, .lu_2
    LD HL, LV_BOLT
    LD A, (HL)
    CP 9
    JR NC, .lu_1m
    INC (HL)
.lu_1m:
    LD A, 2
    JR .lu_ok
.lu_2:
    LD A, (K_2)
    LD HL, OLD_2
    CALL EDGE_KEY
    OR A
    JR Z, .lu_3
    LD HL, LV_ORBIT
    LD A, (HL)
    CP 9
    JR NC, .lu_2m
    INC (HL)
.lu_2m:
    LD A, 3
    JR .lu_ok
.lu_3:
    LD A, (K_3)
    LD HL, OLD_3
    CALL EDGE_KEY
    OR A
    RET Z
    LD HL, LV_AURA
    LD A, (HL)
    CP 9
    JR NC, .lu_3h
    INC (HL)
.lu_3h:
    LD A, (PL_HP)
    ADD A, 25
    CP 100
    JR C, .lh_s
    LD A, 100
.lh_s:
    LD (PL_HP), A
    LD A, 4
.lu_ok:
    CALL SET_MSG_A
    XOR A
    LD (VS_MODE), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 1
    LD (BG_FULL_CLR), A     ; Cleanly erase center LEVEL UP popup box!
    LD (BG_DIRTY), A
    LD A, 2
    CALL PLAY_SFX
    RET

.vs_play:
    ; 1) Survival Timer (seconds)
    LD HL, TIME_SUB
    DEC (HL)
    JR NZ, .t_dk
    LD (HL), 60
    LD HL, TIME_SEC
    INC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)

.t_dk:
    LD A, (PL_HURT)
    OR A
    JR Z, .t2
    DEC A
    LD (PL_HURT), A
.t2:
    LD A, (POP_TMR)
    OR A
    JR Z, .mv_pl
    DEC A
    LD (POP_TMR), A
    JR NZ, .mv_pl
    LD A, 1
    LD (BG_DIRTY), A        ; Clear expired death spark!

.mv_pl:
    ; 2) Snappy 60Hz 2px/f 8-Way Survivor Movement!
    LD A, (K_L)
    OR A
    JR Z, .mr
    LD A, (PL_X)
    SUB 2
    CP 10
    JR C, .mu
    LD (PL_X), A
    JR .mu
.mr:
    LD A, (K_R)
    OR A
    JR Z, .mu
    LD A, (PL_X)
    ADD A, 2
    CP 230
    JR NC, .mu
    LD (PL_X), A
.mu:
    LD A, (K_U)
    OR A
    JR Z, .md
    LD A, (PL_Y)
    SUB 2
    CP 10
    JR C, .wpn_orb
    LD (PL_Y), A
    JR .wpn_orb
.md:
    LD A, (K_D)
    OR A
    JR Z, .wpn_orb
    LD A, (PL_Y)
    ADD A, 2
    CP 104
    JR NC, .wpn_orb
    LD (PL_Y), A

.wpn_orb:
    ; 3) Orbiting Holy Blades (rotate every 3 frames, O(1) map hit check!)
    LD A, (V_FRAME)
    AND 3
    JR NZ, .orb_pos
    LD A, (ORB_ANG)
    INC A
    AND 15
    LD (ORB_ANG), A
.orb_pos:
    LD A, (ORB_ANG)
    CALL CALC_ORB_XY        ; -> B=x, C=y
    LD A, B
    LD (ORB1_X), A
    LD A, C
    LD (ORB1_Y), A
    CALL HIT_HORDE_O1_BC

    LD A, (LV_ORBIT)
    CP 2
    JR C, .wpn_bolt
    LD A, (ORB_ANG)
    ADD A, 8
    AND 15
    CALL CALC_ORB_XY
    LD A, B
    LD (ORB2_X), A
    LD A, C
    LD (ORB2_Y), A
    CALL HIT_HORDE_O1_BC

.wpn_bolt:
    ; 4) Auto-Aiming Magic Wand Bolt (O(1) map hit check!)
    LD A, (BOLT_ACT)
    OR A
    JR Z, .bt_cd
    LD A, (BOLT_X)
    LD HL, BOLT_VX
    ADD A, (HL)
    CP 10
    JR C, .bt_off
    CP 240
    JR NC, .bt_off
    LD (BOLT_X), A
    LD B, A
    LD A, (BOLT_Y)
    LD HL, BOLT_VY
    ADD A, (HL)
    CP 10
    JR C, .bt_off
    CP 116
    JR NC, .bt_off
    LD (BOLT_Y), A
    LD C, A
    CALL HIT_HORDE_O1_BC
    OR A
    JR Z, .bt_lf
    XOR A
    LD (BOLT_ACT), A
    JR .chk_gems
.bt_lf:
    LD HL, BOLT_LIFE
    DEC (HL)
    JR NZ, .chk_gems
.bt_off:
    XOR A
    LD (BOLT_ACT), A
    JR .chk_gems

.bt_cd:
    LD A, (BOLT_CD)
    OR A
    JR Z, .bt_fire
    DEC A
    LD (BOLT_CD), A
    JR .chk_gems
.bt_fire:
    LD A, (LV_BOLT)
    ADD A, A
    ADD A, A
    LD B, A
    LD A, 30
    SUB B
    CP 8
    JR NC, .bc_s
    LD A, 8
.bc_s:
    LD (BOLT_CD), A
    CALL FIRE_AUTO_BOLT

.chk_gems:
    ; 5) Collect nearby Cyan XP Gems (fast HL pointer scan!)
    CALL COLLECT_XP_GEMS
    LD A, (VS_MODE)
    OR A
    RET NZ                  ; Level-Up popup just opened!

    ; 6) 4-Slice Staggered Swarm AI (7 enemies every 2 frames -> butter-smooth waves, zero spike!)
    LD A, (V_FRAME)
    AND 1
    JR NZ, .chk_spw
    CALL STEP_HORDE_SLICE
    LD A, 1
    LD (BG_DIRTY), A
    RET
.chk_spw:
    ; Spawn relentlessly: every 4 frames when horde < 18, else every 8 frames (keeps 20..28 active!)
    LD A, (HORDE_CNT)
    CP 18
    JR C, .sp_fast
    LD A, (V_FRAME)
    AND 7
    CP 7
    RET NZ
    JR .sp_go
.sp_fast:
    LD A, (V_FRAME)
    AND 3
    CP 3
    RET NZ
.sp_go:
    CALL SPAWN_HORDE_ENEMY
    LD A, 1
    LD (BG_DIRTY), A
    RET

; ============================================================================
; O(1) SPATIAL MAP HELPER: (B=col 0..31, C=row 0..15) -> HL = RAM_EN_MAP + r*32 + c
; ============================================================================
GET_MAP_HL:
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
    LD A, H
    ADD A, $C4              ; RAM_EN_MAP = $C400 (256B aligned!)
    LD H, A
    RET

; Calc Orbit XY around (PL_X, PL_Y) for angle index A (0..15) -> B=x, C=y
CALC_ORB_XY:
    LD E, A
    LD D, 0
    LD HL, ORB_COS
    ADD HL, DE
    LD A, (PL_X)
    ADD A, (HL)
    LD B, A
    LD HL, ORB_SIN
    ADD HL, DE
    LD A, (PL_Y)
    ADD A, (HL)
    CP 8
    JR NC, .co_y1
    LD A, 8
.co_y1:
    CP 104
    JR C, .co_y2
    LD A, 103
.co_y2:
    LD C, A
    RET

; ============================================================================
; O(1) CONSTANT-TIME WEAPON HIT CHECK (~400T vs 6,000T loop!)
; Probes center + 4 cardinal neighbors in RAM_EN_MAP around pixel (B=x, C=y)!
; ============================================================================
HIT_HORDE_O1_BC:
    LD A, B
    ADD A, 4
    SRL A
    SRL A
    SRL A
    CP 1
    JR NC, .h1
    LD A, 1
.h1:
    CP 31
    JR C, .h2
    LD A, 30
.h2:
    LD B, A                 ; wcol (1..30)
    LD A, C
    ADD A, 4
    SRL A
    SRL A
    SRL A
    CP 1
    JR NC, .h3
    LD A, 1
.h3:
    CP 15
    JR C, .h4
    LD A, 14
.h4:
    LD C, A                 ; wrow (1..14)

    ; Center cell (B, C)
    CALL GET_MAP_HL
    LD A, (HL)
    OR A
    JR NZ, .hit_found
    ; Left cell (B-1, C)
    DEC HL
    LD A, (HL)
    OR A
    JR NZ, .hit_found
    ; Right cell (B+1, C)
    INC HL
    INC HL
    LD A, (HL)
    OR A
    JR NZ, .hit_found
    ; Up cell (B, C-1)
    LD DE, -33 & $FFFF
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .hit_found
    ; Down cell (B, C+1)
    LD DE, 64
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
.hit_found:
    DEC A                   ; slot index 0..27
    CALL KILL_ENEMY_IDX
    LD A, 1
    RET

; Kill enemy at slot index A (0..27): clears RAM_EN_MAP, EN_TBL, drops XP Gem!
KILL_ENEMY_IDX:
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD DE, EN_TBL
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    LD (HL), 0              ; clear type
    INC HL
    LD B, (HL)              ; col
    INC HL
    LD C, (HL)              ; row

    ; Clear O(1) occupancy map cell!
    PUSH BC
    CALL GET_MAP_HL
    LD (HL), 0
    POP BC

    LD A, B
    LD (POP_COL), A
    LD A, C
    LD (POP_ROW), A
    LD A, 5
    LD (POP_TMR), A

    LD HL, HORDE_CNT
    LD A, (HL)
    OR A
    JR Z, .ke_k
    DEC (HL)
.ke_k:
    LD HL, (PL_KILLS)
    INC HL
    LD (PL_KILLS), HL
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    CALL PLAY_SFX

    ; Drop Cyan XP Gem at (B=col, C=row) using fast HL scan (no IY!)
    LD HL, GEM_TBL
    LD D, GEM_MAX
.dg_l:
    LD A, (HL)
    OR A
    JR Z, .dg_put
    INC HL
    INC HL
    INC HL
    DEC D
    JR NZ, .dg_l
    RET
.dg_put:
    LD (HL), 1
    INC HL
    LD (HL), B
    INC HL
    LD (HL), C
    RET

; ============================================================================
; AUTO-AIMING MAGIC BOLT (Fast HL scan, zero IX overhead!)
; ============================================================================
FIRE_AUTO_BOLT:
    LD A, (PL_X)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD (TMP_2), A           ; pl_col
    LD A, (PL_Y)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD (TMP_3), A           ; pl_row

    LD HL, EN_TBL
    LD B, HORDE_MAX
    LD D, 255               ; best tile dist
    LD E, 0                 ; found flag
.fb_l:
    LD A, (HL)
    OR A
    JR Z, .fb_skip
    INC HL
    LD C, (HL)              ; col
    LD A, (TMP_2)
    SUB C
    JR NC, .fb1
    NEG
.fb1:
    LD (TMP_0), A           ; dx
    INC HL
    LD A, (TMP_3)
    SUB (HL)                ; row
    JR NC, .fb2
    NEG
.fb2:
    PUSH HL
    LD HL, TMP_0
    ADD A, (HL)             ; Manhattan tile dist!
    POP HL
    CP D
    JR NC, .fb_adv2
    LD D, A
    LD E, 1
    LD A, (HL)              ; best row
    LD (TMP_1), A
    LD A, C                 ; best col
    LD (TMP_0), A           ; save best col safely in TMP_PTR!
    LD (TMP_PTR), A
    LD A, (HL)
    LD (TMP_PTR + 1), A
.fb_adv2:
    INC HL
    INC HL
    DJNZ .fb_l
    JR .fb_done
.fb_skip:
    INC HL
    INC HL
    INC HL
    INC HL
    DJNZ .fb_l
.fb_done:
    LD A, E
    OR A
    RET Z
    ; Launch Magic Bolt toward (TMP_PTR*8, TMP_PTR+1 * 8)!
    LD A, 1
    LD (BOLT_ACT), A
    LD A, (PL_X)
    LD (BOLT_X), A
    LD A, (PL_Y)
    LD (BOLT_Y), A
    LD A, 28
    LD (BOLT_LIFE), A
    LD A, (TMP_PTR)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, PL_X
    SUB (HL)
    CALL SIGN4_A
    LD (BOLT_VX), A
    LD A, (TMP_PTR + 1)
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, PL_Y
    SUB (HL)
    CALL SIGN4_A
    LD (BOLT_VY), A
    LD A, 1
    CALL PLAY_SFX
    RET

SIGN4_A:
    OR A
    RET Z
    BIT 7, A
    JR NZ, .s4_n
    CP 6
    LD A, 0
    RET C
    LD A, 4
    RET
.s4_n:
    NEG
    CP 6
    LD A, 0
    RET C
    LD A, -4 & $FF
    RET

; ============================================================================
; COLLECT CYAN XP GEMS (Fast HL pointer scan, zero IY!)
; ============================================================================
COLLECT_XP_GEMS:
    LD A, (PL_X)
    ADD A, 6
    SRL A
    SRL A
    SRL A
    LD D, A                 ; pl_col
    LD A, (PL_Y)
    ADD A, 6
    SRL A
    SRL A
    SRL A
    LD E, A                 ; pl_row

    LD HL, GEM_TBL
    LD B, GEM_MAX
.cg_l:
    LD A, (HL)
    OR A
    JR Z, .cg_skip
    INC HL
    LD A, (HL)              ; gem col
    SUB D
    JR NC, .cg1
    NEG
.cg1:
    CP 3
    JR NC, .cg_sk2
    INC HL
    LD A, (HL)              ; gem row
    SUB E
    JR NC, .cg2
    NEG
.cg2:
    CP 3
    JR NC, .cg_sk1
    ; Collected Cyan XP Gem!
    DEC HL
    DEC HL
    LD (HL), 0
    INC HL
    INC HL
    INC HL
    LD A, 1
    LD (BG_DIRTY), A
    PUSH HL
    PUSH DE
    PUSH BC
    LD A, 2
    CALL PLAY_SFX
    LD HL, PL_XP
    INC (HL)
    LD A, (XP_NEXT)
    CP (HL)
    JR Z, .trig_lu
    JR C, .trig_lu
    LD HL, HUD_DIRTY
    SET 1, (HL)
    POP BC
    POP DE
    POP HL
    DJNZ .cg_l
    RET
.cg_skip:
    INC HL
.cg_sk2:
    INC HL
.cg_sk1:
    INC HL
    DJNZ .cg_l
    RET

.trig_lu:
    POP BC
    POP DE
    POP HL
    XOR A
    LD (PL_XP), A
    LD HL, PL_LV
    INC (HL)
    LD A, (XP_NEXT)
    ADD A, 6
    CP 60
    JR C, .xn_s
    LD A, 50
.xn_s:
    LD (XP_NEXT), A
    LD A, 1                 ; LEVEL_UP_MENU with clear center popup!
    LD (VS_MODE), A
    LD A, 1
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 1
    LD (BG_DIRTY), A        ; Immediately draw center LEVEL UP! popup!
    LD A, 2
    CALL PLAY_SFX
    RET

; ============================================================================
; 4-SLICE STAGGERED BG HORDE AI (7 enemies/slice + Anti-Stacking Fan-Out!)
; ============================================================================
STEP_HORDE_SLICE:
    LD A, (PL_X)
    ADD A, 6
    SRL A
    SRL A
    SRL A
    LD (TMP_0), A           ; pl_col
    LD A, (PL_Y)
    ADD A, 6
    SRL A
    SRL A
    SRL A
    LD (TMP_1), A           ; pl_row

    ; Compute slice start slot = AI_SLICE * 7 (0, 7, 14, 21)
    LD A, (AI_SLICE)
    LD B, A
    INC A
    AND 3
    LD (AI_SLICE), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    SUB B                   ; A = slice * 7 (0, 7, 14, 21)
    LD (TMP_2), A           ; current slot index!

    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    LD DE, EN_TBL
    ADD HL, DE              ; HL = &EN_TBL[slice*7]

    LD A, 7
    LD (TMP_3), A           ; loop counter = 7 enemies!
.sl_loop:
    LD A, (HL)
    OR A
    JP Z, .sl_next
    PUSH HL
    INC HL
    LD B, (HL)              ; old col
    INC HL
    LD C, (HL)              ; old row
    LD D, B                 ; target col
    LD E, C                 ; target row

    ; Desired step toward player
    LD A, (TMP_0)
    CP D
    JR Z, .sl_dy
    JR C, .sl_ml
    INC D
    JR .sl_dy
.sl_ml:
    DEC D
.sl_dy:
    LD A, (TMP_1)
    CP E
    JR Z, .sl_mv
    JR C, .sl_mu
    INC E
    JR .sl_mv
.sl_mu:
    DEC E

.sl_mv:
    ; Anti-stacking check: only step if target (D, E) is unoccupied in RAM_EN_MAP!
    LD A, D
    CP B
    JR NZ, .sl_try
    LD A, E
    CP C
    JR Z, .sl_dist
.sl_try:
    PUSH BC
    PUSH DE
    LD B, D
    LD C, E
    CALL GET_MAP_HL
    LD A, (HL)
    OR A
    JR Z, .sl_do_mv
    ; Diagonal blocked -> try horizontal-only slide (D, old_row)
    POP DE
    POP BC
    PUSH BC
    PUSH DE
    LD E, C
    LD B, D
    CALL GET_MAP_HL
    LD A, (HL)
    OR A
    JR Z, .sl_do_mv
    ; Try vertical-only slide (old_col, E)
    POP DE
    POP BC
    PUSH BC
    PUSH DE
    LD D, B
    LD C, E
    CALL GET_MAP_HL
    LD A, (HL)
    OR A
    JR Z, .sl_do_mv
    ; Completely surrounded by other monsters -> stay put (fans out naturally!)
    POP DE
    POP BC
    JR .sl_dist

.sl_do_mv:
    ; HL = new map cell, stack has DE=(new_col,new_row), BC=(old_col,old_row)
    LD A, (TMP_2)
    INC A
    LD (HL), A              ; occupy new cell!
    POP DE
    POP BC
    PUSH DE
    CALL GET_MAP_HL         ; old (B, C) cell
    LD (HL), 0              ; free old cell!
    POP DE
    LD B, D
    LD C, E
    ; Update EN_TBL entry (saved on top of stack!)
    POP HL
    PUSH HL
    INC HL
    LD (HL), B
    INC HL
    LD (HL), C

.sl_dist:
    ; Compute Manhattan tile dist from (B, C) to player (TMP_0, TMP_1)
    LD A, (TMP_0)
    SUB B
    JR NC, .sd1
    NEG
.sd1:
    LD D, A
    LD A, (TMP_1)
    SUB C
    JR NC, .sd2
    NEG
.sd2:
    ADD A, D                ; A = tile dist!
    LD D, A

    ; Garlic Aura vaporizes enemies within dist <= 2!
    LD A, (LV_AURA)
    OR A
    JR Z, .sl_hit
    LD A, D
    CP 3
    JR NC, .sl_hit
    LD A, (TMP_2)
    CALL KILL_ENEMY_IDX
    JR .sl_pop

.sl_hit:
    LD A, D
    CP 2
    JR NC, .sl_pop
    LD A, (PL_HURT)
    OR A
    JR NZ, .sl_pop
    LD A, 22
    LD (PL_HURT), A
    LD A, 3
    CALL PLAY_SFX
    LD A, (PL_HP)
    SUB 8
    JR Z, .vs_die
    JR C, .vs_die
    LD (PL_HP), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    JR .sl_pop
.vs_die:
    XOR A
    LD (PL_HP), A
    LD A, 2
    LD (VS_MODE), A
    LD A, 5
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 1
    LD (BG_DIRTY), A        ; Immediately draw center GAME OVER popup!

.sl_pop:
    POP HL
.sl_next:
    LD DE, 4
    ADD HL, DE
    LD A, (TMP_2)
    INC A
    LD (TMP_2), A
    LD A, (TMP_3)
    DEC A
    LD (TMP_3), A
    JP NZ, .sl_loop
    RET

; Spawn 1 enemy along unoccupied courtyard perimeter cell!
SPAWN_HORDE_ENEMY:
    LD HL, EN_TBL
    LD D, 0                 ; slot index 0..27
.sp_f:
    LD A, (HL)
    OR A
    JR Z, .sp_do
    INC HL
    INC HL
    INC HL
    INC HL
    INC D
    LD A, D
    CP HORDE_MAX
    JR C, .sp_f
    RET
.sp_do:
    PUSH HL
    PUSH DE
    ; Pick random perimeter cell (B=col 1..30, C=row 1..14)
    CALL NEXT_RNG
    AND 3
    OR A
    JR Z, .e_top
    CP 1
    JR Z, .e_bot
    CP 2
    JR Z, .e_lft
    LD B, 30
    CALL NEXT_RNG
    AND 7
    ADD A, 3
    LD C, A
    JR .sp_chk
.e_lft:
    LD B, 1
    CALL NEXT_RNG
    AND 7
    ADD A, 3
    LD C, A
    JR .sp_chk
.e_top:
    LD C, 1
    CALL NEXT_RNG
    AND 15
    ADD A, 7
    LD B, A
    JR .sp_chk
.e_bot:
    LD C, 14
    CALL NEXT_RNG
    AND 15
    ADD A, 7
    LD B, A
.sp_chk:
    CALL GET_MAP_HL
    LD A, (HL)
    OR A
    JR Z, .sp_ok
    POP DE
    POP HL
    RET                     ; cell occupied -> skip cleanly
.sp_ok:
    POP DE
    LD A, D
    INC A
    LD (HL), A              ; mark RAM_EN_MAP!
    POP HL
    PUSH HL
    CALL NEXT_RNG
    AND 3
    ADD A, 2                ; 2=Bat, 3=Zombie, 4=Skel, 5=Reaper
    POP HL
    LD (HL), A
    INC HL
    LD (HL), B
    INC HL
    LD (HL), C
    INC HL
    LD (HL), 1
    LD HL, HORDE_CNT
    INC (HL)
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET

; ============================================================================
; EI-SIDE VDP BUFFER SCHEDULER (Builds AT MOST ONE buffer per frame!)
; ============================================================================
PREPARE_NEXT_VDP:
    ; Priority 1: BG Horde PNT rebuild (at max 30Hz during play, or immediately on popup!)
    LD A, (BG_DIRTY)
    OR A
    JR Z, .prep_hud
    LD A, (BG_READY)
    OR A
    JR NZ, .prep_hud        ; Previous frame's PNT waiting for VBlank -> do HUD instead
    LD A, (VS_MODE)
    OR A
    JR NZ, .do_bg           ; Popup opened -> render immediately!
    LD A, (V_FRAME)
    AND 1
    JR NZ, .prep_hud        ; Pace BG rebuild to even frames (30Hz), odd frames for HUD!
.do_bg:
    XOR A
    LD (BG_DIRTY), A
    CALL RENDER_HORDE_PNT
    LD A, 1
    LD (BG_READY), A
    RET

.prep_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ                  ; Previous HUD job still awaiting VBlank OTIR
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, .prep_r17
    BIT 1, (HL)
    JP NZ, .prep_r18
    BIT 2, (HL)
    JP NZ, .prep_r20l
    BIT 3, (HL)
    JP NZ, .prep_r20r
    RET

; Row 17 Dynamic Block: 32 chars (16 tiles = 128B) starting at tile 48+8 = 56!
;   "LV:01 HP:100% KILLS:0000 TM:000S"
.prep_r17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (PL_LV)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 3
    CALL FMT2_TO_DE
    LD A, (PL_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 9
    CALL FMT3_TO_DE
    LD HL, (PL_KILLS)
    LD DE, LINE_STR + 20
    CALL FMT4_TO_DE
    LD A, (TIME_SEC)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 28
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 16                ; 16 tiles = 128 bytes
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 56*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18 Dynamic Block: 32 chars (16 tiles = 128B) starting at tile 80+4 = 84!
;   "BLT:1 ORB:1 AUR:0 EN:00 XP:00/08"
.prep_r18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (LV_BOLT)
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (LV_ORBIT)
    ADD A, '0'
    LD (LINE_STR + 10), A
    LD A, (LV_AURA)
    ADD A, '0'
    LD (LINE_STR + 16), A
    LD A, (HORDE_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 21
    CALL FMT2_TO_DE
    LD A, (PL_XP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 27
    CALL FMT2_TO_DE
    LD A, (XP_NEXT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 30
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 20 Message Left Half (14 tiles = 112B, tile 112..125)
.prep_r20l:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

; Row 20 Message Right Half (14 tiles = 112B, tile 126..139)
.prep_r20r:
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

; Composite B tiles (2*B chars from HL) into RAM_HUD_PAT in EI using fast EXX (zero IX/IY!)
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

    ; Left 4px glyph ptr -> stack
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

    ; Right 4px glyph ptr -> HL
    LD A, E
    SUB 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD BC, DATA_FONT4_R
    ADD HL, BC
    POP DE                  ; DE = left glyph, HL = right glyph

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

; ============================================================================
; DIFFERENTIAL-CLEAR BG HORDE RENDERER (~4,000T vs 24,000T full LDIR!)
; ============================================================================
RENDER_HORDE_PNT:
    LD A, (BG_FULL_CLR)
    OR A
    JR Z, .diff_clr
    XOR A
    LD (BG_FULL_CLR), A
    CALL CLEAR_PLAYFIELD_WALLS
    JR .clr_ok

.diff_clr:
    ; Erase ONLY previously stamped dynamic tiles (~40 bytes instead of 512B LDIR!)
    LD A, (DRAWN_CNT)
    OR A
    JR Z, .clr_ok
    LD B, A
    LD HL, DRAWN_PTRS
.dc_l:
    LD E, (HL)
    INC HL
    LD D, (HL)
    INC HL
    XOR A
    LD (DE), A
    DJNZ .dc_l
    LD (DRAWN_CNT), A

.clr_ok:
    LD HL, DRAWN_PTRS
    LD (TMP_PTR), HL

    ; 1) Optional Garlic Aura Ring (4 cardinal tiles around player if LV_AURA > 0)
    LD A, (LV_AURA)
    OR A
    JR Z, .dr_gems
    LD A, (PL_X)
    ADD A, 6
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 6
    SRL A
    SRL A
    SRL A
    LD C, A
    PUSH BC
    DEC B
    LD A, 8
    CALL STAMP_DYN_BCA
    POP BC
    PUSH BC
    INC B
    LD A, 8
    CALL STAMP_DYN_BCA
    POP BC
    PUSH BC
    DEC C
    LD A, 8
    CALL STAMP_DYN_BCA
    POP BC
    INC C
    LD A, 8
    CALL STAMP_DYN_BCA

.dr_gems:
    ; 2) Stamp up to 16 Cyan XP Gems (tile 6) using HL scan!
    LD HL, GEM_TBL
    LD D, GEM_MAX
.dg_r:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .dg_sk
    LD B, (HL)
    INC HL
    LD C, (HL)
    INC HL
    PUSH HL
    PUSH DE
    LD A, 6
    CALL STAMP_DYN_BCA
    POP DE
    POP HL
    DEC D
    JR NZ, .dg_r
    JR .dr_en
.dg_sk:
    INC HL
    INC HL
    DEC D
    JR NZ, .dg_r

.dr_en:
    ; 3) Stamp ALL up to 28 BG Horde Enemies (tiles 2..5) using HL scan!
    LD HL, EN_TBL
    LD D, HORDE_MAX
.de_r:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .de_sk
    LD B, (HL)
    INC HL
    LD C, (HL)
    INC HL
    INC HL
    PUSH HL
    PUSH DE
    CALL STAMP_DYN_BCA
    POP DE
    POP HL
    DEC D
    JR NZ, .de_r
    JR .dr_pop
.de_sk:
    INC HL
    INC HL
    INC HL
    DEC D
    JR NZ, .de_r

.dr_pop:
    ; 4) Stamp Death Pop Spark if active!
    LD A, (POP_TMR)
    OR A
    JR Z, .dr_modal
    LD A, (POP_COL)
    LD B, A
    LD A, (POP_ROW)
    LD C, A
    LD A, 7
    CALL STAMP_DYN_BCA

.dr_modal:
    ; 5) Crystal-Clear Center Popup Box when paused on LEVEL UP or GAME OVER!
    LD A, (VS_MODE)
    OR A
    RET Z
    CP 1
    JR Z, .dm_lv
    ; GAME OVER popup (Rows 5..8, Cols 4..27)
    LD HL, POP_BAR
    LD DE, RAM_PNT + 5*32 + 4
    LD BC, 24
    LDIR
    LD HL, POP_GO1
    LD DE, RAM_PNT + 6*32 + 4
    LD BC, 24
    LDIR
    LD HL, POP_GO2
    LD DE, RAM_PNT + 7*32 + 4
    LD BC, 24
    LDIR
    LD HL, POP_BAR
    LD DE, RAM_PNT + 8*32 + 4
    LD BC, 24
    LDIR
    RET

.dm_lv:
    LD HL, POP_BAR
    LD DE, RAM_PNT + 5*32 + 4
    LD BC, 24
    LDIR
    LD HL, POP_LV1
    LD DE, RAM_PNT + 6*32 + 4
    LD BC, 24
    LDIR
    LD HL, POP_LV2
    LD DE, RAM_PNT + 7*32 + 4
    LD BC, 24
    LDIR
    LD HL, POP_BAR
    LD DE, RAM_PNT + 8*32 + 4
    LD BC, 24
    LDIR
    RET

; Stamp tile A at inner cell (B=1..30, C=1..14) AND record its RAM_PNT ptr in DRAWN_PTRS!
STAMP_DYN_BCA:
    PUSH AF
    LD A, B
    CP 1
    JR C, .sd_no
    CP 31
    JR NC, .sd_no
    LD A, C
    CP 1
    JR C, .sd_no
    CP 15
    JR NC, .sd_no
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
    LD A, H
    ADD A, $C0              ; RAM_PNT = $C000 (256B aligned!)
    LD H, A
    POP AF
    LD (HL), A

    ; Append HL to DRAWN_PTRS if DRAWN_CNT < 95
    LD A, (DRAWN_CNT)
    CP 95
    RET NC
    INC A
    LD (DRAWN_CNT), A
    EX DE, HL               ; DE = PNT address
    LD HL, (TMP_PTR)
    LD (HL), E
    INC HL
    LD (HL), D
    INC HL
    LD (TMP_PTR), HL
    RET
.sd_no:
    POP AF
    RET

; ============================================================================
; HARDWARE SPRITES (Built in EI, Blitted in 450T during VBlank!)
; ============================================================================
UPDATE_SAT:
    LD HL, RAM_SAT

    ; Sprite 0: Survivor Hunter
    LD A, (PL_Y)
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD A, (PL_HURT)
    AND 4
    LD A, 15
    JR Z, .sh_c
    LD A, 8
.sh_c:
    LD (HL), A
    INC HL

    ; Sprite 1: Orbiting Holy Blade #1 (Gold 11)
    LD A, (ORB1_Y)
    LD (HL), A
    INC HL
    LD A, (ORB1_X)
    LD (HL), A
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), 11
    INC HL

    ; Sprite 2: Orbiting Holy Blade #2 (when LV_ORBIT >= 2!)
    LD A, (LV_ORBIT)
    CP 2
    JR C, .s_bt
    LD A, (ORB2_Y)
    LD (HL), A
    INC HL
    LD A, (ORB2_X)
    LD (HL), A
    INC HL
    LD (HL), 4
    INC HL
    LD (HL), 11
    INC HL

.s_bt:
    ; Sprite 3: Auto-Aiming Magic Wand Bolt (Cyan 7)
    LD A, (BOLT_ACT)
    OR A
    JR Z, .s_end
    LD A, (BOLT_Y)
    LD (HL), A
    INC HL
    LD A, (BOLT_X)
    LD (HL), A
    INC HL
    LD (HL), 8
    INC HL
    LD (HL), 7
    INC HL
.s_end:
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
    ADD A, 29
    LD HL, V_FRAME
    XOR (HL)
    LD (RNG_SEED), A
    POP BC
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

; Minimal-BIOS Input Reader (skips Z/X/C rows during gameplay since weapons are auto!)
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
    LD (K_1), A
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
     JR NZ, .r_rst
     LD A, 1
     LD (K_R), A
.r_rst:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r_lv
    LD A, 1
    LD (K_RST), A
.r_lv:
    LD A, (VS_MODE)
    CP 1
    JR NZ, .joy
    ; Only poll Z/X/C rows while Level-Up popup is open!
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_1), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_2), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .joy
    LD A, 1
    LD (K_3), A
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
    CP 2
    JR Z, .s_xp
    CP 4
    JR Z, .s_kl
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $48
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_xp:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $22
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
.s_kl:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 16
    SUB C
    LD E, A
    LD A, 6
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

; 16-entry Circular Orbit Table (radius = 22px!)
ORB_COS:        DB 22, 20, 16, 8, 0, -8&$FF, -16&$FF, -20&$FF, -22&$FF, -20&$FF, -16&$FF, -8&$FF, 0, 8, 16, 20
ORB_SIN:        DB 0, 8, 16, 20, 22, 20, 16, 8, 0, -8&$FF, -16&$FF, -20&$FF, -22&$FF, -20&$FF, -16&$FF, -8&$FF

; Center Modal Popup Banners (24 tiles wide, centered at Cols 4..27, Rows 5..8!)
POP_BAR:        DB {pop_bar}
POP_LV1:        DB {pop_lv1}
POP_LV2:        DB {pop_lv2}
POP_GO1:        DB {pop_go1}
POP_GO2:        DB {pop_go2}

; Static HUD Headers (drawn ONCE at boot!) + 32-char Dynamic Blocks!
STR_R17_STATIC: DB "HORDE SURVIVOR  LV:01 HP:100% KILLS:0000 TM:000S        ", 0
STR_R18_STATIC: DB "BUILD : BLT:1 ORB:1 AUR:0 EN:00 XP:00/12                ", 0
TPL_R17_DYN:    DB "LV:01 HP:100% KILLS:0000 TM:000S", 0
TPL_R18_DYN:    DB "BLT:1 ORB:1 AUR:0 EN:00 XP:00/12", 0
STR_CTRL:       DB "ARROWS:DODGE & COLLECT XP GEMS! LV-UP:[Z/X/C] [R]:NEW   ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5
M_0:            DB "AUTO-WEAPONS ACTIVE!! COLLECT CYAN XP GEMS TO EVOLVE!   ", 0
M_1:            DB "LEVEL UP!! PICK: [Z]BOLT+  [X]DUAL ORBIT  [C]AURA+HEAL! ", 0
M_2:            DB "UPGRADED MAGIC BOLT!! FASTER AUTO-AIMING BARRAGE!       ", 0
M_3:            DB "UPGRADED HOLY ORBIT!! DUAL SPINNING BLADES UNLOCKED!    ", 0
M_4:            DB "UPGRADED GARLIC AURA + HEALED +25 HP!! HORDE MELTS!     ", 0
M_5:            DB "OVERWHELMED BY THE HORDE!! PRESS [R] TO SURVIVE AGAIN!  ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave7_assets/vs_pgt.bin"
DATA_PCT:
    INCBIN "build/wave7_assets/vs_pct.bin"
DATA_PGT2:
    INCBIN "build/wave7_assets/vs_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave7_assets/vs_pct2.bin"
DATA_SGT:
    INCBIN "build/wave7_assets/vs_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave7_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave7_assets/font4x8_r.bin"
"""


def build_vampsurv():
    src = make_vampsurv_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_vampsurv.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_vampsurv.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_vampsurv.rom (ZERO-LAG 60FPS REV 2): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_vampsurv()
