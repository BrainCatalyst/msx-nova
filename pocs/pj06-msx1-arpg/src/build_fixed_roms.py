#!/usr/bin/env python3
"""
PJ06 Fixed-Screen Action (#5) MSX1 32KB Flat ROM Builder
Builds 2 complete MSX1 SCREEN 2 Fixed-Screen Action ROMs:
  1) build/pj06_joust.rom — JOUST 8X8 (Wide 32x16 Playfield + Lower Bank 2 HUD)
     Flap physics, inertia, screen wrap-around, height-difference lance jousting, bouncing eggs, lava floor, waves.
  2) build/pj06_dkong.rom — DKONG 8X8 (Full-Height 22x24 Playfield + Right 10x24 Side Panel)
     5 girder floors, ladders, Kong 2x2 BG, rolling barrels, jump-over bonus, hammer smash, princess rescue.
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

# ============================================================================
# 1. JOUST 8X8 — WIDE 32x16 PLAYFIELD + LOWER BANK 2 PERMANENT HUD
# ============================================================================
def make_joust_z80():
    # Build 32x16 static arena map (512 bytes)
    arena = [[0]*32 for _ in range(16)]
    # Subtle stars in night sky
    for r, c in [(1,4),(2,13),(1,22),(3,28),(5,7),(6,25),(8,3),(9,17),(12,11),(13,27)]:
        arena[r][c] = 1
    # Row 4: Top-left & Top-right wrap ledges
    for c in range(0, 6): arena[4][c] = 2
    for c in range(26, 32): arena[4][c] = 2
    # Row 7: Upper-center rocky ledge
    for c in range(10, 22): arena[7][c] = 2
    # Row 11: Mid-left & Mid-right wrap ledges
    for c in range(0, 8): arena[11][c] = 2
    for c in range(24, 32): arena[11][c] = 2
    # Row 15: Molten Lava + Center Stone Bridge + Glowing Spawn Pad
    for c in range(32): arena[15][c] = 5
    for c in range(8, 24): arena[15][c] = 3
    for c in range(14, 18): arena[15][c] = 4

    map_lines = []
    for r in range(16):
        map_lines.append("    DB " + ",".join(str(v) for v in arena[r]))
    map_asm = "\n".join(map_lines)

    return f"""; PJ06 JOUST 8x8 — MSX1 SCREEN 2 32KB Flat ROM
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

RAM_HUD_PGT EQU $C000       ; 2048B Bank 2 HUD mirror
RAM_SAT_BUF EQU $C800       ; 128B SAT shadow
RAM_ENEMIES EQU $C900       ; 4 enemies x 8B (STATE, X, Y, VX, VY, TMR, COL, DIR)

VAR_BASE    EQU $CA00
V_FRAME     EQU $CA00
V_RNG       EQU $CA01
V_KEY_L     EQU $CA02
V_KEY_R     EQU $CA03
V_KEY_FLAP  EQU $CA04
V_KEY_FLP_O EQU $CA05
V_KEY_AUTO  EQU $CA06
V_AUTO_TMR  EQU $CA07

PL_X_LO     EQU $CA10
PL_X        EQU $CA11       ; pixel X (0..255, wraps!)
PL_Y_LO     EQU $CA12
PL_Y        EQU $CA13       ; pixel Y (0..120)
PL_VX       EQU $CA14       ; signed -96..+96
PL_VY       EQU $CA15       ; signed -64..+64
PL_DIR      EQU $CA16       ; 0=Right, 1=Left
PL_FLAP_TMR EQU $CA17
PL_INV      EQU $CA18

G_SCORE     EQU $CA20       ; 2B (units of 10 pts)
G_WAVE      EQU $CA22
G_LIVES     EQU $CA23
G_EGGS      EQU $CA24
HUD_DIRTY   EQU $CA25

SFX_TMR     EQU $CA28
SFX_TYPE    EQU $CA29
BGM_TMR     EQU $CA2A
BGM_IDX     EQU $CA2B

TW_ACTIVE   EQU $CA30
TW_IDX      EQU $CA31
TW_X        EQU $CA32
TW_TMR      EQU $CA33
LOG_BUF_0   EQU $CA40       ; 52B
LOG_BUF_1   EQU $CA74       ; 52B
LOG_BUF_2   EQU $CAA8       ; 52B

TMP_0       EQU $CB00
TMP_1       EQU $CB01
TMP_2       EQU $CB02
TMP_3       EQU $CB03
NUM_STR     EQU $CB10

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
    LD B, $E0               ; 8x8 sprites, 16KB VRAM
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

    ; Load BG tiles 0..31 (256B) into Bank 0 & Bank 1
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM
    ; Load Sprites (128B) into VRAM_SGT ($3800)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    ; Load Static 32x16 Arena into VRAM_PNT ($1800)
    LD HL, DATA_ARENA
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    ; Bank 2 PNT 1:1 identity
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p: OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL JOUST_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL BUILD_SAT
    DI
    CALL BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_DRAW_STATUS
.no_hud:

    CALL READ_INPUT
    CALL JOUST_UPDATE_PLAYER
    CALL JOUST_UPDATE_ENEMIES
    CALL PSG_UPDATE
    JP MAIN_LOOP

JOUST_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $4B
    LD (V_RNG), A
    LD A, 1
    LD (G_WAVE), A
    LD A, 3
    LD (G_LIVES), A
    CALL JOUST_RESPAWN_PLAYER
    CALL JOUST_SPAWN_WAVE
    CALL HUD_INIT_STATIC
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

JOUST_RESPAWN_PLAYER:
    LD A, 124
    LD (PL_X), A
    LD A, 112
    LD (PL_Y), A
    XOR A
    LD (PL_X_LO), A
    LD (PL_Y_LO), A
    LD (PL_VX), A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD A, 45
    LD (PL_INV), A
    RET

JOUST_SPAWN_WAVE:
    ; Spawn 4 Buzzard Knights at distinct ledges!
    LD HL, EN_INIT_TBL
    LD DE, RAM_ENEMIES
    LD BC, 32
    LDIR
    RET

; 4 Enemies x 8B: STATE(1=fly), X, Y, VX(signed), VY(signed), TMR, COL, DIR
EN_INIT_TBL:
    DB 1,  24,  24,  1,  0,  0, $08, 0   ; Red Bounder top-left
    DB 1, 224,  24, $FF, 0,  8, $0D, 1   ; Magenta Hunter top-right
    DB 1, 120,  48,  1,  0, 16, $0A, 0   ; Yellow Bounder upper-center
    DB 1,  36,  80, $FF, 0, 24, $08, 1   ; Red Bounder mid-left

; Check if pixel (B=x, C=y) is on solid ledge (tile 2, 3, 4) -> NZ if solid, Z if air/lava
CHECK_LEDGE:
    LD A, C
    CP 128
    JR NC, .cl_air
    RRCA
    RRCA
    RRCA
    AND $0F                 ; row 0..15
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; row*32
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F                 ; col 0..31
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, DATA_ARENA
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR C, .cl_air
    CP 5
    JR NC, .cl_air
    OR 1                    ; NZ = solid ledge!
    RET
.cl_air:
    XOR A
    RET

JOUST_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .no_inv
    DEC A
    LD (PL_INV), A
.no_inv:
    LD A, (PL_FLAP_TMR)
    OR A
    JR Z, .no_ft
    DEC A
    LD (PL_FLAP_TMR), A
.no_ft:
    ; Single-Flap edge trigger [Z/SPACE/UP] OR Auto-Flap hold [X]!
    LD A, (V_KEY_FLAP)
    LD B, A
    LD A, (V_KEY_FLP_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_FLP_O), A
    LD A, C
    OR A
    JR NZ, .do_flap
    ; Auto-Flap [X]: fire every 7 frames while held!
    LD A, (V_KEY_AUTO)
    OR A
    JR Z, .rst_auto
    LD HL, V_AUTO_TMR
    LD A, (HL)
    OR A
    JR Z, .auto_fire
    DEC (HL)
    JR .no_flap
.auto_fire:
    LD (HL), 6
    JR .do_flap
.rst_auto:
    XOR A
    LD (V_AUTO_TMR), A
    JR .no_flap
.do_flap:
    LD A, $CC               ; -52 upward impulse!
    LD (PL_VY), A
    LD A, 8
    LD (PL_FLAP_TMR), A
    LD A, 1
    CALL PLAY_SFX
.no_flap:
    ; Horizontal thrust Left/Right
    LD A, (V_KEY_L)
    OR A
    JR Z, .chk_r
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_VX)
    SUB 4
    BIT 7, A
    JR Z, .sv_vl
    CP $A0                  ; clamp >= -96
    JR NC, .sv_vl
    LD A, $A0
.sv_vl:
    LD (PL_VX), A
    JR .apply_phys
.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .drag
    XOR A
    LD (PL_DIR), A
    LD A, (PL_VX)
    ADD A, 4
    BIT 7, A
    JR NZ, .sv_vr
    CP 97                   ; clamp <= +96
    JR C, .sv_vr
    LD A, 96
.sv_vr:
    LD (PL_VX), A
    JR .apply_phys
.drag:
    ; Gentle inertia drag every 4 frames
    LD A, (V_FRAME)
    AND 3
    JR NZ, .apply_phys
    LD A, (PL_VX)
    OR A
    JR Z, .apply_phys
    BIT 7, A
    JR NZ, .dr_n
    DEC A
    JR .dr_s
.dr_n:
    INC A
.dr_s:
    LD (PL_VX), A

.apply_phys:
    ; Gravity: PL_VY += 3 (clamped <= +56)
    LD A, (PL_VY)
    ADD A, 3
    BIT 7, A
    JR NZ, .sv_vy
    CP 57
    JR C, .sv_vy
    LD A, 56
.sv_vy:
    LD (PL_VY), A

    ; Integrate X: PL_X_FP += sign_ext(PL_VX) * 4 (wraps naturally mod 256!)
    LD HL, (PL_X_LO)
    LD A, (PL_VX)
    CALL ADD_VEL_FP
    LD (PL_X_LO), HL

    ; Integrate Y: PL_Y_FP += sign_ext(PL_VY) * 4
    LD HL, (PL_Y_LO)
    LD A, (PL_VY)
    CALL ADD_VEL_FP
    ; Ceiling clamp (y >= 4)
    LD A, H
    CP 4
    JR NC, .yc_ok
    LD H, 4
    LD L, 0
    LD A, 8
    LD (PL_VY), A
.yc_ok:
    LD (PL_Y_LO), HL

    ; Platform landing check (only when falling: PL_VY >= 0)
    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .chk_lava
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL CHECK_LEDGE
    JR Z, .chk_lava
    ; Land on top of ledge!
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    XOR A
    LD (PL_Y_LO), A
    LD (PL_VY), A
    RET

.chk_lava:
    LD A, (PL_Y)
    CP 112
    RET C
    ; Hit molten lava!
    LD A, (PL_INV)
    OR A
    JR NZ, .lv_bnc
    CALL PLAYER_HIT
    RET
.lv_bnc:
    LD A, $D0
    LD (PL_VY), A
    RET

; Add signed 8-bit A * 4 to 16-bit HL
ADD_VEL_FP:
    LD E, A
    LD D, 0
    BIT 7, A
    JR Z, .avp
    LD D, $FF
.avp:
    SLA E
    RL D
    SLA E
    RL D
    ADD HL, DE
    RET

PLAYER_HIT:
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .ph_ok
    LD A, 3                 ; PoC loop: restore 3 lives
.ph_ok:
    LD (G_LIVES), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL JOUST_RESPAWN_PLAYER
    LD HL, MSG_HIT
    CALL LOG_PUSH
    RET

JOUST_UPDATE_ENEMIES:
    LD IX, RAM_ENEMIES
    LD B, 4
    XOR A
    LD (TMP_1), A           ; alive count
.eu_lp:
    PUSH BC
    LD A, (IX+0)            ; STATE
    OR A
    JP Z, .eu_next
    LD HL, TMP_1
    INC (HL)
    CP 2
    JR Z, .eu_egg

    ; --- STATE 1: Flying Buzzard Knight ---
    LD A, (V_FRAME)
    AND 1
    JP NZ, .ef_col
    ; Move X (wraps 0..255!)
    LD A, (IX+1)
    ADD A, (IX+3)
    LD (IX+1), A
    ; AI Flap cycle
    INC (IX+5)
    LD A, (IX+5)
    AND 31
    JR NZ, .ef_g
    LD (IX+4), $FE          ; upward flap (-2)
    JR .ef_my
.ef_g:
    LD A, (IX+5)
    AND 7
    JR NZ, .ef_my
    LD A, (IX+4)
    INC A
    CP 2
    JR Z, .ef_my
    LD (IX+4), A
.ef_my:
    LD A, (IX+2)
    ADD A, (IX+4)
    CP 8
    JR NC, .ef_y1
    LD A, 8
    LD (IX+4), 1
.ef_y1:
    CP 108
    JR C, .ef_y2
    LD A, 108
    LD (IX+4), $FE
.ef_y2:
    LD (IX+2), A
    ; Ledge landing check
    LD B, (IX+1)
    ADD A, 8
    LD C, A
    CALL CHECK_LEDGE
    JR Z, .ef_col
    LD A, (IX+2)
    ADD A, 8
    AND $F8
    SUB 8
    LD (IX+2), A
    LD (IX+4), 0
    JR .ef_col

.eu_egg:
    ; --- STATE 2: Falling / Resting Egg ---
    LD A, (V_FRAME)
    AND 1
    JR NZ, .ef_col
    LD A, (IX+2)
    ADD A, 2
    CP 112
    JR C, .eg_l
    LD A, 112
.eg_l:
    LD (IX+2), A
    LD B, (IX+1)
    ADD A, 8
    LD C, A
    CALL CHECK_LEDGE
    JR Z, .ef_col
    LD A, (IX+2)
    ADD A, 8
    AND $F8
    SUB 8
    LD (IX+2), A

.ef_col:
    ; Check collision with Player (|PL_X - EN_X| < 8 && |PL_Y - EN_Y| < 8)
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .dxp
    NEG
.dxp:
    CP 8
    JP NC, .eu_next
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .dyp
    NEG
.dyp:
    CP 8
    JP NC, .eu_next

    ; Collided! Is it an Egg (STATE=2)?
    LD A, (IX+0)
    CP 2
    JR NZ, .joust_duel
    ; Collect Egg! +500 pts!
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 50
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_EGGS
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_EGG
    CALL LOG_PUSH
    JR .eu_next

.joust_duel:
    ; Compare Heights: PL_Y vs EN_Y!
    LD A, (PL_Y)
    ADD A, 2
    CP (IX+2)
    JR C, .pl_wins          ; PL_Y + 2 < EN_Y -> Player HIGHER -> WIN!
    LD A, (IX+2)
    ADD A, 2
    CP (IX+2)               ; dummy? no, compare with PL_Y!
    LD A, (IX+2)
    ADD A, 2
    LD C, A
    LD A, (PL_Y)
    CP C
    JR NC, .en_wins         ; EN_Y + 2 <= PL_Y -> Enemy HIGHER!
    ; Same height -> Bounce apart!
    LD A, (PL_VX)
    NEG
    LD (PL_VX), A
    LD A, (IX+3)
    NEG
    LD (IX+3), A
    LD A, 1
    CALL PLAY_SFX
    JR .eu_next

.pl_wins:
    ; Enemy turns into Egg!
    LD (IX+0), 2
    LD (IX+6), $0F          ; White Egg
    LD A, $D8               ; Player slight upward bounce!
    LD (PL_VY), A
    LD HL, (G_SCORE)
    LD DE, 25
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_WIN
    CALL LOG_PUSH
    JR .eu_next

.en_wins:
    LD A, (PL_INV)
    OR A
    JR NZ, .eu_next
    CALL PLAYER_HIT

.eu_next:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .eu_lp

    ; Check Wave Clear (alive == 0)
    LD A, (TMP_1)
    OR A
    RET NZ
    LD HL, G_WAVE
    INC (HL)
    CALL JOUST_SPAWN_WAVE
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_WAVE
    CALL LOG_PUSH
    RET

BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Player Ostrich Knight (blinks when invincible)
    LD A, (PL_INV)
    AND 4
    JR NZ, .sk_pl
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_DIR)
    ADD A, A                ; 0 or 2
    LD B, A
    LD A, (PL_FLAP_TMR)
    OR A
    JR Z, .p_wd
    LD A, B
    JR .p_sp
.p_wd:
    LD A, B
    INC A
.p_sp:
    LD (HL), A
    INC HL
    LD (HL), $07            ; Bright Cyan Player Knight!
    INC HL
.sk_pl:
    ; Sprites 1..4: Enemies / Eggs
    LD IX, RAM_ENEMIES
    LD B, 4
.bs_lp:
    LD A, (IX+0)
    OR A
    JR Z, .bs_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (IX+0)
    CP 2
    JR Z, .bs_eg
    ; Flying buzzard pattern 4..7
    LD A, (IX+3)
    BIT 7, A
    LD A, 4
    JR Z, .bs_f
    LD A, 6
.bs_f:
    LD C, A
    LD A, (V_FRAME)
    AND 8
    JR Z, .bs_p
    INC C
.bs_p:
    LD (HL), C
    JR .bs_c
.bs_eg:
    LD (HL), 8              ; Egg sprite
.bs_c:
    INC HL
    LD A, (IX+6)
    LD (HL), A
    INC HL
.bs_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .bs_lp
    LD (HL), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 32
    OTIR
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_FLAP), A
    LD (V_KEY_AUTO), A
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
    BIT 5, B                ; UP = Single Flap
    JR NZ, .nu
    LD A, 1
    LD (V_KEY_FLAP), A
.nu:
    BIT 0, B                ; SPACE = Single Flap
    JR NZ, .ns
    LD A, 1
    LD (V_KEY_FLAP), A
.ns:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B                ; Z = Single Flap
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_FLAP), A
.nz:
    BIT 5, B                ; X = Auto-Flap!
    JR NZ, .nj
    LD A, 1
    LD (V_KEY_AUTO), A
.nj:
    LD A, 3
    CALL GTTRIG             ; Joypad Button B = Auto-Flap!
    OR A
    JR Z, .nj2
    LD A, 1
    LD (V_KEY_AUTO), A
.nj2:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    CP 1
    JR Z, .ju
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_FLAP), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (V_KEY_FLAP), A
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
    LD BC, 15*8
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

HUD_DRAW_STATUS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_SCORE
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_ZERO
    LD B, 55
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_WAVE
    LD B, 136
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_WAVE)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 168
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_LIVES
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_LIVES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD HL, STR_EGGS
    LD B, 136
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_EGGS)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 168
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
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

PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 3
    JR Z, .s3
    LD A, 4
    LD E, $88
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1: ; Wing flap!
    LD A, 4
    LD E, $60
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 8
    CALL PSG_OUT
    RET
.s3: ; Joust win / Egg chime!
    LD A, 4
    LD E, $24
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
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

STR_TITLE:     DB "JOUST 8X8", 0
STR_BADGE:     DB "[60FPS]", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_WAVE:      DB "WAVE", 0
STR_LIVES:     DB "LIVES", 0
STR_EGGS:      DB "EGGS", 0
STR_KEY_GUIDE: DB "[L/R]MOVE  [Z/SP/UP]FLAP  [X]AUTO-FLAP", 0

MSG_B1:        DB "> JOUST 8X8 (MSX1 SCREEN 2) READY.", 0
MSG_B2:        DB "> FLY HIGHER THAN RIVALS TO UNHORSE THEM!", 0
MSG_B3:        DB "> COLLECT FALLING EGGS BEFORE THEY HATCH!", 0
MSG_WIN:       DB "> JOUST WIN! +250! SWOOP FOR THE EGG!", 0
MSG_EGG:       DB "> EGG COLLECTED! +500 BONUS!", 0
MSG_HIT:       DB "> UNHORSED! RESPAWNING ON CENTER PAD...", 0
MSG_WAVE:      DB "> WAVE CLEARED! NEW BUZZARDS INCOMING!", 0

DATA_ARENA:
{map_asm}

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/fixed_assets/joust_pgt.bin"
DATA_PCT:
    INCBIN "build/fixed_assets/joust_pct.bin"
DATA_SGT:
    INCBIN "build/fixed_assets/joust_sgt.bin"
"""

# ============================================================================
# 2. DONKEY KONG 8X8 — FULL-HEIGHT 22x24 PLAYFIELD + RIGHT 10x24 SIDE PANEL!
# ============================================================================
def make_dkong_z80():
    # Build 22x24 Girder Stage (22 cols x 24 rows = 528B)
    # Cols 0..21 are playfield; cols 22..31 are right 10-col side panel (tiles 32..111 per bank)!
    grid = [[0]*22 for _ in range(24)]

    # Authentic 25m Sloped Steel Girders (tiles 12..16 = vertical offset dy=0..4px inside 8x8!)
    # Row 22: Ground Floor — flat left under Oil Drum (dy=4), slopes up-right (dy=3..0)
    for c in range(1, 22):
        dy = 4 if c <= 10 else max(0, 4 - (c - 9) // 3)
        grid[22][c] = 12 + dy
    grid[21][2] = 3  # Oil Drum with flame at bottom-left!

    # Row 18: Floor 2 — slopes DOWN-LEFT (barrels roll left downhill!)
    for c in range(1, 19):
        dy = min(4, (18 - c) // 4)
        grid[18][c] = 12 + dy
    # Row 14: Floor 3 — slopes DOWN-RIGHT (barrels roll right downhill!)
    for c in range(3, 20):
        dy = min(4, (c - 3) // 4)
        grid[14][c] = 12 + dy
    # Row 10: Floor 4 — slopes DOWN-LEFT (barrels roll left downhill!)
    for c in range(1, 19):
        dy = min(4, (18 - c) // 4)
        grid[10][c] = 12 + dy
    # Row 6: Top Kong Floor — flat under Kong (cols 1..10, dy=0), slopes DOWN-RIGHT (cols 11..20)
    for c in range(1, 21):
        dy = 0 if c <= 10 else min(4, (c - 9) // 2)
        grid[6][c] = 12 + dy
    # Row 3: Princess Platform (flat dy=0)
    for c in range(8, 14): grid[3][c] = 12

    # Cyan Ladders (tile 2) connecting floors!
    for r in range(18, 22): grid[r][16] = 2
    for r in range(14, 18): grid[r][5] = 2; grid[r][12] = 2
    for r in range(10, 14): grid[r][16] = 2
    for r in range(6, 10):  grid[r][6] = 2; grid[r][14] = 2
    for r in range(3, 6):   grid[r][12] = 2

    # Decorative Stacked Barrels + Kong 2x2 BG (rows 4..5, cols 2..3)
    grid[4][1] = 4; grid[5][1] = 4
    grid[4][2] = 5; grid[4][3] = 6
    grid[5][2] = 7; grid[5][3] = 8

    # Princess & Heart at top platform (row 2, cols 10..11)
    grid[2][10] = 9; grid[2][11] = 10

    # Hammer Pickup on Floor 3 (row 12, col 4)
    grid[12][4] = 11

    # Emit full 32x24 PNT initial table (768 bytes) combining left 22 cols + right 10-col panel tiles 32..111!
    pnt_lines = []
    for r in range(24):
        rib = r & 7
        base_tid = 32 + rib * 10
        row_vals = grid[r] + [base_tid + c for c in range(10)]
        pnt_lines.append("    DB " + ",".join(str(v) for v in row_vals))
    pnt_asm = "\n".join(pnt_lines)

    return f"""; PJ06 DONKEY KONG 8x8 — Full-Height 22x24 Playfield + Right 10x24 Side Panel!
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

; 3-bank mirror for right 10-col side panel (tiles 32..111 = +$0100..+$037F per bank)
RAM_PGT_MIR EQU $C000       ; $C000-$D7FF (Bank0=$C000, Bank1=$C800, Bank2=$D000)
RAM_SAT_BUF EQU $D800       ; 128B SAT shadow
RAM_BARRELS EQU $D900       ; 6 barrels x 8B (ACTIVE, X, Y, VX, VY, JUMPED, TMR, PAD)

VAR_BASE    EQU $DA00
V_FRAME     EQU $DA00
V_RNG       EQU $DA01
V_KEY_L     EQU $DA02
V_KEY_R     EQU $DA03
V_KEY_U     EQU $DA04
V_KEY_D     EQU $DA05
V_KEY_JMP   EQU $DA06
V_KEY_JMP_O EQU $DA07

PL_X        EQU $DA10       ; pixel X (8..160)
PL_Y        EQU $DA11       ; pixel Y (0..184)
PL_VY       EQU $DA12       ; signed jump/fall velocity
PL_DIR      EQU $DA13       ; 0=R, 1=L
PL_ON_GND   EQU $DA14       ; 1=on girder
PL_CLIMB    EQU $DA15       ; 1=climbing ladder
PL_HAMMER   EQU $DA16       ; hammer timer (>0 active)
PL_INV      EQU $DA17
HAMMER_TAKEN EQU $DA18

G_SCORE     EQU $DA20       ; 2B (units of 10 pts)
G_STAGE     EQU $DA22
G_LIVES     EQU $DA23
G_BONUS     EQU $DA24       ; 50 -> 5000 pts countdown
BRL_SPAWN_T EQU $DA25
HUD_DIRTY   EQU $DA26

SFX_TMR     EQU $DA28
SFX_TYPE    EQU $DA29
TW_ACTIVE   EQU $DA30
TW_IDX      EQU $DA31
TW_X        EQU $DA32
TW_Y        EQU $DA33
TW_TMR      EQU $DA34
LOG_BUF_0   EQU $DA40       ; 24B
LOG_BUF_1   EQU $DA58       ; 24B
LOG_BUF_2   EQU $DA70       ; 24B

TMP_0       EQU $DB00
TMP_1       EQU $DB01
TMP_2       EQU $DB02
TMP_3       EQU $DB03
TMP_5       EQU $DB05
NUM_STR     EQU $DB10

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

    ; Load playfield tiles 0..31 into ALL 3 BANKS!
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 256
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 256
    CALL VDP_LDIRVM
    ; Load Sprites (128B)
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    ; Load full 32x24 PNT (768B)
    LD HL, DATA_STAGE_PNT
    LD DE, VRAM_PNT
    LD BC, 768
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    CALL DK_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL DK_BUILD_SAT
    DI
    CALL DK_BLIT_SAT
    EI

    CALL DK_LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL DK_DRAW_HUD_STATS
.no_hud:

    CALL READ_INPUT
    CALL DK_UPDATE_PLAYER
    CALL DK_UPDATE_BARRELS
    CALL PSG_UPDATE
    JP MAIN_LOOP

DK_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $63
    LD (V_RNG), A
    LD A, 1
    LD (G_STAGE), A
    LD A, 3
    LD (G_LIVES), A
    CALL DK_RESET_STAGE
    CALL DK_INIT_SIDE_PANEL
    LD HL, MSG_B1
    CALL DK_LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL DK_LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL DK_LOG_PUSH
    RET

DK_RESET_STAGE:
    LD HL, RAM_BARRELS
    LD DE, RAM_BARRELS + 1
    LD BC, 47
    LD (HL), 0
    LDIR
    LD A, 28                ; Start on Ground Floor left-center (col 3.5, row 21)
    LD (PL_X), A
    LD A, 168               ; Standing on row 22 girder (22*8 - 8 = 168)
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD (PL_CLIMB), A
    LD (PL_HAMMER), A
    LD (HAMMER_TAKEN), A
    LD A, 1
    LD (PL_ON_GND), A
    LD A, 30
    LD (PL_INV), A
    LD A, 50
    LD (G_BONUS), A
    LD A, 25
    LD (BRL_SPAWN_T), A
    ; Restore hammer tile in VRAM PNT (row 12, col 4)
    LD HL, VRAM_PNT + 12*32 + 4
    DI
    CALL VDP_SET_WR
    LD A, 11
    OUT (VDP_DATA), A
    EI
    ; Pre-spawn 2 active barrels mid-stage so action starts immediately!
    LD IX, RAM_BARRELS
    LD (IX+0), 1
    LD (IX+1), 88
    LD (IX+2), 40           ; Top floor rolling right
    LD (IX+3), 1
    LD (IX+4), 0
    LD IX, RAM_BARRELS + 8
    LD (IX+0), 1
    LD (IX+1), 112
    LD (IX+2), 104          ; Floor 3 rolling right
    LD (IX+3), 1
    LD (IX+4), 0
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; Lookup tile at pixel (B=x, C=y) in DATA_STAGE_PNT -> A
DK_GET_TILE:
    LD A, C
    CP 192
    JR NC, .gt_z
    RRCA
    RRCA
    RRCA
    AND $1F                 ; row 0..23
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; row*32
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F                 ; col 0..31
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, DATA_STAGE_PNT
    ADD HL, DE
    LD A, (HL)
    RET
.gt_z:
    XOR A
    RET

DK_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .ni
    DEC A
    LD (PL_INV), A
.ni:
    LD A, (PL_HAMMER)
    OR A
    JR Z, .nh
    DEC A
    LD (PL_HAMMER), A
.nh:
    ; Check Ladder climb entry [UP/DOWN]
    LD A, (V_KEY_U)
    OR A
    JR Z, .chk_dn
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    LD C, A
    CALL DK_GET_TILE
    CP 2                    ; Ladder!
    JR NZ, .chk_dn
    LD A, 1
    LD (PL_CLIMB), A
    XOR A
    LD (PL_VY), A
    LD HL, PL_Y
    DEC (HL)
    ; Snap X softly to ladder column
    LD A, (PL_X)
    ADD A, 4
    AND $F8
    LD (PL_X), A
    JP .chk_goal

.chk_dn:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_cl_exit
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 9
    LD C, A
    CALL DK_GET_TILE
    CP 2
    JR NZ, .chk_cl_exit
    LD A, 1
    LD (PL_CLIMB), A
    XOR A
    LD (PL_VY), A
    LD HL, PL_Y
    INC (HL)
    LD A, (PL_X)
    ADD A, 4
    AND $F8
    LD (PL_X), A
    JP .chk_goal

.chk_cl_exit:
    ; If climbing and not pressing U/D, check if L/R pressed to step off onto girder
    LD A, (PL_CLIMB)
    OR A
    JR Z, .walk_lr
    LD A, (V_KEY_L)
    LD B, A
    LD A, (V_KEY_R)
    OR B
    JP Z, .chk_goal
    ; Can step off if girder is right under feet!
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL DK_GET_TILE
    CP 12                   ; Sloped girder tiles 12..16!
    JP C, .chk_goal
    XOR A
    LD (PL_CLIMB), A

.walk_lr:
    LD A, (V_KEY_L)
    OR A
    JR Z, .wr
    LD A, 1
    LD (PL_DIR), A
    LD A, (PL_X)
    CP 10
    JR C, .chk_jmp
    DEC A
    LD (PL_X), A
    JR .chk_jmp
.wr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_jmp
    XOR A
    LD (PL_DIR), A
    LD A, (PL_X)
    CP 160
    JR NC, .chk_jmp
    INC A
    LD (PL_X), A

.chk_jmp:
    LD A, (V_KEY_JMP)
    LD B, A
    LD A, (V_KEY_JMP_O)
    XOR $FF
    AND B
    LD C, A
    LD A, B
    LD (V_KEY_JMP_O), A
    LD A, C
    OR A
    JR Z, .grav
    LD A, (PL_ON_GND)
    OR A
    JR Z, .grav
    LD A, $ED               ; -19 authentic Donkey Kong jump arc (~15px peak height)
    LD (PL_VY), A
    XOR A
    LD (PL_ON_GND), A
    LD A, 1
    CALL PLAY_SFX

.grav:
    ; Apply vertical velocity (PL_VY / 8 pixels per frame, gravity +2)
    LD A, (PL_VY)
    ADD A, 2
    BIT 7, A
    JR NZ, .sv_g
    CP 24
    JR C, .sv_g
    LD A, 24
.sv_g:
    LD (PL_VY), A
    ; dy = arithmetic shift right by 3 (PL_VY / 8)
    SRA A
    SRA A
    SRA A
    LD B, A
    LD A, (PL_Y)
    ADD A, B
    CP 168
    JR C, .y_ok
    LD A, 168
.y_ok:
    LD (PL_Y), A

    ; Ground check when PL_VY >= 0
    LD A, (PL_VY)
    BIT 7, A
    JR NZ, .in_air
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL DK_GET_TILE
    CP 12                   ; Sloped steel girder (tiles 12..16 -> dy = tile - 12)!
    JR NC, .land_slope
    CP 2                    ; Top of ladder counts as floor!
    JR NZ, .in_air
    ; Ladder top: snap cleanly to tile top
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    JR .land_fin
.land_slope:
    SUB 12                  ; dy = 0..4px slope offset!
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    ADD A, B
    SUB 8                   ; exact pixel Y on sloped girder!
    LD (PL_Y), A
.land_fin:
    XOR A
    LD (PL_VY), A
    LD A, 1
    LD (PL_ON_GND), A
    JR .chk_hammer
.in_air:
    XOR A
    LD (PL_ON_GND), A

.chk_hammer:
    LD A, (HAMMER_TAKEN)
    OR A
    JR NZ, .chk_goal
    LD A, (PL_X)
    SUB 32                  ; Hammer at col 4 (x=32)
    JR NC, .h1
    NEG
.h1:
    CP 8
    JR NC, .chk_goal
    LD A, (PL_Y)
    SUB 96                  ; Hammer at row 12 (y=96)
    JR NC, .h2
    NEG
.h2:
    CP 10
    JR NC, .chk_goal
    ; Grabbed Hammer!
    LD A, 1
    LD (HAMMER_TAKEN), A
    LD A, 240
    LD (PL_HAMMER), A
    LD HL, VRAM_PNT + 12*32 + 4
    DI
    CALL VDP_SET_WR
    XOR A
    OUT (VDP_DATA), A
    EI
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_HAMMER
    CALL DK_LOG_PUSH

.chk_goal:
    ; Reached Princess platform (PL_Y <= 20)?
    LD A, (PL_Y)
    CP 21
    RET NC
    LD HL, (G_SCORE)
    LD DE, 100              ; +1000 Stage Clear Bonus!
    ADD HL, DE
    LD (G_SCORE), HL
    LD HL, G_STAGE
    INC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD HL, MSG_CLEAR
    CALL DK_LOG_PUSH
    CALL DK_RESET_STAGE
    RET

DK_UPDATE_BARRELS:
    ; Periodic Barrel Spawn from Kong (x=36, y=40, rolling right)
    LD HL, BRL_SPAWN_T
    DEC (HL)
    JR NZ, .ub_loop
    LD (HL), 85
    LD IX, RAM_BARRELS
    LD B, 6
.sp_b:
    LD A, (IX+0)
    OR A
    JR Z, .sp_do
    LD DE, 8
    ADD IX, DE
    DJNZ .sp_b
    JR .ub_loop
.sp_do:
    LD (IX+0), 1
    LD (IX+1), 36
    LD (IX+2), 40
    LD (IX+3), 1
    LD (IX+4), 0
    LD (IX+5), 0

.ub_loop:
    LD IX, RAM_BARRELS
    LD B, 6
.bl_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .bl_next

    ; Check girder beneath barrel center
    LD A, (IX+1)
    ADD A, 4
    LD B, A
    LD A, (IX+2)
    ADD A, 8
    LD C, A
    CALL DK_GET_TILE
    CP 12                   ; Sloped steel girder (tiles 12..16)?
    JR NC, .bl_roll_s
    CP 2                    ; Rolling across top of a ladder?
    JR Z, .bl_roll_l
    ; Falling down gap!
    LD A, (IX+2)
    ADD A, 2
    LD (IX+2), A
    LD (IX+4), 1            ; mark falling
    JR .bl_col

.bl_roll_s:
    ; Smoothly follow the 1px slope of girder tile (dy = A - 12)!
    SUB 12
    LD B, A
    LD A, (IX+2)
    ADD A, 8
    AND $F8
    ADD A, B
    SUB 8
    LD (IX+2), A
.bl_roll_l:
    ; If just landed from a fall, reverse roll direction!
    LD A, (IX+4)
    OR A
    JR Z, .bl_mvx
    LD (IX+4), 0
    LD A, (IX+3)
    NEG
    LD (IX+3), A
.bl_mvx:
    LD A, (IX+1)
    ADD A, (IX+3)
    LD (IX+1), A
    ; Reached Oil Drum at bottom-left (y >= 164 && x <= 20)? Despawn!
    LD A, (IX+2)
    CP 164
    JR C, .bl_col
    LD A, (IX+1)
    CP 22
    JR NC, .bl_col
    LD (IX+0), 0
    JP .bl_next

.bl_col:
    ; Check Jump-Over Bonus (+100 pts)!
    LD A, (IX+5)
    OR A
    JR NZ, .bl_hit
    LD A, (PL_ON_GND)
    OR A
    JR NZ, .bl_hit
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .jdx
    NEG
.jdx:
    CP 6
    JR NC, .bl_hit
    LD A, (IX+2)
    SUB (PL_Y)
    CP 8
    JR C, .bl_hit
    CP 20
    JR NC, .bl_hit
    LD (IX+5), 1
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_JUMP
    CALL DK_LOG_PUSH

.bl_hit:
    ; Direct collision with Jumpman (|dx| < 6 && |dy| < 6)
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .hdx
    NEG
.hdx:
    CP 6
    JR NC, .bl_next
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .hdy
    NEG
.hdy:
    CP 6
    JR NC, .bl_next
    ; Hammer smash?!
    LD A, (PL_HAMMER)
    OR A
    JR Z, .pl_die
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 30
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_SMASH
    CALL DK_LOG_PUSH
    JR .bl_next

.pl_die:
    LD A, (PL_INV)
    OR A
    JR NZ, .bl_next
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .pd_ok
    LD A, 3
.pd_ok:
    LD (G_LIVES), A
    LD HL, MSG_HIT
    CALL DK_LOG_PUSH
    CALL DK_RESET_STAGE
    POP BC
    RET

.bl_next:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .bl_lp
    RET

DK_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    ; Sprite 0: Jumpman (White/Light Red!)
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_CLIMB)
    OR A
    JR Z, .jm_w
    LD (HL), 4              ; Climbing sprite
    JR .jm_c
.jm_w:
    LD A, (PL_DIR)
    ADD A, A
    LD B, A
    LD A, (PL_ON_GND)
    OR A
    JR Z, .jm_j
    LD A, (V_FRAME)
    AND 8
    JR Z, .jm_s
.jm_j:
    INC B
.jm_s:
    LD (HL), B
.jm_c:
    INC HL
    LD (HL), $0F            ; Crisp White Jumpman!
    INC HL

    ; Optional Sprite 1: Swinging Hammer above Jumpman!
    LD A, (PL_HAMMER)
    OR A
    JR Z, .no_hs
    LD A, (PL_Y)
    SUB 9
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD (HL), 7
    INC HL
    LD (HL), $0B            ; Bright Yellow Hammer!
    INC HL
.no_hs:
    ; Rolling Barrels (Yellow-Ochre $0A)
    LD IX, RAM_BARRELS
    LD B, 6
.sb_lp:
    LD A, (IX+0)
    OR A
    JR Z, .sb_n
    LD A, (IX+2)
    DEC A
    LD (HL), A
    INC HL
    LD A, (IX+1)
    LD (HL), A
    INC HL
    LD A, (V_FRAME)
    AND 4
    LD A, 5
    JR Z, .sb_p
    LD A, 6
.sb_p:
    LD (HL), A
    INC HL
    LD (HL), $0A            ; Warm Barrel Yellow-Brown!
    INC HL
.sb_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .sb_lp
    LD (HL), $D0
    RET

DK_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 36
    OTIR
    RET

; ============================================================================
; RIGHT 10-COL (80x192px) 3-BANK SIDE PANEL CANVAS (tiles 32..111 per bank)
; ============================================================================
SIDE_CALC_ADDR:
    LD A, C
    RRCA
    RRCA
    RRCA
    AND 7                   ; row_in_bank 0..7
    ADD A, A                ; *2
    LD E, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, E                ; *10 (0..70)
    ADD A, 32               ; +32 (32..102)
    LD E, A
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $0F                 ; tile_col 0..9
    ADD A, E                ; tile_id 32..111
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; tile_id * 8 ($0100..$0378)
    LD A, C
    AND 7
    OR L
    LD L, A
    LD A, C
    AND $C0
    RRCA
    RRCA
    RRCA                    ; (C>>6) * 8 = 0, 8, 16
    ADD A, RAM_PGT_MIR / 256
    ADD A, H
    LD H, A
    RET

SIDE_CLEAR_ALL:
    LD HL, RAM_PGT_MIR + $0100
    LD DE, RAM_PGT_MIR + $0101
    LD BC, 639
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $0900
    LD DE, RAM_PGT_MIR + $0901
    LD BC, 639
    LD (HL), 0
    LDIR
    LD HL, RAM_PGT_MIR + $1100
    LD DE, RAM_PGT_MIR + $1101
    LD BC, 639
    LD (HL), 0
    LDIR
    RET

SIDE_UPLOAD_BANK:
    ; Upload 640B (80 tiles: 32..111) for bank A (0..2)
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    INC A
    LD H, A
    LD L, 0
    DI
    CALL VDP_SET_WR
    LD A, D
    ADD A, (RAM_PGT_MIR / 256) + 1
    LD H, A
    LD L, 0
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    LD B, 128
    OTIR
    EI
    RET

SIDE_CLEAR_RECT:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
.scr_y:
    PUSH BC
    PUSH DE
    CALL SIDE_CALC_ADDR
    LD B, D
    LD DE, 8
.scr_x:
    LD (HL), 0
    ADD HL, DE
    DJNZ .scr_x
    POP DE
    POP BC
    INC C
    DEC E
    JR NZ, .scr_y
    RET

SIDE_DRAW_HLINE:
    LD (TMP_5), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    CALL SIDE_CALC_ADDR
    LD B, D
    LD DE, 8
    LD A, (TMP_5)
.shl:
    LD (HL), A
    ADD HL, DE
    DJNZ .shl
    RET

SIDE_SET_ROW_COL:
    ; A = row (0..23), E = color byte (applies to all 10 cols of right panel)
    PUSH DE
    LD C, A
    AND 7
    ADD A, A
    LD L, A
    ADD A, A
    ADD A, A
    ADD A, L                ; row_in_bank * 10
    ADD A, 32
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND $18
    ADD A, VRAM_PCT0 / 256
    ADD A, H
    LD H, A
    POP DE
    LD A, E
    LD BC, 80               ; 10 tiles * 8B
    DI
    CALL VDP_FILLVM
    EI
    RET

SIDE_DRAW_STR:
    LD A, (HL)
    OR A
    RET Z
    PUSH HL
    CALL SIDE_PLOT_CHAR
    POP HL
    INC HL
    JR SIDE_DRAW_STR

SIDE_PLOT_CHAR:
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
    CP 74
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
    CALL SIDE_CALC_ADDR
    POP DE
    LD A, (HL)
    OR D
    LD (HL), A
    LD A, E
    OR A
    JR Z, .nr2
    LD A, B
    CP 72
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

SIDE_UPLOAD_16B:
    LD A, B
    AND $F8
    LD B, A
    LD A, C
    AND $F8
    LD C, A
    CALL SIDE_CALC_ADDR
    PUSH HL
    LD A, H
    SUB RAM_PGT_MIR / 256
    LD H, A
    DI
    CALL VDP_SET_WR
    POP HL
    LD C, VDP_DATA
    LD B, 16
    OTIR
    EI
    RET

DK_INIT_SIDE_PANEL:
    CALL SIDE_CLEAR_ALL
    LD A, $E1
    LD HL, VRAM_PCT0 + 256
    LD BC, 640
    DI
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT1 + 256
    LD BC, 640
    CALL VDP_FILLVM
    LD A, $E1
    LD HL, VRAM_PCT2 + 256
    LD BC, 640
    CALL VDP_FILLVM
    EI

    LD A, 1
    LD E, $91               ; Red title!
    CALL SIDE_SET_ROW_COL
    LD A, 2
    LD E, $71               ; Cyan [60FPS]
    CALL SIDE_SET_ROW_COL
    LD A, 4
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 5
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 7
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 8
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 10
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 11
    LD E, $B1
    CALL SIDE_SET_ROW_COL
    LD A, 13
    LD E, $71
    CALL SIDE_SET_ROW_COL
    LD A, 17
    LD E, $F1
    CALL SIDE_SET_ROW_COL
    LD A, 19
    LD E, $71
    CALL SIDE_SET_ROW_COL

    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 24
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 98
    CALL SIDE_DRAW_HLINE
    LD A, $FF
    LD B, 0
    LD D, 9
    LD C, 148
    CALL SIDE_DRAW_HLINE

    LD HL, STR_TITLE
    LD B, 4
    LD C, 9
    CALL SIDE_DRAW_STR
    LD HL, STR_BADGE
    LD B, 4
    LD C, 17
    CALL SIDE_DRAW_STR
    LD HL, STR_SCORE
    LD B, 4
    LD C, 33
    CALL SIDE_DRAW_STR
    LD HL, STR_STAGE
    LD B, 4
    LD C, 57
    CALL SIDE_DRAW_STR
    LD HL, STR_LIVES
    LD B, 4
    LD C, 81
    CALL SIDE_DRAW_STR
    LD HL, STR_LOGHDR
    LD B, 4
    LD C, 105
    CALL SIDE_DRAW_STR

    LD HL, STR_CTRL
    LD B, 4
    LD C, 153
    CALL SIDE_DRAW_STR
    LD HL, STR_K1
    LD B, 4
    LD C, 163
    CALL SIDE_DRAW_STR
    LD HL, STR_K2
    LD B, 4
    LD C, 172
    CALL SIDE_DRAW_STR
    LD HL, STR_K3
    LD B, 4
    LD C, 181
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

DK_DRAW_HUD_STATS:
    LD B, 0
    LD D, 9
    LD C, 40
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 9
    LD C, 64
    LD E, 8
    CALL SIDE_CLEAR_RECT
    LD B, 0
    LD D, 9
    LD C, 88
    LD E, 8
    CALL SIDE_CLEAR_RECT

    LD A, (G_SCORE)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 8
    LD C, 41
    CALL SIDE_DRAW_STR
    LD HL, STR_ZERO
    LD B, 23
    LD C, 41
    CALL SIDE_DRAW_STR

    LD A, (G_STAGE)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 65
    CALL SIDE_DRAW_STR

    LD A, (G_LIVES)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 8
    LD C, 89
    CALL SIDE_DRAW_STR

    LD A, 0
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    RET

DK_LOG_SHIFT_IN:
    PUSH HL
    LD HL, LOG_BUF_1
    LD DE, LOG_BUF_0
    LD BC, 24
    LDIR
    LD HL, LOG_BUF_2
    LD DE, LOG_BUF_1
    LD BC, 24
    LDIR
    POP HL
    LD DE, LOG_BUF_2
    LD BC, 23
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

DK_LOG_PUSH_INSTANT:
    CALL DK_LOG_SHIFT_IN
    XOR A
    LD (TW_ACTIVE), A
    LD B, 0
    LD D, 10
    LD C, 114
    LD E, 32
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 4
    LD C, 115
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 4
    LD C, 126
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_2
    LD B, 4
    LD C, 137
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    RET

DK_LOG_PUSH:
    CALL DK_LOG_SHIFT_IN
    LD B, 0
    LD D, 10
    LD C, 114
    LD E, 32
    CALL SIDE_CLEAR_RECT
    LD HL, LOG_BUF_0
    LD B, 4
    LD C, 115
    CALL SIDE_DRAW_STR
    LD HL, LOG_BUF_1
    LD B, 4
    LD C, 126
    CALL SIDE_DRAW_STR
    LD A, 1
    CALL SIDE_UPLOAD_BANK
    LD A, 2
    CALL SIDE_UPLOAD_BANK
    LD A, 1
    LD (TW_ACTIVE), A
    XOR A
    LD (TW_IDX), A
    LD (TW_TMR), A
    LD A, 4
    LD (TW_X), A
    LD A, 137
    LD (TW_Y), A
    RET

DK_LOG_TICK:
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
    LD A, (TW_Y)
    LD C, A
    POP AF
    PUSH AF
    CALL SIDE_PLOT_CHAR
    LD A, B
    LD (TW_X), A
    LD HL, TW_IDX
    INC (HL)
    LD A, (TMP_0)
    LD B, A
    LD A, (TW_Y)
    LD C, A
    CALL SIDE_UPLOAD_16B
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

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_JMP), A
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
    LD (V_KEY_JMP), A
.ns:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .nj
    LD A, 1
    LD (V_KEY_JMP), A
.nj:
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
    LD (V_KEY_JMP), A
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

PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JR Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JR Z, .s6
    CP 1
    JR Z, .s1
    CP 3
    JR Z, .s3
    LD A, 4
    LD E, $80
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1: ; Jump!
    LD A, 4
    LD E, $48
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 9
    CALL PSG_OUT
    RET
.s3: ; Bonus / Smash / Clear!
    LD A, 4
    LD E, $22
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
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

STR_TITLE:  DB "DKONG 8X8", 0
STR_BADGE:  DB "[60FPS]", 0
STR_SCORE:  DB "SCORE", 0
STR_STAGE:  DB "STAGE", 0
STR_LIVES:  DB "LIVES", 0
STR_ZERO:   DB "0", 0
STR_LOGHDR: DB "25M LOG", 0
STR_CTRL:   DB "CONTROLS", 0
STR_K1:     DB "[L/R] WALK", 0
STR_K2:     DB "[U/D] LADDER", 0
STR_K3:     DB "[Z/SP] JUMP", 0

MSG_B1:     DB "> 25M GIRDER", 0
MSG_B2:     DB "> DODGE BARREL", 0
MSG_B3:     DB "> SAVE HER!", 0
MSG_JUMP:   DB "> JUMP +100!", 0
MSG_HAMMER: DB "> HAMMER ON!", 0
MSG_SMASH:  DB "> SMASH +300!", 0
MSG_HIT:    DB "> HIT! RETRY", 0
MSG_CLEAR:  DB "> STAGE CLEAR!", 0

DATA_STAGE_PNT:
{pnt_asm}

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/fixed_assets/dkong_pgt.bin"
DATA_PCT:
    INCBIN "build/fixed_assets/dkong_pct.bin"
DATA_SGT:
    INCBIN "build/fixed_assets/dkong_sgt.bin"
"""

def build_fixed_all():
    for fname, src in [("pj06_joust.rom", make_joust_z80()), ("pj06_dkong.rom", make_dkong_z80())]:
        asm_path = os.path.join(BASE_DIR, "build", fname.replace(".rom", ".asm"))
        with open(asm_path, "w") as f: f.write(src)
        asm = Z80Assembler(base_dir=BASE_DIR)
        rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
        rom_path = os.path.join(BASE_DIR, "build", fname)
        with open(rom_path, "wb") as f: f.write(rom)
        print(f"Built {fname}: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_fixed_all()
