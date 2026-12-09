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
; RAM MEMORY MAP ($C000..$F37F)
; ============================================================================
SCR_PGT     EQU $C000       ; 4096B ($C000..$CFFF): 256x128 1-to-1 Bitmap Canvas PGT
SCR_PCT     EQU $D000       ; 4096B ($D000..$DFFF): 256x128 1-to-1 Bitmap Canvas PCT
RAM_PNT     EQU $E000       ; 768B  ($E000..$E2FF)
STG_GRID    EQU $E300       ; 35B   (7x5 stage grid)
STG_NAME    EQU $E330       ; 14B   (13 chars + null)
LINE_BUF    EQU $E500       ; 256B  ($E500..$E5FF): Page-aligned 1-scanline pixel buffer!

V_FRAME     EQU $E400
CUR_STG     EQU $E402
BLK_X       EQU $E403
BLK_Y       EQU $E404
BLK_ST      EQU $E405       ; 0=STANDING, 1=LYING_X, 2=LYING_Y
BRIDGE_ON   EQU $E406
STG_MODE    EQU $E407       ; 0=PLAY, 1=CLEAR, 2=FELL/SHATTERED
MOVES_CNT   EQU $E408       ; 2B
MSG_ID      EQU $E40A
G_DIRTY     EQU $E40B

SFX_TMR     EQU $E410
SFX_TYPE    EQU $E411

K_L         EQU $E420
K_R         EQU $E421
K_U         EQU $E422
K_D         EQU $E423
K_A         EQU $E424
K_N         EQU $E425
K_RKEY      EQU $E426
OLD_L       EQU $E428
OLD_R       EQU $E429
OLD_U       EQU $E42A
OLD_D       EQU $E42B
OLD_A       EQU $E42C
OLD_N       EQU $E42D
OLD_RST     EQU $E42E

TMP_0       EQU $E430       ; d
TMP_1       EQU $E431       ; gy
TMP_2       EQU $E432       ; gx
TMP_3       EQU $E433       ; dy
TMP_4       EQU $E434
TMP_5       EQU $E435
CUR_SL      EQU $E436       ; current scanline y (0..127)
CB_SX       EQU $E437       ; cuboid screen x
CB_SY       EQU $E438       ; cuboid screen y
CB_PTR      EQU $E43A       ; 2B active cuboid stamp ptr
Q_HAS1      EQU $E43C       ; 1 if Black (1) present in 8px strip
Q_CA        EQU $E43D       ; non-black color A
Q_CB        EQU $E43E       ; non-black color B
Q_NA        EQU $E43F       ; count of color A
Q_NB        EQU $E440       ; count of color B
Q_FG        EQU $E441
Q_BG        EQU $E442
NUM_STR     EQU $E450

NUM_STGS    EQU 5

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
    LD B, $E0               ; SCREEN 2 (Pure BG Isometric Canvas, 0 HW sprites!)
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

    LD HL, VRAM_SAT
    CALL VDP_SET_WR
    LD A, $D0
    OUT (VDP_DATA), A

    LD HL, DATA_PGT2
    LD DE, VRAM_PGT2
    LD BC, 2048
    CALL VDP_LDIRVM
    LD HL, DATA_PCT2
    LD DE, VRAM_PCT2
    LD BC, 2048
    CALL VDP_LDIRVM

    CALL PSG_INIT
    EI

    LD HL, V_FRAME
    LD DE, V_FRAME + 1
    LD BC, $4F
    LD (HL), 0
    LDIR

    XOR A
    LD (CUR_STG), A
    CALL LOAD_STAGE

MAIN_LOOP:
    HALT
    LD HL, V_FRAME
    INC (HL)

    DI
    LD A, (G_DIRTY)
    OR A
    JR Z, .no_dr
    XOR A
    LD (G_DIRTY), A
    CALL RENDER_ISO_SCENE
    CALL UPLOAD_ISO_VRAM
    CALL RENDER_HUD_PNT
    CALL BLIT_PNT_FULL
.no_dr:
    EI

    CALL READ_INPUTS
    CALL HANDLE_INPUTS
    CALL SFX_UPDATE
    JP MAIN_LOOP

LOAD_STAGE:
    XOR A
    LD (BLK_ST), A
    LD (BRIDGE_ON), A
    LD (STG_MODE), A
    LD (MSG_ID), A
    LD HL, 0
    LD (MOVES_CNT), HL

    LD A, (CUR_STG)
    LD B, A
    LD HL, STAGE_DATA
    LD DE, 51
    OR A
    JR Z, .ls_ok
.ls_ad:
    ADD HL, DE
    DJNZ .ls_ad
.ls_ok:
    LD A, (HL)
    INC HL
    LD (BLK_X), A
    LD A, (HL)
    INC HL
    LD (BLK_Y), A
    LD DE, STG_NAME
    LD BC, 14
    LDIR
    LD DE, STG_GRID
    LD BC, 35
    LDIR

    LD A, 1
    LD (G_DIRTY), A
    RET

; ============================================================================
; PIXEL-EXACT SCANLINE PAINTER'S COMPOSITOR (ZERO LINE/FILL OVERLAP BLEED!)
;   sx(gx, gy) = 88 + (gx - gy) * 16
;   sy(gx, gy) = 28 + (gx + gy) * 8   (d=0..10 -> sy=28..108, h=20 -> y<=127!)
; ============================================================================
RENDER_ISO_SCENE:
    ; Precompute active Cuboid anchor (CB_SX, CB_SY, CB_PTR)!
    ; Base tile anchor: base_x = 88 + (BLK_X - BLK_Y)*16, base_y = 28 + (BLK_X + BLK_Y)*8
    LD A, (BLK_X)
    LD HL, BLK_Y
    SUB (HL)                ; signed (gx - gy)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A                ; *16
    ADD A, 88
    LD B, A                 ; base_x
    LD A, (BLK_X)
    ADD A, (HL)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 28
    LD C, A                 ; base_y

    LD A, (BLK_ST)
    OR A
    JR Z, .pc_0
    CP 1
    JR Z, .pc_1
    ; LYING_Y (2): sx = base_x - 16, sy = base_y - 14, stamp 2
    LD A, B
    SUB 16
    LD (CB_SX), A
    LD A, C
    SUB 14
    LD (CB_SY), A
    LD HL, DATA_CUBOIDS + 1104*2
    LD (CB_PTR), HL
    JR .sl_init
.pc_0:
    ; STANDING (0): sx = base_x - 8, sy = base_y - 28, stamp 0
    LD A, B
    SUB 8
    LD (CB_SX), A
    LD A, C
    SUB 28
    LD (CB_SY), A
    LD HL, DATA_CUBOIDS
    LD (CB_PTR), HL
    JR .sl_init
.pc_1:
    ; LYING_X (1): sx = base_x, sy = base_y - 14, stamp 1
    LD A, B
    LD (CB_SX), A
    LD A, C
    SUB 14
    LD (CB_SY), A
    LD HL, DATA_CUBOIDS + 1104
    LD (CB_PTR), HL

.sl_init:
    XOR A
    LD (CUR_SL), A          ; scanline y = 0..127

.sl_loop:
    ; 1) Clear 256B LINE_BUF ($E500..$E5FF) = 1 (Black void)
    LD HL, LINE_BUF
    LD DE, LINE_BUF + 1
    LD BC, 255
    LD (HL), 1
    LDIR

    ; 2) Painter's Order Floor Tiles intersecting scanline CUR_SL!
    XOR A
    LD (TMP_0), A           ; d = 0..10
.po_d:
    ; Fast scanline cull: sy = 28 + d*8, check 0 <= CUR_SL - sy < 20!
    LD A, (TMP_0)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 28               ; sy
    LD B, A
    LD A, (CUR_SL)
    SUB B
    JP C, .po_dn            ; y < sy
    CP 20
    JP NC, .po_dn           ; y >= sy + 20
    LD (TMP_3), A           ; dy = 0..19!

    XOR A
    LD (TMP_1), A           ; gy = 0..4
.po_y:
    LD A, (TMP_0)
    LD HL, TMP_1
    SUB (HL)
    JR C, .po_yn
    CP 7
    JR NC, .po_yn
    LD (TMP_2), A           ; gx = 0..6

    ; Fetch STG_GRID[gy*7 + gx]
    LD A, (TMP_1)
    LD E, A
    ADD A, A
    ADD A, A
    ADD A, A
    SUB E                   ; gy*7
    LD HL, TMP_2
    ADD A, (HL)
    LD E, A
    LD D, 0
    LD HL, STG_GRID
    ADD HL, DE
    LD A, (HL)
    OR A
    JR Z, .po_yn
    CP 4
    JR NZ, .po_ok
    LD A, (BRIDGE_ON)
    OR A
    JR Z, .po_yn
    LD A, 4
.po_ok:
    ; src = DATA_TILES + (tile-1)*320 + dy*16
    DEC A
    LD B, A
    LD HL, DATA_TILES
    LD DE, 320
    OR A
    JR Z, .ts_0
.ts_a:
    ADD HL, DE
    DJNZ .ts_a
.ts_0:
    LD A, (TMP_3)           ; dy (0..19)
    LD E, A
    LD D, 0
    SLA E
    RL D
    SLA E
    RL D
    SLA E
    RL D
    SLA E
    RL D                    ; dy * 16
    ADD HL, DE              ; HL = tile 4bpp row!

    ; sx = 88 + (gx - gy)*16
    LD A, (TMP_2)
    LD DE, TMP_1
    EX DE, HL
    SUB (HL)
    EX DE, HL
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, 88
    LD E, A                 ; dst x in LINE_BUF ($E500 + E)
    LD B, 16                ; 16 bytes = 32 pixels!
    CALL UNPACK_4BPP_ROW

.po_yn:
    LD HL, TMP_1
    INC (HL)
    LD A, (HL)
    CP 5
    JP C, .po_y
.po_dn:
    LD HL, TMP_0
    INC (HL)
    LD A, (HL)
    CP 11
    JP C, .po_d

    ; 3) Composite 3D Rigid Cuboid onto LINE_BUF if scanline intersects!
    LD A, (STG_MODE)
    CP 2
    JR Z, .do_enc
    LD A, (CB_SY)
    LD B, A
    LD A, (CUR_SL)
    SUB B
    JR C, .do_enc
    CP 46
    JR NC, .do_enc
    ; dy * 24 = (dy*3)*8
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL              ; *2
    ADD HL, DE              ; *3
    ADD HL, HL              ; *6
    ADD HL, HL              ; *12
    ADD HL, HL              ; *24
    LD DE, (CB_PTR)
    ADD HL, DE              ; HL = cuboid 4bpp row!
    LD A, (CB_SX)
    LD E, A
    LD B, 24                ; 24 bytes = 48 pixels!
    CALL UNPACK_4BPP_ROW

.do_enc:
    ; 4) Encode 256B LINE_BUF -> 32 exact 2-color TMS9918A strips in SCR_PGT & SCR_PCT!
    CALL ENCODE_LINE_BUF

    LD HL, CUR_SL
    INC (HL)
    LD A, (HL)
    CP 128
    JP C, .sl_loop
    RET

; Unpack B packed 4bpp bytes from HL into LINE_BUF ($E500 + E), skipping color 0 (transparent)!
UNPACK_4BPP_ROW:
    LD D, $E5               ; LINE_BUF high byte = $E5!
.up_l:
    LD A, (HL)
    INC HL
    LD C, A
    AND $F0
    JR Z, .up_lo
    RRCA
    RRCA
    RRCA
    RRCA
    LD (DE), A
.up_lo:
    INC E
    LD A, C
    AND $0F
    JR Z, .up_nx
    LD (DE), A
.up_nx:
    INC E
    DJNZ .up_l
    RET

; Encode LINE_BUF ($E500..$E5FF) at scanline CUR_SL into SCR_PGT ($C000) & SCR_PCT ($D000)!
; Prioritizes BG=1 (Black) whenever Black appears so EVERY 1px isometric outline stays razor-sharp!
ENCODE_LINE_BUF:
    ; Compute tile-row base address in SCR_PGT: D = $C0 + (CUR_SL >> 3), low bits = CUR_SL & 7
    LD A, (CUR_SL)
    SRL A
    SRL A
    SRL A
    ADD A, $C0
    LD D, A
    LD A, (CUR_SL)
    AND 7
    LD E, A                 ; DE = SCR_PGT[bx=0, y]

    LD HL, LINE_BUF         ; HL walks 0..255 in 8px chunks
    LD B, 32                ; 32 byte-columns
.ec_col:
    PUSH BC
    PUSH DE
    PUSH HL

    ; Pass 1: Scan 8 exact pixels -> track Q_HAS1 (Black present) and top 2 non-black colors (Q_CA/Q_NA, Q_CB/Q_NB)!
    XOR A
    LD (Q_HAS1), A
    LD (Q_CA), A
    LD (Q_CB), A
    LD (Q_NA), A
    LD (Q_NB), A

    LD B, 8
.p1_l:
    LD A, (HL)
    INC HL
    CP 1
    JR NZ, .p1_nb
    LD A, 1
    LD (Q_HAS1), A
    JR .p1_nx
.p1_nb:
    LD C, A
    LD A, (Q_CA)
    OR A
    JR NZ, .p1_ca
    LD A, C
    LD (Q_CA), A
    LD A, 1
    LD (Q_NA), A
    JR .p1_nx
.p1_ca:
    CP C
    JR NZ, .p1_cb
    LD A, (Q_NA)
    INC A
    LD (Q_NA), A
    JR .p1_nx
.p1_cb:
    LD A, (Q_CB)
    OR A
    JR NZ, .p1_cb2
    LD A, C
    LD (Q_CB), A
    LD A, 1
    LD (Q_NB), A
    JR .p1_nx
.p1_cb2:
    CP C
    JR NZ, .p1_nx
    LD A, (Q_NB)
    INC A
    LD (Q_NB), A
.p1_nx:
    DJNZ .p1_l

    ; Choose optimal (Q_FG, Q_BG) for this 8x1px strip!
    LD A, (Q_HAS1)
    OR A
    JR Z, .no_blk
    ; Black present -> BG = 1 (guarantees 100% crisp black isometric outlines!), FG = majority non-black!
    LD A, 1
    LD (Q_BG), A
    LD A, (Q_CA)
    OR A
    JR NZ, .hb_1
    LD A, 1                 ; all 8 pixels black
    LD (Q_FG), A
    JR .p2_go
.hb_1:
    LD B, A                 ; Q_CA
    LD A, (Q_NB)
    LD C, A
    LD A, (Q_NA)
    CP C
    JR NC, .hb_a
    LD A, (Q_CB)
    LD (Q_FG), A
    JR .p2_go
.hb_a:
    LD A, B
    LD (Q_FG), A
    JR .p2_go

.no_blk:
    ; No black in this 8px strip -> exact 2-color boundary (FG = Q_CA, BG = Q_CB or Q_CA)!
    LD A, (Q_CA)
    LD (Q_FG), A
    LD A, (Q_CB)
    OR A
    JR NZ, .nb_b
    LD A, (Q_CA)
.nb_b:
    LD (Q_BG), A

.p2_go:
    ; Pass 2: Build 8-bit PGT pattern (bit=1 if pixel != Q_BG when HAS1, or pixel == Q_FG when no black!)
    POP HL                  ; restore LINE_BUF + bx*8
    LD C, 0                 ; PGT accumulator
    LD A, (Q_HAS1)
    OR A
    JR Z, .p2_nb
    ; Black-BG mode: any non-black pixel -> bit 1, black -> bit 0!
    LD B, 8
.p2_bl:
    SLA C
    LD A, (HL)
    INC HL
    CP 1
    JR Z, .p2_b0
    INC C
.p2_b0:
    DJNZ .p2_bl
    JR .wr_out

.p2_nb:
    ; Dual non-black mode: pixel == Q_FG -> bit 1, else bit 0 (Q_BG)!
    LD A, (Q_FG)
    LD D, A
    LD B, 8
.p2_nl:
    SLA C
    LD A, (HL)
    INC HL
    CP D
    JR NZ, .p2_n0
    INC C
.p2_n0:
    DJNZ .p2_nl

.wr_out:
    POP DE                  ; restore DE = SCR_PGT dst!
    LD A, C
    LD (DE), A              ; write SCR_PGT!
    ; PCT = (Q_FG << 4) | Q_BG -> write to SCR_PCT (D + $10, E)
    LD A, (Q_FG)
    ADD A, A
    ADD A, A
    ADD A, A
    ADD A, A
    LD C, A
    LD A, (Q_BG)
    OR C
    LD C, A
    LD A, D
    ADD A, $10
    LD D, A
    LD A, C
    LD (DE), A
    LD A, D
    SUB $10
    LD D, A

    LD A, E
    ADD A, 8                ; next 8px column in MSX1 tiled layout!
    LD E, A
    POP BC
    DEC B
    JP NZ, .ec_col
    RET

UPLOAD_ISO_VRAM:
    LD HL, SCR_PGT
    LD DE, VRAM_PGT0
    LD BC, 4096
    CALL VDP_LDIRVM
    LD HL, SCR_PCT
    LD DE, VRAM_PCT0
    LD BC, 4096
    CALL VDP_LDIRVM
    RET

; ============================================================================
; 3D CUBOID ROLLING PHYSICS & STAGE RULES
; ============================================================================
HANDLE_INPUTS:
    LD A, (K_RKEY)
    LD HL, OLD_RST
    CALL EDGE_KEY
    OR A
    JR Z, .hi_n
    CALL LOAD_STAGE
    LD A, 1
    CALL PLAY_SFX
    RET
.hi_n:
    LD A, (K_N)
    LD HL, OLD_N
    CALL EDGE_KEY
    OR A
    JR Z, .hi_md
    CALL NEXT_STAGE
    RET
.hi_md:
    LD A, (STG_MODE)
    OR A
    JR Z, .hi_rl
    LD A, (K_A)
    LD HL, OLD_A
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, (STG_MODE)
    CP 1
    JR Z, .go_nx
    CALL LOAD_STAGE
    RET
.go_nx:
    CALL NEXT_STAGE
    RET

.hi_rl:
    LD A, (K_R)
    LD HL, OLD_R
    CALL EDGE_KEY
    OR A
    JR Z, .r_l
    LD A, 0
    JP DO_ROLL_DIR
.r_l:
    LD A, (K_L)
    LD HL, OLD_L
    CALL EDGE_KEY
    OR A
    JR Z, .r_d
    LD A, 1
    JP DO_ROLL_DIR
.r_d:
    LD A, (K_D)
    LD HL, OLD_D
    CALL EDGE_KEY
    OR A
    JR Z, .r_u
    LD A, 2
    JP DO_ROLL_DIR
.r_u:
    LD A, (K_U)
    LD HL, OLD_U
    CALL EDGE_KEY
    OR A
    RET Z
    LD A, 3
    JP DO_ROLL_DIR

DO_ROLL_DIR:
    LD HL, (MOVES_CNT)
    INC HL
    LD (MOVES_CNT), HL
    LD B, A
    LD A, (BLK_ST)
    LD C, A
    LD A, B
    OR A
    JR Z, .dr_r
    CP 1
    JR Z, .dr_l
    CP 2
    JR Z, .dr_d
    LD A, C
    OR A
    JR NZ, .du_1
    LD A, (BLK_Y)
    SUB 2
    LD (BLK_Y), A
    LD A, 2
    LD (BLK_ST), A
    JR .chk_land
.du_1:
    LD HL, BLK_Y
    DEC (HL)
    CP 2
    JR NZ, .chk_land
    XOR A
    LD (BLK_ST), A
    JR .chk_land

.dr_r:
    LD A, C
    CP 1
    JR NZ, .dr_1
    LD A, (BLK_X)
    ADD A, 2
    LD (BLK_X), A
    XOR A
    LD (BLK_ST), A
    JR .chk_land
.dr_1:
    LD HL, BLK_X
    INC (HL)
    LD A, C
    OR A
    JR NZ, .chk_land
    LD A, 1
    LD (BLK_ST), A
    JR .chk_land

.dr_l:
    LD A, C
    OR A
    JR NZ, .dl_1
    LD A, (BLK_X)
    SUB 2
    LD (BLK_X), A
    LD A, 1
    LD (BLK_ST), A
    JR .chk_land
.dl_1:
    LD HL, BLK_X
    DEC (HL)
    CP 1
    JR NZ, .chk_land
    XOR A
    LD (BLK_ST), A
    JR .chk_land

.dr_d:
    LD A, C
    CP 2
    JR NZ, .dd_1
    LD A, (BLK_Y)
    ADD A, 2
    LD (BLK_Y), A
    XOR A
    LD (BLK_ST), A
    JR .chk_land
.dd_1:
    LD HL, BLK_Y
    INC (HL)
    LD A, C
    OR A
    JR NZ, .chk_land
    LD A, 2
    LD (BLK_ST), A

.chk_land:
    LD A, (BLK_X)
    LD B, A
    LD A, (BLK_Y)
    LD C, A
    CALL GET_TILE_BC
    LD (TMP_4), A
    OR A
    JR Z, .fell

    LD A, (BLK_ST)
    OR A
    JR NZ, .chk_c2
    LD A, (TMP_4)
    CP 2
    JR Z, .shatter
    CP 5
    JR Z, .won
    CP 3
    JR Z, .trig_sw
    JR .roll_ok

.chk_c2:
    LD A, (BLK_X)
    LD B, A
    LD A, (BLK_Y)
    LD C, A
    LD A, (BLK_ST)
    CP 1
    JR NZ, .c2_y
    INC B
    JR .c2_g
.c2_y:
    INC C
.c2_g:
    CALL GET_TILE_BC
    LD (TMP_5), A
    OR A
    JR Z, .fell
    CP 3
    JR Z, .trig_sw
    LD A, (TMP_4)
    CP 3
    JR Z, .trig_sw
    JR .roll_ok

.trig_sw:
    LD A, (BRIDGE_ON)
    XOR 1
    LD (BRIDGE_ON), A
    LD A, 1
    LD (MSG_ID), A
    LD A, 2
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.roll_ok:
    XOR A
    LD (MSG_ID), A
    LD A, 1
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.shatter:
    LD A, 2
    LD (STG_MODE), A
    LD (MSG_ID), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.fell:
    LD A, 2
    LD (STG_MODE), A
    LD A, 3
    LD (MSG_ID), A
    LD A, 3
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

.won:
    LD A, 1
    LD (STG_MODE), A
    LD A, 4
    LD (MSG_ID), A
    LD A, 4
    CALL PLAY_SFX
    LD A, 1
    LD (G_DIRTY), A
    RET

GET_TILE_BC:
    LD A, B
    CP 7
    JR NC, .gt_0
    LD A, C
    CP 5
    JR NC, .gt_0
    LD A, C
    ADD A, A
    ADD A, A
    ADD A, A
    SUB C
    ADD A, B
    LD E, A
    LD D, 0
    LD HL, STG_GRID
    ADD HL, DE
    LD A, (HL)
    CP 4
    RET NZ
    LD A, (BRIDGE_ON)
    OR A
    LD A, 4
    RET NZ
.gt_0:
    XOR A
    RET

NEXT_STAGE:
    LD A, (CUR_STG)
    INC A
    CP NUM_STGS
    JR C, .ns_s
    XOR A
.ns_s:
    LD (CUR_STG), A
    CALL LOAD_STAGE
    LD A, 2
    CALL PLAY_SFX
    RET

; ============================================================================
; PNT RENDERER (1-TO-1 BITMAP BANK 0+1 + BANK 2 CRISP HUD)
; ============================================================================
RENDER_HUD_PNT:
    LD HL, RAM_PNT
    XOR A
    LD B, 0
.id0: LD (HL), A
      INC A
      INC HL
      DJNZ .id0
    XOR A
    LD B, 0
.id1: LD (HL), A
      INC A
      INC HL
      DJNZ .id1

    LD HL, RAM_PNT + 16*32
    LD DE, RAM_PNT + 16*32 + 1
    LD BC, 255
    LD (HL), 0
    LDIR

    LD HL, RAM_PNT + 16*32
    LD B, 32
.mb_l: LD (HL), 1
       INC HL
       DJNZ .mb_l

    LD HL, STG_NAME
    LD B, 1
    LD C, 17
    LD D, 0
    CALL PNT_STR

    LD HL, STR_MOV
    LD B, 16
    LD C, 17
    LD D, 96
    CALL PNT_STR
    LD HL, (MOVES_CNT)
    CALL FMT_DEC3
    LD HL, NUM_STR
    LD B, 20
    LD C, 17
    LD D, 0
    CALL PNT_STR

    LD A, (BLK_ST)
    OR A
    LD HL, STR_ST0
    JR Z, .os_w
    CP 1
    LD HL, STR_ST1
    JR Z, .os_w
    LD HL, STR_ST2
.os_w:
    LD B, 25
    LD C, 17
    LD D, 0
    CALL PNT_STR

    LD A, (MSG_ID)
    LD L, A
    LD H, 0
    LD D, H
    LD E, L
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    ADD HL, HL
    OR A
    SBC HL, DE
    SBC HL, DE
    SBC HL, DE
    LD DE, MSG_TBL
    ADD HL, DE
    LD B, 1
    LD C, 19
    LD D, 0
    CALL PNT_STR

    LD HL, STR_LEG
    LD B, 1
    LD C, 21
    LD D, 96
    CALL PNT_STR

    LD HL, STR_CTRL
    LD B, 1
    LD C, 23
    LD D, 96
    CALL PNT_STR
    RET

FMT_DEC3:
    PUSH IX
    LD IX, NUM_STR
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

; ============================================================================
; INPUTS & PSG SFX
; ============================================================================
READ_INPUTS:
    LD HL, K_L
    LD DE, K_L + 1
    LD BC, 6
    LD (HL), 0
    LDIR
    LD A, 8
    CALL SNSMAT
    LD B, A
    BIT 0, B
    JR NZ, .r1
    LD A, 1
    LD (K_A), A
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
    JR NZ, .r4n
    LD A, 1
    LD (K_A), A
.r4n:
    LD A, 4
    CALL SNSMAT
    LD B, A
    BIT 3, B
    JR NZ, .r4r
    LD A, 1
    LD (K_N), A
.r4r:
    BIT 7, B
    JR NZ, .joy
    LD A, 1
    LD (K_RKEY), A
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
    LD A, 22
    JR Z, .st
    CP 3
    LD A, 14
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
    JR Z, .s_sw
    CP 3
    JR Z, .s_fl
    CP 4
    JR Z, .s_wn
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $80
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 10
    CALL PSG_OUT
    RET
.s_sw:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, 0
    LD E, $28
    CALL PSG_OUT
    LD A, 1
    LD E, 0
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_fl:
    LD A, 7
    LD E, $B7
    CALL PSG_OUT
    LD A, 6
    LD E, 24
    CALL PSG_OUT
    LD A, 8
    LD E, 12
    CALL PSG_OUT
    RET
.s_wn:
    LD A, 7
    LD E, $B8
    CALL PSG_OUT
    LD A, C
    ADD A, $16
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

STR_MOV:        DB "MOV:", 0
STR_ST0:        DB "STAND ", 0
STR_ST1:        DB "LAY-X ", 0
STR_ST2:        DB "LAY-Y ", 0
STR_LEG:        DB "AMB:GLASS GRN:SW CYN:GOAL", 0
STR_CTRL:       DB "ARROWS:ROLL  N:NEXT  R:RST", 0

MSG_TBL:
    DB "STAND UPRIGHT IN CYAN HOLE! ", 0   ; 0
    DB "EMERALD BRIDGE TOGGLED!     ", 0   ; 1
    DB "GLASS SHATTERED! [Z]:RETRY  ", 0   ; 2
    DB "FELL OFF SPIRE!  [Z]:RETRY  ", 0   ; 3
    DB "STAGE CLEAR!!  [Z]:NEXT STG ", 0   ; 4

STAGE_DATA:
    DB 1, 2, "01 FIRST ROLL", 0
    DB 0,0,0,0,0,0,0
    DB 0,1,1,1,1,1,0
    DB 0,1,1,1,1,1,0
    DB 0,1,1,1,5,1,0
    DB 0,0,0,0,0,0,0
    DB 1, 2, "02 SWITCH BRG", 0
    DB 1,1,1,0,0,0,0
    DB 1,1,3,0,4,1,1
    DB 1,1,1,4,1,1,5
    DB 1,1,1,0,0,1,1
    DB 0,0,0,0,0,0,0
    DB 1, 1, "03 GLASS WALK", 0
    DB 1,1,1,0,0,0,0
    DB 1,1,2,2,1,1,1
    DB 1,1,2,2,1,1,5
    DB 1,1,1,0,1,1,1
    DB 0,0,0,0,0,0,0
    DB 0, 1, "04 SKY MAZE  ", 0
    DB 1,1,1,1,1,0,0
    DB 1,1,1,0,1,1,1
    DB 1,1,0,0,1,1,1
    DB 1,1,1,1,1,5,1
    DB 0,0,0,1,1,1,1
    DB 0, 2, "05 GRANDSPIRE", 0
    DB 1,1,3,0,0,0,0
    DB 1,1,1,4,2,2,1
    DB 1,1,1,4,2,2,1
    DB 1,1,1,0,0,1,5
    DB 0,0,0,0,1,1,1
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
DATA_PGT2:
    INCBIN "build/wave4_assets/bx_pgt2.bin"
DATA_PCT2:
    INCBIN "build/wave4_assets/bx_pct2.bin"
DATA_TILES:
    INCBIN "build/wave4_assets/bx_tiles.bin"
DATA_CUBOIDS:
    INCBIN "build/wave4_assets/bx_cuboids.bin"
