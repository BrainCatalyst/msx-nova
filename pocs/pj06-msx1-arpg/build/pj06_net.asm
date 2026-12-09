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
RNG_SEED    EQU $C501
N_STATE     EQU $C502       ; 0=PLAY, 1=SOLVED, 2=EVAL, 3=RENDER
CUR_X       EQU $C503       ; 0..5
CUR_Y       EQU $C504       ; 0..5
POWER_CNT   EQU $C505       ; 1..36
LOOP_ERR    EQU $C506
MOVES       EQU $C507       ; u16
STK_TOP     EQU $C509
Q_HEAD      EQU $C50A
Q_TAIL      EQU $C50B
TMP_U       EQU $C50C
TMP_DIR     EQU $C50D
TMP_TRY     EQU $C50E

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
K_CW        EQU $C52C
K_CCW       EQU $C52D
K_RST       EQU $C52E
OLD_U       EQU $C52F
OLD_D       EQU $C530
OLD_L       EQU $C531
OLD_R       EQU $C532
OLD_CW      EQU $C533
OLD_CCW     EQU $C534
OLD_RST     EQU $C535

GRID        EQU $C540       ; 36B (bitmask 1..15: 1=U, 2=R, 4=D, 8=L)
POWERED     EQU $C570       ; 36B (0=unlit, 1=powered)
VISITED     EQU $C5A0       ; 36B
PARENT_C    EQU $C5D0       ; 36B (255=none, else parent idx)
BFS_Q       EQU $C600       ; 40B (shared w/ DFS stack)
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
    LD BC, 968
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 968
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 968
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 968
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
    LD A, $5D
    LD (RNG_SEED), A
    CALL INIT_GAME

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
    CALL NT_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    ; Generate a 100% solvable 6x6 spanning tree rooted at server (2,2) = idx 14!
    LD HL, GRID
    LD DE, GRID + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    LD HL, VISITED
    LD DE, VISITED + 1
    LD BC, 35
    LD (HL), 0
    LDIR

    LD A, 14
    LD (BFS_Q), A
    LD (VISITED + 14), A    ; non-zero
    LD A, 1
    LD (STK_TOP), A

.dfs_lp:
    LD A, (STK_TOP)
    OR A
    JR Z, .dfs_done
    DEC A
    LD E, A
    LD D, 0
    LD HL, BFS_Q
    ADD HL, DE
    LD A, (HL)
    LD (TMP_U), A           ; u = top of stack

    CALL NEXT_RNG
    AND 3
    LD (TMP_DIR), A
    LD A, 4
    LD (TMP_TRY), A

.try_dir:
    LD A, (TMP_U)
    CALL GET_NEI_DIR        ; inputs: A=u, (TMP_DIR)=0..3 -> Carry=valid, A=v
    JR NC, .next_d
    ; Check VISITED[v] == 0
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD C, (HL)
    LD A, C
    OR A
    JR NZ, .next_d
    ; Found unvisited neighbor v = E!
    LD (HL), 1
    ; Add edge u <-> v in GRID
    LD A, (TMP_DIR)
    CALL DIR_BIT_A          ; bit for u->v
    LD C, A
    LD A, (TMP_U)
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, GRID
    ADD HL, DE
    LD A, (HL)
    OR C
    LD (HL), A
    POP DE
    ; Opposite bit for v->u
    LD A, (TMP_DIR)
    XOR 2
    CALL DIR_BIT_A
    LD C, A
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    OR C
    LD (HL), A
    ; Push v onto stack
    LD A, (STK_TOP)
    LD L, A
    LD H, 0
    INC A
    LD (STK_TOP), A
    LD BC, BFS_Q
    ADD HL, BC
    LD (HL), E
    JR .dfs_lp

.next_d:
    LD A, (TMP_DIR)
    INC A
    AND 3
    LD (TMP_DIR), A
    LD HL, TMP_TRY
    DEC (HL)
    JR NZ, .try_dir
    ; Pop stack
    LD HL, STK_TOP
    DEC (HL)
    JP .dfs_lp

.dfs_done:
    ; Scramble every cell by 1..3 CW rotations (guarantees non-trivial puzzle!)
    LD B, 36
    LD HL, GRID
.sc_lp:
    PUSH BC
    CALL NEXT_RNG
    AND 3
    OR A
    JR NZ, .sc_r
    LD A, 1
.sc_r:
    LD B, A
    LD A, (HL)
.sc_rot:
    CALL ROT_CW_A
    DJNZ .sc_rot
    LD (HL), A
    INC HL
    POP BC
    DJNZ .sc_lp

    XOR A
    LD (N_STATE), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD A, 2
    LD (CUR_X), A
    LD (CUR_Y), A
    LD HL, 0
    LD (MOVES), HL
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

; Given A = u (0..35) and (TMP_DIR) = 0:U, 1:R, 2:D, 3:L -> Carry=1 & A=v if inside 6x6
GET_NEI_DIR:
    LD B, 0
.gn_d:
    CP 6
    JR C, .gn_o
    SUB 6
    INC B
    JR .gn_d
.gn_o:
    ; A = x, B = y
    LD C, A
    LD A, (TMP_DIR)
    OR A
    JR Z, .d_u
    CP 1
    JR Z, .d_r
    CP 2
    JR Z, .d_dn
    ; Left: x > 0
    LD A, C
    OR A
    RET Z
    LD A, B
    CALL MUL6_A
    ADD A, C
    DEC A
    SCF
    RET
.d_u:
    LD A, B
    OR A
    RET Z
    DEC A
    CALL MUL6_A
    ADD A, C
    SCF
    RET
.d_r:
    LD A, C
    CP 5
    RET NC
    LD A, B
    CALL MUL6_A
    ADD A, C
    INC A
    SCF
    RET
.d_dn:
    LD A, B
    CP 5
    RET NC
    LD A, B
    INC A
    CALL MUL6_A
    ADD A, C
    SCF
    RET

DIR_BIT_A:
    OR A
    JR Z, .b1
    CP 1
    JR Z, .b2
    CP 2
    JR Z, .b4
    LD A, 8
    RET
.b1: LD A, 1
     RET
.b2: LD A, 2
     RET
.b4: LD A, 4
     RET

ROT_CW_A:
    ADD A, A
    BIT 4, A
    JR Z, .rc_ok
    RES 4, A
    SET 0, A
.rc_ok:
    RET

ROT_CCW_A:
    SRL A
    RET NC
    SET 3, A
    RET

MUL6_A:
    ADD A, A
    LD D, A
    ADD A, A
    ADD A, D
    RET

EVAL_BOARD:
    LD HL, POWERED
    LD DE, POWERED + 1
    LD BC, 35
    LD (HL), 0
    LDIR
    LD HL, PARENT_C
    LD DE, PARENT_C + 1
    LD BC, 35
    LD (HL), 255
    LDIR

    XOR A
    LD (LOOP_ERR), A
    LD (Q_HEAD), A
    LD A, 1
    LD (Q_TAIL), A
    LD (POWER_CNT), A
    LD A, 14                ; Server at (2,2)
    LD (BFS_Q), A
    LD A, 1
    LD (POWERED + 14), A

.bfs_lp:
    LD A, (Q_HEAD)
    LD HL, Q_TAIL
    CP (HL)
    JP Z, .bfs_dn
    LD E, A
    LD D, 0
    INC A
    LD (Q_HEAD), A
    LD HL, BFS_Q
    ADD HL, DE
    LD A, (HL)
    LD (TMP_U), A

    ; Check all 4 directions 0..3
    XOR A
    LD (TMP_DIR), A
.bd_lp:
    ; Does GRID[u] have bit for TMP_DIR?
    LD A, (TMP_DIR)
    CALL DIR_BIT_A
    LD B, A
    LD A, (TMP_U)
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    AND B
    JR Z, .bd_nx

    LD A, (TMP_U)
    CALL GET_NEI_DIR
    JR NC, .bd_nx
    LD C, A                 ; C = v
    ; Ignore edge back to PARENT_C[u]
    LD A, (TMP_U)
    LD E, A
    LD D, 0
    LD HL, PARENT_C
    ADD HL, DE
    LD A, (HL)
    CP C
    JR Z, .bd_nx

    ; Does GRID[v] have opposite bit?
    LD A, (TMP_DIR)
    XOR 2
    CALL DIR_BIT_A
    LD B, A
    LD E, C
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    AND B
    JR Z, .bd_nx

    ; Connected u <-> v! If already POWERED[v], loop!
    LD HL, POWERED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .enq_v
    LD A, 1
    LD (LOOP_ERR), A
    JR .bd_nx

.enq_v:
    LD (HL), 1
    LD HL, PARENT_C
    ADD HL, DE
    LD A, (TMP_U)
    LD (HL), A
    LD HL, POWER_CNT
    INC (HL)
    LD A, (Q_TAIL)
    LD E, A
    INC A
    LD (Q_TAIL), A
    LD HL, BFS_Q
    ADD HL, DE
    LD (HL), C

.bd_nx:
    LD A, (TMP_DIR)
    INC A
    LD (TMP_DIR), A
    CP 4
    JR C, .bd_lp
    JP .bfs_lp

.bfs_dn:
    LD A, (LOOP_ERR)
    OR A
    JR Z, .ck_w
    LD A, 1                 ; "LOOP DETECTED!! NETWORK MUST HAVE NO CLOSED LOOPS!"
    JP SET_MSG_A
.ck_w:
    LD A, (POWER_CNT)
    CP 36
    JR Z, .is_win
    XOR A
    JP SET_MSG_A
.is_win:
    LD A, 2                 ; "NETWORK ONLINE!! ALL 36 NODES POWERED! [R]:NEW PUZZLE"
    CALL SET_MSG_A
    LD A, 4
    JP PLAY_SFX

; Render 6x6 16x16px pipes at cols 10..21, rows 2..13!
RENDER_BOARD:
    LD IX, RAM_PNT + 2*32 + 10
    LD DE, 0
    LD B, 6
.rb_y:
    PUSH BC
    LD B, 6
.rb_x:
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)              ; 1..15
    DEC A
    ADD A, A
    ADD A, A
    INC A                   ; base = 1 + (m-1)*4 (unlit)
    LD C, A
    LD HL, POWERED
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, C
    JR Z, .wr4
    ADD A, 60               ; powered = 61 + (m-1)*4!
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

NT_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .nt_s
    JP INIT_GAME
.nt_s:
    LD A, (N_STATE)
    CP 2
    JP Z, .st_ev
    CP 3
    JP Z, .st_rn
    OR A
    RET NZ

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
    JR Z, .ck_cw
    LD A, (CUR_Y)
    CP 5
    JR NC, .ck_cw
    INC A
    LD (CUR_Y), A
    LD A, 1
    CALL PLAY_SFX
.ck_cw:
    LD A, (K_CW)
    LD HL, OLD_CW
    CALL EDGE_KEY
    OR A
    JR Z, .ck_ccw
    CALL GET_CUR_HL
    LD A, (HL)
    CALL ROT_CW_A
    LD (HL), A
    JR .re

.ck_ccw:
    LD A, (K_CCW)
    LD HL, OLD_CCW
    CALL EDGE_KEY
    OR A
    RET Z
    CALL GET_CUR_HL
    LD A, (HL)
    CALL ROT_CCW_A
    LD (HL), A
.re:
    LD HL, (MOVES)
    INC HL
    LD (MOVES), HL
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (N_STATE), A
    RET

.st_ev:
    CALL EVAL_BOARD
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 3
    LD (N_STATE), A
    RET

.st_rn:
    CALL RENDER_BOARD
    LD A, (LOOP_ERR)
    OR A
    JR NZ, .rn_ok
    LD A, (POWER_CNT)
    CP 36
    JR NZ, .rn_ok
    LD A, 1
    LD (N_STATE), A
    RET
.rn_ok:
    XOR A
    LD (N_STATE), A
    RET

GET_CUR_HL:
    LD A, (CUR_Y)
    CALL MUL6_A
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    ; Sprite 0: Yellow Selection Cursor (unless solved)
    LD A, (N_STATE)
    CP 1
    JR Z, .hide_cur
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
    LD (IY+3), 11           ; Bright Yellow Frame
    JR .srv_sp
.hide_cur:
    LD (IY+0), 208
    LD (IY+1), 0
    LD (IY+2), 0
    LD (IY+3), 0
.srv_sp:
    ; Sprite 1: Red Server Core Icon at (2,2) -> col 14, row 6 -> x=112, y=47!
    LD (IY+4), 47
    LD (IY+5), 112
    LD (IY+6), 4
    LD (IY+7), 8            ; Bright Red Server Core
    LD (IY+8), $D0
    RET

; --- Shared VBlank/HUD/Input/SFX ---
BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT
    LD C, VDP_DATA
    LD B, 12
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
    JP NZ, NT_R17
    BIT 1, (HL)
    JP NZ, NT_R18
    BIT 2, (HL)
    JP NZ, NT_R20L
    BIT 3, (HL)
    JP NZ, NT_R20R
    RET
NT_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (POWER_CNT)
    LD HL, LINE_STR + 7
    CALL FMT2_A_HL
    LD HL, (MOVES)
    LD DE, LINE_STR + 19
    CALL FMT3_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
NT_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (LOOP_ERR)
    OR A
    JR Z, .r18_o
    LD A, 'E'
    LD (LINE_STR + 6), A
    LD A, 'R'
    LD (LINE_STR + 7), A
    LD A, 'R'
    LD (LINE_STR + 8), A
.r18_o:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
NT_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
NT_R20R:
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
NEXT_RNG:
    PUSH BC
    LD A, (RNG_SEED)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 43
    LD C, A
    LD A, (V_FRAME)
    XOR C
    LD (RNG_SEED), A
    POP BC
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
    LD (K_CW), A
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
    LD (K_CW), A
.r6:
    BIT 5, B
    JR NZ, .r7
    LD A, 1
    LD (K_CCW), A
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
    ADD A, $1C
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

STR_R17_STATIC: DB "NETWALK POWER:00/36 MOVES:000                           ", 0
STR_R18_STATIC: DB "SERVER: LOOPS:OK   [6X6 TREE]                           ", 0
TPL_R17_DYN:    DB " POWER:00/36 MOVES:000          ", 0
TPL_R18_DYN:    DB "LOOPS:OK   [6X6 TREE]           ", 0
STR_CTRL:       DB "ARROWS:MOVE  [Z]:ROT CW  [X]:ROT CCW  [R]:NEW NETWORK   ", 0

MSG_PTRS:       DW M_0, M_1, M_2
M_0:            DB "ROTATE PIPES TO POWER ALL 36 NODES FROM RED SERVER!     ", 0
M_1:            DB "LOOP DETECTED!! REMOVE CLOSED LOOPS IN THE NETWORK!     ", 0
M_2:            DB "NETWORK ONLINE!! ALL 36 NODES POWERED! [R]:NEW PUZZLE   ", 0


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
DATA_PGT:       INCBIN "build/puzzle2_assets/nt_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle2_assets/nt_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle2_assets/nt_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle2_assets/nt_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle2_assets/nt_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
