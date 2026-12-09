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
M_STATE     EQU $C502       ; 0=P1_PICK1, 1=P1_PICK2, 2=CHECK_WAIT, 3=CPU_P1, 4=CPU_P2, 5=GAME_OVER
TURN_WHO    EQU $C503       ; 0=YOU, 1=CPU
CUR_X       EQU $C504       ; 0..5
CUR_Y       EQU $C505       ; 0..3
FLIP1       EQU $C506       ; 0..23 ($FF=none)
FLIP2       EQU $C507       ; 0..23 ($FF=none)
PAUSE_TMR   EQU $C508
P1_PAIRS    EQU $C509       ; 0..12
CPU_PAIRS   EQU $C50A       ; 0..12
PAIRS_LEFT  EQU $C50B       ; 12..0
CPU_TGT     EQU $C50C       ; $FF or known 2nd card index
TMP_A       EQU $C50D
TMP_B       EQU $C50E
TMP_C       EQU $C50F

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

CARD_VAL    EQU $C540       ; 24B (pair IDs 0..11 x 2)
CARD_ST     EQU $C560       ; 24B (0=Down, 1=FaceUp, 2=Matched/Cleared)
CPU_MEM     EQU $C580       ; 24B ($FF=Unseen, 0..11=Known pair ID!)
LINE_STR    EQU $C5B0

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
    LD A, $49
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
    CALL MEM_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    ; Fill CARD_VAL with 0,0,1,1,...,11,11
    LD HL, CARD_VAL
    LD B, 12
    XOR A
.ig_p:
    LD (HL), A
    INC HL
    LD (HL), A
    INC HL
    INC A
    DJNZ .ig_p

    ; Fisher-Yates shuffle 24 cards!
    LD B, 23
.ig_sh:
    PUSH BC
    CALL NEXT_RNG
.ig_m:
    CP 24
    JR C, .ig_mo
    SUB 24
    JR .ig_m
.ig_mo:
    POP BC
    LD E, A
    LD D, 0
    LD HL, CARD_VAL
    ADD HL, DE              ; HL = &CARD_VAL[j]
    LD E, B
    LD D, 0
    PUSH HL
    LD HL, CARD_VAL
    ADD HL, DE              ; HL = &CARD_VAL[i]
    POP DE                  ; DE = &CARD_VAL[j]
    LD A, (HL)
    LD C, A
    LD A, (DE)
    LD (HL), A
    LD A, C
    LD (DE), A
    DJNZ .ig_sh

    ; Clear CARD_ST = 0, CPU_MEM = $FF
    LD HL, CARD_ST
    LD DE, CARD_ST + 1
    LD BC, 23
    LD (HL), 0
    LDIR
    LD HL, CPU_MEM
    LD DE, CPU_MEM + 1
    LD BC, 23
    LD (HL), $FF
    LDIR

    XOR A
    LD (M_STATE), A
    LD (TURN_WHO), A
    LD (CUR_X), A
    LD (CUR_Y), A
    LD (P1_PAIRS), A
    LD (CPU_PAIRS), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD A, 12
    LD (PAIRS_LEFT), A
    LD A, $FF
    LD (FLIP1), A
    LD (FLIP2), A
    LD (CPU_TGT), A

    CALL RENDER_BOARD
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

; Render entire 32x16 emerald felt + 6x4 (24) cards into RAM_PNT!
RENDER_BOARD:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 511
    LD (HL), 0
    LDIR

    XOR A
    LD (TMP_A), A           ; card index 0..23
    LD B, 4                 ; 4 rows (r = 0..3)
    LD C, 1                 ; tile Y = 1, 5, 9, 13
.rb_row:
    PUSH BC
    LD B, 6                 ; 6 cols (c = 0..5)
    LD E, 5                 ; tile X = 5, 9, 13, 17, 21, 25
.rb_col:
    PUSH BC
    PUSH DE
    LD A, (TMP_A)
    CALL DRAW_ONE_CARD      ; draws card A at tile (E=X, C=Y)
    LD HL, TMP_A
    INC (HL)
    POP DE
    LD A, E
    ADD A, 4
    LD E, A
    POP BC
    DJNZ .rb_col
    POP BC
    LD A, C
    ADD A, 4
    LD C, A
    DJNZ .rb_row

    LD A, 1
    LD (BG_READY), A
    RET

; Draw card index A at tile (E=col, C=row) in RAM_PNT!
DRAW_ONE_CARD:
    PUSH AF
    PUSH DE
    ; Compute RAM_PNT + C*32 + E -> IX
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    PUSH HL
    POP IX                  ; IX = top-left tile in RAM_PNT!
    POP DE
    POP AF

    ; Check CARD_ST[A]
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD B, (HL)              ; 0=Down, 1=FaceUp, 2=Cleared
    LD A, B
    OR A
    JR Z, .dc_down
    CP 2
    JR Z, .dc_clr
    ; Face-Up: get pair ID from CARD_VAL[E] -> tile 4..15!
    LD HL, CARD_VAL
    ADD HL, DE
    LD A, (HL)
    ADD A, 4
    LD (IX+0), A            ; top-left = Icon!
    LD (IX+1), 3            ; top-right = White Card Frame
    LD (IX+32), 3           ; bot-left = White Card Frame
    LD (IX+33), A           ; bot-right = Matching Icon!
    RET
.dc_down:
    LD A, 1
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+32), A
    LD (IX+33), A
    RET
.dc_clr:
    LD A, 2
    LD (IX+0), A
    LD (IX+1), A
    LD (IX+32), A
    LD (IX+33), A
    RET

MEM_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .mu_st
    JP INIT_GAME
.mu_st:
    LD A, (M_STATE)
    CP 2
    JP Z, .st_wait
    CP 3
    JP Z, .st_cpu1
    CP 4
    JP Z, .st_cpu2
    CP 5
    RET Z                   ; GAME OVER!

    ; Player states 0 (P1_PICK1) and 1 (P1_PICK2): handle 4-way cursor + [Z] flip!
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
    CP 3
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
    ; Compute index = CUR_Y * 6 + CUR_X
    LD A, (CUR_Y)
    ADD A, A                ; *2
    LD B, A
    ADD A, A                ; *4
    ADD A, B                ; *6
    LD HL, CUR_X
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD A, (HL)
    OR A
    RET NZ                  ; Must be face-down (0)!
    ; Flip card E face-up & teach CPU_MEM!
    LD (HL), 1
    LD HL, CARD_VAL
    ADD HL, DE
    LD C, (HL)
    LD HL, CPU_MEM
    ADD HL, DE
    LD (HL), C

    LD A, (M_STATE)
    OR A
    JR NZ, .p1_second
    LD A, E
    LD (FLIP1), A
    LD A, 1
    LD (M_STATE), A
    LD A, 1                 ; "NOW PICK A SECOND CARD TO FIND ITS PAIR!"
    CALL SET_MSG_A
    LD A, 2
    CALL PLAY_SFX
    JP RENDER_BOARD

.p1_second:
    LD A, E
    LD (FLIP2), A
    LD A, 2
    LD (M_STATE), A
    LD A, 34
    LD (PAUSE_TMR), A
    LD A, 2
    CALL PLAY_SFX
    JP RENDER_BOARD

.st_wait:
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    ; Compare CARD_VAL[FLIP1] vs CARD_VAL[FLIP2]!
    LD A, (FLIP1)
    LD E, A
    LD D, 0
    LD HL, CARD_VAL
    ADD HL, DE
    LD B, (HL)
    LD A, (FLIP2)
    LD E, A
    LD HL, CARD_VAL
    ADD HL, DE
    LD A, (HL)
    CP B
    JR Z, .is_match

    ; MISMATCH -> flip both back down & switch turn!
    LD A, (FLIP1)
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD (HL), 0
    LD A, (FLIP2)
    LD E, A
    LD HL, CARD_ST
    ADD HL, DE
    LD (HL), 0
    LD A, (TURN_WHO)
    XOR 1
    LD (TURN_WHO), A
    LD HL, HUD_DIRTY
    SET 1, (HL)
    OR A
    JR NZ, .to_cpu
    XOR A
    LD (M_STATE), A
    LD A, 0                 ; "YOUR TURN!! PICK TWO CARDS TO MATCH A PAIR!"
    CALL SET_MSG_A
    JP RENDER_BOARD
.to_cpu:
    LD A, 3
    LD (M_STATE), A
    LD A, 22
    LD (PAUSE_TMR), A
    LD A, 3                 ; "NO MATCH! CPU STUDYING THE TABLE..."
    CALL SET_MSG_A
    JP RENDER_BOARD

.is_match:
    ; MATCH!! Clear both cards (STATE = 2) & award pair + EXTRA TURN!
    LD A, (FLIP1)
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD (HL), 2
    LD A, (FLIP2)
    LD E, A
    LD HL, CARD_ST
    ADD HL, DE
    LD (HL), 2
    LD A, 4
    CALL PLAY_SFX
    LD A, (TURN_WHO)
    OR A
    JR NZ, .cm_add
    LD HL, P1_PAIRS
    INC (HL)
    JR .cm_chk
.cm_add:
    LD HL, CPU_PAIRS
    INC (HL)
.cm_chk:
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    LD HL, PAIRS_LEFT
    DEC (HL)
    JR Z, .game_done
    LD A, (TURN_WHO)
    OR A
    JR NZ, .cpu_extra
    XOR A
    LD (M_STATE), A
    LD A, 2                 ; "PAIR MATCHED!! YOU EARN AN EXTRA TURN!!"
    CALL SET_MSG_A
    JP RENDER_BOARD
.cpu_extra:
    LD A, 3
    LD (M_STATE), A
    LD A, 22
    LD (PAUSE_TMR), A
    LD A, 4                 ; "CPU MATCHED A PAIR!! CPU GOES AGAIN!"
    CALL SET_MSG_A
    JP RENDER_BOARD

.game_done:
    LD A, 5
    LD (M_STATE), A
    LD A, (P1_PAIRS)
    LD HL, CPU_PAIRS
    CP (HL)
    JR C, .cpu_won
    LD A, 5                 ; "ALL 12 PAIRS CLEARED!! YOU WIN MEMORY MATCH 86! [R]"
    CALL SET_MSG_A
    JP RENDER_BOARD
.cpu_won:
    LD A, 6                 ; "ALL 12 PAIRS CLEARED!! CPU WINS! PRESS [R] REPLAY!"
    CALL SET_MSG_A
    JP RENDER_BOARD

; --- Memory-Tracking CPU Turn! ---
.st_cpu1:
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    LD A, $FF
    LD (CPU_TGT), A
    ; Scan CPU_MEM for any known unmatched pair (i < j)!
    XOR A
    LD (TMP_A), A           ; i = 0..22
.cp_i:
    LD A, (TMP_A)
    CP 23
    JR NC, .cp_rand1
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .cp_ni
    LD HL, CPU_MEM
    ADD HL, DE
    LD A, (HL)
    CP $FF
    JR Z, .cp_ni
    LD (TMP_C), A           ; val = CPU_MEM[i]
    LD A, (TMP_A)
    INC A
    LD (TMP_B), A           ; j = i+1..23
.cp_j:
    LD A, (TMP_B)
    CP 24
    JR NC, .cp_ni
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .cp_nj
    LD HL, CPU_MEM
    ADD HL, DE
    LD A, (HL)
    LD HL, TMP_C
    CP (HL)
    JR NZ, .cp_nj
    ; FOUND KNOWN PAIR (TMP_A, TMP_B)!!
    LD A, (TMP_B)
    LD (CPU_TGT), A
    LD A, (TMP_A)
    JR .cp_do1
.cp_nj:
    LD HL, TMP_B
    INC (HL)
    JR .cp_j
.cp_ni:
    LD HL, TMP_A
    INC (HL)
    JR .cp_i

.cp_rand1:
    CALL PICK_RAND_DOWN
.cp_do1:
    LD (FLIP1), A
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD (HL), 1
    LD HL, CARD_VAL
    ADD HL, DE
    LD C, (HL)
    LD HL, CPU_MEM
    ADD HL, DE
    LD (HL), C
    LD A, 4
    LD (M_STATE), A
    LD A, 20
    LD (PAUSE_TMR), A
    LD A, 2
    CALL PLAY_SFX
    JP RENDER_BOARD

.st_cpu2:
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    LD A, (CPU_TGT)
    CP $FF
    JR NZ, .cp_do2
    ; Check if CPU already remembers the mate of FLIP1!
    LD A, (FLIP1)
    LD E, A
    LD D, 0
    LD HL, CARD_VAL
    ADD HL, DE
    LD A, (HL)
    LD (TMP_C), A
    XOR A
    LD (TMP_B), A
.cm2_l:
    LD A, (TMP_B)
    CP 24
    JR NC, .cp_rand2
    LD HL, FLIP1
    CP (HL)
    JR Z, .cm2_n
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, .cm2_n
    LD HL, CPU_MEM
    ADD HL, DE
    LD A, (HL)
    LD HL, TMP_C
    CP (HL)
    JR NZ, .cm2_n
    LD A, (TMP_B)
    JR .cp_do2
.cm2_n:
    LD HL, TMP_B
    INC (HL)
    JR .cm2_l
.cp_rand2:
    CALL PICK_RAND_DOWN
.cp_do2:
    LD (FLIP2), A
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD (HL), 1
    LD HL, CARD_VAL
    ADD HL, DE
    LD C, (HL)
    LD HL, CPU_MEM
    ADD HL, DE
    LD (HL), C
    LD A, 2
    LD (M_STATE), A
    LD A, 34
    LD (PAUSE_TMR), A
    LD A, 2
    CALL PLAY_SFX
    JP RENDER_BOARD

; Pick a random face-down card (CARD_ST[idx] == 0), starting at RNG % 24 and wrapping!
PICK_RAND_DOWN:
    CALL NEXT_RNG
.pr_m:
    CP 24
    JR C, .pr_ok
    SUB 24
    JR .pr_m
.pr_ok:
    LD B, 24
.pr_lp:
    LD E, A
    LD D, 0
    LD HL, CARD_ST
    ADD HL, DE
    LD C, (HL)
    LD A, C
    OR A
    LD A, E
    RET Z
    INC A
    CP 24
    JR C, .pr_nx
    XOR A
.pr_nx:
    DJNZ .pr_lp
    XOR A
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    LD A, (M_STATE)
    CP 2
    JR NC, .cur_off
    ; Y = (1 + CUR_Y*4)*8 - 1, X = (5 + CUR_X*4)*8
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    INC A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    LD (IY+0), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, A
    ADD A, 5
    ADD A, A
    ADD A, A
    ADD A, A
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 11           ; Bright Yellow Selection Frame!
    LD (IY+4), $D0
    RET
.cur_off:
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
    JP NZ, MM_R17
    BIT 1, (HL)
    JP NZ, MM_R18
    BIT 2, (HL)
    JP NZ, MM_R20L
    BIT 3, (HL)
    JP NZ, MM_R20R
    RET
MM_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (P1_PAIRS)
    LD HL, LINE_STR + 4
    CALL FMT2_A_HL
    LD A, (CPU_PAIRS)
    LD HL, LINE_STR + 12
    CALL FMT2_A_HL
    LD A, (PAIRS_LEFT)
    LD HL, LINE_STR + 21
    CALL FMT2_A_HL
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
MM_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (TURN_WHO)
    OR A
    JR Z, .r18_g
    LD A, 'C'
    LD (LINE_STR + 5), A
    LD A, 'P'
    LD (LINE_STR + 6), A
    LD A, 'U'
    LD (LINE_STR + 7), A
.r18_g:
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
MM_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
MM_R20R:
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
NEXT_RNG:
    PUSH BC
    LD A, (RNG_SEED)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, 47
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

STR_R17_STATIC: DB "MEMORY  YOU:00  CPU:00  LEFT:12 PAIRS                   ", 0
STR_R18_STATIC: DB "STATUS: TURN:YOU  [MEMORY CPU ACTIVE]                   ", 0
TPL_R17_DYN:    DB "YOU:00  CPU:00  LEFT:12 PAIRS   ", 0
TPL_R18_DYN:    DB "TURN:YOU  [MEMORY CPU ACTIVE]   ", 0
STR_CTRL:       DB "ARROWS:CURSOR  [Z/SPACE]:FLIP CARD   [R]:NEW SHUFFLE    ", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6
M_0:            DB "YOUR TURN!! SELECT TWO CARDS TO FIND A MATCHING PAIR!   ", 0
M_1:            DB "CARD REVEALED!! NOW PICK A SECOND CARD TO MATCH IT!     ", 0
M_2:            DB "PAIR MATCHED!! GREAT MEMORY — YOU EARN AN EXTRA TURN!   ", 0
M_3:            DB "NO MATCH! CARDS FLIPPED BACK — CPU TAKES ITS TURN!      ", 0
M_4:            DB "CPU FOUND A MATCHING PAIR!! CPU TAKES AN EXTRA TURN!    ", 0
M_5:            DB "ALL 12 PAIRS CLEARED!! YOU WIN MEMORY MATCH 86! [R]     ", 0
M_6:            DB "ALL 12 PAIRS CLEARED!! CPU WINS! PRESS [R] TO REMATCH!  ", 0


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
DATA_PGT:       INCBIN "build/wave11_assets/mm_pgt.bin"
DATA_PCT:       INCBIN "build/wave11_assets/mm_pct.bin"
DATA_PGT2:      INCBIN "build/wave11_assets/mm_pgt2.bin"
DATA_PCT2:      INCBIN "build/wave11_assets/mm_pct2.bin"
DATA_SGT:       INCBIN "build/wave11_assets/mm_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
