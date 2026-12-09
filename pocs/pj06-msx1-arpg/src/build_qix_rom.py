#!/usr/bin/env python3
"""
PJ06 WAVE 8 #3 Rev 2 (ROM #102) — QIX TERRITORY 86 (build/pj06_qix.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - AUTHENTIC REAL-TIME FLOOD-FILL TERRITORY CAPTURE + PREDATORY QIX + BURNING FUSE:
      * 30x14 (420-cell) Capture Arena surrounded by Safe Border Frame.
      * Venture into the void to draw a glowing Yellow Fuse Trail, reconnect to any safe border
        to execute an instant 1-frame in-place pointer-stack Flood-Fill (Royal Blue or 2X Gold Bonus
        when holding [Z/SPACE] Fast-Draw!).
      * REV 2 PREDATORY WHIPPING QIX:
          - 2-segment geometric QIX (Magenta Head + trailing Cyan Whip Ribbon lagging 6 frames)
            patrols chaotically while you are safe, then ACTIVELY HUNTS & LUNGES at your player
            and active fuse trail the moment you leave the border (DRAWING == 1)!
          - BOTH the QIX Head and trailing Whip Segment snap your fuse on contact!
      * REV 2 AUTHENTIC ARCADE BURNING FUSE (tile 5: QX_BURN):
          - Records your exact drawn trail in FUSE_PATH ($C800, up to 128 cells).
          - Hesitate/stall while drawing (>=24 frames) -> the fuse IGNITES at your entry point
            and races along your line in Crimson/Gold sparks! Keep moving to outrun it to safety,
            or lose 1 life if the burning spark catches you!
      * Pure-Transfer VBlank DI (< 11,500T) for 100% locked 60.0 FPS!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def make_qix_z80():
    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$CEFF) — 256B ALIGNED FOR ULTRA-FAST FLOOD FILL!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 QIX Arena, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 500T during VBlank!)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited <=16 HUD tiles)

V_FRAME     EQU $C500
RNG_SEED    EQU $C501
G_MODE      EQU $C502       ; 0=PLAY, 1=STAGE_CLEAR, 2=GAME_OVER
STAGE_NUM   EQU $C503       ; 1..9
PL_LIVES    EQU $C504       ; 3..0
PL_COL      EQU $C505       ; 0..31
PL_ROW      EQU $C506       ; 0..15
START_COL   EQU $C507       ; Safe return pos if fuse snapped!
START_ROW   EQU $C508
DRAWING     EQU $C509       ; 0=on safe border, 1=drawing fuse in void!
FAST_DRAW   EQU $C50A       ; 1 if [Z/SPACE] held during draw -> Gold Bonus fill!
PL_MV_CD    EQU $C50B

; QIX Predatory 2-Segment Whip Entity
QX_X        EQU $C50C       ; Head pixel X (12..232)
QX_Y        EQU $C50D       ; Head pixel Y (12..108)
QX_VX       EQU $C50E       ; signed (-2..+2)
QX_VY       EQU $C50F       ; signed (-2..+2)
QX_TURN_CD  EQU $C510
QX2_X       EQU $C511       ; Trailing Whip Segment X (lags 6 frames behind head!)
QX2_Y       EQU $C512       ; Trailing Whip Segment Y
QX_HIDX     EQU $C513       ; Ring buffer head index (0..7)

; Border Sparx patrolling outer perimeter (0..91)
SPX_IDX     EQU $C514

; Territory Stats (Total inner cells = 30 x 14 = 420!)
CLAIMED_CNT EQU $C516       ; 2B (0..420)
AREA_PCT    EQU $C518       ; 0..100%
SCORE       EQU $C51A       ; 2B

; Authentic Arcade Burning Fuse State
FUSE_LEN    EQU $C51C       ; 0..127 cells in FUSE_PATH
FUSE_STALL  EQU $C51D       ; consecutive idle frames while DRAWING==1
BURN_ACTIVE EQU $C51E       ; 0=unlit, 1=BURNING FUSE CHASING PLAYER!
BURN_IDX    EQU $C51F       ; next index along FUSE_PATH to burn
BURN_CD     EQU $C520       ; countdown frames to next burn step
BURN_X      EQU $C521       ; current burning spark pixel X
BURN_Y      EQU $C522       ; current burning spark pixel Y

MSG_ID      EQU $C523
BG_DIRTY    EQU $C524
BG_READY    EQU $C525
HUD_DIRTY   EQU $C526       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C527
HUD_JOB_OFF EQU $C528       ; 2B

SFX_TMR     EQU $C52A
SFX_TYPE    EQU $C52B

K_L         EQU $C52C
K_R         EQU $C52D
K_U         EQU $C52E
K_D         EQU $C52F
K_FAST      EQU $C530       ; Z / SPACE
K_RST       EQU $C531       ; R
OLD_FAST    EQU $C532
OLD_RST     EQU $C533

TMP_0       EQU $C534
TMP_1       EQU $C535
FILL_TILE   EQU $C536       ; 3=Blue or 4=Gold Bonus
NEW_CELLS   EQU $C538       ; 2B count of cells claimed in latest fill!
PL_INVULN   EQU $C53A       ; Post-snap brief recovery guard (prevents triple insta-death!)
QX_HIST     EQU $C540       ; 16B ring buffer (8 x (x,y) pairs for trailing whip!)
LINE_STR    EQU $C560       ; 64B

; Live 32x16 Arena Grid ($C600..$C7FF = 512B):
;   0=Void, 1=SafeBorder, 2=YellowFuse, 3=BlueClaim, 4=GoldClaim, 5=BurningFuse
RAM_GRID    EQU $C600
; Active Fuse Trail Coordinate Buffer ($C800..$C8FF = 256B = 128 (col,row) pairs!)
FUSE_PATH   EQU $C800
; Flood-Fill Explicit Pointer Stack ($CA00..$CDFF = 1,024B -> 512 HL pointers!)
FILL_STK    EQU $CA00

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
    LD BC, 128
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    LD A, $7D
    LD (RNG_SEED), A
    CALL INIT_GAME

; ============================================================================
; LOCKED 60.0 FPS ZERO-LAG MAIN LOOP (VBlank DI <= 11,500T STRICTLY!)
; ============================================================================
MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL BLIT_SAT           ; 24B OTIR (~530T)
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
    CALL QIX_UPDATE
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
; INIT GAME & STAGE RESET
; ============================================================================
INIT_GAME:
    LD HL, 0
    LD (SCORE), HL
    LD A, 1
    LD (STAGE_NUM), A
    LD A, 3
    LD (PL_LIVES), A
    JP INIT_STAGE

INIT_STAGE:
    ; Clear RAM_GRID (512B) to Unclaimed Void (0)
    LD HL, RAM_GRID
    LD DE, RAM_GRID + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; Build Safe Border Frame (1) on Row 0, Row 15, Col 0, Col 31
    LD HL, RAM_GRID
    LD B, 32
.b0: LD (HL), 1
     INC HL
     DJNZ .b0
    LD HL, RAM_GRID + 15*32
    LD B, 32
.b1: LD (HL), 1
     INC HL
     DJNZ .b1
    LD HL, RAM_GRID + 32
    LD DE, 31
    LD B, 14
.bs: LD (HL), 1
     ADD HL, DE
     LD (HL), 1
     INC HL
     DJNZ .bs

    XOR A
    LD (G_MODE), A
    LD (DRAWING), A
    LD (FAST_DRAW), A
    LD (PL_MV_CD), A
    LD (AREA_PCT), A
    LD (MSG_ID), A
    LD (BG_READY), A
    LD (HUD_JOB_LEN), A
    LD (SPX_IDX), A
    LD (FUSE_LEN), A
    LD (FUSE_STALL), A
    LD (BURN_ACTIVE), A
    LD (BURN_IDX), A
    LD (BURN_CD), A
    LD (QX_HIDX), A
    LD (PL_INVULN), A
    LD HL, 0
    LD (CLAIMED_CNT), HL

    ; Player starts at bottom-center of safe frame (col=15, row=15)
    LD A, 15
    LD (PL_COL), A
    LD (START_COL), A
    LD (PL_ROW), A
    LD (START_ROW), A

    ; QIX starts near center of void (120, 52)
    LD A, 120
    LD (QX_X), A
    LD (QX2_X), A
    LD A, 52
    LD (QX_Y), A
    LD (QX2_Y), A
    LD A, 1
    LD (QX_VX), A
    LD (QX_VY), A
    LD A, 20
    LD (QX_TURN_CD), A

    ; Pre-fill QX_HIST (8 pairs of (120,52))
    LD HL, QX_HIST
    LD B, 8
.qh:
    LD (HL), 120
    INC HL
    LD (HL), 52
    INC HL
    DJNZ .qh

    ; Copy RAM_GRID -> RAM_PNT immediately
    LD HL, RAM_GRID
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

; Helper: (B=col 0..31, C=row 0..15) -> HL = RAM_GRID + row*32 + col
GET_GRID_HL:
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
    ADD A, $C6              ; RAM_GRID = $C600!
    LD H, A
    RET

; ============================================================================
; QIX TERRITORY ENGINE (PREDATORY HOMING QIX + BURNING FUSE!)
; ============================================================================
QIX_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .qu_m
    CALL INIT_GAME
    LD A, 1
    CALL PLAY_SFX
    RET

.qu_m:
    LD A, (G_MODE)
    OR A
    JR Z, .qu_play
    CP 1
    RET NZ                  ; GAME OVER -> press [R]
    LD A, (K_FAST)
    LD HL, OLD_FAST
    CALL EDGE_KEY
    OR A
    RET Z
    LD HL, STAGE_NUM
    INC (HL)
    LD A, 2
    CALL PLAY_SFX
    JP INIT_STAGE

.qu_play:
    LD A, (PL_INVULN)
    OR A
    JR Z, .qu_mv
    DEC A
    LD (PL_INVULN), A
.qu_mv:
    ; 1) Move Player Marker (every 4f normal, every 3f when [Z] Fast-Draw!)
    LD A, (PL_MV_CD)
    OR A
    JR Z, .pl_go
    DEC A
    LD (PL_MV_CD), A
    JP .chk_stall

.pl_go:
    LD A, (PL_COL)
    LD B, A
    LD A, (PL_ROW)
    LD C, A
    LD D, 0
    LD A, (K_L)
    OR A
    JR Z, .pm_r
    LD A, B
    OR A
    JR Z, .pm_u
    DEC B
    LD D, 1
    JR .pm_chk
.pm_r:
    LD A, (K_R)
    OR A
    JR Z, .pm_u
    LD A, B
    CP 31
    JR NC, .pm_u
    INC B
    LD D, 1
    JR .pm_chk
.pm_u:
    LD A, (K_U)
    OR A
    JR Z, .pm_d
    LD A, C
    OR A
    JP Z, .chk_stall
    DEC C
    LD D, 1
    JR .pm_chk
.pm_d:
    LD A, (K_D)
    OR A
    JP Z, .chk_stall
    LD A, C
    CP 15
    JP NC, .chk_stall
    INC C
    LD D, 1

.pm_chk:
    LD A, D
    OR A
    JP Z, .chk_stall
    CALL GET_GRID_HL
    LD A, (HL)              ; 0=Void, 1=SafeBorder, 2=YellowFuse, 3/4=Claimed, 5=BurningFuse
    CP 2
    JP Z, .chk_stall        ; Cannot cross own fuse trail!
    CP 3
    JP NC, .chk_stall       ; Cannot enter claimed fill or burning fuse!

    LD E, A                 ; save target cell (0 or 1)
    LD A, (K_FAST)
    OR A
    LD A, 4
    JR Z, .cd_s
    LD A, 3                 ; Fast-Draw moves 25% faster!
.cd_s:
    LD (PL_MV_CD), A

    LD A, E
    OR A
    JR NZ, .hit_border
    ; Brief post-snap safety guard so holding arrow doesn't insta-reenter void!
    LD A, (PL_INVULN)
    OR A
    JP NZ, .chk_stall

    ; STEPPED INTO UNCLAIMED VOID (0)! Start or extend yellow fuse!
    XOR A
    LD (FUSE_STALL), A      ; Reset hesitation timer while actively moving!
    LD A, (DRAWING)
    OR A
    JR NZ, .cont_dr
    ; Starting a fresh excursion from safe border!
    LD A, (PL_COL)
    LD (START_COL), A
    LD A, (PL_ROW)
    LD (START_ROW), A
    LD A, 1
    LD (DRAWING), A
    LD A, (K_FAST)
    LD (FAST_DRAW), A
    XOR A
    LD (FUSE_LEN), A
    LD (BURN_ACTIVE), A
    LD (BURN_IDX), A
    ; Make QIX immediately react & lock onto the player's new trail!
    LD A, 2
    LD (QX_TURN_CD), A
    PUSH HL
    LD A, 1                 ; "DRAWING FUSE!! QIX IS HUNTING YOUR LINE!!"
    CALL SET_MSG_A
    POP HL

.cont_dr:
    LD (HL), 2              ; Stamp glowing yellow fuse (tile 2)!
    ; Record (B=col, C=row) into FUSE_PATH[FUSE_LEN] if FUSE_LEN < 127
    LD A, (FUSE_LEN)
    CP 127
    JR NC, .fp_full
    PUSH HL
    LD L, A
    LD H, 0
    ADD HL, HL              ; *2
    LD DE, FUSE_PATH
    ADD HL, DE
    LD (HL), B
    INC HL
    LD (HL), C
    LD HL, FUSE_LEN
    INC (HL)
    POP HL
.fp_full:
    LD A, B
    LD (PL_COL), A
    LD A, C
    LD (PL_ROW), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 1
    CALL PLAY_SFX
    JP .upd_burn

.hit_border:
    LD A, B
    LD (PL_COL), A
    LD A, C
    LD (PL_ROW), A
    LD A, (DRAWING)
    OR A
    JP Z, .upd_qix
    ; CLOSED A LOOP!! EXECUTE INSTANT FLOOD-FILL TERRITORY CAPTURE!!
    XOR A
    LD (DRAWING), A
    LD (BURN_ACTIVE), A
    LD (FUSE_LEN), A
    LD (FUSE_STALL), A
    CALL CLAIM_TERRITORY
    LD A, (G_MODE)
    OR A
    RET NZ
    JP .upd_qix

    ; --- 1B) AUTHENTIC ARCADE BURNING FUSE (Chases stalled/hesitating player!) ---
.chk_stall:
    LD A, (DRAWING)
    OR A
    JP Z, .upd_qix
    LD HL, FUSE_STALL
    LD A, (HL)
    CP 250
    JR NC, .upd_burn
    INC (HL)
.upd_burn:
    LD A, (DRAWING)
    OR A
    JP Z, .upd_qix
    LD A, (BURN_ACTIVE)
    OR A
    JR NZ, .burn_step
    ; Ignite fuse if player pauses >= 24 frames (~0.40s) while drawing!
    LD A, (FUSE_STALL)
    CP 24
    JP C, .upd_qix
    LD A, (FUSE_LEN)
    OR A
    JP Z, .upd_qix
    LD A, 1
    LD (BURN_ACTIVE), A
    XOR A
    LD (BURN_IDX), A
    LD A, 2
    LD (BURN_CD), A
    LD A, 6                 ; "FUSE IGNITED!! RACE BACK TO SAFE BORDER!!"
    CALL SET_MSG_A
    LD A, 3
    CALL PLAY_SFX

.burn_step:
    LD HL, BURN_CD
    DEC (HL)
    JP NZ, .upd_qix
    ; Pace burn speed: blazing fast (every 4f) if stalled, steady chase (every 8f) while moving!
    LD A, (FUSE_STALL)
    CP 6
    LD A, 8
    JR C, .bs_cd
    LD A, 4
.bs_cd:
    LD (BURN_CD), A

    ; Advance BURN_IDX along FUSE_PATH!
    LD A, (BURN_IDX)
    LD HL, FUSE_LEN
    CP (HL)
    JR NC, .burned_dead     ; Burning spark reached player -> BOOM!!
    LD L, A
    LD H, 0
    ADD HL, HL
    LD DE, FUSE_PATH
    ADD HL, DE
    LD B, (HL)              ; col
    INC HL
    LD C, (HL)              ; row
    ; Save burning spark sprite coordinates!
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (BURN_X), A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD (BURN_Y), A
    ; Paint tile 5 (QX_BURN Crimson/Gold burning fuse!) onto RAM_GRID
    CALL GET_GRID_HL
    LD (HL), 5
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, BURN_IDX
    INC (HL)
    LD A, (HL)
    LD HL, FUSE_LEN
    CP (HL)
    JR C, .upd_qix
.burned_dead:
    LD A, 7                 ; "BURNING FUSE CAUGHT YOU!! -1 LIFE!"
    JP FUSE_SNAPPED_MSG

    ; --- 2) PREDATORY 2-SEGMENT WHIPPING QIX AI (Hunts Active Fuse & Player!) ---
.upd_qix:
    ; Push current (QX_X, QX_Y) into 8-entry ring buffer & read 6-frame lagging whip pos!
    LD A, (QX_HIDX)
    LD B, A
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, QX_HIST
    ADD HL, DE
    LD A, (QX_X)
    LD (HL), A
    INC HL
    LD A, (QX_Y)
    LD (HL), A
    ; Trailing whip reads entry (QX_HIDX + 2) & 7 (6 frames old!)
    LD A, B
    ADD A, 2
    AND 7
    ADD A, A
    LD E, A
    LD HL, QX_HIST
    ADD HL, DE
    LD A, (HL)
    LD (QX2_X), A
    INC HL
    LD A, (HL)
    LD (QX2_Y), A
    LD A, B
    INC A
    AND 7
    LD (QX_HIDX), A

    ; Direction update timer
    LD HL, QX_TURN_CD
    DEC (HL)
    JR NZ, .qx_mv

    ; IF DRAWING == 1 -> PREDATORY HOMING LUNGE AT PLAYER / ACTIVE FUSE!!
    LD A, (DRAWING)
    OR A
    JR Z, .qx_patrol

    ; Reset short aggressive re-aim timer (9..16 frames!)
    CALL NEXT_RNG
    AND 7
    ADD A, 9
    LD (QX_TURN_CD), A

    ; 1-in-4 turns add slight chaos so QIX curves around claimed walls instead of sticking!
    CALL NEXT_RNG
    AND 3
    JR Z, .qx_patrol_vel

    ; Compute target X = PL_COL*8, target Y = PL_ROW*8 -> predatory homing pursuit!
    ; Speed = +-1 (with 1-in-4 +-2 lunge bursts!) so QIX genuinely hunts without unfair insta-kill!
    CALL NEXT_RNG
    AND 3
    LD C, 1
    JR NZ, .h_sp
    LD C, 2
.h_sp:
    LD A, (PL_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (QX_X)
    CP B
    JR C, .h_xr
    LD A, C
    NEG
    JR .h_xs
.h_xr:
    LD A, C
.h_xs:
    LD (QX_VX), A

    LD A, (PL_ROW)
    ADD A, A
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (QX_Y)
    CP B
    JR C, .h_yd
    LD A, C
    NEG
    JR .h_ys
.h_yd:
    LD A, C
.h_ys:
    LD (QX_VY), A
    JR .qx_mv

.qx_patrol:
    CALL NEXT_RNG
    AND 15
    ADD A, 16
    LD (QX_TURN_CD), A
.qx_patrol_vel:
    CALL NEXT_RNG
    AND 3
    LD HL, QX_DIR_VX
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (HL)
    LD (QX_VX), A
    LD HL, QX_DIR_VY
    ADD HL, DE
    LD A, (HL)
    LD (QX_VY), A

.qx_mv:
    ; Candidate X
    LD A, (QX_X)
    LD HL, QX_VX
    ADD A, (HL)
    LD (TMP_0), A
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (QX_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GET_GRID_HL
    LD A, (HL)
    CP 2                    ; HIT ACTIVE YELLOW FUSE!!
    JP Z, .qix_hit_fuse
    CP 5                    ; HIT BURNING FUSE!!
    JP Z, .qix_hit_fuse
    OR A
    JR Z, .qx_xok
    LD A, (QX_VX)
    NEG
    LD (QX_VX), A
    JR .qx_my
.qx_xok:
    LD A, (TMP_0)
    LD (QX_X), A

.qx_my:
    LD A, (QX_Y)
    LD HL, QX_VY
    ADD A, (HL)
    LD (TMP_1), A
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD C, A
    LD A, (QX_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD B, A
    CALL GET_GRID_HL
    LD A, (HL)
    CP 2
    JP Z, .qix_hit_fuse
    CP 5
    JP Z, .qix_hit_fuse
    OR A
    JR Z, .qx_yok
    LD A, (QX_VY)
    NEG
    LD (QX_VY), A
    JR .qx_whip_chk
.qx_yok:
    LD A, (TMP_1)
    LD (QX_Y), A

    ; ALSO CHECK TRAILING QIX WHIP SEGMENT + DIRECT PLAYER HIT WHILE DRAWING!!
.qx_whip_chk:
    LD A, (DRAWING)
    OR A
    JR Z, .upd_spx

    ; Check trailing QIX Whip Segment center (QX2_X+8, QX2_Y+8) against fuse tiles (2 or 5)!
    LD A, (QX2_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (QX2_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GET_GRID_HL
    LD A, (HL)
    CP 2
    JR Z, .qix_hit_fuse
    CP 5
    JR Z, .qix_hit_fuse

    ; Check QIX Head direct lunge proximity to Player Marker (|dx| < 12 && |dy| < 12)!
    LD A, (PL_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD B, A
    LD A, (QX_X)
    ADD A, 8
    SUB B
    BIT 7, A
    JR Z, .px_p
    NEG
.px_p:
    CP 11
    JR NC, .upd_spx
    LD A, (PL_ROW)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD B, A
    LD A, (QX_Y)
    ADD A, 8
    SUB B
    BIT 7, A
    JR Z, .py_p
    NEG
.py_p:
    CP 11
    JR C, .qix_hit_fuse

    ; --- 3) MOVE BORDER SPARX CLOCKWISE AROUND OUTER FRAME ---
.upd_spx:
    LD A, (V_FRAME)
    AND 3
    RET NZ
    LD A, (SPX_IDX)
    INC A
    CP 92
    JR C, .sx_s
    XOR A
.sx_s:
    LD (SPX_IDX), A
    CALL GET_SPARX_BC
    LD A, (PL_COL)
    CP B
    RET NZ
    LD A, (PL_ROW)
    CP C
    RET NZ
    LD A, 3
    JR FUSE_SNAPPED_MSG

.qix_hit_fuse:
    LD A, 3                 ; "FUSE SNAPPED BY QIX!! -1 LIFE! RETURNED TO BORDER!"

FUSE_SNAPPED_MSG:
    PUSH AF                 ; save msg id!
    ; O(FUSE_LEN) ultra-fast erase of ONLY drawn fuse cells (<1,500T vs 22,000T 512B scan!)
    LD A, (FUSE_LEN)
    OR A
    JR Z, .fs_done
    LD B, A
    LD DE, FUSE_PATH
.fs_l:
    PUSH BC
    LD A, (DE)
    LD B, A
    INC DE
    LD A, (DE)
    LD C, A
    INC DE
    CALL GET_GRID_HL
    LD (HL), 0
    POP BC
    DJNZ .fs_l
.fs_done:
    XOR A
    LD (DRAWING), A
    LD (BURN_ACTIVE), A
    LD (FUSE_LEN), A
    LD (FUSE_STALL), A
    LD A, 35                ; Brief recovery window so holding key doesn't insta-die again!
    LD (PL_INVULN), A
    ; Nudge QIX slightly away from bottom border if hovering right on player
    LD A, (QX_Y)
    CP 88
    JR C, .qx_ok_r
    LD A, 52
    LD (QX_Y), A
.qx_ok_r:
    LD A, (START_COL)
    LD (PL_COL), A
    LD A, (START_ROW)
    LD (PL_ROW), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 3
    CALL PLAY_SFX

    POP AF                  ; restore msg id!
    LD B, A
    LD HL, PL_LIVES
    DEC (HL)
    JR Z, .qx_dead
    LD A, B
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET
.qx_dead:
    LD A, 2                 ; GAME OVER!
    LD (G_MODE), A
    LD A, 5                 ; "GAME OVER!! PRESS [R] FOR NEW QIX TERRITORY RUN!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

; ============================================================================
; ULTRA-FAST IN-PLACE POINTER-STACK FLOOD FILL (1-FRAME 60.0 FPS!)
; Uses mark=9 so zero collision with tile 5 (QX_BURN)!
; ============================================================================
CLAIM_TERRITORY:
    ; 1) Convert BOTH Yellow Fuse (2) & Burning Fuse (5) -> Safe Border (1)!
    LD HL, 0
    LD (NEW_CELLS), HL
    LD HL, RAM_GRID + 32
    LD BC, 448
.ct_1:
    LD A, (HL)
    CP 2
    JR Z, .ct_1c
    CP 5
    JR NZ, .ct_1n
.ct_1c:
    LD (HL), 1
    PUSH HL
    LD HL, (NEW_CELLS)
    INC HL
    LD (NEW_CELLS), HL
    POP HL
.ct_1n:
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .ct_1

    ; 2) Seed from QIX live tile in RAM_GRID (fallback to first 0 cell if needed)
    LD A, (QX_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (QX_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GET_GRID_HL
    LD A, (HL)
    OR A
    JR Z, .ct_seed
    LD HL, RAM_GRID + 33
    LD BC, 446
.ct_fb:
    LD A, (HL)
    OR A
    JR Z, .ct_seed
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .ct_fb
    JR .ct_fill

.ct_seed:
    ; In-place mark 9 & push HL directly onto DE=FILL_STK!
    LD (HL), 9
    LD DE, FILL_STK
    LD A, L
    LD (DE), A
    INC DE
    LD A, H
    LD (DE), A
    INC DE

.bfs_l:
    LD A, E
    OR A
    JR NZ, .bfs_pop
    LD A, D
    CP $CA
    JR Z, .ct_fill
.bfs_pop:
    DEC DE
    LD A, (DE)
    LD H, A
    DEC DE
    LD A, (DE)
    LD L, A

    ; Right (HL+1)
    INC HL
    LD A, (HL)
    OR A
    JR NZ, .b1
    LD (HL), 9
    LD A, L
    LD (DE), A
    INC DE
    LD A, H
    LD (DE), A
    INC DE
.b1:
    ; Left (HL-2 = orig-1)
    DEC HL
    DEC HL
    LD A, (HL)
    OR A
    JR NZ, .b2
    LD (HL), 9
    LD A, L
    LD (DE), A
    INC DE
    LD A, H
    LD (DE), A
    INC DE
.b2:
    ; Down (HL+33 = orig+32)
    LD BC, 33
    ADD HL, BC
    LD A, (HL)
    OR A
    JR NZ, .b3
    LD (HL), 9
    LD A, L
    LD (DE), A
    INC DE
    LD A, H
    LD (DE), A
    INC DE
.b3:
    ; Up (HL-64 = orig-32)
    LD BC, -64 & $FFFF
    ADD HL, BC
    LD A, (HL)
    OR A
    JR NZ, .bfs_l
    LD (HL), 9
    LD A, L
    LD (DE), A
    INC DE
    LD A, H
    LD (DE), A
    INC DE
    JR .bfs_l

.ct_fill:
    ; 3) Single pass over inner 448 cells: 0 -> FILL_TILE (claimed!), 9 -> 0 (QIX void!)
    LD A, (FAST_DRAW)
    OR A
    LD A, 3                 ; Royal Blue Fill
    JR Z, .cf_t
    LD A, 4                 ; Gold 2X Bonus Fill!
.cf_t:
    LD (FILL_TILE), A
    LD D, A
    LD HL, RAM_GRID + 32
    LD BC, 448
.cf_l:
    LD A, (HL)
    OR A
    JR Z, .cf_clm
    CP 9
    JR NZ, .cf_n
    LD (HL), 0              ; Restore QIX void!
    JR .cf_n
.cf_clm:
    LD (HL), D
    PUSH HL
    LD HL, (NEW_CELLS)
    INC HL
    LD (NEW_CELLS), HL
    POP HL
.cf_n:
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .cf_l

    ; 4) Update CLAIMED_CNT, SCORE, and exact AREA_PCT = (CLAIMED_CNT * 5) / 21!
    LD HL, (CLAIMED_CNT)
    LD DE, (NEW_CELLS)
    ADD HL, DE
    LD (CLAIMED_CNT), HL

    PUSH HL
    LD HL, (NEW_CELLS)
    ADD HL, HL              ; *2
    LD D, H
    LD E, L
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, DE              ; *10
    LD A, (FAST_DRAW)
    OR A
    JR Z, .sc_add
    ADD HL, HL              ; *20 Gold Bonus!
.sc_add:
    LD DE, (SCORE)
    ADD HL, DE
    LD (SCORE), HL
    POP HL

    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, HL
    ADD HL, DE              ; *5
    LD DE, 21
    LD B, 0
.pct_d:
    OR A
    SBC HL, DE
    JR C, .pct_ok
    INC B
    JR .pct_d
.pct_ok:
    LD A, B
    CP 100
    JR C, .pct_s
    LD A, 100
.pct_s:
    LD (AREA_PCT), A
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)

    LD A, (AREA_PCT)
    CP 75
    JR C, .ct_ok
    LD A, 1
    LD (G_MODE), A
    LD A, 4
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET
.ct_ok:
    LD A, 2
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET

; Compute Border Sparx tile (B=col, C=row) from SPX_IDX (0..91)
GET_SPARX_BC:
    LD A, (SPX_IDX)
    CP 31
    JR C, .sp_t
    SUB 31
    CP 15
    JR C, .sp_r
    SUB 15
    CP 31
    JR C, .sp_b
    SUB 31
    LD B, 0
    LD C, A
    LD A, 15
    SUB C
    LD C, A
    RET
.sp_t:
    LD B, A
    LD C, 0
    RET
.sp_r:
    LD B, 31
    LD C, A
    RET
.sp_b:
    LD C, A
    LD A, 31
    SUB C
    LD B, A
    LD C, 15
    RET

; ============================================================================
; HARDWARE SPRITES (Player + QIX Head + Lagging QIX Whip + Sparx/BurnSpark <=4!)
; ============================================================================
UPDATE_SAT:
    LD HL, RAM_SAT

    ; Sprite 0: Player Diamond Marker (White on safe border, Gold when drawing!)
    LD A, (PL_ROW)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD A, (PL_COL)
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD (HL), 0
    INC HL
    LD A, (DRAWING)
    OR A
    LD A, 15
    JR Z, .pm_c
    LD A, 11
.pm_c:
    LD (HL), A
    INC HL

    ; Sprite 1: QIX Head (16x16 Magenta oscillating star, flashes Red when hunting!)
    LD A, (QX_Y)
    LD (HL), A
    INC HL
    LD A, (QX_X)
    LD (HL), A
    INC HL
    LD A, (V_FRAME)
    AND 4
    LD A, 4
    JR Z, .q1p
    LD A, 8
.q1p:
    LD (HL), A
    INC HL
    LD A, (DRAWING)
    OR A
    LD A, 13                ; Magenta while patrolling
    JR Z, .q1c
    LD A, 8                 ; Aggressive Crimson Red when hunting your line!!
.q1c:
    LD (HL), A
    INC HL

    ; Sprite 2: QIX Trailing Whip Segment (6-frame lagging Cyan energy ribbon!)
    LD A, (QX2_Y)
    LD (HL), A
    INC HL
    LD A, (QX2_X)
    LD (HL), A
    INC HL
    LD A, (V_FRAME)
    AND 4
    LD A, 8
    JR Z, .q2p
    LD A, 4
.q2p:
    LD (HL), A
    INC HL
    LD (HL), 7              ; Glowing Cyan whip!
    INC HL

    ; Sprite 3: Burning Fuse Spark (when BURN_ACTIVE==1) OR Border Sparx (normal)!
    ; Guarantees strictly max_spr/line <= 4 (ZERO hardware sprite dropout ever!)
    LD A, (BURN_ACTIVE)
    OR A
    JR Z, .sp_spx
    LD A, (BURN_Y)
    LD (HL), A
    INC HL
    LD A, (BURN_X)
    LD (HL), A
    INC HL
    LD (HL), 12             ; Blazing spark!
    INC HL
    LD A, (V_FRAME)
    AND 2
    LD A, 8                 ; Flickering Red/Yellow!
    JR Z, .sp_bc
    LD A, 11
.sp_bc:
    LD (HL), A
    INC HL
    JR .sat_end

.sp_spx:
    PUSH HL
    CALL GET_SPARX_BC
    POP HL
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (HL), A
    INC HL
    LD (HL), 12
    INC HL
    LD (HL), 8
    INC HL

.sat_end:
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
; EI-SIDE VDP SCHEDULER (Builds AT MOST ONE buffer per frame!)
; ============================================================================
PREPARE_NEXT_VDP:
    LD A, (BG_DIRTY)
    OR A
    JR Z, .p_hud
    LD A, (BG_READY)
    OR A
    JR NZ, .p_hud
    XOR A
    LD (BG_DIRTY), A
    LD HL, RAM_GRID
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    LD A, 1
    LD (BG_READY), A
    RET

.p_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, QX_R17
    BIT 1, (HL)
    JP NZ, QX_R18
    BIT 2, (HL)
    JP NZ, QX_R20L
    BIT 3, (HL)
    JP NZ, QX_R20R
    RET

QX_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NUM)
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (PL_LIVES)
    ADD A, '0'
    LD (LINE_STR + 11), A
    LD A, (AREA_PCT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 18
    CALL FMT3_TO_DE
    LD HL, (SCORE)
    LD DE, LINE_STR + 27
    CALL FMT4_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

QX_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (AREA_PCT)
    LD B, 0
.ab_d:
    CP 10
    JR C, .ab_ok
    SUB 10
    INC B
    JR .ab_d
.ab_ok:
    LD A, B
    OR A
    JR Z, .ab_c
    LD HL, LINE_STR + 10
.ab_f:
    LD (HL), '#'
    INC HL
    DJNZ .ab_f
.ab_c:
    LD HL, (CLAIMED_CNT)
    LD DE, LINE_STR + 28
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

QX_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

QX_R20R:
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
    ADD A, 29
    LD C, A
    LD A, (V_FRAME)
    XOR C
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
    LD (K_FAST), A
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
    LD (K_FAST), A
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
    JR Z, .s_clm
    CP 4
    JR Z, .s_win
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $50
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 8
    CALL PSG_OUT
    RET
.s_clm:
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
    LD E, 12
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

QX_DIR_VX:      DB 1, -1&$FF, 2, -2&$FF
QX_DIR_VY:      DB 2, -1&$FF, -1&$FF, 1

STR_R17_STATIC: DB "QIX 86  STG:1 LIFE:3 AREA:000% SCR:0000                 ", 0
STR_R18_STATIC: DB "CLAIM : GOAL:75% [..........] CELLS:000                 ", 0
TPL_R17_DYN:    DB "STG:1 LIFE:3 AREA:000% SCR:0000 ", 0
TPL_R18_DYN:    DB "GOAL:75% [..........] CELLS:000 ", 0
STR_CTRL:       DB "ARROWS:CARVE  HOLD [Z]:FAST 2X GOLD  DON'T STALL! [R]   ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7
M_0:            DB "CARVE VOID & RECONNECT! BEWARE HUNTING QIX & FUSE BURN! ", 0
M_1:            DB "QIX IS HUNTING YOUR LINE!! KEEP MOVING OR FUSE IGNITES! ", 0
M_2:            DB "TERRITORY FLOOD-FILLED!! KEEP CARVING TO 75% GOAL!      ", 0
M_3:            DB "FUSE SNAPPED BY QIX!! -1 LIFE! RETURNED TO SAFE BORDER! ", 0
M_4:            DB "75%+ TERRITORY CLAIMED!! STAGE CLEAR!! [Z/SPC] NEXT!    ", 0
M_5:            DB "GAME OVER!! PRESS [R] FOR A NEW QIX TERRITORY RUN!      ", 0
M_6:            DB "FUSE IGNITED!! RED SPARK CHASING YOU — CLOSE THE LOOP!! ", 0
M_7:            DB "BURNING FUSE CAUGHT YOU!! -1 LIFE! KEEP MOVING IN VOID! ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave8_assets/qx_pgt.bin"
DATA_PCT:
    INCBIN "build/wave8_assets/qx_pct.bin"
DATA_PGT2:
    INCBIN "build/wave8_assets/qx_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave8_assets/qx_pct2.bin"
DATA_SGT:
    INCBIN "build/wave8_assets/qx_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave8_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave8_assets/font4x8_r.bin"
"""


def build_qix():
    src = make_qix_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_qix.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_qix.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_qix.rom (QIX TERRITORY 86 Rev 2 — ROM #102): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_qix()
