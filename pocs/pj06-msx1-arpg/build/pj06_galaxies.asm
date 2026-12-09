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
G_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EV1, 3=EV2, 4=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
FILLED_CNT  EQU $C505       ; 6..36
SYM_ERR     EQU $C506
CONN_ERR    EQU $C507
CUR_GAL     EQU $C508
GAL_TOT     EQU $C509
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
K_CLR       EQU $C52D
K_RST       EQU $C52E
K_NUM       EQU $C52F       ; 0 or 1..6
OLD_U       EQU $C530
OLD_D       EQU $C531
OLD_L       EQU $C532
OLD_R       EQU $C533
OLD_ACT     EQU $C534
OLD_CLR     EQU $C535
OLD_RST     EQU $C536
OLD_NUM     EQU $C537

STAR_X      EQU $C540       ; 6B
STAR_Y      EQU $C546       ; 6B
STAR_GRID   EQU $C550       ; 36B (0=none, 1..6=star of galaxy k)
WORK_GRID   EQU $C580       ; 36B (0=unassigned, 1..6)
VISITED     EQU $C5B0       ; 36B
BFS_Q       EQU $C5E0       ; 40B
LINE_STR    EQU $C610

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
    CALL GX_UPDATE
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
    LD DE, 12
.is_ad:
    ADD HL, DE
    DJNZ .is_ad
.is_cp:
    LD DE, STAR_X
    LD BC, 12
    LDIR

    LD HL, STAR_GRID
    LD DE, STAR_GRID + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    ; Place 6 stars into STAR_GRID
    LD B, 6
    LD C, 0
.ps_l:
    LD E, C
    LD D, 0
    LD HL, STAR_Y
    ADD HL, DE
    LD A, (HL)
    CALL MUL6_A
    LD HL, STAR_X
    ADD HL, DE
    ADD A, (HL)
    LD E, A
    LD HL, STAR_GRID
    ADD HL, DE
    LD A, C
    INC A
    LD (HL), A
    INC C
    DJNZ .ps_l

    LD HL, STAR_GRID
    LD DE, WORK_GRID
    LD BC, 36
    LDIR

    XOR A
    LD (G_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL EVAL_PART1
    CALL EVAL_PART2
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

; Part 1: Count FILLED_CNT & check 180-deg point symmetry for all assigned cells
EVAL_PART1:
    XOR A
    LD (FILLED_CNT), A
    LD (SYM_ERR), A
    LD (CONN_ERR), A

    LD B, 6
    LD C, 0                 ; y
.sy_y:
    PUSH BC
    LD B, 6
    LD E, 0                 ; x
.sy_x:
    PUSH BC
    LD A, C
    CALL MUL6_A
    ADD A, E
    CALL GET_WORK_A
    OR A
    JR Z, .sy_nx
    LD (CUR_GAL), A         ; k = 1..6
    LD HL, FILLED_CNT
    INC (HL)
    ; Reflected coords: rx = 2*STAR_X[k-1] - E, ry = 2*STAR_Y[k-1] - C
    PUSH DE
    LD D, 0
    DEC A
    LD L, A
    LD H, 0
    PUSH BC
    LD BC, STAR_X
    ADD HL, BC
    POP BC
    LD A, (HL)
    ADD A, A
    SUB E
    CP 6
    JR NC, .sy_bad
    LD B, A                 ; B = rx
    LD A, (CUR_GAL)
    DEC A
    LD L, A
    LD H, 0
    LD DE, STAR_Y
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    SUB C
    CP 6
    JR NC, .sy_bad
    CALL MUL6_A
    ADD A, B
    CALL GET_WORK_A
    LD HL, CUR_GAL
    CP (HL)
    JR Z, .sy_ok
.sy_bad:
    LD HL, SYM_ERR
    INC (HL)
.sy_ok:
    POP DE
.sy_nx:
    INC E
    POP BC
    DJNZ .sy_x
    POP BC
    INC C
    DJNZ .sy_y
    RET

; Part 2: Check connectivity of each galaxy k=1..6 from its star center
EVAL_PART2:
    LD A, 1
    LD (CUR_GAL), A
.cg_lp:
    ; Count total cells in CUR_GAL
    LD A, (CUR_GAL)
    LD C, A
    LD HL, WORK_GRID
    LD B, 36
    LD D, 0
.cnt_g:
    LD A, (HL)
    CP C
    JR NZ, .cnt_n
    INC D
.cnt_n:
    INC HL
    DJNZ .cnt_g
    LD A, D
    LD (GAL_TOT), A

    ; BFS from star center (STAR_X[k-1], STAR_Y[k-1])
    LD HL, VISITED
    LD DE, VISITED + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    LD A, (CUR_GAL)
    DEC A
    LD E, A
    LD D, 0
    LD HL, STAR_Y
    ADD HL, DE
    LD A, (HL)
    CALL MUL6_A
    LD HL, STAR_X
    ADD HL, DE
    ADD A, (HL)             ; star idx
    LD (BFS_Q), A
    LD E, A
    LD HL, VISITED
    ADD HL, DE
    LD (HL), 1
    XOR A
    LD (Q_HEAD), A
    LD A, 1
    LD (Q_TAIL), A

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
    LD A, (HL)
    CALL ENQ_GAL_NEI
    JR .bfs_lp

.bfs_dn:
    LD A, (Q_TAIL)
    LD HL, GAL_TOT
    CP (HL)
    JR Z, .cg_nx
    LD HL, CONN_ERR
    INC (HL)
.cg_nx:
    LD A, (CUR_GAL)
    INC A
    LD (CUR_GAL), A
    CP 7
    JR C, .cg_lp

    LD A, (SYM_ERR)
    OR A
    JR Z, .ck_con
    LD A, 1                 ; "ASYMMETRIC!! EACH GALAXY MUST BE 180-DEG SYMMETRIC!"
    JP SET_MSG_A
.ck_con:
    LD A, (CONN_ERR)
    OR A
    JR Z, .ck_win
    LD A, 2                 ; "SPLIT GALAXY!! ALL CELLS OF A GALAXY MUST CONNECT!"
    JP SET_MSG_A
.ck_win:
    LD A, (FILLED_CNT)
    CP 36
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 3                 ; "GALAXIES SOLVED!! ALL 6 SYMMETRIC! [Z]:NEXT"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

ENQ_GAL_NEI:
    LD B, 0
.eg_d:
    CP 6
    JR C, .eg_o
    SUB 6
    INC B
    JR .eg_d
.eg_o:
    LD C, A
    LD A, B
    CALL MUL6_A
    ADD A, C
    LD E, A
    LD A, C
    OR A
    JR Z, .eg_r
    LD A, E
    DEC A
    CALL TRY_ENQ_G
.eg_r:
    LD A, C
    CP 5
    JR NC, .eg_u
    LD A, E
    INC A
    CALL TRY_ENQ_G
.eg_u:
    LD A, B
    OR A
    JR Z, .eg_dn
    LD A, E
    SUB 6
    CALL TRY_ENQ_G
.eg_dn:
    LD A, B
    CP 5
    RET NC
    LD A, E
    ADD A, 6
    JP TRY_ENQ_G

TRY_ENQ_G:
    PUSH BC
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .tg_ex
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    LD HL, CUR_GAL
    CP (HL)
    JR NZ, .tg_ex
    LD HL, VISITED
    ADD HL, DE
    LD (HL), 1
    LD A, (Q_TAIL)
    LD C, A
    INC A
    LD (Q_TAIL), A
    LD A, E
    LD E, C
    LD HL, BFS_Q
    ADD HL, DE
    LD (HL), A
.tg_ex:
    POP DE
    POP BC
    RET

GET_WORK_A:
    PUSH DE
    LD E, A
    LD D, 0
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)
    POP DE
    RET

MUL6_A:
    PUSH DE
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    POP DE
    RET

; Render 6x6 16x16px grid at cols 10..21, rows 2..13!
RENDER_BOARD:
    LD IX, RAM_PNT + 2*32 + 10
    LD DE, 0
    LD B, 6
.rb_y:
    PUSH BC
    LD B, 6
.rb_x:
    LD HL, WORK_GRID
    ADD HL, DE
    LD A, (HL)              ; 0..6
    ADD A, A
    ADD A, A
    INC A                   ; 1 + col*4
    LD C, A
    LD HL, STAR_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, C
    JR Z, .wr4
    ADD A, 28               ; Star tile 29..56!
.wr4:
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
    LD DE, 52
    ADD IX, DE
    POP DE
    POP BC
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

GX_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .gx_s
    JP INIT_STAGE
.gx_s:
    LD A, (G_STATE)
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
    LD (G_STATE), A
    RET

.st_ev2:
    CALL EVAL_PART2
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 4
    LD (G_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (SYM_ERR)
    LD HL, CONN_ERR
    ADD A, (HL)
    OR A
    JR NZ, .rn_ok
    LD A, (FILLED_CNT)
    CP 36
    JR NZ, .rn_ok
    LD A, 1
    LD (G_STATE), A
    RET
.rn_ok:
    XOR A
    LD (G_STATE), A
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
    JR Z, .ck_num
    LD A, (CUR_Y)
    CP 5
    JR NC, .ck_num
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_num:
    LD A, (K_NUM)
    LD HL, OLD_NUM
    CALL EDGE_KEY
    OR A
    JR Z, .ck_act
    LD B, A
    CALL IS_CUR_STAR
    OR A
    RET NZ
    LD (HL), B
    JR .re
.ck_act:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    JR Z, .ck_clr
    CALL IS_CUR_STAR
    OR A
    RET NZ
    LD A, (HL)
    INC A
    CP 7
    JR C, .sv
    XOR A
.sv:
    LD (HL), A
    JR .re
.ck_clr:
    LD A, (K_CLR)
    LD HL, OLD_CLR
    CALL EDGE_KEY
    OR A
    RET Z
    CALL IS_CUR_STAR
    OR A
    RET NZ
    LD (HL), 0
.re:
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (G_STATE), A
    RET

IS_CUR_STAR:
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, STAR_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .st
    LD HL, WORK_GRID
    ADD HL, DE
    XOR A
    RET
.st:
    LD A, 1
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (G_STATE)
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
    LD (IY+3), 15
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
    JP NZ, GX_R17
    BIT 1, (HL)
    JP NZ, GX_R18
    BIT 2, (HL)
    JP NZ, GX_R20L
    BIT 3, (HL)
    JP NZ, GX_R20R
    RET
GX_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (STAGE_NO)
    INC A
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (FILLED_CNT)
    LD HL, LINE_STR + 16
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
GX_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (SYM_ERR)
    LD HL, LINE_STR + 4
    CALL FMT2_A_HL
    LD A, (CONN_ERR)
    LD HL, LINE_STR + 13
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
GX_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
GX_R20R:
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
    LD BC, 7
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
    LD (K_CLR), A
.r7:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r8
    LD A, 1
    LD (K_RST), A
.r8:
    LD A, 0
    CALL SNSMAT
    LD B, A
    BIT 1, B
    JR NZ, .n2
    LD A, 1
    LD (K_NUM), A
    RET
.n2: BIT 2, B
     JR NZ, .n3
     LD A, 2
     LD (K_NUM), A
     RET
.n3: BIT 3, B
     JR NZ, .n4
     LD A, 3
     LD (K_NUM), A
     RET
.n4: BIT 4, B
     JR NZ, .n5
     LD A, 4
     LD (K_NUM), A
     RET
.n5: BIT 5, B
     JR NZ, .n6
     LD A, 5
     LD (K_NUM), A
     RET
.n6: BIT 6, B
     RET NZ
     LD A, 6
     LD (K_NUM), A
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

STR_R17_STATIC: DB "GALAXIES STG:1/3 FILLED:06/36                           ", 0
STR_R18_STATIC: DB "SPIRAL: SYM:00 SPLIT:00  [6X6]                          ", 0
TPL_R17_DYN:    DB " STG:1/3 FILLED:06/36           ", 0
TPL_R18_DYN:    DB "SYM:00 SPLIT:00  [6X6]          ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z/1-6]:GALAXY  [X]:CLEAR  [R]:RESET       ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3
M_0:            DB "ASSIGN EACH CELL TO A 180-DEG SYMMETRIC GALAXY!         ", 0
M_1:            DB "ASYMMETRIC!! EACH GALAXY MUST BE 180-DEG SYMMETRIC!     ", 0
M_2:            DB "SPLIT GALAXY!! ALL CELLS OF A GALAXY MUST CONNECT!      ", 0
M_3:            DB "GALAXIES SOLVED!! ALL 6 SYMMETRIC! [Z]:NEXT [R]:RETRY   ", 0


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
DATA_PGT:       INCBIN "build/puzzle4_assets/gx_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle4_assets/gx_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle4_assets/gx_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle4_assets/gx_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle4_assets/gx_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LEVELS:    INCBIN "build/puzzle4_assets/gx_levels.bin"
