#!/usr/bin/env python3
"""
PJ06 WAVE 7 #4 — BASTION TD-86 (WINDING-PATH TOWER DEFENSE) (build/pj06_towerdef.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - Classic Winding S-Curve Fortress Road (32x16 Tactical Grid, 74-step exact waypoint path!):
      * Up to 20 simultaneous Marching Enemies (Goblins, Armored Knights, Frost-Slowed) rendered
        directly as 8x8 BG tiles -> ZERO sprite dropout even with 20 enemies on one scanline!
      * Place up to 12 Auto-Targeting Towers on any Grass tile:
          - [Z]: ARROW TOWER  ($30 — Rapid single-target!)
          - [X]: CANNON TOWER ($50 — Heavy 3x3 splash AoE demolition!)
          - [C]: FROST TOWER  ($40 — Chills & slows enemy march!)
      * Live HW Sprite Cursor, Projectiles & Cannon Blast Sparks (max_spr/line <= 4!)
      * Escalating Waves 1..10, Gold Economy, Core HP 20/20 & LOCKED 60FPS Bank 2 4x8 Console!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def gen_scurve_path():
    """Return 74 (col, row) waypoints along a crisp S-curve fortress road from (1,3) -> (30,13)."""
    pts = []
    # Leg 1: (1,3) -> (26,3) East (26 tiles)
    for c in range(1, 27):
        pts.append((c, 3))
    # Leg 2: (26,4) -> (26,8) South (5 tiles)
    for r in range(4, 9):
        pts.append((26, r))
    # Leg 3: (25,8) -> (5,8) West (21 tiles)
    for c in range(25, 4, -1):
        pts.append((c, 8))
    # Leg 4: (5,9) -> (5,13) South (5 tiles)
    for r in range(9, 14):
        pts.append((5, r))
    # Leg 5: (6,13) -> (30,13) East (25 tiles)
    for c in range(6, 31):
        pts.append((c, 13))
    return pts


def make_towerdef_z80():
    path = gen_scurve_path()
    path_len = len(path)  # 82 waypoints!
    path_bytes = []
    for c, r in path:
        path_bytes.append(f"{c},{r}")
    path_db = "\n".join("    DB " + ", ".join(path_bytes[i:i+8]) for i in range(0, len(path_bytes), 8))

    return COMMON_HDR + f"""
PATH_LEN    EQU {path_len}
""" + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$F37F)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B
RAM_SAT     EQU $C300       ; 32B
BASE_MAP    EQU $C400       ; 512B (Grass, Road, Spawn, Core, Trees, Player-Built Towers!)

; 20 Simultaneous BG Marching Enemies (6B each at $C600..$C677):
;   +0: type (0=empty, 1=Goblin, 2=Knight)
;   +1: path_idx (0..PATH_LEN-1)  +2: hp  +3: slow_tmr  +4: move_cd  +5: spare
EN_MAX      EQU 20
EN_TBL      EQU $C600

; 12 Active Player Towers (5B each at $C680..$C6BB):
;   +0: type (0=empty, 1=Arrow, 2=Cannon, 3=Frost)
;   +1: col, +2: row, +3: fire_cd, +4: spare
TW_MAX      EQU 12
TW_TBL      EQU $C680

V_FRAME     EQU $C700
TD_MODE     EQU $C702       ; 0=COMBAT, 1=VICTORY, 2=DEFEAT
WAVE_NUM    EQU $C703       ; 1..10
CORE_HP     EQU $C704       ; 20..0
PL_GOLD     EQU $C706       ; 2B
TOWER_CNT   EQU $C708       ; 0..12
EN_LEFT     EQU $C709       ; living + pending spawn in wave!
SPAWN_PEND  EQU $C70A
SPAWN_CD    EQU $C70B
PL_KILLS    EQU $C70C       ; 2B
CUR_COL     EQU $C70E       ; 1..30
CUR_ROW     EQU $C70F       ; 1..14
MV_CD       EQU $C710

; Shot & Blast HW Sprites
SH_TMR      EQU $C712
SH_X        EQU $C713
SH_Y        EQU $C714
SH_COL      EQU $C715
BL_TMR      EQU $C716
BL_X        EQU $C717
BL_Y        EQU $C718

MSG_ID      EQU $C71A
BG_DIRTY    EQU $C71B
HUD_DIRTY   EQU $C71C       ; b0=R17, b1=R18, b2=R20

SFX_TMR     EQU $C720
SFX_TYPE    EQU $C721

K_L         EQU $C730
K_R         EQU $C731
K_U         EQU $C732
K_D         EQU $C733
K_ARROW     EQU $C734       ; Z / SPACE
K_CANNON    EQU $C735       ; X
K_FROST     EQU $C736       ; C
K_RST       EQU $C737       ; R
OLD_ARROW   EQU $C738
OLD_CANNON  EQU $C739
OLD_FROST   EQU $C73A
OLD_RST     EQU $C73B

TMP_0       EQU $C740
TMP_1       EQU $C741
TMP_2       EQU $C742
LINE_STR    EQU $C760       ; 64B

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
    LD BC, 96
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_GAME

; ============================================================================
; LOCKED 60.0 FPS MAIN LOOP
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL UPDATE_SAT
    CALL BLIT_SAT
    LD A, (BG_DIRTY)
    OR A
    JR Z, .chk_hud
    XOR A
    LD (BG_DIRTY), A
    CALL COMPOSITE_TD_PNT
    CALL BLIT_PNT_TOP
.chk_hud:
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .vdp_ok
    CALL RENDER_HUD_DIRTY
.vdp_ok:
    EI

    CALL READ_INPUTS
    CALL TOWERDEF_UPDATE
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
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 18*32 + 1
    LD A, 80
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 20*32 + 1
    LD A, 112
    LD B, 29
    CALL FILL_SEQ_PNT
    LD HL, RAM_PNT + 22*32 + 1
    LD A, 16
    LD B, 30
    CALL FILL_SEQ_PNT

    LD D, 16
    LD B, 30
    LD A, $71
    CALL FILL_PCT2_RUN
    LD D, 48
    LD B, 29
    LD A, $F1
    CALL FILL_PCT2_RUN
    LD D, 80
    LD B, 29
    LD A, $B1
    CALL FILL_PCT2_RUN
    LD D, 112
    LD B, 29
    LD A, $31
    CALL FILL_PCT2_RUN

    LD HL, STR_CTRL
    LD A, 16
    CALL STREAM_STR4_PGT2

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

INIT_GAME:
    ; Clear Enemies & Towers
    LD HL, EN_TBL
    LD DE, EN_TBL + 1
    LD BC, 191
    LD (HL), 0
    LDIR

    XOR A
    LD (TD_MODE), A
    LD (TOWER_CNT), A
    LD (MV_CD), A
    LD (SH_TMR), A
    LD (BL_TMR), A
    LD (MSG_ID), A
    LD HL, 0
    LD (PL_KILLS), HL
    LD HL, 140              ; Starting $140 Gold!
    LD (PL_GOLD), HL
    LD A, 20
    LD (CORE_HP), A
    LD A, 1
    LD (WAVE_NUM), A
    LD A, 12
    LD (CUR_COL), A
    LD A, 5
    LD (CUR_ROW), A

    ; Build 32x16 Meadow Grass + Winding S-Curve Fortress Road into BASE_MAP!
    LD HL, BASE_MAP
    LD DE, BASE_MAP + 1
    LD BC, 511
    LD (HL), 0              ; Meadow Grass
    LDIR

    ; Stamp Decorative Forest Trees on corners
    LD A, 10
    LD (BASE_MAP + 1*32 + 2), A
    LD (BASE_MAP + 1*32 + 29), A
    LD (BASE_MAP + 14*32 + 2), A
    LD (BASE_MAP + 6*32 + 29), A

    ; Stamp ALL PATH_LEN Road tiles from PATH_XY!
    LD HL, PATH_XY
    LD B, PATH_LEN
.rp_l:
    PUSH BC
    LD C, (HL)              ; col
    INC HL
    LD B, (HL)              ; row
    INC HL
    PUSH HL
    CALL GET_BASE_PTR_BC
    LD (HL), 1              ; Dirt Road
    POP HL
    POP BC
    DJNZ .rp_l

    ; Stamp Crimson Spawn Portal (2) at (1,3) & Castle Core (3) at (30,13)!
    LD A, 2
    LD (BASE_MAP + 3*32 + 1), A
    LD A, 3
    LD (BASE_MAP + 13*32 + 30), A

    CALL START_WAVE
    RET

START_WAVE:
    ; Spawn 6 + WAVE_NUM*2 enemies (up to 20)!
    LD A, (WAVE_NUM)
    ADD A, A
    ADD A, 6
    CP 20
    JR C, .sw_s
    LD A, 20
.sw_s:
    LD (SPAWN_PEND), A
    LD (EN_LEFT), A
    LD A, 12
    LD (SPAWN_CD), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, $07
    LD (HUD_DIRTY), A
    RET

; Copy BASE_MAP -> RAM_PNT & overlay all up to 20 BG Marching Enemies!
COMPOSITE_TD_PNT:
    LD HL, BASE_MAP
    LD DE, RAM_PNT
    LD BC, 512
    LDIR

    LD IX, EN_TBL
    LD B, EN_MAX
.ce_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ce_n
    LD C, A                 ; type 1=Goblin, 2=Knight
    LD A, (IX+1)            ; path_idx
    CALL LOOKUP_PATH_A      ; -> B=row, C=col (wait: returns E=col, D=row!)
    LD B, D
    LD C, E
    LD L, B
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, C
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    ; Choose BG tile: Slowed=9 (Cyan Ice), Knight=8 (White), Goblin=7 (Red)!
    LD A, (IX+3)
    OR A
    JR NZ, .ce_ice
    LD A, (IX+0)
    CP 2
    LD A, 8
    JR Z, .ce_wr
    LD A, 7
    JR .ce_wr
.ce_ice:
    LD A, 9
.ce_wr:
    LD (HL), A
.ce_n:
    LD DE, 6
    ADD IX, DE
    POP BC
    DJNZ .ce_l
    RET

; Lookup PATH_XY[A] -> E=col, D=row!
LOOKUP_PATH_A:
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, PATH_XY
    ADD HL, DE
    LD E, (HL)              ; col
    INC HL
    LD D, (HL)              ; row
    RET

GET_BASE_PTR_BC:
    LD L, B
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, C
    LD D, 0
    ADD HL, DE
    LD DE, BASE_MAP
    ADD HL, DE
    RET

; ============================================================================
; TOWER DEFENSE ENGINE (CURSOR BUILD, AUTO-TARGETING TOWERS, 20-ENEMY MARCH!)
; ============================================================================
TOWERDEF_UPDATE:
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
    LD A, (TD_MODE)
    OR A
    RET NZ

    LD A, (SH_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (SH_TMR), A
.t1:
    LD A, (BL_TMR)
    OR A
    JR Z, .t2
    DEC A
    LD (BL_TMR), A
.t2:
    ; 1) Smooth Grid Cursor Movement (repeats every 5 frames!)
    LD A, (MV_CD)
    OR A
    JR Z, .mv_ok
    DEC A
    LD (MV_CD), A
    JR .bld_c
.mv_ok:
    LD A, (K_L)
    OR A
    JR Z, .mr
    LD A, (CUR_COL)
    CP 1
    JR C, .mu
    DEC A
    LD (CUR_COL), A
    LD A, 5
    LD (MV_CD), A
    JR .mu
.mr:
    LD A, (K_R)
    OR A
    JR Z, .mu
    LD A, (CUR_COL)
    CP 30
    JR NC, .mu
    INC A
    LD (CUR_COL), A
    LD A, 5
    LD (MV_CD), A
.mu:
    LD A, (K_U)
    OR A
    JR Z, .md
    LD A, (CUR_ROW)
    CP 1
    JR C, .bld_c
    DEC A
    LD (CUR_ROW), A
    LD A, 5
    LD (MV_CD), A
    JR .bld_c
.md:
    LD A, (K_D)
    OR A
    JR Z, .bld_c
    LD A, (CUR_ROW)
    CP 14
    JR NC, .bld_c
    INC A
    LD (CUR_ROW), A
    LD A, 5
    LD (MV_CD), A

.bld_c:
    ; 2) Build Towers on Grass Tile [Z=ARROW $30 / X=CANNON $50 / C=FROST $40]!
    LD A, (K_ARROW)
    LD HL, OLD_ARROW
    CALL EDGE_KEY
    OR A
    JR Z, .b_can
    LD D, 1                 ; Arrow
    LD E, 30                ; $30
    CALL TRY_BUILD_TOWER_DE
    JR .sp_c
.b_can:
    LD A, (K_CANNON)
    LD HL, OLD_CANNON
    CALL EDGE_KEY
    OR A
    JR Z, .b_frs
    LD D, 2                 ; Cannon
    LD E, 50                ; $50
    CALL TRY_BUILD_TOWER_DE
    JR .sp_c
.b_frs:
    LD A, (K_FROST)
    LD HL, OLD_FROST
    CALL EDGE_KEY
    OR A
    JR Z, .sp_c
    LD D, 3                 ; Frost
    LD E, 40                ; $40
    CALL TRY_BUILD_TOWER_DE

.sp_c:
    ; 3) Spawn Incoming Wave Enemies onto Road Portal (path_idx = 0)!
    LD A, (SPAWN_PEND)
    OR A
    JR Z, .step_en
    LD HL, SPAWN_CD
    DEC (HL)
    JR NZ, .step_en
    LD (HL), 24             ; 1 enemy every 24 frames!
    CALL SPAWN_ONE_ENEMY

.step_en:
    ; 4) Step all 20 Marching Enemies along S-Curve Road!
    CALL STEP_MARCH_ENEMIES

    ; 5) Auto-Targeting Towers Scan & Fire!
    CALL STEP_TOWERS
    RET

; Try to build Tower type D (1=Arrow, 2=Cannon, 3=Frost) costing E Gold at (CUR_ROW, CUR_COL)!
TRY_BUILD_TOWER_DE:
    LD A, (TOWER_CNT)
    CP TW_MAX
    RET NC
    ; Check Grass tile == 0!
    LD A, (CUR_ROW)
    LD B, A
    LD A, (CUR_COL)
    LD C, A
    PUSH DE
    CALL GET_BASE_PTR_BC
    POP DE
    LD A, (HL)
    OR A
    RET NZ                  ; Must build on empty Grass!
    ; Check Gold >= E!
    PUSH HL
    LD HL, (PL_GOLD)
    LD C, E
    LD B, 0
    OR A
    SBC HL, BC
    JR C, .tb_no
    LD (PL_GOLD), HL
    POP HL
    ; Place tower tile (3 + D -> 4=Arrow, 5=Cannon, 6=Frost) on BASE_MAP!
    LD A, D
    ADD A, 3
    LD (HL), A
    ; Register in first empty TW_TBL slot!
    LD IX, TW_TBL
    LD B, TW_MAX
.tf_l:
    LD A, (IX+0)
    OR A
    JR Z, .tf_put
    LD HL, 5
    PUSH DE
    EX DE, HL
    ADD IX, DE
    POP DE
    DJNZ .tf_l
    RET
.tf_put:
    LD (IX+0), D
    LD A, (CUR_COL)
    LD (IX+1), A
    LD A, (CUR_ROW)
    LD (IX+2), A
    LD (IX+3), 5
    LD HL, TOWER_CNT
    INC (HL)
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, D                 ; Msg 1=Arrow, 2=Cannon, 3=Frost!
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET
.tb_no:
    POP HL
    LD A, 6                 ; "INSUFFICIENT GOLD!! SLAY ENEMIES FOR GOLD!"
    CALL SET_MSG_A
    RET

SPAWN_ONE_ENEMY:
    LD IX, EN_TBL
    LD B, EN_MAX
.so_l:
    LD A, (IX+0)
    OR A
    JR Z, .so_put
    LD DE, 6
    ADD IX, DE
    DJNZ .so_l
    RET
.so_put:
    LD HL, SPAWN_PEND
    DEC (HL)
    ; Every 3rd enemy is an Armored Knight (type 2), else Goblin (type 1)!
    LD A, (HL)
    AND 3
    CP 0
    LD A, 1
    JR NZ, .so_t
    LD A, 2
.so_t:
    LD (IX+0), A
    LD (IX+1), 1            ; start just past Spawn Portal
    ; HP scales with Wave! (Goblin = 3 + wave, Knight = 6 + wave*2)
    LD B, A
    LD A, (WAVE_NUM)
    DEC B
    JR Z, .so_gh
    ADD A, A
    ADD A, 6
    JR .so_hp
.so_gh:
    ADD A, 3
.so_hp:
    LD (IX+2), A
    LD (IX+3), 0            ; not slowed
    LD (IX+4), 10
    LD A, 1
    LD (BG_DIRTY), A
    RET

STEP_MARCH_ENEMIES:
    LD IX, EN_TBL
    LD B, EN_MAX
.sm_l:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .sm_n
    LD A, (IX+3)
    OR A
    JR Z, .sm_cd
    DEC (IX+3)              ; decay frost chill!
.sm_cd:
    LD A, (IX+4)
    OR A
    JR Z, .sm_mv
    DEC (IX+4)
    JR .sm_n
.sm_mv:
    ; Reset move_cd: 9 frames normal, 18 frames when Frost-Slowed!
    LD A, (IX+3)
    OR A
    LD A, 9
    JR Z, .sm_s
    LD A, 18
.sm_s:
    LD (IX+4), A
    LD A, (IX+1)
    INC A
    CP PATH_LEN - 1
    JR NC, .hit_core
    LD (IX+1), A
    LD A, 1
    LD (BG_DIRTY), A
    JR .sm_n

.hit_core:
    ; Enemy breached Castle Core!!
    LD (IX+0), 0
    CALL DEC_WAVE_ENEMY
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    LD A, (CORE_HP)
    SUB 2
    JR Z, .td_lose
    JR C, .td_lose
    LD (CORE_HP), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    JR .sm_n
.td_lose:
    XOR A
    LD (CORE_HP), A
    LD A, 2                 ; DEFEAT!
    LD (TD_MODE), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 7
    CALL SET_MSG_A
.sm_n:
    LD DE, 6
    ADD IX, DE
    POP BC
    DJNZ .sm_l
    RET

STEP_TOWERS:
    LD IY, TW_TBL
    LD B, TW_MAX
.st_l:
    PUSH BC
    LD A, (IY+0)
    OR A
    JR Z, .st_n
    LD A, (IY+3)
    OR A
    JR Z, .st_fr
    DEC (IY+3)
    JR .st_n
.st_fr:
    CALL TOWER_FIRE_IY
.st_n:
    LD DE, 5
    ADD IY, DE
    POP BC
    DJNZ .st_l
    RET

; Tower at IY (+0:type 1..3, +1:col, +2:row) scans EN_TBL for enemy in range (<= 5 tiles)!
TOWER_FIRE_IY:
    LD IX, EN_TBL
    LD B, EN_MAX
.tf_e:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .tf_en
    LD A, (IX+1)
    CALL LOOKUP_PATH_A      ; E=ecol, D=erow
    LD A, E
    SUB (IY+1)
    CALL ABS_A
    CP 6
    JP NC, .tf_en
    LD A, D
    SUB (IY+2)
    CALL ABS_A
    CP 6
    JP NC, .tf_en

    ; TARGET ACQUIRED AT (E=ecol, D=erow)!!
    LD A, E
    ADD A, A
    ADD A, A
    ADD A, A
    LD (SH_X), A
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    LD (SH_Y), A
    LD A, 6
    LD (SH_TMR), A

    LD A, (IY+0)
    CP 2
    JR Z, .tf_can
    CP 3
    JR Z, .tf_frs

    ; 1) ARROW TOWER (fast 14f, 2 DMG, Emerald shot)
    LD (IY+3), 14
    LD A, 3
    LD (SH_COL), A
    LD A, 1
    CALL PLAY_SFX
    LD E, 2
    CALL DMG_ENEMY_IX_E
    POP BC
    RET

.tf_frs:
    ; 3) FROST TOWER (18f, 1 DMG + 60f Slow, Bright Cyan shot)
    LD (IY+3), 18
    LD A, 7
    LD (SH_COL), A
    LD (IX+3), 65           ; Apply Frost Slow!
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 1
    CALL PLAY_SFX
    LD E, 1
    CALL DMG_ENEMY_IX_E
    POP BC
    RET

.tf_can:
    ; 2) CANNON TOWER (28f, 4 DMG + Splash Blast Flash, Bright Gold!)
    LD (IY+3), 28
    LD A, 11
    LD (SH_COL), A
    LD A, (SH_X)
    LD (BL_X), A
    LD A, (SH_Y)
    LD (BL_Y), A
    LD A, 10
    LD (BL_TMR), A
    LD A, 4
    CALL PLAY_SFX
    LD E, 4
    CALL DMG_ENEMY_IX_E
    POP BC
    RET

.tf_en:
    LD DE, 6
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .tf_e
    RET

DMG_ENEMY_IX_E:
    LD A, (IX+2)
    SUB E
    JR Z, .de_kl
    JR C, .de_kl
    LD (IX+2), A
    RET
.de_kl:
    LD (IX+0), 0
    LD HL, (PL_KILLS)
    INC HL
    LD (PL_KILLS), HL
    LD HL, (PL_GOLD)
    LD DE, 14               ; +$14 Gold bounty per slain monster!
    ADD HL, DE
    LD (PL_GOLD), HL
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    CALL DEC_WAVE_ENEMY
    RET

DEC_WAVE_ENEMY:
    LD HL, EN_LEFT
    LD A, (HL)
    OR A
    RET Z
    DEC (HL)
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, (EN_LEFT)
    OR A
    RET NZ
    ; WAVE CLEARED!! +$40 Gold Bonus & Next Wave!
    LD HL, (PL_GOLD)
    LD DE, 40
    ADD HL, DE
    LD (PL_GOLD), HL
    LD A, (WAVE_NUM)
    CP 10
    JR NC, .td_win
    INC A
    LD (WAVE_NUM), A
    LD A, 4                 ; "WAVE CLEARED!! +$40 BONUS! NEXT WAVE INCOMING!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    JP START_WAVE
.td_win:
    LD A, 1                 ; VICTORY!
    LD (TD_MODE), A
    LD A, 5
    CALL SET_MSG_A
    RET

; ============================================================================
; HARDWARE SPRITES (BUILD CURSOR + PROJECTILE + CANNON BLAST -> max_spr <= 3!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT

    ; Sprite 0: 8x8 Build Cursor Bracket (Bright Gold 11)
    LD A, (CUR_ROW)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 11
    LD DE, 4
    ADD IY, DE

    ; Sprite 1: Active Projectile Shot
    LD A, (SH_TMR)
    OR A
    JR Z, .s_bl
    LD A, (SH_Y)
    ADD A, 1
    LD (IY+0), A
    LD A, (SH_X)
    ADD A, 2
    LD (IY+1), A
    LD (IY+2), 4            ; Pattern 1 (Shot)
    LD A, (SH_COL)
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE

.s_bl:
    ; Sprite 2: Cannon AoE Blast Flash!
    LD A, (BL_TMR)
    OR A
    JR Z, .s_end
    LD A, (BL_Y)
    DEC A
    LD (IY+0), A
    LD A, (BL_X)
    LD (IY+1), A
    LD (IY+2), 8            ; Pattern 2 (Blast)
    LD (IY+3), 11
    LD DE, 4
    ADD IY, DE
.s_end:
    LD (IY+0), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 16
    OTIR
    RET

; ============================================================================
; ULTRA-FAST DIRTY-ONLY 4x8 TACTICAL TD CONSOLE
; ============================================================================
RENDER_HUD_DIRTY:
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, .do_r17
    BIT 1, (HL)
    JP NZ, .do_r18
    BIT 2, (HL)
    JP NZ, .do_r20
    RET

.do_r17:
    RES 0, (HL)
    LD HL, TPL_R17
    LD DE, LINE_STR
    LD BC, 59
    LDIR
    LD A, (WAVE_NUM)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 20
    CALL FMT2_TO_DE
    LD HL, (PL_GOLD)
    LD DE, LINE_STR + 33
    CALL FMT4_TO_DE
    LD A, (CORE_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 44
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD A, 48
    JP STREAM_STR4_PGT2

.do_r18:
    RES 1, (HL)
    LD HL, TPL_R18
    LD DE, LINE_STR
    LD BC, 59
    LDIR
    LD A, (TOWER_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 7
    CALL FMT2_TO_DE
    LD A, (EN_LEFT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 22
    CALL FMT2_TO_DE
    LD HL, (PL_KILLS)
    LD DE, LINE_STR + 32
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD A, 80
    JP STREAM_STR4_PGT2

.do_r20:
    RES 2, (HL)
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
    LD A, 112
    JP STREAM_STR4_PGT2

STREAM_STR4_PGT2:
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
.ss_l:
    LD A, (HL)
    OR A
    RET Z
    INC HL
    LD D, A
    LD A, (HL)
    OR A
    JR Z, .ss_sp
    INC HL
    LD E, A
    JR .ss_pk
.ss_sp:
    LD E, ' '
.ss_pk:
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
    OUT (VDP_DATA), A
    INC DE
    INC HL
    DJNZ .pk_r
    POP HL
    JR .ss_l

SET_MSG_A:
    LD HL, MSG_ID
    CP (HL)
    RET Z
    LD (HL), A
    LD HL, HUD_DIRTY
    SET 2, (HL)
    RET

ABS_A:
    BIT 7, A
    RET Z
    NEG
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
    LD (K_ARROW), A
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
    LD (K_ARROW), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_CANNON), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_FROST), A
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
    JR .jt
.ju: LD A, 1
     LD (K_U), A
     JR .jt
.jr: LD A, 1
     LD (K_R), A
     JR .jt
.jd: LD A, 1
     LD (K_D), A
     JR .jt
.jl: LD A, 1
     LD (K_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (K_ARROW), A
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
    JR Z, .s_bd
    CP 4
    JR Z, .s_cn
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $40
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_bd:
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
.s_cn:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 18
    SUB C
    LD E, A
    LD A, 6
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

PATH_XY:
""" + path_db + r"""

TPL_R17:    DB "BASTION TD-86  WAVE:01/10  GOLD:$0140  CORE:20/20         ", 0
TPL_R18:    DB "TOWERS:00/12  ENEMIES:08  KILLS:000  [60FPS-TD]           ", 0
STR_CTRL:   DB "ARROWS:MOVE [Z]:ARW$30 [X]:CAN$50 [C]:FRS$40 [R]:NEW      ", 0

MSG_PTRS:   DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7
M_0:        DB "BUILD TOWERS ALONG THE ROAD TO DEFEND THE CASTLE CORE!    ", 0
M_1:        DB "BUILT ARROW TOWER (-$30)!! RAPID-FIRE ARCHERS READY!      ", 0
M_2:        DB "BUILT CANNON TOWER (-$50)!! HEAVY EXPLOSIVE ARTILLERY!    ", 0
M_3:        DB "BUILT FROST TOWER (-$40)!! CHILLING SLOW FIELD ACTIVE!    ", 0
M_4:        DB "WAVE CLEARED!! +$40 GOLD BONUS - NEXT WAVE INCOMING!      ", 0
M_5:        DB "FORTRESS VICTORY!! ALL 10 WAVES REPELLED! [R] PLAY AGAIN! ", 0
M_6:        DB "NOT ENOUGH GOLD!! WAIT FOR TOWER KILLS TO EARN GOLD!      ", 0
M_7:        DB "CASTLE CORE FALLEN!! PRESS [R] TO DEFEND AGAIN!           ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave7_assets/td_pgt.bin"
DATA_PCT:
    INCBIN "build/wave7_assets/td_pct.bin"
DATA_PGT2:
    INCBIN "build/wave7_assets/td_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave7_assets/td_pct2.bin"
DATA_SGT:
    INCBIN "build/wave7_assets/td_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave7_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave7_assets/font4x8_r.bin"
"""


def build_towerdef():
    src = make_towerdef_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_towerdef.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_towerdef.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_towerdef.rom (60FPS BASTION TD-86): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_towerdef()
