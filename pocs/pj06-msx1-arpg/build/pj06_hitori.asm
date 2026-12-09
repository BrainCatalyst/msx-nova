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

RAM_PNT     EQU $C000
RAM_SAT     EQU $C300
RAM_HUD_PAT EQU $C400

V_FRAME     EQU $C500
STAGE_NO    EQU $C501       ; 0..2
H_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
SHADE_CNT   EQU $C505
DUP_CNT     EQU $C506
ADJ_ERR     EQU $C507
CONN_ERR    EQU $C508
WHITE_TOT   EQU $C509
Q_HEAD      EQU $C50A
Q_TAIL      EQU $C50B
TMP_A       EQU $C50C

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B
SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527
K_U         EQU $C528
K_D         EQU $C529
K_L         EQU $C52A
K_R         EQU $C52B
K_ACT       EQU $C52C
K_MARK      EQU $C52D
K_RST       EQU $C52E
OLD_U       EQU $C52F
OLD_D       EQU $C530
OLD_L       EQU $C531
OLD_R       EQU $C532
OLD_ACT     EQU $C533
OLD_MARK    EQU $C534
OLD_RST     EQU $C535

DIGITS      EQU $C540       ; 36B (1..6)
STATE_GRID  EQU $C570       ; 36B (0=White, 1=Shaded, 2=Circled)
ERR_GRID    EQU $C5A0       ; 36B (0=ok, 1=adj shaded error)
VISITED     EQU $C5D0       ; 36B
BFS_Q       EQU $C600       ; 40B
SEEN_MASK   EQU $C630       ; 1B bitmask for 1..6 dup check
LINE_STR    EQU $C640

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
    LD B, $E2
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
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 512
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 512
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
    LD BC, 32
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI
    XOR A
    LD (STAGE_NO), A
    CALL INIT_STAGE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    DI
    CALL BLIT_SAT
    LD A, (BG_READY)
    OR A
    JR Z, .vb_hud
    XOR A
    LD (BG_READY), A
    CALL BLIT_PNT_TOP
    JR .vb_done
.vb_hud:
    LD A, (HUD_JOB_LEN)
    OR A
    JR Z, .vb_done
    CALL BLIT_HUD_JOB
.vb_done:
    EI
    CALL READ_INPUTS
    CALL HT_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_STAGE:
    LD A, (STAGE_NO)
    LD B, A
    LD HL, DATA_LEVELS
    OR A
    JR Z, .is_cp
    LD DE, 36
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, DIGITS
    LD BC, 36
    LDIR

    LD HL, STATE_GRID
    LD DE, STATE_GRID + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    XOR A
    LD (H_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL EVAL_BOARD
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

EVAL_BOARD:
    CALL EVAL_PART1
    JP EVAL_PART2

EVAL_PART1:
    LD HL, ERR_GRID
    LD DE, ERR_GRID + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    XOR A
    LD (SHADE_CNT), A
    LD (DUP_CNT), A
    LD (ADJ_ERR), A
    LD (CONN_ERR), A

    ; 1) Count shaded & check ortho adjacency between shaded cells
    LD B, 6
    LD C, 0
.ad_y:
    PUSH BC
    LD B, 6
    LD E, 0
.ad_x:
    PUSH BC
    LD A, C
    CALL MUL6_A
    ADD A, E
    LD (TMP_A), A
    CALL GET_STATE_A
    CP 1
    JR NZ, .ad_nx
    LD HL, SHADE_CNT
    INC (HL)
    ; Check right (x < 5)
    LD A, E
    CP 5
    JR NC, .ad_dn
    LD A, (TMP_A)
    INC A
    CALL GET_STATE_A
    CP 1
    JR NZ, .ad_dn
    LD A, (TMP_A)
    CALL MARK_ERR_A
    INC A
    CALL MARK_ERR_A
.ad_dn:
    LD A, C
    CP 5
    JR NC, .ad_nx
    LD A, (TMP_A)
    ADD A, 6
    CALL GET_STATE_A
    CP 1
    JR NZ, .ad_nx
    LD A, (TMP_A)
    CALL MARK_ERR_A
    ADD A, 6
    CALL MARK_ERR_A
.ad_nx:
    INC E
    POP BC
    DJNZ .ad_x
    POP BC
    INC C
    DJNZ .ad_y

    ; 2) Check row & col duplicates among unshaded cells
    LD B, 6
    LD C, 0
.dr_y:
    PUSH BC
    XOR A
    LD (SEEN_MASK), A
    LD B, 6
    LD E, 0
.dr_x:
    LD A, C
    CALL MUL6_A
    ADD A, E
    CALL CHECK_DUP_A
    INC E
    DJNZ .dr_x
    POP BC
    INC C
    DJNZ .dr_y

    LD B, 6
    LD E, 0
.dc_x:
    PUSH BC
    XOR A
    LD (SEEN_MASK), A
    LD B, 6
    LD C, 0
.dc_y:
    LD A, C
    CALL MUL6_A
    ADD A, E
    CALL CHECK_DUP_A
    INC C
    DJNZ .dc_y
    POP BC
    INC E
    DJNZ .dc_x
    RET

EVAL_PART2:
    ; 3) White-region BFS connectivity check
    LD A, 36
    LD HL, SHADE_CNT
    SUB (HL)
    LD (WHITE_TOT), A
    OR A
    JR NZ, .bfs_find
    LD A, 1
    LD (CONN_ERR), A
    JR .eval_msg

.bfs_find:
    LD HL, VISITED
    LD DE, VISITED + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    ; Find first unshaded cell
    LD HL, STATE_GRID
    LD B, 36
    LD C, 0
.f0:
    LD A, (HL)
    CP 1
    JR NZ, .f0_ok
    INC HL
    INC C
    DJNZ .f0
.f0_ok:
    XOR A
    LD (Q_HEAD), A
    LD A, 1
    LD (Q_TAIL), A
    LD A, C
    LD (BFS_Q), A
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD (HL), 1

.bfs_lp:
    LD A, (Q_HEAD)
    LD HL, Q_TAIL
    CP (HL)
    JR Z, .bfs_dn
    LD E, A
    LD D, 0
    INC A
    LD (Q_HEAD), A
    LD HL, BFS_Q
    ADD HL, DE
    LD A, (HL)               ; idx = 0..35
    CALL ENQ_WHITE_NEI
    JR .bfs_lp
.bfs_dn:
    LD A, (Q_TAIL)
    LD HL, WHITE_TOT
    CP (HL)
    JR Z, .eval_msg
    LD A, 1
    LD (CONN_ERR), A

.eval_msg:
    LD A, (ADJ_ERR)
    OR A
    JR Z, .ck_con
    LD A, 1                 ; "SHADED CELLS CANNOT TOUCH HORIZ OR VERT!"
    JP SET_MSG_A
.ck_con:
    LD A, (CONN_ERR)
    OR A
    JR Z, .ck_dup
    LD A, 2                 ; "WHITE REGION SPLIT!! ALL WHITE CELLS MUST CONNECT!"
    JP SET_MSG_A
.ck_dup:
    LD A, (DUP_CNT)
    OR A
    JR Z, .is_win
    LD A, 0                 ; "SHADE DUPLICATES SO NO DIGIT REPEATS IN ROW/COL!"
    JP SET_MSG_A
.is_win:
    LD A, 3                 ; "HITORI SOLVED!! NO DUPS, NO TOUCH, ALL CONNECTED!"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

ENQ_WHITE_NEI:
    LD B, 0
.ew_d:
    CP 6
    JR C, .ew_o
    SUB 6
    INC B
    JR .ew_d
.ew_o:
    LD C, A                 ; C=x, B=y
    ; idx = B*6 + C
    LD A, B
    CALL MUL6_A
    ADD A, C
    LD E, A                 ; E = idx
    ; Left
    LD A, C
    OR A
    JR Z, .ew_r
    LD A, E
    DEC A
    CALL TRY_ENQ_W
.ew_r:
    LD A, C
    CP 5
    JR NC, .ew_u
    LD A, E
    INC A
    CALL TRY_ENQ_W
.ew_u:
    LD A, B
    OR A
    JR Z, .ew_dn
    LD A, E
    SUB 6
    CALL TRY_ENQ_W
.ew_dn:
    LD A, B
    CP 5
    RET NC
    LD A, E
    ADD A, 6
    JP TRY_ENQ_W

TRY_ENQ_W:
    PUSH BC
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .tw_ex
    LD HL, STATE_GRID
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .tw_ex
    LD HL, VISITED
    ADD HL, DE
    LD (HL), 1
    LD A, (Q_TAIL)
    LD C, A
    INC A
    LD (Q_TAIL), A
    LD A, E
    LD E, C
    LD D, 0
    LD HL, BFS_Q
    ADD HL, DE
    LD (HL), A
.tw_ex:
    POP DE
    POP BC
    RET

CHECK_DUP_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, STATE_GRID
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .cd_ex
    LD HL, DIGITS
    ADD HL, DE
    LD A, (HL)              ; 1..6
    LD B, A
    LD A, 1
.cd_sh:
    DEC B
    JR Z, .cd_mk
    ADD A, A
    JR .cd_sh
.cd_mk:
    LD B, A
    LD A, (SEEN_MASK)
    AND B
    JR Z, .cd_set
    LD HL, DUP_CNT
    INC (HL)
    JR .cd_ex
.cd_set:
    LD A, (SEEN_MASK)
    OR B
    LD (SEEN_MASK), A
.cd_ex:
    POP DE
    RET

MARK_ERR_A:
    PUSH AF
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, ERR_GRID
    ADD HL, DE
    LD (HL), 1
    LD A, 1
    LD (ADJ_ERR), A
    POP DE
    POP AF
    RET

GET_STATE_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, STATE_GRID
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET

MUL6_A:
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    RET

; Render 6x6 16x16px grid at cols 10..21, rows 2..13!
RENDER_BOARD:
    LD IX, RAM_PNT + 2*32 + 10
    LD DE, 0                ; cell_idx = 0..35
    LD B, 6
.rb_y:
    PUSH BC
    LD B, 6
.rb_x:
    LD HL, STATE_GRID
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .dr_sh
    CP 2
    JR Z, .dr_mk
    ; White digit: base = 1 + (d-1)*4
    LD HL, DIGITS
    ADD HL, DE
    LD A, (HL)
    DEC A
    ADD A, A
    ADD A, A
    INC A
    JR .wr_4
.dr_mk:
    ; Circled safe digit: base = 25 + (d-1)*4
    LD HL, DIGITS
    ADD HL, DE
    LD A, (HL)
    DEC A
    ADD A, A
    ADD A, A
    ADD A, 25
    JR .wr_4
.dr_sh:
    LD HL, ERR_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, 49
    JR Z, .wr_4
    LD A, 53                ; Red error shaded!
.wr_4:
    LD (IX+0), A
    INC A
    LD (IX+1), A
    INC A
    LD (IX+32), A
    INC A
    LD (IX+33), A
    INC DE
    INC IX
    INC IX
    DJNZ .rb_x
    PUSH DE
    LD DE, 52               ; 64 - 12 = 52!
    ADD IX, DE
    POP DE
    POP BC
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

HT_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .ht_s
    JP INIT_STAGE
.ht_s:
    LD A, (H_STATE)
    CP 2
    JR Z, .st_ev1
    CP 3
    JR Z, .st_ev2
    CP 4
    JR Z, .st_rn
    OR A
    JR Z, .play
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (STAGE_NO)
    INC A
    CP 3
    JR C, .ns
    XOR A
.ns:
    LD (STAGE_NO), A
    JP INIT_STAGE

.st_ev1:
    CALL EVAL_PART1
    LD A, 3
    LD (H_STATE), A
    RET

.st_ev2:
    CALL EVAL_PART2
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    LD (H_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (ADJ_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (CONN_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (DUP_CNT)
    OR A
    JR NZ, .rn_ok
    LD A, 1
    LD (H_STATE), A
    RET
.rn_ok:
    XOR A
    LD (H_STATE), A
    RET

.play:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .ck_r
    LD A, (CUR_X)
    OR A
    JR Z, .ck_r
    DEC A
    LD (CUR_X), A
    LD A, 1
    CALL PLAY_SFX
.ck_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ck_u
    LD A, (CUR_X)
    CP 5
    JR NC, .ck_u
    INC A
    LD (CUR_X), A
    LD A, 1
    CALL PLAY_SFX
.ck_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .ck_d
    LD A, (CUR_Y)
    OR A
    JR Z, .ck_d
    DEC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .ck_act
    LD A, (CUR_Y)
    CP 5
    JR NC, .ck_act
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_act:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_mk
    CALL GET_CUR_HL
    LD A, (HL)
    CP 1
    JR Z, .clr_c
    LD (HL), 1
    JR .re
.clr_c:
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (H_STATE), A
    RET

.ck_mk:
    LD A, (K_MARK)
    LD HL, OLD_MARK
    CALL EDGE_KEY
    OR A
    RET Z
    CALL GET_CUR_HL
    LD A, (HL)
    CP 2
    JR Z, .clr_c
    LD (HL), 2
    JR .re

GET_CUR_HL:
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, STATE_GRID
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (H_STATE)
    CP 1
    JR Z, .off
    LD A, (CUR_Y)
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, 10
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 8            ; Bright Red Frame
    LD (IY+4), $D0
    RET
.off:
    LD (IY+0), $D0
    RET

; --- Shared VBlank/HUD/Input/SFX ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 8
    OTIR
    RET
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
PREPARE_NEXT_VDP:
    LD A, (HUD_JOB_LEN)
    OR A
    RET NZ
    LD HL, HUD_DIRTY
    BIT 0, (HL)
    JP NZ, HT_R17
    BIT 1, (HL)
    JP NZ, HT_R18
    BIT 2, (HL)
    JP NZ, HT_R20L
    BIT 3, (HL)
    JP NZ, HT_R20R
    RET
HT_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 4), A
    LD A, (SHADE_CNT)
    LD HL, LINE_STR + 15
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
HT_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (DUP_CNT)
    LD HL, LINE_STR + 5
    CALL FMT2_A_HL
    LD A, (CONN_ERR)
    OR A
    JR Z, .r18_c
    LD A, 'S'
    LD (LINE_STR + 14), A
    LD A, 'P'
    LD (LINE_STR + 15), A
    LD A, 'L'
    LD (LINE_STR + 16), A
    LD A, 'I'
    LD (LINE_STR + 17), A
    LD A, 'T'
    LD (LINE_STR + 18), A
.r18_c:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
HT_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
HT_R20R:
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
FMT2_A_HL:
    LD B, '0'
.f2:
    CP 10
    JR C, .f2o
    SUB 10
    INC B
    JR .f2
.f2o:
    LD (HL), B
    INC HL
    ADD A, '0'
    LD (HL), A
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
READ_INPUTS:
    LD HL, K_U
    LD DE, K_U + 1
    LD BC, 6
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_ACT), A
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
    JR NZ, .r6
    LD A, 1
    LD (K_ACT), A
.r6:
    BIT 5, B
    JR NZ, .r7
    LD A, 1
    LD (K_MARK), A
.r7:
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
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, A
    ADD A, $1E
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
.so:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 8
    LD E, 0
    CALL PSG_OUT
    RET

STR_R17_STATIC: DB "HITORI  STG:1/3 SHADED:00                               ", 0
STR_R18_STATIC: DB "RULES : DUPS:00 WHITE:OK    [6X6]                       ", 0
TPL_R17_DYN:    DB "STG:1/3 SHADED:00               ", 0
TPL_R18_DYN:    DB "DUPS:00 WHITE:OK    [6X6]       ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:SHADE  [X]:SAFE MARK  [R]:RESET        ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3
M_0:            DB "SHADE DUPLICATES SO NO DIGIT REPEATS IN ROW OR COL!     ", 0
M_1:            DB "ERROR!! SHADED CELLS CANNOT TOUCH HORIZ OR VERT!        ", 0
M_2:            DB "ERROR!! WHITE REGION SPLIT! ALL WHITE MUST CONNECT!     ", 0
M_3:            DB "HITORI SOLVED!! ALL RULES SATISFIED! [Z]:NEXT [R]:RETRY ", 0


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
DATA_PGT:       INCBIN "build/puzzle2_assets/ht_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle2_assets/ht_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle2_assets/ht_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle2_assets/ht_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle2_assets/ht_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle2_assets/ht_levels.bin"
