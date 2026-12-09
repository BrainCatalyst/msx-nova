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
RAM_GRID    EQU $C300       ; 651B (31 cols x 21 rows!)
RAM_FLAME   EQU $C600       ; 651B (bits 0..4=timer 0..20, bits 5..6: 1=CENTER, 2=HORIZ, 3=VERT)

V_FRAME     EQU $C900
V_RNG       EQU $C902       ; 2B
G_MODE      EQU $C904       ; 0=TITLE, 1=PLAY, 2=HIT_WAIT, 3=STAGE_CLR, 4=GAMEOVER
G_STAGE     EQU $C905
G_LIVES     EQU $C906
G_SCORE     EQU $C908       ; 2B
G_ENEMIES   EQU $C90A
WAIT_TMR    EQU $C90B

PL_X        EQU $C910       ; 0..240 (tile 1,1 -> px 8,8)
PL_Y        EQU $C911       ; 0..160
PL_MOVED    EQU $C912
PL_MAX_B    EQU $C913       ; starts 1, up to 6
PL_RANGE    EQU $C914       ; starts 2, up to 6
PL_ACT_B    EQU $C915
PL_PASS_IDX EQU $C916       ; 2B cell index ($FFFF=none) of freshly planted bomb!

; 6 Bomb Slots (6 x 6B = 36B @ $C920..$C943): +0:act, +1:gx, +2:gy, +3:tmr, +4:rng, +5:pad
BOMB_TBL    EQU $C920
; 6 Enemy Slots (6 x 8B = 48B @ $C950..$C97F): +0:act, +1:x, +2:y, +3:dir, +4:type, +5:col, +6:pad, +7:pad
ENEMY_TBL   EQU $C950

G_DIRTY     EQU $C984
SFX_TMR     EQU $C985
SFX_TYPE    EQU $C986
SAT_ROT     EQU $C987

K_L         EQU $C990
K_R         EQU $C991
K_U         EQU $C992
K_D         EQU $C993
K_A         EQU $C994
K_ESC       EQU $C995
OLD_A       EQU $C996
OLD_ESC     EQU $C997
TMP_0       EQU $C9A0
TMP_1       EQU $C9A1
TMP_2       EQU $C9A2
TMP_3       EQU $C9A3
TMP_4       EQU $C9A4
TMP_5       EQU $C9A5
NUM_STR     EQU $C9B0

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
    LD B, $E0               ; SCREEN 2, 8x8 Sprites!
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
    LD BC, 40
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $B8
    LD (HL), 0
    LDIR
    LD HL, $4B2D
    LD (V_RNG), HL
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT
    LD A, (PL_ACT_B)
    OR A
    JR Z, .chk_d
    LD A, (V_FRAME)
    AND 7
    JR NZ, .chk_d
    LD A, 1
    LD (G_DIRTY), A
.chk_d:
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_B8_PNT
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
    CALL CLR_WAIT_UPDATE
.sn:
    CALL SFX_UPDATE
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
    LD (G_STAGE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    LD A, 1
    LD (PL_MAX_B), A
    LD A, 2
    LD (PL_RANGE), A
    CALL LOAD_STAGE
    LD A, 1
    LD (G_DIRTY), A
    RET

START_GAME:
    XOR A
    LD (G_STAGE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    LD A, 1
    LD (PL_MAX_B), A
    LD A, 2
    LD (PL_RANGE), A
    CALL LOAD_STAGE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET

LOAD_STAGE:
    LD A, (G_STAGE)
.ls_m:
    CP 3
    JR C, .ls_ok
    SUB 3
    JR .ls_m
.ls_ok:
    LD HL, DATA_STAGES
    OR A
    JR Z, .ls_cp
    LD B, A
    LD DE, 651
.ls_ad:
    ADD HL, DE
    DJNZ .ls_ad
.ls_cp:
    LD DE, RAM_GRID
    LD BC, 651
    LDIR
    LD HL, RAM_FLAME
    LD DE, RAM_FLAME + 1
    LD BC, 650
    LD (HL), 0
    LDIR
    LD HL, BOMB_TBL
    LD DE, BOMB_TBL + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    XOR A
    LD (PL_ACT_B), A
    LD HL, $FFFF
    LD (PL_PASS_IDX), HL
    LD A, 8
    LD (PL_X), A
    LD (PL_Y), A

    LD HL, ENEMY_INIT_TBL
    LD DE, ENEMY_TBL
    LD BC, 48
    LDIR
    LD A, 6
    LD (G_ENEMIES), A
    LD A, 1
    LD (G_DIRTY), A
    RET

TITLE_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_GAME
    RET

OVER_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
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
    LD A, 8
    LD (PL_X), A
    LD (PL_Y), A
    LD HL, RAM_FLAME
    LD DE, RAM_FLAME + 1
    LD BC, 650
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

CLR_WAIT_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_STAGE
    INC (HL)
    CALL LOAD_STAGE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET

; ============================================================================
; 31x21 CELL LOOKUP: (B=gx 0..30, C=gy 0..20) -> DE=idx, HL=RAM_GRID+DE, A=(HL)
; ============================================================================
GRID_IDX_BC:
    ; idx = C*31 + B = C*32 - C + B
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; C*32
    LD E, C
    LD D, 0
    OR A
    SBC HL, DE              ; C*31
    LD E, B
    ADD HL, DE              ; C*31 + B
    LD D, H
    LD E, L                 ; DE = 16-bit cell idx (0..650)
    LD HL, RAM_GRID
    ADD HL, DE
    LD A, (HL)
    RET

CAN_PLAYER_ENTER:
    CALL GRID_IDX_BC
    OR A
    JR Z, .cpe_ok
    CP 4
    JR Z, .cpe_ok
    CP 5
    JR Z, .cpe_ok
    CP 6
    JR Z, .cpe_ok
    CP 3
    JR NZ, .cpe_no
    ; BOMB: passable ONLY if DE == (PL_PASS_IDX)!
    LD HL, (PL_PASS_IDX)
    OR A
    SBC HL, DE
    JR Z, .cpe_ok
.cpe_no:
    XOR A
    RET
.cpe_ok:
    LD A, 1
    RET

CAN_ENEMY_ENTER:
    CALL GRID_IDX_BC
    OR A
    JR Z, .cee_ok
    CP 4
    JR Z, .cee_ok
    CP 5
    JR Z, .cee_ok
    CP 6
    JR Z, .cee_ok
    XOR A
    RET
.cee_ok:
    LD A, 1
    RET

; ============================================================================
; MAIN PLAY LOOP
; ============================================================================
PLAY_UPDATE:
    CALL UPDATE_PLAYER
    CALL UPDATE_BOMBS
    CALL UPDATE_FLAMES
    CALL UPDATE_ENEMIES
    CALL CHECK_HAZARDS
    RET

UPDATE_PLAYER:
    XOR A
    LD (PL_MOVED), A

    ; Release PL_PASS_IDX once player center leaves planted bomb cell!
    LD HL, (PL_PASS_IDX)
    LD A, H
    CP $FF
    JR Z, .up_mv
    LD A, (PL_X)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GRID_IDX_BC
    LD HL, (PL_PASS_IDX)
    OR A
    SBC HL, DE
    JR Z, .up_mv
    LD HL, $FFFF
    LD (PL_PASS_IDX), HL

.up_mv:
    ; Smooth 1px/frame 8x8 movement with ±3px corner assist!
    LD A, (K_L)
    OR A
    JR Z, .chk_r
    LD A, (PL_Y)
    AND 7
    JR Z, .go_l
    CP 4
    JR C, .nu_l
    LD HL, PL_Y
    INC (HL)
    JP .up_done
.nu_l:
    LD HL, PL_Y
    DEC (HL)
    JP .up_done
.go_l:
    LD A, (PL_X)
    DEC A
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL CAN_PLAYER_ENTER
    OR A
    JR Z, .chk_u
    LD HL, PL_X
    DEC (HL)
    LD A, 1
    LD (PL_MOVED), A
    JP .up_done

.chk_r:
    LD A, (K_R)
    OR A
    JR Z, .chk_u
    LD A, (PL_Y)
    AND 7
    JR Z, .go_r
    CP 4
    JR C, .nu_r
    LD HL, PL_Y
    INC (HL)
    JP .up_done
.nu_r:
    LD HL, PL_Y
    DEC (HL)
    JP .up_done
.go_r:
    LD A, (PL_X)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL CAN_PLAYER_ENTER
    OR A
    JR Z, .chk_u
    LD HL, PL_X
    INC (HL)
    LD A, 1
    LD (PL_MOVED), A
    JP .up_done

.chk_u:
    LD A, (K_U)
    OR A
    JR Z, .chk_d
    LD A, (PL_X)
    AND 7
    JR Z, .go_u
    CP 4
    JR C, .nu_u
    LD HL, PL_X
    INC (HL)
    JP .up_done
.nu_u:
    LD HL, PL_X
    DEC (HL)
    JP .up_done
.go_u:
    LD A, (PL_X)
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    DEC A
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL CAN_PLAYER_ENTER
    OR A
    JP Z, .up_done
    LD HL, PL_Y
    DEC (HL)
    LD A, 1
    LD (PL_MOVED), A
    JP .up_done

.chk_d:
    LD A, (K_D)
    OR A
    JP Z, .up_done
    LD A, (PL_X)
    AND 7
    JR Z, .go_d
    CP 4
    JR C, .nu_d
    LD HL, PL_X
    INC (HL)
    JP .up_done
.nu_d:
    LD HL, PL_X
    DEC (HL)
    JP .up_done
.go_d:
    LD A, (PL_X)
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 8
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL CAN_PLAYER_ENTER
    OR A
    JP Z, .up_done
    LD HL, PL_Y
    INC (HL)
    LD A, 1
    LD (PL_MOVED), A

.up_done:
    LD A, (PL_X)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD C, A
    PUSH BC
    CALL GRID_IDX_BC
    POP BC
    CP 4
    JR Z, .pk_f
    CP 5
    JR Z, .pk_b
    CP 6
    JR Z, .chk_ex
    JR .chk_pl

.pk_f:
    LD (HL), 0
    LD A, (PL_RANGE)
    CP 6
    JR NC, .pf_s
    INC A
    LD (PL_RANGE), A
.pf_s:
    LD DE, 100
    CALL ADD_SCORE_DE
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_pl

.pk_b:
    LD (HL), 0
    LD A, (PL_MAX_B)
    CP 6
    JR NC, .pb_s
    INC A
    LD (PL_MAX_B), A
.pb_s:
    LD DE, 100
    CALL ADD_SCORE_DE
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    JR .chk_pl

.chk_ex:
    LD A, (G_ENEMIES)
    OR A
    JR NZ, .chk_pl
    LD DE, 500
    CALL ADD_SCORE_DE
    LD A, 3
    LD (G_MODE), A
    LD A, 75
    LD (WAIT_TMR), A
    LD A, 1
    LD (G_DIRTY), A
    LD A, 4
    CALL PLAY_SFX
    RET

.chk_pl:
    PUSH BC
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    POP BC
    OR A
    RET Z
    LD A, (PL_ACT_B)
    LD D, A
    LD A, (PL_MAX_B)
    CP D
    RET Z
    RET C
    PUSH BC
    CALL GRID_IDX_BC
    POP BC
    OR A
    RET NZ
    LD IX, BOMB_TBL
    LD A, 6
.pb_lp:
    PUSH AF
    LD A, (IX+0)
    OR A
    JR Z, .pb_ok
    PUSH DE
    LD DE, 6
    ADD IX, DE
    POP DE
    POP AF
    DEC A
    JR NZ, .pb_lp
    RET
.pb_ok:
    POP AF
    LD (IX+0), 1
    LD (IX+1), B
    LD (IX+2), C
    LD (IX+3), 100
    LD A, (PL_RANGE)
    LD (IX+4), A
    LD (HL), 3
    LD (PL_PASS_IDX), DE
    LD HL, PL_ACT_B
    INC (HL)
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET

UPDATE_BOMBS:
    LD IX, BOMB_TBL
    LD B, 6
.ub_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ub_nx
    DEC (IX+3)
    JR NZ, .ub_nx
    PUSH IX
    CALL DETONATE_IX
    POP IX
.ub_nx:
    LD DE, 6
    ADD IX, DE
    POP BC
    DJNZ .ub_lp
    RET

DETONATE_IX:
    LD (IX+0), 0
    LD HL, PL_ACT_B
    LD A, (HL)
    OR A
    JR Z, .dt_c
    DEC (HL)
.dt_c:
    LD B, (IX+1)
    LD C, (IX+2)
    LD A, (IX+4)
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A
    LD A, C
    LD (TMP_2), A
    CALL GRID_IDX_BC
    LD (HL), 0
    LD HL, (PL_PASS_IDX)
    OR A
    SBC HL, DE
    JR NZ, .dt_f0
    LD HL, $FFFF
    LD (PL_PASS_IDX), HL
.dt_f0:
    LD HL, RAM_FLAME
    ADD HL, DE
    LD (HL), $20 + 22
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A

    LD A, 1
    LD (TMP_3), A
    XOR A
    LD (TMP_4), A
    LD A, $40
    LD (TMP_5), A
    CALL CAST_RAY

    LD A, $FF
    LD (TMP_3), A
    XOR A
    LD (TMP_4), A
    LD A, $40
    LD (TMP_5), A
    CALL CAST_RAY

    XOR A
    LD (TMP_3), A
    LD A, 1
    LD (TMP_4), A
    LD A, $60
    LD (TMP_5), A
    CALL CAST_RAY

    XOR A
    LD (TMP_3), A
    LD A, $FF
    LD (TMP_4), A
    LD A, $60
    LD (TMP_5), A
    CALL CAST_RAY
    RET

CAST_RAY:
    LD A, (TMP_1)
    LD B, A
    LD A, (TMP_2)
    LD C, A
    LD A, (TMP_0)
.cr_lp:
    PUSH AF
    LD A, (TMP_3)
    ADD A, B
    LD B, A
    LD A, (TMP_4)
    ADD A, C
    LD C, A
    PUSH BC
    CALL GRID_IDX_BC
    POP BC
    CP 1
    JR Z, .cr_stop
    CP 2
    JR Z, .cr_brk
    CP 10
    JR Z, .cr_h1
    CP 11
    JR Z, .cr_h2
    CP 12
    JR Z, .cr_h3
    CP 3
    JR Z, .cr_chain
    LD HL, RAM_FLAME
    ADD HL, DE
    LD A, (TMP_5)
    ADD A, 22
    LD (HL), A
    POP AF
    DEC A
    JR NZ, .cr_lp
    RET
.cr_brk:
    LD (HL), 0
    LD HL, RAM_FLAME
    ADD HL, DE
    LD A, (TMP_5)
    ADD A, 22
    LD (HL), A
    LD DE, 10
    CALL ADD_SCORE_DE
.cr_stop:
    POP AF
    RET
.cr_h1:
    LD (HL), 4
    LD DE, 20
    CALL ADD_SCORE_DE
    POP AF
    RET
.cr_h2:
    LD (HL), 5
    LD DE, 20
    CALL ADD_SCORE_DE
    POP AF
    RET
.cr_h3:
    LD (HL), 6
    LD DE, 50
    CALL ADD_SCORE_DE
    POP AF
    RET
.cr_chain:
    PUSH BC
    LD IX, BOMB_TBL
    LD D, 6
.cc_lp:
    LD A, (IX+0)
    OR A
    JR Z, .cc_n
    LD A, (IX+1)
    CP B
    JR NZ, .cc_n
    LD A, (IX+2)
    CP C
    JR NZ, .cc_n
    LD (IX+3), 1
.cc_n:
    PUSH DE
    LD DE, 6
    ADD IX, DE
    POP DE
    DEC D
    JR NZ, .cc_lp
    POP BC
    POP AF
    RET

UPDATE_FLAMES:
    LD HL, RAM_FLAME
    LD BC, 651
    LD E, 0
.uf_lp:
    LD A, (HL)
    OR A
    JR Z, .uf_n
    LD D, A
    AND $1F
    DEC A
    JR NZ, .uf_s
    LD (HL), 0
    LD E, 1
    JR .uf_n
.uf_s:
    PUSH BC
    LD C, A
    LD A, D
    AND $E0
    OR C
    LD (HL), A
    POP BC
.uf_n:
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .uf_lp
    LD A, E
    OR A
    RET Z
    LD A, 1
    LD (G_DIRTY), A
    RET

UPDATE_ENEMIES:
    LD IX, ENEMY_TBL
    LD B, 6
.ue_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JP Z, .ue_nx
    LD A, (IX+4)
    OR A
    JR NZ, .ue_m
    LD A, (V_FRAME)
    AND 3
    JP NZ, .ue_nx           ; Balloom: 15px/s (smooth 8x8 pace!)
    JR .ue_go
.ue_m:
    LD A, (V_FRAME)
    AND 1
    JP NZ, .ue_nx           ; Minvo: 30px/s!
.ue_go:
    LD A, (IX+1)
    AND 7
    LD C, A
    LD A, (IX+2)
    AND 7
    OR C
    JR NZ, .ue_stp
    CALL ENEMY_PICK_DIR
    OR A
    JP Z, .ue_nx
.ue_stp:
    LD A, (IX+3)
    OR A
    JR NZ, .es1
    INC (IX+1)
    JR .ue_nx
.es1:
    CP 1
    JR NZ, .es2
    DEC (IX+1)
    JR .ue_nx
.es2:
    CP 2
    JR NZ, .es3
    DEC (IX+2)
    JR .ue_nx
.es3:
    INC (IX+2)
.ue_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC B
    JP NZ, .ue_lp
    RET

ENEMY_PICK_DIR:
    CALL NEXT_RNG
    AND 3
    JR NZ, .ep_cur
    CALL NEXT_RNG
    AND 3
    LD (IX+3), A
.ep_cur:
    LD D, 4
    LD A, (IX+3)
.ep_lp:
    PUSH DE
    PUSH AF
    LD E, A
    LD A, (IX+1)
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (IX+2)
    SRL A
    SRL A
    SRL A
    LD C, A
    LD A, E
    OR A
    JR NZ, .ed1
    INC B
    JR .ed_t
.ed1:
    CP 1
    JR NZ, .ed2
    DEC B
    JR .ed_t
.ed2:
    CP 2
    JR NZ, .ed3
    DEC C
    JR .ed_t
.ed3:
    INC C
.ed_t:
    CALL CAN_ENEMY_ENTER
    OR A
    JR NZ, .ep_ok
    POP AF
    INC A
    AND 3
    POP DE
    DEC D
    JR NZ, .ep_lp
    XOR A
    RET
.ep_ok:
    POP AF
    LD (IX+3), A
    POP DE
    LD A, 1
    RET

CHECK_HAZARDS:
    LD IX, ENEMY_TBL
    LD B, 6
.ch_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .ch_nx
    LD A, (IX+1)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (IX+2)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GRID_IDX_BC
    LD HL, RAM_FLAME
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .ch_pl
    LD (IX+0), 0
    LD A, (IX+4)
    OR A
    LD DE, 100
    JR Z, .ch_sc
    LD DE, 200
.ch_sc:
    CALL ADD_SCORE_DE
    LD HL, G_ENEMIES
    DEC (HL)
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    JR .ch_nx
.ch_pl:
    LD A, (PL_X)
    SUB (IX+1)
    JR NC, .cx1
    NEG
.cx1:
    CP 6
    JR NC, .ch_nx
    LD A, (PL_Y)
    SUB (IX+2)
    JR NC, .cy1
    NEG
.cy1:
    CP 6
    JR NC, .ch_nx
    POP BC
    JR PLAYER_DIED
.ch_nx:
    LD DE, 8
    ADD IX, DE
    POP BC
    DJNZ .ch_lp

    LD A, (PL_X)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD B, A
    LD A, (PL_Y)
    ADD A, 4
    SRL A
    SRL A
    SRL A
    LD C, A
    CALL GRID_IDX_BC
    LD HL, RAM_FLAME
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z

PLAYER_DIED:
    LD A, 2
    LD (G_MODE), A
    LD A, 45
    LD (WAIT_TMR), A
    LD A, 5
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

ADD_SCORE_DE:
    LD HL, (G_SCORE)
    ADD HL, DE
    LD (G_SCORE), HL
    RET

; ============================================================================
; FULL 31x21 SINGLE-SCREEN ARENA & HUD RENDERER
; ============================================================================
RENDER_B8_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; Top 2-Row HUD
    LD HL, STR_1UP
    LD B, 1
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD HL, (G_SCORE)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 1
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_STG
    LD B, 7
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_STAGE)
    INC A
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 9
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_BMB
    LD B, 12
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (PL_MAX_B)
    ADD A, '0'
    LD (NUM_STR), A
    LD HL, NUM_STR
    LD B, 14
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_FIR
    LD B, 17
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (PL_RANGE)
    ADD A, '0'
    LD (NUM_STR), A
    LD HL, NUM_STR
    LD B, 19
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_FOE
    LD B, 22
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_ENEMIES)
    ADD A, '0'
    LD (NUM_STR), A
    LD HL, NUM_STR
    LD B, 24
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_MAN
    LD B, 27
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_LIVES)
    ADD A, '0'
    LD (NUM_STR), A
    LD HL, NUM_STR
    LD B, 29
    LD C, 1
    LD D, 0
    CALL PNT_STR

    ; Stamp 31x21 arena into rows 2..22, cols 0..30!
    LD HL, RAM_GRID
    LD IX, RAM_FLAME
    LD DE, RAM_PNT + 2*32
    LD C, 21
.ry:
    LD B, 31
.rx:
    LD A, (IX+0)
    OR A
    JR Z, .uc
    AND $E0
    CP $20
    LD A, 6
    JR Z, .wr
    LD A, (IX+0)
    AND $E0
    CP $40
    LD A, 7
    JR Z, .wr
    LD A, 8
    JR .wr
.uc:
    LD A, (HL)
    OR A
    LD A, 1
    JR Z, .wr
    LD A, (HL)
    CP 1
    LD A, 2
    JR Z, .wr
    LD A, (HL)
    CP 2
    LD A, 3
    JR Z, .wr
    LD A, (HL)
    CP 10
    JR C, .u2
    LD A, 3
    JR .wr
.u2:
    CP 3
    JR NZ, .u3
    LD A, (V_FRAME)
    AND 8
    LD A, 4
    JR Z, .wr
    LD A, 5
    JR .wr
.u3:
    CP 4
    LD A, 9
    JR Z, .wr
    LD A, (HL)
    CP 5
    LD A, 10
    JR Z, .wr
    LD A, 11
.wr:
    LD (DE), A
    INC HL
    INC IX
    INC DE
    DJNZ .rx
    INC DE                  ; skip col 31 to start next PNT row!
    DEC C
    JR NZ, .ry

    LD A, (G_MODE)
    OR A
    JR Z, .bm_t
    CP 3
    JR Z, .bm_c
    CP 4
    JR Z, .bm_o
    RET
.bm_t:
    LD HL, STR_TITLE
    LD B, 7
    LD C, 11
    LD D, 0
    CALL PNT_STR
    LD HL, STR_START
    LD B, 8
    LD C, 13
    LD D, 96
    CALL PNT_STR
    RET
.bm_c:
    LD HL, STR_CLEAR
    LD B, 10
    LD C, 12
    LD D, 0
    CALL PNT_STR
    RET
.bm_o:
    LD HL, STR_OVER
    LD B, 11
    LD C, 11
    LD D, 0
    CALL PNT_STR
    LD HL, STR_RETRY
    LD B, 9
    LD C, 13
    LD D, 96
    CALL PNT_STR
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    LD A, (PL_Y)
    ADD A, 15               ; row 2 = Y=16 -> write Y-1
    OUT (VDP_DATA), A
    LD A, (PL_X)
    OUT (VDP_DATA), A
    LD A, (PL_MOVED)
    OR A
    JR Z, .p0
    LD A, (V_FRAME)
    AND 4
    JR Z, .p0
    LD A, 1
    JR .pp
.p0:
    XOR A
.pp:
    OUT (VDP_DATA), A
    LD A, (G_MODE)
    CP 2
    LD A, 15
    JR NZ, .pc
    LD A, (V_FRAME)
    AND 4
    LD A, 8
    JR Z, .pc
    LD A, 15
.pc:
    OUT (VDP_DATA), A

    LD HL, SAT_ROT
    INC (HL)
    LD A, (HL)
.sm:
    CP 6
    JR C, .so
    SUB 6
    JR .sm
.so:
    LD B, 6
.sl:
    PUSH BC
    PUSH AF
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, ENEMY_TBL
    ADD IX, DE
    LD A, (IX+0)
    OR A
    JR Z, .sn
    LD A, (IX+2)
    ADD A, 15
    OUT (VDP_DATA), A
    LD A, (IX+1)
    OUT (VDP_DATA), A
    LD A, (IX+4)
    OR A
    JR NZ, .sc
    LD A, (V_FRAME)
    AND 8
    LD A, 2
    JR Z, .sp
    LD A, 3
    JR .sp
.sc:
    LD A, 4
.sp:
    OUT (VDP_DATA), A
    LD A, (IX+5)
    OUT (VDP_DATA), A
.sn:
    POP AF
    INC A
    CP 6
    JR C, .sw
    XOR A
.sw:
    POP BC
    DJNZ .sl
    LD A, $D0
    OUT (VDP_DATA), A
    EI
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
    LD (K_A), A
.r1:
    BIT 4, B
    JR NZ, .r2
    LD A, 1
    LD (K_L), A
.r2:
    BIT 5, B
    JR NZ, .r3
    LD A, 1
    LD (K_U), A
.r3:
    BIT 6, B
    JR NZ, .r4
    LD A, 1
    LD (K_D), A
.r4:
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
    LD (K_A), A
    RET

PLAY_SFX:
    LD (SFX_TYPE), A
    CP 2
    LD A, 20
    JR Z, .st
    CP 4
    LD A, 22
    JR Z, .st
    CP 5
    LD A, 24
    JR Z, .st
    LD A, 8
.st:
    LD (SFX_TMR), A
    RET

SFX_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .so
    DEC A
    LD (SFX_TMR), A
    LD C, A
    LD A, (SFX_TYPE)
    CP 2
    JR Z, .s_exp
    CP 3
    JR Z, .s_itm
    CP 4
    JR Z, .s_clr
    CP 5
    JR Z, .s_die
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $C0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_exp:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 24
    CALL PSG_OUT
    LD A, C
    SRL A
    ADD A, 4
    LD E, A
    LD A, 8
    CALL PSG_OUT
    RET
.s_itm:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 10
    SUB C
    ADD A, A
    ADD A, $20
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
.s_clr:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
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
.s_die:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 24
    SUB C
    ADD A, A
    ADD A, A
    ADD A, $50
    LD E, A
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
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

ENEMY_INIT_TBL:
    DB 1, 29*8,  1*8, 1, 0,  8, 0, 0
    DB 1,  1*8, 19*8, 0, 0,  8, 0, 0
    DB 1, 29*8, 19*8, 1, 1,  7, 0, 0
    DB 1, 15*8,  1*8, 3, 0,  8, 0, 0
    DB 1, 15*8, 19*8, 2, 1,  7, 0, 0
    DB 1, 29*8,  9*8, 1, 1, 11, 0, 0

STR_1UP:        DB "1UP", 0
STR_STG:        DB "STG", 0
STR_BMB:        DB "BMB", 0
STR_FIR:        DB "FIR", 0
STR_FOE:        DB "FOE", 0
STR_MAN:        DB "MAN", 0
STR_TITLE:      DB "BOMBERMAN 8X8!!", 0
STR_START:      DB "[SPACE] TO START", 0
STR_CLEAR:      DB "STAGE CLEAR!!", 0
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
    INCBIN "build/wave1_8x8_assets/bmb8_pgt.bin"
DATA_PCT:
    INCBIN "build/wave1_8x8_assets/bmb8_pct.bin"
DATA_SGT:
    INCBIN "build/wave1_8x8_assets/bmb8_sgt.bin"
DATA_STAGES:
    INCBIN "build/wave1_8x8_assets/bmb8_stages.bin"
