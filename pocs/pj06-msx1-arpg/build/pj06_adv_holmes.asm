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

; ============================================================================
; RAM MEMORY MAP ($C000..$CFFF)
; ============================================================================
RAM_PNT     EQU $C000       ; 768B ($C000..$C2FF)
TXT_PGT_BUF EQU $C300       ; 256B ($C300..$C3FF) — 4x8 half-width tile packer buffer (30 tiles = 240B!)

V_FRAME     EQU $C400
CUR_LOC     EQU $C402       ; 0=BAKER ST, 1=MANOR, 2=THAMES DOCK, 3=CRIMSON VAULT
MENU_MODE   EQU $C403       ; 0=MAIN COMMANDS (6), 1=MOVE SUBMENU (4), 2=ACCUSE SUBMENU (3)
MENU_CUR    EQU $C404       ; 0..5
; CLUE_FLAGS: bit0=CIPHER, bit1=CLOCK, bit2=MUD, bit3=KEY, bit4=RING
CLUE_FLAGS  EQU $C405
CASE_SOLVED EQU $C406       ; 1 = Mystery Solved!
CUR_DLG     EQU $C407       ; Current Dialogue Page ID (0..20)
SCENE_DIRTY EQU $C408       ; 1 = RLE-decompress new 176x128 scene into VRAM!
DLG_DIRTY   EQU $C409       ; 1 = re-render 5-line 4x8 half-width dialogue into Bank 2 VRAM!
UI_DIRTY    EQU $C40A       ; 1 = re-render PNT (Right Command/Evidence Panel + Headers)!

SFX_TMR     EQU $C410
SFX_TYPE    EQU $C411

K_U         EQU $C420
K_D         EQU $C421
K_A         EQU $C422       ; SPACE / Z (Execute)
K_B         EQU $C423       ; X (Back / Cancel)
K_RKEY      EQU $C424       ; R (New Case)
OLD_U       EQU $C428
OLD_D       EQU $C429
OLD_A       EQU $C42A
OLD_B       EQU $C42B
OLD_R       EQU $C42C

PK_SRC      EQU $C430       ; 2B
PK_DST      EQU $C432       ; 2B
PK_CNT      EQU $C434
TMP_0       EQU $C435
TMP_1       EQU $C436
TMP_6       EQU $C437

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
    LD B, $E0               ; SCREEN 2 (Pure BG, 0 HW sprites needed!)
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

    ; Disable all HW sprites cleanly ($D0 at SAT[0] -> max_spr/line = 0!)
    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    ; Upload Right-Panel UI & Crisp 6x7 Font tiles (180..255 = 76 tiles = 608B) to BOTH Bank 0 & Bank 1!
    LD HL, DATA_UI_PGT
    LD DE, VRAM_PGT0 + 180*8
    LD BC, 76*8
    CALL VDP_LDIRVM
    LD HL, DATA_UI_PCT
    LD DE, VRAM_PCT0 + 180*8
    LD BC, 76*8
    CALL VDP_LDIRVM
    LD HL, DATA_UI_PGT
    LD DE, VRAM_PGT1 + 180*8
    LD BC, 76*8
    CALL VDP_LDIRVM
    LD HL, DATA_UI_PCT
    LD DE, VRAM_PCT1 + 180*8
    LD BC, 76*8
    CALL VDP_LDIRVM

    ; Initialize Bank 2 (Dialogue Window) PGT=0 & Row Colors (Row16=Amber, Row17=Cyan, Row18..21=White, Row22=Brass, Row23=Gray)!
    CALL INIT_BANK2_DLG_VRAM

    CALL PSG_INIT
    EI

    CALL INIT_NEW_CASE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    ; 1) Refresh VRAM Scene (RLE), Bank 2 4x8 Dialogue, and Right Panel PNT on demand!
    DI
    LD A, (SCENE_DIRTY)
    OR A
    JR Z, .no_sc
    XOR A
    LD (SCENE_DIRTY), A
    CALL UPLOAD_CUR_SCENE_RLE
.no_sc:
    LD A, (DLG_DIRTY)
    OR A
    JR Z, .no_dl
    XOR A
    LD (DLG_DIRTY), A
    CALL RENDER_CUR_DLG_BANK2
.no_dl:
    LD A, (UI_DIRTY)
    OR A
    JR Z, .no_ui
    XOR A
    LD (UI_DIRTY), A
    CALL BUILD_FULL_PNT
    CALL BLIT_PNT_FULL
.no_ui:
    EI

    CALL READ_INPUTS
    CALL HANDLE_INPUTS
    CALL SFX_UPDATE
    JP MAIN_LOOP

; ============================================================================
; NEW CASE INITIALIZATION
; ============================================================================
INIT_NEW_CASE:
    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $34
    LD (HL), 0
    LDIR
    LD A, 1
    LD (SCENE_DIRTY), A
    LD (DLG_DIRTY), A
    LD (UI_DIRTY), A
    RET

; ============================================================================
; FAST Z80 RLE DECOMPRESSOR STRAIGHT TO VRAM (DECOMPRESSES 176x128px SCENE!)
; Control byte b:
;   0xFF        -> End of stream
;   bit7=1      -> Repeat next byte ((b & $7F) + 3) times!
;   bit7=0      -> Copy next (b + 1) literal bytes!
; Input: HL = RLE stream in ROM, DE = VRAM destination address
; ============================================================================
RLE_TO_VRAM:
    PUSH HL
    EX DE, HL
    CALL VDP_SET_WR
    POP HL
.rle_lp:
    LD A, (HL)
    INC HL
    CP $FF
    RET Z
    BIT 7, A
    JR NZ, .rle_rep
    ; Literal run: count = A + 1 (1..128)
    INC A
    LD B, A
.rl_lit:
    LD A, (HL)
    INC HL
    OUT (VDP_DATA), A
    DJNZ .rl_lit
    JR .rle_lp
.rle_rep:
    AND $7F
    ADD A, 3                ; count = (A & 7F) + 3 (3..129)
    LD B, A
    LD A, (HL)
    INC HL
    LD C, A
.rl_rp:
    LD A, C
    OUT (VDP_DATA), A
    DJNZ .rl_rp
    JR .rle_lp

UPLOAD_CUR_SCENE_RLE:
    ; Look up 4 RLE pointers (PGT0, PCT0, PGT1, PCT1) from SCENE_TBL[CUR_LOC * 8]
    LD A, (CUR_LOC)
    ADD A, A
    ADD A, A
    ADD A, A                ; *8
    LD E, A
    LD D, 0
    LD IX, SCENE_TBL
    ADD IX, DE

    LD L, (IX+0)
    LD H, (IX+1)
    LD DE, VRAM_PGT0
    CALL RLE_TO_VRAM

    LD L, (IX+2)
    LD H, (IX+3)
    LD DE, VRAM_PCT0
    CALL RLE_TO_VRAM

    LD L, (IX+4)
    LD H, (IX+5)
    LD DE, VRAM_PGT1
    CALL RLE_TO_VRAM

    LD L, (IX+6)
    LD H, (IX+7)
    LD DE, VRAM_PCT1
    CALL RLE_TO_VRAM
    RET

; ============================================================================
; BANK 2 HIGH-DENSITY 4x8 HALF-WIDTH DIALOGUE ENGINE (60 CHARS x 5 LINES!)
; ============================================================================
INIT_BANK2_DLG_VRAM:
    ; Clear Bank 2 PGT (2048B)
    LD HL, VRAM_PGT2
    CALL VDP_SET_WR
    LD DE, 2048
.ib_p:
    XOR A
    OUT (VDP_DATA), A
    DEC DE
    LD A, D
    OR E
    JR NZ, .ib_p

    ; Color Bank 2 PCT by semantic row (32 tiles x 8B = 256B per row!):
    ;   Row 16 (Location Banner): Warm Gaslight Amber $B1
    ;   Row 17 (Speaker Header):  Bright Cyan $71
    ;   Rows 18..21 (4 Body lines): Pure White $F1
    ;   Row 22 (Bottom Brass Rule): Brass Gold $A1
    ;   Row 23 (Controls Prompt): Soft Gray $E1
    LD HL, VRAM_PCT2
    CALL VDP_SET_WR
    LD A, $B1
    LD BC, 256
    CALL FILL_VDP_BC
    LD A, $71
    LD BC, 256
    CALL FILL_VDP_BC
    LD A, $F1
    LD BC, 1024
    CALL FILL_VDP_BC
    LD A, $A1
    LD BC, 256
    CALL FILL_VDP_BC
    LD A, $E1
    LD BC, 256
    CALL FILL_VDP_BC

    ; Draw thin Brass horizontal rule across Row 22 (tiles 192..223 -> row 3 = $FF)
    LD HL, VRAM_PGT2 + 192*8
    CALL VDP_SET_WR
    LD B, 32
.br_l:
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    LD A, $FF
    OUT (VDP_DATA), A
    XOR A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    OUT (VDP_DATA), A
    DJNZ .br_l

    ; Render static Controls Prompt on Row 23 (tiles 225..254 = 30 tiles = 60 half-width chars!)
    LD HL, STR_CTRL4
    LD DE, VRAM_PGT2 + 225*8
    LD B, 30
    CALL RENDER_4X8_VRAM
    RET

FILL_VDP_BC:
    LD D, A
.fv_l:
    LD A, D
    OUT (VDP_DATA), A
    DEC BC
    LD A, B
    OR C
    JR NZ, .fv_l
    RET

RENDER_CUR_DLG_BANK2:
    ; 1) Render Location Header Banner on Row 16 (tiles 1..30)
    LD A, (CUR_LOC)
    ADD A, A
    LD E, A
    LD D, 0
    LD HL, LOC_BANNERS
    ADD HL, DE
    LD E, (HL)
    INC HL
    LD D, (HL)
    EX DE, HL
    LD DE, VRAM_PGT2 + 1*8
    LD B, 30
    CALL RENDER_4X8_VRAM

    ; 2) Look up 5 string pointers for CUR_DLG (stride 10 bytes in DLG_PTRS!)
    LD A, (CUR_DLG)
    LD L, A
    LD H, 0
    ADD HL, HL              ; *2
    LD D, H
    LD E, L
    ADD HL, HL              ; *4
    ADD HL, HL              ; *8
    ADD HL, DE              ; *10
    LD DE, DLG_PTRS
    ADD HL, DE
    PUSH HL
    POP IX

    ; Render 5 lines into Rows 17..21 (tiles 33, 65, 97, 129, 161 -> 30 tiles = 60 chars each!)
    LD L, (IX+0)
    LD H, (IX+1)
    LD DE, VRAM_PGT2 + 33*8
    LD B, 30
    CALL RENDER_4X8_VRAM

    LD L, (IX+2)
    LD H, (IX+3)
    LD DE, VRAM_PGT2 + 65*8
    LD B, 30
    CALL RENDER_4X8_VRAM

    LD L, (IX+4)
    LD H, (IX+5)
    LD DE, VRAM_PGT2 + 97*8
    LD B, 30
    CALL RENDER_4X8_VRAM

    LD L, (IX+6)
    LD H, (IX+7)
    LD DE, VRAM_PGT2 + 129*8
    LD B, 30
    CALL RENDER_4X8_VRAM

    LD L, (IX+8)
    LD H, (IX+9)
    LD DE, VRAM_PGT2 + 161*8
    LD B, 30
    CALL RENDER_4X8_VRAM
    RET

; True 4x8 Half-Width Bitmap Text Packer (2 chars/tile from rl_font4.bin -> VRAM!)
RENDER_4X8_VRAM:
    PUSH IX
    LD (PK_SRC), HL
    LD (PK_DST), DE
    LD A, B
    LD (PK_CNT), A
    LD IX, TXT_PGT_BUF
    XOR A
    LD (TMP_6), A
.t_lp:
    PUSH BC
    CALL NEXT_CH4
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT4
    ADD HL, DE
    PUSH HL

    CALL NEXT_CH4
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, DATA_FONT4
    ADD HL, DE
    POP DE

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
    JR NZ, .nc_ok
    LD A, 1
    LD (TMP_6), A
.nc_sp:
    XOR A
    RET
.nc_ok:
    INC HL
    LD (PK_SRC), HL
    SUB 32
    CP 64
    RET C
    XOR A
    RET

; ============================================================================
; PNT BUILDER: LEFT 22x16 SCENE + RIGHT COMMAND/EVIDENCE PANEL + BANK 2 IDENTITY!
; ============================================================================
BUILD_FULL_PNT:
    ; 1) Fill Bank 0 (rows 0..7) & Bank 1 (rows 8..15):
    ;    cols 0..21 = Scene Illustration tiles (0..175)
    ;    col 22     = Brass Vertical Divider (181)
    ;    cols 23..31 = Blank UI background (180)
    LD C, 0                 ; row y = 0..15
.bp_y:
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL              ; y * 32
    LD DE, RAM_PNT
    ADD HL, DE
    ; Scene tile base = (y & 7) * 22
    LD A, C
    AND 7
    LD E, A
    ADD A, A                ; *2
    LD D, A
    ADD A, A                ; *4
    ADD A, A                ; *8
    ADD A, A                ; *16
    ADD A, D                ; *18
    ADD A, D                ; *20
    ADD A, D                ; *22!
    LD B, 22
.bp_s:
    LD (HL), A
    INC A
    INC HL
    DJNZ .bp_s
    ; Col 22: Brass Divider (181), Cols 23..31: Void (180)
    LD (HL), 181
    INC HL
    LD B, 9
.bp_r:
    LD (HL), 180
    INC HL
    DJNZ .bp_r
    INC C
    LD A, C
    CP 16
    JR C, .bp_y

    ; 2) Bank 2 (rows 16..23) = 1-to-1 Identity (0..255) for 4x8 Half-Width Dialogue!
    LD HL, RAM_PNT + 16*32
    XOR A
    LD B, 0
.bp_2:
    LD (HL), A
    INC A
    INC HL
    DJNZ .bp_2

    ; 3) Populate Right-Top Menu (rows 0..6, cols 23..31)!
    LD A, (MENU_MODE)
    OR A
    JR Z, .mn_cmd
    CP 1
    JR Z, .mn_mov
    ; Mode 2: ACCUSE Suspect Sub-Menu
    LD HL, STR_MH_ACC
    LD B, 24
    LD C, 0
    CALL PNT_UI_STR
    LD HL, STR_SUS_0
    LD B, 24
    LD C, 1
    CALL PNT_UI_STR
    LD HL, STR_SUS_1
    LD B, 24
    LD C, 2
    CALL PNT_UI_STR
    LD HL, STR_SUS_2
    LD B, 24
    LD C, 3
    CALL PNT_UI_STR
    JP .mn_arw

.mn_cmd:
    LD HL, STR_MH_CMD
    LD B, 24
    LD C, 0
    CALL PNT_UI_STR
    LD HL, STR_CMD_0
    LD B, 24
    LD C, 1
    CALL PNT_UI_STR
    LD HL, STR_CMD_1
    LD B, 24
    LD C, 2
    CALL PNT_UI_STR
    LD HL, STR_CMD_2
    LD B, 24
    LD C, 3
    CALL PNT_UI_STR
    LD HL, STR_CMD_3
    LD B, 24
    LD C, 4
    CALL PNT_UI_STR
    LD HL, STR_CMD_4
    LD B, 24
    LD C, 5
    CALL PNT_UI_STR
    LD HL, STR_CMD_5
    LD B, 24
    LD C, 6
    CALL PNT_UI_STR
    JP .mn_arw

.mn_mov:
    LD HL, STR_MH_MOV
    LD B, 24
    LD C, 0
    CALL PNT_UI_STR
    LD HL, STR_LOC_0
    LD B, 24
    LD C, 1
    CALL PNT_UI_STR
    LD HL, STR_LOC_1
    LD B, 24
    LD C, 2
    CALL PNT_UI_STR
    LD HL, STR_LOC_2
    LD B, 24
    LD C, 3
    CALL PNT_UI_STR
    LD A, (CLUE_FLAGS)
    BIT 3, A                ; Has Brass Vault Key?
    LD HL, STR_LOC_3L
    JR Z, .ml3
    LD HL, STR_LOC_3
.ml3:
    LD B, 24
    LD C, 4
    CALL PNT_UI_STR

.mn_arw:
    ; Place glowing Amber '>' arrow (tile 182) at col 23, row (MENU_CUR + 1)!
    LD A, (MENU_CUR)
    INC A
    LD L, A
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    LD DE, RAM_PNT + 23
    ADD HL, DE
    LD (HL), 182

    ; 4) Populate Right-Bottom Live Evidence Checklist (rows 8..15, cols 23..31)!
    LD HL, RAM_PNT + 8*32 + 23
    LD B, 9
.hb_l:
    LD (HL), 185            ; Brass horizontal bar
    INC HL
    DJNZ .hb_l

    LD HL, STR_EVID
    LD B, 23
    LD C, 9
    CALL PNT_UI_STR

    ; 5 Clues on rows 10..14 (check/empty tile at col 23 + label at col 25)
    LD HL, STR_CL_0
    LD B, 0
    LD C, 10
    CALL DRAW_CLUE_ROW
    LD HL, STR_CL_1
    LD B, 1
    LD C, 11
    CALL DRAW_CLUE_ROW
    LD HL, STR_CL_2
    LD B, 2
    LD C, 12
    CALL DRAW_CLUE_ROW
    LD HL, STR_CL_3
    LD B, 3
    LD C, 13
    CALL DRAW_CLUE_ROW
    LD HL, STR_CL_4
    LD B, 4
    LD C, 14
    CALL DRAW_CLUE_ROW

    ; Row 15: CLUES X/5 (or SOLVED!)
    LD A, (CASE_SOLVED)
    OR A
    JR Z, .dr_cnt
    LD HL, STR_SOLV
    LD B, 23
    LD C, 15
    CALL PNT_UI_STR
    RET
.dr_cnt:
    LD HL, STR_CLCNT
    LD B, 23
    LD C, 15
    CALL PNT_UI_STR
    CALL COUNT_CLUES_A
    ADD A, '0' + 160
    LD (RAM_PNT + 15*32 + 29), A
    RET

; Draw clue row C (10..14) for clue bit B (0..4) with label HL
DRAW_CLUE_ROW:
    PUSH HL
    PUSH BC
    ; Check bit B in CLUE_FLAGS
    LD A, (CLUE_FLAGS)
    INC B
.dc_s:
    RRCA
    DJNZ .dc_s
    LD E, 184               ; Empty box
    JR NC, .dc_w
    LD E, 183               ; Emerald checkmark [V]!
.dc_w:
    POP BC
    PUSH BC
    LD L, C
    LD H, 0
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    PUSH DE
    LD DE, RAM_PNT + 23
    ADD HL, DE
    POP DE
    LD (HL), E
    POP BC
    POP HL
    LD B, 25
    CALL PNT_UI_STR
    RET

; Write ASCII string HL into Right Panel at col B, row C using tile = char + 160!
PNT_UI_STR:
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
.pu_l:
    LD A, (HL)
    OR A
    RET Z
    ADD A, 160              ; ASCII 32..95 -> tiles 192..255!
    LD (DE), A
    INC HL
    INC DE
    JR .pu_l

COUNT_CLUES_A:
    LD A, (CLUE_FLAGS)
    LD B, 5
    LD C, 0
.cc_l:
    RRCA
    JR NC, .cc_n
    INC C
.cc_n:
    DJNZ .cc_l
    LD A, C
    RET

; ============================================================================
; INTERACTIVE COMMAND & MYSTERY DEDUCTION LOGIC
; ============================================================================
HANDLE_INPUTS:
    ; [R] New Case
    LD A, (K_RKEY)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .hi_b
    LD A, 1
    CALL PLAY_SFX
    CALL INIT_NEW_CASE
    RET

.hi_b:
    ; [X] Back to Main Commands
    LD A, (K_B)
    LD HL, OLD_B
    CALL EDGE_KEY
    OR A
    JR Z, .hi_u
    LD A, (MENU_MODE)
    OR A
    JR Z, .hi_u
    XOR A
    LD (MENU_MODE), A
    LD (MENU_CUR), A
    LD A, 1
    LD (UI_DIRTY), A
    CALL PLAY_SFX
    RET

.hi_u:
    ; Current menu max items (Mode 0=6, Mode 1=4, Mode 2=3)
    LD A, (MENU_MODE)
    OR A
    LD E, 6
    JR Z, .mx_ok
    CP 1
    LD E, 4
    JR Z, .mx_ok
    LD E, 3
.mx_ok:
    LD A, E
    LD (TMP_0), A

    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    JR Z, .hi_d
    LD A, (MENU_CUR)
    OR A
    JR NZ, .cu_d
    LD A, (TMP_0)
.cu_d:
    DEC A
    LD (MENU_CUR), A
    LD A, 1
    LD (UI_DIRTY), A
    CALL PLAY_SFX
    RET

.hi_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .hi_a
    LD A, (MENU_CUR)
    INC A
    LD HL, TMP_0
    CP (HL)
    JR C, .cd_s
    XOR A
.cd_s:
    LD (MENU_CUR), A
    LD A, 1
    LD (UI_DIRTY), A
    CALL PLAY_SFX
    RET

.hi_a:
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (MENU_MODE)
    OR A
    JP Z, EXEC_MAIN_CMD
    CP 1
    JP Z, EXEC_MOVE_CMD
    JP EXEC_ACCUSE_CMD

; --- EXECUTE MAIN COMMANDS (0=LOOK, 1=SEARCH, 2=TALK, 3=MOVE, 4=CLUES, 5=ACCUSE) ---
EXEC_MAIN_CMD:
    LD A, (MENU_CUR)
    OR A
    JP Z, .cmd_look
    CP 1
    JP Z, .cmd_srch
    CP 2
    JP Z, .cmd_talk
    CP 3
    JP Z, .cmd_move
    CP 4
    JP Z, .cmd_clue
    ; 5 = ACCUSE -> Open 3-Suspect Sub-Menu!
    LD A, 2
    LD (MENU_MODE), A
    XOR A
    LD (MENU_CUR), A
    LD A, 1
    LD (UI_DIRTY), A
    CALL PLAY_SFX
    RET

.cmd_move:
    LD A, 1
    LD (MENU_MODE), A
    XOR A
    LD (MENU_CUR), A
    LD A, 1
    LD (UI_DIRTY), A
    CALL PLAY_SFX
    RET

.cmd_clue:
    LD A, 20
    CALL SHOW_DLG_A
    LD A, 1
    CALL PLAY_SFX
    RET

.cmd_look:
    LD A, (CUR_LOC)
    OR A
    JR Z, .lk0
    CP 1
    JR Z, .lk1
    CP 2
    JR Z, .lk2
    LD A, 14                ; Vault LOOK
    JR .lk_s
.lk0: LD A, 1               ; Baker St LOOK
    JR .lk_s
.lk1: LD A, 4               ; Manor LOOK
    JR .lk_s
.lk2: LD A, 9               ; Thames LOOK
.lk_s:
    CALL SHOW_DLG_A
    LD A, 1
    CALL PLAY_SFX
    RET

.cmd_talk:
    LD A, (CUR_LOC)
    OR A
    JR Z, .tk0
    CP 1
    JR Z, .tk1
    CP 2
    JR Z, .tk2
    LD A, 16                ; Vault TALK Barnaby
    JR .tk_s
.tk0: LD A, 3               ; Baker St TALK Watson
    JR .tk_s
.tk1: LD A, 8               ; Manor TALK Lady Evelyn
    JR .tk_s
.tk2: LD A, 13              ; Thames TALK Dockhand
.tk_s:
    CALL SHOW_DLG_A
    LD A, 1
    CALL PLAY_SFX
    RET

.cmd_srch:
    LD A, (CUR_LOC)
    OR A
    JR Z, .sr0
    CP 1
    JR Z, .sr1
    CP 2
    JR Z, .sr2
    LD A, 15                ; Vault SEARCH
    CALL SHOW_DLG_A
    LD A, 1
    CALL PLAY_SFX
    RET
.sr0:
    LD A, 2                 ; Baker St case notes
    CALL SHOW_DLG_A
    LD A, 1
    CALL PLAY_SFX
    RET
.sr1:
    ; Manor Study SEARCH: 1st -> CIPHER (bit0), 2nd -> CLOCK (bit1) & MUD (bit2)!
    LD A, (CLUE_FLAGS)
    BIT 0, A
    JR NZ, .sr1_2
    SET 0, A
    LD (CLUE_FLAGS), A
    LD A, 5
    CALL SHOW_DLG_A
    LD A, 2                 ; Clue Discovery Chime!
    CALL PLAY_SFX
    RET
.sr1_2:
    BIT 1, A
    JR NZ, .sr1_d
    SET 1, A
    SET 2, A
    LD (CLUE_FLAGS), A
    LD A, 6
    CALL SHOW_DLG_A
    LD A, 2
    CALL PLAY_SFX
    RET
.sr1_d:
    LD A, 7
    CALL SHOW_DLG_A
    LD A, 1
    CALL PLAY_SFX
    RET
.sr2:
    ; Thames Dock SEARCH: 1st -> BRASS KEY (bit3), 2nd -> SIGNET RING (bit4)!
    LD A, (CLUE_FLAGS)
    BIT 3, A
    JR NZ, .sr2_2
    SET 3, A
    LD (CLUE_FLAGS), A
    LD A, 10
    CALL SHOW_DLG_A
    LD A, 2
    CALL PLAY_SFX
    RET
.sr2_2:
    BIT 4, A
    JR NZ, .sr2_d
    SET 4, A
    LD (CLUE_FLAGS), A
    LD A, 11
    CALL SHOW_DLG_A
    LD A, 2
    CALL PLAY_SFX
    RET
.sr2_d:
    LD A, 12
    CALL SHOW_DLG_A
    LD A, 1
    CALL PLAY_SFX
    RET

; --- EXECUTE MOVE SUB-MENU (0=BAKER, 1=MANOR, 2=DOCKS, 3=VAULT) ---
EXEC_MOVE_CMD:
    LD A, (MENU_CUR)
    CP 3
    JR NZ, .mv_ok
    ; Vault requires Brass Key (CLUE_FLAGS bit 3)!
    LD A, (CLUE_FLAGS)
    BIT 3, A
    JR NZ, .mv_ok
    XOR A
    LD (MENU_MODE), A
    LD (MENU_CUR), A
    LD A, 17                ; Vault Locked!
    CALL SHOW_DLG_A
    LD A, 3                 ; Low buzz
    CALL PLAY_SFX
    RET
.mv_ok:
    LD A, (MENU_CUR)
    LD (CUR_LOC), A
    LD A, 1
    LD (SCENE_DIRTY), A
    XOR A
    LD (MENU_MODE), A
    LD (MENU_CUR), A
    ; Show arrival LOOK description automatically!
    LD A, (CUR_LOC)
    OR A
    JR Z, .ar0
    CP 1
    JR Z, .ar1
    CP 2
    JR Z, .ar2
    LD A, 14
    JR .ar_s
.ar0: LD A, 1
    JR .ar_s
.ar1: LD A, 4
    JR .ar_s
.ar2: LD A, 9
.ar_s:
    CALL SHOW_DLG_A
    LD A, 2
    CALL PLAY_SFX
    RET

; --- EXECUTE ACCUSE SUB-MENU (0=EVELYN, 1=BARNABY [CULPRIT!], 2=VANCE) ---
EXEC_ACCUSE_CMD:
    LD A, (MENU_CUR)
    CP 1                    ; 1 = BUTLER BARNABY!
    JR NZ, .ac_no
    CALL COUNT_CLUES_A
    CP 4                    ; Must have at least 4 clues to prove guilt!
    JR C, .ac_no
    ; CASE SOLVED!! Jump straight to Crimson Vault confrontation scene + Victory Fanfare!
    LD A, 3
    LD (CUR_LOC), A
    LD A, 1
    LD (CASE_SOLVED), A
    LD (SCENE_DIRTY), A
    XOR A
    LD (MENU_MODE), A
    LD (MENU_CUR), A
    LD A, 19                ; CASE SOLVED!!
    CALL SHOW_DLG_A
    LD A, 4                 ; Victorian Mystery Solved Fanfare!
    CALL PLAY_SFX
    RET
.ac_no:
    XOR A
    LD (MENU_MODE), A
    LD (MENU_CUR), A
    LD A, 18                ; Elementary error, Watson!
    CALL SHOW_DLG_A
    LD A, 3
    CALL PLAY_SFX
    RET

SHOW_DLG_A:
    LD (CUR_DLG), A
    LD A, 1
    LD (DLG_DIRTY), A
    LD (UI_DIRTY), A
    RET

; ============================================================================
; INPUTS & PSG VICTORIAN MYSTERY CHIMES
; ============================================================================
READ_INPUTS:
    LD HL, K_U
    LD DE, K_U + 1
    LD BC, 4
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
    BIT 5, B
    JR NZ, .r2
    LD A, 1
    LD (K_U), A
.r2:
    BIT 6, B
    JR NZ, .r3
    LD A, 1
    LD (K_D), A
.r3:
    LD A, 5
    CALL SNSMAT
    LD B, A
    BIT 5, B
    JR NZ, .r4
    LD A, 1
    LD (K_B), A
.r4:
    BIT 7, B
    JR NZ, .r5
    LD A, 1
    LD (K_A), A
.r5:
    LD A, 4
    CALL SNSMAT
    BIT 7, A
    JR NZ, .joy
    LD A, 1
    LD (K_RKEY), A
.joy:
    LD A, 1
    CALL GTSTCK
    CP 1
    JR Z, .ju
    CP 5
    JR Z, .jd
    JR .jt
.ju: LD A, 1
     LD (K_U), A
     JR .jt
.jd: LD A, 1
     LD (K_D), A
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
    LD A, 28
    JR Z, .st
    CP 2
    LD A, 14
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
    JR Z, .s_cl
    CP 3
    JR Z, .s_er
    CP 4
    JR Z, .s_wn
    ; 1 = Crisp Typewriter / Menu Click
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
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
.s_cl:
    ; 2-Stage "Eureka!" Clue Discovery Chime!
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    CP 7
    LD E, $2C
    JR NC, .sc1
    LD E, $1E
.sc1:
    LD A, 0
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_er:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $C0
    CALL PSG_OUT
    LD A, 1
    LD E, 1
    CALL PSG_OUT
    LD A, 8
    LD E, 11
    CALL PSG_OUT
    RET
.s_wn:
    ; Ascending Victorian Mystery Solved Arpeggio!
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
    LD E, 13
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

; ============================================================================
; STRINGS, SCENE TABLES & DIALOGUE DATA
; ============================================================================
STR_MH_CMD:     DB "COMMAND", 0
STR_MH_MOV:     DB "MOVE TO", 0
STR_MH_ACC:     DB "ACCUSE?", 0

STR_CMD_0:      DB "LOOK   ", 0
STR_CMD_1:      DB "SEARCH ", 0
STR_CMD_2:      DB "TALK   ", 0
STR_CMD_3:      DB "MOVE   ", 0
STR_CMD_4:      DB "CLUES  ", 0
STR_CMD_5:      DB "ACCUSE ", 0

STR_LOC_0:      DB "1 BAKER", 0
STR_LOC_1:      DB "2 MANOR", 0
STR_LOC_2:      DB "3 DOCKS", 0
STR_LOC_3:      DB "4 VAULT", 0
STR_LOC_3L:     DB "4 LOCKD", 0

STR_SUS_0:      DB "1 EVELYN", 0
STR_SUS_1:      DB "2 BARNBY", 0
STR_SUS_2:      DB "3 VANCE ", 0

STR_EVID:       DB "EVIDENCE", 0
STR_CL_0:       DB "CIPHER", 0
STR_CL_1:       DB "11:15 ", 0
STR_CL_2:       DB "MUD   ", 0
STR_CL_3:       DB "KEY   ", 0
STR_CL_4:       DB "RING  ", 0
STR_CLCNT:      DB "CLUES 0/5", 0
STR_SOLV:       DB "[SOLVED!]", 0

STR_CTRL4:      DB "UP/DN:SELECT   Z/SPC:EXEC   X:BACK   R:NEW CASE", 0

LOC_BANNERS:
    DW LB_0, LB_1, LB_2, LB_3
LB_0:           DB "=== SHERLOCK HOLMES: 221B BAKER STREET ===", 0
LB_1:           DB "=== ASHCROFT MANOR: LOCKED STUDY ===", 0
LB_2:           DB "=== LONDON WATERFRONT: MIDNIGHT THAMES DOCK ===", 0
LB_3:           DB "=== SUBTERRANEAN CRIMSON VAULT ===", 0

DLG_PTRS:
    DW DLG_0_0, DLG_0_1, DLG_0_2, DLG_0_3, DLG_0_4
    DW DLG_1_0, DLG_1_1, DLG_1_2, DLG_1_3, DLG_1_4
    DW DLG_2_0, DLG_2_1, DLG_2_2, DLG_2_3, DLG_2_4
    DW DLG_3_0, DLG_3_1, DLG_3_2, DLG_3_3, DLG_3_4
    DW DLG_4_0, DLG_4_1, DLG_4_2, DLG_4_3, DLG_4_4
    DW DLG_5_0, DLG_5_1, DLG_5_2, DLG_5_3, DLG_5_4
    DW DLG_6_0, DLG_6_1, DLG_6_2, DLG_6_3, DLG_6_4
    DW DLG_7_0, DLG_7_1, DLG_7_2, DLG_7_3, DLG_7_4
    DW DLG_8_0, DLG_8_1, DLG_8_2, DLG_8_3, DLG_8_4
    DW DLG_9_0, DLG_9_1, DLG_9_2, DLG_9_3, DLG_9_4
    DW DLG_10_0, DLG_10_1, DLG_10_2, DLG_10_3, DLG_10_4
    DW DLG_11_0, DLG_11_1, DLG_11_2, DLG_11_3, DLG_11_4
    DW DLG_12_0, DLG_12_1, DLG_12_2, DLG_12_3, DLG_12_4
    DW DLG_13_0, DLG_13_1, DLG_13_2, DLG_13_3, DLG_13_4
    DW DLG_14_0, DLG_14_1, DLG_14_2, DLG_14_3, DLG_14_4
    DW DLG_15_0, DLG_15_1, DLG_15_2, DLG_15_3, DLG_15_4
    DW DLG_16_0, DLG_16_1, DLG_16_2, DLG_16_3, DLG_16_4
    DW DLG_17_0, DLG_17_1, DLG_17_2, DLG_17_3, DLG_17_4
    DW DLG_18_0, DLG_18_1, DLG_18_2, DLG_18_3, DLG_18_4
    DW DLG_19_0, DLG_19_1, DLG_19_2, DLG_19_3, DLG_19_4
    DW DLG_20_0, DLG_20_1, DLG_20_2, DLG_20_3, DLG_20_4
DLG_0_0: DB "HOLMES - 221B BAKER STREET", 0
DLG_0_1: DB "THE GAME IS AFOOT, WATSON! LORD ASHCROFT SCARLET", 0
DLG_0_2: DB "SAPPHIRE VANISHED FROM HIS LOCKED STUDY AT 11:15 PM.", 0
DLG_0_3: DB "SCOTLAND YARD IS BAFFLED. SELECT [MOVE] TO VISIT", 0
DLG_0_4: DB "ASHCROFT MANOR, OR [TALK] TO WATSON FOR BRIEFING.", 0
DLG_1_0: DB "LOOKING AROUND 221B BAKER STREET", 0
DLG_1_1: DB "LONDON FOG CURLS BEYOND THE ARCHED WINDOW AS BIG BEN", 0
DLG_1_2: DB "CHIMES THROUGH THE MIST. THE HEARTH CRACKLES WARMLY", 0
DLG_1_3: DB "WHILE YOUR VIOLIN AND CALABASH PIPE REST NEARBY.", 0
DLG_1_4: DB "OUR REAL CLUES AWAIT AT ASHCROFT MANOR STUDY.", 0
DLG_2_0: DB "EXAMINING HOLMES CASE NOTES", 0
DLG_2_1: DB "THREE SUSPECTS WERE INSIDE THE MANOR AT 11:15 PM:", 0
DLG_2_2: DB "  1) LADY EVELYN  (ASHCROFT NIECE, IN CONSERVATORY)", 0
DLG_2_3: DB "  2) BARNABY      (HEAD BUTLER, HELD HOUSE KEYS)", 0
DLG_2_4: DB "  3) DR. VANCE    (FAMILY PHYSICIAN, VISITING GUEST)", 0
DLG_3_0: DB "DR. WATSON SPEAKS:", 0
DLG_3_1: DB "LORD ASHCROFT SWORE THE WALL SAFE WAS UNTOUCHED AT", 0
DLG_3_2: DB "11:00 PM, HOLMES. YET BY 11:30 THE SAPPHIRE WAS GONE!", 0
DLG_3_3: DB "LET US TAKE A HANSOM CAB TO [MANOR] IMMEDIATELY AND", 0
DLG_3_4: DB "SEARCH THE STUDY BEFORE ANY EVIDENCE IS DISTURBED.", 0
DLG_4_0: DB "LOOKING AROUND ASHCROFT MANOR STUDY", 0
DLG_4_1: DB "THE HEAVY STEEL WALL SAFE HANGS WIDE OPEN, ITS SCARLET", 0
DLG_4_2: DB "VELVET CUSHION EMPTY. A GRANDFATHER CLOCK STANDS", 0
DLG_4_3: DB "SILENT BY THE WALL, AND A SEALED LETTER LIES ON THE", 0
DLG_4_4: DB "MAHOGANY DESK. TRY [SEARCH] TO INSPECT CLOSELY!", 0
DLG_5_0: DB "NEW CLUE FOUND! [SCARLET CIPHER NOTE]", 0
DLG_5_1: DB "YOU BREAK THE CRIMSON WAX SEAL ON THE DESK PARCHMENT:", 0
DLG_5_2: DB "  THE JEWEL MOVES AT MIDNIGHT TIDE. BRING THE KEY", 0
DLG_5_3: DB "   TO THE RIVER PIER LAUNCH.  -- INITIALED: B.", 0
DLG_5_4: DB "EVIDENCE [CIPHER] LOGGED! [SEARCH] AGAIN FOR MORE!", 0
DLG_6_0: DB "TWO CLUES FOUND! [11:15 CLOCK] + [THAMES MUD]", 0
DLG_6_1: DB "1) THE CLOCK PENDULUM WAS SMASHED AT EXACTLY 11:15 PM,", 0
DLG_6_2: DB "   PROVING THE THIEF STRUGGLED HERE BEFORE MIDNIGHT.", 0
DLG_6_3: DB "2) BY THE RUG LIE FRESH BLUE-GRAY CLAY BOOTPRINTS --", 0
DLG_6_4: DB "   UNIQUE TO THE [THAMES DOCK] WHARF! LET US GO THERE!", 0
DLG_7_0: DB "MANOR STUDY THOROUGHLY SEARCHED", 0
DLG_7_1: DB "YOU HAVE ALREADY COLLECTED THE SCARLET CIPHER NOTE,", 0
DLG_7_2: DB "THE 11:15 STOPPED CLOCK, AND THE BLUE THAMES MUD.", 0
DLG_7_3: DB "THE TRAIL LEADS DIRECTLY TO THE MIDNIGHT [THAMES DOCK]!", 0
DLG_7_4: DB "SELECT [MOVE] -> [3 DOCKS] TO FOLLOW THE THIEF.", 0
DLG_8_0: DB "LADY EVELYN TESTIFIES:", 0
DLG_8_1: DB "I WAS IN THE CONSERVATORY WITH DR. VANCE UNTIL 11:30!", 0
DLG_8_2: DB "WHEN THE ALARM RANG, BUTLER BARNABY WAS NOWHERE TO BE", 0
DLG_8_3: DB "FOUND. THE MAID SAW A TALL FIGURE IN A BLACK COAT", 0
DLG_8_4: DB "HURRYING SOUTH TOWARD THE THAMES DOCKS IN THE FOG!", 0
DLG_9_0: DB "LOOKING AROUND MIDNIGHT THAMES DOCK", 0
DLG_9_1: DB "A GAS STREETLAMP PIERCES THE RIVER MIST, CASTING GOLD", 0
DLG_9_2: DB "RIPPLES ACROSS THE DARK THAMES. A STEAM LAUNCH WAITS", 0
DLG_9_3: DB "MOORED BY THE TIMBER PIER. SOMETHING METALLIC GLINTS", 0
DLG_9_4: DB "BESIDE THE SHIPPING CRATE -- SELECT [SEARCH]!", 0
DLG_10_0: DB "NEW CLUE FOUND! [BRASS VAULT KEY]", 0
DLG_10_1: DB "BESIDE THE TIMBER CRATE YOU RECOVER A HEAVY ORNATE", 0
DLG_10_2: DB "BRASS KEY STAMPED [CRIMSON VAULT - SUBLEVEL B].", 0
DLG_10_3: DB "THIS UNLOCKS [4 VAULT] IN THE [MOVE] MENU!", 0
DLG_10_4: DB "WAIT -- SOMETHING ELSE SHINES IN THE MUD. [SEARCH]!", 0
DLG_11_0: DB "FINAL CLUE FOUND! [SILVER SIGNET RING]", 0
DLG_11_1: DB "HALF-BURIED IN BLUE THAMES CLAY LIES A CRACKED SILVER", 0
DLG_11_2: DB "SIGNET RING ENGRAVED WITH CREST: [B. BARNABY]!", 0
DLG_11_3: DB "ALL 5 CLUES COLLECTED! USE [MOVE] -> [4 VAULT] TO", 0
DLG_11_4: DB "CONFRONT THE CULPRIT AND SELECT [ACCUSE]!", 0
DLG_12_0: DB "THAMES DOCK THOROUGHLY SEARCHED", 0
DLG_12_1: DB "YOU HAVE BOTH THE BRASS VAULT KEY AND BARNABY", 0
DLG_12_2: DB "CRACKED SILVER SIGNET RING FROM THE PIER CLAY.", 0
DLG_12_3: DB "THE MOORED LAUNCH WAITS FOR THE SAPPHIRE -- HURRY", 0
DLG_12_4: DB "TO [4 VAULT] VIA [MOVE] BEFORE THE THIEF ESCAPES!", 0
DLG_13_0: DB "NIGHT DOCKHAND WHISPERS:", 0
DLG_13_1: DB "AYE, SIR! A NERVOUS FELLOW IN A BLACK TAILCOAT", 0
DLG_13_2: DB "HIRED THAT STEAM LAUNCH FOR MIDNIGHT. HE DROPPED HIS", 0
DLG_13_3: DB "KEY AND RING BY THAT CRATE BEFORE BOLTING BACK TOWARD", 0
DLG_13_4: DB "THE OLD SUBTERRANEAN VAULT UNDER THE MANOR!", 0
DLG_14_0: DB "LOOKING INSIDE THE CRIMSON VAULT", 0
DLG_14_1: DB "LANTERN LIGHT ILLUMINATES THE STONE ARCHES. AN OPEN", 0
DLG_14_2: DB "CHEST REVEALS THE GLEAMING SCARLET SAPPHIRE -- AND", 0
DLG_14_3: DB "A CORNERED FIGURE FREEZES IN THE SHADOWS!", 0
DLG_14_4: DB "SELECT [ACCUSE] NOW TO NAME THE TRUE CULPRIT!", 0
DLG_15_0: DB "INSPECTING THE VAULT FLOOR", 0
DLG_15_1: DB "FRESH BLUE THAMES CLAY PRINTS LEAD STRAIGHT FROM THE", 0
DLG_15_2: DB "OPEN SAPPHIRE CHEST TO THE CORNERED SUSPECT BOOTS.", 0
DLG_15_3: DB "THE CHAIN OF EVIDENCE IS COMPLETE, WATSON!", 0
DLG_15_4: DB "SELECT [ACCUSE] TO UNMASK THE MASTERMIND!", 0
DLG_16_0: DB "BUTLER BARNABY STAMMERS:", 0
DLG_16_1: DB "M-MR. HOLMES! I ONLY CAME DOWN HERE TO CHECK THE", 0
DLG_16_2: DB "SAFE! SURELY LADY EVELYN OR DR. VANCE HID THE GEM!", 0
DLG_16_3: DB "HOLMES SMILES COLDLY: YOUR RING AND BOOTS SAY", 0
DLG_16_4: DB "OTHERWISE. SELECT [ACCUSE] TO DELIVER THE VERDICT!", 0
DLG_17_0: DB "CRIMSON VAULT DOOR IS LOCKED!", 0
DLG_17_1: DB "THE IRON VAULT DOOR WILL NOT BUDGE WITHOUT ITS KEY.", 0
DLG_17_2: DB "SEARCH THE [MANOR STUDY] AND [THAMES DOCK] TO FIND", 0
DLG_17_3: DB "THE DROPPED BRASS VAULT KEY BEFORE ENTERING HERE.", 0
DLG_17_4: DB "PRESS [MOVE] TO TRAVEL TO ANOTHER LONDON LOCATION.", 0
DLG_18_0: DB "HOLMES SHAKES HIS HEAD:", 0
DLG_18_1: DB "ELEMENTARY ERROR, WATSON! WE MUST NEVER THEORIZE", 0
DLG_18_2: DB "WITHOUT SOLID PROOF. CHECK ALL 5 CLUES (THE 11:15", 0
DLG_18_3: DB "CLOCK, THAMES MUD, VAULT KEY, AND SIGNET RING B)", 0
DLG_18_4: DB "BEFORE NAMING THE TRUE CULPRIT WITH [ACCUSE]!", 0
DLG_19_0: DB "CASE SOLVED! -- ELEMENTARY, MY DEAR WATSON!", 0
DLG_19_1: DB "AT 11:15 PM BUTLER BARNABY OPENED THE SAFE, SIGNED B", 0
DLG_19_2: DB "ON THE CIPHER, AND RAN TO THE THAMES DOCK WHERE HE", 0
DLG_19_3: DB "DROPPED HIS VAULT KEY + SIGNET RING IN THE BLUE CLAY!", 0
DLG_19_4: DB "THE SCARLET SAPPHIRE IS SAVED!  PRESS [R] NEW CASE.", 0
DLG_20_0: DB "HOLMES EVIDENCE NOTEBOOK REVIEW", 0
DLG_20_1: DB "CHECK THE RIGHT PANEL FOR YOUR DISCOVERED CLUES [V]:", 0
DLG_20_2: DB "CIPHER(NOTE B), 11:15(CLOCK), MUD(THAMES CLAY),", 0
DLG_20_3: DB "KEY(VAULT BRASS KEY), AND RING(BARNABY CREST).", 0
DLG_20_4: DB "COLLECT AT LEAST 4 CLUES + USE [ACCUSE] TO SOLVE!", 0

SCENE_TBL:
    DW S0_P0, S0_C0, S0_P1, S0_C1
    DW S1_P0, S1_C0, S1_P1, S1_C1
    DW S2_P0, S2_C0, S2_P1, S2_C1
    DW S3_P0, S3_C0, S3_P1, S3_C1

DATA_UI_PGT:
    INCBIN "build/wave3_assets/adv_ui_pgt.bin"
DATA_UI_PCT:
    INCBIN "build/wave3_assets/adv_ui_pct.bin"
DATA_FONT4:
    INCBIN "build/wave2_assets/rl_font4.bin"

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
S0_P0: INCBIN "build/wave3_assets/adv_s0_p0.bin"
S0_C0: INCBIN "build/wave3_assets/adv_s0_c0.bin"
S0_P1: INCBIN "build/wave3_assets/adv_s0_p1.bin"
S0_C1: INCBIN "build/wave3_assets/adv_s0_c1.bin"
S1_P0: INCBIN "build/wave3_assets/adv_s1_p0.bin"
S1_C0: INCBIN "build/wave3_assets/adv_s1_c0.bin"
S1_P1: INCBIN "build/wave3_assets/adv_s1_p1.bin"
S1_C1: INCBIN "build/wave3_assets/adv_s1_c1.bin"
S2_P0: INCBIN "build/wave3_assets/adv_s2_p0.bin"
S2_C0: INCBIN "build/wave3_assets/adv_s2_c0.bin"
S2_P1: INCBIN "build/wave3_assets/adv_s2_p1.bin"
S2_C1: INCBIN "build/wave3_assets/adv_s2_c1.bin"
S3_P0: INCBIN "build/wave3_assets/adv_s3_p0.bin"
S3_C0: INCBIN "build/wave3_assets/adv_s3_c0.bin"
S3_P1: INCBIN "build/wave3_assets/adv_s3_p1.bin"
S3_C1: INCBIN "build/wave3_assets/adv_s3_c1.bin"
