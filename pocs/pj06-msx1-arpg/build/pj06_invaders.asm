; --- MSX1 BIOS & Hardware Ports ---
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

RAM_PNT     EQU $C000       ; 768B
RAM_INV     EQU $C300       ; 40B (5 rows x 8 cols; 1=alive, 0=dead)
RAM_BUNK    EQU $C340       ; 24B (4 bunkers x 6 blocks [3x2]; HP 0..3)

V_FRAME     EQU $C400
V_RNG       EQU $C402       ; 2B
G_MODE      EQU $C404       ; 0=TITLE, 1=PLAY, 2=HIT_WAIT, 3=WAVE_CLR, 4=GAMEOVER
G_WAVE      EQU $C405
G_LIVES     EQU $C406
G_SCORE     EQU $C408       ; 2B
G_HISCORE   EQU $C40A       ; 2B
G_ALIVE     EQU $C40C       ; 0..40 invaders remaining

INV_X       EQU $C40D       ; Formation top-left tile col (6..24)
INV_Y       EQU $C40E       ; Formation top-left tile row (4..14)
INV_DIR     EQU $C40F       ; 0=RIGHT, 1=LEFT
INV_ANIM    EQU $C410       ; 0 or 1
INV_TMR     EQU $C411       ; Step timer (speeds up as G_ALIVE drops!)
BEAT_IDX    EQU $C412       ; 0..3 iconic 4-note bass heartbeat
BEAT_TMR    EQU $C413

PL_X        EQU $C414       ; 48..192 (inside vertical portrait stage cols 6..25!)
SHOT_ACT    EQU $C415
SHOT_X      EQU $C416
SHOT_Y      EQU $C417
BOOM_TMR    EQU $C418
BOOM_C      EQU $C419
BOOM_R      EQU $C41A

UFO_ACT     EQU $C41C
UFO_X       EQU $C41D
UFO_TMR     EQU $C41E       ; 2B

BOMB_TBL    EQU $C424       ; 12B (3 bombs x 4B: active, x, y, pad)
WAIT_TMR    EQU $C430
G_DIRTY     EQU $C431
SFX_TMR     EQU $C432
SFX_TYPE    EQU $C433

K_L         EQU $C438
K_R         EQU $C439
K_A         EQU $C43A
K_ESC       EQU $C43B
OLD_A       EQU $C43C
OLD_ESC     EQU $C43D
TMP_0       EQU $C440
TMP_1       EQU $C441
TMP_2       EQU $C442
NUM_STR     EQU $C450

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
    LD B, $E2               ; SCREEN 2, 16x16 Sprites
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
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 160
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $48
    LD (HL), 0
    LDIR
    LD HL, $7C31
    LD (V_RNG), HL
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_INV_PNT
    DI
    CALL BLIT_PNT_FULL
    EI
.nd:
    CALL READ_INPUTS
    LD A, (K_ESC)
    LD HL, OLD_ESC
    CALL EDGE_KEY
    OR A
    JR Z, .dp
    CALL ENTER_TITLE
    JR .sn
.dp:
    LD A, (G_MODE)
    OR A
    JR Z, .mt
    CP 1
    JR Z, .mp
    CP 2
    JR Z, .mw
    CP 3
    JR Z, .mc
    CALL OVER_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.mp:
    CALL PLAY_UPDATE
    JR .sn
.mw:
    CALL HIT_WAIT_UPDATE
    JR .sn
.mc:
    CALL WAVE_CLR_UPDATE
.sn:
    CALL SOUND_UPDATE
    JP MAIN_LOOP

NEXT_RNG:
    LD HL, (V_RNG)
    LD A, H
    RRA
    LD A, L
    RRA
    XOR H
    LD H, A
    LD A, L
    RRA
    LD A, H
    RRA
    XOR L
    LD L, A
    LD (V_RNG), HL
    LD A, L
    RET

ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (G_WAVE), A
    LD (SHOT_ACT), A
    LD (UFO_ACT), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    LD A, 120
    LD (PL_X), A
    CALL INIT_BUNKERS
    CALL INIT_WAVE
    LD A, 1
    LD (G_DIRTY), A
    RET

START_GAME:
    XOR A
    LD (G_WAVE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    LD A, 120
    LD (PL_X), A
    CALL INIT_BUNKERS
    CALL INIT_WAVE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET

INIT_BUNKERS:
    LD HL, RAM_BUNK
    LD DE, RAM_BUNK + 1
    LD BC, 23
    LD (HL), 3              ; Full HP=3 for all 24 bunker sub-blocks (4 bunkers x 3x2)
    LDIR
    RET

INIT_WAVE:
    LD HL, RAM_INV
    LD DE, RAM_INV + 1
    LD BC, 39
    LD (HL), 1
    LDIR
    LD A, 40
    LD (G_ALIVE), A
    LD A, 7                 ; Centered inside vertical stage cols 6..25!
    LD (INV_X), A
    LD A, (G_WAVE)
    CP 4
    JR C, .iw_y
    LD A, 3
.iw_y:
    ADD A, 4                ; Start row 4..7
    LD (INV_Y), A
    XOR A
    LD (INV_DIR), A
    LD (INV_ANIM), A
    LD (SHOT_ACT), A
    LD (BOOM_TMR), A
    LD (UFO_ACT), A
    LD HL, 360
    LD (UFO_TMR), HL
    LD HL, BOMB_TBL
    LD DE, BOMB_TBL + 1
    LD BC, 11
    LD (HL), 0
    LDIR
    LD A, 32
    LD (INV_TMR), A
    RET

TITLE_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 1
    CALL PLAY_SFX
    CALL START_GAME
    RET

OVER_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 1
    CALL PLAY_SFX
    CALL START_GAME
    RET

HIT_WAIT_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_LIVES
    DEC (HL)
    JR Z, .hw_ov
    LD A, 120
    LD (PL_X), A
    LD HL, BOMB_TBL
    LD DE, BOMB_TBL + 1
    LD BC, 11
    LD (HL), 0
    LDIR
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET
.hw_ov:
    LD A, 4
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

WAVE_CLR_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_WAVE
    INC (HL)
    CALL INIT_BUNKERS
    CALL INIT_WAVE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET

PLAY_UPDATE:
    LD A, (BOOM_TMR)
    OR A
    JR Z, .pu_mv
    DEC A
    LD (BOOM_TMR), A
    JR NZ, .pu_mv
    LD A, 1
    LD (G_DIRTY), A

.pu_mv:
    ; Clamp Laser Cannon cleanly inside Vertical Stage cols 6..25 (X = 48..192)!
    LD A, (K_L)
    OR A
    JR Z, .pm_r
    LD A, (PL_X)
    CP 50
    JR C, .pu_fire
    SUB 2
    LD (PL_X), A
    JR .pu_fire
.pm_r:
    LD A, (K_R)
    OR A
    JR Z, .pu_fire
    LD A, (PL_X)
    CP 191
    JR NC, .pu_fire
    ADD A, 2
    LD (PL_X), A

.pu_fire:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .pu_shot
    LD A, (SHOT_ACT)
    OR A
    JR NZ, .pu_shot
    LD A, 1
    LD (SHOT_ACT), A
    LD A, (PL_X)
    ADD A, 6
    LD (SHOT_X), A
    LD A, 162
    LD (SHOT_Y), A
    LD A, 1
    CALL PLAY_SFX

.pu_shot:
    CALL UPDATE_PLAYER_SHOT
    CALL UPDATE_UFO
    CALL UPDATE_FORMATION
    CALL UPDATE_BOMBS
    RET

UPDATE_PLAYER_SHOT:
    LD A, (SHOT_ACT)
    OR A
    RET Z
    LD A, (SHOT_Y)
    SUB 4
    LD (SHOT_Y), A
    CP 18
    JR NC, .ps_ufo
    XOR A
    LD (SHOT_ACT), A
    RET

.ps_ufo:
    LD A, (UFO_ACT)
    OR A
    JR Z, .ps_bunk
    LD A, (SHOT_Y)
    CP 32
    JR NC, .ps_bunk
    LD A, (UFO_X)
    LD B, A
    LD A, (SHOT_X)
    ADD A, 3
    CP B
    JR C, .ps_bunk
    LD A, B
    ADD A, 16
    LD C, A
    LD A, (SHOT_X)
    CP C
    JR NC, .ps_bunk
    XOR A
    LD (SHOT_ACT), A
    LD (UFO_ACT), A
    LD DE, 150
    CALL ADD_SCORE_DE
    LD A, 3
    CALL PLAY_SFX
    RET

.ps_bunk:
    LD A, (SHOT_X)
    ADD A, 1
    LD B, A
    LD A, (SHOT_Y)
    LD C, A
    CALL CHECK_BUNKER_HIT
    OR A
    JR Z, .ps_inv
    XOR A
    LD (SHOT_ACT), A
    RET

.ps_inv:
    ; 5 rows x 8 cols (r*8 + c)
    LD A, (SHOT_Y)
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (INV_Y)
    LD C, A
    LD A, B
    SUB C
    RET C
    BIT 0, A
    RET NZ
    SRL A                   ; r = 0..4
    CP 5
    RET NC
    LD (TMP_0), A

    LD A, (SHOT_X)
    ADD A, 1
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (INV_X)
    LD C, A
    LD A, B
    SUB C
    RET C
    SRL A                   ; c = 0..7
    CP 8
    RET NC
    LD (TMP_1), A

    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    ADD A, A                ; r*8
    LD B, A
    LD A, (TMP_1)
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, RAM_INV
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z

    LD (HL), 0
    XOR A
    LD (SHOT_ACT), A
    LD A, 6
    LD (BOOM_TMR), A
    LD A, (TMP_1)
    ADD A, A
    LD B, A
    LD A, (INV_X)
    ADD A, B
    LD (BOOM_C), A
    LD A, (TMP_0)
    ADD A, A
    LD B, A
    LD A, (INV_Y)
    ADD A, B
    LD (BOOM_R), A

    LD A, (TMP_0)
    OR A
    LD DE, 30
    JR Z, .inv_sc
    CP 3
    LD DE, 20
    JR C, .inv_sc
    LD DE, 10
.inv_sc:
    CALL ADD_SCORE_DE
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A

    LD HL, G_ALIVE
    DEC (HL)
    RET NZ
    LD A, 3
    LD (G_MODE), A
    LD A, 75
    LD (WAIT_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 3
    CALL PLAY_SFX
    RET

; Check if pixel (B=x, C=y) hits any of the 4 compact 3x2 Emerald Bunkers (rows 17..18, cols 7/12/17/22)
CHECK_BUNKER_HIT:
    LD A, C
    CP 136
    JR C, .cb_no
    CP 152
    JR NC, .cb_no
    SUB 136
    SRL A
    SRL A
    SRL A                   ; br = 0 or 1
    LD (TMP_2), A
    LD D, 0
    LD HL, BUNK_COL_TBL
.cb_lp:
    LD A, B
    SRL A
    SRL A
    SRL A
    LD E, (HL)
    CP E
    JR C, .cb_nx
    SUB E
    CP 3                    ; 3 cols wide!
    JR C, .cb_fnd
.cb_nx:
    INC HL
    INC D
    LD A, D
    CP 4
    JR C, .cb_lp
.cb_no:
    XOR A
    RET
.cb_fnd:
    ; idx = D*6 + row*3 + col (A=col 0..2, D=bunker 0..3)
    LD E, A
    LD A, D
    ADD A, A                ; *2
    LD C, A
    ADD A, A                ; *4
    ADD A, C                ; *6
    LD D, A
    LD A, (TMP_2)
    OR A
    JR Z, .cb_r0
    LD A, 3
.cb_r0:
    ADD A, D
    ADD A, E
    LD E, A
    LD D, 0
    LD HL, RAM_BUNK
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .cb_no
    DEC (HL)
    LD A, 1
    LD (G_DIRTY), A
    RET

UPDATE_UFO:
    LD A, (UFO_ACT)
    OR A
    JR Z, .uf_tm
    LD A, (V_FRAME)
    AND 1
    RET NZ
    LD A, (UFO_X)
    ADD A, 2
    LD (UFO_X), A
    CP 194                  ; right edge of vertical portrait stage!
    RET C
    XOR A
    LD (UFO_ACT), A
    RET
.uf_tm:
    LD HL, (UFO_TMR)
    DEC HL
    LD (UFO_TMR), HL
    LD A, H
    OR L
    RET NZ
    LD HL, 480
    LD (UFO_TMR), HL
    LD A, 1
    LD (UFO_ACT), A
    LD A, 48                ; left edge of vertical portrait stage!
    LD (UFO_X), A
    RET

UPDATE_FORMATION:
    LD HL, INV_TMR
    DEC (HL)
    RET NZ

    LD A, (G_ALIVE)
    SRL A
    ADD A, 2
    LD (INV_TMR), A

    LD A, (INV_ANIM)
    XOR 1
    LD (INV_ANIM), A
    LD A, (BEAT_IDX)
    INC A
    AND 3
    LD (BEAT_IDX), A
    LD A, 5
    LD (BEAT_TMR), A
    LD A, 1
    LD (G_DIRTY), A

    ; Scan min_c (B) & max_c (C) across 5x8 alive invaders
    LD B, 7
    LD C, 0
    LD HL, RAM_INV
    LD E, 0
.uf_r:
    LD D, 0
.uf_c:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .uf_nc
    LD A, D
    CP B
    JR NC, .uf_1
    LD B, A
.uf_1:
    CP C
    JR C, .uf_nc
    LD C, A
.uf_nc:
    INC D
    LD A, D
    CP 8
    JR C, .uf_c
    INC E
    LD A, E
    CP 5
    JR C, .uf_r

    LD A, (INV_DIR)
    OR A
    JR NZ, .uf_left
    ; Portrait stage right edge = col 25 -> bounce when INV_X + max_c*2 >= 24
    LD A, C
    ADD A, A
    LD E, A
    LD A, (INV_X)
    ADD A, E
    CP 24
    JR NC, .uf_drop
    LD HL, INV_X
    INC (HL)
    RET
.uf_left:
    ; Portrait stage left edge = col 6 -> bounce when INV_X + min_c*2 <= 6
    LD A, B
    ADD A, A
    LD E, A
    LD A, (INV_X)
    ADD A, E
    CP 7
    JR C, .uf_drop
    LD HL, INV_X
    DEC (HL)
    RET

.uf_drop:
    LD A, (INV_DIR)
    XOR 1
    LD (INV_DIR), A
    LD HL, INV_Y
    INC (HL)
    CALL GET_MAX_ALIVE_ROW
    ADD A, A
    LD B, A
    LD A, (INV_Y)
    ADD A, B
    CP 18
    RET C
    LD A, 4
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET

GET_MAX_ALIVE_ROW:
    LD C, 4
.gm_r:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A                ; r*8
    LD E, A
    LD D, 0
    LD HL, RAM_INV
    ADD HL, DE
    LD B, 8
.gm_c:
    LD A, (HL)
    OR A
    JR NZ, .gm_f
    INC HL
    DJNZ .gm_c
    LD A, C
    OR A
    RET Z
    DEC C
    JR .gm_r
.gm_f:
    LD A, C
    RET

UPDATE_BOMBS:
    CALL NEXT_RNG
    AND 31
    JR NZ, .ub_mv
    LD IX, BOMB_TBL
    LD B, 3
.ub_fs:
    LD A, (IX+0)
    OR A
    JR Z, .ub_sp
    LD DE, 4
    ADD IX, DE
    DJNZ .ub_fs
    JR .ub_mv
.ub_sp:
    CALL NEXT_RNG
    AND 7
    LD C, A
    LD D, 4
.ub_fr:
    LD A, D
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, C
    LD E, A
    LD A, D
    PUSH AF
    LD D, 0
    LD HL, RAM_INV
    ADD HL, DE
    LD A, (HL)
    POP DE
    OR A
    JR NZ, .ub_ok
    LD A, D
    OR A
    JR Z, .ub_mv
    DEC D
    JR .ub_fr
.ub_ok:
    LD (IX+0), 1
    LD A, C
    ADD A, A
    LD B, A
    LD A, (INV_X)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 6
    LD (IX+1), A
    LD A, D
    ADD A, A
    LD B, A
    LD A, (INV_Y)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 8
    LD (IX+2), A

.ub_mv:
    LD IX, BOMB_TBL
    LD B, 3
.ub_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ub_nx
    LD A, (IX+2)
    ADD A, 2
    LD (IX+2), A
    CP 174
    JR C, .ub_bk
    LD (IX+0), 0
    JR .ub_nx
.ub_bk:
    LD B, (IX+1)
    LD C, (IX+2)
    CALL CHECK_BUNKER_HIT
    OR A
    JR Z, .ub_pl
    LD (IX+0), 0
    JR .ub_nx
.ub_pl:
    LD A, (IX+2)
    CP 162
    JR C, .ub_nx
    LD A, (PL_X)
    LD B, A
    LD A, (IX+1)
    ADD A, 3
    CP B
    JR C, .ub_nx
    LD A, B
    ADD A, 15
    LD C, A
    LD A, (IX+1)
    CP C
    JR NC, .ub_nx
    LD (IX+0), 0
    LD A, 2
    LD (G_MODE), A
    LD A, 45
    LD (WAIT_TMR), A
    LD A, 4
    CALL PLAY_SFX
.ub_nx:
    LD DE, 4
    ADD IX, DE
    POP BC
    DJNZ .ub_lp
    RET

ADD_SCORE_DE:
    LD HL, (G_SCORE)
    ADD HL, DE
    LD (G_SCORE), HL
    LD DE, (G_HISCORE)
    PUSH HL
    OR A
    SBC HL, DE
    POP HL
    RET C
    LD (G_HISCORE), HL
    RET

RENDER_INV_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Vertical Portrait Cabinet Bezel Borders (col 5 = tile 29, col 26 = tile 30, rows 0..23!)
    LD HL, RAM_PNT + 5
    LD B, 24
.bz_lp:
    LD (HL), 29
    LD DE, 21
    ADD HL, DE
    LD (HL), 30
    LD DE, 11
    ADD HL, DE
    DJNZ .bz_lp

    ; 2) Top Portrait Arcade HUD inside cols 6..25 (symmetrical 1-tile inner margins!)
    LD HL, STR_SC1
    LD B, 7
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD HL, (G_SCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 9
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_HI
    LD B, 17
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD HL, (G_HISCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 19
    LD C, 1
    LD D, 0
    CALL PNT_STR

    ; 3) Emerald Ground Line across Portrait Stage (row 22, cols 6..25)
    LD HL, RAM_PNT + 22*32 + 6
    LD B, 20
.gl:
    LD (HL), 27
    INC HL
    DJNZ .gl

    ; Reserve Lives (row 23 left) & Wave Badge (row 23 right) inside portrait frame!
    LD A, (G_LIVES)
    OR A
    JR Z, .ri_wv
    LD B, A
    LD HL, RAM_PNT + 23*32 + 7
.lv_lp:
    LD (HL), 28
    INC HL
    INC HL
    DJNZ .lv_lp
.ri_wv:
    LD HL, STR_WAV
    LD B, 20
    LD C, 23
    LD D, 96
    CALL PNT_STR
    LD A, (G_WAVE)
    INC A
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 24
    LD C, 23
    LD D, 0
    CALL PNT_STR

    ; 4) Stamp 4 Compact 3x2 Destructible Emerald Bunkers (rows 17..18, cols 7/12/17/22)
    LD D, 0
.bk_lp:
    PUSH DE
    LD E, D
    LD D, 0
    LD HL, BUNK_COL_TBL
    ADD HL, DE
    LD B, (HL)
    POP DE
    LD A, D
    ADD A, A
    LD C, A
    ADD A, A
    ADD A, C                ; D*6
    LD E, A
    LD A, D
    PUSH AF
    LD D, 0
    LD HL, RAM_BUNK
    ADD HL, DE
    ; Top row (row 17, 3 cols)
    PUSH BC
    LD IX, RAM_PNT + 17*32
    LD E, B
    LD D, 0
    ADD IX, DE
    LD C, 0
.bk_t:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .bk_tn
    CP 3
    JR NZ, .bk_td
    LD A, C
    OR A
    LD A, 25
    JR Z, .bk_tw
    LD A, C
    CP 2
    LD A, 26
    JR Z, .bk_tw
    LD A, 22
    JR .bk_tw
.bk_td:
    CP 2
    LD A, 23
    JR Z, .bk_tw
    LD A, 24
.bk_tw:
    LD (IX+0), A
.bk_tn:
    INC IX
    INC C
    LD A, C
    CP 3
    JR C, .bk_t
    POP BC
    ; Bottom row (row 18, 3 cols)
    LD IX, RAM_PNT + 18*32
    LD E, B
    LD D, 0
    ADD IX, DE
    LD C, 3
.bk_b:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .bk_bn
    CP 3
    LD A, 22
    JR Z, .bk_bw
    CP 2
    LD A, 23
    JR Z, .bk_bw
    LD A, 24
.bk_bw:
    LD (IX+0), A
.bk_bn:
    INC IX
    DEC C
    JR NZ, .bk_b
    POP DE
    INC D
    LD A, D
    CP 4
    JP C, .bk_lp

    ; 5) Stamp 5x8 Taito Color-Band Invader Formation!
    LD HL, RAM_INV
    LD D, 0
.in_r:
    LD E, 0
.in_c:
    LD A, (HL)
    INC HL
    OR A
    JR Z, .in_nx
    PUSH HL
    PUSH DE
    ; Row Color-Band Table: r=0->8(Magenta), r=1->12(Cyan), r=2->192(Yellow), r=3->16(White), r=4->196(Emerald)!
    LD E, D
    LD D, 0
    LD HL, INV_ROW_TILE
    ADD HL, DE
    LD B, (HL)
    POP DE
    PUSH DE
    LD A, (INV_ANIM)
    ADD A, A
    ADD A, B
    PUSH AF
    LD A, D
    ADD A, A
    LD B, A
    LD A, (INV_Y)
    ADD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, E
    ADD A, A
    LD B, A
    LD A, (INV_X)
    ADD A, B
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
    LD (HL), A
    INC HL
    INC A
    LD (HL), A
    POP DE
    POP HL
.in_nx:
    INC E
    LD A, E
    CP 8
    JR C, .in_c
    INC D
    LD A, D
    CP 5
    JP C, .in_r

    ; Active Explosion burst
    LD A, (BOOM_TMR)
    OR A
    JR Z, .ri_ov
    LD A, (BOOM_R)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (BOOM_C)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD (HL), 20
    INC HL
    LD (HL), 21

.ri_ov:
    LD A, (G_MODE)
    OR A
    JR Z, .rm_t
    CP 3
    JR Z, .rm_w
    CP 4
    JR Z, .rm_o
    RET
.rm_t:
    LD HL, STR_ITITLE
    LD B, 9
    LD C, 14
    LD D, 0
    CALL PNT_STR
    LD HL, STR_ISTART
    LD B, 8
    LD C, 16
    LD D, 96
    CALL PNT_STR
    RET
.rm_w:
    LD HL, STR_WCLR
    LD B, 10
    LD C, 14
    LD D, 0
    CALL PNT_STR
    RET
.rm_o:
    LD HL, STR_OVER
    LD B, 11
    LD C, 14
    LD D, 0
    CALL PNT_STR
    LD HL, STR_RETRY
    LD B, 9
    LD C, 16
    LD D, 96
    CALL PNT_STR
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    LD A, 164
    OUT (VDP_DATA), A
    LD A, (PL_X)
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, (G_MODE)
    CP 2
    LD A, 3
    JR NZ, .sp_c
    LD A, (V_FRAME)
    AND 4
    LD A, 8
    JR Z, .sp_c
    LD A, 11
.sp_c:
    OUT (VDP_DATA), A

    LD A, (SHOT_ACT)
    OR A
    JR Z, .su_ufo
    LD A, (SHOT_Y)
    OUT (VDP_DATA), A
    LD A, (SHOT_X)
    OUT (VDP_DATA), A
    LD A, 4
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A

.su_ufo:
    LD A, (UFO_ACT)
    OR A
    JR Z, .su_bmb
    LD A, 18
    OUT (VDP_DATA), A
    LD A, (UFO_X)
    OUT (VDP_DATA), A
    LD A, 16
    OUT (VDP_DATA), A
    LD A, 8                 ; Red UFO!
    OUT (VDP_DATA), A

.su_bmb:
    LD IX, BOMB_TBL
    LD B, 3
.sb_lp:
    LD A, (IX+0)
    OR A
    JR Z, .sb_n
    LD A, (IX+2)
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 4
    LD A, 8
    JR Z, .sb_p
    LD A, 12
.sb_p:
    OUT (VDP_DATA), A
    LD A, 11
    OUT (VDP_DATA), A
.sb_n:
    LD DE, 4
    ADD IX, DE
    DJNZ .sb_lp

    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

READ_INPUTS:
    XOR A
    LD (K_L), A
    LD (K_R), A
    LD (K_A), A
    LD (K_ESC), A
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_A), A
.r1:
    BIT 4, B
    JR NZ, .r2
    LD A, 1
    LD (K_L), A
.r2:
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (K_R), A
.r5:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r7
    LD A, 1
    LD (K_A), A
.r7:
    LD A, 7
    CALL SNSMAT
    BIT 2, A
    JR NZ, .joy
    LD A, 1
    LD (K_ESC), A
.joy:
    LD A, 1
    CALL GTSTCK
    CP 3
    JR Z, .jr
    CP 7
    JR Z, .jl
    JR .jt
.jr: LD A, 1
     LD (K_R), A
     JR .jt
.jl: LD A, 1
     LD (K_L), A
.jt:
    LD A, 1
    CALL GTTRIG
    OR A
    RET Z
    LD A, 1
    LD (K_A), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 4
    LD A, 20
    JR Z, .st
    CP 3
    LD A, 16
    JR Z, .st
    LD A, 8
.st:
    LD (SFX_TMR), A
    RET

SOUND_UPDATE:
    LD A, (BEAT_TMR)
    OR A
    JR Z, .bm_o
    DEC A
    LD (BEAT_TMR), A
    LD A, (BEAT_IDX)
    LD E, A
    LD D, 0
    LD HL, BEAT_NOTES
    ADD HL, DE
    LD E, (HL)
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 5
    CALL PSG_OUT
    LD A, 8
    LD E, 9
    CALL PSG_OUT
    JR .su_ufo
.bm_o:
    LD A, 8
    LD E, 0
    CALL PSG_OUT

.su_ufo:
    LD A, (UFO_ACT)
    OR A
    JR Z, .uf_o
    LD A, (V_FRAME)
    AND 7
    ADD A, A
    ADD A, A
    ADD A, $40
    LD E, A
    LD A, 2
    CALL PSG_OUT
    LD A, 3
    LD E, 0
    CALL PSG_OUT
    LD A, 9
    LD E, 6
    CALL PSG_OUT
    JR .su_sfx
.uf_o:
    LD A, 9
    LD E, 0
    CALL PSG_OUT

.su_sfx:
    LD A, (SFX_TMR)
    OR A
    JP Z, .sf_o
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 1
    JR Z, .s1
    CP 2
    JR Z, .s2
    CP 3
    JR Z, .s3
    LD A, C
    ADD A, $A0
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 3
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.s1:
    LD A, 8
    SUB C
    ADD A, A
    ADD A, $20
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s2:
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, $60
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3:
    LD A, C
    ADD A, $18
    LD E, A
    LD A, 4
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 12
    CALL PSG_OUT
    RET
.sf_o:
    LD A, 10
    LD E, 0
    CALL PSG_OUT
    RET

FMT_DEC4:
    LD IX, NUM_STR
    LD DE, 1000
    CALL .fd
    LD DE, 100
    CALL .fd
    LD DE, 10
    CALL .fd
    LD A, L
    ADD A, '0'
    LD (IX+0), A
    LD (IX+1), 0
    RET
.fd:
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

BUNK_COL_TBL:   DB 7, 12, 17, 22
INV_ROW_TILE:   DB 8, 12, 192, 16, 196
BEAT_NOTES:     DB $40, $60, $88, $B8

STR_SC1:        DB "SCORE<1>", 0
STR_HI:         DB "HI-SCORE", 0
STR_WAV:        DB "WAV:", 0
STR_ITITLE:     DB "SPACE INVADERS", 0
STR_ISTART:     DB "[SPACE] TO PLAY", 0
STR_WCLR:       DB "WAVE CLEAR!!", 0
STR_OVER:       DB "GAME OVER", 0
STR_RETRY:      DB "[SPACE] RETRY", 0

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

BLIT_PNT_FULL:
    LD HL, VRAM_PNT
    CALL VDP_SET_WR
    LD HL, RAM_PNT
    LD C, VDP_DATA
    LD B, 0
    OTIR
    OTIR
    OTIR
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

EDGE_KEY:
    LD B, A
    LD A, (HL)
    XOR $FF
    AND B
    LD C, A
    LD (HL), B
    LD A, C
    RET

; Write null-terminated string HL to RAM_PNT at (col=B, row=C), adding tile offset D (0 or 96 or 160)
PNT_STR:
    PUSH DE
    PUSH HL
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    EX DE, HL               ; DE = PNT dest
    POP HL                  ; HL = string
    POP BC                  ; B = tile offset (was D)
.ps_lp:
    LD A, (HL)
    OR A
    RET Z
    CP ' '
    JR Z, .ps_sp
    ADD A, B
    JR .ps_wr
.ps_sp:
    XOR A
.ps_wr:
    LD (DE), A
    INC HL
    INC DE
    JR .ps_lp

    ORG $8000
DATA_PGT:
    INCBIN "build/arcade4_assets/inv_pgt.bin"
DATA_PCT:
    INCBIN "build/arcade4_assets/inv_pct.bin"
DATA_SGT:
    INCBIN "build/arcade4_assets/inv_sgt.bin"
