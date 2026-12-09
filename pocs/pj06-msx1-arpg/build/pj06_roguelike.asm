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

RAM_PNT     EQU $C000       ; 768B ($C000..$C2FF)
RAM_MAP     EQU $C300       ; 396B ($C300..$C48B) 22x18: 0=WALL, 1=FLOOR, 2=STAIRS
RAM_VIS     EQU $C500       ; 396B ($C500..$C68B) 0=UNSEEN, 1=EXPLORED, 2=VISIBLE
RAM_ITEM    EQU $C700       ; 396B ($C700..$C88B)

; 8 Monster Slots (8 x 8B = 64B @ $C900..$C93F):
;   +0: active, +1: mtype, +2: x, +3: y, +4: hp, +5: atk, +6: xp_val, +7: max_hp
MON_TBL     EQU $C900
MAX_MONS    EQU 8

ROOM_CX     EQU $C950       ; 8B

; Live Minimap Dynamic VRAM Staging Buffers (30 tiles x 8B = 240B each)
MM_PGT      EQU $CB00       ; 240B ($CB00..$CBEF)
MM_PCT      EQU $CC00       ; 240B ($CC00..$CCEF)

; Half-Width 4x8 Text Tile Staging Buffer (max 28 tiles x 8B = 224B!)
TXT_PGT_BUF EQU $CD00       ; 224B ($CD00..$CDDF)
LINE_BUF    EQU $CE00       ; 64B ASCII formatting scratchpad for 18-char / 56-char lines!

; 3-Line Scrolling 56-Character Battle Log ($CE40..$CEFF, 60B each!)
LOG_LINE1   EQU $CE40       ; 60B newest (Bright White)
LOG_LINE2   EQU $CE80       ; 60B previous (Soft Gray)
LOG_LINE3   EQU $CEC0       ; 60B oldest (Calm Blue-Gray)

POP0_TMR    EQU $C960
POP0_X      EQU $C961
POP0_Y      EQU $C962
POP0_PAT    EQU $C963
POP0_COL    EQU $C964
POP1_TMR    EQU $C968
POP1_X      EQU $C969
POP1_Y      EQU $C96A
POP1_PAT    EQU $C96B
POP1_COL    EQU $C96C

V_FRAME     EQU $C980
G_MODE      EQU $C982       ; 0=TITLE, 1=PLAY, 2=DEAD
G_FLOOR     EQU $C983
G_TURN      EQU $C984       ; 2B
RNG_SEED    EQU $C986       ; 2B

PL_X        EQU $C988
PL_Y        EQU $C989
PL_HP       EQU $C98A
PL_MHP      EQU $C98B
PL_ATK      EQU $C98C
PL_LV       EQU $C98D
PL_XP       EQU $C98E
PL_FOOD     EQU $C98F
PL_GOLD     EQU $C990       ; 2B
PL_POTS     EQU $C992
PL_SCRS     EQU $C993
TGT_MID     EQU $C994
STAIRS_X    EQU $C995
STAIRS_Y    EQU $C996

HIT_TMR     EQU $C998
HIT_X       EQU $C999
HIT_Y       EQU $C99A
NOVA_TMR    EQU $C99B

G_DIRTY     EQU $C9E4
SFX_TMR     EQU $C9E5
SFX_TYPE    EQU $C9E6

K_L         EQU $C9F0
K_R         EQU $C9F1
K_U         EQU $C9F2
K_D         EQU $C9F3
K_A         EQU $C9F4
K_P         EQU $C9F5
K_S         EQU $C9F6
K_ESC       EQU $C9F7
OLD_L       EQU $C9F8
OLD_R       EQU $C9F9
OLD_U       EQU $C9FA
OLD_D       EQU $C9FB
OLD_A       EQU $C9FC
OLD_P       EQU $C9FD
OLD_S       EQU $C9FE
OLD_ESC     EQU $C9FF

TMP_0       EQU $CA00
TMP_1       EQU $CA01
TMP_2       EQU $CA02
TMP_3       EQU $CA03
TMP_4       EQU $CA04
TMP_5       EQU $CA05
TMP_6       EQU $CA06
TMP_7       EQU $CA07
PK_SRC      EQU $CA08       ; 2B
PK_DST      EQU $CA0A       ; 2B
PK_CNT      EQU $CA0C       ; 1B
NUM_STR     EQU $CA10       ; 8B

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

    ; Load shared dungeon PGT to all 3 banks, and specialized per-bank PCTs!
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

    LD HL, DATA_PCT0
    LD DE, VRAM_PCT0
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT1
    LD DE, VRAM_PCT1
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM

    LD HL, DATA_SGT
    LD DE, VRAM_SGT
    LD BC, 240
    CALL VDP_LDIRVM

    ; Pre-render static 52-char Controls Legend into Bank 2 tiles 230..255!
    LD HL, STR_CTRL_BAR
    LD DE, VRAM_PGT2 + 230*8
    LD B, 26
    CALL RENDER_4X8_VRAM

    CALL PSG_INIT
    EI

    LD HL, POP0_TMR
    LD DE, POP0_TMR + 1
    LD BC, $9F
    LD (HL), 0
    LDIR
    LD HL, $5A37
    LD (RNG_SEED), HL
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
    LD A, (NOVA_TMR)
    OR A
    JR Z, .no_nv
    DEC A
    LD (NOVA_TMR), A
.no_nv:
    LD A, (POP0_TMR)
    OR A
    JR Z, .no_p0
    DEC A
    LD (POP0_TMR), A
.no_p0:
    LD A, (POP1_TMR)
    OR A
    JR Z, .no_p1
    DEC A
    LD (POP1_TMR), A
.no_p1:
    CALL UPDATE_SAT
    LD A, (G_DIRTY)
    OR A
    JR Z, .nd
    XOR A
    LD (G_DIRTY), A
    CALL UPDATE_MINIMAP
    CALL RENDER_RL_PNT
    DI
    CALL UPLOAD_MINIMAP_VRAM
    CALL UPLOAD_ALL_4X8_HUD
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
    CALL DEAD_UPDATE
    JR .sn
.mt:
    CALL TITLE_UPDATE
    JR .sn
.mp:
    CALL PLAY_UPDATE
.sn:
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; TRUE 4x8 HALF-WIDTH BITMAP PACKER & VRAM UPLOADER (2 CHARS PER 8x8 TILE!)
; Input: HL = null-terminated ASCII string, DE = VRAM PGT dest, B = tile count (<=28)
; Uses TXT_PGT_BUF ($CD00) and DATA_FONT4 ($8000+...)!
; ============================================================================
RENDER_4X8_VRAM:
    PUSH IX
    LD (PK_SRC), HL
    LD (PK_DST), DE
    LD A, B
    LD (PK_CNT), A
    LD IX, TXT_PGT_BUF      ; destination tile buffer
    XOR A
    LD (TMP_6), A           ; 1 = hit NUL terminator -> emit spaces!

.t_lp:
    PUSH BC
    CALL NEXT_CH4           ; A = left char (0..63)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT4
    ADD HL, DE
    PUSH HL                 ; stack: left glyph ptr

    CALL NEXT_CH4           ; A = right char (0..63)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT4
    ADD HL, DE              ; HL = right glyph ptr
    POP DE                  ; DE = left glyph ptr

    ; Pack 8 scanlines: out = (*DE) | ((*HL) >> 4)!
    LD B, 8
.sl_lp:
    LD A, (HL)
    RRCA
    RRCA
    RRCA
    RRCA
    AND $0F
    LD C, A
    LD A, (DE)
    OR C
    LD (IX+0), A
    INC IX
    INC HL
    INC DE
    DJNZ .sl_lp

    POP BC
    DJNZ .t_lp

    ; Upload PK_CNT * 8 bytes from TXT_PGT_BUF to PK_DST in VRAM!
    LD A, (PK_CNT)
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD B, H
    LD C, L
    LD HL, TXT_PGT_BUF
    LD DE, (PK_DST)
    CALL VDP_LDIRVM
    POP IX
    RET

NEXT_CH4:
    LD A, (TMP_6)
    OR A
    JR NZ, .nc_sp
    LD HL, (PK_SRC)
    LD A, (HL)
    OR A
    JR Z, .nc_nul
    INC HL
    LD (PK_SRC), HL
    SUB 32
    CP 64
    RET C
.nc_sp:
    XOR A                   ; space (code 32 - 32 = 0)
    RET
.nc_nul:
    LD A, 1
    LD (TMP_6), A
    XOR A
    RET

; ============================================================================
; 3-LINE SCROLLING 56-CHARACTER MESSAGE LOG (PUSH_LOG shifts 2->3, 1->2, new->1)
; ============================================================================
CLEAR_LOGS:
    XOR A
    LD (LOG_LINE1), A
    LD (LOG_LINE2), A
    LD (LOG_LINE3), A
    RET

PUSH_LOG:
    PUSH HL
    LD HL, LOG_LINE2
    LD DE, LOG_LINE3
    LD BC, 58
    LDIR
    LD HL, LOG_LINE1
    LD DE, LOG_LINE2
    LD BC, 58
    LDIR
    POP HL
    LD DE, LOG_LINE1
    LD B, 56
.pl_lp:
    LD A, (HL)
    LD (DE), A
    OR A
    RET Z
    INC HL
    INC DE
    DJNZ .pl_lp
    XOR A
    LD (DE), A
    RET

; ============================================================================
; LINE_BUF STRING BUILDER HELPERS (FOR 18-CHAR HIGH-DENSITY RIGHT PANEL!)
; ============================================================================
LB_CLEAR:
    LD HL, LINE_BUF
    LD DE, LINE_BUF + 1
    LD BC, 20
    LD (HL), ' '
    LDIR
    XOR A
    LD (LINE_BUF + 18), A
    RET

; Copy null-terminated string HL into LINE_BUF + A
LB_STR:
    LD E, A
    LD D, 0
    PUSH HL
    LD HL, LINE_BUF
    ADD HL, DE
    EX DE, HL               ; DE = LINE_BUF + offset
    POP HL
.ls_lp:
    LD A, (HL)
    OR A
    RET Z
    LD (DE), A
    INC HL
    INC DE
    JR .ls_lp

; Write 2-digit number (value in C) into LINE_BUF + A
LB_DEC2:
    PUSH AF
    LD L, C
    LD H, 0
    CALL FMT_DEC4
    POP AF
    LD HL, NUM_STR + 2
    JR LB_STR

; Write 3-digit number (value in C) into LINE_BUF + A
LB_DEC3:
    PUSH AF
    LD L, C
    LD H, 0
    CALL FMT_DEC4
    POP AF
    LD HL, NUM_STR + 1
    JR LB_STR

; Write 4-digit number (value in HL) into LINE_BUF + A
LB_DEC4:
    PUSH AF
    CALL FMT_DEC4
    POP AF
    LD HL, NUM_STR
    JR LB_STR

; ============================================================================
; RENDER & UPLOAD ALL HIGH-DENSITY 4x8 RIGHT PANEL + 3-LINE LOG TO VRAM!
; ============================================================================
UPLOAD_ALL_4X8_HUD:
    ; --- BANK 0 ROW 0 (tiles 128..136): "FLOOR:B01F   LV:01" ---
    CALL LB_CLEAR
    LD HL, H_FLR
    XOR A
    CALL LB_STR
    LD A, (G_FLOOR)
    LD C, A
    LD A, 7
    CALL LB_DEC2
    LD A, 'F'
    LD (LINE_BUF + 9), A
    LD HL, H_LV
    LD A, 13
    CALL LB_STR
    LD A, (PL_LV)
    LD C, A
    LD A, 16
    CALL LB_DEC2
    LD HL, LINE_BUF
    LD DE, VRAM_PGT0 + 128*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; --- BANK 0 ROW 7 (tiles 137..145): "HP:20/20    ATK:04" ---
    CALL LB_CLEAR
    LD HL, H_HP
    XOR A
    CALL LB_STR
    LD A, (PL_HP)
    LD C, A
    LD A, 3
    CALL LB_DEC2
    LD A, '/'
    LD (LINE_BUF + 5), A
    LD A, (PL_MHP)
    LD C, A
    LD A, 6
    CALL LB_DEC2
    LD HL, H_ATK
    LD A, 12
    CALL LB_STR
    LD A, (PL_ATK)
    LD C, A
    LD A, 16
    CALL LB_DEC2
    LD HL, LINE_BUF
    LD DE, VRAM_PGT0 + 137*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; --- BANK 1 ROW 8 (tiles 128..136): "FOOD:099    XP:000" ---
    CALL LB_CLEAR
    LD HL, H_FD
    XOR A
    CALL LB_STR
    LD A, (PL_FOOD)
    LD C, A
    LD A, 5
    CALL LB_DEC3
    LD HL, H_XP
    LD A, 12
    CALL LB_STR
    LD A, (PL_XP)
    LD C, A
    LD A, 15
    CALL LB_DEC3
    LD HL, LINE_BUF
    LD DE, VRAM_PGT1 + 128*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; --- BANK 1 ROW 9 (tiles 137..145): "GOLD:0000  TRN:000" ---
    CALL LB_CLEAR
    LD HL, H_GLD
    XOR A
    CALL LB_STR
    LD HL, (PL_GOLD)
    LD A, 5
    CALL LB_DEC4
    LD HL, H_TRN
    LD A, 11
    CALL LB_STR
    LD HL, (G_TURN)
    CALL FMT_DEC4
    LD HL, NUM_STR + 1
    LD A, 15
    CALL LB_STR
    LD HL, LINE_BUF
    LD DE, VRAM_PGT1 + 137*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; --- BANK 1 ROW 10 (tiles 146..154): "POTION:1  SCROLL:1" ---
    CALL LB_CLEAR
    LD HL, H_POT
    XOR A
    CALL LB_STR
    LD A, (PL_POTS)
    ADD A, '0'
    LD (LINE_BUF + 7), A
    LD HL, H_SCR
    LD A, 10
    CALL LB_STR
    LD A, (PL_SCRS)
    ADD A, '0'
    LD (LINE_BUF + 17), A
    LD HL, LINE_BUF
    LD DE, VRAM_PGT1 + 146*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; --- BANK 1 ROW 12 (tiles 155..161, 14 chars): "TARGET FOE:   " ---
    LD HL, H_TFOE
    LD DE, VRAM_PGT1 + 155*8
    LD B, 7
    CALL RENDER_4X8_VRAM

    ; --- BANK 1 ROWS 13..15: LIVE TARGET FOE STATS ---
    LD A, (TGT_MID)
    CP MAX_MONS
    JP NC, .hud_nofoe
    CALL GET_MON_IX

    ; Row 13 (tiles 162..170): "<NAME>   IN SIGHT" / "SLAIN!  "
    CALL LB_CLEAR
    LD A, (IX+1)
    LD E, A
    LD D, 0
    LD HL, MON_NAME_TBL
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE
    ADD HL, DE              ; *9
    XOR A
    CALL LB_STR
    LD A, (IX+0)
    OR A
    LD HL, H_SIGHT
    JR NZ, .hf_s
    LD HL, H_SLAIN
.hf_s:
    LD A, 10
    CALL LB_STR
    LD HL, LINE_BUF
    LD DE, VRAM_PGT1 + 162*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; Row 14 (tiles 171..179): "HP:05/05    ATK:02"
    CALL LB_CLEAR
    LD HL, H_HP
    XOR A
    CALL LB_STR
    LD C, (IX+4)
    LD A, 3
    CALL LB_DEC2
    LD A, '/'
    LD (LINE_BUF + 5), A
    LD C, (IX+7)
    LD A, 6
    CALL LB_DEC2
    LD HL, H_ATK
    LD A, 12
    CALL LB_STR
    LD C, (IX+5)
    LD A, 16
    CALL LB_DEC2
    LD HL, LINE_BUF
    LD DE, VRAM_PGT1 + 171*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; Row 15 (tiles 180..188): "REWARD:+04XP  D:01"
    CALL LB_CLEAR
    LD HL, H_REW
    XOR A
    CALL LB_STR
    LD C, (IX+6)
    LD A, 8
    CALL LB_DEC2
    LD HL, H_XPD
    LD A, 10
    CALL LB_STR
    ; Compute Manhattan dist to target foe!
    LD A, (PL_X)
    SUB (IX+2)
    JR NC, .hd_x
    NEG
.hd_x:
    LD D, A
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .hd_y
    NEG
.hd_y:
    ADD A, D
    LD C, A
    LD A, 16
    CALL LB_DEC2
    LD HL, LINE_BUF
    LD DE, VRAM_PGT1 + 180*8
    LD B, 9
    CALL RENDER_4X8_VRAM
    JR .hud_b2

.hud_nofoe:
    LD HL, H_NF1
    LD DE, VRAM_PGT1 + 162*8
    LD B, 9
    CALL RENDER_4X8_VRAM
    LD HL, H_NF2
    LD DE, VRAM_PGT1 + 171*8
    LD B, 9
    CALL RENDER_4X8_VRAM
    LD HL, H_NF3
    LD DE, VRAM_PGT1 + 180*8
    LD B, 9
    CALL RENDER_4X8_VRAM

.hud_b2:
    ; --- BANK 2 ROW 16 (tiles 128..136): "FOES LEFT ON FL:06" ---
    CALL LB_CLEAR
    LD HL, H_FLEFT
    XOR A
    CALL LB_STR
    LD IX, MON_TBL
    LD B, MAX_MONS
    LD C, 0
.fc_lp:
    LD A, (IX+0)
    OR A
    JR Z, .fc_n
    INC C
.fc_n:
    LD DE, 8
    ADD IX, DE
    DJNZ .fc_lp
    LD A, 16
    CALL LB_DEC2
    LD HL, LINE_BUF
    LD DE, VRAM_PGT2 + 128*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; --- BANK 2 ROW 17 (tiles 137..145): "STAIRS [>] FOUND! " / "SEEKING" ---
    LD A, (STAIRS_X)
    LD B, A
    LD A, (STAIRS_Y)
    LD C, A
    CALL CELL_IDX_BC
    LD HL, RAM_VIS
    ADD HL, DE
    LD A, (HL)
    OR A
    LD HL, H_ST_F
    JR NZ, .hs_o
    LD HL, H_ST_S
.hs_o:
    LD DE, VRAM_PGT2 + 137*8
    LD B, 9
    CALL RENDER_4X8_VRAM

    ; --- BANK 2 ROWS 19, 20, 21: 3-LINE 56-CHAR SCROLLING BATTLE LOG! ---
    LD HL, LOG_LINE1
    LD DE, VRAM_PGT2 + 146*8
    LD B, 28
    CALL RENDER_4X8_VRAM
    LD HL, LOG_LINE2
    LD DE, VRAM_PGT2 + 174*8
    LD B, 28
    CALL RENDER_4X8_VRAM
    LD HL, LOG_LINE3
    LD DE, VRAM_PGT2 + 202*8
    LD B, 28
    CALL RENDER_4X8_VRAM
    RET

; ============================================================================
; GAME INIT & CORE LOGIC
; ============================================================================
ENTER_TITLE:
    CALL INIT_NEW_RUN
    XOR A
    LD (G_MODE), A
    CALL CLEAR_LOGS
    LD HL, STR_L_TTL3
    CALL PUSH_LOG
    LD HL, STR_L_TTL2
    CALL PUSH_LOG
    LD HL, STR_L_TTL1
    CALL PUSH_LOG
    LD A, 1
    LD (G_DIRTY), A
    RET

START_RUN:
    LD A, (V_FRAME)
    LD HL, (RNG_SEED)
    XOR L
    OR 1
    LD L, A
    LD (RNG_SEED), HL
    CALL INIT_NEW_RUN
    LD A, 1
    LD (G_MODE), A
    CALL CLEAR_LOGS
    LD HL, STR_L_ST2
    CALL PUSH_LOG
    LD HL, STR_L_ST1
    CALL PUSH_LOG
    LD A, 1
    LD (G_DIRTY), A
    RET

INIT_NEW_RUN:
    LD A, 1
    LD (G_FLOOR), A
    LD HL, 0
    LD (G_TURN), HL
    LD (PL_GOLD), HL
    LD A, 20
    LD (PL_HP), A
    LD (PL_MHP), A
    LD A, 4
    LD (PL_ATK), A
    LD A, 1
    LD (PL_LV), A
    XOR A
    LD (PL_XP), A
    LD (HIT_TMR), A
    LD (NOVA_TMR), A
    LD (POP0_TMR), A
    LD (POP1_TMR), A
    LD A, $FF
    LD (TGT_MID), A
    LD A, 99
    LD (PL_FOOD), A
    LD A, 1
    LD (PL_POTS), A
    LD (PL_SCRS), A
    CALL GEN_FLOOR
    RET

SPAWN_POP0:
    LD A, 24
    LD (POP0_TMR), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (POP0_X), A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD (POP0_Y), A
    LD A, D
    LD (POP0_PAT), A
    LD A, E
    LD (POP0_COL), A
    RET

SPAWN_POP1:
    LD A, 24
    LD (POP1_TMR), A
    LD A, B
    ADD A, A
    ADD A, A
    ADD A, A
    LD (POP1_X), A
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    LD (POP1_Y), A
    LD A, D
    LD (POP1_PAT), A
    LD A, E
    LD (POP1_COL), A
    RET

RAND8:
    PUSH DE
    LD HL, (RNG_SEED)
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, HL
    ADD HL, DE
    LD DE, $371D
    ADD HL, DE
    LD (RNG_SEED), HL
    LD A, H
    POP DE
    RET

CELL_IDX_BC:
    LD L, C
    LD H, 0
    ADD HL, HL
    LD E, L
    LD D, H
    ADD HL, HL
    ADD HL, DE
    EX DE, HL
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, DE
    LD E, B
    LD D, 0
    ADD HL, DE
    EX DE, HL
    RET

GEN_FLOOR:
    LD HL, RAM_MAP
    LD DE, RAM_MAP + 1
    LD BC, 395
    LD (HL), 0
    LDIR
    LD HL, RAM_VIS
    LD DE, RAM_VIS + 1
    LD BC, 395
    LD (HL), 0
    LDIR
    LD HL, RAM_ITEM
    LD DE, RAM_ITEM + 1
    LD BC, 395
    LD (HL), 0
    LDIR
    LD HL, MON_TBL
    LD DE, MON_TBL + 1
    LD BC, 63
    LD (HL), 0
    LDIR
    LD A, $FF
    LD (TGT_MID), A

    LD B, 0
.rm_lp:
    PUSH BC
    LD A, B
    AND 1
    LD D, 1
    JR Z, .rx0
    LD D, 12
.rx0:
    LD A, B
    AND 2
    LD E, 1
    JR Z, .ry0
    LD E, 10
.ry0:
    CALL RAND8
    AND 1
    ADD A, D
    LD (TMP_0), A
    CALL RAND8
    AND 3
    ADD A, 4
    LD (TMP_2), A
    LD A, (TMP_0)
    LD HL, TMP_2
    ADD A, (HL)
    LD C, A
    LD A, D
    ADD A, 8
    CP C
    JR NC, .w_ok
    SUB (HL)
    LD (TMP_0), A
.w_ok:
    CALL RAND8
    AND 1
    ADD A, E
    LD (TMP_1), A
    CALL RAND8
    AND 1
    ADD A, 4
    LD (TMP_3), A

    LD A, (TMP_2)
    SRL A
    LD HL, TMP_0
    ADD A, (HL)
    LD D, A
    LD A, (TMP_3)
    SRL A
    LD HL, TMP_1
    ADD A, (HL)
    LD E, A
    POP BC
    PUSH BC
    LD A, B
    ADD A, A
    LD L, A
    LD H, 0
    LD BC, ROOM_CX
    ADD HL, BC
    LD (HL), D
    INC HL
    LD (HL), E

    LD A, (TMP_1)
    LD C, A
    LD A, (TMP_3)
    LD (TMP_5), A
.cv_y:
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_2)
    LD (TMP_4), A
.cv_x:
    PUSH BC
    CALL CELL_IDX_BC
    LD HL, RAM_MAP
    ADD HL, DE
    LD (HL), 1
    POP BC
    INC B
    LD HL, TMP_4
    DEC (HL)
    JR NZ, .cv_x
    INC C
    LD HL, TMP_5
    DEC (HL)
    JR NZ, .cv_y

    POP BC
    INC B
    LD A, B
    CP 4
    JP C, .rm_lp

    LD B, 0
    LD C, 1
    CALL CARVE_CORRIDOR_BC
    LD B, 1
    LD C, 3
    CALL CARVE_CORRIDOR_BC
    LD B, 3
    LD C, 2
    CALL CARVE_CORRIDOR_BC
    LD B, 2
    LD C, 0
    CALL CARVE_CORRIDOR_BC

    LD A, (ROOM_CX + 0)
    LD (PL_X), A
    LD A, (ROOM_CX + 1)
    LD (PL_Y), A

    LD A, (ROOM_CX + 6)
    LD (STAIRS_X), A
    LD B, A
    LD A, (ROOM_CX + 7)
    LD (STAIRS_Y), A
    LD C, A
    CALL CELL_IDX_BC
    LD HL, RAM_MAP
    ADD HL, DE
    LD (HL), 2

    LD B, 0
.si_lp:
    PUSH BC
    CALL FIND_FREE_FLOOR
    POP AF
    PUSH AF
    LD HL, ITEM_SPAWN_TBL
    LD C, A
    LD B, 0
    ADD HL, BC
    LD A, (HL)
    LD HL, RAM_ITEM
    ADD HL, DE
    LD (HL), A
    POP BC
    INC B
    LD A, B
    CP 6
    JR C, .si_lp

    LD B, 0
.sm_lp:
    PUSH BC
    CALL FIND_MON_SPOT
    POP AF
    PUSH AF
    PUSH BC
    CALL GET_MON_IX
    POP BC
    LD (IX+0), 1
    LD (IX+2), B
    LD (IX+3), C
    CALL RAND8
    AND 1
    LD B, A
    LD A, (G_FLOOR)
    DEC A
    ADD A, B
    CP 5
    JR C, .mt_ok
    LD A, 4
.mt_ok:
    LD (IX+1), A
    LD E, A
    LD D, 0
    LD HL, MON_HP_TBL
    ADD HL, DE
    LD A, (HL)
    LD (IX+4), A
    LD (IX+7), A
    LD HL, MON_ATK_TBL
    ADD HL, DE
    LD A, (HL)
    LD (IX+5), A
    LD HL, MON_XP_TBL
    ADD HL, DE
    LD A, (HL)
    LD (IX+6), A
    POP BC
    INC B
    LD A, B
    CP 6
    JR C, .sm_lp

    CALL UPDATE_FOV
    CALL REFRESH_TARGET_FOE
    RET

CARVE_CORRIDOR_BC:
    LD A, B
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, ROOM_CX
    ADD HL, DE
    LD A, (HL)
    LD (TMP_0), A
    INC HL
    LD A, (HL)
    LD (TMP_1), A
    LD A, C
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, ROOM_CX
    ADD HL, DE
    LD A, (HL)
    LD (TMP_2), A
    INC HL
    LD A, (HL)
    LD (TMP_3), A
    LD A, (TMP_0)
    LD B, A
    LD A, (TMP_1)
    LD C, A
.cx_lp:
    PUSH BC
    CALL CELL_IDX_BC
    LD HL, RAM_MAP
    ADD HL, DE
    LD (HL), 1
    POP BC
    LD A, (TMP_2)
    CP B
    JR Z, .cy_lp
    JR C, .cx_dec
    INC B
    JR .cx_lp
.cx_dec:
    DEC B
    JR .cx_lp
.cy_lp:
    PUSH BC
    CALL CELL_IDX_BC
    LD HL, RAM_MAP
    ADD HL, DE
    LD (HL), 1
    POP BC
    LD A, (TMP_3)
    CP C
    RET Z
    JR C, .cy_dec
    INC C
    JR .cy_lp
.cy_dec:
    DEC C
    JR .cy_lp

FIND_FREE_FLOOR:
    CALL RAND8
    AND 31
    CP 20
    JR NC, FIND_FREE_FLOOR
    INC A
    LD B, A
    CALL RAND8
    AND 15
    INC A
    LD C, A
    LD A, (PL_X)
    CP B
    JR NZ, .ff1
    LD A, (PL_Y)
    CP C
    JR Z, FIND_FREE_FLOOR
.ff1:
    PUSH BC
    CALL CELL_IDX_BC
    POP BC
    LD HL, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    CP 1
    JR NZ, FIND_FREE_FLOOR
    LD HL, RAM_ITEM
    ADD HL, DE
    LD A, (HL)
    OR A
    JR NZ, FIND_FREE_FLOOR
    RET

FIND_MON_SPOT:
    CALL FIND_FREE_FLOOR
    LD A, (PL_X)
    SUB B
    JR NC, .fmx
    NEG
.fmx:
    LD H, A
    LD A, (PL_Y)
    SUB C
    JR NC, .fmy
    NEG
.fmy:
    ADD A, H
    CP 4
    JR C, FIND_MON_SPOT
    PUSH BC
    CALL FIND_MON_BC
    POP BC
    CP $FF
    JR NZ, FIND_MON_SPOT
    RET

GET_MON_IX:
    ADD A, A
    ADD A, A
    ADD A, A
    LD E, A
    LD D, 0
    LD IX, MON_TBL
    ADD IX, DE
    RET

FIND_MON_BC:
    LD IX, MON_TBL
    XOR A
.fm_lp:
    PUSH AF
    LD A, (IX+0)
    OR A
    JR Z, .fm_n
    LD A, (IX+2)
    CP B
    JR NZ, .fm_n
    LD A, (IX+3)
    CP C
    JR NZ, .fm_n
    POP AF
    RET
.fm_n:
    LD DE, 8
    ADD IX, DE
    POP AF
    INC A
    CP MAX_MONS
    JR C, .fm_lp
    LD A, $FF
    RET

REFRESH_TARGET_FOE:
    LD A, (TGT_MID)
    CP MAX_MONS
    JR NC, .rtf_scan
    CALL GET_MON_IX
    LD A, (IX+0)
    OR A
    JR Z, .rtf_scan
    LD B, (IX+2)
    LD C, (IX+3)
    CALL CELL_IDX_BC
    LD HL, RAM_VIS
    ADD HL, DE
    LD A, (HL)
    CP 2
    RET Z
.rtf_scan:
    LD A, $FF
    LD (TGT_MID), A
    LD A, 99
    LD (TMP_7), A
    LD B, 0
.rtf_lp:
    PUSH BC
    LD A, B
    CALL GET_MON_IX
    LD A, (IX+0)
    OR A
    JR Z, .rtf_n
    LD B, (IX+2)
    LD C, (IX+3)
    CALL CELL_IDX_BC
    LD HL, RAM_VIS
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR NZ, .rtf_n
    LD A, (PL_X)
    SUB (IX+2)
    JR NC, .rdx
    NEG
.rdx:
    LD D, A
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .rdy
    NEG
.rdy:
    ADD A, D
    LD HL, TMP_7
    CP (HL)
    JR NC, .rtf_n
    LD (HL), A
    POP BC
    PUSH BC
    LD A, B
    LD (TGT_MID), A
.rtf_n:
    POP BC
    INC B
    LD A, B
    CP MAX_MONS
    JR C, .rtf_lp
    RET

UPDATE_FOV:
    LD HL, RAM_VIS
    LD BC, 396
.uf_dm:
    LD A, (HL)
    CP 2
    JR NZ, .uf_dn
    LD (HL), 1
.uf_dn:
    INC HL
    DEC BC
    LD A, B
    OR C
    JR NZ, .uf_dm

    LD C, 0
.fv_y:
    LD A, (PL_Y)
    SUB C
    JR NC, .fdy
    NEG
.fdy:
    CP 5
    JR NC, .fv_ny
    LD (TMP_1), A
    LD B, 0
.fv_x:
    LD A, (PL_X)
    SUB B
    JR NC, .fdx
    NEG
.fdx:
    CP 5
    JR NC, .fv_nx
    LD HL, TMP_1
    ADD A, (HL)
    CP 6
    JR NC, .fv_nx
    PUSH BC
    CALL CELL_IDX_BC
    LD HL, RAM_VIS
    ADD HL, DE
    LD (HL), 2
    POP BC
.fv_nx:
    INC B
    LD A, B
    CP 22
    JR C, .fv_x
.fv_ny:
    INC C
    LD A, C
    CP 18
    JR C, .fv_y
    RET

; ============================================================================
; LIVE 22x18 PIXEL-ACCURATE MINIMAP (6x5 DYNAMIC TILES @ 200..229 IN BANK 0)
; ============================================================================
UPDATE_MINIMAP:
    LD HL, MM_PGT
    LD DE, MM_PGT + 1
    LD BC, 239
    LD (HL), 0
    LDIR
    LD HL, MM_PCT
    LD DE, MM_PCT + 1
    LD BC, 239
    LD (HL), $51
    LDIR

    LD C, 0
.my:
    LD B, 0
.mx:
    PUSH BC
    CALL CELL_IDX_BC
    LD HL, RAM_VIS
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, .mnx
    LD (TMP_0), A
    LD HL, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, .mnx
    LD (TMP_1), A

    POP BC
    PUSH BC
    LD A, C
    SRL A
    SRL A
    LD E, A
    ADD A, A
    ADD A, E
    ADD A, A
    LD D, A
    LD A, B
    SRL A
    SRL A
    ADD A, D
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD A, C
    AND 3
    ADD A, A
    LD E, A
    LD D, 0
    ADD HL, DE
    PUSH HL

    LD A, B
    AND 3
    LD E, A
    LD D, 0
    LD HL, MM_MASK2_TBL
    ADD HL, DE
    LD A, (HL)
    LD (TMP_2), A
    LD HL, MM_MASK1_TBL
    ADD HL, DE
    LD A, (HL)
    LD (TMP_3), A

    POP DE
    PUSH DE
    LD HL, MM_PGT
    ADD HL, DE
    LD A, (TMP_3)
    OR (HL)
    LD (HL), A
    LD A, (TMP_0)
    CP 2
    JR NZ, .chk_mm_sp
    LD HL, MM_PCT
    ADD HL, DE
    LD A, (HL)
    CP $51
    JR NZ, .chk_mm_sp
    LD (HL), $E1

.chk_mm_sp:
    POP DE
    POP BC
    PUSH BC
    PUSH DE
    LD A, (PL_X)
    CP B
    JR NZ, .mm_en
    LD A, (PL_Y)
    CP C
    JR NZ, .mm_en
    LD A, $71
    JR .mm_plot2
.mm_en:
    LD A, (TMP_0)
    CP 2
    JR NZ, .mm_st
    PUSH BC
    CALL FIND_MON_BC
    POP BC
    CP $FF
    JR Z, .mm_st
    LD A, $81
    JR .mm_plot2
.mm_st:
    LD A, (TMP_1)
    CP 2
    JR NZ, .mm_pop_end
    LD A, $B1
.mm_plot2:
    LD (TMP_4), A
    POP DE
    PUSH DE
    LD HL, MM_PGT
    ADD HL, DE
    LD A, (TMP_2)
    OR (HL)
    LD (HL), A
    INC HL
    LD A, (TMP_2)
    OR (HL)
    LD (HL), A
    LD HL, MM_PCT
    ADD HL, DE
    INC HL
    LD A, (TMP_4)
    LD (HL), A
.mm_pop_end:
    POP DE

.mnx:
    POP BC
    INC B
    LD A, B
    CP 22
    JP C, .mx
    INC C
    LD A, C
    CP 18
    JP C, .my
    RET

UPLOAD_MINIMAP_VRAM:
    LD HL, MM_PGT
    LD DE, VRAM_PGT0 + 200*8
    LD BC, 240
    CALL VDP_LDIRVM
    LD HL, MM_PCT
    LD DE, VRAM_PCT0 + 200*8
    LD BC, 240
    CALL VDP_LDIRVM
    RET

; ============================================================================
; TURN-BASED PLAYER ACTION & MONSTER AI TURN
; ============================================================================
TITLE_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_RUN
    RET

DEAD_UPDATE:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 4
    CALL PLAY_SFX
    CALL START_RUN
    RET

PLAY_UPDATE:
    LD A, (K_P)
    LD HL, OLD_P
    CALL EDGE_KEY
    OR A
    JR Z, .chk_s
    LD A, (PL_POTS)
    OR A
    JR NZ, .use_pot
    LD HL, STR_L_NOP
    CALL PUSH_LOG
    LD A, 1
    LD (G_DIRTY), A
    RET
.use_pot:
    DEC A
    LD (PL_POTS), A
    LD A, (PL_HP)
    LD B, A
    ADD A, 12
    LD HL, PL_MHP
    CP (HL)
    JR C, .ph_ok
    LD A, (HL)
.ph_ok:
    LD (PL_HP), A
    SUB B
    OR A
    JR NZ, .ph_p
    LD A, 12
.ph_p:
    ADD A, 17
    LD D, A
    LD E, 3
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL SPAWN_POP1
    LD HL, STR_L_POT
    CALL PUSH_LOG
    LD A, 6
    CALL PLAY_SFX
    JP END_PLAYER_TURN

.chk_s:
    LD A, (K_S)
    LD HL, OLD_S
    CALL EDGE_KEY
    OR A
    JR Z, .chk_a
    LD A, (PL_SCRS)
    OR A
    JR NZ, .use_scr
    LD HL, STR_L_NOS
    CALL PUSH_LOG
    LD A, 1
    LD (G_DIRTY), A
    RET
.use_scr:
    DEC A
    LD (PL_SCRS), A
    LD A, 14
    LD (NOVA_TMR), A
    LD A, 5
    CALL PLAY_SFX
    LD B, 0
.sc_lp:
    PUSH BC
    LD A, B
    CALL GET_MON_IX
    LD A, (IX+0)
    OR A
    JR Z, .sc_n
    LD B, (IX+2)
    LD C, (IX+3)
    CALL CELL_IDX_BC
    LD HL, RAM_VIS
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR NZ, .sc_n
    POP AF
    PUSH AF
    LD (TGT_MID), A
    LD B, (IX+2)
    LD C, (IX+3)
    LD D, 9                 ; "-8"
    LD E, 11                ; Amber
    CALL SPAWN_POP0
    LD A, (IX+4)
    SUB 8
    JR Z, .sc_k
    JR C, .sc_k
    LD (IX+4), A
    JR .sc_n
.sc_k:
    LD (IX+4), 0
    LD (IX+0), 0
    LD A, (IX+6)
    CALL GAIN_XP
.sc_n:
    POP BC
    INC B
    LD A, B
    CP MAX_MONS
    JR C, .sc_lp
    LD HL, STR_L_SCR
    CALL PUSH_LOG
    JP END_PLAYER_TURN

.chk_a:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    JR Z, .chk_mv
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL CELL_IDX_BC
    LD HL, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR NZ, .do_wait
    LD HL, G_FLOOR
    INC (HL)
    CALL GEN_FLOOR
    LD HL, STR_L_FLR
    CALL PUSH_LOG
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET
.do_wait:
    LD HL, STR_L_WAIT
    CALL PUSH_LOG
    JP END_PLAYER_TURN

.chk_mv:
    LD D, 0
    LD E, 0
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .mr
    LD D, $FF
    JR .try_step
.mr:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .mu
    LD D, 1
    JR .try_step
.mu:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .md
    LD E, $FF
    JR .try_step
.md:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    RET Z
    LD E, 1

.try_step:
    LD A, (PL_X)
    ADD A, D
    LD B, A
    LD A, (PL_Y)
    ADD A, E
    LD C, A
    LD A, B
    CP 22
    RET NC
    LD A, C
    CP 18
    RET NC
    PUSH BC
    CALL FIND_MON_BC
    POP BC
    CP $FF
    JP NZ, .bump_atk
    PUSH BC
    CALL CELL_IDX_BC
    POP BC
    LD HL, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    OR A
    RET Z
    LD A, B
    LD (PL_X), A
    LD A, C
    LD (PL_Y), A
    LD A, 1
    CALL PLAY_SFX
    LD A, (HL)
    CP 2
    JR NZ, .chk_itm2
    LD HL, STR_L_STR
    CALL PUSH_LOG
.chk_itm2:
    LD HL, RAM_ITEM
    ADD HL, DE
    LD A, (HL)
    OR A
    JP Z, END_PLAYER_TURN
    LD (HL), 0
    CP 1
    JR Z, .pk_g
    CP 2
    JR Z, .pk_p
    CP 3
    JR Z, .pk_f
    CP 4
    JR Z, .pk_s
    LD HL, PL_ATK
    INC (HL)
    INC (HL)
    LD HL, STR_L_SWD
    CALL PUSH_LOG
    LD A, 6
    CALL PLAY_SFX
    JP END_PLAYER_TURN
.pk_g:
    LD HL, (PL_GOLD)
    LD DE, 25
    ADD HL, DE
    LD (PL_GOLD), HL
    LD HL, STR_L_GLD
    CALL PUSH_LOG
    LD A, 2
    CALL PLAY_SFX
    JP END_PLAYER_TURN
.pk_p:
    LD A, (PL_POTS)
    CP 9
    JR NC, .pk_p2
    INC A
    LD (PL_POTS), A
.pk_p2:
    LD HL, STR_L_PKP
    CALL PUSH_LOG
    LD A, 2
    CALL PLAY_SFX
    JP END_PLAYER_TURN
.pk_f:
    LD A, (PL_FOOD)
    ADD A, 40
    CP 99
    JR C, .pk_f2
    LD A, 99
.pk_f2:
    LD (PL_FOOD), A
    LD HL, STR_L_PKF
    CALL PUSH_LOG
    LD A, 6
    CALL PLAY_SFX
    JP END_PLAYER_TURN
.pk_s:
    LD A, (PL_SCRS)
    CP 9
    JR NC, .pk_s2
    INC A
    LD (PL_SCRS), A
.pk_s2:
    LD HL, STR_L_PKS
    CALL PUSH_LOG
    LD A, 2
    CALL PLAY_SFX
    JP END_PLAYER_TURN

.bump_atk:
    LD (TGT_MID), A
    LD A, (IX+2)
    LD (HIT_X), A
    LD A, (IX+3)
    LD (HIT_Y), A
    LD A, 10
    LD (HIT_TMR), A

    LD A, (PL_ATK)
    CP 16
    JR C, .pd_ok
    LD A, 16
.pd_ok:
    INC A
    LD D, A
    LD E, 11
    LD B, (IX+2)
    LD C, (IX+3)
    CALL SPAWN_POP0

    LD A, (PL_ATK)
    LD B, A
    LD A, (IX+4)
    SUB B
    JR Z, .m_kil
    JR C, .m_kil
    LD (IX+4), A
    LD HL, STR_L_HIT
    CALL PUSH_LOG
    LD A, 3
    CALL PLAY_SFX
    JP END_PLAYER_TURN
.m_kil:
    LD (IX+4), 0
    LD (IX+0), 0
    LD HL, STR_L_KIL
    CALL PUSH_LOG
    LD A, 5
    CALL PLAY_SFX
    LD A, (IX+6)
    CALL GAIN_XP
    JP END_PLAYER_TURN

GAIN_XP:
    LD HL, PL_XP
    ADD A, (HL)
    LD (HL), A
    LD A, (PL_LV)
    LD B, A
    ADD A, A
    ADD A, B
    ADD A, A
    ADD A, A
    LD B, A
    LD A, (PL_XP)
    CP B
    RET C
    SUB B
    LD (PL_XP), A
    LD HL, PL_LV
    INC (HL)
    LD A, (PL_MHP)
    ADD A, 4
    CP 99
    JR C, .lv_h
    LD A, 99
.lv_h:
    LD (PL_MHP), A
    LD (PL_HP), A
    LD HL, PL_ATK
    INC (HL)
    LD HL, STR_L_LVL
    CALL PUSH_LOG
    LD A, 6
    CALL PLAY_SFX
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    LD D, 21                ; "+4"
    LD E, 3                 ; Emerald
    CALL SPAWN_POP1
    RET

END_PLAYER_TURN:
    LD HL, (G_TURN)
    INC HL
    LD (G_TURN), HL

    CALL UPDATE_FOV
    CALL MONSTER_AI_TURN

    LD A, (G_MODE)
    CP 2
    JR Z, .ept_dn

    LD A, (G_TURN)
    AND 3
    JR NZ, .ept_rg
    LD A, (PL_FOOD)
    OR A
    JR Z, .starve
    DEC A
    LD (PL_FOOD), A
    JR .ept_rg
.starve:
    LD HL, STR_L_STV
    CALL PUSH_LOG
    LD A, (PL_HP)
    DEC A
    LD (PL_HP), A
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    LD D, 2
    LD E, 8
    CALL SPAWN_POP1
    LD A, (PL_HP)
    OR A
    JR NZ, .ept_dn
    CALL PLAYER_DIED
    JR .ept_dn
.ept_rg:
    LD A, (PL_FOOD)
    CP 26
    JR C, .ept_dn
    LD A, (G_TURN)
    AND 7
    JR NZ, .ept_dn
    LD A, (PL_HP)
    LD HL, PL_MHP
    CP (HL)
    JR NC, .ept_dn
    INC A
    LD (PL_HP), A
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    LD D, 18                ; "+1"
    LD E, 3                 ; Emerald
    CALL SPAWN_POP1
    LD A, 6
    CALL PLAY_SFX
.ept_dn:
    CALL REFRESH_TARGET_FOE
    LD A, 1
    LD (G_DIRTY), A
    RET

MONSTER_AI_TURN:
    LD B, 0
.ma_lp:
    PUSH BC
    LD A, B
    CALL GET_MON_IX
    LD A, (IX+0)
    OR A
    JP Z, .ma_n
    LD A, (PL_X)
    SUB (IX+2)
    JR NC, .adx
    NEG
.adx:
    LD D, A
    LD A, (PL_Y)
    SUB (IX+3)
    JR NC, .ady
    NEG
.ady:
    ADD A, D
    CP 1
    JR Z, .m_atk
    CP 7
    JP NC, .ma_n
    LD B, (IX+2)
    LD C, (IX+3)
    LD A, (PL_X)
    CP B
    JR Z, .try_my
    JR C, .mx_l
    INC B
    JR .chk_mx
.mx_l:
    DEC B
.chk_mx:
    PUSH IX
    CALL MON_CAN_STEP_BC
    POP IX
    OR A
    JR NZ, .do_mv
    LD B, (IX+2)
.try_my:
    LD A, (PL_Y)
    CP C
    JR Z, .ma_n
    JR C, .my_u
    INC C
    JR .chk_my
.my_u:
    DEC C
.chk_my:
    PUSH IX
    CALL MON_CAN_STEP_BC
    POP IX
    OR A
    JR Z, .ma_n
.do_mv:
    LD (IX+2), B
    LD (IX+3), C
    JR .ma_n

.m_atk:
    POP AF
    PUSH AF
    LD (TGT_MID), A
    LD A, (PL_X)
    LD (HIT_X), A
    LD A, (PL_Y)
    LD (HIT_Y), A
    LD A, 10
    LD (HIT_TMR), A

    LD A, (IX+5)
    CP 16
    JR C, .md_ok
    LD A, 16
.md_ok:
    INC A
    LD D, A
    LD E, 8                 ; Crimson
    LD A, (PL_X)
    LD B, A
    LD A, (PL_Y)
    LD C, A
    CALL SPAWN_POP1

    LD B, (IX+5)
    LD A, (PL_HP)
    SUB B
    JR Z, .p_die
    JR C, .p_die
    LD (PL_HP), A
    LD HL, STR_L_DMG
    CALL PUSH_LOG
    LD A, 3
    CALL PLAY_SFX
    JR .ma_n
.p_die:
    XOR A
    LD (PL_HP), A
    CALL PLAYER_DIED
    POP BC
    RET

.ma_n:
    POP BC
    INC B
    LD A, B
    CP MAX_MONS
    JP C, .ma_lp
    RET

MON_CAN_STEP_BC:
    LD A, (PL_X)
    CP B
    JR NZ, .mcs1
    LD A, (PL_Y)
    CP C
    JR Z, .mcs_no
.mcs1:
    PUSH BC
    CALL CELL_IDX_BC
    POP BC
    LD HL, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .mcs_no
    PUSH BC
    CALL FIND_MON_BC
    POP BC
    CP $FF
    JR NZ, .mcs_no
    LD A, 1
    RET
.mcs_no:
    XOR A
    RET

PLAYER_DIED:
    LD A, 2
    LD (G_MODE), A
    LD HL, STR_L_DIE1
    CALL PUSH_LOG
    LD HL, STR_L_DIE2
    CALL PUSH_LOG
    LD A, 5
    CALL PLAY_SFX
    RET

; ============================================================================
; PNT LAYOUT BUILDER (DUNGEON + BORDERS + DYNAMIC 4x8 HUD TILE SLOTS!)
; ============================================================================
; Stamp B sequential tile IDs starting from A at PNT address HL
STAMP_SEQ:
    LD (HL), A
    INC A
    INC HL
    DJNZ STAMP_SEQ
    RET

RENDER_RL_PNT:
    LD HL, RAM_PNT
    LD DE, RAM_PNT + 1
    LD BC, 767
    LD (HL), 0
    LDIR

    ; 1) Stamp 22x18 Dungeon with 3-State Fog of War!
    LD C, 0
.ry:
    LD B, 0
.rx:
    PUSH BC
    CALL CELL_IDX_BC
    LD HL, RAM_VIS
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .st_0
    LD (TMP_0), A

    LD A, (PL_X)
    CP B
    JR NZ, .chk_mn
    LD A, (PL_Y)
    CP C
    JR NZ, .chk_mn
    LD A, 96
    JR .st_a
.chk_mn:
    LD A, (TMP_0)
    CP 2
    JR NZ, .chk_it
    PUSH BC
    PUSH DE
    CALL FIND_MON_BC
    POP DE
    POP BC
    CP $FF
    JR Z, .chk_it
    LD A, (IX+1)
    ADD A, 97
    JR .st_a
.chk_it:
    LD HL, RAM_ITEM
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .chk_mp
    ADD A, 12
    JR .st_a
.chk_mp:
    LD HL, RAM_MAP
    ADD HL, DE
    LD A, (HL)
    CP 2
    JR Z, .st_str
    OR A
    JR Z, .st_wl
    LD A, (TMP_0)
    CP 2
    LD A, 10
    JR Z, .st_a
    LD A, 11
    JR .st_a
.st_wl:
    LD A, (TMP_0)
    CP 2
    LD A, 8
    JR Z, .st_a
    LD A, 9
    JR .st_a
.st_str:
    LD A, 12
    JR .st_a
.st_0:
    XOR A
.st_a:
    POP BC
    PUSH BC
    PUSH AF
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
    POP AF
    LD (HL), A
    POP BC
    INC B
    LD A, B
    CP 22
    JP C, .rx
    INC C
    LD A, C
    CP 18
    JP C, .ry

    ; 2) Window Borders
    LD HL, RAM_PNT + 22
    LD DE, 32
    LD B, 18
.vb_lp:
    LD (HL), 2
    ADD HL, DE
    DJNZ .vb_lp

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

    LD HL, RAM_PNT + 19*32
    LD B, 4
.bb_s:
    LD (HL), 2
    LD DE, 31
    ADD HL, DE
    LD (HL), 2
    INC HL
    DJNZ .bb_s

    ; 3) Stamp Bank 0 Dynamic HUD & Minimap Tiles:
    LD HL, RAM_PNT + 0*32 + 23
    LD A, 128
    LD B, 9
    CALL STAMP_SEQ          ; Row 0: FLOOR/LV

    LD A, 200
    LD (TMP_0), A
    LD C, 1
.mp_y:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 24
    ADD HL, DE
    LD B, 6
    LD A, (TMP_0)
    CALL STAMP_SEQ
    LD (TMP_0), A
    INC C
    LD A, C
    CP 6
    JR C, .mp_y

    ; Row 6 Hairline Divider
    LD HL, RAM_PNT + 6*32 + 23
    LD B, 9
.hd1:
    LD (HL), 1
    INC HL
    DJNZ .hd1

    LD HL, RAM_PNT + 7*32 + 23
    LD A, 137
    LD B, 9
    CALL STAMP_SEQ          ; Row 7: HP/ATK

    ; 4) Stamp Bank 1 Dynamic HUD Tiles (rows 8..15):
    LD HL, RAM_PNT + 8*32 + 23
    LD A, 128
    LD B, 9
    CALL STAMP_SEQ          ; Row 8: FOOD/XP
    LD HL, RAM_PNT + 9*32 + 23
    LD A, 137
    LD B, 9
    CALL STAMP_SEQ          ; Row 9: GOLD/TURN
    LD HL, RAM_PNT + 10*32 + 23
    LD A, 146
    LD B, 9
    CALL STAMP_SEQ          ; Row 10: POTION/SCROLL

    ; Row 11 Hairline Divider
    LD HL, RAM_PNT + 11*32 + 23
    LD B, 9
.hd2:
    LD (HL), 1
    INC HL
    DJNZ .hd2

    LD HL, RAM_PNT + 12*32 + 23
    LD A, 155
    LD B, 7
    CALL STAMP_SEQ          ; Row 12: "TARGET FOE:"
    ; Stamp live 8x8 Monster Portrait Icon at col 30, row 12!
    LD A, (TGT_MID)
    CP MAX_MONS
    JR NC, .no_ic
    CALL GET_MON_IX
    LD A, (IX+1)
    ADD A, 97
    LD (RAM_PNT + 12*32 + 30), A
.no_ic:
    LD HL, RAM_PNT + 13*32 + 23
    LD A, 162
    LD B, 9
    CALL STAMP_SEQ          ; Row 13: Monster Name + Sight
    LD HL, RAM_PNT + 14*32 + 23
    LD A, 171
    LD B, 9
    CALL STAMP_SEQ          ; Row 14: Foe HP/ATK
    LD HL, RAM_PNT + 15*32 + 23
    LD A, 180
    LD B, 9
    CALL STAMP_SEQ          ; Row 15: Reward XP + Dist

    ; 5) Stamp Bank 2 Dynamic HUD & 3-Line 56-Char Battle Log + 52-Char Controls Bar!
    LD HL, RAM_PNT + 16*32 + 23
    LD A, 128
    LD B, 9
    CALL STAMP_SEQ          ; Row 16: Foes Left
    LD HL, RAM_PNT + 17*32 + 23
    LD A, 137
    LD B, 9
    CALL STAMP_SEQ          ; Row 17: Stairs Status

    LD HL, RAM_PNT + 19*32 + 2
    LD A, 146
    LD B, 28
    CALL STAMP_SEQ          ; Row 19: LOG_LINE1 (56 chars!)
    LD HL, RAM_PNT + 20*32 + 2
    LD A, 174
    LD B, 28
    CALL STAMP_SEQ          ; Row 20: LOG_LINE2 (56 chars!)
    LD HL, RAM_PNT + 21*32 + 2
    LD A, 202
    LD B, 28
    CALL STAMP_SEQ          ; Row 21: LOG_LINE3 (56 chars!)
    LD HL, RAM_PNT + 22*32 + 3
    LD A, 230
    LD B, 26
    CALL STAMP_SEQ          ; Row 22: Controls Bar (52 chars!)
    RET

UPDATE_SAT:
    LD HL, VRAM_SAT
    DI
    CALL VDP_SET_WR

    LD A, (POP0_TMR)
    OR A
    JR Z, .s_p1
    LD E, A
    LD D, 0
    LD HL, POP_DY_TBL
    ADD HL, DE
    LD A, (POP0_Y)
    SUB (HL)
    JR NC, .p0y_ok
    XOR A
.p0y_ok:
    DEC A
    OUT (VDP_DATA), A
    LD A, (POP0_X)
    OUT (VDP_DATA), A
    LD A, (POP0_PAT)
    OUT (VDP_DATA), A
    LD A, (POP0_TMR)
    CP 21
    LD A, 15
    JR NC, .p0c
    LD A, (POP0_COL)
.p0c:
    OUT (VDP_DATA), A

.s_p1:
    LD A, (POP1_TMR)
    OR A
    JR Z, .s_ht
    LD E, A
    LD D, 0
    LD HL, POP_DY_TBL
    ADD HL, DE
    LD A, (POP1_Y)
    SUB (HL)
    JR NC, .p1y_ok
    XOR A
.p1y_ok:
    DEC A
    OUT (VDP_DATA), A
    LD A, (POP1_X)
    OUT (VDP_DATA), A
    LD A, (POP1_PAT)
    OUT (VDP_DATA), A
    LD A, (POP1_TMR)
    CP 21
    LD A, 15
    JR NC, .p1c
    LD A, (POP1_COL)
.p1c:
    OUT (VDP_DATA), A

.s_ht:
    LD A, (HIT_TMR)
    OR A
    JR Z, .s_nv
    LD A, (HIT_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (HIT_X)
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 2
    LD A, 8
    JR Z, .hc
    LD A, 15
.hc:
    OUT (VDP_DATA), A

.s_nv:
    LD A, (NOVA_TMR)
    OR A
    JR Z, .s_end
    LD A, (PL_Y)
    ADD A, A
    ADD A, A
    ADD A, A
    DEC A
    OUT (VDP_DATA), A
    LD A, (PL_X)
    ADD A, A
    ADD A, A
    ADD A, A
    OUT (VDP_DATA), A
    LD A, 1
    OUT (VDP_DATA), A
    LD A, (V_FRAME)
    AND 2
    LD A, 11
    JR Z, .nc
    LD A, 8
.nc:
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
    LD A, 4
    CALL SNSMAT
    BIT 5, A
    JR NZ, .r5s
    LD A, 1
    LD (K_P), A
.r5s:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r5z
    LD A, 1
    LD (K_S), A
.r5z:
    BIT 7, B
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
    CP 6
    LD A, 14
    JR Z, .st
    CP 4
    LD A, 16
    JR Z, .st
    CP 5
    LD A, 18
    JR Z, .st
    LD A, 5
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
    JR Z, .s_pk
    CP 3
    JR Z, .s_hit
    CP 4
    JR Z, .s_fan
    CP 5
    JP Z, .s_kil
    CP 6
    JR Z, .s_pikon
    LD A, 0
    LD E, $78
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 6
    CALL PSG_OUT
    RET
.s_pikon:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    CP 9
    LD E, $34
    JR NC, .sp_n
    LD E, $22
.sp_n:
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_pk:
    LD A, 0
    LD E, $3C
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
    PUSH IX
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
    POP IX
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

POP_DY_TBL:
    DB 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 8, 9, 10, 10, 9, 7, 5, 3, 1

MM_MASK2_TBL:   DB $C0, $30, $0C, $03
MM_MASK1_TBL:   DB $80, $20, $08, $02

ITEM_SPAWN_TBL: DB 1, 1, 2, 3, 4, 5
MON_HP_TBL:     DB 5, 6, 9, 12, 16
MON_ATK_TBL:    DB 2, 3, 4,  6,  8
MON_XP_TBL:     DB 4, 6, 9, 14, 22

MON_NAME_TBL:
    DB "SLIME   ", 0
    DB "CAVE BAT", 0
    DB "GOBLIN  ", 0
    DB "SKELETON", 0
    DB "D.KNIGHT", 0

; 18-char Right Panel Labels
H_FLR:          DB "FLOOR:B", 0
H_LV:           DB "LV:", 0
H_HP:           DB "HP:", 0
H_ATK:          DB "ATK:", 0
H_FD:           DB "FOOD:", 0
H_XP:           DB "XP:", 0
H_GLD:          DB "GOLD:", 0
H_TRN:          DB "TRN:", 0
H_POT:          DB "POTION:", 0
H_SCR:          DB "SCROLL:", 0
H_TFOE:         DB "TARGET FOE:   ", 0
H_SIGHT:        DB "IN SIGHT", 0
H_SLAIN:        DB "SLAIN!  ", 0
H_REW:          DB "REWARD:+", 0
H_XPD:          DB "XP  D:", 0
H_NF1:          DB "NO FOE IN SIGHT   ", 0
H_NF2:          DB "EXPLORE CORRIDORS ", 0
H_NF3:          DB "TO REVEAL ROOMS!  ", 0
H_FLEFT:        DB "FOES LEFT ON FL:", 0
H_ST_F:         DB "STAIRS [>] FOUND! ", 0
H_ST_S:         DB "STAIRS [>] SEEKING", 0

; 52-char Controls Bar (Row 22)
STR_CTRL_BAR:   DB "[ARROWS]MOVE/ATK  [Z]WAIT/STAIRS  [P]POT  [S]FIRE", 0

; Rich 56-Char Scrolling Roguelike Battle Log Messages!
STR_L_TTL1:     DB "CRYPT OF THE IRON CROWN - MSX1 TURN-BASED ROGUELIKE", 0
STR_L_TTL2:     DB "PROCEDURAL ROOMS, 3-STATE FOV, MINIMAP & POPUP NUMBERS!", 0
STR_L_TTL3:     DB "PRESS [SPACE] OR [Z] TO ENTER THE DARK CRYPT!", 0
STR_L_ST1:      DB "YOU DESCEND INTO THE CRYPT. TORCHLIGHT PIERCES THE DARK!", 0
STR_L_ST2:      DB "BUMP MONSTERS TO ATTACK. FIND STAIRS [>] TO DESCEND!", 0
STR_L_STR:      DB "FOUND STONE STAIRS DOWN [>]! PRESS [Z] TO DESCEND FLOOR!", 0
STR_L_FLR:      DB "DESCENDED DEEPER! A NEW PROCEDURAL CRYPT AWAITS...", 0
STR_L_WAIT:     DB "YOU WAIT A TURN AND LISTEN IN THE DARKNESS...", 0
STR_L_GLD:      DB "LOOTED A PILE OF ANCIENT COINS! (+25 GOLD)", 0
STR_L_PKP:      DB "PICKED UP AN EMERALD HEALING POTION! ([P] TO DRINK)", 0
STR_L_PKF:      DB "ATE IRON RATION BREAD! RESTORED +40 FOOD!", 0
STR_L_PKS:      DB "FOUND AN ARCANE FIRE NOVA SCROLL! ([S] BLASTS ALL FOES)", 0
STR_L_SWD:      DB "EQUIPPED TEMPERED IRON BLADE! ATTACK POWER +2!", 0
STR_L_POT:      DB "DRANK HEALING POTION! RESTORED +12 HP!", 0
STR_L_NOP:      DB "YOU HAVE NO HEALING POTIONS REMAINING!", 0
STR_L_SCR:      DB "READ FIRE NOVA SCROLL! ALL VISIBLE FOES TAKE 8 DMG!", 0
STR_L_NOS:      DB "YOU HAVE NO FIRE SCROLLS REMAINING!", 0
STR_L_HIT:      DB "STEEL CLASHES! YOU STRIKE THE MONSTER!", 0
STR_L_KIL:      DB "CRITICAL BLOW! MONSTER SLAIN! GAINED EXPERIENCE!", 0
STR_L_LVL:      DB "LEVEL UP!! MAX HP +4, FULL HEAL & ATTACK POWER +1!", 0
STR_L_DMG:      DB "OUCH! THE MONSTER COUNTER-STRIKES YOU!", 0
STR_L_STV:      DB "YOU ARE STARVING! LOST 1 HP - FIND FOOD SOON!", 0
STR_L_DIE1:     DB "YOU HAVE PERISHED IN THE CRYPT OF THE IRON CROWN...", 0
STR_L_DIE2:     DB "PRESS [SPACE] OR [Z] TO GENERATE A NEW DUNGEON!", 0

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
    INCBIN "build/wave2_assets/rl_pgt.bin"
DATA_PCT0:
    INCBIN "build/wave2_assets/rl_pct0.bin"
DATA_PCT1:
    INCBIN "build/wave2_assets/rl_pct1.bin"
DATA_PCT2:
    INCBIN "build/wave2_assets/rl_pct2.bin"
DATA_SGT:
    INCBIN "build/wave2_assets/rl_sgt.bin"
DATA_FONT4:
    INCBIN "build/wave2_assets/rl_font4.bin"
