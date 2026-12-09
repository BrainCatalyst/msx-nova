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
RAM_TERR    EQU $C300       ; 99B (11x9 terrain: 0=PLAIN,1=WOODS,2=MOUNT,3=RIVER,4=BRIDGE,5=TOWN,6=CASTLE)
RAM_OWN     EQU $C380       ; 99B (11x9 owner: 0=NEUTRAL, 1=BLUE, 2=RED)
RAM_REACH   EQU $C400       ; 99B (BFS remaining MOV+1; 0=unreachable, >=1=reachable!)
RAM_BFS_Q   EQU $C480       ; 128B BFS queue (cell indices 0..98)

; 12 Unit Slots (12 x 8B = 96B @ $C500..$C55F):
;   +0: active (0=dead, 1=alive)
;   +1: side   (1=BLUE, 2=RED)
;   +2: uclass (0=SPEAR, 1=HORSE, 2=ARCHR, 3=LORD)
;   +3: x      (0..10)
;   +4: y      (0..8)
;   +5: hp     (1..12)
;   +6: acted  (0=READY, 1=DONE)
;   +7: pad
UNIT_TBL    EQU $C500
MAX_UNITS   EQU 12

V_FRAME     EQU $C580
G_MODE      EQU $C582       ; 0=TITLE, 1=BROWSE, 2=MOVE_SEL, 3=RECRUIT, 4=AI_TURN, 5=WIN, 6=LOSE
G_TURN      EQU $C583       ; 1..99
BLUE_GOLD   EQU $C584       ; 2B
RED_GOLD    EQU $C586       ; 2B

CUR_X       EQU $C588       ; 0..10
CUR_Y       EQU $C589       ; 0..8
SEL_UID     EQU $C58A       ; selected unit index (0..11, $FF=none)
REC_IDX     EQU $C58B       ; recruit menu cursor (0=SPEAR, 1=HORSE, 2=ARCHR)

AI_UID      EQU $C58C       ; current Red unit index stepping during AI_TURN
AI_TMR      EQU $C58D       ; pacing timer between AI moves

HIT_TMR     EQU $C590       ; combat slash sprite timer
HIT_X       EQU $C591       ; cell x
HIT_Y       EQU $C592       ; cell y

LOG_LINE1   EQU $C5A0       ; 30B null-terminated log line 1
LOG_LINE2   EQU $C5C0       ; 30B null-terminated log line 2

G_DIRTY     EQU $C5E4
SFX_TMR     EQU $C5E5
SFX_TYPE    EQU $C5E6

K_L         EQU $C5F0
K_R         EQU $C5F1
K_U         EQU $C5F2
K_D         EQU $C5F3
K_A         EQU $C5F4       ; SPACE / Z (Confirm)
K_B         EQU $C5F5       ; X (Cancel)
K_E         EQU $C5F6       ; E (End Turn)
K_ESC       EQU $C5F7
OLD_L       EQU $C5F8
OLD_R       EQU $C5F9
OLD_U       EQU $C5FA
OLD_D       EQU $C5FB
OLD_A       EQU $C5FC
OLD_B       EQU $C5FD
OLD_E       EQU $C5FE
OLD_ESC     EQU $C5FF

TMP_0       EQU $C600
TMP_1       EQU $C601
TMP_2       EQU $C602
TMP_3       EQU $C603
TMP_4       EQU $C604
TMP_5       EQU $C605
Q_HEAD      EQU $C608
Q_TAIL      EQU $C609
NUM_STR     EQU $C610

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
    LD BC, $90
    LD (HL), 0
    LDIR
    CALL ENTER_TITLE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)
    LD A, (HIT_TMR)
    OR A
    JR Z, .no_ht
    DEC A
    LD (HIT_TMR), A
.no_ht:
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_TAC_PNT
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
    JR Z, .mb
    CP 2
    JR Z, .mm
    CP 3
    JR Z, .mr
    CP 4
    JR Z, .ma
    CALL END_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.mb:
    CALL BROWSE_UPDATE
    JR .sn
.mm:
    CALL MOVE_SEL_UPDATE
    JR .sn
.mr:
    CALL RECRUIT_UPDATE
    JR .sn
.ma:
    CALL AI_TURN_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

ENTER_TITLE:
    CALL INIT_BATTLE
    XOR A
    LD (G_MODE), A
    LD HL, STR_L_TTL1
    CALL SET_LOG1
    LD HL, STR_L_TTL2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

START_BATTLE:
    CALL INIT_BATTLE
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_B1
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

INIT_BATTLE:
    LD HL, DATA_MAP
    LD DE, RAM_TERR
    LD BC, 99
    LDIR
    LD HL, DATA_MAP + 99
    LD DE, RAM_OWN
    LD BC, 99
    LDIR
    LD HL, UNIT_INIT_TBL
    LD DE, UNIT_TBL
    LD BC, 96
    LDIR
    CALL CLEAR_REACH
    LD A, 1
    LD (G_TURN), A
    LD HL, 250
    LD (BLUE_GOLD), HL
    LD HL, 250
    LD (RED_GOLD), HL
    LD A, 2
    LD (CUR_X), A
    LD A, 4
    LD (CUR_Y), A
    LD A, $FF
    LD (SEL_UID), A
    XOR A
    LD (HIT_TMR), A
    RET

CLEAR_REACH:
    LD HL, RAM_REACH
    LD DE, RAM_REACH + 1
    LD BC, 98
    LD (HL), 0
    LDIR
    RET

SET_LOG1:
    LD DE, LOG_LINE1
    JR COPY_STR_DE
SET_LOG2:
    LD DE, LOG_LINE2
COPY_STR_DE:
    LD B, 28
.cs_lp:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DJNZ .cs_lp
    XOR A
    LD (DE), A
    RET

TITLE_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_BATTLE
    RET

END_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_BATTLE
    RET

; Move cursor with edge-triggered arrows. Returns A=1 if moved.
MOVE_CURSOR:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .mc_r
    LD A, (CUR_X)
    OR A
    RET Z
    DEC A
    LD (CUR_X), A
    JR .mc_mv
.mc_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .mc_u
    LD A, (CUR_X)
    CP 10
    RET NC
    INC A
    LD (CUR_X), A
    JR .mc_mv
.mc_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .mc_d
    LD A, (CUR_Y)
    OR A
    RET Z
    DEC A
    LD (CUR_Y), A
    JR .mc_mv
.mc_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_Y)
    CP 8
    RET NC
    INC A
    LD (CUR_Y), A
.mc_mv:
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    LD A, 1
    RET

; Cell offset (B=x 0..10, C=y 0..8) -> A=idx (C*11+B), DE=idx
CELL_IDX_BC:
    LD A, C
    ADD A, A                ; *2
    LD D, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, D                ; *10
    ADD A, C                ; *11
    ADD A, B
    LD E, A
    LD D, 0
    RET

; Find alive unit at (B=x, C=y). Returns A=uid (0..11) & IX=unit ptr, or A=$FF if empty!
FIND_UNIT_BC:
    LD IX, UNIT_TBL
    XOR A
.fu_lp:
    PUSH AF
    LD A, (IX+0)
    OR A
    JR Z, .fu_n
    LD A, (IX+3)
    CP B
    JR NZ, .fu_n
    LD A, (IX+4)
    CP C
    JR NZ, .fu_n
    POP AF
    RET
.fu_n:
    LD DE, 8
    ADD IX, DE
    POP AF
    INC A
    CP MAX_UNITS
    JR C, .fu_lp
    LD A, $FF
    RET

; Get IX = UNIT_TBL + A*8
GET_UNIT_IX:
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, UNIT_TBL
    ADD IX, DE
    RET

; ============================================================================
; MODE 1: BROWSE MAP (SELECT UNIT / RECRUIT AT CASTLE / END TURN)
; ============================================================================
BROWSE_UPDATE:
    CALL MOVE_CURSOR
    ; End Turn key [E]?
    LD A, (K_E)
    LD HL, OLD_E
    CALL EDGE_KEY
    OR A
    JR Z, .bu_a
    CALL BEGIN_AI_TURN
    RET
.bu_a:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    CALL FIND_UNIT_BC
    CP $FF
    JR Z, .bu_empty
    ; Unit present! Must be BLUE (side=1) and READY (acted=0)
    LD D, A                 ; save uid
    LD A, (IX+1)
    CP 1
    RET NZ
    LD A, (IX+6)
    OR A
    RET NZ
    ; SELECT THIS UNIT & COMPUTE BFS MOVEMENT RANGE!
    LD A, D
    LD (SEL_UID), A
    CALL CALC_MOVE_RANGE
    LD A, 2
    LD (G_MODE), A
    LD HL, STR_L_SEL1
    CALL SET_LOG1
    LD HL, STR_L_SEL2
    CALL SET_LOG2
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.bu_empty:
    ; Empty Blue Castle or Town -> Open RECRUIT menu!
    CALL CELL_IDX_BC
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    CP 1
    RET NZ                  ; Must be Blue-owned
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 5
    RET C                   ; Must be Town(5) or Castle(6)
    XOR A
    LD (REC_IDX), A
    LD A, 3
    LD (G_MODE), A
    LD HL, STR_L_REC1
    CALL SET_LOG1
    LD HL, STR_L_REC2
    CALL SET_LOG2
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; MODE 3: RECRUIT AT BLUE CASTLE / TOWN
; ============================================================================
RECRUIT_UPDATE:
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .ru_l
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_B1
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET
.ru_l:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .ru_r
    LD A, (REC_IDX)
    OR A
    JR Z, .ru_r
    DEC A
    LD (REC_IDX), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET
.ru_r:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .ru_a
    LD A, (REC_IDX)
    CP 2
    JR NC, .ru_a
    INC A
    LD (REC_IDX), A
    LD A, 1
    LD (G_DIRTY), A
    CALL PLAY_SFX
    RET
.ru_a:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    ; Cost: 0=SPEAR(100), 1=HORSE(150), 2=ARCHR(150)
    LD A, (REC_IDX)
    OR A
    LD DE, 100
    JR Z, .rc_c
    LD DE, 150
.rc_c:
    LD HL, (BLUE_GOLD)
    OR A
    SBC HL, DE
    JR C, .rc_no
    ; Find free unit slot
    LD IX, UNIT_TBL
    LD B, MAX_UNITS
.rc_sl:
    LD A, (IX+0)
    OR A
    JR Z, .rc_ok
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DJNZ .rc_sl
.rc_no:
    LD HL, STR_L_NOG
    CALL SET_LOG1
    LD A, 1
    LD (G_DIRTY), A
    RET
.rc_ok:
    LD (BLUE_GOLD), HL
    LD (IX+0), 1
    LD (IX+1), 1            ; BLUE
    LD A, (REC_IDX)
    LD (IX+2), A
    LD A, (CUR_X)
    LD (IX+3), A
    LD A, (CUR_Y)
    LD (IX+4), A
    LD A, (REC_IDX)
    CP 2
    LD A, 10
    JR NZ, .rc_hp
    LD A, 8
.rc_hp:
    LD (IX+5), A
    LD (IX+6), 1            ; Newly recruited acts next turn!
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_ROK
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; REAL WEIGHTED BFS MOVEMENT RANGE CALCULATOR (FOR SELECTED UNIT SEL_UID)
; ============================================================================
CALC_MOVE_RANGE:
    CALL CLEAR_REACH
    LD A, (SEL_UID)
    CALL GET_UNIT_IX
    LD A, (IX+2)            ; uclass
    LD (TMP_4), A           ; save class (1=HORSE cannot enter MOUNT!)
    LD E, A
    LD D, 0
    LD HL, CLASS_MOV_TBL
    ADD HL, DE
    LD A, (HL)              ; base MOV (3 or 4)
    INC A                   ; store MOV+1 in RAM_REACH!
    LD (TMP_5), A

    LD B, (IX+3)
    LD C, (IX+4)
    CALL CELL_IDX_BC        ; A=start_idx, DE=start_idx
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (TMP_5)
    LD (HL), A

    ; Init BFS queue
    LD A, E
    LD (RAM_BFS_Q), A
    XOR A
    LD (Q_HEAD), A
    LD A, 1
    LD (Q_TAIL), A

.bfs_lp:
    LD A, (Q_HEAD)
    LD B, A
    LD A, (Q_TAIL)
    CP B
    RET Z                   ; Queue empty!
    LD E, B
    LD D, 0
    LD HL, RAM_BFS_Q
    ADD HL, DE
    LD A, (HL)              ; cur cell idx
    LD (TMP_0), A
    LD A, B
    INC A
    AND 127
    LD (Q_HEAD), A

    ; cur remaining mov = RAM_REACH[cur]
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR C, .bfs_lp           ; rem <= 1 -> no movement left to step!
    LD (TMP_1), A           ; cur_rem

    ; Decode (cur_x, cur_y) from idx by repeated sub 11
    LD A, (TMP_0)
    LD C, 0
.dv_lp:
    CP 11
    JR C, .dv_ok
    SUB 11
    INC C
    JR .dv_lp
.dv_ok:
    LD B, A                 ; B=cx, C=cy

    ; Try 4 neighbors: R, L, D, U
    LD A, B
    CP 10
    JR NC, .n_l
    PUSH BC
    INC B
    CALL BFS_TRY_BC
    POP BC
.n_l:
    LD A, B
    OR A
    JR Z, .n_d
    PUSH BC
    DEC B
    CALL BFS_TRY_BC
    POP BC
.n_d:
    LD A, C
    CP 8
    JR NC, .n_u
    PUSH BC
    INC C
    CALL BFS_TRY_BC
    POP BC
.n_u:
    LD A, C
    OR A
    JR Z, .bfs_lp
    PUSH BC
    DEC C
    CALL BFS_TRY_BC
    POP BC
    JP .bfs_lp

; Try stepping into neighbor (B=nx, C=ny) from current BFS node
BFS_TRY_BC:
    ; Cannot pass through ENEMY units!
    PUSH BC
    CALL FIND_UNIT_BC
    POP BC
    CP $FF
    JR Z, .bt_t
    LD A, (IX+1)
    CP 2                    ; RED enemy blocks movement!
    RET Z
.bt_t:
    CALL CELL_IDX_BC        ; E=n_idx, DE=n_idx
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)              ; terrain 0..6
    CP 3                    ; RIVER -> impassable!
    RET Z
    ; Determine terrain cost: PLAIN/BRIDGE/TOWN/CASTLE=1, WOODS=2, MOUNT=3 (impassable for HORSE!)
    CP 1
    LD B, 2
    JR Z, .bt_c
    CP 2
    JR NZ, .bt_1
    LD A, (TMP_4)
    CP 1                    ; HORSE cannot enter MOUNTAIN!
    RET Z
    LD B, 3
    JR .bt_c
.bt_1:
    LD B, 1
.bt_c:
    ; new_rem = TMP_1 - cost
    LD A, (TMP_1)
    SUB B
    RET C
    OR A
    RET Z                   ; Must be >= 1 to be reachable!
    LD C, A                 ; C = new_rem
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (HL)
    CP C
    RET NC                  ; Already reached with >= movement
    LD (HL), C
    ; Enqueue E
    LD A, (Q_TAIL)
    LD L, A
    LD H, 0
    LD BC, RAM_BFS_Q
    ADD HL, BC
    LD (HL), E
    INC A
    AND 127
    LD (Q_TAIL), A
    RET

; ============================================================================
; MODE 2: MOVE / ATTACK TARGET SELECTION FOR SELECTED BLUE UNIT
; ============================================================================
MOVE_SEL_UPDATE:
    CALL MOVE_CURSOR
    ; Cancel [X]?
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .ms_a
    CALL CLEAR_REACH
    LD A, $FF
    LD (SEL_UID), A
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_B1
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

.ms_a:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    PUSH BC
    CALL FIND_UNIT_BC
    POP BC
    CP $FF
    JR Z, .ms_move
    ; Clicking on RED enemy -> Attack if within unit range!
    LD D, A                 ; D = defender uid
    LD A, (IX+1)
    CP 2
    JP Z, .ms_atk
    ; Clicking on SELF -> Wait / Hold position!
    LD A, (SEL_UID)
    CP D
    RET NZ
    CALL GET_UNIT_IX
    LD (IX+6), 1            ; DONE
    JP .ms_finish

.ms_move:
    ; Check RAM_REACH[CUR_X, CUR_Y] > 0!
    CALL CELL_IDX_BC
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z                   ; Unreachable!
    ; Move Selected Unit to (CUR_X, CUR_Y)!
    LD A, (SEL_UID)
    CALL GET_UNIT_IX
    LD A, (CUR_X)
    LD (IX+3), A
    LD A, (CUR_Y)
    LD (IX+4), A
    LD (IX+6), 1            ; DONE
    ; Check Town/Castle Capture for SPEAR(0) or LORD(3)!
    LD A, (IX+2)
    OR A
    JR Z, .ms_cap
    CP 3
    JR NZ, .ms_mv_s
.ms_cap:
    LD B, (IX+3)
    LD C, (IX+4)
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 5
    JR C, .ms_mv_s
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR Z, .ms_mv_s
    LD (HL), 1              ; CAPTURED BY BLUE!!
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 6                    ; CAPTURED ENEMY CASTLE -> INSTANT VICTORY!!
    JR NZ, .cap_twn
    LD A, 5
    LD (G_MODE), A
    CALL CLEAR_REACH
    LD HL, STR_L_WIN1
    CALL SET_LOG1
    LD HL, STR_L_WIN2
    CALL SET_LOG2
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.cap_twn:
    LD HL, STR_L_CAP
    CALL SET_LOG1
    LD A, 4
    CALL PLAY_SFX
    JP .ms_finish

.ms_mv_s:
    LD HL, STR_L_MOV
    CALL SET_LOG1
    LD A, 2
    CALL PLAY_SFX
    JP .ms_finish

.ms_atk:
    ; Check Manhattan distance between SEL_UID and defender D <= attacker range (1, or 2 for ARCHR)!
    LD A, D
    LD (TMP_3), A           ; defender uid
    LD A, (SEL_UID)
    CALL GET_UNIT_IX
    LD A, (IX+2)
    CP 2
    LD E, 1
    JR NZ, .ar1
    LD E, 2                 ; ARCHER RNG = 2!
.ar1:
    LD A, (IX+3)
    SUB B
    JR NC, .dxp
    NEG
.dxp:
    LD D, A
    LD A, (IX+4)
    SUB C
    JR NC, .dyp
    NEG
.dyp:
    ADD A, D                ; Manhattan dist
    OR A
    RET Z
    DEC E
    CP E
    JR Z, .atk_ok
    INC E
    CP E
    RET NZ
.atk_ok:
    LD A, (SEL_UID)
    LD B, A
    LD A, (TMP_3)
    LD C, A
    CALL RESOLVE_COMBAT
    LD A, (SEL_UID)
    CALL GET_UNIT_IX
    LD (IX+6), 1
    CALL CHECK_VICTORY
    LD A, (G_MODE)
    CP 5
    RET NC

.ms_finish:
    CALL CLEAR_REACH
    LD A, $FF
    LD (SEL_UID), A
    LD A, 1
    LD (G_MODE), A
    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; COMBAT RESOLVER: B = Attacker UID, C = Defender UID
; Uses Class ATK + Weapon Triangle (+2) - Terrain DEF + Counterattack!
; ============================================================================
RESOLVE_COMBAT:
    LD A, B
    LD (TMP_0), A
    LD A, C
    LD (TMP_1), A
    CALL DO_ONE_STRIKE
    ; Check if defender survived & can counterattack (dist == 1, or defender is ARCHR at dist == 2)!
    LD A, (TMP_1)
    CALL GET_UNIT_IX
    LD A, (IX+0)
    OR A
    RET Z                   ; Defender destroyed -> no counterattack!
    LD B, (IX+3)
    LD C, (IX+4)
    LD D, (IX+2)            ; def class
    LD A, (TMP_0)
    CALL GET_UNIT_IX
    LD A, (IX+3)
    SUB B
    JR NC, .cdx
    NEG
.cdx:
    LD E, A
    LD A, (IX+4)
    SUB C
    JR NC, .cdy
    NEG
.cdy:
    ADD A, E                ; dist
    CP 1
    JR Z, .do_cnt
    ; Dist == 2 -> ONLY Archer can counter!
    LD A, D
    CP 2
    RET NZ
.do_cnt:
    ; Swap attacker & defender for counterattack!
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    LD (TMP_0), A
    LD A, B
    LD (TMP_1), A
    CALL DO_ONE_STRIKE
    RET

; Strike from unit (TMP_0) onto unit (TMP_1)
DO_ONE_STRIKE:
    LD A, (TMP_0)
    CALL GET_UNIT_IX
    LD A, (IX+2)            ; atk_class
    LD (TMP_2), A
    LD E, A
    LD D, 0
    LD HL, CLASS_ATK_TBL
    ADD HL, DE
    LD A, (HL)              ; base ATK (5..7)
    ; Weakened squad penalty: if HP <= 4, ATK -= 1
    LD B, (IX+5)
    LD C, A
    LD A, B
    CP 5
    JR NC, .ds_tri
    DEC C
.ds_tri:
    ; Weapon Triangle (+2): SPEAR(0)>HORSE(1), HORSE(1)>ARCHR(2), ARCHR(2)>SPEAR(0)
    LD A, (TMP_1)
    CALL GET_UNIT_IX        ; IX = defender
    LD A, (IX+2)            ; def_class
    LD B, A
    LD A, (TMP_2)
    OR A
    JR NZ, .tr1
    LD A, B
    CP 1
    JR Z, .tr_bon
    JR .ds_def
.tr1:
    CP 1
    JR NZ, .tr2
    LD A, B
    CP 2
    JR Z, .tr_bon
    JR .ds_def
.tr2:
    CP 2
    JR NZ, .ds_def
    LD A, B
    OR A
    JR NZ, .ds_def
.tr_bon:
    INC C
    INC C                   ; +2 Weapon Triangle Bonus!

.ds_def:
    ; Subtract Defender Terrain DEF (0..3)!
    PUSH BC
    LD B, (IX+3)
    LD C, (IX+4)
    LD A, B
    LD (HIT_X), A
    LD A, C
    LD (HIT_Y), A
    LD A, 16
    LD (HIT_TMR), A
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD E, (HL)
    LD D, 0
    LD HL, TERR_DEF_TBL
    ADD HL, DE
    LD A, (HL)              ; terrain DEF
    POP BC
    LD B, A
    LD A, C
    SUB B
    JR C, .dm1
    OR A
    JR NZ, .dm_ok
.dm1:
    LD A, 1                 ; Minimum 1 damage!
.dm_ok:
    LD B, A                 ; final damage
    LD A, (IX+5)            ; defender HP
    SUB B
    JR Z, .u_kill
    JR C, .u_kill
    LD (IX+5), A
    LD HL, STR_L_HIT
    CALL SET_LOG1
    LD A, 3
    CALL PLAY_SFX
    RET
.u_kill:
    LD (IX+5), 0
    LD (IX+0), 0            ; DESTROYED!
    LD HL, STR_L_KIL
    CALL SET_LOG1
    LD A, 5
    CALL PLAY_SFX
    RET

; ============================================================================
; ENEMY AI TURN (INCOME + RECRUIT + ANIMATED STEPPING + ATTACK/ADVANCE!)
; ============================================================================
BEGIN_AI_TURN:
    CALL CLEAR_REACH
    LD A, $FF
    LD (SEL_UID), A
    ; Collect Red Gold Income (+100 per Red Town/Castle)
    LD B, 2
    CALL ADD_INCOME_SIDE
    ; Try to recruit a Red Spear/Horse at Red Castle (9,4) if empty & RED_GOLD >= 100!
    LD B, 9
    LD C, 4
    CALL FIND_UNIT_BC
    CP $FF
    JR NZ, .ai_go
    LD HL, (RED_GOLD)
    LD DE, 100
    OR A
    SBC HL, DE
    JR C, .ai_go
    LD IX, UNIT_TBL
    LD B, MAX_UNITS
.ar_sl:
    LD A, (IX+0)
    OR A
    JR Z, .ar_ok
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DJNZ .ar_sl
    JR .ai_go
.ar_ok:
    LD (RED_GOLD), HL
    LD (IX+0), 1
    LD (IX+1), 2            ; RED
    LD A, (G_TURN)
    AND 1                   ; Alternate SPEAR(0) / HORSE(1)
    LD (IX+2), A
    LD (IX+3), 9
    LD (IX+4), 4
    LD (IX+5), 10
    LD (IX+6), 1
.ai_go:
    ; Reset all Red units to READY & heal +2 on Red Town/Castle!
    LD B, 2
    CALL REFRESH_SIDE_B
    XOR A
    LD (AI_UID), A
    LD A, 12
    LD (AI_TMR), A
    LD A, 4
    LD (G_MODE), A
    LD HL, STR_L_AI1
    CALL SET_LOG1
    LD HL, STR_L_AI2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

AI_TURN_UPDATE:
    LD HL, AI_TMR
    DEC (HL)
    RET NZ
    LD (HL), 12
.ai_nx:
    LD A, (AI_UID)
    CP MAX_UNITS
    JP NC, END_AI_TURN
    CALL GET_UNIT_IX
    LD A, (IX+0)
    OR A
    JR Z, .ai_sk
    LD A, (IX+1)
    CP 2
    JR NZ, .ai_sk
    LD A, (IX+6)
    OR A
    JR NZ, .ai_sk
    ; Execute AI action for Red unit (AI_UID)!
    CALL AI_ACT_UNIT
    LD HL, AI_UID
    INC (HL)
    CALL CHECK_VICTORY
    LD A, 1
    LD (G_DIRTY), A
    RET
.ai_sk:
    LD HL, AI_UID
    INC (HL)
    JR .ai_nx

AI_ACT_UNIT:
    LD A, (AI_UID)
    CALL GET_UNIT_IX
    LD (IX+6), 1
    ; 1) Look for any Blue unit already adjacent (or dist 2 for Archer) to attack immediately!
    CALL AI_TRY_ATTACK
    OR A
    RET NZ
    ; 2) Otherwise step up to 2 tiles toward Blue Castle (1,4) / closest bridge (5,2) or (5,6)!
    LD D, 2
.am_lp:
    PUSH DE
    LD A, (AI_UID)
    CALL GET_UNIT_IX
    LD B, (IX+3)
    LD C, (IX+4)
    ; Target X = 1, Target Y = 2 (if y<4 and x>5) else 6 (if y>=4 and x>5) else 4!
    LD A, B
    CP 6
    JR C, .tg_hq
    LD A, C
    CP 4
    LD E, 2
    JR C, .tg_g
    LD E, 6
    JR .tg_g
.tg_hq:
    LD E, 4                 ; Target Y = 4 (Blue Castle!)
.tg_g:
    ; Prefer moving LEFT (B-1) if passable, else vertically toward E!
    LD A, B
    CP 2
    JR C, .try_v
    PUSH BC
    DEC B
    CALL AI_CAN_STEP_BC
    POP BC
    OR A
    JR Z, .try_v
    DEC B
    JR .do_st
.try_v:
    LD A, C
    CP E
    JR Z, .no_st
    JR C, .tr_dn
    PUSH BC
    DEC C
    CALL AI_CAN_STEP_BC
    POP BC
    OR A
    JR Z, .no_st
    DEC C
    JR .do_st
.tr_dn:
    PUSH BC
    INC C
    CALL AI_CAN_STEP_BC
    POP BC
    OR A
    JR Z, .no_st
    INC C
.do_st:
    LD A, (AI_UID)
    CALL GET_UNIT_IX
    LD (IX+3), B
    LD (IX+4), C
    ; Capture Town/Castle if Red SPEAR/LORD steps on it!
    LD A, (IX+2)
    OR A
    JR Z, .ac_c
    CP 3
    JR NZ, .no_st
.ac_c:
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 5
    JR C, .no_st
    LD HL, RAM_OWN
    ADD HL, DE
    LD (HL), 2
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 6                    ; Red captured Blue Castle -> DEFEAT!
    JR NZ, .no_st
    LD A, 6
    LD (G_MODE), A
    LD HL, STR_L_LOS1
    CALL SET_LOG1
    LD HL, STR_L_LOS2
    CALL SET_LOG2
.no_st:
    POP DE
    DEC D
    JP NZ, .am_lp
    ; Try attacking after moving!
    CALL AI_TRY_ATTACK
    RET

AI_CAN_STEP_BC:
    PUSH BC
    CALL FIND_UNIT_BC
    POP BC
    CP $FF
    JR NZ, .acs_no
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    CP 3                    ; RIVER
    JR Z, .acs_no
    CP 2                    ; MOUNT
    JR Z, .acs_no
    LD A, 1
    RET
.acs_no:
    XOR A
    RET

AI_TRY_ATTACK:
    LD A, (AI_UID)
    CALL GET_UNIT_IX
    LD B, (IX+3)
    LD C, (IX+4)
    LD A, (IX+2)
    CP 2
    LD D, 1
    JR NZ, .at_s
    LD D, 2
.at_s:
    ; Scan for Blue unit within Manhattan dist D
    LD IX, UNIT_TBL
    XOR A
.at_lp:
    PUSH AF
    LD A, (IX+0)
    OR A
    JR Z, .at_n
    LD A, (IX+1)
    CP 1                    ; BLUE?
    JR NZ, .at_n
    LD A, (IX+3)
    SUB B
    JR NC, .adx
    NEG
.adx:
    LD E, A
    LD A, (IX+4)
    SUB C
    JR NC, .ady
    NEG
.ady:
    ADD A, E
    CP D
    JR Z, .at_hit
    JR C, .at_hit
.at_n:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    POP AF
    INC A
    CP MAX_UNITS
    JR C, .at_lp
    XOR A
    RET
.at_hit:
    POP AF
    LD C, A                 ; defender Blue uid
    LD A, (AI_UID)
    LD B, A
    CALL RESOLVE_COMBAT
    LD A, 1
    RET

END_AI_TURN:
    LD HL, G_TURN
    INC (HL)
    LD B, 1
    CALL ADD_INCOME_SIDE
    LD B, 1
    CALL REFRESH_SIDE_B
    LD A, (G_MODE)
    CP 5
    RET NC
    LD A, 1
    LD (G_MODE), A
    LD HL, STR_L_B1
    CALL SET_LOG1
    LD HL, STR_L_B2
    CALL SET_LOG2
    LD A, 1
    LD (G_DIRTY), A
    RET

; Add +100 Gold per Town/Castle owned by side B (1=BLUE, 2=RED)
ADD_INCOME_SIDE:
    LD HL, RAM_OWN
    LD DE, 0
    LD C, 99
.ai_in:
    LD A, (HL)
    CP B
    JR NZ, .ai_n2
    PUSH HL
    LD HL, 100
    ADD HL, DE
    EX DE, HL
    POP HL
.ai_n2:
    INC HL
    DEC C
    JR NZ, .ai_in
    LD A, B
    CP 1
    JR NZ, .in_r
    LD HL, (BLUE_GOLD)
    ADD HL, DE
    LD (BLUE_GOLD), HL
    RET
.in_r:
    LD HL, (RED_GOLD)
    ADD HL, DE
    LD (RED_GOLD), HL
    RET

; Reset acted=0 for side B & heal +2 HP if standing on friendly Town/Castle
REFRESH_SIDE_B:
    LD IX, UNIT_TBL
    LD C, MAX_UNITS
.rs_lp:
    PUSH BC
    LD A, (IX+0)
    OR A
    JR Z, .rs_n
    LD A, (IX+1)
    CP B
    JR NZ, .rs_n
    LD (IX+6), 0
    ; Heal on friendly owned Town/Castle
    PUSH BC
    LD B, (IX+3)
    LD C, (IX+4)
    CALL CELL_IDX_BC
    POP BC
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    CP B
    JR NZ, .rs_n
    LD A, (IX+5)
    ADD A, 2
    CP 10
    JR C, .rs_h
    LD A, 10
.rs_h:
    LD (IX+5), A
.rs_n:
    LD DE, 8
    ADD IX, DE
    POP BC
    DEC C
    JR NZ, .rs_lp
    RET

; Check if either army is completely wiped out -> WIN(5) or LOSE(6)!
CHECK_VICTORY:
    LD A, (G_MODE)
    CP 5
    RET NC
    LD IX, UNIT_TBL
    LD B, MAX_UNITS
    LD D, 0                 ; blue count
    LD E, 0                 ; red count
.cv_lp:
    LD A, (IX+0)
    OR A
    JR Z, .cv_n
    LD A, (IX+1)
    CP 1
    JR NZ, .cv_r
    INC D
    JR .cv_n
.cv_r:
    INC E
.cv_n:
    PUSH DE
    LD DE, 8
    ADD IX, DE
    POP DE
    DJNZ .cv_lp
    LD A, E
    OR A
    JR NZ, .cv_l
    LD A, 5
    LD (G_MODE), A
    LD HL, STR_L_WIN1
    CALL SET_LOG1
    LD HL, STR_L_WIN2
    CALL SET_LOG2
    LD A, 4
    CALL PLAY_SFX
    RET
.cv_l:
    LD A, D
    OR A
    RET NZ
    LD A, 6
    LD (G_MODE), A
    LD HL, STR_L_LOS1
    CALL SET_LOG1
    LD HL, STR_L_LOS2
    CALL SET_LOG2
    LD A, 5
    CALL PLAY_SFX
    RET

; ============================================================================
; 3-WINDOW TACTICAL BATTLEFIELD + RIGHT INSPECTOR + BOTTOM LOG RENDERER
; ============================================================================
RENDER_TAC_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Stamp 11x9 Battlefield into cols 0..21, rows 0..17 (each cell = 2x2 tiles!)
    LD C, 0                 ; y = 0..8
.ry:
    LD B, 0                 ; x = 0..10
.rx:
    PUSH BC
    ; Check if alive unit occupies (B, C)
    CALL FIND_UNIT_BC
    POP BC
    PUSH BC
    CP $FF
    JR Z, .dr_terr
    ; Draw Unit 16x16 tile: side 1=BLUE(192), side 2=RED(208), acted=1 -> DONE(224)
    LD A, (IX+6)
    OR A
    JR NZ, .du_dn
    LD A, (IX+1)
    CP 1
    LD D, 192
    JR Z, .du_cl
    LD D, 208
    JR .du_cl
.du_dn:
    LD D, 224
.du_cl:
    LD A, (IX+2)
    ADD A, A
    ADD A, A                ; class * 4
    ADD A, D
    JR .stamp_c

.dr_terr:
    ; Check if reachable highlight active! (Terrain-preserving Cyan-bracketed blocks!)
    CALL CELL_IDX_BC
    LD HL, RAM_REACH
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .dr_t2
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, 28                ; 0=MOVE_PLAIN
    JR Z, .stamp_c
    LD A, (HL)
    CP 1
    LD A, 116               ; 1=MOVE_WOODS
    JR Z, .stamp_c
    LD A, (HL)
    CP 2
    LD A, 248               ; 2=MOVE_MOUNT
    JR Z, .stamp_c
    LD A, (HL)
    CP 4
    LD A, 120               ; 4=MOVE_BRIDGE
    JR Z, .stamp_c
    LD A, (HL)
    CP 5
    LD A, 240               ; 5=MOVE_TOWN
    JR Z, .stamp_c
    LD A, 244               ; 6=MOVE_CASTLE
    JR .stamp_c

.dr_t2:
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    OR A
    LD A, 8                 ; 0=PLAIN
    JR Z, .stamp_c
    LD A, (HL)
    CP 1
    LD A, 12                ; 1=WOODS
    JR Z, .stamp_c
    LD A, (HL)
    CP 2
    LD A, 16                ; 2=MOUNT
    JR Z, .stamp_c
    LD A, (HL)
    CP 3
    LD A, 20                ; 3=RIVER
    JR Z, .stamp_c
    LD A, (HL)
    CP 4
    LD A, 24                ; 4=BRIDGE
    JR Z, .stamp_c
    LD A, (HL)
    CP 5
    JR NZ, .dr_cas
    ; TOWN: owner 0=96, 1=100, 2=104
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, 96
    JR .stamp_c
.dr_cas:
    ; CASTLE: owner 1=108, 2=112, 0=124
    LD HL, RAM_OWN
    ADD HL, DE
    LD A, (HL)
    CP 1
    LD A, 108
    JR Z, .stamp_c
    LD A, 112

.stamp_c:
    ; Stamp 2x2 block A..A+3 at col=B*2, row=C*2
    POP BC
    PUSH BC
    PUSH AF
    LD A, C
    ADD A, A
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
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    POP AF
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
    CP 11
    JP C, .rx
    INC C
    LD A, C
    CP 9
    JP C, .ry

    ; 2) Window Borders (Vertical divider at col 22 rows 0..17, Bottom box rows 18..23!)
    LD HL, RAM_PNT + 22
    LD DE, 32
    LD B, 18
.vb_lp:
    LD (HL), 2
    ADD HL, DE
    DJNZ .vb_lp
    ; Bottom box top bar (row 18) & bottom bar (row 23)
    LD HL, RAM_PNT + 18*32
    LD (HL), 3
    INC HL
    LD B, 30
.bb_t:
    LD (HL), 1
    INC HL
    DJNZ .bb_t
    LD (HL), 4
    LD A, 7
    LD (RAM_PNT + 18*32 + 22), A

    LD HL, RAM_PNT + 23*32
    LD (HL), 5
    INC HL
    LD B, 30
.bb_b:
    LD (HL), 1
    INC HL
    DJNZ .bb_b
    LD (HL), 6
    ; Bottom box side bars (rows 19..22)
    LD HL, RAM_PNT + 19*32
    LD B, 4
.bb_s:
    LD (HL), 2
    LD DE, 31
    ADD HL, DE
    LD (HL), 2
    INC HL
    DJNZ .bb_s

    ; 3) Right Tactical Inspector Panel (cols 23..31, rows 0..17)
    LD HL, STR_TURN
    LD B, 23
    LD C, 0
    LD D, 96
    CALL PNT_STR
    LD A, (G_TURN)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 2
    LD B, 29
    LD C, 0
    LD D, 0
    CALL PNT_STR

    LD A, (G_MODE)
    CP 4
    LD HL, STR_P_BL
    JR NZ, .ph_w
    LD HL, STR_P_RD
.ph_w:
    LD B, 23
    LD C, 1
    LD D, 0
    CALL PNT_STR

    LD HL, STR_GOLD
    LD B, 23
    LD C, 3
    LD D, 96
    CALL PNT_STR
    LD HL, (BLUE_GOLD)
    CALL FMT_DEC4
    LD HL, NUM_STR
    LD B, 27
    LD C, 4
    LD D, 0
    CALL PNT_STR

    ; Live Terrain Info at (CUR_X, CUR_Y)
    LD HL, STR_TERR
    LD B, 23
    LD C, 6
    LD D, 96
    CALL PNT_STR
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    CALL CELL_IDX_BC
    LD HL, RAM_TERR
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A
    LD E, A
    LD D, 0
    LD HL, TERR_NAME_TBL
    ; 7 bytes per name
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    LD B, 23
    LD C, 7
    LD D, 0
    CALL PNT_STR

    LD HL, STR_DEF
    LD B, 23
    LD C, 8
    LD D, 96
    CALL PNT_STR
    LD A, (TMP_0)
    LD E, A
    LD D, 0
    LD HL, TERR_DEF_TBL
    ADD HL, DE
    LD A, (HL)
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 28
    LD C, 8
    LD D, 0
    CALL PNT_STR

    ; Live Unit Inspector at (CUR_X, CUR_Y)
    LD A, (CUR_X)
    LD B, A
    LD A, (CUR_Y)
    LD C, A
    CALL FIND_UNIT_BC
    CP $FF
    JP Z, .no_ui
    LD A, (IX+1)
    CP 1
    LD HL, STR_U_BL
    JR Z, .ui_s
    LD HL, STR_U_RD
.ui_s:
    LD B, 23
    LD C, 10
    LD D, 96
    CALL PNT_STR
    LD E, (IX+2)
    LD D, 0
    LD HL, CLASS_NAME_TBL
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    LD B, 23
    LD C, 11
    LD D, 0
    CALL PNT_STR

    LD HL, STR_HP
    LD B, 23
    LD C, 13
    LD D, 96
    CALL PNT_STR
    LD A, (IX+5)
    LD L, A
    LD H, 0
    CALL FMT_DEC4
    LD HL, NUM_STR + 2
    LD B, 27
    LD C, 13
    LD D, 0
    CALL PNT_STR

    LD HL, STR_ATK
    LD B, 23
    LD C, 14
    LD D, 96
    CALL PNT_STR
    LD E, (IX+2)
    LD D, 0
    LD HL, CLASS_ATK_TBL
    ADD HL, DE
    LD A, (HL)
    ADD A, '0'
    LD (NUM_STR), A
    XOR A
    LD (NUM_STR + 1), A
    LD HL, NUM_STR
    LD B, 28
    LD C, 14
    LD D, 0
    CALL PNT_STR

    LD A, (IX+6)
    OR A
    LD HL, STR_RDY
    JR Z, .ui_st
    LD HL, STR_DON
.ui_st:
    LD B, 23
    LD C, 16
    LD D, 0
    CALL PNT_STR
    JR .dr_log

.no_ui:
    LD HL, STR_KEYS1
    LD B, 23
    LD C, 12
    LD D, 96
    CALL PNT_STR
    LD HL, STR_KEYS2
    LD B, 23
    LD C, 14
    LD D, 96
    CALL PNT_STR
    LD HL, STR_KEYS3
    LD B, 23
    LD C, 16
    LD D, 96
    CALL PNT_STR

.dr_log:
    ; 4) Bottom Log Window (rows 19..22, cols 2..29 cleanly padded inside cols 1..30!)
    LD HL, LOG_LINE1
    LD B, 2
    LD C, 19
    LD D, 0
    CALL PNT_STR
    LD HL, LOG_LINE2
    LD B, 2
    LD C, 21
    LD D, 96
    CALL PNT_STR

    ; If in RECRUIT mode (3), show active selection arrow on row 21!
    LD A, (G_MODE)
    CP 3
    RET NZ
    LD A, (REC_IDX)
    OR A
    LD HL, STR_REC_0
    JR Z, .dr_rc
    CP 1
    LD HL, STR_REC_1
    JR Z, .dr_rc
    LD HL, STR_REC_2
.dr_rc:
    LD B, 2
    LD C, 21
    LD D, 0
    CALL PNT_STR
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR
    ; Sprite 0: Animated Tactical Cursor Reticle (Amber $0B / White $0F)
    LD A, (CUR_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (CUR_X)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 16
    LD A, 11                ; Amber
    JR Z, .sc0
    LD A, 15                ; White pulse
.sc0:
    OUT (VDP_DATA), A

    ; Sprite 1: Selected Unit Bracket (if SEL_UID != $FF)
    LD A, (SEL_UID)
    CP $FF
    JR Z, .s_hit
    CALL GET_UNIT_IX
    LD A, (IX+4)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (IX+3)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    LD A, 4                 ; pat #1
    OUT (VDP_DATA), A
    LD A, 15
    OUT (VDP_DATA), A

.s_hit:
    ; Sprite 2: Combat Impact Slash!
    LD A, (HIT_TMR)
    OR A
    JR Z, .s_end
    LD A, (HIT_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (HIT_X)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    LD A, 8                 ; pat #2 Slash
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 2
    LD A, 8                 ; Red flash
    JR Z, .shc
    LD A, 15                ; White flash
.shc:
    OUT (VDP_DATA), A

.s_end:
    LD A, $D0
    OUT (VDP_DATA), A
    EI
    RET

READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 7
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
    ; Row 5: b5=X (Cancel), b7=Z (Confirm)
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 7, B
    JR NZ, .r5x
    LD A, 1
    LD (K_A), A
.r5x:
    BIT 5, B
    JR NZ, .r3e
    LD A, 1
    LD (K_B), A
.r3e:
    ; Row 3: b2=E (End Turn!)
    LD A, 3
    CALL SNSMAT
    BIT 2, A
    JR NZ, .r7
    LD A, 1
    LD (K_E), A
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
    LD A, 20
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
    JR Z, .s_ok
    CP 3
    JR Z, .s_hit
    CP 4
    JR Z, .s_fan
    CP 5
    JR Z, .s_kil
    LD A, 0
    LD E, $68
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 8
    CALL PSG_OUT
    RET
.s_ok:
    LD A, 0
    LD E, $44
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_hit:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 18
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_fan:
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
.s_kil:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 26
    CALL PSG_OUT
    LD A, 8
    LD E, 12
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

; Class Tables: 0=SPEAR, 1=HORSE, 2=ARCHR, 3=LORD
CLASS_MOV_TBL:  DB 3, 4, 3, 3
CLASS_ATK_TBL:  DB 5, 6, 5, 7
TERR_DEF_TBL:   DB 0, 1, 2, 0, 0, 2, 3

TERR_NAME_TBL:
    DB "PLAIN ", 0
    DB "WOODS ", 0
    DB "MOUNT ", 0
    DB "RIVER ", 0
    DB "BRIDGE", 0
    DB "TOWN  ", 0
    DB "CASTLE", 0

CLASS_NAME_TBL:
    DB "SPEAR ", 0
    DB "HORSE ", 0
    DB "ARCHER", 0
    DB "LORD  ", 0

; 12 Initial Unit Slots: act, side(1=B,2=R), class(0=SP,1=HR,2=AR,3=LD), x, y, hp, acted, pad
UNIT_INIT_TBL:
    DB 1, 1, 3, 1, 4, 12, 0, 0   ; 0: BLUE LORD at West Castle (1,4)
    DB 1, 1, 0, 3, 2, 10, 0, 0   ; 1: BLUE SPEAR near North Bridge
    DB 1, 1, 1, 3, 6, 10, 0, 0   ; 2: BLUE HORSE near South Bridge
    DB 1, 1, 2, 2, 4,  8, 0, 0   ; 3: BLUE ARCHR central support
    DB 1, 2, 3, 9, 4, 12, 0, 0   ; 4: RED LORD at East Castle (9,4)
    DB 1, 2, 0, 7, 2, 10, 0, 0   ; 5: RED SPEAR near North Bridge
    DB 1, 2, 1, 7, 6, 10, 0, 0   ; 6: RED HORSE near South Bridge
    DB 1, 2, 2, 8, 4,  8, 0, 0   ; 7: RED ARCHR central defense
    DB 0, 0, 0, 0, 0,  0, 0, 0   ; 8..11: Recruit slots!
    DB 0, 0, 0, 0, 0,  0, 0, 0
    DB 0, 0, 0, 0, 0,  0, 0, 0
    DB 0, 0, 0, 0, 0,  0, 0, 0

STR_TURN:       DB "TURN", 0
STR_P_BL:       DB "BLUE TURN", 0
STR_P_RD:       DB "RED TURN ", 0
STR_GOLD:       DB "GOLD", 0
STR_TERR:       DB "TERRAIN", 0
STR_DEF:        DB "DEF +", 0
STR_U_BL:       DB "BLUE UNIT", 0
STR_U_RD:       DB "RED UNIT ", 0
STR_HP:         DB "HP ", 0
STR_ATK:        DB "ATK ", 0
STR_RDY:        DB "READY", 0
STR_DON:        DB "DONE ", 0
STR_KEYS1:      DB "Z:SELECT", 0
STR_KEYS2:      DB "X:CANCEL", 0
STR_KEYS3:      DB "E:ENDTRN", 0

STR_L_TTL1:     DB "SHOGUN TACTICS: KAWANAKAJIMA", 0
STR_L_TTL2:     DB "PRESS [SPACE/Z] TO COMMAND!", 0
STR_L_B1:       DB "YOUR TURN! SELECT UNIT/BASE", 0
STR_L_B2:       DB "[Z]ACT  [X]BACK  [E]END TURN", 0
STR_L_SEL1:     DB "UNIT READY! CYAN=MOVE RANGE", 0
STR_L_SEL2:     DB "[Z]MOVE/ATTACK  [X]CANCEL", 0
STR_L_REC1:     DB "RECRUIT AT BASE (< / >):", 0
STR_L_REC2:     DB "[Z]HIRE  [X]CANCEL", 0
STR_REC_0:      DB ">SPEAR 100  HORSE 150  ARCH", 0
STR_REC_1:      DB " SPEAR 100 >HORSE 150  ARCH", 0
STR_REC_2:      DB " SPEAR 100  HORSE 150 >ARCH", 0
STR_L_NOG:      DB "NEED MORE GOLD OR MAX UNITS", 0
STR_L_ROK:      DB "REINFORCEMENT RECRUITED!", 0
STR_L_MOV:      DB "SQUAD ADVANCED TO POSITION!", 0
STR_L_CAP:      DB "TOWN CAPTURED! +100G / TURN", 0
STR_L_HIT:      DB "CLASH OF STEEL! ENEMY HIT!", 0
STR_L_KIL:      DB "ENEMY SQUAD ROUTED!", 0
STR_L_AI1:      DB "RED CLAN ADVANCES ON RIVER!", 0
STR_L_AI2:      DB "HOLD THE BRIDGES...", 0
STR_L_WIN1:     DB "VICTORY! RED CLAN DEFEATED!", 0
STR_L_WIN2:     DB "PRESS [SPACE/Z] NEW BATTLE", 0
STR_L_LOS1:     DB "DEFEAT! BLUE CLAN FALLEN...", 0
STR_L_LOS2:     DB "PRESS [SPACE/Z] TO RETRY", 0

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
    INCBIN "build/wave2_assets/tac_pgt.bin"
DATA_PCT:
    INCBIN "build/wave2_assets/tac_pct.bin"
DATA_SGT:
    INCBIN "build/wave2_assets/tac_sgt.bin"
DATA_MAP:
    INCBIN "build/wave2_assets/tac_map.bin"
