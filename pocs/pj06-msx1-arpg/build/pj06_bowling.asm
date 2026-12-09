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
B_STATE     EQU $C501       ; 0=POS, 1=SPIN_AIM, 2=ROLLING, 3=PAUSE, 4=GAME_OVER
FRAME_NO    EQU $C502       ; 1..10
BALL_NO     EQU $C503       ; 1 or 2
BALL_X      EQU $C504       ; pixel X (88..164; gutters <90 or >162!)
BALL_Y      EQU $C505       ; pixel Y (112 down to 8)
BALL_VX     EQU $C506       ; signed 4.4 fixed (-32..+32)
BALL_XFR    EQU $C507       ; fractional X
SPIN_VAL    EQU $C508       ; -3..+3 (s8 hook/angle)
SPIN_DIR    EQU $C509
PIN_BITS    EQU $C50A       ; 10 pins: 1=standing, 0=down (10B at $C50A..$C513!)
KNOCKED     EQU $C514       ; pins knocked on this throw
FRAME_PINS  EQU $C515       ; pins knocked in this frame (0..10)
BONUS_MULT  EQU $C516       ; pending strike/spare bonus throws (0,1,2)
PAUSE_TMR   EQU $C517
TOTAL_SCR   EQU $C518       ; u16
STRIKE_CNT  EQU $C51A

MSG_ID      EQU $C520
BG_READY    EQU $C521
HUD_DIRTY   EQU $C522
HUD_JOB_LEN EQU $C523
HUD_JOB_OFF EQU $C524       ; 2B
SFX_TMR     EQU $C526
SFX_TYPE    EQU $C527
K_L         EQU $C528
K_R         EQU $C529
K_ACT       EQU $C52A
K_RST       EQU $C52B
OLD_ACT     EQU $C52C
OLD_RST     EQU $C52D
LINE_STR    EQU $C560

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
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT0
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_PGT
    LD DE, VRAM_PGT1
    LD BC, 128
    CALL VDP_LDIRVM
    LD HL, DATA_PCT
    LD DE, VRAM_PCT1
    LD BC, 128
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
    LD BC, 96
    CALL VDP_LDIRVM

    CALL INIT_CONSOLE_STATIC
    CALL PSG_INIT
    EI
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
    CALL BOWL_UPDATE
    CALL UPDATE_SAT
    CALL PREPARE_NEXT_VDP
    CALL SFX_UPDATE
    JP MAIN_LOOP

INIT_GAME:
    LD A, 1
    LD (FRAME_NO), A
    LD (BALL_NO), A
    XOR A
    LD (B_STATE), A
    LD (BONUS_MULT), A
    LD (STRIKE_CNT), A
    LD (MSG_ID), A
    LD (HUD_JOB_LEN), A
    LD HL, 0
    LD (TOTAL_SCR), HL
    CALL RESET_PINS_RACK
    LD A, $0F
    LD (HUD_DIRTY), A
    RET

RESET_PINS_RACK:
    LD HL, DATA_LANE
    LD DE, RAM_PNT
    LD BC, 512
    LDIR
    LD HL, PIN_BITS
    LD B, 10
.rp:
    LD (HL), 1
    INC HL
    DJNZ .rp
    XOR A
    LD (FRAME_PINS), A
    CALL SYNC_PINS_TO_PNT
    CALL RESET_BALL_START
    RET

RESET_BALL_START:
    XOR A
    LD (B_STATE), A
    LD (SPIN_VAL), A
    LD (SPIN_DIR), A
    LD (KNOCKED), A
    LD A, 124
    LD (BALL_X), A
    LD A, 112
    LD (BALL_Y), A
    LD A, 1
    LD (BG_READY), A
    RET

; Stamp all 10 pins (standing=6, knocked=7) onto RAM_PNT using PIN_COORDS (tile x, tile y)!
SYNC_PINS_TO_PNT:
    LD IX, PIN_COORDS
    LD IY, PIN_BITS
    LD B, 10
.sp_l:
    LD A, (IX+1)            ; tile y (1..4)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; y * 32
    LD E, (IX+0)            ; tile x (12..19)
    LD D, 0
    ADD HL, DE
    LD DE, RAM_PNT
    ADD HL, DE
    LD A, (IY+0)
    OR A
    LD A, 6                 ; Standing Pin!
    JR NZ, .sp_w
    LD A, 7                 ; Knocked Spot
.sp_w:
    LD (HL), A
    INC IX
    INC IX
    INC IY
    DJNZ .sp_l
    LD A, 1
    LD (BG_READY), A
    RET

BOWL_UPDATE:
    LD A, (K_RST)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .bu_s
    JP INIT_GAME
.bu_s:
    LD A, (B_STATE)
    OR A
    JR Z, .st_pos
    CP 1
    JR Z, .st_spin
    CP 2
    JP Z, .st_roll
    CP 3
    JP Z, .st_pause
    RET                     ; 4 = GAME OVER

.st_pos:
    LD A, (K_L)
    OR A
    JR Z, .pr
    LD A, (BALL_X)
    CP 92
    JR C, .pa
    DEC A
    DEC A
    LD (BALL_X), A
    JR .pa
.pr:
    LD A, (K_R)
    OR A
    JR Z, .pa
    LD A, (BALL_X)
    CP 158
    JR NC, .pa
    INC A
    INC A
    LD (BALL_X), A
.pa:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 1
    LD (B_STATE), A
    XOR A
    LD (SPIN_VAL), A
    LD A, 1                 ; "AIM/SPIN SWEEPING!! PRESS [Z] TO LAUNCH BALL!"
    CALL SET_MSG_A
    LD A, 1
    CALL PLAY_SFX
    RET

.st_spin:
    LD A, (V_FRAME)
    AND 3
    JR NZ, .sp_k
    LD A, (SPIN_DIR)
    OR A
    JR NZ, .sp_dn
    LD A, (SPIN_VAL)
    INC A
    CP 4
    JR C, .sp_s
    LD A, 1
    LD (SPIN_DIR), A
    LD A, 3
    JR .sp_s
.sp_dn:
    LD A, (SPIN_VAL)
    DEC A
    CP $FC                  ; -4
    JR NZ, .sp_s
    XOR A
    LD (SPIN_DIR), A
    LD A, $FD               ; -3
.sp_s:
    LD (SPIN_VAL), A
.sp_k:
    LD A, (K_ACT)
    LD HL, OLD_ACT
    CALL EDGE_KEY
    OR A
    RET Z
    ; LAUNCH BALL!
    LD A, (SPIN_VAL)
    ADD A, A
    ADD A, A                ; VX = SPIN_VAL * 4 (4.4 fixed)
    LD (BALL_VX), A
    XOR A
    LD (BALL_XFR), A
    LD (KNOCKED), A
    LD A, 2
    LD (B_STATE), A
    LD A, 2                 ; "BALL ROLLING DOWN THE LANE!!"
    CALL SET_MSG_A
    LD A, 1
    CALL PLAY_SFX
    RET

.st_roll:
    ; Advance ball North (-3px/frame) with gentle hook curve!
    LD A, (BALL_Y)
    SUB 3
    LD (BALL_Y), A
    ; Apply VX to BALL_X (clamped to gutters 82..168; in gutter -> VX=0!)
    LD A, (BALL_X)
    CP 88
    JR C, .in_gut
    CP 162
    JR NC, .in_gut
    LD A, (BALL_XFR)
    LD HL, BALL_VX
    ADD A, (HL)
    LD (BALL_XFR), A
    ; Step X by signed upper nibble of BALL_VX every 4 frames
    LD A, (V_FRAME)
    AND 3
    JR NZ, .chk_pins
    LD A, (SPIN_VAL)
    LD HL, BALL_X
    ADD A, (HL)
    LD (HL), A
    JR .chk_pins
.in_gut:
    XOR A
    LD (SPIN_VAL), A
    LD (BALL_VX), A

.chk_pins:
    ; Check collision against all 10 pins when BALL_Y <= 44!
    LD A, (BALL_Y)
    CP 46
    JR NC, .chk_end
    LD IX, PIN_COORDS
    LD IY, PIN_BITS
    LD B, 10
.cp_l:
    LD A, (IY+0)
    OR A
    JR Z, .cp_nx
    ; Pin center pixel: px = col*8 + 4, py = row*8 + 4
    LD A, (IX+0)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD C, A
    LD A, (BALL_X)
    ADD A, 5                ; ball center X
    SUB C
    BIT 7, A
    JR Z, .dxp
    NEG
.dxp:
    ; Pocket hit radius = 14px (creates realistic chain-reaction Strike on pocket hit!)
    CP 14
    JR NC, .cp_nx
    LD A, (IX+1)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 4
    LD C, A
    LD A, (BALL_Y)
    ADD A, 5
    SUB C
    BIT 7, A
    JR Z, .dyp
    NEG
.dyp:
    CP 10
    JR NC, .cp_nx
    ; KNOCK PIN DOWN!!
    LD (IY+0), 0
    LD HL, KNOCKED
    INC (HL)
    LD A, 2
    CALL PLAY_SFX
.cp_nx:
    INC IX
    INC IX
    INC IY
    DJNZ .cp_l
    CALL SYNC_PINS_TO_PNT

.chk_end:
    LD A, (BALL_Y)
    CP 10
    RET NC
    ; End of throw -> score pins + Strike/Spare bonuses!
    LD A, (KNOCKED)
    LD E, A
    LD D, 0
    LD HL, (TOTAL_SCR)
    ADD HL, DE
    ; Apply pending Strike/Spare bonus!
    LD A, (BONUS_MULT)
    OR A
    JR Z, .nb
    ADD HL, DE              ; +double pin value!
    DEC A
    LD (BONUS_MULT), A
.nb:
    LD (TOTAL_SCR), HL
    LD A, (FRAME_PINS)
    ADD A, E
    LD (FRAME_PINS), A

    LD A, (BALL_NO)
    CP 1
    JR NZ, .b2_end
    ; Ball 1: Check STRIKE (all 10 down!)
    LD A, (FRAME_PINS)
    CP 10
    JR NZ, .to_b2
    LD HL, STRIKE_CNT
    INC (HL)
    LD A, 2
    LD (BONUS_MULT), A
    LD A, 3                 ; "STRIKE!! X !! PERFECT POCKET HIT!!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    LD A, 2
    LD (BALL_NO), A         ; Advance frame after pause!
    JR .go_pause
.to_b2:
    LD A, 2
    LD (BALL_NO), A
    LD A, (KNOCKED)
    OR A
    LD A, 5                 ; "GUTTER BALL!! TRY FOR THE SPARE!"
    JR Z, .m_b2
    LD A, 6                 ; "BALL 2 — PICK UP THE SPARE!!"
.m_b2:
    CALL SET_MSG_A
    JR .go_pause

.b2_end:
    LD A, (FRAME_PINS)
    CP 10
    JR NZ, .b2_op
    LD A, 1
    LD (BONUS_MULT), A
    LD A, 4                 ; "SPARE!! / !! CLEAN PICKUP!"
    CALL SET_MSG_A
    LD A, 4
    CALL PLAY_SFX
    JR .go_pause
.b2_op:
    LD A, 7                 ; "OPEN FRAME — NEXT FRAME READY!"
    CALL SET_MSG_A

.go_pause:
    LD A, 3
    LD (B_STATE), A
    LD A, 36
    LD (PAUSE_TMR), A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET

.st_pause:
    LD HL, PAUSE_TMR
    DEC (HL)
    RET NZ
    ; If BALL_NO == 2 and FRAME_PINS < 10 and we haven't rolled Ball 2 yet -> reset ball only!
    LD A, (BALL_NO)
    CP 2
    JR NZ, .nx_fr
    LD A, (FRAME_PINS)
    CP 10
    JR Z, .nx_fr
    ; Check if we just finished Ball 1 (MSG_ID == 5 or 6) -> roll Ball 2 on remaining pins!
    LD A, (MSG_ID)
    CP 5
    JR Z, .roll_b2
    CP 6
    JR Z, .roll_b2
.nx_fr:
    LD A, (FRAME_NO)
    CP 10
    JR NC, .bw_over
    INC A
    LD (FRAME_NO), A
    LD A, 1
    LD (BALL_NO), A
    CALL RESET_PINS_RACK
    LD A, 0                 ; "POSITION WITH [L/R], PRESS [Z] TO AIM & ROLL!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    SET 1, (HL)
    RET
.roll_b2:
    CALL RESET_BALL_START
    LD HL, HUD_DIRTY
    SET 1, (HL)
    RET
.bw_over:
    LD A, 4
    LD (B_STATE), A
    LD A, 8                 ; "10 FRAMES COMPLETE!! PRESS [R] FOR NEW GAME!"
    CALL SET_MSG_A
    LD HL, HUD_DIRTY
    SET 0, (HL)
    RET

UPDATE_SAT:
    LD IY, RAM_SAT
    ; Sprite 0: Bowling Ball (Dark Blue / Magenta / Cyan bright ball!)
    LD A, (BALL_Y)
    LD (IY+0), A
    LD A, (BALL_X)
    LD (IY+1), A
    LD (IY+2), 0
    LD (IY+3), 5            ; Bright Blue Ball!

    ; Sprite 1: Oscillating Spin/Aim Arrow during state 0/1!
    LD A, (B_STATE)
    CP 2
    JR NC, .ah_h
    LD (IY+4), 96
    LD A, (SPIN_VAL)
    ADD A, A
    ADD A, A
    LD HL, BALL_X
    ADD A, (HL)
    LD (IY+5), A
    LD (IY+6), 4
    LD (IY+7), 8            ; Bright Red Aim Arrow!
    JR .sat_e
.ah_h:
    LD (IY+4), 208
.sat_e:
    LD (IY+8), $D0
    RET

; 10-Pin Triangular Rack Coordinates (tile col, tile row):
;   Row 1 (back 4): 12, 14, 17, 19
;   Row 2 (mid 3) : 13, 15, 18
;   Row 3 (2)     : 14, 17
;   Row 4 (head 1): 15
PIN_COORDS:
    DB 15, 4
    DB 14, 3,  17, 3
    DB 13, 2,  15, 2,  18, 2
    DB 12, 1,  14, 1,  17, 1,  19, 1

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
    JP NZ, BW_R17
    BIT 1, (HL)
    JP NZ, BW_R18
    BIT 2, (HL)
    JP NZ, BW_R20L
    BIT 3, (HL)
    JP NZ, BW_R20R
    RET
BW_R17:
    RES 0, (HL)
    LD HL, TPL_R17_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (FRAME_NO)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 3
    CALL FMT2_TO_DE
    LD HL, (TOTAL_SCR)
    LD DE, LINE_STR + 13
    CALL FMT3_TO_DE
    LD A, (STRIKE_CNT)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 23
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 52*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
BW_R18:
    RES 1, (HL)
    LD HL, TPL_R18_DYN
    LD DE, LINE_STR
    LD BC, 33
    LDIR
    LD A, (BALL_NO)
    ADD A, '0'
    LD (LINE_STR + 5), A
    LD A, (FRAME_PINS)
    LD L, A
    LD H, 0
    LD DE, LINE_STR + 14
    CALL FMT2_TO_DE
    LD HL, LINE_STR
    LD B, 16
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 84*8
    LD (HUD_JOB_OFF), HL
    LD A, 128
    LD (HUD_JOB_LEN), A
    RET
BW_R20L:
    RES 2, (HL)
    CALL GET_MSG_HL
    LD B, 14
    CALL PACK_STR4_TO_RAM
    LD HL, VRAM_PGT2 + 112*8
    LD (HUD_JOB_OFF), HL
    LD A, 112
    LD (HUD_JOB_LEN), A
    RET
BW_R20R:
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
FMT2_TO_DE:
    PUSH IX
    PUSH DE
    POP IX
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
READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 3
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
.r2: BIT 7, B
     JR NZ, .r3
     LD A, 1
     LD (K_R), A
.r3:
    LD A, 5
    CALL SNSMAT
    BIT 7, A
    JR NZ, .r4
    LD A, 1
    LD (K_ACT), A
.r4:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    RET NZ
    LD A, 1
    LD (K_RST), A
    RET
PLAY_SFX:
    LD (SFX_TYPE), A
    LD A, 8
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
    ADD A, $22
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

STR_R17_STATIC: DB "BOWLING FR:01/10 SCR:000  STRK:00                       ", 0
STR_R18_STATIC: DB "LANE  : BALL 1/2 PINS:00/10  [10-FR]                    ", 0
TPL_R17_DYN:    DB "FR:01/10 SCR:000  STRK:00       ", 0
TPL_R18_DYN:    DB "BALL 1/2 PINS:00/10  [10-FR]    ", 0
STR_CTRL:       DB "L/R:POSITION   [Z/SPACE]:AIM SPIN -> ROLL   [R]:NEW GAME", 0

MSG_PTRS:       DW M_0, M_1, M_2, M_3, M_4, M_5, M_6, M_7, M_8
M_0:            DB "MOVE WITH [L/R], PRESS [Z/SPACE] TO SET HOOK AIM!       ", 0
M_1:            DB "AIM ARROW SWEEPING!! PRESS [Z/SPACE] TO LAUNCH BALL!    ", 0
M_2:            DB "BALL ROLLING DOWN THE MAPLE LANE!!                      ", 0
M_3:            DB "STRIKE!! [X] !! PERFECT 10-PIN POCKET SMASH!!           ", 0
M_4:            DB "SPARE!! [/] !! ALL 10 PINS CLEARED IN TWO BALLS!        ", 0
M_5:            DB "GUTTER BALL!! TRY TO PICK UP THE SPARE ON BALL 2!       ", 0
M_6:            DB "NICE ROLL!! LINE UP BALL 2 TO CLEAR REMAINING PINS!     ", 0
M_7:            DB "OPEN FRAME!! RACKING FRESH 10 PINS FOR NEXT FRAME!      ", 0
M_8:            DB "10 FRAMES COMPLETE!! PRESS [R] TO BOWL A NEW GAME!      ", 0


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
DATA_PGT:       INCBIN "build/wave11_assets/bw_pgt.bin"
DATA_PCT:       INCBIN "build/wave11_assets/bw_pct.bin"
DATA_PGT2:      INCBIN "build/wave11_assets/bw_pgt2.bin"
DATA_PCT2:      INCBIN "build/wave11_assets/bw_pct2.bin"
DATA_SGT:       INCBIN "build/wave11_assets/bw_sgt.bin"
DATA_FONT4:     INCBIN "build/wave11_assets/font4x8.bin"
DATA_FONT4_R:   INCBIN "build/wave11_assets/font4x8_r.bin"
DATA_LANE:      INCBIN "build/wave11_assets/bw_lane.bin"
