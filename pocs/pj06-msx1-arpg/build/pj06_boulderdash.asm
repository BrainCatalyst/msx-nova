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
RAM_CAVE    EQU $C300       ; 384B (24 cols x 16 rows)
; Cell IDs (bit 7 = UPDATED flag during physics tick):
;   0=EMPTY, 1=DIRT, 2=TITANIUM, 3=BRICK_WALL, 4=BOULDER, 5=BOULDER_FALL,
;   6=DIAMOND, 7=DIAMOND_FALL, 8=EXIT_CLOSED, 9=EXIT_OPEN, 10=FIREFLY

V_FRAME     EQU $C500
G_MODE      EQU $C502       ; 0=TITLE, 1=PLAY, 2=DEAD_WAIT, 3=CAVE_CLR, 4=GAMEOVER
G_CAVE      EQU $C503       ; 0..2
G_LIVES     EQU $C504
G_SCORE     EQU $C506       ; 2B
G_DIA       EQU $C508       ; diamonds collected
G_QUOTA     EQU $C509       ; diamonds required to unlock exit
G_TIME      EQU $C50A       ; remaining seconds (0..255)
SEC_CNT     EQU $C50B       ; 60-frame 1-second divider
TICK_CNT    EQU $C50C       ; 8-frame physics & step cadence
WAIT_TMR    EQU $C50D
EXIT_OPEN   EQU $C50E       ; 1 once quota met!

PL_X        EQU $C510       ; 1..22
PL_Y        EQU $C511       ; 1..14
PL_ANIM     EQU $C512
CAM_X       EQU $C513       ; 0..8
CAM_Y       EQU $C514       ; 0..5

G_DIRTY     EQU $C518
SFX_TMR     EQU $C519
SFX_TYPE    EQU $C51A

K_L         EQU $C520
K_R         EQU $C521
K_U         EQU $C522
K_D         EQU $C523
K_A         EQU $C524       ; SPACE / Z (Start, or hold + Dir = Snap-Dig!)
K_ESC       EQU $C525
OLD_A       EQU $C526
OLD_ESC     EQU $C527
TMP_0       EQU $C530
TMP_1       EQU $C531
TMP_2       EQU $C532
TMP_3       EQU $C533
NUM_STR     EQU $C540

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
    LD BC, 96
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
    ; Shimmer sparkling diamonds every 12 frames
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
    CALL RENDER_BLD_PNT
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
    ; Cave stride = 388 bytes (4B header + 384B grid)
    LD HL, DATA_CAVES
    OR A
    JR Z, .lc_cp
    LD B, A
    LD DE, 388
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
    LD BC, 384
    LDIR
    XOR A
    LD (G_DIA), A
    LD (EXIT_OPEN), A
    LD (TICK_CNT), A
    LD A, 60
    LD (SEC_CNT), A
    CALL UPDATE_CAMERA
    LD A, 1
    LD (G_DIRTY), A
    RET

UPDATE_CAMERA:
    ; CAM_X = clamp(PL_X - 7, 0, 8)
    LD A, (PL_X)
    SUB 7
    JR NC, .cx1
    XOR A
.cx1:
    CP 9
    JR C, .cx2
    LD A, 8
.cx2:
    LD (CAM_X), A
    ; CAM_Y = clamp(PL_Y - 5, 0, 5)
    LD A, (PL_Y)
    SUB 5
    JR NC, .cy1
    XOR A
.cy1:
    CP 6
    JR C, .cy2
    LD A, 5
.cy2:
    LD (CAM_Y), A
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

; ============================================================================
; CAVE CELL POINTER: (B=x 0..23, C=y 0..15) -> HL=RAM_CAVE + y*24 + x, A=(HL)
; ============================================================================
CAVE_PTR_BC:
    LD L, C
    LD H, 0
    ADD HL, HL              ; *2
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    LD D, H
    LD E, L
    ADD HL, HL              ; *16
    ADD HL, DE              ; *24
    LD E, B
    LD D, 0
    ADD HL, DE
    LD DE, RAM_CAVE
    ADD HL, DE
    LD A, (HL)
    RET

; ============================================================================
; MAIN PLAY LOOP (8-FRAME CADENCE: ROCKFORD ACTION + GRAVITY/ROLL PHYSICS!)
; ============================================================================
PLAY_UPDATE:
    ; 1-second timer countdown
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
    CP 8
    RET C
    LD (HL), 0

    CALL STEP_ROCKFORD
    LD A, (G_MODE)
    CP 1
    RET NZ
    CALL STEP_PHYSICS
    CALL UPDATE_CAMERA
    LD A, 1
    LD (G_DIRTY), A
    RET

STEP_ROCKFORD:
    ; Determine desired delta (TMP_0=dx, TMP_1=dy)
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
    LD B, A                 ; target nx
    LD A, (PL_Y)
    LD C, A
    LD A, (TMP_1)
    ADD A, C
    LD C, A                 ; target ny
    PUSH BC
    CALL CAVE_PTR_BC        ; A = target cell, HL = ptr
    POP BC
    AND $7F
    OR A                    ; 0 = EMPTY
    JP Z, .mv_ok
    CP 1                    ; 1 = DIRT (dig!)
    JR Z, .mv_dirt
    CP 6                    ; 6 = DIAMOND (collect!)
    JR Z, .mv_dia
    CP 4                    ; 4 = BOULDER (push left/right!)
    JP Z, .mv_push
    CP 9                    ; 9 = EXIT_OPEN (cave clear!)
    JP Z, .mv_exit
    CP 10                   ; 10 = FIREFLY (touch = death!)
    JP Z, KILL_ROCKFORD
    RET                     ; Titanium/Wall/ClosedExit/Falling -> blocked

.mv_dirt:
    LD (HL), 0
    LD A, 1                 ; Dig crunch SFX
    CALL PLAY_SFX
    LD A, (K_A)             ; Hold SPACE/Z = Snap-Dig in place!
    OR A
    RET NZ
    JP .mv_ok

.mv_dia:
    LD (HL), 0
    LD DE, 50
    CALL ADD_SCORE_DE
    LD A, 2                 ; Crystal chime SFX!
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
    ; Convert EXIT_CLOSED (8) -> EXIT_OPEN (9) in RAM_CAVE!
    PUSH BC
    LD HL, RAM_CAVE
    LD BC, 384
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
    LD A, 4                 ; Exit unlocked fanfare!
    CALL PLAY_SFX
.md_sn:
    LD A, (K_A)             ; Snap-grab diamond without stepping in!
    OR A
    RET NZ
    JP .mv_ok

.mv_push:
    ; Only push horizontally (TMP_1 == 0)!
    LD A, (TMP_1)
    OR A
    RET NZ
    LD A, (TMP_0)
    ADD A, B                ; beyond_x = nx + dx
    LD D, B                 ; save nx
    LD B, A
    PUSH HL                 ; save boulder ptr
    PUSH DE                 ; save D=nx
    CALL CAVE_PTR_BC        ; check beyond cell
    POP DE
    POP IX                  ; IX = original boulder ptr
    OR A
    RET NZ                  ; Beyond cell not empty -> cannot push!
    LD (HL), 4              ; Move boulder to beyond cell!
    LD (IX+0), 0
    LD B, D                 ; restore nx for player step
    LD A, 3                 ; Heavy rock push thud!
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
; AUTHENTIC BOTTOM-UP BOULDER DASH GRAVITY, ROUND-ROLL & FIREFLY BLAST PHYSICS!
; ============================================================================
STEP_PHYSICS:
    ; 1) Clear UPDATED bit ($80) across all 384 cells
    LD HL, RAM_CAVE
    LD BC, 384
.sp_clr:
    LD A, (HL)
    AND $7F
    LD (HL), A
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .sp_clr

    ; 2) Scan bottom-to-top: y = 14 down to 1, x = 1..22
    LD C, 14
.py_lp:
    LD B, 1
.px_lp:
    PUSH BC
    CALL CAVE_PTR_BC        ; A = cell, HL = ptr
    BIT 7, A
    JP NZ, .px_nx           ; Already moved this tick!
    CP 4                    ; BOULDER (stationary)
    JR Z, .do_stat
    CP 6                    ; DIAMOND (stationary)
    JR Z, .do_stat
    CP 5                    ; BOULDER_FALL
    JP Z, .do_fall
    CP 7                    ; DIAMOND_FALL
    JP Z, .do_fall
    CP 10                   ; FIREFLY
    JP Z, .do_ff
    JP .px_nx

; --- STATIONARY BOULDER (4) OR DIAMOND (6) ---
.do_stat:
    LD (TMP_2), A           ; 4 or 6
    ; Check directly below: (B, C+1)
    LD DE, 24
    PUSH HL
    ADD HL, DE              ; HL_below
    LD A, (HL)
    AND $7F
    OR A
    JR NZ, .ds_roll
    ; Below is EMPTY! Check Rockford is NOT at (B, C+1)!
    LD A, (PL_X)
    CP B
    JR NZ, .ds_drop
    LD A, (PL_Y)
    DEC A
    CP C
    JR Z, .ds_no_drop       ; Rockford supports stationary rock right below it!
.ds_drop:
    ; Start falling!
    LD A, (TMP_2)
    INC A                   ; 4->5 (BOULDER_FALL), 6->7 (DIAMOND_FALL)
    OR $80
    LD (HL), A
    POP HL
    LD (HL), 0
    JP .px_nx
.ds_no_drop:
    POP HL
    JP .px_nx

.ds_roll:
    ; Authentic Boulder Dash Round-Roll! If below is rounded (3=WALL, 4=BOULDER, 6=DIAMOND):
    CP 3
    JR Z, .ds_try_l
    CP 4
    JR Z, .ds_try_l
    CP 6
    JR Z, .ds_try_l
    POP HL
    JP .px_nx

.ds_try_l:
    POP HL                  ; restore HL = (B, C)
    ; Roll Left if (B-1, C)==0 AND (B-1, C+1)==0 AND neither is Rockford!
    DEC HL
    LD A, (HL)
    INC HL
    OR A
    JR NZ, .ds_try_r
    LD DE, 23               ; (B-1, C+1) = HL + 23
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JR NZ, .ds_try_r
    ; Ensure Rockford not at (B-1, C) or (B-1, C+1)
    LD A, (PL_X)
    INC A
    CP B
    JR NZ, .ds_do_l
    LD A, (PL_Y)
    CP C
    JR Z, .ds_try_r
    DEC A
    CP C
    JR Z, .ds_try_r
.ds_do_l:
    LD (HL), 0
    DEC HL
    LD A, (TMP_2)
    INC A                   ; Falling as it rolls!
    OR $80
    LD (HL), A
    LD A, 3
    CALL PLAY_SFX
    JP .px_nx

.ds_try_r:
    ; Roll Right if (B+1, C)==0 AND (B+1, C+1)==0 AND neither is Rockford!
    INC HL
    LD A, (HL)
    DEC HL
    OR A
    JP NZ, .px_nx
    LD DE, 25               ; (B+1, C+1) = HL + 25
    PUSH HL
    ADD HL, DE
    LD A, (HL)
    POP HL
    OR A
    JP NZ, .px_nx
    LD A, (PL_X)
    DEC A
    CP B
    JR NZ, .ds_do_r
    LD A, (PL_Y)
    CP C
    JP Z, .px_nx
    DEC A
    CP C
    JP Z, .px_nx
.ds_do_r:
    LD (HL), 0
    INC HL
    LD A, (TMP_2)
    INC A
    OR $80
    LD (HL), A
    LD A, 3
    CALL PLAY_SFX
    JP .px_nx

; --- FALLING BOULDER (5) OR DIAMOND (7) ---
.do_fall:
    LD (TMP_2), A           ; 5 or 7
    ; Did it land directly on Rockford at (B, C+1)?
    LD A, (PL_X)
    CP B
    JR NZ, .df_chk
    LD A, (PL_Y)
    DEC A
    CP C
    JR NZ, .df_chk
    ; CRUSH ROCKFORD!!
    POP BC
    JP KILL_ROCKFORD

.df_chk:
    LD DE, 24
    PUSH HL
    ADD HL, DE              ; HL_below
    LD A, (HL)
    AND $7F
    OR A
    JR Z, .df_cont          ; Keep falling!
    CP 10                   ; HIT FIREFLY -> 3x3 = 9 DIAMOND EXPLOSION!!
    JR Z, .df_boom
    ; Landed on solid surface -> revert to stationary (5->4, 7->6) with thud SFX!
    POP HL
    LD A, (TMP_2)
    DEC A
    LD (HL), A
    LD A, 3
    CALL PLAY_SFX
    JP .px_nx

.df_cont:
    LD A, (TMP_2)
    OR $80
    LD (HL), A
    POP HL
    LD (HL), 0
    JP .px_nx

.df_boom:
    POP HL                  ; clear falling boulder above firefly
    LD (HL), 0
    ; Turn 3x3 around (B, C+1) into sparkling DIAMONDS (6) except Titanium (2)!
    INC C
    LD A, C
    DEC A                   ; start_y = cy - 1
    LD (TMP_3), A
    LD D, 3
.db_y:
    PUSH DE
    LD A, B
    DEC A                   ; start_x = cx - 1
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
    CP 2                    ; Never destroy Titanium border
    JR Z, .db_sk
    CP 8
    JR Z, .db_sk
    CP 9
    JR Z, .db_sk
    LD (HL), 6 | $80        ; Sparkling DIAMOND!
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
    LD A, 4                 ; Big diamond blast fanfare!
    CALL PLAY_SFX
    JP .px_nx

; --- FIREFLY PATROLLER (10) ---
.do_ff:
    ; Simple clockwise patrol inside open chamber (checks if Rockford adjacent -> kill!)
    LD A, (V_FRAME)
    AND 16
    JR Z, .ff_r
    ; Try Left, else Up, else Right, else Down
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
    LD DE, 24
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
    LD DE, 24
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
    CP 23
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
; 16x11 VIEWPORT CAMERA & TOP HUD RENDERER
; ============================================================================
RENDER_BLD_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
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

    ; Stamp visible 16x11 window starting at (CAM_X, CAM_Y)
    LD C, 0                 ; vy = 0..10
.ry:
    LD B, 0                 ; vx = 0..15
.rx:
    PUSH BC
    LD A, (CAM_X)
    ADD A, B
    LD B, A
    LD A, (CAM_Y)
    ADD A, C
    LD C, A
    CALL CAVE_PTR_BC
    POP BC
    AND $7F
    OR A
    LD D, 192               ; 0=EMPTY
    JR Z, .st4
    CP 1
    LD D, 196               ; 1=DIRT
    JR Z, .st4
    CP 2
    LD D, 200               ; 2=TITANIUM
    JR Z, .st4
    CP 8
    LD D, 200               ; 8=EXIT_CLOSED (disguised as Titanium!)
    JR Z, .st4
    CP 3
    LD D, 204               ; 3=BRICK WALL
    JR Z, .st4
    CP 4
    LD D, 208               ; 4=BOULDER
    JR Z, .st4
    CP 5
    LD D, 208               ; 5=BOULDER_FALL
    JR Z, .st4
    CP 6
    JR Z, .st_dia
    CP 7
    JR Z, .st_dia
    CP 9
    JR Z, .st_ex
    LD D, 224               ; 10=FIREFLY
    JR .st4
.st_dia:
    LD A, (V_FRAME)
    AND 16
    LD D, 212
    JR Z, .st4
    LD D, 216               ; Shimmer!
    JR .st4
.st_ex:
    LD A, (V_FRAME)
    AND 16
    LD D, 220               ; Flashing Open Exit Portal!
    JR Z, .st4
    LD D, 200
.st4:
    PUSH BC
    LD A, C
    ADD A, A
    ADD A, 2
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, B
    ADD A, A
    LD E, A
    LD A, D
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    INC A
    LD DE, 31
    ADD HL, DE
    LD (HL), A
    INC A
    INC HL
    LD (HL), A
    POP BC

    INC B
    LD A, B
    CP 16
    JP C, .rx
    INC C
    LD A, C
    CP 11
    JP C, .ry

    ; Mode Banners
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
    LD B, 10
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
    ; Rockford Sprite at screen ((PL_X - CAM_X)*16, 16 + (PL_Y - CAM_Y)*16)
    LD A, (CAM_Y)
    LD B, A
    LD A, (PL_Y)
    SUB B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 15               ; 16 - 1
    OUT (VDP_DATA), A

    LD A, (CAM_X)
    LD B, A
    LD A, (PL_X)
    SUB B
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A

    LD A, (G_MODE)
    CP 2
    JR Z, .sp_ex
    LD A, (PL_ANIM)
    AND 1
    ADD A, A
    ADD A, A                ; 0 or 4
    OUT (VDP_DATA), A
    LD A, 15                ; Crisp White Rockford!
    OUT (VDP_DATA), A
    JR .sp_end
.sp_ex:
    LD A, 8                 ; Explosion burst!
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 4
    LD A, 8
    JR Z, .sp_c
    LD A, 11
.sp_c:
    OUT (VDP_DATA), A
.sp_end:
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
    JR Z, .s_dia            ; Sparkling diamond chime
    CP 3
    JR Z, .s_rok            ; Heavy boulder thud
    CP 4
    JR Z, .s_fan
    CP 5
    JR Z, .s_die
    ; Dig soft soil crunch (short noise!)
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
STR_TITLE:      DB "BOULDER DASH", 0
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
    INCBIN "build/wave1_assets/bld_pgt.bin"
DATA_PCT:
    INCBIN "build/wave1_assets/bld_pct.bin"
DATA_SGT:
    INCBIN "build/wave1_assets/bld_sgt.bin"
DATA_CAVES:
    INCBIN "build/wave1_assets/bld_caves.bin"
