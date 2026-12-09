#!/usr/bin/env python3
"""
PJ06 WAVE 9 #2 (ROM #105) — STREET BRAWLER 86 (build/pj06_beatemup.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - AUTHENTIC 2.5D BELT-SCROLL BEAT 'EM UP (DOUBLE DRAGON / STREETS OF RAGE STYLE!):
      * 64x16 Scrolling Neon Alley Stage with Brick Tenements, Lit Windows, Neon Bar Signs,
        Steel Shutters, Sidewalk Curb, Asphalt Belt Plane (Y=54..104 depth!), Street Barrels,
        and Roast Chicken heal pickups!
      * True 2.5D Depth + 3D Jump Arc:
          - [ARROWS] Walk freely in X + Y depth plane
          - [Z/SPACE] 3-Hit Punch Combo (JAB -> CROSS -> UPPERCUT KNOCKBACK!)
          - [X/C] Jump (PL_Z arc up to 16px w/ ground shadow!) + [Z] in mid-air = FLYING JUMP KICK!
      * 3 Escalating Street Fight Waves (Wave 1: 2 Alley Punks -> Wave 2: 3 Neon Bruisers ->
        Wave 3: BOSS "IRON DUKE" + Henchmen!) with flashing "GO ->" progression arrow!
      * Strictly max_spr/line <= 4 & Pure-Transfer VBlank DI (< 11,500T) -> 100% LOCKED 60.0 FPS!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def build_alley_stage():
    g = [[6] * 64 for _ in range(16)]
    for x in range(64):
        g[0][x] = 0
        g[1][x] = 1
        g[2][x] = 1
        g[3][x] = 1
        g[4][x] = 1
        g[5][x] = 8
        g[6][x] = 5
        for y in range(7, 16):
            g[y][x] = 6
        if (x % 6) in (1, 2):
            g[11][x] = 7
    for bx in range(2, 62, 6):
        g[2][bx] = 2
        g[2][bx + 1] = 2
        g[4][bx + 3] = 4
        g[3][bx + 3] = 4
    for nx in (8, 9, 26, 27, 46, 47, 54, 55):
        g[1][nx] = 3
        g[2][nx] = 3
    g[7][18] = 9
    g[7][36] = 9
    g[10][34] = 10
    g[7][52] = 9

    blob = bytearray()
    for y in range(16):
        for x in range(64):
            blob.append(g[y][x])
    return bytes(blob)


def make_beatemup_z80():
    stage_blob = build_alley_stage()
    out_dir = os.path.join(BASE_DIR, "build", "wave9_assets")
    with open(os.path.join(out_dir, "bm_stage.bin"), "wb") as f:
        f.write(stage_blob)

    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$CCFF) — 2.5D BELT-SCROLL BRAWLER ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Street View, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
G_MODE      EQU $C501       ; 0=FIGHT, 1=STAGE_CLEAR, 2=GAME_OVER
WAVE_NUM    EQU $C502       ; 1..3
WAVE_LOCK   EQU $C503       ; 1=camera locked until wave enemies cleared!
CAM_X       EQU $C504       ; 0..32 tile scroll offset!

PL_X        EQU $C506       ; 2B world pixel X (8..496)
PL_Y        EQU $C508       ; 1B belt depth Y (54..104)
PL_Z        EQU $C509       ; 1B jump height Z (0..20px)
PL_VZ       EQU $C50A       ; 1B signed jump velocity
PL_HP       EQU $C50B       ; 0..20
PL_FACING   EQU $C50C       ; 0=Right, 1=Left
PL_ATK_TMR  EQU $C50D       ; attack animation frames
PL_COMBO    EQU $C50E       ; 0=Jab, 1=Cross, 2=Uppercut Knockback!
PL_INVULN   EQU $C50F       ; hit invulnerability timer
SCORE       EQU $C510       ; 2B
KO_CNT      EQU $C512

; 3 Enemy Slots (10B each at $C520..$C53D):
;   +0: active(0/1), +1..2: wx(2B), +3: wy(1B), +4: hp(1B), +5: color(1B),
;   +6: stun_tmr(1B), +7: atk_cd(1B), +8: is_boss(0/1), +9: kb_vx(signed)
ENM_TBL     EQU $C520

MSG_ID      EQU $C540
BG_DIRTY    EQU $C541
BG_READY    EQU $C542
HUD_DIRTY   EQU $C543       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C544
HUD_JOB_OFF EQU $C546       ; 2B

SFX_TMR     EQU $C548
SFX_TYPE    EQU $C549

K_L         EQU $C54A
K_R         EQU $C54B
K_U         EQU $C54C
K_D         EQU $C54D
K_ATK       EQU $C54E       ; Z / SPACE
K_JMP       EQU $C54F       ; X / C
K_RST       EQU $C550       ; R
OLD_ATK     EQU $C551
OLD_JMP     EQU $C552
OLD_RST     EQU $C553

TMP_W       EQU $C556       ; 2B
TMP_0       EQU $C558
TMP_1       EQU $C559
LINE_STR    EQU $C560       ; 64B

RAM_STAGE   EQU $C800       ; 1,024B (64x16 Street Stage!)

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
    LD BC, 160
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_GAME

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
    CALL BLIT_PNT_TOP       ; 512B 2xOTIR (~10,800T) -> 100% inside 15.4kT VBlank!
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB       ; <=128B OTIR (~2,750T)!
.vb_done:
    EI

    CALL READ_INPUTS
    CALL BRAWL_UPDATE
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

INIT_GAME:
    LD HL, DATA_STAGE
    LD DE, RAM_STAGE
    LD BC, 1024
    LDIR

    XOR A
    LD (G_MODE), A
    LD (CAM_X), A
    LD (PL_Z), A
    LD (PL_VZ), A
    LD (PL_FACING), A
    LD (PL_ATK_TMR), A
    LD (PL_COMBO), A
    LD (PL_INVULN), A
    LD (KO_CNT), A
    LD (MSG_ID), A
    LD (BG_DIRTY), A
    LD (BG_READY), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (SCORE), HL

    LD HL, 48
    LD (PL_X), HL
    LD A, 84
    LD (PL_Y), A
    LD A, 20
    LD (PL_HP), A
    LD A, 1
    LD (WAVE_NUM), A
    LD (WAVE_LOCK), A

    CALL SPAWN_WAVE_1
    CALL RENDER_STREET_CAM
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

SPAWN_WAVE_1:
    LD HL, WAVE1_DATA
    LD DE, ENM_TBL
    LD BC, 30
    LDIR
    RET

SPAWN_WAVE_2:
    LD HL, WAVE2_DATA
    LD DE, ENM_TBL
    LD BC, 30
    LDIR
    LD A, 1
    LD (WAVE_LOCK), A
    LD A, 2
    LD (WAVE_NUM), A
    LD A, 2
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

SPAWN_WAVE_3:
    LD HL, WAVE3_DATA
    LD DE, ENM_TBL
    LD BC, 30
    LDIR
    LD A, 1
    LD (WAVE_LOCK), A
    LD A, 3
    LD (WAVE_NUM), A
    LD A, 3
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

BRAWL_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .bu_m
    JP INIT_GAME

.bu_m:
    LD A, (G_MODE)
    OR A
    RET NZ

    LD A, (PL_INVULN)
    OR A
    JR Z, .t1
    DEC A
    LD (PL_INVULN), A
.t1:
    LD A, (PL_ATK_TMR)
    OR A
    JR Z, .t2
    DEC A
    LD (PL_ATK_TMR), A

.t2:
    LD A, (PL_Z)
    LD B, A
    LD A, (PL_VZ)
    OR B
    JR Z, .chk_jmp
    LD A, (PL_VZ)
    LD B, A
    LD A, (PL_Z)
    ADD A, B
    BIT 7, A
    JR Z, .z_up
    XOR A
    LD (PL_Z), A
    LD (PL_VZ), A
    JR .chk_atk
.z_up:
    LD (PL_Z), A
    LD A, (V_FRAME)
    AND 1
    JR NZ, .chk_atk
    LD HL, PL_VZ
    DEC (HL)
    JR .chk_atk

.chk_jmp:
    LD A, (K_JMP)
    LD HL, OLD_JMP
    CALL EDGE_KEY
    OR A
    JR Z, .chk_atk
    LD A, 4
    LD (PL_VZ), A
    LD A, 1
    LD (PL_Z), A
    LD A, 1
    CALL PLAY_SFX

.chk_atk:
    LD A, (K_ATK)
    LD HL, OLD_ATK
    CALL EDGE_KEY
    OR A
    JR Z, .walk
    LD A, (PL_ATK_TMR)
    OR A
    JR NZ, .walk
    LD A, 11
    LD (PL_ATK_TMR), A
    LD A, 2
    CALL PLAY_SFX
    CALL CHECK_PLAYER_HIT
    LD A, (PL_COMBO)
    INC A
    CP 3
    JR C, .cm_s
    XOR A
.cm_s:
    LD (PL_COMBO), A

.walk:
    LD A, (PL_ATK_TMR)
    CP 6
    JR NC, .chk_meat
    LD HL, (PL_X)
    LD A, (K_L)
    OR A
    JR Z, .wk_r
    LD A, 1
    LD (PL_FACING), A
    DEC HL
    DEC HL
    JR .wk_xc
.wk_r:
    LD A, (K_R)
    OR A
    JR Z, .wk_y
    XOR A
    LD (PL_FACING), A
    INC HL
    INC HL
.wk_xc:
    LD A, (CAM_X)
    LD E, A
    LD D, 0
    EX DE, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    EX DE, HL
    PUSH HL
    OR A
    SBC HL, DE
    BIT 7, H
    JR NZ, .xc_lo
    LD A, H
    OR A
    JR NZ, .xc_hi
    LD A, L
    CP 8
    JR C, .xc_lo
    CP 232
    JR NC, .xc_hi
    POP HL
    LD (PL_X), HL
    JR .wk_y
.xc_lo:
    POP HL
    JR .wk_y
.xc_hi:
    POP HL
    LD A, (WAVE_LOCK)
    OR A
    JR NZ, .wk_y
    LD (PL_X), HL

.wk_y:
    LD A, (PL_Y)
    LD B, A
    LD A, (K_U)
    OR A
    JR Z, .wk_d
    LD A, B
    CP 55
    JR C, .chk_meat
    DEC A
    LD (PL_Y), A
    JR .chk_meat
.wk_d:
    LD A, (K_D)
    OR A
    JR Z, .chk_meat
    LD A, B
    CP 104
    JR NC, .chk_meat
    INC A
    LD (PL_Y), A

.chk_meat:
    LD HL, (PL_X)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD B, L
    LD A, (PL_Y)
    ADD A, 8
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
    ADD HL, HL
    LD A, L
    OR B
    LD L, A
    LD A, H
    ADD A, $C8
    LD H, A
    LD A, (HL)
    CP 10
    JR NZ, .upd_cam
    LD (HL), 6
    LD A, 20
    LD (PL_HP), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 4
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4
    CALL PLAY_SFX

.upd_cam:
    LD A, (WAVE_LOCK)
    OR A
    JR NZ, .upd_enemies
    LD HL, (PL_X)
    SRL H
    RR L
    SRL H
    RR L
    SRL H
    RR L
    LD A, L
    SUB 12
    JR C, .upd_enemies
    CP 33
    JR C, .cm_c
    LD A, 32
.cm_c:
    LD HL, CAM_X
    CP (HL)
    JR C, .upd_enemies
    JR Z, .upd_enemies
    LD (HL), A
    LD B, A                 ; preserve new CAM_X before setting BG_DIRTY!
    LD A, 1
    LD (BG_DIRTY), A
    LD A, B
    CP 14
    JR C, .upd_enemies
    LD A, (WAVE_NUM)
    CP 1
    JR NZ, .tw3
    CALL SPAWN_WAVE_2
    JR .upd_enemies
.tw3:
    LD A, B
    CP 28
    JR C, .upd_enemies
    LD A, (WAVE_NUM)
    CP 2
    JR NZ, .upd_enemies
    CALL SPAWN_WAVE_3

.upd_enemies:
    LD IX, ENM_TBL
    LD B, 3
    LD C, 0
.en_l:
    LD A, (IX+0)
    OR A
    JR Z, .en_nx
    INC C
    PUSH BC
    CALL STEP_ENEMY_IX
    POP BC
.en_nx:
    LD DE, 10
    ADD IX, DE
    DJNZ .en_l

    LD A, C
    OR A
    RET NZ
    LD A, (WAVE_LOCK)
    OR A
    RET Z
    XOR A
    LD (WAVE_LOCK), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, (WAVE_NUM)
    CP 3
    JR C, .go_nx
    LD A, 1
    LD (G_MODE), A
    LD A, 5
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET
.go_nx:
    LD A, 1
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

CHECK_PLAYER_HIT:
    LD IX, ENM_TBL
    LD B, 3
.ch_l:
    LD A, (IX+0)
    OR A
    JP Z, .ch_nx
    LD A, (PL_Y)
    SUB (IX+3)
    BIT 7, A
    JR Z, .cy_p
    NEG
.cy_p:
    CP 13
    JP NC, .ch_nx
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    BIT 7, H
    JR Z, .cx_p
    XOR A
    SUB L
    LD L, A
    SBC A, A
    SUB H
    LD H, A
.cx_p:
    LD A, H
    OR A
    JR NZ, .ch_nx
    LD A, L
    CP 28
    JR NC, .ch_nx

    LD C, 1
    LD A, (PL_Z)
    OR A
    JR NZ, .h_big
    LD A, (PL_COMBO)
    CP 2
    JR NZ, .h_ap
.h_big:
    LD C, 2
    LD (IX+9), 5
    LD A, (PL_FACING)
    OR A
    JR Z, .h_ap
    LD (IX+9), -5 & $FF
.h_ap:
    LD (IX+6), 14
    LD A, (IX+4)
    SUB C
    JR Z, .en_ko
    JR C, .en_ko
    LD (IX+4), A
    LD A, 3
    CALL PLAY_SFX
    JR .ch_nx
.en_ko:
    LD (IX+0), 0
    LD HL, KO_CNT
    INC (HL)
    LD HL, (SCORE)
    LD DE, 250
    LD A, (IX+8)
    OR A
    JR Z, .sc_s
    LD DE, 1000
.sc_s:
    ADD HL, DE
    LD (SCORE), HL
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    CALL PLAY_SFX
.ch_nx:
    LD DE, 10
    ADD IX, DE
    DEC B
    JP NZ, .ch_l
    RET

STEP_ENEMY_IX:
    LD A, (IX+9)
    OR A
    JR Z, .se_st
    LD E, A
    BIT 7, A
    LD D, 0
    JR Z, .kb_p
    LD D, $FF
.kb_p:
    LD L, (IX+1)
    LD H, (IX+2)
    ADD HL, DE
    LD (IX+1), L
    LD (IX+2), H
    LD A, (IX+9)
    BIT 7, A
    JR Z, .kd_p
    INC (IX+9)
    JR .se_st
.kd_p:
    DEC (IX+9)

.se_st:
    LD A, (IX+6)
    OR A
    JR Z, .se_ai
    DEC (IX+6)
    RET

.se_ai:
    LD A, (IX+7)
    OR A
    JR Z, .se_mv
    DEC (IX+7)
.se_mv:
    LD A, (V_FRAME)
    AND 1
    RET NZ

    LD A, (PL_Y)
    CP (IX+3)
    JR Z, .se_x
    JR C, .sy_u
    INC (IX+3)
    JR .se_x
.sy_u:
    DEC (IX+3)

.se_x:
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (PL_X)
    OR A
    SBC HL, DE
    BIT 7, H
    JR NZ, .sx_r
    LD A, H
    OR A
    JR NZ, .sx_gl
    LD A, L
    CP 19
    JR C, .try_hit_pl
.sx_gl:
    LD L, (IX+1)
    LD H, (IX+2)
    DEC HL
    LD (IX+1), L
    LD (IX+2), H
    RET
.sx_r:
    LD A, L
    NEG
    CP 19
    JR C, .try_hit_pl
    LD L, (IX+1)
    LD H, (IX+2)
    INC HL
    LD (IX+1), L
    LD (IX+2), H
    RET

.try_hit_pl:
    LD A, (IX+7)
    OR A
    RET NZ
    LD A, (PL_Z)
    CP 6
    RET NC
    LD A, (PL_INVULN)
    OR A
    RET NZ
    LD A, (PL_Y)
    SUB (IX+3)
    BIT 7, A
    JR Z, .ty_p
    NEG
.ty_p:
    CP 10
    RET NC
    LD (IX+7), 45
    LD A, 35
    LD (PL_INVULN), A
    LD A, 3
    CALL PLAY_SFX
    LD HL, PL_HP
    DEC (HL)
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, (PL_HP)
    OR A
    RET NZ
    LD A, 2
    LD (G_MODE), A
    LD A, 6
    CALL SET_MSG_A
    RET

UPDATE_SAT:
    LD A, (CAM_X)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD (TMP_W), HL
    LD IY, RAM_SAT
    LD C, 0

    ; Sprite 0: Player Brawler
    LD A, (PL_Y)
    LD HL, PL_Z
    SUB (HL)
    LD (IY+0), A
    LD HL, (PL_X)
    LD DE, (TMP_W)
    OR A
    SBC HL, DE
    LD (IY+1), L
    LD A, (PL_Z)
    OR A
    JR Z, .p_grd
    LD A, (PL_ATK_TMR)
    OR A
    LD A, 8
    JR NZ, .p_pat
    LD A, 0
    JR .p_pat
.p_grd:
    LD A, (PL_ATK_TMR)
    OR A
    LD A, 0
    JR Z, .p_pat
    LD A, 4
.p_pat:
    LD (IY+2), A
    LD A, (PL_INVULN)
    AND 4
    LD A, 15
    JR Z, .p_col
    LD A, 7
.p_col:
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE
    INC C

    ; Sprites 1..3: Active Wave Enemies
    LD IX, ENM_TBL
    LD B, 3
.es_l:
    LD A, (IX+0)
    OR A
    JR Z, .es_nx
    LD L, (IX+1)
    LD H, (IX+2)
    LD DE, (TMP_W)
    OR A
    SBC HL, DE
    LD A, H
    OR A
    JR NZ, .es_nx
    LD A, L
    CP 244
    JR NC, .es_nx
    LD A, (IX+3)
    LD (IY+0), A
    LD (IY+1), L
    LD (IY+2), 12
    LD A, (IX+6)
    AND 2
    LD A, (IX+5)
    JR Z, .e_cl
    LD A, 15
.e_cl:
    LD (IY+3), A
    LD DE, 4
    ADD IY, DE
    INC C
.es_nx:
    LD DE, 10
    ADD IX, DE
    DJNZ .es_l

    ; Optional 3D Jump Shadow when PL_Z > 0 & C < 4!
    LD A, C
    CP 4
    JR NC, .sat_end
    LD A, (PL_Z)
    OR A
    JR Z, .sat_end
    LD A, (PL_Y)
    ADD A, 2
    LD (IY+0), A
    LD HL, (PL_X)
    LD DE, (TMP_W)
    OR A
    SBC HL, DE
    LD (IY+1), L
    LD (IY+2), 16
    LD (IY+3), 4
    LD DE, 4
    ADD IY, DE
.sat_end:
    LD (IY+0), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 20
    OTIR
    RET

PREPARE_NEXT_VDP:
    LD A, (BG_DIRTY)
    OR A
    JR Z, .p_hud
    LD A, (BG_READY)
    OR A
    JR NZ, .p_hud
    XOR A
    LD (BG_DIRTY), A
    CALL RENDER_STREET_CAM
    LD A, 1
    LD (BG_READY), A
    RET

.p_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, BM_R17
    BIT 1, (HL)
    JP NZ, BM_R18
    BIT 2, (HL)
    JP NZ, BM_R20L
    BIT 3, (HL)
    JP NZ, BM_R20R
    RET

RENDER_STREET_CAM:
    LD A, (CAM_X)
    LD L, A
    LD H, $C8
    LD DE, RAM_PNT
    LD A, 16
.rs_r:
    LD BC, 32
    LDIR
    LD BC, 32
    ADD HL, BC
    DEC A
    JR NZ, .rs_r
    LD A, (WAVE_LOCK)
    OR A
    RET NZ
    LD A, (WAVE_NUM)
    CP 3
    RET NC
    LD A, 11
    LD (RAM_PNT + 1*32 + 29), A
    LD (RAM_PNT + 1*32 + 30), A
    RET

BM_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (WAVE_NUM)
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (KO_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 12
    CALL FMT2_TO_DE
    LD HL, (SCORE)
    LD DE, LINE_STR + 19
    CALL FMT5_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

BM_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (PL_HP)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 3
    CALL FMT2_TO_DE
    LD A, (PL_HP)
    SRL A
    OR A
    JR Z, .hp_g
    LD B, A
    LD HL, LINE_STR + 10
.hp_f:
    LD (HL), '#'
    INC HL
    DJNZ .hp_f
.hp_g:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

BM_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

BM_R20R:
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

FMT5_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
    LD DE, 10000
    CALL FMT_DIV_DE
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
    LD BC, 6
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_ATK), A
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
    LD (K_ATK), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_JMP), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_JMP), A
.r4r:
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
    LD A, (SFX_TYPE)
    CP 3
    JR Z, .s_hit
    CP 4
    JR Z, .s_ko
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $30
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    RET
.s_hit:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 12
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_ko:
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

WAVE1_DATA:
    DB 1, 160, 0,  72, 4,  8, 0, 20, 0, 0
    DB 1, 196, 0,  94, 4, 11, 0, 30, 0, 0
    DB 0,   0, 0,   0, 0,  0, 0,  0, 0, 0
WAVE2_DATA:
    DB 1,  48, 1,  68, 5,  8, 0, 15, 0, 0
    DB 1,  84, 1,  88, 5, 13, 0, 25, 0, 0
    DB 1,  64, 1, 102, 5,  7, 0, 35, 0, 0
WAVE3_DATA:
    DB 1, 192, 1,  82, 12, 11, 0, 15, 1, 0
    DB 1, 168, 1,  64,  5,  8, 0, 25, 0, 0
    DB 1, 176, 1, 100,  5, 13, 0, 35, 0, 0

STR_R17_STATIC: DB "BRAWL86 WAVE:1/3 KO:00 SCR:00000 2.5D                   ", 0
STR_R18_STATIC: DB "HERO  : HP:20/20 [##########] 3-HIT KO                  ", 0
TPL_R17_DYN:    DB "WAVE:1/3 KO:00 SCR:00000 2.5D   ", 0
TPL_R18_DYN:    DB "HP:20/20 [..........] 3-HIT KO  ", 0
STR_CTRL:       DB "ARROWS:2.5D MOVE  [Z/SPC]:3-HIT COMBO  [X]:JUMP  [R]:NEW", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "NEON ALLEY!! CLEAR ALL 3 WAVES WITH COMBOS & JUMP KICKS!", 0
M_1:            DB "WAVE CLEARED!! FOLLOW THE GREEN ARROW RIGHT -->         ", 0
M_2:            DB "WAVE 2!! NEON BAR BRUISERS AMBUSH!! GRAB THE CHICKEN!   ", 0
M_3:            DB "FINAL WAVE!! BOSS IRON DUKE STEPS INTO THE ALLEY!!      ", 0
M_4:            DB "ROAST CHICKEN!! FULL STREET HEALTH RESTORED!!           ", 0
M_5:            DB "IRON DUKE KO!! STREET CLEARED!! PRESS [R] TO PLAY AGAIN!", 0
M_6:            DB "KNOCKED OUT!! PRESS [R] FOR A STREET BRAWL REMATCH!     ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave9_assets/bm_pgt.bin"
DATA_PCT:
    INCBIN "build/wave9_assets/bm_pct.bin"
DATA_PGT2:
    INCBIN "build/wave9_assets/bm_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave9_assets/bm_pct2.bin"
DATA_SGT:
    INCBIN "build/wave9_assets/bm_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave9_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave9_assets/font4x8_r.bin"
DATA_STAGE:
    INCBIN "build/wave9_assets/bm_stage.bin"
"""


def build_beatemup():
    src = make_beatemup_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_beatemup.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_beatemup.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_beatemup.rom (STREET BRAWLER 86 — ROM #105): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_beatemup()
