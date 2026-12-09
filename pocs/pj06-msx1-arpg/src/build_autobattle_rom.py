#!/usr/bin/env python3
"""
PJ06 WAVE 10 #4 (ROM #111!!) — TACTICS CHESS 86 (build/pj06_autobattle.rom)
MSX1 SCREEN 2 (256x192, 32KB Flat ROM, LOCKED 60.0 FPS on real 3.58MHz Z80, 0 Color Clash):
  - AUTHENTIC AUTO-BATTLER / AUTO CHESS ENGINE (TFT / DOTA AUTO CHESS STYLE!):
      * Centered 8x4 Tactical Arena Chessboard (Cols 8..23, Rows 4..11 — each cell 2x2 tiles!)
        framed by Golden Arena Pillars!
      * TWO-PHASE AUTO-CHESS LOOP:
          1) PREP PHASE:
             - [ARROWS] Move Golden 16x16 Deployment Cursor across your 4x4 Blue half (x=0..3, y=0..3)!
             - [X] Cycle Shop Hero: KNIGHT (3G Tank) -> ARCHER (4G Ranged) -> MAGE (5G High-DMG!)
             - [Z/SPACE] Buy & Deploy Hero — placing a matching hero onto an existing 1-Star hero
               triggers an instant 2-STAR GOLD UPGRADE (2x HP & ATK!!)!
             - [C] START AUTO-BATTLE!!
          2) BATTLE PHASE (100% Autonomous Real-Time Auto-Chess Combat!):
             - Deployed Blue Heroes & Escalating Enemy Red Waves (Rounds 1..5, culminating in the
               RED DRAGON BOSS!) automatically march, acquire closest targets, fire ranged
               arrows/fireballs (live HW projectile sprite + impact flash!), and clash until KO!
             - Win a round -> earn +7G income, restore your surviving/deployed formation, and advance!
      * Pure-Transfer VBlank DI (< 11,500T), max_spr/line <= 2 -> 100% LOCKED 60.0 FPS!
"""
import os
import sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler
from build_pong_breakout_roms import COMMON_HDR, COMMON_TAIL


def make_autobattle_z80():
    return COMMON_HDR + r"""
; ============================================================================
; RAM MEMORY MAP ($C000..$C8FF) — AUTO-BATTLER / AUTO CHESS ENGINE!
; ============================================================================
RAM_PNT     EQU $C000       ; 768B (rows 0..15 = 32x16 Arena Board, rows 16..23 = HUD)
RAM_SAT     EQU $C300       ; 32B  (Pre-built in EI, blitted in 450T during VBlank)
RAM_HUD_PAT EQU $C400       ; 128B (Pre-composited HUD patterns)

V_FRAME     EQU $C500
PHASE       EQU $C501       ; 0=PREP, 1=BATTLE, 2=CHAMPION_WIN, 3=DEFEAT
ROUND_NUM   EQU $C502       ; 1..5
GOLD        EQU $C503       ; 0..99G (starts at 10G!)
SHOP_ID     EQU $C504       ; 0=KNIGHT(3G), 1=ARCHER(4G), 2=MAGE(5G)
CUR_X       EQU $C505       ; Deployment board X (0..3)
CUR_Y       EQU $C506       ; Deployment board Y (0..3)
CUR_CD      EQU $C507
BLUE_ALIVE  EQU $C508
RED_ALIVE   EQU $C509

; Live Projectile & Impact Spark FX
PROJ_TMR    EQU $C50A
PROJ_X      EQU $C50B
PROJ_Y      EQU $C50C
PROJ_COL    EQU $C50D
HIT_TMR     EQU $C50E
HIT_BX      EQU $C50F       ; board X (0..7)
HIT_BY      EQU $C510       ; board Y (0..3)

MSG_ID      EQU $C512
BG_DIRTY    EQU $C513
BG_READY    EQU $C514
HUD_DIRTY   EQU $C515       ; b0=R17, b1=R18, b2=R20L, b3=R20R
HUD_JOB_LEN EQU $C516
HUD_JOB_OFF EQU $C518       ; 2B

SFX_TMR     EQU $C51A
SFX_TYPE    EQU $C51B

K_L         EQU $C520
K_R         EQU $C521
K_U         EQU $C522
K_D         EQU $C523
K_BUY       EQU $C524       ; Z / SPACE (Buy / Star-Up Hero!)
K_SHOP      EQU $C525       ; X (Cycle Shop Hero!)
K_FIGHT     EQU $C526       ; C (Start Auto-Battle!)
K_RST       EQU $C527       ; R (New Tournament)
OLD_BUY     EQU $C528
OLD_SHOP    EQU $C529
OLD_FIGHT   EQU $C52A
OLD_RST     EQU $C52B

TMP_0       EQU $C530
TMP_1       EQU $C531
LINE_STR    EQU $C560       ; 64B

; Saved Blue Roster (64B = 8 slots x 8B at $C600..$C63F, restored after each round!)
ROSTER_TBL  EQU $C600
; Active Battle Pieces (128B = 16 slots x 8B at $C680..$C6FF: 0..7 Blue, 8..15 Red!):
;   +0: class (0=empty, 1=Knight, 2=Archer, 3=Mage, 4=Orc, 5=Goblin, 6=DragonBoss)
;   +1: bx (0..7)
;   +2: by (0..3)
;   +3: hp
;   +4: atk
;   +5: rng (1=melee, 4=ranged!)
;   +6: act_cd
;   +7: star (1 or 2 -> 2-Star Gold Hero!)
PIECE_TBL   EQU $C680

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
    LD BC, 64
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI

    CALL INIT_TOURNAMENT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    CALL BLIT_SAT           ; 12B OTIR (~300T)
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
    CALL AUTO_UPDATE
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

; ============================================================================
; INIT AUTO-CHESS TOURNAMENT
; ============================================================================
INIT_TOURNAMENT:
    LD HL, ROSTER_TBL
    LD DE, ROSTER_TBL + 1
    LD BC, 63
    LD (HL), 0
    LDIR

    XOR A
    LD (PHASE), A
    LD (SHOP_ID), A
    LD (CUR_CD), A
    LD (PROJ_TMR), A
    LD (HIT_TMR), A
    LD (MSG_ID), A
    LD (BG_DIRTY), A
    LD (HUD_JOB_LEN), A

    LD A, 1
    LD (ROUND_NUM), A
    LD A, 10
    LD (GOLD), A
    LD A, 2
    LD (CUR_X), A
    LD A, 1
    LD (CUR_Y), A

    ; Starter Hero: 1 Blue Knight already on frontline (2,1)!
    LD HL, STARTER_ROSTER
    LD DE, ROSTER_TBL
    LD BC, 8
    LDIR

    CALL SETUP_PREP_BOARD
    CALL COMPOSE_BOARD_PNT
    LD A, 1
    LD (BG_READY), A
    LD A, $0F
    LD (HUD_DIRTY), A
    CALL UPDATE_SAT
    RET

; Load Blue Roster + Current Round's Red Enemy Wave onto PIECE_TBL!
SETUP_PREP_BOARD:
    LD HL, ROSTER_TBL
    LD DE, PIECE_TBL
    LD BC, 64
    LDIR
    LD HL, PIECE_TBL + 64
    LD DE, PIECE_TBL + 65
    LD BC, 63
    LD (HL), 0
    LDIR

    ; Copy current round enemy wave (32B = 4 Red enemies!) into PIECE_TBL+64!
    LD A, (ROUND_NUM)
    DEC A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; *32
    LD DE, WAVE_ENEMIES
    ADD HL, DE
    LD DE, PIECE_TBL + 64
    LD BC, 32
    LDIR
    RET

; ============================================================================
; PREP PHASE & AUTONOMOUS AUTO-BATTLE ENGINE
; ============================================================================
AUTO_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .au_fx
    JP INIT_TOURNAMENT

.au_fx:
    LD A, (PROJ_TMR)
    OR A
    JR Z, .t1
    DEC A
    LD (PROJ_TMR), A
.t1:
    LD A, (HIT_TMR)
    OR A
    JR Z, .au_ph
    DEC A
    LD (HIT_TMR), A
    LD A, 1
    LD (BG_DIRTY), A

.au_ph:
    LD A, (PHASE)
    OR A
    JP Z, .ph_prep
    CP 1
    JP Z, PH_BATTLE
    RET                     ; WIN/DEFEAT -> press [R]

    ; --- PHASE 0: PREP & DRAFT PHASE ---
.ph_prep:
    LD A, (CUR_CD)
    OR A
    JR Z, .cm_g
    DEC A
    LD (CUR_CD), A
    JR .pr_keys
.cm_g:
    LD D, 0
    LD A, (K_L)
    OR A
    JR Z, .cm_r
    LD A, (CUR_X)
    OR A
    JR Z, .cm_u
    DEC A
    LD (CUR_X), A
    LD D, 1
    JR .cm_u
.cm_r:
    LD A, (K_R)
    OR A
    JR Z, .cm_u
    LD A, (CUR_X)
    CP 3
    JR NC, .cm_u
    INC A
    LD (CUR_X), A
    LD D, 1
.cm_u:
    LD A, (K_U)
    OR A
    JR Z, .cm_d
    LD A, (CUR_Y)
    OR A
    JR Z, .cm_s
    DEC A
    LD (CUR_Y), A
    LD D, 1
    JR .cm_s
.cm_d:
    LD A, (K_D)
    OR A
    JR Z, .cm_s
    LD A, (CUR_Y)
    CP 3
    JR NC, .cm_s
    INC A
    LD (CUR_Y), A
    LD D, 1
.cm_s:
    LD A, D
    OR A
    JR Z, .pr_keys
    LD A, 6
    LD (CUR_CD), A

.pr_keys:
    ; [X] Cycle Shop Hero (0=Knight 3G, 1=Archer 4G, 2=Mage 5G)
    LD A, (K_SHOP)
    LD HL, OLD_SHOP
    CALL EDGE_KEY
    OR A
    JR Z, .pk_buy
    LD A, (SHOP_ID)
    INC A
    CP 3
    JR C, .sh_s
    XOR A
.sh_s:
    LD (SHOP_ID), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    LD A, 1
    CALL PLAY_SFX

.pk_buy:
    ; [Z/SPACE] Buy & Deploy Hero (or Star-Up existing matching hero to 2-STAR GOLD!!)
    LD A, (K_BUY)
    LD HL, OLD_BUY
    CALL EDGE_KEY
    OR A
    JR Z, .pk_fgt
    CALL TRY_BUY_HERO

.pk_fgt:
    ; [C] START AUTO-BATTLE!!
    LD A, (K_FIGHT)
    LD HL, OLD_FIGHT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 1
    LD (PHASE), A
    LD A, 3                 ; "AUTO-BATTLE LIVE!! WATCH YOUR SQUAD CLASH!!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 2
    CALL PLAY_SFX
    RET

TRY_BUY_HERO:
    ; Lookup cost (3, 4, 5)
    LD A, (SHOP_ID)
    ADD A, 3
    LD B, A                 ; B = cost
    LD A, (GOLD)
    CP B
    JR NC, .tb_ok
    LD A, 4                 ; "NOT ENOUGH GOLD!! PRESS [C] TO START AUTO-BATTLE!"
    CALL SET_MSG_A
    RET
.tb_ok:
    LD (TMP_0), A           ; save old gold
    LD A, B
    LD (TMP_1), A           ; save cost
    ; Check if cursor cell (CUR_X, CUR_Y) already has a Blue hero in ROSTER_TBL!
    LD IX, ROSTER_TBL
    LD B, 8
    LD HL, 0                ; first empty slot
.tb_sc:
    LD A, (IX+0)
    OR A
    JR NZ, .tb_occ
    LD A, H
    OR L
    JR NZ, .tb_nx
    PUSH IX
    POP HL
    JR .tb_nx
.tb_occ:
    LD A, (CUR_X)
    CP (IX+1)
    JR NZ, .tb_nx
    LD A, (CUR_Y)
    CP (IX+2)
    JR NZ, .tb_nx
    ; Same square! If same class AND star==1 -> 2-STAR GOLD UPGRADE!!
    LD A, (SHOP_ID)
    INC A
    CP (IX+0)
    RET NZ                  ; Different class occupies cell
    LD A, (IX+7)
    CP 2
    RET NC                  ; Already 2-Star!
    LD (IX+7), 2            ; 2-STAR GOLD UPGRADE!!
    LD A, (IX+3)
    ADD A, A
    LD (IX+3), A            ; 2x HP!
    LD A, (IX+4)
    ADD A, A
    LD (IX+4), A            ; 2x ATK!
    LD A, (TMP_0)
    LD HL, TMP_1
    SUB (HL)
    LD (GOLD), A
    CALL SETUP_PREP_BOARD
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 2                 ; "2-STAR GOLD HERO UPGRADE!! 2X HP & ATTACK!!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET
.tb_nx:
    LD DE, 8
    ADD IX, DE
    DJNZ .tb_sc

    ; Deploy fresh 1-Star hero into empty slot HL!
    LD A, H
    OR L
    RET Z                   ; Roster full (8/8)!
    PUSH HL
    POP IX
    LD A, (SHOP_ID)
    INC A                   ; class 1=Knight, 2=Archer, 3=Mage
    LD (IX+0), A
    LD A, (CUR_X)
    LD (IX+1), A
    LD A, (CUR_Y)
    LD (IX+2), A
    ; Lookup (hp, atk, rng) from HERO_STATS[SHOP_ID*3]
    LD A, (SHOP_ID)
    LD B, A
    ADD A, A
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, HERO_STATS
    ADD HL, DE
    LD A, (HL)
    LD (IX+3), A            ; HP
    INC HL
    LD A, (HL)
    LD (IX+4), A            ; ATK
    INC HL
    LD A, (HL)
    LD (IX+5), A            ; RNG
    LD (IX+6), 14           ; act_cd
    LD (IX+7), 1            ; 1-Star!
    LD A, (TMP_0)
    LD HL, TMP_1
    SUB (HL)
    LD (GOLD), A
    CALL SETUP_PREP_BOARD
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 1                 ; "HERO DEPLOYED!! PLACE SAME CLASS ON TOP TO 2-STAR!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    RET

    ; --- PHASE 1: AUTONOMOUS REAL-TIME AUTO-BATTLE!! ---
PH_BATTLE:
    LD IX, PIECE_TBL
    LD B, 16
    LD C, 0                 ; blue alive count
    LD D, 0                 ; red alive count
.bt_l:
    LD A, (IX+0)
    OR A
    JR Z, .bt_nx
    ; Count alive by side (B > 8 -> Blue, B <= 8 -> Red)
    LD A, B
    CP 9
    JR C, .bt_cr
    INC C
    JR .bt_st
.bt_cr:
    INC D
.bt_st:
    PUSH BC
    PUSH DE
    CALL STEP_PIECE_IX
    POP DE
    POP BC
.bt_nx:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DEC B
    JP NZ, .bt_l

    LD A, C
    LD (BLUE_ALIVE), A
    LD A, D
    LD (RED_ALIVE), A

    ; Check Round Victory (RED_ALIVE == 0) or Defeat (BLUE_ALIVE == 0)!
    LD A, D
    OR A
    JR Z, .round_win
    LD A, C
    OR A
    RET NZ
    ; ROUND LOST -> DEFEAT!
    LD A, 3
    LD (PHASE), A
    LD A, 7                 ; "SQUAD DEFEATED!! PRESS [R] FOR A NEW TOURNAMENT!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

.round_win:
    LD A, (ROUND_NUM)
    CP 5
    JR C, .nx_rnd
    ; WON ALL 5 ROUNDS -> CHAMPION!!
    LD A, 2
    LD (PHASE), A
    LD A, 6                 ; "DRAGON BOSS SLAIN!! AUTO-CHESS CHAMPION!! [R] NEW!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    LD A, 4
    CALL PLAY_SFX
    RET
.nx_rnd:
    INC A
    LD (ROUND_NUM), A
    LD A, (GOLD)
    ADD A, 7                ; +7G Round Win Income!
    CP 99
    JR C, .gs_c
    LD A, 99
.gs_c:
    LD (GOLD), A
    XOR A
    LD (PHASE), A           ; Back to PREP PHASE!
    CALL SETUP_PREP_BOARD
    LD A, 1
    LD (BG_DIRTY), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 5                 ; "ROUND WON!! +7G INCOME! DRAFT & PRESS [C] FIGHT!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    RET

; Autonomous AI for 1 Piece at IX (B>8 = Blue, B<=8 = Red -> passed in B!)
STEP_PIECE_IX:
    LD A, (IX+6)
    OR A
    JR Z, .sp_go
    DEC (IX+6)
    RET
.sp_go:
    LD (IX+6), 22           ; Crisp auto-chess combat tempo (~2.7 actions/sec!)
    ; Determine enemy table pointer (Blue scans PIECE_TBL+64, Red scans PIECE_TBL)
    LD A, B
    CP 9
    JR C, .sp_er
    LD IY, PIECE_TBL + 64
    JR .sp_fnd
.sp_er:
    LD IY, PIECE_TBL
.sp_fnd:
    ; Find closest alive opponent (Manhattan dist = |dx|+|dy|)
    LD C, $FF               ; best dist
    LD HL, 0                ; best target ptr
    LD B, 8
.fn_l:
    LD A, (IY+0)
    OR A
    JR Z, .fn_n
    LD A, (IX+1)
    SUB (IY+1)
    BIT 7, A
    JR Z, .dxp
    NEG
.dxp:
    LD E, A
    LD A, (IX+2)
    SUB (IY+2)
    BIT 7, A
    JR Z, .dyp
    NEG
.dyp:
    ADD A, E                ; Manhattan dist
    CP C
    JR NC, .fn_n
    LD C, A
    PUSH IY
    POP HL
.fn_n:
    LD DE, 8
    ADD IY, DE
    DJNZ .fn_l

    LD A, H
    OR L
    RET Z                   ; No target!
    PUSH HL
    POP IY                  ; IY = closest enemy!

    ; If dist C <= piece range (IX+5) -> ATTACK!!
    LD A, (IX+5)
    CP C
    JR C, .march_to_iy

    ; ATTACK TARGET IY!!
    LD A, (IY+1)
    LD (HIT_BX), A
    ADD A, A
    ADD A, 8
    ADD A, A
    ADD A, A
    ADD A, 4
    LD (PROJ_X), A
    LD A, (IY+2)
    LD (HIT_BY), A
    ADD A, A
    ADD A, 4
    ADD A, A
    ADD A, A
    ADD A, 4
    LD (PROJ_Y), A
    LD A, 7
    LD (PROJ_TMR), A
    LD (HIT_TMR), A
    LD A, (IX+0)
    CP 3
    LD A, 11                ; Gold/Arrow flash
    JR NZ, .pc_k
    LD A, 13                ; Magenta Mage Fireball!
.pc_k:
    LD (PROJ_COL), A
    LD A, (IY+3)
    SUB (IX+4)              ; HP -= ATK!
    JR C, .t_ko
    JR Z, .t_ko
    LD (IY+3), A
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    RET
.t_ko:
    LD (IY+0), 0            ; TARGET KO!!
    LD A, 1
    LD (BG_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    RET

.march_to_iy:
    ; Step 1 board cell toward target IY!
    LD D, (IX+1)
    LD E, (IX+2)
    LD A, D
    CP (IY+1)
    JR Z, .my_s
    JR C, .mx_r
    DEC D
    JR .my_s
.mx_r:
    INC D
.my_s:
    LD A, E
    CP (IY+2)
    JR Z, .m_put
    JR C, .my_d
    DEC E
    JR .m_put
.my_d:
    INC E
.m_put:
    LD (IX+1), D
    LD (IX+2), E
    LD A, 1
    LD (BG_DIRTY), A
    RET

; ============================================================================
; COMPOSE 32x16 ARENA BOARD (8x4 CHESSBOARD AT COLS 8..23, ROWS 4..11!)
; ============================================================================
COMPOSE_BOARD_PNT:
    ; Fill outer arena stone floor (tile 0)
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    ; Golden Arena Frame around Board (Rows 3 & 12 cols 7..24; Cols 7 & 24 rows 3..12)!
    LD HL, RAM_PNT + 3*32 + 7
    LD B, 18
.f0: LD (HL), 1
     INC HL
     DJNZ .f0
    LD HL, RAM_PNT + 12*32 + 7
    LD B, 18
.f1: LD (HL), 1
     INC HL
     DJNZ .f1
    LD HL, RAM_PNT + 4*32 + 7
    LD DE, 17
    LD B, 8
.fs: LD (HL), 1
     ADD HL, DE
     LD (HL), 1
     LD DE, 15
     ADD HL, DE
     LD DE, 17
     DJNZ .fs

    ; Draw 8x4 Checkered Chessboard (each cell is 2x2 tiles at col=8+bx*2, row=4+by*2)!
    LD C, 0                 ; by 0..3
.by_l:
    LD B, 0                 ; bx 0..7
.bx_l:
    LD A, B
    ADD A, C
    AND 1
    ADD A, 2                ; tile 2 (Light) or 3 (Dark)!
    CALL DRAW_CELL_2X2
    INC B
    LD A, B
    CP 8
    JR C, .bx_l
    INC C
    LD A, C
    CP 4
    JR C, .by_l

    ; Draw all 16 active pieces onto the chessboard!
    LD IX, PIECE_TBL
    LD B, 16
.dp_l:
    LD A, (IX+0)
    OR A
    JR Z, .dp_n
    ; Map class (1..6) + star(2 -> tile 7 Gold 2-Star!) -> tile ID!
    LD D, A
    LD A, (IX+7)
    CP 2
    JR NZ, .dp_c1
    LD A, 7                 ; 2-STAR GOLD HERO!!
    JR .dp_st
.dp_c1:
    LD A, D
    CP 4
    JR NC, .dp_red
    ADD A, 3                ; Blue 1..3 -> tile 4, 5, 6!
    JR .dp_st
.dp_red:
    ADD A, 4                ; Red 4..6 -> tile 8, 9, 10!
.dp_st:
    PUSH BC
    LD B, (IX+1)
    LD C, (IX+2)
    CALL DRAW_PIECE_CELL
    POP BC
.dp_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .dp_l

    ; Optional Hit Spark (tile 11)
    LD A, (HIT_TMR)
    OR A
    RET Z
    LD A, (HIT_BX)
    LD B, A
    LD A, (HIT_BY)
    LD C, A
    LD A, 11
    JP DRAW_PIECE_CELL

; Draw 2x2 background square tile A at board (B=bx 0..7, C=by 0..3)
DRAW_CELL_2X2:
    PUSH BC
    LD E, A
    LD A, C
    ADD A, A
    ADD A, 4                ; row = 4 + by*2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    ADD A, A
    ADD A, 8                ; col = 8 + bx*2
    OR L
    LD L, A
    LD A, H
    ADD A, $C0
    LD H, A
    LD (HL), E
    INC HL
    LD (HL), E
    LD BC, 31
    ADD HL, BC
    LD (HL), E
    INC HL
    LD (HL), E
    POP BC
    RET

; Stamp piece tile A cleanly centered on cell (B=bx, C=by) (top-left + bottom-right visual badge!)
DRAW_PIECE_CELL:
    PUSH BC
    LD E, A
    LD A, C
    ADD A, A
    ADD A, 4
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    ADD A, A
    ADD A, 8
    OR L
    LD L, A
    LD A, H
    ADD A, $C0
    LD H, A
    LD (HL), E
    INC HL
    LD (HL), E
    LD BC, 31
    ADD HL, BC
    LD (HL), E
    INC HL
    LD (HL), E
    POP BC
    RET

; ============================================================================
; HARDWARE SPRITES (16x16 Placement Cursor OR Flying Combat Shot <= 2!)
; ============================================================================
UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (PHASE)
    OR A
    JR NZ, .sat_bt

    ; PREP PHASE: Crisp 16x16 Golden Placement Cursor!
    LD A, (CUR_Y)
    ADD A, A
    ADD A, 4
    ADD A, A
    ADD A, A
    ADD A, A                ; (4 + CUR_Y*2)*8
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, 8
    ADD A, A
    ADD A, A
    ADD A, A                ; (8 + CUR_X*2)*8
    LD (IY+1), A
    LD (IY+2), 0            ; pat 0 = 16x16 Cursor Frame!
    LD (IY+3), 11           ; Bright Gold!
    LD (IY+4), $D0
    RET

.sat_bt:
    LD A, (PROJ_TMR)
    OR A
    JR Z, .sat_none
    LD A, (PROJ_Y)
    LD (IY+0), A
    LD A, (PROJ_X)
    LD (IY+1), A
    LD (IY+2), 4            ; pat 4 = Projectile / Spark!
    LD A, (PROJ_COL)
    LD (IY+3), A
    LD (IY+4), $D0
    RET
.sat_none:
    LD (IY+0), $D0
    RET

BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 12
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
    CALL COMPOSE_BOARD_PNT
    LD A, 1
    LD (BG_READY), A
    RET

.p_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, AB_R17
    BIT 1, (HL)
    JP NZ, AB_R18
    BIT 2, (HL)
    JP NZ, AB_R20L
    BIT 3, (HL)
    JP NZ, AB_R20R
    RET

; Row 17: "RND:1/5 GOLD:10G PHASE:PREP     "
AB_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (ROUND_NUM)
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (GOLD)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 13
    CALL FMT2_TO_DE
    LD A, (PHASE)
    OR A
    JR Z, .ph_ok
    LD HL, STR_FIGHT
    LD DE, LINE_STR + 23
    LD BC, 6
    LDIR
.ph_ok:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET

; Row 18: "KNIGHT (3G)  [Z]BUY [C]FIGHT!   "
AB_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (SHOP_ID)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, SHOP_NAMES
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, LINE_STR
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

AB_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET

AB_R20R:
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
    LD BC, 7
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_BUY), A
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
    LD (K_BUY), A
.r5x:
    BIT 5, B
    JR NZ, .r3c
    LD A, 1
    LD (K_SHOP), A
.r3c:
    LD A, 3
    CALL SNSMAT
    BIT 0, A
    JR NZ, .r4r
    LD A, 1
    LD (K_FIGHT), A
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
    JR Z, .s_win
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $28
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
    LD E, 14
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

; Hero Base Stats (hp, atk, rng): Knight(14,3,1), Archer(8,3,4), Mage(7,5,4)
HERO_STATS:     DB 14, 3, 1,   8, 3, 4,   7, 5, 4

; Starter Roster: 1 Blue Knight at (2, 1)
STARTER_ROSTER: DB 1, 2, 1, 14, 3, 1, 14, 1

; 5 Escalating Enemy Waves (4 slots x 8B = 32B per round):
;   class(4=Orc, 5=Goblin, 6=DragonBoss), bx(4..7), by(0..3), hp, atk, rng, cd, star
WAVE_ENEMIES:
    ; Round 1: 2 Orcs
    DB 4, 5, 1, 10, 2, 1, 20, 1
    DB 4, 5, 2, 10, 2, 1, 24, 1
    DB 0, 0, 0,  0, 0, 0,  0, 0
    DB 0, 0, 0,  0, 0, 0,  0, 0
    ; Round 2: 2 Orcs + 1 Goblin Ranger
    DB 4, 5, 0, 12, 2, 1, 18, 1
    DB 4, 5, 3, 12, 2, 1, 22, 1
    DB 5, 7, 1,  8, 3, 4, 24, 1
    DB 0, 0, 0,  0, 0, 0,  0, 0
    ; Round 3: 2 Orcs + 2 Goblin Rangers
    DB 4, 5, 1, 14, 3, 1, 18, 1
    DB 4, 5, 2, 14, 3, 1, 20, 1
    DB 5, 7, 0, 10, 3, 4, 22, 1
    DB 5, 7, 3, 10, 3, 4, 26, 1
    ; Round 4: Heavy Vanguard
    DB 4, 4, 1, 18, 4, 1, 16, 1
    DB 4, 4, 2, 18, 4, 1, 18, 1
    DB 5, 7, 1, 12, 4, 4, 20, 1
    DB 5, 7, 2, 12, 4, 4, 22, 1
    ; Round 5: FINAL RED DRAGON BOSS + Guards!
    DB 6, 6, 1, 36, 6, 4, 16, 1
    DB 4, 5, 0, 16, 3, 1, 18, 1
    DB 4, 5, 3, 16, 3, 1, 20, 1
    DB 5, 7, 2, 12, 4, 4, 22, 1

SHOP_NAMES:     DW SH_0, SH_1, SH_2
SH_0:           DB "KNIGHT (3G) "
SH_1:           DB "ARCHER (4G) "
SH_2:           DB "MAGE   (5G) "
STR_FIGHT:      DB "BATTLE"

STR_R17_STATIC: DB "CHESS86 RND:1/5 GOLD:10G PHASE:PREP                     ", 0
STR_R18_STATIC: DB "SHOP  : KNIGHT (3G)  [Z]BUY [C]FIGHT!                   ", 0
TPL_R17_DYN:    DB "RND:1/5 GOLD:10G PHASE:PREP     ", 0
TPL_R18_DYN:    DB "KNIGHT (3G)  [Z]BUY [C]FIGHT!   ", 0
STR_CTRL:       DB "ARROWS:PLACE  [Z]:BUY/2-STAR  [X]:SHOP  [C]:FIGHT!  [R] ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7
M_0:            DB "DRAFT HEROES ON LEFT HALF, THEN PRESS [C] AUTO-BATTLE!  ", 0
M_1:            DB "HERO DEPLOYED!! PLACE SAME CLASS ON TOP TO 2-STAR GOLD! ", 0
M_2:            DB "2-STAR GOLD HERO UPGRADE!! 2X HP & DOUBLE ATTACK!!      ", 0
M_3:            DB "AUTO-BATTLE LIVE!! WATCH YOUR SQUAD FIGHT AUTOMATICALLY!", 0
M_4:            DB "NOT ENOUGH GOLD!! PRESS [C] TO START THE AUTO-BATTLE!   ", 0
M_5:            DB "ROUND VICTORY!! +7G INCOME! DRAFT MORE HEROES & FIGHT!  ", 0
M_6:            DB "DRAGON BOSS SLAIN!! AUTO-CHESS CHAMPION!! [R] NEW RUN!  ", 0
M_7:            DB "SQUAD DEFEATED!! PRESS [R] FOR A NEW AUTO-CHESS RUN!    ", 0

""" + COMMON_TAIL + r"""
    ORG $8000
DATA_PGT:
    INCBIN "build/wave10_assets/ab_pgt.bin"
DATA_PCT:
    INCBIN "build/wave10_assets/ab_pct.bin"
DATA_PGT2:
    INCBIN "build/wave10_assets/ab_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave10_assets/ab_pct2.bin"
DATA_SGT:
    INCBIN "build/wave10_assets/ab_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave10_assets/font4x8.bin"
DATA_FONT4_R:
    INCBIN "build/wave10_assets/font4x8_r.bin"
"""


def build_autobattle():
    src = make_autobattle_z80()
    with open(os.path.join(BASE_DIR, "build", "pj06_autobattle.asm"), "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    with open(os.path.join(BASE_DIR, "build", "pj06_autobattle.rom"), "wb") as f:
        f.write(rom)
    c_end = max((i for i in range(0x4000) if rom[i] != 0), default=0) + 1
    d_end = max((i for i in range(0x4000, 0x8000) if rom[i] != 0), default=0x4000) - 0x4000 + 1
    tot = c_end + d_end
    print(f"Built pj06_autobattle.rom (TACTICS CHESS 86 — ROM #111!!): 32768B (used {tot}B = {tot/32768*100:.1f}%, free {32768-tot}B)")


if __name__ == "__main__":
    build_autobattle()
