; PJ06 SEWER BROS 8x8 — MSX1 SCREEN 2 32KB Flat ROM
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
RAM_ENEMIES EQU $C900       ; 4 enemies x 8B (STATE:0=dead,1=walk,2=flipped; X; Y; VX; VY; TMR; COL; TYPE)

VAR_BASE    EQU $CA00
V_FRAME     EQU $CA00
V_RNG       EQU $CA01
V_KEY_L     EQU $CA02
V_KEY_R     EQU $CA03
V_KEY_JMP   EQU $CA04
V_KEY_JMP_O EQU $CA05

PL_X        EQU $CA10       ; pixel X (0..255 wraps!)
PL_Y        EQU $CA11       ; pixel Y (0..120)
PL_VY       EQU $CA12       ; signed jump velocity (8x subpixel)
PL_DIR      EQU $CA13       ; 0=R, 1=L
PL_ON_GND   EQU $CA14
PL_INV      EQU $CA15

G_SCORE     EQU $CA20       ; 2B (units of 10 pts)
G_PHASE     EQU $CA22
G_LIVES     EQU $CA23
G_POW       EQU $CA24       ; 3 -> 2 -> 1 -> 0
HUD_DIRTY   EQU $CA25

SFX_TMR     EQU $CA28
SFX_TYPE    EQU $CA29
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
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 128
    CALL VDP_LDIRVM

    LD HL, DATA_ARENA
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p: OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL MB_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    CALL MB_BUILD_SAT
    DI
    CALL MB_BLIT_SAT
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
    CALL MB_UPDATE_PLAYER
    CALL MB_UPDATE_ENEMIES
    CALL PSG_UPDATE
    JP MAIN_LOOP

MB_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $0120
    LD (HL), 0
    LDIR
    LD A, $39
    LD (V_RNG), A
    LD A, 1
    LD (G_PHASE), A
    LD A, 3
    LD (G_LIVES), A
    CALL MB_RESET_PHASE
    CALL HUD_INIT_STATIC
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    RET

MB_RESET_PHASE:
    LD A, 3
    LD (G_POW), A
    CALL MB_DRAW_POW_VRAM
    CALL MB_RESPAWN_PLAYER
    LD HL, EN_INIT_TBL
    LD DE, RAM_ENEMIES
    LD BC, 32
    LDIR
    LD A, 1
    LD (HUD_DIRTY), A
    RET

MB_RESPAWN_PLAYER:
    LD A, 124
    LD (PL_X), A
    LD A, 112               ; Standing on ground row 15 (15*8 - 8 = 112)
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD (PL_DIR), A
    LD A, 1
    LD (PL_ON_GND), A
    LD A, 45
    LD (PL_INV), A
    RET

MB_DRAW_POW_VRAM:
    LD A, (G_POW)
    OR A
    JR Z, .dp_0
    CP 3
    LD A, 5
    JR Z, .dp_w
    LD A, 6                 ; Cracked POW
    JR .dp_w
.dp_0:
    XOR A
.dp_w:
    LD B, A
    LD HL, VRAM_PNT + 11*32 + 15
    DI
    CALL VDP_SET_WR
    LD A, B
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    EI
    RET

; 4 Sewer Enemies x 8B: STATE, X, Y, VX, VY, TMR, COL, TYPE(0=Turtle,1=Crab)
EN_INIT_TBL:
    DB 1,  32,  16,  1, 0, 0, $02, 0    ; Green Shellcreeper top-left
    DB 1, 216,  16, $FF,0, 0, $02, 0    ; Green Shellcreeper top-right
    DB 1, 108,  48,  1, 0, 0, $08, 1    ; Red Sidestepper mid-center
    DB 1, 148,  48, $FF,0, 0, $08, 1    ; Red Sidestepper mid-center

; Get tile at pixel (B=x, C=y) -> A
MB_GET_TILE:
    LD A, C
    CP 128
    JR NC, .gt_z
    RRCA
    RRCA
    RRCA
    AND $0F
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    RRCA
    RRCA
    RRCA
    AND $1F
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, DATA_ARENA
    ADD HL, DE
    LD A, (HL)
    ; If tile is POW (5) and G_POW==0, treat as empty!
    CP 5
    RET NZ
    LD A, (G_POW)
    OR A
    RET Z
    LD A, 5
    RET
.gt_z:
    XOR A
    RET

MB_UPDATE_PLAYER:
    LD A, (PL_INV)
    OR A
    JR Z, .ni
    DEC A
    LD (PL_INV), A
.ni:
    ; Horizontal movement (wraps around screen edges 0 <-> 255!)
    LD A, (V_KEY_L)
    OR A
    JR Z, .chk_r
    LD A, 1
    LD (PL_DIR), A
    LD HL, PL_X
    DEC (HL)
    JR .chk_jmp
.chk_r:
    LD A, (V_KEY_R)
    OR A
    JR Z, .chk_jmp
    XOR A
    LD (PL_DIR), A
    LD HL, PL_X
    INC (HL)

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
    LD A, $DC               ; -36 tall Mario Bros jump (~34px arc to bump floor above!)
    LD (PL_VY), A
    XOR A
    LD (PL_ON_GND), A
    LD A, 1
    CALL PLAY_SFX

.grav:
    LD A, (PL_VY)
    ADD A, 2
    BIT 7, A
    JR NZ, .sv_v
    CP 28
    JR C, .sv_v
    LD A, 28
.sv_v:
    LD (PL_VY), A
    SRA A
    SRA A
    SRA A
    LD B, A
    LD A, (PL_Y)
    ADD A, B
    CP 4
    JR NC, .y1
    LD A, 4
    LD B, 4
    LD (PL_VY), A
.y1:
    CP 112
    JR C, .y2
    LD A, 112
.y2:
    LD (PL_Y), A

    ; If jumping UP (PL_VY < 0), check Head-Bump against Brick (1) or POW (5)!
    LD A, (PL_VY)
    BIT 7, A
    JR Z, .chk_land
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL MB_GET_TILE
    CP 5
    JR Z, .hit_pow
    CP 1
    JR NZ, .in_air
    ; Head-bumped a brick floor from below! Flip any enemy standing right above!
    LD A, 8
    LD (PL_VY), A
    LD A, 2
    CALL PLAY_SFX
    CALL MB_BUMP_ENEMIES_ABOVE
    RET

.hit_pow:
    LD A, 8
    LD (PL_VY), A
    LD HL, G_POW
    DEC (HL)
    CALL MB_DRAW_POW_VRAM
    CALL MB_POW_FLIP_ALL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_POW
    CALL LOG_PUSH
    RET

.chk_land:
    LD A, (PL_X)
    ADD A, 4
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    LD C, A
    CALL MB_GET_TILE
    CP 1
    JR Z, .land
    CP 2
    JR Z, .land
    CP 5
    JR Z, .land
.in_air:
    XOR A
    LD (PL_ON_GND), A
    RET
.land:
    LD A, (PL_Y)
    ADD A, 8
    AND $F8
    SUB 8
    LD (PL_Y), A
    XOR A
    LD (PL_VY), A
    LD A, 1
    LD (PL_ON_GND), A
    RET

; Flip any walking enemy standing directly on the brick above Player's head!
MB_BUMP_ENEMIES_ABOVE:
    LD IX, RAM_ENEMIES
    LD B, 4
.ba_lp:
    LD A, (IX+0)
    CP 1
    JR NZ, .ba_n
    ; |EN_X - PL_X| < 16
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .bax
    NEG
.bax:
    CP 16
    JR NC, .ba_n
    ; Enemy stands ~8..16px above Player's head (PL_Y - EN_Y in 4..20)
    LD A, (PL_Y)
    SUB (IX+2)
    CP 4
    JR C, .ba_n
    CP 22
    JR NC, .ba_n
    ; FLIP ENEMY!
    LD (IX+0), 2
    LD (IX+5), 240          ; Stunned for 4 seconds!
    LD (IX+6), $07          ; Bright Cyan stunned color!
    LD HL, (G_SCORE)
    LD DE, 10
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_FLIP
    CALL LOG_PUSH
.ba_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .ba_lp
    RET

; POW Block flips ALL walking enemies simultaneously!
MB_POW_FLIP_ALL:
    LD IX, RAM_ENEMIES
    LD B, 4
.pf_lp:
    LD A, (IX+0)
    CP 1
    JR NZ, .pf_n
    LD (IX+0), 2
    LD (IX+5), 240
    LD (IX+6), $07
.pf_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .pf_lp
    RET

MB_UPDATE_ENEMIES:
    LD IX, RAM_ENEMIES
    LD B, 4
    XOR A
    LD (TMP_1), A           ; alive count
.eu_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .eu_next
    LD HL, TMP_1
    INC (HL)
    CP 2
    JR Z, .eu_stun

    ; --- STATE 1: Marching Enemy ---
    LD A, (V_FRAME)
    AND 1
    JR NZ, .eu_col
    ; Check ground beneath enemy
    LD A, (IX+1)
    ADD A, 4
    LD B, A
    LD A, (IX+2)
    ADD A, 8
    LD C, A
    CALL MB_GET_TILE
    CP 1
    JR Z, .ew_g
    CP 2
    JR Z, .ew_g
    CP 5
    JR Z, .ew_g
    ; Fall down gap!
    LD A, (IX+2)
    ADD A, 2
    LD (IX+2), A
    JR .eu_col
.ew_g:
    LD A, (IX+2)
    ADD A, 8
    AND $F8
    SUB 8
    LD (IX+2), A
    ; Walk horizontally (wraps 0..255!)
    LD A, (IX+1)
    ADD A, (IX+3)
    LD (IX+1), A
    ; Entered bottom sewer pipe? Teleport to top pipe!
    LD A, (IX+2)
    CP 110
    JR C, .eu_col
    LD A, (IX+1)
    CP 20
    JR C, .tp_l
    CP 236
    JR C, .eu_col
    LD (IX+1), 220
    LD (IX+2), 16
    LD (IX+3), $FF
    JR .eu_col
.tp_l:
    LD (IX+1), 28
    LD (IX+2), 16
    LD (IX+3), 1
    JR .eu_col

.eu_stun:
    ; --- STATE 2: Flipped on back (countdown to recover) ---
    DEC (IX+5)
    JR NZ, .eu_col
    LD (IX+0), 1
    LD A, (IX+7)
    OR A
    LD A, $02
    JR Z, .rc_c
    LD A, $08
.rc_c:
    LD (IX+6), A

.eu_col:
    ; Check collision with Player (|dx| < 7 && |dy| < 7)
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .dxp
    NEG
.dxp:
    CP 7
    JR NC, .eu_next
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .dyp
    NEG
.dyp:
    CP 7
    JR NC, .eu_next

    LD A, (IX+0)
    CP 2
    JR NZ, .pl_hurt
    ; KICK FLIPPED ENEMY! +800 PTS!
    LD (IX+0), 0
    LD HL, (G_SCORE)
    LD DE, 80
    ADD HL, DE
    LD (G_SCORE), HL
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A
    LD HL, MSG_KICK
    CALL LOG_PUSH
    JR .eu_next

.pl_hurt:
    LD A, (PL_INV)
    OR A
    JR NZ, .eu_next
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_LIVES)
    DEC A
    JR NZ, .ph_ok
    LD A, 3
.ph_ok:
    LD (G_LIVES), A
    LD A, 1
    LD (HUD_DIRTY), A
    CALL MB_RESPAWN_PLAYER
    LD HL, MSG_HIT
    CALL LOG_PUSH

.eu_next:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .eu_lp

    ; All enemies cleared -> Next Phase!
    LD A, (TMP_1)
    OR A
    RET NZ
    LD HL, G_PHASE
    INC (HL)
    LD HL, MSG_PHASE
    CALL LOG_PUSH
    CALL MB_RESET_PHASE
    RET

MB_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (PL_INV)
    AND 4
    JR NZ, .sk_p
    LD A, (PL_Y)
    DEC A
    LD (HL), A
    INC HL
    LD A, (PL_X)
    LD (HL), A
    INC HL
    LD A, (PL_DIR)
    ADD A, A
    LD B, A
    LD A, (PL_ON_GND)
    OR A
    JR Z, .pj
    LD A, (V_FRAME)
    AND 8
    JR Z, .ps
.pj: INC B
.ps: LD (HL), B
    INC HL
    LD (HL), $09            ; Bright Red Plumber!
    INC HL
.sk_p:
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
    JR Z, .bs_flp
    LD A, (IX+7)
    OR A
    JR NZ, .bs_crb
    LD A, (IX+3)
    BIT 7, A
    LD A, 4
    JR Z, .bs_p
    LD A, 5
    JR .bs_p
.bs_crb:
    LD A, 7
    JR .bs_p
.bs_flp:
    LD A, 6
.bs_p:
    LD (HL), A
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

MB_BLIT_SAT:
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
    LD (V_KEY_JMP), A
.nu:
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
    JR .jt
.jr: LD A, 1
    LD (V_KEY_R), A
    JR .jt
.jl: LD A, 1
    LD (V_KEY_L), A
    JR .jt
.ju: LD A, 1
    LD (V_KEY_JMP), A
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

    LD HL, STR_PHASE
    LD B, 136
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_PHASE)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 172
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

    LD HL, STR_POW
    LD B, 136
    LD C, 18
    CALL HUD_DRAW_STR
    LD A, (G_POW)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 172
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
    LD E, $78
    CALL PSG_OUT
    LD A, 5
    LD E, 1
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1:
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
.s3:
    LD A, 4
    LD E, $20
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

STR_TITLE:     DB "SEWER BROS 8X8", 0
STR_BADGE:     DB "[60FPS]", 0
STR_SCORE:     DB "SCORE", 0
STR_ZERO:      DB "0", 0
STR_PHASE:     DB "PHASE", 0
STR_LIVES:     DB "LIVES", 0
STR_POW:       DB "POW", 0
STR_KEY_GUIDE: DB "[L/R]MOVE  [Z/SPACE/UP]JUMP & BUMP FLOOR", 0

MSG_B1:        DB "> SEWER BROS 8X8 (MSX1 SCREEN 2) READY.", 0
MSG_B2:        DB "> BUMP FLOOR BELOW ENEMIES OR HIT POW!", 0
MSG_B3:        DB "> KICK FLIPPED SHELLS FOR +800 BONUS!", 0
MSG_FLIP:      DB "> ENEMY FLIPPED! WALK INTO IT TO KICK!", 0
MSG_POW:       DB "> POW BLOCK!! ALL ENEMIES FLIPPED!", 0
MSG_KICK:      DB "> SHELL KICKED OFF! +800 BONUS!", 0
MSG_HIT:       DB "> OUCH! WATCH OUT FOR ACTIVE CRITTERS!", 0
MSG_PHASE:     DB "> PHASE CLEARED! POW BLOCK RESTORED!", 0

DATA_ARENA:
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 3,3,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,3,3
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 1,1,1,1,1,1,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,1,1,1,1,1,1
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,5,5,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    DB 3,3,4,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,4,3,3
    DB 2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $8000
DATA_PGT:
    INCBIN "build/fixed_assets/mbros_pgt.bin"
DATA_PCT:
    INCBIN "build/fixed_assets/mbros_pct.bin"
DATA_SGT:
    INCBIN "build/fixed_assets/mbros_sgt.bin"
