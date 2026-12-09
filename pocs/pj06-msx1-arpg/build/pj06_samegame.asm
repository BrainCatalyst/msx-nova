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
SG_STATE    EQU $C502       ; 0=PLAY, 1=GAME_OVER
CUR_X       EQU $C503       ; 0..13
CUR_Y       EQU $C504       ; 0..6
LEFT_CNT    EQU $C505       ; 98..0
LAST_CLR    EQU $C506
SCORE       EQU $C508       ; u16
TGT_COL     EQU $C50A
Q_HEAD      EQU $C50B
Q_TAIL      EQU $C50C
TMP_X       EQU $C50D
TMP_Y       EQU $C50E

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
K_RST       EQU $C52D
OLD_U       EQU $C52E
OLD_D       EQU $C52F
OLD_L       EQU $C530
OLD_R       EQU $C531
OLD_ACT     EQU $C532
OLD_RST     EQU $C533

GRID        EQU $C540       ; 14*7 = 98B (0=empty, 1..4=color)
VISITED     EQU $C5B0       ; 98B
BFS_Q       EQU $C620       ; 128B queue of cell indices (0..97)
LINE_STR    EQU $C6B0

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
    LD BC, 32
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI
    LD A, $43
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
    CALL SG_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    ; Fill 98 cells with random colors 1..4
    LD HL, GRID
    LD B, 98
.ig_l:
    CALL NEXT_RNG
    AND 3
    INC A
    LD (HL), A
    INC HL
    DJNZ .ig_l

    XOR A
    LD (SG_STATE), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (LAST_CLR), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD A, 98
    LD (LEFT_CNT), A
    LD HL, 0
    LD (SCORE), HL
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR
    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

; Render 14x7 16x16px blocks at cols 2..29, rows 1..14! (Zero-multiply pointer walk!)
RENDER_BOARD:
    LD HL, GRID
    LD IX, RAM_PNT + 34     ; Row 1, Col 2
    LD B, 7                 ; row 0..6
.rb_y:
    PUSH BC
    LD B, 14                ; col 0..13
.rb_x:
    LD A, (HL)
    OR A
    JR Z, .rb_emp
    DEC A                   ; 0..3
    ADD A, A
    ADD A, A
    INC A                   ; base tile = 1, 5, 9, 13!
    LD (IX+0), A
    INC A
    LD (IX+1), A
    INC A
    LD (IX+32), A
    INC A
    LD (IX+33), A
    JR .rb_nx
.rb_emp:
    XOR A
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+32), A
    LD (IX+33), A
.rb_nx:
    INC HL
    INC IX
    INC IX
    DJNZ .rb_x
    LD DE, 36               ; 64 - 28 = 36 to next 2-tile row!
    ADD IX, DE
    POP BC
    DJNZ .rb_y

    LD A, 1
    LD (BG_READY), A
    RET

; Index = Y*14 + X -> HL = GRID + idx
IDX_TO_HL_A:
    LD E, A
    LD D, 0
    LD HL, GRID
    ADD HL, DE
    RET

SG_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .su_s
    JP INIT_GAME
.su_s:
    LD A, (SG_STATE)
    CP 2
    JP Z, .st_drop
    CP 3
    JP Z, .st_eval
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
    CP 13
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
    CP 6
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
    RET Z
    ; Run BFS at (CUR_X, CUR_Y)!
    LD A, (CUR_Y)
    CALL MUL14_A
    LD HL, CUR_X
    ADD A, (HL)
    LD B, A
    CALL IDX_TO_HL_A
    LD A, (HL)
    OR A
    RET Z
    LD (TGT_COL), A

    ; Clear VISITED (98B)
    LD HL, VISITED
    LD DE, VISITED + 1
    LD BC, 97
    LD (HL), 0
    LDIR

    XOR A
    LD (Q_HEAD), A
    LD A, 1
    LD (Q_TAIL), A
    LD A, B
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
    JR Z, .bfs_done
    LD E, A
    LD D, 0
    INC A
    LD (Q_HEAD), A
    LD HL, BFS_Q
    ADD HL, DE
    LD A, (HL)               ; idx = 0..97
    CALL TRY_NEIGHBORS_A
    JR .bfs_lp

.bfs_done:
    LD A, (Q_TAIL)
    CP 2
    JR NC, .do_pop
    LD A, 1                 ; "NEED AT LEAST 2 MATCHING CONNECTED BLOCKS!"
    JP SET_MSG_A

.do_pop:
    ; Remove all Q_TAIL cells in BFS_Q!
    LD B, A
    LD HL, BFS_Q
.dp_l:
    LD E, (HL)
    LD D, 0
    PUSH HL
    LD HL, GRID
    ADD HL, DE
    LD (HL), 0
    POP HL
    INC HL
    DJNZ .dp_l

    ; Score += n*(n-1)
    LD A, (Q_TAIL)
    LD (LAST_CLR), A
    LD B, A
    DEC A
    ; HL = B * A (8x8 -> 16bit)
    LD HL, 0
    LD E, A
    LD D, 0
    OR A
    JR Z, .sc_z
.ml_l:
    ADD HL, DE
    DJNZ .ml_l
.sc_z:
    EX DE, HL
    LD HL, (SCORE)
    ADD HL, DE
    LD (SCORE), HL

    ; LEFT_CNT -= Q_TAIL
    LD A, (LEFT_CNT)
    LD HL, Q_TAIL
    SUB (HL)
    LD (LEFT_CNT), A

    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD A, 2
    CALL PLAY_SFX
    LD A, 2
    LD (SG_STATE), A
    JP RENDER_BOARD

.st_drop:
    CALL APPLY_GRAVITY
    CALL COMPACT_COLS
    LD A, 3
    LD (SG_STATE), A
    RET
.st_eval:
    LD A, (LEFT_CNT)
    OR A
    JR Z, .full_clr
    CALL HAS_ANY_PAIR
    OR A
    JR NZ, .more_ok
    LD A, 1
    LD (SG_STATE), A
    LD A, 2                 ; "NO MORE PAIRS LEFT!! GAME OVER! [R]:NEW BOARD!"
    CALL SET_MSG_A
    JP RENDER_BOARD

.full_clr:
    LD HL, (SCORE)
    LD DE, 1000
    ADD HL, DE
    LD (SCORE), HL
    LD A, 1
    LD (SG_STATE), A
    LD A, 3                 ; "PERFECT CLEAR!! +1000 BONUS!! PRESS [R] REPLAY!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    JP RENDER_BOARD

.more_ok:
    XOR A
    LD (SG_STATE), A
    CALL SET_MSG_A
    JP RENDER_BOARD

MUL14_A:
    PUSH BC
    ADD A, A                ; *2
    LD C, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, C                ; *10
    ADD A, C                ; *12
    ADD A, C                ; *14
    POP BC
    RET

; Enqueue matching neighbors of index A (0..97)
TRY_NEIGHBORS_A:
    ; Compute (x, y) from A by subtracting 14
    LD B, 0
.ty_d:
    CP 14
    JR C, .ty_o
    SUB 14
    INC B
    JR .ty_d
.ty_o:
    LD (TMP_X), A
    LD A, B
    LD (TMP_Y), A
    ; Reconstruct idx in C
    CALL MUL14_A
    LD HL, TMP_X
    ADD A, (HL)
    LD C, A
    ; Left (x > 0)
    LD A, (TMP_X)
    OR A
    JR Z, .tn_r
    LD A, C
    DEC A
    CALL ENQ_IF_MATCH_A
.tn_r:
    LD A, (TMP_X)
    CP 13
    JR NC, .tn_u
    LD A, C
    INC A
    CALL ENQ_IF_MATCH_A
.tn_u:
    LD A, (TMP_Y)
    OR A
    JR Z, .tn_d
    LD A, C
    SUB 14
    CALL ENQ_IF_MATCH_A
.tn_d:
    LD A, (TMP_Y)
    CP 6
    RET NC
    LD A, C
    ADD A, 14
    JP ENQ_IF_MATCH_A

ENQ_IF_MATCH_A:
    PUSH BC
    LD E, A
    LD D, 0
    LD HL, VISITED
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .em_ex
    LD HL, GRID
    ADD HL, DE
    LD A, (HL)
    LD HL, TGT_COL
    CP (HL)
    JR NZ, .em_ex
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
.em_ex:
    POP BC
    RET

; Gravity drop inside each of 14 columns (bottom row 6 -> top row 0)
APPLY_GRAVITY:
    LD C, 0                 ; col = 0..13
.ag_col:
    LD A, C
    ADD A, 6*14             ; write_idx = 6*14 + col
    LD D, A                 ; D = write_idx
    LD E, A                 ; E = read_idx
    LD B, 7
.ag_rd:
    PUSH BC
    LD L, E
    LD H, 0
    LD BC, GRID
    ADD HL, BC
    LD A, (HL)
    OR A
    JR Z, .ag_sk
    LD L, D
    LD H, 0
    ADD HL, BC
    LD (HL), A
    LD A, D
    CP E
    JR Z, .ag_dn
    LD L, E
    LD H, 0
    ADD HL, BC
    LD (HL), 0
.ag_dn:
    LD A, D
    SUB 14
    LD D, A
.ag_sk:
    POP BC
    LD A, E
    SUB 14
    LD E, A
    DJNZ .ag_rd
    INC C
    LD A, C
    CP 14
    JR C, .ag_col
    RET

; Compact empty columns to the left!
COMPACT_COLS:
    LD D, 0                 ; write_col = 0..13
    LD E, 0                 ; read_col = 0..13
.cc_lp:
    ; Check bottom cell (row 6) of column E: if non-zero, column is non-empty!
    LD A, E
    ADD A, 6*14
    LD L, A
    LD H, 0
    LD BC, GRID
    ADD HL, BC
    LD A, (HL)
    OR A
    JR Z, .cc_nx
    LD A, D
    CP E
    JR Z, .cc_in
    ; Copy column E -> column D & clear column E!
    PUSH DE
    LD B, 7
.cc_mv:
    PUSH BC
    LD L, E
    LD H, 0
    LD BC, GRID
    ADD HL, BC
    LD A, (HL)
    LD (HL), 0
    LD L, D
    LD H, 0
    ADD HL, BC
    LD (HL), A
    LD A, E
    ADD A, 14
    LD E, A
    LD A, D
    ADD A, 14
    LD D, A
    POP BC
    DJNZ .cc_mv
    POP DE
.cc_in:
    INC D
.cc_nx:
    INC E
    LD A, E
    CP 14
    JR C, .cc_lp
    RET

; Returns A=1 if any adjacent pair of same non-zero color exists, else 0!
HAS_ANY_PAIR:
    LD B, 7
    LD C, 0                 ; y = 0..6
.hp_y:
    PUSH BC
    LD B, 14
    LD E, 0                 ; x = 0..13
.hp_x:
    LD A, C
    CALL MUL14_A
    ADD A, E
    LD L, A
    LD H, 0
    PUSH DE
    LD DE, GRID
    ADD HL, DE
    POP DE
    LD A, (HL)
    OR A
    JR Z, .hp_nx
    ; Check right neighbor
    LD D, A
    LD A, E
    CP 13
    JR NC, .hp_dn
    INC HL
    LD A, (HL)
    DEC HL
    CP D
    JR Z, .hp_yes
.hp_dn:
    LD A, C
    CP 6
    JR NC, .hp_nx
    PUSH DE
    LD DE, 14
    ADD HL, DE
    POP DE
    LD A, (HL)
    CP D
    JR Z, .hp_yes
.hp_nx:
    INC E
    DJNZ .hp_x
    POP BC
    INC C
    DJNZ .hp_y
    XOR A
    RET
.hp_yes:
    POP BC
    LD A, 1
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (SG_STATE)
    OR A
    JR NZ, .off
    LD A, (CUR_Y)
    ADD A, A
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, 2
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 15           ; White Selection Frame!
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
    JP NZ, SG_R17
    BIT 1, (HL)
    JP NZ, SG_R18
    BIT 2, (HL)
    JP NZ, SG_R20L
    BIT 3, (HL)
    JP NZ, SG_R20R
    RET
SG_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD HL, (SCORE)
    LD DE, LINE_STR + 5
    CALL FMT4_TO_DE
    LD A, (LEFT_CNT)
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
SG_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (LAST_CLR)
    LD HL, LINE_STR + 8
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
SG_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
SG_R20R:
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
    ADD A, 41
    LD C, A
    LD A, (V_FRAME)
    XOR C
    LD (RNG_SEED), A
    POP BC
    RET
READ_INPUTS:
    LD HL, K_U
    LD DE, K_U + 1
    LD BC, 5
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
    BIT 7, A
    JR NZ, .r6
    LD A, 1
    LD (K_ACT), A
.r6:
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

STR_R17_STATIC: DB "SAMEGAME SCR:0000  LEFT:98                              ", 0
STR_R18_STATIC: DB "CHAIN : CLEARED:00  [SCORE = N*(N-1)]                   ", 0
TPL_R17_DYN:    DB " SCR:0000  LEFT:98              ", 0
TPL_R18_DYN:    DB "CLEARED:00  [N*(N-1)]           ", 0
STR_CTRL:       DB "ARROWS:CURSOR  [Z/SPACE]:POP GROUP   [R]:NEW BOARD      ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3
M_0:            DB "POP GROUPS OF 2+ SAME-COLOR BLOCKS! BIGGER = MORE PTS!  ", 0
M_1:            DB "NEED AT LEAST 2 CONNECTED SAME-COLOR BLOCKS TO POP!     ", 0
M_2:            DB "NO PAIRS LEFT!! GAME OVER! PRESS [R] FOR A NEW BOARD!   ", 0
M_3:            DB "PERFECT CLEAR!! +1000 BONUS!! PRESS [R] TO PLAY AGAIN!  ", 0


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
DATA_PGT:       INCBIN "build/puzzle1_assets/sg_pgt.bin"
DATA_PCT:       INCBIN "build/puzzle1_assets/sg_pct.bin"
DATA_PGT2:      INCBIN "build/puzzle1_assets/sg_pgt2.bin"
DATA_PCT2:      INCBIN "build/puzzle1_assets/sg_pct2.bin"
DATA_SGT:       INCBIN "build/puzzle1_assets/sg_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
