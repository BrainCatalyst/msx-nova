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
RAM_CAVE    EQU $C300       ; 704B (32 cols x 22 rows -> exact 32-stride!)

V_FRAME     EQU $C600
G_MODE      EQU $C602       ; 0=TITLE, 1=PLAY, 2=DEAD_WAIT, 3=CAVE_CLR, 4=GAMEOVER
G_CAVE      EQU $C603
G_LIVES     EQU $C604
G_SCORE     EQU $C606       ; 2B
G_DIA       EQU $C608
G_QUOTA     EQU $C609
G_TIME      EQU $C60A
SEC_CNT     EQU $C60B
TICK_CNT    EQU $C60C
WAIT_TMR    EQU $C60D
EXIT_OPEN   EQU $C60E

PL_X        EQU $C610       ; 1..30
PL_Y        EQU $C611       ; 1..20
PL_ANIM     EQU $C612

G_DIRTY     EQU $C618
SFX_TMR     EQU $C619
SFX_TYPE    EQU $C61A

K_L         EQU $C620
K_R         EQU $C621
K_U         EQU $C622
K_D         EQU $C623
K_A         EQU $C624
K_ESC       EQU $C625
OLD_A       EQU $C626
OLD_ESC     EQU $C627
TMP_0       EQU $C630
TMP_1       EQU $C631
TMP_2       EQU $C632
TMP_3       EQU $C633
NUM_STR     EQU $C640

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
    LD BC, 24
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $48
    LD (HL), 0
    LDIR
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    CALL UPDATE_SAT
    LD A, (V_FRAME)
    AND 15
    JR NZ, .chk_d
    LD A, 1
    LD (G_DIRTY), A
.chk_d:
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_D8_PNT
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
    JR Z, .md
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
.md:
    CALL DEAD_UPDATE
    JR .sn
.mc:
    CALL CLR_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

ENTER_TITLE:
    XOR A
    LD (G_MODE), A
    LD (G_CAVE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    CALL LOAD_CAVE
    LD A, 1
    LD (G_DIRTY), A
    RET

START_GAME:
    XOR A
    LD (G_CAVE), A
    LD HL, 0
    LD (G_SCORE), HL
    LD A, 3
    LD (G_LIVES), A
    CALL LOAD_CAVE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET

LOAD_CAVE:
    LD A, (G_CAVE)
.lc_m:
    CP 3
    JR C, .lc_ok
    SUB 3
    JR .lc_m
.lc_ok:
    LD HL, DATA_CAVES
    OR A
    JR Z, .lc_cp
    LD B, A
    LD DE, 708              ; 4B header + 704B grid!
.lc_ad:
    ADD HL, DE
    DJNZ .lc_ad
.lc_cp:
    LD A, (HL)
    INC HL
    LD (PL_X), A
    LD A, (HL)
    INC HL
    LD (PL_Y), A
    LD A, (HL)
    INC HL
    LD (G_QUOTA), A
    LD A, (HL)
    INC HL
    LD (G_TIME), A
    LD DE, RAM_CAVE
    LD BC, 704
    LDIR
    XOR A
    LD (G_DIA), A
    LD (EXIT_OPEN), A
    LD (TICK_CNT), A
    LD A, 60
    LD (SEC_CNT), A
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

DEAD_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_LIVES
    DEC (HL)
    JR Z, .du_ov
    CALL LOAD_CAVE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET
.du_ov:
    LD A, 4
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

CLR_UPDATE:
    LD HL, WAIT_TMR
    DEC (HL)
    RET NZ
    LD HL, G_CAVE
    INC (HL)
    CALL LOAD_CAVE
    LD A, 1
    LD (G_MODE), A
    LD (G_DIRTY), A
    RET

; Fast 32-stride pointer: (B=x 0..31, C=y 0..21) -> HL=RAM_CAVE + y*32 + x, A=(HL)
CAVE_PTR_BC:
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
    LD DE, RAM_CAVE
    ADD HL, DE
    LD A, (HL)
    RET

PLAY_UPDATE:
    LD HL, SEC_CNT
    DEC (HL)
    JR NZ, .pu_tk
    LD (HL), 60
    LD HL, G_TIME
    LD A, (HL)
    OR A
    JR Z, .pu_to
    DEC (HL)
    LD A, 1
    LD (G_DIRTY), A
    JR .pu_tk
.pu_to:
    JP KILL_ROCKFORD

.pu_tk:
    LD HL, TICK_CNT
    INC (HL)
    LD A, (HL)
    CP 7                    ; Snappy 8.5Hz arcade Boulder Dash cadence!
    RET C
    LD (HL), 0

    CALL STEP_ROCKFORD
    LD A, (G_MODE)
    CP 1
    RET NZ
    CALL STEP_PHYSICS
    LD A, 1
    LD (G_DIRTY), A
    RET

STEP_ROCKFORD:
    XOR A
    LD (TMP_0), A
    LD (TMP_1), A
    LD A, (K_L)
    OR A
    JR Z, .sr_r
    LD A, $FF
    LD (TMP_0), A
    JR .sr_mv
.sr_r:
    LD A, (K_R)
    OR A
    JR Z, .sr_u
    LD A, 1
    LD (TMP_0), A
    JR .sr_mv
.sr_u:
    LD A, (K_U)
    OR A
    JR Z, .sr_d
    LD A, $FF
    LD (TMP_1), A
    JR .sr_mv
.sr_d:
    LD A, (K_D)
    OR A
    RET Z
    LD A, 1
    LD (TMP_1), A

.sr_mv:
    LD HL, PL_ANIM
    INC (HL)
    LD A, (PL_X)
    LD B, A
    LD A, (TMP_0)
    ADD A, B
    LD B, A
    LD A, (PL_Y)
    LD C, A
    LD A, (TMP_1)
    ADD A, C
    LD C, A
    PUSH BC
    CALL CAVE_PTR_BC
    POP BC
    AND $7F
    OR A
    JP Z, .mv_ok
    CP 1
    JR Z, .mv_dirt
    CP 6
    JR Z, .mv_dia
    CP 4
    JP Z, .mv_push
    CP 9
    JP Z, .mv_exit
    CP 10
    JP Z, KILL_ROCKFORD
    RET

.mv_dirt:
    LD (HL), 0
    LD A, 1
    CALL PLAY_SFX
    LD A, (K_A)
    OR A
    RET NZ
    JP .mv_ok

.mv_dia:
    LD (HL), 0
    LD DE, 50
    CALL ADD_SCORE_DE
    LD A, 2
    CALL PLAY_SFX
    LD HL, G_DIA
    INC (HL)
    LD A, (G_QUOTA)
    CP (HL)
    JR Z, .unlock_ex
    JR C, .unlock_ex
    JR .md_sn
.unlock_ex:
    LD A, (EXIT_OPEN)
    OR A
    JR NZ, .md_sn
    LD A, 1
    LD (EXIT_OPEN), A
    PUSH BC
    LD HL, RAM_CAVE
    LD BC, 704
.ue_lp:
    LD A, (HL)
    AND $7F
    CP 8
    JR NZ, .ue_n
    LD (HL), 9
.ue_n:
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .ue_lp
    POP BC
    LD A, 4
    CALL PLAY_SFX
.md_sn:
    LD A, (K_A)
    OR A
    RET NZ
    JP .mv_ok

.mv_push:
    LD A, (TMP_1)
    OR A
    RET NZ
    LD A, (TMP_0)
    ADD A, B
    LD D, B
    LD B, A
    PUSH HL
    PUSH DE
    CALL CAVE_PTR_BC
    POP DE
    POP IX
    OR A
    RET NZ
    LD (HL), 4
    LD (IX+0), 0
    LD B, D
    LD A, 3
    CALL PLAY_SFX
    JP .mv_ok

.mv_exit:
    LD A, B
    LD (PL_X), A
    LD A, C
    LD (PL_Y), A
    LD DE, 300
    CALL ADD_SCORE_DE
    LD A, 3
    LD (G_MODE), A
    LD A, 70
    LD (WAIT_TMR), A
    LD A, 4
    CALL PLAY_SFX
    RET

.mv_ok:
    LD A, B
    LD (PL_X), A
    LD A, C
    LD (PL_Y), A
    RET

; ============================================================================
; 32-STRIDE BOTTOM-UP GRAVITY, ROUND-ROLL & FIREFLY 3x3 DIAMOND BLAST!
; ============================================================================
STEP_PHYSICS:
    LD HL, RAM_CAVE
    LD BC, 704
.sp_clr:
    LD A, (HL)
    AND $7F
    LD (HL), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .sp_clr

    ; Scan y = 20 down to 1, x = 1..30
    LD C, 20
.py_lp:
    LD B, 1
.px_lp:
    PUSH BC
    CALL CAVE_PTR_BC
    BIT 7, A
    JP NZ, .px_nx
    CP 4
    JR Z, .do_stat
    CP 6
    JR Z, .do_stat
    CP 5
    JP Z, .do_fall
    CP 7
    JP Z, .do_fall
    CP 10
    JP Z, .do_ff
    JP .px_nx

.do_stat:
    LD (TMP_2), A
    LD DE, 32
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    AND $7F
    OR A
    JR NZ, .ds_roll
    LD A, (PL_X)
    CP B
    JR NZ, .ds_drop
    LD A, (PL_Y)
    DEC A
    CP C
    JR Z, .ds_no
.ds_drop:
    LD A, (TMP_2)
    INC A
    OR $80
    LD (HL), A
    POP HL
    LD (HL), 0
    JP .px_nx
.ds_no:
    POP HL
    JP .px_nx

.ds_roll:
    CP 3
    JR Z, .ds_tl
    CP 4
    JR Z, .ds_tl
    CP 6
    JR Z, .ds_tl
    POP HL
    JP .px_nx

.ds_tl:
    POP HL
    DEC HL
    LD A, (HL)
    INC HL
    OR A
    JR NZ, .ds_tr
    LD DE, 31               ; (x-1, y+1) = HL + 31!
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JR NZ, .ds_tr
    LD A, (PL_X)
    INC A
    CP B
    JR NZ, .ds_dl
    LD A, (PL_Y)
    CP C
    JR Z, .ds_tr
    DEC A
    CP C
    JR Z, .ds_tr
.ds_dl:
    LD (HL), 0
    DEC HL
    LD A, (TMP_2)
    INC A
    OR $80
    LD (HL), A
    LD A, 3
    CALL PLAY_SFX
    JP .px_nx

.ds_tr:
    INC HL
    LD A, (HL)
    DEC HL
    OR A
    JP NZ, .px_nx
    LD DE, 33               ; (x+1, y+1) = HL + 33!
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JP NZ, .px_nx
    LD A, (PL_X)
    DEC A
    CP B
    JR NZ, .ds_dr
    LD A, (PL_Y)
    CP C
    JP Z, .px_nx
    DEC A
    CP C
    JP Z, .px_nx
.ds_dr:
    LD (HL), 0
    INC HL
    LD A, (TMP_2)
    INC A
    OR $80
    LD (HL), A
    LD A, 3
    CALL PLAY_SFX
    JP .px_nx

.do_fall:
    LD (TMP_2), A
    LD A, (PL_X)
    CP B
    JR NZ, .df_chk
    LD A, (PL_Y)
    DEC A
    CP C
    JR NZ, .df_chk
    POP BC
    JP KILL_ROCKFORD

.df_chk:
    LD DE, 32
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    AND $7F
    OR A
    JR Z, .df_cnt
    CP 10
    JR Z, .df_bm
    POP HL
    LD A, (TMP_2)
    DEC A
    LD (HL), A
    LD A, 3
    CALL PLAY_SFX
    JP .px_nx

.df_cnt:
    LD A, (TMP_2)
    OR $80
    LD (HL), A
    POP HL
    LD (HL), 0
    JP .px_nx

.df_bm:
    POP HL
    LD (HL), 0
    INC C
    LD A, C
    DEC A
    LD (TMP_3), A
    LD D, 3
.db_y:
    PUSH DE
    LD A, B
    DEC A
    LD E, 3
.db_x:
    PUSH AF
    PUSH BC
    PUSH DE
    LD B, A
    LD A, (TMP_3)
    LD C, A
    CALL CAVE_PTR_BC
    AND $7F
    CP 2
    JR Z, .db_sk
    CP 8
    JR Z, .db_sk
    CP 9
    JR Z, .db_sk
    LD (HL), 6 | $80
.db_sk:
    POP DE
    POP BC
    POP AF
    INC A
    DEC E
    JR NZ, .db_x
    LD HL, TMP_3
    INC (HL)
    POP DE
    DEC D
    JR NZ, .db_y
    LD DE, 200
    CALL ADD_SCORE_DE
    LD A, 4
    CALL PLAY_SFX
    JP .px_nx

.do_ff:
    LD A, (V_FRAME)
    AND 16
    JR Z, .ff_r
    DEC HL
    LD A, (HL)
    INC HL
    OR A
    JR NZ, .ff_u
    LD (HL), 0
    DEC HL
    LD (HL), 10 | $80
    JP .px_nx
.ff_r:
    INC HL
    LD A, (HL)
    DEC HL
    OR A
    JR NZ, .ff_d
    LD (HL), 0
    INC HL
    LD (HL), 10 | $80
    JP .px_nx
.ff_u:
    LD DE, 32
    PUSH HL
    OR A
    SBC HL, DE
    LD A, (HL)
    OR A
    JR NZ, .ff_nu
    LD (HL), 10 | $80
    POP HL
    LD (HL), 0
    JP .px_nx
.ff_nu:
    POP HL
    JP .px_nx
.ff_d:
    LD DE, 32
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .ff_nd
    LD (HL), 10 | $80
    POP HL
    LD (HL), 0
    JP .px_nx
.ff_nd:
    POP HL

.px_nx:
    POP BC
    INC B
    LD A, B
    CP 31
    JP C, .px_lp
    DEC C
    LD A, C
    OR A
    JP NZ, .py_lp
    RET

KILL_ROCKFORD:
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
; FULL 32x22 SINGLE-SCREEN CAVE & HUD RENDERER
; ============================================================================
RENDER_D8_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 63
    LD (HL), 0
    LDIR

    ; Top 2-Row HUD
    LD HL, STR_DIA
    LD B, 1
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_DIA)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 2
    LD B, 1
    LD C, 1
    LD D, 0
    CALL PNT_STR
    LD A, '/'
    LD (RAM_PNT + 1*32 + 3), A
    LD A, (G_QUOTA)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 2
    LD B, 4
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_SCR
    LD B, 9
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

    LD HL, STR_TIM
    LD B, 16
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_TIME)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 1
    LD B, 16
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_CAV
    LD B, 22
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_CAVE)
    INC A
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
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

    ; Ultra-fast direct 704B loop: RAM_CAVE -> RAM_PNT + 64 (rows 2..23)!
    LD HL, RAM_CAVE
    LD DE, RAM_PNT + 64
    LD BC, 704
.rc_lp:
    LD A, (HL)
    AND $7F
    OR A
    JR Z, .rc_w
    CP 1
    JR Z, .rc_w
    CP 2
    JR Z, .rc_w
    CP 3
    JR Z, .rc_w
    CP 8
    LD A, 2                 ; EXIT_CLOSED looks like Titanium
    JR Z, .rc_w
    LD A, (HL)
    AND $7F
    CP 4
    LD A, 4
    JR Z, .rc_w
    LD A, (HL)
    AND $7F
    CP 5
    LD A, 4
    JR Z, .rc_w
    LD A, (HL)
    AND $7F
    CP 6
    JR Z, .rc_dia
    CP 7
    JR Z, .rc_dia
    CP 9
    JR Z, .rc_ex
    LD A, 8                 ; FIREFLY
    JR .rc_w
.rc_dia:
    LD A, (V_FRAME)
    AND 16
    LD A, 5
    JR Z, .rc_w
    LD A, 6
    JR .rc_w
.rc_ex:
    LD A, (V_FRAME)
    AND 16
    LD A, 7
    JR Z, .rc_w
    LD A, 2
.rc_w:
    LD (DE), A
    INC HL
    INC DE
    DEC BC
    LD A, B
    OR C
    JR NZ, .rc_lp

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
    LD B, 8
    LD C, 10
    LD D, 0
    CALL PNT_STR
    LD HL, STR_START
    LD B, 8
    LD C, 12
    LD D, 96
    CALL PNT_STR
    RET
.bm_c:
    LD HL, STR_CLEAR
    LD B, 10
    LD C, 11
    LD D, 0
    CALL PNT_STR
    RET
.bm_o:
    LD HL, STR_OVER
    LD B, 11
    LD C, 10
    LD D, 0
    CALL PNT_STR
    LD HL, STR_RETRY
    LD B, 9
    LD C, 12
    LD D, 96
    CALL PNT_STR
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    LD A, (PL_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 15               ; 16 - 1
    OUT (VDP_DATA), A
    LD A, (PL_X)
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    LD A, (G_MODE)
    CP 2
    JR Z, .se
    LD A, (PL_ANIM)
    AND 1
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A
    JR .sd
.se:
    LD A, 2
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 4
    LD A, 8
    JR Z, .sc
    LD A, 11
.sc:
    OUT (VDP_DATA), A
.sd:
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
    CP 4
    LD A, 18
    JR Z, .st
    CP 5
    LD A, 22
    JR Z, .st
    LD A, 6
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
    JR Z, .s_dia
    CP 3
    JR Z, .s_rok
    CP 4
    JR Z, .s_fan
    CP 5
    JR Z, .s_die
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 14
    CALL PSG_OUT
    LD A, 8
    LD E, 8
    CALL PSG_OUT
    RET
.s_dia:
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
.s_rok:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 28
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_fan:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $1A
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
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 30
    CALL PSG_OUT
    LD A, C
    SRL A
    LD E, A
    LD A, 8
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

STR_DIA:        DB "DIA", 0
STR_SCR:        DB "SCORE", 0
STR_TIM:        DB "TIME", 0
STR_CAV:        DB "CAV", 0
STR_MAN:        DB "MAN", 0
STR_TITLE:      DB "BOULDER DASH 8X8", 0
STR_START:      DB "[SPACE] TO DIG!!", 0
STR_CLEAR:      DB "CAVE CLEAR!!", 0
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
    INCBIN "build/wave1_8x8_assets/bld8_pgt.bin"
DATA_PCT:
    INCBIN "build/wave1_8x8_assets/bld8_pct.bin"
DATA_SGT:
    INCBIN "build/wave1_8x8_assets/bld8_sgt.bin"
DATA_CAVES:
    INCBIN "build/wave1_8x8_assets/bld8_caves.bin"
