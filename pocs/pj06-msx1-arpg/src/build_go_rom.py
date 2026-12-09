#!/usr/bin/env python3
"""
PJ06 #9 Tabletop Games (#3) — GO 8x8 (Mini Boards: 4x4 / 5x5 / 7x7 / 9x9, MSX1 SCREEN 2 32KB Flat ROM)
Authentic Go (Igo) on MSX1 SCREEN 2 with multi-board support in a single 32KB Flat ROM:
  - [S] Size toggle: 4x4 / 5x5 (default) / 7x7 (large 16x16 2x2 tiles) / 9x9 (crisp 8x8 1x1 tiles)
  - Full Z80 BFS flood-fill liberty engine: Group liberties, multi-stone capture (Agehama),
    Suicide prohibition, Ko rule enforcement, Pass [P], double-pass Chinese area scoring + Komi!
  - Smart Z80 Mini-Go CPU AI: true-eye protection, capture priority, atari rescue, opponent atari,
    self-atari avoidance, center/contact heuristics, and intelligent endgame auto-pass!
  - Mode toggle [M]: 1P-CPU <-> 2P-VS, Reset [R], Last-Move red marker, territory shading on game end.
"""
import os, sys

BASE_DIR = "/Users/tk/Desktop/MSX-NOVA/NOVA_RPGTEST/PJ06"
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))
from z80asm import Z80Assembler

def make_go_z80():
    return """; PJ06 GO 8x8 — Mini-Board Go (4x4 / 5x5 / 7x7 / 9x9) MSX1 SCREEN 2 32KB Flat ROM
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

; Clean 256-byte aligned RAM buffers (16-col stride: pos = (r<<4) | c)
RAM_HUD_PGT EQU $C000   ; 2048B Bank 2 HUD
RAM_BOARD   EQU $C800   ; 256B board (0=empty, 1=Black, 2=White)
RAM_TERR    EQU $C900   ; 256B endgame territory map (0=none, 1=Black terr, 2=White terr)
RAM_PNT     EQU $CA00   ; 512B upper playfield Name Table (32x16)
RAM_VIS     EQU $CC00   ; 256B BFS visited array
RAM_BFS_Q   EQU $CD00   ; 128B BFS queue
RAM_GRP_BUF EQU $CD80   ; 128B BFS current group cell list
RAM_SAVE    EQU $CE00   ; 256B board snapshot for CPU simulation
RAM_SAT_BUF EQU $CF00   ; 32B SAT buffer

VAR_BASE    EQU $D000
V_FRAME     EQU $D000
V_RNG       EQU $D001
V_KEY_L     EQU $D002
V_KEY_R     EQU $D003
V_KEY_U     EQU $D004
V_KEY_D     EQU $D005
V_KEY_ACT   EQU $D006
V_KEY_PASS  EQU $D007
V_KEY_SIZE  EQU $D008
V_KEY_MODE  EQU $D009
V_KEY_RST   EQU $D00A
V_OLD_ACT   EQU $D00B
V_OLD_PASS  EQU $D00C
V_OLD_SIZE  EQU $D00D
V_OLD_MODE  EQU $D00E
V_OLD_RST   EQU $D00F
V_REP_TMR   EQU $D010

; Board geometry for current size (0=4x4, 1=5x5, 2=7x7, 3=9x9)
G_SIZE_IDX  EQU $D012
G_SIZE      EQU $D013   ; 4, 5, 7, or 9
G_SCALE     EQU $D014   ; 2 (16x16) or 1 (8x8)
G_OX        EQU $D015   ; PNT start col
G_OY        EQU $D016   ; PNT start row
G_KOMI      EQU $D017   ; integer part of komi (1, 2, 3, 5 -> +.5 tie-break to White!)

CUR_R       EQU $D018
CUR_C       EQU $D019
G_TURN      EQU $D01A   ; 1=Black, 2=White
G_MODE      EQU $D01B   ; 0=1P-CPU, 1=2P-VS
G_STATE     EQU $D01C   ; 0=INPUT, 1=CPU_WAIT, 2=GAME_OVER
G_MOVES     EQU $D01D
G_PASS_CNT  EQU $D01E
G_KO_POS    EQU $D01F   ; $FF = none, else (r<<4)|c
G_LAST_POS  EQU $D020   ; $FF = none / pass
G_CAP_B     EQU $D021   ; Black captures (White stones taken)
G_CAP_W     EQU $D022   ; White captures (Black stones taken)
G_SC_B      EQU $D023   ; Final Chinese score Black
G_SC_W      EQU $D024   ; Final Chinese score White (incl. Komi integer)
G_CPU_TMR   EQU $D025
HUD_DIRTY   EQU $D026

; BFS & TRY_PLAY scratch
BFS_COL     EQU $D030
BFS_HEAD    EQU $D031
BFS_TAIL    EQU $D032
GRP_CNT     EQU $D033
LIB_CNT     EQU $D034
TP_POS      EQU $D035
TP_COL      EQU $D036
TP_OPP      EQU $D037
TP_COMMIT   EQU $D038
TP_CAP_TOT  EQU $D039
TP_CAP_POS  EQU $D03A
TP_MY_LIB   EQU $D03B
TP_MY_GRP   EQU $D03C
TR_TOUCH    EQU $D03D

; AI scratch
AI_PLR      EQU $D040
AI_OPP      EQU $D041
AI_BEST_POS EQU $D042   ; $FF = pass!
AI_BEST_LO  EQU $D043
AI_BEST_HI  EQU $D044
AI_CUR_POS  EQU $D045
AI_PRE_SAV  EQU $D046
AI_PRE_ADJ  EQU $D047
AI_OPP_AT   EQU $D048

SFX_TMR     EQU $D04E
SFX_TYPE    EQU $D04F
TW_ACTIVE   EQU $D050
TW_IDX      EQU $D051
TW_X        EQU $D052
TW_TMR      EQU $D053
LOG_BUF_0   EQU $D060
LOG_BUF_1   EQU $D094
LOG_BUF_2   EQU $D0C8

TMP_0       EQU $D100
TMP_1       EQU $D101
TMP_2       EQU $D102
TMP_3       EQU $D103
TMP_4       EQU $D104
TMP_5       EQU $D105
NUM_STR     EQU $D110
DYN_MSG     EQU $D120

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

    ; Upload 192 BG tiles (1536B) to Bank 0 & Bank 1
    LD HL, DATA_PGT
    LD DE, VRAM_PGT0
    LD BC, 1536
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 1536
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 1536
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 1536
    CALL VDP_LDIRVM
    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 256
    CALL VDP_LDIRVM

    LD HL, VRAM_PNT + 512
    CALL VDP_SET_WR
    XOR A
.b2p:
    OUT (VDP_DATA), A
    INC A
    JR NZ, .b2p

    CALL PSG_INIT
    EI

    CALL GO_GAME_INIT

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL NEXT_RNG

    DI
    CALL GO_BLIT_SAT
    EI

    CALL LOG_TICK
    LD A, (HUD_DIRTY)
    OR A
    JR Z, .no_hud
    XOR A
    LD (HUD_DIRTY), A
    CALL HUD_UPDATE_NUMS
.no_hud:

    CALL READ_INPUT
    CALL GO_CHECK_CTRL
    CALL GO_TICK_STATE
    CALL GO_BUILD_SAT
    CALL GO_PSG_UPDATE
    JP MAIN_LOOP

; Size table: 6 bytes per entry: size, scale, ox, oy, komi, init_cur
SIZE_TBL:
    DB 4, 2, 12, 3, 1, 1    ; 0: 4x4 (16x16 large)
    DB 5, 2, 11, 2, 2, 2    ; 1: 5x5 (16x16 large, default!)
    DB 7, 2,  9, 0, 3, 3    ; 2: 7x7 (16x16 large)
    DB 9, 1, 11, 3, 5, 4    ; 3: 9x9 (8x8 crisp single-tile!)

GO_GAME_INIT:
    LD HL, VAR_BASE
    LD DE, VAR_BASE + 1
    LD BC, $00FF
    LD (HL), 0
    LDIR
    LD A, $73
    LD (V_RNG), A
    LD A, 1
    LD (G_SIZE_IDX), A      ; Default: 5x5!
    XOR A
    LD (G_MODE), A          ; Default: 1P vs CPU
    CALL HUD_INIT_STATIC
    CALL HUD_DRAW_LABELS
    LD HL, MSG_B1
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B2
    CALL LOG_PUSH_INSTANT
    LD HL, MSG_B3
    CALL LOG_PUSH
    CALL GO_NEW_MATCH
    RET

GO_NEW_MATCH:
    ; Load geometry from SIZE_TBL[G_SIZE_IDX * 6]
    LD A, (G_SIZE_IDX)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A                ; idx * 6
    LD E, A
    LD D, 0
    LD HL, SIZE_TBL
    ADD HL, DE
    LD A, (HL)
    LD (G_SIZE), A
    INC HL
    LD A, (HL)
    LD (G_SCALE), A
    INC HL
    LD A, (HL)
    LD (G_OX), A
    INC HL
    LD A, (HL)
    LD (G_OY), A
    INC HL
    LD A, (HL)
    LD (G_KOMI), A
    INC HL
    LD A, (HL)
    LD (CUR_R), A
    LD (CUR_C), A

    LD HL, RAM_BOARD
    LD DE, RAM_BOARD + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    LD HL, RAM_TERR
    LD DE, RAM_TERR + 1
    LD BC, 255
    LD (HL), 0
    LDIR

    LD A, 1
    LD (G_TURN), A
    XOR A
    LD (G_STATE), A
    LD (G_MOVES), A
    LD (G_PASS_CNT), A
    LD (G_CAP_B), A
    LD (G_CAP_W), A
    LD (G_SC_B), A
    LD (G_SC_W), A
    LD A, $FF
    LD (G_KO_POS), A
    LD (G_LAST_POS), A

    CALL GO_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

GO_CHECK_CTRL:
    ; Reset [R]
    LD A, (V_KEY_RST)
    LD B, A
    LD A, (V_OLD_RST)
    LD C, A
    LD A, B
    LD (V_OLD_RST), A
    OR A
    JR Z, .chk_s
    LD A, C
    OR A
    JR NZ, .chk_s
    LD A, 1
    CALL PLAY_SFX
    LD HL, MSG_RST
    CALL LOG_PUSH
    CALL GO_NEW_MATCH
    RET
.chk_s:
    ; Size Toggle [S]: 4x4 -> 5x5 -> 7x7 -> 9x9
    LD A, (V_KEY_SIZE)
    LD B, A
    LD A, (V_OLD_SIZE)
    LD C, A
    LD A, B
    LD (V_OLD_SIZE), A
    OR A
    JR Z, .chk_m
    LD A, C
    OR A
    JR NZ, .chk_m
    LD A, (G_SIZE_IDX)
    INC A
    AND 3
    LD (G_SIZE_IDX), A
    LD A, 3
    CALL PLAY_SFX
    OR A
    JR Z, .sz4
    CP 1
    JR Z, .sz5
    CP 2
    JR Z, .sz7
    LD HL, MSG_SZ9
    JR .sz_go
.sz4: LD HL, MSG_SZ4
    JR .sz_go
.sz5: LD HL, MSG_SZ5
    JR .sz_go
.sz7: LD HL, MSG_SZ7
.sz_go:
    CALL LOG_PUSH
    CALL GO_NEW_MATCH
    RET
.chk_m:
    ; Mode Toggle [M]
    LD A, (V_KEY_MODE)
    LD B, A
    LD A, (V_OLD_MODE)
    LD C, A
    LD A, B
    LD (V_OLD_MODE), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD A, (G_MODE)
    XOR 1
    LD (G_MODE), A
    LD A, 3
    CALL PLAY_SFX
    OR A
    JR Z, .m_cpu
    LD HL, MSG_M2P
    JR .m_go
.m_cpu:
    LD HL, MSG_M1P
.m_go:
    CALL LOG_PUSH
    CALL GO_NEW_MATCH
    RET

GO_TICK_STATE:
    LD A, (G_STATE)
    OR A
    JP Z, GO_ST_INPUT
    CP 1
    JP Z, GO_ST_CPU
    ; State 2: GAME_OVER -> wait for Action button
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ
    LD HL, MSG_RST
    CALL LOG_PUSH
    CALL GO_NEW_MATCH
    RET

GO_ST_INPUT:
    ; Check Pass [P]
    LD A, (V_KEY_PASS)
    LD B, A
    LD A, (V_OLD_PASS)
    LD C, A
    LD A, B
    LD (V_OLD_PASS), A
    OR A
    JR Z, .mv_chk
    LD A, C
    OR A
    JR NZ, .mv_chk
    CALL GO_DO_PASS
    RET

.mv_chk:
    LD A, (V_KEY_L)
    LD HL, V_KEY_R
    OR (HL)
    LD HL, V_KEY_U
    OR (HL)
    LD HL, V_KEY_D
    OR (HL)
    OR A
    JR NZ, .has_dir
    XOR A
    LD (V_REP_TMR), A
    JR .chk_act
.has_dir:
    LD A, (V_REP_TMR)
    OR A
    JR Z, .do_mv
    DEC A
    LD (V_REP_TMR), A
    JR .chk_act
.do_mv:
    LD A, 8
    LD (V_REP_TMR), A
    LD A, (V_KEY_L)
    OR A
    JR Z, .mr
    LD A, (CUR_C)
    OR A
    JR NZ, .ml_d
    LD A, (G_SIZE)
.ml_d:
    DEC A
    LD (CUR_C), A
    JR .mv_ok
.mr:
    LD A, (V_KEY_R)
    OR A
    JR Z, .mu
    LD A, (CUR_C)
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR C, .mr_s
    XOR A
.mr_s:
    LD (CUR_C), A
    JR .mv_ok
.mu:
    LD A, (V_KEY_U)
    OR A
    JR Z, .md
    LD A, (CUR_R)
    OR A
    JR NZ, .mu_d
    LD A, (G_SIZE)
.mu_d:
    DEC A
    LD (CUR_R), A
    JR .mv_ok
.md:
    LD A, (V_KEY_D)
    OR A
    JR Z, .chk_act
    LD A, (CUR_R)
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR C, .md_s
    XOR A
.md_s:
    LD (CUR_R), A
.mv_ok:
    LD A, 6
    CALL PLAY_SFX
    LD A, 1
    LD (HUD_DIRTY), A

.chk_act:
    LD A, (V_KEY_ACT)
    LD B, A
    LD A, (V_OLD_ACT)
    LD C, A
    LD A, B
    LD (V_OLD_ACT), A
    OR A
    RET Z
    LD A, C
    OR A
    RET NZ

    ; Compute pos = (CUR_R<<4) | CUR_C
    LD A, (CUR_R)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD HL, CUR_C
    OR (HL)
    LD B, A
    LD A, (G_TURN)
    LD C, 1             ; commit = 1
    CALL TRY_PLAY
    OR A
    JR Z, .play_ok
    ; Error code: 1=occupied, 2=Ko, 3=Suicide
    LD B, A
    LD A, 2
    CALL PLAY_SFX
    LD A, B
    CP 2
    JR Z, .err_ko
    CP 3
    RET NZ
    LD HL, MSG_SUI
    CALL LOG_PUSH
    RET
.err_ko:
    LD HL, MSG_KO
    CALL LOG_PUSH
    RET
.play_ok:
    CALL GO_AFTER_PLAY
    RET

GO_ST_CPU:
    LD A, (V_KEY_ACT)
    LD (V_OLD_ACT), A
    LD HL, G_CPU_TMR
    DEC (HL)
    RET NZ
    CALL CPU_CHOOSE_MOVE
    LD A, (AI_BEST_POS)
    CP $FF
    JR NZ, .cpu_put
    CALL GO_DO_PASS
    RET
.cpu_put:
    LD B, A
    AND $0F
    LD (CUR_C), A
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD (CUR_R), A
    LD A, (G_TURN)
    LD C, 1
    CALL TRY_PLAY
    OR A
    JR NZ, .cpu_fp
    CALL GO_AFTER_PLAY
    RET
.cpu_fp:
    CALL GO_DO_PASS
    RET

GO_AFTER_PLAY:
    XOR A
    LD (G_PASS_CNT), A
    LD HL, G_MOVES
    INC (HL)
    LD A, (TP_CAP_TOT)
    OR A
    JR Z, .ap_s1
    LD A, 3             ; bright capture chime!
    JR .ap_sf
.ap_s1:
    LD A, 1             ; crisp stone snap
.ap_sf:
    CALL PLAY_SFX
    CALL BUILD_MOVE_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH
    CALL GO_NEXT_TURN
    RET

GO_DO_PASS:
    LD A, $FF
    LD (G_KO_POS), A    ; Pass clears Ko!
    LD (G_LAST_POS), A
    LD A, 2
    CALL PLAY_SFX
    LD A, (G_TURN)
    CP 1
    JR NZ, .pw
    LD HL, MSG_PASS_B
    JR .pl
.pw:
    LD HL, MSG_PASS_W
.pl:
    CALL LOG_PUSH
    LD HL, G_PASS_CNT
    INC (HL)
    LD A, (HL)
    CP 2
    JP NC, GO_DO_GAMEOVER
    CALL GO_NEXT_TURN
    RET

GO_NEXT_TURN:
    LD A, (G_TURN)
    XOR 3
    LD (G_TURN), A
    LD A, (G_MODE)
    OR A
    JR NZ, .nt_in
    LD A, (G_TURN)
    CP 2
    JR NZ, .nt_in
    LD A, 1
    LD (G_STATE), A
    LD A, 14
    LD (G_CPU_TMR), A
    JR .nt_dn
.nt_in:
    XOR A
    LD (G_STATE), A
.nt_dn:
    CALL GO_RENDER_FULL
    LD A, 1
    LD (HUD_DIRTY), A
    RET

GO_DO_GAMEOVER:
    LD A, 2
    LD (G_STATE), A
    CALL CALC_TERRITORY_AND_SCORE
    CALL GO_RENDER_FULL
    LD A, 4
    CALL PLAY_SFX
    CALL BUILD_SCORE_LOG
    LD HL, DYN_MSG
    CALL LOG_PUSH
    LD A, 1
    LD (HUD_DIRTY), A
    RET

; ============================================================================
; Core Z80 BFS Liberty & Group Analyzer
; Input:  A = start_pos ((r<<4)|c) containing stone (1 or 2)
; Output: GRP_CNT = stones in group, LIB_CNT = unique liberties,
;         RAM_GRP_BUF[0..GRP_CNT-1] = cell positions
; ============================================================================
ANALYZE_GROUP:
    LD L, A
    LD H, RAM_BOARD / 256
    LD C, (HL)
    LD A, C
    LD (BFS_COL), A
    LD A, L
    PUSH AF

    ; Clear RAM_VIS (144 bytes covers up to 9x16)
    LD HL, RAM_VIS
    LD DE, RAM_VIS + 1
    LD BC, 143
    LD (HL), 0
    LDIR

    POP AF
    LD (RAM_BFS_Q), A
    LD L, A
    LD H, RAM_VIS / 256
    LD (HL), 1
    XOR A
    LD (BFS_HEAD), A
    LD (GRP_CNT), A
    LD (LIB_CNT), A
    LD A, 1
    LD (BFS_TAIL), A

.bfs_lp:
    LD A, (BFS_HEAD)
    LD HL, BFS_TAIL
    CP (HL)
    RET Z
    ; Pop p = RAM_BFS_Q[BFS_HEAD++]
    LD L, A
    LD H, RAM_BFS_Q / 256
    LD B, (HL)          ; B = p
    INC A
    LD (BFS_HEAD), A

    ; Append p to RAM_GRP_BUF[GRP_CNT++]
    LD A, (GRP_CNT)
    LD E, A
    INC A
    LD (GRP_CNT), A
    LD A, E
    ADD A, $80          ; RAM_GRP_BUF starts at $CD80
    LD L, A
    LD H, RAM_GRP_BUF / 256
    LD (HL), B

    ; Check 4 orthogonal neighbors of B = (r<<4)|c:
    ; Up: r > 0 -> B - 16
    LD A, B
    AND $F0
    JR Z, .n_dn
    LD A, B
    SUB 16
    CALL .bfs_nbr
.n_dn:
    ; Down: r+1 < G_SIZE -> B + 16
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .n_lf
    LD A, B
    ADD A, 16
    CALL .bfs_nbr
.n_lf:
    ; Left: c > 0 -> B - 1
    LD A, B
    AND $0F
    JR Z, .n_rt
    LD A, B
    DEC A
    CALL .bfs_nbr
.n_rt:
    ; Right: c+1 < G_SIZE -> B + 1
    LD A, B
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .bfs_lp
    LD A, B
    INC A
    CALL .bfs_nbr
    JR .bfs_lp

; Helper: inspect neighbor pos A (preserves B!)
.bfs_nbr:
    LD L, A
    LD H, RAM_VIS / 256
    LD A, (HL)
    OR A
    RET NZ              ; already visited!
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .bn_st
    ; Empty liberty -> mark VIS=2 and increment LIB_CNT!
    LD H, RAM_VIS / 256
    LD (HL), 2
    LD HL, LIB_CNT
    INC (HL)
    RET
.bn_st:
    LD DE, BFS_COL
    EX DE, HL
    CP (HL)
    RET NZ              ; opponent stone
    ; Same color stone -> mark VIS=1 & push to queue!
    LD L, E
    LD H, RAM_VIS / 256
    LD (HL), 1
    LD A, (BFS_TAIL)
    LD C, A
    INC A
    LD (BFS_TAIL), A
    LD L, C
    LD H, RAM_BFS_Q / 256
    LD (HL), E
    RET

; ============================================================================
; TRY_PLAY: Attempt move at pos B, color A (1/2), commit C (0=sim, 1=real)
; Returns: A = 0 (OK), 1 (occupied), 2 (Ko), 3 (Suicide)
; Sets: TP_CAP_TOT, TP_MY_LIB, TP_MY_GRP
; ============================================================================
TRY_PLAY:
    LD (TP_COL), A
    XOR 3
    LD (TP_OPP), A
    LD A, B
    LD (TP_POS), A
    LD A, C
    LD (TP_COMMIT), A

    ; 1) Occupied check
    LD L, B
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .tp_ko
    LD A, 1
    RET
.tp_ko:
    ; 2) Ko check
    LD A, (G_KO_POS)
    CP B
    JR NZ, .tp_put
    LD A, 2
    RET
.tp_put:
    ; 3) Place stone tentatively
    LD A, (TP_COL)
    LD (HL), A
    XOR A
    LD (TP_CAP_TOT), A
    LD A, $FF
    LD (TP_CAP_POS), A

    ; 4) Check 4 adjacent opponent groups for capture!
    LD A, (TP_POS)
    LD B, A
    ; Up
    AND $F0
    JR Z, .tc_dn
    LD A, B
    SUB 16
    CALL .try_cap_nbr
.tc_dn:
    LD A, (TP_POS)
    LD B, A
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .tc_lf
    LD A, B
    ADD A, 16
    CALL .try_cap_nbr
.tc_lf:
    LD A, (TP_POS)
    LD B, A
    AND $0F
    JR Z, .tc_rt
    LD A, B
    DEC A
    CALL .try_cap_nbr
.tc_rt:
    LD A, (TP_POS)
    LD B, A
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .tc_self
    LD A, B
    INC A
    CALL .try_cap_nbr

.tc_self:
    ; 5) Check own group's liberties!
    LD A, (TP_POS)
    CALL ANALYZE_GROUP
    LD A, (LIB_CNT)
    LD (TP_MY_LIB), A
    LD A, (GRP_CNT)
    LD (TP_MY_GRP), A
    LD A, (TP_MY_LIB)
    OR A
    JR NZ, .tp_ok
    LD A, (TP_CAP_TOT)
    OR A
    JR NZ, .tp_ok
    ; SUICIDE! Undo placement and reject!
    LD A, (TP_POS)
    LD L, A
    LD H, RAM_BOARD / 256
    LD (HL), 0
    LD A, 3
    RET

.tp_ok:
    LD A, (TP_COMMIT)
    OR A
    JR Z, .tp_ret0
    ; Commit move: update LAST_POS, KO_POS, captures!
    LD A, (TP_POS)
    LD (G_LAST_POS), A
    ; Ko happens iff TP_CAP_TOT==1 && TP_MY_GRP==1 && TP_MY_LIB==1
    LD A, $FF
    LD (G_KO_POS), A
    LD A, (TP_CAP_TOT)
    CP 1
    JR NZ, .tp_cap_upd
    LD A, (TP_MY_GRP)
    CP 1
    JR NZ, .tp_cap_upd
    LD A, (TP_MY_LIB)
    CP 1
    JR NZ, .tp_cap_upd
    LD A, (TP_CAP_POS)
    LD (G_KO_POS), A
.tp_cap_upd:
    LD A, (TP_CAP_TOT)
    OR A
    JR Z, .tp_ret0
    LD B, A
    LD A, (TP_COL)
    CP 1
    JR NZ, .cap_w
    LD A, (G_CAP_B)
    ADD A, B
    LD (G_CAP_B), A
    JR .tp_ret0
.cap_w:
    LD A, (G_CAP_W)
    ADD A, B
    LD (G_CAP_W), A
.tp_ret0:
    XOR A
    RET

; Helper: If neighbor pos A is TP_OPP with 0 liberties -> remove whole group!
.try_cap_nbr:
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    LD DE, TP_OPP
    EX DE, HL
    CP (HL)
    RET NZ
    LD A, E
    CALL ANALYZE_GROUP
    LD A, (LIB_CNT)
    OR A
    RET NZ
    ; Capture entire group in RAM_GRP_BUF[0..GRP_CNT-1]!
    LD A, (GRP_CNT)
    LD B, A
    LD HL, TP_CAP_TOT
    ADD A, (HL)
    LD (HL), A
    LD IX, RAM_GRP_BUF
    LD A, (IX+0)
    LD (TP_CAP_POS), A
.rm_lp:
    LD L, (IX+0)
    LD H, RAM_BOARD / 256
    LD (HL), 0
    INC IX
    DJNZ .rm_lp
    RET

; ============================================================================
; Endgame Chinese Area Scoring + Territory Flood-Fill
; Sets RAM_TERR (1=Black terr, 2=White terr), G_SC_B, G_SC_W (incl. G_KOMI)
; ============================================================================
CALC_TERRITORY_AND_SCORE:
    LD HL, RAM_TERR
    LD DE, RAM_TERR + 1
    LD BC, 255
    LD (HL), 0
    LDIR
    LD HL, RAM_VIS
    LD DE, RAM_VIS + 1
    LD BC, 143
    LD (HL), 0
    LDIR
    XOR A
    LD (G_SC_B), A
    LD A, (G_KOMI)
    LD (G_SC_W), A

    LD B, 0             ; r = 0..G_SIZE-1
.ct_rl:
    LD C, 0             ; c = 0..G_SIZE-1
.ct_cl:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD E, A             ; E = pos
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .ct_emp
    CP 1
    JR NZ, .ct_ws
    LD HL, G_SC_B
    INC (HL)
    JR .ct_n
.ct_ws:
    LD HL, G_SC_W
    INC (HL)
    JR .ct_n
.ct_emp:
    LD H, RAM_VIS / 256
    LD A, (HL)
    OR A
    JR NZ, .ct_n
    ; Unvisited empty region -> BFS flood-fill!
    PUSH BC
    LD A, E
    CALL FLOOD_TERRITORY
    POP BC
.ct_n:
    INC C
    LD A, (G_SIZE)
    CP C
    JR NZ, .ct_cl
    INC B
    LD A, (G_SIZE)
    CP B
    JR NZ, .ct_rl
    RET

; Flood-fill empty region starting at pos A; credits Black/White if strictly enclosed!
FLOOD_TERRITORY:
    LD (RAM_BFS_Q), A
    LD L, A
    LD H, RAM_VIS / 256
    LD (HL), 1
    XOR A
    LD (BFS_HEAD), A
    LD (GRP_CNT), A
    LD (TR_TOUCH), A
    LD A, 1
    LD (BFS_TAIL), A

.ft_lp:
    LD A, (BFS_HEAD)
    LD HL, BFS_TAIL
    CP (HL)
    JR Z, .ft_done
    LD L, A
    LD H, RAM_BFS_Q / 256
    LD B, (HL)
    INC A
    LD (BFS_HEAD), A

    LD A, (GRP_CNT)
    LD E, A
    INC A
    LD (GRP_CNT), A
    LD A, E
    ADD A, $80
    LD L, A
    LD H, RAM_GRP_BUF / 256
    LD (HL), B

    ; 4 neighbors of B
    LD A, B
    AND $F0
    JR Z, .ft_dn
    LD A, B
    SUB 16
    CALL .ft_nbr
.ft_dn:
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .ft_lf
    LD A, B
    ADD A, 16
    CALL .ft_nbr
.ft_lf:
    LD A, B
    AND $0F
    JR Z, .ft_rt
    LD A, B
    DEC A
    CALL .ft_nbr
.ft_rt:
    LD A, B
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .ft_lp
    LD A, B
    INC A
    CALL .ft_nbr
    JR .ft_lp

.ft_nbr:
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR Z, .ft_em
    ; Stone touched: 1 -> bit0, 2 -> bit1
    LD HL, TR_TOUCH
    OR (HL)
    LD (HL), A
    RET
.ft_em:
    LD H, RAM_VIS / 256
    LD A, (HL)
    OR A
    RET NZ
    LD (HL), 1
    LD E, L
    LD A, (BFS_TAIL)
    LD C, A
    INC A
    LD (BFS_TAIL), A
    LD L, C
    LD H, RAM_BFS_Q / 256
    LD (HL), E
    RET

.ft_done:
    LD A, (TR_TOUCH)
    CP 1
    JR Z, .ft_blk
    CP 2
    RET NZ
    ; Pure White territory!
    LD A, (GRP_CNT)
    LD B, A
    LD HL, G_SC_W
    ADD A, (HL)
    LD (HL), A
    LD C, 2
    JR .ft_mk
.ft_blk:
    LD A, (GRP_CNT)
    LD B, A
    LD HL, G_SC_B
    ADD A, (HL)
    LD (HL), A
    LD C, 1
.ft_mk:
    LD IX, RAM_GRP_BUF
.ft_ml:
    LD L, (IX+0)
    LD H, RAM_TERR / 256
    LD (HL), C
    INC IX
    DJNZ .ft_ml
    RET

; ============================================================================
; Smart Z80 Mini-Go CPU AI (Capture, Atari Rescue, Opp Atari, Eye-Safe, Auto-Pass)
; ============================================================================
CPU_CHOOSE_MOVE:
    LD A, (G_TURN)
    LD (AI_PLR), A
    XOR 3
    LD (AI_OPP), A
    LD A, $FF
    LD (AI_BEST_POS), A
    ; Minimum threshold to play (else PASS!): +6
    LD A, 6
    LD (AI_BEST_LO), A
    XOR A
    LD (AI_BEST_HI), A

    ; Snapshot live RAM_BOARD -> RAM_SAVE
    LD HL, RAM_BOARD
    LD DE, RAM_SAVE
    LD BC, 144
    LDIR

    LD B, 0             ; r
.ai_rl:
    LD C, 0             ; c
.ai_cl:
    PUSH BC
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD (AI_CUR_POS), A

    ; Restore RAM_SAVE -> RAM_BOARD
    LD HL, RAM_SAVE
    LD DE, RAM_BOARD
    LD BC, 144
    LDIR

    ; Must be empty!
    LD A, (AI_CUR_POS)
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JP NZ, .ai_sk

    ; Skip own true single-point eye (all ortho neighbors == AI_PLR & zero opp ortho)!
    CALL AI_IS_OWN_EYE
    OR A
    JP NZ, .ai_sk

    ; Pre-move inspection: adjacent friendly group in Atari? Adjacent stones?
    CALL AI_SCAN_PRE_ADJ

    ; Simulate move via TRY_PLAY (commit=0)
    LD A, (AI_CUR_POS)
    LD B, A
    LD A, (AI_PLR)
    LD C, 0
    CALL TRY_PLAY
    OR A
    JP NZ, .ai_sk       ; Illegal (Ko or Suicide) -> skip!

    ; Compute signed 16-bit score in HL!
    LD HL, 0

    ; 1) Capture huge bonus: TP_CAP_TOT * 140 + (60 if >0)
    LD A, (TP_CAP_TOT)
    OR A
    JR Z, .sc_sav
    LD B, A
    LD DE, 140
.cap_m:
    ADD HL, DE
    DJNZ .cap_m
    LD DE, 60
    ADD HL, DE

.sc_sav:
    ; 2) Atari rescue bonus: if adjacent friendly was in Atari & now MY_LIB >= 2 -> +110 * saved!
    LD A, (AI_PRE_SAV)
    OR A
    JR Z, .sc_at
    LD A, (TP_MY_LIB)
    CP 2
    JR C, .sc_at
    LD B, A
    LD A, (AI_PRE_SAV)
    LD B, A
    LD DE, 110
.sav_m:
    ADD HL, DE
    DJNZ .sav_m

.sc_at:
    ; 3) Opponent Atari bonus: check if any adjacent opp group now has LIB == 1!
    PUSH HL
    CALL AI_CHECK_OPP_ATARI
    POP HL
    LD A, (AI_OPP_AT)
    OR A
    JR Z, .sc_lib
    LD DE, 65
    ADD HL, DE

.sc_lib:
    ; 4) Own liberty safety: self-atari (LIB==1 & no capture) -> -110 penalty!
    LD A, (TP_MY_LIB)
    CP 1
    JR NZ, .sc_lib2
    LD A, (TP_CAP_TOT)
    OR A
    JR NZ, .sc_adj
    LD DE, 110
    OR A
    SBC HL, DE
    JR .sc_adj
.sc_lib2:
    CP 4
    JR C, .sl_ok
    LD A, 4
.sl_ok:
    ADD A, A
    ADD A, A
    ADD A, A            ; min(lib,4) * 8
    LD E, A
    LD D, 0
    ADD HL, DE

.sc_adj:
    ; 5) Contact / fight bonus + Center heuristic + small RNG tie-breaker
    LD A, (AI_PRE_ADJ)
    LD E, A
    LD D, 0
    ADD HL, DE

    ; Center distance bonus: 18 - (|r - mid| + |c - mid|)*2
    LD A, (G_SIZE)
    SRL A               ; mid = G_SIZE / 2
    LD D, A
    LD A, (AI_CUR_POS)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    SUB D
    JR NC, .drp
    NEG
.drp:
    LD E, A
    LD A, (AI_CUR_POS)
    AND $0F
    SUB D
    JR NC, .dcp
    NEG
.dcp:
    ADD A, E
    ADD A, A
    LD E, A
    LD A, 20
    SUB E
    JR NC, .cb_ok
    XOR A
.cb_ok:
    LD E, A
    LD D, 0
    ADD HL, DE
    LD A, (V_RNG)
    AND 7
    LD E, A
    ADD HL, DE

    ; Signed compare HL > AI_BEST
    LD A, (AI_BEST_LO)
    LD E, A
    LD A, (AI_BEST_HI)
    LD D, A
    PUSH HL
    OR A
    SBC HL, DE
    JP M, .ai_nb
    POP HL
    LD A, L
    LD (AI_BEST_LO), A
    LD A, H
    LD (AI_BEST_HI), A
    LD A, (AI_CUR_POS)
    LD (AI_BEST_POS), A
    JR .ai_sk
.ai_nb:
    POP HL

.ai_sk:
    POP BC
    INC C
    LD A, (G_SIZE)
    CP C
    JP NZ, .ai_cl
    INC B
    LD A, (G_SIZE)
    CP B
    JP NZ, .ai_rl

    ; Restore original RAM_BOARD!
    LD HL, RAM_SAVE
    LD DE, RAM_BOARD
    LD BC, 144
    LDIR
    RET

; Return A=1 if AI_CUR_POS is surrounded orthogonally ONLY by AI_PLR stones (don't fill own eye!)
AI_IS_OWN_EYE:
    LD A, (AI_CUR_POS)
    LD B, A
    LD A, B
    AND $F0
    JR Z, .ie_dn
    LD A, B
    SUB 16
    CALL .ie_chk
    RET NZ
.ie_dn:
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .ie_lf
    LD A, B
    ADD A, 16
    CALL .ie_chk
    RET NZ
.ie_lf:
    LD A, B
    AND $0F
    JR Z, .ie_rt
    LD A, B
    DEC A
    CALL .ie_chk
    RET NZ
.ie_rt:
    LD A, B
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .ie_yes
    LD A, B
    INC A
    CALL .ie_chk
    RET NZ
.ie_yes:
    LD A, 1
    RET
.ie_chk:
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    LD HL, AI_PLR
    CP (HL)
    RET Z               ; matches own stone
    XOR A               ; returns A=0, but caller needs NZ to exit!
    INC A
    OR A
    LD A, 0             ; wait: set NZ cleanly while returning A=0!
    RET

; Fix: let's make .ie_chk return Z if own stone, NZ with A=0 if not own stone!
; (Checked above: INC A sets NZ, LD A, 0 doesn't alter flags! So Z80 flags stay NZ and A=0!! Brilliant!)

; Scan 4 neighbors BEFORE move: detect friendly Atari groups (AI_PRE_SAV) & contact bonus (AI_PRE_ADJ)
AI_SCAN_PRE_ADJ:
    XOR A
    LD (AI_PRE_SAV), A
    LD (AI_PRE_ADJ), A
    LD A, (AI_CUR_POS)
    LD B, A
    AND $F0
    JR Z, .sp_dn
    LD A, B
    SUB 16
    CALL .sp_nbr
.sp_dn:
    LD A, (AI_CUR_POS)
    LD B, A
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .sp_lf
    LD A, B
    ADD A, 16
    CALL .sp_nbr
.sp_lf:
    LD A, (AI_CUR_POS)
    LD B, A
    AND $0F
    JR Z, .sp_rt
    LD A, B
    DEC A
    CALL .sp_nbr
.sp_rt:
    LD A, (AI_CUR_POS)
    LD B, A
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    RET NC
    LD A, B
    INC A
    CALL .sp_nbr
    RET

.sp_nbr:
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    RET Z
    LD DE, AI_PLR
    EX DE, HL
    CP (HL)
    JR NZ, .sp_op
    ; Friendly stone adjacent! Add +10 contact & check if it's in Atari (LIB==1)!
    LD A, (AI_PRE_ADJ)
    ADD A, 10
    LD (AI_PRE_ADJ), A
    LD A, E
    CALL ANALYZE_GROUP
    LD A, (LIB_CNT)
    CP 1
    RET NZ
    LD A, (GRP_CNT)
    LD HL, AI_PRE_SAV
    ADD A, (HL)
    LD (HL), A
    RET
.sp_op:
    ; Opponent stone adjacent -> +18 fight/contact bonus!
    LD A, (AI_PRE_ADJ)
    ADD A, 18
    LD (AI_PRE_ADJ), A
    RET

; Check AFTER move if any adjacent opponent group has LIB == 1
AI_CHECK_OPP_ATARI:
    XOR A
    LD (AI_OPP_AT), A
    LD A, (AI_CUR_POS)
    LD B, A
    AND $F0
    JR Z, .oa_dn
    LD A, B
    SUB 16
    CALL .oa_nbr
.oa_dn:
    LD A, (AI_CUR_POS)
    LD B, A
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    JR NC, .oa_lf
    LD A, B
    ADD A, 16
    CALL .oa_nbr
.oa_lf:
    LD A, (AI_CUR_POS)
    LD B, A
    AND $0F
    JR Z, .oa_rt
    LD A, B
    DEC A
    CALL .oa_nbr
.oa_rt:
    LD A, (AI_CUR_POS)
    LD B, A
    AND $0F
    INC A
    LD HL, G_SIZE
    CP (HL)
    RET NC
    LD A, B
    INC A
    CALL .oa_nbr
    RET

.oa_nbr:
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    LD DE, AI_OPP
    EX DE, HL
    CP (HL)
    RET NZ
    LD A, E
    CALL ANALYZE_GROUP
    LD A, (LIB_CNT)
    CP 1
    RET NZ
    LD A, 1
    LD (AI_OPP_AT), A
    RET

; ============================================================================
; Render Upper Playfield (32x16): Adaptive 16x16 (4/5/7x7) or 8x8 (9x9) Board + Panels
; ============================================================================
GO_RENDER_FULL:
    ; 1) Fill backdrop with tile 180
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 180
    LDIR

    ; 2) Side Panel Emblems (Left=Black 184..187, Right=White 188..191)
    LD A, 184
    LD (RAM_PNT + 2*32 + 2), A
    LD A, 185
    LD (RAM_PNT + 2*32 + 3), A
    LD A, 186
    LD (RAM_PNT + 3*32 + 2), A
    LD A, 187
    LD (RAM_PNT + 3*32 + 3), A

    LD A, 188
    LD (RAM_PNT + 2*32 + 27), A
    LD A, 189
    LD (RAM_PNT + 2*32 + 28), A
    LD A, 190
    LD (RAM_PNT + 3*32 + 27), A
    LD A, 191
    LD (RAM_PNT + 3*32 + 28), A

    ; Dividers (row 5, tile 182)
    LD HL, RAM_PNT + 5*32 + 1
    LD B, 5
.dl1: LD (HL), 182
    INC HL
    DJNZ .dl1
    LD HL, RAM_PNT + 5*32 + 26
    LD B, 5
.dl2: LD (HL), 182
    INC HL
    DJNZ .dl2

    ; Turn star (tile 183)
    LD A, (G_STATE)
    CP 2
    JR Z, .no_st
    LD A, (G_TURN)
    CP 1
    JR NZ, .ws
    LD A, 183
    LD (RAM_PNT + 2*32 + 5), A
    JR .no_st
.ws:
    LD A, 183
    LD (RAM_PNT + 2*32 + 26), A
.no_st:

    ; 3) Board Vertical Wood Frames (tile 181)
    LD A, (G_SIZE)
    LD B, A
    LD A, (G_SCALE)
    CP 2
    JR NZ, .fr_1
    LD A, B
    ADD A, A
    LD B, A
.fr_1:
    LD A, B
    LD (TMP_4), A
    LD A, (G_OY)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (G_OX)
    DEC A
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (TMP_4)
    INC A
    LD E, A
    LD D, 0
.fr_lp:
    LD (HL), 181
    PUSH HL
    ADD HL, DE
    LD (HL), 181
    POP HL
    PUSH DE
    LD DE, 32
    ADD HL, DE
    POP DE
    DJNZ .fr_lp

    ; 4) Column Labels A..I (tiles 170..178) below board
    LD A, (G_OY)
    LD HL, TMP_4
    ADD A, (HL)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (G_OX)
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (G_SIZE)
    LD B, A
    LD A, 170           ; 'A'
.cl_lp:
    LD (HL), A
    INC HL
    LD C, A
    LD A, (G_SCALE)
    CP 2
    JR NZ, .cl_n
    INC HL
.cl_n:
    LD A, C
    INC A
    DJNZ .cl_lp

    ; 5) Render Board Intersections (states 0..33!)
    ;   0..9=Empty, 10..12=BlkStone(Mid/Top/Bot), 13..15=WhtStone(Mid/Top/Bot),
    ;   16..24=BlkTerr(9 edge shapes), 25..33=WhtTerr(9 edge shapes)
    LD B, 0             ; r
.rb_rl:
    LD C, 0             ; c
.rb_cl:
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OR C
    LD L, A
    LD H, RAM_BOARD / 256
    LD A, (HL)
    OR A
    JR NZ, .rb_st
    ; Empty -> check territory marker on game over!
    LD H, RAM_TERR / 256
    LD A, (HL)
    OR A
    JR Z, .rb_em
    PUSH AF             ; 1=BlkTerr, 2=WhtTerr
    CALL GET_GO_SHAPE_9 ; A = 0..8 edge/corner shape!
    LD E, A
    POP AF
    CP 1
    JR NZ, .rb_wt
    LD A, 16
    ADD A, E            ; 16..24 Black Territory preserving edge lines!
    JR .rb_draw
.rb_wt:
    LD A, 25
    ADD A, E            ; 25..33 White Territory preserving edge lines!
    JR .rb_draw
.rb_em:
    CALL GET_GO_EMPTY_STATE
    JR .rb_draw
.rb_st:
    ; Stone (1=Black -> base 10, 2=White -> base 13) + (0=Mid, 1=Top, 2=Bot)
    CP 1
    LD E, 10
    JR Z, .st_ed
    LD E, 13
.st_ed:
    LD A, B
    OR A
    JR NZ, .st_bt
    INC E               ; Top edge: no upper stub!
    JR .st_ok
.st_bt:
    LD A, (G_SIZE)
    DEC A
    CP B
    JR NZ, .st_ok
    INC E
    INC E               ; Bottom edge: no lower stub!
.st_ok:
    LD A, E

.rb_draw:
    LD (TMP_0), A       ; state 0..33
    LD A, (G_SCALE)
    CP 2
    JR Z, .rb_16

    ; 8x8 (9x9 board): tile = 136 + state (136..169)
    LD A, (G_OY)
    ADD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (G_OX)
    ADD A, C
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (TMP_0)
    ADD A, 136
    LD (HL), A
    JR .rb_nx

.rb_16:
    ; 16x16 (4/5/7x7 board): base_tile = state * 4 (0..135)
    LD A, (G_OY)
    ADD A, B
    ADD A, B
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, (G_OX)
    ADD A, C
    ADD A, C
    LD E, A
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    LD (HL), A          ; TL
    INC HL
    INC A
    LD (HL), A          ; TR
    LD DE, 31
    ADD HL, DE
    INC A
    LD (HL), A          ; BL
    INC HL
    INC A
    LD (HL), A          ; BR

.rb_nx:
    INC C
    LD A, (G_SIZE)
    CP C
    JP NZ, .rb_cl
    INC B
    LD A, (G_SIZE)
    CP B
    JP NZ, .rb_rl

    DI
    LD HL, RAM_PNT
    LD DE, VRAM_PNT
    LD BC, 512
    CALL VDP_LDIRVM
    EI
    RET

; Edge/corner shape 0..8 for (B=r, C=c), preserves B, C!
GET_GO_SHAPE_9:
    LD A, (G_SIZE)
    DEC A
    LD D, A
    LD A, B
    OR A
    JR Z, .gs_top
    CP D
    JR Z, .gs_bot
    LD A, C
    OR A
    JR Z, .gs_lf
    CP D
    JR Z, .gs_rt
    XOR A               ; 0 = '+'
    RET
.gs_top:
    LD A, C
    OR A
    JR NZ, .gt2
    LD A, 1             ; TL
    RET
.gt2:
    CP D
    JR NZ, .gt3
    LD A, 2             ; TR
    RET
.gt3:
    LD A, 5             ; Top
    RET
.gs_bot:
    LD A, C
    OR A
    JR NZ, .gb2
    LD A, 3             ; BL
    RET
.gb2:
    CP D
    JR NZ, .gb3
    LD A, 4             ; BR
    RET
.gb3:
    LD A, 6             ; Bot
    RET
.gs_lf:
    LD A, 7             ; Left
    RET
.gs_rt:
    LD A, 8             ; Right
    RET

; Empty intersection state 0..9 (shape 0..8 or 9=Hoshi), preserves B, C!
GET_GO_EMPTY_STATE:
    CALL GET_GO_SHAPE_9
    OR A
    RET NZ              ; edge/corner -> never hoshi
    LD A, (G_SIZE)
    CP 4
    JR Z, .ge_0
    SRL A
    CP B
    JR NZ, .ge_9h
    CP C
    JR NZ, .ge_9h
    LD A, 9
    RET
.ge_9h:
    LD A, (G_SIZE)
    CP 9
    JR NZ, .ge_0
    LD A, B
    CP 2
    JR Z, .ge_9c
    CP 6
    JR NZ, .ge_0
.ge_9c:
    LD A, C
    CP 2
    JR Z, .ge_hs
    CP 6
    JR NZ, .ge_0
.ge_hs:
    LD A, 9
    RET
.ge_0:
    XOR A
    RET

; Dynamic Move Log: "> BLACK PLAYED C3!" or "> BLACK PLAYED C3 (CAP +1)!"
BUILD_MOVE_LOG:
    LD HL, MSG_PL_B
    LD A, (G_TURN)
    CP 1
    JR Z, .bml_cp
    LD HL, MSG_PL_W
.bml_cp:
    LD DE, DYN_MSG
.bml_lp:
    LD A, (HL)
    OR A
    JR Z, .bml_xy
    LD (DE), A
    INC HL
    INC DE
    JR .bml_lp
.bml_xy:
    LD A, (G_LAST_POS)
    AND $0F
    ADD A, 'A'
    LD (DE), A
    INC DE
    LD A, (G_LAST_POS)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    ADD A, '1'
    LD (DE), A
    INC DE
    LD A, (TP_CAP_TOT)
    OR A
    JR Z, .bml_ex
    LD HL, STR_CAP_SFX
.bml_c1:
    LD A, (HL)
    OR A
    JR Z, .bml_c2
    LD (DE), A
    INC HL
    INC DE
    JR .bml_c1
.bml_c2:
    LD A, (TP_CAP_TOT)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD A, (HL)
    CP '0'
    JR Z, .bml_c3
    LD (DE), A
    INC DE
.bml_c3:
    INC HL
    LD A, (HL)
    LD (DE), A
    INC DE
    LD A, ')'
    LD (DE), A
    INC DE
.bml_ex:
    LD A, '!'
    LD (DE), A
    INC DE
    XOR A
    LD (DE), A
    RET

; Final Score Log: "> END! BLK:15 WHT:12.5 -> BLACK WINS!"
BUILD_SCORE_LOG:
    LD HL, MSG_END_P
    LD DE, DYN_MSG
.bs_1:
    LD A, (HL)
    OR A
    JR Z, .bs_2
    LD (DE), A
    INC HL
    INC DE
    JR .bs_1
.bs_2:
    LD A, (G_SC_B)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD A, (HL)
    LD (DE), A
    INC HL
    INC DE
    LD A, (HL)
    LD (DE), A
    INC DE
    LD HL, MSG_END_W
.bs_3:
    LD A, (HL)
    OR A
    JR Z, .bs_4
    LD (DE), A
    INC HL
    INC DE
    JR .bs_3
.bs_4:
    LD A, (G_SC_W)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD A, (HL)
    LD (DE), A
    INC HL
    INC DE
    LD A, (HL)
    LD (DE), A
    INC DE
    LD A, '.'
    LD (DE), A
    INC DE
    LD A, '5'
    LD (DE), A
    INC DE
    ; Winner: Black wins iff G_SC_B > G_SC_W (equal -> White wins by 0.5 komi!)
    LD A, (G_SC_W)
    LD HL, G_SC_B
    CP (HL)
    JR C, .bw_b
    LD HL, MSG_WIN_W
    JR .bs_5
.bw_b:
    LD HL, MSG_WIN_B
.bs_5:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    JR .bs_5

; Build SAT: 16x16 4-corner cursor (scale=2) OR 8x8 cursor (scale=1) + Last-Move Red Dot + Ko X!
GO_BUILD_SAT:
    LD HL, RAM_SAT_BUF
    LD A, (G_STATE)
    CP 2
    JP Z, .sat_lm

    ; Cursor pixel coords: x = (G_OX + CUR_C*scale)*8, y = (G_OY + CUR_R*scale)*8
    LD A, (G_SCALE)
    CP 2
    JR NZ, .c_s1
    LD A, (CUR_C)
    ADD A, A
    LD B, A
    LD A, (G_OX)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A             ; cur_x
    LD A, (CUR_R)
    ADD A, A
    LD B, A
    LD A, (G_OY)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A             ; cur_y
    LD A, (V_FRAME)
    AND 16
    LD C, $07
    JR Z, .c16_go
    LD C, $0F
.c16_go:
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 0
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 1
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 7
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 2
    INC HL
    LD (HL), C
    INC HL
    LD A, E
    ADD A, 7
    LD (HL), A
    INC HL
    LD A, D
    ADD A, 8
    LD (HL), A
    INC HL
    LD (HL), 3
    INC HL
    LD (HL), C
    INC HL
    JR .sat_lm

.c_s1:
    LD A, (G_OX)
    LD BC, CUR_C
    LD A, (CUR_C)
    LD B, A
    LD A, (G_OX)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    LD A, (CUR_R)
    LD B, A
    LD A, (G_OY)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 4
    INC HL
    LD A, (V_FRAME)
    AND 16
    LD C, $07
    JR Z, .c8_c
    LD C, $0F
.c8_c:
    LD (HL), C
    INC HL

.sat_lm:
    ; Last-Move Red Dot
    LD A, (G_LAST_POS)
    CP $FF
    JR Z, .sat_ko
    CALL POS_TO_CENTER_PX
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 5
    INC HL
    LD (HL), $08
    INC HL

.sat_ko:
    ; Ko Forbidden Red 'X' marker!
    LD A, (G_KO_POS)
    CP $FF
    JR Z, .sat_e
    CALL POS_TO_CENTER_PX
    LD A, E
    DEC A
    LD (HL), A
    INC HL
    LD (HL), D
    INC HL
    LD (HL), 6
    INC HL
    LD (HL), $08
    INC HL

.sat_e:
    LD (HL), $D0
    RET

; Convert pos A -> center 8x8 sprite top-left pixel (D=x, E=y) preserving HL!
POS_TO_CENTER_PX:
    LD B, A
    AND $0F
    LD C, A             ; col
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD B, A             ; row
    LD A, (G_SCALE)
    CP 2
    JR NZ, .pc_1
    LD A, C
    ADD A, A
    LD C, A
    LD A, (G_OX)
    ADD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD D, A
    LD A, B
    ADD A, A
    LD B, A
    LD A, (G_OY)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD E, A
    RET
.pc_1:
    LD A, (G_OX)
    ADD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD D, A
    LD A, (G_OY)
    ADD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    RET

GO_BLIT_SAT:
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD HL, RAM_SAT_BUF
    LD C, VDP_DATA
    LD B, 28
    OTIR
    RET

; ============================================================================
; Bank 2 HUD
; ============================================================================
HUD_DRAW_LABELS:
    LD C, 9
    LD B, 23
    CALL HUD_CLEAR_STRIP
    LD HL, STR_BRD
    LD B, 8
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_TURN
    LD B, 76
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_CAP
    LD B, 152
    LD C, 10
    CALL HUD_DRAW_STR

    LD HL, STR_CUR
    LD B, 8
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_LAST
    LD B, 76
    LD C, 18
    CALL HUD_DRAW_STR
    LD HL, STR_MODE
    LD B, 152
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 3
    CALL HUD_UPLOAD_ROWS
    RET

HUD_UPDATE_NUMS:
    LD HL, RAM_HUD_PGT + 256 + 40
    LD DE, RAM_HUD_PGT + 256 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 104
    LD DE, RAM_HUD_PGT + 256 + 105
    LD BC, 39
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 256 + 184
    LD DE, RAM_HUD_PGT + 256 + 185
    LD BC, 55
    LD (HL), 0
    LDIR

    LD HL, RAM_HUD_PGT + 512 + 40
    LD DE, RAM_HUD_PGT + 512 + 41
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 104
    LD DE, RAM_HUD_PGT + 512 + 105
    LD BC, 39
    LD (HL), 0
    LDIR
    LD HL, RAM_HUD_PGT + 512 + 184
    LD DE, RAM_HUD_PGT + 512 + 185
    LD BC, 55
    LD (HL), 0
    LDIR

    ; Row 1: BOARD size, TURN, CAP (BB-WW)
    LD A, (G_SIZE_IDX)
    OR A
    JR Z, .hs4
    CP 1
    JR Z, .hs5
    CP 2
    JR Z, .hs7
    LD HL, STR_S9
    JR .hs_d
.hs4: LD HL, STR_S4
    JR .hs_d
.hs5: LD HL, STR_S5
    JR .hs_d
.hs7: LD HL, STR_S7
.hs_d:
    LD B, 40
    LD C, 10
    CALL HUD_DRAW_STR

    LD A, (G_STATE)
    CP 2
    JR Z, .ht_go
    LD A, (G_TURN)
    CP 1
    JR NZ, .ht_w
    LD HL, STR_T_BLK
    JR .ht_d
.ht_w:
    LD A, (G_MODE)
    OR A
    JR NZ, .ht_w2
    LD HL, STR_T_CPU
    JR .ht_d
.ht_w2:
    LD HL, STR_T_WHT
    JR .ht_d
.ht_go:
    LD HL, STR_T_END
.ht_d:
    LD B, 106
    LD C, 10
    CALL HUD_DRAW_STR

    ; CAP: BB-WW
    LD A, (G_CAP_B)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 184
    LD C, 10
    CALL HUD_DRAW_STR
    LD HL, STR_HYP
    LD B, 198
    LD C, 10
    CALL HUD_DRAW_STR
    LD A, (G_CAP_W)
    CALL FMT_DEC2
    LD HL, NUM_STR
    LD B, 205
    LD C, 10
    CALL HUD_DRAW_STR

    ; Row 2: CUR, LAST, MODE
    LD A, (CUR_C)
    ADD A, 'A'
    LD (NUM_STR), A
    LD A, (CUR_R)
    ADD A, '1'
    LD (NUM_STR + 1), A
    XOR A
    LD (NUM_STR + 2), A
    LD HL, NUM_STR
    LD B, 40
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_LAST_POS)
    CP $FF
    JR NZ, .hl_xy
    LD HL, STR_DASH
    JR .hl_d
.hl_xy:
    LD B, A
    AND $0F
    ADD A, 'A'
    LD (NUM_STR), A
    LD A, B
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    ADD A, '1'
    LD (NUM_STR + 1), A
    XOR A
    LD (NUM_STR + 2), A
    LD HL, NUM_STR
.hl_d:
    LD B, 106
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, (G_MODE)
    OR A
    JR NZ, .hm_2p
    LD HL, STR_M_CPU
    JR .hm_d
.hm_2p:
    LD HL, STR_M_2P
.hm_d:
    LD B, 184
    LD C, 18
    CALL HUD_DRAW_STR

    LD A, 1
    LD B, 2
    CALL HUD_UPLOAD_ROWS
    RET

READ_INPUT:
    XOR A
    LD (V_KEY_L), A
    LD (V_KEY_R), A
    LD (V_KEY_U), A
    LD (V_KEY_D), A
    LD (V_KEY_ACT), A
    LD (V_KEY_PASS), A
    LD (V_KEY_SIZE), A
    LD (V_KEY_MODE), A
    LD (V_KEY_RST), A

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
    LD (V_KEY_ACT), A
.ns:
    ; Row 5: Z=bit7, X=bit5, S=bit0
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nz
    LD A, 1
    LD (V_KEY_ACT), A
.nz:
    BIT 5, B
    JR NZ, .nx
    LD A, 1
    LD (V_KEY_ACT), A
.nx:
    BIT 0, B
    JR NZ, .nsz
    LD A, 1
    LD (V_KEY_SIZE), A
.nsz:
    ; Row 4: R=bit7, P=bit5, M=bit2
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .nrt
    LD A, 1
    LD (V_KEY_RST), A
.nrt:
    BIT 5, B
    JR NZ, .nps
    LD A, 1
    LD (V_KEY_PASS), A
.nps:
    BIT 2, B
    JR NZ, .nmd
    LD A, 1
    LD (V_KEY_MODE), A
.nmd:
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
    LD (V_KEY_ACT), A
    RET

GO_PSG_UPDATE:
    LD A, (SFX_TMR)
    OR A
    JP Z, .soff
    DEC A
    LD (SFX_TMR), A
    LD A, (SFX_TYPE)
    CP 6
    JP Z, .s6
    CP 1
    JP Z, .s1
    CP 3
    JP Z, .s3
    CP 4
    JP Z, .s4
    LD A, 4
    LD E, $B8
    CALL PSG_OUT
    LD A, 5
    LD E, 2
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s1: ; crisp goban stone snap
    LD A, 4
    LD E, $54
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s3: ; bright capture chime
    LD A, 4
    LD E, $2A
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 10
    CALL PSG_OUT
    RET
.s4:
    LD A, 4
    LD E, $1C
    CALL PSG_OUT
    LD A, 5
    LD E, 0
    CALL PSG_OUT
    LD A, 10
    LD E, 11
    CALL PSG_OUT
    RET
.s6:
    LD A, 4
    LD E, $24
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
    LD BC, 16*8
    CALL VDP_FILLVM
    LD A, $71
    LD HL, VRAM_PCT2 + 21*8
    LD BC, 10*8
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
    LD B, 174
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
    LD A, 6
    LD (SFX_TMR), A
    RET
.stw:
    LD A, 2
    LD (SFX_TMR), A
    RET

STR_TITLE:     DB "GO 8X8 (MINI)", 0
STR_BADGE:     DB "[TABLETOP #3]", 0
STR_BRD:       DB "BOARD", 0
STR_TURN:      DB "TURN", 0
STR_CAP:       DB "CAP", 0
STR_CUR:       DB "CUR", 0
STR_LAST:      DB "LAST", 0
STR_MODE:      DB "MODE", 0
STR_DASH:      DB "--", 0
STR_HYP:       DB "-", 0
STR_S4:        DB "4X4", 0
STR_S5:        DB "5X5", 0
STR_S7:        DB "7X7", 0
STR_S9:        DB "9X9", 0
STR_T_BLK:     DB "BLACK", 0
STR_T_WHT:     DB "WHITE", 0
STR_T_CPU:     DB "CPU..", 0
STR_T_END:     DB "SCORE", 0
STR_M_CPU:     DB "1P-CPU", 0
STR_M_2P:      DB "2P-VS", 0
STR_CAP_SFX:   DB " (CAP +", 0
STR_KEY_GUIDE: DB "[ARROWS]MV [SP]PUT [P]PASS [S]SIZE [M]2P [R]RST", 0

MSG_B1:        DB "> GO 8X8 (4X4 / 5X5 / 7X7 / 9X9) BFS ENGINE READY!", 0
MSG_B2:        DB "> FULL LIBERTY, CAPTURE, KO & TERRITORY SCORING!", 0
MSG_B3:        DB "> PRESS [S] TO SWITCH BOARD SIZE! BLACK FIRST!", 0
MSG_PL_B:      DB "> BLACK PLAYED ", 0
MSG_PL_W:      DB "> WHITE PLAYED ", 0
MSG_PASS_B:    DB "> BLACK PASSED! (2 PASSES = END & SCORE)", 0
MSG_PASS_W:    DB "> WHITE PASSED! (2 PASSES = END & SCORE)", 0
MSG_KO:        DB "> KO RULE! CANNOT RECAPTURE IMMEDIATELY!", 0
MSG_SUI:       DB "> SUICIDE FORBIDDEN! STONE HAS 0 LIBERTIES!", 0
MSG_END_P:     DB "> END! B:", 0
MSG_END_W:     DB " W:", 0
MSG_WIN_B:     DB " -> BLACK WINS! [SP]NEW", 0
MSG_WIN_W:     DB " -> WHITE WINS! [SP]NEW", 0
MSG_RST:       DB "> BOARD RESET! NEW MATCH STARTED!", 0
MSG_M1P:       DB "> MODE: 1P (BLACK) VS CPU (WHITE)!", 0
MSG_M2P:       DB "> MODE: 2P LOCAL VERSUS MATCH!", 0
MSG_SZ4:       DB "> BOARD: 4X4 MINI GO (16X16 LARGE STONES, KOMI 1.5)", 0
MSG_SZ5:       DB "> BOARD: 5X5 MINI GO (16X16 LARGE STONES, KOMI 2.5)", 0
MSG_SZ7:       DB "> BOARD: 7X7 MINI GO (16X16 LARGE STONES, KOMI 3.5)", 0
MSG_SZ9:       DB "> BOARD: 9X9 GO (8X8 SINGLE-TILE STONES, KOMI 5.5)", 0

    ORG $6000
DATA_FONT_SLIM:
    INCBIN "build/assets/font_slim.bin"
    ORG $6200
DATA_SGT:
    INCBIN "build/go_assets/go_sgt.bin"
    ORG $6400
DATA_PGT:
    INCBIN "build/go_assets/go_pgt.bin"
    ORG $6A00
DATA_PCT:
    INCBIN "build/go_assets/go_pct.bin"
"""

def build_go():
    src = make_go_z80()
    asm_path = os.path.join(BASE_DIR, "build", "pj06_go.asm")
    with open(asm_path, "w") as f:
        f.write(src)
    asm = Z80Assembler(base_dir=BASE_DIR)
    rom, used, syms = asm.assemble(src, rom_start=0x4000, rom_size=32768)
    rom_path = os.path.join(BASE_DIR, "build", "pj06_go.rom")
    with open(rom_path, "wb") as f:
        f.write(rom)
    print(f"Built pj06_go.rom: {len(rom)}B (used {used}B / 32768B)")

if __name__ == "__main__":
    build_go()
